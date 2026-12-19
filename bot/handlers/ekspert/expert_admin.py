"""Mutaxassis (expert) roli + tizim diagnostikasi.

Mutaxassis — faqat mavzularga VIDEO joylay oladi (/videos). Boshqa admin
buyruqlari (kurs berish, tarqatma, testlar) unga OCHIQ EMAS.

Admin buyruqlari:
  /mutaxassis <tg_id>      — mutaxassis qilish
  /mutaxassis_off <tg_id>  — huquqni olib tashlash
  /mutaxassislar           — ro'yxat
  /diagnostika             — tizim holati (mavzu/video/test/foydalanuvchi)
"""
import os
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select, func

from bot.config import settings
from bot.database import User, Topic, Test, Lesson, MentorAlert, TestAttempt  # noqa: F401

router = Router()


def _admin(user: User) -> bool:
    return user.role == "admin"


# ─────────────────────────── MUTAXASSIS BOSHQARUVI ───────────────────────────

@router.message(Command("mutaxassis"))
async def cmd_expert_on(message: Message, session, user: User):
    if not _admin(user):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "🎬 <b>Mutaxassis qo'shish</b>\n\n"
            "<code>/mutaxassis USER_ID</code>\n\n"
            "Mutaxassis <b>faqat</b> mavzularga video joylay oladi (<code>/videos</code>).\n"
            "Kurs berish, tarqatma va boshqa admin buyruqlari unga ochiq emas.\n\n"
            "ℹ️ U avval botga <b>/start</b> yuborgan bo'lishi kerak.\n"
            "Boshqa: /mutaxassis_off · /mutaxassislar"
        )
        return
    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID raqam bo'lishi kerak.")
        return

    if tg_id in settings.admin_ids_list:
        await message.answer("ℹ️ Bu foydalanuvchi allaqachon <b>to'liq admin</b> — mutaxassis qilish shart emas.")
        return

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id)
    )).scalar_one_or_none()
    if not target:
        await message.answer(
            f"❌ ID <code>{tg_id}</code> topilmadi.\n"
            "Foydalanuvchi avval botga <b>/start</b> yuborishi kerak."
        )
        return

    target.role = "video"
    await session.commit()

    await message.answer(
        f"✅ <b>Mutaxassis qilindi</b>\n\n"
        f"👤 {_h(target.first_name or '—')} (<code>{tg_id}</code>)\n"
        f"🎬 Endi u <code>/videos</code> orqali mavzularga video joylay oladi.\n"
        f"🔒 Boshqa admin buyruqlari — yopiq."
    )
    try:
        await message.bot.send_message(
            tg_id,
            "🎬 <b>Sizga mutaxassis huquqi berildi</b>\n\n"
            "Endi mavzularga video dars joylay olasiz:\n"
            "<code>/videos</code> → mavzuni tanlang → video yuboring\n\n"
            "• <b>Katta video</b> — mavzu boshidagi asosiy dars\n"
            "• <b>Kichik video</b> — «Tushunmadim» bosilganda chiqadigan qisqa tushuntirish\n\n"
            "Boshlash uchun <code>/videos</code> yuboring.",
        )
    except Exception:
        await message.answer("⚠️ Foydalanuvchiga xabar yuborilmadi (botni bloklagan bo'lishi mumkin).")


@router.message(Command("mutaxassis_off"))
async def cmd_expert_off(message: Message, session, user: User):
    if not _admin(user):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Foydalanish: <code>/mutaxassis_off USER_ID</code>")
        return
    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID raqam bo'lishi kerak.")
        return

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id)
    )).scalar_one_or_none()
    if not target or target.role != "video":
        await message.answer("❌ Bu foydalanuvchi mutaxassis emas.")
        return

    now = datetime.utcnow()
    target.role = "premium" if (target.premium_until and target.premium_until > now) else "free"
    await session.commit()
    await message.answer(
        f"✅ Mutaxassis huquqi olib tashlandi — <code>{tg_id}</code> (endi: {target.role})"
    )


async def _build_expert_list(session) -> str:
    rows = (await session.execute(
        select(User).where(User.role == "video").order_by(User.id)
    )).scalars().all()
    if not rows:
        return ("🎬 <b>Mutaxassislar</b>\n\nHozircha yo'q.\n\n"
                "Qo'shish: <code>/mutaxassis USER_ID</code>\n"
                "ℹ️ Mutaxassis faqat mavzularga video joylay oladi.")
    lines = ["🎬 <b>Mutaxassislar</b>\n"]
    for u in rows:
        uname = f"@{u.tg_username}" if u.tg_username else "—"
        lines.append(f"• {_h(u.first_name or '—')} {uname} — <code>{u.tg_user_id}</code>")
    lines.append(f"\nJami: <b>{len(rows)}</b> ta")
    lines.append("\nQo'shish: <code>/mutaxassis ID</code>\nO'chirish: <code>/mutaxassis_off ID</code>")
    return "\n".join(lines)


@router.message(Command("mutaxassislar"))
async def cmd_expert_list(message: Message, session, user: User):
    if not _admin(user):
        return
    await message.answer(await _build_expert_list(session))


@router.callback_query(F.data == "exp:list")
async def cb_expert_list(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin uchun", show_alert=True)
        return
    await callback.message.answer(await _build_expert_list(session))
    await callback.answer()


# ─────────────────────────────── DIAGNOSTIKA ────────────────────────────────

async def _build_diag(session) -> str:
    async def scalar(q):
        return (await session.execute(q)).scalar() or 0

    # Foydalanuvchilar
    now = datetime.utcnow()
    u_total = await scalar(select(func.count()).select_from(User))
    u_admin = await scalar(select(func.count()).select_from(User).where(User.role == "admin"))
    u_expert = await scalar(select(func.count()).select_from(User).where(User.role == "video"))
    u_prem = await scalar(select(func.count()).select_from(User)
                          .where(User.premium_until.isnot(None), User.premium_until > now))
    u_free = u_total - u_admin - u_expert - u_prem

    # Mavzular / kontent
    t_total = await scalar(select(func.count()).select_from(Topic).where(Topic.section_no > 0))
    tests_total = await scalar(select(func.count()).select_from(Test))
    vid_main = await scalar(select(func.count()).select_from(Lesson).where(Lesson.kind == "main"))
    vid_micro = await scalar(select(func.count()).select_from(Lesson).where(Lesson.kind == "micro"))

    # Videosi bor mavzular
    topics_with_video = await scalar(
        select(func.count(func.distinct(Lesson.topic_id))).select_from(Lesson)
    )
    # Testi bor mavzular
    topics_with_test = await scalar(
        select(func.count(func.distinct(Test.topic_id))).select_from(Test)
    )

    # Faollik
    day_ago = now - timedelta(days=1)
    att_today = await scalar(select(func.count()).select_from(TestAttempt)
                             .where(TestAttempt.attempted_at >= day_ago))
    alerts_open = await scalar(select(func.count()).select_from(MentorAlert)
                               .where(MentorAlert.status == "open"))

    # Soatlik faollik (oxirgi 24 soat, Toshkent vaqti)
    rows = (await session.execute(select(TestAttempt.attempted_at, TestAttempt.user_id)
                                  .where(TestAttempt.attempted_at >= day_ago))).all()
    hours = {}
    users_24 = set()
    for at, uid in rows:
        if at is None:
            continue
        k = (at + timedelta(hours=5)).replace(minute=0, second=0, microsecond=0)
        c, us = hours.get(k, (0, set()))
        us.add(uid)
        hours[k] = (c + 1, us)
        users_24.add(uid)
    start = (now + timedelta(hours=5)).replace(minute=0, second=0, microsecond=0) - timedelta(hours=23)
    mx = max([v[0] for v in hours.values()] or [1])
    h_lines = []
    peak = None
    for i in range(24):
        k = start + timedelta(hours=i)
        c, us = hours.get(k, (0, set()))
        if peak is None or c > peak[1]:
            peak = (k, c)
        fill = round(c / mx * 8) if c else 0
        h_lines.append(f"<code>{k:%H}:00 {'▰' * fill}{'▱' * (8 - fill)} {c:>4}</code> · {len(us)} kishi")
    hourly_txt = "\n".join(h_lines)

    # Baza hajmi
    db_path = settings.DATABASE_URL.split("///")[-1]
    try:
        db_mb = os.path.getsize(db_path) / 1024 / 1024
        db_txt = f"{db_mb:.1f} MB"
    except Exception:
        db_txt = "—"

    def bar(done, total, width=10):
        if not total:
            return "▱" * width + " 0%"
        pct = int(done / total * 100)
        fill = int(done / total * width)
        return "▰" * fill + "▱" * (width - fill) + f" {pct}%"

    no_video = max(0, t_total - topics_with_video)
    no_test = max(0, t_total - topics_with_test)

    text = (
        "🩺 <b>Tizim diagnostikasi</b>\n\n"
        f"👥 <b>Foydalanuvchilar:</b> {u_total}\n"
        f"   🎓 Kurs a'zosi: <b>{u_prem}</b> · 🆓 Bepul: {u_free}\n"
        f"   🎬 Mutaxassis: {u_expert} · 👑 Admin: {u_admin}\n\n"
        f"📚 <b>Mavzular:</b> {t_total} ta\n"
        f"   🎬 Videosi bor: <b>{topics_with_video}</b>/{t_total}\n"
        f"   {bar(topics_with_video, t_total)}\n"
        f"   🧪 Testi bor: <b>{topics_with_test}</b>/{t_total}\n"
        f"   {bar(topics_with_test, t_total)}\n\n"
        f"🎬 <b>Videolar:</b> katta {vid_main} · kichik {vid_micro}\n"
        f"🧪 <b>Testlar:</b> {tests_total} ta savol\n\n"
        f"📊 <b>Faollik (24 soat):</b> {att_today} ta javob\n"
        f"👤 Faol o'quvchilar (24 soat): <b>{len(users_24)}</b>\n"
        f"⏰ Eng faol soat: <b>{peak[0]:%H}:00</b> ({peak[1]} ta javob)\n\n"
        f"🕐 <b>Soatlik faollik (Toshkent vaqti):</b>\n{hourly_txt}\n\n"
        f"🆘 <b>Ochiq ustoz signali:</b> {alerts_open}\n"
        f"💾 <b>Baza:</b> {db_txt}\n"
    )

    warn = []
    if no_video:
        warn.append(f"⚠️ <b>{no_video}</b> mavzuda video yo'q")
    if no_test:
        warn.append(f"⚠️ <b>{no_test}</b> mavzuda test yo'q")
    if not u_expert:
        warn.append("ℹ️ Mutaxassis qo'shilmagan (<code>/mutaxassis ID</code>)")
    if alerts_open:
        warn.append(f"🆘 <b>{alerts_open}</b> o'quvchi yordam kutmoqda")
    if warn:
        text += "\n" + "\n".join(warn)
    return text


@router.message(Command("diagnostika"))
async def cmd_diagnostics(message: Message, session, user: User):
    if not _admin(user):
        return
    await message.answer(await _build_diag(session))


@router.callback_query(F.data == "exp:diag")
async def cb_diagnostics(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin uchun", show_alert=True)
        return
    await callback.message.answer(
        await _build_diag(session),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📦 Bloklar bo'yicha", callback_data="exp:blocks")],
            [InlineKeyboardButton(text="👥 Kim ishlayapti", callback_data="exp:active")],
            [InlineKeyboardButton(text="💾 Baza faylini olish", callback_data="exp:db")],
        ]),
    )
    await callback.answer()


# ─────────────────── KIM ISHLAYAPTI (faol o'quvchilar) ───────────────────

@router.callback_query(F.data == "exp:active")
async def cb_active(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin uchun", show_alert=True)
        return
    if not settings.LEGACY_MIXED_ANALYTICS_ENABLED:
        # Aniqlik barcha fanlar bo'yicha aralash edi — fan kesimiga o'tguncha yopiq.
        await callback.answer("🔜 Fanlar kesimida yangilanmoqda", show_alert=True)
        return

    now = datetime.utcnow()
    week = now - timedelta(days=7)
    day = now - timedelta(days=1)

    # Oxirgi 7 kunda javob bergan o'quvchilar — javoblar soni bo'yicha
    rows = (await session.execute(
        select(User, func.count(TestAttempt.id).label("n"),
               func.sum(func.cast(TestAttempt.is_correct, __import__("sqlalchemy").Integer)).label("ok"))
        .join(TestAttempt, TestAttempt.user_id == User.id)
        .where(TestAttempt.attempted_at >= week)
        .group_by(User.id).order_by(func.count(TestAttempt.id).desc()).limit(15)
    )).all()

    act_day = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id)))
        .where(TestAttempt.attempted_at >= day)
    )).scalar() or 0
    act_week = (await session.execute(
        select(func.count(func.distinct(TestAttempt.user_id)))
        .where(TestAttempt.attempted_at >= week)
    )).scalar() or 0

    lines = ["👥 <b>Kim ishlayapti</b>\n",
             f"📊 Faol: bugun <b>{act_day}</b> · hafta <b>{act_week}</b> kishi\n"]
    if not rows:
        lines.append("Oxirgi 7 kunda hech kim test ishlamagan.")
    else:
        lines.append("<b>Top faol (7 kun):</b>")
        for i, (u, n, ok) in enumerate(rows, 1):
            ok = ok or 0
            acc = int(ok * 100 / n) if n else 0
            uname = f"@{u.tg_username}" if u.tg_username else f"<code>{u.tg_user_id}</code>"
            tag = "🎓" if (u.premium_until and u.premium_until > now) else "🆓"
            lines.append(f"{i}. {tag} {_h(u.first_name or '—')} {uname} — <b>{n}</b> javob · {acc}%")

    await callback.message.answer("\n".join(lines))
    await callback.answer()


# ─────────────────────── BAZA FAYLINI YUBORISH ───────────────────────

@router.callback_query(F.data == "exp:db")
async def cb_db_file(callback: CallbackQuery, session, user: User):
    """Baza fayli — FAQAT bosh admin, va jonli fayl emas, snapshot.

    Ilgari bu yerda `role == "admin"` tekshirilardi va Telegramga
    ishlayotgan `ai_ustoz.db` ning o'zi ketardi. Ikkalasi ham xato edi:
    fan admini butun bazani (telefon, to'lov, Telegram ID) ola olardi,
    jonli fayl esa WAL dagi oxirgi yozuvlarsiz, yarim holatda ketardi.
    Endi ish `🗄 Baza` bo'limidagi bir xil xizmat orqali bajariladi.
    """
    from bot.services import rollar

    if not rollar.bosh_admin_mi(user):
        await callback.answer("Faqat bosh admin uchun", show_alert=True)
        return
    from bot.handlers.admin.baza_zaxira import cb_yarat

    await cb_yarat(callback, user)
