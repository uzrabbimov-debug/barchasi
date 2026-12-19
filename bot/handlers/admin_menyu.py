# -*- coding: utf-8 -*-
"""Admin menyusi — hamma narsa tugma, buyruq yozish shart emas.

Muammo. Admin funksiyalari o'nlab buyruqqa tarqalgan edi:
`/panel`, `/rol`, `/jamoa`, `/matritsa`, `/hisobot`, `/mockadmin`,
`/grant`, `/kursvideo`… Ularni eslab qolish kerak edi va ba'zilari
argument talab qilardi (`/rol 1702918533 video 4`). Natijada admin
ekrani chalkash bo'lib qolgan.

Endi: pastda tugmalar. Har tugma o'sha bo'limni ochadi, rol berish esa
uch qadamli suhbatga aylandi — ID yoziladi, rol tugmadan tanlanadi,
video admin uchun fan ham tugmadan.

Kim nimani ko'radi — `bot/services/rollar.py` hal qiladi:
  bosh admin  hamma tugmalar
  admin       rol berishdan boshqasi
  video       faqat video bo'limi
  mutaxassis  faqat tahlil
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton,
    Message, ReplyKeyboardMarkup, ReplyKeyboardRemove,
)
from sqlalchemy import select

from bot.database import Subject, User
from bot.services import matritsa as mx
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()

# Tugma matnlari — bitta joyda, chunki ular ham klaviaturada, ham
# handler filtrida ishlatiladi.
T_JAMOA = "👥 Jamoa"
T_ROL = "🔑 Rol berish"
T_MATRITSA = "📊 Xatolar matritsasi"
T_HISOBOT = "🧑‍🏫 O'quvchilar hisoboti"
T_MOCK = "🎓 Mock testlar"
T_PREMIUM = "💎 Premium berish"
T_VIDEO = "🎬 Video joylash"
T_MARKAZ = "📈 Boshqaruv markazi"
T_BUYRUQ = "📋 Buyruqlar"
T_FAN = "🔀 Fan almashtirish"
T_CHIQISH = "⬅️ Oddiy menyu"


def admin_menyu(user: User) -> ReplyKeyboardMarkup:
    """Rolga qarab tugmalar to'plami."""
    qatorlar: list[list[KeyboardButton]] = []

    if rollar.mutaxassis_mi(user):
        from bot.handlers.test_tekshir import TUGMA as T_TEKSHIR

        qatorlar.append([KeyboardButton(text=T_MATRITSA),
                         KeyboardButton(text=T_HISOBOT)])
        qatorlar.append([KeyboardButton(text=T_TEKSHIR)])

    if rollar.admin_mi(user):
        qatorlar.append([KeyboardButton(text=T_MOCK),
                         KeyboardButton(text=T_PREMIUM)])
        qatorlar.append([KeyboardButton(text=T_MARKAZ)])

    if rollar.video_yuklay_oladi(user):
        qatorlar.append([KeyboardButton(text=T_VIDEO)])

    if rollar.bosh_admin_mi(user):
        qatorlar.append([KeyboardButton(text=T_JAMOA),
                         KeyboardButton(text=T_ROL)])

    # Admin ekranlari faqat FAOL FAN mavzularini ko'rsatadi — fanni shu
    # yerdan almashtiradi. Video adminda fan qat'iy biriktirilgan,
    # unga bu tugma kerak emas.
    if not rollar.fan_cheklovi(user):
        qatorlar.append([KeyboardButton(text=T_FAN)])
    if rollar.admin_mi(user):
        qatorlar.append([KeyboardButton(text=T_BUYRUQ)])
    qatorlar.append([KeyboardButton(text=T_CHIQISH)])
    return ReplyKeyboardMarkup(keyboard=qatorlar, resize_keyboard=True)


def _huquq_bormi(user: User) -> bool:
    return (rollar.mutaxassis_mi(user) or rollar.admin_mi(user)
            or rollar.video_yuklay_oladi(user))


@router.message(Command("admin"))
@router.message(Command("panel"))
@router.message(Command("panel2"))
@router.message(F.text == "👑 Admin")
async def cmd_admin_menyu(message: Message, state: FSMContext,
                          session, user: User):
    """Admin tugmalarini ochadi."""
    if not _huquq_bormi(user):
        # Oddiy foydalanuvchi: eski handlerlar javob bersin
        raise SkipHandler
    await state.clear()
    await message.answer(
        f"👑 <b>{rollar.tavsif(user)}</b>\n"
        f"{await _fan_qatori(session, user)}\n\nBo'limni tanlang 👇",
        reply_markup=admin_menyu(user))


async def _fan_qatori(session, user: User) -> str:
    """«Faol fan: Matematika» qatori.

    Admin qaysi fan ustida ishlayotganini bilmasa, mavzular ro'yxati
    to'satdan «boshqa fanniki» bo'lib ko'rinadi — aslida u shunchaki
    boshqa fanni tanlab qo'ygan bo'ladi.
    """
    fan = rollar.faol_fan(user)
    if not fan:
        return "<i>Fan tanlanmagan — 🔀 tugmasidan tanlang</i>"
    nom = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == fan))).scalar()
    qulf = " 🔒" if rollar.fan_cheklovi(user) else ""
    return f"<i>Faol fan: <b>{nom or fan}</b>{qulf}</i>"


@router.message(F.text == T_FAN)
async def btn_fan(message: Message, session, user: User):
    """Fanni almashtirish — admin ekranlari shu fanga qarab suziladi."""
    if not _huquq_bormi(user) or rollar.fan_cheklovi(user):
        return
    fanlar = (await session.execute(
        select(Subject).order_by(Subject.id))).scalars().all()
    await message.answer(
        "🔀 <b>Qaysi fan bilan ishlaymiz?</b>\n"
        "<i>Mavzular, videolar va testlar ro'yxati shu fan bo'yicha "
        "ko'rsatiladi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f.name_uz_lat,
                                  callback_data=f"setsubj:{f.id}")]
            for f in fanlar]))


@router.message(F.text == T_BUYRUQ)
async def btn_buyruqlar(message: Message, user: User):
    """Barcha admin buyruqlari — bitta ro'yxatda.

    Buyruqlar uch avlod kodda tarqalib ketgan (`/admin`, `/panel`,
    `/admin_pro`…). Ularni o'chirib tashlamaymiz — ba'zilari hali
    kerak — lekin admin ularni qidirib yurmasin.
    """
    if not rollar.admin_mi(user):
        return
    await message.answer("📋 <b>Admin buyruqlari</b>\n<i>Hammasi tugmada bor — bu ro'yxat eslatma uchun.</i>\n\n\n<b>Testlar va mavzular</b>\n<code>/tekshir</code> — savollarni tasodifiy tekshirish\n<code>/videos</code> — mavzu videolari\n<code>/grafik</code> — video qamrovi grafigi\n<code>/mavzular_holati</code> — mavzular bo'yicha holat\n\n<b>Mock testlar</b>\n<code>/mockadmin</code> — mock boshqaruvi\n\n<b>O'quvchilar</b>\n<code>/ber</code> — premium berish\n<code>/grant</code> — sertifikat berish\n<code>/revoke</code> — sertifikatni olib qo'yish\n<code>/user_info</code> — o'quvchi ma'lumoti\n<code>/kurs</code> — kursga qo'shish\n<code>/kurs_kim</code> — kurs a'zolari\n<code>/kurs_off</code> — kursdan chiqarish\n\n<b>Tahlil</b>\n<code>/matritsa</code> — xatolar matritsasi\n<code>/hisobot</code> — o'quvchilar hisoboti\n<code>/diagnostika</code> — tizim diagnostikasi\n\n<b>Jamoa</b>\n<code>/jamoa</code> — xodimlar ro'yxati\n<code>/rol</code> — rol berish (bosh admin)\n<code>/kanal</code> — video kanalini bog'lash\n\n<b>Eski panellar</b>\n<code>/panel</code> — boshqaruv markazi\n<code>/admin_pro</code> — kengaytirilgan panel\n<code>/create_promocode</code> — promokod yasash")


@router.message(F.text == T_CHIQISH)
async def cmd_chiqish(message: Message, state: FSMContext, session, user: User):
    from bot.handlers.common import _menu_for

    await state.clear()
    await message.answer("Oddiy menyu 👇",
                         reply_markup=await _menu_for(session, user))


# ---------------------------------------------------------------------------
# Tahlil bo'limlari
# ---------------------------------------------------------------------------

@router.message(F.text == T_MATRITSA)
async def btn_matritsa(message: Message, session, user: User):
    if not rollar.mutaxassis_mi(user):
        return
    qatorlar, daraja = await mx.kesim(session)
    await message.answer(
        mx.matn(qatorlar, "Xatolar matritsasi — hamma o'quvchilar",
                daraja=daraja),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🔍 Bitta o'quvchi bo'yicha",
                                 callback_data="amenu:oquvchi")]]))


@router.message(F.text == T_HISOBOT)
async def btn_hisobot(message: Message, session, user: User):
    if not rollar.mutaxassis_mi(user):
        return
    await message.answer(await mx.digest(session))


# ---------------------------------------------------------------------------
# Boshqa bo'limlar — mavjud handler'larga yo'naltirish
# ---------------------------------------------------------------------------

@router.message(F.text == T_MOCK)
async def btn_mock(message: Message, state: FSMContext, session, user: User):
    if not rollar.admin_mi(user):
        return
    from bot.handlers.mock_admin import cmd_mockadmin

    # Nishon `state` OLMAYDI — imzosi `(message, session, user)`.
    # Ilgari bu yerda `state` ham uzatilardi va tugma bosilganda
    # `TypeError` chiqardi. Xatoni global ushlagich yutgani uchun
    # admin ekranda HECH NARSA ko'rmasdi — tugma «o'lik» edi.
    await cmd_mockadmin(message, session, user)


@router.message(F.text == T_MARKAZ)
async def btn_markaz(message: Message, state: FSMContext, session, user: User):
    if not rollar.admin_mi(user):
        return
    from bot.handlers.admin_panel import cmd_panel

    # `cmd_panel` ham `state` olmaydi — yuqoridagi bilan bir xil xato.
    await cmd_panel(message, session, user)


class PremiumBerish(StatesGroup):
    kim_kutilmoqda = State()


@router.message(F.text == T_PREMIUM)
async def btn_premium(message: Message, state: FSMContext, session, user: User):
    """Premium berish — ID yoki @username so'raladi.

    Ilgari bu tugma faqat matn chiqarardi: «ID sini yozing». Yozilgan
    ID ni esa hech kim kutmasdi va bot «Buni tushunmadim» derdi.
    """
    if not rollar.admin_mi(user):
        return
    await state.set_state(PremiumBerish.kim_kutilmoqda)
    await message.answer(
        "💎 <b>Premium berish</b>\n\n"
        "O'quvchini yozing — <b>@username</b> yoki <b>Telegram ID</b>:\n"
        "<code>@fizikaruziyevadmin</code>\n<code>8885718176</code>\n\n"
        "<i>Bekor qilish: /bekor</i>")


@router.message(PremiumBerish.kim_kutilmoqda, F.text)
async def msg_premium_kim(message: Message, state: FSMContext,
                          session, user: User):
    """Yozilgan @username yoki ID bo'yicha o'quvchini topib, tarif so'raydi."""
    from bot.handlers.admin_grant import _kim, _topish, tarif_tugmalari

    matn = (message.text or "").strip()
    if matn.lower() in ("/bekor", "/cancel", "bekor"):
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_menyu(user))
        return

    if not rollar.admin_mi(user):
        await state.clear()
        return

    target = await _topish(session, matn)
    if target is None:
        await message.answer(
            f"❌ <code>{matn}</code> topilmadi.\n\n"
            "O'quvchi kamida bir marta botga <b>/start</b> bosgan bo'lishi "
            "kerak — shundagina bazada yozuvi bo'ladi.\n\n"
            "Boshqasini yozing yoki /bekor.")
        return

    await state.clear()
    await message.answer(
        f"💎 <b>{_kim(target)}</b>\nQaysi tarif?",
        reply_markup=tarif_tugmalari(target.id))


@router.message(F.text == T_VIDEO)
async def btn_video(message: Message, state: FSMContext, session, user: User):
    """«🎬 Video joylash» — bo'limlar ro'yxatini ochadi.

    Ilgari bu handler faqat menyuni QAYTA chiqarardi va ro'yxat
    ko'rinmasdi. Sabab: xuddi shu matnni `expert_flow.open_upload` ham
    ushlaydi, lekin `admin_menyu` routeri undan OLDIN ulanadi
    (`main.py`) — ya'ni ro'yxatli handler hech qachon ishlamasdi.
    Video admin tugmani bosardi, javobda o'sha menyuni ko'rardi va
    mavzular qayerdaligini topa olmasdi (skrinshot, 03.09.2026).

    Endi ro'yxat shu yerda chiqadi — o'z fani bo'yicha suzilgan holda.
    """
    if not rollar.video_yuklay_oladi(user):
        return
    from bot.handlers.expert_panel import _blocks_view, expert_menu

    fan = rollar.faol_fan(user)
    izoh = ""
    if fan:
        nom = (await session.execute(
            select(Subject.name_uz_lat).where(Subject.id == fan))).scalar()
        izoh = f"\n\nSizning faningiz: <b>{nom}</b>"
    await message.answer(f"🎬 <b>Video joylash</b>{izoh}",
                         reply_markup=expert_menu())

    matn, kb = await _blocks_view(session, fan)
    if not kb.inline_keyboard:
        # Bo'sh ro'yxat — sababini AYTAMIZ. Ilgari shunchaki bo'sh
        # ekran qolardi va video admin nima qilishini bilmasdi.
        await message.answer(
            "⚠️ Bu fanda bo'limlarga ajratilgan mavzu topilmadi.\n\n"
            "Sabab odatda import: mavzularga bo'lim raqami "
            "(<code>section_no</code>) yozilmagan. Bosh adminga ayting — "
            "u <code>python -m tools.fan_holati</code> bilan tekshiradi.")
        return
    await message.answer(matn, reply_markup=kb)


# ---------------------------------------------------------------------------
# Jamoa va rol berish — buyruqsiz, uch qadamda
# ---------------------------------------------------------------------------

class RolOqimi(StatesGroup):
    id_kutilmoqda = State()
    rol_kutilmoqda = State()
    fan_kutilmoqda = State()


@router.message(F.text == T_JAMOA)
async def btn_jamoa(message: Message, session, user: User):
    if not rollar.bosh_admin_mi(user):
        return
    from bot.handlers.rol_panel import cmd_jamoa

    await cmd_jamoa(message, session, user)


@router.message(F.text == T_ROL)
async def btn_rol(message: Message, state: FSMContext, user: User):
    """1-qadam: kimga rol beriladi."""
    if not rollar.bosh_admin_mi(user):
        return
    await state.set_state(RolOqimi.id_kutilmoqda)
    await message.answer(
        "🔑 <b>Rol berish</b>\n\n"
        "Odamning Telegram ID sini yozing.\n"
        "<i>ID ni bilmasangiz — u botga /start yozgach «👥 Jamoa» "
        "ro'yxatida ko'rinadi.</i>",
        reply_markup=ReplyKeyboardRemove())


@router.message(RolOqimi.id_kutilmoqda, F.text)
async def rol_id(message: Message, state: FSMContext, session, user: User):
    """2-qadam: rol tugmadan tanlanadi."""
    matn = message.text.strip()
    if not matn.isdigit():
        await message.answer("ID faqat raqamlardan iborat. Masalan: "
                             "<code>1702918533</code>")
        return

    nishon = (await session.execute(
        select(User).where(User.tg_user_id == int(matn)))).scalar_one_or_none()
    if nishon is None:
        await message.answer(
            f"❌ <code>{matn}</code> topilmadi — u avval botga "
            "<code>/start</code> yozishi kerak.",
            reply_markup=admin_menyu(user))
        await state.clear()
        return

    await state.update_data(nishon_id=int(matn))
    await state.set_state(RolOqimi.rol_kutilmoqda)

    tugmalar = [[InlineKeyboardButton(
        text=f"{rollar.NOMLAR[k]} — {rollar.IZOHLAR[k]}",
        callback_data=f"amenu:rol:{k}")] for k in rollar.BERILADIGAN]
    await message.answer(
        f"👤 <b>{nishon.first_name or matn}</b>\n"
        f"Hozirgi roli: {rollar.tavsif(nishon)}\n\n"
        "Yangi rolni tanlang 👇",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))


@router.callback_query(RolOqimi.rol_kutilmoqda,
                       F.data.startswith("amenu:rol:"))
async def rol_tanlandi(callback: CallbackQuery, state: FSMContext,
                       session, user: User):
    """3-qadam: video admin bo'lsa fan ham so'raladi."""
    yangi_rol = callback.data.split(":")[2]
    await state.update_data(yangi_rol=yangi_rol)

    if yangi_rol != rollar.VIDEO:
        await _rolni_saqla(callback.message, state, session, user)
        await callback.answer()
        return

    fanlar = (await session.execute(
        select(Subject.id, Subject.name_uz_lat).order_by(Subject.id))).all()
    tugmalar = [[InlineKeyboardButton(text=nom,
                                      callback_data=f"amenu:fan:{i}")]
                for i, nom in fanlar]
    await state.set_state(RolOqimi.fan_kutilmoqda)
    await callback.message.edit_text(
        "🎬 Video admin qaysi fanga biriktirilsin?\n"
        "<i>U faqat shu fan mavzulariga video qo'ya oladi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))
    await callback.answer()


@router.callback_query(RolOqimi.fan_kutilmoqda, F.data.startswith("amenu:fan:"))
async def fan_tanlandi(callback: CallbackQuery, state: FSMContext,
                       session, user: User):
    await state.update_data(fan_id=int(callback.data.split(":")[2]))
    await _rolni_saqla(callback.message, state, session, user)
    await callback.answer()


async def _rolni_saqla(message: Message, state: FSMContext, session,
                       user: User) -> None:
    data = await state.get_data()
    nishon = (await session.execute(select(User).where(
        User.tg_user_id == data["nishon_id"]))).scalar_one_or_none()
    if nishon is None:
        await state.clear()
        await message.answer("❌ Foydalanuvchi topilmadi.",
                             reply_markup=admin_menyu(user))
        return

    yangi_rol = data["yangi_rol"]
    fan_id = data.get("fan_id")
    eski = rollar.tavsif(nishon)

    nishon.role = yangi_rol
    nishon.role_subject_id = fan_id if yangi_rol == rollar.VIDEO else None
    await session.commit()
    await state.clear()

    qosimcha = ""
    if fan_id:
        nom = (await session.execute(
            select(Subject.name_uz_lat).where(Subject.id == fan_id))).scalar()
        qosimcha = f" · {nom}"

    log.info("Rol (menyudan): %s %s -> %s%s", data["nishon_id"], eski,
             yangi_rol, qosimcha)

    await message.answer(
        f"✅ <b>{nishon.first_name or data['nishon_id']}</b> — "
        f"{rollar.NOMLAR[yangi_rol]}{qosimcha}\n<i>oldingi: {eski}</i>",
        reply_markup=admin_menyu(user))

    try:
        await message.bot.send_message(
            data["nishon_id"],
            f"👋 Sizga <b>{rollar.NOMLAR[yangi_rol]}</b> huquqi berildi"
            f"{qosimcha}.\n/start bosing.")
    except Exception:
        pass


@router.callback_query(F.data == "amenu:oquvchi")
async def cb_oquvchi_sora(callback: CallbackQuery, user: User):
    if not rollar.mutaxassis_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.message.answer(
        "🔍 O'quvchining ID sini shunday yozing:\n"
        "<code>/matritsa 1702918533</code>")
    await callback.answer()
