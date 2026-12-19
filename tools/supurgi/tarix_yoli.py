# -*- coding: utf-8 -*-
"""Tarix darsliklarini O'QUVCHI BO'LIB yurib chiqadi va tartibni tekshiradi.

NEGA. `supurgi.py` botni KENG supuradi: har naqshdan uch tugma bosadi va
xato bor-yo'qligini aytadi. Lekin u «darslar to'g'ri ketma-ketlikda
o'tyaptimi» degan savolga javob bermaydi — u tugmalarni tasodifiy
tartibda bosadi.

Bu vosita bitta savolga javob beradi: o'quvchi kitobni ochib, «Keyingi
dars» tugmasini bosa-bosa yursa, darslar Excel mundarijasidagi TARTIBDA
keladimi va zanjir uzilmaydimi.

Tekshiriladigan uch narsa:
  1. Kitob ro'yxati chiqadimi («Qaysi darslikni o'qiymiz?»).
  2. Har darsda oldinga tugma bormi (testi yo'q darsda ham).
  3. Bosilgan tugmalar ketma-ketligi bazadagi `order` bilan bir xilmi.

Jonli bazaning NUSXASIDA ishlaydi va Telegramga hech narsa chiqarmaydi
(`supurgi.py` bilan bir xil qurilma).

    ./venv/bin/python tools/supurgi/tarix_yoli.py            # 6-sinf
    ./venv/bin/python tools/supurgi/tarix_yoli.py --bolim 91 --qadam 40
"""
from __future__ import annotations

import argparse
import asyncio
import os
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

NUSXA = Path(os.environ.get("SUPURGI_BAZA", "/tmp/tarix_yoli/baza.db"))
NUSXA.parent.mkdir(parents=True, exist_ok=True)
# `shutil.copy` YARAMAYDI: bot ishlab turganda baza WAL rejimida bo'ladi
# va yonidagi `-wal` fayl (serverda 26 MB) nusxaga tushmaydi — natija
# «database disk image is malformed». 12.09.2026 da serverda aynan
# shunday bo'ldi. `supurgi.py` allaqachon `.backup` ishlatadi, lekin uni
# import qilish o'z ish papkasini va DATABASE_URL ini o'rnatib yuboradi —
# shuning uchun nusxa shu yerda olinadi.
NUSXA.unlink(missing_ok=True)
_manba = sqlite3.connect("file:%s?mode=ro"
                         % (ILDIZ / "data" / "ai_ustoz.db").as_posix(), uri=True)
_nishon = sqlite3.connect(str(NUSXA))
try:
    _manba.backup(_nishon)
finally:
    _nishon.close()
    _manba.close()
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{NUSXA}"

from datetime import datetime, timedelta            # noqa: E402

from aiogram import Bot                             # noqa: E402
from aiogram.client.default import DefaultBotProperties   # noqa: E402
from aiogram.enums import ParseMode                 # noqa: E402
from sqlalchemy import select                       # noqa: E402

from bot.database import SessionLocal, Topic, User  # noqa: E402
from tests.e2e.harness import Oquvchi, UshlovchiSession   # noqa: E402

TG_ID = 930001
FAN_ID = 5
KEYINGI = re.compile(r"^jrn:topic:(\d+)$")


async def _oquvchi_yoz() -> None:
    async with SessionLocal() as s:
        u = (await s.execute(
            select(User).where(User.tg_user_id == TG_ID))).scalar_one_or_none()
        if u is None:
            u = User(tg_user_id=TG_ID)
            s.add(u)
        u.first_name = "Tekshiruvchi"
        u.role = "free"
        u.current_subject_id = FAN_ID
        u.premium_until = datetime.utcnow() + timedelta(days=30)
        u.onboarded = True
        await s.commit()


async def _tartib(bolim: int) -> list[tuple[int, str]]:
    async with SessionLocal() as s:
        qatorlar = (await s.execute(
            select(Topic.id, Topic.name_uz_lat)
            .where(Topic.subject_id == FAN_ID, Topic.section_no == bolim)
            .order_by(Topic.order))).all()
    return [(r[0], r[1]) for r in qatorlar]


def _oldinga(ekran, joriy: int) -> tuple[str | None, str]:
    """Ekrandagi oldinga yo'l: joriy darsdan boshqa `jrn:topic:` tugmasi.

    YORLIQ BO'YICHA EMAS, MANZIL BO'YICHA. Tugma matnini
    (`Keyingi dars: …`) o'qish uchun klaviatura ichiga kirish kerak,
    u esa aiogram obyekti ham, lug'at ham bo'lishi mumkin — sinov shu
    sababdan «tugma yo'q» deb yolg'on xabar bergan edi (06.09.2026).
    Manzillar ro'yxati esa har doim tekis matn.
    """
    for manzil in (ekran.manzillar or []):
        m = KEYINGI.match(manzil or "")
        if m and int(m.group(1)) != joriy:
            return manzil, manzil
    return None, ""


# Bot tez bosishdan himoyalangan («Biroz sekinroq — bir necha soniya
# kuting»). Odam uchun to'g'ri, avtomatik yurish uchun esa to'siq: sinov
# 06.09.2026 da aynan shu sababdan 18-darsda «oldinga tugma yo'q» deb
# yolg'on nuqson bergan edi. Shuning uchun shu javob kelsa kutamiz.
KUTISH = 1.2


async def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bolim", type=int, default=61)
    p.add_argument("--qadam", type=int, default=20)
    a = p.parse_args()

    await _oquvchi_yoz()
    kutilgan = await _tartib(a.bolim)
    nom = {tid: n for tid, n in kutilgan}
    tartib = {tid: i for i, (tid, _) in enumerate(kutilgan)}
    print(f"Bo'lim {a.bolim}: {len(kutilgan)} dars\n")

    from bot.main import qur_dispatcher

    dp = qur_dispatcher()
    # `Oquvchi` ga BOT sessiyasi beriladi (bot nima yuborganini ushlaydi),
    # baza sessiyasi emas — ikkisi adashtiriladi va xatosi kech chiqadi.
    tutqich = UshlovchiSession()
    bot = Bot(token="1:TEST", session=tutqich,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    if True:
        o = Oquvchi(dp, bot, tutqich, tg_id=TG_ID, ism="Tekshiruvchi")

        # ONBOARDING. Yangi foydalanuvchi to'g'ridan-to'g'ri mavzuga
        # kira olmaydi: bot til -> yosh -> maqsad -> FAN -> daraja
        # testini so'raydi. `users` jadvaliga oldindan yozib qo'yish
        # yetmaydi — holat FSM da turadi. Shuning uchun oqim shu yerda
        # oxirigacha o'tiladi (daraja testi o'tkazib yuboriladi: u
        # 10 savol va bu sinovning mavzusi emas).
        ekran = await o.matn("/start")
        for cb in ("lang:uz_lat", "age:18", "goal:sertifikat",
                   f"setsubj:{FAN_ID}", "placement:skip", "plc:skip"):
            if cb in (ekran.manzillar or []):
                ekran = await o.bos(cb)
        ekran = await o.matn("📚 Mavzular")
        kitob_ekrani = "darslik" in (ekran.matn or "").lower()
        izoh = "HA" if kitob_ekrani else "YO'Q -> " + (ekran.matn or "")[:60]
        print(f"1) Kitob ro'yxati chiqdimi: {izoh}")
        kitoblar = [m for m in (ekran.manzillar or [])
                    if m.startswith("jrn:blk:")]
        print(f"   ko'ringan kitob tugmalari: {len(kitoblar)}")

        ekran = await o.bos(f"jrn:blk:{a.bolim}")
        ekran = await o.bos(f"jrn:topic:{kutilgan[0][0]}")

        joriy = kutilgan[0][0]
        yurilgan = [joriy]
        buzuq = []
        for _ in range(a.qadam - 1):
            cb, yorliq = _oldinga(ekran, joriy)
            if cb is None:
                oxirgimi = tartib[joriy] == len(kutilgan) - 1
                if oxirgimi:
                    break        # kitob tugadi — bu nuqson emas
                buzuq.append(
                    f"«{nom.get(joriy, joriy)[:34]}» ({tartib[joriy] + 1}-dars)"
                    f" — oldinga tugma YO'Q | ekran: "
                    f"{(ekran.matn or '')[:60]!r} | {ekran.manzillar}")
                break
            m = KEYINGI.match(cb)
            keyingi = int(m.group(1)) if m else None
            if keyingi is None or keyingi not in tartib:
                buzuq.append(f"«{nom.get(joriy, joriy)[:34]}» -> kitobdan tashqari: {cb}")
                break
            if tartib[keyingi] != tartib[joriy] + 1:
                buzuq.append(
                    f"tartib buzildi: {tartib[joriy] + 1}-dars -> "
                    f"{tartib[keyingi] + 1}-dars")
            joriy = keyingi
            yurilgan.append(joriy)
            await asyncio.sleep(KUTISH)     # tez bosish himoyasi
            ekran = await o.bos(cb)

        print(f"2) Bosib o'tilgan dars: {len(yurilgan)}")
        for i, tid in enumerate(yurilgan, 1):
            belgi = "✓" if tartib[tid] == i - 1 else "✗"
            print(f"   {belgi} {i:>2}. {nom.get(tid, tid)[:52]}")
        print(f"\n3) Nuqson: {len(buzuq)}")
        for b in buzuq:
            print("   !", b)
    await bot.session.close()
    return 1 if buzuq else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
