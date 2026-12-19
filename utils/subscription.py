import logging

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from config import CHANNELS as CONFIG_CHANNELS
from config import CHANNELS_SEED
from database.db import db

logger = logging.getLogger(__name__)

VALID_STATUSES = {"member", "administrator", "creator"}


def clear_subscription_cache(user_id: int | None = None) -> None:
    # Kesh olib tashlandi — obuna har safar tekshiriladi. Mosligi uchun qoldirilgan.
    return None


async def get_required_channels() -> list[str]:
    """Majburiy kanallar ro'yxati (username/-100...). DB asosiy manba,
    bo'sh bo'lsa .env dagi qiymatga qaytadi."""
    channels = await db.get_channels()
    if channels:
        return [row["username"] for row in channels]
    return list(CONFIG_CHANNELS)


async def get_channels_for_kb() -> list[dict]:
    """Obuna klaviaturasi uchun kanallar (username + link)."""
    channels = await db.get_channels()
    if channels:
        return channels
    return list(CHANNELS_SEED)


_titles: dict[str, str | None] = {}


async def _channel_title(bot: Bot, username: str) -> str | None:
    """Kanal nomi (tugmada "Kanal 1" o'rniga ko'rinadi). Bir marta olinadi."""
    if username not in _titles:
        try:
            _titles[username] = (await bot.get_chat(_chat_id(username))).title
        except Exception:
            _titles[username] = None
    return _titles[username]


async def get_missing_channels_for_kb(bot: Bot, user_id: int) -> list[dict]:
    """Foydalanuvchi hali a'zo/so'rov yubormagan kanallar (username + link + nomi)."""
    missing = []
    for channel in await get_channels_for_kb():
        if not await check_channel_subscription(bot, user_id, channel.get("username", "")):
            item = dict(channel)
            item["title"] = await _channel_title(bot, item.get("username", ""))
            missing.append(item)
    return missing


def _chat_id(channel: str) -> str | int:
    return int(channel) if str(channel).startswith("-100") else channel


async def check_channel_subscription(bot: Bot, user_id: int, channel: str) -> bool:
    if channel.startswith("+") or channel.startswith("joinchat/"):
        logger.warning("Invite link channel cannot be checked by Telegram API: %s", channel)
        return False

    try:
        member = await bot.get_chat_member(chat_id=_chat_id(channel), user_id=user_id)
        status = getattr(member.status, "value", member.status)
        if status in VALID_STATUSES:
            return True
    except TelegramForbiddenError:
        logger.error("Bot kanalga admin emas yoki kira olmaydi: %s", channel)
    except TelegramBadRequest as exc:
        logger.warning("Subscription check failed. user=%s channel=%s error=%s", user_id, channel, exc)
    except Exception:
        logger.exception("Unexpected subscription check error. user=%s channel=%s", user_id, channel)

    # "So'rov orqali qo'shilish" (join request) kanallari uchun: a'zo bo'lmasa ham,
    # foydalanuvchi qo'shilish so'rovini yuborgan bo'lsa — obuna deb hisoblaymiz.
    chat = _chat_id(channel)
    if isinstance(chat, int) and await db.has_join_request(user_id, chat):
        return True
    return False


async def get_unsubscribed_channels(bot: Bot, user_id: int) -> list[str]:
    missing = []
    for channel in await get_required_channels():
        if not await check_channel_subscription(bot, user_id, channel):
            missing.append(channel)
    return missing


async def check_user_subscribed(bot: Bot, user_id: int) -> bool:
    channels = await get_required_channels()
    if not channels:
        return True
    for channel in channels:
        if not await check_channel_subscription(bot, user_id, channel):
            return False
    return True
