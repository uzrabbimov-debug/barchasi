# -*- coding: utf-8 -*-
"""Bankdagi ikki tizimli LaTeX buzilishini tuzatadi.

Ikkalasi ham OCR/import paytida tug'ilgan va xelatex XATO BERMAYDI --
hujjat teriladi, faqat noto'g'ri ko'rinadi. Jim nuqson.

B) `m/s$2$` -- ko'rsatkich belgisi `^` yo'qolgan. Varaqda «m/s2» deb
   chiqadi. To'g'risi `m/s$^{2}$`.

G) `$22 m$` -- birlik MATEMATIKA ichida qolgan. LaTeX matematik
   rejimda bo'shliqni yo'qotadi va harflarni o'zgaruvchi deb kursiv
   qiladi: «22m» bo'lib chiqadi, «m» esa massa o'zgaruvchisiga
   o'xshaydi. To'g'risi `$22$ m`.

Ataylab TEGILMAGAN sinflar:
  * `30^{0}` -- matematika savollarida bu HAQIQIY daraja (`12^{0}=1`),
    fizikada esa gradus belgisi. Kontekstsiz ajratib bo'lmaydi, mass
    almashtirish matematika savollarini buzardi.
  * matn rejimidagi Unicode `π` -- xelatex uni to'g'ri chizadi, farq
    faqat kursiv/tik ko'rinishda. Buzilish emas.
  * «gradus» so'zi -- haroratda («necha gradusga farq qiladi») to'g'ri
    o'zbekcha so'z; faqat burchakda nuqson.

    python migrations/bank_yozuvini_tuzatish.py --quruq
    python migrations/bank_yozuvini_tuzatish.py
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

# B) `m/s$2$` -> `m/s$^{2}$`
KORSATKICH = re.compile(
    r"\b((?:m|km|sm|cm|mm|rad|s)/(?:s|min|soat))\$([23])\$")

# G) `$22 m$` -> `$22$ m`. Faqat TANIQLI birlik/so'z ro'yxati bilan --
# `$2 x$` kabi haqiqiy matematikaga tegmasligi uchun.
SOZLAR = ("m", "km", "sm", "mm", "kg", "g", "s", "min", "soat", "kun",
          "yil", "oy", "ta", "marta", "N", "J", "W", "Hz", "A", "V")
BIRLIK = re.compile(
    r"\$\s*(-?\d+(?:[.,]\d+)?(?:\{,\}\d+)?)\s+(" + "|".join(SOZLAR) + r")\s*\$")


def tuzat(matn: str) -> str:
    if not matn:
        return matn
    matn = KORSATKICH.sub(lambda m: f"{m.group(1)}$^{{{m.group(2)}}}$", matn)
    matn = BIRLIK.sub(lambda m: f"${m.group(1)}$ {m.group(2)}", matn)
    return matn


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    yozuv, korsatildi = [], 0
    for r in db.execute("SELECT id, latex_body, options_json FROM "
                        "question_bank_v2 WHERE status = 'qc_passed'"):
        y_matn = tuzat(r["latex_body"])
        y_var = tuzat(r["options_json"])
        if y_matn == r["latex_body"] and y_var == r["options_json"]:
            continue
        if korsatildi < 6:
            korsatildi += 1
            eski = (r["latex_body"] or "") + " | " + (r["options_json"] or "")
            yang = (y_matn or "") + " | " + (y_var or "")
            for a, b in zip(eski.split(), yang.split()):
                if a != b:
                    print(f"  {r['id']}: {a!r} -> {b!r}")
                    break
        yozuv.append((y_matn, y_var, r["id"]))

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
                   "options_json = ? WHERE id = ?", yozuv)
    db.commit()
    print("yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
