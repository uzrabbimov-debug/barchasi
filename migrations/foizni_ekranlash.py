# -*- coding: utf-8 -*-
"""Bazadagi ekranlanmagan `%` belgilarini `\%` ga aylantiradi.

LaTeX da `%` izoh boshlaydi -- qatorning qolgani, shu jumladan
`\juft{}` ning yopuvchi qavsi ham yo'qoladi. Natijada hujjat
«File ended while scanning use of \juft» xatosi bilan yarim
qoladi. Bu darvozadan o'tib ketgan nuqson edi.

    python migrations/foizni_ekranlash.py --quruq   # ko'rish
    python migrations/foizni_ekranlash.py           # bajarish
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
MAYDON = ("matn", "variant_a", "variant_b", "variant_c", "variant_d",
          "yechim")

TESKARI = chr(92)
# TikZ ichida `%` haqiqiy izoh bo'lishi mumkin -- `shakl` ga tegmaymiz.
FOIZ = re.compile(r"(?<!" + TESKARI * 2 + r")%")


def main() -> int:
    quruq = "--quruq" in sys.argv
    if not quruq:
        zaxira = BAZA.with_name(
            f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
        shutil.copy2(BAZA, zaxira)
        print(f"zaxira: {zaxira.name}")

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT id, manba_bet, manba_raqam, " + ", ".join(MAYDON) +
        " FROM savollar").fetchall()

    ozgargan = joy = 0
    for r in rows:
        yangi = {}
        for m in MAYDON:
            t = r[m] or ""
            if not t or not FOIZ.search(t):
                continue
            yangi[m] = FOIZ.sub(TESKARI + "%", t)
            joy += len(FOIZ.findall(t))
        if not yangi:
            continue
        ozgargan += 1
        print(f"  {r['manba_bet']}-bet {r['manba_raqam']}-savol: "
              f"{', '.join(yangi)}")
        if not quruq:
            db.execute(
                "UPDATE savollar SET " +
                ", ".join(f"{m} = ?" for m in yangi) + " WHERE id = ?",
                (*yangi.values(), r["id"]))
    if not quruq:
        db.commit()
    print(f"\n{ozgargan} savol, {joy} joy"
          f"{' (quruq -- yozilmadi)' if quruq else ' tuzatildi'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
