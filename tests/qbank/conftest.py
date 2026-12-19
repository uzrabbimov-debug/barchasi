"""Test bazasi: haqiqiy schema, minimal taksonomiya."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "qbank"))

TAXONOMY = """
CREATE TABLE topics (
    id INTEGER PRIMARY KEY, code TEXT, name_uz_lat TEXT, name_uz_cyr TEXT,
    description TEXT, icon TEXT, "order" INTEGER, target_goal TEXT,
    subject_id INTEGER, section_no INTEGER, section TEXT
);
CREATE TABLE subtopics (
    id INTEGER PRIMARY KEY, topic_id INTEGER, name TEXT,
    "order" INTEGER, source_id INTEGER, created_at TEXT
);
CREATE TABLE method_types (
    id INTEGER PRIMARY KEY, subtopic_id INTEGER, topic_id INTEGER,
    section_no INTEGER, name TEXT, canonical_template TEXT, sample_solved TEXT,
    difficulty TEXT, frequency TEXT, "order" INTEGER, source_id INTEGER,
    created_at TEXT, name_locked BOOLEAN
);
INSERT INTO topics (id, name_uz_lat, subject_id, section_no)
    VALUES (183, 'Qisqa ko''paytirish formulalari', 1, 2);
INSERT INTO subtopics (id, topic_id, name) VALUES (45, 183, '(a±b)², a²−b²');
INSERT INTO method_types (id, subtopic_id, topic_id, section_no, name, difficulty)
    VALUES (432, 45, 183, 2, 'Kvadratlar ayirmasi bilan ifodani soddalashtirish', 'O''rta (3/5)');
"""


@pytest.fixture()
def store(tmp_path, monkeypatch):
    """`store` modulini vaqtinchalik bazaga va rasm papkasiga yo'naltiradi."""
    import store as S
    import subject as SUBJ

    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(TAXONOMY)
    schema = (ROOT / "migrations" / "qbank_v2_schema.py").read_text(encoding="utf-8")
    body = schema.split('SCHEMA = """', 1)[1].split('"""', 1)[0]
    conn.executescript(body)
    conn.commit()
    conn.close()

    monkeypatch.setattr(S, "DB_PATH", db_path)
    monkeypatch.setattr(S, "IMAGE_DIR", tmp_path / "images")
    # Rasm yo'li endi `subject.image_dir()` orqali yasaladi. Bu qator
    # bo'lmasa testlar HAQIQIY `data/qbank_v2_images/` ga yozadi.
    monkeypatch.setattr(SUBJ, "RASM_ILDIZ", tmp_path / "images")
    return S


@pytest.fixture()
def payload():
    """QC dan o'tadigan to'g'ri savol payloadi."""
    return {
        "source_pdf": "test.pdf",
        "source_page": 1,
        "source_number": "5",
        "source_kind": "mock",
        "latex_body": "Soddalashtiring: $(a+b)(a-b)$\n",
        "stem_text": "Soddalashtiring: (a+b)(a-b)",
        "options": {"A": "a^2-b^2", "B": "a^2+b^2"},
        "answer_key": "A",
        "answer_explanation": "Kvadratlar ayirmasi formulasi.",
        "figure_kind": "none",
        "method_type_id": 432,
        "classify_reason": "Bevosita kvadratlar ayirmasi formulasi qo'llanadi.",
        "difficulty_ball": "1,3 ball",
        "difficulty_level": "oson",
        "qc_visual": "pass",
        "qc_answer": "pass",
        "qc_classify": "pass",
    }
