# -*- coding: utf-8 -*-
"""📤 Excel tahlil — admin menyusidagi tugma.

Tugma → davr (7 / 30 / 90 kun / barchasi) → bitta .xlsx: xulosa, o'quvchilar,
testlar, javoblar, savollar tahlili, mavzular, mahorat, mock, kontent,
sotuv va obunalar. Qaysi varaq chiqishini huquq hal qiladi
(`bot/services/hisobot/tahlil_excel.py`).

Bir odam bir vaqtda bitta fayl yasaydi: katta faylni ketma-ket bosish
bazani band qilib qo'ymasin.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from html import escape as h

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database import User
from bot.services import rollar
from bot.services.hisobot import tahlil_excel as TX

log = logging.getLogger(__name__)
router = Router()

T_EXCEL = "📤 Excel tahlil"
BAND_OYNA = timedelta(minutes=3)
_band: dict[int, datetime] = {}


def _davr_kb() -> InlineKeyboardMarkup:
    tugmalar = [InlineKeyboardButton(text=nom, callback_data=f"tx:d:{kod}") for kod, nom, _ in TX.DAVRLAR]
    return InlineKeyboardMarkup(inline_keyboard=[tugmalar[:2], tugmalar[2:],
                                                 [InlineKeyboardButton(text="✖️ Yopish", callback_data="tx:yop")]])


@router.message(F.text == T_EXCEL)
async def btn_excel(message: Message, session, user: User):
    if not await TX.eksport_mumkinmi(session, user):
        if not rollar.jamoa_mi(user):
            raise SkipHandler
        await message.answer("⛔ <b>Excel eksport huquqi yo'q.</b>\n\nBosh admin «🔑 Rol berish» orqali "
                             "«eksport» huquqini berishi mumkin.")
        return
    d = await TX.doira(session, user)
    nomlar = TX.varaq_nomlari(d)
    await message.answer(
        "📤 <b>Excel tahlil</b>\n\n"
        f"Faylda {len(nomlar)} ta varaq:\n" + "\n".join(f"• {h(n, quote=False)}" for n in nomlar) +
        "\n\n<i>Qaysi varaq chiqishi va qaysi fanlar kirishi rolingizga bog'liq.</i>\n\n"
        "Davrni tanlang 👇", reply_markup=_davr_kb())


@router.callback_query(F.data.startswith("tx:d:"))
async def cb_yasa(callback: CallbackQuery, session, user: User):
    davr = callback.data.split(":", 2)[2]
    if davr not in TX.DAVR_NOMLARI:
        await callback.answer("Noma'lum davr", show_alert=True)
        return
    if not await TX.eksport_mumkinmi(session, user):
        await callback.answer("Excel eksport huquqi yo'q", show_alert=True)
        return
    hozir = datetime.utcnow()
    boshlangan = _band.get(user.id)
    if boshlangan and hozir - boshlangan < BAND_OYNA:
        await callback.answer("⏳ Oldingi fayl hali yasalyapti", show_alert=True)
        return
    _band[user.id] = hozir
    try:
        await callback.answer("Yasalmoqda…")
        holat = await callback.message.answer(f"⏳ Excel tahlil yasalmoqda · {TX.DAVR_NOMLARI[davr]}…")
        d = await TX.doira(session, user)
        try:
            fayl, hisob = await TX.yasa(session, d, davr)
        except Exception:
            log.exception("Excel tahlil yasalmadi (user=%s, davr=%s)", user.id, davr)
            await holat.edit_text("❌ Excel tahlil yasalmadi. Xato jurnalga yozildi.")
            return
        log.info("Excel tahlil: user=%s davr=%s varaqlar=%s hajm=%d", user.id, davr, hisob, len(fayl))
        qisqa = " · ".join(f"{n}: {s}" for n, s in hisob.items() if n in ("O'quvchilar", "Javoblar", "Testlar",
                                                                          "Sotuvlar", "Obunalar"))
        await callback.message.answer_document(
            BufferedInputFile(fayl, filename=TX.fayl_nomi(davr)),
            caption=f"📤 <b>UZZEHN tahlil</b> · {h(TX.DAVR_NOMLARI[davr])}\n{h(qisqa, quote=False)}\n"
                    f"<i>Birinchi varaq — «Xulosa».</i>")
        try:
            await holat.delete()
        except Exception:
            pass
    finally:
        _band.pop(user.id, None)


@router.callback_query(F.data == "tx:yop")
async def cb_yop(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer()
