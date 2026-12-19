# -*- coding: utf-8 -*-
"""Bazadagi savollarda qavs va `$` muvozanatini tekshiradi.

Muvozanatsiz qavs LaTeX ni «File ended while scanning use of \\juft»
xatosi bilan to'xtatadi -- hujjat yarim yasaladi. Bu import
darvozasidan o'tib ketadi, chunki `$` juft bo'lishi mumkin, ammo
`{` `}` juft bo'lmasligi mumkin.

    python tools/materials/yangibaza_qavs.py            # hammasi
    python tools/materials/yangibaza_qavs.py 119 126    # bet oralig'i
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
TESKARI = chr(92)

MAYDONLAR = ("matn", "variant_a", "variant_b", "variant_c", "variant_d",
             "yechim", "shakl")


def balans(s: str) -> tuple[int, int]:
    """(qavs balansi, `$` soni) -- ekranlangan belgilar hisobga olinmaydi."""
    qavs = dollar = 0
    for i, c in enumerate(s):
        if i and s[i - 1] == TESKARI:
            continue
        if c == "{":
            qavs += 1
        elif c == "}":
            qavs -= 1
        elif c == "$":
            dollar += 1
    return qavs, dollar


def main() -> int:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    shart, arg = "", ()
    if len(sys.argv) == 3:
        shart = "WHERE manba_bet BETWEEN ? AND ?"
        arg = (int(sys.argv[1]), int(sys.argv[2]))
    rows = db.execute(
        f"SELECT id, manba_bet, manba_raqam, {', '.join(MAYDONLAR)} "
        f"FROM savollar {shart}", arg).fetchall()

    yomon = 0
    for r in rows:
        for maydon in MAYDONLAR:
            matn = r[maydon] or ""
            if not matn:
                continue
            q, d = balans(matn)
            if q or d % 2:
                yomon += 1
                sabab = []
                if q:
                    sabab.append(f"qavs {q:+d}")
                if d % 2:
                    sabab.append("$ toq")
                print(f"  {r['manba_bet']}-bet {r['manba_raqam']}-savol "
                      f"[{maydon}]: {', '.join(sabab)}")
                # aybdor joyni ko'rsatamiz
                chuqur = 0
                for i, c in enumerate(matn):
                    if i and matn[i - 1] == TESKARI:
                        continue
                    if c == "{":
                        chuqur += 1
                    elif c == "}":
                        chuqur -= 1
                        if chuqur < 0:
                            print(f"      ortiqcha }} : "
                                  f"...{matn[max(0, i - 50):i + 12]!r}")
                            break
                if chuqur > 0:
                    print(f"      yopilmagan {{ : ...{matn[-70:]!r}")

    print(f"\ntekshirildi: {len(rows)} savol, muvozanatsiz: {yomon}")
    return 1 if yomon else 0


if __name__ == "__main__":
    raise SystemExit(main())
