# -*- coding: utf-8 -*-
"""Qism-mavzu nazariyasi uchun jadval qo'shadi.

Savollar to'plami tayyor bo'ldi, endi har qism-mavzuning boshiga
nazariya kerak: ta'riflar, asosiy formulalar, birliklar va tipik
xatolar. O'quvchi savolga o'tishdan oldin shuni o'qiydi.

Nazariya SAVOL EMAS -- uni kalit bilan solishtirib bo'lmaydi.
Shuning uchun boshqa ishonch mezoni: har blokda `manba` maydoni
bo'ladi va u loyihadagi haqiqiy nazariya kitobiga ishora qiladi.
Manbasiz yozilgan nazariya `holat='xom'` bo'lib qoladi va
hujjatga chiqmaydi.

    python migrations/nazariya_jadvali.py --quruq
    python migrations/nazariya_jadvali.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"

SXEMA = """
CREATE TABLE IF NOT EXISTS nazariya (
    id          INTEGER PRIMARY KEY,
    qism_mavzu  TEXT NOT NULL UNIQUE,   -- Excel qism-mavzu ID si
    sarlavha    TEXT NOT NULL,          -- qism-mavzu nomi
    matn        TEXT NOT NULL,          -- LaTeX: ta'rif, formula, izoh
    formulalar  TEXT,                   -- asosiy formulalar ro'yxati
    xatolar     TEXT,                   -- tipik xatolar / ehtiyot choralari
    manba       TEXT,                   -- qaysi kitob, qaysi bet
    holat       TEXT DEFAULT 'xom',     -- xom | tayyor
    darvoza     TEXT,
    yaratilgan  TEXT DEFAULT CURRENT_TIMESTAMP,
    CHECK (holat <> 'tayyor' OR manba IS NOT NULL)
)
"""


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    bor = db.execute("SELECT name FROM sqlite_master WHERE type='table' "
                     "AND name='nazariya'").fetchone()
    if bor:
        n = db.execute("SELECT COUNT(*) FROM nazariya").fetchone()[0]
        t = db.execute("SELECT COUNT(*) FROM nazariya "
                       "WHERE holat='tayyor'").fetchone()[0]
        print(f"jadval allaqachon bor: {n} yozuv, {t} tayyor")
        return 0
    if quruq:
        print("`nazariya` jadvali yaratiladi (quruq -- yozilmadi)")
        return 0
    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executescript(SXEMA)
    db.commit()
    print("`nazariya` jadvali yaratildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
