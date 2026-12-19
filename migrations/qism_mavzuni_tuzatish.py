# -*- coding: utf-8 -*-
"""Noto'g'ri qism-mavzuga tushgan savollarni ko'chiradi.

Misol turlarini biriktirish paytida uchta agent mustaqil ravishda
bir xil narsani sezdi: ba'zi savol o'z qism-mavzusining hech bir
usuliga tushmaydi, chunki u UMUMAN boshqa mavzuga tegishli.
Masalan Kulon qonuni masalasi «Impuls» qism-mavzusida turgan.

Sabab: tasniflash kitobning BO'LIMI ichida qilingan -- kitobning
o'zida savol boshqa bo'limda bo'lsa, agent uni faqat shu bo'lim
qism-mavzulari orasidan tanlagan.

Ko'chirilganda `misol_turi_id` TOZALANADI: eski tur eski
qism-mavzuga tegishli edi, yangisida u yaroqsiz.

    python migrations/qism_mavzuni_tuzatish.py --quruq
    python migrations/qism_mavzuni_tuzatish.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"

# savol id -> (yangi qism-mavzu, sabab)
KOCHIRISH = {
    226:  ("1101", "Kulon qonuni masalasi -- elektrostatika, impuls emas"),
    706:  ("0201", "kuchlar natijaviysi -- garmonik tebranish emas"),
    225:  ("0205", "balandlikda g ning kamayishi -- butun olam tortishishi"),
    268:  ("0105", "tekis tezlanuvchan harakatda n-sekunddagi yo'l"),
    271:  ("0504", "prujinali mayatnik energiyasi -- impuls saqlanishi emas"),
    272:  ("0504", "prujinali mayatnik energiyasi -- impuls saqlanishi emas"),
    273:  ("0504", "garmonik tebranishda energiya almashinuvi"),
    1553: ("0404", "chuqurlikdagi to'liq bosim -- atmosfera bosimi emas"),
    481:  ("1201", "q = It -- tok kuchi, elektrostatika emas"),
    483:  ("1201", "q = It -- tok kuchi, elektrostatika emas"),
    933:  ("1205", "to'liq zanjir energiyasi -- maydon ishi emas"),
    1960: ("1201", "tok zichligi j = E/rho -- solishtirma qarshilik emas"),
}


def toza(s: str) -> str:
    s = re.sub(r"\\[a-zA-Z]+|[${}]", "", s or "")
    return re.sub(r"\s+", " ", s).strip()


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    haqiqiy = {r["id"] for r in db.execute("SELECT DISTINCT qism_mavzu id "
                                           "FROM savollar")}
    haqiqiy |= {r["id"] for r in db.execute("SELECT DISTINCT qism_mavzu id "
                                            "FROM misol_turlari")}

    yozuv, xato = [], []
    for sid, (yangi, sabab) in KOCHIRISH.items():
        r = db.execute("SELECT id, qism_mavzu, matn FROM savollar "
                       "WHERE id = ?", (sid,)).fetchone()
        if r is None:
            xato.append(f"savol {sid}: bazada yo'q")
            continue
        if yangi not in haqiqiy:
            xato.append(f"savol {sid}: `{yangi}` qism-mavzusi yo'q")
            continue
        if r["qism_mavzu"] == yangi:
            continue
        print(f"  {sid}: {r['qism_mavzu']} -> {yangi}")
        print(f"      {toza(r['matn'])[:86]}")
        print(f"      sabab: {sabab}")
        yozuv.append((yangi, f"Qism-mavzu tuzatildi: {sabab}", sid))

    print(f"\nko'chiriladi: {len(yozuv)}, xato: {len(xato)}")
    for x in xato:
        print(f"   {x}")
    if xato:
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        print("hammasi joyida")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany(
        "UPDATE savollar SET qism_mavzu = ?, misol_turi_id = NULL, "
        "izoh = COALESCE(izoh || ' | ', '') || ? WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} savol ko'chirildi (misol turi tozalandi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
