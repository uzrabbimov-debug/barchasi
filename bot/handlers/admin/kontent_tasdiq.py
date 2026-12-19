# -*- coding: utf-8 -*-
"""«✅ Tasdiq navbati» — fan admini mutaxassis kontentini ko'rib chiqadi.

61-band. Video yuklangach u DARROV efirga chiqib ketardi. Endi
`KONTENT_MODERATSIYA` yoqiq bo'lsa u navbatga tushadi va shu yerda
tasdiqlanadi yoki SABAB bilan qaytariladi.

FAN IZOLYATSIYASI. Navbat kanonik huquq zanjiridan olinadi
(`huquq.hal_qil` → `can_manage_content` fanlari): fizika admini
tarix videosini ko'rmaydi ham, tasdiqlay ham olmaydi. Ro'yxat
`moderatsiya.navbat` da fan bo'yicha KESIB beriladi — ekran
filtrlaydi degan ishonchga tayanilmaydi.

Har qaror `admin_audit_log` ga tushadi (71-band).
"""
from __future__ import annotations

import logging
from typing import Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import select

from bot.database import Lesson, Topic, User
from bot.services.kontent import moderatsiya as mod

log = logging.getLogger(__name__)
router = Router()


class RadEtish(StatesGroup):
    sabab = State()


async def _fanlarim(session, user: User) -> Optional[list[int]]:
    """Qaysi fanlarni tasdiqlay oladi. `None` — hammasi (bosh admin)."""
    from bot.services.sotuv import huquq as H

    # `yukla` USER ob'ektini oladi (tg id ni emas): u keshni
    # `user` da saqlaydi va bir yangilanishda bir marta o'qiydi.
    h = await H.yukla(session, user)
    if getattr(h, "bosh_admin", False):
        return None
    fanlar = h.fanlari("can_manage_content")
    return None if fanlar is None else sorted(fanlar)


def _tugmalar(dars: Lesson) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Tasdiqlash",
                             callback_data=f"md:ok:{dars.id}"),
        InlineKeyboardButton(text="🚫 Qaytarish",
                             callback_data=f"md:no:{dars.id}"),
    ]])


async def _kora_oladimi(session, user: User, dars: Lesson) -> bool:
    """Shu darsni ko'rish/hal qilish huquqi bormi (fan bo'yicha)."""
    fanlar = await _fanlarim(session, user)
    if fanlar is None:
        return True
    if not fanlar:
        return False
    fan = (await session.execute(
        select(Topic.subject_id).where(Topic.id == dars.topic_id)
    )).scalar_one_or_none()
    return bool(fan) and int(fan) in fanlar


@router.message(Command("tasdiq"))
async def cmd_navbat(message: Message, session, user: User):
    fanlar = await _fanlarim(session, user)
    if fanlar is not None and not fanlar:
        await message.answer("🔒 Kontent tasdiqlash huquqi yo'q.")
        return

    darslar = await mod.navbat(session, fanlar=fanlar)
    if not darslar:
        holat = ("" if mod.yoqilganmi() else
                 "\n\n<i>Moderatsiya rejimi o'chiq: yangi video darrov "
                 "efirga chiqmoqda.</i>")
        await message.answer("✅ Tasdiq navbati bo'sh." + holat)
        return

    await message.answer(f"⏳ <b>Tasdiq navbati</b> — {len(darslar)} ta")
    for dars in darslar:
        await message.answer(
            f"🎬 <b>{(dars.title or '')[:120]}</b>\n"
            f"<i>mavzu {dars.topic_id} · dars {dars.id}</i>",
            reply_markup=_tugmalar(dars))


@router.callback_query(F.data.startswith("md:ok:"))
async def cb_tasdiqla(callback: CallbackQuery, session, user: User):
    dars = await session.get(Lesson, int(callback.data.split(":")[2]))
    if dars is None or not await _kora_oladimi(session, user, dars):
        await callback.answer("Bu kontent sizning faningizda emas",
                              show_alert=True)
        return

    await mod.tasdiqla(session, dars, kim=callback.from_user.id)
    await session.commit()
    await callback.answer("Tasdiqlandi")
    try:
        await callback.message.edit_text(
            f"✅ <b>{(dars.title or '')[:120]}</b> — tasdiqlandi, efirda.")
    except Exception:
        pass


@router.callback_query(F.data.startswith("md:no:"))
async def cb_rad_sora(callback: CallbackQuery, state: FSMContext,
                      session, user: User):
    """Qaytarish SABAB so'raydi: mutaxassis nimani tuzatishni bilsin."""
    dars = await session.get(Lesson, int(callback.data.split(":")[2]))
    if dars is None or not await _kora_oladimi(session, user, dars):
        await callback.answer("Bu kontent sizning faningizda emas",
                              show_alert=True)
        return
    await state.set_state(RadEtish.sabab)
    await state.update_data(dars_id=dars.id)
    await callback.message.answer(
        "🚫 <b>Qaytarish sababi?</b>\nBir jumla yozing. Bekor qilish: /bekor")
    await callback.answer()


@router.message(RadEtish.sabab, F.text)
async def msg_rad_sabab(message: Message, state: FSMContext,
                        session, user: User):
    matn = (message.text or "").strip()
    if matn.lower() in ("/bekor", "/cancel", "bekor"):
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    dars_id = (await state.get_data()).get("dars_id")
    dars = await session.get(Lesson, int(dars_id or 0))
    if dars is None or not await _kora_oladimi(session, user, dars):
        await state.clear()
        await message.answer("❌ Dars topilmadi.")
        return

    if not await mod.rad_et(session, dars, kim=message.from_user.id,
                            sabab=matn):
        await message.answer("Sabab bo'sh — qayta yozing.")
        return
    await session.commit()
    await state.clear()
    await message.answer(
        f"🚫 <b>{(dars.title or '')[:120]}</b> qaytarildi.\n"
        f"<i>{matn[:200]}</i>")
