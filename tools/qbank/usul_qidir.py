# -*- coding: utf-8 -*-
"""Usul turini kalit so'z bo'yicha qidiradi — savolni biriktirish uchun.

1692 fizika usuli bor; ularni ko'z bilan varaqlab bo'lmaydi. Bu vosita
savol matnidan kalit so'zlarni olib mos usullarni ko'rsatadi.

Baholash: usul nomi + kanonik shablon + qism mavzu nomi bo'yicha so'z
mosligi. Aniq javob bermaydi — NOMZODLARNI ko'rsatadi, tanlash agentning
ishi. Shuning uchun `classify_reason` majburiy: nega aynan shu usul.

    python tools/qbank/usul_qidir.py "impuls kinetik energiya"
    python tools/qbank/usul_qidir.py --mavzu 277 "kondensator"
    python tools/qbank/usul_qidir.py --fan 4 --limit 15 "linza tasvir"
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path("data/ai_ustoz.db")

# Qidiruvda foyda bermaydigan so'zlar
STOP = {
    "toping", "aniqlang", "qanday", "qancha", "necha", "bo'lsa", "bolsa",
    "teng", "berilgan", "rasmda", "quyidagi", "uchun", "bilan", "ning",
    "agar", "ushbu", "shu", "bir", "ikki", "hosil", "keltirilgan", "marta",
    "vaqt", "jism", "jismning", "qiymatini", "topilsin", "nima",
}


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.row_factory = sqlite3.Row
    return conn


def _sozlar(matn: str) -> list[str]:
    s = re.sub(r"[^a-zA-Zа-яА-ЯёЁ'ʻ0-9\s]", " ", matn.lower())
    return [w for w in s.split() if len(w) > 3 and w not in STOP]


def _oxak(s: str) -> str:
    """Qo'shimchalarni qo'pol kesish: «tezlikni» ~ «tezlik»."""
    return s[:6]


def qidir(matn: str, fan: int | None = 4, mavzu: int | None = None,
          limit: int = 12) -> list[sqlite3.Row]:
    conn = db()
    try:
        shart = ["1=1"]
        args: list = []
        if mavzu:
            shart.append("m.topic_id = ?")
            args.append(mavzu)
        elif fan:
            shart.append("t.subject_id = ?")
            args.append(fan)

        rows = conn.execute(
            f"""SELECT m.id, m.name, m.canonical_template, m.difficulty,
                       m.topic_id, m.subtopic_id, t.name_uz_lat AS mavzu,
                       s.name AS qism
                  FROM method_types m
                  JOIN topics t ON t.id = m.topic_id
                  LEFT JOIN subtopics s ON s.id = m.subtopic_id
                 WHERE {' AND '.join(shart)}""", args).fetchall()

        kalitlar = {_oxak(w) for w in _sozlar(matn)}
        if not kalitlar:
            return []

        baholangan = []
        for r in rows:
            hovuz = " ".join(filter(None, (r["name"], r["canonical_template"],
                                           r["qism"], r["mavzu"]))).lower()
            hovuz_kalit = {_oxak(w) for w in _sozlar(hovuz)}
            mos = kalitlar & hovuz_kalit
            if not mos:
                continue
            # Usul nomidagi moslik og'irroq baholanadi
            nom_kalit = {_oxak(w) for w in _sozlar(r["name"] or "")}
            ball = len(mos) + 2 * len(kalitlar & nom_kalit)
            baholangan.append((ball, mos, r))

        baholangan.sort(key=lambda x: (-x[0], x[2]["id"]))
        return [(b, m, r) for b, m, r in baholangan[:limit]]
    finally:
        conn.close()


def main() -> int:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Usul turini qidirish")
    p.add_argument("matn", help="savol matni yoki kalit so'zlar")
    p.add_argument("--fan", type=int, default=4)
    p.add_argument("--mavzu", type=int, default=None, help="topic_id bilan cheklash")
    p.add_argument("--limit", type=int, default=12)
    a = p.parse_args()

    natija = qidir(a.matn, a.fan, a.mavzu, a.limit)
    if not natija:
        print("Mos usul topilmadi. Kalit so'zlarni o'zgartirib ko'ring yoki "
              "usul karantiniga taklif yozing.")
        return 1
    for ball, mos, r in natija:
        print(f"[{r['id']:5}] ball={ball:2}  mavzu {r['topic_id']} / qism {r['subtopic_id']}")
        print(f"        {r['name']}")
        if r["canonical_template"]:
            print(f"        shablon: {r['canonical_template'][:76]}")
        print(f"        {r['mavzu']} -> {r['qism']}")
        print(f"        mos so'z: {sorted(mos)}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
