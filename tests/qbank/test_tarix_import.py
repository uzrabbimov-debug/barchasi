"""Tarix ajratuvchisi — ikki ustunli sahifadan variantlarni qutqarish.

Nima qo'riqlanadi. TMS to'plamlari IKKI USTUNDA teriladi va variantlar
`A) ... C) ...` shaklida bir qatorga tushadi. Matn ajratuvchi ularni
bitta variant deb oladi:

    A: "a-2, b-4 C) a-1, b-5"
    B: "a-1, b-3 D) a-2, b-5"

Savol chala ko'rinadi (2 variant), aslida to'rttasi ham bor. Bet rasmi
ko'z bilan solishtirilib tasdiqlandi (TMS.19-MART, 1-bet).

Ikkinchi holat — keyingi SAVOLNING variantlari yopishib kelishi. Unda
ichkaridan chiqqan harf allaqachon band bo'ladi: bu ziddiyat va savol
tiklanmaydi (`toliq=False`).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "qbank"))

import tarix_import as TI  # noqa: E402


def test_ikki_ustundan_qutqariladi():
    xom = {"A": "a-2, b-4 C) a-1, b-5", "B": "a-1, b-3 D) a-2, b-5"}
    natija, ziddiyat = TI.variantlarni_qutqar(xom)
    assert not ziddiyat
    assert natija == {"A": "a-2, b-4", "B": "a-1, b-3",
                      "C": "a-1, b-5", "D": "a-2, b-5"}


def test_uchta_variant_bir_qatorda():
    xom = {"A": "birinchi B) ikkinchi C) uchinchi", "D": "to'rtinchi"}
    natija, ziddiyat = TI.variantlarni_qutqar(xom)
    assert not ziddiyat
    assert natija["A"] == "birinchi"
    assert natija["B"] == "ikkinchi"
    assert natija["C"] == "uchinchi"


def test_band_harf_ziddiyat_beradi():
    """Ichkaridan chiqqan harf band bo'lsa — bu keyingi savolning
    variantlari, tiklanmaydi."""
    xom = {"A": "Mo'minjon", "B": "Ibrohim", "C": "Usta Shirin",
           "D": "Rustam Tohirov C) I-e, II-d D) I-c, II-b"}
    natija, ziddiyat = TI.variantlarni_qutqar(xom)
    assert ziddiyat
    # Yopishgan axlat baribir kesiladi — variant matni tozalanadi.
    assert natija["D"] == "Rustam Tohirov"


def test_toza_variantlar_ozgarmaydi():
    xom = {"A": "1918-yil", "B": "1924-yil", "C": "1929-yil", "D": "1936-yil"}
    natija, ziddiyat = TI.variantlarni_qutqar(xom)
    assert not ziddiyat
    assert natija == xom


def test_bosh_variant_tashlanadi():
    xom = {"A": "javob", "B": "   ", "C": "boshqa"}
    natija, _ = TI.variantlarni_qutqar(xom)
    assert "B" not in natija


def test_defis_birlashtiriladi():
    assert TI.defis_birlashtir("qo'llab- quvvatlashi") == "qo'llab-quvvatlashi"


def test_bosh_harfli_soz_birlashtirilmaydi():
    """`Buxoro - Samarqand` qo'shma emas, tegilmasin."""
    assert TI.defis_birlashtir("Buxoro - Samarqand") == "Buxoro - Samarqand"


def test_ichki_javob_ajratiladi():
    matn, kalit = TI.ichki_javobni_ajrat("periyeklar JAVOB: A) Kolonlar")
    assert matn == "periyeklar"
    assert kalit == "A"


def test_javobsiz_matn_ozgarmaydi():
    matn, kalit = TI.ichki_javobni_ajrat("oddiy variant matni")
    assert matn == "oddiy variant matni"
    assert kalit is None
