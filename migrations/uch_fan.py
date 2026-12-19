# -*- coding: utf-8 -*-
"""Botni uch fanga tayyorlaydi: matematika · fizika · tarix.

Nima qilinadi:
  1. Fizika faollashtiriladi (taksonomiyasi `seed_physics_full.py` bilan
     allaqachon ekilgan — 22 mavzu).
  2. Tarix fani qo'shiladi. Taksonomiyasi bo'sh: kontent alohida ish,
     bot esa bo'sh fanda ham buzilmasligi kerak.
  3. `math_sert` (id=3) fan tanlash ro'yxatidan yashiriladi.

     Nega ko'chirilmadi: uning 48 mavzusi yiriklashtirilgan boshqa
     taksonomiya (Arifmetika, Algebra, Geometriya...), matematikada esa
     213 ta batafsil mavzu bor va 20 786 savol o'shalarga bog'langan.
     Ko'chirilsa ikkita raqobatchi taksonomiya paydo bo'lardi.
     Yozuv o'chirilmaydi — `common.py` dagi sertifikat sotuv oqimi
     `code == "math_sert"` ga tayanadi va ishlab turaveradi.

Ishlatish:
    python migrations/uch_fan.py            # ko'rsatadi, o'zgartirmaydi
    python migrations/uch_fan.py --yoz      # o'zgartiradi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

TARIX = {
    "code": "history",
    "name_uz_lat": "Tarix",
    "name_uz_cyr": "Тарих (Миллий Сертификат)",
    "icon": "📜",
    "description": "O'zbekiston va jahon tarixi — Milliy Sertifikat",
    "order": 3,
}


def holat(db: sqlite3.Connection) -> None:
    print(f"{'id':<4}{'kod':<12}{'faol':<6}{'tartib':<8}{'mavzu':<7}{'savol':<7}nom")
    print("─" * 78)
    for r in db.execute("""
        SELECT s.id, s.code, s.is_active, s."order", s.name_uz_lat,
               (SELECT COUNT(*) FROM topics t WHERE t.subject_id = s.id) mavzu,
               (SELECT COUNT(*) FROM question_bank_v2 q
                JOIN topics t ON t.id = q.topic_id WHERE t.subject_id = s.id) savol
        FROM subjects s ORDER BY s."order" """):
        faol = "✅" if r[2] else "❌"
        print(f"{r[0]:<4}{r[1]:<12}{faol:<5}{r[3]:<8}{r[5]:<7}{r[6]:<7}{r[4]}")


def yoz(db: sqlite3.Connection) -> list[str]:
    qilingan = []

    # 1) Fizika — faollashtirish va tartibini 2 ga qo'yish
    fizika = db.execute("SELECT id, is_active FROM subjects WHERE code='physics'").fetchone()
    if fizika:
        if not fizika[1]:
            db.execute('UPDATE subjects SET is_active=1, "order"=2 WHERE id=?', (fizika[0],))
            qilingan.append(f"fizika (id={fizika[0]}) faollashtirildi, tartib=2")
        else:
            db.execute('UPDATE subjects SET "order"=2 WHERE id=?', (fizika[0],))
    else:
        qilingan.append("⚠️ fizika yozuvi topilmadi — seed_physics_full.py ishga tushiring")

    # 2) Tarix — bo'lmasa qo'shamiz
    bor = db.execute("SELECT id FROM subjects WHERE code=?", (TARIX["code"],)).fetchone()
    if bor:
        db.execute('UPDATE subjects SET is_active=1, "order"=? WHERE id=?',
                   (TARIX["order"], bor[0]))
        qilingan.append(f"tarix (id={bor[0]}) allaqachon bor — faollashtirildi")
    else:
        cur = db.execute(
            'INSERT INTO subjects (code, name_uz_lat, name_uz_cyr, icon, description,'
            ' "order", is_active, created_at) VALUES (?,?,?,?,?,?,1,datetime("now"))',
            (TARIX["code"], TARIX["name_uz_lat"], TARIX["name_uz_cyr"],
             TARIX["icon"], TARIX["description"], TARIX["order"]))
        qilingan.append(f"tarix qo'shildi (id={cur.lastrowid}) — mavzular hali yo'q")

    # 3) math_sert — ro'yxatdan yashirish (yozuv va sotuv oqimi qoladi)
    ms = db.execute("SELECT id, is_active FROM subjects WHERE code='math_sert'").fetchone()
    if ms and ms[1]:
        db.execute("UPDATE subjects SET is_active=0 WHERE id=?", (ms[0],))
        qilingan.append(f"math_sert (id={ms[0]}) ro'yxatdan yashirildi — sotuv oqimi ishlaydi")

    # 4) Yo'q qilingan fanni tanlab qo'ygan foydalanuvchilarni matematikaga qaytarish
    n = db.execute("""
        UPDATE users SET current_subject_id = 1
        WHERE current_subject_id NOT IN (SELECT id FROM subjects WHERE is_active=1)
           OR current_subject_id IS NULL""").rowcount
    if n:
        qilingan.append(f"{n} foydalanuvchi faol bo'lmagan fandan matematikaga qaytarildi")

    return qilingan


def main() -> int:
    p = argparse.ArgumentParser(description="Botni uch fanga tayyorlaydi")
    p.add_argument("--yoz", action="store_true", help="o'zgartirishlarni saqlaydi")
    a = p.parse_args()

    if not BAZA.exists():
        sys.exit(f"baza topilmadi: {BAZA}")

    db = sqlite3.connect(BAZA)
    print("── HOZIRGI HOLAT ──")
    holat(db)

    if not a.yoz:
        print("\n(sinov rejimi — hech narsa o'zgartirilmadi; saqlash uchun --yoz)")
        return 0

    print("\n── O'ZGARISHLAR ──")
    for satr in yoz(db):
        print(f"  • {satr}")
    db.commit()

    print("\n── YANGI HOLAT ──")
    holat(db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
