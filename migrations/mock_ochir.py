# -*- coding: utf-8 -*-
"""Keraksiz mock variantlarini o'chiradi (slug bo'yicha).

    python -m migrations.mock_ochir                 # ro'yxatdagilarni o'chiradi
    python -m migrations.mock_ochir --royxat        # faqat ko'rsatadi

Nega kerak. Import skripti faqat qo'shadi va yangilaydi — o'chirmaydi
(bu ataylab: eksportda yo'q degani «kerak emas» degani emas, admin
botda qo'lda yaratgan mock ham bo'lishi mumkin). Shuning uchun eskirgan
variantlar alohida, aniq ro'yxat bilan olib tashlanadi.

Urinishlar ham o'chadi: mock yo'q bo'lsa, uning natijasi ham ma'nosiz.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from bot.config import settings

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Loyihada faqat uchta jonli mock qoladi: matematika, fizika, tarix.
# Quyidagilar — quvur bilan yasalgan eski namunalar.
OCHIRILADI = [
    "ms-m-01-poydevor",
    "ms-m-02-choqqi",
    "ms-f-02-zirva",
]


def _baza() -> Path:
    url = settings.DATABASE_URL
    return Path(url.split("///")[-1]) if "///" in url else Path("data/ai_ustoz.db")


def main() -> None:
    db = sqlite3.connect(_baza())
    db.row_factory = sqlite3.Row

    bor = db.execute("SELECT id, slug, name FROM mock_tests ORDER BY id").fetchall()
    print("Bazadagi mocklar:")
    for r in bor:
        belgi = "🗑" if r["slug"] in OCHIRILADI else "  "
        print(f"  {belgi} id={r['id']:<3} {r['slug']:<24} {r['name']}")

    if "--royxat" in sys.argv:
        return

    ochirildi = 0
    for slug in OCHIRILADI:
        qator = db.execute("SELECT id FROM mock_tests WHERE slug = ?",
                           (slug,)).fetchone()
        if not qator:
            continue
        mock_id = qator["id"]

        urinishlar = [r["id"] for r in db.execute(
            "SELECT id FROM mock_attempts WHERE mock_id = ?", (mock_id,))]
        if urinishlar:
            belgilar = ",".join("?" * len(urinishlar))
            db.execute(f"DELETE FROM mock_answers WHERE attempt_id IN ({belgilar})",
                       urinishlar)
        db.execute("DELETE FROM mock_attempts WHERE mock_id = ?", (mock_id,))
        db.execute("DELETE FROM mock_test_items WHERE mock_id = ?", (mock_id,))
        db.execute("DELETE FROM mock_tests WHERE id = ?", (mock_id,))
        ochirildi += 1
        print(f"🗑 o'chirildi: {slug} (id={mock_id}, {len(urinishlar)} urinish)")

    db.commit()
    qolgan = db.execute("SELECT COUNT(*) FROM mock_tests").fetchone()[0]
    print(f"\n✅ {ochirildi} ta o'chirildi · bazada qoldi: {qolgan} ta mock")


if __name__ == "__main__":
    main()
