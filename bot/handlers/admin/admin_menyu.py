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

Kim nimani ko'radi — `bot/services/sotuv/rollar.py` hal qiladi:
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
# 💰 Sotuvlar — `handlers/admin/sotuv_admin.py` ushlaydi.
T_SOTUVLAR = "💰 Sotuvlar"
T_BUYRUQ = "📋 Buyruqlar"
T_FAN = "🔀 Fan almashtirish"
T_CHIQISH = "⬅️ Oddiy menyu"


T_BOSH = "🏠 Admin bosh sahifa"

# Bo'limlar. Bosh adminda 15 ga yaqin tugma bor edi — pastki klaviatura
# to'lib, kerakli tugmani qidirishga to'g'ri kelardi. Endi bosh sahifada
# 4 ta bo'lim turadi, har bo'lim ichida esa 2–6 ta tugma va har birining
# bir qatorli izohi (10.10.2026, «💰 Sotuvlar» andozasida).
B_SOTUV = "💰 Sotuv va premium"
B_TAHLIL = "📊 O'quvchilar va tahlil"
B_KONTENT = "📚 Kontent"
B_JAMOA = "⚙️ Jamoa va sozlamalar"
BOLIMLAR = (B_SOTUV, B_TAHLIL, B_KONTENT, B_JAMOA)
BOLIM_IZOH = {
    B_SOTUV: "Sotuvni yozish, premium ochish, umumiy ko'rsatkichlar.",
    B_TAHLIL: "O'quvchilar natijasi, xatolar va Excel hisobot.",
    B_KONTENT: "Videolar, mock testlar va savollarni tekshirish.",
    B_JAMOA: "Xodimlar, rollar, majburiy obuna va baza.",
}
# Shuncha yoki kamroq tugma bo'lsa bo'limlarga bo'linmaydi (video admin,
# mutaxassis) — ortiqcha bosish bo'lmasin.
_TEKIS_CHEGARA = 6


def _tugmalar(user: User) -> list[tuple[str, str, str]]:
    """Foydalanuvchiga ochiq tugmalar: (bo'lim, matn, bir qatorli izoh)."""
    t: list[tuple[str, str, str]] = []
    if rollar.admin_mi(user):
        t.append((B_SOTUV, T_SOTUVLAR, "sotuv kiritish, ro'yxat va hisobot"))
        t.append((B_SOTUV, T_PREMIUM, "o'quvchiga premium ochish — 3 qadam"))
        t.append((B_SOTUV, T_MARKAZ, "umumiy raqamlar: o'quvchilar, to'lovlar"))
    from bot.services.analitika import kirish as _analitika
    if _analitika.tugma_korinsinmi(user):
        t.append((B_TAHLIL, _analitika.T_ANALITIKA, "chuqur tahlil paneli"))
    if rollar.admin_mi(user) or rollar.mutaxassis_mi(user) or rollar.rol(user) == rollar.VIDEO:
        from bot.handlers.admin.kurs_oquvchilar import TUGMA as T_KURS_OQ
        t.append((B_TAHLIL, T_KURS_OQ, "har fanda kim o'qiyapti, muddati qachon tugaydi, Excel"))
    if rollar.mutaxassis_mi(user):
        from bot.handlers.admin.premium_karta import T_PREMKARTA
        t.append((B_TAHLIL, T_PREMKARTA, "har bir premium o'quvchiga kartochka va topshiriq"))
        t.append((B_TAHLIL, T_HISOBOT, "o'quvchilar natijasi qisqacha"))
        t.append((B_TAHLIL, T_MATRITSA, "qaysi mavzuda ko'p xato qilinyapti"))
    if rollar.admin_mi(user) or rollar.mutaxassis_mi(user):
        from bot.handlers.admin.tahlil_excel import T_EXCEL
        t.append((B_TAHLIL, T_EXCEL, "natijalarni Excel faylda olish"))
    if rollar.video_yuklay_oladi(user):
        t.append((B_KONTENT, T_VIDEO, "mavzuga video biriktirish"))
        from bot.handlers.admin.videodars_admin import TUGMA as T_VIDEODARS
        t.append((B_KONTENT, T_VIDEODARS, "fizika/matematika qisqa video dars yasash"))
    if rollar.admin_mi(user):
        t.append((B_KONTENT, T_MOCK, "mock testlarni ochish va boshqarish"))
    if rollar.mutaxassis_mi(user):
        from bot.handlers.umumiy.test_tekshir import TUGMA as T_TEKSHIR
        t.append((B_KONTENT, T_TEKSHIR, "test savollarini tekshirish"))
    if rollar.bosh_admin_mi(user):
        from bot.handlers.admin.majburiy_obuna import T_OBUNA
        from bot.handlers.admin.baza_zaxira import T_BAZA
        t.append((B_JAMOA, T_JAMOA, "xodimlar ro'yxati"))
        t.append((B_JAMOA, T_ROL, "xodimga rol berish — 3 qadam"))
        t.append((B_JAMOA, T_OBUNA, "majburiy obuna kanallari"))
        t.append((B_JAMOA, T_BAZA, "bazani zaxiralash"))
    if rollar.admin_mi(user):
        t.append((B_JAMOA, T_BUYRUQ, "barcha buyruqlar eslatmasi"))
    return t


def _juft(matnlar: list[str]) -> list[list[KeyboardButton]]:
    """Tugmalarni ikkitadan qatorga teradi."""
    return [[KeyboardButton(text=m) for m in matnlar[i:i + 2]]
            for i in range(0, len(matnlar), 2)]


def admin_menyu(user: User) -> ReplyKeyboardMarkup:
    """Admin bosh sahifasi: ko'p tugma bo'lsa — 4 ta bo'lim, kam bo'lsa — tekis."""
    tugmalar = _tugmalar(user)
    if len(tugmalar) <= _TEKIS_CHEGARA:
        qatorlar = _juft([m for _, m, _ in tugmalar])
    else:
        # Bitta tugmali bo'lim ochilmaydi — tugmaning o'zi turadi.
        soni = {b: sum(1 for x, _, _ in tugmalar if x == b) for b in BOLIMLAR}
        qatorlar = _juft([b for b in BOLIMLAR if soni[b] >= 2]
                         + [m for b, m, _ in tugmalar if soni[b] == 1])
    pastki = [KeyboardButton(text=T_CHIQISH)]
    # Admin ekranlari faqat FAOL FAN mavzularini ko'rsatadi — fanni shu
    # yerdan almashtiradi. Video adminda fan qat'iy biriktirilgan.
    if not rollar.fan_cheklovi(user):
        pastki.insert(0, KeyboardButton(text=T_FAN))
    qatorlar.append(pastki)
    return ReplyKeyboardMarkup(keyboard=qatorlar, resize_keyboard=True)


def menyu_tugmasimi(matn: str | None) -> bool:
    """Qadam kutilayotganda admin pastdagi menyu tugmasini bossa —
    bu javob emas, boshqa bo'limga o'tish. Ilgari bunday bosish
    «topilmadi» deb javob olardi."""
    if not matn:
        return False
    from bot.handlers.admin.majburiy_obuna import T_OBUNA
    from bot.handlers.admin.baza_zaxira import T_BAZA
    from bot.handlers.admin.tahlil_excel import T_EXCEL
    from bot.handlers.umumiy.test_tekshir import TUGMA as T_TEKSHIR
    from bot.services.analitika.kirish import T_ANALITIKA
    from bot.handlers.admin.videodars_admin import TUGMA as T_VIDEODARS
    from bot.handlers.admin.kurs_oquvchilar import TUGMA as T_KURS_OQ
    if matn == T_KURS_OQ:
        return True
    return matn in {*BOLIMLAR, T_BOSH, T_FAN, T_CHIQISH, T_JAMOA, T_ROL,
                    T_MATRITSA, T_HISOBOT, T_MOCK, T_PREMIUM, T_VIDEO,
                    T_MARKAZ, T_SOTUVLAR, T_BUYRUQ, T_OBUNA, T_BAZA,
                    T_EXCEL, T_TEKSHIR, T_ANALITIKA, T_VIDEODARS}


def bolim_menyu(user: User, bolim: str) -> ReplyKeyboardMarkup:
    qatorlar = _juft([m for b, m, _ in _tugmalar(user) if b == bolim])
    qatorlar.append([KeyboardButton(text=T_BOSH)])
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
    await admin_bosh_sahifa(message, session, user)


async def admin_bosh_sahifa(nishon, session, user: User) -> None:
    """👑 Admin bosh sahifasi — bitta joydan.

    Rejim almashtirish ekrani ham (`handlers/umumiy/rejim.py`) shu
    funksiyani chaqiradi: ikki joyda ikki xil bosh sahifa bo'lsa,
    biri yangilanib ikkinchisi eskirib qolardi.
    """
    await nishon.answer(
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
        return "<i>Fan tanlanmagan — pastdagi 🔀 tugmasidan tanlang</i>"
    nom = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == fan))).scalar()
    qulf = " 🔒" if rollar.fan_cheklovi(user) else ""
    return f"<i>Faol fan: <b>{nom or fan}</b>{qulf}</i>"


@router.message(F.text.in_(BOLIMLAR))
async def btn_bolim(message: Message, state: FSMContext, user: User):
    """Bo'lim ochiladi: ichidagi tugmalar va har birining izohi."""
    if not _huquq_bormi(user):
        raise SkipHandler
    await state.clear()
    bolim = message.text
    qatorlar = [f"• <b>{m}</b> — {izoh}"
                for b, m, izoh in _tugmalar(user) if b == bolim]
    if not qatorlar:
        return
    await message.answer(
        f"<b>{bolim}</b>\n<i>{BOLIM_IZOH[bolim]}</i>\n\n"
        + "\n".join(qatorlar) + "\n\nKeraklisini pastdan tanlang 👇",
        reply_markup=bolim_menyu(user, bolim))


@router.message(F.text == T_BOSH)
async def btn_bosh(message: Message, state: FSMContext, session, user: User):
    if not _huquq_bormi(user):
        raise SkipHandler
    await state.clear()
    await admin_bosh_sahifa(message, session, user)


BEKOR_KB = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(text="❌ Bekor qilish", callback_data="amenu:bekor")]])


@router.callback_query(F.data == "amenu:bekor")
async def cb_bekor(callback: CallbackQuery, state: FSMContext, user: User):
    await state.clear()
    try:
        await callback.message.edit_text("✖️ Bekor qilindi.")
    except Exception:
        pass
    await callback.answer()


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
    await message.answer("📋 <b>Admin buyruqlari</b>\n<i>Hammasi tugmada bor — bu ro'yxat eslatma uchun.</i>\n\n\n<b>Testlar va mavzular</b>\n<code>/tekshir</code> — savollarni tasodifiy tekshirish\n<code>/videos</code> — mavzu videolari\n<code>/grafik</code> — video qamrovi grafigi\n<code>/mavzular_holati</code> — mavzular bo'yicha holat\n\n<b>Mock testlar</b>\n<code>/mockadmin</code> — mock boshqaruvi\n\n<b>O'quvchilar</b>\n<code>/ber</code> — premium berish\n<code>/grant</code> — sertifikat berish\n<code>/revoke</code> — sertifikatni olib qo'yish\n<code>/user_info</code> — o'quvchi ma'lumoti\n<code>/kurs</code> — kursga qo'shish\n<code>/kurs_kim</code> — kurs a'zolari\n<code>/kurs_off</code> — kursdan chiqarish\n\n<b>Tahlil</b>\n<code>/matritsa</code> — xatolar matritsasi\n<code>/hisobot</code> — o'quvchilar hisoboti\n<code>/diagnostika</code> — tizim diagnostikasi\n\n<b>Jamoa</b>\n<code>/jamoa</code> — xodimlar ro'yxati\n<code>/rol</code> — rol berish (bosh admin)\n<code>/obuna</code> — majburiy obuna kanallari\n<code>/kanal</code> — video kanalini bog'lash\n\n<b>Eski panellar</b>\n<code>/panel</code> — boshqaruv markazi\n<code>/admin_pro</code> — kengaytirilgan panel\n<code>/create_promocode</code> — promokod yasash")


@router.message(F.text == T_CHIQISH)
async def cmd_chiqish(message: Message, state: FSMContext, session, user: User):
    from bot.handlers.umumiy.common import _menu_for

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
    from bot.handlers.mock.mock_admin import cmd_mockadmin

    # Nishon `state` OLMAYDI — imzosi `(message, session, user)`.
    # Ilgari bu yerda `state` ham uzatilardi va tugma bosilganda
    # `TypeError` chiqardi. Xatoni global ushlagich yutgani uchun
    # admin ekranda HECH NARSA ko'rmasdi — tugma «o'lik» edi.
    await cmd_mockadmin(message, session, user)


@router.message(F.text == T_MARKAZ)
async def btn_markaz(message: Message, state: FSMContext, session, user: User):
    if not rollar.admin_mi(user):
        return
    from bot.handlers.admin.admin_panel import cmd_panel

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
        "💎 <b>Premium berish</b>  ·  1/3\n\n"
        "👤 <b>KIMGA?</b>\n"
        "Quyidagilardan birini yuboring:\n"
        "• @username — <code>@fizikaruziyevadmin</code>\n"
        "• Telegram ID — <code>8885718176</code>\n"
        "• yoki o'quvchining xabarini shu yerga <b>forward</b> qiling",
        reply_markup=BEKOR_KB)


@router.message(PremiumBerish.kim_kutilmoqda)
async def msg_premium_kim(message: Message, state: FSMContext,
                          session, user: User):
    """Yozilgan @username, ID yoki forward bo'yicha o'quvchini topib, tarif so'raydi."""
    from bot.handlers.admin.admin_grant import (_forward_egasi, _tarif_ekrani,
                                                _topish)

    if menyu_tugmasimi(message.text):
        await state.clear()
        raise SkipHandler
    tg_id, _ = _forward_egasi(message)
    if tg_id is not None:
        message_text = str(tg_id)
    elif not message.text:
        await message.answer("@username yoki ID yozing, yoki xabarini forward "
                             "qiling.", reply_markup=BEKOR_KB)
        return

    matn = (message_text if tg_id is not None else message.text or "").strip()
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
            "Boshqasini yozing 👇", reply_markup=BEKOR_KB)
        return

    await state.clear()
    matn, kb = await _tarif_ekrani(session, target, admin=user)
    await message.answer(matn, reply_markup=kb)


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
    from bot.handlers.ekspert.expert_panel import _blocks_view, expert_menu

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
            "u <code>python -m tools.supurgi.fan_holati</code> bilan tekshiradi.")
        return
    await message.answer(matn, reply_markup=kb)


# ---------------------------------------------------------------------------
# Jamoa va rol berish — buyruqsiz, uch qadamda
# ---------------------------------------------------------------------------

class RolOqimi(StatesGroup):
    id_kutilmoqda = State()
    rol_kutilmoqda = State()
    fan_kutilmoqda = State()
    tasdiq = State()


@router.message(F.text == T_JAMOA)
async def btn_jamoa(message: Message, session, user: User):
    if not rollar.bosh_admin_mi(user):
        return
    from bot.handlers.admin.rol_panel import cmd_jamoa

    await cmd_jamoa(message, session, user)


@router.message(F.text == T_ROL)
async def btn_rol(message: Message, state: FSMContext, user: User):
    """1-qadam: kimga rol beriladi."""
    if not rollar.bosh_admin_mi(user):
        return
    await state.clear()
    await state.set_state(RolOqimi.id_kutilmoqda)
    await message.answer(
        "🔑 <b>Rol berish</b>  ·  1/3\n\n"
        "👤 <b>KIMGA?</b>\n"
        "@username yoki Telegram ID yozing.\n"
        "<i>Odam avval botga /start bosgan bo'lishi kerak.</i>",
        reply_markup=BEKOR_KB)


@router.message(RolOqimi.id_kutilmoqda, F.text)
async def rol_id(message: Message, state: FSMContext, session, user: User):
    """2-qadam: rol tugmadan tanlanadi."""
    from bot.handlers.admin.admin_grant import _topish

    if menyu_tugmasimi(message.text):
        await state.clear()
        raise SkipHandler
    matn = message.text.strip()
    nishon = None
    if matn.isdigit():
        nishon = (await session.execute(
            select(User).where(User.tg_user_id == int(matn)))).scalar_one_or_none()
    elif matn.startswith("@"):
        nishon = await _topish(session, matn)
    if nishon is None:
        await message.answer(
            f"❌ <code>{matn}</code> topilmadi.\n"
            "@username yoki raqamli ID yozing — odam avval botga "
            "<code>/start</code> bosgan bo'lishi kerak.\n\n"
            "Qayta yozing 👇", reply_markup=BEKOR_KB)
        return

    await state.update_data(nishon_id=int(nishon.tg_user_id))
    await state.set_state(RolOqimi.rol_kutilmoqda)

    tugmalar = [[InlineKeyboardButton(
        text=f"{rollar.NOMLAR[k]} — {rollar.IZOHLAR[k]}",
        callback_data=f"amenu:rol:{k}")] for k in rollar.BERILADIGAN]
    tugmalar.append([InlineKeyboardButton(text="❌ Bekor qilish",
                                          callback_data="amenu:bekor")])
    await message.answer(
        "🔑 <b>Rol berish</b>  ·  2/3\n\n"
        f"👤 <b>{nishon.first_name or matn}</b>\n"
        f"Hozirgi roli: {rollar.tavsif(nishon)}\n\n"
        "🎭 <b>QAYSI ROL?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))


@router.callback_query(RolOqimi.rol_kutilmoqda,
                       F.data.startswith("amenu:rol:"))
async def rol_tanlandi(callback: CallbackQuery, state: FSMContext,
                       session, user: User):
    """3-qadam: video admin bo'lsa fan ham so'raladi."""
    yangi_rol = callback.data.split(":")[2]
    await state.update_data(yangi_rol=yangi_rol)

    # Mutaxassis ham fanga biriktiriladi: `fan_cheklovi` uning fanini
    # `role_subject_id` dan o'qiydi. Ilgari fan faqat video admin uchun
    # so'ralardi va mutaxassis fansiz qolardi (10.10.2026).
    if yangi_rol not in (rollar.VIDEO, rollar.MUTAXASSIS):
        await state.update_data(fan_id=None)
        await _rol_tasdiq(callback.message, state, session)
        await callback.answer()
        return

    fanlar = (await session.execute(
        select(Subject.id, Subject.name_uz_lat).order_by(Subject.id))).all()
    tugmalar = [[InlineKeyboardButton(text=nom,
                                      callback_data=f"amenu:fan:{i}")]
                for i, nom in fanlar]
    tugmalar.append([InlineKeyboardButton(text="❌ Bekor qilish",
                                          callback_data="amenu:bekor")])
    await state.set_state(RolOqimi.fan_kutilmoqda)
    await callback.message.edit_text(
        "🔑 <b>Rol berish</b>  ·  3/3\n\n"
        "📚 <b>QAYSI FAN?</b>\n"
        "<i>U faqat shu fan bo'yicha ishlaydi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))
    await callback.answer()


@router.callback_query(RolOqimi.fan_kutilmoqda, F.data.startswith("amenu:fan:"))
async def fan_tanlandi(callback: CallbackQuery, state: FSMContext,
                       session, user: User):
    await state.update_data(fan_id=int(callback.data.split(":")[2]))
    await _rol_tasdiq(callback.message, state, session)
    await callback.answer()


async def _rol_tasdiq(message: Message, state: FSMContext, session) -> None:
    """Saqlashdan oldin hammasi bir ekranda — xato rol berilmasin."""
    data = await state.get_data()
    nishon = (await session.execute(select(User).where(
        User.tg_user_id == data["nishon_id"]))).scalar_one_or_none()
    fan_qator = ""
    if data.get("fan_id"):
        nom = (await session.execute(select(Subject.name_uz_lat).where(
            Subject.id == data["fan_id"]))).scalar()
        fan_qator = f"\n📚 Fan: <b>{nom}</b>"
    await state.set_state(RolOqimi.tasdiq)
    await message.edit_text(
        "🔑 <b>Rol berish</b>  ·  tasdiqlash\n\n"
        f"👤 <b>{(nishon.first_name if nishon else None) or data['nishon_id']}</b>"
        f" (<code>{data['nishon_id']}</code>)\n"
        f"Hozir: {rollar.tavsif(nishon) if nishon else '—'}\n"
        f"🎭 Yangi rol: <b>{rollar.NOMLAR[data['yangi_rol']]}</b>{fan_qator}\n\n"
        "To'g'rimi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="amenu:rolok")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="amenu:bekor")]]))


@router.callback_query(RolOqimi.tasdiq, F.data == "amenu:rolok")
async def rol_tasdiqlandi(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    if not rollar.bosh_admin_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _rolni_saqla(callback.message, state, session, user)
    await callback.answer("✅ Saqlandi")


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
    nishon.role_subject_id = (fan_id if yangi_rol in (rollar.VIDEO, rollar.MUTAXASSIS)
                              else None)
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
