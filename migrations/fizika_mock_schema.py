# -*- coding: utf-8 -*-
"""Fizika mock importi uchun sxema kengaytmasi (Faza 2 / Sub-step 1.2).

Uchta o'zgarish:

1. `question_bank_v2.subject_id` — fan ANIQ ustunga chiqadi.
   Ilgari fan faqat `topic_id -> topics.subject_id` orqali bilinardi. Bu
   mo'rt: `topic_id IS NULL` bo'lgan qatorda JOIN uziladi, darvozalar esa
   rasm qaysi fan papkasida turishini bilishi shart. Mavjud 20 949 qator
   `topics` dan to'ldiriladi.

2. `question_bank_v2.answer_kind` — `'mcq'` | `'ochiq'`.
   Mock testning 36-45 savollari variantsiz (630 birlikning 165 tasi).
   Standart `'mcq'`, ya'ni mavjud qatorlar o'zgarishsiz qoladi.

3. `method_type_proposals` + `question_bank_v2.method_proposal_id` —
   usul karantini. Agent yangi usul YARATMAYDI, taklif qiladi; partiya
   oxirida bitta jarayon takliflarni birlashtirib xlsx va bazaga birga
   yozadi. Bog'lanish RELYATSION ustun orqali, JSON ro'yxat orqali emas:
   `store.save_question` `INSERT OR REPLACE` ishlatadi, u konflikt qatorini
   DELETE+INSERT qiladi va `id` o'zgaradi — JSON dagi id lar osilib qolardi.

Idempotent: har `ALTER` dan oldin `PRAGMA table_info` tekshiriladi.

MATEMATIKA O'ZGARMAYDI: bu migratsiya faqat ustun qo'shadi va `subject_id`
ni to'ldiradi. Savol mazmuni (`latex_body`, `options_json`, `answer_key`),
holati va `tests` jadvali tegilmaydi.

Ishlatish:
    python migrations/fizika_mock_schema.py            # quruq yurish
    python migrations/fizika_mock_schema.py --apply
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

TAKLIFLAR = """
CREATE TABLE IF NOT EXISTS method_type_proposals (
    id                 INTEGER PRIMARY KEY,
    subject_id         INTEGER NOT NULL REFERENCES subjects(id),
    topic_id           INTEGER REFERENCES topics(id),
    subtopic_id        INTEGER NOT NULL REFERENCES subtopics(id),

    proposed_name      TEXT    NOT NULL,   -- agent taklif qilgan usul nomi
    canonical_template TEXT,               -- masalan "S = v*t"
    rationale          TEXT,               -- nega mavjud 1692 usuldan biri emas
    proposer           TEXT,               -- qaysi agent/partiya

    status             TEXT    NOT NULL DEFAULT 'pending',
                       -- 'pending' | 'merged' | 'rejected'
    merged_into        INTEGER REFERENCES method_types(id),
    created_at         TEXT    NOT NULL DEFAULT (datetime('now')),

    -- Bir xil qism mavzuda bir xil nomli taklif ikki marta yozilmaydi.
    -- DIQQAT: bu faqat AYNAN bir xil satrni to'sadi. «Nisbiy tezlik» va
    -- «Tezliklarni qo'shish» kabi ma'nodosh dublikatlarni birlashtirish
    -- qadami hal qiladi, bu cheklov emas.
    UNIQUE (subtopic_id, proposed_name)
);

CREATE INDEX IF NOT EXISTS ix_taklif_status ON method_type_proposals (status);
"""

USTUNLAR = [
    ("subject_id", "INTEGER REFERENCES subjects(id)"),
    ("answer_kind", "TEXT NOT NULL DEFAULT 'mcq'"),
    ("method_proposal_id", "INTEGER REFERENCES method_type_proposals(id)"),
]

INDEKSLAR = [
    ("ix_qbv2_subject", "CREATE INDEX IF NOT EXISTS ix_qbv2_subject "
                        "ON question_bank_v2 (subject_id)"),
    ("ix_qbv2_taklif", "CREATE INDEX IF NOT EXISTS ix_qbv2_taklif "
                       "ON question_bank_v2 (method_proposal_id)"),
]


def bor_ustunlar(conn: sqlite3.Connection, jadval: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({jadval})")}


def bajar(yoz: bool) -> dict:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = {"qoshilgan_ustun": [], "backfill": 0, "taklif_jadvali": False,
         "nomuvofiq": 0}
    try:
        mavjud = bor_ustunlar(conn, "question_bank_v2")
        for nom, tur in USTUNLAR:
            if nom in mavjud:
                continue
            n["qoshilgan_ustun"].append(nom)
            if yoz:
                conn.execute(
                    f"ALTER TABLE question_bank_v2 ADD COLUMN {nom} {tur}")

        n["taklif_jadvali"] = "method_type_proposals" not in {
            r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
        if yoz:
            conn.executescript(TAKLIFLAR)
            for _, sql in INDEKSLAR:
                conn.execute(sql)

        # `subject_id` backfill — faqat bo'sh qatorlar
        if yoz and "subject_id" in bor_ustunlar(conn, "question_bank_v2"):
            cur = conn.execute(
                """UPDATE question_bank_v2
                      SET subject_id = (SELECT t.subject_id FROM topics t
                                         WHERE t.id = question_bank_v2.topic_id)
                    WHERE subject_id IS NULL AND topic_id IS NOT NULL""")
            n["backfill"] = cur.rowcount
        else:
            n["backfill"] = conn.execute(
                """SELECT count(*) FROM question_bank_v2
                    WHERE topic_id IS NOT NULL""").fetchone()[0]

        # Denormalizatsiya nazorati: `subject_id` `topics` bilan mos kelishi
        if "subject_id" in bor_ustunlar(conn, "question_bank_v2"):
            n["nomuvofiq"] = conn.execute(
                """SELECT count(*) FROM question_bank_v2 q JOIN topics t
                            ON t.id = q.topic_id
                    WHERE q.subject_id IS NOT NULL
                      AND q.subject_id <> t.subject_id""").fetchone()[0]

        if yoz:
            conn.commit()
        return n
    finally:
        conn.close()


def main() -> int:
    p = argparse.ArgumentParser(description="Fizika mock sxema kengaytmasi")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()

    n = bajar(a.apply)
    print("Rejim:", "BAJARILDI" if a.apply else "quruq yurish (--apply bilan)")
    print("  qo'shiladigan ustun :", n["qoshilgan_ustun"] or "yo'q (allaqachon bor)")
    print("  method_type_proposals:",
          "yaratiladi" if n["taklif_jadvali"] else "allaqachon bor")
    print("  subject_id backfill :", n["backfill"])
    if n["nomuvofiq"]:
        print(f"  !! {n['nomuvofiq']} qatorda subject_id topics bilan mos emas")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
