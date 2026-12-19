# -*- coding: utf-8 -*-
"""`tests.source` uchun indeks — bankdan botga ko'chirishni tezlashtiradi.

Muammo. `tools/qbank/bank_to_bot.py` har bank qatori uchun shu shartni
tekshiradi:

    NOT EXISTS (SELECT 1 FROM tests x WHERE x.source = 'bank:' || q.id)

`tests.source` da indeks yo'q, shuning uchun har bank qatori uchun
butun `tests` jadvali skanlanadi: 13 800 x 18 700 = 258 million
solishtiruv. O'lchandi — so'rov 2 daqiqadan oshadi va ko'chirishning
o'zi undan ham uzoq davom etadi.

Indeks qo'shilgach tekshiruv har qator uchun bitta B-tree qidiruviga
aylanadi.

Nega xavfsiz: indeks ma'lumotni O'ZGARTIRMAYDI. Faqat o'qish tezligi
oshadi; yozishda kichik qo'shimcha yuk paydo bo'ladi (`tests` jadvaliga
yozish kamdan-kam — ko'chirish paytida va admin savol qo'shganda).

    python migrations/tests_source_indeks.py           # ko'rsatadi
    python migrations/tests_source_indeks.py --yoz     # yaratadi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

INDEKS = "idx_tests_source"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    bor = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='index' AND name=?",
        (INDEKS,)).fetchone()
    print("Indeks mavjudmi:", bool(bor))
    if bor:
        return 0
    if not a.yoz:
        print("QURUQ YURISH — yaratish uchun: --yoz")
        return 0

    t = time.time()
    db.execute("CREATE INDEX %s ON tests(source)" % INDEKS)
    db.commit()
    print("Indeks yaratildi: %.1f s" % (time.time() - t))

    t = time.time()
    n = db.execute(
        "SELECT COUNT(*) FROM question_bank_v2 q WHERE q.subject_id = 4"
        " AND NOT EXISTS (SELECT 1 FROM tests x WHERE x.source = 'bank:' || q.id)"
    ).fetchone()[0]
    print("Sinov so'rovi: %.1f s (natija %d)" % (time.time() - t, n))
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
