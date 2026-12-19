"""Fizika importi uchun migratsiya testlari.

TEST-039 (zaxira izchilligi) — Faza 1.
TEST-008 … TEST-011 (sxema kengaytmasi) — Faza 2.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _sanoqlar(baza: Path) -> dict[str, int]:
    conn = sqlite3.connect(baza)
    try:
        jadvallar = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        return {t: conn.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
                for t in jadvallar}
    finally:
        conn.close()


# ─────────────────────────── TEST-039 ───────────────────────────

def test_vacuum_into_zaxirasi_izchil(tmp_path):
    """TEST-039: WAL faol va yozilmagan tranzaksiya bor bo'lganda ham zaxira izchil.

    Nega `VACUUM INTO`, oddiy fayl nusxasi emas: `store.py` va `claim.py`
    bazani doimiy WAL rejimiga qo'yadi (`PRAGMA journal_mode=WAL`). WAL da
    `.db` faylining o'zi so'nggi tranzaksiyalarni saqlamaydi — ular `-wal`
    faylida turadi. Ya'ni oddiy nusxa yirtiq bo'lishi mumkin.
    """
    manba = tmp_path / "manba.db"
    conn = sqlite3.connect(manba)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
        CREATE TABLE a (id INTEGER PRIMARY KEY, x TEXT);
        CREATE TABLE b (id INTEGER PRIMARY KEY, y INTEGER);
    """)
    conn.executemany("INSERT INTO a (x) VALUES (?)", [(f"q{i}",) for i in range(500)])
    conn.executemany("INSERT INTO b (y) VALUES (?)", [(i,) for i in range(300)])
    conn.commit()

    # WAL da hali checkpoint bo'lmagan yozuv — oddiy fayl nusxasi buni yo'qotardi
    conn.execute("INSERT INTO a (x) VALUES ('wal-dagi-yozuv')")
    conn.commit()
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"

    zaxira = tmp_path / "zaxira.db"
    conn.execute("VACUUM INTO ?", (str(zaxira),))
    conn.close()

    nusxa = sqlite3.connect(zaxira)
    try:
        assert nusxa.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert nusxa.execute(
            "SELECT count(*) FROM a WHERE x='wal-dagi-yozuv'").fetchone()[0] == 1, \
            "WAL dagi so'nggi yozuv zaxiraga tushmagan"
    finally:
        nusxa.close()

    assert _sanoqlar(manba) == _sanoqlar(zaxira), "qator sanoqlari mos kelmadi"


def test_ishchi_zaxira_mavjud_va_butun():
    """Sub-step 0.1 natijasi: haqiqiy zaxira olingan va izchil."""
    # Zaxiralar `data/` ildizidan `data/zaxira/` ga ko'chirildi (disk
    # tozalash paytida). Ikkala joy ham qaraladi — aks holda fayl joyida
    # tursa ham test «zaxira yo'q» deb yiqiladi va haqiqiy yo'qotishni
    # soxta ogohlantirishdan ajratib bo'lmaydi.
    nomzodlar = [
        ROOT / "data" / "zaxira" / "ai_ustoz_backup_20260813_fizika_mock.db",
        ROOT / "data" / "ai_ustoz_backup_20260813_fizika_mock.db",
    ]
    asl = ROOT / "data" / "ai_ustoz.db"
    if not asl.exists():
        pytest.skip("ishchi baza yo'q")

    zaxira = next((y for y in nomzodlar if y.exists()), None)
    assert zaxira is not None, (
        "zaxira topilmadi. Qaralgan joylar:\n  "
        + "\n  ".join(str(y) for y in nomzodlar))

    conn = sqlite3.connect(zaxira)
    try:
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    finally:
        conn.close()

    # Zaxira ish BOSHLANISHIDAN oldingi holatni saqlaydi. Keyingi fazalar
    # yangi jadval qo'shadi (masalan `method_type_proposals`), shuning uchun
    # to'plamlar teng bo'lishi SHART EMAS — zaxiradagi har bir jadval
    # bugungi bazada ham borligi tekshiriladi (hech narsa yo'qolmagan).
    jadval_z = set(_sanoqlar(zaxira))
    jadval_a = set(_sanoqlar(asl))
    yoqolgan = jadval_z - jadval_a
    assert not yoqolgan, f"zaxirada bor, bugungi bazada yo'q jadval: {yoqolgan}"


# ═══════════════════ Faza 2: sxema kengaytmasi ═══════════════════

BOSH_SXEMA = """
CREATE TABLE subjects (id INTEGER PRIMARY KEY, code TEXT);
CREATE TABLE topics (id INTEGER PRIMARY KEY, subject_id INTEGER, section_no INTEGER);
CREATE TABLE subtopics (id INTEGER PRIMARY KEY, topic_id INTEGER, source_id INTEGER);
CREATE TABLE method_types (id INTEGER PRIMARY KEY, topic_id INTEGER, source_id INTEGER);
CREATE TABLE question_bank_v2 (
    id INTEGER PRIMARY KEY, source_pdf TEXT, source_page INTEGER,
    source_number TEXT, source_kind TEXT, latex_body TEXT, stem_text TEXT,
    options_json TEXT, answer_key TEXT, image_path TEXT, figure_kind TEXT,
    section_no INTEGER, topic_id INTEGER, subtopic_id INTEGER,
    method_type_id INTEGER, classify_level TEXT, status TEXT
);
INSERT INTO subjects VALUES (1,'math'), (4,'physics');
INSERT INTO topics VALUES (10, 1, 2), (267, 4, 1);
INSERT INTO question_bank_v2 (id, topic_id, status) VALUES
    (1, 10, 'qc_passed'), (2, 10, 'qc_passed'), (3, 267, 'qc_passed'),
    (4, NULL, 'needs_human');
"""


@pytest.fixture()
def sxemali_baza(tmp_path, monkeypatch):
    """Migratsiyani vaqtinchalik bazaga yo'naltiradi."""
    from migrations import fizika_mock_schema as FM

    baza = tmp_path / "t.db"
    conn = sqlite3.connect(baza)
    conn.executescript(BOSH_SXEMA)
    conn.commit()
    conn.close()
    monkeypatch.setattr(FM, "BAZA", baza)
    return baza, FM


def _ustunlar(baza: Path) -> set[str]:
    conn = sqlite3.connect(baza)
    try:
        return {r[1] for r in conn.execute("PRAGMA table_info(question_bank_v2)")}
    finally:
        conn.close()


def test_subject_id_topics_dan_toldiriladi(sxemali_baza):
    """TEST-008: mavjud qatorlarga `subject_id` `topics` dan yoziladi."""
    baza, FM = sxemali_baza
    FM.bajar(yoz=True)

    conn = sqlite3.connect(baza)
    try:
        got = dict(conn.execute(
            "SELECT id, subject_id FROM question_bank_v2 ORDER BY id"))
    finally:
        conn.close()
    assert got[1] == 1 and got[2] == 1, "matematika qatorlari noto'g'ri"
    assert got[3] == 4, "fizika qatori noto'g'ri"
    assert got[4] is None, "topic_id yo'q qatorda subject_id to'ldirilgan"


def test_migratsiya_idempotent(sxemali_baza):
    """TEST-009: ikkinchi marta ishga tushirish xato bermaydi va o'zgartirmaydi."""
    baza, FM = sxemali_baza
    FM.bajar(yoz=True)
    birinchi = _ustunlar(baza)

    n = FM.bajar(yoz=True)

    assert n["qoshilgan_ustun"] == [], "ustun ikkinchi marta qo'shildi"
    assert n["backfill"] == 0, "backfill ikkinchi marta ishladi"
    assert _ustunlar(baza) == birinchi


def test_answer_kind_standart_mcq(sxemali_baza):
    """TEST-010: mavjud qatorlarning hammasi `'mcq'` bo'lib qoladi."""
    baza, FM = sxemali_baza
    FM.bajar(yoz=True)

    conn = sqlite3.connect(baza)
    try:
        turlar = [r[0] for r in conn.execute(
            "SELECT DISTINCT answer_kind FROM question_bank_v2")]
    finally:
        conn.close()
    assert turlar == ["mcq"], f"kutilmagan answer_kind: {turlar}"


def test_takliflar_jadvali_va_relyatsion_boglanish(sxemali_baza):
    """TEST-011: karantin jadvali + `method_proposal_id` ustuni.

    Bog'lanish JSON ro'yxat orqali EMAS: `store.save_question`
    `INSERT OR REPLACE` ishlatadi, u qatorni DELETE+INSERT qilib `id` ni
    o'zgartiradi — JSON dagi id lar osilib qolardi.
    """
    baza, FM = sxemali_baza
    FM.bajar(yoz=True)

    assert "method_proposal_id" in _ustunlar(baza)

    conn = sqlite3.connect(baza)
    try:
        ustun = {r[1] for r in conn.execute("PRAGMA table_info(method_type_proposals)")}
        assert {"subtopic_id", "proposed_name", "status", "merged_into"} <= ustun
        assert "question_ids" not in ustun, "JSON bog'lanish qolib ketgan"

        conn.execute("INSERT INTO method_type_proposals (subject_id, subtopic_id, "
                     "proposed_name) VALUES (4, 1, 'Nisbiy tezlik')")
        conn.commit()
        holat = conn.execute(
            "SELECT status FROM method_type_proposals").fetchone()[0]
        assert holat == "pending", f"standart holat {holat!r}"

        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO method_type_proposals (subject_id, subtopic_id, "
                         "proposed_name) VALUES (4, 1, 'Nisbiy tezlik')")
    finally:
        conn.close()


def test_ishchi_bazada_subject_id_toliq():
    """Ishchi bazada `subject_id` bo'sh qolmagan va `topics` bilan mos."""
    asl = ROOT / "data" / "ai_ustoz.db"
    if not asl.exists():
        pytest.skip("ishchi baza yo'q")
    conn = sqlite3.connect(asl)
    try:
        ustun = {r[1] for r in conn.execute("PRAGMA table_info(question_bank_v2)")}
        if "subject_id" not in ustun:
            pytest.skip("migratsiya hali qo'llanmagan")
        bosh = conn.execute("SELECT count(*) FROM question_bank_v2 "
                            "WHERE subject_id IS NULL").fetchone()[0]
        nomuvofiq = conn.execute(
            """SELECT count(*) FROM question_bank_v2 q JOIN topics t ON t.id=q.topic_id
                WHERE q.subject_id <> t.subject_id""").fetchone()[0]
    finally:
        conn.close()
    assert bosh == 0, f"{bosh} qatorda subject_id bo'sh"
    assert nomuvofiq == 0, f"{nomuvofiq} qatorda subject_id topics bilan mos emas"
