import asyncio
import logging
from typing import Awaitable, Callable, List, Tuple

from aiogram.exceptions import TelegramRetryAfter

logger = logging.getLogger(__name__)


async def run_broadcast(
    user_ids: List[int],
    send_one: Callable[[int], Awaitable[None]],
    status_message=None,
    batch_size: int = 25,
    batch_pause: float = 1.0,
) -> Tuple[int, int]:
    """Foydalanuvchilarga paketlarda (parallel) xabar yuboradi.
    Telegram cheklovini hisobga olgan holda ~25 ta/sekund tezlikda ishlaydi."""
    total = len(user_ids)
    sent = 0
    failed = 0

    async def _send(uid: int) -> None:
        nonlocal sent, failed
        try:
            await send_one(uid)
            sent += 1
        except TelegramRetryAfter as exc:
            await asyncio.sleep(exc.retry_after + 1)
            try:
                await send_one(uid)
                sent += 1
            except Exception:
                failed += 1
        except Exception:
            failed += 1

    for index, start in enumerate(range(0, total, batch_size)):
        batch = user_ids[start:start + batch_size]
        await asyncio.gather(*(_send(uid) for uid in batch))
        if status_message and index % 4 == 0:
            try:
                await status_message.edit_text(
                    f"📣 Yuborilmoqda... <b>{sent + failed}/{total}</b>"
                )
            except Exception:
                pass
        await asyncio.sleep(batch_pause)

    logger.info("Broadcast finished: sent=%s failed=%s total=%s", sent, failed, total)
    return sent, failed
