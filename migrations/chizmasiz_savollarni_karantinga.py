# -*- coding: utf-8 -*-
"""Chizmaga tayangan, lekin chizmasi yo'q savollarni karantinga oladi.

Nuqson (2026-08-22). `gates.CHIZMAGA_MUROJAAT` naqshi kengaytirilgandan
keyin 27 ta fizika savoli topildi: matnida <<rasmga qarang>>,
<<sxemaga ko'ra>>, <<Rasmda O markazidan...>> deyiladi, `latex_body` da
esa hech qanday chizma yo'q. Ular `status='qc_passed'` bo'lib turardi.

Nega jiddiy: bunday savolni o'quvchi YECHA OLMAYDI. Chizma bo'lmasa
savolda yetarli ma'lumot yo'q, javob esa tasodifiy tanlanadi.

Nega ilgari topilmagan: eski naqsh `-da`/`-dan` kelishiklariga qurilgan
edi (<<rasmda ... berilgan>>) va yo'nalish kelishigini (<<rasmga
qarang>>) ko'rmasdi.

Bu skript savolni O'CHIRMAYDI - `needs_human` ga tushiradi. Chizma
qo'shilgach savol qayta faollashtiriladi.

    python migrations/chizmasiz_savollarni_karantinga.py         # ko'rsatadi
    python migrations/chizmasiz_savollarni_karantinga.py --yoz   # karantin
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import gates as G  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

SABAB = ("chizma_kutilmoqda: savol matni chizmaga murojaat qiladi "
         "(<<rasmga qarang>>, <<sxemaga ko'ra>> va h.k.), lekin savolda "
         "chizma yo'q - chizmasiz yechib bo'lmaydi")


def nomzodlar(db: sqlite3.Connection, fan: int) -> list[sqlite3.Row]:
    natija = []
    for r in db.execute(
        "SELECT id, stem_text, latex_body, source_pdf, source_number"
        " FROM question_bank_v2 WHERE status='qc_passed' AND subject_id=?",
        (fan,)
    ):
        if G.CHIZMAGA_MUROJAAT.search(r["stem_text"] or "") and \
                not G.CHIZMA_BOR.search(r["latex_body"] or ""):
            natija.append(r)
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fan", type=int, default=4,
                   help="subject_id (standart: 4 - fizika)")
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    if a.fan in (1, 3):
        print("TO'XTATILDI: matematika korpusi muzlatilgan.")
        return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = nomzodlar(db, a.fan)
    print("Chizmaga tayanadigan, chizmasiz savollar: %d" % len(qatorlar))
    if not qatorlar:
        return 0

    for r in qatorlar[:5]:
        print("   id=%s [%s #%s] %s"
              % (r["id"], (r["source_pdf"] or "")[:28], r["source_number"],
                 (r["stem_text"] or "")[:60]))

    if not a.yoz:
        print("\nQURUQ YURISH — karantin uchun: --yoz")
        return 0

    for r in qatorlar:
        db.execute(
            "UPDATE question_bank_v2 SET status='needs_human',"
            " qc_visual='fail', needs_human_reason=? WHERE id=?",
            (SABAB, r["id"]))
    db.commit()
    print("\nKarantinga olindi: %d savol" % len(qatorlar))

    qolgan = len(nomzodlar(db, a.fan))
    print("Qolgan:", qolgan)
    db.close()
    return 1 if qolgan else 0


if __name__ == "__main__":
    sys.exit(main())
