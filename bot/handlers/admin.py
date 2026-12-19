from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, func

from bot.database import User, Test, Topic, Payment, TestAttempt, AiChat
from bot.services import rollar
from bot.states import AdminFlow
from bot.keyboards import admin_main_kb
from bot.services import ai as ai_service
from datetime import datetime, timedelta

router = Router()


def admin_only(user: User) -> bool:
    return user.role == "admin"


@router.message(Command("admin"))
async def cmd_admin(message: Message, session, user: User):
    if not admin_only(user):
        await message.answer("🔒 Bu komanda faqat adminlar uchun.")
        return

    # Premium panel — jonli dashboard + 4 bo'lim
    from bot.handlers.admin_panel import _dashboard
    text, kb = await _dashboard(session)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    yesterday_start = today_start - timedelta(days=1)

    total_users = (await session.execute(select(func.count()).select_from(User))).scalar()
    new_today = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= today_start)
    )).scalar()
    new_yesterday = (await session.execute(
        select(func.count()).select_from(User).where(
            User.created_at >= yesterday_start, User.created_at < today_start
        )
    )).scalar()

    active_today = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id))).where(
            TestAttempt.attempted_at >= today_start
        )
    )).scalar()

    premium_active = (await session.execute(
        select(func.count()).select_from(User).where(
            User.premium_until > datetime.utcnow()
        )
    )).scalar()

    tests_today = (await session.execute(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.attempted_at >= today_start
        )
    )).scalar()

    revenue_today = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.status == "verified",
            Payment.verified_at >= today_start,
        )
    )).scalar()

    revenue_month = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.status == "verified",
            Payment.verified_at >= today_start - timedelta(days=30),
        )
    )).scalar()

    pending_payments = (await session.execute(
        select(func.count()).select_from(Payment).where(Payment.status == "pending_review")
    )).scalar()

    ai_cost_today = (await session.execute(
        select(func.coalesce(func.sum(AiChat.cost_usd), 0)).where(
            AiChat.created_at >= today_start
        )
    )).scalar()

    text = (
        f"📊 <b>STATISTIKA — {today.strftime('%d.%m.%Y')}</b>\n\n"
        f"<b>👥 Foydalanuvchilar:</b>\n"
        f"• Jami: <b>{total_users}</b>\n"
        f"• Bugun: <b>+{new_today}</b> (kecha: {new_yesterday})\n"
        f"• Bugun aktiv: <b>{active_today}</b>\n"
        f"• Premium aktiv: <b>{premium_active}</b>\n\n"
        f"<b>🧪 Aktivlik:</b>\n"
        f"• Bugungi testlar: <b>{tests_today}</b>\n\n"
        f"<b>💰 Daromad:</b>\n"
        f"• Bugun: <b>{revenue_today:,} so'm</b>\n"
        f"• 30 kun: <b>{revenue_month:,} so'm</b>\n\n"
        f"<b>⏳ Kutilmoqda:</b>\n"
        f"• Tasdiqlash uchun to'lovlar: <b>{pending_payments}</b>\n\n"
        f"<b>⚙️ Server xarajati:</b>\n"
        f"• Bugun: <b>${ai_cost_today:.3f}</b>\n"
    )
    await callback.message.edit_text(text, reply_markup=admin_main_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:pending_payments")
async def admin_pending_payments(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    q = (
        select(Payment, User)
        .join(User, User.id == Payment.user_id)
        .where(Payment.status == "pending_review")
        .order_by(Payment.created_at.desc())
        .limit(10)
    )
    rows = (await session.execute(q)).all()

    if not rows:
        await callback.message.edit_text(
            "✅ Kutilayotgan to'lov yo'q.",
            reply_markup=admin_main_kb()
        )
        await callback.answer()
        return

    text = "⏳ <b>Kutilayotgan to'lovlar:</b>\n\n"
    for payment, u in rows:
        text += (
            f"📋 #{payment.id} | {u.first_name} (@{u.tg_username or 'no'})\n"
            f"   💰 {payment.amount_uzs:,} | {payment.package_code}\n"
            f"   📅 {payment.created_at.strftime('%d.%m %H:%M')}\n\n"
        )

    await callback.message.edit_text(text, reply_markup=admin_main_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:users")
async def admin_users(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    q = select(User).order_by(User.xp.desc()).limit(15)
    users = (await session.execute(q)).scalars().all()

    text = "👥 <b>Top 15 foydalanuvchilar (XP bo'yicha):</b>\n\n"
    for i, u in enumerate(users, 1):
        premium = "💎" if u.premium_until and u.premium_until > datetime.utcnow() else ""
        text += (
            f"{i}. {u.first_name or 'Anonim'} {premium}\n"
            f"   ID: <code>{u.tg_user_id}</code> | ZehnCoin: {u.xp} | 🧪 {u.total_tests}\n\n"
        )

    await callback.message.edit_text(text, reply_markup=admin_main_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    await state.set_state(AdminFlow.broadcast_text)
    await callback.message.answer(
        "📢 <b>Broadcast xabar</b>\n\n"
        "Yubormoqchi bo'lgan matnni yozing.\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AdminFlow.broadcast_text, F.text)
async def admin_broadcast_send(message: Message, state: FSMContext, session, user: User):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    if not admin_only(user):
        await state.clear()
        return

    text = message.text
    users = (await session.execute(select(User))).scalars().all()

    await message.answer(f"📤 Yuborilmoqda... ({len(users)} foydalanuvchi)")

    sent = 0
    failed = 0
    for u in users:
        try:
            await message.bot.send_message(u.tg_user_id, f"📢 <b>Xabar</b>\n\n{text}")
            sent += 1
        except Exception:
            failed += 1

    await state.clear()
    await message.answer(
        f"✅ Yuborildi: <b>{sent}</b>\n"
        f"❌ Yetkazib bo'lmadi: <b>{failed}</b>"
    )


@router.callback_query(F.data == "admin:add_ai_test")
async def admin_add_ai_test_menu(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    if not ai_service.is_available():
        await callback.message.edit_text(
            "⚠️ Generator servisi sozlanmagan.\n\n"
            "Konfiguratsiyani tekshiring.",
            reply_markup=admin_main_kb()
        )
        await callback.answer()
        return

    # Faqat joriy fan mavzulari: aks holda matematikani tanlab turib
    # fizika va tarix mavzulari ham chiqadi.
    fan = rollar.faol_fan(user)
    sorov = select(Topic).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    rows = []
    for t in topics:
        rows.append([InlineKeyboardButton(
            text=f"{t.icon} {t.name_uz_lat}",
            callback_data=f"admin_gen:{t.id}"
        )])
    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:back")])

    await callback.message.edit_text(
        "⚙️ <b>Yangi test qo'shish</b>\n\n"
        "Qaysi mavzu uchun savol tayyorlaymiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_gen:"))
async def admin_gen_test(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    topic_id = int(callback.data.split(":")[1])
    topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        await callback.answer("Mavzu topilmadi", show_alert=True)
        return

    await callback.answer("⏳")
    msg = await callback.message.edit_text(f"⚙️ {topic.name_uz_lat} bo'yicha savol tayyorlanmoqda...")

    result = await ai_service.generate_test(topic.name_uz_lat, difficulty=0.0)
    if not result:
        await msg.edit_text("❌ Test tayyorlanmadi.", reply_markup=admin_main_kb())
        return

    data = result["data"]
    new_test = Test(
        topic_id=topic_id,
        question_text=data["question"],
        options=data["options"],
        correct_option_id=data["correct"],
        explanation=data["explanation"],
        source="ai",
        is_ai_generated=True,
        is_published=True,
    )
    session.add(new_test)
    await session.commit()
    await session.refresh(new_test)

    from bot.services import latex_render as _lr
    from html import escape as _h
    question_preview, _ = _lr.prepare_text_for_telegram(data["question"][:200])
    preview = (
        f"✅ <b>Test #{new_test.id} qo'shildi</b>\n\n"
        f"📌 Mavzu: {_h(topic.name_uz_lat)}\n"
        f"❓ {question_preview}...\n"
        f"✅ To'g'ri: {_h(data['correct'])}\n"
    )
    await msg.edit_text(preview, reply_markup=admin_main_kb())


@router.callback_query(F.data == "admin:back")
async def admin_back(callback: CallbackQuery, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await callback.message.edit_text(
        "👑 <b>ADMIN PANEL</b>",
        reply_markup=admin_main_kb()
    )
    await callback.answer()
