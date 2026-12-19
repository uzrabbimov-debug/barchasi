# -*- coding: utf-8 -*-
"""📚 Fanlar bo'yicha tahlil — bitta qayta ishlatiladigan fan UI.

Kirish: 🧠 UZZEHN ADMIN → «📚 Fanlar bo'yicha tahlil» → fan tanlash →
«<FAN> TAHLILI». Matematika / Fizika / Tarix uchun alohida kod YO'Q:
har ekran fan id sini callbackdan oladi, ekranlar bitta.

ZERO TRUST. Callbackdagi fan id — faqat so'rov. Har bosishda:
    1) flag, 2) rol bazadan qaytadan (`kirish.doira`),
    3) `assert_subject_access`, 4) obyekt fani `validate_subject_consistency`.
Ekran ma'lumoti FSM dagi kontekstdan emas, TEKSHIRILGAN callback fanidan
olinadi — «Orqaga» bilan boshqa fanga o'tganda eski fan ma'lumoti chiqmaydi.

Har akademik ekran tepasida fan sarlavhasi (`📜 TARIX — XATOLAR TAHLILI`).
`ekran_ol()` aiogram'siz ishlaydi: handler ham, staging crawler ham shu yo'ldan.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from html import escape as h
from typing import Optional

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from bot.config import settings
from bot.database import User
from bot.services.analitika import fan_doirasi as FD
from bot.services.analitika import fan_xizmati as FX
from bot.services.analitika import kirish as K
from bot.services.analitika import sorov as S

log = logging.getLogger(__name__)
router = Router()

SAHIFA = 8
TEST_SAHIFA = 5
AK = FD.AKADEMIK

OK, DENIED, NO_SUBJECT, INTEGRITY, DISABLED, UNKNOWN = (
    "OK", "DENIED", "NO_SUBJECT", "INTEGRITY_ERROR", "DISABLED", "UNKNOWN")


@dataclass
class Ekran:
    matn: str
    tugmalar: list = field(default_factory=list)
    hujjat: Optional[tuple[bytes, str]] = None
    # (png baytlari, fayl nomi) — raqamni ko'z bilan solishtirish uchun
    # ustunli chizma. Shrift topilmasa `chizma.ustun()` None qaytaradi
    # va ekran eski matn ko'rinishida qoladi.
    chizma: Optional[tuple[bytes, str]] = None

    @property
    def kb(self) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=[q for q in self.tugmalar if q])


@dataclass
class Ctx:
    session: object
    user: User
    d: K.Doira
    svc: FX.AnalyticsService
    fan: Optional[FX.Fan] = None
    bot: object = None


# ── yordamchilar ──────────────────────────────────────────────────

def _b(matn: str, manzil: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=matn[:60], callback_data=manzil)


def _nav(orqaga: str) -> list:
    return [_b("⬅️ Orqaga", orqaga), _b("🏠 Admin", "an:h")]


def _son(n) -> str:
    return f"{int(n or 0):,}".replace(",", " ")


def _foiz(x) -> str:
    return "—" if x is None else f"{x:.1f}%"


def _sana(dt) -> str:
    return S.mahalliy(dt).strftime("%d.%m.%Y") if dt else "—"


def _sana_vaqt(dt) -> str:
    return S.mahalliy(dt).strftime("%d.%m.%Y %H:%M") if dt else "—"


def _davomiylik(soniya: int) -> str:
    daq, _ = divmod(int(soniya or 0), 60)
    soat, daq = divmod(daq, 60)
    return f"{soat} soat {daq} daq" if soat else f"{daq} daq"


def _daraja(qiymat) -> str:
    d = float(qiymat or 0)
    k = 1 if d <= -1.0 else 2 if d < -0.25 else 3 if d <= 0.25 else 4 if d < 1.0 else 5
    return dict(FX.DARAJALAR)[k]


def _ism(u) -> str:
    return h(getattr(u, "first_name", None) or "—")


def _sar(ctx: Ctx, qism: Optional[str] = None) -> str:
    return f"<b>{h(ctx.fan.sarlavha)}{' — ' + h(qism) if qism else ''}</b>"


def _davrlar(prefiks: str, joriy: str) -> list[list]:
    tug = [_b(("• " if k == joriy else "") + nom, f"{prefiks}{k}") for k, nom in S.DAVRLAR.items()]
    return [tug[:2], tug[2:]]


def _sahifalar(prefiks: str, sahifa: int, jami: int, hajm: int, yangila: bool = False) -> list:
    soni = max(1, (jami + hajm - 1) // hajm)
    if soni <= 1 and not yangila:
        return []
    q = [_b("◀️", f"{prefiks}{sahifa - 1}")] if sahifa > 0 else []
    q.append(_b(f"{sahifa + 1}/{soni}", "an:noop"))
    if yangila:
        q.append(_b("🔄", f"{prefiks}{sahifa}"))
    if sahifa + 1 < soni:
        q.append(_b("▶️", f"{prefiks}{sahifa + 1}"))
    return q


def _juft(tugmalar: list, n: int = 2) -> list[list]:
    return [tugmalar[i:i + n] for i in range(0, len(tugmalar), n)]


def _yoq(matn: str = "📭 Bu fanda hali ma'lumot yo'q.") -> str:
    return matn


# ── fan tanlash va kesim ──────────────────────────────────────────

async def fan_tanlash(ctx: Ctx) -> Ekran:
    ruxsat = FD.ruxsatli_fanlar(ctx.d, AK)
    if ruxsat is not None and not ruxsat:
        raise FD.FanRuxsatiYoq(AK)
    fanlar = await ctx.svc.subjects(ruxsat)
    satr = ["📚 <b>Fanni tanlang</b>", "",
            "Akademik natija faqat tanlangan fan ichida hisoblanadi."]
    if not fanlar:
        satr.append("\nSizga biriktirilgan faol fan yo'q.")
    tug = _juft([_b(f"{f.belgi} {f.nom}", f"fa:d:{f.id}:b") for f in fanlar])
    if len(fanlar) > 1:
        tug.append([_b("🌐 Barcha fanlar — kesimda", "fa:g:7")])
    tug.append([_b("🔔 Hisobot sozlamalari", "fa:ns"), _b("📤 Bugungi hisobot", "fa:rp")])
    tug.append([_b("📊 Hisobot Excel", "fa:re:daily")])
    if ctx.d.bosh:
        tug.append([_b("⚠️ Aniqlanmagan eski ma'lumotlar", "fa:lg")])
    tug.append(_nav("an:h"))
    return Ekran("\n".join(satr), tug)


async def global_kesim(ctx: Ctx, davr: str) -> Ekran:
    """Barcha fanlar — FAQAT fanlar kesimida; umumiy aralash foiz yo'q."""
    ruxsat = FD.ruxsatli_fanlar(ctx.d, AK)
    if ruxsat is not None and not ruxsat:
        raise FD.FanRuxsatiYoq(AK)
    qatorlar = await ctx.svc.get_global_summary(ruxsat, davr)
    satr = ["🌐 <b>BARCHA FANLAR — KESIMDA</b>", f"Davr: {S.DAVRLAR[davr]}",
            "<i>Aralash umumiy foiz hisoblanmaydi: har fan alohida.</i>", ""]
    for q in qatorlar:
        satr.append(f"{h(q.fan.belgi)} <b>{h(q.fan.nom)}</b> — {_foiz(q.accuracy)}\n"
                    f"   javob {_son(q.javob)} · 👥 {_son(q.oquvchi)} · 🏆 mock {_son(q.mock)}")
    satr += ["", "❌ <b>Xatolar — fanlar kesimida</b>"]
    satr += [f"{h(q.fan.belgi)} {h(q.fan.nom)}\n   Xato: {_son(q.xato)}" for q in qatorlar]
    tug = _davrlar("fa:g:", davr)
    tug += _juft([_b(f"{q.fan.belgi} {q.fan.nom}", f"fa:d:{q.fan.id}:b") for q in qatorlar])
    tug.append(_nav("fa:h"))
    return Ekran("\n".join(satr), tug, chizma=_kesim_chizma(qatorlar, davr))


def _kesim_chizma(qatorlar, davr: str):
    """Fanlar kesimi → ustunli chizma.

    Har fan ALOHIDA ustun. Aralash o'rtacha ustun chizilmaydi — ekran
    matnidagi qoida bilan bir xil: fanlar qo'shilmaydi.
    """
    from bot.services.analitika import chizma as CH

    satrlar = []
    for q in qatorlar:
        foiz = float(q.accuracy) if q.accuracy is not None else 0.0
        yozuv = (f"{q.accuracy:.0f}%  ·  {_son(q.javob)} javob  ·  {_son(q.oquvchi)} o'quvchi"
                 if q.accuracy is not None else "ma'lumot yo'q")
        satrlar.append(CH.Qator(f"{q.fan.belgi} {q.fan.nom}", foiz, yozuv))
    png = CH.ustun(f"FANLAR KESIMI — {S.DAVRLAR[davr]}", satrlar,
                   "Har fan alohida hisoblanadi. Aralash o'rtacha foiz yo'q.")
    return (png, "fanlar-kesimi.png") if png else None


def _mavzu_chizma(ctx: Ctx, qism: str, davr: str, mavzular, qiymat, yozuv,
                  foizmi: bool, fayl: str, eng_kop: int = 7):
    """Mavzular ro'yxati → ustunli chizma (bitta fan ichida).

    `qiymat` va `yozuv` — har mavzu uchun chaqiriladigan funksiyalar.
    Sarlavhada fan nomi turadi: chizmani chatdan topib olganda ham
    qaysi fanniki ekani ko'rinsin.
    """
    from bot.services.analitika import chizma as CH

    mavzular = list(mavzular)[:eng_kop]
    if not mavzular:
        return None
    satrlar = [CH.Qator(m.nom, float(qiymat(m) or 0), yozuv(m), foizmi=foizmi)
               for m in mavzular]
    png = CH.ustun(f"{ctx.fan.sarlavha} — {qism}", satrlar,
                   f"Davr: {S.DAVRLAR[davr]}")
    return (png, fayl) if png else None


async def legacy(ctx: Ctx) -> Ekran:
    if not ctx.d.bosh:
        raise FD.FanRuxsatiYoq("legacy")
    audit = await FX.integrity_audit(ctx.session)
    satr = ["⚠️ <b>ANIQLANMAGAN ESKI MA'LUMOTLAR</b>",
            "<i>Faqat hisobot. Avtomatik fan biriktirish va tuzatish YO'Q.</i>", ""]
    for nom, qiymat in audit.items():
        belgi = "⚠️" if nom in FX.LEGACY_KALITLAR else "🔎"
        satr.append(f"{belgi} {nom}: <b>{'jadval yo' + chr(39) + 'q' if qiymat is None else _son(qiymat)}</b>")
    from bot.services.analitika import jurnal as J

    boshi = await J.kuzatuv_boshi(ctx.session)
    satr += ["", f"🕒 REAL_TRACKING_STARTED_AT: <b>{_sana_vaqt(boshi) if boshi else 'hali yozilmagan'}</b>",
             "<i>Undan oldingi hodisalar to'qilmaydi.</i>"]
    satr += ["", "<i>LEGACY_SUBJECT_UNKNOWN qatorlari fan analyticsiga kirmaydi.</i>"]
    return Ekran("\n".join(satr), [_nav("fa:h")])


# ── fan dashboardi va bo'limlari ──────────────────────────────────

async def dashboard(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    x = await ctx.svc.get_subject_dashboard(sid, davr)
    satr = [f"<b>{h(ctx.fan.sarlavha)} TAHLILI</b>", f"Davr: {S.DAVRLAR[davr]}", ""]
    if not x.savollar and not x.mock:
        satr.append(_yoq("📭 Bu davrda shu fanda ma'lumot yo'q.") + "\n")
    satr += [f"👥 Faol o'quvchilar: <b>{_son(x.faol_oquvchi)}</b>",
             f"🧪 Test boshlangan: {_son(x.test_boshlangan)}",
             f"🏁 Test tugatilgan: {_son(x.test_tugagan)}",
             f"❓ Savollar: {_son(x.savollar)} (✅ {_son(x.togri)} · ❌ {_son(x.xato)})",
             f"🎯 Accuracy: <b>{_foiz(x.accuracy)}</b>",
             f"🏆 Mock: {_son(x.mock)}",
             f"🟢 Hozir online: {_son(x.online)}", "",
             f"<i>Fan jurnali: {_sana(x.kuzatuv_boshi) + ' dan' if x.kuzatuv_boshi else 'hali yozilmagan'}"
             f" · «Test tugatilgan» jurnal bo'yicha</i>"]
    tug = _davrlar(f"fa:d:{sid}:", davr) + [
        [_b("👥 O'quvchilar", f"fa:o:{sid}:0"), _b("🟢 Online", f"fa:on:{sid}:0")],
        [_b("🧪 Testlar", f"fa:q:{sid}:7"), _b("❌ Xatolar", f"fa:x:{sid}:7")],
        [_b("📚 Mavzular", f"fa:m:{sid}:7"), _b("🎯 Zaif mavzular", f"fa:z:{sid}:30")],
        [_b("🏆 Mock", f"fa:mk:{sid}:30"), _b("📈 Progress", f"fa:p:{sid}")],
        [_b("🚪 Funnel", f"fa:f:{sid}:7"), _b("🔘 Tugmalar", f"fa:b:{sid}:7")],
        [_b("📶 Qiyinlik", f"fa:k:{sid}:30"), _b("📤 Excel", f"fa:e:{sid}")]
        if settings.DIFFICULTY_SCORING_ENABLED else [_b("📤 Excel", f"fa:e:{sid}")],
        [_b("🏆 Reyting", f"fa:r:{sid}:7")],
        _nav("fa:h")]
    return Ekran("\n".join(satr), tug)


async def oquvchilar(ctx: Ctx, p: str) -> Ekran:
    sid, p = ctx.fan.id, int(p)
    qatorlar, jami = await ctx.svc.get_subject_users(sid, p * SAHIFA, SAHIFA)
    satr = [_sar(ctx, "O'QUVCHILAR"), f"<i>{_son(jami)} ta · oxirgi javob bo'yicha</i>", ""]
    tug = []
    for i, q in enumerate(qatorlar, p * SAHIFA + 1):
        satr.append(f"{i}. <b>{h(q.first_name or '—')}</b>{' @' + h(q.tg_username) if q.tg_username else ''}\n"
                    f"   {q.togri_soni}/{q.javob_soni} · {_foiz(FX.ulush(q.togri_soni, q.javob_soni))} · "
                    f"{_sana_vaqt(q.oxirgi)}")
        tug.append([_b(f"{i}. {q.first_name or q.uid}", f"fa:u:{sid}:{q.uid}")])
    if not qatorlar:
        satr.append(_yoq("📭 Bu fanda hali javob yo'q."))
    tug += [_sahifalar(f"fa:o:{sid}:", p, jami, SAHIFA), _nav(f"fa:d:{sid}:b")]
    return Ekran("\n".join(satr), tug)


async def online(ctx: Ctx, p: str) -> Ekran:
    sid, p = ctx.fan.id, int(p)
    hammasi = await ctx.svc.get_online(sid)
    bolak = hammasi[p * SAHIFA:(p + 1) * SAHIFA]
    satr = [_sar(ctx, "ONLINE"), f"🟢 {len(hammasi)} · <i>joriy fani shu · oxirgi 5 daqiqa</i>", ""]
    tug = []
    for i, q in enumerate(bolak, p * SAHIFA + 1):
        joy = " · ".join(x for x in (q.mavzu, q.ekran) if x) or "—"
        satr.append(f"{i}. 🟢 <b>{h(q.ism)}</b>{' @' + h(q.username) if q.username else ''}\n"
                    f"   {h(joy)}\n   Oxirgi: «{h(q.tugma or '—')}» · {S.mahalliy(q.vaqt).strftime('%H:%M:%S')}")
        tug.append([_b(f"{i}. {q.ism}", f"fa:u:{sid}:{q.user_id}")])
    if not hammasi:
        satr.append("Hozir bu fanda hech kim faol emas.")
    tug += [_sahifalar(f"fa:on:{sid}:", p, len(hammasi), SAHIFA, yangila=True), _nav(f"fa:d:{sid}:b")]
    return Ekran("\n".join(satr), tug)


async def xatolar(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    x = await ctx.svc.get_subject_mistakes(sid, davr)
    satr = [_sar(ctx, "XATOLAR TAHLILI"), "", f"Davr: {S.DAVRLAR[davr]}",
            f"O'quvchilar: {_son(x.oquvchilar)}", f"Jami javob: {_son(x.jami)}",
            f"Xato: <b>{_son(x.xato)}</b>", f"Accuracy: {_foiz(x.accuracy)}", ""]
    if not x.jami:
        satr.append(_yoq("📭 Bu davrda shu fanda javob yo'q."))
    satr.append("<b>Eng qiyin mavzular:</b>")
    satr += [f"{i}. {h(m.nom)} <i>#{m.topic_id}</i> — {_son(m.xato)} xato ({m.togri}/{m.javob} · {_foiz(m.foiz)})"
             for i, m in enumerate(x.mavzular[:7], 1)] or ["—"]
    satr += ["", "<b>Eng ko'p xato qilganlar:</b>"]
    satr += [f"{i}. {h(ism)} — {x_} xato / {n}" for i, (_, ism, x_, n) in enumerate(x.oquvchilar_top[:5], 1)] or ["—"]
    tug = _davrlar(f"fa:x:{sid}:", davr)
    tug += _juft([_b(f"👤 {ism}", f"fa:ux:{sid}:{uid}") for uid, ism, _, _ in x.oquvchilar_top[:4]])
    tug += [[_b("👤 O'quvchi tanlash", f"fa:o:{sid}:0"), _b("📚 Mavzular", f"fa:m:{sid}:{davr}")],
            [_b("🧪 Savollar", f"fa:q:{sid}:{davr}"), _b("📤 Excel", f"fa:e:{sid}")],
            _nav(f"fa:d:{sid}:b")]
    return Ekran("\n".join(satr), tug, chizma=_mavzu_chizma(
        ctx, "ENG KO'P XATO MAVZULAR", davr, x.mavzular,
        qiymat=lambda m: m.xato,
        yozuv=lambda m: f"{_son(m.xato)} xato  ·  {_foiz(m.foiz)}",
        foizmi=False, fayl="xatolar.png"))


async def mavzular(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    stat = await ctx.svc.get_topic_stats(sid, davr)
    satr = [_sar(ctx, "MAVZULAR"), f"Davr: {S.DAVRLAR[davr]} · <i>mavzu identifikatori — #id</i>", ""]
    satr += [f"{i}. {h(m.nom)} <i>#{m.topic_id}</i>\n   {_son(m.javob)} javob · {_foiz(m.foiz)} · 👥 {m.oquvchi}"
             for i, m in enumerate(stat[:15], 1)] or [_yoq()]
    return Ekran("\n".join(satr), _davrlar(f"fa:m:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")],
                 chizma=_mavzu_chizma(
                     ctx, "MAVZULAR — TO'G'RI JAVOB ULUSHI", davr, stat,
                     qiymat=lambda m: m.foiz,
                     yozuv=lambda m: f"{_foiz(m.foiz)}  ·  {_son(m.javob)} javob",
                     foizmi=True, fayl="mavzular.png", eng_kop=10))


async def zaif(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    stat = await ctx.svc.get_weak_topics(sid, davr, min_javob=5)
    satr = [_sar(ctx, "ZAIF MAVZULAR"), f"Davr: {S.DAVRLAR[davr]} · <i>kamida 5 javob</i>", ""]
    satr += [f"{i}. {h(m.nom)} <i>#{m.topic_id}</i> — {_foiz(m.foiz)} ({m.togri}/{m.javob})"
             for i, m in enumerate(stat, 1)] or [_yoq()]
    return Ekran("\n".join(satr), _davrlar(f"fa:z:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")],
                 chizma=_mavzu_chizma(
                     ctx, "ZAIF MAVZULAR", davr, stat,
                     qiymat=lambda m: m.foiz,
                     yozuv=lambda m: f"{_foiz(m.foiz)}  ·  {m.togri}/{m.javob}",
                     foizmi=True, fayl="zaif-mavzular.png"))


async def savollar(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    stat = await ctx.svc.get_question_stats(sid, davr)
    satr = [_sar(ctx, "SAVOLLAR"), f"Davr: {S.DAVRLAR[davr]} · <i>eng ko'p yiqilinadiganlari</i>", ""]
    satr += [f"{i}. Savol #{q.test_id} · {h(q.mavzu)}\n   ✅ {q.togri}/{q.javob} · {_foiz(q.foiz)} · 👁 {q.korish}"
             f" · ⏱ {round(q.ortacha_vaqt) if q.ortacha_vaqt is not None else '—'} s"
             for i, q in enumerate(stat, 1)] or [_yoq()]
    return Ekran("\n".join(satr), _davrlar(f"fa:q:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")])


async def qiyinlik(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    if not settings.DIFFICULTY_SCORING_ENABLED:
        return Ekran(f"{_sar(ctx, 'QIYINLIK')}\n\n🔜 Qiyinlik shkalasi tasdiqlanmagan — ko'rsatkich o'chiq.",
                     [_nav(f"fa:d:{sid}:b")])
    qatorlar = await ctx.svc.get_difficulty(sid, davr)
    satr = [_sar(ctx, "QIYINLIK"), f"Davr: {S.DAVRLAR[davr]} · <i>savol `difficulty` qiymati, faqat shu fan</i>", ""]
    satr += [f"{nom}: {_foiz(FX.ulush(t, n))} ({t}/{n})" for nom, n, t in qatorlar]
    if not any(n for _, n, _ in qatorlar):
        satr.append(_yoq())
    return Ekran("\n".join(satr), _davrlar(f"fa:k:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")])


async def mock(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    qatorlar = await ctx.svc.get_mock_results(sid, davr)
    satr = [_sar(ctx, "MOCK"), f"Davr: {S.DAVRLAR[davr]}", ""]
    satr += [f"{i}. {h(nom)}\n   yakunlangan {n} · 👥 {u} · o'rtacha {p}%"
             for i, (_, nom, n, u, p) in enumerate(qatorlar, 1)] or [_yoq("📭 Bu davrda shu fanda mock yo'q.")]
    return Ekran("\n".join(satr), _davrlar(f"fa:mk:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")])


async def progress(ctx: Ctx) -> Ekran:
    sid = ctx.fan.id
    p = await ctx.svc.get_progress(sid)
    satr = [_sar(ctx, "PROGRESS"), "",
            f"O'quvchilar: {_son(p['oquvchi'])}",
            f"Mavzu holatlari: {_son(p['mavzu_holat'])}",
            f"O'zlashtirilgan: {_son(p['ozlashtirilgan'])}",
            f"Accuracy (progress bo'yicha): {_foiz(p['accuracy'])}"]
    if not p["mavzu_holat"]:
        satr.append("\n" + _yoq())
    return Ekran("\n".join(satr), [_nav(f"fa:d:{sid}:b")])


async def funnel(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    qadamlar = await ctx.svc.get_funnel(sid, davr)
    asos = next((n for _, n in qadamlar if n), 0)
    satr = [_sar(ctx, "FUNNEL"), f"Davr: {S.DAVRLAR[davr]} · <i>noyob o'quvchi</i>", ""]
    satr += [f"{i}. {nom}: <b>{n}</b>{f' ({round(100 * n / asos)}%)' if asos else ''}"
             for i, (nom, n) in enumerate(qadamlar, 1)]
    if not asos:
        satr.append("\n" + _yoq())
    return Ekran("\n".join(satr), _davrlar(f"fa:f:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")])


async def tugmalar(ctx: Ctx, davr: str) -> Ekran:
    sid = ctx.fan.id
    qatorlar = await ctx.svc.get_button_matrix(sid, davr)
    satr = [_sar(ctx, "TUGMALAR"), f"Davr: {S.DAVRLAR[davr]} · <i>faqat shu fan hodisalari</i>", ""]
    satr += [f"{i}. «{h(t)}» — {n} marta · 👥 {u}" for i, (t, n, u) in enumerate(qatorlar, 1)] or [_yoq()]
    return Ekran("\n".join(satr), _davrlar(f"fa:b:{sid}:", davr) + [_nav(f"fa:d:{sid}:b")])


async def excel(ctx: Ctx) -> Ekran:
    from bot.services.hisobot import tahlil_excel as TX

    if not await TX.eksport_mumkinmi(ctx.session, ctx.user):
        raise FD.FanRuxsatiYoq("export")
    sid = ctx.fan.id
    d = TX.Doira(bosh=False, akademik={sid}, sotuv=set(), kontent=set())
    varaqlar, _ = await TX.yig(ctx.session, d, "30")
    prefiks = re.sub(r"\W+", "", ctx.fan.nom.split()[0])[:12] or f"Fan{sid}"
    for v in varaqlar:
        v.nom = f"{prefiks}_{v.nom}"[:31]
    fayl = TX.yoz(varaqlar)
    nom = f"{prefiks}_tahlil_{datetime.utcnow():%Y%m%d}.xlsx"
    return Ekran(f"{_sar(ctx, 'EXCEL')}\n\nFaqat shu fan varaqlari · 30 kun · {len(varaqlar)} varaq.",
                 [_nav(f"fa:d:{sid}:b")], hujjat=(fayl, nom))


# ── o'quvchi: 360 va fan kartasi ──────────────────────────────────

async def _user_360(session, d: K.Doira, svc: FX.AnalyticsService, uid: int, orqaga: str) -> tuple[str, list]:
    k = await S.karta(session, uid, FD.ruxsatli_fanlar(d, AK))
    if k is None:
        return "O'quvchi topilmadi.", [_nav(orqaga)]
    if not K.karta_ruxsat(d, k.fan_idlar):
        raise FD.FanRuxsatiYoq("user_card")
    fanlar = await svc.get_user_subjects(uid, FD.ruxsatli_fanlar(d, AK))
    u = k.user
    telefon = k.telefon if K.telefon_ruxsat(d, k.fan_idlar) else K.maskala(k.telefon)
    obuna = "; ".join(f"{h(n)} · {_sana(t)} gacha" for n, t in k.obunalar) or "yo'q"
    satr = ["👤 <b>USER</b>", "",
            f"Ism: <b>{_ism(u)}</b>"
            f"{' ' + h(k.familiya) if k.familiya and not (u.first_name or '').endswith(k.familiya) else ''}",
            f"Username: {'@' + h(u.tg_username) if u.tg_username else '—'}",
            f"Telegram ID: <code>{u.tg_user_id}</code>",
            f"Telefon: {h(telefon or '—')}",
            f"Obuna: {obuna}", "", "📚 <b>Fanlar</b>"]
    satr.append("Fanni tanlang — natijalar faqat shu fan bo'yicha." if fanlar
                else "Sizning doirangizda akademik faollik yo'q.")
    tug = _juft([_b(f"{f.belgi} {f.nom}", f"fa:u:{f.id}:{uid}") for f in fanlar])
    if K.akademik_ruxsat(d, k.fan_idlar):
        tug.append([_b("🕒 Faoliyat (navigatsiya)", f"an:u:{uid}:f:7:0"), _b("🧭 To'liq yo'l", f"an:u:{uid}:y:0")])
    tug += [[_b("💳 Obuna", f"an:x:obuna:{uid}")], _nav(orqaga)]
    return "\n".join(satr), tug


async def user_360(session, admin: User, d: K.Doira, uid: int, orqaga: str) -> tuple[str, InlineKeyboardMarkup]:
    """Eski «🧠 UZZEHN ADMIN» kartasi uchun: aralash raqamsiz, fan tablari bilan."""
    try:
        matn, tug = await _user_360(session, d, FX.AnalyticsService(session), uid, orqaga)
    except FD.FanRuxsatiYoq:
        matn, tug = _rad().matn, [_nav("an:h")]
    return matn, InlineKeyboardMarkup(inline_keyboard=[q for q in tug if q])


async def user_fanlari(ctx: Ctx, uid: str) -> Ekran:
    matn, tug = await _user_360(ctx.session, ctx.d, ctx.svc, int(uid), "fa:h")
    return Ekran(matn, tug)


def _telefon(ctx: Ctx, u: User) -> str:
    return h(u.phone or "—") if K.telefon_ruxsat(ctx.d, {ctx.fan.id}) else K.maskala(u.phone)


async def user_karta(ctx: Ctx, uid: str) -> Ekran:
    sid, uid = ctx.fan.id, int(uid)
    k = await ctx.svc.get_user_card(uid, sid)
    if k is None:
        return Ekran("O'quvchi topilmadi.", [_nav(f"fa:o:{sid}:0")])
    zaif_ = "\n".join(f"   • {h(z.nom)} <i>#{z.topic_id}</i> — {z.foiz}% ({z.togri}/{z.jami})" for z in k.zaif) or "   —"
    satr = [_sar(ctx), f"👤 <b>{_ism(k.user)}</b>{' @' + h(k.user.tg_username) if k.user.tg_username else ''}",
            f"Telefon: {_telefon(ctx, k.user)}", ""]
    if not (k.savollar or k.mock or k.mavzular):
        satr.append(_yoq() + "\n")
    satr += [f"🧪 Testlar: <b>{_son(k.testlar)}</b>",
             f"❓ Savollar: {_son(k.savollar)}",
             f"✅ To'g'ri: {_son(k.togri)}",
             f"❌ Xato: {_son(k.xato)}",
             f"🎯 Accuracy: <b>{_foiz(k.accuracy)}</b>",
             f"🏆 Mock: {_son(k.mock)}",
             f"📈 O'zlashtirilgan mavzu: {k.ozlashtirilgan}/{k.mavzular}",
             f"⏱ Savollarga vaqt: {_davomiylik(k.sarflangan_soniya)}",
             f"Oxirgi javob: {_sana_vaqt(k.oxirgi_javob)}", "",
             f"🎯 <b>Zaif mavzular:</b>\n{zaif_}"]
    tug = [[_b("❌ Xatolar", f"fa:ux:{sid}:{uid}"), _b("🧪 Testlar", f"fa:ut:{sid}:{uid}:0")],
           [_b("🏆 Mock", f"fa:um:{sid}:{uid}"), _b("📈 Progress", f"fa:up:{sid}:{uid}")],
           [_b("🧭 Fan yo'li", f"fa:uj:{sid}:{uid}:0"), _b("📚 Boshqa fan", f"fa:us:{uid}")],
           _nav(f"fa:o:{sid}:0")]
    return Ekran("\n".join(satr), tug)


async def _user(ctx: Ctx, uid: int) -> User:
    u = await ctx.session.get(User, uid)
    if u is None:
        raise LookupError("user")
    return u


async def user_xatolar(ctx: Ctx, uid: str) -> Ekran:
    sid, uid = ctx.fan.id, int(uid)
    u = await _user(ctx, uid)
    x = await ctx.svc.get_user_mistakes(uid, sid, "a")
    satr = [_sar(ctx, "XATOLAR"), f"👤 <b>{_ism(u)}</b>", "",
            f"Jami javob: {_son(x.jami)}", f"Xato: <b>{_son(x.xato)}</b>",
            f"Accuracy: {_foiz(FX.ulush(x.jami - x.xato, x.jami))}", ""]
    if not x.jami:
        satr.append(_yoq("📭 Bu fanda javob yo'q.") + "\n")
    satr.append("<b>Top mavzular:</b>")
    satr += [f"{i}. {h(nom)} <i>#{tid}</i> — {n} xato" for i, (tid, nom, n) in enumerate(x.mavzular[:5], 1)] or ["—"]
    satr += ["", "<b>Oxirgi 10 xato:</b>"]
    satr += [f"{i}. {_sana_vaqt(q.vaqt)} · {h(q.mavzu)} · savol #{q.test_id} · "
             f"javob {h(q.tanlangan or '—')} → kalit {h(q.kalit or '—')}"
             for i, q in enumerate(x.oxirgi, 1)] or ["—"]
    tug = _juft([_b(f"❓ #{q.test_id}", f"fa:ua:{sid}:{uid}:{q.attempt_id}") for q in x.oxirgi], 5)
    tug.append(_nav(f"fa:u:{sid}:{uid}"))
    return Ekran("\n".join(satr), tug)


async def user_testlar(ctx: Ctx, uid: str, p: str) -> Ekran:
    sid, uid, p = ctx.fan.id, int(uid), int(p)
    u = await _user(ctx, uid)
    runlar = await ctx.svc.get_user_tests(uid, sid)
    jami = sum(r.n for r in runlar)
    togri = sum(r.togri for r in runlar)
    satr = [_sar(ctx, "TESTLAR"), f"👤 <b>{_ism(u)}</b>", "",
            f"Jami test: {len(runlar)}", f"Accuracy: {_foiz(FX.ulush(togri, jami))} ({togri}/{jami})",
            "", "<b>Oxirgi testlar:</b>"]
    tug = []
    for i, r in enumerate(runlar[p * TEST_SAHIFA:(p + 1) * TEST_SAHIFA], p * TEST_SAHIFA + 1):
        satr.append(f"{i}. {h(r.mavzu)} <i>#{r.topic_id}</i>\n   {r.togri}/{r.n} · {r.foiz}% · "
                    f"{_sana(r.boshlanish)} · {r.holat}")
        tug.append([_b(f"{i}. {r.togri}/{r.n} · {r.foiz}% · {r.mavzu}", f"fa:ur:{sid}:{uid}:{r.kalit}")])
    if not runlar:
        satr.append(_yoq("📭 Bu fanda test yo'q."))
    satr.append("\n<i>Test = bir mavzudagi ketma-ket javoblar; 30 daqiqa tanaffus — yangi test.</i>")
    tug += [_sahifalar(f"fa:ut:{sid}:{uid}:", p, len(runlar), TEST_SAHIFA), _nav(f"fa:u:{sid}:{uid}")]
    return Ekran("\n".join(satr), tug)


async def test_detal(ctx: Ctx, uid: str, kalit: str) -> Ekran:
    sid, uid, kalit = ctx.fan.id, int(uid), int(kalit)
    r = await ctx.svc.get_user_test(uid, sid, kalit)
    if r is None:
        # Boshqa fandagi test kaliti bo'lsa — FanNomuvofiq (ekran chizilmaydi).
        await ctx.svc.get_attempt_detail(uid, sid, kalit, admin_id=ctx.user.id)
        return Ekran("Bu fanda bunday test topilmadi.", [_nav(f"fa:ut:{sid}:{uid}:0")])
    savollar_ = await ctx.svc.get_test_questions(uid, sid, r)
    satr = [_sar(ctx, "TEST"), "",
            f"Fan: {h(ctx.fan.nom)}", f"Mavzu: {h(r.mavzu)} <i>#{r.topic_id}</i>",
            f"Sana: {_sana(r.boshlanish)} · {S.mahalliy(r.boshlanish):%H:%M}–{S.mahalliy(r.tugash):%H:%M}",
            f"Holat: {r.holat}", "",
            f"Savollar: {r.n}", f"To'g'ri: {r.togri}", f"Xato: {r.xato}", f"Score: <b>{r.foiz}%</b>"]
    tug = _juft([_b(f"Q{sv.tartib} {'✅' if sv.attempt.is_correct else '❌'}",
                    f"fa:ua:{sid}:{uid}:{sv.attempt.id}") for sv in savollar_[:30]], 5)
    tug.append(_nav(f"fa:ut:{sid}:{uid}:0"))
    return Ekran("\n".join(satr), tug)


async def savol_detal(ctx: Ctx, uid: str, aid: str) -> Ekran:
    from bot.services.kontent.latex_render import to_unicode_inline

    sid, uid, aid = ctx.fan.id, int(uid), int(aid)
    t = await ctx.svc.get_attempt_detail(uid, sid, aid, admin_id=ctx.user.id)
    if t is None:
        return Ekran("Javob topilmadi.", [_nav(f"fa:ux:{sid}:{uid}")])
    a, q = t.attempt, t.test
    variantlar = []
    for o in q.options or []:
        belgi = [x for x, ok in (("← o'quvchi", o.get("id") == a.selected_option_id),
                                 ("✅ kalit", o.get("id") == q.correct_option_id)) if ok]
        variantlar.append(f"<b>{h(str(o.get('id')))})</b> {h(to_unicode_inline(str(o.get('text', ''))))[:160]}"
                          f"{'  ' + ' · '.join(belgi) if belgi else ''}")
    matn = h(to_unicode_inline(q.question_text or ""))
    satr = [_sar(ctx, "SAVOL"), "",
            f"Fan: {h(t.fan.nom)}", f"Mavzu: {h(t.mavzu or '—')}", f"Qism: {h(t.qism or '—')}",
            f"Savol ID: <code>{q.id}</code>", "",
            (matn[:900] + "…") if len(matn) > 900 else matn, "", *variantlar, "",
            f"User javobi: <b>{h(a.selected_option_id or '—')}</b> · To'g'ri javob: <b>{h(q.correct_option_id)}</b> · "
            f"{'✅' if a.is_correct else '❌'}",
            f"Qiyinlik: {_daraja(q.difficulty)} ({q.difficulty})",
            f"Vaqt: {a.time_seconds if a.time_seconds is not None else '—'} s · {_sana_vaqt(a.attempted_at)}"]
    return Ekran("\n".join(satr), [_nav(f"fa:ux:{sid}:{uid}")])


async def user_mock(ctx: Ctx, uid: str) -> Ekran:
    sid, uid = ctx.fan.id, int(uid)
    u = await _user(ctx, uid)
    natijalar = await ctx.svc.get_user_mock_results(uid, sid)
    satr = [_sar(ctx, "MOCK"), f"👤 <b>{_ism(u)}</b>", ""]
    satr += [f"{i}. {h(m.nom)} · {m.ball:g}/{m.max_ball:g} · {m.foiz:.0f}% · ✅{m.togri} ❌{m.xato} ⬜{m.bosh}"
             f" · {_sana(m.vaqt)}{'' if m.tugagan else ' · ⏳ tugamagan'}"
             for i, m in enumerate(natijalar, 1)] or [_yoq("📭 Bu fanda mock yo'q.")]
    tug = [[_b(f"{i}. {m.nom}", f"fa:md:{sid}:{uid}:{m.attempt_id}")] for i, m in enumerate(natijalar[:8], 1)]
    tug.append(_nav(f"fa:u:{sid}:{uid}"))
    return Ekran("\n".join(satr), tug)


async def mock_detal(ctx: Ctx, uid: str, aid: str) -> Ekran:
    sid, uid, aid = ctx.fan.id, int(uid), int(aid)
    t = await ctx.svc.get_mock_detail(uid, sid, aid, admin_id=ctx.user.id)
    if t is None:
        return Ekran("Mock urinishi topilmadi.", [_nav(f"fa:um:{sid}:{uid}")])
    m = t.natija
    satr = [_sar(ctx, "MOCK TAFSILOTI"), "",
            f"Fan: {h(t.fan.nom)}", f"Mock: {h(m.nom)} <i>#{m.mock_id}</i>",
            f"Ball: <b>{m.ball:g}/{m.max_ball:g}</b> · {m.foiz:.1f}% · daraja {h(m.daraja or '—')}",
            f"✅ {m.togri} · ❌ {m.xato} · ⬜ {m.bosh}",
            f"Boshlangan: {_sana_vaqt(m.vaqt)} · {'yakunlangan' if m.tugagan else '⏳ tugamagan'}", "",
            "<b>Qismlar:</b>"]
    satr += [f"{h(qism)}: ✅ {t_} · ❌ {x} · ⬜ {b}" for qism, t_, x, b in t.qismlar] or ["—"]
    return Ekran("\n".join(satr), [_nav(f"fa:um:{sid}:{uid}")])


async def user_progress(ctx: Ctx, uid: str) -> Ekran:
    sid, uid = ctx.fan.id, int(uid)
    u = await _user(ctx, uid)
    holatlar = await ctx.svc.get_user_progress(uid, sid)
    zaif_ = await ctx.svc.get_user_weak_topics(uid, sid)
    satr = [_sar(ctx, "PROGRESS"), f"👤 <b>{_ism(u)}</b>", "",
            f"O'zlashtirilgan: {sum(1 for p in holatlar if p.mastered)}/{len(holatlar)}", ""]
    satr += [f"{'✅' if p.mastered else '🔄'} {h(p.nom)} <i>#{p.topic_id}</i> — {p.foiz}% ({p.togri}/{p.jami})"
             for p in holatlar[:15]] or [_yoq()]
    satr += ["", "🎯 <b>Zaif mavzular:</b>"]
    satr += [f"• {h(p.nom)} — {p.foiz}%" for p in zaif_] or ["—"]
    return Ekran("\n".join(satr), [_nav(f"fa:u:{sid}:{uid}")])


async def user_yol(ctx: Ctx, uid: str, p: str) -> Ekran:
    from bot.handlers.admin import analitika as A

    sid, uid, p = ctx.fan.id, int(uid), int(p)
    u = await _user(ctx, uid)
    sessiya, hodisalar, jami = await ctx.svc.get_subject_journey(uid, sid, p)
    satr = [_sar(ctx, "FAN YO'LI"), f"👤 <b>{_ism(u)}</b> · <i>faqat shu fan hodisalari</i>", ""]
    if sessiya is None:
        satr.append(_yoq("📭 Bu fanda sessiya yozilmagan."))
    else:
        tartib = A._savol_tartibi(hodisalar)
        satr.append(f"Sessiya {p + 1}/{jami} · {_sana_vaqt(sessiya.started_at)}")
        satr += [A._hodisa_satri(x, tartib) for x in hodisalar]
    tug = [_sahifalar(f"fa:uj:{sid}:{uid}:", p, jami, 1), _nav(f"fa:u:{sid}:{uid}")]
    return Ekran("\n".join(satr), tug)


# ── reyting va hisobotlar ─────────────────────────────────────────

REYTING_DAVRI = {"b": "daily", "7": "weekly", "30": "monthly", "a": "all"}


async def reyting_ekrani(ctx: Ctx, davr: str) -> Ekran:
    from bot.services.analitika import fan_hisobot as FH

    sid, tur = ctx.fan.id, REYTING_DAVRI[davr]
    top = await FH.reyting(ctx.session, sid, FH.davr_ol(tur))
    satr = [_sar(ctx, f"TOP 10 · {FH.DAVR_NOMI[tur]}"),
            ("<i>ball — to'g'ri javoblar, savol darajasi bo'yicha (1–5); faqat shu fan</i>"
             if settings.DIFFICULTY_SCORING_ENABLED else "<i>ball — to'g'ri javoblar soni; faqat shu fan</i>"), ""]
    satr += [f"{i}. {h(x.ism)} — {x.ball} ball · {_foiz(x.accuracy)} · {x.javob} javob"
             for i, x in enumerate(top, 1)] or [_yoq()]
    tug = _davrlar(f"fa:r:{sid}:", davr)
    tug += _juft([_b(f"{i}. {x.ism}", f"fa:u:{sid}:{x.user_id}") for i, x in enumerate(top[:6], 1)])
    tug.append(_nav(f"fa:d:{sid}:b"))
    return Ekran("\n".join(satr), tug)


async def sozlamalar(ctx: Ctx) -> Ekran:
    from bot.services.analitika import hisobot_yetkazish as HY

    rejalar = await HY.xodim_rejalari(ctx.session, ctx.user)
    if not rejalar:
        raise FD.FanRuxsatiYoq("reports")
    fanlar = {f.id: f for f in await ctx.svc.subjects(None)}
    satr = ["🔔 <b>Hisobot sozlamalari</b>",
            f"Yuborish vaqti: {await HY.yuborish_vaqti(ctx.session, ctx.user.tg_user_id)} (Toshkent)",
            "<i>Har fan alohida. Faqat ruxsatingiz bor turlar ko'rsatilgan.</i>"]
    tug = []
    for r in rejalar:
        yoq = await HY.yoqilganmi(ctx.session, ctx.user.tg_user_id, r)
        fan = fanlar.get(r.subject_id)
        joy = f"{fan.belgi} {fan.nom}" if fan else "Barcha fanlar"
        tug.append(_b(f"{'✅' if yoq else '⬜'} {HY.TUR_NOMI[r.tur]} · {joy}", f"fa:nt:{r.subject_id}:{r.tur}"))
    return Ekran("\n".join(satr), _juft(tug) + [[_b("📤 Bugungi hisobotni yuborish", "fa:rp")], _nav("fa:h")])


async def sozlama_almashtir(ctx: Ctx, fid: str, tur: str) -> Ekran:
    from bot.services.analitika import hisobot_yetkazish as HY

    reja = next((r for r in await HY.xodim_rejalari(ctx.session, ctx.user)
                 if r.subject_id == int(fid) and r.tur == tur), None)
    if reja is None:
        FD.buzilish("REPORT_SETTING_DENIED", admin_id=ctx.user.id, requested_subject_id=int(fid) or None,
                    object_type=tur[:40])
        raise FD.FanRuxsatiYoq("report_setting")
    await HY.almashtir(ctx.session, ctx.user.tg_user_id, reja)
    return await sozlamalar(ctx)


async def qolda_yuborish(ctx: Ctx) -> Ekran:
    from collections import Counter

    from bot.services.analitika import hisobot_yetkazish as HY

    rejalar = [r for r in await HY.xodim_rejalari(ctx.session, ctx.user) if r.tur not in HY.HAFTALIK]
    if not rejalar:
        raise FD.FanRuxsatiYoq("reports")
    sanoq: Counter = Counter()
    for r in rejalar:
        if not await HY.yoqilganmi(ctx.session, ctx.user.tg_user_id, r):
            sanoq["OFF"] += 1
        elif ctx.bot is None:
            sanoq["PREVIEW"] += 1
        else:
            sanoq[await HY.yetkaz(ctx.bot, ctx.session, ctx.user, r, kanal="MANUAL")] += 1
    satr = ["📤 <b>Bugungi hisobot</b>", "",
            f"Yuborildi: {sanoq['SENT']}", f"Faollik yo'q (alert/xavf bo'sh): {sanoq['EMPTY']}",
            f"O'chirilgan turlar: {sanoq['OFF']}", f"Xato: {sanoq['FAILED']}"]
    if sanoq["PREVIEW"]:
        satr.append(f"Ko'rinish rejimi: {sanoq['PREVIEW']} ta hisobot yuboriladi")
    return Ekran("\n".join(satr), [[_b("🔔 Sozlamalar", "fa:ns")], _nav("fa:h")])


async def hisobot_excel(ctx: Ctx, tur: str) -> Ekran:
    from bot.services.analitika import fan_hisobot as FH
    from bot.services.analitika import hisobot_yetkazish as HY
    from bot.services.hisobot import tahlil_excel as TX

    if not await TX.eksport_mumkinmi(ctx.session, ctx.user):
        raise FD.FanRuxsatiYoq("export")
    fayl, nom = await HY.hisobot_excel(ctx.session, ctx.d, tur)
    return Ekran(f"📊 <b>Hisobot Excel</b> · {FH.DAVR_NOMI[tur]}\n\nHar fan alohida varaq.", [_nav("fa:h")],
                 hujjat=(fayl, nom))


# ── yo'nalish ─────────────────────────────────────────────────────

_D = r"(?P<davr>b|7|30|a)"
YOLLAR = [(re.compile(n), fn, r) for n, fn, r in (
    (r"fa:h", fan_tanlash, None),
    (rf"fa:g:{_D}", global_kesim, None),
    (r"fa:lg", legacy, None),
    (r"fa:us:(?P<uid>\d+)", user_fanlari, None),
    (rf"fa:d:(?P<sid>\d+):{_D}", dashboard, AK),
    (r"fa:o:(?P<sid>\d+):(?P<p>\d+)", oquvchilar, AK),
    (r"fa:on:(?P<sid>\d+):(?P<p>\d+)", online, AK),
    (rf"fa:x:(?P<sid>\d+):{_D}", xatolar, AK),
    (rf"fa:m:(?P<sid>\d+):{_D}", mavzular, AK),
    (rf"fa:z:(?P<sid>\d+):{_D}", zaif, AK),
    (rf"fa:q:(?P<sid>\d+):{_D}", savollar, AK),
    (rf"fa:k:(?P<sid>\d+):{_D}", qiyinlik, AK),
    (rf"fa:mk:(?P<sid>\d+):{_D}", mock, AK),
    (r"fa:p:(?P<sid>\d+)", progress, AK),
    (rf"fa:f:(?P<sid>\d+):{_D}", funnel, AK),
    (rf"fa:b:(?P<sid>\d+):{_D}", tugmalar, AK),
    (r"fa:e:(?P<sid>\d+)", excel, AK),
    (r"fa:u:(?P<sid>\d+):(?P<uid>\d+)", user_karta, AK),
    (r"fa:ux:(?P<sid>\d+):(?P<uid>\d+)", user_xatolar, AK),
    (r"fa:ut:(?P<sid>\d+):(?P<uid>\d+):(?P<p>\d+)", user_testlar, AK),
    (r"fa:ur:(?P<sid>\d+):(?P<uid>\d+):(?P<kalit>\d+)", test_detal, AK),
    (r"fa:ua:(?P<sid>\d+):(?P<uid>\d+):(?P<aid>\d+)", savol_detal, AK),
    (r"fa:um:(?P<sid>\d+):(?P<uid>\d+)", user_mock, AK),
    (r"fa:md:(?P<sid>\d+):(?P<uid>\d+):(?P<aid>\d+)", mock_detal, AK),
    (r"fa:up:(?P<sid>\d+):(?P<uid>\d+)", user_progress, AK),
    (r"fa:uj:(?P<sid>\d+):(?P<uid>\d+):(?P<p>\d+)", user_yol, AK),
    (rf"fa:r:(?P<sid>\d+):{_D}", reyting_ekrani, AK),
    (r"fa:ns", sozlamalar, None),
    (r"fa:nt:(?P<fid>\d+):(?P<tur>[a-z]+)", sozlama_almashtir, None),
    (r"fa:rp", qolda_yuborish, None),
    (r"fa:re:(?P<tur>daily|weekly)", hisobot_excel, None),
)]


def _rad() -> Ekran:
    return Ekran("⛔ <b>Ruxsat yo'q</b>\n\nBu ma'lumot sizning rolingiz yoki faningiz doirasidan "
                 "tashqarida.\n<i>So'rov jurnalga yozildi.</i>", [_nav("fa:h")])


async def ekran_ol(session, user: User, data: str, state: Optional[FSMContext] = None,
                   bot=None) -> tuple[Ekran, str]:
    """Callback → (ekran, holat). Holat: OK | DENIED | NO_SUBJECT | INTEGRITY_ERROR | DISABLED | UNKNOWN."""
    if not FD.yoqilganmi(user):
        return Ekran("Bu bo'lim hozircha yoqilmagan.", [_nav("an:h")]), DISABLED
    for naqsh, fn, ruxsat in YOLLAR:
        m = naqsh.fullmatch(data or "")
        if m:
            break
    else:
        return Ekran("Noma'lum tugma.", [_nav("fa:h")]), UNKNOWN
    args = m.groupdict()
    uid = int(args["uid"]) if args.get("uid") else None
    d = await K.doira(session, user)
    ctx = Ctx(session, user, d, FX.AnalyticsService(session), bot=bot)
    bolim = fn.__name__
    try:
        if not K.kira_oladimi(d):
            raise FD.FanRuxsatiYoq("analytics")
        if ruxsat is not None:
            sid = FD.assert_subject_access(d, args.pop("sid"), ruxsat, admin_id=user.id, user_id=uid,
                                           object_type=bolim)
            ctx.fan = await ctx.svc.subject(sid)
            if state is not None:
                await state.update_data(**FD.SubjectContext.yangi(user.id, sid, ruxsat).holatga())
        ekran = await fn(ctx, **args)
    except FD.FanRuxsatiYoq:
        await K.audit(session, user, "ACCESS_DENIED", uid, meta={"bolim": bolim})
        return _rad(), DENIED
    except FD.FanKontekstiYoq:
        FD.buzilish("SUBJECT_UNKNOWN_STOP", admin_id=user.id, user_id=uid, object_type=bolim)
        return Ekran("⚠️ <b>Fan aniqlanmadi</b>\n\nSo'rov to'xtatildi: fansiz akademik natija "
                     "ko'rsatilmaydi.", [_nav("fa:h")]), NO_SUBJECT
    except FD.FanNomuvofiq:
        await K.audit(session, user, "SUBJECT_INTEGRITY_ERROR", uid, ctx.fan.id if ctx.fan else None,
                      {"bolim": bolim})
        return Ekran("⛔ <b>INTEGRITY_ERROR</b>\n\nObyekt boshqa fanga tegishli — ekran chizilmadi.\n"
                     "<i>Hodisa audit navbatiga yozildi.</i>",
                     [_nav(f"fa:d:{ctx.fan.id}:b" if ctx.fan else "fa:h")]), INTEGRITY
    except LookupError:
        return Ekran("O'quvchi topilmadi.", [_nav(f"fa:d:{ctx.fan.id}:b" if ctx.fan else "fa:h")]), OK
    await K.audit(session, user, f"FA_{bolim.upper()}"[:40], uid, ctx.fan.id if ctx.fan else None)
    return ekran, OK


@router.callback_query(F.data.startswith("fa:"))
async def cb_fan_tahlili(callback: CallbackQuery, state: FSMContext, session, user: User):
    ekran, holat = await ekran_ol(session, user, callback.data, state, bot=callback.bot)
    if holat == DISABLED:
        await callback.answer("Bu bo'lim hozircha yoqilmagan.", show_alert=True)
        return
    if ekran.hujjat:
        await callback.message.answer_document(BufferedInputFile(*ekran.hujjat))
    if ekran.chizma:
        # Telegram matnli xabarni RASMGA tahrirlay olmaydi — chizma
        # alohida xabar bo'lib keladi, matn ekran esa odatdagidek
        # tahrirlanadi. Rasm yuborilmasa ekran baribir ochiladi.
        try:
            await callback.message.answer_photo(BufferedInputFile(*ekran.chizma))
        except Exception:
            log.exception("chizma yuborilmadi")
    try:
        await callback.message.edit_text(ekran.matn, reply_markup=ekran.kb, disable_web_page_preview=True)
    except Exception:
        await callback.message.answer(ekran.matn, reply_markup=ekran.kb, disable_web_page_preview=True)
    try:
        await callback.answer()
    except Exception:
        pass
