"""Telegram kanal a'zoligi tekshiruvchi."""
import logging
from typing import Optional
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

log = logging.getLogger(__name__)

MEMBER_STATUSES = {"creator", "administrator", "member", "restricted"}


async def is_user_in_channel(bot: Bot, channel: str, user_tg_id: int) -> tuple[bool, str]:
    """
    Foydalanuvchi kanalda a'zomi tekshirish.

    Returns:
        (is_member, error_message)

    Error messages:
        - "" — muvaffaqiyatli
        - "channel_not_found" — kanal topilmadi
        - "bot_not_admin" — bot kanalda admin emas
        - "unknown" — boshqa xato
    """
    if not channel:
        return True, ""  # kanal talab qilinmaydi

    # Format normalize
    chat_id = channel.strip()
    try:
        chat_id_int = int(chat_id)
        chat_id = chat_id_int
    except ValueError:
        if not chat_id.startswith("@") and not chat_id.startswith("-100"):
            chat_id = "@" + chat_id

    try:
        member = await bot.get_chat_member(chat_id=chat_id, user_id=user_tg_id)
        status = member.status
        if hasattr(status, 'value'):
            status = status.value
        is_member = str(status).lower() in MEMBER_STATUSES
        return is_member, ""
    except TelegramBadRequest as e:
        msg = str(e).lower()
        if "chat not found" in msg or "user not found" in msg:
            return False, "channel_not_found"
        if "member list is inaccessible" in msg or "not enough rights" in msg:
            return False, "bot_not_admin"
        log.warning(f"Channel check error: {e}")
        return False, "unknown"
    except TelegramForbiddenError as e:
        log.warning(f"Bot forbidden in channel: {e}")
        return False, "bot_not_admin"
    except Exception as e:
        log.exception(f"Channel check unexpected: {e}")
        return False, "unknown"


async def normalize_channel(channel: str) -> str:
    """Channel string ni normallashtirish."""
    if not channel:
        return ""
    s = channel.strip()
    try:
        return str(int(s))
    except ValueError:
        if not s.startswith("@") and not s.startswith("-100"):
            return "@" + s
        return s
