# -*- coding: utf-8 -*-
"""O'rganish oqimi — 02.09.2026 kelishuvi.

Qism-mavzu ochilganda tartib:
    1. video dars (yo'q bo'lsa «tayyorlanmoqda» + nazariya rasmi)
    2. HAR misol turi bo'yicha ishlangan namuna
    3. shundan keyingina test — har turdan 2 ta, dastur tartibida

Namuna manbasi: kitob qo'llanmasi (bor joyda), aks holda bazadagi
savol va uning yechimi. Generator ishlatilmaydi.
"""
import asyncio

from bot.handlers import journey
from bot.services import adaptiv, namuna


def _manba() -> str:
    return open(journey.__file__, encoding="utf-8").read()


def test_namuna_avval_test_keyin():
    bolim = _manba().split("async def _qism_testini_boshla(")[1][:3000]
    # Import emas, CHAQIRUV tartibi tekshiriladi
    dars = bolim.index("await _qism_darsini_yubor(")
    namuna_chaqiruv = bolim.index("namuna_xizmati.usul_namunasi(")
    test = bolim.index("await _send_question(")
    assert dars < namuna_chaqiruv < test


def test_video_yoq_bolsa_tayyorlanmoqda_deyiladi():
    bolim = _manba().split("async def _qism_darsini_yubor(")[1][:2500]
    assert "Video dars tayyorlanmoqda" in bolim


def test_sessiyada_usul_soni_cheklangan():
    """32 misol turli qismda hammasi bir yo'la berilmasin."""
    assert adaptiv.USUL_BIR_SESSIYADA == 5
    manba = open(adaptiv.__file__, encoding="utf-8").read()
    bolim = manba.split("async def qism_rejasi(")[1][:1500]
    assert "if len(reja) >= USUL_BIR_SESSIYADA:" in bolim


def test_reja_tartibi_dastur_boyicha():
    manba = open(adaptiv.__file__, encoding="utf-8").read()
    bolim = manba.split("async def qism_rejasi(")[1][:1500]
    assert ".order_by(MethodType.order, MethodType.id)" in bolim
    # Usul ichida oson→qiyin
    usul_bolim = manba.split("async def _usul_savollari(")[1][:900]
    assert "order_by(Test.difficulty, Test.id)" in usul_bolim


def test_namuna_kitobdan_keyin_bazadan():
    manba = open(namuna.__file__, encoding="utf-8").read()
    bolim = manba.split("async def usul_namunasi(")[1][:900]
    assert bolim.index("misol_kesish.usul_misoli") < bolim.index("_bazadan")


def test_bazadan_namuna_yechimli_savoldan():
    manba = open(namuna.__file__, encoding="utf-8").read()
    bolim = manba.split("async def _bazadan(")[1][:1500]
    assert "order_by(Test.difficulty, Test.id)" in bolim
    assert "len(t.explanation.strip()) >= MIN_YECHIM" in bolim
    assert "Yechilishi:" in bolim


def test_kitob_namunasi_haqiqatan_chiqadi():
    """Matematikada namuna kitob PDF idan kesib olinadi."""
    from bot.services import misol_kesish

    rasmlar = asyncio.run(misol_kesish.usul_misoli(
        1, 170, "Sonni xona qo'shiluvchilariga yoyish", usul_id=1))
    assert rasmlar and rasmlar[0][:4] == b"\x89PNG"
