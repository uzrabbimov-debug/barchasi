"""Admin: Milliy Sertifikat ruxsat berish va boshqarish (user ID orqali)."""
import logging
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func

from bot.database import User, Promocode, CertificateGrant, PromocodeAttempt
from bot.handlers.admin import admin_only

log = logging.getLogger(__name__)
router = Router()


class GrantFlow(StatesGroup):
    user_id = State()
    promocode = State()
    amount = State()
    notes = State()
    confirm = State()


# ==================== /grant <user_id> [promocode] ====================

@router.message(Command("grant"))
async def cmd_grant(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "👨‍💼 <b>Foydalanuvchiga sertifikat ruxsati berish</b>\n\n"
            "Foydalanish:\n"
            "<code>/grant USER_ID</code> — barcha promokodlarga ruxsat\n"
            "<code>/grant USER_ID PROMOKOD</code> — bitta promokodga\n\n"
            "Misol: <code>/grant 8309493312 ALG_03_QUAD</code>"
        )
        return

    try:
        target_tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID raqam bo'lishi kerak.")
        return

    promo_code = args[2].strip().upper() if len(args) > 2 else None

    target_user = (await session.execute(
        select(User).where(User.tg_user_id == target_tg_id)
    )).scalar_one_or_none()

    if not target_user:
        await message.answer(
            f"❌ User ID <code>{target_tg_id}</code> bot'da topilmadi.\n"
            "User avval bot'ga /start yuborishi kerak."
        )
        return

    promo = None
    if promo_code:
        promo = (await session.execute(
            select(Promocode).where(Promocode.code == promo_code)
        )).scalar_one_or_none()
        if not promo:
            await message.answer(f"❌ <code>{promo_code}</code> — bunday promokod yo'q.")
            return

    await state.update_data(
        target_user_id=target_user.id,
        target_tg_id=target_tg_id,
        target_name=target_user.first_name,
        promocode_id=promo.id if promo else None,
        promocode_name=promo.code if promo else None,
    )

    await message.answer(
        f"👤 Foydalanuvchi: <b>{target_user.first_name}</b>\n"
        f"🆔 Telegram ID: <code>{target_tg_id}</code>\n"
        f"🎟 Promokod: <b>{promo.code if promo else 'BARCHASIGA RUXSAT'}</b>\n\n"
        f"💰 To'lov summasini yozing (so'mda, masalan: <code>1500000</code>)\n"
        f"Yoki <code>0</code> deb yozing (bepul / sinov):"
    )
    await state.set_state(GrantFlow.amount)


@router.message(GrantFlow.amount, F.text)
async def grant_amount(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return
    try:
        amount = int(message.text.replace(" ", "").replace(",", "").strip())
        if amount < 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Summa noto'g'ri. Faqat son.")
        return

    await state.update_data(amount=amount)
    await message.answer(
        "📝 Izoh yoki to'lov usuli (Click, naqd, va h.k.) — ixtiyoriy.\n"
        "Yoki <code>skip</code> deb yozing:"
    )
    await state.set_state(GrantFlow.notes)


@router.message(GrantFlow.notes, F.text)
async def grant_notes(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return

    notes = message.text.strip()
    if notes.lower() == "skip":
        notes = None

    data = await state.get_data()

    grant = CertificateGrant(
        user_id=data["target_user_id"],
        promocode_id=data.get("promocode_id"),
        all_promocodes=(data.get("promocode_id") is None),
        amount_paid_uzs=data["amount"],
        notes=notes,
        granted_by_id=user.id,
    )
    session.add(grant)
    await session.commit()
    await session.refresh(grant)

    promo_text = data["promocode_name"] or "BARCHASIGA"
    amount_text = f"{data['amount']:,} so'm" if data["amount"] > 0 else "BEPUL"

    await message.answer(
        f"✅ <b>RUXSAT BERILDI!</b>\n\n"
        f"👤 User: {data['target_name']} (<code>{data['target_tg_id']}</code>)\n"
        f"🎟 Promokod: <b>{promo_text}</b>\n"
        f"💰 Summa: {amount_text}\n"
        f"📝 Izoh: {notes or '—'}\n"
        f"🆔 Grant ID: #{grant.id}\n\n"
        f"User'ga avtomatik xabar yuboraman..."
    )

    # User'ga xabar yuborish
    try:
        target = (await session.execute(
            select(User).where(User.id == data["target_user_id"])
        )).scalar_one_or_none()

        if target:
            user_msg = (
                f"🎉 <b>Tabriklaymiz! Sertifikat ruxsat berildi!</b>\n\n"
                f"Admin sizga <b>{promo_text}</b> promokod{'lar' if data.get('promocode_id') is None else ''}ga ruxsat berdi.\n\n"
            )
            if data.get("promocode_id"):
                user_msg += f"Promokodni kiriting: <code>{promo_text}</code>\n\nYoki 🎟 Promokod tugmasini bosing."
            else:
                user_msg += "Barcha aktiv promokodlardan foydalanishingiz mumkin.\n\n🎟 Promokod tugmasini bosing."

            await message.bot.send_message(target.tg_user_id, user_msg)
            await message.answer("📤 User xabardor qilindi ✓")
    except Exception as e:
        log.warning(f"Notify user failed: {e}")
        await message.answer(f"⚠️ User'ga xabar yuborib bo'lmadi: {e}")

    await state.clear()


# ==================== Ro'yxat ====================

@router.callback_query(F.data == "admin:grants")
async def list_grants(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    grants = (await session.execute(
        select(CertificateGrant, User, Promocode)
        .join(User, User.id == CertificateGrant.user_id)
        .outerjoin(Promocode, Promocode.id == CertificateGrant.promocode_id)
        .order_by(CertificateGrant.granted_at.desc())
        .limit(20)
    )).all()

    if not grants:
        text = (
            "📋 <b>Sertifikat ruxsatlari ro'yxati bo'sh.</b>\n\n"
            "Ruxsat berish uchun:\n"
            "<code>/grant USER_ID</code>\n"
            "<code>/grant USER_ID PROMOKOD</code>"
        )
    else:
        text = "🎓 <b>Oxirgi sertifikat ruxsatlari:</b>\n\n"
        for g, u, p in grants:
            status = "❌" if g.is_revoked else "✅"
            promo_text = p.code if p else "BARCHASIGA"
            amount = f"{g.amount_paid_uzs:,} so'm" if g.amount_paid_uzs else "bepul"
            text += (
                f"{status} <code>#{g.id}</code> | {u.first_name} (<code>{u.tg_user_id}</code>)\n"
                f"   🎟 {promo_text} • 💰 {amount}\n"
                f"   📅 {g.granted_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            )
        text += "🔄 Ruxsatni bekor qilish: <code>/revoke GRANT_ID</code>"

    from bot.keyboards import admin_main_kb
    try:
        await callback.message.edit_text(text, reply_markup=admin_main_kb())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_main_kb())
    await callback.answer()


@router.message(Command("revoke"))
async def cmd_revoke(message: Message, session, user: User):
    if not admin_only(user):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("Foydalanish: <code>/revoke GRANT_ID</code>")
        return

    try:
        grant_id = int(args[1])
    except ValueError:
        await message.answer("❌ Grant ID noto'g'ri.")
        return

    grant = (await session.execute(
        select(CertificateGrant).where(CertificateGrant.id == grant_id)
    )).scalar_one_or_none()

    if not grant:
        await message.answer(f"❌ Grant #{grant_id} topilmadi.")
        return

    grant.is_revoked = True
    await session.commit()
    await message.answer(f"✅ Grant #{grant_id} bekor qilindi.")


@router.message(Command("user_info"))
async def cmd_user_info(message: Message, session, user: User):
    """Admin uchun: user haqida ma'lumot."""
    if not admin_only(user):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("Foydalanish: <code>/user_info USER_ID</code>")
        return

    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID noto'g'ri.")
        return

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id)
    )).scalar_one_or_none()

    if not target:
        await message.answer(f"❌ User ID <code>{tg_id}</code> topilmadi.")
        return

    grants_count = (await session.execute(
        select(func.count()).select_from(CertificateGrant).where(
            CertificateGrant.user_id == target.id,
            CertificateGrant.is_revoked == False,
        )
    )).scalar() or 0

    is_premium_now = target.premium_until and target.premium_until > datetime.utcnow()
    if is_premium_now:
        premium_line = "✅ aktiv (" + target.premium_until.strftime('%d.%m.%Y') + ")"
    else:
        premium_line = "❌ yo'q"

    text = (
        f"👤 <b>{target.first_name or 'User'}</b>\n"
        f"🆔 TG ID: <code>{target.tg_user_id}</code>\n"
        f"👨‍💼 Username: @{target.tg_username or 'no_username'}\n"
        f"🎭 Rol: <b>{target.role}</b>\n"
        f"💎 Premium: {premium_line}\n\n"
        f"📊 Statistika:\n"
        f"• ZehnCoin: {target.xp}\n"
        f"• Streak: {target.streak_days} kun\n"
        f"• Testlar: {target.total_tests} (to'g'ri: {target.correct_tests})\n\n"
        f"🎓 Sertifikat ruxsatlari: <b>{grants_count}</b>\n\n"
        f"📅 Ro'yxatdan o'tgan: {target.created_at.strftime('%d.%m.%Y')}\n"
        f"⏰ Oxirgi aktivlik: {target.last_active_at.strftime('%d.%m.%Y %H:%M')}\n\n"
        f"<b>Komandalar:</b>\n"
        f"• <code>/grant {tg_id}</code> — sertifikat ruxsati\n"
        f"• <code>/grant {tg_id} PROMOKOD</code> — bitta promokodga ruxsat"
    )
    await message.answer(text)
