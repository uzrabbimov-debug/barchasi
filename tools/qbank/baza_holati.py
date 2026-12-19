# -*- coding: utf-8 -*-
"""Lokal bazaning holatini bir qarashda ko'rsatadi.

Hajm, `PRAGMA integrity_check` va asosiy jadvallardagi qatorlar soni.
08.09.2026 dagi voqeadan keyin yozildi: baza sog'ligini tekshirishning
bir qatorli usuli kerak bo'ldi.

    python tools/qbank/baza_holati.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

JADVALLAR = ("subjects", "topics", "subtopics", "method_types",
             "questions", "users")


def main() -> int:
    if not BAZA.exists():
        print("Baza fayli yo'q: %s" % BAZA)
        return 1
    print("Fayl: %s" % BAZA)
    print("Hajm: %d bayt" % BAZA.stat().st_size)
    con = sqlite3.connect(BAZA)
    print("integrity_check: %s"
          % con.execute("PRAGMA integrity_check").fetchone()[0])
    bor = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    print("jadvallar soni: %d" % len(bor))
    for jadval in JADVALLAR:
        if jadval not in bor:
            print("  %-14s YO'Q" % jadval)
            continue
        son = con.execute("SELECT COUNT(*) FROM %s" % jadval).fetchone()[0]
        print("  %-14s %d" % (jadval, son))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
