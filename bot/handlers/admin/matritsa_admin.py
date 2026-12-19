# -*- coding: utf-8 -*-
"""Xatolar matritsasi va tahlil — admin va mutaxassis buyruqlari.

Buyruqlar:

    /matritsa            usul kesimi (o'z fani bo'yicha)
    /matritsa 170291853  bitta o'quvchining kesimi
    /oqsayotganlar       KIM qaysi mavzuda oqsayapti
    /zaif_savollar       qaysi SAVOL ko'pchilikni yiqityapti
    /savol 34848         bitta savolni kalit bilan ko'rish
    /hisobot             mutaxassis digestini shu zahoti ko'rish

Nega admin uchun. Matritsa o'quvchiga ko'rsatiladigan narsa emas: unda
o'nlab usul nomi va foizlar bor, o'quvchi undan qo'rqadi. Admin va
mutaxassis esa aynan shundan ish rejasini tuzadi — qaysi usulni qayta
tushuntirish kerakligi shu yerdan ko'rinadi.

FAN CHEKLOVI. Mutaxassis va video admin faqat o'ziga biriktirilgan fanni
ko'radi (`rollar.faol_fan`). Fizika mutaxassisiga tarix o'quvchilarining
ro'yxati kerak emas — u ro'yxatni to'ldirib, o'z fanidagi oqsayotgan
o'quvchini ko'zdan yashiradi. Admin va bosh admin uchun cheklov yo'q.

Rol berish bu yerda emas: u faqat BOSH ADMIN qo'lida
(`bot/handlers/admin/rol_panel.py`, `/rol` va `/jamoa`).
"""
from __future__ import annotations

import html
import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import select

from bot.database import Subject, Test, Topic, User
from bot.services import matritsa as mx
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()


def _koradimi(user: User) -> bool:
    """Tahlilni ko'rish huquqi: mutaxassis, admin, bosh admin."""
    return rollar.mutaxassis_mi(user)


async def _fan(session, user: User) -> tuple[int | None, str]:
    """Xodim hozir qaysi fan bilan ishlayapti — id va nomi.

    Admin uchun `faol_fan` o'zi tanlagan joriy fanni beradi; u fanni
    almashtirsa, tahlil ham o'sha fanga o'tadi. Mutaxassis uchun bu —
    biriktirilgan fan va uni o'zgartira olmaydi.
    """
    fan_id = rollar.faol_fan(user)
    if not fan_id:
        return None, "hamma fan"
    fan = (await session.execute(
        select(Subject).where(Subject.id == fan_id))).scalar_one_or_none()
    return fan_id, (fan.name_uz_lat if fan else f"fan #{fan_id}")


def _tugmalar() -> InlineKeyboardMarkup:
    """Tahlil ekranlari orasida o'tish — buyruq yozib o'tirmasin."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📉 Kim oqsayapti",
                              callback_data="mx:oqsayotganlar")],
        [InlineKeyboardButton(text="🧪 Zaif savollar",
                              callback_data="mx:savollar")],
        [InlineKeyboardButton(text="📊 Usul kesimi", callback_data="mx:usul")],
    ])


# ─────────────────────────── USUL KESIMI ───────────────────────────

@router.message(Command("matritsa"))
async def cmd_matritsa(message: Message, command: CommandObject,
                       session, user: User):
    if not _koradimi(user):
        return

    arg = (command.args or "").strip()
    nishon: User | None = None
    if arg:
        if not arg.isdigit():
            await message.answer("Foydalanish: <code>/matritsa 1702918533</code>")
            return
        nishon = (await session.execute(
            select(User).where(User.tg_user_id == int(arg)))).scalar_one_or_none()
        if nishon is None:
            await message.answer(f"❌ <code>{arg}</code> — bunday o'quvchi topilmadi.")
            return

    fan_id, fan_nomi = await _fan(session, user)
    qatorlar, daraja = await mx.kesim(
        session, user_id=nishon.id if nishon else None, subject_id=fan_id)
    sarlavha = (f"{nishon.first_name or 'Ismsiz'} — xatolar matritsasi"
                if nishon else f"Xatolar matritsasi · {fan_nomi}")
    await message.answer(mx.matn(qatorlar, sarlavha, daraja=daraja),
                         reply_markup=_tugmalar())


@router.callback_query(F.data == "mx:usul")
async def cb_usul(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Faqat mutaxassis va admin", show_alert=True)
        return
    fan_id, fan_nomi = await _fan(session, user)
    qatorlar, daraja = await mx.kesim(session, subject_id=fan_id)
    await callback.message.answer(
        mx.matn(qatorlar, f"Xatolar matritsasi · {fan_nomi}", daraja=daraja),
        reply_markup=_tugmalar())
    await callback.answer()


# ─────────────────────── KIM OQSAYAPTI ───────────────────────

@router.message(Command("oqsayotganlar"))
@router.message(F.text == "📉 Kim oqsayapti")
async def cmd_oqsayotganlar(message: Message, session, user: User):
    if not _koradimi(user):
        return
    fan_id, fan_nomi = await _fan(session, user)
    qatorlar = await mx.oqsayotganlar(session, subject_id=fan_id)
    await message.answer(
        mx.oqsayotganlar_matni(qatorlar, f"Kim oqsayapti · {fan_nomi} · 30 kun"),
        reply_markup=_tugmalar())


@router.callback_query(F.data == "mx:oqsayotganlar")
async def cb_oqsayotganlar(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Faqat mutaxassis va admin", show_alert=True)
        return
    fan_id, fan_nomi = await _fan(session, user)
    qatorlar = await mx.oqsayotganlar(session, subject_id=fan_id)
    await callback.message.answer(
        mx.oqsayotganlar_matni(qatorlar, f"Kim oqsayapti · {fan_nomi} · 30 kun"),
        reply_markup=_tugmalar())
    await callback.answer()


# ─────────────────────── QAYSI SAVOL YIQITYAPTI ───────────────────────

@router.message(Command("zaif_savollar"))
@router.message(F.text == "🧪 Zaif savollar")
async def cmd_zaif_savollar(message: Message, session, user: User):
    if not _koradimi(user):
        return
    fan_id, fan_nomi = await _fan(session, user)
    qatorlar = await mx.zaif_savollar(session, subject_id=fan_id)
    await message.answer(
        mx.zaif_savollar_matni(qatorlar, f"Zaif savollar · {fan_nomi} · 90 kun")
        + "\n\n<i>Savolni ko'rish: <code>/savol &lt;id&gt;</code></i>",
        reply_markup=_tugmalar())


@router.callback_query(F.data == "mx:savollar")
async def cb_savollar(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Faqat mutaxassis va admin", show_alert=True)
        return
    fan_id, fan_nomi = await _fan(session, user)
    qatorlar = await mx.zaif_savollar(session, subject_id=fan_id)
    await callback.message.answer(
        mx.zaif_savollar_matni(qatorlar, f"Zaif savollar · {fan_nomi} · 90 kun")
        + "\n\n<i>Savolni ko'rish: <code>/savol &lt;id&gt;</code></i>",
        reply_markup=_tugmalar())
    await callback.answer()


# ─────────────────────── BITTA SAVOLNI KO'RISH ───────────────────────

@router.message(Command("savol"))
async def cmd_savol(message: Message, command: CommandObject,
                    session, user: User):
    """Savolni kaliti bilan ko'rsatadi — «kalit xato» shubhasini tekshirish uchun.

    Zaif savollar ro'yxati «bu savolda kalit noto'g'ri bo'lishi mumkin»
    deydi; tekshirish uchun savolni bazadan ochib ko'rish kerak. Usiz
    ogohlantirish quruq qoladi.
    """
    if not _koradimi(user):
        return
    arg = (command.args or "").strip()
    if not arg.isdigit():
        await message.answer("Foydalanish: <code>/savol 34848</code>")
        return

    test = (await session.execute(
        select(Test).where(Test.id == int(arg)))).scalar_one_or_none()
    if test is None:
        await message.answer(f"❌ <code>{arg}</code> — bunday savol yo'q.")
        return

    topic = (await session.execute(
        select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()

    satrlar = [f"🧪 <b>Savol #{test.id}</b>",
               f"<i>{html.escape(topic.name_uz_lat if topic else '—')}</i>", "",
               html.escape(test.question_text or "—"), ""]
    for variant in (test.options or []):
        belgi = "✅" if variant.get("id") == test.correct_option_id else "▫️"
        satrlar.append(f"{belgi} <b>{html.escape(str(variant.get('id')))})</b> "
                       f"{html.escape(str(variant.get('text', '')))}")
    if test.explanation:
        satrlar += ["", f"<b>Tushuntirish:</b> {html.escape(test.explanation)}"]
    satrlar += ["", f"<i>Manba: {html.escape(test.source or '—')} · "
                    f"urinish: {test.total_attempts or 0} · "
                    f"to'g'ri: {test.correct_attempts or 0}</i>"]

    await message.answer("\n".join(satrlar))


# ─────────────────────────── DIGEST ───────────────────────────

@router.message(Command("hisobot"))
async def cmd_hisobot(message: Message, session, user: User):
    """Mutaxassis digestini kutmasdan ko'rish."""
    if not _koradimi(user):
        return
    fan_id, _ = await _fan(session, user)
    await message.answer(await mx.digest(session, subject_id=fan_id),
                         reply_markup=_tugmalar())
