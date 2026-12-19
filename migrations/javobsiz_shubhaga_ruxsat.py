# -*- coding: utf-8 -*-
"""`javob` ustunini shubhali savollar uchun bo'sh qoldirishga ruxsat beradi.

Sabab. Ba'zi savolning to'g'ri javobini ANIQLAB BO'LMAYDI: manbada
shart to'liq emas yoki ikki variant ham tenglamani qanoatlantiradi
(masalan yupqa parda qalinligi $d = 200k$ nm da A va C ikkalasi ham
to'g'ri, «eng kichik» cheklovi yo'q). Bunday savolga javob TO'QIB
qo'yish -- render xatosi bermaydigan jim nuqson: baza to'g'ri
ko'rinadi, o'quvchi esa noto'g'ri javobni o'rganadi.

Eski sxema `javob TEXT NOT NULL` edi, shuning uchun agent «bilmayman»
deya olmasdi. Yangi sxema:

    javob bo'sh bo'lishi mumkin, LEKIN `holat='tayyor'` bo'lsa shart.

Ya'ni javobsiz savol hech qachon foydalanishga tayyor deb
belgilanmaydi -- hujjatga ham, testga ham chiqmaydi.

SQLite da CHECK ni o'zgartirish uchun jadvalni qayta qurish kerak.
Migratsiya zaxira oladi va ko'chirishdan keyin qator sonini
solishtiradi -- teng bo'lmasa hech narsa almashtirilmaydi.

    python migrations/javobsiz_shubhaga_ruxsat.py --quruq
    python migrations/javobsiz_shubhaga_ruxsat.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"

YANGI_SXEMA = """
CREATE TABLE savollar_yangi (
    id           INTEGER PRIMARY KEY,
    manba_id     INTEGER NOT NULL REFERENCES manbalar(id),
    manba_bet    INTEGER NOT NULL,
    manba_raqam  INTEGER,
    usul_id      INTEGER REFERENCES usullar(id),

    matn         TEXT NOT NULL,
    variant_a    TEXT NOT NULL,
    variant_b    TEXT NOT NULL,
    variant_c    TEXT NOT NULL,
    variant_d    TEXT NOT NULL,
    -- Javob bo'sh bo'lishi mumkin (to'g'risi aniqlanmagan savol),
    -- lekin `tayyor` savolda albatta bo'lishi shart.
    javob        TEXT CHECK (javob IS NULL OR javob IN ('A','B','C','D')),
    kalit        TEXT,
    yechim       TEXT NOT NULL,
    shakl        TEXT,

    daraja       INTEGER DEFAULT 3,
    chizma_shart INTEGER DEFAULT 0,
    holat        TEXT DEFAULT 'xom',
    darvoza      TEXT,
    izoh         TEXT,
    yaratilgan   TEXT DEFAULT CURRENT_TIMESTAMP,
    bolim        TEXT,
    qism_mavzu   TEXT,
    UNIQUE (manba_id, manba_bet, manba_raqam),
    CHECK (holat <> 'tayyor' OR javob IS NOT NULL)
)
"""


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    ustunlar = [r[1] for r in db.execute("PRAGMA table_info(savollar)")]
    eski_sql = db.execute("SELECT sql FROM sqlite_master "
                          "WHERE name='savollar'").fetchone()[0]
    if "javob IS NULL OR javob IN" in eski_sql:
        print("sxema allaqachon yangilangan")
        return 0

    oldin = db.execute("SELECT COUNT(*) FROM savollar").fetchone()[0]
    buzuq = db.execute("SELECT COUNT(*) FROM savollar "
                       "WHERE holat='tayyor' AND javob IS NULL").fetchone()[0]
    print(f"savollar: {oldin}, ustunlar: {len(ustunlar)}")
    if buzuq:
        print(f"TO'XTATILDI: {buzuq} savol `tayyor`, lekin javobi yo'q -- "
              f"yangi sxema bunga ruxsat bermaydi. Avval ularni tuzat.")
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")

    nomlar = ", ".join(ustunlar)
    db.executescript(YANGI_SXEMA)
    db.execute(f"INSERT INTO savollar_yangi ({nomlar}) "
               f"SELECT {nomlar} FROM savollar")
    keyin = db.execute("SELECT COUNT(*) FROM savollar_yangi").fetchone()[0]
    if keyin != oldin:
        db.rollback()
        print(f"TO'XTATILDI: ko'chirildi {keyin}, bo'lishi kerak {oldin}")
        return 1
    db.execute("DROP TABLE savollar")
    db.execute("ALTER TABLE savollar_yangi RENAME TO savollar")
    db.commit()
    print(f"{keyin} qator ko'chirildi, sxema yangilandi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
