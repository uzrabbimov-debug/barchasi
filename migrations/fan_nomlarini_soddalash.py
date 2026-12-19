# -*- coding: utf-8 -*-
"""Fan ro'yxatini bittadan qoldiradi: «Fizika (Milliy Sertifikat)» → «Fizika».

Nega. Butun bot Milliy Sertifikatga tayyorlaydi, ya'ni har fan nomiga
«(Milliy Sertifikat)» yozish hech narsa ajratmaydi — faqat tugmani uzaytiradi
va ro'yxatda ikkita fizika bordek taassurot beradi. Matematika esa haqiqatan
ikki marta yozilgan: `math` (faol) va `math_sert` (o'chirilgan, promokodli
baza). Foydalanuvchi ro'yxatda har fandan bittadan ko'rishi kerak.

`math_sert` o'chirilmaydi — unga bog'langan mavzu/savol/ruxsatlar bor.
Faqat `is_active=0` bo'lib qoladi (bugungi holati) va ro'yxatda ko'rinmaydi;
`common.py` uni faqat `code` bo'yicha maxsus sotuv oqimida ishlatadi.

`english` ham o'chirilgan holicha qoladi, lekin ro'yxatda «tez orada» deb
ko'rsatiladi (`bot/services/oquv/subject.py::kutilayotgan_fanlar`).

    venv/Scripts/python.exe migrations/fan_nomlarini_soddalash.py          # quruq
    venv/Scripts/python.exe migrations/fan_nomlarini_soddalash.py --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# code -> (name_uz_lat, name_uz_cyr, icon)
NOMLAR = {
    "math": ("Matematika", "Математика", "🧮"),
    "physics": ("Fizika", "Физика", "⚛️"),
    "history": ("Tarix", "Тарих", "📜"),
    "english": ("Ingliz tili", "Инглиз тили", "🇬🇧"),
    "math_sert": ("Matematika — darslik kursi", "Математика — дарслик", "📐"),
}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="o'zgarishni bazaga yozadi")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    conn = sqlite3.connect(yol)
    conn.row_factory = sqlite3.Row
    qatorlar = conn.execute(
        "select id, code, name_uz_lat, name_uz_cyr, icon from subjects"
    ).fetchall()

    ozgarish = []
    for r in qatorlar:
        kutilgan = NOMLAR.get(r["code"])
        if kutilgan is None:
            continue
        joriy = (r["name_uz_lat"], r["name_uz_cyr"], r["icon"])
        if joriy != kutilgan:
            ozgarish.append((r["id"], r["code"], joriy, kutilgan))

    if not ozgarish:
        print("o'zgardi: 0 — fan nomlari allaqachon sodda")
        conn.close()
        return 0

    for sid, code, eski, yangi in ozgarish:
        print(f"  {code} (id={sid}): {eski[0]!r} -> {yangi[0]!r}")

    if not a.yoz:
        print(f"\nquruq yugurish — {len(ozgarish)} qator o'zgaradi. Yozish: --yoz")
        conn.close()
        return 0

    conn.executemany(
        "update subjects set name_uz_lat=?, name_uz_cyr=?, icon=? where id=?",
        [(y[0], y[1], y[2], sid) for sid, _c, _e, y in ozgarish],
    )
    conn.commit()
    conn.close()
    print(f"\no'zgardi: {len(ozgarish)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
