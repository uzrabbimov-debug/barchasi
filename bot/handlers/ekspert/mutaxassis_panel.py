# -*- coding: utf-8 -*-
"""🔬 Mutaxassis paneli va TEST NAZORATI.

MUAMMO. Mutaxassis paneli ilgari `/matritsa` buyrug'iga osilgan edi
va uning ishi faqat tahlil bilan chegaralangandi. Savol nazorati esa
umuman yo'q edi: savolda xato bo'lsa (javob kaliti noto'g'ri, rasm
tushmagan, mavzu adashgan) uni o'quvchi topib, shikoyat qilardi va
xato bazada qolib ketaverardi.

ENDI panel sodda va ikki ishga bo'lingan:

    [ 👥 O'quvchilar ]  [ 📝 Test nazorati ]
    [ 📊 Tahlil ]       [ 📚 Kontent ]
    [ 👤 O'quvchi rejimi ]

TEST NAZORATI. Savollar to'rt qatorga bo'linadi:

    ⏳ Tekshirilmagan   — `review_status` bo'sh
    ⚠️ Shubhali        — ko'p urinilgan, lekin to'g'ri yechish
                          foizi juda past. Odatda savolning O'ZIDA
                          xato bo'ladi: javob kaliti noto'g'ri yoki
                          shart tushunarsiz.
    🚨 Shikoyat        — «tuzatish kerak» deb belgilangan
    ✅ Tekshirilgan     — tasdiqlangan

Har qaror `test_reviews` ga TARIX sifatida yoziladi (kim, qachon,
nima uchun), `tests.review_status` esa oxirgi holatni ushlab turadi.

FAN CHEGARASI. Mutaxassis faqat o'z fanining savollarini ko'radi:
so'rov `topics.subject_id` bo'yicha suziladi va callback ham
qaytadan tekshiriladi — eski xabardagi tugma keyin ham bosiladi.
"""
from __future__ import annotations

import logging
from html import escape as _h
from typing import Optional

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import func, or_, select

from bot.database import Subject, Test, Topic, User
from bot.models_sotuv import (EXPERT, SABABLAR, SABAB_NOMLARI, TASDIQ,
                              TUZATISH, XATO, TestReview)
from bot.services.sotuv import huquq as H
from bot.states import SavolNazorati

log = logging.getLogger(__name__)
router = Router()

ORQAGA = InlineKeyboardButton(text="◀️ Orqaga", callback_data="mp:bosh")

# «Shubhali» chegarasi: shuncha urinishdan keyin to'g'ri javob
# foizi shundan past bo'lsa, savolning o'zida xato bo'lishi mumkin.
# 8 ta urinish — tasodifni kesish uchun eng kam son; 25% esa to'rt
# variantli savolda tavakkaldan ham past natija.
SHUBHA_URINISH = 8
SHUBHA_FOIZ = 0.25


# ─────────────────────────── yordamchi ───────────────────────────

async def _fanlari(session, user: User) -> Optional[set[int]]:
    h = await H.yukla(session, user)
    if h.bosh_admin:
        return None
    return h.fanlari("can_review_tests")


async def _huquqmi(session, user: User, subject_id: Optional[int] = None) -> bool:
    h = await H.yukla(session, user)
    return h.qila_oladimi("can_view_students", subject_id) or \
        h.qila_oladimi("can_review_tests", subject_id)


async def _joriy_fan(session, user: User, state: FSMContext) -> Optional[int]:
    data = await state.get_data()
    tanlangan = data.get("mp_fan")
    ruxsat = await _fanlari(session, user)
    if tanlangan and (ruxsat is None or int(tanlangan) in ruxsat):
        return int(tanlangan)
    if ruxsat is not None and len(ruxsat) == 1:
        return next(iter(ruxsat))
    joriy = getattr(user, "current_subject_id", None)
    if joriy and (ruxsat is None or int(joriy) in ruxsat):
        return int(joriy)
    return sorted(ruxsat)[0] if ruxsat else None


async def _fan_nomi(session, fan_id: Optional[int]) -> str:
    if not fan_id:
        return "fan tanlanmagan"
    s = (await session.execute(
        select(Subject).where(Subject.id == int(fan_id)))).scalar_one_or_none()
    return f"{s.icon} {s.name_uz_lat}" if s else f"fan #{fan_id}"


# ─────────────────────────── bosh ekran ───────────────────────────

async def mutaxassis_paneli(nishon, session, user: User, state: FSMContext,
                            tahrir: bool = False) -> None:
    fan_id = await _joriy_fan(session, user, state)
    ruxsat = await _fanlari(session, user)
    kop_fan = ruxsat is None or len(ruxsat) > 1

    matn = ("🔬 <b>UZZEHN · MUTAXASSIS</b>\n\n"
            f"Fan: <b>{_h(await _fan_nomi(session, fan_id))}</b>"
            + (" ▼" if kop_fan else ""))

    qatorlar = [
        [InlineKeyboardButton(text="👥 O'quvchilar", callback_data="mp:oquvchilar"),
         InlineKeyboardButton(text="📝 Test nazorati", callback_data="mp:nazorat")],
        [InlineKeyboardButton(text="📊 Tahlil", callback_data="mp:tahlil"),
         InlineKeyboardButton(text="📚 Kontent", callback_data="mp:kontent")],
        [InlineKeyboardButton(text="📌 Kunlik topshiriq", callback_data="kt:bosh")],
        [InlineKeyboardButton(text="🧠 Mahorat kesimi", callback_data="mp:mahorat")],
        [InlineKeyboardButton(text="👤 O'quvchi rejimi", callback_data="rejim:oquvchi")],
    ]
    if kop_fan:
        qatorlar.append([InlineKeyboardButton(text="🔄 Fanni almashtirish",
                                              callback_data="mp:fan")])
    qatorlar.append([InlineKeyboardButton(text="🔄 Rejimni almashtirish",
                                          callback_data="rejim:tanla")])

    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)


@router.callback_query(F.data == "mp:bosh")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(None)
    await callback.answer()
    await mutaxassis_paneli(callback.message, session, user, state, tahrir=True)


@router.callback_query(F.data == "mp:fan")
async def cb_fan(callback: CallbackQuery, state: FSMContext, session, user: User):
    ruxsat = await _fanlari(session, user)
    fanlar = await H.fan_nomlari(session, ruxsat)
    await callback.answer()
    await callback.message.edit_text(
        "📚 <b>Qaysi fan?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"mp:fanset:{sid}")]
            for sid, nom in fanlar] + [[ORQAGA]]))


@router.callback_query(F.data.startswith("mp:fanset:"))
async def cb_fanset(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = int(callback.data.split(":")[2])
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    await state.update_data(mp_fan=fan_id)
    await callback.answer()
    await mutaxassis_paneli(callback.message, session, user, state, tahrir=True)


# ── mavjud ekranlarga ko'prik ──
#
# Tahlil, o'quvchilar va kontent ekranlari allaqachon bor va
# ishlaydi. Ularni qayta yozish yangi xato manbai bo'lardi —
# panel shunchaki o'shalarga yo'naltiradi.

@router.callback_query(F.data == "mp:tahlil")
async def cb_tahlil(callback: CallbackQuery, session, user: User):
    from bot.handlers.admin.matritsa_admin import _fan, _tugmalar
    _, fan_nomi = await _fan(session, user)
    await callback.answer()
    await callback.message.answer(
        f"📊 <b>Tahlil</b> · {_h(fan_nomi)}\n\n"
        "• <b>Kim oqsayapti</b> — o'quvchi va uning zaif mavzusi\n"
        "• <b>Zaif savollar</b> — ko'pchilik yiqilayotgan savollar\n"
        "• <b>Usul kesimi</b> — qaysi yechish usuli qiynayapti",
        reply_markup=_tugmalar())


@router.callback_query(F.data == "mp:oquvchilar")
async def cb_oquvchilar(callback: CallbackQuery, session, user: User):
    from bot.handlers.admin.matritsa_admin import cb_oqsayotganlar
    await cb_oqsayotganlar(callback, session, user)


@router.callback_query(F.data == "mp:kontent")
async def cb_kontent(callback: CallbackQuery, session, user: User):
    from bot.handlers.ekspert.expert_panel import _blocks_view
    from bot.services import rollar as _rl
    await callback.answer()
    text, kb = await _blocks_view(session, _rl.faol_fan(user))
    await callback.message.answer(text, reply_markup=kb)


# ═══════════════════════ TEST NAZORATI ═══════════════════════

QATORLAR = (
    ("kutilmoqda", "⏳ Tekshirilmagan"),
    ("shubhali", "⚠️ Shubhali"),
    ("shikoyat", "🚨 Shikoyat tushgan"),
    ("tekshirilgan", "✅ Tekshirilgan"),
)


def _nazorat_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=nom, callback_data=f"mp:q:{kod}")]
        for kod, nom in QATORLAR
    ] + [
        [InlineKeyboardButton(text="🔍 Savol qidirish", callback_data="mp:qidir")],
        [ORQAGA],
    ])


@router.callback_query(F.data == "mp:nazorat")
async def cb_nazorat(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = await _joriy_fan(session, user, state)
    h = await H.yukla(session, user)
    if not h.qila_oladimi("can_review_tests", fan_id):
        await callback.answer("Test nazorati sizda yo'q", show_alert=True)
        return

    sanoq = await _sanoq(session, fan_id)
    await callback.answer()
    await callback.message.edit_text(
        f"📝 <b>Test nazorati</b> · {_h(await _fan_nomi(session, fan_id))}\n\n"
        f"⏳ Tekshirilmagan: <b>{sanoq['kutilmoqda']}</b>\n"
        f"⚠️ Shubhali: <b>{sanoq['shubhali']}</b>\n"
        f"🚨 Shikoyat: <b>{sanoq['shikoyat']}</b>\n"
        f"✅ Tekshirilgan: <b>{sanoq['tekshirilgan']}</b>",
        reply_markup=_nazorat_kb())


def _qator_sharti(kod: str):
    """Qatorni ajratuvchi SQL sharti."""
    if kod == "kutilmoqda":
        return Test.review_status.is_(None)
    if kod == "tekshirilgan":
        return Test.review_status == TASDIQ
    if kod == "shikoyat":
        return Test.review_status.in_((TUZATISH, XATO))
    # Shubhali: ko'p urinilgan, lekin deyarli hech kim yecha
    # olmagan. Tasdiqlangani bu ro'yxatga tushmaydi — mutaxassis
    # uni allaqachon ko'rgan va statistika savolning qiyinligidan
    # bo'lishi mumkin.
    return (
        (Test.total_attempts >= SHUBHA_URINISH)
        & (Test.correct_attempts < Test.total_attempts * SHUBHA_FOIZ)
        & or_(Test.review_status.is_(None), Test.review_status != TASDIQ)
    )


def _fan_sorovi(fan_id: Optional[int]):
    so = select(Test).join(Topic, Topic.id == Test.topic_id)
    if fan_id:
        so = so.where(Topic.subject_id == int(fan_id))
    return so


async def _sanoq(session, fan_id: Optional[int]) -> dict[str, int]:
    natija = {}
    for kod, _nom in QATORLAR:
        so = (select(func.count(Test.id))
              .select_from(Test).join(Topic, Topic.id == Test.topic_id)
              .where(_qator_sharti(kod)))
        if fan_id:
            so = so.where(Topic.subject_id == int(fan_id))
        natija[kod] = (await session.execute(so)).scalar() or 0
    return natija


@router.callback_query(F.data.startswith("mp:q:"))
async def cb_qator(callback: CallbackQuery, state: FSMContext, session, user: User):
    kod = callback.data.split(":")[2]
    fan_id = await _joriy_fan(session, user, state)
    h = await H.yukla(session, user)
    if not h.qila_oladimi("can_review_tests", fan_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    test = (await session.execute(
        _fan_sorovi(fan_id).where(_qator_sharti(kod)).order_by(Test.id).limit(1)
    )).scalars().first()

    await callback.answer()
    if test is None:
        nom = dict(QATORLAR).get(kod, kod)
        await callback.message.edit_text(
            f"{nom}\n\n<i>Bo'sh — bu qatorda savol yo'q.</i>",
            reply_markup=_nazorat_kb())
        return
    await _savolni_korsat(callback.message, session, test, kod, tahrir=True)


async def _savolni_korsat(nishon, session, test: Test, qator: str,
                          tahrir: bool = False) -> None:
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()

    variantlar = ""
    for v in (test.options or []):
        belgi = "✅" if v.get("id") == test.correct_option_id else "  "
        variantlar += f"{belgi} <b>{_h(str(v.get('id')))}</b>) {_h(str(v.get('text')))}\n"
    if test.answer_kind == "ochiq":
        variantlar = f"✅ Javob: <code>{_h(test.open_answer or '—')}</code>\n"

    foiz = (round(test.correct_attempts * 100 / test.total_attempts)
            if test.total_attempts else None)
    stat = (f"📊 {test.total_attempts} urinish · {foiz}% to'g'ri"
            if foiz is not None else "📊 hali ishlanmagan")

    holat = {TASDIQ: "✅ tasdiqlangan", TUZATISH: "✏️ tuzatish kerak",
             XATO: "🚫 xato"}.get(test.review_status or "", "⏳ tekshirilmagan")
    sabab = (f" · {SABAB_NOMLARI.get(test.review_reason, test.review_reason)}"
             if test.review_reason else "")

    matn = (
        f"🧪 <b>Savol #{test.id}</b>\n"
        f"🏷 {_h(mavzu.title if mavzu else '—')}\n"
        f"{stat} · {holat}{sabab}\n\n"
        f"{_h(test.question_text or '')[:1500]}\n\n"
        f"{variantlar}"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash",
                              callback_data=f"mp:v:{TASDIQ}:{test.id}:{qator}")],
        [InlineKeyboardButton(text="✏️ Tuzatish kerak",
                              callback_data=f"mp:sabab:{test.id}:{qator}")],
        [InlineKeyboardButton(text="🚫 Xato",
                              callback_data=f"mp:v:{XATO}:{test.id}:{qator}")],
        [InlineKeyboardButton(text="👤 O'quvchi kabi ko'rish",
                              callback_data=f"mp:kor:{test.id}")],
        [InlineKeyboardButton(text="⏭ Keyingisi", callback_data=f"mp:q:{qator}"),
         InlineKeyboardButton(text="◀️ Nazorat", callback_data="mp:nazorat")],
    ])
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)


@router.callback_query(F.data.startswith("mp:sabab:"))
async def cb_sabab(callback: CallbackQuery, session, user: User):
    _, _, test_id, qator = callback.data.split(":")
    qatorlar = [[InlineKeyboardButton(
        text=nom, callback_data=f"mp:v:{TUZATISH}:{test_id}:{qator}:{kod}")]
        for kod, nom in SABABLAR]
    qatorlar.append([InlineKeyboardButton(text="◀️ Orqaga",
                                          callback_data=f"mp:q:{qator}")])
    await callback.answer()
    await callback.message.edit_text(
        "✏️ <b>Nimani tuzatish kerak?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(F.data.startswith("mp:v:"))
async def cb_qaror(callback: CallbackQuery, state: FSMContext, session, user: User):
    bolaklar = callback.data.split(":")
    qaror, test_id, qator = bolaklar[2], int(bolaklar[3]), bolaklar[4]
    sabab = bolaklar[5] if len(bolaklar) > 5 else None

    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if test is None:
        await callback.answer("Savol topilmadi", show_alert=True)
        return

    # Fan chegarasi QAYTA tekshiriladi: tugmani yashirish yetarli
    # emas, eski xabardagi tugma keyin ham bosiladi.
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()
    fan_id = mavzu.subject_id if mavzu else None
    h = await H.yukla(session, user)
    if not h.qila_oladimi("can_review_tests", fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return

    from datetime import datetime

    test.review_status = qaror
    test.review_reason = sabab
    test.reviewed_at = datetime.utcnow()
    test.reviewed_by = user.id
    session.add(TestReview(test_id=test.id, subject_id=fan_id,
                           reviewer_id=user.id, verdict=qaror, reason=sabab))
    try:
        await session.commit()
    except Exception:
        await session.rollback()
        log.exception("Nazorat qarori saqlanmadi")
        await callback.answer("❌ Saqlanmadi", show_alert=True)
        return

    nom = {TASDIQ: "✅ Tasdiqlandi", TUZATISH: "✏️ Tuzatishga qo'yildi",
           XATO: "🚫 Xato deb belgilandi"}.get(qaror, qaror)
    await callback.answer(nom)

    # Darrov keyingi savolga o'tamiz — nazorat oqim bo'lib ketsin.
    keyingi = (await session.execute(
        _fan_sorovi(fan_id).where(_qator_sharti(qator))
        .where(Test.id != test.id).order_by(Test.id).limit(1))).scalars().first()
    if keyingi is None:
        sanoq = await _sanoq(session, fan_id)
        await callback.message.edit_text(
            f"{nom}\n\n<i>Bu qatorda boshqa savol qolmadi.</i>\n\n"
            f"⏳ {sanoq['kutilmoqda']} · ⚠️ {sanoq['shubhali']} · "
            f"🚨 {sanoq['shikoyat']} · ✅ {sanoq['tekshirilgan']}",
            reply_markup=_nazorat_kb())
        return
    await _savolni_korsat(callback.message, session, keyingi, qator, tahrir=True)


@router.callback_query(F.data.startswith("mp:kor:"))
async def cb_oquvchi_kabi(callback: CallbackQuery, session, user: User):
    """Savolni o'quvchi ko'radigan holda ko'rsatadi (javob kalitisiz)."""
    test = (await session.execute(
        select(Test).where(Test.id == int(callback.data.split(":")[2])))
    ).scalar_one_or_none()
    if test is None:
        await callback.answer("Savol topilmadi", show_alert=True)
        return

    variantlar = "\n".join(
        f"<b>{_h(str(v.get('id')))}</b>) {_h(str(v.get('text')))}"
        for v in (test.options or []))
    await callback.answer()
    await callback.message.answer(
        f"👤 <b>O'quvchi shunday ko'radi:</b>\n\n"
        f"{_h(test.question_text or '')}\n\n{variantlar}"
        + ("\n\n<i>Javobni yozib yuboring</i>" if test.answer_kind == "ochiq" else ""))


@router.callback_query(F.data == "mp:qidir")
async def cb_qidir(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.set_state(SavolNazorati.qidiruv)
    await callback.answer()
    await callback.message.answer(
        "🔍 <b>Savol qidirish</b>\n\n"
        "Savol raqamini (<code>1234</code>) yoki matndan bo'lakni yozing.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Bekor", callback_data="mp:nazorat")]]))


@router.message(SavolNazorati.qidiruv, F.text)
async def msg_qidir(message: Message, state: FSMContext, session, user: User):
    sorov = (message.text or "").strip()
    fan_id = await _joriy_fan(session, user, state)
    h = await H.yukla(session, user)
    if not h.qila_oladimi("can_review_tests", fan_id):
        return

    so = _fan_sorovi(fan_id)
    if sorov.isdigit():
        so = so.where(Test.id == int(sorov))
    else:
        so = so.where(Test.question_text.ilike(f"%{sorov}%"))

    topilgan = list((await session.execute(so.limit(5))).scalars().all())
    await state.set_state(None)
    if not topilgan:
        await message.answer("🔍 Topilmadi.", reply_markup=_nazorat_kb())
        return
    for t in topilgan:
        await _savolni_korsat(message, session, t, "kutilmoqda")


# ── mahorat kesimi ──
#
# Mavjud «Tahlil» MAVZU darajasida ishlaydi. Bitta mavzu ichida
# termin savollari yaxshi, jarayon ketma-ketligi esa butunlay
# yiqilgan bo'lishi mumkin — mutaxassis buni ko'rmasa videoni
# qaytadan BUTUN mavzuga yozadi va muammo joyida qoladi.

@router.callback_query(F.data == "mp:mahorat")
async def cb_mahorat(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = await _joriy_fan(session, user, state)
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    from bot.services.hisobot import oquv_tahlil as OT

    x = await OT.umumiy(session, fan_id)
    if not x.oquvchi:
        await callback.answer(
            "Bu fanda hali mahorat ma'lumoti yig'ilmagan", show_alert=True)
        return

    satrlar = [
        f"🧠 <b>Mahorat kesimi</b> · {_h(await _fan_nomi(session, fan_id))}", "",
        f"O'quvchi: {x.oquvchi} · o'rtacha {x.ortacha}%",
        f"🟢 {x.ozlashtirgan}  🟡 {x.qisman}  🔴 {x.bilmaydi}",
    ]
    if x.kartochka_retention:
        satrlar.append(f"🃏 Kartochka eslab qolish: {x.kartochka_retention}%")

    bolimlar = await OT.zaif_bolimlar(session, fan_id, limit=5)
    if bolimlar:
        satrlar += ["", "<b>Eng zaif bo'limlar:</b>"]
        satrlar += [f"• {_h(b.nomi)} — {b.foiz}%" for b in bolimlar]

    mahoratlar = await OT.zaif_mahoratlar(session, fan_id, limit=5)
    if mahoratlar:
        satrlar += ["", "<b>Eng zaif mahoratlar:</b>"]
        satrlar += [f"• {_h(m.nomi)} — {m.foiz}% ({m.oquvchi} o'quvchi)"
                    for m in mahoratlar]

    kesim = await OT.kompetensiya_kesimi(session, fan_id)
    if kesim:
        satrlar += ["", "<b>Savol turi bo'yicha:</b>"]
        satrlar += [f"• {_h(nom)} — {foiz}%" for nom, foiz, _ in kesim[:6]]

    toifalar = await OT.xato_toifalari(session, fan_id)
    if toifalar:
        satrlar += ["", "<b>Eng ko'p xato toifasi:</b>"]
        satrlar += [f"• {_h(nom)} — {soni} ta" for nom, soni in toifalar[:5]]

    await callback.answer()
    await callback.message.answer(
        "\n".join(satrlar),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))
