# -*- coding: utf-8 -*-
"""DTM 2019 rasmiy to'plami uchun ALOHIDA baza.

Manba: `mavzularboyicha/fizika/yangi/Fizika DTM 2019 Baza.pdf` (127 bet)
       + `KALIT-2019 FIZIKA.pdf` (javoblar kaliti)

Nega alohida baza: `ai_ustoz.db` ishlab turgan mahsulot bazasi. Yangi
manba to'liq tekshirilmaguncha unga aralashtirilmaydi. Tayyor bo'lgach
`--kochir` bilan asosiy bazaga o'tkaziladi.

Bu manbaning ustunligi:
  * DTM ning O'Z to'plami -- Milliy Sertifikat uchun eng nufuzli manba;
  * 4 variantli (A-D) -- formatga aynan mos (Innova 5 variantli edi);
  * har betda kolontitul mavzuni ko'rsatadi -- turkumlash aniq;
  * javoblar kaliti bor -- javoblarni tekshirish mumkin.

Matn qatlami YO'Q (skanerlangan), shuning uchun savollar bet
rasmlaridan ko'chiriladi.

    python tools/materials/dtm2019_baza.py --yasa
    python tools/materials/dtm2019_baza.py --holat
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fizika_dtm2019.db"
MANBA = (ILDIZ / "mavzularboyicha" / "fizika" / "yangi"
         / "Fizika DTM 2019 Baza.pdf")

# Kolontitullardan aniqlangan bo'lim chegaralari (bet raqamlari PDF
# bo'yicha, 1 dan boshlab). `tools/materials/sarlavha_yig.py` uslubida
# har betning yuqori chizig'i o'qib chiqilgan.
BOLIMLAR = [
    ("Kinematika", 6, 18, 267),
    ("Dinamika. Statika", 19, 30, 268),
    ("Mexanikada saqlanish qonunlari", 31, 38, 269),
    ("Mexanik tebranishlar va to'lqinlar", 39, 42, 271),
    ("Gidro va aero statika va dinamika", 43, 47, 270),
    ("MKN asoslari. Ideal gaz holat tenglamasi", 48, 54, 272),
    ("Suyuqliklar va qattiq jismlar", 55, 61, None),
    ("Termodinamika asoslari", 62, 71, None),
    ("Elektrostatika", 72, 79, None),
    ("O'zgarmas tok qonunlari", 80, 90, None),
    ("Turli muhitlarda elektr toki", 91, 95, None),
    ("Magnit maydon. Elektromagnit induksiya", 96, 102, None),
    ("Elektromagnit tebranishlar va to'lqinlar", 103, 106, None),
    ("Nisbiylik nazariyasi asoslari", 107, 112, None),
    ("Geometrik optika. To'lqin optikasi", 113, 118, None),
    ("Kvant fizikasi. Atom va yadro fizikasi", 119, 126, None),
]

SXEMA = """
CREATE TABLE IF NOT EXISTS bolimlar (
    id            INTEGER PRIMARY KEY,
    nom           TEXT NOT NULL UNIQUE,
    bet_bosh      INTEGER NOT NULL,
    bet_oxir      INTEGER NOT NULL,
    topic_id      INTEGER          -- ai_ustoz.db dagi mos mavzu (bo'lsa)
);

CREATE TABLE IF NOT EXISTS savollar (
    id            INTEGER PRIMARY KEY,
    bolim_id      INTEGER NOT NULL REFERENCES bolimlar(id),
    raqam         INTEGER NOT NULL,   -- kitobdagi savol raqami
    bet           INTEGER NOT NULL,   -- PDF beti
    matn          TEXT NOT NULL,      -- LaTeX shablonimizga o'girilgan savol
    variant_a     TEXT,
    variant_b     TEXT,
    variant_c     TEXT,
    variant_d     TEXT,
    kalit         TEXT,               -- KALIT faylidan: A/B/C/D
    yechim        TEXT,               -- qadam-baqadam yechim
    shakl         TEXT,               -- TikZ chizma (bo'lsa)
    method_type_id INTEGER,           -- ai_ustoz.db dagi usul turi
    holat         TEXT DEFAULT 'xom', -- xom | tekshirilgan | kochirilgan
    izoh          TEXT,
    UNIQUE (bolim_id, raqam)
);

CREATE INDEX IF NOT EXISTS ix_savollar_bolim ON savollar(bolim_id);
CREATE INDEX IF NOT EXISTS ix_savollar_holat ON savollar(holat);
"""


def yasa() -> None:
    BAZA.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(BAZA)
    db.executescript(SXEMA)
    for nom, bosh, oxir, tid in BOLIMLAR:
        db.execute(
            "INSERT OR IGNORE INTO bolimlar (nom, bet_bosh, bet_oxir, topic_id) "
            "VALUES (?, ?, ?, ?)", (nom, bosh, oxir, tid))
    db.commit()
    print(f"baza tayyor: {BAZA.relative_to(ILDIZ)}")
    print(f"bo'limlar: {len(BOLIMLAR)}")


def holat() -> None:
    if not BAZA.exists():
        print("baza hali yasalmagan -- `--yasa` ni yuriting")
        return
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    print(f"{'BO`LIM':<44}{'BET':>9}{'SAVOL':>7}{'KALIT':>7}{'YECHIM':>8}")
    print("-" * 76)
    jami = 0
    for b in db.execute("SELECT * FROM bolimlar ORDER BY bet_bosh"):
        n = db.execute("SELECT COUNT(*) FROM savollar WHERE bolim_id = ?",
                       (b["id"],)).fetchone()[0]
        k = db.execute("SELECT COUNT(*) FROM savollar WHERE bolim_id = ? "
                       "AND kalit IS NOT NULL", (b["id"],)).fetchone()[0]
        y = db.execute("SELECT COUNT(*) FROM savollar WHERE bolim_id = ? "
                       "AND yechim IS NOT NULL", (b["id"],)).fetchone()[0]
        jami += n
        bet = f"{b['bet_bosh']}-{b['bet_oxir']}"
        print(f"{b['nom'][:43]:<44}{bet:>9}{n:>7}{k:>7}{y:>8}")
    print("-" * 76)
    print(f"{'JAMI':<44}{'':>9}{jami:>7}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yasa", action="store_true", help="bazani yaratadi")
    p.add_argument("--holat", action="store_true", help="to'ldirilish hisoboti")
    a = p.parse_args()
    if a.yasa:
        yasa()
    if a.holat or not a.yasa:
        holat()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
