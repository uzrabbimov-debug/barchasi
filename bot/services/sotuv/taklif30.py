# -*- coding: utf-8 -*-
"""30-savol taklifi (18.11.2026): bepul o'quvchi kuniga 30-savolga yetganda
bir marta Bot Premium taklifi. Limit tugashini kutmaymiz — eng faol payt shu."""
import asyncio, logging
import httpx
from bot.config import settings
from bot.services import narxlar
from bot.services.sotuv.tarif import _premium, KUNLIK_BEPUL

log = logging.getLogger(__name__)
CHEGARA = 30


def yubor(user) -> None:
    return  # 19.11.2026: avto yuborish to'xtatildi
    try:
        if _premium(user) or not getattr(user, "tg_user_id", None):
            return
        asyncio.get_running_loop().create_task(_send(user.tg_user_id))
    except Exception:
        log.debug("taklif30", exc_info=True)


async def _send(tg: int) -> None:
    await asyncio.sleep(2)
    narx = narxlar.som("bot_premium_birinchi_oy")
    txt = (f"🔥 Bugun {CHEGARA} ta savol ishladingiz — zo‘r sur’at!\n\n"
           f"Bepulda yana {KUNLIK_BEPUL - CHEGARA} ta qoldi. Cheksiz davom etish, har xatoga izoh "
           f"va xatolarni 3–7–30 kunda qaytarish — 💎 <b>Bot Premium</b>da.\n"
           f"Birinchi oy — <b>{narx} so‘m</b>.")
    kb = {"inline_keyboard": [[{"text": f"💎 Premium olish — {narx}", "callback_data": "bp:start"}]]}
    try:
        async with httpx.AsyncClient(timeout=15) as c:
            await c.post(f"https://api.telegram.org/bot{settings.BOT_TOKEN}/sendMessage",
                         json={"chat_id": tg, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
    except Exception:
        log.info("taklif30 yetmadi (%s)", tg)
