# -*- coding: utf-8 -*-
"""Savol -> misol turi biriktirishlarini bazaga yozadi.

Tekshiruv: tanlangan tur savolning O'Z qism-mavzusiga tegishli
bo'lishi shart. Boshqa qism-mavzuning turi yozilsa, qo'llanmada
noto'g'ri usul nomi ko'rinadi va o'quvchi chalg'iydi -- LaTeX esa
xato bermaydi, ya'ni jim nuqson.

`misol_turi_id` bo'sh bo'lishi MUMKIN: Excel da mos usul bo'lmasa
majburan moslashtirishdan ko'ra bo'sh qoldirgan yaxshi.

    python tools/materials/misol_turi_import.py --quruq fayl.json
    python tools/materials/misol_turi_import.py fayl.json
    python tools/materials/misol_turi_import.py --holat
"""
from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")


def holat(db) -> int:
    r = db.execute(
        "SELECT COUNT(*) n, SUM(misol_turi_id IS NOT NULL) t FROM savollar "
        "WHERE holat = 'tayyor'").fetchone()
    print(f"tayyor savollar: {r[0]}, misol turi biriktirilgan: {r[1] or 0}, "
          f"qolgan: {r[0] - (r[1] or 0)}")
    kam = db.execute(
        "SELECT qism_mavzu, COUNT(*) n FROM savollar "
        "WHERE holat = 'tayyor' AND misol_turi_id IS NULL "
        "GROUP BY 1 ORDER BY 2 DESC LIMIT 12").fetchall()
    if kam:
        print("\neng ko'p biriktirilmagan qism-mavzular:")
        for q, n in kam:
            print(f"  {q}: {n}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fayllar", nargs="*")
    p.add_argument("--quruq", action="store_true")
    p.add_argument("--holat", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    if a.holat:
        return holat(db)
    if not a.fayllar:
        sys.exit("JSON fayl berilmadi")

    tur_qism = {r["id"]: r["qism_mavzu"]
                for r in db.execute("SELECT id, qism_mavzu FROM misol_turlari")}
    savol_qism = {r["id"]: r["qism_mavzu"]
                  for r in db.execute("SELECT id, qism_mavzu FROM savollar")}

    yozuv, rad, sanoq = [], [], Counter()
    for nom in a.fayllar:
        fayl = Path(nom) if Path(nom).is_absolute() else ISH / nom
        if not fayl.exists():
            print(f"  ?  topilmadi: {fayl.name}")
            continue
        for x in json.loads(fayl.read_text(encoding="utf-8")):
            sid, tid = x.get("savol_id"), x.get("misol_turi_id")
            if sid not in savol_qism:
                rad.append(f"savol {sid}: bazada yo'q")
                continue
            if tid is None:
                sanoq["bo'sh (mos tur yo'q)"] += 1
                yozuv.append((None, sid))
                continue
            if tid not in tur_qism:
                rad.append(f"savol {sid}: tur {tid} bazada yo'q")
                continue
            if tur_qism[tid] != savol_qism[sid]:
                rad.append(f"savol {sid} ({savol_qism[sid]}): tur {tid} "
                           f"{tur_qism[tid]} qism-mavzusiniki")
                continue
            sanoq["biriktirildi"] += 1
            yozuv.append((tid, sid))
        print(f"  ok  {fayl.name}")

    print(f"\n{'HOLAT':<26}{'SONI':>6}")
    for h, n in sanoq.most_common():
        print(f"{h:<26}{n:>6}")
    print(f"rad etildi: {len(rad)}")
    for x in rad[:15]:
        print(f"   {x}")
    if a.quruq:
        print("\n(quruq -- yozilmadi)")
        return 1 if rad else 0
    if rad:
        print("\nTO'XTATILDI: avval rad etilganlarni tuzat")
        return 1

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany("UPDATE savollar SET misol_turi_id = ? WHERE id = ?", yozuv)
    db.commit()
    return holat(db)


if __name__ == "__main__":
    raise SystemExit(main())
