"""Rasm migratsiyasi — Faza 4.

TEST-012 · TEST-013 · TEST-014 · TEST-015 · TEST-042

Eng risqli qadam: 20 900 fayl. Shuning uchun tartib
«nusxa -> tekshir -> UPDATE -> o'chir» va migratsiya qayta ishga tushiriladi.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

SXEMA = """
CREATE TABLE topics (id INTEGER PRIMARY KEY, subject_id INTEGER);
CREATE TABLE question_bank_v2 (
    id INTEGER PRIMARY KEY, topic_id INTEGER, subject_id INTEGER,
    image_path TEXT, status TEXT
);
INSERT INTO topics VALUES (10, 1), (267, 4);
"""


@pytest.fixture()
def muhit(tmp_path, monkeypatch):
    """Vaqtinchalik baza + rasm papkasi."""
    from migrations import rasm_fanlarga_ajratish as RM

    baza = tmp_path / "t.db"
    conn = sqlite3.connect(baza)
    conn.executescript(SXEMA)
    conn.commit()
    conn.close()

    rasmlar = tmp_path / "qbank_v2_images"
    rasmlar.mkdir()

    monkeypatch.setattr(RM, "BAZA", baza)
    monkeypatch.setattr(RM, "RASM_ILDIZ", rasmlar)
    return baza, rasmlar, RM


def _qator(baza: Path, qid: int, subject_id, yol: str | None):
    conn = sqlite3.connect(baza)
    conn.execute(
        "INSERT INTO question_bank_v2 (id, topic_id, subject_id, image_path, status)"
        " VALUES (?,?,?,?, 'qc_passed')",
        (qid, 10 if subject_id == 1 else 267, subject_id, yol))
    conn.commit()
    conn.close()


def _yol(baza: Path, qid: int) -> str:
    conn = sqlite3.connect(baza)
    try:
        return conn.execute(
            "SELECT image_path FROM question_bank_v2 WHERE id=?", (qid,)).fetchone()[0]
    finally:
        conn.close()


# ─────────────────────────── TEST-012 ───────────────────────────

def test_fayl_fan_papkasiga_kochadi(muhit):
    """TEST-012: fayl fan papkasiga tushadi va `image_path` yangilanadi."""
    baza, rasmlar, RM = muhit
    for qid, sid, nom in ((1, 1, "m1.jpg"), (2, 1, "m2.jpg"), (3, 4, "f1.jpg")):
        (rasmlar / nom).write_bytes(b"x" * 10)
        _qator(baza, qid, sid, f"data/qbank_v2_images/{nom}")

    n = RM.bajar(yoz=True, tozala=True)

    assert n["yangilandi"] == 3, n
    assert (rasmlar / "matematika" / "m1.jpg").exists()
    assert (rasmlar / "fizika" / "f1.jpg").exists()
    assert _yol(baza, 1) == "data/qbank_v2_images/matematika/m1.jpg"
    assert _yol(baza, 3) == "data/qbank_v2_images/fizika/f1.jpg"
    assert not [f for f in rasmlar.iterdir() if f.is_file()], "ildizda fayl qoldi"


# ─────────────────────────── TEST-013 ───────────────────────────

def test_ikkala_ajratgich_ham_ishlaydi(muhit):
    """TEST-013: bazada `\\` va `/` ikkalasi ham uchraydi (Windows/POSIX)."""
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    (rasmlar / "b.jpg").write_bytes(b"x")
    _qator(baza, 1, 1, r"data\qbank_v2_images\a.jpg")
    _qator(baza, 2, 1, "data/qbank_v2_images/b.jpg")

    n = RM.bajar(yoz=True, tozala=True)

    assert n["yangilandi"] == 2, n
    assert _yol(baza, 1) == "data/qbank_v2_images/matematika/a.jpg"
    assert _yol(baza, 2) == "data/qbank_v2_images/matematika/b.jpg"


# ─────────────────────────── TEST-014 ───────────────────────────

def test_qayta_ishga_tushirish_holatni_tuzatadi(muhit):
    """TEST-014: yarim qolgan migratsiya qayta ishga tushirilganda tugaydi.

    Jarayon o'ldirilgan holat modellashtiriladi: bir fayl allaqachon
    ko'chirilgan, baza esa hali yangilanmagan.
    """
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    (rasmlar / "b.jpg").write_bytes(b"x")
    _qator(baza, 1, 1, "data/qbank_v2_images/a.jpg")
    _qator(baza, 2, 1, "data/qbank_v2_images/b.jpg")

    # Yarim holat: a.jpg nusxasi bor, baza eski yo'lni ko'rsatadi
    (rasmlar / "matematika").mkdir()
    (rasmlar / "matematika" / "a.jpg").write_bytes(b"x")

    n = RM.bajar(yoz=True, tozala=True)

    assert n["mavjud"] == 1, "tayyor nusxa qayta ko'chirildi"
    assert n["yangilandi"] == 2
    for qid in (1, 2):
        yangi = _yol(baza, qid)
        assert "matematika/" in yangi
        assert (ILDIZ / yangi).name  # yo'l shakli to'g'ri


def test_ikkinchi_marta_ishga_tushirish_bosh(muhit):
    """TEST-014: hammasi ko'chirilgach qayta yurgizish hech narsa qilmaydi."""
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    _qator(baza, 1, 1, "data/qbank_v2_images/a.jpg")

    RM.bajar(yoz=True, tozala=True)
    n = RM.bajar(yoz=True, tozala=True)

    assert n["reja"] == 0, "allaqachon ko'chirilgan fayl rejaga tushdi"


# ─────────────────────────── TEST-015 ───────────────────────────

def test_subject_id_bosh_bolsa_toxtaydi(muhit):
    """TEST-015: `subject_id` yo'q qator butun migratsiyani to'xtatadi.

    Noto'g'ri papkaga tushgan rasmni keyin topib bo'lmaydi, shuning uchun
    «bittasini o'tkazib yuborish» xavfli.
    """
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    (rasmlar / "b.jpg").write_bytes(b"x")
    _qator(baza, 1, 1, "data/qbank_v2_images/a.jpg")
    _qator(baza, 2, None, "data/qbank_v2_images/b.jpg")

    n = RM.bajar(yoz=True, tozala=True)

    assert n["muammo"], "subject_id bo'sh qator sezilmadi"
    assert n["yangilandi"] == 0, "muammoga qaramay baza yangilandi"
    assert not (rasmlar / "matematika").exists() or \
        not list((rasmlar / "matematika").glob("*")), "fayl ko'chirildi"


def test_nomalum_fan_toxtatadi(muhit):
    """TEST-015: xaritada yo'q `subject_id` ham to'xtatadi."""
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    _qator(baza, 1, 99, "data/qbank_v2_images/a.jpg")

    n = RM.bajar(yoz=True, tozala=True)
    assert n["muammo"] and n["yangilandi"] == 0


# ─────────────────────────── TEST-042 ───────────────────────────

def test_nusxa_tekshirilmaguncha_asl_ochirilmaydi(muhit, monkeypatch):
    """TEST-042: nusxa hajmi mos kelmasa baza tegilmaydi, asl fayl qoladi."""
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x" * 100)
    _qator(baza, 1, 1, "data/qbank_v2_images/a.jpg")

    import shutil as _sh
    asl_copy = _sh.copy2

    def buzuq_copy(src, dst, *a, **k):
        Path(dst).write_bytes(b"x")      # hajmi noto'g'ri
        return dst

    monkeypatch.setattr(RM.shutil, "copy2", buzuq_copy)
    n = RM.bajar(yoz=True, tozala=True)
    monkeypatch.setattr(RM.shutil, "copy2", asl_copy)

    assert n["yangilandi"] == 0, "buzuq nusxaga qaramay baza yangilandi"
    assert n["xatolar"], "hajm nomuvofiqligi sezilmadi"
    assert (rasmlar / "a.jpg").exists(), "asl fayl o'chirildi"
    assert _yol(baza, 1) == "data/qbank_v2_images/a.jpg", "yo'l o'zgardi"


def test_tozalasiz_asl_fayl_qoladi(muhit):
    """`--tozala` berilmasa asl fayl joyida qoladi (xavfsiz standart)."""
    baza, rasmlar, RM = muhit
    (rasmlar / "a.jpg").write_bytes(b"x")
    _qator(baza, 1, 1, "data/qbank_v2_images/a.jpg")

    n = RM.bajar(yoz=True, tozala=False)

    assert n["yangilandi"] == 1
    assert n["ochirildi"] == 0
    assert (rasmlar / "a.jpg").exists(), "tozala berilmagan, lekin asl o'chirildi"
    assert (rasmlar / "matematika" / "a.jpg").exists()
