# -*- coding: utf-8 -*-
"""Tekshiruvda tuzatilgan TikZ chizmalarni bazaga yozadi.

Chizma tekshiruvi (`chizma_*.json`) faqat `shakl` maydonini
o'zgartiradi -- savol matni, varianti va javobi tegilmaydi.
Shuning uchun to'liq import emas, nuqtali yangilash kerak.

Har yangilanish `izoh` ga sabab bilan yoziladi: keyin kim, nima
uchun o'zgartirganini bilish mumkin bo'lsin.

    python tools/materials/chizma_yangilash.py --quruq fayl.json
    python tools/materials/chizma_yangilash.py fayl.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from testlar_nazorat import tikz_tekshir  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fayllar", nargs="+")
    p.add_argument("--quruq", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozuv, yomon = [], []

    for nom in a.fayllar:
        fayl = Path(nom) if Path(nom).is_absolute() else ISH / nom
        if not fayl.exists():
            print(f"  ?  topilmadi: {fayl.name}")
            continue
        for x in json.loads(fayl.read_text(encoding="utf-8")):
            kim = f"bet {x.get('bet')}/{x.get('raqam')}"
            shakl = x.get("shakl") or ""
            if not shakl.strip():
                yomon.append(f"{kim}: chizma bo'sh")
                continue
            # Chizma darvozasi -- ruxsat etilmagan uslub kirib qolmasin
            nuqson = tikz_tekshir(shakl, kim)
            if nuqson:
                yomon += nuqson
                continue
            r = db.execute(
                "SELECT id, qism_mavzu FROM savollar "
                "WHERE manba_bet = ? AND manba_raqam = ?",
                (x.get("bet"), x.get("raqam"))).fetchall()
            if len(r) != 1:
                yomon.append(f"{kim}: bazada {len(r)} ta mos savol")
                continue
            yozuv.append((shakl, f"Chizma tuzatildi: {x.get('sabab', '')}",
                          r[0]["id"], kim, r[0]["qism_mavzu"],
                          x.get("sabab", "")))
        print(f"  ok  {fayl.name}")

    print(f"\nyangilanadi: {len(yozuv)}, rad etildi: {len(yomon)}")
    for x in yomon:
        print(f"   {x}")
    for _, _, _, kim, qm, sabab in yozuv:
        print(f"   {kim} ({qm}): {sabab[:88]}")
    if a.quruq:
        print("\n(quruq -- yozilmadi)")
        return 1 if yomon else 0
    if not yozuv:
        return 1 if yomon else 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"\nzaxira: {zaxira.name}")
    db.executemany(
        "UPDATE savollar SET shakl = ?, "
        "izoh = COALESCE(izoh || ' | ', '') || ? WHERE id = ?",
        [(s, i, sid) for s, i, sid, *_ in yozuv])
    db.commit()
    print(f"{len(yozuv)} chizma yangilandi")
    return 1 if yomon else 0


if __name__ == "__main__":
    raise SystemExit(main())
