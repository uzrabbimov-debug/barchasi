# -*- coding: utf-8 -*-
"""Fizika YANGI bazasi: `data/fzikayangibaza/fizika.db`.

Nega noldan: eski `ai_ustoz.db` dagi fizika savollari ommaviy import
nuqsonlariga to'la (chizmasi ko'chmagan savollar, ichki QC qaydlari,
buzuq yozuv, noto'g'ri turkumlangan misollar). Ularni tuzatishdan ko'ra
manbadan qayta o'qib, birma-bir tekshirib yozish ishonchliroq.

Prinsiplar:
  1. Har savol MANBA beti bilan bog'lanadi -- tekshirish mumkin bo'lsin.
  2. Javob KALIT bilan solishtiriladi; nomuvofiq savol `holat='shubha'`.
  3. Chizmaga tayanadigan savolning TikZ chizmasi bo'lishi SHART,
     aks holda `holat='chizmasiz'` -- hujjatga chiqmaydi.
  4. Yozuv standarti bir joyda: `yozuv.py` tekshiruvi.
  5. Hech bir savol darvozadan o'tmasdan `holat='tayyor'` bo'lmaydi.

    python tools/materials/yangibaza.py --yasa
    python tools/materials/yangibaza.py --holat
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PAPKA = ILDIZ / "data" / "fzikayangibaza"
BAZA = PAPKA / "fizika.db"

# Mavzular -- Milliy sertifikat fizika dasturi bo'yicha.
MAVZULAR = [
    (1, "Kinematika"),
    (2, "Dinamika. Nyuton qonunlari va kuchlar"),
    (3, "Saqlanish qonunlari"),
    (4, "Statika va gidro-aerostatika"),
    (5, "Mexanik tebranishlar va to'lqinlar"),
    (6, "Molekulyar-kinetik nazariya asoslari"),
    (7, "Ideal gaz qonunlari"),
    (8, "Termodinamika asoslari"),
    (9, "Issiqlik hodisalari va agregat holatlar"),
    (10, "Suyuqlik va qattiq jismlar xossalari"),
    (11, "Elektrostatika"),
    (12, "O'zgarmas tok qonunlari"),
    (13, "Turli muhitlarda elektr toki"),
    (14, "Magnit maydon. Elektromagnit induksiya"),
    (15, "Elektromagnit tebranishlar va to'lqinlar"),
    (16, "Nisbiylik nazariyasi asoslari"),
    (17, "Geometrik va to'lqin optikasi"),
    (18, "Kvant fizikasi. Atom va yadro fizikasi"),
]

SXEMA = """
PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS mavzular (
    id     INTEGER PRIMARY KEY,
    nom    TEXT NOT NULL UNIQUE
);

-- Qism mavzular: mavzu ichidagi bo'limlar (7-qism "Erkin tushish" kabi)
CREATE TABLE IF NOT EXISTS qismlar (
    id        INTEGER PRIMARY KEY,
    mavzu_id  INTEGER NOT NULL REFERENCES mavzular(id),
    tartib    INTEGER NOT NULL,
    nom       TEXT NOT NULL,
    UNIQUE (mavzu_id, tartib)
);

-- Usul turlari: qism ichidagi masala YECHISH USULI
CREATE TABLE IF NOT EXISTS usullar (
    id       INTEGER PRIMARY KEY,
    qism_id  INTEGER NOT NULL REFERENCES qismlar(id),
    nom      TEXT NOT NULL,
    formula  TEXT,
    UNIQUE (qism_id, nom)
);

-- Manbalar: qaysi kitob/PDF, qaysi bet
CREATE TABLE IF NOT EXISTS manbalar (
    id      INTEGER PRIMARY KEY,
    nom     TEXT NOT NULL UNIQUE,
    yol     TEXT NOT NULL,
    betlar  INTEGER,
    kalitli INTEGER DEFAULT 0,   -- javoblar kaliti bormi
    izoh    TEXT
);

CREATE TABLE IF NOT EXISTS savollar (
    id           INTEGER PRIMARY KEY,
    manba_id     INTEGER NOT NULL REFERENCES manbalar(id),
    manba_bet    INTEGER NOT NULL,
    manba_raqam  INTEGER,              -- kitobdagi savol raqami
    usul_id      INTEGER REFERENCES usullar(id),

    matn         TEXT NOT NULL,        -- LaTeX, loyiha yozuv standartida
    variant_a    TEXT NOT NULL,
    variant_b    TEXT NOT NULL,
    variant_c    TEXT NOT NULL,
    variant_d    TEXT NOT NULL,
    javob        TEXT NOT NULL CHECK (javob IN ('A','B','C','D')),
    kalit        TEXT,                 -- manba kitobidagi javob
    yechim       TEXT NOT NULL,        -- qadamlar, `\\n` bilan ajratilgan
    shakl        TEXT,                 -- TikZ kodi

    daraja       INTEGER DEFAULT 3,    -- 1 oson .. 5 qiyin
    chizma_shart INTEGER DEFAULT 0,    -- chizmasiz yechilmaydimi
    holat        TEXT DEFAULT 'xom',   -- xom|tayyor|shubha|chizmasiz|chetlangan
    darvoza      TEXT,                 -- oxirgi tekshiruv natijasi
    izoh         TEXT,
    yaratilgan   TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (manba_id, manba_bet, manba_raqam)
);

CREATE INDEX IF NOT EXISTS ix_savol_usul  ON savollar(usul_id);
CREATE INDEX IF NOT EXISTS ix_savol_holat ON savollar(holat);
CREATE INDEX IF NOT EXISTS ix_savol_manba ON savollar(manba_id, manba_bet);

-- Manba kitoblaridagi javoblar kaliti (savol yozilishidan OLDIN yuklanadi)
CREATE TABLE IF NOT EXISTS kalitlar (
    manba_id  INTEGER NOT NULL REFERENCES manbalar(id),
    bolim     TEXT NOT NULL,
    raqam     INTEGER NOT NULL,
    javob     TEXT NOT NULL CHECK (javob IN ('A','B','C','D')),
    PRIMARY KEY (manba_id, bolim, raqam)
);
"""


def yasa() -> None:
    PAPKA.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(BAZA)
    db.executescript(SXEMA)
    for i, nom in MAVZULAR:
        db.execute("INSERT OR IGNORE INTO mavzular (id, nom) VALUES (?, ?)",
                   (i, nom))
    db.commit()
    print(f"baza: {BAZA.relative_to(ILDIZ)}")
    print(f"mavzular: {len(MAVZULAR)}")


def holat() -> None:
    if not BAZA.exists():
        print("baza yo'q -- `--yasa`")
        return
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    jami = db.execute("SELECT COUNT(*) FROM savollar").fetchone()[0]
    print(f"jami savol: {jami}")
    if not jami:
        return
    print("\nholat bo'yicha:")
    for r in db.execute("SELECT holat, COUNT(*) n FROM savollar "
                        "GROUP BY holat ORDER BY n DESC"):
        print(f"  {r['n']:>6}  {r['holat']}")
    print("\nmavzular bo'yicha:")
    for r in db.execute("""
            SELECT m.nom, COUNT(s.id) n,
                   SUM(s.holat = 'tayyor') tayyor,
                   SUM(s.shakl IS NOT NULL) chizma
            FROM mavzular m
            LEFT JOIN qismlar q ON q.mavzu_id = m.id
            LEFT JOIN usullar u ON u.qism_id = q.id
            LEFT JOIN savollar s ON s.usul_id = u.id
            GROUP BY m.id HAVING n > 0 ORDER BY m.id"""):
        print(f"  {r['n']:>5} ({r['tayyor'] or 0} tayyor, "
              f"{r['chizma'] or 0} chizma)  {r['nom'][:46]}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yasa", action="store_true")
    p.add_argument("--holat", action="store_true")
    a = p.parse_args()
    if a.yasa:
        yasa()
    if a.holat or not a.yasa:
        holat()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
