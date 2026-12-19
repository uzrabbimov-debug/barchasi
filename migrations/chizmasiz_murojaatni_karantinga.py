# -*- coding: utf-8 -*-
"""Chizmaga tayanadigan, lekin chizmasi yo'q savollarni karantinga oladi.

`_gate_chizmaga_murojaat` darvozasi shu nuqsonni ko'rsatadi, lekin
ma'lumotni tuzatmaydi. Savol «Chizmada ko'rsatilgan to'lqinning uzunligi
0,4 m…» deydi va chizmasi yo'q — uni YECHIB BO'LMAYDI.

Nega avtomatik tuzatib bo'lmaydi: bu savollar muallif tomonidan Excel
shabloni asosida yozilgan (`source_kind='muallif'`, `source_page=0`),
ya'ni kesib olinadigan manba beti YO'Q. Chizmani o'ylab topish esa
savolni o'zgartirish demak. Shuning uchun yagona to'g'ri yo'l —
`needs_human` ga o'tkazish va odam qaroriga qoldirish.

    python migrations/chizmasiz_murojaatni_karantinga.py --quruq
    python migrations/chizmasiz_murojaatni_karantinga.py
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import gates as G  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB = "chizmaga tayanadi, chizmasi yo'q"


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--quruq", action="store_true")
    args = p.parse_args(argv)

    db = sqlite3.connect(BAZA, timeout=120)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=120000")

    # Darvozaning O'ZIDAN foydalanamiz — ikki xil shart yozilsa ular
    # vaqt o'tib ajralib ketadi va migratsiya darvozani qoniqtirmaydi.
    natija = G._gate_chizmaga_murojaat(db)
    idlar = []
    for buzilish in natija.violations:
        # "id=41743 — chizmaga tayanadi, chizma yo'q"
        idlar.append(int(buzilish.split("=", 1)[1].split(" ", 1)[0]))

    print("Karantinga olinadigan:", len(idlar))
    for i in idlar:
        r = db.execute("SELECT subject_id, source_kind, stem_text"
                       "  FROM question_bank_v2 WHERE id=?", (i,)).fetchone()
        print("   id=%-6d fan=%s manba=%s" % (i, r["subject_id"], r["source_kind"]))
        print("      %s" % (r["stem_text"] or "")[:96])

    if args.quruq or not idlar:
        db.close()
        return 0

    db.executemany(
        "UPDATE question_bank_v2 SET status='needs_human',"
        " needs_human_reason=? WHERE id=?",
        [(SABAB, i) for i in idlar])
    db.commit()

    # Botga allaqachon ko'chirilgan bo'lsa — u yerdan ham olinadi,
    # aks holda foydalanuvchi yechib bo'lmaydigan savolni ko'raveradi.
    # Bog'lanish `tests.source = 'bank:<id>'` kaliti orqali
    # (`tools/qbank/bank_to_bot.py` shunday yozadi).
    ochirildi = db.execute(
        "DELETE FROM tests WHERE source IN (%s)"
        % ",".join("?" * len(idlar)),
        ["bank:%d" % i for i in idlar]).rowcount
    db.commit()
    print("Karantinga olindi: %d, botdan o'chirildi: %d" % (len(idlar), ochirildi))
    db.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
