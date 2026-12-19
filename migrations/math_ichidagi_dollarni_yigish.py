# -*- coding: utf-8 -*-
"""MATH ICHIGA qo'yilgan ortiqcha `$` larni yig'ishtiradi.

MENING XATOM. `korsatkichni_tiklash.py` ko'rsatkichni `$^{2}$` shaklida
qo'ydi. Matn rejimida bu to'g'ri, lekin ifoda ALLAQACHON math ichida
bo'lsa:

    $8 N, 30 m/s2$   ->   $8 N, 30 m/s$^{2}$$

birinchi `$` matematikani ERTA yopadi, `^{2}` esa matn rejimida qoladi
va xelatex «Missing $ inserted» beradi.

TUZATISH. Matn `$` bo'yicha holat mashinasi bilan o'qiladi (`\\$`
hisobga olinmaydi). Math ICHIDA turganda `$...$` ochilsa, u ortiqcha:
ichki `$` juftligi olib tashlanadi.

Shu naqsh yunon migratsiyasining `$\\rho_{2}$` kabi almashtirishlariga
ham tegishli -- ular ham math ichiga tushgan bo'lishi mumkin.

    venv/Scripts/python.exe migrations/math_ichidagi_dollarni_yigish.py --quruq
    venv/Scripts/python.exe migrations/math_ichidagi_dollarni_yigish.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN = 4

# FAQAT aynan `$^{2}$` / `$_{0}$` shakli. Kengroq naqsh xavfli:
# `$25$\% ortadi ... $` da ham «`$` ... `$`» bor, lekin birinchi `$`
# HAQIQATAN matematikani yopadi -- uni olib tashlash matnni buzadi.
ICHKI = re.compile(r"\$(\^\{\d{1,2}\}|_\{\w{1,6}\})\$")


def tuzat(matn: str) -> tuple[str, int]:
    """Math ichidagi `$...$` juftliklarini ochadi."""
    if not matn or "$" not in matn:
        return matn, 0
    chiq, i, ichida, soni = [], 0, False, 0
    while i < len(matn):
        c = matn[i]
        if c == "\\" and i + 1 < len(matn):
            chiq.append(matn[i:i + 2])
            i += 2
            continue
        if c == "$":
            if ichida:
                # Math ichidamiz. Bu `$` yopishi kerakmi, yoki
                # ortiqcha guruhning boshimi?
                m = ICHKI.match(matn, i)
                if m:
                    # `$^{2}$` -- ortiqcha. Ichini `$` siz yozamiz.
                    chiq.append(m.group(1))
                    soni += 1
                    i = m.end()
                    continue
                ichida = False
            else:
                ichida = True
            chiq.append(c)
            i += 1
            continue
        chiq.append(c)
        i += 1
    return "".join(chiq), soni


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozuv, jami = [], 0
    for r in db.execute(
            "SELECT q.id, q.latex_body FROM question_bank_v2 q "
            "JOIN method_types m ON m.id=q.method_type_id "
            "JOIN topics t ON t.id=m.topic_id "
            "WHERE t.subject_id=? AND q.status='qc_passed'", (FAN,)):
        yangi, n = tuzat(r["latex_body"])
        if n:
            jami += n
            yozuv.append((r["id"], yangi))
            if len(yozuv) <= 14:
                # O'zgargan joy: eski va yangi matn qayerdan ayrilgani.
                eski = r["latex_body"]
                k = next((i for i in range(min(len(eski), len(yangi)))
                          if eski[i] != yangi[i]), 0)
                print("  %6d eski: ...%s..." % (r["id"],
                                                eski[max(0, k - 42):k + 20]
                                                .replace("\n", " ")))
                print("         yangi: ...%s..." % yangi[max(0, k - 42):k + 18]
                      .replace("\n", " "))
    print("\n%d savol, %d guruh" % (len(yozuv), jami))
    if quruq or not yozuv:
        if quruq:
            print("quruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, matn in yozuv:
        db.execute("UPDATE question_bank_v2 SET latex_body=? WHERE id=?",
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
