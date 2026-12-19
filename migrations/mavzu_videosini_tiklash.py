# -*- coding: utf-8 -*-
"""Mavjud qisqa videolardan mavzu videosini yasash.

MUAMMO (03.09.2026 o'lchovi). Serverda 33 ta video yuklangan va
ularning HAMMASI Telegramda ochiladi — lekin o'quvchi deyarli
ko'rmaydi:

    mavzu videosi (kind='main')  : 0 / 170 mavzu
    qisqa video (kind='micro')   : 33 ta, 31 usul turiga biriktirilgan
    → tasodifiy savolda video chiqish ehtimoli: 1 %

Sabab: mavzu ekrani FAQAT `kind='main'` ni o'qiydi (`_get_main_lesson`),
qisqa video esa ikki shart birga bajarilgandagina chiqadi — o'quvchi
«Tushunmadim» bosishi VA savolning usuli o'sha videonikiga mos
kelishi.

QILINADIGAN ISH. Mavzu videosi yo'q, lekin qisqa videosi bor
mavzular uchun BIRINCHI qisqa video `kind='main'` sifatida ham
bog'lanadi. Shunda mavzu ochilganda o'quvchi darrov video ko'radi.

CHEKLOVI OCHIQ AYTILADI: qisqa video — bitta misolning yechimi,
mavzu darsi emas. Bu vaqtinchalik yechim; haqiqiy mavzu videosi
yozilgach uni almashtirish kerak. Shuning uchun sarlavhaga belgi
qo'yiladi va `--qaytar` bilan bir buyruqda olib tashlanadi.

Mavjud yozuvlar TEGILMAYDI — yangi qator qo'shiladi.

Ishlatish:
    python -m migrations.mavzu_videosini_tiklash            # quruq
    python -m migrations.mavzu_videosini_tiklash --apply
    python -m migrations.mavzu_videosini_tiklash --qaytar
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]

# Shu belgi bilan yaratilgan yozuvlarni keyin topib olamiz
BELGI = "[vaqtinchalik mavzu videosi]"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def _baza() -> Path:
    try:
        from bot.config import settings

        return Path(settings.DATABASE_URL.split("///")[-1])
    except Exception:
        return ILDIZ / "data" / "ai_ustoz.db"


def nishonlar(c: sqlite3.Connection) -> list[sqlite3.Row]:
    """Mavzu videosi yo'q, lekin qisqa videosi bor mavzular.

    Har mavzudan BITTA video olinadi — usul tartibida birinchisi,
    ya'ni mavzuning eng boshidagi misol turi. Bu o'quvchi uchun eng
    mantiqiy kirish nuqtasi.
    """
    c.row_factory = sqlite3.Row
    return c.execute("""
        SELECT l.topic_id, MIN(l.id) AS lesson_id, t.name_uz_lat AS mavzu
        FROM lessons l
        JOIN topics t ON t.id = l.topic_id
        WHERE l.kind = 'micro'
          AND l.is_published = 1
          AND l.tg_file_id IS NOT NULL AND l.tg_file_id != ''
          AND l.topic_id NOT IN (
              SELECT topic_id FROM lessons
              WHERE kind = 'main' AND is_published = 1)
        GROUP BY l.topic_id
        ORDER BY l.topic_id
    """).fetchall()


def bajar(yoz: bool = False, baza: Path | None = None) -> dict:
    c = sqlite3.connect(Path(baza) if baza else _baza())
    try:
        ro = nishonlar(c)
        hozir = datetime.utcnow().isoformat(sep=" ", timespec="seconds")
        for r in ro:
            manba = c.execute(
                "SELECT tg_file_id, duration_seconds, example_code "
                "FROM lessons WHERE id=?", (r["lesson_id"],)).fetchone()
            if yoz:
                c.execute(
                    "INSERT INTO lessons (topic_id, title, kind, tg_file_id, "
                    "duration_seconds, required_role, is_published, "
                    '"order", created_at) VALUES (?,?,?,?,?,?,?,?,?)',
                    (r["topic_id"],
                     f"{r['mavzu'][:150]} {BELGI}",
                     "main", manba["tg_file_id"], manba["duration_seconds"],
                     "free", 1, 0, hozir))
        if yoz:
            c.commit()
        main = c.execute("SELECT count(DISTINCT topic_id) FROM lessons "
                         "WHERE kind='main' AND is_published=1").fetchone()[0]
        return {"nishon": [dict(r) for r in ro], "mavzu_videoli": main}
    finally:
        c.close()


def qaytar(baza: Path | None = None) -> int:
    c = sqlite3.connect(Path(baza) if baza else _baza())
    try:
        n = c.execute("SELECT count(*) FROM lessons WHERE title LIKE ?",
                      (f"%{BELGI}%",)).fetchone()[0]
        c.execute("DELETE FROM lessons WHERE title LIKE ?", (f"%{BELGI}%",))
        c.commit()
    finally:
        c.close()
    print(f"{n} ta vaqtinchalik mavzu videosi olib tashlandi.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--qaytar", action="store_true")
    p.add_argument("--baza", default=None)
    a = p.parse_args()

    if a.qaytar:
        return qaytar(a.baza)

    n = bajar(yoz=a.apply, baza=a.baza)
    print("Yozildi" if a.apply else "Quruq yurish (yozilmadi)")
    print(f"  mavzu videosi yasaladi : {len(n['nishon'])} ta")
    for r in n["nishon"]:
        print(f"    mavzu {r['topic_id']}: {r['mavzu'][:44]}")
    print(f"  natijada videoli mavzu : {n['mavzu_videoli']} ta")
    if not a.apply and n["nishon"]:
        print("\nYozish uchun: --apply   ·   Bekor qilish: --qaytar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
