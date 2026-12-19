# -*- coding: utf-8 -*-
"""«Bilmadim» tugmasi 30 talik MAVZU to'plamida bo'lsin.

Talab (02.09.2026): o'quvchi mavzu testida «bilmadim» deyishi mumkin —
5 marta bosilsa to'plam to'xtaydi va mavzu qism-mavzularga bo'lib
o'rgatiladi. Qism-mavzu to'plami o'rganish bosqichi: u yerda tugma
takrorlanmaydi.
"""
from bot.handlers import journey
from bot.keyboards import journey_after_answer_kb, journey_answer_kb


def _matnlar(kb):
    return [b.text for q in kb.inline_keyboard for b in q]


def test_tugma_faqat_ruxsat_berilganda():
    variantlar = [{"id": "A", "text": "1"}, {"id": "B", "text": "2"}]
    assert "🤷 Bilmadim" not in _matnlar(
        journey_answer_kb(1, variantlar, bilmadim_bor=False))
    assert "🤷 Bilmadim" in _matnlar(
        journey_answer_kb(1, variantlar, bilmadim_bor=True))
    # Javobdan keyin ham shu qoida
    assert "🤷 Bilmadim" not in _matnlar(
        journey_after_answer_kb(1, False, bilmadim_bor=False))


def test_mavzu_toplamida_har_savolda_chiqadi():
    """Tugma material bor-yo'qligiga qarab yashirilmaydi.

    U o'lchov asbobi: bosilganda doim javob bor — video, bo'lmasa
    qo'llanmadan kesilgan misol, bo'lmasa tushuntirish.
    """
    manba = open(journey.__file__, encoding="utf-8").read()
    assert manba.count('= not data.get("jrn_qism_id")') == 2
    # Eski shart qaytib kelmasin
    assert 'not data.get("jrn_qism_id") and (' not in manba


def test_asosiy_toplam_qism_belgisini_tozalaydi():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "jrn_qism_id=None," in manba


def test_besh_bilmadim_mavzuni_qismlarga_boladi():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "async def _bilmadim_chegarasi(" in manba
    bolim = manba.split("async def _bilmadim_chegarasi(")[1][:2200]
    # Mavzu to'plamida — mavzu qismlarga bo'linadi
    assert "_mavzuni_organishga_yubor(callback, state, session, user)" in bolim
    # Qism to'plamida (kamdan-kam) — o'sha qismning nazariyasi
    assert 'callback_data=f"jrn:nqism:{qism_id}"' in bolim
    # Chaqiruvlar yangi funksiyaga o'tgan: «Bilmadim» va «Yechim» oqimi
    assert manba.count("await _bilmadim_chegarasi(callback, state, session, user)") >= 2
