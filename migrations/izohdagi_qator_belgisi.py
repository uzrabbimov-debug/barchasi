# -*- coding: utf-8 -*-
"""Yechim izohidagi MATN ko'rinishidagi `\\n` ni haqiqiy qatorga aylantiradi.

MUAMMO. Izohda qator ajratkichi sifatida ikki belgili `\\n` yozilgan:

    ... 3 A o'tadi:\\nRx = 12/3 = 4 Om.

Import paytida qator belgisi qochirilgan holda saqlanib qolgan. LaTeX
uchun `\\n` -- NOMA'LUM BUYRUQ: hujjat kesilgan holda yasaladi
(«Undefined control sequence»), 91-bo'lim yechimlarida 40 ta xato.

TUZOQ. `latex_body` da ham `\\n` uchraydi, lekin u yerda u TikZ
O'ZGARUVCHISI: `\\foreach \\x/\\n in {0/A, 7/C}`. Unga tegilsa chizma
buziladi. Shuning uchun faqat `answer_explanation` tuzatiladi va
TikZ bo'lgan izohlar chetlanadi.

    venv/Scripts/python.exe migrations/izohdagi_qator_belgisi.py --quruq
    venv/Scripts/python.exe migrations/izohdagi_qator_belgisi.py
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

# `\n` -- backslash va `n`. KICHIK harf ergashsa, bu haqiqiy buyruq
# bo'lishi mumkin (`\nu`, `\ne`, `\node`) -- tegilmaydi. Katta harf
# yoki raqam ergashsa esa aniq qator belgisi: `\nQarshiliklar`,
# `\n1)`. Izoh oddiy MATN, unda katta harfdan boshlanadigan LaTeX
# buyrug'i yo'q.
QATOR = re.compile(r"\\n(?![a-z])")


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozuv, chetlangan = [], []
    for r in db.execute(
            "SELECT q.id, q.answer_explanation FROM question_bank_v2 q "
            "JOIN method_types m ON m.id=q.method_type_id "
            "JOIN topics t ON t.id=m.topic_id "
            "WHERE t.subject_id=? AND q.status='qc_passed'", (FAN,)):
        izoh = r["answer_explanation"] or ""
        if not QATOR.search(izoh):
            continue
        if "foreach" in izoh or "tikzpicture" in izoh:
            chetlangan.append(r["id"])
            continue
        yozuv.append((r["id"], QATOR.sub("\n", izoh)))

    for sid, matn in yozuv[:8]:
        k = matn.find("\n")
        print("  %6d ...%s..." % (sid, matn[max(0, k - 40):k + 30]
                                  .replace("\n", "⏎")))
    if chetlangan:
        print("\nTikZ bor -- tegilmadi:", chetlangan)
    print("\n%d savol" % len(yozuv))
    if quruq or not yozuv:
        if quruq:
            print("quruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, matn in yozuv:
        db.execute("UPDATE question_bank_v2 SET answer_explanation=? "
                   "WHERE id=?", (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
