# -*- coding: utf-8 -*-
"""IDC-1 mavzulari uchun bazadagi misol turlari sonini ko'rsatadi.

`idc_alg_usul_qosh.py --yoz` yurgizilgandan keyin yozuv haqiqatan
bazaga tushganini tekshirish uchun.

    python tools/qbank/idc1_usul_hisobi.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# IDC-1 ning 1--5-mavzulari. Bazada ular `ms01_*` kodli 62--66-mavzular
# (reyestrdagi 170--174 eski raqamlar, izohi
# `tools/materials/andoza/idc_alg_boblar.baza_topic` da).
MAVZULAR = (62, 63, 64, 65, 66)


def main() -> int:
    con = sqlite3.connect(BAZA)
    con.row_factory = sqlite3.Row
    jadvallar = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    print("jadvallar: %s" % ", ".join(sorted(jadvallar)))
    print()
    for topic in MAVZULAR:
        nom = con.execute("SELECT name_uz_lat FROM topics WHERE id=?",
                          (topic,)).fetchone()
        jami = con.execute(
            "SELECT COUNT(1) FROM method_types m "
            "JOIN subtopics s ON s.id=m.subtopic_id WHERE s.topic_id=?",
            (topic,)).fetchone()[0]
        print("%d  %-52s usul: %d"
              % (topic, (nom[0] if nom else "?")[:52], jami))
        for r in con.execute(
                'SELECT s."order" AS qism, COUNT(1) AS n '
                "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
                'WHERE s.topic_id=? GROUP BY s."order" ORDER BY s."order"',
                (topic,)):
            print("     qism %d: %d" % (r["qism"], r["n"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
