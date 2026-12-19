# -*- coding: utf-8 -*-
"""Fizika savollaridagi `30^{0}` ni `30^{\\circ}` ga aylantiradi.

`^{0}` -- «nolinchi daraja», ya'ni matematik ma'noda 1. Aslida bu
gradus belgisi bo'lishi kerak edi: OCR paytida `\\circ` yo'qolib,
o'rniga nol tushib qolgan. Varaqda kichkina nol chiqadi va daraja
belgisiga o'xshaydi -- shuning uchun hech kim sezmagan.

FAQAT FIZIKA (`subject_id = 4`). Matematikada `12^{0} = 1` HAQIQIY
amal: u yerda almashtirish savolning ma'nosini buzardi.

Ehtiyot shart: `0^{0}`, `x^{0}`, `(-1)^{0}` kabi haqiqiy nolinchi
daraja holatlarini ham chetlab o'tamiz -- burchak faqat MUSBAT SON
ustida keladi va odatda 0 dan 360 gacha.

    python migrations/daraja_belgisi.py --quruq
    python migrations/daraja_belgisi.py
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

# Musbat butun son + `^{0}`. Sondan oldin harf yoki `)` kelmasligi
# kerak (`x^{0}`, `(-1)^{0}` -- haqiqiy daraja).
BURCHAK = re.compile(r"(?<![A-Za-z0-9)\\])(\d{1,3})\^\{0\}(?![0-9!])")
USTUNLAR = ("latex_body", "answer_explanation")


def tuzat(s: str) -> str:
    if not s or "^{0}" not in s:
        return s
    return BURCHAK.sub(lambda m: f"{m.group(1)}^{{\\circ}}", s)


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozuv, korsatildi = [], 0
    for r in db.execute("SELECT id, latex_body, answer_explanation FROM "
                        "question_bank_v2 WHERE status = 'qc_passed' "
                        "AND subject_id = 4"):
        y = {u: tuzat(r[u]) for u in USTUNLAR}
        if all(y[u] == r[u] for u in USTUNLAR):
            continue
        if korsatildi < 8:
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
