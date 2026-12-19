# -*- coding: utf-8 -*-
"""Flashcard — termin, olim, organ, ferment, jarayon bosqichi.

Biologiyada xotira komponenti katta: «mitoxondriya nima» degan
savolga javob bermaslik tushunmaslik emas, ESLAMASLIK bo'lishi
mumkin. Test bilan buni ajratib bo'lmaydi, kartochka bilan
bo'ladi.

Kartochka ham savol kabi REAL manbadan olinadi (`manba` majburiy).
Tasdiqlanmagan kartochka (`is_published=0`) o'quvchiga chiqmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import User
from bot.models_oquv import Flashcard, FlashcardReview
from bot.services.oquv.sozlama import sozlama
from bot.services.oquv.takror import kartochka_takrori


async def _oxirgi_takrorlar(
    session: AsyncSession, user_id: int, card_ids: list[int]
) -> dict[int, FlashcardReview]:
    if not card_ids:
        return {}
    # Har kartochka bo'yicha eng oxirgi takror
    oxirgi = (
        select(FlashcardReview.flashcard_id,
               func.max(FlashcardReview.id).label("id"))
        .where(FlashcardReview.user_id == user_id,
               FlashcardReview.flashcard_id.in_(card_ids))
        .group_by(FlashcardReview.flashcard_id)
    ).subquery()
    rows = (await session.execute(
        select(FlashcardReview).join(oxirgi, FlashcardReview.id == oxirgi.c.id)
    )).scalars().all()
    return {r.flashcard_id: r for r in rows}


async def navbat(
    session: AsyncSession,
    user: User,
    subject_id: int,
    *,
    soni: int = 8,
    skill_ids: Optional[list[int]] = None,
) -> list[Flashcard]:
    """Bugun ko'rsatiladigan kartochkalar.

    Tartib: (1) muddati kelganlar, (2) umuman ko'rilmaganlar.
    Muddati kelmagan kartochka BERILMAYDI — bilganini qayta
    ko'rsatish vaqtni yeydi va foydasi yo'q.
    """
    q = select(Flashcard).where(
        Flashcard.subject_id == subject_id,
        Flashcard.is_published == True,  # noqa: E712
    )
    if skill_ids:
        q = q.where(Flashcard.skill_id.in_(skill_ids))
    hammasi = list((await session.execute(q.limit(300))).scalars().all())
    if not hammasi:
        return []

    takrorlar = await _oxirgi_takrorlar(session, user.id, [c.id for c in hammasi])
    hozir = datetime.utcnow()

    muddati_kelgan, yangi = [], []
    for c in hammasi:
        r = takrorlar.get(c.id)
        if r is None:
            yangi.append(c)
        elif r.next_review_at is None or r.next_review_at <= hozir:
            muddati_kelgan.append(c)

    muddati_kelgan.sort(key=lambda c: takrorlar[c.id].next_review_at or hozir)
    yangi.sort(key=lambda c: (c.difficulty, c.id))
    return (muddati_kelgan + yangi)[:soni]


@dataclass
class Natija:
    bosqich: int
    next_review_at: datetime


async def baho(
    session: AsyncSession,
    user: User,
    card: Flashcard,
    rating: int,
) -> Natija:
    """Kartochkaga baho: 0 bilmadim / 1 qiyin / 2 bildim."""
    s = await sozlama(session, card.subject_id)
    oxirgi = (await session.execute(
        select(FlashcardReview)
        .where(FlashcardReview.user_id == user.id,
               FlashcardReview.flashcard_id == card.id)
        .order_by(FlashcardReview.id.desc()).limit(1)
    )).scalars().first()

    keyingi, bosqich = kartochka_takrori(
        rating, oxirgi.bosqich if oxirgi else 0, s=s)

    session.add(FlashcardReview(
        user_id=user.id, flashcard_id=card.id, rating=rating,
        bosqich=bosqich, next_review_at=keyingi,
    ))
    await session.flush()
    return Natija(bosqich=bosqich, next_review_at=keyingi)


async def eslab_qolish_foizi(
    session: AsyncSession, subject_id: int, kun: int = 30
) -> float:
    """Kartochka retention — mutaxassis analitikasi uchun."""
    from datetime import timedelta

    chegara = datetime.utcnow() - timedelta(days=kun)
    rows = (await session.execute(
        select(FlashcardReview.rating)
        .join(Flashcard, Flashcard.id == FlashcardReview.flashcard_id)
        .where(Flashcard.subject_id == subject_id,
               FlashcardReview.reviewed_at >= chegara)
    )).scalars().all()
    if not rows:
        return 0.0
    return round(100.0 * sum(1 for r in rows if r >= 2) / len(rows), 1)
