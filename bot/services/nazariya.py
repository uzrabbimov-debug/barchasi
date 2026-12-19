# -*- coding: utf-8 -*-
"""Mavzu nazariyasi — video bo'lmaganda o'quvchi quruq qolmasin.

Talab (01.09.2026, 8-band bilan birga): mavzu bo'yicha katta video
bo'lmasa, tushuntirish **API orqali tayyorlanib, rasm ko'rinishida**
to'liq berilsin.

Nega rasm. Formula, kasr va daraja oddiy matnda buziladi
(`x^2/(a+b)` kabi ko'rinadi). Rasm esa kitobdagidek chiqadi va
telefonda o'qiladi.

Nega bir marta. Tushuntirish `topics.description` ga saqlanadi:
ikkinchi o'quvchi kelganda model qayta chaqirilmaydi — pul ham, vaqt
ham ketmaydi va hamma bir xil matnni ko'radi.

API O'CHIRILDI (05.09.2026). Nazariya endi FAQAT bazadagi tayyor
matndan olinadi; model chaqirilmaydi. Sabab — modelning yozgani
ishonchsiz: tarix mavzusi «Xorazmshohlar davlati va uning yuksalishi»
uchun u formula to'qib bergan edi (foydalanuvchi skrinshoti):

    P = A x (1 + r)^n — iqtisodiy o'sish modeli
    F = m x a — kuchning matematik ifodasi
    1-misol: Xorazmshohlar davlatining boshlang'ich iqtisodiy quvvati
             A = 1000 birlik…

Sabab so'rov matnida edi: u «ta'rif -> asosiy formulalar -> ishlangan
misol» deb yozilgan, ya'ni matematika uchun tuzilgan. Lekin so'rovni
fanga moslash ham yechim emas: o'quv matnining to'g'riligini bot
tekshira olmaydi. Nazariya haqiqiy manbadan kelishi kerak —
`bot/services/nazariya_pdf.py` (darslik varaqasi PDF) yoki mutaxassis
qo'li bilan yozilgan matn.
"""
from __future__ import annotations

import logging
from typing import Optional

from bot.database import Topic

log = logging.getLogger(__name__)

# Tushuntirish shundan qisqa bo'lsa — yaroqsiz (model bo'sh javob
# qaytargan yoki bitta jumla yozgan).
MIN_UZUNLIK = 120


def _yaroqli(matn: Optional[str]) -> bool:
    return bool(matn and len(matn.strip()) >= MIN_UZUNLIK)


async def mavzu_nazariyasi(session, topic: Topic) -> Optional[str]:
    """Mavzu tushuntirishi — FAQAT bazadagi tayyor matndan.

    Model chaqirilmaydi (modul sarlavhasidagi izohga qarang). Matn yo'q
    bo'lsa `None` qaytadi va oqim nazariyasiz davom etadi.
    """
    matn = (topic.description or "").strip()
    return matn if _yaroqli(matn) else None


# Bitta rasmga sig'adigan matn hajmi. Undan uzuni betlarga bo'linadi —
# talab: birinchi bet telefon ekraniga sig'sin.
BET_HAJMI = 600


def _betlarga_bol(matn: str) -> list[str]:
    """Matnni abzatslar bo'yicha betlarga bo'ladi (o'rtasidan kesmaydi)."""
    betlar: list[str] = []
    joriy = ""
    for abzats in matn.split("\n\n"):
        if joriy and len(joriy) + len(abzats) + 2 > BET_HAJMI:
            betlar.append(joriy.strip())
            joriy = abzats
        else:
            joriy = f"{joriy}\n\n{abzats}" if joriy else abzats
    if joriy.strip():
        betlar.append(joriy.strip())
    return betlar or [matn]


async def nazariya_rasmi(session, topic: Topic) -> tuple[list[bytes], str]:
    """Nazariyani rasm(lar) qilib qaytaradi: (betlar, matn).

    Rasm chizilmasa ham matn qaytariladi — o'quvchi hech bo'lmasa
    o'qiy oladi.
    """
    matn = await mavzu_nazariyasi(session, topic)
    if not matn:
        return [], ""

    from bot.services import latex_render

    betlar: list[bytes] = []
    for i, qism in enumerate(_betlarga_bol(matn)):
        sarlavha = (topic.name_uz_lat if i == 0
                    else f"{topic.name_uz_lat} ({i + 1})")
        try:
            png = await latex_render.render_test_card_png_async(
                f"{sarlavha}\n\n{qism}")
        except Exception as e:
            log.warning("Nazariya rasmi chizilmadi: %s", e)
            png = None
        if png:
            betlar.append(png)
    return betlar, matn


# ---------------------------------------------------------------------------
# Qism-mavzu nazariyasi
# ---------------------------------------------------------------------------
# Mavzu — bu 10-12 qism-mavzu (nisbiy harakat, o'rtacha tezlik, grafiklar…).
# Ularning hammasini bitta 160 so'zlik matnga sig'dirib bo'lmaydi: o'quvchi
# «3 ta formula + 1 misol» oladi va mavzuni bilmay qoladi. Shuning uchun
# nazariya HAR QISM uchun alohida yoziladi va qism nomiga saqlanadi.

async def qism_nazariyasi(session, qism, mavzu_nomi: str = "") -> Optional[str]:
    """Qism-mavzu tushuntirishi — FAQAT bazadagi tayyor matndan."""
    matn = (getattr(qism, "description", None) or "").strip()
    return matn if _yaroqli(matn) else None


async def qism_rasmi(session, qism, mavzu_nomi: str = "") -> list[bytes]:
    """Qism-mavzu nazariyasi — betma-bet rasm."""
    matn = await qism_nazariyasi(session, qism, mavzu_nomi)
    if not matn:
        return []

    from bot.services import latex_render

    betlar: list[bytes] = []
    for i, bolak in enumerate(_betlarga_bol(matn)):
        sarlavha = qism.name if i == 0 else f"{qism.name} ({i + 1})"
        try:
            png = await latex_render.render_test_card_png_async(
                f"{sarlavha}\n\n{bolak}")
        except Exception as e:
            log.warning("Qism nazariyasi rasmi chizilmadi: %s", e)
            png = None
        if png:
            betlar.append(png)
    return betlar
