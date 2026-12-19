# -*- coding: utf-8 -*-
"""Mock imtihon tugmalari — kam qator, aniq holat.

Muammo (talab, 02.09.2026). Bitta savol ostida oltita qatorgacha tugma
bo'lardi: variantlar, tozalash, belgilash, uchta navigatsiya tugmasi,
«keyingi belgilanmagan» va yakunlash. Telefonda savolning o'zi
yuqoriga siqilib, chizmali topshiriqda umuman ko'rinmay qolardi.

Ikkinchi muammo: javob yozilgani bilinmasdi. Ochiq savolda tugmada
«⌨️ a) javob (1 ball)» turardi va o'quvchi nimani kiritganini
ko'rish uchun uni qayta ochishi kerak edi.
"""
from dataclasses import dataclass, field

from bot.handlers.mock_premium import _javob_klaviatura, _javob_qisqa


@dataclass
class SoxtaItem:
    """Mock topshirig'i.

    `ball` — SATR: "2,2" bitta bo'lak, "1,5+1,7" ikki bo'lak
    (`mock_engine.ball_qismlari` shu shaklda ajratadi).
    """
    slot_no: int
    test_kind: str = "Y-1"
    ball: str = "1,0"


@dataclass
class SoxtaJavob:
    answer_raw: str = ""
    flagged: bool = False


def _tugmalar(kb):
    return [b for q in kb.inline_keyboard for b in q]


def _matnlar(kb):
    return [b.text for b in _tugmalar(kb)]


ITEMS = [SoxtaItem(slot_no=i) for i in range(1, 11)]


# ── Qatorlar soni ───────────────────────────────────────────────

def test_variantli_savolda_kop_qator_yoq():
    kb = _javob_klaviatura(ITEMS[2], {}, ITEMS, urinish_id=1)
    assert len(kb.inline_keyboard) <= 4, (
        f"{len(kb.inline_keyboard)} qator — savol ekrandan chiqib ketadi")


def test_ochiq_savolda_ham_qator_cheklangan():
    item = SoxtaItem(slot_no=3, test_kind="Y-3", ball="1,5+1,7")
    berilgan = {(3, "a"): SoxtaJavob("12"), (3, "b"): SoxtaJavob("7")}
    kb = _javob_klaviatura(item, berilgan, ITEMS, urinish_id=1)
    # bo'lak tugmalari + tozalash/belgilash + navigatsiya + yakunlash
    assert len(kb.inline_keyboard) <= 6


# ── Javob berilgani ko'rinadi ───────────────────────────────────

def test_tanlangan_variant_belgilanadi():
    berilgan = {(3, ""): SoxtaJavob("B")}
    matnlar = _matnlar(_javob_klaviatura(ITEMS[2], berilgan, ITEMS, 1))
    assert "✅ B" in matnlar
    assert "A" in matnlar and "✅ A" not in matnlar


def test_ochiq_javob_tugmada_korinadi():
    """O'quvchi nimani yozganini tekshirish uchun ochib ko'rmasin."""
    item = SoxtaItem(slot_no=4, test_kind="Y-3", ball="1,5+1,7")
    berilgan = {(4, "a"): SoxtaJavob("42")}
    matnlar = _matnlar(_javob_klaviatura(item, berilgan, ITEMS, 1))
    assert any("42" in m for m in matnlar), matnlar


def test_javobsiz_bolakda_taklif_matni():
    item = SoxtaItem(slot_no=4, test_kind="Y-3", ball="1,5+1,7")
    matnlar = _matnlar(_javob_klaviatura(item, {}, ITEMS, 1))
    assert any("javob" in m for m in matnlar)


def test_xaritada_umumiy_holat_korinadi():
    """«Nechtasiga javob berdim» — alohida ekran ochmasdan."""
    berilgan = {(1, ""): SoxtaJavob("A"), (2, ""): SoxtaJavob("C")}
    matnlar = _matnlar(_javob_klaviatura(ITEMS[4], berilgan, ITEMS, 1))
    assert any(m.startswith("🗂") and "/10" in m for m in matnlar), matnlar


# ── Tozalash faqat kerak bo'lganda ──────────────────────────────

def test_javobsiz_savolda_tozalash_tugmasi_yoq():
    """Bo'sh savolda «tozalash» — ma'nosiz tugma."""
    matnlar = _matnlar(_javob_klaviatura(ITEMS[2], {}, ITEMS, 1))
    assert not any("Tozalash" in m or "tozalash" in m for m in matnlar)


def test_javobli_savolda_tozalash_bor():
    berilgan = {(3, ""): SoxtaJavob("B")}
    matnlar = _matnlar(_javob_klaviatura(ITEMS[2], berilgan, ITEMS, 1))
    assert any("Tozalash" in m for m in matnlar)


def test_kop_bolakda_tozalash_menyusi():
    """Har bo'lakka alohida 🧽 qo'yilsa ekran to'lib ketadi."""
    item = SoxtaItem(slot_no=5, test_kind="Y-3", ball="1,5+1,7+1,0")
    berilgan = {(5, "a"): SoxtaJavob("1"), (5, "b"): SoxtaJavob("2")}
    kb = _javob_klaviatura(item, berilgan, ITEMS, 1)
    manzillar = [b.callback_data for b in _tugmalar(kb)]
    assert any(m.startswith("mk:clrmenu:") for m in manzillar), manzillar


# ── Qisqartirish ────────────────────────────────────────────────

def test_uzun_javob_qisqartiriladi():
    assert _javob_qisqa("12345678901234567890").endswith("…")
    assert len(_javob_qisqa("12345678901234567890")) <= 13


def test_qisqa_javob_tegilmaydi():
    assert _javob_qisqa("42") == "42"
    assert _javob_qisqa("  3,14  ") == "3,14"
