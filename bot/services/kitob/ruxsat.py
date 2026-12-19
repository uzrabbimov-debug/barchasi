# -*- coding: utf-8 -*-
"""Kim qaysi kitobni o'qiy oladi.

Hozir (04.10.2026) NARX BELGILANMAGAN: amalda faqat `free` siyosati ishlaydi. Boshqa
siyosatlar (paid, premium, individual) uchun yagona yo'l — `book_access` dagi amaldagi
individual ruxsat; mavjud Premium obunalari bu yerda O'QILMAYDI va O'ZGARTIRILMAYDI.
Narx/obuna qarori qabul qilinganda shu funksiya kengaytiriladi.

Kitoblar bo'limi birinchi bosqichda faqat ikki fan: tarix va geografiya (`FANLAR`).
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models_kitob import Book, BookAccess

# Fan kodi -> (tartib, ikonka, nom). Ikonka `subjects.icon` bilan bir xil bo'lishi shart emas:
# kitoblar sahifasi spetsifikatsiyasi 🏛 va 🌍 ni so'raydi. Nom — bazada fan qatori hali
# bo'lmasa (lokal bazada geografiya yo'q) karta bo'sh qolmasligi uchun.
FANLAR = {"history": (1, "🏛", "Tarix"), "geography": (2, "🌍", "Geografiya")}


# Bepul foydalanuvchi uchun namuna (preview) sahifalar soni.
NAMUNA_SAHIFA = 4


def fixture_korinadi() -> bool:
    """TEST/STAGING fixture kitoblar faqat `KITOB_TEST_FIXTURES=1` bo'lganda ko'rinadi —
    production muhitida bu o'zgaruvchi yo'q, ya'ni test kitobi hech kimga chiqmaydi."""
    return os.environ.get("KITOB_TEST_FIXTURES") == "1"


async def kitob_ochiqmi(session: AsyncSession, book: Optional[Book], user,
                        admin: bool = False) -> tuple[bool, str]:
    """(ruxsat, sabab). `user` — User obyekti yoki None (ilgari user_id edi).

    sabab: free/premium/individual/admin — TO'LIQ ochiq;
    namuna — bepul dastlabki NAMUNA_SAHIFA bet (sotib olish taklifi bilan).
    """
    if book is None or (book.is_test_fixture and not fixture_korinadi()):
        return False, "topilmadi"
    if admin:
        return True, "admin"
    if book.status != "published":
        return False, "nashr_qilinmagan"
    if book.access_policy == "free":
        return True, "free"
    # Premium/paid: fan bo'yicha premium a'zo yoki individual ruxsat -> to'liq.
    from bot.services.oquv.test_engine import is_premium
    if user is not None and is_premium(user, book.subject_id):
        return True, "premium"
    if user is not None:
        hozir = datetime.utcnow()
        bor = (await session.execute(
            select(BookAccess.id).where(
                BookAccess.user_id == user.id, BookAccess.book_id == book.id,
                BookAccess.revoked_at.is_(None),
                or_(BookAccess.expires_at.is_(None), BookAccess.expires_at > hozir),
            ).limit(1))).scalar_one_or_none()
        if bor:
            return True, "individual"
    # Aks holda — bepul NAMUNA.
    return True, "namuna"
