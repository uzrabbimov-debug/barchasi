# -*- coding: utf-8 -*-
"""Botdan o'chirilgan MATEMATIKA savollarini zaxiradan qaytaradi.

Nima bo'lgan (2026-08-22). Chizmaga tayangan savollar botdan olib
tashlanganda (`chizmali_savollarni_botdan_olish.py`) 482 qator
o'chirilgan edi; ulardan 301 tasi MATEMATIKA.

Foydalanuvchi qarori: matematikaga tegilmasin. Fizikaning 181 tasi
o'chirilgan holida qoladi.

Bu skript zaxirada bor, jonli bazada yo'q matematika qatorlarini
AYNAN o'sha `id` bilan qaytaradi (`id` `tests.source` orqali bankka
bog'lanmagan, lekin `test_attempts.test_id` unga ishora qiladi —
boshqa `id` bilan tiklash urinishlar tarixini buzardi).

Qaytargandan keyin `botdagi_latex_qoldigini_tozalash.py` qayta ishga
tushirilishi kerak: zaxira LaTeX qoldig'i tozalanishidan OLDIN olingan.

    python migrations/matematikani_tiklash.py         # ko'rsatadi
    python migrations/matematikani_tiklash.py --yoz   # tiklaydi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ZAXIRA = ILDIZ / "data" / "zaxira" / "ai_ustoz_fizika_eksport_oldidan_20260822.db"

FAN_ID = 1      # matematika


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    if not ZAXIRA.exists():
        print("XATO: zaxira topilmadi:", ZAXIRA)
        return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    db.execute("ATTACH DATABASE ? AS zax", (str(ZAXIRA),))

    yoq = db.execute(
        """SELECT z.* FROM zax.tests z
             JOIN zax.topics zt ON zt.id = z.topic_id
            WHERE zt.subject_id = ?
              AND NOT EXISTS (SELECT 1 FROM main.tests m WHERE m.id = z.id)
            ORDER BY z.id""", (FAN_ID,)).fetchall()

    print("Zaxirada bor, jonli bazada yo'q matematika savollari:", len(yoq))
    if not yoq:
        return 0
    for r in yoq[:3]:
        print("   id=%s [%s] %s"
              % (r["id"], r["source"], (r["question_text"] or "")[:70]))

    if not a.yoz:
        print("\nQURUQ YURISH — tiklash uchun: --yoz")
        return 0

    ustunlar = [d[0] for d in db.execute("SELECT * FROM main.tests LIMIT 0").description]
    zax_ustunlar = set(yoq[0].keys())
    umumiy = [u for u in ustunlar if u in zax_ustunlar]
    joylar = ",".join("?" for _ in umumiy)

    for r in yoq:
        db.execute(
            "INSERT OR IGNORE INTO main.tests (%s) VALUES (%s)"
            % (",".join('"%s"' % u for u in umumiy), joylar),
            tuple(r[u] for u in umumiy))
    db.commit()

    hozir = db.execute(
        "SELECT COUNT(*) FROM main.tests t JOIN main.topics tp"
        " ON tp.id = t.topic_id WHERE tp.subject_id = ?", (FAN_ID,)).fetchone()[0]
    print("\nTiklandi: %d qator. Matematika botda endi: %d" % (len(yoq), hozir))
    print("ESLATMA: `botdagi_latex_qoldigini_tozalash.py --yoz` ni qayta "
          "ishga tushiring — zaxira tozalashdan OLDIN olingan.")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
