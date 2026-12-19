# -*- coding: utf-8 -*-
"""Bitta mavzuning qism mavzulari va misol turlarini chop etadi.

Yangi mavzuni ko'chirishdan oldin taksonomiyani ko'rish uchun:
qaysi turlar allaqachon bor, qaysi tartib raqamda turibdi.

    python tools/qbank/taksonomiya_korish.py 66
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("topic", type=int, help="bazadagi mavzu id")
    a = p.parse_args()

    con = sqlite3.connect(BAZA)
    con.row_factory = sqlite3.Row
    nom = con.execute("SELECT name_uz_lat FROM topics WHERE id=?",
                      (a.topic,)).fetchone()
    print("%d — %s" % (a.topic, nom[0] if nom else "?"))
    for q in con.execute('SELECT id, "order", name FROM subtopics '
                         'WHERE topic_id=? ORDER BY "order"', (a.topic,)):
        print("\n  qism %d (id %d) — %s" % (q["order"], q["id"], q["name"]))
        for t in con.execute('SELECT "order", name FROM method_types '
                             'WHERE subtopic_id=? ORDER BY "order"',
                             (q["id"],)):
            print("     %2d  %s" % (t["order"], t["name"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
