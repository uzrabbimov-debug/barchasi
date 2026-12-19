# -*- coding: utf-8 -*-
"""Supurgi topgan shubhali joyni YAKKA holda takrorlaydi.

    python scratchpad/supurgi/tekshir.py video_fizika /start
    python scratchpad/supurgi/tekshir.py oquvchi_matematika cb:course:info

Maqsad — hisobotdagi bir qatorni ko'z bilan ko'rish: bot aynan nima
yubordi. Supurgi «tushunmadim» deb belgilagan joy haqiqatan nuqsonmi
yoki supurgining o'zi noto'g'ri bosganmi — shu yerda hal bo'ladi.
"""
from __future__ import annotations

import asyncio
import sys

from supurgi import (BOSH_ADMIN_ID, KengSession, ROLLAR,  # noqa: F401
                     _bazani_tekshir, _rollarni_yoz)


async def main(rol_kaliti: str, qadamlar: list):
    _bazani_tekshir()

    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode

    from bot import middlewares
    from bot.database import Base, engine
    from bot.main import qur_dispatcher
    from tests.e2e.harness import Oquvchi

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    middlewares.ThrottleMiddleware.CHEGARA = 10 ** 6
    await _rollarni_yoz()

    session = KengSession()
    bot = Bot(token="1:supurgi", session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = qur_dispatcher()

    rol = next(r for r in ROLLAR if r[0] == rol_kaliti)
    o = Oquvchi(dp, bot, session, tg_id=rol[1], ism=rol[2])

    for qadam in qadamlar:
        if qadam.startswith("cb:"):
            ekran = await o.bos(qadam[3:])
        else:
            ekran = await o.matn(qadam)
        print("=" * 70)
        print("QADAM:", qadam)
        for c in ekran.chaqiruvlar:
            print(f"  · {c.usul}: {c.matn[:400]!r}")
        print("  tugmalar:", ekran.tugmalar[:14])
        print("  manzillar:", ekran.manzillar[:14])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
