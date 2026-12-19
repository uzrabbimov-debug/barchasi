# -*- coding: utf-8 -*-
"""Chizmaga tayangan, ammo chizmasi yo'q savollarni navbatga qo'yadi.

NEGA: PDF korpusida rasm SAHIFA darajasida turadi, shuning uchun
`pdf_extract` `rasm_bor` ni har doim `False` qiladi va importdagi
`chizma_kutilmoqda` belgisi umuman ishga tushmaydi. Natijada
«Rasmda atom energetik sathlarining diagrammasi berilgan…» kabi savol
chizmasiz `qc_passed` bo'lib bankka kirardi — o'quvchi uni yecha olmaydi.
Foydalanuvchi 2026-08-14 da shundaylardan uchtasini ko'rsatdi.

Skript javobni yoki matnni O'ZGARTIRMAYDI — chizma qo'shilishi kerakligini
belgilaydi. Chizma TikZ da chizilgach savol o'z-o'zidan navbatdan chiqadi.

    python migrations/chizmasiz_savollarni_belgilash.py         # ko'rsatadi
    python migrations/chizmasiz_savollarni_belgilash.py --yoz   # yozadi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

from gates import CHIZMA_BOR, CHIZMAGA_MUROJAAT   # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB = "chizma_kutilmoqda"


def yugur(yoz: bool) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    yangi = sabab_tuzatildi = 0
    try:
        rows = conn.execute(
            "SELECT id, stem_text, latex_body, status, needs_human_reason,"
            "       source_book, source_number"
            "  FROM question_bank_v2 WHERE subject_id = 4").fetchall()
        for r in rows:
            if not CHIZMAGA_MUROJAAT.search(r["stem_text"] or ""):
                continue
            if CHIZMA_BOR.search(r["latex_body"] or ""):
                continue
            if SABAB in (r["needs_human_reason"] or ""):
                continue
            sabab = "; ".join(x for x in (r["needs_human_reason"], SABAB) if x)
            if r["status"] == "qc_passed":
                yangi += 1
                belgi = "BANKDAN CHIQARILADI"
            else:
                sabab_tuzatildi += 1
                belgi = "sabab qo'shildi"
            print(f"  {r['id']:>7}  {(r['source_book'] or '?')[:24]:<24} "
                  f"#{str(r['source_number']):<3} {belgi}")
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
    print(f"\nBankdan chiqarildi: {yangi}, sababi tuzatildi: {sabab_tuzatildi}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
