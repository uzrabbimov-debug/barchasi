# -*- coding: utf-8 -*-
"""Takrorlash jadvali — unutishga qarshi.

Mavjud 7 → 30 → 90 kun mexanizmi MAVZU darajasida qoladi
(`UserTopicProgress.takror_sanasi`) va tegilmaydi. Bu yerdagi
jadval MAHORAT darajasida ishlaydi va fan bo'yicha sozlanadi:
biologiya xotira komponenti kuchli fan, unda yangi bilim uchun
1 → 3 → 7 → 14 → 30 → 90 zinasi ishlatiladi.

Qoida sodda: to'g'ri javob zinani bir pog'ona ko'taradi, xato esa
ikki pog'ona tushiradi (noldan pastga emas). Yechim ko'rib berilgan
to'g'ri javob zinani ko'tarmaydi.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from bot.models_oquv import (BILMAYDI, OZLASHTIRGAN, QISMAN, TEKSHIRILMAGAN)
from bot.services.oquv.sozlama import Sozlama, sukut_sozlama


def _jadval(holat: str, s: Sozlama) -> tuple:
    if holat == OZLASHTIRGAN:
        return tuple(s.takror_kunlar_ozlashtirilgan)
    return tuple(s.takror_kunlar)


def keyingi_takror(
    holat: str,
    bosqich: int,
    *,
    togri: bool,
    s: Optional[Sozlama] = None,
    hozir: Optional[datetime] = None,
) -> tuple[Optional[datetime], int]:
    """Keyingi takror sanasi va yangi bosqich.

    BILMAYDI holatida takror sanasi qo'yilmaydi: bilmagan mahoratni
    «takrorlash» mumkin emas, uni avval O'RGANISH kerak — u kunlik
    rejaga o'rganish sifatida chiqadi (`reja.py`).
    """
    s = s or sukut_sozlama()
    hozir = hozir or datetime.utcnow()

    if holat in (BILMAYDI, TEKSHIRILMAGAN):
        return None, 0

    jadval = _jadval(holat, s)
    if not jadval:
        return None, 0

    yangi = bosqich + 1 if togri else max(0, bosqich - 2)
    yangi = min(yangi, len(jadval) - 1)
    kun = jadval[yangi]
    return hozir + timedelta(days=kun), yangi


def kartochka_takrori(
    rating: int,
    bosqich: int,
    *,
    s: Optional[Sozlama] = None,
    hozir: Optional[datetime] = None,
) -> tuple[datetime, int]:
    """Kartochka takrori. rating: 0 bilmadim / 1 qiyin / 2 bildim."""
    s = s or sukut_sozlama()
    hozir = hozir or datetime.utcnow()
    jadval = tuple(s.kartochka_kunlar) or (0, 1, 3, 7)

    if rating <= 0:
        yangi = 0
    elif rating == 1:
        yangi = max(0, bosqich)
    else:
        yangi = bosqich + 1
    yangi = min(yangi, len(jadval) - 1)
    kun = jadval[yangi]
    # 0 kun = shu sessiyaning oxirida yana chiqadi
    return hozir + timedelta(days=kun) if kun else hozir + timedelta(minutes=10), yangi
