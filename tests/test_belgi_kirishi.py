# -*- coding: utf-8 -*-
"""Zaxira kirish belgisi — iOS'da imzo kelmagan holat uchun.

02.09.2026 tashxisi: `sdk: bor`, lekin `initData_uzunlik: 0` va
manzilda ham `tgWebAppData` yo'q. Ya'ni Telegram mini ilovani imzosiz
ochgan. Shunda bot havolaga qo'ygan belgi ishlaydi.
"""
import time

import pytest
from fastapi import HTTPException

from webapp import belgi


def test_yasa_va_tekshir():
    t = belgi.yasa(12345)
    tg_id, sabab = belgi.tekshir(t)
    assert sabab == "ok" and tg_id == 12345


def test_bosh_belgi():
    assert belgi.tekshir("")[1] == "belgi_yoq"


def test_buzuq_belgi():
    assert belgi.tekshir("shunchaki-matn")[1] == "belgi_buzuq"
    assert belgi.tekshir("1.2")[1] == "belgi_buzuq"


def test_eskirgan_belgi():
    t = belgi.yasa(1, muddat=-10)
    assert belgi.tekshir(t)[1] == "belgi_eskirgan"


def test_soxta_imzo():
    """Tashqaridan yasab bo'lmasin."""
    tugash = int(time.time()) + 600
    soxta = f"777.{tugash}.{'0' * 32}"
    assert belgi.tekshir(soxta)[1] == "belgi_imzosi_mos_emas"


def test_boshqa_odam_belgisini_ozgartirib_bolmaydi():
    """ID ni almashtirish imzoni buzadi."""
    t = belgi.yasa(111)
    tg_id, tugash, imzo = t.split(".")
    buzilgan = f"222.{tugash}.{imzo}"
    assert belgi.tekshir(buzilgan)[0] is None


def test_havolada_belgi_bor():
    h = belgi.havola(555)
    assert "?t=555." in h


def test_bot_tugmasi_belgili_havola_beradi():
    """Mini App tugmasi imzolangan havola beradi.

    Tugma 02.09.2026 da bosh menyudan «⚙️ Menyu» ichiga ko'chdi (bosh
    ekranda atigi to'rt tugma qolishi talab qilindi), lekin talab
    o'zgarmadi: havola imzolangan bo'lishi shart — aks holda mini ilova
    «kirish tasdiqlanmadi» beradi.
    """
    from bot.keyboards import more_menu

    kb = more_menu(True, "Matematika", tg_user_id=999)
    havolalar = [b.web_app.url for q in kb.keyboard for b in q if b.web_app]
    assert havolalar and "?t=999." in havolalar[0]


def test_menyuda_imzosiz_mini_app_tugmasi_yoq():
    """`tg_user_id` bo'lmasa tugma umuman ko'rsatilmasin.

    Imzosiz havola ochilganda o'quvchi «kirish tasdiqlanmadi» ko'radi va
    buni botning nosozligi deb o'ylaydi — tugmaning yo'qligi afzal.
    """
    from bot.keyboards import more_menu

    kb = more_menu(True, "Matematika")
    assert not [b for q in kb.keyboard for b in q if b.web_app]


def test_bosh_menyuda_atigi_tort_tugma():
    """Bosh ekran: 🚀 O'rganish · 🎓 Mock test · 📈 Rivojim · 📊 Tahlil · ⚙️ Menyu.

    Ilgari bu yerda olti tugma turardi (fan almashtirish va Mini App ham
    shu yerda edi) va asosiy harakat qolganlari orasida yo'qolardi.
    """
    from bot.keyboards import main_menu

    kb = main_menu(True, "Matematika", tg_user_id=999)
    tugmalar = [b.text for q in kb.keyboard for b in q]
    assert tugmalar == ["🚀 O'rganish", "🎓 Mock test", "📈 Rivojim", "📊 Tahlil", "⚙️ Menyu"]


def test_kirishda_belgi_qabul_qilinadi():
    import asyncio

    from webapp.deps import get_current_user

    auth = asyncio.run(get_current_user(None, belgi.yasa(42)))
    assert auth.tg_id == 42


def test_soxta_belgi_rad_etiladi():
    import asyncio

    from webapp.deps import get_current_user

    with pytest.raises(HTTPException) as xato:
        asyncio.run(get_current_user(None, "1.2.3"))
    assert xato.value.status_code == 401


def test_js_belgini_yuboradi():
    js = open("webapp/static/js/app.js", encoding="utf-8").read()
    assert "headers['X-Uzzehn-Belgi'] = belgi;" in js
    tga = open("webapp/static/js/tg-auth.js", encoding="utf-8").read()
    assert "belgi: belgi," in tga
