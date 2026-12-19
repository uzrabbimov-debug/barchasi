# -*- coding: utf-8 -*-
"""O'quvchi xabarlari navbati — «savolda xato» va «fikr bildirish».

NEGA NAVBAT (10-band). Ilgari «savolda xato» tugmasi bosilganda
xabar faqat TELEGRAM XABARI bo'lib adminlarga ketardi. Bu navbat
emas:

  * o'qilmagan xabar chatda ko'milib qolardi;
  * kim nimani ko'rib chiqqani bilinmasdi;
  * bitta savol haqida o'n kishi yozganini hech kim sanamasdi —
    holbuki aynan shu son savolning haqiqatan buzuq ekanini
    ko'rsatadi.

Endi har xabar `question_reports` da qator bo'lib qoladi: fan, mavzu,
sabab va vaqt bilan. Telegram xabari o'z joyida qoladi — u tezkor
signal, jadval esa navbat.

BU MODUL YOZISHNI BILADI, KO'RSATISHNI BILMAYDI. Mutaxassis ekrani
`bot/handlers/ekspert/` da; shu sabab bu yerda aiogram yo'q va
funksiyalar oddiy sessiya bilan ishlaydi (test qilish oson).
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select

from bot.database import Test, Topic, User
from bot.models_oquv import (FIKR_XABARI, QuestionReport, XABAR_OCHIQ,
                             XABAR_YOPILDI, XATO_XABARI)

log = logging.getLogger(__name__)


async def _fan_va_mavzu(session, test_id: Optional[int]
                        ) -> tuple[Optional[int], Optional[int]]:
    """Savolning fani va mavzusi — XABAR PAYTIDAGI holat.

    Yozib olinadi, keyin izlanmaydi: savol boshqa mavzuga ko'chirilsa
    ham signal qaysi kontekstda kelganini yo'qotmasin.
    """
    if not test_id:
        return None, None
    qator = (await session.execute(
        select(Topic.subject_id, Test.topic_id)
        .join(Topic, Test.topic_id == Topic.id)
        .where(Test.id == test_id))).first()
    if qator is None:
        return None, None
    return qator[0], qator[1]


async def qoshish(session, user: User, *, test_id: Optional[int] = None,
                  kind: str = XATO_XABARI, reason: Optional[str] = None,
                  comment: Optional[str] = None) -> int:
    """Navbatga bitta xabar qo'yadi. Qaytaradi: xabar raqami.

    XATO JAVOB OQIMINI TO'XTATMAYDI. Agar yozib bo'lmasa (masalan
    ko'chirma hali yugurmagan va jadval yo'q) — `0` qaytadi va
    o'quvchi baribir «rahmat» xabarini ko'radi. Uning shikoyati
    tufayli test buzilib qolishi mumkin emas.
    """
    subject_id, topic_id = await _fan_va_mavzu(session, test_id)
    xabar = QuestionReport(
        kind=kind, test_id=test_id, user_id=user.id,
        subject_id=subject_id or getattr(user, "current_subject_id", None),
        topic_id=topic_id, reason=(reason or None),
        comment=(comment or None), status=XABAR_OCHIQ,
    )
    try:
        session.add(xabar)
        await session.commit()
        return xabar.id or 0
    except Exception:
        await session.rollback()
        log.exception("Xabar navbatga yozilmadi: test=%s kind=%s",
                      test_id, kind)
        return 0


async def fikr(session, user: User, matn: str,
               test_id: Optional[int] = None) -> int:
    """«💬 Fikr bildirish» — erkin izoh.

    `reason` ga matnning boshi yoziladi: mutaxassis ro'yxatda
    xabarni ochmasdan ham nima haqda ekanini ko'radi.
    """
    matn = (matn or "").strip()
    return await qoshish(session, user, test_id=test_id, kind=FIKR_XABARI,
                         reason=matn[:64], comment=matn[:4000])


async def ochiqlar(session, subject_id: Optional[int] = None,
                   kind: Optional[str] = None, limit: int = 30) -> list:
    """Ko'rib chiqilmagan xabarlar — eng yangisi birinchi."""
    so = select(QuestionReport).where(QuestionReport.status == XABAR_OCHIQ)
    if subject_id:
        so = so.where(QuestionReport.subject_id == subject_id)
    if kind:
        so = so.where(QuestionReport.kind == kind)
    so = so.order_by(QuestionReport.created_at.desc()).limit(limit)
    return list((await session.execute(so)).scalars().all())


async def savol_boyicha_soni(session, test_id: int) -> int:
    """Shu savol haqida nechta ochiq xabar bor.

    Aynan shu son savolning haqiqatan buzuq ekanini ko'rsatadi: bitta
    xabar tasodif bo'lishi mumkin, o'nta — yo'q.
    """
    return int((await session.execute(
        select(func.count()).select_from(QuestionReport)
        .where(QuestionReport.test_id == test_id,
               QuestionReport.status == XABAR_OCHIQ))).scalar() or 0)


async def yopish(session, xabar_id: int, xodim: User) -> bool:
    """Xabarni yopadi — kim va qachon yopgani yozib qoladi."""
    xabar = (await session.execute(
        select(QuestionReport).where(QuestionReport.id == xabar_id)
    )).scalar_one_or_none()
    if xabar is None:
        return False
    xabar.status = XABAR_YOPILDI
    xabar.handled_by = xodim.id
    xabar.handled_at = datetime.utcnow()
    await session.commit()
    return True


async def savol_xabarlarini_yop(session, test_id: int, xodim: User) -> int:
    """Savol yopilganda uning barcha ochiq xabarlari ham yopiladi.

    Aks holda mutaxassis allaqachon hal qilingan savol haqidagi
    o'n xabarni qo'lda bittalab yopishi kerak bo'lardi.
    """
    xabarlar = (await session.execute(
        select(QuestionReport).where(QuestionReport.test_id == test_id,
                                     QuestionReport.status == XABAR_OCHIQ)
    )).scalars().all()
    for x in xabarlar:
        x.status = XABAR_YOPILDI
        x.handled_by = xodim.id
        x.handled_at = datetime.utcnow()
    if xabarlar:
        await session.commit()
    return len(xabarlar)
