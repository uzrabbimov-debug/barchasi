# -*- coding: utf-8 -*-
"""O'quvchining BOSH MENYUSI — yagona chizuvchi (BUG-001).

MUAMMO (real audit, 09.09.2026). `/start` bosilganda salom matni
chiqdi va «Nima qilamiz?» degan savol bilan tugadi — TUGMASIZ.
Sabab: menyu faqat REPLY klaviatura sifatida yuborilardi. Reply
klaviatura mijozda yig'ilgan holda tursa yoki eski keshdan
chiqmasa, odam ekranda hech qanday yo'l ko'rmaydi va suhbat
o'sha yerda tugaydi. «⚙️ Menyu» va «tushunmadim» javobi ham
xuddi shunday tugmasiz qolardi.

YECHIM. Bosh menyu endi XABAR ICHIDA — inline tugmalar bilan.
Inline tugma xabarning o'zida turadi: u yig'ilmaydi, keshga
bog'liq emas va eski xabarda ham ko'rinib turadi. Reply
klaviatura ham yuboriladi (unga bog'langan eski oqimlar
ishlashda davom etsin), lekin endi u YAGONA yo'l emas.

YAGONA CHIZUVCHI. `/start`, «⚙️ Menyu», «🏠 Bosh menyu» va
tushunilmagan xabar — hammasi shu moduldagi `korsat()` ni
chaqiradi. Ilgari ular uch xil ekran chizardi va qaysi biri
to'g'ri ekanini aytib bo'lmasdi.

TUGMALAR MAVJUD OQIMLARGA ULANADI. Bu yerda yangi ekran
yaratilmaydi: har tugma allaqachon ishlayotgan handlerni
chaqiradi (o'rganish, daraja aniqlash, test, mock, rivoj, fan).
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User

log = logging.getLogger(__name__)
router = Router()

# Tugmalar — auditda talab qilingan tartibda.
#
# v2 (03.11.2026): asosiy yo'l — «O'rganish» — eng tepada va yolg'iz;
# qolganlari juft-juft. Callback qiymatlari O'ZGARMADI: eski xabarlardagi
# tugmalar ham ishlayveradi. «🏆 Reyting» qo'shildi (mavjud `lb:open`).
TUGMALAR = (
    (("🚀 O‘rganishni davom ettirish", "menu:organish"),),
    (("⚡ Tezkor test", "menu:test"), ("🎓 Mock test", "menu:mock")),
    (("🎯 Darajamni aniqlash", "menu:daraja"), ("💬 Savol-javob", "menu:qa")),
    (("📈 Rivojim", "menu:rivoj"), ("🏆 Reyting", "lb:open")),
    (("🔄 Fanni almashtirish", "menu:fan"),),
)


# Hali bitta ham test ishlamagan odam uchun eng tepada bitta katta tugma
# (11.10.2026). Voronkada tanishuvdan o'tganlarning ~26% i birinchi testga
# yetmasdi: menyuda olti tugma teng turardi va qaysi biri «boshlash»
# ekani ko'rinmasdi.
BIRINCHI_TEST = "⚡ Birinchi testni boshlash — 1 daqiqa"


def bosh_menyu_kb(yangi: bool = False) -> InlineKeyboardMarkup:
    qatorlar = [
        [InlineKeyboardButton(text=matn, callback_data=manzil)
         for matn, manzil in qator]
        for qator in TUGMALAR
    ]
    if yangi:
        qatorlar.insert(0, [InlineKeyboardButton(text=BIRINCHI_TEST,
                                                 callback_data="menu:test")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def test_ishlaganmi(session, user: User) -> bool:
    from sqlalchemy import select
    from bot.database import TestAttempt

    return (await session.execute(
        select(TestAttempt.id).where(TestAttempt.user_id == user.id).limit(1)
    )).scalar() is not None


async def korsat(nishon, session, user: User, matn: str | None = None,
                 reply_ham: bool = True) -> None:
    """Bosh menyuni ko'rsatadi.

    `nishon` — `Message` (yangi xabar yuboriladi).
    `matn` berilmasa `/start` dagi salom ishlatiladi.
    `reply_ham=False` — faqat inline (masalan «tushunmadim»
    javobida ikkita klaviatura birdan chiqmasin).
    """
    from bot.handlers.umumiy.common import _menu_for, salomlashuv

    if matn is None:
        matn = await salomlashuv(session, user)

    if reply_ham:
        # Reply klaviatura ham qoladi: unga bog'langan eski
        # oqimlar (matn tugmalari) ishlashda davom etsin.
        try:
            await nishon.answer("Bosh menyu 👇",
                                reply_markup=await _menu_for(session, user))
        except Exception:            # klaviatura yuborilmasa ham ekran ochiq qoladi
            log.warning("Reply klaviatura yuborilmadi", exc_info=True)

    yangi = not await test_ishlaganmi(session, user)
    await nishon.answer(matn, reply_markup=bosh_menyu_kb(yangi))


# ─────────────────────────── tugmalar ───────────────────────────
#
# Har tugma MAVJUD handlerni chaqiradi. Yangi ekran chizilmaydi:
# aks holda bitta amal ikki joyda ikki xil ishlab qolardi.

@router.callback_query(F.data == "menu:organish")
async def cb_organish(callback: CallbackQuery, session, user: User):
    from bot.handlers.umumiy.common import show_topics

    await callback.answer()
    await show_topics(callback.message, session, user)


@router.callback_query(F.data == "menu:daraja")
async def cb_daraja(callback: CallbackQuery, state: FSMContext, session, user: User):
    from bot.handlers.oquv.placement import cmd_placement

    await callback.answer()
    await cmd_placement(callback.message, state, session, user)


# 01.12.2026: test ishlamagan o'quvchining pastki menyusidagi yagona tugma.
YANGI_TUGMA = "⚡ Testni boshlash"


@router.message(F.text == YANGI_TUGMA)
async def yangi_tugma(message, state: FSMContext, session, user: User):
    from bot.handlers.oquv.tests import cmd_test

    await cmd_test(message, state, session, user)


@router.callback_query(F.data == "menu:test")
async def cb_test(callback: CallbackQuery, state: FSMContext, session, user: User):
    from bot.handlers.oquv.tests import cmd_test

    await callback.answer()
    await cmd_test(callback.message, state, session, user)


@router.callback_query(F.data == "menu:mock")
async def cb_mock(callback: CallbackQuery, session, user: User):
    from bot.handlers.mock.mock_premium import cmd_mock

    await callback.answer()
    await cmd_mock(callback.message, session, user)


@router.callback_query(F.data == "menu:rivoj")
async def cb_rivoj(callback: CallbackQuery, session, user: User):
    from bot.handlers.umumiy.common import show_profile

    await callback.answer()
    await show_profile(callback.message, session, user)


@router.callback_query(F.data == "menu:fan")
async def cb_fan(callback: CallbackQuery, session, user: User):
    from bot.handlers.umumiy.common import choose_subject

    await callback.answer()
    await choose_subject(callback.message, session, user)


@router.callback_query(F.data == "menu:bosh")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.answer()
    await korsat(callback.message, session, user)


# ─────────────────────── oddiy so'zlarni tushunish ───────────────────────
#
# Odam tugma o'rniga «test», «mock», «o'rganish» deb yozadi. Ilgari
# bunday xabar «Buni tushunmadim» ga tushardi. Bu — to'liq niyat
# tahlili emas, atigi eng ko'p uchraydigan so'zlar ro'yxati.

NIYATLAR = {
    "menu:organish": ("organish", "o'rganish", "oʻrganish", "urganish",
                      "mavzu", "mavzular", "dars"),
    "menu:test": ("test", "testlar", "savol", "mashq"),
    "menu:qa": ("savol-javob", "savol javob", "savoljavob", "qa"),
    "menu:mock": ("mock", "moc", "imtihon", "sinov imtihon"),
    "menu:daraja": ("daraja", "darajam", "diagnostika", "daraja aniqlash"),
    "menu:rivoj": ("profil", "profilim", "rivoj", "rivojim", "statistika",
                   "natijalarim"),
    "menu:fan": ("fan", "fanlar", "fan almashtirish", "fanni almashtirish"),
}


def niyat(matn: str) -> str | None:
    """Yozilgan so'zdan amalni topadi. Topilmasa `None`."""
    tozalangan = (matn or "").strip().lower().strip("!?.,")
    for manzil, sozlar in NIYATLAR.items():
        if tozalangan in sozlar:
            return manzil
    return None
