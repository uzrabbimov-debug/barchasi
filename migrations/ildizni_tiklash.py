# -*- coding: utf-8 -*-
"""`manba_matnini_normallash.py` ning ildiz nuqsonini tuzatadi.

Birinchi yurishda `glif_tuzat()` Unicode `√` ni `_MATN_BELGILAR`
jadvali orqali `$\\sqrt{\\ }$` ga o'girgan -- BO'SH ildiz. Natijada
`√(2h/g)` -> `$\\sqrt{\\ }$(2h/g)` bo'lib, ildiz osti tashqarida qolgan.
Bazada 643 qator shunday buzilgan.

Jadval sarlavhalar uchun to'g'ri (u yerda `√` yolg'iz turadi), matn
uchun esa `ildiz_tikla()` kerak. Kod tuzatilgan; bu migratsiya
buzilgan qatorlarni ZAXIRADAN olib, tuzatilgan normallash bilan
qayta yozadi.

    python migrations/ildizni_tiklash.py --quruq
    python migrations/ildizni_tiklash.py
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "migrations"))
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))

import manba_matnini_normallash as M  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
ZAXIRA = BAZA.with_name("ai_ustoz_backup_20260827_2029_normallash.db")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quruq", action="store_true")
    p.add_argument("--zaxira", default=str(ZAXIRA),
                   help="normallashdan OLDINGI baza nusxasi")
    a = p.parse_args()

    manba = Path(a.zaxira)
    if not manba.exists():
        sys.exit(f"zaxira topilmadi: {manba}")

    eski = sqlite3.connect(manba)
    eski.row_factory = sqlite3.Row
    yangi = sqlite3.connect(BAZA)
    yangi.row_factory = sqlite3.Row

    hozir = {r["id"]: (r["latex_body"], r["answer_explanation"])
             for r in yangi.execute(
                 "select id, latex_body, answer_explanation from question_bank_v2")}

    ozgarish = []
    for r in eski.execute(
            "select id, latex_body, answer_explanation from question_bank_v2"):
        b = M.tana_normal(r["latex_body"])
        e = M.izoh_normal(r["answer_explanation"])
        bor = hozir.get(r["id"])
        if bor is None or (b, e) == bor:
            continue
        ozgarish.append((r["id"], b, e))

    bosh = sum(1 for _, b, e in ozgarish
               if "\\sqrt{\\ }" in ((b or "") + (e or "")))
    print(f"tuzatiladigan qator      : {len(ozgarish)}")
    print(f"  ichida bo'sh ildiz qolgani: {bosh}")

    if a.quruq:
        print("\n--quruq: hech narsa yozilmadi.")
        return 0
    if not ozgarish:
        print("o'zgarish yo'q.")
        return 0

    zax = BAZA.with_name(
        f"{BAZA.stem}_backup_{datetime.now():%Y%m%d_%H%M}_ildiz.db")
    shutil.copy2(BAZA, zax)
    print(f"\nzaxira: {zax.name}")
    yangi.executemany(
        "update question_bank_v2 set latex_body = ?, answer_explanation = ? "
        "where id = ?", [(b, e, i) for i, b, e in ozgarish])
    yangi.commit()
    print(f"tuzatildi: {len(ozgarish)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
