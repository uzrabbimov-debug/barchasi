# -*- coding: utf-8 -*-
"""Tarixda AI yozgan nazariya matnlarini o'chirish.

NEGA. 05.09.2026 gacha nazariya matni bo'lmasa `bot/services/kontent/nazariya.py`
uni modeldan so'rab olardi va `topics.description` / `subtopics.description`
ga saqlardi. So'rov matematika uchun tuzilgani sababli tarix mavzusiga
formula to'qib berilgan. Serverdagi haqiqiy matnlar (o'lchandi):

    «K I R I S H» -> «Kirish matematikada biror ifodaning qiymatini topish
                      jarayonidir…»
    «lar. Xorazmshohlar davlati va uning yuksalishi» ->
                     «P = A x (1 + r)^n … F = m x a … 1-misol: Xorazmshohlar
                      davlatining boshlang'ich iqtisodiy quvvati A = 1000…»

API endi umuman chaqirilmaydi, lekin ALLAQACHON saqlangan matnlar bazada
qolib ketadi va o'quvchiga chiqaverar edi — shuning uchun ular o'chiriladi.
Tarix nazariyasi darslik varaqasidan keladi
(`data/nazariya_tex/mavzu-*.pdf`, `bot/services/kontent/nazariya_pdf.py`).

FAQAT TARIX. Matematika va fizikadagi matnlar tegilmaydi: ular o'sha
fanlar uchun yozilgan va tekshirilgan.

    python -m migrations.tarix_ai_nazariyani_tozala          # ko'rish
    python -m migrations.tarix_ai_nazariyani_tozala --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    db = sqlite3.connect(a.baza)
    mavzu = db.execute(
        "SELECT id, name_uz_lat, substr(description,1,70) FROM topics "
        "WHERE subject_id=? AND description IS NOT NULL "
        "AND length(trim(description))>0", (FAN_ID,)).fetchall()
    qism = db.execute(
        "SELECT s.id, s.name, substr(s.description,1,70) FROM subtopics s "
        "JOIN topics t ON t.id=s.topic_id WHERE t.subject_id=? "
        "AND s.description IS NOT NULL AND length(trim(s.description))>0",
        (FAN_ID,)).fetchall()

    print(f"Tozalanadi — mavzu: {len(mavzu)}, qism mavzu: {len(qism)}")
    for r in (mavzu + qism)[:8]:
        print(f"  {r[1][:44]:<44} | {' '.join(str(r[2]).split())[:60]}")

    if a.yoz:
        db.execute("UPDATE topics SET description=NULL WHERE subject_id=?",
                   (FAN_ID,))
        db.execute(
            "UPDATE subtopics SET description=NULL WHERE topic_id IN "
            "(SELECT id FROM topics WHERE subject_id=?)", (FAN_ID,))
        db.commit()
        print("Tozalandi.")
    else:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
