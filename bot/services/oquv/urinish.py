# -*- coding: utf-8 -*-
"""O'lchov urinishi — boshlash, javob biriktirish va YAKUNLASH.

Bu modul `topic_attempts` qatorining hayot siklini boshqaradi va
YAKUNLASH uchun yagona nuqta beradi. Ilgari yakun to'rt joyda edi:

    journey._finish              mavzu to'plami
    journey._finish_free         bepul yakun
    journey._mavzuni_organishga_yubor   5 xato — progressni O'ZI o'zgartirardi
    webapp                       klient hisoblagan foiz

Uchinchisi `_finish` ni umuman chetlab o'tardi: `prog.mastered = False`
va `consecutive_fails += 1` to'g'ridan-to'g'ri yozilardi, keyin
`mavzuni_yakunla` yana bir marta oshirardi — ya'ni bitta yiqilish
ikki marta sanalardi va mentor eskalatsiyasi erta ishga tushardi.

Endi har terminal yo'l `yakunla()` dan o'tadi va u IDEMPOTENT:
urinish allaqachon yopilgan bo'lsa saqlangan natija qaytadi,
hech narsa QAYTA o'zgarmaydi (ikki marta bosilgan tugma, qayta
so'rov, Mini App retry).
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional, Sequence

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import User
from bot.models_oquv import (URINISH_BEKOR, URINISH_ERTA, URINISH_ESKIRDI,
                             URINISH_OCHIQ, URINISH_TASHLANDI, URINISH_TUGADI,
                             TopicAttempt)
from bot.services.oquv.mastery import Natija, baholash

log = logging.getLogger(__name__)

# `mastery.baholash` tushunadigan terminal nomlar.
_TERMINAL = {
    URINISH_TUGADI: "COMPLETED",
    URINISH_ERTA: "EARLY_STOP",
    URINISH_TASHLANDI: "ABORTED",
    URINISH_ESKIRDI: "EXPIRED",
    URINISH_BEKOR: "INVALIDATED",
}

# Mastery bera oladigan urinish turlari — qolgani MASHQ.
OLCHOV_TURLARI = ("mavzu", "qism")


async def boshla(
    session: AsyncSession,
    user: User,
    *,
    kind: str,
    subject_id: int,
    test_ids: Sequence[int],
    intended: Optional[int] = None,
    topic_id: Optional[int] = None,
    subtopic_id: Optional[int] = None,
    manba: str = "bot",
    qisqardi: bool = False,
) -> TopicAttempt:
    """Yangi urinish ochadi; shu fandagi eski ochiq urinishlar tashlanadi.

    `intended` — kvota/kontent QISQARTIRISHIDAN OLDINGI mo'ljal. Aynan
    shu son «2 tadan 2 ta» tuzog'ini yopadi: bepul o'quvchiga bitta
    savol qolgan bo'lsa `planned=1`, lekin `intended=10` bo'lib qoladi
    va urinish HISOBLI bo'lmaydi.
    """
    await session.execute(
        update(TopicAttempt)
        .where(TopicAttempt.user_id == user.id,
               TopicAttempt.subject_id == int(subject_id),
               TopicAttempt.holat == URINISH_OCHIQ)
        .values(holat=URINISH_TASHLANDI, finished_at=datetime.utcnow()))

    reja = [int(t) for t in test_ids]
    urinish = TopicAttempt(
        user_id=user.id, subject_id=int(subject_id),
        topic_id=int(topic_id) if topic_id else None,
        subtopic_id=int(subtopic_id) if subtopic_id else None,
        kind=kind, manba=manba,
        intended=int(intended if intended is not None else len(reja)),
        planned=len(reja), test_ids_json=reja,
        qisqardi=bool(qisqardi), holat=URINISH_OCHIQ,
    )
    session.add(urinish)
    await session.flush()
    return urinish


async def ol(session: AsyncSession, urinish_id: Optional[int]) -> Optional[TopicAttempt]:
    if not urinish_id:
        return None
    return (await session.execute(
        select(TopicAttempt).where(TopicAttempt.id == int(urinish_id)))).scalar_one_or_none()


async def ochiq(session: AsyncSession, user: User,
                subject_id: Optional[int] = None) -> Optional[TopicAttempt]:
    """Shu o'quvchining tugallanmagan urinishi (Davom etish uchun ham)."""
    q = select(TopicAttempt).where(TopicAttempt.user_id == user.id,
                                   TopicAttempt.holat == URINISH_OCHIQ)
    if subject_id:
        q = q.where(TopicAttempt.subject_id == int(subject_id))
    return (await session.execute(
        q.order_by(TopicAttempt.started_at.desc()).limit(1))).scalar_one_or_none()


def savol_holati(urinish: TopicAttempt, test_id: int) -> str:
    """`joriy` / `begona`.

    MUHIM FARQ (reviewer topgan «eskirgan javob» xatosi). Savol
    tanlash hovuzidan CHIQARILGANI uning javobini bekor qilmaydi:
    reja ichida turgan savol — JORIY. `/test` va «birga» oqimida
    haqiqiy javob aynan shuning uchun rad etilardi.
    """
    reja = urinish.test_ids_json or []
    return "joriy" if int(test_id) in [int(t) for t in reja] else "begona"


async def javob_qoshildi(session: AsyncSession, urinish: TopicAttempt, *,
                         is_correct: bool, solution_used: bool) -> None:
    """Urinish hisoblagichlarini oshiradi (bitta QABUL QILINGAN javob)."""
    urinish.answered = int(urinish.answered or 0) + 1
    if not solution_used:
        urinish.independent = int(urinish.independent or 0) + 1
        if is_correct:
            urinish.correct = int(urinish.correct or 0) + 1
        else:
            urinish.wrong = int(urinish.wrong or 0) + 1


def _terminalmi(urinish: TopicAttempt) -> bool:
    return (urinish.holat or URINISH_OCHIQ) != URINISH_OCHIQ


def natijasi(urinish: TopicAttempt) -> Natija:
    """Saqlangan yakun (idempotent qaytarish uchun)."""
    return Natija(countable=bool(urinish.hisobli), passed=bool(urinish.passed),
                  score=float(urinish.score or 0.0))


async def yakunla(session: AsyncSession, user: User, urinish: TopicAttempt, *,
                  holat: str = URINISH_TUGADI) -> Natija:
    """Urinishni YOPADI va mavzu holatini bir marta yangilaydi.

    Idempotent: yopilgan urinish uchun saqlangan natija qaytadi va
    `consecutive_fails`, mastery, takror, hodisa — hech biri ikkinchi
    marta qo'zg'almaydi.
    """
    if _terminalmi(urinish):
        return natijasi(urinish)

    natija = baholash(
        kind=urinish.kind, terminal=_TERMINAL.get(holat, "INVALIDATED"),
        intended=int(urinish.intended or 0), planned=int(urinish.planned or 0),
        answered=int(urinish.answered or 0),
        independent=int(urinish.independent or 0),
        correct=int(urinish.correct or 0),
    )

    urinish.holat = holat
    urinish.finished_at = datetime.utcnow()
    urinish.score = natija.score
    urinish.hisobli = natija.countable
    urinish.passed = natija.passed
    await session.flush()

    if natija.countable and urinish.topic_id:
        await _mavzuni_yangila(session, user, urinish, natija)

    return natija


async def _mavzuni_yangila(session: AsyncSession, user: User,
                           urinish: TopicAttempt, natija: Natija) -> None:
    """Mavzu holati — FAQAT hisobli urinishdan.

    Mashq (`/test`, xatolar, takror) mavzuni na yopadi, na yiqitadi.
    """
    from bot.services.oquv import adaptiv

    try:
        await adaptiv.mavzuni_yakunla(
            session, user, int(urinish.topic_id), urinish=urinish)
    except TypeError:
        # Eski imzo (urinishsiz) — hisobotda qayd etiladi, oqim buzilmaydi.
        await adaptiv.mavzuni_yakunla(session, user, int(urinish.topic_id))
    except Exception:
        log.exception("mavzu holati yangilanmadi (urinish=%s)", urinish.id)


async def eskirgan_urinishlarni_yop(session: AsyncSession, user: User,
                                    subject_id: Optional[int] = None) -> int:
    """Yarim qolgan urinishlarni yopadi. Hisobli EMAS — mastery bermaydi."""
    natija = await session.execute(
        update(TopicAttempt)
        .where(TopicAttempt.user_id == user.id,
               TopicAttempt.holat == URINISH_OCHIQ,
               *( [TopicAttempt.subject_id == int(subject_id)] if subject_id else []))
        .values(holat=URINISH_TASHLANDI, finished_at=datetime.utcnow()))
    return int(natija.rowcount or 0)


async def savol_biriktir(session: AsyncSession, urinish: TopicAttempt,
                         test_id: int) -> None:
    """Ochiq siklga (`/test`) savolni rejaga QO'SHADI.

    `/test` rejani oldindan tuzmaydi — savol birma-bir tanlanadi.
    Rejaga qo'shilmasa javob «begona» deb rad etilardi (reviewer
    topgan `/test` xatosi). Ro'yxat qayta biriktiriladi: JSON ustuni
    joyida o'zgartirilsa SQLAlchemy uni ko'rmaydi.
    """
    reja = [int(t) for t in (urinish.test_ids_json or [])]
    if int(test_id) not in reja:
        reja.append(int(test_id))
        urinish.test_ids_json = reja
        urinish.planned = len(reja)
        await session.flush()


async def ochiq_yoki_yangi(session: AsyncSession, user: User, *, kind: str,
                           subject_id: int, manba: str = "bot") -> TopicAttempt:
    """Shu turdagi ochiq urinish bo'lsa QAYTA ISHLATILADI.

    `/test` uzluksiz sikl: har savolga yangi urinish ochilsa idempotentlik
    va eskirgan javob tekshiruvi ma'nosini yo'qotardi.
    """
    mavjud = (await session.execute(
        select(TopicAttempt).where(
            TopicAttempt.user_id == user.id,
            TopicAttempt.subject_id == int(subject_id),
            TopicAttempt.kind == kind,
            TopicAttempt.holat == URINISH_OCHIQ)
        .order_by(TopicAttempt.started_at.desc()).limit(1))).scalar_one_or_none()
    if mavjud is not None:
        return mavjud
    return await boshla(session, user, kind=kind, subject_id=subject_id,
                        test_ids=[], intended=0, manba=manba)
