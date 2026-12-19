# -*- coding: utf-8 -*-
"""Savol bileti — javob endpointi faqat SERVER BERGAN savolni qabul qiladi.

MUAMMO (PROMPT 2, 17.09.2026 — CRITICAL). `/api/test/answer` va
`/api/j/javob` istalgan `test_id` ni qabul qilib, javobda to'g'ri
variantni (va izohni) qaytarardi. `test_id` = 1..N bilan aylanib chiqib
butun savol bankining kaliti — nashr qilinmagan, faqat kurs a'zolariga
mo'ljallangan va boshqa fanlarniki ham — olinardi. Har chaqiruv
`record_attempt` ni ham ishga tushirardi: bir savolga qayta-qayta javob
berib Zehan Coin yig'ish mumkin edi.

YECHIM — sxema o'zgarmaydi. Savolni beradigan endpoint (`/api/test/next`,
`/api/j/olchov`, `/api/j/qism`, `/api/mock/start`) har savolga imzolangan
bilet qo'shadi:

    <test_id>.<berilgan_vaqt>.<tur>.<imzo>      imzo = HMAC(tg_id, …)

Javob endpointi:
  * imzo shu foydalanuvchi va shu savol uchunmi — boshqa odamning bileti
    yoki boshqa savolga yopishtirilgan bilet ishlamaydi;
  * muddati o'tmaganmi;
  * bir martalikmi — bilet berilgandan KEYIN shu savolga urinish yozilgan
    bo'lsa, ikkinchi javob rad etiladi (qayta javob / XP yig'ish yo'q).

Kalit bot tokenidan olinadi (`webapp.belgi` bilan bir xil manba), ya'ni
bileti tashqaridan yasab bo'lmaydi.
"""
from __future__ import annotations

import hashlib
import hmac
import time
from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy import select

from bot.config import settings

# Bilet shuncha soniya amal qiladi: o'quvchi savol ustida uzoq o'ylashi
# mumkin, lekin ertasi kuni eski bilet bilan javob berilmasin.
AMAL_MUDDATI = 6 * 60 * 60

JOURNEY = "j"
TEST = "t"
MOCK = "m"
BIRGA = "b"


def _kalit() -> bytes:
    return hmac.new(b"UzzehnSavolBileti", (settings.BOT_TOKEN or "").encode(),
                    hashlib.sha256).digest()


def _imzo(tg_id: int, test_id: int, vaqt: int, tur: str) -> str:
    asos = f"{int(tg_id)}.{int(test_id)}.{int(vaqt)}.{tur}"
    return hmac.new(_kalit(), asos.encode(), hashlib.sha256).hexdigest()[:32]


def yasa(tg_id: int, test_id: int, tur: str = JOURNEY,
         hozir: Optional[float] = None) -> str:
    vaqt = int(hozir if hozir is not None else time.time())
    return f"{int(test_id)}.{vaqt}.{tur}.{_imzo(tg_id, test_id, vaqt, tur)}"


def tekshir(bilet: Optional[str], tg_id: int, test_id: int,
            turlar: tuple[str, ...] = (JOURNEY,),
            hozir: Optional[float] = None) -> Tuple[Optional[int], str]:
    """(berilgan vaqt, "ok") yoki (None, sabab)."""
    if not bilet:
        return None, "bilet_yoq"
    if not settings.BOT_TOKEN:
        return None, "server_tokensiz"
    qismlar = str(bilet).split(".")
    if len(qismlar) != 4:
        return None, "bilet_buzuq"
    test_s, vaqt_s, tur, imzo = qismlar
    try:
        b_test, vaqt = int(test_s), int(vaqt_s)
    except ValueError:
        return None, "bilet_buzuq"
    if b_test != int(test_id):
        return None, "bilet_boshqa_savolga"
    if tur not in turlar:
        return None, "bilet_turi_mos_emas"
    hozir = hozir if hozir is not None else time.time()
    if hozir - vaqt > AMAL_MUDDATI or vaqt - hozir > 60:
        return None, "bilet_eskirgan"
    if not hmac.compare_digest(_imzo(tg_id, b_test, vaqt, tur), imzo):
        return None, "bilet_imzosi_mos_emas"
    return vaqt, "ok"


async def ishlatilganmi(session, user_id: int, test_id: int, vaqt: int) -> bool:
    """Bilet berilgandan keyin shu savolga urinish yozilganmi."""
    from bot.database import TestAttempt

    chegara = datetime.utcfromtimestamp(int(vaqt))
    return (await session.execute(
        select(TestAttempt.id).where(
            TestAttempt.user_id == user_id,
            TestAttempt.test_id == int(test_id),
            TestAttempt.attempted_at >= chegara,
        ).limit(1))).scalar_one_or_none() is not None
