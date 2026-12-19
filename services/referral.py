"""Referal tizimi (19.12.2026): har 10 ta yangi do'st = 1 kunlik Premium.

Do'st faqat botga birinchi marta shu havola orqali kirgan va majburiy
obunadan o'tgan bo'lsa hisoblanadi (o'zini o'zi taklif qilish hisoblanmaydi).
"""
import logging
from datetime import datetime

from aiogram import Bot

from database.db import db

logger = logging.getLogger(__name__)

PER_REWARD = 10   # nechta do'st
REWARD_DAYS = 1   # necha kun Premium


async def ensure_schema() -> None:
    await db.connect()
    await db._conn.execute(
        """
        CREATE TABLE IF NOT EXISTS referrals (
            referred_id INTEGER PRIMARY KEY,
            referrer_id INTEGER NOT NULL,
            confirmed INTEGER DEFAULT 0,
            created_at TEXT,
            confirmed_at TEXT
        )
        """
    )
    await db._conn.execute("CREATE INDEX IF NOT EXISTS idx_ref_referrer ON referrals(referrer_id, confirmed)")
    await db._conn.commit()


def ref_link(bot_username: str, user_id: int) -> str:
    return f"https://t.me/{bot_username.strip().lstrip('@')}?start=ref_{user_id}"


def parse(args: str | None) -> int | None:
    raw = (args or "").strip()
    if raw.lower().startswith("ref_") and raw[4:].isdigit():
        return int(raw[4:])
    return None


async def register(user_id: int, referrer_id: int) -> bool:
    """Yangi foydalanuvchini taklif qilgan odamga bog'laydi (hali tasdiqlanmagan)."""
    if referrer_id == user_id or not await db.get_user_by_telegram_id(referrer_id):
        return False
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = await db._conn.execute(
        "INSERT OR IGNORE INTO referrals (referred_id, referrer_id, created_at) VALUES (?, ?, ?)",
        (user_id, referrer_id, now),
    )
    await db._conn.commit()
    return cur.rowcount > 0


async def count(referrer_id: int) -> int:
    cur = await db._conn.execute(
        "SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND confirmed = 1", (referrer_id,)
    )
    return int((await cur.fetchone())[0])


async def confirm(bot: Bot, user_id: int) -> None:
    """Obunadan o'tgach chaqiriladi: do'stni hisoblaydi, har 10 tasida Premium beradi."""
    try:
        cur = await db._conn.execute(
            "SELECT referrer_id FROM referrals WHERE referred_id = ? AND confirmed = 0", (user_id,)
        )
        row = await cur.fetchone()
        if not row:
            return
        referrer = int(row[0])
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        await db._conn.execute(
            "UPDATE referrals SET confirmed = 1, confirmed_at = ? WHERE referred_id = ?", (now, user_id)
        )
        await db._conn.commit()
        total = await count(referrer)
        left = PER_REWARD - total % PER_REWARD
        if total % PER_REWARD == 0:
            until = await db.extend_premium(referrer, REWARD_DAYS)
            text = (f"🎉 <b>{total} ta do‘stingiz qo‘shildi!</b>\n\n"
                    f"💎 Sovg‘a: <b>{REWARD_DAYS} kunlik Premium</b> yoqildi — {until} gacha.\n"
                    "Taklif qilishda davom eting 👇")
        else:
            text = (f"👥 <b>Yangi do‘stingiz qo‘shildi!</b> ({total % PER_REWARD}/{PER_REWARD})\n\n"
                    f"Yana <b>{left}</b> ta do‘st — va {REWARD_DAYS} kunlik Premium sizniki 💎")
        try:
            await bot.send_message(referrer, text)
        except Exception:
            pass
        logger.info("Referral confirmed: %s -> %s (total %s)", user_id, referrer, total)
    except Exception:
        logger.exception("referral confirm failed")


async def totals() -> tuple[int, int]:
    cur = await db._conn.execute("SELECT COUNT(*) FROM referrals WHERE confirmed = 1")
    confirmed = int((await cur.fetchone())[0])
    cur = await db._conn.execute(
        "SELECT COALESCE(SUM(c / ?), 0) FROM (SELECT COUNT(*) AS c FROM referrals WHERE confirmed = 1 GROUP BY referrer_id)",
        (PER_REWARD,),
    )
    rewards = int((await cur.fetchone())[0])
    return confirmed, rewards * REWARD_DAYS
