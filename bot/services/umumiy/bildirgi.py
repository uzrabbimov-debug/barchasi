# -*- coding: utf-8 -*-
"""Qalqib chiquvchi yozuv — yiqilmaydigan ko'rinishda.

MUAMMO (05.09.2026 loglaridan, 3 kunda 14 marta). Telegram
`answerCallbackQuery` ni tugma bosilgandan keyin ~15 soniya ichida
kutadi. Kechiksa — `query is too old` xatosi. Aloqasi sekin
o'quvchida yoki eski xabardagi tugma bosilganda shunday bo'ladi.

Xatoning o'zi zararsiz: yozuv chiqmasa hech narsa yo'qolmaydi.
Zarari — U OQIMNI UZIB YUBORARDI. `journey.py` da yozuv javob
qayta ishlashning O'RTASIDA turardi:

    await _karta(...)                 # javob ko'rsatildi
    await manba.answer("✅ To'g'ri!")  # <- shu yerda yiqilardi
    ...                               # keyingi savol YUBORILMASDI

Ya'ni o'quvchi ekranida test qotib qolardi va sababini bilmasdi.
`placement.py` da ham xuddi shunday — daraja testi to'xtardi.

Shuning uchun yozuv ALOHIDA qaraladi: chiqsa yaxshi, chiqmasa oqim
davom etadi.
"""
from __future__ import annotations

import logging

log = logging.getLogger(__name__)


async def bildir(manba, matn: str = "", *, ogoh: bool = False) -> bool:
    """Tugma bosilishiga qalqib chiquvchi javob. Qaytaradi: chiqdimi.

    `manba` — `CallbackQuery`. Yiqilmaydi: yozuv bezak, oqim esa yo'q.
    """
    if manba is None:
        return False
    try:
        await manba.answer(matn, show_alert=ogoh)
        return True
    except Exception as xato:
        # `query is too old` — odatiy hol, ogohlantirish darajasida.
        log.debug("Qalqib chiquvchi yozuv chiqmadi: %s", xato)
        return False
