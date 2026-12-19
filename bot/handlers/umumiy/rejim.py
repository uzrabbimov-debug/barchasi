# -*- coding: utf-8 -*-
"""🔄 Rejim tanlash — bir odamda bir nechta rol bo'lganda.

MUAMMO. Eski tizimda `users.role` bitta satr edi va `/start`
bosganda kod shu satrga qarab BITTA panel ochardi. Matematika
mutaxassisi ayni paytda matematika sotuvchisi ham bo'lsa, u
ikkinchi ishini umuman ko'rmasdi.

ENDI. Kirishda odamning barcha rollari ko'rsatiladi va u qaysi
ishni qilishini o'zi tanlaydi. Har panelda «🔄 Rejimni almashtirish»
turadi, ya'ni orqaga qaytish uchun `/start` yozish shart emas.

Bitta rol bo'lsa tanlov ekrani KO'RSATILMAYDI — ortiqcha bosish
bo'lardi; odam to'g'ridan-to'g'ri o'z paneliga tushadi.

O'QUVCHI REJIMI har rolda bor va u sinov rejimi: urinishlar
statistikaga yozilmaydi (`bot/services/umumiy/preview.py`).
"""
from __future__ import annotations

from html import escape as _h

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User
from bot.models_sotuv import (EXPERT, SALES_ADMIN, SUBJECT_ADMIN, SUPER_ADMIN,
                              VIDEO_ADMIN)
from bot.services.sotuv import huquq as H
from bot.services.umumiy import preview as P

router = Router()


def _tanlov_kb(huquq: H.Huquq) -> InlineKeyboardMarkup:
    qatorlar = [[InlineKeyboardButton(text=matn, callback_data=f"rejim:{rol}")]
                for rol, matn in huquq.tugmalar()]
    qatorlar.append([InlineKeyboardButton(text="👤 O'quvchi rejimi",
                                          callback_data="rejim:oquvchi")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def rejim_ekrani(nishon, session, user: User, tahrir: bool = False) -> bool:
    """Rejim tanlash ekrani. Qaytaradi: ko'rsatildimi.

    Xodim bo'lmasa yoki roli bitta bo'lsa `False` qaytadi — u holda
    chaqiruvchi o'z yo'lidan davom etadi.
    """
    huquq = await H.yukla(session, user)
    if not huquq.kop_rolli:
        return False

    matn = (
        "🧠 <b>UZZEHN</b>\n\n"
        f"Assalomu alaykum, {_h(user.first_name or 'ustoz')}!\n\n"
        "Sizda bir nechta vazifa bor. Qaysi biri bilan ishlaymiz?"
    )
    kb = _tanlov_kb(huquq)
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return True
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)
    return True


@router.callback_query(F.data == "rejim:tanla")
async def cb_tanla(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.answer()
    if not await rejim_ekrani(callback.message, session, user, tahrir=True):
        # Bitta rol — to'g'ridan-to'g'ri paneliga.
        await ochib_ber(callback.message, state, session, user,
                        (await H.yukla(session, user)).rollar[:1] or ["oquvchi"])


@router.callback_query(F.data.startswith("rejim:"))
async def cb_rejim(callback: CallbackQuery, state: FSMContext, session, user: User):
    rol = callback.data.split(":", 1)[1]
    if rol == "tanla":
        return  # yuqoridagi handler ushlaydi
    await state.clear()
    await callback.answer()
    await ochib_ber(callback.message, state, session, user, [rol])


async def ochib_ber(nishon, state: FSMContext, session, user: User,
                    rollar: list[str]) -> None:
    """Tanlangan rejimni ochadi."""
    rol = rollar[0] if rollar else "oquvchi"
    huquq = await H.yukla(session, user)

    if rol == "oquvchi":
        await _oquvchi_rejimi(nishon, session, user)
        return

    # Tanlangan rol haqiqatan bormi — tugma eski xabarda qolgan
    # bo'lishi va rol allaqachon olib qo'yilgan bo'lishi mumkin.
    if not huquq.rol_bormi(rol):
        await nishon.answer("Bu rejim sizda yo'q.")
        return

    # Rejimga kirilganda o'quvchi sinov rejimi o'chadi: xodim
    # ishga qaytdi, urinishlari endi baribir yozilmasligi kerak
    # emas — u endi o'quvchi emas.
    await P.ochir(session, user)

    if rol == SALES_ADMIN:
        from bot.handlers.sotuv.sotuv_panel import sotuv_paneli
        await sotuv_paneli(nishon, session, user, state)
        return

    if rol == EXPERT:
        from bot.handlers.ekspert.mutaxassis_panel import mutaxassis_paneli
        await mutaxassis_paneli(nishon, session, user, state)
        return

    if rol == VIDEO_ADMIN:
        from bot.handlers.ekspert.expert_panel import expert_menu, _blocks_view
        from bot.services import rollar as _rl
        await nishon.answer(
            "🎬 <b>Kontent admini</b>\n\n"
            "Mavzularga video dars joylaysiz.",
            reply_markup=expert_menu())
        text, kb = await _blocks_view(session, _rl.faol_fan(user))
        await nishon.answer(text, reply_markup=kb)
        return

    if rol in (SUPER_ADMIN, SUBJECT_ADMIN):
        from bot.handlers.admin.admin_menyu import admin_bosh_sahifa
        await admin_bosh_sahifa(nishon, session, user)
        return

    await nishon.answer("Bu rejim hali tayyor emas.")


async def _oquvchi_rejimi(nishon, session, user: User) -> None:
    """Sinov rejimi — urinishlar statistikaga yozilmaydi."""
    from bot.handlers.umumiy.common import _menu_for

    await P.yoq(session, user)
    await nishon.answer(
        "👤 <b>O'quvchi rejimi</b>\n\n"
        "Botni o'quvchi ko'zi bilan ko'ryapsiz.\n\n"
        "<i>Bu rejimdagi javoblaringiz HECH QAYERGA yozilmaydi: "
        "statistika, Zehan Coin, streak, reyting va mock chegarasi "
        "tegilmaydi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Admin rejimiga qaytish",
                                  callback_data="rejim:tanla")]]))
    await nishon.answer("Bosh menyu 👇", reply_markup=await _menu_for(session, user))


@router.message(F.text == "🔙 Admin rejimi")
async def msg_qaytish(message: Message, state: FSMContext, session, user: User):
    """Reply klaviaturadagi qaytish tugmasi."""
    huquq = await H.yukla(session, user)
    if not huquq.xodimmi:
        return
    await P.ochir(session, user)
    await state.clear()
    if not await rejim_ekrani(message, session, user):
        await ochib_ber(message, state, session, user, huquq.rollar[:1])
