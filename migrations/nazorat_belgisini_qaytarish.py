# -*- coding: utf-8 -*-
"""LaTeX buyrug'i o'rniga tushib qolgan NAZORAT belgilarini tiklaydi.

Nuqson qanday tug'ildi. Migratsiya fayli shell `heredoc` orqali
yozilgan edi va u bitta qochirish darajasini yeb qo'ydi: Python
manbasidagi `"\\\\alpha"` faylga `"\\alpha"` bo'lib tushdi, Python esa
uni `\\a` = BELL (0x07) deb o'qidi. Natijada bazaga `\\alpha` o'rniga
ko'rinmas nazorat belgisi yozildi:

    $\\x07lpha_{1}$     o'rniga   $\\alpha_{1}$
    $\\x09g\\alpha$      o'rniga   $\\tg\\alpha$

Nega jim nuqson. Nazorat belgisi ekranda KO'RINMAYDI, `grep` da ham
osongina o'tib ketadi. xelatex esa `lpha_{1}` ni oddiy matn deb
teradi -- xato bermaydi, faqat varaqda «lpha1» chiqadi.

Qaysi qochirishlar zarar bermaydi: `\\c` (cos, ctg), `\\s` (sin),
`\\m` (mu), `\\l` (linewidth) -- Python bu juftliklarni tanimaydi va
ularni o'zgarishsiz qoldiradi. Faqat `\\a` `\\b` `\\f` `\\n` `\\r`
`\\t` `\\v` xavfli.

    venv/Scripts/python.exe migrations/nazorat_belgisini_qaytarish.py --quruq
    venv/Scripts/python.exe migrations/nazorat_belgisini_qaytarish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

USTUNLAR = ("latex_body", "stem_text", "options_json", "answer_explanation")

# Nazorat belgisi + ergashgan harflar -> asl LaTeX buyrug'i.
# Uzunroq naqsh oldin turadi: `\x07lpha` `\x07` dan oldin tekshiriladi.
TIKLASH = [
    ("\x07lpha", "\\alpha"),      # \a + lpha
    ("\x07pprox", "\\approx"),    # \a + pprox
    ("\x07ngle", "\\angle"),      # \a + ngle
    ("\x07rccos", "\\arccos"),
    ("\x07rcsin", "\\arcsin"),
    ("\x07rctg", "\\arctg"),
    ("\x09g", "\\tg"),            # \t + g
    ("\x09heta", "\\theta"),      # \t + heta
    ("\x09au", "\\tau"),          # \t + au
    ("\x08eta", "\\beta"),        # \b + eta
    ("\x0crac", "\\frac"),        # \f + rac
    ("\x0bec", "\\vec"),          # \v + ec
    ("\x0cootnotesize", "\\footnotesize"),
]

NAZORAT = "\x07\x08\x09\x0b\x0c"


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    shart = " OR ".join(
        "%s GLOB '*[%s]*'" % (u, NAZORAT) for u in USTUNLAR)
    rows = db.execute(
        "SELECT id, %s FROM question_bank_v2 WHERE %s"
        % (", ".join(USTUNLAR), shart)).fetchall()
    print("nazorat belgisi bor yozuv:", len(rows))

    yangilash, qolgan = [], []
    for r in rows:
        ozgardi = {}
        for u in USTUNLAR:
            matn = r[u]
            if not matn or not any(ch in matn for ch in NAZORAT):
                continue
            yangi = matn
            for buzuq, asl in TIKLASH:
                yangi = yangi.replace(buzuq, asl)
            if yangi != matn:
                ozgardi[u] = yangi
            if any(ch in yangi for ch in NAZORAT):
                qolgan.append((r["id"], u, repr(yangi[:120])))
        if ozgardi:
            yangilash.append((r["id"], ozgardi))
            print("  %6d  %s" % (r["id"], ", ".join(ozgardi)))

    if qolgan:
        print("\nOGOHLANTIRISH -- tanilmagan nazorat belgisi qoldi:")
        for i, u, k in qolgan:
            print("   %6d %-14s %s" % (i, u, k))

    print("\ntuzatiladigan savol:", len(yangilash))
    if quruq:
        print("quruq -- bazaga yozilmadi")
        return 0
    if not yangilash:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, ozgardi in yangilash:
        for u, matn in ozgardi.items():
            db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % u,
                       (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
