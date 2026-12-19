# -*- coding: utf-8 -*-
"""Video QISM MAVZUga yuklanadi.

TARIX. 03.09.2026 gacha bu fayl mavzuga «katta video» yuklashni
qo'riqlardi (`ef:katta:`, `kind="main"`). Sababi: serverda katta video
0 ta edi va o'quvchi har mavzuda «Video tayyorlanmoqda» yozuvini
ko'rardi.

Egasining qarori bilan mavzu darajasidagi alohida video bekor qilindi:
mutaxassis videoni qism mavzuga yuklaydi, mavzu ochilganda esa o'sha
mavzudagi BIRINCHI qismning videosi ko'rsatiladi
(`journey._get_main_lesson`). Ya'ni eski nuqson qaytmaydi — quyida
uning yo'qligi ham tekshiriladi.
"""
from bot.handlers import expert_flow


def _manba() -> str:
    return open(expert_flow.__file__, encoding="utf-8").read()


def test_qism_video_handlerlari_bor():
    cb = [h.callback.__name__ for h in expert_flow.router.callback_query.handlers]
    msg = [h.callback.__name__ for h in expert_flow.router.message.handlers]
    assert "cb_qism_video_sora" in cb
    assert "cb_qism_video_ochir" in cb
    assert "msg_qism_video" in msg


def test_qismga_boglanib_saqlanadi():
    manba = _manba()
    # Video aynan qism mavzuga bog'lanadi
    assert "subtopic_id=sub.id" in manba
    # Eskisi ro'yxatdan olinadi — o'chirilmaydi, ikkitasi ham turmaydi
    assert "l.is_published = False" in manba


def test_qism_ekranida_tugma_bor():
    manba = _manba()
    assert "ef:qup:" in manba
    assert "Qismga video yuklash" in manba
    assert "Qism videosi: <b>" in manba


def test_mavzu_darajasi_qaytmasin():
    """Eski yo'l butunlay olib tashlangan bo'lsin."""
    manba = _manba()
    assert "KattaVideo" not in manba
    assert "cb_katta_sora" not in manba
    assert "msg_katta_video" not in manba
    # Izohdan tashqari tugma sifatida ishlatilmasin
    assert 'callback_data=f"ef:katta:' not in manba


def test_kanalga_nusxa_olinadi():
    """`tg_file_id` bot tokeniga bog'langan — zaxira nusxa shart."""
    manba = _manba()
    assert "_qism_videosini_kanalga" in manba
    assert "dars.tg_message_id = msg_id" in manba
