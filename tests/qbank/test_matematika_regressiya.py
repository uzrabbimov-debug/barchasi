"""Matematika korpusi o'zgarmasligining qo'riqchisi.

Foydalanuvchi talabi (2026-08-13): «matematika test tuzish qoidlari saqlansin,
fizikani alohida qoida qil». Fizika qo'shilishi matematikaga tegmasligi kerak.

Faza 1 da bu testlar **etalonni o'lchab tasdiqlaydi** (TEST-000b va TEST-056
ning asosi). Faza 5 da `preamble()` refaktoridan keyin ular to'liq qo'riqchiga
aylanadi (TEST-000, TEST-000b, TEST-000c), Faza 8 da yakuniy o'lchov bo'ladi.

Etalon fayli: `tasks/task-2026-08-13-fizika-mock-import/matematika-etalon.json`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "qbank"))
sys.path.insert(0, str(ROOT / "tools"))

ETALON = (ROOT / "tasks" / "task-2026-08-13-fizika-mock-import" /
          "matematika-etalon.json")


@pytest.fixture(scope="module")
def etalon() -> dict:
    if not ETALON.exists():
        pytest.skip(f"etalon hali olinmagan: {ETALON}")
    return json.loads(ETALON.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def hozir() -> dict:
    if not (ROOT / "data" / "ai_ustoz.db").exists():
        pytest.skip("ishchi baza yo'q")
    import matematika_etalon as ME
    return ME.yigish()


# ─────────────────────────── preambula ───────────────────────────

def test_preamble_ozgarmagan(etalon, hozir):
    """TEST-000 (asos): render preambulasi etalondagidek.

    Bu Faza 5 ning asosiy qo'riqchisi: `PREAMBLE` global konstantasi
    `preamble(subject_code)` funksiyasiga aylantirilganda `'math'` chaqiruvi
    aynan shu satrni qaytarishi shart.
    """
    assert hozir["preamble_sha"] == etalon["preamble_sha"], (
        "PREAMBLE o'zgargan — matematikaning 20 786 savoli xavf ostida. "
        "Fizika makroslari umumiy preambulaga qo'shilgan bo'lishi mumkin."
    )


def test_preamble_fizikaga_oid_narsa_yoq(hozir):
    """TEST-000c (asos): fizika makroslari umumiy preambulaga sizib o'tmagan."""
    matn = hozir.get("preamble_matn", "")
    for belgi in ("circuitikz", "fizika.tex", "fzZanjir", "grafikXT"):
        assert belgi not in matn, (
            f"preambulada fizikaga oid '{belgi}' bor — u faqat "
            f"preamble('physics') ichida bo'lishi kerak"
        )


# ─────────────────────────── render ───────────────────────────

def test_namunalar_bir_xil_render_boladi(etalon, hozir):
    """TEST-000b (asos): namunaviy matematika savollari piksel-bay-piksel bir xil.

    Render deterministik ekani o'lchab tekshirilgan: bir xil `latex_body`
    ikki marta render qilinganda bayt-baytiga bir xil JPEG chiqadi.
    """
    eski = {n["id"]: n for n in etalon["namunalar"]}
    farq = []
    for n in hozir["namunalar"]:
        e = eski.get(n["id"])
        if e is None:
            farq.append(f"id={n['id']} etalonda yo'q")
        elif e["jpeg_sha"] != n["jpeg_sha"]:
            farq.append(f"id={n['id']} ({n['figure_kind']}) render natijasi o'zgardi")
    assert not farq, "; ".join(farq)


def test_namunalar_qoplami_yetarli(etalon):
    """Etalon bir turdagi savolga tayanmasligi kerak — kamida 2 xil `figure_kind`."""
    turlar = {n["figure_kind"] for n in etalon["namunalar"]}
    assert len(etalon["namunalar"]) >= 5, "namuna juda kam"
    assert len(turlar) >= 2, f"faqat bitta tur qoplangan: {turlar}"


# ─────────────────────────── baza va bot ───────────────────────────

def test_matematika_savollari_soni_ozgarmagan(etalon, hozir):
    """Fizika importi matematika qatorlarini o'chirmagan/qo'shmagan."""
    assert hozir["sanoqlar"]["savollar"] == etalon["sanoqlar"]["savollar"]
    assert hozir["sanoqlar"]["usullar"] == etalon["sanoqlar"]["usullar"]


def test_botga_yetkazilgan_toplam_ozgarmagan(etalon, hozir):
    """TEST-056 (asos): foydalanuvchi ko'radigan matematika savollari to'plami.

    `yetkazilgan` — `tests` jadvalidagi bankdan kelgan matematika qatorlari.
    Bu son kamaysa mahsulot buziladi; ko'paysa — kutilmagan savol chiqib ketgan.
    """
    e, h = etalon["bot_tanlovi"], hozir["bot_tanlovi"]
    assert h["yetkazilgan_soni"] == e["yetkazilgan_soni"], (
        f"botdagi matematika savollari soni o'zgardi: "
        f"{e['yetkazilgan_soni']} -> {h['yetkazilgan_soni']}")
    assert h["yetkazilgan_sha"] == e["yetkazilgan_sha"], \
        "botdagi matematika savollarining aynan to'plami o'zgardi"


def test_yangi_nomzod_paydo_bolmagan(etalon, hozir):
    """`bank_to_bot` filtri o'zgarsa bu son ko'tariladi va farq ko'rinadi."""
    e, h = etalon["bot_tanlovi"], hozir["bot_tanlovi"]
    assert h["nomzod_soni"] == e["nomzod_soni"], (
        f"ko'chirilmagan nomzodlar soni o'zgardi: "
        f"{e['nomzod_soni']} -> {h['nomzod_soni']} — `bank_to_bot` tanlov "
        f"shartlari o'zgargan bo'lishi mumkin")
