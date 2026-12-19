# -*- coding: utf-8 -*-
"""Yetishmayotgan fanlarni `subjects` jadvaliga qo'shadi.

    python -m migrations.fanlar_qosh

Nega kerak. Mock kaliti har qanday fan uchun kiritilishi mumkin, lekin
fan bazada bo'lmasa admin uni tanlay olmaydi. Serverdagi baza eskiroq —
unda fizika va tarix qatorlari yo'q.

⚠️ Yangi fanlar **nofaol** (`is_active = 0`) qilib qo'shiladi.
Sabab: faol fan o'quvchining «Fan almashtirish» ro'yxatida paydo bo'ladi,
lekin unda mavzu ham, video ham yo'q — o'quvchi bo'sh bo'limga tushadi.
Mock esa nofaol fanda ham to'liq ishlaydi: admin uni tanlaydi, o'quvchi
kod bilan kiradi.

Fanni butunlay ochish kerak bo'lsa (mavzular tayyor bo'lgach):

    UPDATE subjects SET is_active = 1 WHERE code = 'history';
"""
from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from bot.config import settings

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# (id, code, lotin nomi, kirill nomi, belgi, tartib)
FANLAR = [
    (2, "english", "Ingliz tili", "Инглиз тили", "🇬🇧", 2),
    (3, "math_sert", "Matematika — darslik kursi", "Математика", "📐", 3),
    (4, "physics", "Fizika", "Физика", "⚛️", 4),
    (5, "history", "Tarix", "Тарих", "📜", 5),
    (6, "chemistry", "Kimyo", "Кимё", "🧪", 6),
    (7, "biology", "Biologiya", "Биология", "🧬", 7),
]


def _baza_yoli() -> Path:
    url = settings.DATABASE_URL
    return Path(url.split("///")[-1]) if "///" in url else Path("data/ai_ustoz.db")


def main() -> None:
    baza = _baza_yoli()
    if not baza.exists():
        raise SystemExit(f"✗ Baza topilmadi: {baza}")

    db = sqlite3.connect(baza)
    ustunlar = [r[1] for r in db.execute("PRAGMA table_info(subjects)")]
    if not ustunlar:
        raise SystemExit("✗ `subjects` jadvali yo'q")

    bor_kodlar = {r[0] for r in db.execute("SELECT code FROM subjects")}
    hozir = datetime.utcnow().isoformat(sep=" ", timespec="seconds")
    qoshildi = 0

    for fan_id, kod, lotin, kirill, belgi, tartib in FANLAR:
        if kod in bor_kodlar:
            continue
        # id band bo'lsa avtomatik beriladi — mavjud fan ustiga yozilmasin
        band = db.execute("SELECT 1 FROM subjects WHERE id = ?", (fan_id,)).fetchone()
        maydonlar = ["code", "name_uz_lat", "name_uz_cyr", "icon", '"order"', "is_active"]
        qiymatlar = [kod, lotin, kirill, belgi, tartib, 0]
        if not band:
            maydonlar.insert(0, "id")
            qiymatlar.insert(0, fan_id)
        # `created_at` NOT NULL bo'lishi mumkin va standart qiymati yo'q —
        # jadvalda bor bo'lsa, o'zimiz to'ldiramiz.
        if "created_at" in ustunlar:
            maydonlar.append("created_at")
            qiymatlar.append(hozir)

        db.execute(
            f"INSERT INTO subjects ({','.join(maydonlar)}) "
            f"VALUES ({','.join('?' * len(qiymatlar))})", qiymatlar)
        qoshildi += 1

    db.commit()
    print(f"▶ Fanlar: {qoshildi} ta qo'shildi (nofaol holatda)")
    for r in db.execute('SELECT id, code, name_uz_lat, is_active FROM subjects ORDER BY "order"'):
        print(f"  {'🟢' if r[3] else '⚪️'} {r[0]}. {r[2]}")
    print("\nMock uchun fan faol bo'lishi SHART EMAS — admin uni baribir tanlaydi.")


if __name__ == "__main__":
    main()
