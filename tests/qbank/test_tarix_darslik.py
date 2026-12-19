# -*- coding: utf-8 -*-
"""Tarix darslik ajratuvchisi va yangi darvozalar sinovi.

Darvoza SINOVI ikki tomonlama bo'lishi shart: nuqsonni ushlaydimi VA
toza savolda jim turadimi. Faqat birinchisi tekshirilsa, hamma narsani
rad etadigan darvoza ham "ishlayapti" ko'rinadi.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import gates as G  # noqa: E402
import tarix_darslik as TD  # noqa: E402
import tarix_latex as TL  # noqa: E402


# ── matn normallashtirish ───────────────────────────────────────

@pytest.mark.parametrize("kirish,kutilgan", [
    ("oʻzbek xalqi", "o'zbek xalqi"),          # U+02BB harf ichida
    ("maʼno", "ma'no"),                        # U+02BC harf ichida
    ("ʻAvestoʼ", "'Avesto'"),             # so'z chetida
    ("mustahkam­lash", "mustahkamlash"),       # yumshoq defis
    ("o‘zbek", "o'zbek"),                      # eski, ishlagan
    ("ta’sir", "ta'sir"),
])
def test_apostrof_normallashadi(kirish, kutilgan):
    assert TL.matn(kirish) == kutilgan


def test_xom_apostrof_darvozadan_otmaydi():
    """Normallashtirilmagan belgi `tekshir()` da ushlanadi."""
    kalitlar = [k for k, _ in TL.tekshir("oʻzbek tarixi")]
    assert "xom_apostrof" in kalitlar


def test_yumshoq_defis_darvozadan_otmaydi():
    kalitlar = [k for k, _ in TL.tekshir("mustahkam­lash")]
    assert "yumshoq_defis" in kalitlar


def test_toza_matn_yolgon_signal_bermaydi():
    """Toza o'zbek matni hech qanday shubha uyg'otmasligi kerak."""
    toza = TL.savol_latex("Amir Temur qaysi yilda vafot etgan?",
                          {"A": "1405", "B": "1370", "C": "1336", "D": "1449"})
    assert TL.tekshir(toza) == []


# ── bo'g'in ko'chirishni birlashtirish ──────────────────────────

def test_kochirilgan_soz_birlashadi():
    assert TD._birlashtir(["Aholining qanday mehnat maj­",
                           "buriyatlari bor edi?"]) \
        == "Aholining qanday mehnat majburiyatlari bor edi?"


def test_oddiy_defis_ham_birlashadi():
    assert TD._birlashtir(["temuriyzoda-", "larning taqdiri"]) \
        == "temuriyzodalarning taqdiri"


def test_qoshma_soz_buzilmaydi():
    """Keyingi qator BOSH harf bilan boshlansa — qo'shma so'z, tegilmaydi."""
    natija = TD._birlashtir(["Ost-", "Indiya kompaniyasi"])
    assert "Ost-" in natija or "Ost-Indiya" in natija
    assert "OstIndiya" not in natija


# ── manba axlatini kesish ───────────────────────────────────────

@pytest.mark.parametrize("axlat", [
    "@edurtm_uz", "Respublika ta’lim markazi",
    "RESPUBLIKA TA’LIM MARKAZI", "@Tarixchi_Usmonov",
])
def test_axlat_kesiladi(axlat):
    matn = TD._tozala("Tosh davrlarini sanang. " + axlat)
    assert "@" not in matn
    assert "markazi" not in matn.lower()
    assert "Tosh davrlarini sanang" in matn


def test_haqiqiy_savol_kesilmaydi():
    savol = "Respublikaning qaysi hududlari Chig‘atoy ulusiga kirgan?"
    assert TD._tozala(savol).startswith("Respublikaning qaysi")


# ── ijodiy topshiriqni tanish ───────────────────────────────────

@pytest.mark.parametrize("ijodiy", [
    "Qadimgi rimlik nomidan hikoya tuzing",
    "Bronza asriga sayohat qiling",
    "Bobur hayotini infografikada aks ettiring",
    "Siz Boburning o‘rnida nima qilgan bo‘lardingiz?",
    "Neolit manzilgohini tasavvur qiling",
])
def test_ijodiy_tanilaadi(ijodiy):
    assert G.IJODIY_TOPSHIRIQ.search(ijodiy), ijodiy


@pytest.mark.parametrize("oddiy", [
    "Amir Temur qaysi yilda vafot etgan?",
    "Tosh davrlarini sanab bering",
    "Mahmud Yalavoch kim edi?",
    "Turkiston viloyati nima uchun harbiy asosda tashkil qilingan?",
])
def test_oddiy_savol_ijodiy_deb_belgilanmaydi(oddiy):
    assert not G.IJODIY_TOPSHIRIQ.search(oddiy), oddiy


# ── darvozalar haqiqiy bazada ───────────────────────────────────

def _sinov_bazasi() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute(
        "CREATE TABLE question_bank_v2 ("
        " id INTEGER PRIMARY KEY, subject_id INT, status TEXT,"
        " stem_text TEXT, options_json TEXT, latex_body TEXT,"
        " answer_kind TEXT)")
    return conn


def _qosh(conn, **kw):
    kw.setdefault("subject_id", 5)
    kw.setdefault("status", "qc_passed")
    kw.setdefault("answer_kind", "mcq")
    kw.setdefault("stem_text", "Amir Temur qachon vafot etgan?")
    kw.setdefault("options_json", '{"A": "1405"}')
    kw.setdefault("latex_body", "Amir Temur qachon vafot etgan?")
    ustun = ", ".join(kw)
    conn.execute("INSERT INTO question_bank_v2 (%s) VALUES (%s)"
                 % (ustun, ", ".join("?" * len(kw))), tuple(kw.values()))


def test_imlo_darvozasi_xom_apostrofni_ushlaydi():
    conn = _sinov_bazasi()
    _qosh(conn, latex_body="oʻzbek xalqi tarixi")
    natija = G._gate_imlo(conn)
    assert natija.violations, "xom apostrof o'tib ketdi"


def test_imlo_darvozasi_toza_savolda_jim():
    conn = _sinov_bazasi()
    _qosh(conn)
    assert G._gate_imlo(conn).violations == []


def test_imlo_darvozasi_matematikaga_tegmaydi():
    """Matematika korpusi muzlatilgan — darvoza unga qaramaydi."""
    conn = _sinov_bazasi()
    _qosh(conn, subject_id=1, latex_body="oʻzbek")
    assert G._gate_imlo(conn).violations == []


def test_ijodiy_darvozasi_ushlaydi():
    conn = _sinov_bazasi()
    _qosh(conn, stem_text="Qadimgi rimlik nomidan hikoya tuzing")
    assert G._gate_ijodiy(conn).violations


def test_ijodiy_darvozasi_needs_human_ga_tegmaydi():
    """Karantindagi ijodiy savol qonuniy — darvoza faqat qc_passed ni man qiladi."""
    conn = _sinov_bazasi()
    _qosh(conn, status="needs_human",
          stem_text="Qadimgi rimlik nomidan hikoya tuzing")
    assert G._gate_ijodiy(conn).violations == []


# ── span'larni birlashtirish (2026-08-26 topilgan nuqson) ────────

def _blok(*qatorlar_spanlari):
    """[[span, span], [span]] -> PyMuPDF blok shakli."""
    return {"lines": [{"spans": [{"text": t} for t in qator]}
                      for qator in qatorlar_spanlari]}


def test_bosh_harf_alohida_spanda_bolsa_soz_butun_qoladi():
    """Sahifalovchi bosh harfni yirikroq qilsa u alohida span bo'ladi.

    `" ".join` bilan «M oldova» chiqardi — render xatosi bermaydi,
    savolni o'qigandagina seziladi.
    """
    blok = _blok(["M", "oldova iqtisodiy jihatdan agrar davlat"])
    assert TD._qatorlar(blok) == ["Moldova iqtisodiy jihatdan agrar davlat"]


def test_span_ichidagi_boshliq_saqlanadi():
    """Span o'z bo'shliqlarini olib yuradi — ular yo'qolmasligi kerak."""
    blok = _blok(["1. ", "XX", " asr oxiriga kelib ", "U", "krainada"])
    assert TD._qatorlar(blok) == ["1. XX asr oxiriga kelib Ukrainada"]


def test_takroriy_savol_belgisi_tozalanadi():
    assert TD._tozala("Xususiyatlari nimalardan iborat? ?") \
        == "Xususiyatlari nimalardan iborat?"


def test_bir_savol_belgisi_tegilmaydi():
    assert TD._tozala("Amir Temur qachon vafot etgan?") \
        == "Amir Temur qachon vafot etgan?"
