"""Bot chegarasi — TEST-055, TEST-056. Faza 2.

`bank_to_bot.nomzodlar()` bankdan botga qaysi savollar o'tishini hal qiladi.
Ikki narsa qo'riqlanadi:
  1. Ochiq javobli savol (fizika mock 36-45) botga CHIQMAYDI.
  2. Matematika tanlovi o'zgarmaydi (ustuvor cheklov).
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools"))
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import bank_to_bot as B  # noqa: E402

SXEMA = """
CREATE TABLE topics (id INTEGER PRIMARY KEY, subject_id INTEGER);
CREATE TABLE method_types (id INTEGER PRIMARY KEY, topic_id INTEGER);
CREATE TABLE tests (id INTEGER PRIMARY KEY, source TEXT);
CREATE TABLE question_bank_v2 (
    id INTEGER PRIMARY KEY, latex_body TEXT, options_json TEXT, answer_key TEXT,
    answer_explanation TEXT, difficulty_level TEXT, topic_id INTEGER,
    method_type_id INTEGER, status TEXT, qc_visual TEXT, qc_answer TEXT,
    qc_classify TEXT, figure_kind TEXT, answer_kind TEXT
);
INSERT INTO topics VALUES (10, 1), (267, 4);
"""

MCQ = ('{"A": "1", "B": "2"}', "A")


def _qator(qid, topic, answer_kind="mcq", options=MCQ[0], key=MCQ[1],
           figure="none"):
    return (qid, "Savol matni", options, key, "Yechim", "oson", topic, None,
            "qc_passed", "pass", "pass", "pass", figure, answer_kind)


@pytest.fixture()
def baza(tmp_path):
    conn = sqlite3.connect(tmp_path / "t.db")
    conn.row_factory = sqlite3.Row
    conn.executescript(SXEMA)
    conn.executemany(
        "INSERT INTO question_bank_v2 (id, latex_body, options_json, answer_key,"
        " answer_explanation, difficulty_level, topic_id, method_type_id, status,"
        " qc_visual, qc_answer, qc_classify, figure_kind, answer_kind)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            _qator(1, 10),                                    # matematika MCQ
            _qator(2, 267),                                   # fizika MCQ
            _qator(3, 267, answer_kind="ochiq", options=None, key="4√3"),
            _qator(4, 267, answer_kind="ochiq", options="{}", key="12"),
        ])
    conn.commit()
    return conn


def test_ochiq_savol_botga_chiqmaydi(baza):
    """TEST-055: `answer_kind='ochiq'` savollar tanlovga kirmaydi."""
    idlar = {r["id"] for r in B.nomzodlar(baza, None, None)}
    assert 3 not in idlar and 4 not in idlar, \
        f"ochiq savol botga chiqdi: {idlar}"
    assert idlar == {1, 2}, f"kutilmagan tanlov: {idlar}"


def test_mcq_savollar_otadi(baza):
    """Ochiq savol filtri MCQ savollarni to'sib qo'ymaydi."""
    idlar = {r["id"] for r in B.nomzodlar(baza, 4, None)}
    assert idlar == {2}, f"fizika MCQ savoli tanlovdan tushib qoldi: {idlar}"


def test_eski_bazada_answer_kind_null_bolsa_otadi(tmp_path):
    """`answer_kind` NULL bo'lgan qator (migratsiyadan oldingi) chiqib ketmaydi.

    `COALESCE(q.answer_kind, 'mcq')` shuning uchun kerak — aks holda
    migratsiya qo'llanmagan bazada butun bank botdan yo'qolardi.
    """
    conn = sqlite3.connect(tmp_path / "eski.db")
    conn.row_factory = sqlite3.Row
    conn.executescript(SXEMA)
    conn.execute(
        "INSERT INTO question_bank_v2 (id, latex_body, options_json, answer_key,"
        " topic_id, status, qc_visual, qc_answer, qc_classify, figure_kind,"
        " answer_kind) VALUES (1,'S','{\"A\":\"1\",\"B\":\"2\"}','A',10,"
        "'qc_passed','pass','pass','pass','none',NULL)")
    conn.commit()
    assert {r["id"] for r in B.nomzodlar(conn, None, None)} == {1}


# ─────────────────── TEST-056: matematika o'zgarmaydi ───────────────────

def test_matematika_tanlovi_etalonga_mos():
    """TEST-056: botdagi matematika savollari to'plami etalondagidek.

    Bu ustuvor cheklovning bot tarafidagi qo'riqchisi. Etalon Faza 1 da
    olingan; fizika importi bu sonni o'zgartirmasligi shart.
    """
    import json
    etalon_yol = (ILDIZ / "tasks" / "task-2026-08-13-fizika-mock-import" /
                  "matematika-etalon.json")
    if not etalon_yol.exists() or not (ILDIZ / "data" / "ai_ustoz.db").exists():
        pytest.skip("etalon yoki ishchi baza yo'q")

    import matematika_etalon as ME
    etalon = json.loads(etalon_yol.read_text(encoding="utf-8"))["bot_tanlovi"]
    conn = ME.db()
    try:
        hozir = ME.bot_tanlovi(conn)
    finally:
        conn.close()

    assert hozir["yetkazilgan_soni"] == etalon["yetkazilgan_soni"], (
        f"botdagi matematika savollari soni o'zgardi: "
        f"{etalon['yetkazilgan_soni']} -> {hozir['yetkazilgan_soni']}")
    assert hozir["yetkazilgan_sha"] == etalon["yetkazilgan_sha"], \
        "botdagi matematika savollarining aynan to'plami o'zgardi"
    assert hozir["nomzod_soni"] == etalon["nomzod_soni"], (
        f"ko'chirilmagan nomzodlar soni o'zgardi: "
        f"{etalon['nomzod_soni']} -> {hozir['nomzod_soni']} — filtr o'zgargan")


# ── matn tozalash (2026-08-22) ────────────────────────────────────

def test_latex_qoshtirnoq_va_tire_matnga_aylanadi():
    """Bot savolni MATN qilib chizadi — `<<...>>` va `---` xom holda
    ekranda ko'rinardi."""
    from bank_to_bot import matn_tozala

    assert matn_tozala("<<Malik al-Mashriq>>") == "«Malik al-Mashriq»"
    assert matn_tozala("Portugaliya --- kengash") == "Portugaliya — kengash"


def test_royxat_ajratuvchilari_qator_uzilishiga_aylanadi():
    from bank_to_bot import matn_tozala

    natija = matn_tozala("Savol?\n\par\smallskip\n1) bir;\\\n2) ikki.")
    assert "\par" not in natija
    assert "\\\\" not in natija
    assert "1) bir;" in natija and "2) ikki." in natija


def test_matematik_blok_tegilmaydi():
    """`$...$` ichini bot tomoni Unicode ga aylantiradi — bu yerda
    tegilmasligi shart, aks holda formula buziladi."""
    from bank_to_bot import matn_tozala

    xom = r"Hisoblang: $\dfrac{a}{b} + \sqrt{2}$"
    assert matn_tozala(xom) == xom


def test_matematika_matni_ozgarmaydi():
    """Matematika korpusi muzlatilgan: oddiy savol matni bir bayt ham
    o'zgarmasligi kerak."""
    from bank_to_bot import savol_matni

    xom = ("Ikkita natural sonning yig'indisi $30$ ga teng. "
           "Ularning ko'paytmasi eng katta bo'lishi uchun sonlar qanday?")
    assert savol_matni(xom) == xom


def test_ikki_marta_qochirilgan_buyruq_buzilmaydi():
    """Bazada `\\in`, `\\cdot` shaklida ikki marta qochirilgan
    buyruqlar bor (matematikada 1 444 qator). Ularni qator uzilishi deb
    olish formulani buzadi."""
    from bank_to_bot import matn_tozala

    ikki = chr(92) * 2      # `\\` — heredoc orqali yozilsa yutilib ketadi
    xom = ("Agar $a, b " + ikki + "in " + ikki + "mathbb{N}$ va "
           "$a " + ikki + "cdot b = 23$ bo'lsa")
    assert matn_tozala(xom) == xom


def test_haqiqiy_qator_uzilishi_ishlaydi():
    """`\\` dan keyin harf kelmasa — bu chindan qator uzilishi."""
    from bank_to_bot import matn_tozala

    ikki = chr(92) * 2      # `\\` — heredoc orqali yozilsa yutilib ketadi
    assert matn_tozala("birinchi " + ikki + " ikkinchi") == "birinchi\nikkinchi"
    assert matn_tozala("birinchi " + ikki + "[1.6ex] ikkinchi") \
        == "birinchi\nikkinchi"
