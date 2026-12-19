# -*- coding: utf-8 -*-
"""Yordam so'rovi — «bu o'quvchiga mutaxassis kerakmi» degan yagona qaror.

QOIDA (18.09.2026, 62-band):

    bir xil o'quvchi · bir xil fan · bir xil mavzu
    3 ta HISOBLI, YAKUNLANGAN urinish
    har birining natijasi 80% dan past
    → yordam taklifi

HISOBLI urinish nima ekanini `oquv/mastery.py` aytadi. Bu muhim:
ilgari hisob `user_topic_progress.consecutive_fails` dan olinardi va
u har qanday yarim qolgan yoki ikki savollik to'plamdan ham o'sardi —
ya'ni «2 tadan 2 ta» tuzog'iga tushgan o'quvchi yordam ro'yxatiga
tushib, haqiqatan qiynalayotgani esa tushmasligi mumkin edi.

DUBLIKAT BO'LMAYDI: shu mavzu bo'yicha OCHIQ so'rov turgan bo'lsa
yangisi yaratilmaydi — mutaxassisning ro'yxati bir odam bilan
to'lib ketmaydi.

FAN IZOLYATSIYASI: xabar shu FANNING mutaxassislariga boradi.
Ilgari u `.env` dagi barcha adminlarga ketardi — fizika mutaxassisi
tarixdagi chaqiruvni olardi.
"""
from __future__ import annotations

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MentorAlert, Topic, User
from bot.models_oquv import URINISH_ERTA, URINISH_TUGADI, TopicAttempt

log = logging.getLogger(__name__)

# Nechta hisobli past urinishdan keyin yordam taklif qilinadi.
YORDAM_CHEGARASI = 3
PAST_FOIZ = 80.0

YAKUNLANGAN = (URINISH_TUGADI, URINISH_ERTA)


async def past_urinishlar(session: AsyncSession, user_id: int,
                          topic_id: int) -> int:
    """Shu mavzuda ketma-ket nechta HISOBLI urinish 80% dan past.

    Sanoq oxirgi urinishdan orqaga yuriladi va birinchi YOPILGAN
    (80% va undan yuqori) urinishda to'xtaydi: o'quvchi mavzuni bir
    marta yopgan bo'lsa, undan oldingi qiyinchiliklar «hozirgi
    muammo» emas.
    """
    urinishlar = (await session.execute(
        select(TopicAttempt)
        .where(TopicAttempt.user_id == user_id,
               TopicAttempt.topic_id == int(topic_id),
               TopicAttempt.hisobli.is_(True),
               TopicAttempt.holat.in_(YAKUNLANGAN))
        .order_by(TopicAttempt.finished_at.desc(), TopicAttempt.id.desc())
        .limit(10))).scalars().all()

    soni = 0
    for u in urinishlar:
        if float(u.score or 0) >= PAST_FOIZ:
            break
        soni += 1
    return soni


async def ochiq_sorov(session: AsyncSession, user_id: int,
                      topic_id: int) -> Optional[MentorAlert]:
    return (await session.execute(
        select(MentorAlert).where(
            MentorAlert.user_id == user_id,
            MentorAlert.topic_id == int(topic_id),
            MentorAlert.status == "open").limit(1))).scalar_one_or_none()


async def kerakmi(session: AsyncSession, user_id: int, topic_id: int) -> bool:
    """Yordam taklifi ko'rsatilsinmi (yozmaydi)."""
    if not topic_id:
        return False
    if await ochiq_sorov(session, user_id, topic_id) is not None:
        return False
    return await past_urinishlar(session, user_id, topic_id) >= YORDAM_CHEGARASI


async def sorov_yarat(session: AsyncSession, user: User, topic_id: int,
                      *, foiz: int = 0) -> Optional[MentorAlert]:
    """Yordam so'rovini yaratadi. Ochiq so'rov bo'lsa — `None`."""
    mavjud = await ochiq_sorov(session, user.id, topic_id)
    if mavjud is not None:
        return None
    soni = await past_urinishlar(session, user.id, topic_id)
    alert = MentorAlert(user_id=user.id, topic_id=int(topic_id),
                        fails_count=soni, last_score_percent=int(foiz),
                        status="open")
    session.add(alert)
    await session.flush()
    return alert


async def yopildi(session: AsyncSession, alert_id: int) -> bool:
    """«Yordam berildi» — so'rov YOPILADI."""
    alert = (await session.execute(
        select(MentorAlert).where(MentorAlert.id == int(alert_id))
    )).scalar_one_or_none()
    if alert is None or alert.status != "open":
        return False
    alert.status = "resolved"
    await session.flush()
    return True


async def mutaxassislar(session: AsyncSession, topic_id: int) -> list[int]:
    """Shu MAVZU fanining mutaxassislari — Telegram id lari.

    Fan mavzudan olinadi, o'quvchining tanlagan fanidan emas: chaqiruv
    aynan qaysi fanda qiynalgani haqida.
    """
    from bot.models_sotuv import (EXPERT, SUBJECT_ADMIN, StaffRole,
                                 StaffSubjectPermission)

    fan = (await session.execute(
        select(Topic.subject_id).where(Topic.id == int(topic_id))
    )).scalar_one_or_none()
    if not fan:
        return []

    faol = select(StaffRole.tg_user_id).where(
        StaffRole.is_active.is_(True),
        StaffRole.role.in_((EXPERT, SUBJECT_ADMIN)))
    idlar = (await session.execute(
        select(StaffSubjectPermission.tg_user_id).where(
            StaffSubjectPermission.tg_user_id.in_(faol),
            StaffSubjectPermission.role.in_((EXPERT, SUBJECT_ADMIN)),
            ((StaffSubjectPermission.subject_id == int(fan))
             | (StaffSubjectPermission.all_subjects.is_(True))),
        ).distinct())).scalars().all()
    return [int(t) for t in idlar if t]
