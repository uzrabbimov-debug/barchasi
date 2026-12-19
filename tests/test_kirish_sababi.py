# -*- coding: utf-8 -*-
"""Mini ilova kirishi rad etilsa — SABABI aytilsin.

@uzzehn_bot dan ochilganda ham «kirish tasdiqlanmadi» chiqdi, lekin
nima uchun ekani na ekranda, na jurnalda ko'rinmasdi: `validate_init_data`
har xil nosozlikda bir xil `None` qaytarardi.
"""
import time
from urllib.parse import urlencode

from webapp import auth


def test_bosh_init_data():
    assert auth.tekshir("") == (None, "init_data_yoq")


def test_buzuq_format():
    assert auth.tekshir("shunchaki-matn")[1] == "buzuq_format"


def test_imzosiz():
    q = urlencode({"user": '{"id":1}', "auth_date": str(int(time.time()))})
    assert auth.tekshir(q)[1] == "imzo_yoq"


def test_eskirgan():
    eski = int(time.time()) - 86400 * 3
    q = urlencode({"user": '{"id":1}', "auth_date": str(eski), "hash": "x"})
    sabab = auth.tekshir(q)[1]
    assert sabab.startswith("eskirgan_")


def test_imzo_mos_emas():
    q = urlencode({"user": '{"id":1}', "auth_date": str(int(time.time())),
                   "hash": "0" * 64})
    assert auth.tekshir(q)[1] == "imzo_mos_emas"


def test_togri_imzo_otadi(monkeypatch):
    import hashlib
    import hmac

    from bot.config import settings

    token = "123456:TEST-TOKEN"
    monkeypatch.setattr(settings, "BOT_TOKEN", token)

    maydonlar = {"user": '{"id":42,"first_name":"Ali"}',
                 "auth_date": str(int(time.time()))}
    tekshiruv = "\n".join(f"{k}={v}" for k, v in sorted(maydonlar.items()))
    kalit = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    imzo = hmac.new(kalit, tekshiruv.encode(), hashlib.sha256).hexdigest()

    user, sabab = auth.tekshir(urlencode({**maydonlar, "hash": imzo}))
    assert sabab == "ok" and user["id"] == 42


def test_javobda_sabab_korinadi():
    manba = open("webapp/deps.py", encoding="utf-8").read()
    assert 'f"Kirish tasdiqlanmadi ({sabab})"' in manba
    js = open("webapp/static/js/app.js", encoding="utf-8").read()
    assert "err.detail || 'Kirish tasdiqlanmadi'" in js
