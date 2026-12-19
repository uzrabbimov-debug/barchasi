# -*- coding: utf-8 -*-
"""v2 (03.11.2026) yangilanishi: xatolar tuzatilgani va yangi ko'rinish.

Bazaga yozmaydigan, tarmoqsiz testlar: kechikkan tugma javobi, natija
ekranining zaxira yo'li, Zehan Coin nomi, statik fayllar keshi.
"""
import asyncio
import os
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

os.environ.setdefault("DEV_AUTH_BYPASS", "true")


def _run(coro):
    return asyncio.get_event_loop().run_until_complete(coro) if False else asyncio.run(coro)


# ---------- kechikkan tugma javobi ----------
def test_eski_sorov_faqat_shu_xatoni_yutadi():
    from aiogram.exceptions import TelegramBadRequest
    from aiogram.methods import AnswerCallbackQuery, SendMessage

    from bot.services.umumiy.eski_sorov import EskiSorovniYut

    mw = EskiSorovniYut()
    usul = AnswerCallbackQuery(callback_query_id="1")

    async def eski(bot, method):
        raise TelegramBadRequest(method=method, message="Bad Request: query is too old and response timeout expired or query ID is invalid")

    async def boshqa(bot, method):
        raise TelegramBadRequest(method=method, message="Bad Request: message to edit not found")

    async def yaxshi(bot, method):
        return True

    assert _run(mw(eski, None, usul)) is True
    assert _run(mw(yaxshi, None, usul)) is True
    with pytest.raises(TelegramBadRequest):
        _run(mw(boshqa, None, usul))
    # Boshqa metodlarga umuman tegilmaydi
    xabar = SendMessage(chat_id=1, text="x")
    with pytest.raises(TelegramBadRequest):
        _run(mw(eski, None, xabar))


def test_eski_sorov_botga_ulangan():
    matn = Path("bot/main.py").read_text(encoding="utf-8")
    assert "EskiSorovniYut()" in matn


# ---------- /test natijasi: rasmli xabarda ham chiqadi ----------
class _Holat:
    def __init__(self, data):
        self.data = dict(data)

    async def get_data(self):
        return dict(self.data)

    async def clear(self):
        self.data = {}


class _Xabar:
    def __init__(self):
        self.yuborildi = []

    async def edit_text(self, text, reply_markup=None):
        from aiogram.exceptions import TelegramBadRequest
        raise TelegramBadRequest(method=None, message="Bad Request: there is no text in the message to edit")

    async def answer(self, text, reply_markup=None):
        self.yuborildi.append((text, reply_markup))


class _Sessiya:
    async def execute(self, *_a, **_k):
        return SimpleNamespace(all=lambda: [(7, "Qadimgi Misr")])


def test_natija_rasmli_xabarda_yangi_xabar_bolib_chiqadi():
    from bot.handlers.oquv import tests as t

    user = SimpleNamespace(streak_days=3, xp=1280, daily_test_count=10,
                           role="free", premium_until=None, premium_subject_id=None,
                           role_subject_id=None, current_subject_id=5, tg_user_id=1)
    holat = _Holat({"session_total": 4, "session_correct": 1, "session_xp": 24,
                    "session_xato": 3, "session_mavzular": {"7": [3, 0], "8": [1, 1]}})
    xabar = _Xabar()
    _run(t._finish_session(xabar, holat, _Sessiya(), user))
    assert xabar.yuborildi, "natija yuborilmadi"
    matn, kb = xabar.yuborildi[0]
    assert "1/4" in matn and "Zehan Coin" in matn
    assert "Qadimgi Misr" in matn
    datalar = [b.callback_data for q in kb.inline_keyboard for b in q]
    assert "topic:7" in datalar and "mist:open" in datalar
    assert "test:new" in datalar and "menu:home" in datalar
    assert holat.data == {}


# ---------- nom: «Zehan Coin» ----------
def test_eski_nom_foydalanuvchi_matnida_qolmadi():
    jonli = [p for p in Path("bot/handlers").rglob("*.py") if p.parent.name != "handlers"]
    jonli += [p for p in Path("bot/services").rglob("*.py") if p.parent.name != "services"]
    jonli += list(Path("webapp/static/js").glob("*.js")) + [Path("webapp/static/index.html")]
    import ast

    qolgan = []
    for p in jonli:
        matn = p.read_text(encoding="utf-8", errors="ignore")
        if p.suffix != ".py":
            for i, q in enumerate(matn.splitlines(), 1):
                if "ZehnCoin" in q and not q.strip().startswith(("//", "*", "<!--")):
                    qolgan.append(f"{p}:{i}")
            continue
        # Faqat foydalanuvchiga boradigan satrlar: izoh va docstring hisoblanmaydi.
        daraxt = ast.parse(matn)
        docstr = {id(n.body[0].value) for n in ast.walk(daraxt)
                  if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                  and n.body and isinstance(n.body[0], ast.Expr)
                  and isinstance(getattr(n.body[0], "value", None), ast.Constant)}
        for n in ast.walk(daraxt):
            if (isinstance(n, ast.Constant) and isinstance(n.value, str)
                    and "ZehnCoin" in n.value and id(n) not in docstr):
                qolgan.append(f"{p}:{n.lineno}")
    assert not qolgan, qolgan


def test_daraja_bloki_yangi_nomda():
    from bot.services.umumiy import ui
    assert "Zehan Coin" in ui.level_block(1280)


# ---------- Mini App: kesh va siqish ----------
@pytest.fixture(scope="module")
def mijoz():
    from fastapi.testclient import TestClient
    import webapp.server as srv
    with TestClient(srv.app) as c:
        yield c


def test_versiyali_fayl_uzoq_keshlanadi(mijoz):
    bosh = mijoz.get("/")
    havola = re.search(r'src="(/js/app\.js\?v=[^"]+)"', bosh.text).group(1)
    javob = mijoz.get(havola)
    assert javob.status_code == 200
    assert "immutable" in javob.headers.get("cache-control", "")
    # versiyasiz so'rov — avvalgidek keshsiz
    assert "no-store" in mijoz.get("/js/app.js").headers.get("cache-control", "")


def test_js_siqib_beriladi(mijoz):
    javob = mijoz.get("/js/app.js", headers={"Accept-Encoding": "gzip"})
    assert javob.headers.get("content-encoding") == "gzip"


def test_v2_fayllari_ulangan(mijoz):
    html = mijoz.get("/").text
    assert "/css/v2.css" in html and "/js/v2.js" in html
    assert 'data-page="coin"' in html
    # KaTeX endi boshda yuklanmaydi (dangasa yuklash app.js da)
    assert "katex.min.js" not in html
    assert mijoz.get("/js/v2.js").status_code == 200
    assert mijoz.get("/css/v2.css").status_code == 200
