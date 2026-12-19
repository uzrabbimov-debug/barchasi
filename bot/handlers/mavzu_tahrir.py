# -*- coding: utf-8 -*-
"""Mavzu va qism-mavzularni bot ichidan tahrirlash (6-band).

Nega kerak. Mavzu nomlari va qism-mavzular Excel'dan import qilingan:
ular orasida xato yozilgani, uzun ketgani yoki umuman noto'g'ri
joylashgani bor. Ularni tuzatish uchun hozircha bazaga qo'l bilan
kirish kerak edi — ya'ni amalda hech kim tuzatmasdi.

Endi mavzu ekranida «✏️ Tahrirlash» tugmasi turadi: nomni
o'zgartirish, qism-mavzu qo'shish yoki nomini tuzatish — hammasi
botdan.

Kim: FAQAT ADMIN va bosh admin (06.09.2026 talabi). Ilgari mutaxassis
va o'z fanidagi video admin ham tahrirlay olardi.
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message,
)
from sqlalchemy import func, select

from bot.database import Subtopic, Test, Topic, User
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()


class MavzuTahrir(StatesGroup):
    nom_kutilmoqda = State()
    qism_nomi_kutilmoqda = State()
    qism_tahrir_kutilmoqda = State()


def _huquq(user: User, subject_id: int | None = None) -> bool:
    """FAQAT ADMIN (06.09.2026 talabi).

    Ilgari mutaxassis va o'z fanidagi video admin ham tahrirlay
    olardi. Mavzu va qism nomlari — fanning tuzilishi: ular bo'yicha
    savollar, nazariya PDF lari va o'quv yo'li bog'langan. Uni bir
    necha qo'l o'zgartirsa, nima qachon o'zgargani izsiz qoladi.

    Tekshiruv TUGMANI YASHIRISHGA tayanmaydi: `mt:` callback'ini
    qo'lda yuborish mumkin, shuning uchun har handler shu yerdan
    o'tadi.
    """
    return rollar.admin_mi(user)


def tahrir_tugmasi(topic_id: int) -> InlineKeyboardButton:
    return InlineKeyboardButton(text="✏️ Tahrirlash",
                                callback_data=f"mt:menu:{topic_id}")


async def _menyu(xabar, session, topic_id: int, edit: bool = False) -> None:
    topic = (await session.execute(
        select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if topic is None:
        await xabar.answer("Mavzu topilmadi")
        return

    qismlar = (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()
    savol = (await session.execute(
        select(func.count()).select_from(Test)
        .where(Test.topic_id == topic_id))).scalar() or 0

    satrlar = [f"✏️ <b>{topic.name_uz_lat}</b>",
               f"<i>{len(qismlar)} qism-mavzu · {savol} savol</i>", ""]
    for q in qismlar[:15]:
        satrlar.append(f"   • {q.name}")
    if len(qismlar) > 15:
        satrlar.append(f"   <i>…yana {len(qismlar) - 15} ta</i>")

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Mavzu nomini o'zgartirish",
                              callback_data=f"mt:nom:{topic_id}")],
        [InlineKeyboardButton(text="➕ Qism-mavzu qo'shish",
                              callback_data=f"mt:qosh:{topic_id}")],
        [InlineKeyboardButton(text="✏️ Qism-mavzu nomini tuzatish",
                              callback_data=f"mt:qismlar:{topic_id}")],
        [InlineKeyboardButton(text="⬅️ Mavzuga qaytish",
                              callback_data=f"jrn:topic:{topic_id}")],
    ])

    matn = "\n".join(satrlar)
    if edit:
        try:
            await xabar.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await xabar.answer(matn, reply_markup=kb)


@router.callback_query(F.data.startswith("mt:menu:"))
async def cb_menyu(callback: CallbackQuery, state: FSMContext,
                   session, user: User):
    topic_id = int(callback.data.split(":")[2])
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await _menyu(callback.message, session, topic_id, edit=True)


# ---------------------------------------------------------------------------
# Mavzu nomi
# ---------------------------------------------------------------------------

@router.callback_query(F.data.startswith("mt:nom:"))
async def cb_nom_sora(callback: CallbackQuery, state: FSMContext, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    topic_id = int(callback.data.split(":")[2])
    await state.set_state(MavzuTahrir.nom_kutilmoqda)
    await state.update_data(mt_topic=topic_id)
    await callback.answer()
    await callback.message.answer("📝 Mavzuning yangi nomini yozing:")


@router.message(MavzuTahrir.nom_kutilmoqda, F.text)
async def msg_nom(message: Message, state: FSMContext, session, user: User):
    # HUQUQ SHU YERDA HAM: holat (FSM) tahrirlash ochilgandan
    # keyin ham saqlanadi — roli o'zgargan odam eski holatda
    # turib ishni tugatib qo'yishi mumkin edi.
    if not _huquq(user):
        await state.clear()
        return
    nom = " ".join(message.text.strip().split())[:120]
    if len(nom) < 3:
        await message.answer("Nom juda qisqa. Qaytadan yozing:")
        return

    data = await state.get_data()
    topic = (await session.execute(
        select(Topic).where(Topic.id == data["mt_topic"]))).scalar_one_or_none()
    if topic is None:
        await state.clear()
        await message.answer("Mavzu topilmadi.")
        return

    eski = topic.name_uz_lat
    topic.name_uz_lat = nom
    await session.commit()
    await state.clear()
    log.info("Mavzu nomi: %s → %s (%s)", eski, nom, user.tg_user_id)

    await message.answer(f"✅ <b>{nom}</b>\n<i>oldingi: {eski}</i>")
    await _menyu(message, session, topic.id)


# ---------------------------------------------------------------------------
# Qism-mavzu qo'shish
# ---------------------------------------------------------------------------

@router.callback_query(F.data.startswith("mt:qosh:"))
async def cb_qism_qosh(callback: CallbackQuery, state: FSMContext, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    topic_id = int(callback.data.split(":")[2])
    await state.set_state(MavzuTahrir.qism_nomi_kutilmoqda)
    await state.update_data(mt_topic=topic_id)
    await callback.answer()
    await callback.message.answer("➕ Yangi qism-mavzu nomini yozing:")


@router.message(MavzuTahrir.qism_nomi_kutilmoqda, F.text)
async def msg_qism_qosh(message: Message, state: FSMContext, session, user: User):
    # HUQUQ SHU YERDA HAM: holat (FSM) tahrirlash ochilgandan
    # keyin ham saqlanadi — roli o'zgargan odam eski holatda
    # turib ishni tugatib qo'yishi mumkin edi.
    if not _huquq(user):
        await state.clear()
        return
    nom = " ".join(message.text.strip().split())[:120]
    if len(nom) < 3:
        await message.answer("Nom juda qisqa. Qaytadan yozing:")
        return

    data = await state.get_data()
    topic_id = data["mt_topic"]
    oxirgi = (await session.execute(
        select(func.max(Subtopic.order)).where(
            Subtopic.topic_id == topic_id))).scalar() or 0

    session.add(Subtopic(topic_id=topic_id, name=nom, order=oxirgi + 1))
    await session.commit()
    await state.clear()
    log.info("Qism-mavzu qo'shildi: %s (mavzu %s, %s)", nom, topic_id,
             user.tg_user_id)

    await message.answer(f"✅ Qo'shildi: <b>{nom}</b>")
    await _menyu(message, session, topic_id)


# ---------------------------------------------------------------------------
# Qism-mavzu nomini tuzatish
# ---------------------------------------------------------------------------

@router.callback_query(F.data.startswith("mt:qismlar:"))
async def cb_qismlar(callback: CallbackQuery, session, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    topic_id = int(callback.data.split(":")[2])
    qismlar = (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()
    if not qismlar:
        await callback.answer("Qism-mavzu yo'q", show_alert=True)
        return

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=q.name[:45],
                              callback_data=f"mt:qism:{q.id}")]
        for q in qismlar[:20]
    ] + [[InlineKeyboardButton(text="⬅️ Orqaga",
                               callback_data=f"mt:menu:{topic_id}")]])
    await callback.answer()
    await callback.message.answer("Qaysi qism-mavzu nomini tuzatamiz?",
                                  reply_markup=kb)


@router.callback_query(F.data.startswith("mt:qism:"))
async def cb_qism_tanla(callback: CallbackQuery, state: FSMContext,
                        session, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    qism_id = int(callback.data.split(":")[2])
    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer("Topilmadi", show_alert=True)
        return

    await state.set_state(MavzuTahrir.qism_tahrir_kutilmoqda)
    await state.update_data(mt_qism=qism_id, mt_topic=qism.topic_id)
    await callback.answer()
    await callback.message.answer(
        f"✏️ Hozirgi nom: <b>{qism.name}</b>\n\nYangi nomni yozing:")


@router.message(MavzuTahrir.qism_tahrir_kutilmoqda, F.text)
async def msg_qism_tahrir(message: Message, state: FSMContext,
                          session, user: User):
    # HUQUQ SHU YERDA HAM: holat (FSM) tahrirlash ochilgandan
    # keyin ham saqlanadi — roli o'zgargan odam eski holatda
    # turib ishni tugatib qo'yishi mumkin edi.
    if not _huquq(user):
        await state.clear()
        return
    nom = " ".join(message.text.strip().split())[:120]
    if len(nom) < 3:
        await message.answer("Nom juda qisqa. Qaytadan yozing:")
        return

    data = await state.get_data()
    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == data["mt_qism"]))).scalar_one_or_none()
    if qism is None:
        await state.clear()
        await message.answer("Qism-mavzu topilmadi.")
        return

    eski = qism.name
    qism.name = nom
    await session.commit()
    await state.clear()
    log.info("Qism-mavzu nomi: %s → %s (%s)", eski, nom, user.tg_user_id)

    await message.answer(f"✅ <b>{nom}</b>\n<i>oldingi: {eski}</i>")
    await _menyu(message, session, data["mt_topic"])
