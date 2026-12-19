# -*- coding: utf-8 -*-
"""Har qism-mavzuda nechta savol borligini ko'rsatadi.

To'ldirish ishini kuzatish uchun: qaysi qism-mavzu nishonga yetgan,
qaysisi kam. Agentlar ham shu ro'yxatdan o'z vazifasini oladi.

    python tools/materials/qamrov.py             # hammasi
    python tools/materials/qamrov.py 1 2 3       # tanlangan mavzular
    python tools/materials/qamrov.py --kam       # faqat nishonga yetmaganlar
    python tools/materials/qamrov.py --nishon 15
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
NISHON = 15


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mavzular", nargs="*", type=int)
    p.add_argument("--kam", action="store_true",
                   help="faqat nishonga yetmagan qism-mavzular")
    p.add_argument("--nishon", type=int, default=NISHON)
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qq = royxat()
    tanlov = set(a.mavzular)

    print(f"{'ID':<6}{'QISM MAVZU':<52}{'TAYYOR':>7}{'SHUBHA':>7}"
          f"{'CHIZMA':>7}{'YETMAY':>8}")
    print("-" * 87)
    jami = {"tayyor": 0, "shubha": 0, "chizma": 0, "yetmay": 0, "kam": 0}
    oldingi = None
    for q in qq:
        if tanlov and q["mavzu"] not in tanlov:
            continue
        r = db.execute(
            "SELECT SUM(holat='tayyor') t, SUM(holat='shubha') s, "
            "SUM(shakl IS NOT NULL) c FROM savollar WHERE qism_mavzu = ?",
            (q["id"],)).fetchone()
        t, s, c = r["t"] or 0, r["s"] or 0, r["c"] or 0
        yetmay = max(0, a.nishon - t)
        jami["tayyor"] += t
        jami["shubha"] += s
        jami["chizma"] += c
        jami["yetmay"] += yetmay
        jami["kam"] += 1 if yetmay else 0
        if a.kam and not yetmay:
            continue
        if q["mavzu"] != oldingi:
            oldingi = q["mavzu"]
            print(f"\n{q['mavzu']}. {q['mavzu_nomi']}")
        belgi = " " if not yetmay else ("!" if t else "!!")
        print(f"{belgi}{q['id']:<5}{q['nom'][:50]:<52}{t:>7}{s:>7}{c:>7}"
              f"{yetmay or '-':>8}")

    print("-" * 87)
    print(f"nishon: har qism-mavzuga {a.nishon} tayyor savol")
    print(f"jami tayyor: {jami['tayyor']}, shubha: {jami['shubha']}, "
          f"chizma: {jami['chizma']}")
    print(f"nishonga yetmagan qism-mavzu: {jami['kam']} / {len(qq)}, "
          f"yetishmayotgan savol: {jami['yetmay']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
