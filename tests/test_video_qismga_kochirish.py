# -*- coding: utf-8 -*-
"""`migrations/videoni_qismga_kochirish.py` — bog'lash va arxivlash.

Skript serverdagi 39 ta videoga tegadi, shuning uchun uchta xatti-harakat
alohida qo'riqlanadi:

  · quruq yurish HECH NARSANI o'zgartirmaydi,
  · usul turiga bog'langan video ARXIVLANMAYDI — qismga ko'chadi,
  · `--qaytar` sarlavha va `is_published` ni AYNAN tiklaydi.
"""
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[1]
SKRIPT = "migrations.videoni_qismga_kochirish"


def _baza_yasa(yol: Path) -> None:
    con = sqlite3.connect(yol)
    con.executescript("""
        CREATE TABLE subtopics (id INTEGER PRIMARY KEY, topic_id INTEGER,
                                name TEXT, "order" INTEGER);
        CREATE TABLE method_types (id INTEGER PRIMARY KEY, subtopic_id INTEGER,
                                   topic_id INTEGER, name TEXT);
        CREATE TABLE lessons (id INTEGER PRIMARY KEY, topic_id INTEGER,
                              subtopic_id INTEGER, method_type_id INTEGER,
                              test_id INTEGER, title TEXT, kind TEXT,
                              is_published INTEGER, tg_file_id TEXT,
                              video_url TEXT, tg_message_id INTEGER);

        INSERT INTO subtopics VALUES (11, 1, 'Birinchi qism', 1);
        INSERT INTO method_types VALUES (21, 11, 1, 'Usul A');

        -- 1: usulga bog'langan video → qismga ko'chishi kerak
        INSERT INTO lessons VALUES (1, 1, NULL, 21, NULL,
                                    'Usul videosi', 'micro', 1, 'AAA', NULL, NULL);
        -- 2: yetim mavzu videosi → arxivlanishi kerak
        INSERT INTO lessons VALUES (2, 1, NULL, NULL, NULL,
                                    'Mavzu videosi', 'main', 1, 'BBB', NULL, NULL);
        -- 3: allaqachon qismga bog'langan → tegilmasin
        INSERT INTO lessons VALUES (3, 1, 11, NULL, NULL,
                                    'Qism videosi', 'main', 1, 'CCC', NULL, NULL);
        -- 4: savolga bog'langan → arxivlanmasin
        INSERT INTO lessons VALUES (4, 1, NULL, NULL, 99,
                                    'Savol videosi', 'micro', 1, 'DDD', NULL, NULL);
        -- 5: video EMAS — AI matnli darsning keshi, tegilmasin
        INSERT INTO lessons VALUES (5, 1, NULL, NULL, NULL,
                                    'Matnli dars', 'text', 1, NULL, NULL, NULL);
    """)
    con.commit()
    con.close()


def _yurit(yol: Path, *bayroqlar):
    return subprocess.run(
        [sys.executable, "-m", SKRIPT, "--baza", str(yol), *bayroqlar],
        cwd=ILDIZ, capture_output=True, text=True, encoding="utf-8",
        errors="replace")


def _holat(yol: Path) -> dict:
    con = sqlite3.connect(yol)
    con.row_factory = sqlite3.Row
    qatorlar = {r["id"]: dict(r)
                for r in con.execute("SELECT * FROM lessons")}
    con.close()
    return qatorlar


@pytest.fixture()
def baza(tmp_path):
    yol = tmp_path / "ai_ustoz.db"
    _baza_yasa(yol)
    return yol


def test_quruq_yurish_ozgartirmaydi(baza):
    oldin = _holat(baza)
    n = _yurit(baza)
    assert n.returncode == 0, n.stderr
    assert _holat(baza) == oldin


def test_usul_videosi_qismga_kochadi(baza, monkeypatch, tmp_path):
    n = _yurit(baza, "--apply")
    assert n.returncode == 0, n.stderr
    holat = _holat(baza)
    # Usulga bog'langan video qismini oldi va e'londa qoldi
    assert holat[1]["subtopic_id"] == 11
    assert holat[1]["is_published"] == 1
    # Yetim mavzu videosi arxivlandi, lekin o'chirilmadi
    assert holat[2]["is_published"] == 0
    assert holat[2]["title"].startswith("[arxiv]")
    assert holat[2]["tg_file_id"] == "BBB"
    # Qismga bog'langani va savolga bog'langani tegilmadi
    assert holat[3]["is_published"] == 1
    assert holat[3]["title"] == "Qism videosi"
    assert holat[4]["is_published"] == 1
    # Matnli dars keshi video emas — arxivlanmasin, aks holda AI matnni
    # har safar qaytadan yozadi
    assert holat[5]["is_published"] == 1
    assert holat[5]["title"] == "Matnli dars"


def test_qaytar_aynan_tiklaydi(baza):
    oldin = _holat(baza)
    assert _yurit(baza, "--apply").returncode == 0
    assert _holat(baza) != oldin
    assert _yurit(baza, "--qaytar").returncode == 0
    assert _holat(baza) == oldin


def test_ustun_yoq_bolsa_tushuntiradi(tmp_path):
    """Bot hali ishga tushmagan bo'lsa — traceback emas, izoh."""
    yol = tmp_path / "eski.db"
    con = sqlite3.connect(yol)
    con.executescript("""
        CREATE TABLE method_types (id INTEGER PRIMARY KEY, subtopic_id INTEGER);
        CREATE TABLE lessons (id INTEGER PRIMARY KEY, title TEXT);
    """)
    con.commit()
    con.close()
    n = _yurit(yol)
    assert n.returncode == 0
    assert "subtopic_id" in n.stdout
    assert "Traceback" not in n.stderr


def test_bosh_baza_yiqilmaydi(tmp_path):
    n = _yurit(tmp_path / "yoq.db")
    assert n.returncode == 0
    assert "Baza topilmadi" in n.stdout
