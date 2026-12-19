# -*- coding: utf-8 -*-
"""`tests.question_text` oxiridagi LaTeX tartib buyruqlarini tozalaydi.

Nuqson (2026-08-22, eksport paytida kiritilgan va o'sha kuni topilgan).
`bank_to_bot.savol_matni()` variantlar jadvalini `\\begin{tabular}` dan
boshlab kesardi, undan OLDINGI `\\par\\medskip\\noindent` esa qolardi:

    Qisqa tutashuv toki necha Amper?
    \\par\\medskip
    \\noindent

Foydalanuvchi savol oxirida xom LaTeX buyrug'ini ko'rardi. Matematika
korpusida bu ketma-ketlik yo'q (u yerda faqat `\\medskip`), shuning uchun
nuqson faqat fizika ko'chirilgandan keyin — 11 942 ta savolda — paydo
bo'ldi.

Ildiz `bank_to_bot.py` da tuzatildi (`BOSH_MEDSKIP` kengaytirildi). Bu
skript ALLAQACHON ko'chirilgan qatorlarni tozalaydi.

    python migrations/botdagi_latex_qoldigini_tozalash.py         # ko'rsatadi
    python migrations/botdagi_latex_qoldigini_tozalash.py --yoz   # tozalaydi

`\\[ ... \\]` formulalariga TEGILMAYDI — ular savolning mazmuni.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools"))

from bank_to_bot import BOSH_MEDSKIP  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def toza(matn: str) -> str:
    return BOSH_MEDSKIP.sub("", (matn or "").strip()).strip()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = db.execute(
        "SELECT id, question_text FROM tests"
        " WHERE question_text LIKE '%\\par%' ESCAPE '\\'"
        "    OR question_text LIKE '%\\noindent%' ESCAPE '\\'"
        "    OR question_text LIKE '%\\medskip%' ESCAPE '\\'").fetchall()

    ozgaradi = [(r["id"], r["question_text"], toza(r["question_text"]))
                for r in qatorlar]
    ozgaradi = [x for x in ozgaradi if x[1] != x[2]]

    print("Tekshirilgan qator: %d, tozalanadi: %d"
          % (len(qatorlar), len(ozgaradi)))
    if not ozgaradi:
        return 0

    for qid, eski, yangi in ozgaradi[:3]:
        print("\n  id=%s" % qid)
        print("    eski:  ...%s" % repr(eski[-60:]))
        print("    yangi: ...%s" % repr(yangi[-60:]))

    if not a.yoz:
        print("\nQURUQ YURISH — yozish uchun: --yoz")
        return 0

    for qid, _eski, yangi in ozgaradi:
        db.execute("UPDATE tests SET question_text=? WHERE id=?", (yangi, qid))
    db.commit()
    print("\nTozalandi: %d qator" % len(ozgaradi))

    qolgan = db.execute(
        "SELECT COUNT(*) FROM tests"
        " WHERE question_text LIKE '%\\par\\medskip%' ESCAPE '\\'").fetchone()[0]
    print("Qolgan `\\par\\medskip` bilan tugaydigan qator:", qolgan)
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
