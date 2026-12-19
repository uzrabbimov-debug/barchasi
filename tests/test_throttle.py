"""Tezlik cheklovi — `ThrottleMiddleware`.

Uch narsa qo'riqlanadi:
  1. Oddiy foydalanuvchi chegaradan oshsa hodisa TASHLANADI (handler
     chaqirilmaydi — ya'ni baza va AI yuklanmaydi).
  2. Admin HECH QACHON cheklanmaydi: ommaviy import va hisobot
     buyruqlari ketma-ket yuboriladi va bu qonuniy ish.
  3. Oyna o'tgach hisoblagich bo'shaydi — cheklov abadiy emas.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from bot.middlewares import ThrottleMiddleware


class SoxtaUser:
    def __init__(self, uid: int) -> None:
        self.id = uid


def hodisa(uid: int):
    """`Update` ga o'xshash minimal ob'ekt."""
    return SimpleNamespace(
        message=SimpleNamespace(from_user=SoxtaUser(uid)),
        callback_query=None,
        pre_checkout_query=None,
        inline_query=None,
    )


async def _yugurt(mw: ThrottleMiddleware, uid: int, marta: int) -> int:
    """`marta` hodisa yuboradi, handler necha marta chaqirilganini qaytaradi."""
    chaqirildi = 0

    async def handler(event, data):
        nonlocal chaqirildi
        chaqirildi += 1
        return "ok"

    for _ in range(marta):
        await mw(handler, hodisa(uid), {})
    return chaqirildi


def test_chegaradan_oshgan_hodisa_tashlanadi(monkeypatch):
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "")
    mw = ThrottleMiddleware()
    n = asyncio.run(_yugurt(mw, uid=111, marta=mw.CHEGARA + 15))
    assert n == mw.CHEGARA


def test_chegaragacha_hammasi_otadi(monkeypatch):
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "")
    mw = ThrottleMiddleware()
    n = asyncio.run(_yugurt(mw, uid=222, marta=mw.CHEGARA))
    assert n == mw.CHEGARA


def test_admin_cheklanmaydi(monkeypatch):
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "333")
    mw = ThrottleMiddleware()
    n = asyncio.run(_yugurt(mw, uid=333, marta=mw.CHEGARA * 3))
    assert n == mw.CHEGARA * 3


def test_foydalanuvchilar_bir_biriga_tasir_qilmaydi(monkeypatch):
    """Bir foydalanuvchi chegarani to'ldirsa, boshqasi bemalol ishlaydi."""
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "")
    mw = ThrottleMiddleware()
    asyncio.run(_yugurt(mw, uid=444, marta=mw.CHEGARA + 5))
    n = asyncio.run(_yugurt(mw, uid=555, marta=3))
    assert n == 3


def test_oyna_otgach_bosaydi(monkeypatch):
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "")
    mw = ThrottleMiddleware()
    asyncio.run(_yugurt(mw, uid=666, marta=mw.CHEGARA))

    # Vaqtni oldinga suramiz — kutish o'rniga soatni almashtiramiz,
    # aks holda test 10 soniya turib qolardi.
    haqiqiy = mw._hodisalar[666]
    surilgan = [t - (mw.OYNA + 1) for t in haqiqiy]
    haqiqiy.clear()
    haqiqiy.extend(surilgan)

    n = asyncio.run(_yugurt(mw, uid=666, marta=5))
    assert n == 5


def test_foydalanuvchisiz_hodisa_otadi(monkeypatch):
    """`from_user` yo'q hodisa (masalan kanal posti) to'sib qolinmasin."""
    monkeypatch.setattr("bot.middlewares.settings.ADMIN_IDS", "")
    mw = ThrottleMiddleware()
    bosh = SimpleNamespace(message=None, callback_query=None,
                           pre_checkout_query=None, inline_query=None)

    async def handler(event, data):
        return "ok"

    assert asyncio.run(mw(handler, bosh, {})) == "ok"
