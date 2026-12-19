# -*- coding: utf-8 -*-
"""Tanishuvdagi fan ro'yxatini beshtaga keltiradi.

Nega. Birinchi kirishdagi ekranda o'quvchi beshta fan ko'rishi kerak:

    ➗ Matematika · ⚡ Fizika · 🏛 Tarix · 🧬 Biologiya · 📝 Ona tili

Bazada esa nomlar «Fizika (Milliy Sertifikat)» ko'rinishida edi (butun
bot Milliy Sertifikatga tayyorlaydi — bu qo'shimcha hech narsani
ajratmaydi, faqat tugmani uzaytiradi), «Ona tili» esa umuman yo'q edi.

Biologiya va Ona tilida savol bazasi hali yo'q, shuning uchun ular
`is_active=0` bo'lib qoladi va ro'yxatda «🔜 tez orada» deb ko'rinadi
(`bot/services/oquv/subject.py::KUTILAYOTGAN_KODLAR`). Baza tayyor
bo'lgach shu skript emas, oddiy `is_active=1` yetadi.

`english`, `chemistry`, `math_sert` tegilmaydi — ular ro'yxatdan
chiqdi, lekin ma'lumotlari joyida turadi.

    venv/Scripts/python.exe migrations/tanishuv_fanlari.py          # quruq
    venv/Scripts/python.exe migrations/tanishuv_fanlari.py --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# code -> (name_uz_lat, name_uz_cyr, icon, is_active, order)
FANLAR = {
    "math":     ("Matematika", "Математика", "➗", 1, 1),
    "physics":  ("Fizika", "Физика", "⚡", 1, 4),
    "history":  ("Tarix", "Тарих", "🏛", 1, 5),
    "biology":  ("Biologiya", "Биология", "🧬", 0, 7),
    "ona_tili": ("Ona tili", "Она тили", "📝", 0, 8),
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
    mavjud = {
        r["code"]: r
        for r in conn.execute(
            'select id, code, name_uz_lat, name_uz_cyr, icon, is_active, "order" '
            "from subjects"
        )
    }

    yangilash, qoshish = [], []
    for code, kutilgan in FANLAR.items():
        r = mavjud.get(code)
        if r is None:
            qoshish.append((code, kutilgan))
            continue
        joriy = (r["name_uz_lat"], r["name_uz_cyr"], r["icon"],
                 r["is_active"], r["order"])
        if joriy != kutilgan:
            yangilash.append((r["id"], code, joriy, kutilgan))

    for _sid, code, eski, yangi in yangilash:
        print(f"  o'zgaradi  {code}: {eski[2]} {eski[0]!r} -> {yangi[2]} {yangi[0]!r}")
    for code, yangi in qoshish:
        print(f"  qo'shiladi {code}: {yangi[2]} {yangi[0]!r}")

    if not (yangilash or qoshish):
        print("o'zgarish yo'q — fan ro'yxati allaqachon joyida")
        conn.close()
        return 0

    if not a.yoz:
        print(f"\nquruq yugurish — {len(yangilash)} o'zgaradi, "
              f"{len(qoshish)} qo'shiladi. Yozish: --yoz")
        conn.close()
        return 0

    conn.executemany(
        'update subjects set name_uz_lat=?, name_uz_cyr=?, icon=?, '
        'is_active=?, "order"=? where id=?',
        [(y[0], y[1], y[2], y[3], y[4], sid) for sid, _c, _e, y in yangilash],
    )
    conn.executemany(
        'insert into subjects (code, name_uz_lat, name_uz_cyr, icon, '
        'is_active, "order", created_at) '
        "values (?, ?, ?, ?, ?, ?, datetime('now'))",
        [(code, y[0], y[1], y[2], y[3], y[4]) for code, y in qoshish],
    )
    conn.commit()
    conn.close()
    print(f"\no'zgardi: {len(yangilash)}, qo'shildi: {len(qoshish)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
