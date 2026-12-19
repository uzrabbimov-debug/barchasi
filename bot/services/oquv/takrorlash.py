# -*- coding: utf-8 -*-
"""Takrorlash holati — `learning_reviews` jadvali.

IKKI TUR, BITTA JADVAL:

    SPACED      mavzu takrori. JADVAL (qachon) — `user_topic_progress.takror_sanasi`
                va `takror_bosqichi`, oraliqlar `adaptiv.TAKROR_ORALIQLARI` (3 → 7 → 30 → 90).
                Bu yerda faqat TARIX: boshlandi, tugadi, ball. Ikkinchi rejalashtiruvchi YO'Q.
    CUMULATIVE  har 10 ta O'ZLASHTIRILGAN mavzudan keyingi katta takror
                (faqat matematika va fizika — tarix erkin navigatsiyali).

IDENTITY. `review_key` UNIQUE:

    S:<user>:<topic>:<bosqich>:<muddat YYYYMMDD>   bitta mavzu takrorining bitta bosqichi
    C:<user>:<fan>:<blok>                           k-chi katta takror

Ikki marta bosilgan tugma yoki qayta tekshiruv yangi qator yaratmaydi.

BLOK TARKIBI MUZLATILADI. Katta takror yaratilganda uning 10 mavzusi
`source_topic_ids` ga yoziladi. Tartib — o'zlashtirilgan vaqt
(`mastered_at`), u bo'lmasa (eski qatorlar) — fan tartibi `topics.order`.
Mavzu ID si tartib deb olinmaydi.

PAST NATIJA HECH NARSANI BLOKLAMAYDI. <80% — zaif signal (`score_percent`,
`weak_topic_ids`) va tavsiya; o'zlashtirilgan mavzu «o'rganilmagan» bo'lib
qolmaydi, joriy mavzu yo'li to'silmaydi.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select

SPACED = "SPACED"
CUMULATIVE = "CUMULATIVE"

PENDING = "PENDING"
STARTED = "STARTED"
COMPLETED = "COMPLETED"
SKIPPED = "SKIPPED"
EXPIRED = "EXPIRED"
OCHIQ = (PENDING, STARTED)

YAXSHI_CHEGARA = 80          # >= — yaxshi saqlanish signali
KATTA_FANLAR = ("math", "physics")
BLOK = 10
HAR_MAVZUDAN = 2
KATTA_MAX = 20


def spaced_kalit(user_id: int, topic_id: int, bosqich: int, muddat: Optional[datetime]) -> str:
    return f"S:{user_id}:{topic_id}:{bosqich}:{muddat:%Y%m%d}" if muddat else \
        f"S:{user_id}:{topic_id}:{bosqich}:-"


def katta_kalit(user_id: int, subject_id: int, blok: int) -> str:
    return f"C:{user_id}:{subject_id}:{blok}"


async def _kalit_bilan(session, kalit: str):
    from bot.models_analitika import LearningReview

    return (await session.execute(select(LearningReview).where(
        LearningReview.review_key == kalit))).scalar_one_or_none()


async def _yarat(session, **maydonlar):
    """Kalit bo'yicha olish yoki yaratish.

    Bitta jarayonda tekshiruv yetarli. Ikki jarayon bir vaqtda yaratsa UNIQUE
    `IntegrityError` beradi — u YUTILMAYDI: rollback chaqiruvchining boshqa
    o'zgarishlarini ham o'chirib yuborardi.
    """
    from bot.models_analitika import LearningReview

    bor = await _kalit_bilan(session, maydonlar["review_key"])
    if bor is not None:
        return bor, False
    qator = LearningReview(**maydonlar)
    session.add(qator)
    await session.flush()
    return qator, True


async def fan_idi(session, topic_id: int) -> Optional[int]:
    from bot.database import Topic

    return (await session.execute(select(Topic.subject_id).where(Topic.id == topic_id))).scalar()


# ── SPACED ────────────────────────────────────────────────────────

async def spaced_boshla(session, user_id: int, topic_id: int, *, hozir: Optional[datetime] = None,
                        savollar: Optional[list[int]] = None):
    """Mavzu takrori boshlandi (PENDING → STARTED). Commit chaqiruvchida."""
    from bot.database import UserTopicProgress

    hozir = hozir or datetime.utcnow()
    p = (await session.execute(select(UserTopicProgress).where(
        UserTopicProgress.user_id == user_id, UserTopicProgress.topic_id == topic_id))
    ).scalar_one_or_none()
    bosqich = int(getattr(p, "takror_bosqichi", 0) or 0)
    muddat = getattr(p, "takror_sanasi", None)
    qator, _ = await _yarat(
        session, review_key=spaced_kalit(user_id, topic_id, bosqich, muddat), user_id=user_id,
        subject_id=await fan_idi(session, topic_id), review_type=SPACED, topic_id=topic_id,
        stage=bosqich, source_topic_ids=[topic_id], status=PENDING, due_at=muddat, created_at=hozir)
    if qator.status == PENDING:
        qator.status, qator.started_at = STARTED, hozir
        if savollar:
            qator.question_ids = list(savollar)
    return qator


async def spaced_yakunla(session, user_id: int, topic_id: int, *, foiz: float,
                         jami: Optional[int], togri: Optional[int], otkazildi: bool = False,
                         hozir: Optional[datetime] = None):
    """Mavzu takrori natijasi. Ochiq qator bo'lmasa (holat yo'qolgan) — yaratiladi.
    `takror_bosqichi` hali SURILMAGAN paytda chaqiriladi."""
    from bot.models_analitika import LearningReview

    hozir = hozir or datetime.utcnow()
    qator = (await session.execute(select(LearningReview).where(
        LearningReview.user_id == user_id, LearningReview.topic_id == topic_id,
        LearningReview.review_type == SPACED, LearningReview.status.in_(OCHIQ))
        .order_by(LearningReview.id.desc()).limit(1))).scalar_one_or_none()
    if qator is None:
        qator = await spaced_boshla(session, user_id, topic_id, hozir=hozir)
        if qator.status not in OCHIQ:           # shu bosqich allaqachon yopilgan — qayta yozilmaydi
            return qator
    qator.status = SKIPPED if otkazildi else COMPLETED
    qator.completed_at = hozir
    qator.total, qator.correct = jami, togri
    qator.score_percent = None if otkazildi else int(round(foiz))
    if not otkazildi and foiz < YAXSHI_CHEGARA:
        qator.weak_topic_ids = [topic_id]
    return qator


# ── CUMULATIVE ────────────────────────────────────────────────────

async def fan_kodi(session, subject_id: int) -> Optional[str]:
    from bot.database import Subject

    return (await session.execute(select(Subject.code).where(Subject.id == subject_id))).scalar()


async def katta_takrorni_tekshir(session, user_id: int, subject_id: int,
                                 hozir: Optional[datetime] = None) -> list:
    """10, 20, 30… o'zlashtirilgan mavzuga yetilganda PENDING katta takror yaratadi.

    Idempotent: bloklar kaliti bor, muzlatilgan mavzular qayta ishlatilmaydi.
    Commit chaqiruvchida. Qaytaradi: YANGI yaratilganlar.
    """
    from bot.database import Topic, UserTopicProgress
    from bot.models_analitika import LearningReview

    if await fan_kodi(session, subject_id) not in KATTA_FANLAR:
        return []
    hozir = hozir or datetime.utcnow()
    ozlashtirilgan = (await session.execute(
        select(UserTopicProgress.topic_id, UserTopicProgress.mastered_at, Topic.order)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(UserTopicProgress.user_id == user_id, UserTopicProgress.mastered.is_(True),
               Topic.subject_id == subject_id))).all()
    if len(ozlashtirilgan) < BLOK:
        return []
    mavjud = (await session.execute(select(LearningReview.block_no, LearningReview.source_topic_ids)
                                    .where(LearningReview.user_id == user_id,
                                           LearningReview.subject_id == subject_id,
                                           LearningReview.review_type == CUMULATIVE))).all()
    ishlatilgan = {int(t) for _, ids in mavjud for t in (ids or [])}
    blok = max((int(b or 0) for b, _ in mavjud), default=0)
    hovuz = sorted((q for q in ozlashtirilgan if q.topic_id not in ishlatilgan),
                   key=lambda q: (q.mastered_at is not None, q.mastered_at or datetime.min,
                                  q.order or 0, q.topic_id))
    yangi = []
    while len(hovuz) >= BLOK:
        blok += 1
        bolak, hovuz = hovuz[:BLOK], hovuz[BLOK:]
        qator, yaratildi = await _yarat(
            session, review_key=katta_kalit(user_id, subject_id, blok), user_id=user_id,
            subject_id=subject_id, review_type=CUMULATIVE, block_no=blok,
            source_topic_ids=[q.topic_id for q in bolak], status=PENDING, due_at=hozir,
            created_at=hozir)
        if yaratildi:
            yangi.append(qator)
    return yangi


async def katta_takror_savollari(session, user, review, *, har_mavzudan: int = HAR_MAVZUDAN,
                                 eng_kop: int = KATTA_MAX) -> list[int]:
    """Blok mavzularidan muvozanatli to'plam. Bir marta tanlanadi va saqlanadi.

    Har mavzudan `har_mavzudan` tagacha: avval o'quvchi oxirgi marta XATO qilgani,
    keyin hali ko'rmagani, keyin qolgani. Bankda kam bo'lsa — bor savol bilan.
    """
    from bot.database import Test, TestAttempt
    from bot.services.oquv.test_engine import is_premium
    from bot.services.oquv import savol_siyosati

    if review.question_ids:
        return list(review.question_ids)
    mavzular = list(review.source_topic_ids or [])
    tasodif = random.Random(review.id or 0)
    premium = is_premium(user, review.subject_id)
    har_mavzu: list[list[int]] = []
    for mid in mavzular:
        sorov = select(Test.id).where(Test.topic_id == mid, Test.is_published.is_(True),
                                      *savol_siyosati.sql_sharti(),
                                      Test.answer_kind == "mcq")
        if not premium:
            sorov = sorov.where(Test.is_premium_only.is_(False))
        idlar = list((await session.execute(sorov.order_by(Test.id))).scalars())
        if not idlar:
            har_mavzu.append([])
            continue
        oxirgi: dict[int, bool] = {}
        for tid, togri in (await session.execute(
                select(TestAttempt.test_id, TestAttempt.is_correct)
                .where(TestAttempt.user_id == user.id, TestAttempt.test_id.in_(idlar))
                .order_by(TestAttempt.attempted_at, TestAttempt.id))).all():
            oxirgi[tid] = bool(togri)
        xato = [t for t in idlar if oxirgi.get(t) is False]
        korilmagan = [t for t in idlar if t not in oxirgi]
        qolgan = [t for t in idlar if oxirgi.get(t) is True]
        for guruh in (xato, korilmagan, qolgan):
            tasodif.shuffle(guruh)
        har_mavzu.append((xato + korilmagan + qolgan)[:har_mavzudan])
    toplam: list[int] = []
    for i in range(har_mavzudan):                 # navbatma-navbat: bitta mavzu to'plamni egallamaydi
        for idlar in har_mavzu:
            if i < len(idlar) and len(toplam) < eng_kop:
                toplam.append(idlar[i])
    review.question_ids = toplam
    return toplam


@dataclass
class KattaNatija:
    jami: int
    togri: int
    foiz: int
    zaif_mavzular: list[int] = field(default_factory=list)

    @property
    def yaxshi(self) -> bool:
        return self.foiz >= YAXSHI_CHEGARA


async def boshla(session, review, hozir: Optional[datetime] = None):
    if review.status == PENDING:
        review.status, review.started_at = STARTED, hozir or datetime.utcnow()
    return review


async def katta_takrorni_yakunla(session, review, javoblar: dict[int, bool],
                                 hozir: Optional[datetime] = None) -> KattaNatija:
    """Natija va zaif mavzular. Takror yakunlangan bo'lsa — mavjud natija qaytadi (qayta yozilmaydi)."""
    from bot.database import Test

    if review.status == COMPLETED:
        return KattaNatija(review.total or 0, review.correct or 0, review.score_percent or 0,
                           list(review.weak_topic_ids or []))
    mavzu = dict((await session.execute(select(Test.id, Test.topic_id).where(
        Test.id.in_(list(javoblar) or [-1])))).all())
    boyicha: dict[int, list[bool]] = {}
    for tid, togri in javoblar.items():
        boyicha.setdefault(mavzu.get(tid), []).append(bool(togri))
    jami = len(javoblar)
    togri = sum(1 for x in javoblar.values() if x)
    foiz = int(round(100 * togri / jami)) if jami else 0
    zaif = sorted(m for m, r in boyicha.items()
                  if m is not None and 100 * sum(r) / len(r) < YAXSHI_CHEGARA)
    review.status, review.completed_at = COMPLETED, hozir or datetime.utcnow()
    review.total, review.correct, review.score_percent, review.weak_topic_ids = jami, togri, foiz, zaif
    return KattaNatija(jami, togri, foiz, zaif)


# ── O'qish ────────────────────────────────────────────────────────

async def ochiq_katta_takrorlar(session, user_id: int, subject_id: Optional[int] = None) -> list:
    from bot.models_analitika import LearningReview

    sorov = select(LearningReview).where(LearningReview.user_id == user_id,
                                         LearningReview.review_type == CUMULATIVE,
                                         LearningReview.status.in_(OCHIQ))
    if subject_id is not None:
        sorov = sorov.where(LearningReview.subject_id == subject_id)
    return list((await session.execute(sorov.order_by(LearningReview.block_no))).scalars())


async def muddati_kelgan_mavzular(session, user_id: int, subject_id: Optional[int] = None,
                                  hozir: Optional[datetime] = None) -> list:
    """Muddati kelgan mavzu takrorlari (UserTopicProgress), eng eskisi birinchi."""
    from bot.database import Topic, UserTopicProgress

    sorov = (select(UserTopicProgress).where(
        UserTopicProgress.user_id == user_id, UserTopicProgress.mastered.is_(True),
        UserTopicProgress.takror_sanasi.is_not(None),
        UserTopicProgress.takror_sanasi <= (hozir or datetime.utcnow())))
    if subject_id is not None:
        sorov = sorov.join(Topic, Topic.id == UserTopicProgress.topic_id).where(
            Topic.subject_id == subject_id)
    return list((await session.execute(sorov.order_by(UserTopicProgress.takror_sanasi))).scalars())


async def takror_qarzi(session, subject_id: int, hozir: Optional[datetime] = None) -> dict[int, int]:
    """{user_id: muddati kelgan takrorlar soni} — shu fan bo'yicha (mavzu + katta)."""
    from bot.database import Topic, UserTopicProgress
    from bot.models_analitika import LearningReview

    hozir = hozir or datetime.utcnow()
    natija: dict[int, int] = dict((await session.execute(
        select(UserTopicProgress.user_id, func.count())
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(Topic.subject_id == subject_id, UserTopicProgress.mastered.is_(True),
               UserTopicProgress.takror_sanasi.is_not(None),
               UserTopicProgress.takror_sanasi <= hozir)
        .group_by(UserTopicProgress.user_id))).all())
    for uid, n in (await session.execute(
            select(LearningReview.user_id, func.count())
            .where(LearningReview.subject_id == subject_id,
                   LearningReview.review_type == CUMULATIVE,
                   LearningReview.status.in_(OCHIQ))
            .group_by(LearningReview.user_id))).all():
        natija[uid] = natija.get(uid, 0) + n
    return natija


async def past_takrorlar(session, subject_id: int, bosh: datetime, oxir: datetime) -> list:
    """Davrda yakunlangan, <80% takrorlar (zaif saqlanish signali)."""
    from bot.models_analitika import LearningReview

    return list((await session.execute(select(LearningReview).where(
        LearningReview.subject_id == subject_id, LearningReview.status == COMPLETED,
        LearningReview.score_percent < YAXSHI_CHEGARA,
        LearningReview.completed_at >= bosh, LearningReview.completed_at < oxir)
        .order_by(LearningReview.completed_at))).scalars())
