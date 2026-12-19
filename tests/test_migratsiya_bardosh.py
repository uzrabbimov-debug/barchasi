# -*- coding: utf-8 -*-
"""Migratsiyalar yo'q jadvalda yiqilmasin.

Serverda `question_bank_v2` jadvali yo'q edi va `fan_bogla` har
yangilanishda `sqlite3.OperationalError: no such table` bilan
yiqilardi. Yangilanish davom etardi, lekin ekranda traceback chiqib,
haqiqiy xatoni ko'rish qiyinlashardi.
"""
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]


def test_fan_bogla_yoq_jadvalda_yiqilmaydi(tmp_path, monkeypatch):
    baza = tmp_path / "bosh.db"
    sqlite3.connect(baza).close()      # bo'sh baza — birorta jadval yo'q

    natija = subprocess.run(
        [sys.executable, "-m", "migrations.fan_bogla"],
        cwd=ILDIZ, capture_output=True, text=True,
        env={**dict(__import__("os").environ),
             "DATABASE_URL": f"sqlite+aiosqlite:///{baza}"},
    )
    assert natija.returncode == 0, natija.stderr
    assert "Traceback" not in natija.stderr
    assert "jadvali yo'q" in natija.stdout or "Baza topilmadi" in natija.stdout


def test_manbada_qorovul_bor():
    matn = (ILDIZ / "migrations" / "fan_bogla.py").read_text(encoding="utf-8")
    assert "sqlite_master" in matn and "question_bank_v2" in matn
