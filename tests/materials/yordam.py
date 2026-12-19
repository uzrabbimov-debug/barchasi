"""Fizika testlari uchun yordamchi.

Alohida modul — `conftest` nomi `tests/qbank/conftest.py` bilan to'qnashadi
(test papkalari paket emas, shuning uchun bare `conftest` importi ikkalasidan
qaysi biri `sys.path` da oldin bo'lsa o'shani oladi).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path


def ulan(yol: Path) -> sqlite3.Connection:
    db = sqlite3.connect(yol)
    db.row_factory = sqlite3.Row
    return db
