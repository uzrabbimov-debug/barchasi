# -*- coding: utf-8 -*-
"""Matni o'qilmaydigan savollarni ekspert navbatiga qo'yadi.

NEGA: ba'zi PDF larda shrift xaritasi buzuq va PyMuPDF `�` yoki Word
xususiy sohasi glifini qaytaradi. `normalize()` ma'lum xaritalarni
tuzatadi, hammasini emas. Natijada savol shu ko'rinishda bankka kirardi:

    v1 = 10 m/s va v2 = 20 km/min   ->   ?1 = 10 ?/????2 = 20 ??/ ???

Render xatosi bo'lmagani uchun savol `qc_passed` bo'lib TOZA ko'rinardi —
nuqson faqat matnni o'qiganda seziladi (`tg-12` topdi).

Matn TUZATILMAYDI (tiklab bo'lmaydi) — savol navbatga qo'yiladi.

    python migrations/buzuq_belgili_savollar.py         # ko'rsatadi
    python migrations/buzuq_belgili_savollar.py --yoz   # yozadi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

from gates import BUZUQ_BELGI        # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB = "matn_buzuq"


def yugur(yoz: bool) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = 0
    try:
        rows = conn.execute(
            "SELECT id, source_book, source_number, stem_text, options_json,"
            "       status, needs_human_reason FROM question_bank_v2").fetchall()
        for r in rows:
            matn = f"{r['stem_text'] or ''} {r['options_json'] or ''}"
            if not BUZUQ_BELGI.search(matn):
                continue
            if SABAB in (r["needs_human_reason"] or ""):
                continue
            n += 1
            sabab = "; ".join(x for x in (r["needs_human_reason"], SABAB) if x)
            print(f"  {r['id']:>7}  {(r['source_book'] or '?')[:32]:<32} "
                  f"#{r['source_number']}  ({r['status']})")
            if yoz:
                conn.execute(
                    "UPDATE question_bank_v2"
                    "   SET status = 'needs_human',"
                    "       qc_visual = 'fail',"
                    "       needs_human_reason = ?"
                    " WHERE id = ?", (sabab, r["id"]))
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nNavbatga qo'yildi: {n}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
