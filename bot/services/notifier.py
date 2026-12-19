"""Avtomatik xabarlar: kunlik eslatma + haftalik hisobot.

Fon vazifa sifatida ishlaydi (main.py da ishga tushadi).
  • Kunlik eslatma  — 18:00 (Toshkent) faol bo'lmaganlarga, streak yo'qolmasin
  • Haftalik hisobot — yakshanba 19:00, o'tgan hafta natijasi + qiymat isboti
Bloklagan foydalanuvchilar jimgina o'tkazib yuboriladi.
"""
import asyncio
import logging
from datetime import datetime, timedelta

from sqlalchemy import select, func
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from bot.database import SessionLocal, User, TestAttempt, UserTopicProgress

log = logging.getLogger(__name__)

TZ_OFFSET = 5           # Toshkent = UTC+5
DAILY_HOUR = 18         # mahalliy vaqt
WEEKLY_HOUR = 19        # yakshanba

# Mutaxassis hisoboti: har uch kunda, ertalab. Kunlik yuborilsa
# e'tibordan qoladi, haftalik esa kech — uch kun ish rejasini
# tuzishga yetadigan oraliq.
DIGEST_KUN = 3
DIGEST_SOAT = 9
DIGEST_KALIT = "digest_oxirgi"      # app_settings: oxirgi yuborilgan sana
SEND_DELAY = 0.05       # Telegram limitiga urilmaslik uchun


def _local_now() -> datetime:
    return datetime.utcnow() + timedelta(hours=TZ_OFFSET)


def _kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _safe_send(bot, tg_id: int, text: str, kb=None) -> bool:
    try:
        await bot.send_message(tg_id, text, reply_markup=kb)
        return True
    except Exception:
        return False   # bloklagan / chat yopiq — jim o'tkazamiz


# ─────────────────────────── KUNLIK ESLATMA ───────────────────────────

async def send_daily_reminders(bot) -> int:
    """Bugun test ishlamaganlarga eslatma. Streak bo'lsa — yo'qolish ogohlantirishi."""
    sent = 0
    async with SessionLocal() as session:
        day_start = datetime.utcnow() - timedelta(hours=TZ_OFFSET)
        day_start = day_start.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=TZ_OFFSET)

        active_ids = set((await session.execute(
            select(TestAttempt.user_id).where(TestAttempt.attempted_at >= day_start).distinct()
        )).scalars().all())

        # Oxirgi 14 kunda faol bo'lgan, lekin bugun ishlamaganlar
        recent = (await session.execute(
            select(User).where(User.onboarded == True,
                               User.last_active_at >= datetime.utcnow() - timedelta(days=14))
        )).scalars().all()

        for u in recent:
            if u.id in active_ids or u.role in ("admin", "video", "mutaxassis"):
                continue
            if u.streak_days and u.streak_days > 0:
                text = (
                    f"🔥 <b>{u.streak_days} kunlik seriyangiz</b> bugun uzilishi mumkin!\n\n"
                    "Atigi bitta test — seriya saqlanadi. 💪"
                )
            else:
                text = (
                    "👋 Bugun matematikaga <b>5 daqiqa</b> ajratamizmi?\n\n"
                    "Kichik qadam — katta natija. Bitta testdan boshlaymiz."
                )
            ok = await _safe_send(bot, u.tg_user_id, text, _kb([
                [InlineKeyboardButton(text="🚀 Boshlash", callback_data="jrn:topics")],
            ]))
            sent += 1 if ok else 0
            await asyncio.sleep(SEND_DELAY)
    log.info("Kunlik eslatma yuborildi: %s", sent)
    return sent


# ─────────────────────────── HAFTALIK HISOBOT ───────────────────────────

async def send_weekly_reports(bot) -> int:
    """O'tgan hafta natijasi — qiymatni ko'rsatadi, ushlab turadi."""
    sent = 0
    since = datetime.utcnow() - timedelta(days=7)
    async with SessionLocal() as session:
        rows = (await session.execute(
            select(TestAttempt.user_id,
                   func.count(TestAttempt.id),
                   func.sum(func.cast(TestAttempt.is_correct, __import__("sqlalchemy").Integer)))
            .where(TestAttempt.attempted_at >= since)
            .group_by(TestAttempt.user_id)
        )).all()
        if not rows:
            return 0

        stats = {uid: (n, ok or 0) for uid, n, ok in rows}
        users = (await session.execute(select(User).where(User.id.in_(list(stats.keys()))))).scalars().all()

        for u in users:
            if u.role in ("admin", "video", "mutaxassis"):
                continue
            n, ok = stats[u.id]
            acc = int(ok * 100 / n) if n else 0
            mastered = (await session.execute(
                select(func.count()).select_from(UserTopicProgress)
                .where(UserTopicProgress.user_id == u.id, UserTopicProgress.mastered == True)
            )).scalar() or 0

            if acc >= 80:
                note = "Zo'r natija! Shu sur'atda davom eting. 🏆"
            elif acc >= 60:
                note = "Yaxshi ketyapsiz. Zaif mavzularni yopsangiz — sakrash bo'ladi. 💪"
            else:
                note = "Qiynalgan mavzular bor. Xato daftarini ishlang — tez tuzaladi. 📕"

            text = (
                "📊 <b>Haftalik hisobot</b>\n"
                "━━━━━━━━━━━━━━\n"
                f"🧪 Ishlangan test: <b>{n}</b> ta\n"
                f"🎯 Aniqlik: <b>{acc}%</b>\n"
                f"✅ O'zlashtirilgan mavzu: <b>{mastered}</b>\n"
                f"🔥 Streak: <b>{u.streak_days or 0}</b> kun\n\n"
                f"{note}"
            )
            ok_sent = await _safe_send(bot, u.tg_user_id, text, _kb([
                [InlineKeyboardButton(text="📕 Xato daftari", callback_data="mist:open")],
                [InlineKeyboardButton(text="🚀 Davom etish", callback_data="jrn:topics")],
            ]))
            sent += 1 if ok_sent else 0
            await asyncio.sleep(SEND_DELAY)
    log.info("Haftalik hisobot yuborildi: %s", sent)
    return sent


# ─────────────────────────── FON VAZIFA ───────────────────────────

async def send_expert_digest(bot) -> int:
    """Admin va mutaxassislarga o'quvchilar natijasi kesimini yuboradi.

    Kimga: bazadagi `admin` va `expert` rollari + `.env` dagi ADMIN_IDS.
    Nima: shu davrda ishlagan premium o'quvchilar aniqligi bo'yicha
    (eng past yuqorida) va ko'pchilikni qiynayotgan usullar.
    """
    from bot.config import settings
    from bot.services import matritsa as mx

    async with SessionLocal() as session:
        matn = await mx.digest(session, kunlar=DIGEST_KUN)

        qabul = {int(t) for t in settings.admin_ids_list}
        rollar = (await session.execute(
            select(User.tg_user_id).where(
                User.role.in_(("admin", "video", "mutaxassis")))
        )).scalars().all()
        qabul |= {int(t) for t in rollar if t}

    yuborildi = 0
    for tg_id in qabul:
        if await _safe_send(bot, tg_id, matn):
            yuborildi += 1
        await asyncio.sleep(SEND_DELAY)

    log.info("Mutaxassis hisoboti yuborildi: %s ta", yuborildi)
    return yuborildi


async def _kerakmi(nom: str, sana) -> bool:
    """Shu tur xabar bugun yuborilganmi (bazadagi belgi bo'yicha)."""
    from bot.database import get_setting

    async with SessionLocal() as session:
        oxirgi = await get_setting(session, f"xabar_{nom}")
    return oxirgi != sana.isoformat()


async def _belgila_kalit(kalit: str, sana) -> None:
    from bot.database import set_setting

    async with SessionLocal() as session:
        await set_setting(session, kalit, sana.isoformat())
        await session.commit()


async def _belgila(nom: str, sana) -> None:
    from bot.database import set_setting

    async with SessionLocal() as session:
        await set_setting(session, f"xabar_{nom}", sana.isoformat())
        await session.commit()


async def _digest_kerakmi(bot, now) -> None:
    """Oxirgi mutaxassis hisobotidan `DIGEST_KUN` o'tgan bo'lsa — yuboradi.

    Bu funksiya avvalgi tahrirda tasodifan yo'qolib qolgan edi va
    `scheduler_loop` uni har soat 9:00 da chaqirib NameError bilan
    yiqilardi — ya'ni hisobot umuman ketmasdi.
    """
    from bot.database import get_setting

    async with SessionLocal() as session:
        oxirgi = await get_setting(session, DIGEST_KALIT)
    if oxirgi:
        try:
            # Kunlik emas, HAR UCH KUNDA: shuning uchun sana solishtiriladi
            if (now.date() - datetime.fromisoformat(oxirgi).date()).days < DIGEST_KUN:
                return
        except ValueError:
            pass                      # buzuq qiymat — yangidan yuboramiz

    await send_expert_digest(bot)
    await _belgila_kalit(DIGEST_KALIT, now.date())


async def scheduler_loop(bot):
    """Har 10 daqiqada tekshiradi; kerakli soatda bir marta yuboradi."""
    last_daily = None
    last_weekly = None
    log.info("Notifier ishga tushdi (kunlik %s:00, haftalik yakshanba %s:00, "
             "mutaxassis hisoboti har %s kunda %s:00)",
             DAILY_HOUR, WEEKLY_HOUR, DIGEST_KUN, DIGEST_SOAT)
    while True:
        try:
            now = _local_now()
            today = now.date()
            # Belgilar BAZAGA yoziladi. Ilgari ular faqat xotirada edi:
            # bot 18:10 da qayta ishga tushsa, kunlik eslatma butun
            # bazaga IKKINCHI marta ketardi.
            if now.hour == DAILY_HOUR and await _kerakmi("kunlik", today):
                last_daily = today
                await send_daily_reminders(bot)
                await _belgila("kunlik", today)
            if (now.weekday() == 6 and now.hour == WEEKLY_HOUR
                    and await _kerakmi("haftalik", today)):
                last_weekly = today
                await send_weekly_reports(bot)
                await _belgila("haftalik", today)

            # Uch kunlik hisobot. Oxirgi yuborilgan sana BAZAGA yoziladi:
            # bot qayta ishga tushsa ham kuniga qayta yuborilmaydi.
            if now.hour == DIGEST_SOAT:
                await _digest_kerakmi(bot, now)
        except Exception as e:
            log.exception("Notifier xatosi: %s", e)
        await asyncio.sleep(600)
