# -*- coding: utf-8 -*-
"""Darvoza — kimga nima MAJBURIY.

Eski qoida universal edi: «video ko'rmaguncha test ochilmaydi»
(`UserTopicProgress.main_video_watched` / `nazariya_korildi`). U
matematikada ishlaydi, biologiyada esa ikki joyda sinadi:

1. Mavzuni ALLAQACHON biladigan o'quvchi 40 daqiqalik videoni
   qayta ko'rishga majbur bo'ladi va botni tashlab ketadi.
2. Videosi hali yozilmagan mavzuda o'quvchi UMUMAN bloklanadi —
   nazariya va mashq tayyor bo'lsa ham.

Endi qaror uch qadamda: pre-check → holat → darvoza. Eski
mexanizm o'chirilmagan; bu modul faqat «majburiymi?» degan javobni
beradi va uni chaqirmagan handler avvalgidek ishlashda davom
etadi.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Lesson, MethodType, Topic, User
from bot.models_oquv import (BILMAYDI, LessonBlock, OZLASHTIRGAN, QISMAN,
                             TEKSHIRILMAGAN, UserSkillMastery)
from bot.services.oquv.savol_tanlash import tanla
from bot.services.oquv.sozlama import Sozlama, sozlama

# Pre-check natijasiga qarab yo'l
TOLIQ = "toliq"        # 0-59%  → noldan o'qitish
QISMAN_YOL = "qisman"  # 60-89% → faqat bo'sh mahoratlar
TEZ = "tez"            # 90%+   → uzun dars majburiy emas


@dataclass
class Qaror:
    yol: str
    foiz: float
    video_majburiy: bool
    nazariya_majburiy: bool
    izoh: str = ""
    # Qaysi mahoratlarni o'rganish kerak (QISMAN_YOL uchun)
    boshliqlar: list = None

    def __post_init__(self):
        if self.boshliqlar is None:
            self.boshliqlar = []


async def precheck_savollari(
    session: AsyncSession, user: User, subject_id: int, topic_id: int,
    s: Optional[Sozlama] = None,
) -> list:
    """Mavzuga kirishdagi 3-5 ta qisqa tekshiruv savoli."""
    s = s or await sozlama(session, subject_id)
    return await tanla(
        session, user, subject_id, soni=s.precheck_savol,
        topic_id=topic_id, s=s,
    )


async def qaror(
    session: AsyncSession,
    user: User,
    subject_id: int,
    topic_id: int,
    *,
    precheck_foizi: Optional[float] = None,
) -> Qaror:
    """Mavzu bo'yicha darvoza qarori.

    `precheck_foizi` berilmasa mavjud mahorat holatlaridan
    hisoblanadi: o'quvchi bu mavzuni ilgari ishlagan bo'lsa uni
    QAYTA tekshirish shart emas.
    """
    s = await sozlama(session, subject_id)

    mahoratlar = list((await session.execute(
        select(MethodType.id, MethodType.name)
        .where(MethodType.topic_id == topic_id)
    )).all())
    skill_ids = [m[0] for m in mahoratlar]
    nomlar = {m[0]: m[1] for m in mahoratlar}

    holatlar = {}
    if skill_ids:
        rows = (await session.execute(
            select(UserSkillMastery).where(
                UserSkillMastery.user_id == user.id,
                UserSkillMastery.skill_id.in_(skill_ids),
            )
        )).scalars().all()
        holatlar = {r.skill_id: r for r in rows}

    if precheck_foizi is None:
        korilgan = [h for h in holatlar.values() if h.state != TEKSHIRILMAGAN]
        foiz = (
            round(sum(h.mastery_score for h in korilgan) / len(korilgan), 1)
            if korilgan else 0.0
        )
    else:
        foiz = precheck_foizi

    boshliqlar = [
        {"skill_id": sid, "nomi": nomlar.get(sid, f"#{sid}")}
        for sid in skill_ids
        if holatlar.get(sid) is None
        or holatlar[sid].state in (BILMAYDI, QISMAN, TEKSHIRILMAGAN)
    ]

    if foiz >= s.precheck_biladi:
        return Qaror(
            yol=TEZ, foiz=foiz, video_majburiy=False, nazariya_majburiy=False,
            izoh="Mavzuni bilasiz — uzun dars shart emas",
            boshliqlar=boshliqlar,
        )
    if foiz >= s.precheck_qisman:
        return Qaror(
            yol=QISMAN_YOL, foiz=foiz, video_majburiy=False,
            nazariya_majburiy=False,
            izoh=f"{len(boshliqlar)} ta bo'shliq topildi — faqat shular",
            boshliqlar=boshliqlar,
        )

    # ZERO yo'li: nazariya kerak. Lekin MAJBURIY qilish uchun u
    # MAVJUD bo'lishi shart (quyida tekshiriladi).
    return Qaror(
        yol=TOLIQ, foiz=foiz, video_majburiy=True, nazariya_majburiy=True,
        izoh="Asosini yaxshi bilmaysiz — noldan boshlaymiz",
        boshliqlar=boshliqlar,
    )


async def kontent_bormi(
    session: AsyncSession, topic_id: int
) -> tuple[bool, bool]:
    """(video bormi, nazariya/blok bormi)."""
    video = (await session.execute(
        select(Lesson.id).where(
            Lesson.topic_id == topic_id,
            Lesson.is_published == True,  # noqa: E712
            Lesson.video_url.is_not(None),
        ).limit(1)
    )).scalar_one_or_none()
    blok = (await session.execute(
        select(LessonBlock.id).where(
            LessonBlock.topic_id == topic_id,
            LessonBlock.is_published == True,  # noqa: E712
        ).limit(1)
    )).scalar_one_or_none()
    return video is not None, blok is not None


async def test_ochiqmi(
    session: AsyncSession, user: User, subject_id: int, topic_id: int
) -> tuple[bool, str]:
    """Testga kirish ruxsatmi va nega yopiqligi.

    QOIDA: kontenti YO'Q mavzu o'quvchini BLOKLAMAYDI. Video hali
    yozilmagan bo'lsa test ochiq qoladi — aks holda o'quvchi
    «tayyorlanmoqda» ekranida abadiy qolib ketardi va buni
    hech kim sezmasdi.
    """
    q = await qaror(session, user, subject_id, topic_id)
    if not q.video_majburiy and not q.nazariya_majburiy:
        return True, ""

    video_bor, blok_bor = await kontent_bormi(session, topic_id)
    if not video_bor and not blok_bor:
        return True, ""     # kontent yo'q — bloklamaymiz

    from bot.database import UserTopicProgress
    p = (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.topic_id == topic_id,
        )
    )).scalar_one_or_none()

    korildi = bool(p and (p.nazariya_korildi or p.main_video_watched))
    if korildi:
        return True, ""
    return False, "Avval qisqa nazariyani ko'ring — keyin test ochiladi"
