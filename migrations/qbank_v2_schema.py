"""question_bank_v2 va uni to'ldirish jarayonini kuzatuvchi ledger jadvallari.

Eski `question_bank` tegilmaydi — bot pilot tasdiqlanguncha o'shandan ishlaydi.

Ishga tushirish:  python migrations/qbank_v2_schema.py
"""
from __future__ import annotations

import os
import sqlite3

DB_PATH = os.path.join("data", "ai_ustoz.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS question_bank_v2 (
    id                  INTEGER PRIMARY KEY,

    -- Manba
    source_pdf          TEXT    NOT NULL,
    source_page         INTEGER NOT NULL,
    source_number       TEXT,               -- PDF dagi savol raqami
    source_kind         TEXT    NOT NULL,   -- 'mock' | 'idc'

    -- Mazmun
    latex_body          TEXT    NOT NULL,   -- savol + variantlar, render qilinadigan LaTeX
    stem_text           TEXT    NOT NULL,   -- qidiruv uchun oddiy matn
    options_json        TEXT,               -- {"A": "...", "B": "...", ...}
    answer_key          TEXT,               -- 'A' | 'B' | 'C' | 'D'
    answer_explanation  TEXT,               -- qisqa yechim

    -- Rasm
    image_path          TEXT,               -- render qilingan JPEG
    image_width         INTEGER,
    image_height        INTEGER,
    figure_kind         TEXT,               -- 'none' | 'tikz' | 'cropped'
    tg_file_id          TEXT,

    -- Biriktirish
    section_no          INTEGER,
    topic_id            INTEGER REFERENCES topics(id),
    subtopic_id         INTEGER REFERENCES subtopics(id),
    method_type_id      INTEGER REFERENCES method_types(id),
    classify_level      TEXT,               -- 'method' | 'subtopic' | 'topic'
                        -- taksonomiyaning eng chuqur biriktirilgan darajasi.
                        -- Usul topilmasa savol tashlanmaydi: qism-mavzu, u ham
                        -- bo'lmasa mavzu darajasida saqlanadi va needs_human bo'ladi.
    classify_reason     TEXT,               -- nega shu daraja/usul tanlandi
    difficulty_ball     TEXT,               -- "2,2 ball" — manbada bo'lsa
    difficulty_level    TEXT,               -- 'oson' | "o'rta" | 'qiyin'

    -- Sifat nazorati (3 qatlam): 'pass' | 'fail' | NULL
    qc_visual           TEXT,               -- render original bilan mos keladimi
    qc_answer           TEXT,               -- javob mustaqil yechishda tasdiqlandimi
    qc_classify         TEXT,               -- biriktirish va qiyinlik to'g'rimi
    qc_notes            TEXT,

    -- Holat
    status              TEXT NOT NULL DEFAULT 'draft',
                        -- 'draft' | 'qc_passed' | 'needs_human' | 'rejected'
    needs_human_reason  TEXT,

    used_count          INTEGER NOT NULL DEFAULT 0,
    priority            INTEGER NOT NULL DEFAULT 1,   -- 1 = mock, 2 = idc
    created_at          TEXT    NOT NULL DEFAULT (datetime('now')),

    -- Quyidagilar ishchi bazaga keyinroq ALTER bilan qo'shilgan, lekin bu
    -- faylga tushmay qolgan. Natijada test fiksturasi (u shu SCHEMA dan
    -- baza yasaydi) ishlab chiqarish sxemasidan orqada qolib, `store.py` va
    -- `gates.py` testlarining 13 tasi «no such column: source_ref» bilan
    -- yiqilardi. `IF NOT EXISTS` tufayli bu yerga qo'shish mavjud bazaga
    -- ta'sir qilmaydi — faqat yangi yaratilgan bazalar to'g'ri chiqadi.
    source_ref          TEXT,      -- o'qishga qulay havola: "Kitob, 42-bet, №7"
    source_book         TEXT,      -- kitobning qisqa nomi
    source_page_book    INTEGER,   -- skanda chop etilgan bet (PDF betidan farqli)
    dedup_key           TEXT,      -- norm(latex_body) + "|" + javob qiymati

    -- Ko'p fanlilik (fizika importi, 2026-08-13). Mavjud bazaga
    -- `migrations/fizika_mock_schema.py` ALTER bilan qo'shadi; bu yerda
    -- yangi yaratilgan bazalar (va testlar) to'g'ri chiqishi uchun turadi.
    subject_id          INTEGER REFERENCES subjects(id),
    answer_kind         TEXT NOT NULL DEFAULT 'mcq',   -- 'mcq' | 'ochiq'
    method_proposal_id  INTEGER REFERENCES method_type_proposals(id),

    UNIQUE (source_pdf, source_page, source_number)
);

CREATE INDEX IF NOT EXISTS ix_qbv2_subject ON question_bank_v2 (subject_id);

-- Usul karantini: agent yangi usul YARATMAYDI, taklif qiladi.
CREATE TABLE IF NOT EXISTS method_type_proposals (
    id                 INTEGER PRIMARY KEY,
    subject_id         INTEGER NOT NULL,
    topic_id           INTEGER,
    subtopic_id        INTEGER NOT NULL,
    proposed_name      TEXT    NOT NULL,
    canonical_template TEXT,
    rationale          TEXT,
    proposer           TEXT,
    status             TEXT    NOT NULL DEFAULT 'pending',
    merged_into        INTEGER,
    created_at         TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE (subtopic_id, proposed_name)
);

CREATE INDEX IF NOT EXISTS ix_qbv2_method  ON question_bank_v2 (method_type_id);
CREATE INDEX IF NOT EXISTS ix_qbv2_status  ON question_bank_v2 (status);
CREATE INDEX IF NOT EXISTS ix_qbv2_subtopic ON question_bank_v2 (subtopic_id);

-- Ledger: har bet holati. Seans uzilsa ham qolgan joydan davom etiladi.
CREATE TABLE IF NOT EXISTS qbank_pages (
    id              INTEGER PRIMARY KEY,
    source_pdf      TEXT    NOT NULL,
    page_no         INTEGER NOT NULL,
    source_kind     TEXT    NOT NULL,       -- 'mock' | 'idc'
    status          TEXT    NOT NULL DEFAULT 'pending',
                    -- 'pending' | 'in_progress' | 'done' | 'skipped' | 'failed'
    questions_found INTEGER NOT NULL DEFAULT 0,
    questions_saved INTEGER NOT NULL DEFAULT 0,
    notes           TEXT,                   -- nega skipped/failed
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now')),

    UNIQUE (source_pdf, page_no)
);

CREATE INDEX IF NOT EXISTS ix_qbpages_status ON qbank_pages (status);
"""


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    conn.commit()

    for table in ("question_bank_v2", "qbank_pages"):
        count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} qator")
    conn.close()


if __name__ == "__main__":
    main()
