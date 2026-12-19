# -*- coding: utf-8 -*-
"""Ketma-ket qulf — «keyingi mavzu ochiqmi» degan savolga YAGONA javob.

QOIDA (18.09.2026 yakuniy mahsulot qarori):

    matematika, fizika   mavzu tartib bilan ochiladi. Oldingi mavzu
                         80% bilan YOPILMAGUNCHA keyingisi ochilmaydi.
                         79% — ochilmaydi. 80% — ochiladi.
    tarix                qulf YO'Q (`fan_qoidasi.progressiya_qulfi`).

NIMA QULFNI OCHMAYDI (reviewer topgan teshik):

    · urinish BORLIGI — «bir marta ochgan edim» qulfni ochmaydi;
    · tugallanmagan yoki yiqilgan urinish;
    · mashq oqimlari (`/test`, xatolar ustida ishlash, takror, mock);
    · Mini App dan `topic_id` yuborish.

Faqat HISOBLI urinishdan chiqqan `user_topic_progress.mastered`
qulfni ochadi. Qaror shu modulda — handlerlarda takrorlanmaydi.

MAVJUD O'QUVCHILAR (grandfather). Qulf bugun joriy etilsa, ilgari
erkin yurgan o'quvchi ertaga o'z mavzusini yopiq ko'radi. Shuning
uchun MIGRATSIYA paytidagi holat SURATGA olinadi: `app_settings` ga
`progressiya_qulfi_boshlandi` (UTC ISO) yoziladi va shu vaqtdan
OLDIN urinish bo'lgan mavzu ochiq qoladi. Surat qotib qolgan —
keyin yozilgan urinish qulfni ocholmaydi (aks holda o'quvchi qulflangan
mavzuda bitta savol ishlab, uni abadiy ochib olardi).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import AppSetting, TestAttempt, Topic, User, UserTopicProgress

# `app_settings` kaliti — migratsiya yozadi, bu modul o'qiydi.
SURAT_KALITI = "progressiya_qulfi_boshlandi"


@dataclass(frozen=True)
class Qulf:
    """Bitta mavzuning holati."""

    ochiq: bool
    sabab: str = ""
    talab_topic_id: Optional[int] = None
    talab_nomi: str = ""


OCHIQ = Qulf(True)


async def _surat_vaqti(session: AsyncSession) -> Optional[datetime]:
    xom = (await session.execute(
        select(AppSetting.value).where(AppSetting.key == SURAT_KALITI))).scalar_one_or_none()
    if not xom:
        return None
    try:
        return datetime.fromisoformat(str(xom))
    except ValueError:
        return None


async def _grandfather(session: AsyncSession, user_id: int, topic_ids: list[int],
                       surat: Optional[datetime]) -> set[int]:
    """Qulfdan OLDIN tegilgan mavzular (bir so'rovda)."""
    if not surat or not topic_ids:
        return set()
    satrlar = (await session.execute(
        select(TestAttempt.topic_id).where(
            TestAttempt.user_id == user_id,
            TestAttempt.topic_id.in_(topic_ids),
            TestAttempt.attempted_at < surat).distinct())).scalars().all()
    return {int(t) for t in satrlar if t}


async def holat(session: AsyncSession, user: User, topic_id: int) -> Qulf:
    """Shu mavzu o'quvchiga ochiqmi."""
    topic = (await session.execute(
        select(Topic).where(Topic.id == int(topic_id)))).scalar_one_or_none()
    if topic is None:
        return OCHIQ

    from bot.services.oquv import fan_qoidasi

    qoida = await fan_qoidasi.ol_id(session, topic.subject_id)
    if not qoida.progressiya_qulfi:
        return OCHIQ

    # Shu fandagi OLDINGI mavzular (darslik tartibi).
    oldingilar = (await session.execute(
        select(Topic.id, Topic.name_uz_lat, Topic.order)
        .where(Topic.subject_id == topic.subject_id,
               Topic.order < (topic.order or 0))
        .order_by(Topic.order))).all()
    if not oldingilar:
        return OCHIQ

    idlar = [int(r[0]) for r in oldingilar]
    ozlashtirilgan = {
        int(t) for t in (await session.execute(
            select(UserTopicProgress.topic_id).where(
                UserTopicProgress.user_id == user.id,
                UserTopicProgress.topic_id.in_(idlar),
                UserTopicProgress.mastered.is_(True)))).scalars().all()}

    eski = await _grandfather(session, user.id, idlar + [int(topic_id)],
                              await _surat_vaqti(session))
    if int(topic_id) in eski:
        return Qulf(True, sabab="grandfather")

    for tid, nomi, _tartib in oldingilar:
        tid = int(tid)
        if tid in ozlashtirilgan or tid in eski:
            continue
        return Qulf(False, sabab="oldingi_mavzu",
                    talab_topic_id=tid, talab_nomi=str(nomi or ""))
    return OCHIQ


async def ochiqmi(session: AsyncSession, user: User, topic_id: Optional[int]) -> bool:
    """Qisqa shakl — `True` bo'lsa mavzuga kirish mumkin."""
    if not topic_id:
        return True
    return (await holat(session, user, int(topic_id))).ochiq


async def xarita(session: AsyncSession, user: User,
                 subject_id: int) -> dict[int, bool]:
    """Fan bo'yicha {topic_id: ochiqmi} — ro'yxat ekranlari uchun.

    Bitta so'rovlar to'plami: mavzular ro'yxatida har mavzu uchun
    alohida `holat()` chaqirish N+1 bo'lardi.
    """
    from bot.services.oquv import fan_qoidasi

    mavzular = (await session.execute(
        select(Topic.id, Topic.order).where(Topic.subject_id == int(subject_id))
        .order_by(Topic.order))).all()
    idlar = [int(r[0]) for r in mavzular]
    qoida = await fan_qoidasi.ol_id(session, subject_id)
    if not qoida.progressiya_qulfi:
        return {tid: True for tid in idlar}

    ozlashtirilgan = {
        int(t) for t in (await session.execute(
            select(UserTopicProgress.topic_id).where(
                UserTopicProgress.user_id == user.id,
                UserTopicProgress.topic_id.in_(idlar),
                UserTopicProgress.mastered.is_(True)))).scalars().all()}
    eski = await _grandfather(session, user.id, idlar, await _surat_vaqti(session))

    natija: dict[int, bool] = {}
    yopildi = False
    for tid, _tartib in mavzular:
        tid = int(tid)
        if yopildi and tid not in eski:
            natija[tid] = False
            continue
        natija[tid] = True
        if tid not in ozlashtirilgan and tid not in eski:
            # Shu mavzu hali yopilmagan — undan KEYINGILARI qulf.
            yopildi = True
    return natija
