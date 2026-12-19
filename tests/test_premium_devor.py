# -*- coding: utf-8 -*-
"""Bepul va premium chegarasi — 02.09.2026 talabi.

Bepul: kuniga 20 ta test.
Premium (kurs a'zolari): yechim, nazariya, video va tahlil.
Bepul o'quvchi ularga urinsa — kursga yozilish taklifi chiqadi.
"""
import ast
import pathlib

ILDIZ = pathlib.Path(__file__).resolve().parents[1]


def test_kunlik_chegara_tarifdan_keladi():
    """Chegara qiymati `bot/services/tarif.py` da — yagona manba.

    Bu yerda aniq raqam qulflanmaydi: raqam qaror bilan o'zgaradi
    (20 -> 10, 02.09.2026). Qulflanadigan narsa — eski nom yangi
    manbaga ishora qilishi, aks holda ikki qiymat bir-biridan
    uzilib qoladi.
    """
    from bot.services.tarif import KUNLIK_BEPUL
    from bot.services.test_engine import DAILY_FREE_LIMIT

    assert DAILY_FREE_LIMIT == KUNLIK_BEPUL
    assert KUNLIK_BEPUL > 0


def test_tahlil_premium():
    manba = (ILDIZ / "webapp" / "server.py").read_text(encoding="utf-8")
    for yol in ("api_weak_topics", "api_topic_progress"):
        bolim = manba.split(f"async def {yol}(")[1][:800]
        assert "if not is_premium(user):" in bolim, yol
        assert 'HTTPException(403, "premium_kerak")' in bolim, yol


def test_nazariya_va_yechim_premium():
    manba = (ILDIZ / "webapp" / "journey_api.py").read_text(encoding="utf-8")
    for yol in ("yechim", "nazariya", "rasm_nazariya", "rasm_namuna"):
        bolim = manba.split(f"async def {yol}(")[1][:700]
        assert "_premium_shart(session, auth)" in bolim, yol


def test_rasm_yollari_belgi_bilan_ochiladi():
    """`<img>` sarlavha yubora olmaydi — belgi manzilda keladi."""
    manba = (ILDIZ / "webapp" / "journey_api.py").read_text(encoding="utf-8")
    assert "async def rasm_kirishi(" in manba
    for yol in ("rasm_nazariya", "rasm_namuna"):
        bolim = manba.split(f"async def {yol}(")[1][:300]
        assert "Depends(rasm_kirishi)" in bolim, yol

    js = (ILDIZ / "webapp" / "static" / "js" / "journey.js").read_text(encoding="utf-8")
    assert "function jRasm(" in js
    assert "jRasm(`/api/j/rasm/nazariya" in js
    assert "jRasm(`/api/j/rasm/namuna" in js


def test_taklif_ekranlari_bor():
    js = (ILDIZ / "webapp" / "static" / "js" / "journey.js").read_text(encoding="utf-8")
    assert "function jPremium(" in js
    assert "e.status === 403" in js
    app = (ILDIZ / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "function premiumTaklifiHtml(" in app
    # Chegara raqami QO'LDA yozilmasin: u `/api/sozlama` dan keladi.
    # Ilgari bu yerda "20 ta test" qulflangan edi va chegara 10 ga
    # tushirilganda ekranda eski raqam qolib ketdi.
    assert "SOZLAMA.kunlik_bepul" in app
    assert "20 ta test" not in app


def test_js_sintaksis():
    import shutil
    import subprocess

    node = shutil.which("node")
    if node is None:
        return
    for fayl in (ILDIZ / "webapp" / "static" / "js").glob("*.js"):
        natija = subprocess.run([node, "--check", str(fayl)],
                                capture_output=True, text=True)
        assert natija.returncode == 0, f"{fayl.name}: {natija.stderr}"
