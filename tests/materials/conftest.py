"""Fizika import va qo'llanma testlari uchun vaqtinchalik baza.

Haqiqiy sxema (`data/ai_ustoz.db` dagi DDL) ishlatiladi — testlar hech qachon
haqiqiy bazaga tegmaydi.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]

SXEMA = """
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY, code VARCHAR(32) NOT NULL UNIQUE,
    name_uz_lat VARCHAR(128) NOT NULL, name_uz_cyr VARCHAR(128) NOT NULL,
    icon VARCHAR(8) NOT NULL DEFAULT '📚', description TEXT,
    "order" INTEGER NOT NULL DEFAULT 0, is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE topics (
    id INTEGER PRIMARY KEY, code VARCHAR(32) NOT NULL UNIQUE,
    name_uz_lat VARCHAR(128) NOT NULL, name_uz_cyr VARCHAR(128) NOT NULL,
    description TEXT, icon VARCHAR(8) NOT NULL DEFAULT '📚',
    "order" INTEGER NOT NULL DEFAULT 0,
    target_goal VARCHAR(20) NOT NULL DEFAULT 'both',
    subject_id INTEGER DEFAULT 1, section_no INTEGER DEFAULT 0,
    section VARCHAR(64)
);
CREATE TABLE subtopics (
    id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL, name VARCHAR(256) NOT NULL,
    "order" INTEGER NOT NULL DEFAULT 0, source_id INTEGER,
    -- Qism-mavzu nazariyasi keshi. Modelda bor, shu sxemada esa unutilgan
    -- edi: `select(Subtopic)` butun ob'ektni o'qiydi va ustun yo'qligida
    -- seeder «no such column: subtopics.description» bilan yiqilardi.
    description TEXT,
    created_at DATETIME NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE method_types (
    id INTEGER PRIMARY KEY, subtopic_id INTEGER NOT NULL, topic_id INTEGER NOT NULL,
    section_no INTEGER NOT NULL DEFAULT 0, name VARCHAR(300) NOT NULL,
    canonical_template TEXT, sample_solved TEXT, difficulty VARCHAR(24),
    frequency VARCHAR(48), "order" INTEGER NOT NULL DEFAULT 0, source_id INTEGER,
    created_at DATETIME NOT NULL DEFAULT (datetime('now')),
    name_locked BOOLEAN DEFAULT 0
);
CREATE TABLE lessons (
    id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL, title VARCHAR(256) NOT NULL,
    description TEXT, video_url VARCHAR(512), tg_channel_id BIGINT,
    tg_message_id BIGINT, duration_seconds INTEGER, promocode VARCHAR(64),
    required_role VARCHAR(20) NOT NULL DEFAULT 'free',
    "order" INTEGER NOT NULL DEFAULT 0, is_published BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT (datetime('now')),
    kind VARCHAR(16) DEFAULT 'main', test_id INTEGER, tg_file_id VARCHAR(256),
    method_type_id INTEGER, difficulty_level INTEGER, example_code VARCHAR(32),
    example_question TEXT, example_answer TEXT
);
CREATE TABLE question_bank_v2 (
    id INTEGER PRIMARY KEY, source_pdf TEXT NOT NULL, source_page INTEGER NOT NULL,
    source_number TEXT, source_kind TEXT NOT NULL, latex_body TEXT NOT NULL,
    stem_text TEXT NOT NULL, options_json TEXT, answer_key TEXT,
    answer_explanation TEXT, image_path TEXT, image_width INTEGER,
    image_height INTEGER, figure_kind TEXT, tg_file_id TEXT, section_no INTEGER,
    topic_id INTEGER, subtopic_id INTEGER, method_type_id INTEGER,
    classify_reason TEXT, difficulty_ball TEXT, difficulty_level TEXT,
    qc_visual TEXT, qc_answer TEXT, qc_classify TEXT, qc_notes TEXT,
    status TEXT NOT NULL DEFAULT 'draft', needs_human_reason TEXT,
    used_count INTEGER NOT NULL DEFAULT 0, priority INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')), classify_level TEXT,
    source_ref TEXT, source_book TEXT, source_page_book INTEGER, dedup_key TEXT
);
INSERT INTO subjects (id, code, name_uz_lat, name_uz_cyr, icon, "order")
    VALUES (1, 'math', 'Matematika', 'Математика', '🔢', 1);
"""

# Matematika taksonomiyasining kichik nusxasi — Excel'dagi T/r va ID lar bilan
MATEMATIKA = """
INSERT INTO topics (id, code, name_uz_lat, name_uz_cyr, subject_id, section_no, section, "order")
    VALUES (173, 'ms01_004', 'Bo''linuvchanlik', 'Bo''linuvchanlik', 1, 1,
            'Sonlar nazariyasi', 4);
INSERT INTO subtopics (id, topic_id, name, "order", source_id)
    VALUES (13, 173, 'Bo''luvchilar soni', 1, 10);
INSERT INTO method_types (id, subtopic_id, topic_id, section_no, name, "order", source_id)
    VALUES (120, 13, 173, 1, 'Bo''luvchilar sonini formula bilan topish', 1, 100);
"""


@pytest.fixture()
def baza(tmp_path) -> Path:
    """Bo'sh (faqat matematika bor) vaqtinchalik baza yo'li."""
    yol = tmp_path / "test.db"
    db = sqlite3.connect(yol)
    db.executescript(SXEMA)
    db.executescript(MATEMATIKA)
    db.commit()
    db.close()
    return yol
