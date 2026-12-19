# -*- coding: utf-8 -*-
"""«kub ildiz» yozuvini standart `\\sqrt[3]{...}` ga keltiradi.

26-bo'lim, 38150-savol. Variant matni `kub\\_$\\sqrt{2}$` -- bu
«kub_√2» bo'lib bosiladi: pastki chiziq ko'rinib turadi va o'quvchi
uni indeks deb o'qiydi. Manba yozuvi (`options_json`) esa aniq:
`kub_ildiz(2)` -- kub ildiz.

Bir vaqtning o'zida bu yozuv `qollanma.py` da LaTeX xatosiga sabab
bo'lgan edi (`_INDEKS_MATH` bo'sh asosga yopishib `\\$_{...}$`
yasagan). Generatordagi nuqson alohida tuzatildi; bu migratsiya esa
yozuvning O'ZINI to'g'rilaydi.

    venv/Scripts/python.exe migrations/kub_ildizni_yozish.py --quruq
    venv/Scripts/python.exe migrations/kub_ildizni_yozish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

TUZATISH = [
    (38150, "latex_body", r"kub\_$\sqrt{2}$", r"$\sqrt[3]{2}$",
     "kub ildiz standart yozuvda"),
    (38150, "options_json", "kub_ildiz(2)", "kubildiz(2)",
     "manba yozuvidagi pastki chiziq"),
]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kesh: dict[tuple[int, str], str] = {}
    topilmadi = []
    for sid, ustun, eski, yangi, izoh in TUZATISH:
        kalit = (sid, ustun)
        if kalit not in kesh:
            r = db.execute("SELECT %s AS q FROM question_bank_v2 WHERE id=?"
                           % ustun, (sid,)).fetchone()
            if r is None:
                topilmadi.append("%d: savol yo'q" % sid)
                continue
            kesh[kalit] = r["q"] or ""
        if eski not in kesh[kalit]:
            topilmadi.append("%d.%s: «%s» topilmadi" % (sid, ustun, izoh))
            continue
        kesh[kalit] = kesh[kalit].replace(eski, yangi)
        print("  %6d %-13s %s" % (sid, ustun, izoh))

    if topilmadi:
        print("\nOGOHLANTIRISH:")
        for x in topilmadi:
            print("   ", x)
    print("\nyozuv: %d maydon" % len(kesh))
    if quruq or not kesh:
        if quruq:
            print("quruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for (sid, ustun), matn in kesh.items():
        db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % ustun,
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
