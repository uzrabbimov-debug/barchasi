# -*- coding: utf-8 -*-
"""Instagram → uzzehn.uz/p/<fan> → bot voronkasi.

Tarmoqqa chiqilmaydi: Meta so'rovi soxta `aiohttp` bilan ushlanadi.
Baza — vaqtinchalik SQLite fayl (jonli bazaga tegilmaydi).
"""
import asyncio
import hashlib
import json
import sys
import time
import types
from datetime import datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from bot.config import settings
from bot.database import User
from bot.models_reklama import AdClick
from bot.services.sotuv import meta_capi, reklama_bosish as rb

TOKEN = "TESTTOKEN_abc123_maxfiy"


def _run(coro):
    return asyncio.run(coro)


@pytest.fixture
def baza(tmp_path):
    url = f"sqlite+aiosqlite:///{tmp_path / 'v.db'}"
    # NullPool: har `asyncio.run` o'z ulanishini ochadi (yopilgan loop'dagi
    # ulanish qayta ishlatilmasin).
    eng = create_async_engine(url, poolclass=NullPool)

    async def tayyorla():
        async with eng.begin() as c:
            await c.run_sync(lambda s: AdClick.__table__.create(s))
            await c.run_sync(lambda s: User.__table__.create(s))
    _run(tayyorla())
    yield async_sessionmaker(eng, expire_on_commit=False, class_=AsyncSession)
    _run(eng.dispose())


@pytest.fixture
def sozlangan(monkeypatch):
    monkeypatch.setattr(settings, "META_DATASET_ID", "123456789012345", raising=False)
    monkeypatch.setattr(settings, "META_CAPI_TOKEN", TOKEN, raising=False)
    monkeypatch.setattr(settings, "META_TEST_EVENT_CODE", "TEST4321", raising=False)
    monkeypatch.setattr(settings, "META_GRAPH_VERSION", "v25.0", raising=False)
    monkeypatch.setattr(settings, "META_CURRENCY", "UZS", raising=False)


@pytest.fixture
def sozlanmagan(monkeypatch):
    monkeypatch.setattr(settings, "META_DATASET_ID", "", raising=False)
    monkeypatch.setattr(settings, "META_CAPI_TOKEN", "", raising=False)


@pytest.fixture
def ushla(monkeypatch):
    """meta_capi.fonda → ro'yxatga (tarmoqsiz)."""
    yuborilgan = []
    monkeypatch.setattr(meta_capi, "fonda", lambda ev: yuborilgan.extend(ev))
    return yuborilgan


def _bosish(sm, **kw):
    async def f():
        async with sm() as s:
            b = AdClick(kod=kw.pop("kod", 123456789), fan=kw.pop("fan", "tarix"),
                        page="https://uzzehn.uz/p/tarix", fbc="fb.1.1762244900000.IwAR0abcdefgh",
                        fbp="fb.1.1762244800000.1234567890", ip="203.0.113.7",
                        user_agent="Mozilla/5.0 Instagram", **kw)
            s.add(b)
            await s.commit()
            return b.kod
    return _run(f())


class U:
    def __init__(self, tg, onboarded=False):
        self.tg_user_id = tg
        self.onboarded = onboarded


# ── havola tahlili ─────────────────────────────────────────────────

@pytest.mark.parametrize("arg,kutil", [
    ("src_ig_tarix_123456789", ("ig", "tarix", 123456789)),
    ("src_tga_fizika_5", ("tga", "fizika", 5)),
    ("  src_ig_geografiya_42 ", ("ig", "geografiya", 42)),
    ("src_ig_tarix", None),
    ("src_ig_Tarix_12", None),
    ("src_fb_tarix_12", None),
    ("src_ig_tarix_12x", None),
    ("mock275", None),
    ("", None),
    (None, None),
])
def test_tahlil(arg, kutil):
    assert rb.tahlil(arg) == kutil


def test_umumiy_common_reklama_fan():
    from bot.handlers.umumiy import common as c
    assert c._reklama_fan("src_ig_tarix_123456789") == "tarix"
    assert c._reklama_fan("src_tga_geografiya_7") == "geografiya"
    assert c._reklama_fan("src_ig_kimyo_7") is None
    assert c._reklama_fan(None) is None
    assert c._reklama_fan("premium") is None


def test_handlerlar_ulangan():
    """Yuklanadigan fayllarda chaqiruvlar bor (eski common.py emas)."""
    import inspect
    from bot.handlers.umumiy import common as c
    from bot.handlers.oquv import placement as p
    assert "bogla_xavfsiz" in inspect.getsource(c.cmd_start)
    assert "reklama_fan" in inspect.getsource(c.set_language)
    assert "test_tugadi_xavfsiz" in inspect.getsource(p._finish)


# ── bog'lash ───────────────────────────────────────────────────────

def test_bogla_birinchi_va_signal(baza, sozlangan, ushla):
    kod = _bosish(baza)

    async def f():
        async with baza() as s:
            r = await rb.bogla(s, U(5551112), f"src_ig_tarix_{kod}", yangi=True)
            b = (await s.get(AdClick, 1))
            return r, b
    r, b = _run(f())
    assert r == {"kod": kod, "fan": "tarix", "birinchi": True, "signal": True}
    assert b.tg_user_id == 5551112 and b.yangi is True and b.capi_start_at is not None
    assert len(ushla) == 1
    ev = ushla[0]
    assert ev["event_name"] == "CompleteRegistration"
    assert ev["event_id"] == f"{kod}-start"
    assert ev["action_source"] == "website"
    assert ev["event_source_url"] == "https://uzzehn.uz/p/tarix"
    assert ev["user_data"]["external_id"] == [hashlib.sha256(b"5551112").hexdigest()]
    assert ev["user_data"]["fbc"].startswith("fb.1.")
    assert ev["user_data"]["client_ip_address"] == "203.0.113.7"
    assert ev["custom_data"] == {"content_category": "tarix", "new_user": 1}


def test_bogla_takror_va_begona(baza, sozlangan, ushla):
    kod = _bosish(baza)

    async def f():
        async with baza() as s:
            a = await rb.bogla(s, U(1), f"src_ig_tarix_{kod}", yangi=True)
            b = await rb.bogla(s, U(1), f"src_ig_tarix_{kod}", yangi=False)   # qayta /start
            c = await rb.bogla(s, U(2), f"src_ig_tarix_{kod}", yangi=True)    # boshqa odam
            d = await rb.bogla(s, U(1), f"src_ig_fizika_{kod}", yangi=True)   # fan mos emas
            e = await rb.bogla(s, U(1), "src_ig_tarix_999999999", yangi=True)  # yo'q kod
            f_ = await rb.bogla(s, U(1), f"src_tga_tarix_{kod}", yangi=True)  # tga sahifasiz
            row = await s.get(AdClick, 1)
            return a, b, c, d, e, f_, row
    a, b, c, d, e, f_, row = _run(f())
    assert a["birinchi"] and a["signal"]
    assert b == {"kod": kod, "fan": "tarix", "birinchi": False, "signal": False}
    assert c is None and d is None and e is None and f_ is None
    assert row.tg_user_id == 1
    assert len(ushla) == 1   # signal faqat bir marta


def test_bogla_eskirgan(baza, sozlangan, ushla):
    kod = _bosish(baza, created_at=datetime.utcnow() - timedelta(days=8))

    async def f():
        async with baza() as s:
            return await rb.bogla(s, U(7), f"src_ig_tarix_{kod}", yangi=True)
    assert _run(f()) is None
    assert ushla == []


def test_bogla_sozlanmagan(baza, sozlanmagan, ushla):
    kod = _bosish(baza)

    async def f():
        async with baza() as s:
            r = await rb.bogla(s, U(9), f"src_ig_tarix_{kod}", yangi=False)
            return r, await s.get(AdClick, 1)
    r, row = _run(f())
    assert r["birinchi"] is True and r["signal"] is False
    assert row.tg_user_id == 9 and row.capi_start_at is None
    assert ushla == []


def test_bogla_xavfsiz_xatoni_yutadi(sozlangan):
    class Buzuq:
        async def execute(self, *a, **k):
            raise RuntimeError("baza yo'q")

        async def rollback(self):
            pass
    assert _run(rb.bogla_xavfsiz(Buzuq(), U(1), "src_ig_tarix_123456789", yangi=True)) is None


def test_test_tugadi_bir_marta(baza, sozlangan, ushla):
    kod = _bosish(baza)

    async def f():
        async with baza() as s:
            await rb.bogla(s, U(77), f"src_ig_tarix_{kod}", yangi=True)
            a = await rb.test_tugadi(s, U(77), foiz=60)
            b = await rb.test_tugadi(s, U(77), foiz=70)
            c = await rb.test_tugadi(s, U(78), foiz=70)   # reklamadan kelmagan
            return a, b, c
    a, b, c = _run(f())
    assert (a, b, c) == (True, False, False)
    nomlar = [e["event_name"] for e in ushla]
    assert nomlar == ["CompleteRegistration", "TestFinished"]
    assert ushla[1]["event_id"] == f"{kod}-test"
    assert ushla[1]["custom_data"] == {"content_category": "tarix", "score": 60}


# ── Meta so'rovi ───────────────────────────────────────────────────

def test_sozlama_va_noop(sozlanmagan):
    assert meta_capi.sozlama() is None
    assert _run(meta_capi.yubor([meta_capi.hodisa("Lead", event_id="1", page="p")])) is False
    assert meta_capi.fonda([{}]) is None


def test_eski_hodisa_yuborilmaydi():
    hozir = time.time()
    assert meta_capi.eskimi({"event_time": int(hozir - 8 * 86400)}, hozir)
    assert meta_capi.eskimi({"event_time": int(hozir + 3600)}, hozir)
    assert not meta_capi.eskimi({"event_time": int(hozir - 3600)}, hozir)


def test_token_urlda_emas_tanada(sozlangan, monkeypatch):
    ushlangan = {}

    class Javob:
        status = 400

        async def text(self):
            return f'{{"error":"bad","echo":"access_token={TOKEN}"}}'

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

    class Sessiya:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        def post(self, url, data=None, timeout=None):
            ushlangan["url"], ushlangan["data"] = url, data
            return Javob()

    soxta = types.ModuleType("aiohttp")
    soxta.ClientSession = Sessiya
    soxta.ClientTimeout = lambda total: total
    monkeypatch.setitem(sys.modules, "aiohttp", soxta)

    jurnal = []
    monkeypatch.setattr(meta_capi.log, "warning", lambda m, *a: jurnal.append(m % a))

    ev = meta_capi.hodisa("Lead", event_id="123456789", page="https://uzzehn.uz/p/fizika")
    assert _run(meta_capi.yubor([ev])) is False
    assert ushlangan["url"] == "https://graph.facebook.com/v25.0/123456789012345/events"
    assert TOKEN not in ushlangan["url"]
    assert ushlangan["data"]["access_token"] == TOKEN
    assert ushlangan["data"]["test_event_code"] == "TEST4321"
    assert json.loads(ushlangan["data"]["data"])[0]["event_id"] == "123456789"
    assert jurnal and all(TOKEN not in j for j in jurnal)


def test_lead_va_xarid_hodisasi():
    b = {"kod": 987654321, "fan": "geografiya", "page": "https://uzzehn.uz/p/geografiya",
         "fbc": None, "fbp": "fb.1.1762244800000.1234567890", "ip": "198.51.100.2",
         "user_agent": "UA"}
    lead = meta_capi.lead_hodisasi(b)
    assert lead["event_name"] == "Lead" and lead["event_id"] == "987654321"
    assert "external_id" not in lead["user_data"] and "fbc" not in lead["user_data"]
    x = meta_capi.xarid_hodisasi(b, 42, value=399000, valyuta="UZS", sotuv_id=17)
    assert x["event_id"] == "987654321-purchase-17"
    assert x["custom_data"]["value"] == 399000 and x["custom_data"]["currency"] == "UZS"


# ── POST /api/click ────────────────────────────────────────────────

@pytest.fixture
def mijoz(baza, monkeypatch, sozlanmagan):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from webapp import clicks

    monkeypatch.setattr(clicks, "SessionLocal", baza)
    clicks._IZ.clear()
    app = FastAPI()
    app.include_router(clicks.router)
    return TestClient(app), baza


def _post(tc, tana, origin="https://uzzehn.uz", ip="198.51.100.9"):
    return tc.post("/api/click", content=json.dumps(tana),
                   headers={"Content-Type": "text/plain;charset=UTF-8", "Origin": origin,
                            "X-Forwarded-For": ip, "User-Agent": "Mozilla/5.0 Instagram 300"})


def test_click_yozadi_va_kod_qaytaradi(mijoz):
    tc, sm = mijoz
    r = _post(tc, {"fan": "fizika", "fbclid": "IwAR0abcdefghijk", "fbp": "fb.1.1762244800000.1234567890",
                   "utm_source": "ig", "utm_campaign": "fizika_24noy", "utm_content": "reel1<script>",
                   "page": "https://yomon.example/p", "name": "Ali", "phone": "+998901234567"})
    assert r.status_code == 200
    kod = r.json()["id"]
    assert 100_000_000 <= kod <= 999_999_999
    assert r.headers["access-control-allow-origin"] == "https://uzzehn.uz"
    assert r.headers["cache-control"] == "no-store"

    async def f():
        async with sm() as s:
            return await s.get(AdClick, 1)
    b = _run(f())
    assert b.kod == kod and b.fan == "fizika" and b.ip == "198.51.100.9"
    assert b.page == "https://uzzehn.uz/p/fizika"          # so'rovdagi page e'tiborsiz
    assert b.fbc.startswith("fb.1.") and b.fbc.endswith(".IwAR0abcdefghijk")
    assert b.utm_content == "reel1script"
    assert b.user_agent.startswith("Mozilla/5.0")
    ustunlar = {c.name for c in AdClick.__table__.columns}
    assert not {"name", "phone"} & ustunlar


def test_click_rad_etadi(mijoz):
    tc, _ = mijoz
    assert _post(tc, {"fan": "kimyo"}).status_code == 400
    assert tc.post("/api/click", content="{buzuq", headers={"Content-Type": "text/plain"}).status_code == 400
    assert tc.post("/api/click", content="x" * 5000, headers={"Content-Type": "text/plain"}).status_code == 413
    r = _post(tc, {"fan": "tarix"}, origin="https://boshqa.example")
    assert r.status_code == 200 and "access-control-allow-origin" not in r.headers


def test_click_limit(mijoz):
    tc, _ = mijoz
    kodlar = [_post(tc, {"fan": "tarix"}, ip="192.0.2.5").status_code for _ in range(21)]
    assert kodlar[:20] == [200] * 20 and kodlar[20] == 429
    assert _post(tc, {"fan": "tarix"}, ip="192.0.2.6").status_code == 200


# ── Xarid (Purchase) ───────────────────────────────────────────────

def _user(sm, uid, tg):
    async def f():
        async with sm() as s:
            s.add(User(id=uid, tg_user_id=tg, first_name="Test"))
            await s.commit()
    _run(f())


def _bogla(sm, tg, kod):
    async def f():
        async with sm() as s:
            return await rb.bogla(s, U(tg), f"src_ig_tarix_{kod}", yangi=True)
    return _run(f())


class Sotuv:
    def __init__(self, id, user_id, amount_paid):
        self.id, self.user_id, self.amount_paid = id, user_id, amount_paid
        # Meta'ga bormasligi kerak bo'lgan maydonlar:
        self.note, self.receipt_file_id, self.phone = "chek maxfiy", "AgADmaxfiy", "+998900000000"


@pytest.fixture
def ushla_yubor(monkeypatch):
    yuborilgan = []

    async def soxta(ev):
        yuborilgan.extend(ev)
        return True
    monkeypatch.setattr(meta_capi, "yubor", soxta)
    return yuborilgan


def _xarid(sm, monkeypatch, sotuv):
    monkeypatch.setattr(rb, "_SESSIYA", sm)

    async def f():
        t = rb.xarid_fonda(sotuv)
        return (await t) if t else "rejalashtirilmadi"
    return _run(f())


def test_xarid_reklamadan_kelgan(baza, sozlangan, ushla, ushla_yubor, monkeypatch):
    kod = _bosish(baza)
    _user(baza, 41, 5551112)
    _bogla(baza, 5551112, kod)
    ev = _xarid(baza, monkeypatch, Sotuv(17, 41, 399000))
    assert ushla_yubor == [ev]
    assert ev["event_name"] == "Purchase" and ev["event_id"] == f"{kod}-purchase-17"
    assert ev["action_source"] == "website" and ev["event_source_url"] == "https://uzzehn.uz/p/tarix"
    assert ev["custom_data"] == {"content_category": "tarix", "value": 399000, "currency": "UZS"}
    assert set(ev["user_data"]) == {"external_id", "fbc", "fbp", "client_ip_address", "client_user_agent"}
    assert ev["user_data"]["external_id"] == [hashlib.sha256(b"5551112").hexdigest()]
    assert ev["user_data"]["fbp"] == "fb.1.1762244800000.1234567890"
    assert ev["user_data"]["client_ip_address"] == "203.0.113.7"
    assert "maxfiy" not in json.dumps(ev) and "+998" not in json.dumps(ev)


def test_xarid_reklamasiz_hech_narsa(baza, sozlangan, ushla, ushla_yubor, monkeypatch):
    _user(baza, 50, 700)                       # reklama bosishi yo'q
    _bosish(baza, kod=222333444)               # bosish bor, lekin hech kimga bog'lanmagan
    _user(baza, 51, 701)
    eski = _bosish(baza, kod=555666777, created_at=datetime.utcnow() - timedelta(days=29))

    async def eskini_bogla():                  # 29 kunlik bosish — hisobga olinmaydi
        async with baza() as s:
            from sqlalchemy import select as _sel
            b = (await s.execute(_sel(AdClick).where(AdClick.kod == eski))).scalar_one()
            b.tg_user_id, b.linked_at = 701, datetime.utcnow() - timedelta(days=29)
            await s.commit()
    _run(eskini_bogla())
    assert _xarid(baza, monkeypatch, Sotuv(1, 50, 399000)) is None
    assert _xarid(baza, monkeypatch, Sotuv(2, 51, 399000)) is None
    assert _xarid(baza, monkeypatch, Sotuv(3, 999, 399000)) is None          # bunday user yo'q
    assert _xarid(baza, monkeypatch, Sotuv(4, None, 399000)) == "rejalashtirilmadi"
    assert _xarid(baza, monkeypatch, Sotuv(5, 50, 0)) == "rejalashtirilmadi"
    assert ushla_yubor == []


def test_xarid_sozlanmagan(baza, sozlanmagan, ushla_yubor, monkeypatch):
    assert _xarid(baza, monkeypatch, Sotuv(6, 41, 399000)) == "rejalashtirilmadi"
    assert ushla_yubor == []


def test_xarid_capi_xatosi_sotuvga_tegmaydi(baza, sozlangan, ushla, monkeypatch):
    kod = _bosish(baza)
    _user(baza, 41, 9001)
    _bogla(baza, 9001, kod)

    async def portlaydi(ev):
        raise RuntimeError("Meta ishlamayapti")
    monkeypatch.setattr(meta_capi, "yubor", portlaydi)
    assert _xarid(baza, monkeypatch, Sotuv(9, 41, 399000)) is None   # xato fonda yutiladi

    class Buzuq:
        user_id, amount_paid = 41, 1

        @property
        def id(self):
            raise RuntimeError("buzuq sotuv")

    async def f():
        return rb.xarid_fonda(Buzuq())
    assert _run(f()) is None                                        # chaqiruv joyida xato yo'q
    assert rb.xarid_fonda(Sotuv(9, 41, 399000)) is None              # loop'siz ham xato yo'q


def test_xarid_ilmogi_commitdan_keyin_va_oralgan():
    import inspect
    from bot.handlers.sotuv import sotuv_panel as sp, tez_sotuv as tz
    for fn, nom in ((sp.q_saqla, "natija.sale"), (sp._kitob_saqla, "sale"), (tz._saqla, "sale")):
        src = inspect.getsource(fn)
        assert src.count("xarid_fonda") == 1
        i = src.index(f"_rb.xarid_fonda({nom})")
        assert src.rindex("await session.commit()", 0, i) < i       # commit'dan keyin
        blok = src[src.rindex("try:", 0, i):src.index("pass", i)]
        assert "except Exception" in blok                             # try/except ichida


def test_xarid_valyutasi(monkeypatch):
    monkeypatch.setattr(settings, "META_CURRENCY", "UZS", raising=False)
    assert meta_capi.xarid_valyutasi(399000) == (399000, "UZS")
    monkeypatch.setattr(settings, "META_CURRENCY", "usd", raising=False)
    monkeypatch.setattr(settings, "META_UZS_PER_USD", "", raising=False)
    assert meta_capi.xarid_valyutasi(399000) is None                 # kurs yo'q — yuborilmaydi
    monkeypatch.setattr(settings, "META_UZS_PER_USD", "12 500", raising=False)
    assert meta_capi.xarid_valyutasi(399000) == (31.92, "USD")
    monkeypatch.setattr(settings, "META_CURRENCY", "EUR", raising=False)
    assert meta_capi.xarid_valyutasi(399000) is None
    assert meta_capi.xarid_valyutasi(0) is None
