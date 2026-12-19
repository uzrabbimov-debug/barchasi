# -*- coding: utf-8 -*-
"""Mini ilova yangilangach ESKI js/css keshdan chiqmasin.

02.09.2026: server yangilandi (versiya 16:40), mini ilovada esa eski
yozuv turaverdi — Telegram ichidagi brauzer `app.js` ni keshdan olardi.
"""
import re

from fastapi.testclient import TestClient

import webapp.server as server


def test_manzillarga_versiya_qoshiladi():
    with TestClient(server.app) as c:
        javob = c.get("/")
    assert javob.status_code == 200
    havolalar = re.findall(r'(?:src|href)="(/(?:js|css)/[^"]+)"', javob.text)
    assert havolalar, "js/css havolalari topilmadi"
    assert all("?v=" in h for h in havolalar), havolalar


def test_kesh_ochirilgan():
    with TestClient(server.app) as c:
        bosh = c.get("/")
        js = c.get("/js/app.js")
    for javob in (bosh, js):
        assert "no-store" in (javob.headers.get("cache-control") or "")


def test_journey_skripti_ulangan():
    with TestClient(server.app) as c:
        javob = c.get("/")
    assert "/js/journey.js" in javob.text
