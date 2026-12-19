# -*- coding: utf-8 -*-
"""O'qitish dvigatelining sozlamalari — chegaralar bitta joyda.

NEGA. Talab: «Chegaralar config orqali sozlansin. Hardcode hamma
joyga tarqalmasin». Ilgari `80.0` degan raqam `adaptiv.py`,
`recommender.py` va uchta handlerda alohida yozilgan edi —
chegarani o'zgartirish uchun beshta faylni topish kerak edi.

Bu yerda sukut qiymatlar turadi, `app_settings` dagi
`oquv_sozlama` kaliti esa ularni FAN BO'YICHA ustiga yozadi.
Ya'ni biologiyaning takror jadvali matematikanikidan farq qilishi
mumkin, ikkalasi ham koddagi bitta qiymatga tegmaydi.

    {"7": {"takror_kunlar": [1, 3, 7, 14, 30, 90]}}

Fan raqami (`subjects.id`) matn kalit sifatida yoziladi — JSON
butun sonli kalitni saqlamaydi.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from typing import Optional

from bot.database import get_setting

KALIT = "oquv_sozlama"

# Biologiya fanining raqami (`subjects.code = 'biology'`)
BIOLOGIYA = 7


@dataclass(frozen=True)
class Sozlama:
    # ── mahorat chegaralari (0..100) ──
    bilmaydi_chegara: float = 40.0     # < shu → ZERO
    ozlashtirish_chegara: float = 80.0  # ≥ shu → MASTERED
    # MASTERED uchun ball yetmaydi: dalil ham yetarli bo'lishi kerak
    ishonch_chegara: float = 0.6

    # ── mavzuga kirishdagi pre-check ──
    precheck_savol: int = 4
    precheck_biladi: float = 90.0      # ≥ → uzun dars majburiy emas
    precheck_qisman: float = 60.0      # ≥ → faqat bo'sh mahoratlar

    # ── spaced repetition (kun) ──
    #
    # MAHORAT darajasi: yangi bilim uchun zich zina. Mahorat mavzudan
    # kichik birlik, uni tez-tez qaytarish mumkin.
    takror_kunlar: tuple = (1, 3, 7, 14, 30, 90)
    #
    # MAVZU darajasi — KANONIK ZINA 3 → 7 → 30 → 90 (22.09.2026,
    # 12-band). Ilgari (7, 30, 90) edi, ya'ni birinchi va eng nozik
    # oraliq yo'q edi: mavzu eng ko'p birinchi hafta ichida
    # unutiladi, birinchi takror esa faqat 7-kuni kelardi.
    #
    # `adaptiv.TAKROR_ORALIQLARI` shu qatordan oladi — nusxa yo'q.
    takror_kunlar_ozlashtirilgan: tuple = (3, 7, 30, 90)
    # Kartochka: bilmadim / qiyin / bildim
    kartochka_kunlar: tuple = (0, 1, 3, 7, 21, 60)

    # ── tashxis ──
    tashxis_bolim_savol: int = 3       # har bo'limdan
    tashxis_mavzu_savol: int = 3       # zaif bo'limning har mavzusidan
    tashxis_mahorat_savol: int = 2
    tashxis_kuchli_chegara: float = 80.0   # bu bo'limda chuqurlashmaydi
    tashxis_zaif_chegara: float = 50.0     # bundan pastda mahoratgacha tushadi
    tashxis_maks_savol: int = 40           # qattiq shift — o'quvchi tashlab ketmasin

    # ── sessiya (zeriktirmaslik) ──
    sessiya_daqiqa: int = 15
    milestone_har: int = 5             # har 5 savolda mini natija
    bir_xil_tur_maks: int = 3          # ketma-ket bir xil kompetensiya
    charchoq_ketma_ket_xato: int = 3
    charchoq_daqiqa: int = 25

    # ── mastery hisobi ──
    yechim_jarima: float = 0.5         # yechim ko'rilgan urinishning vazni
    ketma_ket_kerak: int = 3           # MASTERED uchun ketma-ket to'g'ri

    def __post_init__(self):
        pass


SUKUT = Sozlama()

# Fan bo'yicha koddagi sukutlar (bazadagi qiymat bulardan ham ustun)
FAN_SUKUTI = {
    # Biologiya xotira komponenti kuchli fan: yangi bilim uchun to'liq
    # 1→3→7→14→30→90 zinasi ishlatiladi (mavjud 7/30/90 esa
    # o'zlashtirilgan eski mahoratlar uchun qoladi).
    BIOLOGIYA: {
        "takror_kunlar": (1, 3, 7, 14, 30, 90),
        "sessiya_daqiqa": 15,
    },
}

_MAYDONLAR = {f.name for f in Sozlama.__dataclass_fields__.values()}  # type: ignore[attr-defined]


def _qollash(asos: Sozlama, ustma: dict) -> Sozlama:
    """Noma'lum kalitlarni JIM tashlab, faqat mavjud maydonni yozadi."""
    toza = {}
    for k, v in (ustma or {}).items():
        if k not in _MAYDONLAR:
            continue
        eski = getattr(asos, k)
        if isinstance(eski, tuple) and isinstance(v, list):
            v = tuple(v)
        toza[k] = v
    return replace(asos, **toza) if toza else asos


def sukut_sozlama(subject_id: Optional[int] = None) -> Sozlama:
    """Bazasiz sozlama — testlar va sof funksiyalar uchun."""
    return _qollash(SUKUT, FAN_SUKUTI.get(subject_id or 0, {}))


async def sozlama(session, subject_id: Optional[int] = None) -> Sozlama:
    """Fan uchun amaldagi sozlama: kod sukuti → fan sukuti → baza."""
    natija = sukut_sozlama(subject_id)
    xom = await get_setting(session, KALIT)
    if not xom:
        return natija
    try:
        data = json.loads(xom)
    except (ValueError, TypeError):
        return natija
    if not isinstance(data, dict):
        return natija
    # Avval hamma fanga tegishli blok, keyin aynan shu fan
    natija = _qollash(natija, data.get("*", {}))
    if subject_id is not None:
        natija = _qollash(natija, data.get(str(subject_id), {}))
    return natija
