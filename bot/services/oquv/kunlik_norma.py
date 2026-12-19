# -*- coding: utf-8 -*-
"""Kunlik norma: bir kunda 100 ta test (savol javobi) — NORMAL.

Bitta joyda turadi: Excel tahlil, premium eslatma va admin xabarlari
bir xil chegaradan foydalansin — ikki ekranda ikki xil «past» bo'lmasin.

HAJM (kunlik javoblar soni):
    0          ⛔ ishlamadi
    1–49       🔴 past            (normaning yarmidan kam)
    50–99      🟡 normadan kam
    100–149    🟢 normal
    150+       🔵 yuqori

ANIQLIK (to'g'ri javob foizi) — faqat kamida `ANIQLIK_MIN` javobda
baholanadi: 5 ta savolda 100% «yuqori natija» emas, tasodif.
    <60%   past · 60–79% o'rta · 80%+ yuqori
"""
from __future__ import annotations

KUNLIK_NORMA = 100
PAST_CHEGARA = 50           # shundan kam — past
YUQORI_CHEGARA = 150        # shundan ko'p — yuqori
ANIQLIK_MIN = 20
ANIQLIK_PAST = 60
ANIQLIK_YUQORI = 80

ISHLAMADI = "⛔ ishlamadi"
PAST = "🔴 past"
KAM = "🟡 normadan kam"
NORMAL = "🟢 normal"
YUQORI = "🔵 yuqori"
KAM_MALUMOT = "— kam ma'lumot"


def hajm_darajasi(soni: int) -> str:
    soni = int(soni or 0)
    if soni <= 0:
        return ISHLAMADI
    if soni < PAST_CHEGARA:
        return PAST
    if soni < KUNLIK_NORMA:
        return KAM
    if soni < YUQORI_CHEGARA:
        return NORMAL
    return YUQORI


def norma_foizi(soni: int) -> int:
    """Normaning necha foizi bajarildi (100 ta = 100%)."""
    return round(100 * int(soni or 0) / KUNLIK_NORMA)


def aniqlik_darajasi(togri: int, soni: int) -> str:
    soni = int(soni or 0)
    if soni < ANIQLIK_MIN:
        return KAM_MALUMOT
    f = 100 * int(togri or 0) / soni
    if f < ANIQLIK_PAST:
        return "🔴 past"
    if f < ANIQLIK_YUQORI:
        return "🟡 o'rta"
    return "🟢 yuqori"


def izoh_satri() -> str:
    return (f"Kunlik norma: {KUNLIK_NORMA} ta test. 0 — ishlamadi; 1–{PAST_CHEGARA - 1} — past; "
            f"{PAST_CHEGARA}–{KUNLIK_NORMA - 1} — normadan kam; {KUNLIK_NORMA}–{YUQORI_CHEGARA - 1} — normal; "
            f"{YUQORI_CHEGARA}+ — yuqori. Aniqlik {ANIQLIK_MIN}+ javobda baholanadi: "
            f"<{ANIQLIK_PAST}% past, {ANIQLIK_PAST}–{ANIQLIK_YUQORI - 1}% o'rta, {ANIQLIK_YUQORI}%+ yuqori.")
