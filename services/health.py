"""Kino fayllari nazorati (19.12.2026).

Telegram file_id lari bot almashtirilganda yoki fayl o'chirilganda yaroqsiz bo'lib
qoladi. Bu modul barcha fayllarni sekin tekshiradi, buzilganlarini foydalanuvchidan
yashiradi va faqat o'zgarish bo'lganda bosh adminga xabar beradi.
"""
import asyncio
import json
import logging
import time
from html import escape

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import ADMINS
from database.db import db
from utils.titles import display_title

logger = logging.getLogger(__name__)

_lock = asyncio.Lock()
_alerted: dict[str, float] = {}
ALERT_EVERY = 6 * 3600
CHECK_EVERY = 24 * 3600
PAUSE = 0.12


def is_bad_file_error(text: str) -> bool:
    t = (text or "").lower()
    return "wrong file" in t or "invalid file" in t or "wrong remote file" in t


def is_running() -> bool:
    return _lock.locked()


async def _file_ok(bot: Bot, file_id: str) -> bool | None:
    """True — fayl yaroqli, False — buzilgan, None — aniqlab bo'lmadi (tarmoq)."""
    for attempt in range(3):
        try:
            await bot.get_file(file_id)
            return True
        except TelegramRetryAfter as exc:
            await asyncio.sleep(exc.retry_after + 1)
        except TelegramBadRequest as exc:
            text = str(exc)
            if "too big" in text.lower():
                return True  # 20 MB dan katta — lekin fayl mavjud
            if is_bad_file_error(text):
                if attempt == 0:
                    await asyncio.sleep(3)  # "temporarily unavailable" bo'lishi mumkin
                    continue
                return False
            return None
        except Exception:
            await asyncio.sleep(2)
    return None


async def run_check(bot: Bot) -> dict:
    """Barcha kinolar va qismlarni tekshiradi. Natija: hisobot lug'ati."""
    async with _lock:
        started = time.monotonic()
        rep = {"total": 0, "ok": 0, "broken": [], "newly_broken": [], "recovered": [],
               "parts_broken": {}, "parts_newly_broken": {}, "unknown": 0}
        for movie in await db.get_movies_for_check():
            code = movie["code"]
            rep["total"] += 1
            parts = await db.get_movie_parts_full(code)
            unknown = False
            if parts:
                bad, newly = [], []
                for part in parts:
                    res = await _file_ok(bot, part["file_id"])
                    await asyncio.sleep(PAUSE)
                    if res is None:
                        rep["unknown"] += 1
                        unknown = True
                        if part["broken"]:
                            bad.append(part["part_number"])
                        continue
                    if bool(part["broken"]) != (not res):
                        await db.set_part_broken(code, part["part_number"], not res)
                    if not res:
                        bad.append(part["part_number"])
                        if not part["broken"]:
                            newly.append(part["part_number"])
                if bad:
                    rep["parts_broken"][code] = bad
                if newly:
                    rep["parts_newly_broken"][code] = newly
                movie_bad = 1 in bad
            else:
                res = await _file_ok(bot, movie["file_id"])
                await asyncio.sleep(PAUSE)
                if res is None:
                    rep["unknown"] += 1
                    unknown = True
                    movie_bad = bool(movie["broken"])
                else:
                    movie_bad = not res
            was = bool(movie["broken"])
            if not (unknown and not parts):
                await db.set_movie_broken(code, movie_bad)
            item = {"code": code, "title": display_title(movie)}
            if movie_bad:
                rep["broken"].append(item)
                if not was:
                    rep["newly_broken"].append(item)
            else:
                rep["ok"] += 1
                if was:
                    rep["recovered"].append(item)
        rep["seconds"] = int(time.monotonic() - started)
        summary = {"at": time.strftime("%Y-%m-%d %H:%M"), "total": rep["total"], "ok": rep["ok"],
                   "broken": len(rep["broken"]), "parts": sum(len(v) for v in rep["parts_broken"].values()),
                   "unknown": rep["unknown"]}
        await db.set_setting("health_last", json.dumps(summary))
        logger.info("Health check: %s", summary)
        return rep


def format_report(rep: dict, title: str = "🩺 <b>Fayl tekshiruvi</b>") -> str:
    lines = [title, ""]
    lines.append(f"🎬 Jami: <b>{rep['total']}</b> · ✅ ishlaydi: <b>{rep['ok']}</b> · ⚠️ buzilgan: <b>{len(rep['broken'])}</b>")
    parts_total = sum(len(v) for v in rep["parts_broken"].values())
    if parts_total:
        lines.append(f"📺 Buzilgan qismlar: <b>{parts_total}</b> ta ({len(rep['parts_broken'])} ta serialda)")
    if rep.get("unknown"):
        lines.append(f"❔ Aniqlab bo‘lmadi: {rep['unknown']} ta (keyingi tekshiruvda qaytadan)")
    if rep["newly_broken"]:
        lines.append("\n🆕 <b>Yangi buzilganlar:</b>")
        lines += [f"• <code>{m['code']}</code> — {escape(m['title'])}" for m in rep["newly_broken"][:20]]
    if rep["recovered"]:
        lines.append("\n♻️ <b>Tiklanganlar:</b>")
        lines += [f"• <code>{m['code']}</code> — {escape(m['title'])}" for m in rep["recovered"][:20]]
    if rep["parts_broken"]:
        lines.append("\n📺 <b>Qismlari buzilgan seriallar:</b>")
        for code, nums in list(rep["parts_broken"].items())[:15]:
            shown = ", ".join(map(str, nums[:12])) + ("…" if len(nums) > 12 else "")
            lines.append(f"• <code>{code}</code>: {shown}")
    lines.append(f"\n⏱ {rep.get('seconds', 0)} soniya. Buzilganlar foydalanuvchilarga ko‘rinmaydi.")
    lines.append("Tuzatish: <b>🩺 Kino nazorati</b> → kino → <b>♻️ Faylni almashtirish</b>")
    return "\n".join(lines)


async def notify_admin(bot: Bot, text: str, markup: InlineKeyboardMarkup | None = None) -> None:
    if not ADMINS:
        return
    try:
        await bot.send_message(ADMINS[0], text, reply_markup=markup, disable_web_page_preview=True)
    except Exception:
        logger.exception("Admin notify failed")


async def alert_broken(bot: Bot, code: str, title: str, reason: str) -> None:
    """Foydalanuvchi buzilgan kinoga urilganda — bosh adminga (har kod uchun 6 soatda 1 marta)."""
    now = time.monotonic()
    if now - _alerted.get(code, -ALERT_EVERY - 1) < ALERT_EVERY:
        return
    _alerted[code] = now
    markup = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🛠 Kinoni ochish", callback_data=f"x:c:{code}")
    ]])
    await notify_admin(
        bot,
        "⚠️ <b>Kino fayli ishlamayapti</b>\n\n"
        f"🔑 <code>{code}</code> — {escape(title)}\n"
        f"📌 {escape(reason)}\n\n"
        "Foydalanuvchi kinoni ololmadi. Faylni almashtiring — kod o‘zgarmaydi.",
        markup,
    )


async def health_loop(bot: Bot) -> None:
    await asyncio.sleep(120)
    while True:
        try:
            rep = await run_check(bot)
            if rep["newly_broken"] or rep["recovered"] or rep["parts_newly_broken"]:
                await notify_admin(bot, format_report(rep, "🩺 <b>Kunlik fayl tekshiruvi — o‘zgarish bor</b>"))
        except Exception:
            logger.exception("health_loop error")
        await asyncio.sleep(CHECK_EVERY)


if __name__ == "__main__":  # qo'lda: venv/bin/python -m services.health
    from config import BOT_TOKEN

    async def _main() -> None:
        bot = Bot(BOT_TOKEN)
        try:
            await db.ensure_premium_schema()
            rep = await run_check(bot)
            print(format_report(rep))
        finally:
            await db.close()
            await bot.session.close()

    logging.basicConfig(level=logging.WARNING)
    asyncio.run(_main())
