# -*- coding: utf-8 -*-
"""📊 Tahlil — bepul foydalanuvchiga o'z natijasini ko'rsatib, kursni taklif qiladi.

Sotuv mantig'i shu yerda: umumiy reklama emas, odamning **o'z raqamlari**.
"Sizda Algebra 25% — bu ballingizni tortyapti" degan gap "kursimiz zo'r"
degandan ancha kuchli ishlaydi.

Taklif tugmasi to'lov sahifasiga emas, **adminga** olib boradi: kelishuv
suhbat orqali bo'ladi, keyin admin `/ber` bilan tarifni ochadi
(`admin_grant.py`).
"""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.config import settings
from bot.database import User
from bot.services import tahlil as xizmat
from bot.services.test_engine import is_premium

router = Router()


def _tugmalar(taklif: bool) -> InlineKeyboardMarkup:
    qatorlar = []
    if taklif:
        qatorlar.append([InlineKeyboardButton(
            text="🎓 Kurs haqida — adminga yozish",
            url=f"https://t.me/{settings.ADMIN_USERNAME.lstrip('@')}",
        )])
    qatorlar.append([InlineKeyboardButton(text="🚀 Mashqni davom ettirish",
                                          callback_data="jrn:topics")])
    qatorlar.append([InlineKeyboardButton(text="📕 Xato daftari",
                                          callback_data="mist:open")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def korsat(xabar: Message, session, user: User) -> None:
    """Tahlilni chiqaradi.

    Talab: to'liq tahlil — kurs a'zolariga. Bepul odam o'z raqamini
    ko'radi (bu uning mehnati), tahlilning o'zi esa kursda ochiladi va
    kim bilan gaplashish kerakligi darrov yoziladi.
    """
    from bot.services import ui

    t = await xizmat.tahlil_qil(session, user)

    if not is_premium(user):
        ishlagan = getattr(user, "total_tests", 0) or 0
        bosh = (f"📊 <b>Sizning tahlilingiz tayyor</b>\n"
                f"<i>{ishlagan} ta ishlangan test asosida</i>\n\n"
                if ishlagan else "")
        await xabar.answer(bosh + ui.premium_taklifi("To'liq tahlil"),
                           reply_markup=ui.premium_tugmalari())
        return

    await xabar.answer(xizmat.tahlil_matni(t, user.first_name),
                       reply_markup=_tugmalar(False))


@router.message(Command("tahlil"))
@router.message(F.text == "📊 Tahlil")
async def cmd_tahlil(message: Message, session, user: User):
    await korsat(message, session, user)


@router.callback_query(F.data == "tahlil:open")
async def cb_tahlil(callback: CallbackQuery, session, user: User):
    await korsat(callback.message, session, user)
    await callback.answer()
