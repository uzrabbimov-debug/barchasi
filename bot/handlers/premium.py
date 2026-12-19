from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message)
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, update

from bot import matnlar
from bot.database import User, Payment
from bot.states import PaymentFlow
from bot.config import settings
from aiogram.filters import Command

from bot.keyboards import payment_verify_kb, premium_packages_kb

router = Router()


PACKAGES = {
    # ── FAQAT ADMIN BERADIGAN TARIF ────────────────────────────────
    # 55 kunlik to'liq kirish, pulsiz. O'quvchi ro'yxatida
    # KO'RINMAYDI (`premium_packages_kb` qo'lda yozilgan) va uni
    # o'zi ham ola olmaydi: `select_package` «faqat_admin» tarifni
    # rad etadi. Aks holda `pkg:prem_55d` ni qo'lda yuborgan odam
    # 55 kunlik obunani bepul so'rab olardi.
    "prem_55d": {
        "name": "55 kun — to'liq (bepul)",
        "price": 0,
        "days": 55,
        "role": "premium",
        "desc": "Admin beradigan to'liq kirish — 55 kun",
        "faqat_admin": True,
    },
    "prem_1m": {
        "name": "Premium 1 oy",
        "price": 199_000,
        "days": 30,
        "role": "premium",
        "desc": "Tutor, maxsus testlar, cheksiz mashq",
    },
    "prem_3m": {
        "name": "Premium 3 oy",
        "price": 499_000,
        "days": 90,
        "role": "premium",
        "desc": "1 oydan 16% arzon — eng mashhur",
    },
    "prem_6m": {
        "name": "Premium 6 oy",
        "price": 899_000,
        "days": 180,
        "role": "premium",
        "desc": "Eng tejamli — 25% arzon",
    },
    "prem_12m": {
        "name": "Premium 12 oy",
        "price": 1_599_000,
        "days": 365,
        "role": "premium",
        "desc": "Yillik — 33% arzon + bonus xizmatlar",
    },
}

# ── YAGONA SOTUV NARXI (29.09.2026) ──────────────────────────────
# Kanal postlarida «599 000 → 299 000», botda esa 199/499/899/1 599 ming
# ko'rinardi — o'quvchi ikki xil raqamga urilib ishonchini yo'qotardi.
# Endi o'quvchiga faqat bitta tarif: 55 kun — 299 000 so'm.
# Eski paketlar o'chirilmaydi: `payments.package_code` da ular bilan
# yozilgan tarixiy va kutilayotgan to'lovlar bor, tasdiqlash ularni
# o'qiydi. Ular faqat SOTUVDAN olinadi (`sotuvda_yoq`).
PACKAGES["prem_55"] = {
    "name": "UZZEHN Premium — 55 kun",
    "price": 299_000,
    "days": 55,
    "role": "premium",
    "desc": "Milliy sertifikatga 55 kunlik tizimli tayyorgarlik",
}
for _kod in ("prem_1m", "prem_3m", "prem_6m", "prem_12m"):
    PACKAGES[_kod]["sotuvda_yoq"] = True

PREMIUM_SAHIFA = (
    "💎 <b>UZZEHN PREMIUM</b>\n"
    "<i>Milliy Sertifikat va DTM'ga tizimli tayyorgarlik</i>\n\n"
    "✅ <b>Cheksiz test</b> — kunlik 3 ta chegara yo'q\n"
    "🎯 <b>Mock testlar</b> — rasmiy format, 45 topshiriq, 100 ball\n"
    "📊 <b>To'liq tahlil</b> — bo'lim kesimi, vaqt, xato sababi\n"
    "🧠 <b>Shaxsiy reja</b> — zaif mavzularingizga qarab tuziladi\n"
    "👨‍🏫 <b>AI tutor</b> — savolingizga tushuntirish beradi\n"
    "🎬 <b>Video darslar</b> — har mavzuga mutaxassis darsi\n"
    "📕 <b>Xato daftari</b> — xatolar takrorlanmaguncha qaytariladi\n\n"
    "⭐ <b>55 kun — 299 000 so'm</b>\n\n"
    "To'lov uchun pastdagi tugmani bosing 👇"
)


@router.callback_query(F.data == "premium:plans")
async def cb_premium_plans(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Tariflar sahifasi.

    Bu callback ilgari hech qayerda ushlanmagan edi: mock natijasidagi
    «💎 Premium olish» tugmasi bosilganda hech narsa bo'lmasdi.
    """
    await state.clear()
    try:
        await callback.message.edit_text(PREMIUM_SAHIFA,
                                         reply_markup=premium_packages_kb())
    except Exception:
        await callback.message.answer(PREMIUM_SAHIFA,
                                      reply_markup=premium_packages_kb())
    await callback.answer()


@router.message(Command("premium"))
async def cmd_premium(message: Message, state: FSMContext, session, user: User):
    await state.clear()
    await message.answer(PREMIUM_SAHIFA, reply_markup=premium_packages_kb())


def admin_aloqa_kb() -> InlineKeyboardMarkup:
    """To'lov uchun yagona yo'l — admin bilan bevosita yozishma."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"💬 Adminga yozish (@{settings.ADMIN_USERNAME})",
            url=f"https://t.me/{settings.ADMIN_USERNAME}")],
        [InlineKeyboardButton(text="⬅️ Tariflar", callback_data="premium:plans")],
    ])


@router.callback_query(F.data.startswith("pkg:"))
async def select_package(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Tarif tanlandi — to'lov rekvizitlari KO'RSATILMAYDI.

    Ilgari bu yerda karta raqami, karta egasi va telefon chiqardi; sozlama
    bo'sh bo'lsa esa foydalanuvchi texnik ogohlantirishni ko'rardi.
    Rekvizitni bot orqali tarqatish xavfli ham: karta o'zgarsa eski
    xabarlar odamlarni noto'g'ri hisobga yo'naltiradi. Endi yagona yo'l —
    admin bilan yozishma.

    Ichki `Payment` yozuvi saqlanadi (admin panelidagi hisobot uchun),
    lekin foydalanuvchiga na to'lov ID, na chek qadamlari ko'rsatiladi.
    """
    pkg_code = callback.data.split(":")[1]
    pkg = PACKAGES.get(pkg_code)
    if not pkg:
        await callback.answer(matnlar.topilmadi("Paket"), show_alert=True)
        return

    # Admin tarifini o'quvchi o'zi ololmaydi. Tugma ekranda
    # ko'rsatilmaydi, lekin `callback_data` ni qo'lda yuborish mumkin —
    # himoya tugmani yashirishga tayanmasligi kerak.
    if pkg.get("faqat_admin"):
        await callback.answer("Bu tarifni admin beradi", show_alert=True)
        return

    # Eski narxli tarif endi sotilmaydi — eski xabardagi tugma bosilsa
    # ham 199 000 kabi eski narx qayta chiqmasin.
    if pkg.get("sotuvda_yoq"):
        await callback.answer(
            "Bu tarif endi sotilmaydi. Amaldagi tarif: 55 kun — 299 000 so'm",
            show_alert=True)
        try:
            await callback.message.edit_text(
                PREMIUM_SAHIFA, reply_markup=premium_packages_kb())
        except Exception:
            pass
        return

    payment = Payment(
        user_id=user.id,
        package_code=pkg_code,
        amount_uzs=pkg["price"],
        status="pending_payment",
    )
    session.add(payment)
    await session.commit()

    narx = f"{pkg['price']:,}".replace(",", " ")      # 199 000
    text = (
        f"📦 <b>{pkg['name']}</b>\n\n"
        f"💰 Narxi: <b>{narx} so'm</b>\n"
        f"📅 Muddati: <b>{pkg['days']} kun</b>\n\n"
        "To'lov uchun adminga murojaat qiling — u to'lov usulini aytadi "
        "va tasdiqlangach premium darhol ochiladi."
    )

    await state.clear()
    try:
        await callback.message.edit_text(text, reply_markup=admin_aloqa_kb())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_aloqa_kb())
    await callback.answer()


@router.message(PaymentFlow.awaiting_receipt, F.photo)
async def receive_receipt(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    payment_id = data.get("payment_id")

    payment_q = await session.execute(select(Payment).where(Payment.id == payment_id))
    payment = payment_q.scalar_one_or_none()
    if not payment:
        await message.answer("❌ To'lov topilmadi. /start orqali qaytadan boshlang.")
        await state.clear()
        return

    largest = message.photo[-1]
    payment.receipt_file_id = largest.file_id
    payment.status = "pending_review"
    await session.commit()

    await message.answer(
        "✅ <b>Chek qabul qilindi!</b>\n\n"
        f"📋 To'lov ID: <code>#{payment.id}</code>\n"
        f"⏳ Status: tekshirilmoqda\n\n"
        "Admin 15 daqiqa ichida tasdiqlaydi va sizga yopiq kanal linkini yuboradi.\n\n"
        f"📞 Savol bo'lsa: @{settings.ADMIN_USERNAME}"
    )

    # Admin'larga xabar (user nomidagi < > & belgilari HTML'ni buzmasligi uchun escape qilamiz —
    # aks holda send_photo "can't parse entities" bilan yiqilib, admin bildirishnoma OLMAYDI)
    import html as _html
    pkg = PACKAGES.get(payment.package_code, {})
    safe_name = _html.escape(user.first_name or "Foydalanuvchi")
    safe_username = _html.escape(user.tg_username or "no_username")
    admin_text = (
        f"🔔 <b>Yangi to'lov tasdiqlash kutmoqda</b>\n\n"
        f"📋 ID: #{payment.id}\n"
        f"👤 User: {safe_name} (@{safe_username})\n"
        f"🆔 Telegram ID: <code>{user.tg_user_id}</code>\n"
        f"📦 Paket: {pkg.get('name', payment.package_code)}\n"
        f"💰 Summa: {payment.amount_uzs:,} so'm\n"
    )

    from aiogram import Bot
    bot: Bot = message.bot
    for admin_id in settings.admin_ids_list:
        try:
            await bot.send_photo(
                admin_id,
                photo=largest.file_id,
                caption=admin_text,
                reply_markup=payment_verify_kb(payment.id),
            )
        except Exception:
            pass

    await state.clear()


@router.callback_query(F.data.startswith("pay_verify:"))
async def verify_payment(callback: CallbackQuery, session, user: User):
    if user.role != "admin":
        await callback.answer("Faqat admin uchun", show_alert=True)
        return

    payment_id = int(callback.data.split(":")[1])
    payment_q = await session.execute(select(Payment).where(Payment.id == payment_id))
    payment = payment_q.scalar_one_or_none()
    if not payment:
        await callback.answer(matnlar.topilmadi("To'lov"), show_alert=True)
        return

    if payment.status != "pending_review":
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return

    pkg = PACKAGES.get(payment.package_code)
    if not pkg:
        await callback.answer(matnlar.topilmadi("Paket"), show_alert=True)
        return

    now = datetime.utcnow()

    # Obunachi yozuvi guarddan OLDIN olinadi: muddat ham, fan ham
    # o'sha yozuvdagi hozirgi holatdan hisoblanadi.
    target_user = (await session.execute(
        select(User).where(User.id == payment.user_id))).scalar_one_or_none()

    # Muddat mavjud obuna USTIGA qo'shiladi. Ilgari bu yerda har doim
    # `now` dan boshlanardi — muddati tugamasdan yangi paket olgan
    # o'quvchining qolgan kunlari yonib ketardi. `/ber` va `/kurs`
    # oqimlarida bunday emas; endi uchalasi bir xil ishlaydi.
    hozirgi = getattr(target_user, "premium_until", None)
    uzaytirish = bool(hozirgi and hozirgi > now)
    expires = (hozirgi if uzaytirish else now) + timedelta(days=pkg["days"])

    # Atomik guard: faqat status hali 'pending_review' bo'lsa 'verified'ga o'tkazamiz.
    # Ikki admin (yoki ikki marta bosish) bir vaqtda kelsa, faqat bittasi rowcount=1 oladi —
    # qolgani 0 olib chiqib ketadi (ikki marta premium / ikki link oldini oladi).
    res = await session.execute(
        update(Payment)
        .where(Payment.id == payment.id, Payment.status == "pending_review")
        .values(
            status="verified", verified_by=user.id, verified_at=now,
            activated_at=now, expires_at=expires,
        )
    )
    if res.rowcount == 0:
        await session.rollback()
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return

    # Foydalanuvchi yozuvi (faqat to'lovni biz 'verified' qilgan bo'lsak)
    if target_user:
        target_user.role = pkg["role"]
        target_user.premium_until = expires
        # Obuna to'lovni TASDIQLAGAN admin turgan fanga ochiladi
        # (05.09.2026). UZAYTIRISHDA fan O'ZGARMAYDI — `/ber` va
        # `/kurs` dagi qoida shu yerda ham amal qilsin: o'quvchi
        # to'lagan fani, tasdiqlovchi admin boshqa fanda turgan
        # bo'lsa ham, qo'ldan ketmasin. Ilgari bu yerda shart yo'q
        # edi va fizikaga to'lagan o'quvchi tarixga o'tib ketardi.
        if not uzaytirish:
            target_user.premium_subject_id = getattr(
                user, "current_subject_id", None)

    await session.commit()

    # Yopiq kanal invite link
    invite_link = None
    channel = settings.channel_chat_id
    if channel:
        try:
            invite = await callback.bot.create_chat_invite_link(
                chat_id=channel,
                member_limit=1,
                name=f"u{target_user.id}_{int(now.timestamp())}",
            )
            invite_link = invite.invite_link
        except Exception as e:
            import logging
            logging.warning(f"Channel invite link error: {e}")

    # User'ga welcome
    welcome = (
        f"🎉 <b>Tabriklaymiz! Premium aktiv!</b>\n\n"
        f"📦 Paket: {pkg['name']}\n"
        f"⏰ Amal qiladi: {expires.strftime('%d.%m.%Y')} gacha\n\n"
    )
    if invite_link:
        welcome += f"📱 <b>Yopiq kanal:</b>\n{invite_link}\n⚠️ FAQAT siz uchun, 1 marta ishlatiladi.\n\n"
    welcome += (
        "🎬 Birinchi video: /lesson\n"
        "🧪 Test: /test\n"
        "👨‍🏫 Tutor: 🎯 Maxsus testlar menyusi\n"
        "👨‍👩‍👧 Ota-onangizni ulang: /parent_link\n\n"
        "Yordam: @uzzehnadmin1"
    )

    try:
        await callback.bot.send_message(target_user.tg_user_id, welcome)
    except Exception:
        pass

    try:
        base = callback.message.caption or "To'lov"
        await callback.message.edit_caption(
            caption=base + f"\n\n✅ <b>TASDIQLANDI</b> ({now.strftime('%H:%M')})"
        )
    except Exception:
        pass
    await callback.answer("Tasdiqlandi!", show_alert=True)


@router.callback_query(F.data.startswith("pay_reject:"))
async def reject_payment(callback: CallbackQuery, session, user: User):
    if user.role != "admin":
        await callback.answer("Faqat admin uchun", show_alert=True)
        return

    payment_id = int(callback.data.split(":")[1])
    payment_q = await session.execute(select(Payment).where(Payment.id == payment_id))
    payment = payment_q.scalar_one_or_none()
    if not payment:
        await callback.answer(matnlar.topilmadi("To'lov"), show_alert=True)
        return

    if payment.status not in ("pending_payment", "pending_review"):
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return

    payment.status = "rejected"
    payment.rejection_reason = "Admin rad qildi"
    await session.commit()

    target_user_q = await session.execute(select(User).where(User.id == payment.user_id))
    target_user = target_user_q.scalar_one_or_none()
    if target_user:
        try:
            await callback.bot.send_message(
                target_user.tg_user_id,
                f"❌ <b>To'lov #{payment.id} rad etildi</b>\n\n"
                "Sababi: chek noaniq yoki summa mos kelmadi.\n\n"
                "Yana urinish uchun: /premium\n"
                "Savol bo'lsa: @uzzehnadmin1"
            )
        except Exception:
            pass

    try:
        base = callback.message.caption or "To'lov"
        await callback.message.edit_caption(caption=base + "\n\n❌ <b>RAD ETILDI</b>")
    except Exception:
        pass
    await callback.answer("Rad etildi", show_alert=True)
