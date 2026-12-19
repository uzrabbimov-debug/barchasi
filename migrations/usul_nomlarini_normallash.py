# -*- coding: utf-8 -*-
"""Usul turi nomlaridagi `*` ko'paytirishni `·` ga keltiradi.

`method_types.name` qo'llanmada usul sarlavhasi bo'lib bosiladi va
`matn_himoya()` orqali o'tadi. U yerda `·`, `₀`, `⇒` kabi belgilar
uchun jadval bor, lekin `*` uchun yo'q -- shuning uchun sarlavhada
`v1*t1 + v2*t2` ko'rinishi o'z holicha chiqadi.

LaTeX yozuvi (`$\\cdot$`) BU YERGA YARAMAYDI: `matn_himoya()` avval
barcha backslashlarni olib tashlaydi, natijada `$cdot$` bo'lib qoladi.
Shuning uchun Unicode `·` ishlatiladi -- uni `matn_himoya()` o'zi
`$\\cdot$` ga aylantiradi.

    python migrations/usul_nomlarini_normallash.py --quruq
    python migrations/usul_nomlarini_normallash.py
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Ko'paytirish: son/harf/qavs bilan o'ralgan `*`. Keyingi operand
# lookahead bilan olinadi -- `a*b*c` da ikkinchi `*` o'tkazilmasin.
KOPAYTIR = re.compile(r"([\w)\}])\s*\*\s*(?=[\w(])")
APOSTROF = re.compile("[‘’ʻʼ′‟´`]")
QOSHTIRNOQ = (("“", "«"), ("”", "»"), ("„", "«"))


def normal(s: str) -> str:
    for eski, yangi in QOSHTIRNOQ:
        s = s.replace(eski, yangi)
    s = APOSTROF.sub("'", s)
    return KOPAYTIR.sub(r"\1·", s)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quruq", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    ozgarish = []
    for r in db.execute("select id, name from method_types"):
        y = normal(r["name"] or "")
        if y != (r["name"] or ""):
            ozgarish.append((r["id"], r["name"], y))

    print(f"o'zgaradigan usul nomi: {len(ozgarish)}")
    for i, e, y in ozgarish[:6]:
        print(f"  id={i}\n    eski : {e[:76]}\n    yangi: {y[:76]}")
    if a.quruq:
        print("\n--quruq: hech narsa yozilmadi.")
        return 0
    if not ozgarish:
        return 0

    zaxira = BAZA.with_name(
        f"{BAZA.stem}_backup_{datetime.now():%Y%m%d_%H%M}_usulnom.db")
    shutil.copy2(BAZA, zaxira)
    print(f"\nzaxira: {zaxira.name}")
    db.executemany("update method_types set name = ? where id = ?",
                   [(y, i) for i, _, y in ozgarish])
    db.commit()
    print(f"yangilandi: {len(ozgarish)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
