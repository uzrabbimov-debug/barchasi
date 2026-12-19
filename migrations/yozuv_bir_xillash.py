# -*- coding: utf-8 -*-
"""Bankdagi yozuv nomuvofiqliklarini bir xillashtiradi.

Hammasining umumiy xossasi: xelatex XATO BERMAYDI, savol to'g'ri
teriladi -- faqat NOTO'G'RI KO'RINADI. Shuning uchun hech qanday
avtomatik tekshiruv ilgari ularni tutmagan.

1) `m/$s^{2}$` -- birlik harfi matematika ichida qolgan. LaTeX uni
   o'zgaruvchi deb kursiv qiladi: «m/s²» o'rniga «m/*s*²». To'g'risi
   `m/s$^{2}$`.

2) `$7{,}5$m` -- son bilan birlik yopishib qolgan: «7,5m».

3) `$II va III$` -- lotin so'zi matematika ichida. LaTeX matematik
   rejimda bo'shliqni TASHLAB YUBORADI: «IIvaIII» bo'lib chiqadi.

4) `ildiz($2$)` -- ildiz belgisi ASCII so'z bilan. To'g'risi
   `\sqrt{2}`.

5) Matn rejimidagi yalang'och `π` -- `$\pi$` bo'lishi kerak. Faqat
   `$` lardan TASHQARIDAGI bo'laklar tegiladi: matematika ichidagi
   `\pi` ga tegilsa buyruq buziladi.

Ataylab TEGILMAGAN: `sm`/`cm`, `km/soat`/`km/h`, `[rad/s]`/`(rad/s)`.
Bular ham nomuvofiq, lekin qaysi biri loyiha standarti ekani hujjatda
qayd etilmagan -- taxmin bilan 30 mingta savolni o'zgartirish xato
kiritish yo'li.

    python migrations/yozuv_bir_xillash.py --quruq
    python migrations/yozuv_bir_xillash.py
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

BIRLIK_ICHIDA = re.compile(r"\b(m|km|sm|cm|mm|rad|N|J)/\$s\^\{(\d)\}\$")
YOPISHGAN = re.compile(r"(\$-?\d+(?:\{,\}\d+)?\$)(m|km|sm|cm|mm|kg|s|N|J)\b")
LOTIN_ICHIDA = re.compile(r"\$((?:I{1,3}|IV|V)(?:\s+va\s+(?:I{1,3}|IV|V))+)\$")
# `(?<![a-z])` SHART: «kub ildiz» birikmasida `kubildiz(7)` bo'lib
# yozilgani bor -- chegara qo'yilmasa «kub$\sqrt{7}$» chiqib, KUB ildiz
# oddiy ildizga aylanardi. Ma'no o'zgaradi, LaTeX esa xato bermaydi.
ILDIZ_SOZ = re.compile(r"(?<![a-zA-Z])ildiz\s*\(\s*\$?(\d+)\$?\s*\)")


def tuzat(s: str) -> str:
    if not s:
        return s
    s = BIRLIK_ICHIDA.sub(lambda m: f"{m.group(1)}/s$^{{{m.group(2)}}}$", s)
    s = YOPISHGAN.sub(lambda m: f"{m.group(1)} {m.group(2)}", s)
    s = LOTIN_ICHIDA.sub(lambda m: m.group(1), s)
    s = ILDIZ_SOZ.sub(lambda m: f"$\\sqrt{{{m.group(1)}}}$", s)
    return s


# `options_json` TEGILMAYDI: u LaTeX emas, oddiy matn ma'lumot.
# Unga `$\sqrt{2}$` yozilsa kalit solishtiruvi buziladi.
USTUNLAR = ("latex_body", "answer_explanation")


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    yozuv, korsatildi = [], 0
    for r in db.execute("SELECT id, latex_body, options_json, "
                        "answer_explanation FROM question_bank_v2 "
                        "WHERE status = 'qc_passed'"):
        yangi = {u: tuzat(r[u]) for u in USTUNLAR}
        if all(yangi[u] == r[u] for u in USTUNLAR):
            continue
        if korsatildi < 8:
            for u in USTUNLAR:
                if yangi[u] != r[u]:
                    for a, b in zip((r[u] or "").split(), yangi[u].split()):
                        if a != b:
                            print(f"  {r['id']} {u}: {a!r} -> {b!r}")
                            break
                    break
            korsatildi += 1
        yozuv.append(tuple(yangi[u] for u in USTUNLAR) + (r["id"],))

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
