# -*- coding: utf-8 -*-
"""`\mathrm{tg}` ni `\tg` ga aylantiradi -- bitta yozuv qolsin.

Sabab. Yozuv standarti `\tg`, `\ctg` ni talab qiladi, lekin bu
makroslar hujjat preambulasida ANIQLANMAGAN edi va «Undefined
control sequence» berardi. Bir agent buni sezib `\mathrm{tg}` bilan
aylanib o'tgan. Natijada bazada bir narsaning ikki yozuvi paydo
bo'ldi: 8 savolda `\tg`, 9 savolda `\mathrm{tg}`.

To'g'ri yechim makrosni preambulada aniqlash edi (qilindi), shundan
keyin aylanma yo'l keraksiz. Ikki yozuv qolsa vaqt o'tib ular
bir-biridan uzoqlashadi -- shuning uchun birlashtiriladi.

    python migrations/trig_yozuvini_birlashtirish.py --quruq
    python migrations/trig_yozuvini_birlashtirish.py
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
MAYDON = ("matn", "variant_a", "variant_b", "variant_c", "variant_d",
          "yechim", "shakl")

ALMASH = [
    (re.compile(r"\\mathrm\{tg\}"), r"\\tg "),
    (re.compile(r"\\mathrm\{ctg\}"), r"\\ctg "),
    (re.compile(r"\\mathrm\{arctg\}"), r"\\arctg "),
    (re.compile(r"\\mathrm\{arcctg\}"), r"\\arcctg "),
]
# `\tg x` dagi ortiqcha bo'shliqlar yig'ilib qolmasin
BOSHLIQ = re.compile(r"(\\(?:arc)?c?tg) {2,}")


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT id, qism_mavzu, manba_bet, manba_raqam, "
                      + ", ".join(MAYDON) + " FROM savollar").fetchall()

    yozuv, ozgargan = [], 0
    for r in rows:
        yangi = {}
        for m in MAYDON:
            t = r[m] or ""
            if "\\mathrm{" not in t:
                continue
            y = t
            for rx, almashtirish in ALMASH:
                y = rx.sub(almashtirish, y)
            y = BOSHLIQ.sub(r"\1 ", y)
            if y != t:
                yangi[m] = y
        if not yangi:
            continue
        ozgargan += 1
        print(f"  {r['qism_mavzu']} bet{r['manba_bet']}/{r['manba_raqam']}: "
              f"{', '.join(yangi)}")
        yozuv.append((yangi, r["id"]))

    print(f"\n{ozgargan} savol"
          + (" (quruq -- yozilmadi)" if quruq else " tuzatiladi"))
    if quruq or not yozuv:
        return 0
    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    for yangi, sid in yozuv:
        db.execute("UPDATE savollar SET "
                   + ", ".join(f"{m} = ?" for m in yangi) + " WHERE id = ?",
                   (*yangi.values(), sid))
    db.commit()
    print(f"{len(yozuv)} savol yangilandi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
