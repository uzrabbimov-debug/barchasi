import asyncio
import logging
import time
from datetime import datetime, timedelta
from html import escape

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, ErrorEvent

from config import ADMINS, BOT_TOKEN, CHANNELS_SEED
from database.db import db
from handlers import admin, admin_extra, start, user
from services import health, weekly
from keyboards.user_kb import premium_tiers_kb
from utils import blocklist


_last_seen: dict[int, float] = {}


class BlockMiddleware(BaseMiddleware):
    """Bloklangan foydalanuvchilar (admin emas) xabarlarini e'tiborsiz qoldiradi."""

    async def __call__(self, handler, event, data):
        user_obj = data.get("event_from_user")
        if user_obj and user_obj.id not in ADMINS and blocklist.is_blocked(user_obj.id):
            return None
        if user_obj:
            # Faollik statistikasi uchun: har foydalanuvchiga 10 daqiqada bir marta yoziladi.
            now = time.monotonic()
            if now - _last_seen.get(user_obj.id, -1e9) > 600:
                _last_seen[user_obj.id] = now
                try:
                    await db.touch_user(user_obj.id)
                except Exception:
                    pass
        return await handler(event, data)


async def premium_reminder_loop(bot: Bot) -> None:
    """Har 6 soatda premiumi 1 kun ichida tugaydiganlarga eslatma yuboradi."""
    while True:
        try:
            soon = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
            for user_row in await db.get_expiring_premium(soon):
                uid = user_row["telegram_id"]
                until = user_row["premium_until"]
                try:
                    await bot.send_message(
                        uid,
                        "⏳ <b>Premiumingiz tugayapti!</b>\n\n"
                        f"Amal qiladi: <b>{until}</b> gacha.\n"
                        "Uzaytirish uchun quyidan tarif tanlang 👇",
                        reply_markup=premium_tiers_kb(),
                    )
                    await db.mark_premium_reminded(uid, until)
                except Exception:
                    logger.warning("Premium reminder failed for %s", uid)
                await asyncio.sleep(0.1)
        except Exception:
            logger.exception("premium_reminder_loop error")
        await asyncio.sleep(6 * 3600)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.update.outer_middleware(BlockMiddleware())
    dp.include_router(start.router)
    dp.include_router(admin_extra.router)
    dp.include_router(admin.router)
    dp.include_router(user.router)

    # Global xato ushlagich — handlerда xato chiqsa, update jim yo'qolmaydi:
    # log yoziladi va bosh admin ogohlantiriladi (spam bo'lmasligi uchun throttle bilan).
    err_state = {"last": 0.0}
    # Zararsiz (foydalanuvchi xatti-harakatidan kelib chiqadigan) xatolar — admin bezovta qilinmaydi.
    benign = (
        "query is too old",
        "query id is invalid",
        "message is not modified",
        "message to edit not found",
        "message to delete not found",
        "message can't be deleted",
        "bot was blocked by the user",
        "user is deactivated",
        "chat not found",
        "forbidden",
    )

    @dp.error()
    async def on_error(event: ErrorEvent) -> None:
        text = str(event.exception).lower()
        if any(token in text for token in benign):
            logger.warning("Benign Telegram error ignored: %s", event.exception)
            return
        logger.exception("Update handling error: %s", event.exception)
        now = time.monotonic()
        if ADMINS and now - err_state["last"] > 20:
            err_state["last"] = now
            detail = escape(f"{type(event.exception).__name__}: {event.exception}")[:3000]
            try:
                await bot.send_message(ADMINS[0], f"⚠️ <b>Botda xato</b>\n<code>{detail}</code>")
            except Exception:
                logger.exception("Failed to notify admin about error")

    try:
        await db.init_db()
        await db.ensure_premium_schema()
        from services import referral
        await referral.ensure_schema()
        await db.seed_channels(CHANNELS_SEED)
        await blocklist.load(db)
        try:
            await bot.set_my_commands([
                BotCommand(command="start", description="🏠 Bosh menyu"),
                BotCommand(command="qidirish", description="🔎 Kino qidirish"),
                BotCommand(command="yangi", description="🆕 Yangi kinolar"),
                BotCommand(command="top", description="🔥 Eng ko‘p ko‘rilganlar"),
                BotCommand(command="premium", description="💎 Premium"),
                BotCommand(command="taklif", description="👥 Do‘st taklif qilish"),
                BotCommand(command="yordam", description="ℹ️ Yordam"),
            ])
            await bot.set_my_short_description("O‘zbek tilidagi kino va seriallar — kodi yoki nomi bilan toping 🍿")
            await bot.set_my_description(
                "🍿 O‘zbek tilidagi kino va seriallar.\n\n"
                "🔑 Kanaldagi kodni yuboring yoki kino nomini yozing — bot darhol topib beradi.\n"
                "📺 Seriallarda qaysi qismda qolganingizni eslab qoladi.\n\n"
                "▶️ Boshlash uchun «Start» tugmasini bosing."
            )
        except Exception:
            logger.exception("set_my_commands failed")
        logger.info("Bot started")
        asyncio.create_task(premium_reminder_loop(bot))
        asyncio.create_task(health.health_loop(bot))
        asyncio.create_task(weekly.weekly_loop(bot))
        # drop_pending_updates=True — restartdan keyin eski xabarlar "bo'roni" bo'lmasin.
        await dp.start_polling(bot, drop_pending_updates=True)
    finally:
        await db.close()
        await bot.session.close()
        logger.info("Bot stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot interrupted")
