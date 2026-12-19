# -*- coding: utf-8 -*-
"""O'quv bazasini serverga ko'chirish quvuri.

Nega bu testlar kerak. 03.09.2026 da o'lchandi: serverda 630 ta
matematika savoli bor edi, lokalda 30 717 ta; fizika va tarix serverda
umuman yo'q. Sabab — savollarni ko'chiradigan quvur mavjud emasdi
(eski `import_bank` boshqa jadval bilan ishlaydi).

Quvurning uchta xossasi qat'iy tekshiriladi:

  1. Import HECH NARSANI O'CHIRMAYDI va mavjud savolni qayta yozmaydi
     (serverda qo'lda tuzatilgan savol orqaga qaytmasin).
  2. IDEMPOTENT — ikkinchi marta ishga tushirilganda hech narsa
     qo'shilmaydi. Deploy skripti uni har safar chaqirishi mumkin.
  3. Quruq yurish HAQIQIY raqam beradi. Ilgari u yangi fanlarni
     yozmagani uchun «0 savol» degan yolg'on hisobot berardi.
"""
import gzip
import json
import sqlite3
import tempfile
from pathlib import Path

import pytest

from migrations import baza_import

HOZIR = "2026-09-03 00:00:00"

SXEMA = """
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE,
    name_uz_lat TEXT NOT NULL, name_uz_cyr TEXT NOT NULL,
    icon TEXT NOT NULL, description TEXT, "order" INTEGER NOT NULL,
    is_active INTEGER NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE topics (
    id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE,
    name_uz_lat TEXT NOT NULL, name_uz_cyr TEXT NOT NULL,
    description TEXT, icon TEXT NOT NULL, "order" INTEGER NOT NULL,
    target_goal TEXT NOT NULL, subject_id INTEGER, section_no INTEGER,
    section TEXT);
CREATE TABLE subtopics (
    id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL, name TEXT NOT NULL,
    "order" INTEGER NOT NULL, source_id INTEGER, created_at TEXT NOT NULL,
    description TEXT);
CREATE TABLE method_types (
    id INTEGER PRIMARY KEY, subtopic_id INTEGER, topic_id INTEGER NOT NULL,
    section_no INTEGER NOT NULL, name TEXT NOT NULL, canonical_template TEXT,
    sample_solved TEXT, difficulty TEXT, frequency TEXT,
    "order" INTEGER NOT NULL, source_id INTEGER, created_at TEXT NOT NULL,
    name_locked INTEGER DEFAULT 0, cognitive_level TEXT, test_kind TEXT,
    ball_official REAL);
CREATE TABLE tests (
    id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL,
    question_text TEXT NOT NULL, options TEXT NOT NULL,
    correct_option_id TEXT NOT NULL, explanation TEXT NOT NULL,
    difficulty INTEGER NOT NULL, source TEXT NOT NULL,
    is_premium_only INTEGER NOT NULL, is_published INTEGER NOT NULL,
    is_ai_generated INTEGER NOT NULL, total_attempts INTEGER NOT NULL,
    correct_attempts INTEGER NOT NULL, created_at TEXT NOT NULL,
    method_type_id INTEGER);
"""

PAKET = {
    "versiya": 1,
    "fanlar": [
        {"code": "math", "name_uz_lat": "Matematika", "name_uz_cyr": "М",
         "icon": "🧮", "description": None, "order": 1, "is_active": 1},
        {"code": "physics", "name_uz_lat": "Fizika", "name_uz_cyr": "Ф",
         "icon": "⚛️", "description": None, "order": 2, "is_active": 1},
    ],
    "mavzular": [
        {"code": "m1", "name_uz_lat": "Algebra", "name_uz_cyr": "А",
         "description": None, "icon": "📐", "order": 1, "target_goal": "both",
         "section_no": 1, "section": "Sonlar", "fan_kodi": "math"},
        {"code": "f1", "name_uz_lat": "Kinematika", "name_uz_cyr": "К",
         "description": None, "icon": "⚛️", "order": 1, "target_goal": "both",
         "section_no": 1, "section": "Mexanika", "fan_kodi": "physics"},
    ],
    "qismlar": [
        {"mavzu_kodi": "m1", "name": "Kvadrat tenglama", "order": 1,
         "source_id": 10, "description": None},
        {"mavzu_kodi": "f1", "name": "Tezlik", "order": 1,
         "source_id": 20, "description": None},
    ],
    "usullar": [
        {"mavzu_kodi": "m1", "qism_src": 10, "name": "Diskriminant",
         "canonical_template": None, "sample_solved": None,
         "difficulty": None, "frequency": None, "order": 1,
         "source_id": 100, "section_no": 1, "cognitive_level": None,
         "test_kind": None, "ball_official": None},
        {"mavzu_kodi": "f1", "qism_src": 20, "name": "O'rtacha tezlik",
         "canonical_template": None, "sample_solved": None,
         "difficulty": None, "frequency": None, "order": 1,
         "source_id": 100, "section_no": 1, "cognitive_level": None,
         "test_kind": None, "ball_official": None},
    ],
    "savollar": [
        {"mavzu_kodi": "m1", "qism_src": 10, "usul_nomi": "Diskriminant",
         "question_text": "Yangi matematika savoli", "options": "[]",
         "correct_option_id": "A", "explanation": "—", "difficulty": 1,
         "source": "bank", "is_premium_only": 0},
        {"mavzu_kodi": "f1", "qism_src": 20, "usul_nomi": "O'rtacha tezlik",
         "question_text": "Fizika savoli", "options": "[]",
         "correct_option_id": "B", "explanation": "—", "difficulty": 1,
         "source": "bank", "is_premium_only": 0},
        {"mavzu_kodi": "m1", "qism_src": 10, "usul_nomi": "Diskriminant",
         "question_text": "Serverda bor savol", "options": "[]",
         "correct_option_id": "C", "explanation": "IMPORTDAN", "difficulty": 1,
         "source": "bank", "is_premium_only": 0},
    ],
}


@pytest.fixture()
def server_bazasi(tmp_path, monkeypatch):
    """Serverdagidek: faqat matematika, bitta savol, qism/usul yo'q."""
    yol = tmp_path / "server.db"
    c = sqlite3.connect(yol)
    c.executescript(SXEMA)
    c.execute('INSERT INTO subjects (code, name_uz_lat, name_uz_cyr, icon, '
              '"order", is_active, created_at) '
              'VALUES ("math","Matematika","М","🧮",1,1,?)', (HOZIR,))
    c.execute('INSERT INTO topics (code, name_uz_lat, name_uz_cyr, icon, '
              '"order", target_goal, subject_id, section_no) '
              'VALUES ("m1","Algebra","А","📐",1,"both",1,0)')
    c.execute("INSERT INTO tests (topic_id, question_text, options, "
              "correct_option_id, explanation, difficulty, source, "
              "is_premium_only, is_published, is_ai_generated, "
              "total_attempts, correct_attempts, created_at) "
              "VALUES (1,'Serverda bor savol','[]','C','SERVERNIKI',"
              "1,'seed',0,1,0,0,0,?)", (HOZIR,))
    c.commit()
    c.close()

    manba = tmp_path / "baza_export.json.gz"
    with gzip.open(manba, "wt", encoding="utf-8") as f:
        json.dump(PAKET, f, ensure_ascii=False)
    monkeypatch.setattr(baza_import, "MANBA", manba)
    return yol


def _sanoq(yol: Path) -> dict:
    c = sqlite3.connect(yol)
    try:
        return {t: c.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                for t in ("subjects", "topics", "subtopics",
                          "method_types", "tests")}
    finally:
        c.close()


def test_yangi_fan_va_savollar_qoshiladi(server_bazasi):
    baza_import.bajar(yoz=True, baza=server_bazasi)
    n = _sanoq(server_bazasi)
    assert n["subjects"] == 2, "fizika qo'shilmadi"
    assert n["topics"] == 2
    assert n["subtopics"] == 2
    assert n["method_types"] == 2
    assert n["tests"] == 3, "yangi savollar qo'shilmadi"


def test_mavjud_savol_qayta_yozilmaydi(server_bazasi):
    """Serverda qo'lda tuzatilgan savol import bilan orqaga qaytmasin."""
    baza_import.bajar(yoz=True, baza=server_bazasi)
    c = sqlite3.connect(server_bazasi)
    izoh = c.execute("SELECT explanation FROM tests "
                     "WHERE question_text='Serverda bor savol'").fetchone()[0]
    c.close()
    assert izoh == "SERVERNIKI", "mavjud savol ustiga yozildi"


def test_idempotent(server_bazasi):
    baza_import.bajar(yoz=True, baza=server_bazasi)
    birinchi = _sanoq(server_bazasi)
    n = baza_import.bajar(yoz=True, baza=server_bazasi)
    assert sum(n[k] for k in ("fan", "mavzu", "qism", "usul", "savol")) == 0
    assert _sanoq(server_bazasi) == birinchi


def test_quruq_yurish_haqiqiy_raqam_beradi(server_bazasi):
    """Yolg'on «0 savol» hisoboti qaytmasin."""
    quruq = baza_import.bajar(yoz=False, baza=server_bazasi)
    oldin = _sanoq(server_bazasi)
    haqiqiy = baza_import.bajar(yoz=True, baza=server_bazasi)

    for kalit in ("fan", "mavzu", "qism", "usul", "savol"):
        assert quruq[kalit] == haqiqiy[kalit], (
            f"quruq yurish {kalit} bo'yicha {quruq[kalit]} dedi, "
            f"aslida {haqiqiy[kalit]} qo'shildi")
    assert quruq["otkazildi"] == 0


def test_quruq_yurish_bazaga_tegmaydi(server_bazasi):
    oldin = _sanoq(server_bazasi)
    baza_import.bajar(yoz=False, baza=server_bazasi)
    assert _sanoq(server_bazasi) == oldin


def test_bolim_raqami_toldiriladi(server_bazasi):
    """Mavjud mavzuda `section_no=0` bo'lsa — video paneli uni ko'rsatmaydi."""
    baza_import.bajar(yoz=True, baza=server_bazasi)
    c = sqlite3.connect(server_bazasi)
    no = c.execute("SELECT section_no FROM topics WHERE code='m1'").fetchone()[0]
    c.close()
    assert no == 1, "bo'lim raqami to'ldirilmadi"

# ── Eski sxemali server ─────────────────────────────────────────
#
# 03.09.2026: serverda import `method_types has no column named
# cognitive_level` bilan yiqildi va BITTA ham savol ko'chmadi.
# Serverdagi jadval lokalnikidan eski edi.

ESKI_SXEMA = SXEMA.replace(
    "name_locked INTEGER DEFAULT 0, cognitive_level TEXT, test_kind TEXT,",
    "name_locked INTEGER DEFAULT 0,").replace(
    "\n    ball_official REAL);", "\n    source_note TEXT);")


@pytest.fixture()
def eski_server(tmp_path, monkeypatch):
    """Serverdagidek eski sxema: `method_types` da yangi ustunlar yo'q."""
    yol = tmp_path / "eski.db"
    c = sqlite3.connect(yol)
    c.executescript(ESKI_SXEMA)
    c.execute('INSERT INTO subjects (code, name_uz_lat, name_uz_cyr, icon, '
              '"order", is_active, created_at) '
              'VALUES ("math","Matematika","М","🧮",1,1,?)', (HOZIR,))
    c.commit()
    c.close()

    manba = tmp_path / "baza_export.json.gz"
    with gzip.open(manba, "wt", encoding="utf-8") as f:
        json.dump(PAKET, f, ensure_ascii=False)
    monkeypatch.setattr(baza_import, "MANBA", manba)
    return yol


def test_eski_sxemada_ham_ishlaydi(eski_server):
    """Yangi ustun yo'q bo'lsa — usiz yoziladi, import yiqilmaydi."""
    c = sqlite3.connect(eski_server)
    ustunlar = {r[1] for r in c.execute("PRAGMA table_info(method_types)")}
    c.close()
    assert "cognitive_level" not in ustunlar, "sinov sxemasi eski emas"

    n = baza_import.bajar(yoz=True, baza=eski_server)
    assert "xato" not in n
    assert n["savol"] == 3, "savollar ko'chmadi"

    c = sqlite3.connect(eski_server)
    try:
        assert c.execute("SELECT count(*) FROM method_types").fetchone()[0] == 2
        assert c.execute("SELECT count(*) FROM tests").fetchone()[0] == 3
    finally:
        c.close()
