# -*- coding: utf-8 -*-
"""Birlik ifodasidan tushib qolgan `/` ni tiklaydi.

Ikki birlik orasida bo'shliq tursa (`kg∙ m s`), bu deyarli har doim
tushib qolgan bo'luvchi alomati. Bu sinf eng xavflisi: LaTeX xato
bermaydi, varaq chiroyli teriladi, lekin KATTALIKNING O'ZI boshqa
bo'lib qoladi -- `N·s·kg` bilan `N·s/kg` umuman boshqa narsa. Javob
esa topilmaydi.

Avtomatik tuzatib bo'lmaydi: `/` qayerga qo'yilishini FIZIKA
belgilaydi, naqsh emas. Shuning uchun har biri qo'lda, birligi
nomlanib yoziladi. Nazorat (`qollanma_nazorat.py`, «birlikda
bo'shliq») yangilarini topib beradi.

    venv/Scripts/python.exe migrations/birlik_bolgichini_tiklash.py --quruq
    venv/Scripts/python.exe migrations/birlik_bolgichini_tiklash.py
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

# (id, ustun, eski, yangi, birlik nomi)
TUZATISH = [
    (32308, "latex_body", "topilsin(kg∙ m s)", "topilsin (kg$\\cdot$m/s)",
     "impuls -- kg·m/s"),
    (32308, "stem_text", "(kg∙ m s)", "(kg·m/s)", "impuls (manba matni)"),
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
        print("  %6d %-12s %s" % (sid, ustun, izoh))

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
