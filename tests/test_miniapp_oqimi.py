# -*- coding: utf-8 -*-
"""Mini ilova botdagi oqimni takrorlaydi — 02.09.2026 kelishuvi.

Muhim shart: mantiq TAKRORLANMASIN. Mini ilova API si botdagi
`adaptiv`/`namuna` xizmatlarining o'zini chaqiradi va model (API)
ishlatmaydi.
"""
import ast
import pathlib

ILDIZ = pathlib.Path(__file__).resolve().parents[1]
API = ILDIZ / "webapp" / "journey_api.py"
JS = ILDIZ / "webapp" / "static" / "js" / "journey.js"


def test_yollar_ulangan():
    import webapp.server as server

    yollar = {r.path for r in server.app.routes if hasattr(r, "path")}
    for yol in ("/api/j/holat", "/api/j/olchov", "/api/j/qism",
                "/api/j/javob", "/api/j/bilmadim"):
        assert yol in yollar, yol


def test_botdagi_dvigatel_ishlatiladi():
    manba = API.read_text(encoding="utf-8")
    assert "adaptiv.keyingi_mavzu(" in manba
    assert "adaptiv.mavzu_toplami(" in manba
    assert "adaptiv.qism_rejasi(" in manba
    assert "namuna.usul_namunasi(" in manba


def test_model_chaqirilmaydi():
    """Talab: «api ishlatmay» — savol ham, yechim ham bazadan."""
    manba = API.read_text(encoding="utf-8")
    assert "ai_service" not in manba
    assert "chat_tutor" not in manba
    assert "generate_test" not in manba


def test_kirish_himoyalangan():
    """Har bir yo'l Telegram imzosini talab qilsin."""
    daraxt = ast.parse(API.read_text(encoding="utf-8"))
    for tugun in ast.walk(daraxt):
        if not isinstance(tugun, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        bezaklar = [ast.unparse(d) for d in tugun.decorator_list]
        if not any("router." in b for b in bezaklar):
            continue
        argumentlar = ast.unparse(tugun.args)
        # Rasm yo'llari `rasm_kirishi` bilan: `<img>` sarlavha yubora
        # olmaydi, shuning uchun belgi manzilda keladi.
        assert ("get_current_user" in argumentlar
                or "rasm_kirishi" in argumentlar), tugun.name


def _funksiya_manbasi(nom: str) -> str:
    """Funksiyaning TO'LIQ manbasi.

    Ilgari bu yerda `[:1200]` kabi qat'iy kesim ishlatilardi va
    funksiyaga bir necha qator qo'shilishi bilan test yiqilardi —
    xatti-harakat o'zgarmagan bo'lsa ham. Kesim o'rniga AST bo'yicha
    aniq funksiya olinadi.
    """
    import ast

    daraxt = ast.parse(API.read_text(encoding="utf-8"))
    for tugun in ast.walk(daraxt):
        if (isinstance(tugun, (ast.FunctionDef, ast.AsyncFunctionDef))
                and tugun.name == nom):
            return ast.unparse(tugun)
    raise AssertionError(f"{nom} funksiyasi topilmadi")


def test_bilmadim_va_yechim_ajratilgan():
    """O'lchovda «Bilmadim», o'rganishda «Yechim» — botdagidek."""
    olchov = _funksiya_manbasi("olchov")
    assert "'bilmadim_bor': True" in olchov and "'yechim_bor': False" in olchov
    qism = _funksiya_manbasi("qism")
    assert "'bilmadim_bor': False" in qism and "'yechim_bor': True" in qism


def test_js_tartibi_namuna_keyin_test():
    matn = JS.read_text(encoding="utf-8")
    assert matn.index("function jNamuna(") < matn.index("function jSessiyaBoshla(")
    # 5 ta xatoda nazariyaga qaytaradi
    assert "J.ketma_ket_xato >= 5" in matn
    # «Bilmadim» chegarasi to'plam hajmiga moslashadi
    assert "Math.min(5, Math.max(2, J.savollar.length))" in matn


def test_sahifa_va_skript_ulangan():
    html = (ILDIZ / "webapp" / "static" / "index.html").read_text(encoding="utf-8")
    assert 'data-page="journey"' in html
    assert "/js/journey.js" in html
    assert 'onclick="journeyStart()"' in html
