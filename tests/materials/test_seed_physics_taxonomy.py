"""Fizika taksonomiyasi importi — TEST-001, 002, 003, 005, 006."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from yordam import ulan

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from migrations import seed_physics_full, seed_physics_method_types  # noqa: E402

OFFSET = 10000


@pytest.fixture()
def yuklangan(baza):
    """To'liq fizika taksonomiyasi yuklangan baza."""
    seed_physics_full.seed(baza)
    seed_physics_method_types.seed(baza)
    return baza


# ─────────────────── TEST-001 · VC-001..007 ───────────────────

def test_fan_qatori_yaratiladi(yuklangan):
    """VC-001, VC-002: `physics` fani, is_active=0 (kontent 2-fazada)."""
    db = ulan(yuklangan)
    fan = db.execute("SELECT * FROM subjects WHERE code='physics'").fetchone()
    db.close()
    assert fan is not None, "physics fani yaratilmadi"
    assert fan["order"] == 4
    assert fan["is_active"] == 0, "kontent tayyor bo'lmaguncha fan yopiq turishi kerak"


def test_taksonomiya_sanoqlari(yuklangan):
    """VC-003, VC-004, VC-005: sanoqlar Excel manbasiga teng bo'lsin.

    Usullar soni qotirilmaydi -- taksonomiya Excel fayli yangilanadi
    (1692 -> 3130 bo'lgani kabi). Tekshiriladigan narsa: bazaga Exceldagi
    barcha qator tushgani.
    """
    db = ulan(yuklangan)
    fan_id = db.execute("SELECT id FROM subjects WHERE code='physics'").fetchone()["id"]
    mavzu = db.execute("SELECT COUNT(*) c FROM topics WHERE subject_id=?",
                       (fan_id,)).fetchone()["c"]
    qism = db.execute("SELECT COUNT(*) c FROM subtopics s JOIN topics t "
                      "ON t.id=s.topic_id WHERE t.subject_id=?", (fan_id,)).fetchone()["c"]
    usul = db.execute("SELECT COUNT(*) c FROM method_types m JOIN topics t "
                      "ON t.id=m.topic_id WHERE t.subject_id=?", (fan_id,)).fetchone()["c"]
    db.close()
    assert (mavzu, qism) == (22, 134)
    assert usul == len(seed_physics_method_types.varaq()),         "Exceldagi usullarning hammasi bazaga tushmagan"


def test_bolim_va_kod(yuklangan):
    """VC-006, VC-007: section/section_no (I..V → 1..5) va `fz<NN>_<MMM>` kodi."""
    db = ulan(yuklangan)
    birinchi = db.execute("SELECT * FROM topics WHERE code='fz01_001'").fetchone()
    bolimlar = db.execute(
        "SELECT DISTINCT section_no, section FROM topics t "
        "JOIN subjects s ON s.id=t.subject_id WHERE s.code='physics' "
        "ORDER BY section_no").fetchall()
    db.close()

    assert birinchi is not None, "fz01_001 kodli mavzu yo'q"
    assert birinchi["name_uz_lat"] == "1. Kinematika"
    assert birinchi["section_no"] == 1
    assert birinchi["section"] == "I. Mexanika"
    assert [b["section_no"] for b in bolimlar] == [1, 2, 3, 4, 5]
    assert bolimlar[4]["section"] == "V. Kvant, atom va yadro fizikasi"


# ─────────────────── TEST-005 · VC-008, VC-009 ───────────────────

def test_usul_maydonlari_excel_dan(yuklangan):
    """Kanonik shablon, namunaviy misol, qiyinlik, chastota ko'chiriladi."""
    db = ulan(yuklangan)
    m = db.execute("SELECT * FROM method_types WHERE source_id=?",
                   (OFFSET + 1,)).fetchone()
    topic_section = db.execute("SELECT section_no FROM topics WHERE id=?",
                               (m["topic_id"],)).fetchone()["section_no"]
    db.close()

    assert m["name"] == "Bir tomonlama to'g'ri harakatda yo'l va ko'chish tengligi"
    assert m["canonical_template"], "kanonik shablon bo'sh"
    assert m["sample_solved"], "namunaviy ishlangan misol bo'sh"
    assert m["difficulty"] == "Oson (1/5)"
    assert m["frequency"], "chastota bo'sh"
    assert m["section_no"] == topic_section, "section_no topic'nikiga mos emas"


# ─────────────────── TEST-003 · VC-012, VC-013 ───────────────────

def test_source_id_offseti(yuklangan):
    """Fizika source_id lari 10000 dan katta — matematika bilan to'qnashmaydi."""
    db = ulan(yuklangan)
    eng_kichik_qism = db.execute(
        "SELECT MIN(s.source_id) m FROM subtopics s JOIN topics t ON t.id=s.topic_id "
        "JOIN subjects sub ON sub.id=t.subject_id WHERE sub.code='physics'").fetchone()["m"]
    eng_kichik_usul = db.execute(
        "SELECT MIN(m.source_id) m FROM method_types m JOIN topics t ON t.id=m.topic_id "
        "JOIN subjects sub ON sub.id=t.subject_id WHERE sub.code='physics'").fetchone()["m"]
    db.close()
    assert eng_kichik_qism == OFFSET + 1
    assert eng_kichik_usul == OFFSET + 1


def test_matematika_qatorlari_tegilmaydi(yuklangan):
    """Import matematika taksonomiyasini o'zgartirmaydi."""
    db = ulan(yuklangan)
    t = db.execute("SELECT * FROM topics WHERE id=173").fetchone()
    s = db.execute("SELECT * FROM subtopics WHERE id=13").fetchone()
    m = db.execute("SELECT * FROM method_types WHERE id=120").fetchone()
    db.close()
    assert t["code"] == "ms01_004" and t["subject_id"] == 1
    assert s["source_id"] == 10 and s["topic_id"] == 173
    assert m["source_id"] == 100 and m["topic_id"] == 173


# ─────────────────── TEST-002 · VC-010 ───────────────────

def test_idempotent(yuklangan):
    """Ikkinchi ishga tushirish sanoq va id larni o'zgartirmaydi."""
    db = ulan(yuklangan)
    oldin = {
        "topics": db.execute("SELECT id, code FROM topics ORDER BY id").fetchall(),
        "subtopics": db.execute("SELECT id, source_id FROM subtopics ORDER BY id").fetchall(),
        "method_types": db.execute(
            "SELECT id, source_id FROM method_types ORDER BY id").fetchall(),
    }
    db.close()

    seed_physics_full.seed(yuklangan)
    seed_physics_method_types.seed(yuklangan)

    db = ulan(yuklangan)
    keyin = {
        "topics": db.execute("SELECT id, code FROM topics ORDER BY id").fetchall(),
        "subtopics": db.execute("SELECT id, source_id FROM subtopics ORDER BY id").fetchall(),
        "method_types": db.execute(
            "SELECT id, source_id FROM method_types ORDER BY id").fetchall(),
    }
    db.close()

    for jadval in oldin:
        assert [tuple(r) for r in oldin[jadval]] == [tuple(r) for r in keyin[jadval]], \
            f"{jadval}: qayta import id larni o'zgartirdi"


# ─────────────────── TEST-006 · VC-011 ───────────────────

def test_name_locked_hurmat_qilinadi(yuklangan):
    """Mutaxassis tahrirlagan nom qayta yozilmaydi, qolgan maydonlar yangilanadi."""
    db = ulan(yuklangan)
    db.execute("UPDATE method_types SET name='QO''LDA TAHRIRLANGAN', name_locked=1, "
               "canonical_template='eski' WHERE source_id=?", (OFFSET + 1,))
    db.commit()
    db.close()

    seed_physics_method_types.seed(yuklangan)

    db = ulan(yuklangan)
    m = db.execute("SELECT * FROM method_types WHERE source_id=?",
                   (OFFSET + 1,)).fetchone()
    db.close()
    assert m["name"] == "QO'LDA TAHRIRLANGAN", "qulflangan nom qayta yozildi"
    assert m["canonical_template"] != "eski", "qolgan maydonlar yangilanmadi"
