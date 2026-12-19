# -*- coding: utf-8 -*-
"""Bo'sh satrli `shakl` maydonlarini NULL ga aylantiradi.

36 savolda `shakl = ''` bo'lib turgan edi -- chizma yo'q, lekin maydon
NULL ham emas. Hujjatga zarari yo'q (Python da bo'sh satr yolg'on,
`\\shakl{}` chiqmaydi), ammo har qanday `shakl IS NOT NULL` sanog'i
yolg'on ko'rsatadi: hisobot 367 chizma deb turgan, aslida 331 ta.
«Bor» va «yo'q» ni bitta usulda ifodalash kerak.

    python migrations/bosh_shaklni_nullash.py --quruq
    python migrations/bosh_shaklni_nullash.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    shart = "shakl IS NOT NULL AND trim(shakl) = ''"
    rows = db.execute(f"SELECT bolim, manba_raqam, chizma_shart "
                      f"FROM savollar WHERE {shart}").fetchall()
    xavfli = [r for r in rows if r["chizma_shart"]]
    print(f"bo'sh satrli shakl: {len(rows)}")
    if xavfli:
        print(f"DIQQAT: {len(xavfli)} tasida chizma SHART -- "
              f"NULL qilish ularni yashiradi, avval chizma qo'shilsin:")
        for r in xavfli[:10]:
            print(f"   {r['bolim']} {r['manba_raqam']}-savol")
        return 1
    if not rows:
        print("tozalanadigan qator yo'q")
        return 0
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.execute(f"UPDATE savollar SET shakl = NULL WHERE {shart}")
    db.commit()
    qoldi = db.execute("SELECT COUNT(*) FROM savollar "
                       "WHERE shakl IS NOT NULL").fetchone()[0]
    print(f"{len(rows)} qator NULL qilindi; endi chizmasi bor: {qoldi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
