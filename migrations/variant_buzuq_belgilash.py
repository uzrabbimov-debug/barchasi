# -*- coding: utf-8 -*-
"""Variant matni buzuq saqlangan savollarni ekspert navbatiga qo'yadi.

NEGA: manbada variant harfi TAKRORLANGAN yoki TUSHIB QOLGAN bo'lsa
(`A) 13 B) 5 D) 14 D) 10` — C o'rniga D; yoki `A) 34,3. E) 34,0. С) 33,5.`
— B yo'q va kirill `С` bor), ajratuvchi ketma-ket A→B→C→D izlagani uchun
uzilishdan keyingi hamma narsa oldingi variantga yopishib qoladi.

Savol YO'QOLMAYDI — aynan shuning uchun xavfli: u `qc_passed` bo'lib toza
ko'rinadi, lekin javob harfini to'g'ri variantga bog'lab bo'lmaydi.
`mavzu-mex-a` buni `1.4 #19` da topdi.

Skript javobni yoki variantni O'ZGARTIRMAYDI — faqat belgilaydi.

    python migrations/variant_buzuq_belgilash.py           # ko'rsatadi
    python migrations/variant_buzuq_belgilash.py --yoz     # yozadi
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D          # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB = "variant_buzuq"


def yugur(yoz: bool) -> int:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    topildi = 0
    try:
        rows = conn.execute(
            "SELECT id, source_book, source_number, options_json, qc_notes,"
            "       needs_human_reason, status"
            "  FROM question_bank_v2"
            " WHERE subject_id = 4 AND options_json IS NOT NULL"
            "   AND options_json <> ''").fetchall()
        for r in rows:
            try:
                variantlar = json.loads(r["options_json"])
            except (TypeError, ValueError):
                continue
            if not isinstance(variantlar, dict):
                continue
            if not D.variant_shubhali(variantlar):
                continue
            # Allaqachon belgilangan bo'lsa qayta yozmaymiz.
            if SABAB in (r["needs_human_reason"] or ""):
                continue
            topildi += 1
            print(f"  {r['id']:>7}  {(r['source_book'] or '?')[:38]:<38} "
                  f"#{r['source_number']}")
            if yoz:
                sabab = "; ".join(
                    x for x in (r["needs_human_reason"], SABAB) if x)
                izoh = "; ".join(x for x in (
                    r["qc_notes"],
                    "variant ichida boshqa variant markeri qolgan — "
                    "manbada harf takrorlangan yoki tushib qolgan") if x)
                conn.execute(
                    "UPDATE question_bank_v2"
                    "   SET status = 'needs_human',"
                    "       needs_human_reason = ?,"
                    "       qc_notes = ?"
                    " WHERE id = ?", (sabab, izoh, r["id"]))
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nTopildi: {topildi}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
