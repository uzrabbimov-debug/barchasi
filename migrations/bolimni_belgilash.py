# -*- coding: utf-8 -*-
"""Har bir savolga `bolim` ustunini yozadi.

Ilgari hujjat generatori savollarni FAQAT bet oralig'i bilan tanlar
edi. Bu xato manbai: kitobda bir varaqda oldingi bo'lim tugab,
keyingisi boshlanadi (masalan 80-betda elektrostatikaning 58-savoli
va o'zgarmas tokning 1-savoli birga turibdi). Natijada
elektrostatika hujjatiga 71 savol, o'zgarmas tokka 85 savol tushgan
-- ikkalasi ham noto'g'ri.

Chegara varag'idagi savol qaysi bo'limga tegishli ekani savol
raqamiga qarab hal qilinadi: oldingi bo'limning OXIRGI raqamlariga
yaqin bo'lsa -- oldingisiniki, aks holda keyingisiniki.

Tekshiruv: har bo'lim savol raqamlari to'plami roppa-rosa
{1..N} bo'lishi shart. Bo'lmasa migratsiya YOZMAYDI.

    python migrations/bolimni_belgilash.py --quruq
    python migrations/bolimni_belgilash.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"

# (tartib, kalit, sarlavha, bosh_bet, oxir_bet, kitobdagi savollar soni)
# Betlar -- PDF varaq indeksi (bosma bet raqamidan 1 ga kichik).
# Chegara varaqlari ataylab ikki bo'limda ham ko'rsatilgan.
BOLIMLAR = [
    (1, "kinematika", "1. Kinematika", 6, 19, 100),
    (2, "dinamika", "2. Dinamika. Statika", 19, 31, 84),
    (3, "saqlanish", "3. Mexanikada saqlanish qonunlari", 31, 38, 59),
    (4, "tebranishlar", "4. Mexanik tebranishlar va to'lqinlar", 39, 42, 40),
    (5, "gidrostatika", "5. Gidro va aero statika va dinamika", 43, 47, 43),
    # MKN da kitobda 54 savol bor (ilgari 50 deb yozilgani xato edi):
    # PDF ning 55-varag'ida 51--54 savollar turibdi, keyin darhol
    # «Suyuqliklar va qattiq jismlar» sarlavhasi va uning 1-savoli.
    (6, "mkn", "6. MKN asoslari. Ideal gaz holat tenglamasi", 48, 56, 54),
    (7, "suyuqlik", "7. Suyuqliklar va qattiq jismlar", 55, 61, 50),
    (8, "termodinamika", "8. Termodinamika asoslari", 62, 71, 71),
    (9, "elektrostatika", "9. Elektrostatika", 72, 80, 58),
    (10, "ozgarmas_tok", "10. O'zgarmas tok qonunlari", 80, 90, 87),
    (11, "muhitlarda_tok", "11. Turli muhitlarda elektr toki", 91, 95, 34),
    (12, "magnit", "12. Magnit maydon. Elektromagnit induksiya", 96, 103, 49),
    (13, "em_tebranish", "13. Elektromagnit tebranishlar va to'lqinlar",
     103, 106, 34),
    (14, "nisbiylik", "14. Nisbiylik nazariyasi asoslari", 107, 112, 51),
    (15, "optika", "15. Geometrik optika. To'lqin optikasi", 113, 118, 47),
    (16, "kvant", "16. Kvant fizikasi. Atom va yadro fizikasi", 119, 126, 77),
]


def bolimni_top(bet: int, raqam: int) -> str | None:
    """Savol qaysi bo'limga tegishli."""
    nomzod = [b for b in BOLIMLAR
              if b[3] <= bet <= b[4] and raqam <= b[5]]
    if len(nomzod) <= 1:
        return nomzod[0][1] if nomzod else None
    # Chegara varag'i: oldingi bo'limning oxirgi savollari shu yerda
    # tugaydi, keyingisi 1-savoldan boshlanadi.
    oldingi, keyingi = nomzod[0], nomzod[1]
    return oldingi[1] if raqam > oldingi[5] - 12 else keyingi[1]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    # FAQAT DTM 2019 kitobining qatorlari. Boshqa manbalardan kelgan
    # savollarda kitob bo'limi tushunchasi yo'q -- ular `bolim` siz,
    # to'g'ridan-to'g'ri `qism_mavzu` bilan yashaydi.
    rows = db.execute(
        "SELECT s.id, s.manba_bet, s.manba_raqam FROM savollar s "
        "JOIN manbalar m ON m.id = s.manba_id WHERE m.nom = 'DTM 2019' "
        "ORDER BY s.manba_bet, s.manba_raqam").fetchall()
    tayin: dict[str, set[int]] = {b[1]: set() for b in BOLIMLAR}
    yozuv, yetim = [], []
    for r in rows:
        b = bolimni_top(r["manba_bet"], r["manba_raqam"])
        if b is None:
            yetim.append(r)
            continue
        if r["manba_raqam"] in tayin[b]:
            yetim.append(r)          # dublikat -- avval tozalanishi kerak
            continue
        tayin[b].add(r["manba_raqam"])
        yozuv.append((b, r["id"]))

    print(f"{'BO`LIM':<18}{'BOR':>5}{'KITOB':>7}   YETISHMAYDI")
    xato = bool(yetim)
    for _, kalit, _, _, _, n in BOLIMLAR:
        bor = tayin[kalit]
        yoq = sorted(set(range(1, n + 1)) - bor)
        ortiq = sorted(bor - set(range(1, n + 1)))
        if ortiq:
            xato = True
        qism = (str(yoq[:14]) + (" ..." if len(yoq) > 14 else "")) if yoq else "-"
        print(f"{kalit:<18}{len(bor):>5}{n:>7}   {qism}"
              + (f"   ORTIQCHA {ortiq}" if ortiq else ""))
    if yetim:
        print(f"\nbo'limga tushmagan: {len(yetim)}")
        for r in yetim[:12]:
            print(f"   id={r['id']} bet={r['manba_bet']} "
                  f"{r['manba_raqam']}-savol")

    if xato:
        print("\nTEKSHIRUV BUZILDI -- yozilmadi. Avval sababini tuzat.")
        return 1
    if quruq:
        print("\ntekshiruv toza (quruq -- yozilmadi)")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"\nzaxira: {zaxira.name}")
    if "bolim" not in {r[1] for r in db.execute("PRAGMA table_info(savollar)")}:
        db.execute("ALTER TABLE savollar ADD COLUMN bolim TEXT")
    db.executemany("UPDATE savollar SET bolim = ? WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} savolga bo'lim yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
