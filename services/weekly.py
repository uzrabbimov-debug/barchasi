"""Adminga haftalik hisobot (19.12.2026): har dushanba 09:00 (Toshkent) da.

Qo'lda: admin /hafta yozadi yoki `venv/bin/python -m services.weekly` (faqat chop etadi).
"""
import asyncio
import json
import logging
from datetime import datetime, timedelta, timezone
from html import escape

from aiogram import Bot

from config import ADMINS
from database.db import db
from utils.titles import display_title

logger = logging.getLogger(__name__)
TASHKENT = timezone(timedelta(hours=5))


async def _count(sql: str, args: tuple = ()) -> int:
    cur = await db._conn.execute(sql, args)
    row = await cur.fetchone()
    return int(row[0] or 0) if row else 0


async def build_report() -> str:
    await db.connect()
    now = datetime.now()
    since = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
    total = await _count("SELECT COUNT(*) FROM users")
    new_u = await _count("SELECT COUNT(*) FROM users WHERE created_at >= ?", (since,))
    active = await db.count_active_since(since)
    premium = await _count("SELECT COUNT(*) FROM users WHERE premium_until > ?", (now.strftime("%Y-%m-%d %H:%M:%S"),))
    buys = await _count("SELECT COUNT(*) FROM purchases WHERE created_at >= ?", (since,))
    rates = await _count("SELECT COUNT(*) FROM feedback WHERE feedback_type='rating' AND created_at >= ?", (since,))
    notes = await _count("SELECT COUNT(*) FROM feedback WHERE feedback_type!='rating' AND created_at >= ?", (since,))
    new_m = await _count("SELECT COUNT(*) FROM movies WHERE created_at >= ?", (since,))
    broken = len(await db.get_broken_movies())

    # Haftalik ko'rishlar: o'tgan haftadagi ko'rishlar soni bilan farq.
    cur = await db._conn.execute("SELECT code, title, COALESCE(views,0) FROM movies")
    rows = await cur.fetchall()
    prev = json.loads(await db.get_setting("weekly_views") or "{}")
    deltas = sorted(((v - prev.get(c, 0), c, t) for c, t, v in rows), reverse=True) if prev else []
    top = [d for d in deltas if d[0] > 0][:5]

    lines = [
        "📊 <b>Haftalik hisobot</b> — so‘nggi 7 kun",
        "",
        f"👥 Foydalanuvchilar: <b>{total}</b> (+{new_u} yangi)",
        f"🔥 Faol bo‘lganlar: <b>{active}</b>",
        f"💎 Premiumi faol: <b>{premium}</b> · 🛒 bitta kino xaridi: <b>{buys}</b>",
        f"⭐ Baholar: <b>{rates}</b> · 💬 fikrlar: <b>{notes}</b>",
        f"🎬 Yangi kinolar: <b>{new_m}</b> · ⚠️ buzilgan: <b>{broken}</b>",
    ]
    if top:
        lines.append("\n🏆 <b>Hafta topi:</b>")
        lines += [f"{i}. {escape(display_title({'code': c, 'title': t}, 40))} — 👁 {d}" for i, (d, c, t) in enumerate(top, 1)]
    elif not prev:
        lines.append("\n🏆 Hafta topi keyingi hisobotdan boshlab chiqadi (hozir boshlang‘ich nuqta yozildi).")
    else:
        lines.append("\n🏆 Bu hafta kinolar ko‘rilmadi.")
    if not new_m:
        lines.append("\n💡 Bu hafta yangi kino qo‘shilmadi — faollik yangi kinolarga bog‘liq.")
    if broken:
        lines.append("🛠 Buzilgan kinolar: 🩺 Kino nazorati → ♻️ Faylni almashtirish")
    return "\n".join(lines)


async def save_snapshot() -> None:
    cur = await db._conn.execute("SELECT code, COALESCE(views,0) FROM movies")
    await db.set_setting("weekly_views", json.dumps({c: v for c, v in await cur.fetchall()}))


async def weekly_loop(bot: Bot) -> None:
    await asyncio.sleep(300)
    while True:
        try:
            now = datetime.now(TASHKENT)
            week = now.strftime("%G-W%V")
            if now.weekday() == 0 and now.hour >= 9 and await db.get_setting("weekly_last") != week and ADMINS:
                text = await build_report()
                await bot.send_message(ADMINS[0], text)
                await save_snapshot()
                await db.set_setting("weekly_last", week)
                logger.info("Weekly report sent: %s", week)
            elif not await db.get_setting("weekly_views"):
                await save_snapshot()  # birinchi ishga tushishda boshlang'ich nuqta
        except Exception:
            logger.exception("weekly_loop error")
        await asyncio.sleep(3600)


if __name__ == "__main__":
    async def _main() -> None:
        await db.connect()
        print(await build_report())
        await db.close()
    logging.basicConfig(level=logging.WARNING)
    asyncio.run(_main())
