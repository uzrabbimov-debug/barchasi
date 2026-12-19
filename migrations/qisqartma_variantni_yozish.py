# -*- coding: utf-8 -*-
"""Variantdagi `TJY` / `TJB` qisqartmasini to'liq yozuvga aylantiradi.

MUAMMO. Variant matnida qisqartma turibdi:

    C) o'zgarmaydi   &   D) $TJY$

`$TJY$` matematika rejimida terilgani uchun varaqda `T·J·Y` -- uchta
o'zgaruvchining KO'PAYTMASIDEK chiqadi. O'quvchi uni formula deb
o'qiydi va nima tanlashini bilmaydi. Bu 29-bo'lim ko'rigida
mutaxassis belgilagan nuqson edi (N-007); o'shanda faqat uchta savol
tuzatilgan, bank bo'ylab esa yana 200 dan ortiq qolgan.

    TJY -> To'g'ri javob yo'q
    TJB -> To'g'ri javob berilmagan

`latex_body` bilan bir qatorda `options_json` ham yangilanadi: aks
holda ikkalasi bir-biriga zid bo'lib qoladi va `qollanma_nazorat.py`
ning variant taqqoslash tekshiruvi ishonchsiz bo'ladi.

    venv/Scripts/python.exe migrations/qisqartma_variantni_yozish.py --quruq
    venv/Scripts/python.exe migrations/qisqartma_variantni_yozish.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN = 4

YOZUV = {"TJY": "To'g'ri javob yo'q", "TJB": "To'g'ri javob berilmagan"}

# `$TJY$` -- math o'ramini ham olib tashlash kerak, aks holda to'liq
# jumla matematika shriftida, bo'shliqsiz terilib qoladi.
MATH = re.compile(r"\$\s*(TJ[YB])\s*\$")
YALANG = re.compile(r"(?<![A-Za-z])(TJ[YB])(?![A-Za-z])")


def tuzat(matn: str, hisob: Counter) -> str:
    if not matn or "TJ" not in matn:
        return matn
    matn = MATH.sub(lambda m: (hisob.update(["$" + m.group(1) + "$"])
                               or YOZUV[m.group(1)]), matn)
    return YALANG.sub(lambda m: (hisob.update([m.group(1)])
                                 or YOZUV[m.group(1)]), matn)


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    hisob: Counter = Counter()
    yozuv = []
    for r in db.execute(
            "SELECT q.id, q.latex_body, q.stem_text, q.options_json "
            "FROM question_bank_v2 q JOIN method_types m "
            "  ON m.id=q.method_type_id JOIN topics t ON t.id=m.topic_id "
            "WHERE t.subject_id=? AND q.status='qc_passed'", (FAN,)):
        for ustun in ("latex_body", "stem_text", "options_json"):
            eski = r[ustun]
            yangi = tuzat(eski, hisob)
            if yangi != eski:
                yozuv.append((r["id"], ustun, yangi))

    for k, v in hisob.most_common():
        print("  %-10s %5d" % (k, v))
    print("\n%d maydon, %d savol" % (len(yozuv), len({i for i, _, _ in yozuv})))
    if quruq:
        print("quruq -- bazaga yozilmadi")
        return 0
    if not yozuv:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, ustun, matn in yozuv:
        db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % ustun,
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
