# -*- coding: utf-8 -*-
"""`figure_kind='tikz'` bo'lib chizmasi yo'q qatorlarni to'g'rilaydi.

NEGA: `savol_matnini_tozalash.py` ning DASTLABKI versiyasi `latex_body` ni
matn va variantlardan qayta qurar edi va shu bilan TikZ chizmasini
YO'QOTARDI. Natijada qator `figure_kind='tikz'` bo'lib qoldi, chizma esa
yo'q — `tikz_bor` darvozasi buni to'g'ri ushladi.

Tozalash migratsiyasi tuzatildi (endi chizmani ajratib olib saqlaydi), bu
skript esa zarar ko'rgan qatorlarni izchil holatga qaytaradi: chizma
yo'qligi ochiq belgilanadi va savol chizma navbatiga qo'yiladi.

Javob, matn va variantlar O'ZGARTIRILMAYDI — faqat chizma holati.

    python migrations/figure_kind_tuzatish.py         # ko'rsatadi
    python migrations/figure_kind_tuzatish.py --yoz   # yozadi
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIZMA = re.compile(r"\\begin\{tikzpicture\}|\\shakl|\\includegraphics")
SABAB = "chizma_kutilmoqda"


def yugur(yoz: bool) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = 0
    try:
        rows = conn.execute(
            "SELECT id, source_book, source_number, latex_body,"
            "       needs_human_reason FROM question_bank_v2"
            " WHERE figure_kind = 'tikz'").fetchall()
        for r in rows:
            if CHIZMA.search(r["latex_body"] or ""):
                continue
            n += 1
            sabab = "; ".join(
                x for x in (r["needs_human_reason"], SABAB)
                if x and SABAB not in (r["needs_human_reason"] or ""))
            print(f"  {r['id']:>7}  {(r['source_book'] or '?')[:34]:<34} "
                  f"#{r['source_number']}")
            if yoz:
                conn.execute(
                    "UPDATE question_bank_v2"
                    "   SET figure_kind = 'none',"
                    "       status = 'needs_human',"
                    "       qc_visual = 'fail',"
                    "       needs_human_reason = ?"
                    " WHERE id = ?", (sabab or SABAB, r["id"]))
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nTuzatildi: {n}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
