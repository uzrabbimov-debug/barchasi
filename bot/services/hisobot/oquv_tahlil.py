# -*- coding: utf-8 -*-
"""Mahorat kesimidagi analitika — mutaxassis va bosh admin uchun.

Mavjud `matritsa` tahlili MAVZU darajasida ishlaydi va «qaysi
mavzu qoqilyapti» degan savolga javob beradi. Bu yetarli emas:
bitta mavzu ichida termin savollari yaxshi, jarayon ketma-ketligi
esa butunlay yiqilgan bo'lishi mumkin — mutaxassis buni ko'rmasa
video qaytadan butun mavzuga yozadi.

Bu modul MAHORAT va XATO TOIFASI kesimini beradi:

    · eng zaif bo'lim / mavzu / mahorat
    · eng ko'p uchraydigan xato toifasi
    · rasmli, genetik va jarayon savollarining alohida natijasi
    · kartochka retention
    · mastery o'sishi

Barcha so'rovlar FAN bilan cheklangan: mutaxassis o'z fanidan
boshqasini ko'rmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Test, TestAttempt, Topic
from bot.models_oquv import (BILMAYDI, HISOB_KOMPETENSIYA, OZLASHTIRGAN,
                             QISMAN, RASM_SHART, XATO_NOMI, AttemptError,
                             KOMPETENSIYA_NOMI, UserSkillMastery)


@dataclass
class ZaifQator:
    nomi: str
    foiz: float
    oquvchi: int


async def zaif_mahoratlar(
    session: AsyncSession, subject_id: int, limit: int = 10
) -> list[ZaifQator]:
    """Eng past o'rtacha ballli mahoratlar.

    Kamida 3 ta o'quvchi ishlagan mahoratlar olinadi: bitta
    o'quvchining natijasi «hamma qoqilyapti» degani emas.
    """
    rows = (await session.execute(
        select(
            MethodType.name,
            func.avg(UserSkillMastery.mastery_score),
            func.count(UserSkillMastery.user_id),
        )
        .join(MethodType, MethodType.id == UserSkillMastery.skill_id)
        .where(UserSkillMastery.subject_id == subject_id,
               UserSkillMastery.state != "unknown")
        .group_by(MethodType.id)
        .having(func.count(UserSkillMastery.user_id) >= 3)
        .order_by(func.avg(UserSkillMastery.mastery_score))
        .limit(limit)
    )).all()
    return [ZaifQator(nomi=n, foiz=round(f or 0.0, 1), oquvchi=c)
            for n, f, c in rows]


async def zaif_bolimlar(
    session: AsyncSession, subject_id: int, limit: int = 10
) -> list[ZaifQator]:
    rows = (await session.execute(
        select(
            Topic.section,
            func.avg(UserSkillMastery.mastery_score),
            func.count(func.distinct(UserSkillMastery.user_id)),
        )
        .join(MethodType, MethodType.id == UserSkillMastery.skill_id)
        .join(Topic, Topic.id == MethodType.topic_id)
        .where(UserSkillMastery.subject_id == subject_id,
               UserSkillMastery.state != "unknown")
        .group_by(Topic.section_no)
        .order_by(func.avg(UserSkillMastery.mastery_score))
        .limit(limit)
    )).all()
    return [ZaifQator(nomi=n or "—", foiz=round(f or 0.0, 1), oquvchi=c)
            for n, f, c in rows]


async def xato_toifalari(
    session: AsyncSession, subject_id: int, kun: int = 30
) -> list[tuple[str, int]]:
    """Eng ko'p uchraydigan xato toifalari — nomi bilan."""
    chegara = datetime.utcnow() - timedelta(days=kun)
    rows = (await session.execute(
        select(AttemptError.category, func.count())
        .where(AttemptError.subject_id == subject_id,
               AttemptError.created_at >= chegara)
        .group_by(AttemptError.category)
        .order_by(func.count().desc())
    )).all()
    return [(XATO_NOMI.get(k, k), c) for k, c in rows]


async def kompetensiya_kesimi(
    session: AsyncSession, subject_id: int
) -> list[tuple[str, float, int]]:
    """Savol turi bo'yicha o'rtacha ball.

    Aynan shu jadval «rasmli savollar yiqilyapti» yoki «genetika
    alohida muammo» degan xulosani ko'rsatadi.
    """
    rows = (await session.execute(
        select(
            MethodType.competency,
            func.avg(UserSkillMastery.mastery_score),
            func.count(UserSkillMastery.id),
        )
        .join(MethodType, MethodType.id == UserSkillMastery.skill_id)
        .where(UserSkillMastery.subject_id == subject_id,
               UserSkillMastery.state != "unknown",
               MethodType.competency.is_not(None))
        .group_by(MethodType.competency)
        .order_by(func.avg(UserSkillMastery.mastery_score))
    )).all()
    return [(KOMPETENSIYA_NOMI.get(k, k), round(f or 0.0, 1), c)
            for k, f, c in rows]


async def zaif_savollar(
    session: AsyncSession, subject_id: int, limit: int = 10
) -> list[tuple[int, str, float, int]]:
    """Ko'pchilik yiqilayotgan savollar — savol sifatining belgisi.

    20+ urinishda 25% dan past natija ko'pincha O'QUVCHINING emas,
    SAVOLNING muammosi: kalit noto'g'ri yoki matn chalkash.
    Mutaxassis shu ro'yxatni tekshiradi.
    """
    rows = (await session.execute(
        select(Test.id, Test.question_text, Test.correct_attempts,
               Test.total_attempts)
        .join(Topic, Topic.id == Test.topic_id)
        .where(Topic.subject_id == subject_id, Test.total_attempts >= 20)
        .order_by((Test.correct_attempts * 1.0 / Test.total_attempts))
        .limit(limit)
    )).all()
    return [
        (tid, (matn or "")[:60], round(100.0 * togri / jami, 1), jami)
        for tid, matn, togri, jami in rows if jami
    ]


@dataclass
class Xulosa:
    oquvchi: int = 0
    ozlashtirgan: int = 0
    qisman: int = 0
    bilmaydi: int = 0
    ortacha: float = 0.0
    kartochka_retention: float = 0.0


async def umumiy(session: AsyncSession, subject_id: int) -> Xulosa:
    from bot.services.oquv.kartochka import eslab_qolish_foizi

    row = (await session.execute(
        select(
            func.count(func.distinct(UserSkillMastery.user_id)),
            func.avg(UserSkillMastery.mastery_score),
        ).where(UserSkillMastery.subject_id == subject_id,
                UserSkillMastery.state != "unknown")
    )).one()

    holatlar = dict((await session.execute(
        select(UserSkillMastery.state, func.count())
        .where(UserSkillMastery.subject_id == subject_id)
        .group_by(UserSkillMastery.state)
    )).all())

    return Xulosa(
        oquvchi=row[0] or 0,
        ortacha=round(row[1] or 0.0, 1),
        ozlashtirgan=holatlar.get(OZLASHTIRGAN, 0),
        qisman=holatlar.get(QISMAN, 0),
        bilmaydi=holatlar.get(BILMAYDI, 0),
        kartochka_retention=await eslab_qolish_foizi(session, subject_id),
    )
