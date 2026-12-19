# -*- coding: utf-8 -*-
"""Bo'lim savollarini tasniflash uchun o'qishga qulay ko'rinishda chiqaradi.

Agent shu chiqishni o'qib, har savolga Excel qism-mavzusini tanlaydi.
Chizma TikZ kodi to'liq emas, qisqacha tavsifi bilan beriladi --
tasniflashga kod emas, savolning MAZMUNI kerak.

    python tools/materials/savollarni_korish.py kinematika
    python tools/materials/savollarni_korish.py kinematika --yechim
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"


def tozala(s: str) -> str:
    """LaTeX bezaklarini olib, o'qishga qulay matn qoldiradi."""
    s = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", s or "",
               flags=re.S)
    s = re.sub(r"\\(?:cdot|times)\b", "*", s)
    s = re.sub(r"\\[a-zA-Z]+\s*", " ", s)
    s = s.replace("$", "").replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit("bo'lim kaliti kerak")
    bolim = sys.argv[1]
    yechim_ham = "--yechim" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT * FROM savollar WHERE bolim = ? "
                      "ORDER BY manba_raqam", (bolim,)).fetchall()
    if not rows:
        sys.exit(f"`{bolim}` bo'limida savol yo'q")
    print(f"# {bolim} -- {len(rows)} savol\n")
    for r in rows:
        chizma = " [CHIZMASI BOR]" if r["shakl"] else ""
        print(f"{r['manba_raqam']}.{chizma} {tozala(r['matn'])}")
        print(f"   A) {tozala(r['variant_a'])}   B) {tozala(r['variant_b'])}"
              f"   C) {tozala(r['variant_c'])}   D) {tozala(r['variant_d'])}"
              f"   -> {r['javob']}")
        if yechim_ham and r["yechim"]:
            for q in r["yechim"].split("\n")[:4]:
                if q.strip():
                    print(f"   | {tozala(q)[:110]}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
