# -*- coding: utf-8 -*-
"""Resurs qaysi FANGA tegishli — faqat bazadan.

NEGA (PROMPT 2, 17.09.2026). Callback yoki API'da kelgan `subject_id`
ga ishonib bo'lmaydi: uni qo'lda yasash mumkin. Himoyalangan amal
oldidan resursning (mavzu, qism, usul, dars, test, mock) o'z fani shu
yerdan olinadi va vakolat/premium o'sha fan bilan tekshiriladi.

Resurs topilmasa `None` qaytadi — chaqiruvchi RAD etadi.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select


async def mavzu(session, topic_id) -> Optional[int]:
    from bot.database import Topic

    try:
        tid = int(topic_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(Topic.subject_id).where(Topic.id == tid))).scalar_one_or_none()


async def qism(session, subtopic_id) -> Optional[int]:
    from bot.database import Subtopic, Topic

    try:
        sid = int(subtopic_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(Topic.subject_id).join(Subtopic, Subtopic.topic_id == Topic.id)
        .where(Subtopic.id == sid))).scalar_one_or_none()


async def usul(session, method_type_id) -> Optional[int]:
    from bot.database import MethodType, Topic

    try:
        mid = int(method_type_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(Topic.subject_id).join(MethodType, MethodType.topic_id == Topic.id)
        .where(MethodType.id == mid))).scalar_one_or_none()


async def dars(session, lesson_id) -> Optional[int]:
    from bot.database import Lesson, Topic

    try:
        lid = int(lesson_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(Topic.subject_id).join(Lesson, Lesson.topic_id == Topic.id)
        .where(Lesson.id == lid))).scalar_one_or_none()


async def test(session, test_id) -> Optional[int]:
    from bot.database import Test, Topic

    try:
        tid = int(test_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(Topic.subject_id).join(Test, Test.topic_id == Topic.id)
        .where(Test.id == tid))).scalar_one_or_none()


async def mock(session, mock_id) -> Optional[int]:
    from bot.mock_models import MockTest

    try:
        mid = int(mock_id)
    except (TypeError, ValueError):
        return None
    return (await session.execute(
        select(MockTest.subject_id).where(MockTest.id == mid))).scalar_one_or_none()


_TURLAR = {
    "topic": mavzu, "mavzu": mavzu,
    "subtopic": qism, "qism": qism, "sub": qism,
    "method": usul, "usul": usul, "mt": usul,
    "lesson": dars, "dars": dars,
    "test": test,
    "mock": mock,
}


async def top(session, tur: str, oid) -> Optional[int]:
    """`tur` — yuqoridagi kalitlardan biri; noma'lum tur — None (RAD)."""
    fn = _TURLAR.get(tur)
    if fn is None:
        return None
    return await fn(session, oid)
