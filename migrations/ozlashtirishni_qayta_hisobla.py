# -*- coding: utf-8 -*-
"""Qism-qism ishlagan o'quvchilarning mavzu holatini tiklaydi.

MUAMMO (06.09.2026). `adaptiv.mavzuni_yakunla` FAQAT mavzu
darajasidagi to'plamdan keyin chaqirilardi. Qism-qism ishlab chiqqan
o'quvchining mavzusi esa hech qachon «o'zlashtirilgan» bo'lmasdi:
ekranda 100% turardi, mavzular ro'yxatida belgi qo'yilmasdi va
«keyingi mavzu» tanlovida u qayta-qayta chiqaverardi.

Kod tuzatildi (`journey._finish` qism tarmog'i), lekin allaqachon
ishlab bo'lingan mavzular tegishsiz qoldi — bu skript o'shalarni
qayta hisoblaydi.

FAQAT QO'SHADI, OLIB TASHLAMAYDI. Hisob `mastered = True` deganda
qo'yiladi; teskarisi — bazada `True` turgan, hozir esa chegaraga
yetmaydigan mavzular — TEGILMAYDI. Ular ko'pincha eski qoidalar
bo'yicha, boshqa savol to'plami bilan olingan; ularni o'chirish
o'quvchidan allaqachon berilgan natijani tortib olish bo'lardi.
Takror tizimi (`takror_sanasi`) baribir ularni qaytarib beradi.

    python migrations/ozlashtirishni_qayta_hisobla.py          # ko'rsatadi
    python migrations/ozlashtirishni_qayta_hisobla.py --yoz    # yozadi
    python migrations/ozlashtirishni_qayta_hisobla.py --qaytar # tiklaydi
"""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import sys

# Loyiha ildizi — skript `python migrations/...` deb ham,
# `cd migrations && python ...` deb ham chaqiriladi.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

ZAXIRA = os.path.join(os.path.dirname(__file__),
                      "ozlashtirishni_qayta_hisobla_qaytarish.json")


async def _yigish(session):
    """(progress, tahlil) — o'zlashtirgani, lekin belgilanmagani."""
    from sqlalchemy import select

    from bot.database import UserTopicProgress
    from bot.services import adaptiv

    qatorlar = (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.mastered.is_(False)))).scalars().all()

    natija = []
    for p in qatorlar:
        if not (p.total_attempts or 0):
            continue
        tahlil = await adaptiv.mavzu_tahlili(session, p.user_id, p.topic_id)
        if tahlil.ozlashtirilganmi and not tahlil.zaif_qismlar:
            natija.append((p, tahlil))
    return natija


async def qaytar() -> int:
    from sqlalchemy import select

    from bot.database import SessionLocal, UserTopicProgress

    if not os.path.exists(ZAXIRA):
        print("Zaxira fayli yo'q — qaytaradigan narsa topilmadi.")
        return 1
    yozuvlar = json.load(open(ZAXIRA, encoding="utf-8"))
    async with SessionLocal() as s:
        for y in yozuvlar:
            p = (await s.execute(select(UserTopicProgress).where(
                UserTopicProgress.user_id == y["user_id"],
                UserTopicProgress.topic_id == y["topic_id"],
            ))).scalar_one_or_none()
            if p is not None:
                p.mastered = False
        await s.commit()
    print("Qaytarildi: %d ta" % len(yozuvlar))
    return 0


async def main(argv: list[str]) -> int:
    from bot.database import SessionLocal

    if "--qaytar" in argv:
        return await qaytar()

    yozamizmi = "--yoz" in argv
    async with SessionLocal() as s:
        topildi = await _yigish(s)
        if not topildi:
            print("Tuzatiladigan yozuv yo'q.")
            return 0

        for p, t in topildi[:40]:
            print("user=%-5s mavzu=%-6s foiz=%-6s urinish=%s"
                  % (p.user_id, p.topic_id, t.foiz, t.urinish))
        if len(topildi) > 40:
            print("   … yana %d ta" % (len(topildi) - 40))

        if not yozamizmi:
            print("\n%d ta yozuv. Yozish uchun: --yoz" % len(topildi))
            return 0

        json.dump([{"user_id": p.user_id, "topic_id": p.topic_id}
                   for p, _ in topildi],
                  open(ZAXIRA, "w", encoding="utf-8"))
        for p, _t in topildi:
            p.mastered = True
        await s.commit()
        print("\nYozildi: %d ta. Qaytarish: --qaytar" % len(topildi))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
