# -*- coding: utf-8 -*-
"""«📊 Excel» — bazadagi jadvalni Excel fayl qilib yuboradi.

Tizim bo'limidagi «💾 Baza faylini olish» xom SQLite beradi (DB Browser
kerak). Bu yerdagi tugma esa tanlangan jadvalni `.xlsx` qilib yuboradi —
telefonda ham ochiladi.
"""
from aiogram import Router, F
from aiogram.types import (BufferedInputFile, CallbackQuery,
                           InlineKeyboardButton, InlineKeyboardMarkup)

from bot.database import User

router = Router()

# Telegram hujjat chegarasi 50 MB; o'zimizga bir oz zaxira qoldiramiz.
ENG_KATTA_MB = 45


def _admin(user: User) -> bool:
    from bot.services import rollar

    return rollar.admin_mi(user)


def _menyu(juftlar) -> InlineKeyboardMarkup:
    """Jadval tugmalari — ikki ustun, bo'sh jadvallar ko'rsatilmaydi."""
    tugmalar = [
        InlineKeyboardButton(text="%s (%d)" % (nom, soni),
                             callback_data="xl:t:%s" % nom)
        for nom, soni in juftlar if soni
    ]
    qatorlar = [tugmalar[i:i + 2] for i in range(0, len(tugmalar), 2)]
    qatorlar.append([InlineKeyboardButton(text="⬅️ Ortga",
                                          callback_data="ap:system")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


@router.callback_query(F.data == "xl:menu")
async def cb_menyu(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    from bot.services.hisobot import baza_excel

    juftlar = await baza_excel.jadvallar(session)
    bosh = sum(1 for _, n in juftlar if not n)
    matn = ("📊 <b>Excel eksport</b>\n\n"
            "Qaysi jadval kerak? Qavs ichida — qator soni.")
    if bosh:
        matn += "\n\n<i>%d ta bo'sh jadval ko'rsatilmadi.</i>" % bosh
    try:
        await callback.message.edit_text(matn, reply_markup=_menyu(juftlar))
    except Exception:
        await callback.message.answer(matn, reply_markup=_menyu(juftlar))
    await callback.answer()


@router.callback_query(F.data.startswith("xl:t:"))
async def cb_jadval(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    from bot.services.hisobot import baza_excel

    jadval = callback.data.split(":", 2)[2]
    nomlar = {n for n, _ in await baza_excel.jadvallar(session)}
    if jadval not in nomlar:
        # Nom to'g'ridan-to'g'ri so'rovga qo'yiladi, shuning uchun u
        # ro'yxatdan chiqqaniga ishonch hosil qilamiz.
        await callback.answer("Bunday jadval yo'q", show_alert=True)
        return

    # Katta jadval bir necha soniya olishi mumkin — odam kutayotganini bilsin.
    await callback.answer("Tayyorlanmoqda…")
    baytlar, qator, kesildi = await baza_excel.yasa(session, jadval)

    mb = len(baytlar) / 1024 / 1024
    if mb > ENG_KATTA_MB:
        await callback.message.answer(
            "⚠️ <b>%s</b> juda katta chiqdi (%.1f MB) — Telegram 50 MB dan "
            "ortig'ini yubormaydi.\n\nXom bazani oling: "
            "🩺 Tizim → 💾 Baza faylini olish." % (jadval, mb))
        return

    izoh = "📊 <b>%s</b>\n%d qator · %.2f MB" % (jadval, qator, mb)
    if kesildi:
        izoh += ("\n\n⚠️ Jadval bundan uzun — birinchi %d qator olindi."
                 % baza_excel.QATOR_CHEGARA)
    await callback.message.answer_document(
        BufferedInputFile(baytlar, filename=baza_excel.fayl_nomi(jadval)),
        caption=izoh)
