# -*- coding: utf-8 -*-
"""Mahorat (skill) darajasidagi o'zlashtirish hisobi.

NEGA. Ilgari «o'zlashtirdi» degan qaror BITTA testning foiziga
qarab qabul qilinardi (`UserTopicProgress.accuracy_percent >= 80`).
Bu ikki xil noto'g'ri javob berardi:

1. Bitta omadli 8/10 «o'zlashtirdi» deb yozib qo'yardi. O'quvchi
   uch oydan keyin xuddi shu mavzuda yiqilardi va tizim buni
   MAVZU darajasida ko'rardi — qaysi mahorat qoqilganini emas.
2. Yechimni ochib, javobni ko'chirib yozgan o'quvchi ham 100%
   olardi.

Endi qaror MAHORAT darajasida va uchta raqamga tayanadi:

    mastery_score  0..100 — qanchalik to'g'ri ishlayapti
    confidence     0..1   — bu raqamga qanchalik ishonsa bo'ladi
    state          zero / partial / mastered

`mastery_score` yuqori bo'lsa ham `confidence` past bo'lsa
O'ZLASHTIRGAN deb yozilmaydi: ikkita savolga to'g'ri javob berish
dalil emas. Aynan shu tufayli «yechimni ko'rib javob berish»
strategiyasi ishlamaydi — u ballni ham, ishonchni ham pasaytiradi.

Hisob ATAYLAB inkremental (EWMA): har javobda butun tarixni qayta
o'qish 2700 urinishli bazada har savolda sekinlashuvga olib kelardi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Test, Topic, User
from bot.models_oquv import (BILMAYDI, HOLAT_BELGISI, OZLASHTIRGAN, QISMAN,
                             TEKSHIRILMAGAN, UserSkillMastery)
from bot.services.oquv.sozlama import Sozlama, sozlama, sukut_sozlama

# Yangi mahoratda ball tez o'zgarsin, ko'p dalil to'plangach — sekin.
# `alfa` = yangi javobning vazni.
ALFA_BOSH = 0.55
ALFA_OXIR = 0.18


@dataclass(frozen=True)
class Holat:
    """Bitta mahoratning yangilangan holati — sof hisob natijasi."""
    mastery_score: float
    confidence: float
    state: str


def _alfa(urinish: int) -> float:
    """Nechanchi urinish ekaniga qarab EWMA vazni."""
    if urinish <= 0:
        return ALFA_BOSH
    k = min(urinish, 8) / 8.0
    return ALFA_BOSH + (ALFA_OXIR - ALFA_BOSH) * k


def javob_signali(
    togri: bool,
    difficulty: float = 0.0,
    solution_used: bool = False,
    s: Optional[Sozlama] = None,
) -> float:
    """Bitta javobning 0..1 oralig'idagi signali.

    Qiyin savolga to'g'ri javob osonidan ko'proq, oson savolga xato
    javob esa qiyinidan ko'proq ma'lumot beradi. `difficulty` bazada
    0..5 oralig'ida (`tests.difficulty`).
    """
    s = s or sukut_sozlama()
    q = max(0.0, min(float(difficulty or 0.0), 5.0)) / 5.0
    if togri:
        # Eng past qiymat ATAYLAB o'zlashtirish chegarasidan yuqori
        # (0.85 → 85 ball): faqat oson savollarni yechgan o'quvchi ham
        # oxir-oqibat MASTERED bo'lishi kerak, aks holda mahorat
        # abadiy «qisman» bo'lib qolardi. Qiyin savol esa 100 gacha
        # ko'taradi — farq saqlanadi.
        signal = 0.85 + 0.15 * q
        if solution_used:
            # Yechim ko'rilgan «to'g'ri» — to'liq hisobga olinmaydi.
            signal *= s.yechim_jarima
    else:
        # Oson savoldagi xato ko'proq jarima (q kichik → signal kichik)
        signal = 0.10 * q
    return max(0.0, min(signal, 1.0))


def holat_aniqla(score: float, confidence: float, s: Sozlama) -> str:
    if confidence <= 0.0:
        return TEKSHIRILMAGAN
    if score >= s.ozlashtirish_chegara and confidence >= s.ishonch_chegara:
        return OZLASHTIRGAN
    if score >= s.bilmaydi_chegara:
        return QISMAN
    return BILMAYDI


def keyingi_holat(
    eski_score: float,
    eski_confidence: float,
    urinish: int,
    *,
    togri: bool,
    difficulty: float = 0.0,
    solution_used: bool = False,
    s: Optional[Sozlama] = None,
) -> Holat:
    """Sof hisob — bazasiz. Testlar aynan shuni tekshiradi."""
    s = s or sukut_sozlama()
    a = _alfa(urinish)
    signal = javob_signali(togri, difficulty, solution_used, s)
    score = (1 - a) * float(eski_score or 0.0) + a * signal * 100.0
    score = max(0.0, min(score, 100.0))

    # Ishonch: har toza urinish qo'shadi, yechim ko'rilgani — kamroq.
    qadam = 0.14 * (s.yechim_jarima if solution_used else 1.0)
    conf = min(1.0, float(eski_confidence or 0.0) + qadam)
    if solution_used:
        # Yechimga tayanish — o'zlashtirish DALILI emas: mavjud
        # ishonchni ham biroz pasaytiradi.
        conf = max(0.0, conf - 0.06)

    return Holat(score, conf, holat_aniqla(score, conf, s))


def unutish_zaifligi(conf: float, kun: float) -> float:
    """Vaqt o'tishi bilan ishonch pasayadi (unutish egri chizig'i).

    Ball O'ZGARMAYDI — o'quvchi bilganini «yo'qotmaydi», faqat
    tizimning bu raqamga ishonchi kamayadi va mahorat takrorga
    chiqadi.
    """
    if kun <= 0:
        return conf
    return max(0.0, conf * (0.5 ** (kun / 120.0)))


# ───────────────────────── baza bilan ishlash ─────────────────────────


async def olish(
    session: AsyncSession, user_id: int, skill_id: int, subject_id: int
) -> UserSkillMastery:
    """Mahorat qatorini beradi, bo'lmasa TEKSHIRILMAGAN holda yaratadi."""
    row = (await session.execute(
        select(UserSkillMastery).where(
            UserSkillMastery.user_id == user_id,
            UserSkillMastery.skill_id == skill_id,
        )
    )).scalar_one_or_none()
    if row is None:
        row = UserSkillMastery(
            user_id=user_id, skill_id=skill_id, subject_id=subject_id,
            state=TEKSHIRILMAGAN,
        )
        session.add(row)
        await session.flush()
    return row


async def savol_mahorati(session: AsyncSession, test: Test) -> Optional[int]:
    """Savol qaysi mahoratga tegishli. Bog'lanmagan savol — None.

    Bog'lanmagan savol masteryga umuman ta'sir qilmaydi: qaysi
    mahoratni o'lchayotganini bilmagan savol bilan qaror qabul
    qilish — o'quvchini noto'g'ri joyga yuborish demak.
    """
    return getattr(test, "method_type_id", None)


async def yangila(
    session: AsyncSession,
    user: User,
    test: Test,
    *,
    togri: bool,
    solution_used: bool = False,
    subject_id: Optional[int] = None,
) -> Optional[UserSkillMastery]:
    """Javobdan keyin mahoratni yangilaydi va takror sanasini qo'yadi."""
    skill_id = await savol_mahorati(session, test)
    if not skill_id:
        return None

    if subject_id is None:
        subject_id = (await session.execute(
            select(Topic.subject_id).where(Topic.id == test.topic_id)
        )).scalar_one_or_none() or 1

    s = await sozlama(session, subject_id)
    row = await olish(session, user.id, skill_id, subject_id)

    yangi = keyingi_holat(
        row.mastery_score, row.confidence, row.urinish,
        togri=togri, difficulty=test.difficulty or 0.0,
        solution_used=solution_used, s=s,
    )

    row.mastery_score = yangi.mastery_score
    row.confidence = yangi.confidence
    row.urinish += 1
    if togri:
        row.togri += 1
        row.ketma_ket_togri = 0 if solution_used else row.ketma_ket_togri + 1
    else:
        row.ketma_ket_togri = 0
    if solution_used:
        row.yechim_korilgan += 1
    row.last_attempt_at = datetime.utcnow()

    # MASTERED uchun ketma-ket to'g'ri javob ham talab qilinadi:
    # bitta omadli javob mahoratni yopib qo'ymasin.
    holat = yangi.state
    if holat == OZLASHTIRGAN and row.ketma_ket_togri < s.ketma_ket_kerak:
        holat = QISMAN
    row.state = holat

    from bot.services.oquv.takror import keyingi_takror
    row.next_review_at, row.review_bosqich = keyingi_takror(
        holat, row.review_bosqich, togri=togri and not solution_used, s=s,
    )

    await session.flush()
    return row


async def mahorat_holatlari(
    session: AsyncSession, user_id: int, skill_ids: Iterable[int]
) -> dict[int, UserSkillMastery]:
    ids = [int(i) for i in skill_ids if i]
    if not ids:
        return {}
    rows = (await session.execute(
        select(UserSkillMastery).where(
            UserSkillMastery.user_id == user_id,
            UserSkillMastery.skill_id.in_(ids),
        )
    )).scalars().all()
    return {r.skill_id: r for r in rows}


async def fan_mahoratlari(session: AsyncSession, subject_id: int) -> list[MethodType]:
    """Fandagi barcha mahoratlar (dastur tartibida)."""
    return list((await session.execute(
        select(MethodType)
        .join(Topic, Topic.id == MethodType.topic_id)
        .where(Topic.subject_id == subject_id)
        .order_by(Topic.order, MethodType.order, MethodType.id)
    )).scalars().all())


@dataclass
class BolimXulosa:
    nom: str
    section_no: int
    jami: int = 0
    ozlashtirgan: int = 0
    qisman: int = 0
    bilmaydi: int = 0
    tekshirilmagan: int = 0
    foiz: float = 0.0


@dataclass
class Xarita:
    """Bilim xaritasi — o'quvchiga ko'rsatiladigan umumiy manzara."""
    subject_id: int
    umumiy_foiz: float = 0.0
    jami: int = 0
    ozlashtirgan: int = 0
    qisman: int = 0
    bilmaydi: int = 0
    tekshirilmagan: int = 0
    bolimlar: list = None

    def __post_init__(self):
        if self.bolimlar is None:
            self.bolimlar = []


async def xarita(session: AsyncSession, user: User, subject_id: int) -> Xarita:
    """Fan bo'yicha bilim xaritasi.

    Umumiy foiz mahoratlarning O'RTACHA ballidan olinadi, «nechtasi
    yopildi» dan emas: 51 ta tekshirilmagan mahorat 0% bo'lib
    turishi o'quvchini birinchi kunidan tushkunlikka solardi —
    tekshirilmagan mahorat hisobga umuman kirmaydi.
    """
    mahoratlar = await fan_mahoratlari(session, subject_id)
    x = Xarita(subject_id=subject_id, jami=len(mahoratlar))
    if not mahoratlar:
        return x

    holatlar = await mahorat_holatlari(session, user.id, [m.id for m in mahoratlar])

    # Bo'lim nomlari mavzudan olinadi
    topics = {
        t.id: t for t in (await session.execute(
            select(Topic).where(Topic.subject_id == subject_id)
        )).scalars().all()
    }
    bolimlar: dict[int, BolimXulosa] = {}
    ball_yigindi = 0.0
    ball_soni = 0

    for m in mahoratlar:
        t = topics.get(m.topic_id)
        no = (t.section_no if t else 0) or 0
        nom = (t.section if t and t.section else (t.name_uz_lat if t else "Boshqa"))
        b = bolimlar.setdefault(no, BolimXulosa(nom=nom, section_no=no))
        b.jami += 1

        h = holatlar.get(m.id)
        holat = h.state if h else TEKSHIRILMAGAN
        if holat == OZLASHTIRGAN:
            b.ozlashtirgan += 1
            x.ozlashtirgan += 1
        elif holat == QISMAN:
            b.qisman += 1
            x.qisman += 1
        elif holat == BILMAYDI:
            b.bilmaydi += 1
            x.bilmaydi += 1
        else:
            b.tekshirilmagan += 1
            x.tekshirilmagan += 1

        if h is not None and holat != TEKSHIRILMAGAN:
            b.foiz += h.mastery_score
            ball_yigindi += h.mastery_score
            ball_soni += 1

    for b in bolimlar.values():
        korilgan = b.jami - b.tekshirilmagan
        b.foiz = round(b.foiz / korilgan, 1) if korilgan else 0.0

    x.umumiy_foiz = round(ball_yigindi / ball_soni, 1) if ball_soni else 0.0
    x.bolimlar = sorted(bolimlar.values(), key=lambda b: b.section_no)
    return x


def belgi(state: str) -> str:
    return HOLAT_BELGISI.get(state, "⚪")
