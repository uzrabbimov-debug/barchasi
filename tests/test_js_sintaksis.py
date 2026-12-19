# -*- coding: utf-8 -*-
"""Mini ilova JS fayllari sintaksis jihatdan to'g'ri bo'lsin.

02.09.2026: `journey.js` da bitta qo'shtirnoq buzilgan edi
(`'YO'Q'`). Fayl butunlay yuklanmadi va «Test» tugmasi hech narsa
qilmadi — ekranda esa xato ko'rinmasdi. Python testlari buni
sezmasdi: ular JS ni ishga tushirmaydi.

Node bo'lmasa test o'tkazib yuboriladi (CI da bo'lmasligi mumkin),
lekin ishlab chiqish mashinasida u bor va xato darrov tutiladi.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[1]
JS_PAPKA = ILDIZ / "webapp" / "static" / "js"

node = shutil.which("node")
pytestmark = pytest.mark.skipif(node is None, reason="node o'rnatilmagan")


def _fayllar():
    return sorted(JS_PAPKA.glob("*.js"))


def test_js_fayllar_bor():
    nomlar = {f.name for f in _fayllar()}
    assert {"app.js", "journey.js", "tg-auth.js"} <= nomlar


@pytest.mark.parametrize("fayl", _fayllar(), ids=lambda f: f.name)
def test_sintaksis_toza(fayl):
    natija = subprocess.run([node, "--check", str(fayl)],
                            capture_output=True, text=True)
    assert natija.returncode == 0, natija.stderr
