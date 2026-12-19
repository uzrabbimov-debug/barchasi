# -*- coding: utf-8 -*-
"""Bo'sh/yo'q `data/ai_ustoz.db` uchun SXEMANI qayta yaratadi.

08.09.2026 da lokal baza fayli 0 baytga tushib qoldi. Mazmuni
`migrations/baza_export.json.gz` (06.09.2026) dan qaytariladi, lekin
import ishlashi uchun avval JADVALLAR bo'lishi kerak. Bu skript aynan
shu bir qadamni bajaradi: `bot.database.init_db()` ni chaqiradi
(`Base.metadata.create_all` — mavjud jadvalga tegmaydi, faqat
yo'qlarini yaratadi).

Keyingi qadam:
    python -m migrations.baza_import            # quruq yurish
    python -m migrations.baza_import --apply

    python tools/qbank/baza_tikla.py
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from bot.database import init_db                     # noqa: E402


def main() -> int:
    baza = ILDIZ / "data" / "ai_ustoz.db"
    oldin = baza.stat().st_size if baza.exists() else 0
    asyncio.run(init_db())
    keyin = baza.stat().st_size if baza.exists() else 0
    print("Baza: %s" % baza)
    print("  hajm: %d -> %d bayt" % (oldin, keyin))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
