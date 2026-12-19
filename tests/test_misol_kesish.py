# -*- coding: utf-8 -*-
"""Usul turiga mos misol yechim qo'llanmasidan kesib olinsin.

Talab: «Bilmadim» bosilganda, qisqa video yo'q bo'lsa, o'sha usul
turiga tegishli ISHLANGAN MISOL kitob qo'llanmasidan kesib beriladi —
butun 23 betlik hujjat emas, aynan bitta bo'lak.
"""
import asyncio

from bot.services import misol_kesish as mk


def test_yechim_fayli_topiladi():
    fayl = mk.yechim_fayli(1, 170)
    assert fayl is not None and fayl.suffix == ".pdf"


def test_yoq_mavzuda_none():
    assert mk.yechim_fayli(1, 99999999) is None
    assert mk.yechim_fayli(999, 170) is None


def test_soddalashtirish_apostrofga_qaramaydi():
    assert mk._sodda("Sonni xona qo’shiluvchilariga yoyish") == \
           mk._sodda("sonni xona qo'shiluvchilariga  yoyish")


def test_mos_sarlavha_topiladi():
    sarlavhalar = [(0, 10.0, "Sonni xona qo’shiluvchilariga yoyish"),
                   (1, 20.0, "Ikki xonali sonni 10a+b ko’rinishida yozish")]
    assert mk._mos_sarlavha(sarlavhalar, "Sonni xona qo'shiluvchilariga yoyish") == 0
    assert mk._mos_sarlavha(sarlavhalar, "Ikki xonali sonni 10a+b ko'rinishida yozish") == 1


def test_begona_usul_uchun_none():
    """Mos kelmasa — noto'g'ri misol ko'rsatgandan ko'ra hech narsa."""
    sarlavhalar = [(0, 10.0, "Sonni xona qo'shiluvchilariga yoyish")]
    assert mk._mos_sarlavha(sarlavhalar, "Trigonometrik tenglamalar") is None


def test_misol_kesiladi():
    rasmlar = asyncio.run(mk.usul_misoli(
        1, 170, "Ikki xonali sonni 10a+b ko'rinishida yozish", usul_id=2))
    assert rasmlar and all(r[:4] == b"\x89PNG" for r in rasmlar)
    # Ingichka bo'sh kesim yuborilmasin
    assert all(len(r) > 3000 for r in rasmlar)


def test_yechim_yoq_bolsa_misol_yuboriladi():
    """«💡 Yechim» → yozma yechim yo'q bo'lsa, kesilgan misol."""
    from bot.handlers import journey

    manba = open(journey.__file__, encoding="utf-8").read()
    bolim = manba.split("async def cb_yechim(")[1][:3000]
    assert "misollar = await _usul_misoli(session, test)" in bolim
    assert "Shu turdagi ishlangan misol" in bolim
