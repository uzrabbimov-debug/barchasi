"""Premium admin panel — jonli dashboard + 4 mantiqiy bo'lim.

Yuzasi sodda (5 tugma), ichi chuqur. Tepada bugungi raqamlar jonli turadi.
Bo'limlar: 💰 Sotuv · 👥 Odamlar · 📚 Kontent · 🩺 Tizim
"""
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select, func

from bot.database import User, Topic, Test, Lesson, TestAttempt, MentorAlert

router = Router()


def _admin(user: User) -> bool:
    """Boshqaruv paneli: admin va bosh admin (`rollar` moduli hal qiladi)."""
    from bot.services import rollar

    return rollar.admin_mi(user)


def _btn(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


# ───────────────────────── DASHBOARD (bosh ekran) ─────────────────────────

async def _dashboard(session) -> tuple[str, InlineKeyboardMarkup]:
    async def c(q):
        return (await session.execute(q)).scalar() or 0

    now = datetime.utcnow()
    day, week, month = now - timedelta(days=1), now - timedelta(days=7), now - timedelta(days=30)

    active_day = await c(select(func.count(func.distinct(TestAttempt.user_id)))
                         .where(TestAttempt.attempted_at >= day))
    new_day = await c(select(func.count()).select_from(User).where(User.created_at >= day))
    members = await c(select(func.count()).select_from(User)
                      .where(User.premium_until.isnot(None), User.premium_until > now))
    new_members = await c(select(func.count()).select_from(User)
                          .where(User.premium_until.isnot(None), User.premium_until > now,
                                 User.created_at >= month))
    expiring = await c(select(func.count()).select_from(User)
                       .where(User.premium_until.isnot(None),
                              User.premium_until > now,
                              User.premium_until < now + timedelta(days=7)))
    alerts = await c(select(func.count()).select_from(MentorAlert).where(MentorAlert.status == "open"))

    topics_total = await c(select(func.count()).select_from(Topic).where(Topic.section_no > 0))
    with_video = await c(select(func.count(func.distinct(Lesson.topic_id))))
    with_test = await c(select(func.count(func.distinct(Test.topic_id))))
    no_video = max(0, topics_total - with_video)

    text = (
        "👑 <b>BOSHQARUV MARKAZI</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>Bugun:</b> {active_day} faol · {new_day} yangi\n"
        f"🎓 <b>Kurs a'zosi:</b> {members} ta"
        + (f" · {new_members} yangi (30 kun)" if new_members else "") + "\n"
        f"🎬 <b>Kontent:</b> video {with_video}/{topics_total} · test {with_test}/{topics_total}\n"
    )
    warn = []
    if no_video:
        warn.append(f"⚠️ {no_video} mavzuda video yo'q")
    if alerts:
        warn.append(f"🆘 {alerts} o'quvchi yordam kutmoqda")
    if expiring:
        warn.append(f"⏳ {expiring} a'zoning muddati 7 kunda tugaydi")
    if warn:
        text += "\n" + "\n".join(warn) + "\n"
    text += "\nBo'limni tanlang 👇"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [_btn("💰 Sotuv", "ap:sales"), _btn("👥 Odamlar", "ap:people")],
        [_btn("📚 Kontent", "ap:content"), _btn("🩺 Tizim", "ap:system")],
        # Tahlil: kim oqsayapti va qaysi savol ko'pchilikni yiqityapti
        [_btn("📉 Kim oqsayapti", "mx:oqsayotganlar"),
         _btn("🧪 Zaif savollar", "mx:savollar")],
        [_btn("📢 Xabar yuborish", "admin:broadcast")],
        [_btn("🔄 Yangilash", "ap:home")],
    ])
    return text, kb


@router.message(Command("panel"))
async def cmd_panel(message: Message, session, user: User):
    if not _admin(user):
        return
    text, kb = await _dashboard(session)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "ap:home")
async def cb_home(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return
    text, kb = await _dashboard(session)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


def _back() -> list:
    return [_btn("⬅️ Boshqaruv markazi", "ap:home")]


async def _show(callback: CallbackQuery, text: str, rows: list):
    rows = rows + [_back()]
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ───────────────────────────── 💰 SOTUV ─────────────────────────────

@router.callback_query(F.data == "ap:sales")
async def cb_sales(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return

    now = datetime.utcnow()
    async def c(q): return (await session.execute(q)).scalar() or 0
    members = await c(select(func.count()).select_from(User)
                      .where(User.premium_until.isnot(None), User.premium_until > now))
    expiring = (await session.execute(
        select(User).where(User.premium_until.isnot(None), User.premium_until > now,
                           User.premium_until < now + timedelta(days=7))
        .order_by(User.premium_until).limit(8)
    )).scalars().all()

    lines = [f"💰 <b>Sotuv</b>\n", f"🎓 Kurs a'zolari: <b>{members}</b> ta\n"]
    if expiring:
        lines.append("⏳ <b>Muddati tugayapti (7 kun):</b>")
        for u in expiring:
            d = (u.premium_until - now).days
            uname = f"@{u.tg_username}" if u.tg_username else f"<code>{u.tg_user_id}</code>"
            lines.append(f"   • {_h(u.first_name or '—')} {uname} — <b>{d} kun</b>")
        lines.append("")
    lines.append("Kurs berish: <code>/kurs ID [oy]</code>")
    lines.append("Bekor qilish: <code>/kurs_off ID</code>")

    await _show(callback, "\n".join(lines), [
        [_btn("💎 Kutilayotgan to'lovlar", "admin:pending_payments")],
        [_btn("🎓 Kurs a'zolari ro'yxati", "ap:members")],
    ])


@router.callback_query(F.data == "ap:members")
async def cb_members(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return
    now = datetime.utcnow()
    rows = (await session.execute(
        select(User).where(User.premium_until.isnot(None), User.premium_until > now)
        .order_by(User.premium_until.desc()).limit(20)
    )).scalars().all()
    if not rows:
        text = "🎓 <b>Kurs a'zolari</b>\n\nHozircha yo'q.\n\nBerish: <code>/kurs ID</code>"
    else:
        lines = [f"🎓 <b>Kurs a'zolari — {len(rows)} ta</b>\n"]
        for u in rows:
            uname = f"@{u.tg_username}" if u.tg_username else f"<code>{u.tg_user_id}</code>"
            until = u.premium_until.strftime("%d.%m.%Y")
            lines.append(f"• {_h(u.first_name or '—')} {uname} — {until}")
        text = "\n".join(lines)
    await _show(callback, text, [])


# ──────────────────────────── 👥 ODAMLAR ────────────────────────────

@router.callback_query(F.data == "ap:people")
async def cb_people(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return
    async def c(q): return (await session.execute(q)).scalar() or 0
    now = datetime.utcnow()
    total = await c(select(func.count()).select_from(User))
    experts = await c(select(func.count()).select_from(User).where(User.role == "video"))
    alerts = await c(select(func.count()).select_from(MentorAlert).where(MentorAlert.status == "open"))
    act_week = await c(select(func.count(func.distinct(TestAttempt.user_id)))
                       .where(TestAttempt.attempted_at >= now - timedelta(days=7)))

    text = (
        "👥 <b>Odamlar</b>\n\n"
        f"👤 Jami: <b>{total}</b>\n"
        f"📊 Hafta faol: <b>{act_week}</b>\n"
        f"🎬 Mutaxassis: <b>{experts}</b>\n"
        f"🆘 Ochiq signal: <b>{alerts}</b>\n"
    )
    await _show(callback, text, [
        [_btn("👥 Kim ishlayapti", "exp:active")],
        [_btn("🎬 Mutaxassislar", "exp:list")],
        [_btn("📋 Foydalanuvchilar", "admin:users")],
    ])


# ──────────────────────────── 📚 KONTENT ────────────────────────────

@router.callback_query(F.data == "ap:content")
async def cb_content(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return
    async def c(q): return (await session.execute(q)).scalar() or 0
    topics = await c(select(func.count()).select_from(Topic).where(Topic.section_no > 0))
    with_video = await c(select(func.count(func.distinct(Lesson.topic_id))))
    with_test = await c(select(func.count(func.distinct(Test.topic_id))))
    tests = await c(select(func.count()).select_from(Test))
    vids = await c(select(func.count()).select_from(Lesson))

    def bar(d, t, w=10):
        if not t: return "▱"*w + " 0%"
        f = int(d/t*w); return "▰"*f + "▱"*(w-f) + f" {int(d/t*100)}%"

    text = (
        "📚 <b>Kontent</b>\n\n"
        f"📖 Mavzular: <b>{topics}</b>\n\n"
        f"🎬 Videosi bor: <b>{with_video}</b>/{topics}\n   {bar(with_video, topics)}\n"
        f"🧪 Testi bor: <b>{with_test}</b>/{topics}\n   {bar(with_test, topics)}\n\n"
        f"Jami: {vids} video · {tests} savol"
    )
    await _show(callback, text, [
        [_btn("📊 Video grafigi (matritsa)", "exp:matrix")],
        [_btn("📋 Jadval", "exp:table"), _btn("📥 Excel", "exp:xlsx")],
        [_btn("📂 Mavzular holati", "ef:blocks")],
        [_btn("🎬 Video joylash (usul turi)", "ef:blocks")],
        [_btn("🔍 Testlarni ko'rish", "tb:start")],
        [_btn("➕ Test qo'shish (AI)", "admin:add_ai_test")],
    ])


# ───────────────────────────── 🩺 TIZIM ─────────────────────────────

@router.callback_query(F.data == "ap:system")
async def cb_system(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True); return
    text = (
        "🩺 <b>Tizim</b>\n\n"
        "To'liq diagnostika, baza nusxasi va statistika."
    )
    await _show(callback, text, [
        [_btn("🩺 To'liq diagnostika", "exp:diag")],
        [_btn("📊 Statistika", "admin:stats")],
        [_btn("💾 Baza faylini olish", "exp:db")],
    ])
