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
        "price": 199_000,          # qattiq-narx: ruxsat, sotuvdan olingan tarif
        "days": 30,
        "role": "premium",
        "desc": "Tutor, maxsus testlar, cheksiz mashq",
    },
    "prem_3m": {
        "name": "Premium 3 oy",
        "price": 499_000,          # qattiq-narx: ruxsat, sotuvdan olingan tarif
        "days": 90,
        "role": "premium",
        "desc": "1 oydan 16% arzon — eng mashhur",
    },
    "prem_6m": {
        "name": "Premium 6 oy",
        "price": 899_000,          # qattiq-narx: ruxsat, sotuvdan olingan tarif
        "days": 180,
        "role": "premium",
        "desc": "Eng tejamli — 25% arzon",
    },
    "prem_12m": {
        "name": "Premium 12 oy",
        "price": 1_599_000,          # qattiq-narx: ruxsat, sotuvdan olingan tarif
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
    "price": 299_000,          # qattiq-narx: ruxsat, sotuvdan olingan tarif
    "days": 55,
    "role": "premium",
    "desc": "Milliy sertifikatga 55 kunlik tizimli tayyorgarlik",
}
for _kod in ("prem_1m", "prem_3m", "prem_6m", "prem_12m"):
    PACKAGES[_kod]["sotuvda_yoq"] = True

# ── NARX (15.10.2026): 1 oy — 399 000, 2 oy — 599 000 so'm ───────
# Kanal bannerlari, admin chatlari va bot — hammasida shu ikki narx.
PACKAGES["prem_55"]["sotuvda_yoq"] = True
from bot.services import narxlar as _narx                    # yagona narx manbai: UZZEHN Control Center
PACKAGES["prem_1oy"] = _narx.Paket("kurs_oy", name="Oylik kurs", days=30, role="premium",
                                   desc="Milliy sertifikatga 1 oylik tizimli tayyorgarlik")
PACKAGES["prem_2oy"] = _narx.Paket("kurs_2oy", name="2 oylik kurs", days=60, role="premium",
                                   desc="Milliy sertifikatga 2 oylik tizimli tayyorgarlik")

# ── BOT PREMIUM: admin /ber orqali beradi, kurs guruhiga qo'shilmaydi ──
PACKAGES["bp_39"] = _narx.Paket("bot_premium_birinchi_oy", name="Bot Premium · birinchi oy", days=30, role="premium",
                                desc="Bot Premium — bitta fan, 1 oy", faqat_admin=True, kurs=False)
PACKAGES["bp_49"] = _narx.Paket("bot_premium_oy", name="Bot Premium · 1 oy", days=30, role="premium",
                                desc="Bot Premium — bitta fan, 1 oy", faqat_admin=True, kurs=False)

# ── INTENSIV: tarix va geografiya, imtihon oldidan ──
PACKAGES["int_tarix"] = _narx.Paket("kurs_intensiv", "tarix", name="Tarix intensiv — 29-dekabr imtihonigacha", days=14, role="premium",
                                    subject_id=5, desc="Jonli darslar, ertalabki FOKUS, mock va tahlil, uy vazifalari")
PACKAGES["int_geo"] = _narx.Paket("kurs_intensiv", "geografiya", name="Geografiya intensiv — imtihongacha", days=30, role="premium",
                                  subject_id=9, desc="Jonli darslar, ertalabki FOKUS, mock va tahlil, uy vazifalari")


def _intensiv_satr() -> str:
    """Narxi katalogdan olib tashlangan intensiv ko'rinmaydi."""
    return "".join(f"🔥 <b>{n} intensiv — {_narx.html('kurs_intensiv', k)} so'm</b> (imtihongacha)\n"
                   for n, k in (("Tarix", "tarix"), ("Geografiya", "geografiya")) if _narx.bor("kurs_intensiv", k))


def __getattr__(nom):
    """`PREMIUM_SAHIFA` har so'ralganda amaldagi narx bilan yig'iladi."""
    if nom == "PREMIUM_SAHIFA":
        return _premium_sahifa()
    raise AttributeError(nom)


def _premium_sahifa(fan=None) -> str:
    return (
    "💎 <b>UZZEHN PREMIUM</b>\n"
    "<i>Milliy Sertifikat va DTM'ga tizimli tayyorgarlik</i>\n\n"
    "✅ <b>Cheksiz test</b> — bepuldagi kunlik chegara yo'q\n"
    "🎯 <b>Mock testlar</b> — rasmiy format, 45 topshiriq, 100 ball\n"
    "📊 <b>To'liq tahlil</b> — bo'lim kesimi, vaqt, xato sababi\n"
    "🧠 <b>Shaxsiy reja</b> — zaif mavzularingizga qarab tuziladi\n"
    "👨‍🏫 <b>AI tutor</b> — savolingizga tushuntirish beradi\n"
    "🎬 <b>Video darslar</b> — har mavzuga mutaxassis darsi\n"
    "📕 <b>Xato daftari</b> — xatolar takrorlanmaguncha qaytariladi\n\n"
    + _intensiv_satr() +
    f"💎 <b>Bot Premium — {_narx.som('bot_premium_oy', fan)} so'm/oy</b> (bitta fan; /botpremium)\n" f"⭐ <b>Oylik kurs — {_narx.html('kurs_oy', fan)} so'm</b> / oy\n" f"📅 <b>2 oylik kurs — {_narx.html('kurs_2oy', fan)} so'm</b>\n" f"📚 Qo'llanmalar — har bir kitob {_narx.som('kitob', fan)} so'm\n" "👥 Kurs a'zolari yopiq guruhga qo'shiladi\n\n"
    "To'lov uchun pastdagi tugmani bosing 👇"
)


async def premium_sahifa(session, user: User) -> str:
    """Tariflar sahifasi — jonli raqamlar bilan (11.10.2026).

    Ilgari sahifa faqat imkoniyatlar ro'yxati edi va «kunlik 3 ta
    chegara» deb yozardi (aslida bepulda kuniga 50 ta). Endi:
    haqiqiy bepul chegara, nechta o'quvchi hozir Premium'da ekani va
    ulanish tartibi — odam nima qilishini bilsin.
    """
    from sqlalchemy import func, or_
    from bot.services.sotuv.tarif import KUNLIK_BEPUL
    fan = _narx.fani(user)

    hozir = datetime.utcnow()
    faol = 0
    try:
        faol = (await session.execute(select(func.count()).select_from(User).where(
            User.premium_until > hozir,
            User.role.notin_(("admin", "video", "mutaxassis"))))).scalar() or 0
    except Exception:
        pass
    ijtimoiy = (f"👥 Hozir <b>{faol} nafar</b> o'quvchi Premium'da tayyorlanmoqda\n\n"
                if faol >= 10 else "")
    return (
        "💎 <b>UZZEHN PREMIUM</b>\n"
        "<i>Milliy Sertifikat va DTM'ga tizimli tayyorgarlik</i>\n\n"
        + ijtimoiy +
        f"✅ <b>Cheksiz test</b> — bepulda kuniga {KUNLIK_BEPUL} ta, Premium'da chegara yo'q\n"
        "🎯 <b>Mock testlar</b> — rasmiy format, 45 topshiriq, 100 ball\n"
        "📊 <b>To'liq tahlil</b> — bo'lim kesimi, vaqt, xato sababi\n"
        "🧠 <b>Shaxsiy reja</b> — zaif mavzularingizga qarab tuziladi\n"
        "👨‍🏫 <b>AI tutor</b> — savolingizga tushuntirish beradi\n"
        "🎬 <b>Video darslar</b> — har mavzuga mutaxassis darsi\n"
        "📕 <b>Xato daftari</b> — xatolar takrorlanmaguncha qaytariladi\n\n"
        + _intensiv_satr() +
        f"💎 <b>Bot Premium — {_narx.som('bot_premium_oy', fan)} so'm/oy</b> (bitta fan; /obuna)\n" f"⭐ <b>Oylik kurs — {_narx.html('kurs_oy', fan)} so'm</b> / oy\n" f"📅 <b>2 oylik kurs — {_narx.html('kurs_2oy', fan)} so'm</b>\n" f"📚 Qo'llanmalar — har bir kitob {_narx.som('kitob', fan)} so'm\n" "👥 Kurs a'zolari yopiq guruhga qo'shiladi\n\n"
        "<b>Qanday ulanaman?</b>\n"
        "1️⃣ «💬 Adminga yozish» tugmasini bosing\n"
        "2️⃣ To'lovdan so'ng chek, fan, ism va telefonni yuboring\n"
        "3️⃣ Premium shu zahoti ochiladi ✅"
    )


@router.callback_query(F.data == "premium:plans")
async def cb_premium_plans(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Tariflar sahifasi.

    Bu callback ilgari hech qayerda ushlanmagan edi: mock natijasidagi
    «💎 Premium olish» tugmasi bosilganda hech narsa bo'lmasdi.
    """
    await state.clear()
    matn = await premium_sahifa(session, user)
    try:
        await callback.message.edit_text(matn, reply_markup=premium_packages_kb(_narx.fani(user)))
    except Exception:
        await callback.message.answer(matn, reply_markup=premium_packages_kb(_narx.fani(user)))
    await callback.answer()


@router.message(Command("premium"))
async def cmd_premium(message: Message, state: FSMContext, session, user: User):
    await state.clear()
    await message.answer(await premium_sahifa(session, user),
                         reply_markup=premium_packages_kb(_narx.fani(user)))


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
    if pkg.get("sotuvda_yoq") or not _narx.uchun(pkg, user):          # narxi olib tashlangan tarif ham sotilmaydi
        await callback.answer(
            f"Bu tarif endi sotilmaydi. Amaldagi tariflar: oylik kurs — {_narx.som('kurs_oy', _narx.fani(user))}, 2 oylik — {_narx.som('kurs_2oy', _narx.fani(user))} so'm",
            show_alert=True)
        try:
            await callback.message.edit_text(
                _premium_sahifa(_narx.fani(user)), reply_markup=premium_packages_kb(_narx.fani(user)))
        except Exception:
            pass
        return

    payment = Payment(
        user_id=user.id,
        package_code=pkg_code,
        amount_uzs=(narx_son := _narx.uchun(pkg, user)),          # summa serverda, bosilgan paytdagi katalog narxidan
        status="pending_payment",
    )
    session.add(payment)
    await session.commit()

    narx = f"{narx_son:,}".replace(",", " ")      # 199 000
    # 19.12.2026: to'lov yana bot ichida — karta katalogdan (bot_premium
    # bilan bir manba), chek shu chatga keladi, admin tugma bilan tasdiqlaydi.
    # Karta sozlanmagan bo'lsa, avvalgidek adminga yo'naltiramiz.
    import html as _h
    from bot.handlers.sotuv.bot_premium import _karta
    karta = _karta()
    text = (
        f"📦 <b>{pkg['name']}</b>\n\n"
        f"💰 Narxi: <b>{narx} so'm</b>\n"
        f"📅 Muddati: <b>{pkg['days']} kun</b>\n\n"
    )
    if karta:
        k_raqam, _, k_egasi = karta.partition(" — ")
        text += (
            f"💳 Karta: <code>{_h.escape(k_raqam.strip())}</code>\n"
            + (f"👤 {_h.escape(k_egasi.strip())}\n" if k_egasi.strip() else "")
            + "<i>(raqam ustiga bossangiz, nusxa olinadi)</i>\n\n"
            "1️⃣ Shu summani kartaga o'tkazing\n"
            "2️⃣ Chekni (skrinshot yoki PDF) <b>shu chatga</b> yuboring\n\n"
            "Admin chekni tekshirgach, kurs ochiladi va yopiq guruh havolasi shu yerga keladi."
        )
        await state.set_state(PaymentFlow.awaiting_receipt)
        await state.update_data(payment_id=payment.id)
    else:
        text += ("To'lov uchun adminga murojaat qiling — u to'lov usulini aytadi "
                 "va tasdiqlangach kurs darhol ochiladi.")
        await state.clear()
    try:
        await callback.message.edit_text(text, reply_markup=admin_aloqa_kb())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_aloqa_kb())
    await callback.answer()


@router.message(PaymentFlow.awaiting_receipt, F.photo | F.document)
async def receive_receipt(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    payment_id = data.get("payment_id")

    payment_q = await session.execute(select(Payment).where(Payment.id == payment_id))
    payment = payment_q.scalar_one_or_none()
    if not payment:
        await message.answer("❌ To'lov topilmadi. /start orqali qaytadan boshlang.")
        await state.clear()
        return

    fayl_id = message.photo[-1].file_id if message.photo else message.document.file_id
    payment.receipt_file_id = fayl_id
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
            if message.photo:
                await bot.send_photo(admin_id, photo=fayl_id, caption=admin_text,
                                     reply_markup=payment_verify_kb(payment.id))
            else:
                await bot.send_document(admin_id, document=fayl_id, caption=admin_text,
                                        reply_markup=payment_verify_kb(payment.id))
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
        if pkg.get("subject_id"):
            target_user.premium_subject_id = pkg["subject_id"]
        elif not uzaytirish:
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
