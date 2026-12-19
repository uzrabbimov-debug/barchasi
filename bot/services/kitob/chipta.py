# -*- coding: utf-8 -*-
"""O'qish chiptasi — qisqa muddatli, foydalanuvchi + kitob + fayl versiyasiga bog'langan imzo.

    <tg_id>.<book_id>.<asset_id>.<tugash>.<imzo>

Chipta YOLG'IZ ishlamaydi: sahifa endpointi Telegram imzosini (initData) ham talab qiladi va
chiptadagi `tg_id` so'rovchi bilan bir xil bo'lishi shart. Shuning uchun chiptani boshqa
odamga URL bilan yuborish hech narsa bermaydi (u o'z initData si bilan keladi — mos kelmaydi).

Kalit bot tokenidan alohida yorliq bilan olinadi («UzzehnKitob»), Mini App belgisi kaliti
bilan bir xil emas. Token bo'sh bo'lsa (dev) — jarayon ichidagi tasodifiy kalit: qayta
ishga tushganda eski chiptalar o'z-o'zidan bekor bo'ladi.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from typing import Optional

from bot.config import settings

AMAL_MUDDATI = 10 * 60          # 10 daqiqa; reader muddat tugashidan oldin yangilaydi
_DEV_KALIT = secrets.token_bytes(32)


def _kalit() -> bytes:
    if not settings.BOT_TOKEN:
        return _DEV_KALIT
    return hmac.new(b"UzzehnKitob", settings.BOT_TOKEN.encode(), hashlib.sha256).digest()


def _imzo(asos: str) -> str:
    return hmac.new(_kalit(), asos.encode(), hashlib.sha256).hexdigest()[:40]


def yasa(tg_id: int, book_id: int, asset_id: int, muddat: int = AMAL_MUDDATI,
         hozir: Optional[float] = None) -> tuple[str, int]:
    tugash = int(hozir if hozir is not None else time.time()) + muddat
    asos = f"{tg_id}.{book_id}.{asset_id}.{tugash}"
    return f"{asos}.{_imzo(asos)}", tugash


def tekshir(chipta: Optional[str], tg_id: int, book_id: int,
            hozir: Optional[float] = None) -> tuple[Optional[int], str]:
    """Qaytaradi: (asset_id, "ok") yoki (None, sabab)."""
    if not chipta:
        return None, "chipta_yoq"
    q = chipta.split(".")
    if len(q) != 5 or not all(x.isdigit() for x in q[:4]):
        return None, "chipta_buzuq"
    if not hmac.compare_digest(_imzo(".".join(q[:4])), q[4]):
        return None, "imzo_mos_emas"
    c_tg, c_book, c_asset, tugash = (int(x) for x in q[:4])
    if c_tg != tg_id:
        return None, "boshqa_foydalanuvchi"
    if c_book != book_id:
        return None, "boshqa_kitob"
    if tugash < int(hozir if hozir is not None else time.time()):
        return None, "muddati_otgan"
    return c_asset, "ok"
