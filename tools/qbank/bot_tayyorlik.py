# -*- coding: utf-8 -*-
"""Har fan botda ISHLAYDIMI — rejim-rejim tekshiruv (faqat o'qish).

Nega kerak. `bot_darvoza.py` bank bilan bot orasidagi bo'shliqni
o'lchaydi, lekin «savol botda bor» degani «foydalanuvchi uni ko'ra
oladi» degani emas. Bot rejimlari qo'shimcha shartlar qo'yadi:

    mavzu testi    — mavzuda `is_published` savol bo'lishi kerak
    mock test      — joriy fandan kamida 10 ta savol (MOCK_TEST_SIZE)
    xatolar        — foydalanuvchi tarixiga bog'liq (bu yerda o'lchanmaydi)
    tahlil         — mavzu bo'yicha urinishlar kerak

2026-08-22 da aynan shu farq sezilmay qolgan edi: fizika bankida
11 882 `qc_passed` savol bor edi, `tests` jadvalida esa 29 ta — mock
test 10 ta savol topa olmasdi va foydalanuvchi «Yetarlicha test yo'q»
xabarini olardi.

    python tools/qbank/bot_tayyorlik.py
    python tools/qbank/bot_tayyorlik.py --qatiy   # faol fan tayyor emas -> exit 1
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

MOCK_TEST_SIZE = 10       # bot/handlers/mock/mock_test.py bilan bir xil


def fan_holati(db: sqlite3.Connection) -> list[dict]:
    natija = []
    for s in db.execute(
        'SELECT id, code, name_uz_lat, is_active FROM subjects ORDER BY "order"'
    ).fetchall():
        sid = s[0]
        mavzu = db.execute(
            "SELECT COUNT(*) FROM topics WHERE subject_id=?", (sid,)).fetchone()[0]
        savol = db.execute(
            "SELECT COUNT(*) FROM tests t JOIN topics tp ON tp.id=t.topic_id"
            " WHERE tp.subject_id=?", (sid,)).fetchone()[0]
        chop = db.execute(
            "SELECT COUNT(*) FROM tests t JOIN topics tp ON tp.id=t.topic_id"
            " WHERE tp.subject_id=? AND t.is_published=1", (sid,)).fetchone()[0]
        mavzuli = db.execute(
            "SELECT COUNT(*) FROM (SELECT tp.id FROM topics tp"
            "  JOIN tests t ON t.topic_id=tp.id AND t.is_published=1"
            " WHERE tp.subject_id=? GROUP BY tp.id)", (sid,)).fetchone()[0]
        bank = db.execute(
            "SELECT COUNT(*) FROM question_bank_v2 q JOIN topics tp"
            " ON tp.id=q.topic_id WHERE tp.subject_id=?", (sid,)).fetchone()[0]
        natija.append({
            "id": sid, "kod": s[1], "nom": s[2], "faol": bool(s[3]),
            "mavzu": mavzu, "savol": savol, "chop": chop,
            "mavzuli": mavzuli, "bank": bank,
        })
    return natija


def baho(f: dict) -> list[str]:
    """Fan uchun ishlamaydigan rejimlar ro'yxati."""
    muammo = []
    if f["mavzu"] == 0:
        muammo.append("mavzu yo'q — fan menyusi bo'sh")
    if f["chop"] == 0:
        muammo.append("chop etilgan savol yo'q — mavzu testi ishlamaydi")
    elif f["chop"] < MOCK_TEST_SIZE:
        muammo.append("mock test ishlamaydi (%d < %d savol)"
                      % (f["chop"], MOCK_TEST_SIZE))
    if f["mavzu"] and f["mavzuli"] < f["mavzu"]:
        muammo.append("%d mavzuda savol yo'q (%d dan)"
                      % (f["mavzu"] - f["mavzuli"], f["mavzu"]))
    if f["bank"] and f["savol"] == 0:
        muammo.append("bankda %d savol bor, lekin botda yo'q" % f["bank"])
    return muammo


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--qatiy", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    fanlar = fan_holati(db)

    print("%-12s %-5s %6s %8s %8s %10s %8s"
          % ("FAN", "FAOL", "MAVZU", "BANKDA", "BOTDA", "CHOP ET.", "SAVOLLI"))
    print("-" * 64)
    for f in fanlar:
        print("%-12s %-5s %6d %8d %8d %10d %8d"
              % (f["kod"], "ha" if f["faol"] else "yo'q", f["mavzu"],
                 f["bank"], f["savol"], f["chop"], f["mavzuli"]))

    xato = False
    for f in fanlar:
        muammo = baho(f)
        if not muammo:
            continue
        belgi = "MUAMMO" if f["faol"] else "eslatma"
        print("\n%s — %s (%s):" % (f["nom"], belgi,
                                   "faol" if f["faol"] else "o'chirilgan"))
        for m in muammo:
            print("   - %s" % m)
        # Faol fan ishlamasa — bu foydalanuvchi ko'radigan nuqson.
        if f["faol"]:
            xato = True

    if not xato:
        print("\nBarcha faol fanlar botda ishlaydi.")
    db.close()
    return 1 if (xato and a.qatiy) else 0


if __name__ == "__main__":
    sys.exit(main())
