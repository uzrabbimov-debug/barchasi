# -*- coding: utf-8 -*-
"""Mini ilova uchun zaxira kirish belgisi (bot imzolaydi).

Nega kerak. Telegram odatda mini ilovaga `initData` beradi va biz uni
HMAC bilan tekshiramiz. Lekin amalda (iOS 9.6, 02.09.2026) ilova
imzosiz ochiladigan holat bor: SDK joyida, `initData` esa bo'sh,
manzilda ham `tgWebAppData` yo'q. O'quvchi «kirish tasdiqlanmadi»
ko'radi va hech narsa ishlamaydi.

Yechim: mini ilova havolasini BOT yasaydi — u foydalanuvchi kimligini
allaqachon biladi. Havolaga qisqa muddatli imzolangan belgi qo'shiladi:

    https://uzzehn.uz/?t=<tg_id>.<muddat>.<imzo>

Imzo bot tokeni bilan hisoblanadi, ya'ni uni tashqaridan yasab
bo'lmaydi. Muddati o'tgach belgi ishlamaydi.

Xavfsizlik cheki: belgi — «egasi kim bo'lsa o'sha kiradi» turidagi
kalit. Shuning uchun muddati qisqa (2 soat) va u FAQAT `initData`
bo'lmaganda ishlatiladi.
"""
from __future__ import annotations

import hashlib
import hmac
import time
from typing import Optional, Tuple

from bot.config import settings

# Belgi shuncha soniyadan keyin ishlamaydi
AMAL_MUDDATI = 2 * 60 * 60


def _kalit() -> bytes:
    return hmac.new(b"UzzehnMiniApp", settings.BOT_TOKEN.encode(),
                    hashlib.sha256).digest()


def yasa(tg_user_id: int, muddat: int = AMAL_MUDDATI) -> str:
    """Foydalanuvchi uchun imzolangan belgi."""
    tugash = int(time.time()) + muddat
    asos = f"{tg_user_id}.{tugash}"
    imzo = hmac.new(_kalit(), asos.encode(), hashlib.sha256).hexdigest()[:32]
    return f"{asos}.{imzo}"


def tekshir(belgi: str) -> Tuple[Optional[int], str]:
    """Belgini tekshiradi. Qaytaradi: (tg_user_id, sabab)."""
    if not belgi:
        return None, "belgi_yoq"
    if not settings.BOT_TOKEN:
        return None, "server_tokensiz"

    qismlar = belgi.split(".")
    if len(qismlar) != 3:
        return None, "belgi_buzuq"

    tg_id_s, tugash_s, imzo = qismlar
    try:
        tg_id, tugash = int(tg_id_s), int(tugash_s)
    except ValueError:
        return None, "belgi_buzuq"

    if time.time() > tugash:
        return None, "belgi_eskirgan"

    kutilgan = hmac.new(_kalit(), f"{tg_id}.{tugash}".encode(),
                        hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(kutilgan, imzo):
        return None, "belgi_imzosi_mos_emas"

    return tg_id, "ok"


# Pastki (reply) klaviaturadagi «📱 Mini App» tugmasi uchun muddat (20.10.2026).
# Telegram klaviatura tugmasidan ochilgan mini ilovaga `initData` BERMAYDI —
# kirish faqat shu belgiga tayanadi. Klaviatura esa kunlab turadi: 2 soatlik
# belgi bilan ertasi kuni tugma bosilganda hamma so'rov 401 qaytarardi va
# premium o'quvchi «🆓 Bepul / Dev rejimi» ko'rardi (aley_off_2, 19.10.2026).
KLAVIATURA_MUDDATI = 30 * 24 * 60 * 60


def havola(tg_user_id: int, muddat: int = AMAL_MUDDATI) -> str:
    """Mini ilova havolasi — belgisi bilan."""
    asos = (settings.WEBAPP_URL or "").rstrip("/")
    return f"{asos}/?t={yasa(tg_user_id, muddat)}"
