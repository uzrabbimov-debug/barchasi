# -*- coding: utf-8 -*-
"""Nazariya PDF qo'llanmasi: mavjudligi, betlari va varaqlash tugmalari."""
import asyncio

from bot.handlers import journey
from bot.services import nazariya_pdf as npdf


def test_yoq_qism_uchun_none():
    assert npdf.qism_fayli(99999999) is None


def test_mavjud_qism_pdf_topiladi():
    # 100-qism qo'llanmasi repoda bor
    fayl = npdf.qism_fayli(100)
    assert fayl is not None and fayl.suffix == ".pdf"


def test_betlar_png_boladi():
    betlar = asyncio.run(npdf.qism_rasmlari(100))
    assert betlar and all(b[:4] == b"\x89PNG" for b in betlar)
    assert len(betlar) <= npdf.MAKS_BET


def test_yoq_qismda_bosh_royxat():
    assert asyncio.run(npdf.qism_rasmlari(99999999)) == []


def test_bitta_betda_varaqlash_tugmasi_yoq():
    kb = journey._bet_tugmalari(qism_id=5, indeks=0, jami=1, topic_id=7)
    matnlar = [b.text for q in kb.inline_keyboard for b in q]
    assert "⬅️ Oldingi" not in matnlar and "Keyingi ➡️" not in matnlar


def test_kop_betda_faqat_kerakli_yon_tugma():
    birinchi = journey._bet_tugmalari(5, 0, 3, 7)
    ortasi = journey._bet_tugmalari(5, 1, 3, 7)
    oxiri = journey._bet_tugmalari(5, 2, 3, 7)

    def matn(kb):
        return [b.text for q in kb.inline_keyboard for b in q]

    assert "Keyingi ➡️" in matn(birinchi) and "⬅️ Oldingi" not in matn(birinchi)
    assert "Keyingi ➡️" in matn(ortasi) and "⬅️ Oldingi" in matn(ortasi)
    assert "Keyingi ➡️" not in matn(oxiri) and "⬅️ Oldingi" in matn(oxiri)


def test_izohda_bet_raqami():
    assert "1/3-bet" in journey._bet_izohi("Nomi", 1, 3)
    assert "-bet" not in journey._bet_izohi("Nomi", 1, 1)


def test_pymupdf_yoq_bolsa_bosh_royxat(monkeypatch):
    """PyMuPDF o'rnatilmagan serverda ovozsiz yiqilmasin."""
    import asyncio

    def yiqil(*a, **kw):
        raise ImportError("No module named 'fitz'")

    monkeypatch.setattr(npdf, "_betlarni_chiz", yiqil)
    assert asyncio.run(npdf.qism_rasmlari(100)) == []


def test_zaxira_yol_manbada():
    """Betlar chizilmasa PDF fayl bo'lib yuborilsin."""
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "answer_document(" in manba
    assert "npdf.qism_fayli(qism_id)" in manba


def test_pymupdf_requirements_da():
    matn = open("requirements.txt", encoding="utf-8").read()
    assert "pymupdf" in matn.lower()
