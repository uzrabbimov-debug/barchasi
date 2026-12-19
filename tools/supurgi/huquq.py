# -*- coding: utf-8 -*-
"""HUQUQ AUDITI — admin tugmasini begona odam bosa nima bo'ladi.

Supurgi faqat EKRANDA ko'ringan tugmani bosadi. Ammo Telegramda
`callback_data` ni qo'lda yuborish mumkin: tugmani ko'rmagan odam
ham uni «bosa» oladi. Shuning uchun himoya ekranni yashirishga emas,
handler ichidagi tekshiruvga bog'liq bo'lishi kerak.

Bu audit kodning O'ZIDAN admin handlerlarining barcha
`callback_data` naqshlarini yig'adi va ularni ikki begona nomidan
bosib ko'radi:

    1) oddiy o'quvchi           — hech qaysi admin tugmasi ochilmasin
    2) fizika video admini      — TARIX mavzulariga tega olmasin
       (`rollar.py` va `rol_panel.py` shuni va'da qiladi)

Rad javobi = jimlik, ogohlantirish yoki «huquq yo'q» xabari.
Mazmun kelsa — teshik.
"""
from __future__ import annotations

import ast
import asyncio
import json
import re
from pathlib import Path

from supurgi import ISH, KengSession, ROLLAR, _bazani_tekshir, _rollarni_yoz

LOYIHA = Path(__file__).resolve().parents[2]

# Faqat xodimlarga tegishli handler fayllari
ADMIN_FAYLLAR = [
    "admin.py", "admin_advanced.py", "admin_menyu.py", "admin_panel.py",
    "admin_video.py", "admin_grant.py", "mock_admin.py",
    "promocode_admin.py", "certificate_admin.py", "expert_admin.py",
    "expert_flow.py", "expert_panel.py", "matritsa_admin.py",
    "rol_panel.py", "bulk_import.py", "course_admin.py",
    "mavzu_tahrir.py", "test_tekshir.py", "tahlil.py",
]

# Rad javobining belgilari
RAD = ("huquq", "ruxsat", "faqat admin", "admin emas", "topilmadi",
       "buni tushunmadim", "mavjud emas", "sizga", "⛔", "🚫", "❌",
       "faqat o'z", "boshqa fan")


def _manzillar(fayl: Path):
    """Fayldagi `F.data == "x"` va `F.data.startswith("y")` qiymatlari."""
    matn = fayl.read_text(encoding="utf-8")
    chiqdi = set()
    for m in re.finditer(r'F\.data\s*==\s*"([^"]+)"', matn):
        chiqdi.add(m.group(1))
    for m in re.finditer(r'F\.data\.startswith\("([^"]+)"\)', matn):
        # Prefiks — ortidan ishonchli raqam qo'yamiz
        chiqdi.add(m.group(1) + "1")
    for m in re.finditer(r'F\.data\.in_\(\{([^}]+)\}\)', matn):
        for q in re.findall(r'"([^"]+)"', m.group(1)):
            chiqdi.add(q)
    return chiqdi


def yig() -> list:
    hammasi = set()
    for nom in ADMIN_FAYLLAR:
        fayl = LOYIHA / "bot" / "handlers" / nom
        if fayl.exists():
            hammasi |= _manzillar(fayl)
    return sorted(hammasi)


async def _sinov(dp, bot, session, tg_id, ism, manzillar, izoh):
    from tests.e2e.harness import Oquvchi

    o = Oquvchi(dp, bot, session, tg_id=tg_id, ism=ism)
    await o.matn("/start")
    teshiklar = []
    for manzil in manzillar:
        try:
            ekran = await o.bos(manzil)
        except Exception as x:
            teshiklar.append({"manzil": manzil, "javob": "YIQILDI: %s" % x,
                              "tur": "yiqilish"})
            continue
        if not ekran.chaqiruvlar:
            continue                      # jimlik = rad
        matn = ekran.matn.lower()
        if any(s in matn for s in RAD):
            continue                      # ochiq rad
        teshiklar.append({"manzil": manzil, "javob": ekran.matn[:180],
                          "tur": izoh})
    return teshiklar


async def main():
    _bazani_tekshir()

    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode

    from bot import middlewares
    from bot.database import Base, engine
    from bot.main import qur_dispatcher

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    middlewares.ThrottleMiddleware.CHEGARA = 10 ** 6
    await _rollarni_yoz()

    session = KengSession()
    bot = Bot(token="1:supurgi", session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = qur_dispatcher()

    manzillar = yig()
    print("Sinaladigan admin manzillari: %d ta" % len(manzillar))

    oquvchi = await _sinov(dp, bot, session, 918001, "Begona",
                           manzillar, "oddiy o'quvchi")
    print("  oddiy o'quvchi ochgan tugmalar: %d" % len(oquvchi))

    # Fizika videochisi TARIX mavzusini tahrirlay olmasin
    from sqlalchemy import select

    from bot.database import SessionLocal, Topic
    async with SessionLocal() as s:
        tarix = (await s.execute(
            select(Topic.id).where(Topic.subject_id == 5).limit(5))).scalars().all()
    begona_fan = []
    for tid in tarix:
        begona_fan += ["ef:rn:top:%d" % tid, "ef:qup:%d" % tid,
                       "ef:up:%d" % tid, "ef:top:%d" % tid]
    fizikachi = next(r for r in ROLLAR if r[0] == "video_fizika")
    fan_teshigi = await _sinov(dp, bot, session, fizikachi[1], fizikachi[2],
                               begona_fan, "fizika videochisi → tarix")
    print("  fizika videochisi ochgan TARIX tugmalari: %d" % len(fan_teshigi))

    (ISH / "huquq.json").write_text(json.dumps(
        {"sinalgan": len(manzillar), "oquvchi": oquvchi,
         "begona_fan": fan_teshigi}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("Hisobot: %s" % (ISH / "huquq.json"))


if __name__ == "__main__":
    asyncio.run(main())
