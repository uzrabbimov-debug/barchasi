# -*- coding: utf-8 -*-
"""👤 O'quvchi rejimi — xodim botni o'quvchi ko'zi bilan ko'radi.

MUAMMO. Admin, mutaxassis va sotuvchi o'zi tayyorlagan mavzuni
o'quvchi ko'radigan holda sinab ko'rishi kerak. Lekin ular test
ishlasa, javoblari HAQIQIY statistikaga tushardi: savolning
«to'g'ri yechilgan foizi» buziladi, reyting yolg'on ko'rsatadi,
mutaxassis esa o'zi yaratgan sun'iy urinishlarni «o'quvchilar
qoqilyapti» deb o'qiydi.

YECHIM. Rejimda urinish HECH QAYERGA yozilmaydi: na `test_attempts`,
na mavzu progressi, na ZehnCoin, na streak, na mock chegarasi.
`record_attempt` boshida to'xtatiladi — bitta nuqta, ya'ni yangi
ekran qo'shilganda uni yana esga olish shart emas.

NEGA BAZADA HAM SAQLANADI. Faqat xotirada saqlansa, bot qayta
ishga tushgan payt rejim jimgina o'chib qolardi va odam o'zini
hali o'quvchi deb o'ylab, javoblarini haqiqiy statistikaga
yozdirardi — aynan oldini olmoqchi bo'lgan narsa. `app_settings`
kalit/qiymat jadvali shu uchun ishlatiladi: yangi ustun ham,
yangi jadval ham kerak emas.
"""
from __future__ import annotations

import logging
import time
from typing import Optional

from bot.database import User, get_setting, set_setting

log = logging.getLogger(__name__)

# Tez yo'l: bazaga bormasdan javob berish uchun. Qiymat bilan
# birga o'qilgan payt saqlanadi va u KESKIN eskirmaydi.
#
# Nega muddat kerak. Bir `.db` fayliga ikki jarayon tegadi: bot va
# mini ilova serveri. Xodim botdan rejimni yoqsa, mini ilova
# jarayonining keshi bundan bexabar qolardi va o'sha yerdagi
# javoblari haqiqiy statistikaga tushib ketardi. Qisqa muddat
# ikkala jarayonni ham bazaga qaytaradi.
_MUDDAT = 30.0  # soniya
_xotira: dict[int, tuple[bool, float]] = {}


def _kalit(tg_user_id: int) -> str:
    return f"preview:{int(tg_user_id)}"


async def yoq(session, user: User) -> None:
    tg = int(user.tg_user_id)
    _xotira[tg] = (True, time.monotonic())
    await set_setting(session, _kalit(tg), "1")


async def ochir(session, user: User) -> None:
    tg = int(user.tg_user_id)
    _xotira[tg] = (False, time.monotonic())
    await set_setting(session, _kalit(tg), "0")


async def yoqilganmi(session, user: Optional[User]) -> bool:
    """Shu odam hozir o'quvchi rejimidami."""
    if user is None:
        return False
    tg = int(getattr(user, "tg_user_id", 0) or 0)
    if not tg:
        return False
    kesh = _xotira.get(tg)
    if kesh is not None and time.monotonic() - kesh[1] < _MUDDAT:
        return kesh[0]
    try:
        qiymat = await get_setting(session, _kalit(tg), "0")
    except Exception:
        # Baza javob bermasa — rejim O'CHIQ deb hisoblanadi.
        # Teskarisi xavfliroq: o'quvchining haqiqiy javobi
        # jimgina yo'qolib ketardi.
        log.exception("Preview holati o'qilmadi")
        return False
    holat = (qiymat == "1")
    _xotira[tg] = (holat, time.monotonic())
    return holat
