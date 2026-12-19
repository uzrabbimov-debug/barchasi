# -*- coding: utf-8 -*-
"""ISBOT: fizika video admini TARIX mavzusini o'zgartira oladimi.

`rollar.py` va `rol_panel.py` shuni yozadi:

    «Video admin fanga biriktiriladi: fizika videochisi tarix
     mavzulariga tega olmaydi.»

Bu skript shu va'dani sinaydi — nomni haqiqatan almashtirib, keyin
bazadan o'qib ko'radi. Nusxa baza ustida ishlaydi.
"""
from __future__ import annotations

import asyncio

from supurgi import KengSession, ROLLAR, _bazani_tekshir, _rollarni_yoz

YANGI_NOM = "TESTDA OZGARTIRILDI — fizika videochisi"


async def main():
    _bazani_tekshir()

    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    from sqlalchemy import select

    from bot import middlewares
    from bot.database import Base, SessionLocal, Subject, Topic, engine
    from bot.main import qur_dispatcher
    from tests.e2e.harness import Oquvchi

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    middlewares.ThrottleMiddleware.CHEGARA = 10 ** 6
    await _rollarni_yoz()

    # Tarixning (fan 5) bitta mavzusi
    async with SessionLocal() as s:
        t = (await s.execute(select(Topic).where(Topic.subject_id == 5)
                             .order_by(Topic.id).limit(1))).scalar_one()
        tarix_id, eski_nom = t.id, t.name_uz_lat
        fan = (await s.execute(select(Subject.name_uz_lat)
                               .where(Subject.id == 5))).scalar_one()
    print("Nishon: %s mavzusi #%d — %r" % (fan, tarix_id, eski_nom))

    session = KengSession()
    bot = Bot(token="1:supurgi", session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = qur_dispatcher()

    fizikachi = next(r for r in ROLLAR if r[0] == "video_fizika")
    o = Oquvchi(dp, bot, session, tg_id=fizikachi[1], ism=fizikachi[2])
    print("Kim: video_fizika (role=video, role_subject_id=4 — FIZIKA)")

    await o.matn("/start")
    ekran = await o.bos("ef:rn:top:%d" % tarix_id)
    print("\n1) «Nomni tahrirlash» bosildi:")
    print("   ", (ekran.matn or "(jimlik)")[:150].replace("\n", " "))

    ekran = await o.matn(YANGI_NOM)
    print("\n2) Yangi nom yuborildi:")
    print("   ", (ekran.matn or "(jimlik)")[:150].replace("\n", " "))

    async with SessionLocal() as s:
        hozir = (await s.execute(select(Topic.name_uz_lat)
                                 .where(Topic.id == tarix_id))).scalar_one()
    print("\n3) Bazada hozir: %r" % hozir)
    if hozir == YANGI_NOM:
        print("\n>>> TESHIK: fizika videochisi TARIX mavzusini o'zgartirdi.")
    else:
        print("\n>>> Himoya ishladi: nom o'zgarmadi.")

    # Nusxa baza bo'lsa ham, ortga qaytaramiz
    async with SessionLocal() as s:
        t = (await s.execute(select(Topic).where(Topic.id == tarix_id))).scalar_one()
        t.name_uz_lat = eski_nom
        await s.commit()


if __name__ == "__main__":
    asyncio.run(main())
