# -*- coding: utf-8 -*-
"""ORALIQ TEST jadvallari va `tests.difficulty_level_5` ustuni.

    venv/Scripts/python.exe -m migrations.oraliq_va_daraja5 --quruq
    venv/Scripts/python.exe -m migrations.oraliq_va_daraja5

HOZIRCHA ISHGA TUSHIRILMAGAN. Bu migratsiya tayyor, lekin egasining
ruxsatisiz bajarilmadi: `data/ai_ustoz.db` ga hali yozilmagan, barcha
audit skriptlari uni faqat `mode=ro` bilan o'qigan.

QO'SHILADIGAN NARSA

1. `oraliq_testlar`, `oraliq_tarkib`, `oraliq_qamrov`,
   `oraliq_urinishlar`, `oraliq_javoblar` — `bot/models_oraliq.py`
   dagi modellardan. Faqat YANGI jadval, mavjudiga tegilmaydi.

2. `tests.difficulty_level_5` — INTEGER, NULL bo'lishi mumkin.

NEGA ALOHIDA USTUN, NEGA `difficulty` USTIGA YOZILMAYDI

`tests.difficulty` — FLOAT va IRT uslubidagi qiymat (loyihada
`-1.5` dan `2.0` gacha uchraydi). U o'quvchi javoblaridan hisoblanadi
va `rasch` moduli shu shkalaga tayanadi.

Manba va ekspert bergan «Juda oson / Oson / O'rta / Qiyin / Juda qiyin»
esa 1..5 ORDINAL shkala va u savol TUZILGANDA belgilanadi.

Bu ikkisi bir o'lchov EMAS. `difficulty` ni 1..5 bilan almashtirish:
  · Rasch hisobini buzadi (2.0 «juda qiyin» degani emas);
  · qaytarib bo'lmaydi — eski IRT qiymati yo'qoladi;
  · ikki manbani aralashtiradi: biri statistik, biri ekspert bahosi.

Shuning uchun ikkisi YONMA-YON saqlanadi. Hech qanday o'girish
formulasi yozilmaydi — u taxmin bo'lardi.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bot.config import settings          # noqa: E402

BELGI = "oraliq_va_daraja5_v1"

JADVALLAR = """
CREATE TABLE IF NOT EXISTS oraliq_testlar (
  id              INTEGER PRIMARY KEY,
  kod             VARCHAR(32) NOT NULL UNIQUE,
  sarlavha        VARCHAR(256) NOT NULL,
  subject_id      INTEGER NOT NULL,
  sinf            INTEGER,
  kitob           VARCHAR(64),
  mavzu_oraligi   VARCHAR(64) NOT NULL,
  savol_soni      INTEGER NOT NULL DEFAULT 0,
  vaqt_daqiqa     INTEGER,
  ball_har_savol  FLOAT NOT NULL DEFAULT 1.0,
  manba_fayl      VARCHAR(512) NOT NULL,
  muallif         VARCHAR(128),
  manba_izohi     TEXT,
  tasnif          VARCHAR(24) NOT NULL DEFAULT 'SOURCE_VERIFIED',
  expert_approved BOOLEAN NOT NULL DEFAULT 0,
  student_visible BOOLEAN NOT NULL DEFAULT 0,
  tasdiqlagan     INTEGER,
  tasdiq_vaqti    DATETIME,
  versiya         INTEGER NOT NULL DEFAULT 1,
  created_at      DATETIME NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS oraliq_tarkib (
  id        INTEGER PRIMARY KEY,
  oraliq_id INTEGER NOT NULL REFERENCES oraliq_testlar(id),
  tartib    INTEGER NOT NULL,
  test_id   INTEGER NOT NULL REFERENCES tests(id),
  ball      FLOAT NOT NULL DEFAULT 1.0,
  UNIQUE (oraliq_id, test_id)
);

CREATE TABLE IF NOT EXISTS oraliq_qamrov (
  id         INTEGER PRIMARY KEY,
  oraliq_id  INTEGER NOT NULL REFERENCES oraliq_testlar(id),
  topic_id   INTEGER REFERENCES topics(id),
  manba_kodi VARCHAR(16) NOT NULL,
  savol_soni INTEGER NOT NULL DEFAULT 0,
  boglanish  VARCHAR(16) NOT NULL DEFAULT 'DETERMINISTIK',
  UNIQUE (oraliq_id, manba_kodi)
);

CREATE TABLE IF NOT EXISTS oraliq_urinishlar (
  id           INTEGER PRIMARY KEY,
  oraliq_id    INTEGER NOT NULL REFERENCES oraliq_testlar(id),
  user_id      INTEGER NOT NULL REFERENCES users(id),
  boshlandi    DATETIME NOT NULL DEFAULT (datetime('now')),
  tugadi       DATETIME,
  yakunlandi   BOOLEAN NOT NULL DEFAULT 0,
  togri        INTEGER NOT NULL DEFAULT 0,
  xato         INTEGER NOT NULL DEFAULT 0,
  javobsiz     INTEGER NOT NULL DEFAULT 0,
  ball         FLOAT NOT NULL DEFAULT 0.0,
  mavzu_kesimi TEXT
);

CREATE TABLE IF NOT EXISTS oraliq_javoblar (
  id         INTEGER PRIMARY KEY,
  urinish_id INTEGER NOT NULL REFERENCES oraliq_urinishlar(id),
  tartib     INTEGER NOT NULL,
  test_id    INTEGER NOT NULL REFERENCES tests(id),
  javob      VARCHAR(8),
  togrimi    BOOLEAN NOT NULL DEFAULT 0,
  UNIQUE (urinish_id, tartib)
);

CREATE INDEX IF NOT EXISTS ix_oraliq_tarkib_oraliq
  ON oraliq_tarkib (oraliq_id);
CREATE INDEX IF NOT EXISTS ix_oraliq_tarkib_test
  ON oraliq_tarkib (test_id);
CREATE INDEX IF NOT EXISTS ix_oraliq_qamrov_mavzu
  ON oraliq_qamrov (topic_id);
CREATE INDEX IF NOT EXISTS ix_oraliq_urinish_user
  ON oraliq_urinishlar (user_id);
"""


def baza_yoli() -> Path:
    return Path(settings.DATABASE_URL.split("///")[-1])


def ustun_bormi(db: sqlite3.Connection, jadval: str, ustun: str) -> bool:
    return any(r[1] == ustun for r in db.execute(f"PRAGMA table_info({jadval})"))


def bajar(db: sqlite3.Connection) -> dict:
    """Qo'shilgan narsalarni qaytaradi. Ikkinchi marta hech nima qilmaydi."""
    bor = db.execute("SELECT value FROM app_settings WHERE key = ?",
                     (BELGI,)).fetchone()
    if bor:
        return {"holat": "allaqachon bajarilgan"}

    db.executescript(JADVALLAR)
    daraja = False
    if not ustun_bormi(db, "tests", "difficulty_level_5"):
        # NULL sukut ataylab: darajasi aniqlanmagan savol
        # UNCLASSIFIED bo'lib qoladi, 0 yoki 3 deb TAXMIN qilinmaydi.
        db.execute("ALTER TABLE tests ADD COLUMN difficulty_level_5 INTEGER")
        db.execute("CREATE INDEX IF NOT EXISTS ix_tests_daraja5"
                   " ON tests (difficulty_level_5)")
        daraja = True

    # `app_settings` ni ORM yaratgan bo'lsa, `updated_at` NOT NULL va
    # SQL DEFAULT i YO'Q — uni ANIQ yozmaslik migratsiyani jimgina
    # yiqitardi (`init_db` NOT NULL tuzog'i).
    db.execute("INSERT OR REPLACE INTO app_settings (key, value, updated_at)"
               " VALUES (?, datetime('now'), datetime('now'))", (BELGI,))
    db.commit()
    return {"holat": "bajarildi", "daraja_ustuni": daraja}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--quruq", action="store_true",
                   help="hech narsa yozmaydi, faqat nima bo'lishini aytadi")
    p.add_argument("--baza", default=None)
    a = p.parse_args(argv)

    yol = Path(a.baza) if a.baza else baza_yoli()
    if a.quruq:
        db = sqlite3.connect(f"file:{yol}?mode=ro", uri=True)
        bor = {r[0] for r in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        kerak = [t for t in ("oraliq_testlar", "oraliq_tarkib", "oraliq_qamrov",
                             "oraliq_urinishlar", "oraliq_javoblar")
                 if t not in bor]
        print(f"baza              : {yol}")
        print(f"qo'shiladigan jadval: {kerak or 'yo`q'}")
        print(f"difficulty_level_5 : "
              f"{'QO`SHILADI' if not ustun_bormi(db, 'tests', 'difficulty_level_5') else 'bor'}")
        print("QURUQ ISHLASH — hech narsa yozilmadi.")
        return 0

    db = sqlite3.connect(yol)
    natija = bajar(db)
    print(natija)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
