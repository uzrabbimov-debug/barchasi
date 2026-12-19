import os
import logging
from typing import List

logger = logging.getLogger(__name__)

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    logger.warning("python-dotenv o'rnatilmagan, .env fayli o'qilmaydi")


def get_env(key: str, default: str = "", required: bool = False) -> str:
    value = os.getenv(key, default)
    if required and not value:
        raise ValueError(f"{key} environment variable required")
    return value


def parse_int(value: str, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def parse_int_list(value: str) -> List[int]:
    items: List[int] = []
    for item in str(value or "").split(","):
        item = item.strip()
        if not item:
            continue
        try:
            items.append(int(item))
        except ValueError:
            logger.warning("ADMINS ichida noto'g'ri ID bor: %s", item)
    return items


def parse_list(value: str) -> List[str]:
    return [item.strip() for item in str(value or "").split(",") if item.strip()]


def normalize_channel(value: str) -> str:
    value = str(value or "").strip()
    if not value:
        return ""
    value = value.replace("https://t.me/", "").replace("http://t.me/", "").replace("t.me/", "")
    value = value.split("?", 1)[0].strip("/")
    if value.startswith("+") or value.startswith("joinchat/"):
        return value
    if value.startswith("-100"):
        return value
    return value if value.startswith("@") else f"@{value}"


BOT_TOKEN: str = get_env("BOT_TOKEN", required=True)
BOT_NAME: str = get_env("BOT_NAME", "KinoSandiq")
BOT_USERNAME: str = get_env("BOT_USERNAME", "")
ADMINS: List[int] = parse_int_list(get_env("ADMINS", ""))
DB_PATH: str = get_env("DB_PATH", "data/movies.db")
CHANNEL_USERNAME: str = normalize_channel(get_env("CHANNEL_USERNAME", ""))
CHANNEL_SOURCE: str = get_env("CHANNELS", "") or get_env("CHANNEL_USERNAME", "")
CHANNELS: List[str] = [
    normalize_channel(channel)
    for channel in parse_list(CHANNEL_SOURCE)
    if normalize_channel(channel)
]
CHANNEL_LINKS: List[str] = parse_list(get_env("CHANNEL_LINKS", ""))
CHANNELS_SEED: List[dict] = [
    {"username": channel, "link": (CHANNEL_LINKS[index] if index < len(CHANNEL_LINKS) else "")}
    for index, channel in enumerate(CHANNELS)
]
MAX_FILE_SIZE_MB: int = parse_int(get_env("MAX_FILE_SIZE_MB", "2000"), 2000)
DEBUG: bool = get_env("DEBUG", "true").lower() in {"1", "true", "yes", "on"}

if not ADMINS:
    logger.warning("ADMINS ro'yxati bo'sh. /admin hech kimga ochilmaydi.")

for channel in CHANNELS:
    if channel.startswith("+") or channel.startswith("joinchat/"):
        logger.warning(
            "Invite link orqali kanalni tekshirib bo'lmaydi: %s. "
            "Tekshirish uchun @username yoki -100... chat_id kiriting.",
            channel,
        )
