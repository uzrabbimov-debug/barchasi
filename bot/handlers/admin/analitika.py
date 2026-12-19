# -*- coding: utf-8 -*-
"""🧠 UZZEHN ADMIN — admin analytics v2 (Checkpoint 1).

Hammasi TUGMA: kirish reply-tugma `🧠 UZZEHN ADMIN`, qolgani inline
(`an:` prefiksi). Slash buyruq yo'q. Har ekranda «⬅️ Orqaga» va
«🏠 Admin bosh sahifa» bor — boshi berk ekran yo'q.

Checkpoint 1 da ishlaydi: online, qidiruv, o'quvchi kartasi, umumiy,
faoliyat, yo'l, testlar, test detali, savolma-savol, xato/to'g'ri
savollar, vaqt tahlili. Qolgan tugmalar «keyingi bosqich» ekranini
ochadi (orqaga yo'li bilan).

Huquq: `bot/services/analitika/kirish.py`. Har ko'rish `admin_audit_log` ga.
"""
from __future__ import annotations

import logging
import statistics
from html import escape as h

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.database import User
from bot.handlers.admin import panel_ui as ui
from bot.services.analitika import jurnal as J
from bot.services.analitika import fan_doirasi as FD
from bot.services.analitika import kirish as K
from bot.services.analitika import sorov as S

log = logging.getLogger(__name__)
router = Router()

SAHIFA = 8
FAOLIYAT_SAHIFA = 10
TEST_SAHIFA = 5
SAVOL_SAHIFA = 10


class Qidiruv(StatesGroup):
    kutilmoqda = State()


# ── yordamchilar ──────────────────────────────────────────────────

# Ekran qismlari `panel_ui` da — `boshqaruv.py` ham shundan oladi.
# Ilgari har panel o'z tugmasini va o'z «orqaga» sini yozgani uchun
# bir ekranda 🏠 bor, boshqasida yo'q edi.
_b = ui.b
_nav = ui.nav
_kb = ui.kb
_sahifalar = ui.sahifalar
_sahifa_soni = ui.sahifa_soni
_ekran = ui.ekran
_rad = ui.rad


async def _doira(nishon, session, user: User):
    if not K.yoqilganmi(user):
        if isinstance(nishon, CallbackQuery):
            await nishon.answer("Bu bo'lim hozircha yoqilmagan.", show_alert=True)
        return None
    d = await K.doira(session, user)
    if not K.kira_oladimi(d):
        await _rad(nishon, session, user, "an:h", "ANALYTICS", None)
        return None
    return d


async def _rad(nishon, session, user: User, orqaga: str, bolim: str, target) -> None:
    await K.audit(session, user, "ACCESS_DENIED", target, meta={"bolim": bolim})
    await _ekran(nishon, "⛔ <b>Ruxsat yo'q</b>\n\nBu ma'lumot sizning rolingiz yoki "
                         "faningiz doirasidan tashqarida.", _kb([_nav(orqaga)]))


def _vaqt(dt) -> str:
    return S.mahalliy(dt).strftime("%H:%M:%S") if dt else "—"


def _sana(dt) -> str:
    return S.mahalliy(dt).strftime("%d.%m.%Y") if dt else "—"


def _sana_vaqt(dt) -> str:
    return S.mahalliy(dt).strftime("%d.%m.%Y %H:%M") if dt else "—"


def _davomiylik(soniya: float) -> str:
    soniya = int(soniya or 0)
    if soniya < 60:
        return f"{soniya} s"
    d, s = divmod(soniya, 60)
    if d < 60:
        return f"{d} daq {s} s"
    soat, d = divmod(d, 60)
    return f"{soat} soat {d} daq"


def _ism(u: User) -> str:
    return h(u.first_name or "—")


# ── bosh sahifa ───────────────────────────────────────────────────

MENYU = [
    ("📊 Umumiy tahlil", "an:x:umumiy"), ("🟢 Hozir online", "an:on:0"),
    ("👥 O'quvchilar", "an:x:oquvchilar"), ("🔎 O'quvchi qidirish", "an:s"),
    ("🧪 Testlar tahlili", "an:x:testlar"), ("📚 Mavzular tahlili", "an:x:mavzular"),
    ("❌ Xatolar tahlili", "an:x:xatolar"), ("🎯 Zaif mavzular", "an:x:zaif"),
    ("🏆 Mock natijalari", "an:x:mock"), ("📈 Progress", "an:x:progress"),
    ("🚪 Funnel", "an:x:funnel"), ("💳 Obuna / Sotuv", "an:x:obuna"),
    ("🎥 Video tahlili", "an:x:video"), ("📤 Excel eksport", "an:x:excel"),
    ("⚙️ Admin sozlamalari", "an:x:sozlama"),
]

# Amal yarmi (`boshqaruv.py`). Tahlil tugmalaridan ajratib, eng
# tepaga qo'yiladi — «o'zgartirish» va «ko'rish» aralashmasin.
BOSHQARUV = ("🛠 Boshqaruv", "bq:h")

# SUBJECT_ISOLATED_ANALYTICS yoqilganda: aralash akademik bo'lim → fan tanlash.
AKADEMIK_BOLIMLAR = {kod: "fa:h" for kod in (
    "an:x:testlar", "an:x:mavzular", "an:x:xatolar", "an:x:zaif", "an:x:mock",
    "an:x:progress", "an:x:funnel", "an:x:excel")}
AKADEMIK_BOLIMLAR["an:x:umumiy"] = "fa:g:7"
# Fanlarni qo'shib hisoblaydigan eski karta bo'limlari.
ARALASH_BOLIMLAR = {"USER_SUMMARY", "USER_TESTS", "TEST_DETAIL", "TEST_QUESTIONS",
                    "TEST_TIME", "QUESTION_DETAIL"}


async def _bosh(nishon, session, user: User, d: K.Doira) -> None:
    from bot.database import Subject
    from sqlalchemy import select

    if d.bosh or d.akademik is None:
        doira = "Barcha fanlar"
    else:
        fanlar = (d.akademik or set()) | (d.sotuv or set()) | (d.kontent or set())
        nomlar = (await session.execute(select(Subject.name_uz_lat)
                                        .where(Subject.id.in_(fanlar or {-1})))).scalars()
        doira = ", ".join(nomlar) or "—"
    bosh = await S.boshlanish(session)
    onl = await S.online_soni(session, K.akademik_filtr(d))
    matn = (f"🧠 <b>UZZEHN ADMIN</b>\n\n"
            f"Rol: {h(', '.join(d.rollar) or ('👑 Bosh admin' if d.bosh else '—'))}\n"
            f"Doira: {h(doira)}\n"
            f"🟢 Hozir online: <b>{onl}</b>\n\n"
            f"<i>Faoliyat loglari: {_sana(bosh) + ' dan boshlab' if bosh else 'hali yozilmagan'}</i>")
    menyu = list(MENYU)
    if FD.yoqilganmi(user):
        # Akademik bo'limlar avval fan tanlashdan o'tadi — aralash natija yo'q.
        menyu = [(nom, AKADEMIK_BOLIMLAR.get(kod, kod)) for nom, kod in MENYU]
        menyu.insert(1, ("📚 Fanlar bo'yicha tahlil", "fa:h"))
    qatorlar = [[_b(nom, kod) for nom, kod in menyu[i:i + 2]] for i in range(0, len(menyu), 2)]
    # 🛠 Boshqaruv — eng tepada, alohida qatorda. Faqat amal huquqi
    # borlarda ko'rinadi: tugma bosilib «ruxsat yo'q» chiqishi yomon.
    from bot.handlers.admin.boshqaruv import _koradigan_bolimlar

    if _koradigan_bolimlar(user):
        qatorlar.insert(0, [_b(*BOSHQARUV)])
    await _ekran(nishon, matn, _kb(qatorlar))


@router.message(F.text == K.T_ANALITIKA)
async def btn_analitika(message: Message, state: FSMContext, session, user: User):
    if not K.yoqilganmi(user):
        raise SkipHandler
    d = await _doira(message, session, user)
    if d is None:
        return
    await state.set_state(None)
    await _bosh(message, session, user, d)


@router.callback_query(F.data == "an:h")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    await state.set_state(None)
    await _bosh(callback, session, user, d)


@router.callback_query(F.data == "an:noop")
async def cb_noop(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(F.data.startswith("an:x:"))
async def cb_keyingi(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    bolak = callback.data.split(":")
    orqaga = f"an:u:{bolak[3]}" if len(bolak) > 3 and bolak[3].isdigit() else "an:h"
    await _ekran(callback, "🔜 <b>Keyingi bosqich</b>\n\nBu bo'lim Checkpoint 1 dan keyin "
                           "qo'shiladi.", _kb([_nav(orqaga)]))


# ── online ────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("an:on:"))
async def cb_online(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    sahifa = int(callback.data.split(":")[2] or 0)
    qatorlar, jami = await S.online(session, K.akademik_filtr(d), sahifa * SAHIFA, SAHIFA,
                                    joriy=FD.yoqilganmi(user))
    await state.update_data(an_orqaga=f"an:on:{sahifa}")
    await K.audit(session, user, "ONLINE_VIEW", meta={"soni": jami})
    satrlar = [f"🟢 <b>Hozir online</b> · {jami}", "<i>oxirgi 5 daqiqa</i>", ""]
    tugmalar = []
    for i, q in enumerate(qatorlar, sahifa * SAHIFA + 1):
        joy = " · ".join(x for x in (q.mavzu, q.ekran) if x) or "—"
        satrlar.append(
            f"{i}. 🟢 <b>{h(q.ism)}</b>{' @' + h(q.username) if q.username else ''}\n"
            f"   {h(q.fan or '—')} · {h(joy)}\n"
            f"   Oxirgi: «{h(q.tugma or '—')}» · {_vaqt(q.vaqt)}")
        tugmalar.append([_b(f"{i}. {q.ism}"[:60], f"an:u:{q.user_id}")])
    if not qatorlar:
        satrlar.append("Hozir hech kim faol emas.")
    tugmalar.append(_sahifalar("an:on:", sahifa, _sahifa_soni(jami, SAHIFA), yangila=True))
    if FD.yoqilganmi(user):
        from bot.services.analitika.fan_xizmati import AnalyticsService
        fanlar = await AnalyticsService(session).subjects(FD.ruxsatli_fanlar(d, FD.AKADEMIK))
        tugmalar += [[_b(f"🟢 {f.belgi} {f.nom}", f"fa:on:{f.id}:0") for f in fanlar[i:i + 2]]
                     for i in range(0, len(fanlar), 2)]
    tugmalar.append(_nav("an:h"))
    await _ekran(callback, "\n".join(satrlar), _kb(tugmalar))


# ── qidiruv ───────────────────────────────────────────────────────

@router.callback_query(F.data == "an:s")
async def cb_qidiruv(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    await state.set_state(Qidiruv.kutilmoqda)
    await _ekran(callback, "🔎 <b>O'quvchi qidirish</b>\n\nIsm, familiya, @username, telefon "
                           "yoki Telegram ID ning bir qismini yozing (kamida 2 belgi).",
                 _kb([_nav("an:h")]))


async def _natijalar(nishon, state: FSMContext, session, user: User, soz: str, d) -> None:
    topildi = await S.qidir(session, soz, K.akademik_filtr(d) if not (d.bosh or d.sotuv is None
                                                                       or d.kontent is None) else None)
    await state.update_data(an_soz=soz, an_orqaga="an:sr")
    await K.audit(session, user, "SEARCH", meta={"uzunlik": len(soz), "topildi": len(topildi)})
    satrlar = [f"🔎 <b>Qidiruv</b>: «{h(soz)}» · {len(topildi)} ta", ""]
    tugmalar = []
    for i, u in enumerate(topildi, 1):
        belgi, _ = S.holat(u.last_active_at)
        satrlar.append(f"{i}. {belgi} <b>{_ism(u)}</b>"
                       f"{' @' + h(u.tg_username) if u.tg_username else ''} · ID {u.tg_user_id}")
        tugmalar.append([_b(f"{i}. {u.first_name or u.tg_user_id}"[:60], f"an:u:{u.id}")])
    if not topildi:
        satrlar.append("Hech kim topilmadi.")
    tugmalar.append([_b("🔎 Yangi qidiruv", "an:s")])
    tugmalar.append(_nav("an:h"))
    await _ekran(nishon, "\n".join(satrlar), _kb(tugmalar))


@router.message(Qidiruv.kutilmoqda, F.text)
async def msg_qidiruv(message: Message, state: FSMContext, session, user: User):
    d = await _doira(message, session, user)
    if d is None:
        return
    soz = (message.text or "").strip()
    if len(soz) < 2:
        await message.answer("Kamida 2 belgi yozing.", reply_markup=_kb([_nav("an:h")]))
        return
    await state.set_state(None)
    await _natijalar(message, state, session, user, soz, d)


@router.callback_query(F.data == "an:sr")
async def cb_natijalar(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    soz = (await state.get_data()).get("an_soz")
    if not soz:
        return await cb_qidiruv(callback, state, session, user)
    await _natijalar(callback, state, session, user, soz, d)


# ── o'quvchi kartasi ──────────────────────────────────────────────

def _tablar(uid: int, orqaga: str) -> list:
    return [
        [_b("📌 Umumiy", f"an:u:{uid}:um"), _b("🕒 Faoliyat", f"an:u:{uid}:f:7:0")],
        [_b("🧪 Testlar", f"an:u:{uid}:t:0"), _b("❌ Xatolar", f"an:x:xatolar:{uid}")],
        [_b("📚 Mavzular", f"an:x:mavzular:{uid}"), _b("🎯 Zaif mavzular", f"an:x:zaif:{uid}")],
        [_b("🏆 Mock", f"an:x:mock:{uid}"), _b("📈 Progress", f"an:x:progress:{uid}")],
        [_b("💳 Obuna", f"an:x:obuna:{uid}"), _b("🧭 User yo'li", f"an:u:{uid}:y:0")],
        [_b("📤 Excel", f"an:x:excel:{uid}")],
        _nav(orqaga),
    ]


async def _karta_ruxsati(nishon, session, user, d, uid: int, bolim: str, akademik: bool):
    """(karta, fanlar) yoki None — rad ekrani ko'rsatilgan."""
    k = await S.karta(session, uid, K.akademik_filtr(d))
    if k is None:
        await _ekran(nishon, "O'quvchi topilmadi.", _kb([_nav("an:h")]))
        return None
    ok = K.akademik_ruxsat(d, k.fan_idlar) if akademik else K.karta_ruxsat(d, k.fan_idlar)
    if not ok:
        await _rad(nishon, session, user, f"an:u:{uid}" if akademik and K.karta_ruxsat(
            d, k.fan_idlar) else "an:h", bolim, uid)
        return None
    if akademik and bolim in ARALASH_BOLIMLAR and FD.yoqilganmi(user):
        # Fan kesimidagi analytics yoqilgan: aralash akademik ekran o'rniga fan tanlash.
        from bot.handlers.admin import fan_tahlili as FT
        matn, kb = await FT.user_360(session, user, d, uid, f"an:u:{uid}")
        await _ekran(nishon, matn, kb)
        return None
    return k


@router.callback_query(F.data.regexp(r"^an:u:\d+$"))
async def cb_karta(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    uid = int(callback.data.split(":")[2])
    k = await _karta_ruxsati(callback, session, user, d, uid, "USER_CARD", akademik=False)
    if k is None:
        return
    await K.audit(session, user, "USER_DETAIL_VIEW", uid)
    if FD.yoqilganmi(user):
        from bot.handlers.admin import fan_tahlili as FT
        orqaga = (await state.get_data()).get("an_orqaga") or "an:h"
        matn, kb = await FT.user_360(session, user, d, uid, orqaga)
        await _ekran(callback, matn, kb)
        return
    u = k.user
    belgi, holat = S.holat(k.oxirgi)
    telefon = k.telefon if K.telefon_ruxsat(d, k.fan_idlar) else K.maskala(k.telefon)
    obuna = "; ".join(f"{h(n)} · {_sana(t)} gacha" for n, t in k.obunalar) or "yo'q"
    if K.akademik_ruxsat(d, k.fan_idlar):
        progress = (f"{round(100 * k.togri / k.jami_javob)}% ({k.togri}/{k.jami_javob} javob)"
                    if k.jami_javob else "hali javob yo'q")
        daraja = h(u.placement_level or "—")
    else:
        progress = daraja = "🔒"
    matn = (f"👤 <b>O'QUVCHI</b>\n\n"
            f"Ism: <b>{_ism(u)}</b>\n"
            f"Familiya: {h(k.familiya or '—')}\n"
            f"Username: {'@' + h(u.tg_username) if u.tg_username else '—'}\n"
            f"Telefon: {h(telefon or '—')}\n"
            f"Telegram ID: <code>{u.tg_user_id}</code>\n\n"
            f"Ro'yxatdan o'tgan: {_sana(u.created_at)}\n"
            f"Oxirgi kirgan: {_sana_vaqt(k.oxirgi)}\n"
            f"Hozir: {belgi} {holat}\n"
            f"Obuna: {obuna}\n\n"
            f"Fanlari: {h(', '.join(k.fanlar) or '—')}\n"
            f"Darajasi: {daraja}\n"
            f"Umumiy progress: {progress}")
    orqaga = (await state.get_data()).get("an_orqaga") or "an:h"
    await _ekran(callback, matn, _kb(_tablar(uid, orqaga)))


@router.callback_query(F.data.regexp(r"^an:u:\d+:um$"))
async def cb_umumiy(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    uid = int(callback.data.split(":")[2])
    k = await _karta_ruxsati(callback, session, user, d, uid, "USER_SUMMARY", akademik=True)
    if k is None:
        return
    await K.audit(session, user, "USER_SUMMARY_VIEW", uid)
    u = await S.umumiy(session, uid, K.akademik_filtr(d))
    kunlar = "\n".join(f"   {kun.strftime('%d.%m')}: {j} javob · {e} harakat"
                       for kun, j, e in u.kunlar)
    matn = (f"📌 <b>Umumiy</b> · {_ism(k.user)}\n\n"
            f"Ro'yxatdan o'tgan: {_sana(k.user.created_at)}\n"
            f"Oxirgi faollik: {_sana_vaqt(k.oxirgi)}\n"
            f"Jami sessiya: {u.sessiya}\n"
            f"Jami faol vaqt: {_davomiylik(u.faol_soniya)}\n\n"
            f"Fanlar: {h(', '.join(k.fanlar) or '—')}\n"
            f"Bajarilgan testlar: {u.test}\n"
            f"Jami savollar: {u.javob}\n"
            f"To'g'ri: {u.togri}\n"
            f"Noto'g'ri: {u.javob - u.togri}\n"
            f"Accuracy: {round(100 * u.togri / u.javob) if u.javob else 0}%\n"
            f"Mock soni: {u.mock if u.mock is not None else '🔒'}\n\n"
            f"Oxirgi 7 kun:\n{kunlar}\n\n"
            f"<i>Sessiya va faol vaqt faqat faoliyat logi boshlangandan keyin.</i>")
    await _ekran(callback, matn, _kb([_nav(f"an:u:{uid}")]))


# ── faoliyat ──────────────────────────────────────────────────────

def _hodisa_satri(ho: S.Hodisa, tartib: dict) -> str:
    e = ho.e
    fan = f" · {h(ho.fan)}" if ho.fan else ""
    meta = e.metadata_json or {}
    if e.event_type in J.NATIJA_TURLARI:
        belgi = "✅ To'g'ri" if e.event_type == J.ANSWER_CORRECT else "❌ Xato"
        n = tartib.get(e.id)
        savol = f"Savol {n}" if n else f"Savol #{e.test_id}"
        vaqt = f" · {meta.get('vaqt_s')} s" if meta.get("vaqt_s") is not None else ""
        return (f"{_vaqt(e.event_time)}{fan}\n   {savol} → «{h(str(meta.get('variant', '?')))}» "
                f"→ {belgi}{vaqt}")
    nom = J.tugma_nomi(e)
    mavzu = f" · {h(ho.mavzu)}" if ho.mavzu else ""
    tur = "" if e.event_type == J.BUTTON_CLICK else f" <i>{e.event_type}</i>"
    if e.event_type == J.TEXT_INPUT:
        nom = "matn yozdi"
    return f"{_vaqt(e.event_time)}{fan}{mavzu}\n   «{h(nom)}»{tur}"


def _savol_tartibi(hodisalar: list) -> dict:
    """Test/mavzu boshlanishidan beri javob tartibi (xronologik ro'yxatga)."""
    tartib, n = {}, 0
    for ho in hodisalar:
        if ho.e.event_type in (J.TEST_START, J.TOPIC_OPEN):
            n = 0
        elif ho.e.event_type in J.NATIJA_TURLARI:
            n += 1
            tartib[ho.e.id] = n
    return tartib


def _jufti_bor(hodisalar: list) -> set:
    """Natijasi yozilgan ANSWER_SUBMIT va QUESTION_VIEW — takror ko'rsatilmaydi.

    Javobsiz qolgan QUESTION_VIEW ko'rinadi: o'quvchi savolni ko'rib chiqib ketgan.
    """
    natija = {(x.e.test_id, x.e.session_id) for x in hodisalar if x.e.event_type in J.NATIJA_TURLARI}
    return {x.e.id for x in hodisalar
            if x.e.event_type in (J.ANSWER_SUBMIT, J.QUESTION_VIEW)
            and (x.e.test_id, x.e.session_id) in natija}


@router.callback_query(F.data.regexp(r"^an:u:\d+:f:(b|7|30|a):\d+$"))
async def cb_faoliyat(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, _, davr, sahifa = callback.data.split(":")
    uid, sahifa = int(uid), int(sahifa)
    k = await _karta_ruxsati(callback, session, user, d, uid, "USER_ACTIVITY", akademik=True)
    if k is None:
        return
    await K.audit(session, user, "USER_ACTIVITY_VIEW", uid, meta={"davr": davr})
    hodisalar, jami = await S.faoliyat(session, uid, K.akademik_filtr(d), davr,
                                        sahifa * FAOLIYAT_SAHIFA, FAOLIYAT_SAHIFA)
    yashir = _jufti_bor(hodisalar)
    tartib = await S.savol_tartiblari(session, uid, hodisalar)
    satrlar = [f"🕒 <b>Faoliyat</b> · {_ism(k.user)} · {S.DAVRLAR[davr]}", f"<i>{jami} ta harakat, "
               f"yangisi tepada</i>", ""]
    satrlar += [_hodisa_satri(x, tartib) for x in hodisalar if x.e.id not in yashir]
    if not hodisalar:
        satrlar.append("Bu davrda faoliyat yozilmagan.")
    filtr = [_b(("• " if kod == davr else "") + nom, f"an:u:{uid}:f:{kod}:0")
             for kod, nom in S.DAVRLAR.items()]
    await _ekran(callback, "\n".join(satrlar), _kb([
        filtr[:2], filtr[2:],
        _sahifalar(f"an:u:{uid}:f:{davr}:", sahifa, _sahifa_soni(jami, FAOLIYAT_SAHIFA)),
        _nav(f"an:u:{uid}")]))


@router.callback_query(F.data.regexp(r"^an:u:\d+:y:\d+$"))
async def cb_yol(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, _, sahifa = callback.data.split(":")
    uid, sahifa = int(uid), int(sahifa)
    k = await _karta_ruxsati(callback, session, user, d, uid, "USER_JOURNEY", akademik=True)
    if k is None:
        return
    await K.audit(session, user, "USER_JOURNEY_VIEW", uid)
    sessiya, hodisalar, jami, soni = await S.yol(session, uid, K.akademik_filtr(d), sahifa)
    if sessiya is None:
        await _ekran(callback, f"🧭 <b>User yo'li</b> · {_ism(k.user)}\n\nSessiya hali yozilmagan.",
                     _kb([_nav(f"an:u:{uid}")]))
        return
    yashir = _jufti_bor(hodisalar)
    tartib = _savol_tartibi(hodisalar)
    davom = _davomiylik((sessiya.last_activity_at - sessiya.started_at).total_seconds())
    satrlar = [f"🧭 <b>User yo'li</b> · {_ism(k.user)}",
               f"Sessiya {sahifa + 1}/{jami} · {_sana(sessiya.started_at)} "
               f"{_vaqt(sessiya.started_at)[:5]}–{_vaqt(sessiya.last_activity_at)[:5]} · {davom} · "
               f"{h(sessiya.source)}", ""]
    bolaklar = []
    for ho in hodisalar:
        if ho.e.id in yashir:
            continue
        e = ho.e
        vaqt = _vaqt(e.event_time)[:5]
        if e.event_type in J.NATIJA_TURLARI:
            meta = e.metadata_json or {}
            n = tartib.get(e.id)
            bolaklar.append(f"{vaqt} Savol {n or '#' + str(e.test_id)} → "
                            f"«{h(str(meta.get('variant', '?')))}»")
            bolaklar.append("✅ To'g'ri" if e.event_type == J.ANSWER_CORRECT else "❌ Xato")
        elif e.event_type == J.TEXT_INPUT:
            bolaklar.append(f"{vaqt} (matn yozdi)")
        else:
            nom = J.tugma_nomi(e)
            if e.event_type == J.BOT_START:
                nom = "Start"
            bolaklar.append(f"{vaqt} {h(nom)}")
    satrlar.append("\n↓\n".join(bolaklar) or "—")
    if soni > len(hodisalar):
        satrlar.append(f"\n<i>… yana {soni - len(hodisalar)} ta harakat</i>")
    await _ekran(callback, "\n".join(satrlar), _kb([
        _sahifalar(f"an:u:{uid}:y:", sahifa, jami), _nav(f"an:u:{uid}")]))


# ── testlar ───────────────────────────────────────────────────────

@router.callback_query(F.data.regexp(r"^an:u:\d+:t:\d+$"))
async def cb_testlar(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, _, sahifa = callback.data.split(":")
    uid, sahifa = int(uid), int(sahifa)
    k = await _karta_ruxsati(callback, session, user, d, uid, "USER_TESTS", akademik=True)
    if k is None:
        return
    await K.audit(session, user, "USER_TESTS_VIEW", uid)
    runlar = await S.runlar_ol(session, uid, K.akademik_filtr(d))
    jami_javob = sum(r.n for r in runlar)
    togri = sum(r.togri for r in runlar)
    vaqtlar = [r.vaqt_ortacha for r in runlar if r.vaqt_ortacha is not None]
    tug = sum(1 for r in runlar if r.holat.startswith("✅"))
    tash = sum(1 for r in runlar if r.holat.startswith("🚪"))
    satrlar = [f"🧪 <b>Testlar</b> · {_ism(k.user)}", "",
               f"Jami test: {len(runlar)}",
               f"Tugatilgan: {tug}",
               f"Tashlab chiqilgan: {tash}",
               f"Jurnaldan oldingi: {len(runlar) - tug - tash}",
               f"O'rtacha natija: {round(statistics.mean(r.foiz for r in runlar)) if runlar else 0}%",
               f"Accuracy: {round(100 * togri / jami_javob) if jami_javob else 0}% ({togri}/{jami_javob})",
               f"O'rtacha vaqt: {round(statistics.mean(vaqtlar)) if vaqtlar else '—'} s/savol",
               "", "<b>Oxirgi testlar:</b>"]
    tugmalar = []
    bolak = runlar[sahifa * TEST_SAHIFA:(sahifa + 1) * TEST_SAHIFA]
    for i, r in enumerate(bolak, sahifa * TEST_SAHIFA + 1):
        satrlar.append(f"{i}. {h(r.fan or '—')} · {h(r.mavzu)}\n"
                       f"   {r.togri}/{r.n} · {r.foiz}% · {_sana(r.boshlanish)} · {r.holat}")
        tugmalar.append([_b(f"{i}. {r.togri}/{r.n} · {r.foiz}% · {r.mavzu}"[:60],
                            f"an:r:{uid}:{r.kalit}")])
    if not runlar:
        satrlar.append("Hali test ishlanmagan.")
    satrlar.append("\n<i>Test = bir mavzudagi ketma-ket javoblar; 30 daqiqa tanaffus — yangi test.</i>")
    tugmalar.append(_sahifalar(f"an:u:{uid}:t:", sahifa, _sahifa_soni(len(runlar), TEST_SAHIFA)))
    tugmalar.append(_nav(f"an:u:{uid}"))
    await _ekran(callback, "\n".join(satrlar), _kb(tugmalar))


async def _run_ruxsati(callback, session, user, d, uid: int, kalit: int, bolim: str):
    k = await _karta_ruxsati(callback, session, user, d, uid, bolim, akademik=True)
    if k is None:
        return None
    run = await S.run_top(session, uid, kalit, K.akademik_filtr(d))
    if run is None or not K.fanda_akademik(d, run.fan_id):
        await _rad(callback, session, user, f"an:u:{uid}:t:0", bolim, uid)
        return None
    return k, run


@router.callback_query(F.data.regexp(r"^an:r:\d+:\d+$"))
async def cb_test_detal(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, kalit = callback.data.split(":")
    uid, kalit = int(uid), int(kalit)
    natija = await _run_ruxsati(callback, session, user, d, uid, kalit, "TEST_DETAIL")
    if natija is None:
        return
    k, r = natija
    await K.audit(session, user, "TEST_DETAIL_VIEW", uid, r.fan_id, {"test": kalit})
    matn = (f"🧪 <b>Test</b> · {_ism(k.user)}\n\n"
            f"Fan: {h(r.fan or '—')}\n"
            f"Mavzu: {h(r.mavzu)}\n"
            f"Sana: {_sana(r.boshlanish)}\n"
            f"Boshlanish: {_vaqt(r.boshlanish)}\n"
            f"Tugash: {_vaqt(r.tugash)}\n"
            f"Davomiylik: {_davomiylik((r.tugash - r.boshlanish).total_seconds())}\n"
            f"Holat: {r.holat}\n\n"
            f"Savollar: {r.n}\n"
            f"To'g'ri: {r.togri}\n"
            f"Xato: {r.xato}\n"
            f"Score: <b>{r.foiz}%</b>")
    p = f"an:r:{uid}:{kalit}"
    await _ekran(callback, matn, _kb([
        [_b("❌ Xato savollar", f"{p}:x:0"), _b("✅ To'g'ri savollar", f"{p}:ok:0")],
        [_b("⏱ Vaqt tahlili", f"{p}:v"), _b("📊 Savolma-savol", f"{p}:q:0")],
        _nav(f"an:u:{uid}:t:0")]))


@router.callback_query(F.data.regexp(r"^an:r:\d+:\d+:(q|x|ok):\d+$"))
async def cb_savollar(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, kalit, tur, sahifa = callback.data.split(":")
    uid, kalit, sahifa = int(uid), int(kalit), int(sahifa)
    natija = await _run_ruxsati(callback, session, user, d, uid, kalit, "TEST_QUESTIONS")
    if natija is None:
        return
    k, r = natija
    await K.audit(session, user, "TEST_QUESTIONS_VIEW", uid, r.fan_id, {"test": kalit, "tur": tur})
    savollar = await S.run_savollari(session, r)
    if tur == "x":
        savollar = [x for x in savollar if not x.attempt.is_correct]
        sarlavha = "❌ Xato savollar"
    elif tur == "ok":
        savollar = [x for x in savollar if x.attempt.is_correct]
        sarlavha = "✅ To'g'ri savollar"
    else:
        sarlavha = "📊 Savolma-savol"
    bolak = savollar[sahifa * SAVOL_SAHIFA:(sahifa + 1) * SAVOL_SAHIFA]
    satrlar = [f"{sarlavha} · {h(r.mavzu)}", f"<i>{r.togri}/{r.n} · {r.foiz}%</i>", ""]
    tugmalar, qator = [], []
    for sv in bolak:
        a = sv.attempt
        belgi = "✅" if a.is_correct else "❌"
        vaqt = f"{a.time_seconds} s" if a.time_seconds is not None else "—"
        satrlar.append(f"Q{sv.tartib} {belgi}  User: {h(a.selected_option_id or '—')} · "
                       f"Kalit: {h(sv.test.correct_option_id)} · Vaqt: {vaqt}")
        qator.append(_b(f"Q{sv.tartib} {belgi}", f"an:a:{uid}:{kalit}:{a.id}"))
        if len(qator) == 5:
            tugmalar.append(qator)
            qator = []
    tugmalar.append(qator)
    if not savollar:
        satrlar.append("Bunday savol yo'q.")
    tugmalar.append(_sahifalar(f"an:r:{uid}:{kalit}:{tur}:", sahifa,
                               _sahifa_soni(len(savollar), SAVOL_SAHIFA)))
    tugmalar.append(_nav(f"an:r:{uid}:{kalit}"))
    await _ekran(callback, "\n".join(satrlar), _kb(tugmalar))


@router.callback_query(F.data.regexp(r"^an:r:\d+:\d+:v$"))
async def cb_vaqt(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, kalit, _ = callback.data.split(":")
    uid, kalit = int(uid), int(kalit)
    natija = await _run_ruxsati(callback, session, user, d, uid, kalit, "TEST_TIME")
    if natija is None:
        return
    k, r = natija
    await K.audit(session, user, "TEST_TIME_VIEW", uid, r.fan_id, {"test": kalit})
    savollar = await S.run_savollari(session, r)
    vaqtli = [x for x in savollar if x.attempt.time_seconds is not None]
    if not vaqtli:
        matn = f"⏱ <b>Vaqt tahlili</b> · {h(r.mavzu)}\n\nVaqt yozilmagan."
    else:
        v = [x.attempt.time_seconds for x in vaqtli]
        tv = [x.attempt.time_seconds for x in vaqtli if x.attempt.is_correct]
        xv = [x.attempt.time_seconds for x in vaqtli if not x.attempt.is_correct]
        sekin = sorted(vaqtli, key=lambda x: -x.attempt.time_seconds)[:3]
        matn = (f"⏱ <b>Vaqt tahlili</b> · {h(r.mavzu)}\n\n"
                f"O'rtacha: {round(statistics.mean(v))} s · Mediana: {round(statistics.median(v))} s\n"
                f"Eng tez: {min(v)} s · Eng sekin: {max(v)} s\n"
                f"To'g'ri javoblarda: {round(statistics.mean(tv)) if tv else '—'} s\n"
                f"Xato javoblarda: {round(statistics.mean(xv)) if xv else '—'} s\n\n"
                f"Eng uzoq o'ylangan: " +
                ", ".join(f"Q{x.tartib} ({x.attempt.time_seconds} s {'✅' if x.attempt.is_correct else '❌'})"
                          for x in sekin))
    await _ekran(callback, matn, _kb([_nav(f"an:r:{uid}:{kalit}")]))


@router.callback_query(F.data.regexp(r"^an:a:\d+:\d+:\d+$"))
async def cb_savol(callback: CallbackQuery, session, user: User):
    d = await _doira(callback, session, user)
    if d is None:
        return
    _, _, uid, kalit, aid = callback.data.split(":")
    uid, kalit, aid = int(uid), int(kalit), int(aid)
    natija = await _run_ruxsati(callback, session, user, d, uid, kalit, "QUESTION_DETAIL")
    if natija is None:
        return
    k, r = natija
    sv = next((x for x in await S.run_savollari(session, r) if x.attempt.id == aid), None)
    if sv is None:
        await _rad(callback, session, user, f"an:r:{uid}:{kalit}", "QUESTION_DETAIL", uid)
        return
    await K.audit(session, user, "QUESTION_DETAIL_VIEW", uid, r.fan_id, {"attempt": aid})
    from bot.services.kontent.latex_render import to_unicode_inline

    a, t = sv.attempt, sv.test
    variantlar = []
    for o in t.options or []:
        belgilar = []
        if o.get("id") == a.selected_option_id:
            belgilar.append("← o'quvchi")
        if o.get("id") == t.correct_option_id:
            belgilar.append("✅ kalit")
        variantlar.append(f"<b>{h(str(o.get('id')))})</b> {h(to_unicode_inline(str(o.get('text', ''))))[:160]}"
                          f"{'  ' + ' · '.join(belgilar) if belgilar else ''}")
    savol_matni = h(to_unicode_inline(t.question_text or ""))
    if len(savol_matni) > 900:
        savol_matni = savol_matni[:900] + "…"
    matn = (f"❓ <b>Q{sv.tartib}</b> · {'✅ To' + chr(39) + 'g' + chr(39) + 'ri' if a.is_correct else '❌ Xato'}\n"
            f"Mavzu: {h(sv.mavzu or '—')}\nQism: {h(sv.qism or '—')}\n\n"
            f"{savol_matni}\n\n" + "\n".join(variantlar) +
            f"\n\nUser javobi: <b>{h(a.selected_option_id or '—')}</b> · "
            f"To'g'ri javob: <b>{h(t.correct_option_id)}</b>\n"
            f"Vaqt: {a.time_seconds if a.time_seconds is not None else '—'} s · {_sana_vaqt(a.attempted_at)}"
            f"{' · yechim ko' + chr(39) + 'rilgan' if a.solution_used else ''}\n"
            f"<i>Savol #{t.id}{' · rasmli savol' if getattr(t, 'image_path', None) else ''}</i>")
    await _ekran(callback, matn, _kb([_nav(f"an:r:{uid}:{kalit}:q:0")]))
