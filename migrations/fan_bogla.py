# -*- coding: utf-8 -*-
"""Savol bankasidagi fan bog'lanishini mavzudan tiklaydi (idempotent).

    venv/Scripts/python.exe -m migrations.fan_bogla          # ko'rsatadi
    venv/Scripts/python.exe -m migrations.fan_bogla --yoz    # yozadi

Muammo. `question_bank_v2.subject_id` ba'zi savollarda bo'sh qolgan
(import bosqichida to'ldirilmagan). Mavzu esa hammasida bor, mavzuning
fani ham ma'lum — ya'ni fan aniq, faqat savolga yozilmagan.

Nega muhim. Fan bo'yicha tanlash va hisobot aynan shu ustunga tayanadi:
bo'sh bo'lsa savol o'quvchiga umuman chiqmaydi va inventarda «yo'q» bo'lib
ko'rinadi, aslida bazada yotgan bo'lsa ham.

Xavfsizlik: faqat `subject_id` BO'SH bo'lgan qatorlar to'ldiriladi.
Mavjud qiymat ustiga yozilmaydi — mavzusi bilan ziddiyati bo'lsa,
skript uni ogohlantirish sifatida ko'rsatadi, lekin o'zgartirmaydi.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _baza() -> Path:
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true",
                   help="o'zgarishni bazaga yozadi (aks holda faqat ko'rsatadi)")
    a = p.parse_args()

    yol = _baza()
    if not yol.exists():
        print(f"  ! Baza topilmadi: {yol} — o'tkazildi")
        return

    db = sqlite3.connect(yol)
    db.row_factory = sqlite3.Row

    # Savol bankasi jadvali bo'lmagan serverda bu migratsiyaning ishi
    # yo'q. Ilgari u shu yerda `no such table` bilan yiqilib, har
    # yangilanishda ekranga qo'rqinchli traceback chiqarardi.
    bormi = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        ("question_bank_v2",)).fetchone()
    if not bormi:
        print("  ! question_bank_v2 jadvali yo'q — o'tkazildi")
        return

    bosh = db.execute("""
        SELECT s.name_uz_lat AS fan, COUNT(*) AS soni
        FROM question_bank_v2 q
        JOIN topics t ON t.id = q.topic_id
        JOIN subjects s ON s.id = t.subject_id
        WHERE q.subject_id IS NULL
        GROUP BY 1""").fetchall()

    ziddiyat = db.execute("""
        SELECT COUNT(*) FROM question_bank_v2 q
        JOIN topics t ON t.id = q.topic_id
        WHERE q.subject_id IS NOT NULL AND q.subject_id != t.subject_id
    """).fetchone()[0]

    yetim = db.execute("""
        SELECT COUNT(*) FROM question_bank_v2 q
        LEFT JOIN topics t ON t.id = q.topic_id
        WHERE q.subject_id IS NULL AND t.id IS NULL""").fetchone()[0]

    if not bosh:
        print("✅ Fan bog'lanishi to'liq — to'ldiriladigan savol yo'q")
    for r in bosh:
        print(f"  · {r['fan']}: {r['soni']} ta savolga fan yoziladi")
    if yetim:
        print(f"  ⚠️ {yetim} ta savolning mavzusi ham yo'q — qo'lda ko'rish kerak")
    if ziddiyat:
        print(f"  ⚠️ {ziddiyat} ta savolda fan mavzuning fanidan boshqa "
              "(tegilmadi)")

    if not a.yoz:
        if bosh:
            print("\nYozish uchun: --yoz")
        return

    kursor = db.execute("""
        UPDATE question_bank_v2
        SET subject_id = (SELECT t.subject_id FROM topics t
                          WHERE t.id = question_bank_v2.topic_id)
        WHERE subject_id IS NULL
          AND topic_id IN (SELECT id FROM topics)""")
    db.commit()
    print(f"\n✅ {kursor.rowcount} ta savolga fan yozildi")


if __name__ == "__main__":
    main()
