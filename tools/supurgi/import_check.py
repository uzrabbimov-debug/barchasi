# -*- coding: utf-8 -*-
"""Botning barcha modullarini bittalab import qiladi.

aiogram yangilanganda olib tashlangan yoki nomi o'zgargan importlar aynan
shu yerda chiqadi — botni ishga tushirmasdan oldin tekshirish uchun.

Ishlatish:
    python tools/supurgi/import_check.py
"""
from __future__ import annotations

import importlib
import pkgutil
import sys
import traceback
from pathlib import Path

# `tools/supurgi/` ichida turadi — ildiz IKKI qavat yuqorida.
ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))


def modullar() -> list[str]:
    """bot/ paketidagi barcha modullar (test va __pycache__ dan tashqari)."""
    import bot
    topilgan = ["bot.main"]
    for paket in (bot,):
        for _, nom, _ in pkgutil.walk_packages(paket.__path__, paket.__name__ + "."):
            if "__pycache__" not in nom:
                topilgan.append(nom)
    return sorted(set(topilgan))


def main() -> int:
    ok, xatolar = 0, []
    for nom in modullar():
        try:
            importlib.import_module(nom)
            ok += 1
        except Exception as e:
            xatolar.append((nom, e, traceback.format_exc()))

    for nom, e, iz in xatolar:
        print(f"\n─── XATO: {nom}")
        print(f"    {type(e).__name__}: {e}")
        # faqat bizning kodimizga tegishli qatorlar
        for qator in iz.splitlines():
            if "testyangiloyiha" in qator and "venv" not in qator:
                print(f"    {qator.strip()}")

    print(f"\n{ok} modul yuklandi, {len(xatolar)} xato")
    return 1 if xatolar else 0


if __name__ == "__main__":
    sys.exit(main())
