"""Kengaytirilgan admin paneli — raqobatchilarda yo'q darajada qulay."""
import logging
from datetime import datetime, timedelta, date
from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func, and_, or_

from bot.database import (
    User, TestAttempt, Test, Topic, Payment, AiChat,
    Promocode, PromocodeAttempt, PromocodeTest, CertificateGrant,
    ParentLink,
)
from bot.handlers.admin.admin import admin_only
from bot.handlers.admin.moliya_bot import start_finance_jobs, stop_finance_jobs

log = logging.getLogger(__name__)
router = Router()
router.startup.register(start_finance_jobs)
router.shutdown.register(stop_finance_jobs)


class AdminSearch(StatesGroup):
    awaiting_query = State()
    dm_message = State()  # admin -> foydalanuvchiga shaxsiy xabar


def advanced_admin_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Dashboard", callback_data="adv:dashboard"),
            InlineKeyboardButton(text="📈 Voronka", callback_data="adv:funnel"),
        ],
        [
            InlineKeyboardButton(text="💰 Moliya", callback_data="adv:finance"),
            InlineKeyboardButton(text="🎯 Retention", callback_data="adv:retention"),
        ],
        [
            InlineKeyboardButton(text="🔍 User qidirish", callback_data="adv:search"),
            InlineKeyboardButton(text="👥 TOP user'lar", callback_data="adv:top_users"),
        ],
        [
            InlineKeyboardButton(text="📚 Kontent menejer", callback_data="adv:content"),
            InlineKeyboardButton(text="📥 Bulk yuklash (10k+)", callback_data="adv:bulk"),
        ],
        [
            InlineKeyboardButton(text="👨‍👩‍👧 Ota-onalar", callback_data="adv:parents"),
            InlineKeyboardButton(text="🎟 Promokodlar", callback_data="admin:list_promocodes"),
        ],
        [
            InlineKeyboardButton(text="📢 Broadcast", callback_data="admin:broadcast"),
            InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="adv:settings"),
        ],
        [InlineKeyboardButton(text="⬅️ Oddiy panelga", callback_data="admin:back")],
    ])


@router.message(Command("admin_pro"))
async def cmd_admin_pro(message: Message, user: User):
    if not admin_only(user):
        return
    await message.answer(
        "👑 <b>ADMIN PRO PANEL</b>\n\n"
        "Kengaytirilgan boshqaruv va tahlil paneli.\n"
        "Quyidagi bo'limlardan birini tanlang:",
        reply_markup=advanced_admin_kb(),
    )


@router.callback_query(F.data == "adv:menu")
async def adv_menu(callback: CallbackQuery, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await callback.message.edit_text(
        "👑 <b>ADMIN PRO PANEL</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=advanced_admin_kb(),
    )
    await callback.answer()


# ==================== 📊 DASHBOARD ====================

@router.callback_query(F.data == "adv:dashboard")
async def dashboard(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    yesterday = today_start - timedelta(days=1)
    week_ago = today_start - timedelta(days=7)
    month_ago = today_start - timedelta(days=30)

    # Foydalanuvchilar
    total_users = (await session.execute(select(func.count()).select_from(User))).scalar() or 0
    new_today = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= today_start)
    )).scalar() or 0
    new_yesterday = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= yesterday, User.created_at < today_start)
    )).scalar() or 0
    new_week = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= week_ago)
    )).scalar() or 0
    new_month = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= month_ago)
    )).scalar() or 0

    # Aktiv
    dau = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id))).where(TestAttempt.attempted_at >= today_start)
    )).scalar() or 0

    wau = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id))).where(TestAttempt.attempted_at >= week_ago)
    )).scalar() or 0

    mau = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id))).where(TestAttempt.attempted_at >= month_ago)
    )).scalar() or 0

    # Premium
    premium_now = (await session.execute(
        select(func.count()).select_from(User).where(User.premium_until > datetime.utcnow())
    )).scalar() or 0

    # Daromad
    rev_today = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.status == "verified", Payment.verified_at >= today_start
        )
    )).scalar() or 0
    rev_week = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.status == "verified", Payment.verified_at >= week_ago
        )
    )).scalar() or 0
    rev_month = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.status == "verified", Payment.verified_at >= month_ago
        )
    )).scalar() or 0

    # Testlar
    tests_today = (await session.execute(
        select(func.count()).select_from(TestAttempt).where(TestAttempt.attempted_at >= today_start)
    )).scalar() or 0
    tests_week = (await session.execute(
        select(func.count()).select_from(TestAttempt).where(TestAttempt.attempted_at >= week_ago)
    )).scalar() or 0

    # Server xarajati
    cost_today = (await session.execute(
        select(func.coalesce(func.sum(AiChat.cost_usd), 0)).where(AiChat.created_at >= today_start)
    )).scalar() or 0
    cost_month = (await session.execute(
        select(func.coalesce(func.sum(AiChat.cost_usd), 0)).where(AiChat.created_at >= month_ago)
    )).scalar() or 0

    # Promokod
    promo_total = (await session.execute(select(func.count()).select_from(Promocode))).scalar() or 0
    promo_active = (await session.execute(
        select(func.count()).select_from(Promocode).where(Promocode.is_active == True)
    )).scalar() or 0

    # Ota-onalar
    parents_count = (await session.execute(
        select(func.count(func.distinct(ParentLink.parent_user_id))).where(ParentLink.is_active == True)
    )).scalar() or 0

    pending_payments = (await session.execute(
        select(func.count()).select_from(Payment).where(Payment.status == "pending_review")
    )).scalar() or 0

    delta_new = new_today - new_yesterday
    delta_arrow = "📈" if delta_new > 0 else ("📉" if delta_new < 0 else "➡️")

    text = (
        f"📊 <b>DASHBOARD — {today.strftime('%d.%m.%Y')}</b>\n\n"
        f"<b>👥 FOYDALANUVCHILAR</b>\n"
        f"  • Jami: <b>{total_users}</b>\n"
        f"  • Bugun yangi: <b>{new_today}</b> {delta_arrow} (kecha: {new_yesterday})\n"
        f"  • 7 kun: <b>{new_week}</b>\n"
        f"  • 30 kun: <b>{new_month}</b>\n\n"
        f"<b>🎯 AKTIVLIK</b>\n"
        f"  • DAU (bugun): <b>{dau}</b>\n"
        f"  • WAU (hafta): <b>{wau}</b>\n"
        f"  • MAU (oy): <b>{mau}</b>\n"
        f"  • DAU/MAU: <b>{int(dau*100/mau) if mau else 0}%</b>\n\n"
        f"<b>💎 PREMIUM</b>\n"
        f"  • Aktiv: <b>{premium_now}</b>\n"
        f"  • Konversiya: <b>{int(premium_now*100/total_users) if total_users else 0}%</b>\n"
        f"  • Kutilmoqda: <b>{pending_payments}</b>\n\n"
        f"<b>💰 DAROMAD</b>\n"
        f"  • Bugun: <b>{rev_today:,} so'm</b>\n"
        f"  • 7 kun: <b>{rev_week:,} so'm</b>\n"
        f"  • 30 kun: <b>{rev_month:,} so'm</b>\n\n"
        f"<b>🧪 TESTLAR</b>\n"
        f"  • Bugun: <b>{tests_today}</b>\n"
        f"  • Haftalik: <b>{tests_week}</b>\n\n"
        f"<b>⚙️ SERVER XARAJATI</b>\n"
        f"  • Bugun: <b>${cost_today:.3f}</b>\n"
        f"  • 30 kun: <b>${cost_month:.2f}</b>\n\n"
        f"<b>📦 BOSHQA</b>\n"
        f"  • Promokodlar: {promo_active}/{promo_total} aktiv\n"
        f"  • Ulangan ota-onalar: <b>{parents_count}</b>\n"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Yangilash", callback_data="adv:dashboard")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer("Yangilandi")


# ==================== 📈 KONVERSIYA VORONKASI ====================

@router.callback_query(F.data == "adv:funnel")
async def funnel(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    from bot.config import settings

    if not settings.LEGACY_MIXED_ANALYTICS_ENABLED:
        # Voronka fanlarni aralashtirardi — fan kesimidagisi: 📚 Fanlar bo'yicha tahlil → 🚪 Funnel.
        await callback.answer("🔜 Fanlar kesimida yangilanmoqda", show_alert=True)
        return

    month_ago = datetime.utcnow() - timedelta(days=30)

    # 30 kunlik foydalanuvchilar yo'li
    total_started = (await session.execute(
        select(func.count()).select_from(User).where(User.created_at >= month_ago)
    )).scalar() or 0

    onboarded = (await session.execute(
        select(func.count()).select_from(User).where(
            User.created_at >= month_ago, User.onboarded == True
        )
    )).scalar() or 0

    # Testdan o'tganlar (1+ test)
    test_users = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id))).where(
            TestAttempt.attempted_at >= month_ago
        )
    )).scalar() or 0

    # Aktiv (10+ test)
    active_subq = (
        select(TestAttempt.user_id, func.count().label("c"))
        .where(TestAttempt.attempted_at >= month_ago)
        .group_by(TestAttempt.user_id)
        .having(func.count() >= 10)
        .subquery()
    )
    active_users = (await session.execute(select(func.count()).select_from(active_subq))).scalar() or 0

    # Premium sotib olganlar
    # 11.10.2026: to'lov faqat `payments` da emas. Kurslar «💰 Sotuvlar»
    # paneli orqali (`sales`) va obuna sifatida (`user_subject_subscriptions`)
    # yoziladi — eski hisob ularni ko'rmasdi va konversiyani ~2,5 baravar
    # past ko'rsatardi (24 o'rniga 60 kishi).
    from sqlalchemy import text as _sql
    paid_users = (await session.execute(_sql(
        "SELECT COUNT(DISTINCT x) FROM ("
        " SELECT user_id x FROM payments WHERE status='verified' AND verified_at >= :m"
        " UNION SELECT user_id FROM user_subject_subscriptions"
        "  WHERE created_at >= :m AND user_id IS NOT NULL"
        " UNION SELECT COALESCE(s.user_id, c.user_id) FROM sales s"
        "  LEFT JOIN customers c ON c.id = s.customer_id"
        "  WHERE s.created_at >= :m AND COALESCE(s.user_id, c.user_id) IS NOT NULL)"),
        {"m": month_ago})).scalar() or 0

    def percent(n, total):
        return f"{int(n*100/total)}%" if total else "0%"

    def bar(n, total):
        if not total:
            return "░" * 10
        bar_len = int(n / total * 10)
        return "▓" * bar_len + "░" * (10 - bar_len)

    text = (
        f"📈 <b>KONVERSIYA VORONKASI (30 kun)</b>\n\n"
        f"<code>{bar(total_started, total_started)}</code> "
        f"1. <b>Ro'yxatdan o'tdi:</b> {total_started}\n"
        f"<code>{bar(onboarded, total_started)}</code> "
        f"2. <b>Onboarding tugatdi:</b> {onboarded} ({percent(onboarded, total_started)})\n"
        f"<code>{bar(test_users, total_started)}</code> "
        f"3. <b>Birinchi test ishladi:</b> {test_users} ({percent(test_users, total_started)})\n"
        f"<code>{bar(active_users, total_started)}</code> "
        f"4. <b>10+ test (aktiv):</b> {active_users} ({percent(active_users, total_started)})\n"
        f"<code>{bar(paid_users, total_started)}</code> "
        f"5. <b>Premium sotib oldi:</b> {paid_users} ({percent(paid_users, total_started)})\n\n"
        f"💡 <b>Tahlil:</b>\n"
    )

    # Avtomatik tavsiyalar
    if total_started > 0:
        ob_rate = onboarded * 100 / total_started
        test_rate = test_users * 100 / total_started
        active_rate = active_users * 100 / total_started
        paid_rate = paid_users * 100 / total_started

        if ob_rate < 70:
            text += f"⚠️ Onboarding past ({ob_rate:.0f}%) — placement test'ni soddalashtiring\n"
        if test_rate < 80 and onboarded > 0:
            text += f"⚠️ Birinchi test {test_rate:.0f}% — bosh menyu CTA'sini kuchaytiring\n"
        if active_rate < 30:
            text += f"⚠️ Aktiv user past ({active_rate:.0f}%) — Streak/notification kerak\n"
        if paid_rate < 3:
            text += f"⚠️ To'lov konversiya past ({paid_rate:.1f}%) — paket sahifasini optimallashtiring\n"
        elif paid_rate >= 5:
            text += f"✅ To'lov konversiya ajoyib ({paid_rate:.1f}%)!\n"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Yangilash", callback_data="adv:funnel")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== 💰 MOLIYAVIY PANEL ====================

@router.callback_query(F.data == "adv:finance")
async def finance_menu(callback: CallbackQuery):
    from bot.handlers.admin.moliya_bot import open_menu
    await open_menu(callback)


@router.callback_query(F.data == "adv:finance:old")
async def finance(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    now = datetime.utcnow()
    today = now.date()
    today_start = datetime.combine(today, datetime.min.time())
    month_ago = today_start - timedelta(days=30)

    # Daromad bo'yicha paketlar
    by_package = (await session.execute(
        select(Payment.package_code, func.count(), func.coalesce(func.sum(Payment.amount_uzs), 0))
        .where(Payment.status == "verified", Payment.verified_at >= month_ago)
        .group_by(Payment.package_code)
    )).all()

    # Sertifikat daromadi
    cert_revenue = (await session.execute(
        select(func.coalesce(func.sum(CertificateGrant.amount_paid_uzs), 0))
        .where(CertificateGrant.granted_at >= month_ago)
    )).scalar() or 0

    cert_count = (await session.execute(
        select(func.count()).select_from(CertificateGrant)
        .where(CertificateGrant.granted_at >= month_ago)
    )).scalar() or 0

    # Total
    pkg_total_revenue = sum(r[2] or 0 for r in by_package)
    pkg_total_count = sum(r[1] or 0 for r in by_package)
    total_revenue = pkg_total_revenue + cert_revenue

    # Server xarajat
    cost_month = (await session.execute(
        select(func.coalesce(func.sum(AiChat.cost_usd), 0)).where(AiChat.created_at >= month_ago)
    )).scalar() or 0
    cost_uzs = int(cost_month * 12_500)  # USD → UZS taxminiy

    # Sof foyda (taxminiy)
    net = total_revenue - cost_uzs

    text = (
        f"💰 <b>MOLIYAVIY PANEL (30 kun)</b>\n\n"
        f"<b>📦 PREMIUM OBUNALAR:</b>\n"
    )

    if by_package:
        for pkg, cnt, rev in by_package:
            avg = int((rev or 0) / cnt) if cnt else 0
            text += f"  • <code>{pkg}</code>: {cnt} ta, {(rev or 0):,} so'm (o'rtacha {avg:,})\n"
        text += f"\n  💵 Jami: <b>{pkg_total_revenue:,} so'm</b> ({pkg_total_count} to'lov)\n\n"
    else:
        text += "  Hech qanday to'lov yo'q\n\n"

    text += (
        f"<b>🎓 SERTIFIKAT GRANTLAR:</b>\n"
        f"  • {cert_count} ta grant\n"
        f"  • <b>{cert_revenue:,} so'm</b>\n\n"
        f"<b>📊 JAMI DAROMAD:</b>\n"
        f"  • Yalpi: <b>{total_revenue:,} so'm</b>\n"
        f"  • Server xarajati: <b>{cost_uzs:,} so'm</b> (${cost_month:.2f})\n"
        f"  • Sof: <b>{net:,} so'm</b>\n"
        f"  • Marjin: <b>{int(net*100/total_revenue) if total_revenue else 0}%</b>\n"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Yangilash", callback_data="adv:finance:old")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== 🎯 RETENTION ====================

@router.callback_query(F.data == "adv:retention")
async def retention(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    now = datetime.utcnow()

    # Bugun, kecha, 7 kun, 30 kun oldin ro'yxatdan o'tganlar va ulardan necha foiz aktiv
    cohorts = [
        ("Bugun", 0, 1),
        ("Kecha", 1, 2),
        ("3 kun oldin", 3, 4),
        ("7 kun oldin", 7, 8),
        ("14 kun oldin", 14, 15),
        ("30 kun oldin", 30, 31),
    ]

    text = "🎯 <b>RETENTION (cohort tahlili)</b>\n\n"
    text += "<code>Cohort       Ro'yxat  7-kun  active</code>\n"

    for name, from_days, to_days in cohorts:
        cohort_start = now - timedelta(days=to_days)
        cohort_end = now - timedelta(days=from_days)

        users_in = list((await session.execute(
            select(User.id).where(User.created_at >= cohort_start, User.created_at < cohort_end)
        )).scalars().all())

        cohort_size = len(users_in)
        if cohort_size == 0:
            text += f"<code>{name:<12} {cohort_size:>5}    -      -</code>\n"
            continue

        # 7-kun retention: shu cohortdan necha foiz oxirgi 7 kunda aktiv
        active_7d = (await session.execute(
            select(func.count(func.distinct(TestAttempt.user_id))).where(
                TestAttempt.user_id.in_(users_in),
                TestAttempt.attempted_at >= now - timedelta(days=7),
            )
        )).scalar() or 0

        pct = int(active_7d * 100 / cohort_size)
        text += f"<code>{name:<12} {cohort_size:>5}  {active_7d:>4}   {pct:>3}%</code>\n"

    text += (
        "\n💡 <b>Yo'l ko'rsatkichlar:</b>\n"
        "• 7-kun retention &gt;= 40% — ajoyib\n"
        "• 7-kun retention 20-40% — yaxshi\n"
        "• 7-kun retention &lt; 20% — eslatma kerak"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== 🔍 USER QIDIRISH ====================

@router.callback_query(F.data == "adv:search")
async def search_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await state.set_state(AdminSearch.awaiting_query)
    await callback.message.answer(
        "🔍 <b>User qidirish</b>\n\n"
        "User'ni topish uchun quyidagilardan birini yozing:\n"
        "• Telegram ID (raqam): <code>8309493312</code>\n"
        "• Username: <code>@uzzehnadmin1</code>\n"
        "• Ism: <code>UZZEHN admin</code>\n"
        "• Telefon: <code>+998508079277</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AdminSearch.awaiting_query, F.text)
async def search_query(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    query = message.text.strip()
    results = []

    # ID bilan
    try:
        tg_id = int(query)
        u = (await session.execute(select(User).where(User.tg_user_id == tg_id))).scalar_one_or_none()
        if u:
            results.append(u)
    except ValueError:
        pass

    # Username
    if not results:
        clean = query.lstrip("@")
        users = list((await session.execute(
            select(User).where(User.tg_username.ilike(f"%{clean}%")).limit(10)
        )).scalars().all())
        results.extend(users)

    # Ism
    if not results:
        users = list((await session.execute(
            select(User).where(User.first_name.ilike(f"%{query}%")).limit(10)
        )).scalars().all())
        results.extend(users)

    # Telefon
    if not results:
        users = list((await session.execute(
            select(User).where(User.phone.ilike(f"%{query}%")).limit(10)
        )).scalars().all())
        results.extend(users)

    await state.clear()

    if not results:
        await message.answer(f"❌ <code>{query}</code> uchun hech narsa topilmadi.")
        return

    if len(results) == 1:
        await _show_user_card(message, session, results[0])
        return

    text = f"🔍 <b>{len(results)} ta user topildi:</b>\n\n"
    kb_rows = []
    for u in results[:10]:
        text += f"• {u.first_name} (@{u.tg_username or '-'}) — <code>{u.tg_user_id}</code>\n"
        kb_rows.append([InlineKeyboardButton(
            text=f"{u.first_name} ({u.tg_user_id})",
            callback_data=f"adv:user:{u.id}",
        )])
    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows))


@router.callback_query(F.data.startswith("adv:user:"))
async def view_user(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    user_id = int(callback.data.split(":")[2])
    target = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not target:
        await callback.answer("Topilmadi", show_alert=True)
        return
    await _show_user_card(callback.message, session, target)
    await callback.answer()


async def _show_user_card(message: Message, session, target: User):
    is_prem = target.premium_until and target.premium_until > datetime.utcnow()
    accuracy = int(target.correct_tests * 100 / target.total_tests) if target.total_tests else 0

    # Grantlar
    grants_count = (await session.execute(
        select(func.count()).select_from(CertificateGrant).where(
            CertificateGrant.user_id == target.id,
            CertificateGrant.is_revoked == False,
        )
    )).scalar() or 0

    # To'lovlar
    pay_total = (await session.execute(
        select(func.coalesce(func.sum(Payment.amount_uzs), 0)).where(
            Payment.user_id == target.id, Payment.status == "verified"
        )
    )).scalar() or 0

    # Ota-ona
    has_parent = (await session.execute(
        select(func.count()).select_from(ParentLink).where(
            ParentLink.child_user_id == target.id, ParentLink.is_active == True,
        )
    )).scalar() or 0

    prem_line = f"💎 Premium ({target.premium_until.strftime('%d.%m.%Y')} gacha)" if is_prem else "🆓 Bepul"

    text = (
        f"👤 <b>{target.first_name or 'User'}</b>\n"
        f"🆔 TG ID: <code>{target.tg_user_id}</code>\n"
        f"📱 Username: @{target.tg_username or '—'}\n"
        f"☎️ Telefon: {target.phone or '—'}\n"
        f"🎭 Rol: <b>{target.role}</b>\n"
        f"📊 Status: {prem_line}\n\n"
        f"<b>📈 STATISTIKA:</b>\n"
        f"  • Zehan Coin: {target.xp}\n"
        f"  • Streak: {target.streak_days} kun\n"
        f"  • Testlar: {target.total_tests} ({accuracy}% aniqlik)\n"
        f"  • Goal: {target.goal or '—'}\n\n"
        f"<b>💰 MOLIYA:</b>\n"
        f"  • Jami to'lov: {pay_total:,} so'm\n"
        f"  • Sertifikat grants: {grants_count}\n"
        f"  • Ota-ona ulanganmi: {'Ha' if has_parent else 'Yoq'}\n\n"
        f"📅 Ro'yxat: {target.created_at.strftime('%d.%m.%Y')}\n"
        f"⏰ Oxirgi aktivlik: {target.last_active_at.strftime('%d.%m.%Y %H:%M') if target.last_active_at else '—'}"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🎓 Grant berish", callback_data=f"adv:grant:{target.tg_user_id}"),
            InlineKeyboardButton(text="💎 Premium berish", callback_data=f"adv:make_prem:{target.id}"),
        ],
        [
            InlineKeyboardButton(text="📨 Xabar yuborish", callback_data=f"adv:dm:{target.id}"),
            InlineKeyboardButton(text="🗑 Premiumni o'chirish", callback_data=f"adv:revoke_prem:{target.id}"),
        ],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    try:
        await message.edit_text(text, reply_markup=kb)
    except Exception:
        await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("adv:dm:"))
async def adv_dm_start(callback: CallbackQuery, state: FSMContext, user: User):
    """Admin foydalanuvchiga shaxsiy xabar yuborishni boshlaydi."""
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    target_db_id = int(callback.data.split(":")[2])
    await state.update_data(dm_target_id=target_db_id)
    await state.set_state(AdminSearch.dm_message)
    await callback.message.answer(
        "📨 <b>Shaxsiy xabar</b>\n\n"
        "Foydalanuvchiga yubormoqchi bo'lgan matnni yozing.\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AdminSearch.dm_message, F.text)
async def adv_dm_send(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        await state.clear()
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    data = await state.get_data()
    target_db_id = data.get("dm_target_id")
    await state.clear()

    target = (await session.execute(select(User).where(User.id == target_db_id))).scalar_one_or_none()
    if not target:
        await message.answer("❌ Foydalanuvchi topilmadi.")
        return

    try:
        await message.bot.send_message(
            target.tg_user_id,
            f"📨 <b>Admin'dan xabar</b>\n\n{message.text}"
        )
        await message.answer(f"✅ Yuborildi → {target.first_name or target.tg_user_id}")
    except Exception as e:
        await message.answer(f"❌ Yuborib bo'lmadi: {e}")


@router.callback_query(F.data.startswith("adv:grant:"))
async def quick_grant(callback: CallbackQuery, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    tg_id = callback.data.split(":")[2]
    await callback.message.answer(
        f"🎓 Sertifikat ruxsati berish uchun:\n"
        f"<code>/grant {tg_id}</code> — barcha promokodlarga\n"
        f"<code>/grant {tg_id} PROMOKOD</code> — bitta promokodga"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adv:make_prem:"))
async def make_premium(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    target_id = int(callback.data.split(":")[2])
    target = (await session.execute(select(User).where(User.id == target_id))).scalar_one_or_none()
    if not target:
        await callback.answer("Topilmadi", show_alert=True)
        return

    # Ilgari bu yerda qat'iy 30 kun berilardi va tarif tanlanmasdi.
    # Endi admin tarifni o'zi tanlaydi — berish `admin_grant.py` da.
    from bot.handlers.admin.admin_grant import tarif_tugmalari

    holat = ""
    if target.premium_until and target.premium_until > datetime.utcnow():
        qoldi = (target.premium_until - datetime.utcnow()).days
        holat = f"\n⚠️ Hozir premiumi bor — {qoldi} kun qolgan (ustiga qo'shiladi)."

    nom = target.first_name or "Ismsiz"
    kim = f"{nom} (@{target.tg_username})" if target.tg_username else nom
    await callback.message.answer(
        f"👤 {kim}{holat}\n\nTarifni tanlang:",
        reply_markup=tarif_tugmalari(target.id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adv:revoke_prem:"))
async def revoke_premium(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    target_id = int(callback.data.split(":")[2])
    target = (await session.execute(select(User).where(User.id == target_id))).scalar_one_or_none()
    if not target:
        await callback.answer("Topilmadi", show_alert=True)
        return

    target.premium_until = None
    if target.role == "premium":
        target.role = "free"
    await session.commit()
    await callback.answer("✅ Premium o'chirildi", show_alert=True)
    await _show_user_card(callback.message, session, target)


# ==================== 👥 TOP USERS ====================

@router.callback_query(F.data == "adv:top_users")
async def top_users(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    top_xp = list((await session.execute(
        select(User).order_by(User.xp.desc()).limit(10)
    )).scalars().all())

    text = "🏆 <b>TOP 10 (Zehan Coin bo'yicha)</b>\n\n"
    for i, u in enumerate(top_xp, 1):
        is_prem = u.premium_until and u.premium_until > datetime.utcnow()
        prem = "💎" if is_prem else ""
        text += (
            f"{i}. <b>{u.first_name}</b> {prem}\n"
            f"   Zehan Coin: {u.xp} • Streak: {u.streak_days} • Testlar: {u.total_tests}\n"
            f"   <code>{u.tg_user_id}</code>\n\n"
        )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== 📚 KONTENT MENEJER ====================

@router.callback_query(F.data == "adv:content")
async def content_menu(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    # Hisoblar
    # `section_no > 0` — boshqa hamma ekran bilan bir xil shart
    # (`admin_panel`, `expert_admin`, `journey`, `kontent_matritsa`).
    # Suzgichsiz sanoq 768 o'rniga 821 beradi: farq o'quvchi hech
    # qachon ko'rmaydigan mavzular (bo'sh `m*` soya taksonomiyasi va
    # nofaol fanlarniki). Ikki ekran ikki xil son ko'rsatsa,
    # qaysi biri to'g'ri ekani bilinmaydi.
    topic_count = (await session.execute(
        select(func.count()).select_from(Topic)
        .where(Topic.section_no > 0))).scalar() or 0
    test_count = (await session.execute(
        select(func.count()).select_from(Test).where(Test.is_published == True)
    )).scalar() or 0
    test_unpub = (await session.execute(
        select(func.count()).select_from(Test).where(Test.is_published == False)
    )).scalar() or 0
    promo_tests = (await session.execute(
        select(func.count()).select_from(PromocodeTest)
    )).scalar() or 0

    text = (
        f"📚 <b>KONTENT MENEJER</b>\n\n"
        f"<b>Statistika:</b>\n"
        f"  • Mavzular: <b>{topic_count}</b>\n"
        f"  • Aktiv testlar: <b>{test_count}</b>\n"
        f"  • Nopublik testlar: <b>{test_unpub}</b>\n"
        f"  • Promokod testlari: <b>{promo_tests}</b>\n\n"
        f"<b>Amallar:</b>"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Testlarni ko'rish/qidirish", callback_data="tb:start")],
        [InlineKeyboardButton(text="➕ Yangi test (avto)", callback_data="admin:add_ai_test")],
        [InlineKeyboardButton(text="📥 Bulk yuklash (PDF/Excel)", callback_data="adv:bulk")],
        [InlineKeyboardButton(text="🧪 Mavzular bo'yicha statistika", callback_data="adv:tests_by_topic")],
        [InlineKeyboardButton(text="🎟 Promokodlar", callback_data="admin:list_promocodes")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "adv:tests_by_topic")
async def tests_by_topic(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    rows = (await session.execute(
        select(Topic.name_uz_lat, Topic.icon, func.count(Test.id))
        .outerjoin(Test, and_(Test.topic_id == Topic.id, Test.is_published == True))
        .group_by(Topic.id)
        .order_by(Topic.order)
    )).all()

    text = "🧪 <b>MAVZULAR BO'YICHA TESTLAR</b>\n\n"
    for name, icon, cnt in rows:
        bar_len = min(int((cnt or 0) / 10), 20)
        bar = "▓" * bar_len + "░" * (20 - bar_len)
        text += f"{icon} <b>{name}</b>\n<code>{bar} {cnt or 0}</code>\n\n"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:content")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== 👨‍👩‍👧 OTA-ONALAR ====================

@router.callback_query(F.data == "adv:parents")
async def parents_panel(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    total_links = (await session.execute(
        select(func.count()).select_from(ParentLink).where(ParentLink.is_active == True)
    )).scalar() or 0

    unique_parents = (await session.execute(
        select(func.count(func.distinct(ParentLink.parent_user_id))).where(ParentLink.is_active == True)
    )).scalar() or 0

    rows = list((await session.execute(
        select(ParentLink, User).join(User, User.id == ParentLink.parent_user_id)
        .where(ParentLink.is_active == True)
        .order_by(ParentLink.verified_at.desc()).limit(15)
    )).all())

    text = (
        f"👨‍👩‍👧 <b>OTA-ONALAR</b>\n\n"
        f"📊 Jami ulanishlar: <b>{total_links}</b>\n"
        f"👥 Unique ota-onalar: <b>{unique_parents}</b>\n\n"
    )

    if rows:
        text += "<b>Oxirgi 15 ta ulanish:</b>\n"
        for link, parent_u in rows:
            child = (await session.execute(select(User).where(User.id == link.child_user_id))).scalar_one()
            rel = {"mother": "Ona", "father": "Ota", "other": "Qarindosh"}.get(link.relationship, link.relationship)
            text += (
                f"• {parent_u.first_name} ({rel}) → {child.first_name}\n"
                f"  {link.verified_at.strftime('%d.%m.%Y')} • {parent_u.phone or '—'}\n"
            )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==================== ⚙️ SOZLAMALAR ====================

@router.callback_query(F.data == "adv:settings")
async def settings_panel(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    from bot.config import settings as cfg
    from bot.services import ai as ai_service

    text = (
        "⚙️ <b>TIZIM SOZLAMALARI</b>\n\n"
        f"<b>🤖 Generator:</b>\n"
        f"  • Model: <code>{cfg.AI_MODEL}</code>\n"
        f"  • Mavjudmi: {'✅' if ai_service.is_available() else '❌'}\n\n"
        f"<b>🔐 Admin:</b>\n"
        f"  • ID(lar): <code>{cfg.ADMIN_IDS}</code>\n"
        f"  • Username: @{cfg.ADMIN_USERNAME}\n"
        f"  • Telefon: {cfg.ADMIN_PHONE}\n\n"
        f"<b>📡 Kanal:</b>\n"
        f"  • Maxfiy kanal: {cfg.PRIVATE_CHANNEL_ID or '—'}\n\n"
        f"<b>🌐 Mini App:</b>\n"
        f"  • URL: {'✅ ulangan' if cfg.WEBAPP_URL else '❌ ulanmagan'}\n\n"
        f"<b>💾 Database:</b> SQLite\n"
        f"<b>🐍 Bot mode:</b> {cfg.BOT_MODE}\n\n"
        "💡 Sozlamalarni o'zgartirish: <code>.env</code> faylida"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


