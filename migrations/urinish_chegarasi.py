# -*- coding: utf-8 -*-
"""Mavjud mocklarga «bir marta urinish» chegarasini qo'yadi.

    venv/Scripts/python.exe -m migrations.urinish_chegarasi

Modeldagi `max_attempts` sukuti 0 (cheksiz) dan 1 ga o'zgardi, lekin
sukut faqat YANGI qatorlarga tegadi. Bazadagi eski mocklar 0 bo'lib
qolaveradi va o'quvchi ularni istagancha qayta ishlayveradi.

BIR MARTALIK. Skript `app_settings` ga belgi qo'yadi va ikkinchi
marta hech nima qilmaydi. Nega shunday: bu migratsiya har yangilanishda
ishga tushadi (`full_update.sh`), belgi bo'lmasa esa admin ataylab
«cheksiz» qilib qo'ygan mockni har deploy 1 ga qaytarib turardi.
"""
from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bot.config import settings          # noqa: E402

BELGI = "mock_urinish_chegarasi_1"


def baza_yoli() -> Path:
    return Path(settings.DATABASE_URL.split("///")[-1])


def bajar(db: sqlite3.Connection) -> int:
    """1 ga o'zgartirilgan mocklar sonini qaytaradi (-1 = allaqachon bajarilgan)."""
    bor = db.execute(
        "SELECT value FROM app_settings WHERE key = ?", (BELGI,)
    ).fetchone()
    if bor:
        return -1

    kursor = db.execute(
        "UPDATE mock_tests SET max_attempts = 1 WHERE max_attempts = 0")
    soni = kursor.rowcount
    db.execute(
        "INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)",
        (BELGI, datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
         datetime.utcnow().isoformat(sep=" ", timespec="seconds")))
    db.commit()
    return soni


def main() -> None:
    db = sqlite3.connect(baza_yoli())
    try:
        soni = bajar(db)
        if soni < 0:
            print("Urinish chegarasi: allaqachon qo'yilgan — o'tkazildi")
        else:
            print(f"Urinish chegarasi: {soni} ta mock 1 marta qilib belgilandi")
        for slug, n in db.execute(
                "SELECT slug, max_attempts FROM mock_tests ORDER BY id"):
            print(f"  {slug:26} urinish: {n or 'cheksiz'}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
