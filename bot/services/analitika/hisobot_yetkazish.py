# -*- coding: utf-8 -*-
"""Rol × fan hisobotlarini yetkazish — har admin, har fan ALOHIDA xabar.

KALIT: admin + rol + fan + tur + davr. Bitta xabarda ikki fan yo'q.

ROL MATRITSASI (`huquq.py` bayroqlaridan, har yuborishda bazadan):
    bosh admin          har faol fan alohida: akademik, sotuv, video
                        + oxirida «🧠 UZZEHN — UMUMIY» (faqat taqqoslash)
    can_view_students   biriktirilgan fan: kunlik, haftalik, qahramon, reyting, alert, xavf
    can_manage_sales    biriktirilgan fan: sotuv — test javobi, xato savol YO'Q
    can_manage_content  biriktirilgan fan: video — test javoblari YO'Q
    o'quvchi            hech narsa

YUBORISHDAN OLDIN rol qaytadan o'qiladi (`kirish.doira` + `fan_doirasi.ruxsat_bormi`).
Ruxsatsiz fan: SEND=NO, `DENIED` yozuvi, SUBJECT_SCOPE_VIOLATION.

TAKROR YO'Q. AUTO yuborishda `delivery_key` UNIQUE: yozuv xabardan OLDIN
qo'yiladi, ikkinchi urinish IntegrityError bilan to'xtaydi. Xabar ketmasa
kalit bo'shatiladi (FAILED) — keyingi aylanishda qayta urinadi, kuniga 3 martagacha.

BO'SH FAN: «Bugun Fizika bo'yicha yetarli faollik yo'q.» Alert va xavf
ro'yxati bo'sh bo'lsa xabar yuborilmaydi (`EMPTY`) — shovqin bo'lmasin.

MA'LUMOT CHEKLOVLARI (taxmin qilinmaydi):
    · `payments` jadvalida fan yo'q → kutilayotgan to'lov fanlarga TAQSIMLANMAYDI;
      faqat umumiy xabarda «Fan aniqlanmagan to'lovlar: N».
    · Telegram video oxirigacha ko'rilganini bermaydi → completion UNKNOWN.
    · VIDEO_OPEN hodisasida video id yo'q → «eng ko'p ko'rilgan video» YO'Q,
      faqat «eng ko'p ochilgan video mavzusi».
    · tests.difficulty tasdiqlanmagan → DIFFICULTY_SCORING_ENABLED=false: bonus va usta yo'q.
"""
from __future__ import annotations

import asyncio
import logging
import re
import uuid
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from html import escape as h
from typing import Optional

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import distinct, func, select
from sqlalchemy.exc import IntegrityError

from bot.config import settings
from bot.database import Lesson, TestAttempt, Topic, User
from bot.models_analitika import AdminReportDelivery, AdminReportSetting, UserEvent
from bot.services.analitika import fan_doirasi as FD
from bot.services.analitika import fan_hisobot as FH
from bot.services.analitika import jurnal as J
from bot.services.analitika import kirish as K
from bot.services.analitika import sorov as S
from bot.services.analitika.fan_xizmati import AnalyticsService, Fan, javoblar

log = logging.getLogger(__name__)

AKADEMIK_TURLAR = ("daily", "weekly", "hero", "ranking", "alert", "risk")
TURLAR = AKADEMIK_TURLAR + ("sales", "video", "executive")
TUR_NOMI = {"daily": "📊 Kunlik", "weekly": "🗓 Haftalik", "hero": "🏆 Qahramon", "ranking": "🥇 Reyting",
            "alert": "⚠️ Alert", "risk": "🎯 Xavf", "sales": "💳 Sotuv", "video": "🎥 Video",
            "executive": "🧠 Umumiy"}
TUR_RUXSAT = {**{t: FD.AKADEMIK for t in AKADEMIK_TURLAR}, "sales": FD.SOTUV, "video": FD.KONTENT,
              "executive": None}
HAFTALIK = {"weekly", "ranking"}
TUR_TARTIBI = {t: i for i, t in enumerate(TURLAR)}
BOSH_ADMIN_SUKUT = {"daily", "executive"}
UMUMIY = 0
BAYROQ_TURLARI = (("can_view_students", AKADEMIK_TURLAR), ("can_manage_sales", ("sales",)),
                  ("can_manage_content", ("video",)))
VAQT_TURI = "_vaqt"
FAILED_CHEGARA = 3


@dataclass(frozen=True)
class Reja:
    rol: str
    subject_id: int      # 0 — umumiy taqqoslash
    tur: str


@dataclass
class Xabar:
    matn: str
    tugmalar: list = field(default_factory=list)

    @property
    def kb(self) -> Optional[InlineKeyboardMarkup]:
        qatorlar = [q for q in self.tugmalar if q]
        return InlineKeyboardMarkup(inline_keyboard=qatorlar) if qatorlar else None


def _b(matn: str, manzil: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=matn[:60], callback_data=manzil)


def _son(n) -> str:
    return f"{int(n or 0):,}".replace(",", " ")


def _foiz(x) -> str:
    return "—" if x is None else f"{x:.0f}%"


def tur_davri(tur: str) -> str:
    return "weekly" if tur in HAFTALIK else "daily"


# ── rol matritsasi va sozlamalar ──────────────────────────────────

async def xodim_rejalari(s, user) -> list[Reja]:
    """Admin oladigan (fan, tur) juftlari — huquqdan, fan bo'yicha takrorsiz."""
    from bot.models_sotuv import SUPER_ADMIN
    from bot.services.sotuv import huquq as H

    h_ = await H.yukla(s, user)
    fanlar = await AnalyticsService(s).subjects(None)
    tartib = {f.id: i for i, f in enumerate(fanlar)}
    rejalar: dict[tuple[int, str], Reja] = {}
    if h_.bosh_admin:
        for f in fanlar:
            for t in TURLAR:
                if t != "executive":
                    rejalar[(f.id, t)] = Reja(SUPER_ADMIN, f.id, t)
        rejalar[(UMUMIY, "executive")] = Reja(SUPER_ADMIN, UMUMIY, "executive")
    else:
        for r in h_.ruxsatlar:
            sidlar = list(tartib) if r.all_subjects else (
                [int(r.subject_id)] if r.subject_id is not None and int(r.subject_id) in tartib else [])
            for bayroq, turlar in BAYROQ_TURLARI:
                if bayroq in r.bayroqlar:
                    for sid in sidlar:
                        for t in turlar:
                            rejalar.setdefault((sid, t), Reja(r.role, sid, t))
    return sorted(rejalar.values(), key=lambda x: (x.subject_id == UMUMIY, tartib.get(x.subject_id, 99),
                                                   TUR_TARTIBI[x.tur]))


def sukut(rol: str, tur: str) -> bool:
    return tur in BOSH_ADMIN_SUKUT if rol == "super_admin" else True


async def yoqilganmi(s, tg: int, reja: Reja) -> bool:
    q = (await s.execute(select(AdminReportSetting.enabled).where(
        AdminReportSetting.tg_user_id == int(tg), AdminReportSetting.subject_id == reja.subject_id,
        AdminReportSetting.report_type == reja.tur))).scalar()
    return sukut(reja.rol, reja.tur) if q is None else bool(q)


async def almashtir(s, tg: int, reja: Reja) -> bool:
    yangi = not await yoqilganmi(s, tg, reja)
    qator = (await s.execute(select(AdminReportSetting).where(
        AdminReportSetting.tg_user_id == int(tg), AdminReportSetting.subject_id == reja.subject_id,
        AdminReportSetting.report_type == reja.tur))).scalar_one_or_none()
    if qator is None:
        s.add(AdminReportSetting(tg_user_id=int(tg), subject_id=reja.subject_id, report_type=reja.tur,
                                 enabled=yangi))
    else:
        qator.enabled, qator.updated_at = yangi, datetime.utcnow()
    await s.commit()
    return yangi


async def yuborish_vaqti(s, tg: int) -> str:
    q = (await s.execute(select(AdminReportSetting.send_time).where(
        AdminReportSetting.tg_user_id == int(tg), AdminReportSetting.subject_id == UMUMIY,
        AdminReportSetting.report_type == VAQT_TURI))).scalar()
    return q if q and re.fullmatch(r"\d{2}:\d{2}", q) else settings.SUBJECT_REPORT_TIME


# ── sotuv va video ma'lumoti ──────────────────────────────────────

@dataclass
class SotuvHisobot:
    fan: Fan
    davr: FH.Davr
    yangi_obunachi: int
    tugagan_obuna: int
    sotuv: int
    tushum: int
    yangi_mijoz: int
    faol_pullik: int
    faol_pullik_oqidi: int
    yangilar: list          # [(ism, telefon, ends_at)]


def _oraliq(ustun, davr: FH.Davr) -> list:
    return ([ustun >= davr.bosh] if davr.bosh else []) + [ustun < davr.oxir]


async def sotuv_hisoboti(s, subject_id, davr: FH.Davr) -> SotuvHisobot:
    from bot.models_sotuv import Customer, Sale, UserSubjectSubscription as Obuna

    sid = FD.fan_id(subject_id)
    fan = await AnalyticsService(s).subject(sid)
    son = lambda so: s.execute(so)  # noqa: E731
    yangi = (await son(select(func.count(distinct(Obuna.user_id))).where(
        Obuna.subject_id == sid, *_oraliq(Obuna.created_at, davr)))).scalar() or 0
    tugagan = (await son(select(func.count(Obuna.id)).where(
        Obuna.subject_id == sid, *_oraliq(Obuna.ends_at, davr)))).scalar() or 0
    sotuv, tushum = (await son(select(func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0)).where(
        Sale.subject_id == sid, Sale.payment_status == "paid", *_oraliq(Sale.created_at, davr)))).one()
    mijoz = (await son(select(func.count(distinct(Customer.id))).join(Sale, Sale.customer_id == Customer.id).where(
        Sale.subject_id == sid, *_oraliq(Customer.created_at, davr)))).scalar() or 0
    pullik = (select(Obuna.user_id).where(
        Obuna.subject_id == sid, Obuna.status == "active", Obuna.ends_at > davr.oxir,
        (Obuna.sale_id.is_not(None)) | (Obuna.source == "sale")))
    faol = (await son(select(func.count(distinct(pullik.subquery().c.user_id))))).scalar() or 0
    oqidi = (await son(javoblar(func.count(distinct(TestAttempt.user_id)), sid=sid).where(
        TestAttempt.user_id.in_(pullik), *_oraliq(TestAttempt.attempted_at, davr)))).scalar() or 0
    yangilar = [(ism or "—", tel, tugash) for ism, tel, tugash in (await son(
        select(User.first_name, User.phone, Obuna.ends_at).join(User, User.id == Obuna.user_id)
        .where(Obuna.subject_id == sid, *_oraliq(Obuna.created_at, davr))
        .order_by(Obuna.created_at.desc()).limit(5))).all()]
    return SotuvHisobot(fan, davr, int(yangi), int(tugagan), int(sotuv), int(tushum or 0), int(mijoz),
                        int(faol), int(oqidi), yangilar)


@dataclass
class VideoHisobot:
    fan: Fan
    davr: FH.Davr
    korish: int
    tomoshabin: int
    eng_kop: list           # [(mavzu, ko'rish)]
    korilmagan: int
    korilmagan_misol: list  # [sarlavha]
    testga_otgan: int


async def video_hisoboti(s, subject_id, davr: FH.Davr) -> VideoHisobot:
    sid = FD.fan_id(subject_id)
    fan = await AnalyticsService(s).subject(sid)
    shart = [UserEvent.subject_id == sid, UserEvent.source != J.SYNTHETIC, *_oraliq(UserEvent.event_time, davr)]
    korish, tomoshabin = (await s.execute(select(func.count(UserEvent.id), func.count(distinct(UserEvent.user_id)))
                                          .where(UserEvent.event_type == J.VIDEO_OPEN, *shart))).one()
    soni = func.count(UserEvent.id)
    eng_kop = [(nom, int(n)) for nom, n in (await s.execute(
        select(Topic.name_uz_lat, soni).join(Topic, Topic.id == UserEvent.topic_id)
        .where(UserEvent.event_type == J.VIDEO_OPEN, *shart)
        .group_by(Topic.id, Topic.name_uz_lat).order_by(soni.desc(), Topic.id).limit(3))).all()]
    korilgan = select(UserEvent.topic_id).where(UserEvent.event_type == J.VIDEO_OPEN,
                                                UserEvent.topic_id.is_not(None), *shart)
    kam = select(Lesson.title).join(Topic, Topic.id == Lesson.topic_id).where(
        Topic.subject_id == sid, Lesson.is_published.is_(True), Lesson.topic_id.not_in(korilgan))
    korilmagan = (await s.execute(select(func.count()).select_from(kam.subquery()))).scalar() or 0
    misol = list((await s.execute(kam.order_by(Lesson.id).limit(3))).scalars())
    hodisalar = (await s.execute(select(UserEvent.user_id, UserEvent.event_type, UserEvent.event_time).where(
        UserEvent.event_type.in_((J.VIDEO_OPEN, J.TEST_START)), *shart)
        .order_by(UserEvent.user_id, UserEvent.event_time))).all()
    oxirgi_video: dict[int, datetime] = {}
    otganlar: set[int] = set()
    for uid, tur, vaqt in hodisalar:
        if tur == J.VIDEO_OPEN:
            oxirgi_video[uid] = vaqt
        elif uid in oxirgi_video and vaqt - oxirgi_video[uid] <= timedelta(minutes=60):
            otganlar.add(uid)
    return VideoHisobot(fan, davr, int(korish), int(tomoshabin), eng_kop, int(korilmagan), misol, len(otganlar))


# ── matnlar ───────────────────────────────────────────────────────

def _sar(fan: Fan, qism: str) -> str:
    return f"<b>{h(fan.sarlavha)} — {h(qism)}</b>"


def bosh_matn(fan: Fan, davr: FH.Davr) -> str:
    qachon = "Bugun" if davr.tur == "daily" else FH.DAVR_NOMI[davr.tur].capitalize() + " ichida"
    return f"{qachon} {fan.nom} bo'yicha yetarli faollik yo'q."


def _akademik_tugmalar(sid: int, kod: str) -> list:
    return [[_b("👥 O'quvchilar", f"fa:o:{sid}:0"), _b("❌ Xatolar", f"fa:x:{sid}:{kod}")],
            [_b("📚 Mavzular", f"fa:m:{sid}:{kod}"), _b("🏆 Reyting", f"fa:r:{sid}:{kod}")],
            [_b("📤 Excel", f"fa:e:{sid}")]]


def akademik_matni(x: FH.AkademikHisobot) -> Xabar:
    fan, davr = x.fan, x.davr
    tug = _akademik_tugmalar(fan.id, davr.kod)
    if x.bosh:
        return Xabar(f"{_sar(fan, FH.DAVR_NOMI[davr.tur])}\n\n{bosh_matn(fan, davr)}", tug)
    satr = [_sar(fan, FH.DAVR_NOMI[davr.tur]), "",
            f"👥 Faol: {_son(x.faol)}", f"🧪 Test: {_son(x.test_boshlangan)}",
            f"✅ Tugatilgan: {_son(x.test_tugagan)}", f"📝 Javoblar: {_son(x.javob)}",
            f"🎯 Aniqlik: {_foiz(x.accuracy)}",
            *([f"💪 Qiyin/Juda qiyin ishlangan: {_son(x.qiyin_ishlangan)} (✅ {_son(x.qiyin_togri)})"]
              if settings.DIFFICULTY_SCORING_ENABLED else []),
            "", "❌ <b>Eng qiyin mavzular:</b>"]
    satr += [f"{i}. {h(m.nom)} — {_foiz(m.foiz)} ({m.togri}/{m.javob})"
             for i, m in enumerate(x.qiyin_mavzular, 1)] or ["—"]
    if x.eng_xato_savol:
        q = x.eng_xato_savol
        satr += ["", f"❗ <b>Eng ko'p xato qilingan savol:</b> #{q.test_id} · {h(q.mavzu)} · "
                     f"{_foiz(100 - (q.foiz or 0))} xato ({q.javob - q.togri}/{q.javob})"]
    kim = "Kun" if davr.tur == "daily" else "Davr"
    satr += ["", f"🏆 <b>{kim} qahramoni:</b>",
             f"{h(x.qahramon.stat.ism)} — {x.qahramon.stat.ball} ball, {_foiz(x.qahramon.stat.accuracy)}"
             if x.qahramon else "— (yetarli javob yo'q)"]
    satr += ["", "📈 <b>Eng katta o'sish:</b>", f"{h(x.osish.ism)} — {x.osish.osish_pp:+.0f} pp" if x.osish else "—"]
    if settings.DIFFICULTY_SCORING_ENABLED:
        u = x.usta
        satr += ["", "🧠 <b>Qiyin savollar ustasi:</b>",
                 f"{h(u.ism)} — {u.qiyin_togri + u.juda_qiyin_togri}/{u.qiyin_urinish + u.juda_qiyin_urinish}"
                 if u else "—"]
    return Xabar("\n".join(satr), tug)


def qahramon_matni(x: FH.AkademikHisobot) -> Xabar:
    fan, davr = x.fan, x.davr
    if not x.qahramon:
        return Xabar(f"<b>🏆 {h(fan.sarlavha)} QAHRAMONI · {FH.DAVR_NOMI[davr.tur]}</b>\n\n{bosh_matn(fan, davr)}")
    q = x.qahramon
    satr = [f"<b>🏆 {h(fan.sarlavha)} QAHRAMONI · {FH.DAVR_NOMI[davr.tur]}</b>", "", f"<b>{h(q.stat.ism)}</b>", ""]
    satr += [h(sabab) for sabab in q.sabablar]
    return Xabar("\n".join(satr), [[_b("🏆 Reyting", f"fa:r:{fan.id}:{davr.kod}")]])


def reyting_matni(fan: Fan, davr: FH.Davr, top: list) -> Xabar:
    satr = [_sar(fan, f"TOP 10 · {FH.DAVR_NOMI[davr.tur]}"), ""]
    satr += [f"{i}. {h(x.ism)} — {x.ball} ball · {_foiz(x.accuracy)} · {x.javob} javob"
             for i, x in enumerate(top, 1)] or [bosh_matn(fan, davr)]
    return Xabar("\n".join(satr), [[_b("🏆 Reyting", f"fa:r:{fan.id}:{davr.kod}")]])


def sotuv_matni(x: SotuvHisobot) -> Xabar:
    satr = [f"💳 {_sar(x.fan, 'SOTUV · ' + FH.DAVR_NOMI[x.davr.tur])}", "",
            f"🆕 Yangi obunachilar: {_son(x.yangi_obunachi)}",
            f"⌛ Tugagan obunalar: {_son(x.tugagan_obuna)}",
            f"🧾 Sotuvlar: {_son(x.sotuv)}",
            f"💰 To'langan summa: {_son(x.tushum)} so'm",
            f"👤 Yangi mijozlar: {_son(x.yangi_mijoz)}",
            f"✅ Faol pullik o'quvchilar: {_son(x.faol_pullik)}",
            f"📚 {'Bugun' if x.davr.tur == 'daily' else 'Davrda'} {_son(x.faol_pullik_oqidi)} obunali user faol"]
    if x.yangilar:
        satr += ["", "<b>Yangi obunachilar:</b>"]
        satr += [f"• {h(ism)} · {h(tel or '—')} · {S.mahalliy(t):%d.%m.%Y} gacha" for ism, tel, t in x.yangilar]
    return Xabar("\n".join(satr))


def video_matni(x: VideoHisobot) -> Xabar:
    sar = f"🎥 {_sar(x.fan, 'VIDEO · ' + FH.DAVR_NOMI[x.davr.tur])}"
    if not x.korish:
        return Xabar(f"{sar}\n\n{bosh_matn(x.fan, x.davr)}\nVideo ochilmagan mavzulardagi videolar: {_son(x.korilmagan)}")
    satr = [sar, "", f"▶️ Video ochilishlari: {_son(x.korish)}", f"👤 Video ochgan userlar: {_son(x.tomoshabin)}",
            "✅ Completion: UNKNOWN (Telegram bermaydi)",
            "🔝 Eng ko'p ochilgan video mavzusi: " + ("; ".join(f"{h(n)} — {k}" for n, k in x.eng_kop) or "—"),
            f"🔻 Video ochilmagan mavzulardagi videolar: {_son(x.korilmagan)}"
            + (f" ({'; '.join(h(m) for m in x.korilmagan_misol)})" if x.korilmagan_misol else ""),
            f"🧪 Videodan keyin testga o'tganlar: {_son(x.testga_otgan)}"
            f" ({_foiz(100 * x.testga_otgan / x.tomoshabin) if x.tomoshabin else '—'})"]
    return Xabar("\n".join(satr))


async def fan_aniqlanmagan_tolovlar(s) -> int:
    """Kutilayotgan to'lovlar. `payments` da fan yo'q — hech bir fanga taqsimlanmaydi."""
    from bot.database import Payment

    return (await s.execute(select(func.count(Payment.id))
                            .where(Payment.status == "pending_payment"))).scalar() or 0


async def umumiy_matni(s, davr: FH.Davr) -> Xabar:
    satr = [f"<b>🧠 UZZEHN — UMUMIY · {FH.DAVR_NOMI[davr.tur]}</b>", ""]
    for q in await AnalyticsService(s).get_global_summary(None, davr.kod):
        satr.append(f"{h(q.fan.belgi)} {h(q.fan.nom)}:\n{q.oquvchi} active · {_foiz(q.accuracy)}")
    satr += ["", f"💳 Fan aniqlanmagan to'lovlar: {_son(await fan_aniqlanmagan_tolovlar(s))}"]
    satr += ["", "<i>Bu faqat taqqoslash. Tafsilot — har fan bo'yicha alohida xabarda.</i>"]
    return Xabar("\n".join(satr), [[_b("📚 Fanlar bo'yicha tahlil", "fa:h")]])


async def xabarlar(s, reja: Reja, davr: FH.Davr) -> list[Xabar]:
    """Bitta reja → xabarlar (har biri BITTA fan). Bo'sh alert/xavf — []."""
    if reja.tur == "executive":
        return [await umumiy_matni(s, davr)]
    sid = FD.fan_id(reja.subject_id)
    if reja.tur in ("daily", "weekly"):
        return [akademik_matni(await FH.akademik_hisobot(s, sid, davr))]
    if reja.tur == "hero":
        return [qahramon_matni(await FH.akademik_hisobot(s, sid, davr))]
    if reja.tur == "ranking":
        return [reyting_matni(await AnalyticsService(s).subject(sid), davr, await FH.reyting(s, sid, davr))]
    if reja.tur == "alert":
        qator = await FH.ogohlantirishlar(s, sid, davr)
        fan = await AnalyticsService(s).subject(sid)
        return [Xabar("\n".join([f"⚠️ {_sar(fan, 'OGOHLANTIRISH')}", ""] + [f"• {h(x)}" for x in qator]),
                      [[_b("❌ Xatolar", f"fa:x:{sid}:{davr.kod}")]])] if qator else []
    if reja.tur == "risk":
        qator = await FH.xavfli_oquvchilar(s, sid, davr.oxir)
        fan = await AnalyticsService(s).subject(sid)
        return [Xabar("\n".join([f"🎯 {_sar(fan, 'E' + chr(39) + 'TIBOR KERAK')}", ""] +
                                [f"• {h(x.ism)} — {h('; '.join(x.sabablar))}" for x in qator]),
                      [[_b(f"👤 {x.ism}", f"fa:u:{sid}:{x.user_id}")] for x in qator[:5]])] if qator else []
    if reja.tur == "sales":
        return [sotuv_matni(await sotuv_hisoboti(s, sid, davr))]
    if reja.tur == "video":
        return [video_matni(await video_hisoboti(s, sid, davr))]
    raise ValueError(reja.tur)


# ── yetkazish ─────────────────────────────────────────────────────

def yetkazish_kaliti(tg: int, reja: Reja, davr: FH.Davr) -> str:
    bosh = (davr.bosh + S.TZ).date().isoformat() if davr.bosh else "all"
    return f"{int(tg)}:{reja.rol}:{reja.subject_id}:{reja.tur}:{davr.tur}:{bosh}"[:96]


async def ruxsat_bormi(s, user, reja: Reja) -> bool:
    d = await K.doira(s, user)
    if reja.tur == "executive":
        return d.bosh
    return FD.ruxsat_bormi(d, reja.subject_id, TUR_RUXSAT[reja.tur])


async def yetkaz(bot, s, user, reja: Reja, hozir: Optional[datetime] = None, kanal: str = "AUTO") -> str:
    """SENT | EMPTY | DUPLICATE | DENIED | FAILED | SKIPPED."""
    # commit/rollback `user`ni eskirtiradi — atributlar oldindan olinadi.
    tg, uid = int(user.tg_user_id), user.id
    davr = FH.davr_ol(tur_davri(reja.tur), hozir)
    kalit = yetkazish_kaliti(tg, reja, davr) if kanal == "AUTO" else None
    yozuv = AdminReportDelivery(
        report_id=uuid.uuid4().hex, admin_tg=tg, admin_user_id=uid, role=reja.rol[:24],
        subject_id=reja.subject_id, report_type=reja.tur, period_type=davr.tur, period_start=davr.bosh,
        period_end=davr.oxir, status="PENDING", kanal=kanal, delivery_key=kalit)
    if not await ruxsat_bormi(s, user, reja):
        yozuv.status, yozuv.delivery_key = "DENIED", None
        s.add(yozuv)
        await s.commit()
        FD.buzilish("REPORT_SEND_DENIED", admin_id=uid, requested_subject_id=reja.subject_id or None,
                    object_type=reja.tur)
        return "DENIED"
    if kalit:
        yiqilgan = (await s.execute(select(func.count(AdminReportDelivery.id)).where(
            AdminReportDelivery.admin_tg == tg, AdminReportDelivery.subject_id == reja.subject_id,
            AdminReportDelivery.report_type == reja.tur, AdminReportDelivery.period_start == davr.bosh,
            AdminReportDelivery.status == "FAILED"))).scalar() or 0
        if yiqilgan >= FAILED_CHEGARA:
            return "SKIPPED"
    s.add(yozuv)
    try:
        await s.commit()
    except IntegrityError:
        await s.rollback()
        return "DUPLICATE"
    await s.refresh(yozuv)
    yozuv_id = yozuv.id
    try:
        tayyor = await xabarlar(s, reja, davr)
        for x in tayyor:
            await bot.send_message(tg, x.matn[:4096], reply_markup=x.kb,
                                   disable_web_page_preview=True)
        holat, xato = ("SENT" if tayyor else "EMPTY"), None
    except Exception as e:
        log.exception("fan hisoboti yuborilmadi: %s", reja)
        await s.rollback()
        holat, xato = "FAILED", type(e).__name__[:40]
    yozuv = await s.get(AdminReportDelivery, yozuv_id)
    yozuv.status, yozuv.error = holat, xato
    yozuv.sent_at = datetime.utcnow() if holat == "SENT" else None
    if holat == "FAILED":
        yozuv.delivery_key = None
    await s.commit()
    return holat


async def xodimlar(s) -> list[User]:
    from bot.models_sotuv import StaffRole

    tglar = set((await s.execute(select(StaffRole.tg_user_id).where(StaffRole.is_active.is_(True)))).scalars())
    tglar |= set(settings.admin_ids_list)
    return list((await s.execute(select(User).where(User.tg_user_id.in_(sorted(tglar) or [-1]))
                                 .order_by(User.id))).scalars())


async def _yangi_user(s, uid: int) -> User:
    """Oldingi commit eskirtirgan obyektni bazadan qayta o'qiydi (async'da lazy-load yo'q)."""
    return (await s.execute(select(User).where(User.id == uid)
                            .execution_options(populate_existing=True))).scalar_one()


async def tick(bot, hozir: Optional[datetime] = None, sessiya=None) -> Counter:
    """Bir aylanish: vaqti kelgan, yoqilgan, ruxsatli rejalar — har biri bir marta."""
    from bot.database import SessionLocal

    hozir = hozir or datetime.utcnow()
    mahalliy = hozir + S.TZ
    sanoq: Counter = Counter()
    async with (sessiya or SessionLocal)() as s:
        for uid, tg in [(u.id, int(u.tg_user_id)) for u in await xodimlar(s)]:
            if mahalliy.strftime("%H:%M") < await yuborish_vaqti(s, tg):
                continue
            for reja in await xodim_rejalari(s, await _yangi_user(s, uid)):
                if reja.tur in HAFTALIK and mahalliy.weekday() != 6:
                    continue
                if not await yoqilganmi(s, tg, reja):
                    sanoq["OFF"] += 1
                    continue
                sanoq[await yetkaz(bot, s, await _yangi_user(s, uid), reja, hozir)] += 1
    return sanoq


async def hisobot_loop(bot, oraliq: float = 300.0) -> None:
    while True:
        await asyncio.sleep(oraliq)
        if not settings.SUBJECT_REPORTS_ENABLED:
            continue
        try:
            sanoq = await tick(bot)
            if sanoq:
                log.info("fan hisobotlari: %s", dict(sanoq))
        except Exception:
            log.exception("fan hisobotlari aylanishi yiqildi")


# ── Excel ─────────────────────────────────────────────────────────

async def hisobot_excel(s, d: K.Doira, tur: str = "daily") -> tuple[bytes, str]:
    """Har fan alohida varaq: `<Fan>_Daily` va `<Fan>_Top10`. Faqat akademik ruxsatli fanlar."""
    from bot.services.hisobot import tahlil_excel as TX

    davr = FH.davr_ol(tur)
    nomi = "Daily" if tur == "daily" else "Weekly"
    varaqlar = []
    for fan in await AnalyticsService(s).subjects(FD.ruxsatli_fanlar(d, FD.AKADEMIK)):
        x = await FH.akademik_hisobot(s, fan.id, davr)
        p = re.sub(r"\W+", "", fan.nom.split()[0])[:12] or f"Fan{fan.id}"
        q = x.qahramon.stat if x.qahramon else None
        qatorlar = [["Fan", fan.nom], ["Davr", FH.DAVR_NOMI[tur]], ["Faol o'quvchi", x.faol],
                    ["Test boshlangan", x.test_boshlangan], ["Test tugatilgan", x.test_tugagan],
                    ["Javoblar", x.javob], ["Aniqlik %", x.accuracy],
                    *([["Qiyin/Juda qiyin ishlangan", x.qiyin_ishlangan], ["Qiyin/Juda qiyin to'g'ri", x.qiyin_togri]]
                      if settings.DIFFICULTY_SCORING_ENABLED else []),
                    ["Eng qiyin mavzu", x.qiyin_mavzular[0].nom if x.qiyin_mavzular else ""],
                    ["Eng ko'p xato savol", f"#{x.eng_xato_savol.test_id}" if x.eng_xato_savol else ""],
                    ["Qahramon", f"{q.ism} — {q.ball} ball" if q else ""],
                    ["Eng katta o'sish", f"{x.osish.ism} {x.osish.osish_pp:+.0f} pp" if x.osish else ""],
                    ["Holat", bosh_matn(fan, davr) if x.bosh else "ok"]]
        varaqlar.append(TX.Varaq(f"{p}_{nomi}"[:31], ["ko'rsatkich", "qiymat"], qatorlar))
        qiyin = settings.DIFFICULTY_SCORING_ENABLED
        varaqlar.append(TX.Varaq(f"{p}_Top10"[:31], ["o'rin", "o'quvchi", "ball", "aniqlik_%", "javob"]
                                 + (["qiyin_to'g'ri"] if qiyin else []),
                                 [[i, t.ism, t.ball, t.accuracy, t.javob]
                                  + ([t.qiyin_togri + t.juda_qiyin_togri] if qiyin else [])
                                  for i, t in enumerate(x.top, 1)]))
    if not varaqlar:
        raise FD.FanRuxsatiYoq("report_excel")
    return TX.yoz(varaqlar), f"hisobot_{tur}_{datetime.utcnow():%Y%m%d}.xlsx"
