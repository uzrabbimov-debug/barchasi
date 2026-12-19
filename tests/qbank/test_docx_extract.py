"""DOCX dan savol/variant/kalit ajratish — 1-faza, Test Suite 3."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D  # noqa: E402

TESTLAR = (ILDIZ / "mavzularboyicha" / "fizika" /
           "Ruziyev Akram Fizika milliy sertifikat" / "Fizika testlar" /
           "Mavzular bo'yicha testlar" / "Mexanika 30 talik")
FAYL = TESTLAR / "1.1. Kinematika haqida tushuncha.docx"
KALIT = TESTLAR / "MEXANIKA TEST 2022 KALITLARI.docx"

pytestmark = pytest.mark.skipif(
    not FAYL.exists(), reason="fizika Word korpusi mavjud emas")


@pytest.fixture(scope="module")
def savollar():
    return D.savollar(FAYL)


# ─────────────────── TEST-011 · VC-022, VC-023 ───────────────────

def test_savollar_soni(savollar):
    """Manbada test IKKI MARTA bosilgan (20+20) — takror yig'ilmaydi."""
    assert len(savollar) == 20, [s["raqam"] for s in savollar]
    assert [s["raqam"] for s in savollar] == list(range(1, 21))


def test_takroriy_nusxa_qoshilmaydi(savollar):
    """Ikkinchi nusxa oxirgi savolga yopishib qolmasligi kerak."""
    s20 = next(s for s in savollar if s["raqam"] == 20)
    assert "Mexanikaning bosh masalasi" not in s20["matn"], \
        "ikkinchi nusxa 20-savolga qo'shilib ketgan"
    assert len(s20["matn"]) < 400, s20["matn"][:200]


def test_hujjat_sarlavhasi_variantga_yopishmaydi(savollar):
    """Ikkinchi nusxaning sarlavhasi oxirgi savol variantiga qo'shilmaydi.

    Takror `1.` dan aniqlanadi, sarlavha esa undan oldin keladi — himoyasiz
    qolsa oxirgi variantga yopishib ketadi.
    """
    s20 = next(s for s in savollar if s["raqam"] == 20)
    assert s20["variantlar"]["D"] == "0; π", repr(s20["variantlar"]["D"])


def test_har_savolda_tort_variant(savollar):
    """Variantlar bir necha paragrafga bo'lingan bo'lsa ham yig'iladi."""
    kam = [s["raqam"] for s in savollar
           if sorted(s["variantlar"]) != ["A", "B", "C", "D"]
           or not all(s["variantlar"].values())]
    assert not kam, f"variantlari to'liq bo'lmagan savollar: {kam}"


def test_savol_matni(savollar):
    """Matn variantlarni o'z ichiga olmaydi va bo'sh emas."""
    s4 = next(s for s in savollar if s["raqam"] == 4)
    assert "70 m" in s4["matn"] and "80 m" in s4["matn"]
    assert "A)" not in s4["matn"], "variantlar savol matnida qolib ketgan"
    assert s4["variantlar"]["C"].startswith("150")


# ─────────────────── TEST-012 · VC-024 ───────────────────

def test_ildiz_buzilmaydi(savollar):
    """`50√3` `503` ga aylanmasligi kerak."""
    s19 = next(s for s in savollar if s["raqam"] == 19)
    hammasi = " ".join(s19["variantlar"].values())
    assert "√" in hammasi, f"ildiz belgisi yo'qoldi: {hammasi}"
    assert "50√3" in hammasi.replace(" ", ""), hammasi
    assert "503" not in hammasi.replace(" ", "").replace("50√3", ""), hammasi


def test_yuqori_indeks_buzilmaydi(savollar):
    """`60°` (60 + yuqori indeks 0) `600` ga aylanmasligi kerak."""
    s19 = next(s for s in savollar if s["raqam"] == 19)
    assert "60^{0}" in s19["matn"].replace(" ", ""), s19["matn"]


def test_ildizli_variantlar(savollar):
    """18-savol variantlari: √30, √29 — ildiz ostidagi son saqlanadi."""
    s18 = next(s for s in savollar if s["raqam"] == 18)
    hammasi = " ".join(s18["variantlar"].values()).replace(" ", "")
    assert "√30" in hammasi and "√29" in hammasi, hammasi


# ─────────────────── TEST-014 · VC-025 ───────────────────

def test_rasmli_savol_belgilanadi(savollar):
    rasmli = [s["raqam"] for s in savollar if s["rasm_bor"]]
    assert 18 in rasmli, f"rasmli savol belgilanmadi (topilgani: {rasmli})"
    s18 = next(s for s in savollar if s["raqam"] == 18)
    assert s18["rasm_fayllari"], "rasm fayl nomi qaytmadi"


# ─────────────────── TEST-015 · VC-022 (apostrof) ───────────────────

def test_apostrof_normallashtiriladi(savollar):
    """Manbada `o`tdi` / `o‘tdi` / `o'tdi` aralash — bittaga keltiriladi."""
    matnlar = " ".join(s["matn"] for s in savollar)
    for belgi in ("`", "‘", "’", "ʻ", "ʼ"):
        assert belgi not in matnlar, f"normallashmagan apostrof: {belgi!r}"
    assert "o'tdi" in matnlar or "o'tgan" in matnlar


# ─────────────────── TEST-013 · VC-026 ───────────────────

def test_kalitlar_onlik_jadval():
    """Kalit fayli 27 jadval — 1.1 birinchisi (hujjat tartibida)."""
    k = D.kalitlar(KALIT)
    assert len(k) == 27, len(k)
    nom, javoblar = next(iter(k.items()))
    # Sarlavha ikki qatorga bo'lingan — jadval oldidagi oxirgi qator olinadi
    assert nom == "Moddiy nuqta harakati. Sanoq sistemasi", nom

    assert sorted(javoblar) == list(range(1, 21)), sorted(javoblar)
    # Manbadagi jadval: 0-qator (1..9) B B B C B A B B C
    #                   1-qator (10..19) D D C A D D A A B D
    #                   2-qator (20)     A
    assert javoblar[1] == "B"
    assert javoblar[9] == "C"
    assert javoblar[10] == "D"      # onlik jadval siljimagan
    assert javoblar[19] == "D"
    assert javoblar[20] == "A"
    assert set(javoblar.values()) <= {"A", "B", "C", "D"}


def test_kalitlar_savollar_bilan_mos():
    """Kalitdagi savol raqamlari fayldagi savollar bilan bir xil."""
    javoblar = next(iter(D.kalitlar(KALIT).values()))
    assert sorted(javoblar) == [s["raqam"] for s in D.savollar(FAYL)]
