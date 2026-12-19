# -*- coding: utf-8 -*-
"""Innova 26-bo'limidagi ikki tasnif xatosini tuzatadi.

Ikkalasi ham «bo'sh misol turi» sifatida ko'rindi: hujjatda «Misol
topilmadi» yozuvi chiqdi, holbuki savol BOR edi -- shunchaki noto'g'ri
turga tushgan yoki umuman biriktirilmagan.

  q8  -- «yo'ldosh massasi 2 marta kamaytirilsa, birinchi kosmik
         tezligi qanday o'zgaradi?» Javob: o'zgarmaydi. Bu 2346
         («Birinchi kosmik tezlik» -- qiymat hisoblash) emas, 4149
         («Orbital tezlikning yo'ldosh massasiga bog'liq emasligi»).
         Usul butunlay boshqa: hisob yo'q, formuladan m qisqarishini
         ko'rish kerak.

  q28 -- «Yer uchun uchinchi kosmik tezlik necha km/s?» Tasniflovchi
         «ro'yxatda uchinchi kosmik tezlik turi yo'q» deb qoldirgan,
         holbuki 4652 aynan shu (`v3 = 16,7 km/s`).

    python migrations/innova26_tasnif_tuzatish.py --quruq
    python migrations/innova26_tasnif_tuzatish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# dedup_key qolipi -> (yangi method_type_id, sabab)
TUZATISH = {
    "innova26-q8-%": (
        4149, "massaga bog'liq emasligi -- qiymat hisoblash emas"),
    "innova26-q28-%": (
        4652, "uchinchi kosmik tezlik turi ro'yxatda bor edi"),
}


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    yozuv, xato = [], []
    for qolip, (yangi, sabab) in TUZATISH.items():
        r = db.execute(
            "SELECT q.id, q.method_type_id, q.subtopic_id, m.name AS eski "
            "FROM question_bank_v2 q LEFT JOIN method_types m "
            "  ON m.id = q.method_type_id WHERE q.dedup_key LIKE ?",
            (qolip,)).fetchone()
        if r is None:
            xato.append(f"{qolip}: savol topilmadi")
            continue
        y = db.execute("SELECT name, subtopic_id FROM method_types "
                       "WHERE id = ?", (yangi,)).fetchone()
        if y is None:
            xato.append(f"{qolip}: {yangi} turi yo'q")
            continue
        # Tur BOSHQA qism-mavzuniki bo'lsa savol hujjatdan tushib
        # qoladi -- generator qism-mavzu bo'yicha izlaydi.
        if y["subtopic_id"] != r["subtopic_id"]:
            xato.append(f"{qolip}: {yangi} turi {y['subtopic_id']} "
                        f"qism-mavzusiniki, savol esa {r['subtopic_id']} da")
            continue
        if r["method_type_id"] == yangi:
            continue
        print(f"  {r['id']}: {r['eski'] or '(tur yo`q)'}")
        print(f"      -> {y['name'][:70]}")
        print(f"      sabab: {sabab}")
        yozuv.append((yangi, r["id"]))

    print(f"\ntuzatiladi: {len(yozuv)}, xato: {len(xato)}")
    for x in xato:
        print(f"   {x}")
    if xato:
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        print("hammasi joyida")
        return 0

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany("UPDATE question_bank_v2 SET method_type_id = ?, "
                   "qc_classify = 'pass' WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} savol tuzatildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
