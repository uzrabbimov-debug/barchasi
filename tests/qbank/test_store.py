"""Saqlash va QC qoidalari: sifatsiz savol botga chiqmasligi kafolati."""
from __future__ import annotations

import sqlite3

import pytest


def test_qc_failure_marks_needs_human(store, payload):
    """VC-005 / TEST-005: QC o'tmagan savol botga chiqmaydi."""
    payload["qc_answer"] = "fail"
    result = store.save_question(payload)

    assert result["status"] == "needs_human"
    assert "qc_answer" in (result["reason"] or "")

    conn = store.db()
    row = conn.execute("SELECT status FROM question_bank_v2").fetchone()
    assert row["status"] == "needs_human"


def test_unknown_method_type_rejected(store, payload):
    """VC-006 / TEST-006: noma'lum usul turi rad etiladi, qator yozilmaydi."""
    payload["method_type_id"] = 999999

    with pytest.raises(store.QuestionValidationError, match="999999"):
        store.save_question(payload)

    conn = store.db()
    assert conn.execute("SELECT count(*) c FROM question_bank_v2").fetchone()["c"] == 0


def test_missing_required_field_rejected(store, payload):
    """VC-007 / TEST-007: majburiy maydon yo'q -> xato, maydon nomi ko'rsatiladi."""
    del payload["answer_key"]

    with pytest.raises(store.QuestionValidationError, match="answer_key"):
        store.save_question(payload)

    conn = store.db()
    assert conn.execute("SELECT count(*) c FROM question_bank_v2").fetchone()["c"] == 0


def test_resave_does_not_duplicate(store, payload):
    """VC-008 / TEST-008: bir savolni qayta saqlash nusxa yaratmaydi."""
    store.save_question(payload)
    payload["answer_key"] = "B"
    store.save_question(payload)

    conn = store.db()
    rows = conn.execute("SELECT answer_key FROM question_bank_v2").fetchall()
    assert len(rows) == 1
    assert rows[0]["answer_key"] == "B"


def test_passing_question_is_stored_complete(store, payload):
    """VC-010 asosi: QC o'tgan savolda majburiy maydonlar to'la yoziladi."""
    result = store.save_question(payload)
    assert result["status"] == "qc_passed"

    conn = store.db()
    row = conn.execute(
        "SELECT latex_body, image_path, answer_key, method_type_id, classify_reason, "
        "topic_id, subtopic_id, section_no FROM question_bank_v2"
    ).fetchone()

    assert all(row[k] for k in row.keys()), dict(row)
    assert row["topic_id"] == 183
    assert row["subtopic_id"] == 45
    assert row["section_no"] == 2


def test_overflowing_question_marked_needs_human(store, payload):
    """Chekkadan chiqib kesilgan savol botga chiqmaydi."""
    payload["latex_body"] = (
        r"\[ \frac{1}{\cos x \cos 3x} + \frac{1}{\cos 3x \cos 5x} + \ldots + "
        r"\frac{1}{\cos 2023x \cos 2025x} \]"
    )
    result = store.save_question(payload)

    assert result["status"] == "needs_human"
    assert "chekka" in (result["reason"] or "").lower()


def test_mark_page_updates_ledger(store):
    """VC-009 / TEST-009: ledger holati yangilanadi."""
    conn = store.db()
    conn.execute(
        "INSERT INTO qbank_pages (source_pdf, page_no, source_kind) VALUES (?, ?, ?)",
        ("test.pdf", 7, "mock"),
    )
    conn.commit()

    store.mark_page("test.pdf", 7, "done", found=5, saved=4, notes="tekshirildi")

    row = store.db().execute(
        "SELECT status, questions_found, questions_saved, notes "
        "FROM qbank_pages WHERE source_pdf=? AND page_no=?", ("test.pdf", 7)
    ).fetchone()

    assert row["status"] == "done"
    assert row["questions_found"] == 5
    assert row["questions_saved"] == 4
    assert row["notes"] == "tekshirildi"


def test_saves_at_subtopic_level_when_no_method_fits(store, payload):
    """Usul topilmasa savol tashlanmaydi — qism-mavzu darajasida saqlanadi."""
    del payload["method_type_id"]
    payload["subtopic_id"] = 45
    payload["qc_classify"] = "fail"          # ekspert ko'rigi uchun

    result = store.save_question(payload)
    assert result["level"] == "subtopic"
    assert result["status"] == "needs_human"

    row = store.db().execute(
        "SELECT section_no, topic_id, subtopic_id, method_type_id, classify_level "
        "FROM question_bank_v2"
    ).fetchone()
    assert row["section_no"] == 2
    assert row["topic_id"] == 183
    assert row["subtopic_id"] == 45
    assert row["method_type_id"] is None
    assert row["classify_level"] == "subtopic"


def test_saves_at_topic_level_when_no_subtopic_fits(store, payload):
    """Qism-mavzu ham mos kelmasa — mavzu darajasida saqlanadi."""
    del payload["method_type_id"]
    payload["topic_id"] = 183
    payload["qc_classify"] = "fail"

    result = store.save_question(payload)
    assert result["level"] == "topic"

    row = store.db().execute(
        "SELECT section_no, topic_id, subtopic_id, classify_level FROM question_bank_v2"
    ).fetchone()
    assert row["section_no"] == 2
    assert row["topic_id"] == 183
    assert row["subtopic_id"] is None
    assert row["classify_level"] == "topic"


def test_no_taxonomy_at_all_is_rejected(store, payload):
    """Hech qanday taksonomiyasiz savol qabul qilinmaydi."""
    del payload["method_type_id"]

    with pytest.raises(store.QuestionValidationError, match="Taksonomiya"):
        store.save_question(payload)


def test_ochiq_subtopic_usul_qism_mavzusini_almashtiradi(store):
    """Tarixda ba'zi usullar (Y-2, jadval, Eyler-Venn, xarita) har qism
    mavzuga emas, har MAVZUGA bittadan biriktirilgan va mavzuning
    birinchi qism mavzusida turadi. Ochiq berilgan `subtopic_id` o'sha
    mavzu ichida bo'lsa — u ustun turadi.

    Ochiq berilmasa xatti-harakat O'ZGARMAYDI (matematika/fizika yo'li).
    """
    S = store
    conn = sqlite3.connect(S.DB_PATH)
    conn.row_factory = sqlite3.Row
    # Sinov ma'lumotini TESTNING O'ZI yaratadi. Ilgari bu yerda
    # `pytest.skip` bor edi va test jimgina o'tkazib yuborilardi —
    # ya'ni hech narsani qo'riqlamasdi.
    conn.execute("INSERT INTO subtopics (id, topic_id, name)"
                 " VALUES (46, 183, 'Ikkinchi qism mavzu')")
    conn.execute("INSERT INTO topics (id, name_uz_lat, subject_id, section_no)"
                 " VALUES (184, 'Boshqa mavzu', 1, 2)")
    conn.execute("INSERT INTO subtopics (id, topic_id, name)"
                 " VALUES (47, 184, 'Begona qism mavzu')")
    conn.commit()

    # Ochiq berilmasa — usulniki (45)
    n = S.resolve_taxonomy(conn, {"method_type_id": 432})
    assert n["subtopic_id"] == 45

    # Ochiq berilsa va ayni mavzuda bo'lsa — o'sha (46)
    n = S.resolve_taxonomy(conn, {"method_type_id": 432, "subtopic_id": 46})
    assert n["subtopic_id"] == 46
    assert n["topic_id"] == 183
    assert n["level"] == "method"

    # Boshqa mavzuning qism mavzusi — ziddiyat, jimgina qabul qilinmaydi
    with pytest.raises(S.QuestionValidationError):
        S.resolve_taxonomy(conn, {"method_type_id": 432, "subtopic_id": 47})

    # Mavjud bo'lmagan qism mavzu ham aniq xato beradi
    with pytest.raises(S.QuestionValidationError):
        S.resolve_taxonomy(conn, {"method_type_id": 432, "subtopic_id": 9999})
    conn.close()
