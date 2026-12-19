# -*- coding: utf-8 -*-
"""Savolni boshqa misol turiga (va shu bilan boshqa mavzuga) ko'chiradi.

Qo'llanma tayyorlash jarayonida savol boshqa mavzuga tegishli ekani
aniqlansa, uni qo'lda o'chirish emas, shu vosita bilan ko'chirish kerak:
`topic_id`, `subtopic_id`, `section_no` ham yangi turga moslanadi va
o'zgarish `classify_reason` ga yozib qo'yiladi.

Ishlatish:
    python tools/materials/kochir.py 21835 --tur 1234 --sabab "prerekvizit"
    python tools/materials/kochir.py --qidir "to'la kvadrat"
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"


def ulan(yozish: bool = False) -> sqlite3.Connection:
    db = sqlite3.connect(BAZA if yozish else f"file:{BAZA}?mode=ro", uri=not yozish)
    db.row_factory = sqlite3.Row
    return db


def qidir(matn: str, nechta: int = 25) -> None:
    """Misol turlarini nomi bo'yicha qidiradi — mos joyni topish uchun."""
    db = ulan()
    rows = db.execute("""
        select m.id, m.name, m.difficulty, t.id tid, t.name_uz_lat tnom,
               s.name snom
        from method_types m
        join topics t on t.id = m.topic_id
        join subtopics s on s.id = m.subtopic_id
        where m.name like ? or s.name like ?
        order by t."order", m."order" limit ?""",
        (f"%{matn}%", f"%{matn}%", nechta)).fetchall()
    for r in rows:
        print(f"mt={r['id']:<5} topic={r['tid']:<4} {r['tnom'][:34]:<36} "
              f"| {r['name'][:44]}")
    if not rows:
        print("mos misol turi topilmadi")


def kochir(savol_id: int, yangi_tur: int, sabab: str) -> None:
    db = ulan(yozish=True)
    q = db.execute("select id, method_type_id, topic_id, classify_reason "
                   "from question_bank_v2 where id=?", (savol_id,)).fetchone()
    if not q:
        sys.exit(f"savol {savol_id} topilmadi")
    m = db.execute("select id, topic_id, subtopic_id, section_no, name "
                   "from method_types where id=?", (yangi_tur,)).fetchone()
    if not m:
        sys.exit(f"misol turi {yangi_tur} topilmadi")

    izoh = "ko'chirildi: mt %s -> %s (%s)" % (q["method_type_id"], yangi_tur, sabab)
    db.execute("""update question_bank_v2
                  set method_type_id=?, topic_id=?, subtopic_id=?, section_no=?,
                      status='qc_passed', needs_human_reason=NULL,
                      classify_reason = coalesce(classify_reason || ' | ', '') || ?
                  where id=?""",
               (yangi_tur, m["topic_id"], m["subtopic_id"], m["section_no"],
                izoh, savol_id))
    db.commit()
    print(f"savol {savol_id}: mavzu {q['topic_id']} -> {m['topic_id']}, "
          f"tur {q['method_type_id']} -> {yangi_tur} ({m['name'][:40]})")
    db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Savolni boshqa misol turiga ko'chiradi")
    p.add_argument("savol_id", nargs="?", type=int)
    p.add_argument("--tur", type=int, help="yangi method_type_id")
    p.add_argument("--sabab", default="mavzuga mos emas")
    p.add_argument("--qidir", help="misol turini nomi bo'yicha qidirish")
    a = p.parse_args()

    if a.qidir:
        qidir(a.qidir)
    elif a.savol_id and a.tur:
        kochir(a.savol_id, a.tur, a.sabab)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
