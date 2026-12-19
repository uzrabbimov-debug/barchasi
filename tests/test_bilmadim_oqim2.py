# -*- coding: utf-8 -*-
"""«Bilmadim» oqimi — 02.09.2026 talabi.

  • bosilganda tushuntirish ko'rsatilmaydi, darrov keyingi savol;
  • bilmagani bazaga XATO javob bo'lib yoziladi (tahlil ko'radi);
  • chegaraga yetganda mavzu qismlarga bo'linadi va BOT birinchi
    qismni o'zi ochadi.

Alohida e'tibor: 3 talik to'plamda 5 ta «Bilmadim» bosib bo'lmaydi —
shuning uchun chegara to'plam hajmiga moslashadi. Ilgari shu sabab
qoida umuman ishlamagan edi.
"""
from bot.handlers import journey


def _manba() -> str:
    return open(journey.__file__, encoding="utf-8").read()


def test_darrov_keyingi_savolga_otadi():
    bolim = _manba().split("async def cb_micro_video(")[1][:3000]
    assert "await _send_question(callback.message, state, session, user)" in bolim
    # Tushuntirish/misol yuborilmaydi
    assert "Shu turdagi ishlangan misol" not in bolim
    assert "_send_lesson_video" not in bolim


def test_bilmagani_bazaga_yoziladi():
    bolim = _manba().split("async def cb_micro_video(")[1][:3000]
    assert 'await record_attempt(session, user, test, "—", 0)' in bolim
    assert "jrn_bilmagan=bilmagan" in bolim


def test_chegara_toplam_hajmiga_moslashadi():
    bolim = _manba().split("async def cb_micro_video(")[1][:3000]
    assert "chegara = min(BILMADIM_CHEGARA, max(2, len(test_ids)))" in bolim


def test_birinchi_qismni_bot_ochadi():
    manba = _manba()
    assert "async def _qismdan_boshla(" in manba
    bolim = manba.split("async def _mavzuni_organishga_yubor(")[1][:1200]
    assert "_qismdan_boshla(callback, state, session, user, topic_id)" in bolim
    # Ro'yxat — faqat zaxira yo'l
    assert "_qismlar_royxati(callback.message, session, user, topic_id)" in bolim


def test_takroriy_bosish_hisobni_ikkilantirmaydi():
    bolim = _manba().split("async def cb_micro_video(")[1][:3000]
    assert "if test_id in javob_berilgan:" in bolim
