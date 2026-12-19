# -*- coding: utf-8 -*-
"""Shablondan to'qilgan savollarni bankdan chiqaradi.

Bankda `source_book`/`source_pdf` si «Muallif - Excel kanonik shabloni
asosida» bo'lgan yozuvlar bor. Ular HAQIQIY MANBADAN EMAS: misol turi
nomidan kelib chiqib yozilgan. Loyiha qoidasi qat'iy -- savol faqat
manbadan olinadi, to'qilmaydi.

Nega bu shunchaki «uslub» masalasi emas. 09-qism bosma nusxasida
mutaxassis qo'lda belgilagan xatolarning HAMMASI shu yozuvlarga tushdi:
  * variantlar ma'nosiz chiqqan (`coshah =`, `sin2 hah =`, `hh =`);
  * qism-mavzuga begona tushuncha kirgan (kinematika bo'limida impuls,
    kinetik energiya) -- mutaxassis ularga «olib tashlash kerak» deb
    yozgan;
  * savol matni chala qolgan.
Ular `qc_passed` bo'lgani uchun generatordagi sifat filtrlaridan
o'tib ketardi: nuqson SHAKLDA emas, MAZMUNDA edi.

Savol O'CHIRILMAYDI -- `status` `toqima` ga o'tadi. Keyin haqiqiy
manba topilsa, o'sha turga yangi savol qo'yiladi.

    python migrations/toqilgan_savollarni_chiqarish.py --quruq
    python migrations/toqilgan_savollarni_chiqarish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

SHART = ("(LOWER(COALESCE(source_book, '')) LIKE '%muallif%' OR "
         " LOWER(COALESCE(source_pdf, '')) LIKE '%muallif%')")


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    n = db.execute(f"SELECT COUNT(*) FROM question_bank_v2 "
                   f"WHERE status = 'qc_passed' AND {SHART}").fetchone()[0]
    print(f"chiqariladigan to'qima savol: {n}")

    # Qaysi fanlar zararlanganini ko'rsatamiz -- matematikada ham
    # bo'lishi mumkin, u yerda ham bir xil qoida amal qiladi.
    for r in db.execute(
            f"SELECT COALESCE(subject_id, 0) AS fan, COUNT(*) AS n "
            f"FROM question_bank_v2 WHERE status = 'qc_passed' AND {SHART} "
            "GROUP BY 1 ORDER BY 2 DESC"):
        print(f"   fan {r['fan']}: {r['n']}")

    # Qaysi qism-mavzular butunlay bo'shab qolishini ogohlantiramiz
    bosh = db.execute(f"""
        SELECT m.subtopic_id AS s, COUNT(*) AS n FROM question_bank_v2 q
        JOIN method_types m ON m.id = q.method_type_id
        WHERE q.status = 'qc_passed' AND {SHART}
          AND m.subtopic_id NOT IN (
              SELECT m2.subtopic_id FROM question_bank_v2 q2
              JOIN method_types m2 ON m2.id = q2.method_type_id
              WHERE q2.status = 'qc_passed' AND NOT {SHART})
        GROUP BY 1""").fetchall()
    if bosh:
        print(f"\nDIQQAT -- savolsiz qoladigan qism-mavzu: {len(bosh)}")
        for r in bosh[:10]:
            print(f"   subtopic {r['s']}: {r['n']} ta to'qima edi")

    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not n:
        return 0

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"\nzaxira: {zaxira.name}")
    db.execute(
        f"UPDATE question_bank_v2 SET status = 'toqima', "
        f"qc_notes = COALESCE(qc_notes || ' | ', '') || "
        f"'Shablondan to''qilgan -- haqiqiy manba yo''q' "
        f"WHERE status = 'qc_passed' AND {SHART}")
    db.commit()
    print(f"{n} savol chiqarildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
