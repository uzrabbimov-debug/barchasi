# -*- coding: utf-8 -*-
"""Javob ekrani va mavzu ochilishi — 02.09.2026 tuzatishlari.

  • variant matnidagi LaTeX tozalansin («$163$ taga ortadi» emas);
  • xato javobda uzun izoh chiqmasin;
  • ketma-ket 5 ta xatoda darsga qaytarilsin;
  • mavzu ochilganda matn emas, video yoki nazariya rasmi chiqsin.
"""
from bot.handlers import journey
from bot.services import latex_render


def _manba() -> str:
    return open(journey.__file__, encoding="utf-8").read()


def test_variant_matni_tozalanadi():
    assert latex_render.to_unicode_inline("$163$ taga ortadi") == "163 taga ortadi"
    manba = _manba()
    assert "correct_text = latex_render.to_unicode_inline(" in manba
    assert "sel_text = latex_render.to_unicode_inline(" in manba


def test_xato_javobda_izoh_chiqmaydi():
    bolim = _manba().split("async def cb_answer(")[1][:4000]
    assert "💡 <b>Yechim:</b>" not in bolim
    assert "🔎 <i>" not in bolim


def test_ketma_ket_xato_darsga_qaytaradi():
    manba = _manba()
    assert manba.count("XATO_CHEGARA = 5") == 1
    assert "async def _darsga_qaytar(" in manba
    bolim = manba.split("async def cb_answer(")[1][:4500]
    assert "jrn_ketma_ket_xato" in bolim
    assert "await _darsga_qaytar(" in bolim
    # To'g'ri javob zanjirni uzadi
    assert "ketma_ket_xato = 0 if is_correct else" in bolim


def test_darsga_qaytarish_matni():
    bolim = _manba().split("async def _darsga_qaytar(")[1][:1500]
    assert "Video darsni qayta ko'rish" in bolim
    assert "Nazariyani qayta o'qish" in bolim


def test_mavzu_ochilganda_media():
    manba = _manba()
    assert "async def _mavzu_darsini_yubor(" in manba
    bolim = manba.split("async def _mavzu_darsini_yubor(")[1][:1800]
    # Avval video, bo'lmasa nazariya rasmi
    assert bolim.index("_send_lesson_video") < bolim.index("qism_rasmlari")
    # Qism-mavzular ro'yxati matn kartadan olib tashlangan
    assert "📋 <b>Ichida:</b>" not in manba


def test_qism_testida_bilmadim_yoq():
    manba = _manba()
    assert 'mikro_bor = not data.get("jrn_qism_id")' in manba
