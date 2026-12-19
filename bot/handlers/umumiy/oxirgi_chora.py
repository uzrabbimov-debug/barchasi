# -*- coding: utf-8 -*-
"""Hech bir handler ushlamagan xabar — jimlik o'rniga javob.

Muammo. Foydalanuvchi tugmani bosadi yoki nimadir yozadi, hech bir
handler unga mos kelmaydi va bot **jim qoladi**. Jurnalda faqat
«Update is not handled» turadi — nima bosilgani ko'rinmaydi. Odam esa
«bot ishlamayapti» deb ketadi.

Bu router ENG OXIRIDA ulanadi, ya'ni bu yergacha yetib kelgan xabarni
boshqa hech kim kutmagan. Ikki ish qiladi:

  • jurnalga nima kelganini yozadi (tugma matni yoki callback nomi) —
    shu bilan «nega javob bermadi» degan savol darrov yopiladi;
  • odamga qisqa yo'l ko'rsatadi.
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

log = logging.getLogger(__name__)
router = Router()


# FAQAT shaxsiy suhbat. Bot kanalga admin qilib qo'yilgan bo'lsa,
# kanal postlari ham yangilanish bo'lib keladi — ularga «Buni
# tushunmadim» deb javob berish kanalni axlatga to'ldiradi.
# Telegram xizmat akkaunti (777000) ham chetlab o'tiladi.
@router.message(F.chat.type == "private", F.text,
                ~F.from_user.id.in_({777000}))
async def ushlanmagan_matn(message: Message, state=None):
    holat = await state.get_state() if state else None
    log.warning("Ushlanmagan xabar: %r (holat=%s, user=%s)",
                (message.text or "")[:80], holat, message.from_user.id)
    # Ilgari javob TUGMASIZ edi va suhbat shu yerda to'xtardi. Jurnalda
    # eng ko'p uchragani — «1a», «2» kabi javob harflari: o'quvchi test
    # javobini yozib yuboradi. Shuning uchun yo'l ham, sabab ham aytiladi.
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
    from bot.config import settings

    qatorlar = [
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:bosh")],
        [InlineKeyboardButton(text="📝 Test ishlash", callback_data="menu:test"),
         InlineKeyboardButton(text="🚀 O‘rganish", callback_data="menu:organish")],
    ]
    admin = (getattr(settings, "ADMIN_USERNAME", "") or "").lstrip("@")
    if admin:
        qatorlar.append([InlineKeyboardButton(
            text="💬 Adminga yozish", url=f"https://t.me/{admin}")])
    await message.answer(
        "Bu xabarni tushunolmadim 🤔\n\n"
        "Test javobini belgilamoqchi bo‘lsangiz, savol ostidagi harf "
        "tugmasini bosing. Savolingiz bo‘lsa — adminga yozing.\n"
        "Qayerdan davom etishni quyidan tanlang 👇",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


# Video/hujjat FSM holatisiz kelganda. Sabab odatda bitta: bot qayta
# ishga tushgan va `MemoryStorage` dagi holat yo'qolgan. Ilgari bunday
# xabar `boshqa_xabar` ga tushib, faqat DEBUG jurnaliga yozilardi —
# yuboruvchi hech qanday javob olmasdi va faylni yuklangan deb o'ylardi.
@router.message(F.chat.type == "private",
                F.video | F.document | F.audio | F.photo | F.voice,
                ~F.from_user.id.in_({777000}))
async def ushlanmagan_media(message: Message, state=None):
    holat = await state.get_state() if state else None
    tur = ("video" if message.video else
           "hujjat" if message.document else
           "rasm" if message.photo else
           "ovoz" if (message.voice or message.audio) else "fayl")
    log.warning("Ushlanmagan media: %s (holat=%s, user=%s)",
                tur, holat, message.from_user.id)
    await message.answer(
        f"\U0001f4ce Bu {tur} <b>saqlanmadi</b> — hozir uni kutayotgan "
        "bo'lim yo'q.\n\n"
        "Bot yangilanganda yarim qolgan qadamlar bekor bo'ladi. "
        "Yuklashni boshidan boshlang: kerakli bo'limni oching, "
        "«yuborish» tugmasini bosing va shundan keyin faylni tashlang.")


@router.callback_query(F.message.chat.type == "private")
async def ushlanmagan_tugma(callback: CallbackQuery, state=None):
    holat = await state.get_state() if state else None
    log.warning("Ushlanmagan tugma: %r (holat=%s, user=%s)",
                callback.data, holat, callback.from_user.id)
    from bot import matnlar

    await callback.answer(matnlar.eskirdi(), show_alert=True)


# Kanal postlari va guruh xabarlari — bot ularga javob bermaydi, lekin
# ular ham «ushlanmagan» bo'lib jurnalga tushardi. Natijada haqiqiy
# nosozlik (odam tugmani bosdi, javob yo'q) kanal shovqini ichida
# yo'qolardi. Shuning uchun ular shu yerda jimgina yopiladi.

@router.channel_post()
async def kanal_posti(message: Message):
    log.debug("Kanal posti o'tkazib yuborildi: chat=%s", message.chat.id)


@router.message()
async def boshqa_xabar(message: Message):
    log.debug("Javobsiz qoldirildi: chat_turi=%s, user=%s",
              message.chat.type,
              message.from_user.id if message.from_user else None)
