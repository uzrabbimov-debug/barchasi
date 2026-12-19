# -*- coding: utf-8 -*-
"""Nuqtadan keyin tushib qolgan bo'shliqni tiklaydi.

`tushmoqda.Jism` -- OCR paytida bo'shliq yo'qolgan. Varaqda ikki
jumla yopishib chiqadi. LaTeX xato bermaydi.

Faqat MATN rejimida (`$` lardan tashqarida) ishlaydi: matematika
ichida `.` o'nlik nuqta yoki buyruq qismi bo'lishi mumkin.

    python migrations/tinish_boshligi.py --quruq
    python migrations/tinish_boshligi.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Nuqta/undov/so'roqdan keyin BOSH HARF. Sondan keyin kelgan nuqta
# (`1.5`) va LaTeX buyrug'i (`\par.`) chetda qoladi.
YOPISHGAN = re.compile(r"([A-Za-zʻ'’]+)([.!?])([A-Zİ])")

# `mm.Hg`, `J/(kmol.K)` -- bu BIRLIK yozuvi, jumla chegarasi emas.
# Istisnosiz «mm. Hg» bo'lib ajralib ketardi va o'lchov birligi
# buzilardi. LaTeX bu yerda ham xato bermaydi.
BIRLIKLAR = {"mm", "cm", "sm", "m", "km", "kg", "g", "mg", "mol", "kmol",
             "s", "min", "h", "N", "J", "W", "A", "V", "K", "Pa", "kPa",
             "MPa", "Hz", "atm", "kal", "kkal", "l", "ml"}
USTUNLAR = ("latex_body", "answer_explanation")


def _almash(m: re.Match) -> str:
    soz, tinish, keyin = m.group(1), m.group(2), m.group(3)
    if tinish == "." and soz in BIRLIKLAR:
        return m.group(0)                      # birlik -- tegilmaydi
    # `F.I.K` -- qisqartma. Bir harfli bosh harfdan keyingi nuqta
    # jumlani tugatmaydi.
    if tinish == "." and len(soz) == 1 and soz.isupper():
        return m.group(0)
    return f"{soz}{tinish} {keyin}"


def tuzat(s: str) -> str:
    if not s:
        return s
    bolak = s.split("$")
    for i in range(0, len(bolak), 2):          # juft = matematikadan tashqari
        bolak[i] = YOPISHGAN.sub(_almash, bolak[i])
    return "$".join(bolak)


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozuv, korsatildi = [], 0
    for r in db.execute("SELECT id, latex_body, answer_explanation FROM "
                        "question_bank_v2 WHERE status = 'qc_passed'"):
        y = {u: tuzat(r[u]) for u in USTUNLAR}
        if all(y[u] == r[u] for u in USTUNLAR):
            continue
        if korsatildi < 10:
            korsatildi += 1
            for u in USTUNLAR:
                if y[u] != r[u]:
                    for a, b in zip((r[u] or "").split(), y[u].split()):
                        if a != b:
                            print(f"  {r['id']}: {a!r} -> {b!r}")
                            break
                    break
        yozuv.append((y["latex_body"], y["answer_explanation"], r["id"]))

    print(f"\ntuzatiladi: {len(yozuv)} savol")
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany("UPDATE question_bank_v2 SET latex_body = ?, "
                   "answer_explanation = ? WHERE id = ?", yozuv)
    db.commit()
    print("yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
