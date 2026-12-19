# -*- coding: utf-8 -*-
"""Agentlar yozgan nazariya bloklarini bazaga import qiladi.

Savol emas, shuning uchun kalit bilan solishtirib bo'lmaydi.
Ishonch mezoni boshqacha:

  1. `manba` maydoni SHART -- qaysi kitob, qaysi bet. Manbasiz
     nazariya `xom` bo'lib qoladi va hujjatga chiqmaydi.
  2. Savol matni bilan bir xil darvozadan o'tadi (yozuv standarti,
     ekranlanmagan belgilar, qavs muvozanati).
  3. `qism_mavzu` Excel ro'yxatida bo'lishi shart.

    python tools/materials/nazariya_import.py --quruq fayl.json
    python tools/materials/nazariya_import.py fayl.json
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yangibaza_import import matn_darvoza
from qism_mavzular import royxat

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fayllar", nargs="+")
    p.add_argument("--quruq", action="store_true")
    a = p.parse_args()

    qq = {q["id"] for q in royxat()}
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    sanoq, nuqsonlar = Counter(), Counter()
    yozuv = []

    for nom in a.fayllar:
        fayl = Path(nom) if Path(nom).is_absolute() else ISH / nom
        if not fayl.exists():
            print(f"  ?  topilmadi: {fayl.name}")
            continue
        for b in json.loads(fayl.read_text(encoding="utf-8")):
            qm = b.get("qism_mavzu")
            yomon = matn_darvoza(b.get("matn", ""), b.get("formulalar", ""),
                                 b.get("xatolar", ""))
            if qm not in qq:
                yomon.append(f"`{qm}` Excel ro'yxatida yo'q")
            if not (b.get("manba") or "").strip():
                yomon.append("manba ko'rsatilmagan")
            if not (b.get("matn") or "").strip():
                yomon.append("matn bo'sh")
            holat = "xom" if yomon else "tayyor"
            for y in yomon:
                nuqsonlar[y] += 1
            sanoq[holat] += 1
            yozuv.append((qm, b.get("sarlavha", ""), b.get("matn", ""),
                          b.get("formulalar"), b.get("xatolar"),
                          b.get("manba"), holat,
                          "; ".join(yomon) if yomon else None))
        print(f"  ok  {fayl.name}")

    print(f"\n{'HOLAT':<16}{'SONI':>6}")
    for h, n in sanoq.most_common():
        print(f"{h:<16}{n:>6}")
    if nuqsonlar:
        print(f"\n{'NUQSON':<44}{'SONI':>6}")
        for n, k in nuqsonlar.most_common():
            print(f"{n:<44}{k:>6}")
    if a.quruq:
        print("\n(quruq -- yozilmadi)")
        return 1 if nuqsonlar else 0

    db.executemany(
        "INSERT OR REPLACE INTO nazariya (qism_mavzu, sarlavha, matn, "
        "formulalar, xatolar, manba, holat, darvoza) "
        "VALUES (?,?,?,?,?,?,?,?)", yozuv)
    db.commit()
    jami = db.execute("SELECT COUNT(*), SUM(holat='tayyor') "
                      "FROM nazariya").fetchone()
    print(f"\nbazada: {jami[0]} nazariya bloki, {jami[1] or 0} tayyor")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
