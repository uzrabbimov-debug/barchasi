# -*- coding: utf-8 -*-
"""Allaqachon saqlangan savolni «javob nizosi» deb belgilaydi.

AVVAL QAYTA IMPORTNI SINANG. `find_duplicate` bir xil
`(source_pdf, source_page, source_number)` uchligini ATAYLAB chetlatadi,
shuning uchun o'sha faylni partiyaga `"kalitlar"` qo'shib qayta yugurtirish
idempotent: qator «takror» bo'lib tashlanmaydi, YANGILANADI. Ko'p holatda
shu yetarli va bu vosita kerak emas.

BU VOSITA faqat qayta import imkonsiz bo'lganda: manba fayli o'zgargan,
raqamlash siljigan yoki nizo bitta-ikkita savolda bo'lib butun faylni qayta
ishlash arzimaydi.

NEGA ALOHIDA VOSITA: agentlarga bazaga to'g'ridan-to'g'ri `UPDATE` yozish
taqiqlangan. Bu yerda o'zgarish TOR (faqat uchta ustun), izlanadigan
(`qc_notes` ga sabab yoziladi) va oldindan ko'rish rejimi bor.

Ishlatish:
    python tools/qbank/javob_nizosi.py nizolar.json          # ko'rsatadi
    python tools/qbank/javob_nizosi.py nizolar.json --yoz    # yozadi

JSON shakli:
    [{"source_book": "3.1. Elektr zaryadi. Kulon qonuni",
      "source_number": 21,
      "manba_javob": "C",
      "mustaqil_javob": "A",
      "izoh": "-2e va 11e tegizilgach har birida 4,5e; 20,25/22 < 1"}]
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

USTUNLAR = ("qc_answer", "needs_human_reason", "qc_notes")


def _qator(conn: sqlite3.Connection, yozuv: dict) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT id, source_book, source_number, qc_answer, needs_human_reason,"
        "       qc_notes, answer_key"
        "  FROM question_bank_v2"
        " WHERE source_book = ? AND source_number = ?",
        (yozuv["source_book"], yozuv["source_number"]),
    ).fetchall()


def belgila(nizolar: list[dict], yoz: bool) -> int:
    conn = sqlite3.connect(BAZA)
    conn.row_factory = sqlite3.Row
    xato = 0
    try:
        for n in nizolar:
            qatorlar = _qator(conn, n)
            if len(qatorlar) != 1:
                # Noaniqlikda HECH NARSA o'zgartirilmaydi: noto'g'ri qatorni
                # belgilash nizoni yashirishdan ham yomon.
                print(f"  ! {n['source_book']} #{n['source_number']}: "
                      f"{len(qatorlar)} qator topildi — o'tkazib yuborildi")
                xato += 1
                continue
            q = qatorlar[0]
            sabab = "javob nizosi"
            izoh = (f"manba kaliti={n['manba_javob']}, "
                    f"mustaqil yechim={n['mustaqil_javob']}; {n.get('izoh', '')}"
                    ).strip("; ")
            yangi_izoh = "; ".join(x for x in (q["qc_notes"], izoh) if x)
            print(f"  {q['id']:>7}  {n['source_book'][:34]:<34} "
                  f"#{n['source_number']:<3} {q['qc_answer']} -> fail")
            if yoz:
                conn.execute(
                    "UPDATE question_bank_v2"
                    "   SET qc_answer = 'fail',"
                    "       needs_human_reason = ?,"
                    "       qc_notes = ?"
                    " WHERE id = ?",
                    (sabab, yangi_izoh, q["id"]),
                )
        if yoz:
            conn.commit()
    finally:
        conn.close()
    return xato


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    nizolar = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    yoz = "--yoz" in argv
    rejim = "" if yoz else " (oldindan ko'rish)"
    print(f"{len(nizolar)} nizo{rejim}:")
    xato = belgila(nizolar, yoz)
    if not yoz:
        print("\nYozish uchun: --yoz")
    return 1 if xato else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
