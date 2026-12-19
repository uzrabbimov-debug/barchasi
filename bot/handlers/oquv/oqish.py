# -*- coding: utf-8 -*-
"""🧬 O'qish ekranlari — «Bugungi dars», bilim xaritasi, takror, xatolar.

Talab §32: har ekran TUGMALAR bilan ishlasin, oddiy o'quvchi
slash-buyruq yozmasin. Shuning uchun bu yerda faqat bitta buyruq
bor (`/oqish`), qolgani — callback.

Talab §36-44 (zeriktirmaslik) shu ekranlarda ko'rinadi:
  · bir ekran = bitta fikr + bitta harakat;
  · reja doim 15 daqiqaga sig'adi va qancha qolgani ko'rinib turadi;
  · «Bugunga yetarli» HAR JOYDA mavjud va progress saqlanadi;
  · charchoq belgilari topilsa savol oqimi davom etmaydi, format
    almashadi.

MANTIQ BU YERDA YOZILMAYDI. Ekranlar `bot/services/oquv/*` ni
chaqiradi — aynan o'sha funksiyalarni Mini App ham chaqiradi
(`webapp/oquv_api.py`), ya'ni ikki joyda ikki xil progress
bo'lmaydi.
"""
from __future__ import annotations

from html import escape as _h

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import select

from bot.database import MethodType, User
from bot.models_oquv import (HOLAT_BELGISI, XATO_NOMI, AttemptError,
                             StudySession, UserSkillMastery)
from bot.services.oquv import kartochka as K
from bot.services.oquv import mahorat as M
from bot.services.oquv import reja as R
from bot.services.oquv import sessiya as S
from bot.services.oquv.subject import joriy_fan
from bot.services.oquv.xato_tasnifi import INTERVENTION_NOMI

router = Router()

# Reja bandi turi → ekrandagi belgisi
BAND_BELGISI = {
    R.ORGANISH: "🌱",
    R.BOSLIQ: "🎯",
    R.MASHQ: "✍️",
    R.TAKROR: "🔁",
    R.KARTOCHKA: "🃏",
    R.XATO_USTIDA: "📕",
    R.CHALLENGE: "🎓",
}


def _bosh_kb(fan_belgisi: str = "🧬") -> InlineKeyboardMarkup:
    """Bosh ekran.

    «Mavzular» va «MOCK» MAVJUD oqimlarga (`jrn:blocks`, `ai:mock`)
    yuboradi — ular uchun yangi ekran yozilmaydi, aks holda bitta
    ish ikki joyda turib, biri eskirib qolardi.
    """
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Bugungi dars", callback_data="oq:dars")],
        [InlineKeyboardButton(text="📚 Mavzular", callback_data="jrn:blocks"),
         InlineKeyboardButton(text="🧠 Bilim xaritasi", callback_data="oq:xarita")],
        [InlineKeyboardButton(text="🔁 Takrorlash", callback_data="oq:takror"),
         InlineKeyboardButton(text="📕 Xatolar", callback_data="oq:xatolar")],
        [InlineKeyboardButton(text="🎓 MOCK", callback_data="ai:mock")],
    ])


def _orqaga_kb(*qoshimcha) -> InlineKeyboardMarkup:
    qatorlar = [list(q) for q in qoshimcha if q]
    qatorlar.append([InlineKeyboardButton(text="◀️ Orqaga", callback_data="oq:bosh")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def _fan(session, user: User):
    return await joriy_fan(session, user)


# ─────────────────────────── bosh ekran ───────────────────────────


async def _bosh_matn(session, user: User, fan) -> str:
    x = await M.xarita(session, user, fan.id)
    if not x.jami:
        # Kontent hali kiritilmagan fan. O'quvchini bo'sh ekranga
        # olib borishdan ko'ra ROSTINI aytish yaxshiroq.
        return (f"{fan.icon} <b>{_h(fan.name_uz_lat)}</b>\n\n"
                "Bu fan bo'yicha materiallar hali tayyorlanmoqda.")
    return (
        f"{fan.icon} <b>{_h(fan.name_uz_lat)}</b>\n\n"
        f"Sizning holatingiz:\n"
        f"<b>{x.umumiy_foiz}%</b> o'zlashtirilgan\n\n"
        f"🟢 {x.ozlashtirgan}  🟡 {x.qisman}  🔴 {x.bilmaydi}  ⚪ {x.tekshirilmagan}"
    )


@router.message(Command("oqish"))
async def cmd_oqish(message: Message, session, user: User):
    fan = await _fan(session, user)
    if fan is None:
        await message.answer("Avval fan tanlang.")
        return
    await message.answer(await _bosh_matn(session, user, fan),
                         reply_markup=_bosh_kb(fan.icon))


@router.callback_query(F.data == "oq:bosh")
async def cb_bosh(callback: CallbackQuery, session, user: User):
    fan = await _fan(session, user)
    await callback.message.edit_text(
        await _bosh_matn(session, user, fan), reply_markup=_bosh_kb(fan.icon))
    await callback.answer()


# ─────────────────────────── bugungi dars ───────────────────────────


@router.callback_query(F.data == "oq:dars")
async def cb_dars(callback: CallbackQuery, session, user: User):
    """«Bugungi reja» — nima qilinishi va qancha vaqt olishi."""
    fan = await _fan(session, user)
    r = await R.tuz(session, user, fan.id)

    if r.bosh:
        await callback.message.edit_text(
            f"{fan.icon} <b>Bugungi dars</b>\n\n"
            "Hozircha reja tuzib bo'lmadi — bu fanda materiallar "
            "hali to'liq emas.\n\n"
            "Bilim xaritasini ko'rib turishingiz mumkin.",
            reply_markup=_orqaga_kb(
                [InlineKeyboardButton(text="🧠 Bilim xaritasi",
                                      callback_data="oq:xarita")]))
        await callback.answer()
        return

    satrlar = [f"{fan.icon} <b>Bugun · {r.daqiqa} daqiqa</b>", ""]
    for i, b in enumerate(r.bandlar, 1):
        belgi = BAND_BELGISI.get(b.kind, "•")
        nom = _h(b.nomi or b.kind)
        satrlar.append(f"{i}. {belgi} {nom} — {b.daqiqa} min")
        if b.sabab:
            satrlar.append(f"    <i>{_h(b.sabab)}</i>")

    if r.biladi:
        satrlar += ["", "✅ Siz allaqachon bilasiz: " +
                    _h(", ".join(r.biladi[:3]))]

    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="🚀 BOSHLASH",
                                  callback_data="oq:boshla")],
            [InlineKeyboardButton(text="🎯 Zaif joyim",
                                  callback_data="oq:zaif"),
             InlineKeyboardButton(text="🔁 Takrorlash",
                                  callback_data="oq:takror")]))
    await callback.answer()


@router.callback_query(F.data == "oq:boshla")
async def cb_boshla(callback: CallbackQuery, session, user: User):
    """Sessiyani ochadi va birinchi bandga o'tadi."""
    fan = await _fan(session, user)
    r = await R.tuz(session, user, fan.id)
    ss = await S.boshla(session, user, fan.id, reja=r)
    await session.commit()

    await callback.message.edit_text(
        f"{fan.icon} <b>Dars boshlandi</b>\n\n"
        f"Reja: {len(r.bandlar)} qadam · {r.daqiqa} daqiqa\n\n"
        "Har 5 savolda qisqa natija ko'rasiz. Xohlagan paytda "
        "«Bugunga yetarli» bilan chiqishingiz mumkin — progress "
        "saqlanadi.",
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="▶️ Davom etish",
                                  callback_data="oq:qadam")],
            [InlineKeyboardButton(text="✅ Bugunga yetarli",
                                  callback_data="oq:yakun")]))
    await callback.answer()


@router.callback_query(F.data == "oq:yakun")
async def cb_yakun(callback: CallbackQuery, session, user: User):
    """«Bugunga yetarli» — sessiyani yopadi va natijani ko'rsatadi."""
    fan = await _fan(session, user)
    ochiq = (await session.execute(
        select(StudySession).where(
            StudySession.user_id == user.id,
            StudySession.subject_id == fan.id,
            StudySession.holat == "ochiq",
        ).order_by(StudySession.id.desc()).limit(1)
    )).scalars().first()

    if ochiq is None:
        await callback.answer("Ochiq sessiya yo'q", show_alert=True)
        return

    y = await S.yakunla(session, user, ochiq)
    await session.commit()

    osish = ""
    if y.osish:
        osish = (f"\n{_h(fan.name_uz_lat)} "
                 f"{y.boshlangich_foiz}% → {y.yakuniy_foiz}%")

    await callback.message.edit_text(
        "✅ <b>BUGUNGI DARS TUGADI</b>\n\n"
        f"{y.daqiqa} daqiqa\n"
        f"{y.togri_soni}/{y.savol_soni} to'g'ri\n"
        f"{y.yangi_mahorat} ta yangi mahorat"
        f"{osish}",
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="➕ Yana 5 daqiqa",
                                  callback_data="oq:boshla")]))
    await callback.answer()


# ─────────────────────────── bilim xaritasi ───────────────────────────


@router.callback_query(F.data == "oq:xarita")
async def cb_xarita(callback: CallbackQuery, session, user: User):
    fan = await _fan(session, user)
    x = await M.xarita(session, user, fan.id)

    if not x.jami:
        await callback.answer("Bu fanda materiallar hali yo'q",
                              show_alert=True)
        return

    satrlar = [
        f"{fan.icon} <b>{_h(fan.name_uz_lat.upper())}</b>", "",
        f"Umumiy tayyorgarlik: <b>{x.umumiy_foiz}%</b>", "",
        f"🟢 O'zlashtirilgan: {x.ozlashtirgan} mahorat",
        f"🟡 Mustahkamlash: {x.qisman} mahorat",
        f"🔴 O'rganish kerak: {x.bilmaydi} mahorat",
        f"⚪ Tekshirilmagan: {x.tekshirilmagan} mahorat", "",
        "<b>Bo'limlar:</b>",
    ]
    for b in x.bolimlar:
        satrlar.append(f"{_h(b.nom)} — {b.foiz}%")

    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="🎯 Zaif joyim",
                                  callback_data="oq:zaif")]))
    await callback.answer()


@router.callback_query(F.data == "oq:zaif")
async def cb_zaif(callback: CallbackQuery, session, user: User):
    """Eng zaif mahoratlar ro'yxati — aniq nima o'rganish kerakligi."""
    fan = await _fan(session, user)
    rows = (await session.execute(
        select(UserSkillMastery, MethodType)
        .join(MethodType, MethodType.id == UserSkillMastery.skill_id)
        .where(UserSkillMastery.user_id == user.id,
               UserSkillMastery.subject_id == fan.id)
        .order_by(UserSkillMastery.mastery_score)
        .limit(10)
    )).all()

    if not rows:
        await callback.answer("Hali tekshirilmagan — darsni boshlang",
                              show_alert=True)
        return

    satrlar = ["🎯 <b>Eng zaif joylaringiz</b>", ""]
    for h, m in rows:
        satrlar.append(
            f"{HOLAT_BELGISI.get(h.state, '⚪')} {_h(m.name)} — "
            f"{int(h.mastery_score)}%")

    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="🚀 Shulardan boshlash",
                                  callback_data="oq:boshla")]))
    await callback.answer()


# ─────────────────────────── takror ───────────────────────────


@router.callback_query(F.data == "oq:takror")
async def cb_takror(callback: CallbackQuery, session, user: User):
    """Muddati kelgan mahoratlar va kartochkalar."""
    from datetime import datetime

    fan = await _fan(session, user)
    muddati = (await session.execute(
        select(UserSkillMastery, MethodType)
        .join(MethodType, MethodType.id == UserSkillMastery.skill_id)
        .where(UserSkillMastery.user_id == user.id,
               UserSkillMastery.subject_id == fan.id,
               UserSkillMastery.next_review_at.is_not(None),
               UserSkillMastery.next_review_at <= datetime.utcnow())
        .order_by(UserSkillMastery.next_review_at)
        .limit(10)
    )).all()

    kartochkalar = await K.navbat(session, user, fan.id)

    if not muddati and not kartochkalar:
        await callback.message.edit_text(
            "🔁 <b>Takrorlash</b>\n\n"
            "Hozircha takror muddati kelgan mavzu yo'q.\n"
            "Bu yaxshi belgi — hammasi jadval bo'yicha ketyapti.",
            reply_markup=_orqaga_kb())
        await callback.answer()
        return

    satrlar = ["🔁 <b>Takrorlash</b>", ""]
    if muddati:
        satrlar.append(f"Muddati kelgan mahoratlar: {len(muddati)}")
        for h, m in muddati[:5]:
            satrlar.append(f"  {HOLAT_BELGISI.get(h.state, '⚪')} {_h(m.name)}")
    if kartochkalar:
        satrlar += ["", f"🃏 Kartochkalar: {len(kartochkalar)} ta"]

    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="▶️ Takrorni boshlash",
                                  callback_data="oq:boshla")]))
    await callback.answer()


# ─────────────────────────── xatolar ───────────────────────────


@router.callback_query(F.data == "oq:xatolar")
async def cb_xatolar(callback: CallbackQuery, session, user: User):
    """Xato daftari — TOIFASI va keyingi harakati bilan."""
    fan = await _fan(session, user)
    rows = (await session.execute(
        select(AttemptError)
        .where(AttemptError.user_id == user.id,
               AttemptError.subject_id == fan.id,
               AttemptError.bajarildi == False)  # noqa: E712
        .order_by(AttemptError.created_at.desc()).limit(10)
    )).scalars().all()

    if not rows:
        await callback.message.edit_text(
            "📕 <b>Xatolar</b>\n\nUstida ishlanmagan xato yo'q.",
            reply_markup=_orqaga_kb())
        await callback.answer()
        return

    nomlar = {}
    sids = [r.skill_id for r in rows if r.skill_id]
    if sids:
        nomlar = {
            m.id: m.name for m in (await session.execute(
                select(MethodType).where(MethodType.id.in_(sids))
            )).scalars().all()
        }

    # Toifa bo'yicha guruhlaymiz: o'quvchi «10 ta xato» emas,
    # «terminlarni aralashtiryapman» degan xulosani ko'rsin.
    guruh: dict[str, int] = {}
    for r in rows:
        guruh[r.category] = guruh.get(r.category, 0) + 1

    satrlar = ["📕 <b>Xatolar tahlili</b>", ""]
    for toifa, soni in sorted(guruh.items(), key=lambda kv: -kv[1]):
        satrlar.append(f"• {_h(XATO_NOMI.get(toifa, toifa))} — {soni} ta")

    satrlar += ["", "<b>Tavsiya:</b>"]
    korilgan = set()
    for r in rows:
        if r.intervention in korilgan:
            continue
        korilgan.add(r.intervention)
        nom = nomlar.get(r.skill_id, "")
        harakat = INTERVENTION_NOMI.get(r.intervention, r.intervention or "")
        satrlar.append(f"{harakat}" + (f" — {_h(nom)}" if nom else ""))
        if len(korilgan) >= 3:
            break

    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="▶️ Xatolar ustida ishlash",
                                  callback_data="oq:boshla")]))
    await callback.answer()


# ═════════════════════════ savol oqimi ═════════════════════════
#
# Talab §38-41: sessiya mikro bo'laklarga bo'linadi, har 5 savolda
# mini natija chiqadi, charchoq belgilari topilsa oqim DAVOM
# ETTIRILMAYDI — format almashadi.
#
# Savol yozish `record_attempt` orqali ketadi (yagona nuqta): shu
# tufayli o'quvchi rejimi himoyasi, ZehnCoin, streak, mahorat
# holati va xato tasnifi bu yerda QAYTA yozilmaydi.


def _javob_kb(test_id: int, options: list) -> InlineKeyboardMarkup:
    """Variantlar + «Bilmayman».

    «🤷 Bilmayman» ATAYLAB bor (§40): usiz o'quvchi tasodifiy
    variant bosadi va tizim buni «xato javob» deb o'qiydi —
    aslida bu bilim bo'shlig'i haqidagi ANIQROQ signal.
    """
    qatorlar, qator = [], []
    for o in options or []:
        qator.append(InlineKeyboardButton(
            text=str(o.get("id", "?")),
            callback_data=f"oq:j:{test_id}:{o.get('id')}"))
        if len(qator) == 4:
            qatorlar.append(qator)
            qator = []
    if qator:
        qatorlar.append(qator)
    qatorlar.append([InlineKeyboardButton(
        text="🤷 Bilmayman", callback_data=f"oq:j:{test_id}:?")])
    qatorlar.append([InlineKeyboardButton(
        text="✅ Bugunga yetarli", callback_data="oq:yakun")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def _ochiq_sessiya(session, user: User, subject_id: int):
    return (await session.execute(
        select(StudySession).where(
            StudySession.user_id == user.id,
            StudySession.subject_id == subject_id,
            StudySession.holat == "ochiq",
        ).order_by(StudySession.id.desc()).limit(1)
    )).scalars().first()


@router.callback_query(F.data == "oq:qadam")
async def cb_qadam(callback: CallbackQuery, session, user: User):
    """Keyingi savolni beradi — yoki charchoq bo'lsa formatni almashtiradi."""
    from bot.services.oquv import savol_tanlash
    from bot.services.oquv.sozlama import sozlama

    fan = await _fan(session, user)
    ss = await _ochiq_sessiya(session, user, fan.id)
    if ss is None:
        await callback.answer("Sessiya yopilgan — qaytadan boshlang",
                              show_alert=True)
        return

    s = await sozlama(session, fan.id)
    n = S.nafas(ss, s)

    # Charchoq: savol berishni DAVOM ETTIRMAYMIZ. Bitta taklif —
    # popup ko'paytirilmaydi (§41).
    if n.charchoq:
        await callback.message.edit_text(
            f"😌 {_h(n.xabar)}\n\nNima qilamiz?",
            reply_markup=_orqaga_kb(
                [InlineKeyboardButton(text="🃏 Kartochkalar",
                                      callback_data="oq:takror")],
                [InlineKeyboardButton(text="▶️ Baribir davom etaman",
                                      callback_data="oq:davom")],
                [InlineKeyboardButton(text="✅ Bugunga yetarli",
                                      callback_data="oq:yakun")]))
        await callback.answer()
        return

    await _savol_yubor(callback, session, user, fan, ss)


@router.callback_query(F.data == "oq:davom")
async def cb_davom(callback: CallbackQuery, session, user: User):
    """«Baribir davom etaman» — charchoq hisoblagichini nolga tushiradi.

    Aks holda o'quvchi har savoldan keyin yana o'sha taklifni
    ko'rar va bu bezovta qilardi.
    """
    fan = await _fan(session, user)
    ss = await _ochiq_sessiya(session, user, fan.id)
    if ss is None:
        await callback.answer("Sessiya yopilgan", show_alert=True)
        return
    ss.ketma_ket_xato = 0
    ss.bir_xil_ketma_ket = 0
    ss.started_at = ss.started_at  # vaqt hisoblagichi o'zgarmaydi
    await session.commit()
    await _savol_yubor(callback, session, user, fan, ss)


async def _savol_yubor(callback: CallbackQuery, session, user: User, fan, ss):
    """Bitta savolni ekranga chiqaradi."""
    from bot.services.oquv import savol_tanlash

    testlar = await savol_tanlash.tanla(
        session, user, fan.id, soni=1,
        oxirgi_kompetensiya=ss.oxirgi_kompetensiya,
    )
    if not testlar:
        await callback.message.edit_text(
            "Bu fanda hozircha mos savol topilmadi.\n"
            "Materiallar to'ldirilgach dars davom etadi.",
            reply_markup=_orqaga_kb(
                [InlineKeyboardButton(text="✅ Sessiyani yakunlash",
                                      callback_data="oq:yakun")]))
        await callback.answer()
        return

    t = testlar[0]
    await callback.message.edit_text(
        f"<b>Savol {ss.savol_soni + 1}</b>\n\n{_h(t.question_text)}\n\n"
        + "\n".join(f"<b>{_h(str(o.get('id')))}</b>) {_h(str(o.get('text')))}"
                    for o in (t.options or [])),
        reply_markup=_javob_kb(t.id, t.options))
    await callback.answer()


@router.callback_query(F.data.startswith("oq:j:"))
async def cb_javob(callback: CallbackQuery, session, user: User):
    """Javobni yozadi va qisqa fikr qaytaradi."""
    from bot.database import Test
    from bot.services.oquv.sozlama import sozlama
    from bot.services.oquv.test_engine import record_attempt

    try:
        _, _, test_id, tanlov = callback.data.split(":", 3)
        test_id = int(test_id)
    except (ValueError, TypeError):
        await callback.answer("Savol topilmadi", show_alert=True)
        return

    t = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if t is None:
        await callback.answer("Savol topilmadi", show_alert=True)
        return

    fan = await _fan(session, user)
    ss = await _ochiq_sessiya(session, user, fan.id)

    # «Bilmayman» — hech qanday variantga to'g'ri kelmaydigan
    # qiymat yuboriladi, ya'ni javob xato deb yoziladi. Lekin bu
    # tasodifiy tanlov emas: xato tasnifi uni bilim bo'shlig'i deb
    # o'qiydi (`bilmayman` bayrog'i orqali).
    bilmayman = (tanlov == "?")
    togri, _xp = await record_attempt(
        session, user, t,
        selected_option_id="" if bilmayman else tanlov,
        time_seconds=0,
    )

    if ss is not None:
        await session.refresh(ss)

    javob = "✅ To'g'ri" if togri else (
        "🤷 Bilmaslik ham javob — endi o'rganamiz"
        if bilmayman else f"❌ Xato. To'g'ri javob: {_h(t.correct_option_id)}")
    izoh = f"\n\n<i>{_h(t.explanation)}</i>" if t.explanation and not togri else ""

    matn = f"{javob}{izoh}"

    # Milestone: har 5 savolda qisqa natija (§38)
    if ss is not None:
        s = await sozlama(session, fan.id)
        n = S.nafas(ss, s)
        if n.milestone:
            matn += f"\n\n📊 <b>{_h(n.xabar)}</b>"

    await callback.message.edit_text(
        matn,
        reply_markup=_orqaga_kb(
            [InlineKeyboardButton(text="▶️ Keyingi savol",
                                  callback_data="oq:qadam")],
            [InlineKeyboardButton(text="✅ Bugunga yetarli",
                                  callback_data="oq:yakun")]))
    await callback.answer()
