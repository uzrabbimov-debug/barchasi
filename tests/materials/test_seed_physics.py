"""Fizika taksonomiyasi importi — 1-faza, Test Suite 1."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from yordam import ulan

ILDIZ = Path(__file__).resolve().parents[2]


# ─────────────────── TEST-004 / VC-014 ───────────────────
# Matematika seeder'i fizika qatorlarini o'chirmaydi.

def _fizika_qatorlari(yol: Path) -> None:
    """Bazaga bir nechta fizika qatorini qo'yadi (import natijasining nusxasi)."""
    db = ulan(yol)
    db.execute("INSERT INTO subjects (id, code, name_uz_lat, name_uz_cyr, icon, "
               '"order", is_active) VALUES (4, ?, ?, ?, ?, 4, 0)',
               ("physics", "Fizika", "Физика", "⚛️"))
    db.execute('INSERT INTO topics (id, code, name_uz_lat, name_uz_cyr, subject_id, '
               'section_no, section, "order") VALUES (900, ?, ?, ?, 4, 1, ?, 1)',
               ("fz01_001", "Kinematika", "Кинематика", "I. Mexanika"))
    db.execute('INSERT INTO subtopics (id, topic_id, name, "order", source_id) '
               "VALUES (900, 900, ?, 1, 10001)", ("Mexanik harakat",))
    db.execute("INSERT INTO method_types (id, subtopic_id, topic_id, section_no, "
               'name, "order", source_id) VALUES (900, 900, 900, 1, ?, 1, 10001)',
               ("Yo'l va ko'chish tengligi",))
    db.commit()
    db.close()


def _seeder_ishlat(modul: str, yol: Path) -> subprocess.CompletedProcess:
    """Seeder'ni alohida jarayonda, vaqtinchalik bazaga qaratib ishlatadi."""
    muhit = dict(os.environ)
    muhit["DATABASE_URL"] = f"sqlite+aiosqlite:///{yol.as_posix()}"
    muhit["PYTHONPATH"] = str(ILDIZ)
    muhit["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, "-m", modul], cwd=ILDIZ, env=muhit,
                          capture_output=True, text=True, errors="replace")


def test_matematika_seederi_fizikani_ochirmaydi(baza):
    """TEST-004 · VC-014.

    Matematika seeder'i "eskirgan" usul turlarini o'chiradi. Fizika usullari
    uning Excel'ida yo'q — chegaralanmasa, hammasi o'chib ketadi.
    """
    _fizika_qatorlari(baza)

    natija = _seeder_ishlat("migrations.seed_method_types", baza)
    assert natija.returncode == 0, (
        f"seeder yiqildi:\nstdout: {natija.stdout}\nstderr: {natija.stderr}")

    db = ulan(baza)
    qolgan = db.execute("SELECT id, source_id, name FROM method_types "
                        "WHERE topic_id = 900").fetchall()
    db.close()

    assert len(qolgan) == 1, (
        "matematika seeder'i fizika usulini o'chirib yubordi "
        f"(qolgani: {[dict(r) for r in qolgan]})")
    assert qolgan[0]["id"] == 900, "fizika usulining id'si o'zgardi"
    assert qolgan[0]["source_id"] == 10001, "fizika usulining source_id'si o'zgardi"
