# -*- coding: utf-8 -*-
"""Bitta fanning savollarini bazadagi LaTeX'dan qayta render qiladi.

`store.py rerender` BUTUN bankni qayta render qiladi (35 000+ savol,
soatlab ish) va fan bo'yicha cheklab bo'lmaydi. Preambula faqat bitta
fan uchun o'zgarganda bu ortiqcha — va xavfli: matematika korpusi
muzlatilgan, unga tegmaslik kerak.

Bu vosita faqat berilgan fanni qayta render qiladi va render buzilsa
savolni `needs_human` ga tushiradi.

    python tools/qbank/qayta_render.py --fan 5          # ko'rsatadi
    python tools/qbank/qayta_render.py --fan 5 --yoz    # qayta render
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import subject  # noqa: E402
from render import render_question  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fan", type=int, required=True)
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    if a.fan in (1, 3) and a.yoz:
        print("TO'XTATILDI: matematika korpusi muzlatilgan.")
        return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = db.execute(
        "SELECT id, latex_body, image_path, status FROM question_bank_v2"
        " WHERE subject_id = ? AND image_path IS NOT NULL ORDER BY id",
        (a.fan,)).fetchall()
    print("Qayta render qilinadigan savollar: %d (fan %d)"
          % (len(qatorlar), a.fan))
    if not qatorlar or not a.yoz:
        if qatorlar:
            print("QURUQ YURISH — yozish uchun: --yoz")
        return 0

    kod = subject.fan(a.fan).code
    ok = buzuq = xato = 0
    for r in qatorlar:
        try:
            info = render_question(r["latex_body"], ILDIZ / r["image_path"],
                                   subject_code=kod)
            nuqson = []
            if info.get("overflow"):
                nuqson.append("matn chekkadan chiqdi")
            if info.get("too_tall"):
                nuqson.append("rasm juda baland")
            if nuqson:
                buzuq += 1
                print("  !!  id=%s — %s" % (r["id"], ", ".join(nuqson)))
            else:
                ok += 1
            db.execute(
                "UPDATE question_bank_v2 SET image_width=?, image_height=?"
                " WHERE id=?", (info.get("width"), info.get("height"), r["id"]))
            db.commit()
        except Exception as e:
            xato += 1
            print("  XATO id=%s: %s" % (r["id"], e))

    print("\nToza: %d, render nuqsoni: %d, xato: %d" % (ok, buzuq, xato))
    db.close()
    return 1 if xato else 0


if __name__ == "__main__":
    sys.exit(main())
