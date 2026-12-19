# -*- coding: utf-8 -*-
"""Fizikada qolgan YOZUV STANDARTI nuqsonlarini tuzatadi.

Uchta sinf, hammasi `qollanma_nazorat.py` topgan:

  1. `^{0}` -- NOLINCHI DARAJA belgisi gradus o'rniga ishlatilgan.
     `1740^{0}` matematik jihatdan «1740 ning nolinchi darajasi» = 1,
     ya'ni yozuv MA'NOSI teskari. To'g'risi `^{\\circ}`.

  2. Burchakda «gradus» so'zi. Standart: burchak DARAJADA o'lchanadi,
     gradus esa haroratda qoladi.

  3. Nuqtadan keyin bo'shliq yo'q: `2 mm.Birinchi kapillyarda`.

Ro'yxat qo'lda yig'ilgan -- har biri ko'zdan kechirilgan. Ommaviy
almashtirish qilinmadi: `^{0}` ba'zan HAQIQATAN nolinchi daraja
bo'lishi mumkin, «gradus» esa haroratda to'g'ri.

    venv/Scripts/python.exe migrations/yozuv_standartini_tiklash.py --quruq
    venv/Scripts/python.exe migrations/yozuv_standartini_tiklash.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Gradus belgisi. Raqam ergashsa tegilmaydi -- u haqiqiy daraja.
NOL_DARAJA = re.compile(r"\^\{0\}(?![0-9!])")
# `gradus` -> `daraja`, qo'shimchasi saqlanadi: `gradusga` -> `darajaga`.
GRADUS = re.compile(r"\bgradus(\w*)")

DARAJA_IDS = [28262, 30195, 34590]      # burchak/harorat gradusi
BURCHAK_IDS = [32507, 38329, 38340, 38461, 38463]
BOSHLIQ = [(32525, "mm.Birinchi", "mm. Birinchi")]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kesh: dict[int, str] = {}
    topilmadi = []

    def olish(sid):
        if sid not in kesh:
            r = db.execute("SELECT latex_body FROM question_bank_v2 WHERE id=?",
                           (sid,)).fetchone()
            if r is None:
                topilmadi.append("%d: savol yo'q" % sid)
                return None
            kesh[sid] = r["latex_body"] or ""
        return kesh[sid]

    for sid in DARAJA_IDS:
        b = olish(sid)
        if b is None:
            continue
        yangi, n = NOL_DARAJA.subn(r"^{\\circ}", b)
        if not n:
            topilmadi.append("%d: `^{0}` topilmadi" % sid)
            continue
        kesh[sid] = yangi
        print("  %6d ^{0} -> ^{\\circ}  (%d ta)" % (sid, n))

    for sid in BURCHAK_IDS:
        b = olish(sid)
        if b is None:
            continue
        yangi, n = GRADUS.subn(lambda m: "daraja" + m.group(1), b)
        if not n:
            topilmadi.append("%d: `gradus` topilmadi" % sid)
            continue
        kesh[sid] = yangi
        print("  %6d gradus -> daraja  (%d ta)" % (sid, n))

    for sid, eski, yangi in BOSHLIQ:
        b = olish(sid)
        if b is None:
            continue
        if eski not in b:
            topilmadi.append("%d: «%s» topilmadi" % (sid, eski))
            continue
        kesh[sid] = b.replace(eski, yangi)
        print("  %6d «%s» -> «%s»" % (sid, eski, yangi))

    if topilmadi:
        print("\nOGOHLANTIRISH:")
        for x in topilmadi:
            print("   ", x)

    # Tuzatish yetarlimi -- nazoratning o'zidan so'raladi.
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from qollanma_nazorat import nuqsonlar  # noqa: E402
    print("\nnazorat:")
    for sid, matn in kesh.items():
        qoldi = nuqsonlar({"latex_body": matn, "options_json": None,
                           "answer_key": None, "figure_kind": "tikz",
                           "source_book": "", "source_pdf": "",
                           "subject_id": 4})
        print("  %6d %s" % (sid, qoldi or "toza"))

    print("\nyozuv: %d savol" % len(kesh))
    if quruq or not kesh:
        if quruq:
            print("quruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, matn in kesh.items():
        db.execute("UPDATE question_bank_v2 SET latex_body=? WHERE id=?",
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
