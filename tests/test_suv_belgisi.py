# -*- coding: utf-8 -*-
"""Savol kartasida `@uzzehn_bot` suv belgisi.

Nega kerak. Savol kartalari skrinshot bo'lib tarqaladi, kartada esa
hech qanday brend yo'q edi — manba ko'rinmasdi (talab, 02.09.2026).

Nega rang bo'yicha tekshiriladi. «Och piksel bor» degan shart ishonchsiz:
qora matn chetidagi silliqlash (antialiasing) piksellari ham och bo'lib
chiqadi va testni yolg'ondan o'tkazadi (birinchi urinishda aynan shunday
bo'ldi — 221 kulrang matn chetidan kelgan edi). Shuning uchun suv
belgisining AYNIQSA o'z rangi qidiriladi: uni boshqa hech narsa
chizmaydi.
"""
import io

import pytest

from bot.services.latex_render import SUV_BELGI_RANGI, render_test_card_png, shrift_bormi

SAVOL = "Ikki sonning yig'indisi 12 ga teng. Katta sonni toping."
VARIANTLAR = [{"id": "A", "text": "8"}, {"id": "B", "text": "6"},
              {"id": "C", "text": "10"}, {"id": "D", "text": "4"}]


def _karta():
    if not shrift_bormi():
        pytest.skip("shrift yo'q — karta chizilmaydi")
    png = render_test_card_png(SAVOL, VARIANTLAR)
    if png is None:
        pytest.skip("karta chizilmadi")
    from PIL import Image

    return Image.open(io.BytesIO(png)).convert("RGB")


def test_karta_chiziladi():
    rasm = _karta()
    assert rasm.width == 1080
    assert rasm.height > 100


def test_suv_belgisi_bor():
    """Suv belgisining o'z rangi kartada uchrashi shart."""
    rasm = _karta()
    assert SUV_BELGI_RANGI in set(rasm.getdata()), (
        "Suv belgisi chizilmagan — kartada uning rangi umuman yo'q.")


def test_suv_belgisi_oqqa_yaqin():
    """Belgi fon bo'lib qolsin, matn ustiga chiqmasin.

    Birinchi urinishda rang (238,238,240) edi va variantlar ustida
    sezilib turardi. Chegara: har kanal kamida 240.
    """
    assert min(SUV_BELGI_RANGI) >= 240, (
        f"Suv belgisi rangi juda quyuq: {SUV_BELGI_RANGI}")
    assert SUV_BELGI_RANGI != (255, 255, 255), "belgi umuman ko'rinmaydi"


def test_matn_quyuq_qoladi():
    """Suv belgisi savol matnini oqartirib yubormasin."""
    rasm = _karta()
    quyuq = [p for p in set(rasm.getdata()) if max(p) < 100]
    assert quyuq, "savol matni topilmadi — karta bo'sh chiqqan"


def test_bot_nomi_sozlamadan_olinadi():
    """Nom kodga qo'lda yozilmasin — brend o'zgarsa karta ham o'zgarsin."""
    import inspect

    from bot.services import latex_render

    manba = inspect.getsource(latex_render._suv_belgisi)
    # Izohda nom uchrashi mumkin; muhimi — QIYMAT sozlamadan olinishi.
    kod = "\n".join(q for q in manba.splitlines()
                    if not q.strip().startswith("#"))
    assert "settings.BRAND_BOT_USERNAME" in kod
    assert '"@uzzehn_bot"' not in kod and "'@uzzehn_bot'" not in kod
