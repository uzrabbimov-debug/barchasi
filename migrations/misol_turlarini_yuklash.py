# -*- coding: utf-8 -*-
"""Excel dagi 3130 misol turini bazaga yuklaydi.

`Misol turlari` varag'ida har qism-mavzu uchun 10--62 ta usul bor:
usul nomi, kanonik shablon (formula), namunaviy yechilgan misol,
qiyinlik va chastota (imtihonning nechanchi savolida uchraydi).

Bu qo'llanmadagi yetishmayotgan bo'g'in edi: savol qaysi qism-mavzuga
tegishli ekani ko'rinardi, lekin QAYSI USUL bilan yechilishi
ko'rinmasdi. O'quvchi uchun aynan shu foydali -- «bu masala
perpendikulyar ko'chishlarni qo'shishga».

Eski `usullar` jadvali eski ishchi bazadan qolgan va yangi savollar
bilan bog'lanmagan, shuning uchun yangi jadval yasaladi.

    python migrations/misol_turlarini_yuklash.py --quruq
    python migrations/misol_turlarini_yuklash.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
EXCEL = (ILDIZ / "fanlar" / "fizika" / "mavzular" /
         "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx")

SXEMA = """
CREATE TABLE IF NOT EXISTS misol_turlari (
    id          INTEGER PRIMARY KEY,
    tartib      INTEGER NOT NULL,       -- Excel dagi T/r
    qism_mavzu  TEXT NOT NULL,          -- 0101 ... 2204
    nom         TEXT NOT NULL,          -- usul nomi (misol turi)
    shablon     TEXT,                   -- kanonik formula
    namuna      TEXT,                   -- namunaviy yechilgan misol
    qiyinlik    TEXT,                   -- "Oson (1/5)" ... "Qiyin (5/5)"
    chastota    TEXT,                   -- "Yuqori * 1-savol"
    UNIQUE (qism_mavzu, nom)
)
"""


def main() -> int:
    quruq = "--quruq" in sys.argv
    if not EXCEL.exists():
        sys.exit(f"Excel topilmadi: {EXCEL}")

    qq = royxat()
    # `Misol turlari` dagi ID -- `Mavzular` varag'idagi qator tartibi
    idmap = {str(i + 1): q["id"] for i, q in enumerate(qq)}

    w = openpyxl.load_workbook(EXCEL, read_only=True, data_only=True)
    yozuv, yetim = [], []
    for r in w["Misol turlari"].iter_rows(min_row=2, values_only=True):
        tartib, tid, _bolim, _mavzu, qism_nomi, nom = r[:6]
        shablon, namuna, qiyinlik, chastota = r[6:10]
        qm = idmap.get(str(tid).strip() if tid else "")
        if not qm or not nom:
            yetim.append((tartib, tid, nom))
            continue
        yozuv.append((int(tartib), qm, str(nom).strip(),
                      shablon, namuna, qiyinlik, chastota))

    print(f"o'qildi: {len(yozuv)} misol turi, yetim: {len(yetim)}")
    for x in yetim[:5]:
        print(f"   {x}")
    qamrov = len({y[1] for y in yozuv})
    print(f"qamrab olingan qism-mavzu: {qamrov} / {len(qq)}")
    if yetim:
        print("TO'XTATILDI: ID si qism-mavzuga tushmagan qatorlar bor")
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db = sqlite3.connect(BAZA)
    db.executescript(SXEMA)
    db.execute("DELETE FROM misol_turlari")
    db.executemany(
        "INSERT OR IGNORE INTO misol_turlari "
        "(tartib, qism_mavzu, nom, shablon, namuna, qiyinlik, chastota) "
        "VALUES (?,?,?,?,?,?,?)", yozuv)
    # Savolga usul biriktirish uchun ustun
    ustunlar = {x[1] for x in db.execute("PRAGMA table_info(savollar)")}
    if "misol_turi_id" not in ustunlar:
        db.execute("ALTER TABLE savollar ADD COLUMN misol_turi_id INTEGER "
                   "REFERENCES misol_turlari(id)")
    db.commit()
    n = db.execute("SELECT COUNT(*) FROM misol_turlari").fetchone()[0]
    print(f"bazada: {n} misol turi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
