# -*- coding: utf-8 -*-
"""O'qituvchi savollarni tasodifiy tekshirib chiqadi (1-band).

Nega kerak. Bazada 30 mingdan ortiq savol bor va ularning hammasi
inson ko'zi bilan ko'rilmagan. Xato savol jimgina ishlab turadi:
o'quvchi to'g'ri yechadi, lekin «noto'g'ri» oladi — va o'zini ayblaydi.
Bitta xato savol yuzlab odamni adashtiradi.

Oqim: tugma bosiladi → tasodifiy TEKSHIRILMAGAN savol chiqadi →
o'qituvchi «✅ To'g'ri» yoki «🚫 Xato» deydi. Xato savol darhol
ro'yxatdan olinadi (o'chirilmaydi — tiklash mumkin).

Kim tekshiradi: admin, bosh admin va mutaxassis. Video admin — yo'q,
uning ishi boshqa.
"""
from __future__ import annotations

import logging
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message,
)
from sqlalchemy import func, select

from bot.database import Test, Topic, User
from bot.services import latex_render, rollar

log = logging.getLogger(__name__)
router = Router()

TUGMA = "🔍 Testlarni tekshirish"


def _huquq(user: User) -> bool:
    return rollar.mutaxassis_mi(user)


def _kb(test_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ To'g'ri",
                              callback_data=f"tt:ok:{test_id}"),
         InlineKeyboardButton(text="🚫 Xato",
                              callback_data=f"tt:xato:{test_id}")],
        [InlineKeyboardButton(text="⏭ Keyingisi", callback_data="tt:keyingi")],
    ])


async def _tasodifiy_savol(session, user: User) -> Test | None:
    """Hali tekshirilmagan tasodifiy savol.

    `ORDER BY random()` ishlatilmaydi: 30 mingta qatorni saralash
    sekin. Avval nechta mos savol borligi sanaladi, so'ng tasodifiy
    o'rindagi bittasi olinadi.
    """
    import random

    sorov = select(Test).where(Test.is_published.is_(True),
                               Test.reviewed_at.is_(None))
    fan = rollar.fan_cheklovi(user)
    if fan:
        sorov = sorov.where(Test.topic_id.in_(
            select(Topic.id).where(Topic.subject_id == fan)))

    soni = (await session.execute(
        select(func.count()).select_from(sorov.subquery()))).scalar() or 0
    if soni == 0:
        return None
    return (await session.execute(
        sorov.offset(random.randrange(soni)).limit(1))).scalar_one_or_none()


async def _savolni_korsat(xabar: Message, session, user: User) -> None:
    test = await _tasodifiy_savol(session, user)
    if test is None:
        await xabar.answer("✅ Tekshirilmagan savol qolmadi — rahmat!")
        return

    topic = (await session.execute(
        select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()

    qolgan = (await session.execute(
        select(func.count()).select_from(Test).where(
            Test.is_published.is_(True),
            Test.reviewed_at.is_(None)))).scalar() or 0

    variantlar = ""
    try:
        variantlar = "\n".join(
            f"<b>{o['id']})</b> "
            f"{latex_render.to_unicode_inline(o['text'])}"
            for o in (test.options or []))
    except Exception:
        pass

    izoh = latex_render.to_unicode_inline(test.explanation or "")[:400]
    matn = (
        f"🔍 <b>Savol tekshiruvi</b> · <code>{test.id}</code>\n"
        f"<i>{topic.name_uz_lat if topic else '—'} · "
        f"tekshirilmagan: {qolgan}</i>\n\n"
        f"{latex_render.to_unicode_inline(test.question_text)}\n\n"
        f"{variantlar}\n\n"
        f"To'g'ri javob: <b>{test.correct_option_id}</b>\n"
        f"💡 {izoh or '<i>yechim yozilmagan</i>'}"
    )
    await xabar.answer(matn, reply_markup=_kb(test.id))


@router.message(Command("tekshir"))
@router.message(F.text == TUGMA)
async def cmd_tekshir(message: Message, session, user: User):
    if not _huquq(user):
        return
    await _savolni_korsat(message, session, user)


@router.callback_query(F.data == "tt:keyingi")
async def cb_keyingi(callback: CallbackQuery, session, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.answer()
    await _savolni_korsat(callback.message, session, user)


@router.callback_query(F.data.startswith("tt:ok:"))
async def cb_togri(callback: CallbackQuery, session, user: User):
    """Savol to'g'ri — belgilanadi va boshqa chiqmaydi."""
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if test:
        test.reviewed_at = datetime.utcnow()
        test.reviewed_by = user.id
        await session.commit()

    await callback.answer("✅ Belgilandi")
    await _savolni_korsat(callback.message, session, user)


@router.callback_query(F.data.startswith("tt:xato:"))
async def cb_xato(callback: CallbackQuery, session, user: User):
    """Savolda xato — ro'yxatdan olinadi (o'chirilmaydi)."""
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if test:
        test.is_published = False
        test.reviewed_at = datetime.utcnow()
        test.reviewed_by = user.id
        await session.commit()
        log.info("Savol yopildi: %s (tekshiruvchi %s)", test_id, user.tg_user_id)

    await callback.answer("🚫 Savol yopildi", show_alert=True)
    await _savolni_korsat(callback.message, session, user)
