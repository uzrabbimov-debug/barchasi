# -*- coding: utf-8 -*-
"""Natija ekranidagi tugmalar boshi berk ko'chaga olib bormasin.

Sinovda ikkita tugma «OK» oynasi bilan tugadi:
  «🎯 Zaif joylardan mashq»      → «Zaif qism topilmadi — mavzu yopiq»
  «🎬 Video darsni qayta ko'rish» → «Bu mavzuda video yo'q»

O'quvchi shu yerda to'xtab qolardi.
"""
from bot.handlers import journey
from bot.services import adaptiv


def test_video_tugmasi_shartli():
    manba = open(journey.__file__, encoding="utf-8").read()
    # Video bo'lsagina video tugmasi, aks holda nazariya
    assert "if await _get_main_lesson(session, topic_id) is not None:" in manba
    assert "📖 Nazariyani ochish" in manba


def test_zaif_toplam_zaxira_yoli():
    """Qism-mavzu darajasi bo'lmasa — mavzuning o'zidan savol."""
    manba = open(adaptiv.__file__, encoding="utf-8").read()
    bolim = manba.split("async def qoshimcha_toplam")[1]
    # Bo'sh ro'yxat qaytarib qo'ya qolmaydi
    assert "return await _savollar(session, topic_id, None, chetlash," in bolim


def test_bosh_toplamda_yol_korsatiladi():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "Bu mavzuda ishlanmagan savol qolmadi" in manba
    # Quruq alert emas — tugmali xabar
    assert 'callback_data=f"jrn:nazariya:{topic_id}")],' in manba
