# -*- coding: utf-8 -*-
"""Mock variantlarini serverga olib o'tish uchun eksport (LOKALDA ishlatiladi).

    venv/Scripts/python.exe -m migrations.mock_export

→ `migrations/mock_export.json.gz` (bir necha o'n kilobayt)

Nega alohida. Serverdagi baza — jonli baza: foydalanuvchilar, urinishlar,
to'lovlar unda. Uni lokal `data/ai_ustoz.db` bilan almashtirish mumkin
emas. Shuning uchun faqat mock jadvallarining ikki satr to'plami
ko'chiriladi: `mock_tests` va `mock_test_items`. Savol bankasi (36 570
satr) kerak emas — botdagi savol matni variant `.md` faylidan o'qiladi.
"""
from __future__ import annotations

import gzip
import json
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):      # Windows konsoli cp1251 bo'lishi mumkin
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = Path("data/ai_ustoz.db")
CHIQISH = Path("migrations/mock_export.json.gz")

JADVALLAR = ("mock_tests", "mock_test_items")


def main() -> None:
    if not BAZA.exists():
        raise SystemExit(f"✗ Baza topilmadi: {BAZA}")

    db = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row

    malumot: dict[str, list[dict]] = {}
    for jadval in JADVALLAR:
        satrlar = [dict(r) for r in db.execute(f"SELECT * FROM {jadval}")]
        malumot[jadval] = satrlar
        print(f"  {jadval}: {len(satrlar)} satr")

    # Har mock uchun fayl yo'llari — import ularning borligini tekshiradi
    malumot["_fayllar"] = sorted({
        m["variant_path"] for m in malumot["mock_tests"] if m.get("variant_path")
    })

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(CHIQISH, "wt", encoding="utf-8") as f:
        json.dump(malumot, f, ensure_ascii=False)

    print(f"✅ {CHIQISH} ({CHIQISH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
