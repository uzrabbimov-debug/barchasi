# -*- coding: utf-8 -*-
"""Mini App statik fayllari serverdan berilishini tekshiradi.

Nega alohida test kerak. Nginx butun `/` ni FastAPI ga uzatadi. Agar
`StaticFiles` ulanmasa, sahifaning O'ZI 200 qaytadi, CSS va JS esa 404
bo'ladi — Mini App ochiladi, lekin uslubsiz va jonsiz ko'rinadi. Bu
holat serverda aynan shunday yuz bergan: sahifa ishlayotgandek tuyulgan,
chunki hech bir tekshiruv statik fayllarni so'ramagan.
"""
import os

import pytest

os.environ.setdefault("DEV_AUTH_BYPASS", "true")

YOLLAR = [
    "/",                  # asosiy Mini App
    "/mock",              # javob varaqasi
    "/css/mock.css",
    "/css/style.css",
    "/js/mock.js",
    "/js/tg-auth.js",
    "/js/app.js",
]


@pytest.fixture(scope="module")
def mijoz():
    from fastapi.testclient import TestClient

    import webapp.server as srv

    with TestClient(srv.app) as c:
        yield c


@pytest.mark.parametrize("yol", YOLLAR)
def test_sahifa_va_fayllar_beriladi(mijoz, yol):
    javob = mijoz.get(yol)
    assert javob.status_code == 200, f"{yol} → {javob.status_code}"
    assert javob.content, f"{yol} bo'sh qaytdi"


def test_javob_varaqasi_uslub_va_skriptga_bogliq(mijoz):
    """Varaqa qaysi fayllarni so'rasa, o'shalar berilishi shart."""
    import re

    sahifa = mijoz.get("/mock").text
    havolalar = re.findall(r'(?:href|src)="(/[^"]+)"', sahifa)
    assert havolalar, "mock.html hech qanday mahalliy faylga bog'lanmagan"
    for havola in havolalar:
        assert mijoz.get(havola).status_code == 200, f"{havola} berilmadi"
