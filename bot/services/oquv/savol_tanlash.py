# -*- coding: utf-8 -*-
"""Savol tanlash — tasodif emas, qaror.

Ilgari savol `ORDER BY RANDOM()` bilan olinardi. Natijada
o'quvchi allaqachon o'zlashtirgan mahoratdan ketma-ket beshta oson
savol olishi, zaif joyiga esa umuman tushmasligi mumkin edi.

Endi har savolga BALL beriladi va eng yuqori balllilar tanlanadi.
Ballga ta'sir qiladiganlar (talab bo'yicha):

    mahorat holati            zaif joy ustuvor
    yaqinda ishlanganmi       takrorlanmasin
    yaqinda xato qilganmi     aynan o'sha qaytsin
    savol qiyinligi           holatga mos
    manba sifati              tekshirilgan savol ustun
    savol turi yetishmasligi  bir xil format ketma-ket kelmasin
    takror sanasi             muddati kelgan mahorat
    asos holati               asosi yo'q savol berilmaydi
    yechim ko'rilganmi        o'sha savol qayta so'raladi
    urinishlar soni           ko'p ko'rilgani pastga tushadi

MUHIM: AI generatsiya qilgan savol (`tests.is_ai_generated`) real
mastery hisobiga standart holatda KIRMAYDI — u faqat `mashq=True`
rejimida chiqadi.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Test, TestAttempt, Topic, User
from bot.models_oquv import (BILMAYDI, OZLASHTIRGAN, QISMAN, TEKSHIRILMAGAN,
                             UserSkillMastery)
from bot.services.oquv.sozlama import Sozlama, sukut_sozlama

# Yaqinda ko'rilgan savol qayta chiqmaydi (kun)
YAQINDA_KUN = 14


@dataclass
class Nomzod:
    test: Test
    ball: float
    sabab: str = ""


def _qiyinlik_mosligi(state: str, difficulty: float) -> float:
    """Holatga mos qiyinlik yuqori ball oladi.

    ZERO ga qiyin savol berish — uni yana bir marta yiqitish.
    MASTERED ga oson savol berish — vaqtini o'g'irlash.
    """
    d = max(0.0, min(float(difficulty or 0.0), 5.0))
    if state == BILMAYDI:
        maqsad = 1.2
    elif state == QISMAN:
        maqsad = 2.5
    elif state == OZLASHTIRGAN:
        maqsad = 4.0
    else:
        maqsad = 2.5      # tekshirilmagan — o'rtachadan boshlanadi
    return max(0.0, 1.0 - abs(d - maqsad) / 5.0)


def ball_hisobla(
    test: Test,
    *,
    state: str = TEKSHIRILMAGAN,
    takror_muddati_keldi: bool = False,
    yaqinda_xato: bool = False,
    yechim_korilgan: bool = False,
    yaqinda_korilgan: bool = False,
    tur_yetishmayapti: bool = False,
    ketma_ket_bir_xil: bool = False,
    asos_yoq: bool = False,
) -> float:
    """Bitta savolning tanlanish balli. Sof funksiya — test qiladi."""
    ball = 0.0

    # Holat: zaif joy ustuvor
    ball += {
        BILMAYDI: 40.0,
        QISMAN: 34.0,
        TEKSHIRILMAGAN: 20.0,
        OZLASHTIRGAN: 8.0,
    }.get(state, 20.0)

    if takror_muddati_keldi:
        ball += 25.0
    if yaqinda_xato:
        ball += 22.0
    if yechim_korilgan:
        # Yechim ko'rib javob berilgan savol — o'zlashtirilgan
        # hisoblanmaydi va ataylab qaytariladi.
        ball += 18.0
    if tur_yetishmayapti:
        ball += 10.0

    ball += 12.0 * _qiyinlik_mosligi(state, test.difficulty or 0.0)

    # Manba sifati: mutaxassis tasdiqlagan savol ustun
    if getattr(test, "review_status", None) == "ok":
        ball += 8.0
    if getattr(test, "is_ai_generated", False):
        ball -= 25.0

    # Ko'p ko'rilgan savol charchatadi
    ball -= min(float(getattr(test, "total_attempts", 0) or 0), 40.0) * 0.15

    if yaqinda_korilgan:
        ball -= 45.0
    if ketma_ket_bir_xil:
        ball -= 30.0
    if asos_yoq:
        # Asosi o'rganilmagan mahorat savoli berilmaydi — o'quvchi
        # nima uchun yiqilayotganini tushunmaydi.
        ball -= 100.0

    return ball


async def _yaqingi_urinishlar(
    session: AsyncSession, user_id: int, kun: int = YAQINDA_KUN
) -> tuple[set[int], set[int], set[int]]:
    """(yaqinda ko'rilgan, yaqinda xato, yechim ko'rilgan) test id lari."""
    chegara = datetime.utcnow() - timedelta(days=kun)
    rows = (await session.execute(
        select(TestAttempt.test_id, TestAttempt.is_correct, TestAttempt.solution_used)
        .where(TestAttempt.user_id == user_id, TestAttempt.attempted_at >= chegara)
    )).all()
    korilgan, xato, yechim = set(), set(), set()
    for tid, togri, yech in rows:
        korilgan.add(tid)
        if not togri:
            xato.add(tid)
        if yech:
            yechim.add(tid)
    return korilgan, xato, yechim


async def tanla(
    session: AsyncSession,
    user: User,
    subject_id: int,
    *,
    soni: int = 10,
    skill_ids: Optional[Iterable[int]] = None,
    topic_id: Optional[int] = None,
    topic_ids: Optional[Iterable[int]] = None,
    mashq: bool = False,
    oxirgi_kompetensiya: Optional[str] = None,
    s: Optional[Sozlama] = None,
) -> list[Test]:
    """Ballga qarab savol tanlaydi va formatlarni almashtiradi.

    `mashq=True` — AI generatsiya qilgan savollar ham chiqadi
    (faqat mashq uchun; mastery hisobiga qo'shilmaydi).
    """
    s = s or sukut_sozlama(subject_id)

    q = (
        select(Test)
        .join(Topic, Topic.id == Test.topic_id)
        .where(Topic.subject_id == subject_id, Test.is_published == True)  # noqa: E712
    )
    if not mashq:
        q = q.where(Test.is_ai_generated == False)  # noqa: E712
    if topic_id:
        q = q.where(Test.topic_id == topic_id)
    if topic_ids is not None:
        # Bo'lim ichidan tanlash. Bu filtr SO'ROVDA bo'lishi shart:
        # ilgari tashxis butun fandan namuna olib, keyin uni Python
        # tomonda bo'limga qarab qisqartirardi — eng yuqori ballli
        # savollar boshqa bo'limdan chiqsa, ro'yxat BO'SH qolardi va
        # tashxis o'sha bo'limni «savoli yo'q» deb belgilab
        # o'tkazib yuborardi (savollari to'la turgan holda).
        tids = [int(i) for i in topic_ids if i]
        if not tids:
            return []
        q = q.where(Test.topic_id.in_(tids))
    if skill_ids is not None:
        ids = [int(i) for i in skill_ids if i]
        if not ids:
            return []
        q = q.where(Test.method_type_id.in_(ids))

    # Ball hisoblash uchun oqilona hajm: butun bankni o'qish shart emas
    namuna = list((await session.execute(q.limit(400))).scalars().all())
    if not namuna:
        return []

    tegishli = {t.method_type_id for t in namuna if t.method_type_id}
    holatlar = {}
    if tegishli:
        rows = (await session.execute(
            select(UserSkillMastery).where(
                UserSkillMastery.user_id == user.id,
                UserSkillMastery.skill_id.in_(tegishli),
            )
        )).scalars().all()
        holatlar = {r.skill_id: r for r in rows}

    kompetensiya = {}
    if tegishli:
        kompetensiya = {
            m.id: getattr(m, "competency", None)
            for m in (await session.execute(
                select(MethodType).where(MethodType.id.in_(tegishli))
            )).scalars().all()
        }

    korilgan, xato, yechim = await _yaqingi_urinishlar(session, user.id)
    hozir = datetime.utcnow()

    nomzodlar: list[Nomzod] = []
    for t in namuna:
        h = holatlar.get(t.method_type_id)
        state = h.state if h else TEKSHIRILMAGAN
        muddat = bool(h and h.next_review_at and h.next_review_at <= hozir)
        nomzodlar.append(Nomzod(
            test=t,
            ball=ball_hisobla(
                t,
                state=state,
                takror_muddati_keldi=muddat,
                yaqinda_xato=t.id in xato,
                yechim_korilgan=t.id in yechim,
                yaqinda_korilgan=t.id in korilgan and t.id not in xato,
                ketma_ket_bir_xil=(
                    oxirgi_kompetensiya is not None
                    and kompetensiya.get(t.method_type_id) == oxirgi_kompetensiya
                ),
            ),
        ))

    # Teng ballli savollar orasida tartib qotib qolmasin
    random.shuffle(nomzodlar)
    nomzodlar.sort(key=lambda n: n.ball, reverse=True)

    # Format almashinuvi: ketma-ket `bir_xil_tur_maks` tadan ko'p
    # bir xil kompetensiya bermaydi (talab: «zeriktirmaslik»).
    natija: list[Test] = []
    oxirgi = oxirgi_kompetensiya
    ketma_ket = 0
    qoldiq: list[Nomzod] = []
    for n in nomzodlar:
        if len(natija) >= soni:
            break
        k = kompetensiya.get(n.test.method_type_id)
        if k is not None and k == oxirgi and ketma_ket >= s.bir_xil_tur_maks:
            qoldiq.append(n)
            continue
        natija.append(n.test)
        ketma_ket = ketma_ket + 1 if k == oxirgi else 1
        oxirgi = k

    # Almashtirish uchun boshqa formatdagi savol topilmasa — qoldiqdan to'ldiramiz
    for n in qoldiq:
        if len(natija) >= soni:
            break
        natija.append(n.test)

    return natija
