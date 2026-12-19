# -*- coding: utf-8 -*-
"""👑 Bosh admin · 💰 SOTUVLAR — umumiy manzara va Excel.

Sotuv admini o'z sotuvini ko'radi (`handlers/sotuv/sotuv_panel.py`),
bosh admin esa HAMMASINI: fanlar kesimi, sotuvchilar kesimi, faol
obunalar va to'liq Excel.

FAN ADMINI ham shu ekranni ko'radi, lekin faqat O'Z FANI bo'yicha:
so'rovlar `huquq.fanlari("can_manage_sales")` bilan suziladi. Bitta
ekran, ikki xil doira — ikki nusxa kod bo'lsa biri eskirib qolardi.
"""
from __future__ import annotations

import logging
from html import escape as _h
from typing import Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (BufferedInputFile, CallbackQuery,
                           InlineKeyboardButton, InlineKeyboardMarkup, Message)
from sqlalchemy import func, select

from bot.database import User
from bot.models_sotuv import Sale, UserSubjectSubscription
from bot.services.hisobot import sotuv_excel as SX
from bot.services.sotuv import huquq as H
from bot.services.sotuv import obuna as O

log = logging.getLogger(__name__)
router = Router()

ORQAGA = InlineKeyboardButton(text="◀️ Orqaga", callback_data="as:bosh")


async def _fanlari(session, user: User) -> Optional[set[int]]:
    """Sotuvni ko'ra oladigan fanlar. `None` — chegara yo'q."""
    h = await H.yukla(session, user)
    if h.bosh_admin:
        return None
    return h.fanlari("can_manage_sales")


async def _huquqmi(session, user: User) -> bool:
    h = await H.yukla(session, user)
    return h.bosh_admin or h.qila_oladimi("can_manage_sales")


def _bosh_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Sotuv kiritish", callback_data="sa:yangi")],
        [InlineKeyboardButton(text="📊 Umumiy", callback_data="as:umumiy")],
        [InlineKeyboardButton(text="➗ Fanlar kesimi", callback_data="as:fanlar"),
         InlineKeyboardButton(text="👤 Sotuv adminlari", callback_data="as:adminlar")],
        [InlineKeyboardButton(text="💎 Obunalar", callback_data="as:obunalar"),
         InlineKeyboardButton(text="🧾 Barcha sotuvlar", callback_data="as:royxat")],
        [InlineKeyboardButton(text="📥 Excel", callback_data="as:excel")],
    ])


@router.message(Command("sotuvlar"))
@router.message(F.text == "💰 Sotuvlar")
async def cmd_sotuvlar(message: Message, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        return
    await message.answer("💰 <b>SOTUVLAR</b>\n\nBo'limni tanlang 👇",
                         reply_markup=_bosh_kb())


@router.callback_query(F.data == "as:bosh")
async def cb_bosh(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text("💰 <b>SOTUVLAR</b>\n\nBo'limni tanlang 👇",
                                     reply_markup=_bosh_kb())


@router.callback_query(F.data == "as:umumiy")
async def cb_umumiy(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    ruxsat = await _fanlari(session, user)

    satrlar = ["📊 <b>Umumiy manzara</b>\n"]
    for kod, nom, _k in SX.DAVRLAR:
        shartlar = []
        if ruxsat is not None:
            shartlar.append(Sale.subject_id.in_(list(ruxsat) or [-1]))
        boshi = SX.davr_boshi(kod)
        if boshi is not None:
            shartlar.append(Sale.created_at >= boshi)
        soni, summa = (await session.execute(
            select(func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0))
            .where(*shartlar))).one()
        satrlar.append(f"<b>{nom}:</b> {soni} ta · {O.pul(summa)}")
        k_soni, k_summa = (await session.execute(
            select(func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0))
            .where(*shartlar, Sale.product == "kitob"))).one()
        if k_soni:
            satrlar.append(f"   <i>shundan 📚 kitob: {k_soni} ta · {O.pul(k_summa)}</i>")

    ob_shart = [UserSubjectSubscription.status == "active",
                UserSubjectSubscription.ends_at > func.datetime("now")]
    if ruxsat is not None:
        ob_shart.append(UserSubjectSubscription.subject_id.in_(list(ruxsat) or [-1]))
    faol = (await session.execute(
        select(func.count(UserSubjectSubscription.id)).where(*ob_shart))).scalar() or 0
    satrlar.append(f"\n💎 Faol obuna: <b>{faol}</b>")

    await callback.answer()
    await callback.message.edit_text("\n".join(satrlar),
                                     reply_markup=InlineKeyboardMarkup(
                                         inline_keyboard=[[ORQAGA]]))


@router.callback_query(F.data == "as:fanlar")
async def cb_fanlar(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    kesim = await SX.fan_kesimi(session, await _fanlari(session, user))
    if not kesim:
        matn = "➗ <b>Fanlar kesimi</b>\n\n<i>Hali sotuv yo'q.</i>"
    else:
        satrlar = ["➗ <b>Fanlar kesimi</b>\n"]
        for k in kesim:
            satrlar.append(
                f"<b>{_h(k['nom'])}</b>\n"
                f"  🧾 {k['soni']} ta · 💰 {O.pul(k['summa'])}\n"
                f"  📈 o'rtacha chek {O.pul(k['ortacha'])} · 💎 {k['obuna']} obuna")
        matn = "\n".join(satrlar)
    await callback.answer()
    await callback.message.edit_text(
        matn, reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))


@router.callback_query(F.data == "as:adminlar")
async def cb_adminlar(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    ruxsat = await _fanlari(session, user)
    so = (select(Sale.sales_admin_id, func.count(Sale.id),
                 func.coalesce(func.sum(Sale.amount_paid), 0))
          .group_by(Sale.sales_admin_id))
    if ruxsat is not None:
        so = so.where(Sale.subject_id.in_(list(ruxsat) or [-1]))

    satrlar = ["👤 <b>Sotuv adminlari</b>\n"]
    qatorlar = (await session.execute(so)).all()
    if not qatorlar:
        satrlar.append("<i>Hali sotuv yo'q.</i>")
    for admin_id, soni, summa in sorted(qatorlar, key=lambda q: q[2], reverse=True):
        u = (await session.execute(
            select(User).where(User.id == admin_id))).scalar_one_or_none()
        ism = (u.first_name or str(u.tg_user_id)) if u else f"#{admin_id}"
        satrlar.append(f"• <b>{_h(ism)}</b> — {soni} ta · {O.pul(summa)}")
    await callback.answer()
    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))


@router.callback_query(F.data == "as:obunalar")
async def cb_obunalar(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    ruxsat = await _fanlari(session, user)
    so = (select(UserSubjectSubscription.source,
                 func.count(UserSubjectSubscription.id))
          .where(UserSubjectSubscription.status == "active")
          .group_by(UserSubjectSubscription.source))
    if ruxsat is not None:
        so = so.where(UserSubjectSubscription.subject_id.in_(list(ruxsat) or [-1]))

    nomlar = {"sale": "🧾 Sotuv orqali", "manual_admin": "✋ Qo'lda berilgan",
              "legacy_premium": "📦 Eski premium", "promocode": "🎟 Promokod"}
    satrlar = ["💎 <b>Obunalar</b>\n"]
    for manba, soni in (await session.execute(so)).all():
        satrlar.append(f"{nomlar.get(manba, manba)}: <b>{soni}</b>")
    await callback.answer()
    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))


@router.callback_query(F.data == "as:royxat")
async def cb_royxat(callback: CallbackQuery, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    from bot.models_sotuv import Customer

    ruxsat = await _fanlari(session, user)
    so = (select(Sale, Customer).join(Customer, Customer.id == Sale.customer_id)
          .order_by(Sale.created_at.desc()).limit(20))
    if ruxsat is not None:
        so = so.where(Sale.subject_id.in_(list(ruxsat) or [-1]))

    qatorlar = (await session.execute(so)).all()
    satrlar = ["🧾 <b>Oxirgi sotuvlar</b>\n"]
    if not qatorlar:
        satrlar.append("<i>Hali sotuv yo'q.</i>")
    for s, m in qatorlar:
        belgi = "📚" if (s.product == "kitob") else "🎓"
        satrlar.append(f"• {belgi} {_h(m.toliq_ism or m.phone or '—')} — "
                       f"{O.pul(s.amount_paid)} <i>{O.sana(s.created_at)}</i>"
                       + (f" · {_h(s.product_name)}" if s.product_name and s.product == "kitob" else ""))
    await callback.answer()
    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))


# ─────────────────────────── Excel ───────────────────────────

HISOBOTLAR = (("sotuvlar", "🧾 Sotuvlar"),
              ("obunalar", "💎 Obunalar"),
              ("adminlar", "👤 Sotuv adminlari"))


@router.callback_query(F.data == "as:excel")
async def cb_excel(callback: CallbackQuery, session, user: User):
    h = await H.yukla(session, user)
    if not (h.bosh_admin or h.qila_oladimi("can_export")):
        await callback.answer("Eksport huquqi yo'q", show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        "📥 <b>Excel hisobot</b>\n\nQaysi hisobot?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"as:xl:{kod}")]
            for kod, nom in HISOBOTLAR] + [[ORQAGA]]))


@router.callback_query(F.data.startswith("as:xl:"))
async def cb_excel_davr(callback: CallbackQuery, session, user: User):
    tur = callback.data.split(":")[2]
    await callback.answer()
    await callback.message.edit_text(
        "📥 <b>Davr?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"as:xlv:{tur}:{kod}")]
            for kod, nom, _k in SX.DAVRLAR] + [[ORQAGA]]))


@router.callback_query(F.data.startswith("as:xlv:"))
async def cb_excel_yasa(callback: CallbackQuery, session, user: User):
    _, _, tur, davr = callback.data.split(":")
    h = await H.yukla(session, user)
    if not (h.bosh_admin or h.qila_oladimi("can_export")):
        await callback.answer("Eksport huquqi yo'q", show_alert=True)
        return

    ruxsat = await _fanlari(session, user)
    await callback.answer("Yasalmoqda…")
    try:
        if tur == "obunalar":
            fayl, soni = await SX.obunalar(session, fan_idlari=ruxsat)
        elif tur == "adminlar":
            fayl, soni = await SX.sotuv_adminlari(session, fan_idlari=ruxsat, davr=davr)
        else:
            fayl, soni = await SX.sotuvlar(session, fan_idlari=ruxsat, davr=davr)
    except Exception:
        log.exception("Excel yasalmadi")
        await callback.message.answer("❌ Hisobot yasalmadi.")
        return

    if not soni:
        await callback.message.answer(
            f"<i>{SX.DAVR_NOMLARI.get(davr, davr)} davrida yozuv yo'q.</i>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))
        return

    await callback.message.answer_document(
        BufferedInputFile(fayl, filename=SX.fayl_nomi(tur, davr)),
        caption=f"📥 <b>{tur}</b> · {SX.DAVR_NOMLARI.get(davr, davr)} · {soni} qator")
