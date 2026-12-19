# -*- coding: utf-8 -*-
"""Dispatcher'ni haqiqiy qurib ko'radi — importdan kuchliroq tekshiruv.

Import faqat modul yuklanishini tekshiradi. Bu skript esa har router'ni
Dispatcher'ga ulaydi va handler'lar filtrlari yaroqli ekanini tekshiradi:
aiogram yangilanganda filtr/middleware imzosi o'zgargan bo'lsa shu yerda
chiqadi. Telegram'ga hech qanday so'rov yuborilmaydi.

Ishlatish:
    python tools/supurgi/dispatcher_check.py
"""
from __future__ import annotations

import re
import sys
import traceback
from pathlib import Path

# `tools/supurgi/` ichida turadi — ildiz IKKI qavat yuqorida.
ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))


def router_nomlari() -> list[tuple[str, str]]:
    """bot/main.py dagi include_router(...) ro'yxatini o'qiydi.

    Qaytaradi: (ko'rinadigan nom, haqiqiy modul nomi). main.py da
    `tests as test_handlers` kabi taxalluslar bor — ularni yechamiz.
    """
    matn = (ILDIZ / "bot" / "main.py").read_text(encoding="utf-8")
    taxallus = dict(re.findall(r"(\w+)\s+as\s+(\w+)", matn))       # tests -> test_handlers
    teskari = {v: k for k, v in taxallus.items()}
    return [(n, teskari.get(n, n))
            for n in re.findall(r"dp\.include_router\((\w+)\.router\)", matn)]


def main() -> int:
    import importlib

    from aiogram import Dispatcher
    from aiogram.fsm.storage.memory import MemoryStorage

    dp = Dispatcher(storage=MemoryStorage())
    ulandi, xatolar = [], []

    for nom, modul_nomi in router_nomlari():
        try:
            modul = importlib.import_module(f"bot.handlers.{modul_nomi}")
            dp.include_router(modul.router)
            ulandi.append((nom, len(modul.router.observers["message"].handlers)
                           + len(modul.router.observers["callback_query"].handlers)))
        except Exception as e:
            xatolar.append((nom, e, traceback.format_exc()))

    for nom, e, iz in xatolar:
        print(f"\n─── XATO: {nom}")
        print(f"    {type(e).__name__}: {e}")
        for qator in iz.splitlines():
            if "testyangiloyiha" in qator and "venv" not in qator:
                print(f"    {qator.strip()}")

    jami = sum(n for _, n in ulandi)
    print(f"\n{len(ulandi)} router ulandi, {jami} handler, {len(xatolar)} xato")
    if xatolar:
        return 1

    # middleware'lar ham ro'yxatdan o'tsinmi
    try:
        from bot.middlewares import DatabaseMiddleware  # noqa: F401
        print("middlewares: import qilindi")
    except Exception as e:
        print(f"middlewares XATO: {type(e).__name__}: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
