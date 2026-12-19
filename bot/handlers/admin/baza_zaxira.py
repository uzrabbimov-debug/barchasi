# -*- coding: utf-8 -*-
"""🗄 Baza — bosh admin bazaning xavfsiz nusxasini oladi va yuklaydi.

Faqat BOSH ADMIN. Fan admini, mutaxassis, video admin va sotuv admini
bu yerga kira olmaydi: bazada butun bazaning shaxsiy ma'lumotlari
(telefon, to'lovlar, Telegram ID) turadi.

Yuboriladigan fayl — ishlayotgan bazaning O'ZI EMAS, `backups/` ga
olingan snapshot (`services/umumiy/baza_zaxira.py`). Jonli faylni
Telegramga berish WAL dagi yozuvlarsiz, yarim holatda nusxa berishi
mumkin edi.

Faylda faqat baza bor: token, `.env`, API kalit va server ma'lumotlari
zaxiraga QO'SHILMAYDI.
"""
from __future__ import annotations

import asyncio
import logging

from aiogram import F, Router
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User
from bot.services import rollar
from bot.services.umumiy import baza_zaxira as zaxira_xizmati

log = logging.getLogger(__name__)
router = Router()

T_BAZA = "🗄 Baza"
CB_YARAT = "bz:yarat"
CB_YUBOR = "bz:yubor"

# tg_id → oxirgi Zaxira. Har admin o'z nusxasini yuboradi; bot qayta
# ishga tushsa ro'yxat bo'shaydi va backup qaytadan olinadi.
_oxirgi: dict[int, zaxira_xizmati.Zaxira] = {}


def _ruxsat(user: User) -> bool:
    """Yagona tekshiruv nuqtasi — ikkala tugma ham shundan o'tadi."""
    return rollar.bosh_admin_mi(user)


def _menyu(tayyor: bool) -> InlineKeyboardMarkup:
    qatorlar = [[InlineKeyboardButton(
        text="📦 Hozirgi bazani backup qilish", callback_data=CB_YARAT)]]
    if tayyor:
        qatorlar.append([InlineKeyboardButton(
            text="📤 Backupni yuborish", callback_data=CB_YUBOR)])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


@router.message(F.text == T_BAZA)
async def btn_baza(message: Message, user: User):
    if not _ruxsat(user):
        return
    await message.answer(
        "🗄 <b>Baza</b>\n\n"
        "Bazaning xavfsiz nusxasi olinadi. Bot to'xtatilmaydi, ishlayotgan "
        "fayl o'zgartirilmaydi.",
        reply_markup=_menyu(message.from_user.id in _oxirgi))


@router.callback_query(F.data == CB_YARAT)
async def cb_yarat(callback: CallbackQuery, user: User):
    if not _ruxsat(user):
        await callback.answer("Faqat bosh admin uchun", show_alert=True)
        return
    await callback.answer("Nusxa olinmoqda…")
    kutish = await callback.message.answer("⏳ Nusxa olinmoqda…")
    try:
        # SQLite backup — sinxron va uzoq. Eventlarni to'smasligi uchun
        # alohida oqimda bajariladi.
        z = await asyncio.to_thread(zaxira_xizmati.zaxira_yarat)
    except Exception as xato:                       # noqa: BLE001
        log.exception("Baza zaxirasi olinmadi")
        await kutish.edit_text(f"❌ Nusxa olinmadi: <code>{xato}</code>")
        return

    _oxirgi[callback.from_user.id] = z
    matn = zaxira_xizmati.hisobot(z)
    if not z.sogmi:
        matn += ("\n\n⚠️ <b>Tekshiruv toza emas</b> — nusxa baribir "
                 "saqlandi, lekin bazada nosozlik bor.")
    await kutish.edit_text(matn, reply_markup=_menyu(True))


@router.callback_query(F.data == CB_YUBOR)
async def cb_yubor(callback: CallbackQuery, user: User):
    if not _ruxsat(user):
        await callback.answer("Faqat bosh admin uchun", show_alert=True)
        return
    z = _oxirgi.get(callback.from_user.id)
    if z is None or not z.yuboriladigan.exists():
        await callback.answer("Avval backup qiling", show_alert=True)
        return
    if z.hajm_mb > zaxira_xizmati.ENG_KATTA_MB:
        await callback.message.answer(
            f"⚠️ Fayl {z.hajm_mb:.1f} MB — Telegram chegarasi 50 MB. "
            f"Serverdan qo'lda oling: <code>{z.yuboriladigan}</code>")
        await callback.answer()
        return

    await callback.answer("Yuborilmoqda…")
    await callback.message.answer_document(
        FSInputFile(z.yuboriladigan, filename=zaxira_xizmati.fayl_nomi(z)),
        caption=zaxira_xizmati.izoh(z))
    log.info("Baza zaxirasi yuborildi: %s → %s", z.yol.name,
             callback.from_user.id)
