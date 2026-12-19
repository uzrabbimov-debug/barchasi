"""Faza 1 / Sub-step 0.3-0.4 — poydevor tozalash va `seed()` kutubxona shartnomasi.

TEST-034 · TEST-035 · TEST-036 · TEST-037 · TEST-038
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "qbank"))

from migrations import seed_physics_method_types as SM  # noqa: E402
from migrations.seed_physics_full import OFFSET, XLSX     # noqa: E402


# ─────────────────────────── TEST-034 ───────────────────────────

def test_darvozalar_haqiqiy_bazada_toza(tmp_path):
    """TEST-034: Poydevor tozalangandan keyin `gates.py` toza o'tadi.

    Haqiqiy baza ustida ishlaydi — poydevor tozalashning butun maqsadi shu.
    Baza nusxasi olinadi, unga tegilmaydi.
    """
    asl = ROOT / "data" / "ai_ustoz.db"
    if not asl.exists():
        pytest.skip("ishchi baza yo'q")

    nusxa = tmp_path / "nusxa.db"
    sqlite3.connect(asl).execute("VACUUM INTO ?", (str(nusxa),))

    import gates as G

    conn = sqlite3.connect(nusxa)
    natijalar = G.run_all(conn, image_root=ROOT)
    conn.close()

    buzuq = {r.name: r.violations[:3] for r in natijalar if r.violations}
    assert not buzuq, f"darvozalar buzilgan: {buzuq}"


# ─────────────────────────── TEST-035 ───────────────────────────

def test_egasiz_rasm_aniqlanadi(tmp_path, monkeypatch):
    """TEST-035: diskda bor / bazada yo'q fayllar topiladi va sanoq to'g'ri."""
    from migrations import poydevor_tozalash as P

    baza = tmp_path / "t.db"
    conn = sqlite3.connect(baza)
    conn.executescript("""
        CREATE TABLE topics (id INTEGER PRIMARY KEY, subject_id INTEGER);
        CREATE TABLE tests (id INTEGER PRIMARY KEY, source TEXT);
        CREATE TABLE question_bank_v2 (
            id INTEGER PRIMARY KEY, topic_id INTEGER, image_path TEXT,
            figure_kind TEXT, latex_body TEXT, options_json TEXT, answer_key TEXT,
            status TEXT, classify_level TEXT, classify_reason TEXT,
            method_type_id INTEGER, subtopic_id INTEGER,
            qc_visual TEXT, qc_answer TEXT, qc_classify TEXT, needs_human_reason TEXT,
            image_width INTEGER, image_height INTEGER);
        INSERT INTO topics VALUES (1, 1);
        INSERT INTO question_bank_v2 (id, topic_id, image_path, figure_kind, status)
            VALUES (1, 1, 'data/qbank_v2_images/bor.jpg', 'none', 'qc_passed');
    """)
    conn.commit()
    conn.close()

    rasmlar = tmp_path / "images"
    rasmlar.mkdir()
    for nom in ("bor.jpg", "egasiz1.jpg", "egasiz2.jpg"):
        (rasmlar / nom).write_bytes(b"x")

    monkeypatch.setattr(P, "BAZA", baza)
    monkeypatch.setattr(P, "RASM_ILDIZ", rasmlar)

    conn = sqlite3.connect(baza)
    conn.row_factory = sqlite3.Row
    g = P.guruhlar(conn)
    conn.close()

    egasiz = sorted(p.name for p in g["H"])
    assert egasiz == ["egasiz1.jpg", "egasiz2.jpg"], f"noto'g'ri ro'yxat: {egasiz}"


# ─────────────────────────── seed() shartnomasi ───────────────────────────

@pytest.fixture()
def fizikasiz_baza(tmp_path):
    """Fizika fani yo'q bo'sh baza — `seed()` xato yo'lini sinash uchun."""
    baza = tmp_path / "bosh.db"
    conn = sqlite3.connect(baza)
    conn.executescript("""
        CREATE TABLE subjects (id INTEGER PRIMARY KEY, code TEXT);
        CREATE TABLE topics (id INTEGER PRIMARY KEY, subject_id INTEGER, section_no INTEGER);
        CREATE TABLE subtopics (id INTEGER PRIMARY KEY, topic_id INTEGER, source_id INTEGER);
        CREATE TABLE method_types (
            id INTEGER PRIMARY KEY, subtopic_id INTEGER, topic_id INTEGER,
            section_no INTEGER, name TEXT, canonical_template TEXT, sample_solved TEXT,
            difficulty TEXT, frequency TEXT, "order" INTEGER, source_id INTEGER,
            created_at TEXT, name_locked BOOLEAN DEFAULT 0);
        CREATE TABLE lessons (id INTEGER PRIMARY KEY, method_type_id INTEGER);
    """)
    conn.commit()
    conn.close()
    return baza


def test_seed_xatoda_raise_qiladi(fizikasiz_baza):
    """TEST-036: `sys.exit` emas, `SeedError` — chaqiruvchi jarayon tirik qoladi."""
    with pytest.raises(SM.SeedError) as xato:
        SM.seed(fizikasiz_baza)
    assert "fizika fani yo'q" in str(xato.value)


def test_seed_yoq_fayl_uchun_raise(tmp_path, fizikasiz_baza):
    """TEST-036: yo'q xlsx ham `SeedError` beradi, `SystemExit` emas."""
    with pytest.raises(SM.SeedError):
        SM.seed(fizikasiz_baza, tmp_path / "yoq.xlsx")


# ─────────────────── TEST-037 / TEST-038: haqiqiy taksonomiya ───────────────────

@pytest.fixture()
def fizikali_baza(tmp_path):
    """Haqiqiy bazadan fizika taksonomiyasi ko'chirilgan nusxa."""
    asl = ROOT / "data" / "ai_ustoz.db"
    if not asl.exists():
        pytest.skip("ishchi baza yo'q")
    nusxa = tmp_path / "fizika.db"
    sqlite3.connect(asl).execute("VACUUM INTO ?", (str(nusxa),))
    return nusxa


def _fizika_usullari(baza: Path) -> int:
    conn = sqlite3.connect(baza)
    n = conn.execute(
        """SELECT count(*) FROM method_types m JOIN topics t ON t.id = m.topic_id
            WHERE t.subject_id = 4""").fetchone()[0]
    conn.close()
    return n


def test_seed_kutilmagan_ochirishda_toxtaydi(fizikali_baza, tmp_path):
    """TEST-037: `max_deletes` oshsa `SeedError` va HECH NARSA yozilmaydi.

    `name_locked` bu himoyani bermaydi — u faqat nom yangilanishini to'sadi,
    o'chirish yo'liga umuman qaramaydi. Shuning uchun qo'riqchi kerak.
    """
    import openpyxl

    oldin = _fizika_usullari(fizikali_baza)
    assert oldin > 100, "fikstura kutilganidek emas"

    # Oxirgi 5 usul olib tashlangan xlsx
    qisqa = tmp_path / "qisqa.xlsx"
    wb = openpyxl.load_workbook(XLSX)
    ws = wb["Misol turlari"]
    ws.delete_rows(ws.max_row - 4, 5)
    wb.save(qisqa)
    wb.close()

    with pytest.raises(SM.SeedError) as xato:
        SM.seed(fizikali_baza, qisqa, max_deletes=0)
    assert "o'chirilishi kerak edi" in str(xato.value)
    assert _fizika_usullari(fizikali_baza) == oldin, "qator o'chib ketdi"


def test_seed_tashqi_conn_bilan_rollback_qilinadi(fizikali_baza):
    """TEST-038: `conn` berilsa tranzaksiya chaqiruvchiniki — `ROLLBACK` ishlaydi.

    Bu Faza 6 dagi karantin uchun asos: xlsx yozuvi, usul qo'shish va savollarni
    bog'lash bitta tranzaksiyaga sig'ishi kerak.
    """
    oldin = _fizika_usullari(fizikali_baza)

    conn = sqlite3.connect(fizikali_baza)
    conn.row_factory = sqlite3.Row
    conn.execute("BEGIN")
    conn.execute("DELETE FROM method_types WHERE id = ("
                 "SELECT m.id FROM method_types m JOIN topics t ON t.id=m.topic_id "
                 "WHERE t.subject_id=4 LIMIT 1)")
    SM.seed(fizikali_baza, conn=conn)      # commit qilmasligi shart
    conn.rollback()
    conn.close()

    assert _fizika_usullari(fizikali_baza) == oldin, \
        "seed() tashqi tranzaksiyani o'zi commit qilib yubordi"
