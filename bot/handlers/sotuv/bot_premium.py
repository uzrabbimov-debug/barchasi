# -*- coding: utf-8 -*-
"""Bot Premium — fan kesimida oylik obuna, to'lov botning o'zida (18.11.2026).

NEGA ALOHIDA MODUL. `premium.py` kurs tariflarini (199 000 / 343 000)
admin yozishmasi orqali sotadi. Bot Premium esa boshqa mahsulot:
bitta fan — oyiga 49 000 so'm, birinchi oy 39 000, ikki fan — 89 000.
Uni o'quvchi adminni kutmasdan o'zi oladi:

    fan tanlaydi → karta va summa → chek shu chatga → admin bitta
    tugma bosadi → `user_subject_subscriptions` da obuna ochiladi.

Narxlar kodda emas — `narxlar.json` dan (bot_premium_oy,
bot_premium_birinchi_oy, bot_premium_2fan). Karta — qo'llanma
katalogidagi bilan bir xil (`katalog.json`), kodda yozilmaydi.

Payment.package_code: «bp1:<fan>» yoki «bp2:<fan>-<fan>» (32 belgigacha).
"""
from __future__ import annotations

import html
import logging
import re
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import func, select, update

from bot.config import settings
from bot.database import Payment, Subject, User
from bot.services import narxlar
from bot.services.sotuv import obuna as _obuna

log = logging.getLogger(__name__)
router = Router()

KUNLAR = 30
KOD_NAQSH = re.compile(r"^bp([12]):(\d+)(?:-(\d+))?$")


class BPFlow(StatesGroup):
    chek = State()


def _som(n: int) -> str:
    return f"{int(n):,}".replace(",", " ")


def _karta() -> str:
    try:
        from bot.handlers.sotuv.qollanma import katalog
        return (katalog().get("karta") or "").strip()
    except Exception:
        log.exception("karta o'qilmadi")
        return ""


async def _fanlar(session) -> list[Subject]:
    return list((await session.execute(
        select(Subject).where(Subject.is_active.is_(True)).order_by(Subject.order, Subject.id)
    )).scalars())


async def _birinchimi(session, user_id: int) -> bool:
    """Bot Premium'ni hali bir marta ham olmagan bo'lsa — birinchi oy narxi."""
    n = (await session.execute(select(func.count()).select_from(Payment).where(
        Payment.user_id == user_id, Payment.package_code.like("bp%"),
        Payment.status == "verified"))).scalar() or 0
    return n == 0


async def _bir_fan_narxi(session, user: User, fan=None) -> int:
    if await _birinchimi(session, user.id):
        return int(narxlar.get("bot_premium_birinchi_oy"))
    return int(narxlar.get("bot_premium_oy", narxlar.FAN.get(fan)))


def _ortga() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text="⬅️ Fanlar", callback_data="bp:start")]


# ───────────────────────── 1. Fan tanlash ─────────────────────────

async def _bosh_ekran(session, user: User) -> tuple[str, InlineKeyboardMarkup]:
    birinchi = await _birinchimi(session, user.id)
    fanlar = await _fanlar(session)
    narx = {f.id: int(narxlar.get("bot_premium_birinchi_oy") if birinchi else narxlar.get("bot_premium_oy", narxlar.FAN.get(f.id))) for f in fanlar}
    bir = int(narxlar.get("bot_premium_birinchi_oy"))
    oylar = sorted({int(narxlar.get("bot_premium_oy", narxlar.FAN.get(f.id))) for f in fanlar}) or [int(narxlar.get("bot_premium_oy"))]
    ikki = int(narxlar.get("bot_premium_2fan"))
    birinchi = birinchi and bir < oylar[-1]
    matn = (
        "💎 <b>Bot Premium</b>\n\n"
        "Bepulda kuniga 50 ta savol. Premium'da esa:\n"
        "• testlar cheksiz;\n"
        "• har bir xatoga izoh;\n"
        "• xato qilingan savol 3, 7 va 30 kundan keyin qayta keladi;\n"
        "• natija mavzular kesimida ko'rinadi.\n\n"
        f"Bitta fan — <b>{' – '.join(_som(x) for x in dict.fromkeys((oylar[0], oylar[-1])))} so'm/oy</b>"
        + (f", birinchi oy <b>{_som(bir)} so'm</b>" if birinchi else "") + ".\n"
        f"Ikki fan — <b>{_som(ikki)} so'm/oy</b>.\n\n"
        "Qaysi fan kerak?"
    )
    qator = [[InlineKeyboardButton(text=f"{f.icon} {f.name_uz_lat} — {_som(narx[f.id])} so'm",
                                   callback_data=f"bp:f:{f.id}")]
             for f in fanlar]
    qator.append([InlineKeyboardButton(text=f"➕ Ikki fan — {_som(ikki)} so'm",
                                       callback_data="bp:2")])
    qator.append([InlineKeyboardButton(text="💬 Savol bo'lsa — admin", url=settings.admin_url)])
    return matn, InlineKeyboardMarkup(inline_keyboard=qator)


async def _bosh_yubor(message: Message, session, user: User, *, tahrir: bool = False):
    matn, kb = await _bosh_ekran(session, user)
    if tahrir:
        try:
            await message.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await message.answer(matn, reply_markup=kb)


@router.message(CommandStart(deep_link=True,
                             magic=F.args.regexp(r"^(bp|premium_ad\d*|botpremium)(_[a-z0-9]+)?$")))
async def deep_bp(message: Message, command: CommandObject, state: FSMContext, session, user: User):
    if message.chat.type != "private":
        return
    await state.clear()
    try:  # qaysi reklamadan kelganini yozib qo'yamiz (bo'lmasa — jim)
        from bot.services.sotuv import reklama_bosish
        await reklama_bosish.bogla_xavfsiz(session, user, command.args or "", yangi=False)
    except Exception:
        log.debug("reklama bog'lanmadi", exc_info=True)
    await _bosh_yubor(message, session, user)


@router.message(Command("botpremium"))
async def cmd_obuna(message: Message, state: FSMContext, session, user: User):
    if message.chat.type != "private":
        return
    await state.clear()
    await _bosh_yubor(message, session, user)


@router.callback_query(F.data == "bp:start")
async def cb_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await _bosh_yubor(callback.message, session, user, tahrir=True)
    await callback.answer()


@router.callback_query(F.data == "bp:2")
async def cb_ikki(callback: CallbackQuery, session, user: User):
    qator = [[InlineKeyboardButton(text=f"{f.icon} {f.name_uz_lat}", callback_data=f"bp:2a:{f.id}")]
             for f in await _fanlar(session)]
    qator.append(_ortga())
    await callback.message.edit_text("➕ <b>Ikki fan</b>\n\nBirinchi fanni tanlang:",
                                     reply_markup=InlineKeyboardMarkup(inline_keyboard=qator))
    await callback.answer()


@router.callback_query(F.data.startswith("bp:2a:"))
async def cb_ikki_a(callback: CallbackQuery, session, user: User):
    a = int(callback.data.split(":")[2])
    qator = [[InlineKeyboardButton(text=f"{f.icon} {f.name_uz_lat}", callback_data=f"bp:2b:{a}:{f.id}")]
             for f in await _fanlar(session) if f.id != a]
    qator.append(_ortga())
    await callback.message.edit_text("➕ <b>Ikki fan</b>\n\nIkkinchi fanni tanlang:",
                                     reply_markup=InlineKeyboardMarkup(inline_keyboard=qator))
    await callback.answer()


# ───────────────────────── 2. To'lov ekrani ─────────────────────────

async def _tolov_ekrani(callback: CallbackQuery, state: FSMContext, session, user: User,
                        fanlar: list[int], summa: int):
    nomlar = {f.id: f.name_uz_lat for f in await _fanlar(session)}
    if any(s not in nomlar for s in fanlar):
        await callback.answer("Fan topilmadi", show_alert=True)
        return
    kod = f"bp1:{fanlar[0]}" if len(fanlar) == 1 else f"bp2:{fanlar[0]}-{fanlar[1]}"
    payment = Payment(user_id=user.id, package_code=kod, amount_uzs=summa,
                      status="pending_payment", payment_method="karta")
    session.add(payment)
    await session.commit()
    await state.set_state(BPFlow.chek)
    await state.update_data(bp_payment_id=payment.id)

    fan_matn = " + ".join(nomlar[s] for s in fanlar)
    m = (f"💎 <b>Bot Premium — {html.escape(fan_matn)}</b>\n"
         f"📅 {KUNLAR} kun\n"
         f"💰 To'lov: <b>{_som(summa)} so'm</b>\n\n")
    karta = _karta()
    if karta:
        k_raqam, _, k_egasi = karta.partition(" — ")
        m += (f"💳 Karta: <code>{html.escape(k_raqam.strip())}</code>\n"
              + (f"👤 {html.escape(k_egasi.strip())}\n" if k_egasi.strip() else "")
              + "<i>(raqam ustiga bossangiz, nusxa olinadi)</i>\n\n"
              "1️⃣ Shu summani kartaga o'tkazing\n"
              "2️⃣ Chekni (skrinshot yoki PDF) <b>shu chatga</b> yuboring\n\n"
              "Admin tasdiqlashi bilan Premium shu fanga ochiladi.")
    else:  # karta sozlanmagan — o'quvchini yo'lda qoldirmaymiz
        m += "To'lov uchun adminga yozing — u karta raqamini yuboradi."
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Adminga yozish", url=settings.admin_url)],
        _ortga()])
    await callback.message.edit_text(m, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("bp:f:"))
async def cb_bir_fan(callback: CallbackQuery, state: FSMContext, session, user: User):
    s = int(callback.data.split(":")[2])
    await _tolov_ekrani(callback, state, session, user, [s], await _bir_fan_narxi(session, user, getattr(s, "id", s)))


@router.callback_query(F.data.startswith("bp:2b:"))
async def cb_ikki_b(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, a, b = callback.data.split(":")
    await _tolov_ekrani(callback, state, session, user, [int(a), int(b)],
                        int(narxlar.get("bot_premium_2fan")))


# ───────────────────────── 3. Chek ─────────────────────────

def _admin_kb(pid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"bpv:{pid}"),
        InlineKeyboardButton(text="❌ Rad etish", callback_data=f"bpr:{pid}")]])


@router.message(BPFlow.chek, F.photo | F.document)
async def chek_qabul(message: Message, state: FSMContext, session, user: User):
    pid = (await state.get_data()).get("bp_payment_id")
    payment = (await session.execute(select(Payment).where(Payment.id == pid))).scalar_one_or_none()
    if not payment or payment.status != "pending_payment":
        await state.clear()
        await message.answer("To'lov topilmadi. /botpremium orqali qaytadan boshlang.")
        return
    fayl = message.photo[-1].file_id if message.photo else message.document.file_id
    payment.receipt_file_id = fayl
    payment.status = "pending_review"
    await session.commit()
    await state.clear()
    await message.answer("✅ <b>Chek qabul qilindi.</b>\n\n"
                         "Admin tekshirib tasdiqlashi bilan Premium ochiladi va shu yerga xabar keladi.")

    sabab = (f"🔔 <b>Bot Premium — chek</b>\n\n"
             f"📋 #{payment.id} · {html.escape(payment.package_code)}\n"
             f"👤 {html.escape(user.first_name or '')} (@{html.escape(user.tg_username or '—')})\n"
             f"💰 {_som(payment.amount_uzs)} so'm")
    for admin_id in settings.admin_ids_list:
        try:
            if message.photo:
                await message.bot.send_photo(admin_id, fayl, caption=sabab, reply_markup=_admin_kb(payment.id))
            else:
                await message.bot.send_document(admin_id, fayl, caption=sabab, reply_markup=_admin_kb(payment.id))
        except Exception:
            log.warning("admin %s ga chek yuborilmadi", admin_id, exc_info=True)


@router.message(BPFlow.chek)
async def chek_emas(message: Message):
    await message.answer("Chekni rasm yoki PDF qilib yuboring. Bekor qilish: /botpremium")


# ───────────────────────── 4. Admin qarori ─────────────────────────

@router.callback_query(F.data.startswith("bpv:"))
async def tasdiq(callback: CallbackQuery, session, user: User):
    if user.role != "admin":
        await callback.answer("Faqat admin uchun", show_alert=True)
        return
    pid = int(callback.data.split(":")[1])
    payment = (await session.execute(select(Payment).where(Payment.id == pid))).scalar_one_or_none()
    m = KOD_NAQSH.match(payment.package_code or "") if payment else None
    if not m:
        await callback.answer("To'lov topilmadi", show_alert=True)
        return
    hozir = datetime.utcnow()
    res = await session.execute(update(Payment).where(
        Payment.id == pid, Payment.status == "pending_review").values(
        status="verified", verified_by=user.id, verified_at=hozir, activated_at=hozir))
    if res.rowcount == 0:
        await session.rollback()
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return
    fanlar = [int(m.group(2))] + ([int(m.group(3))] if m.group(3) else [])
    nomlar = {f.id: f.name_uz_lat for f in await _fanlar(session)}
    qatorlar, oxiri = [], None
    for s in fanlar:
        n = await _obuna.obuna_ber(session, subject_id=s, kunlar=KUNLAR, user_id=payment.user_id,
                                   source=_obuna.MANBA_SOTUV, granted_by=user.id)
        oxiri = max(oxiri or n.tugaydi, n.tugaydi)
        qatorlar.append(f"• {nomlar.get(s, s)} — {n.tugaydi.strftime('%d.%m.%Y')} gacha")
    payment.expires_at = oxiri
    await session.commit()

    oquvchi = (await session.execute(select(User).where(User.id == payment.user_id))).scalar_one_or_none()
    if oquvchi:
        try:
            await callback.bot.send_message(
                oquvchi.tg_user_id,
                "🎉 <b>Bot Premium ochildi!</b>\n\n" + "\n".join(qatorlar) +
                "\n\nTestni boshlash: /test\nSavol bo'lsa: @" + settings.ADMIN_USERNAME)
        except Exception:
            log.warning("o'quvchiga xabar ketmadi", exc_info=True)
    try:
        await callback.message.edit_caption(caption=(callback.message.caption or "") + "\n\n✅ TASDIQLANDI")
    except Exception:
        pass
    await callback.answer("Tasdiqlandi")


@router.callback_query(F.data.startswith("bpr:"))
async def rad(callback: CallbackQuery, session, user: User):
    if user.role != "admin":
        await callback.answer("Faqat admin uchun", show_alert=True)
        return
    pid = int(callback.data.split(":")[1])
    res = await session.execute(update(Payment).where(
        Payment.id == pid, Payment.status == "pending_review").values(
        status="rejected", verified_by=user.id, verified_at=datetime.utcnow()))
    if res.rowcount == 0:
        await session.rollback()
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return
    await session.commit()
    payment = (await session.execute(select(Payment).where(Payment.id == pid))).scalar_one()
    oquvchi = (await session.execute(select(User).where(User.id == payment.user_id))).scalar_one_or_none()
    if oquvchi:
        try:
            await callback.bot.send_message(
                oquvchi.tg_user_id,
                "Chek tasdiqlanmadi. Summa yoki chekda xato bo'lishi mumkin — "
                f"adminga yozing: @{settings.ADMIN_USERNAME}")
        except Exception:
            pass
    try:
        await callback.message.edit_caption(caption=(callback.message.caption or "") + "\n\n❌ RAD ETILDI")
    except Exception:
        pass
    await callback.answer("Rad etildi")
