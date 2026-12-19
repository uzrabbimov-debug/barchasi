"""/start dagi manba belgisini yozib olib, handlerlar uchun tozalaydi."""
from __future__ import annotations

import asyncio
import logging

from aiogram import BaseMiddleware
from aiogram.types import Update

from bot.services.sotuv import manba

log = logging.getLogger(__name__)


class ManbaMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        try:
            msg = event.message if isinstance(event, Update) else None
            if msg is not None and msg.text and msg.chat.type == "private" and msg.text.startswith("/start"):
                bosh, _, arg = msg.text.partition(" ")
                if bosh == "/start" or bosh.startswith("/start@"):
                    asosiy, belgi = manba.ajrat(arg)
                    user = data.get("user")
                    try:
                        await asyncio.wait_for(asyncio.to_thread(
                            manba.yoz, msg.from_user.id if msg.from_user else 0,
                            getattr(user, "id", None), belgi, asosiy, manba.yangimi(user)), timeout=5)
                    except Exception:
                        log.exception("manba: yozib bo'lmadi")
                    if belgi is not None:
                        matn = "/start" + (f" {asosiy}" if asosiy else "")
                        event = event.model_copy(update={"message": msg.model_copy(update={"text": matn})})
        except Exception:
            log.exception("manba middleware")
        return await handler(event, data)
