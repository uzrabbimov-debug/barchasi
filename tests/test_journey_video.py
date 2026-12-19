"""Micro video tanlash — savolga MOS video berilishini kafolatlaydi.

Regressiya: ilgari video faqat `topic_id` bo'yicha tanlanardi, shuning uchun bir usulga
yuklangan video o'sha mavzudagi istalgan savolda chiqib ketardi.
"""
from __future__ import annotations

import asyncio

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from bot.database import Base, Lesson, Topic
from bot.database import Test as QuestionRow  # nomi "Test" — pytest uni collect qilmasligi uchun
from bot.handlers.journey import _get_micro_lesson


def _run(coro):
    return asyncio.run(coro)


async def _make_session(tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'jrn.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return engine, async_sessionmaker(engine, expire_on_commit=False)


def _test(topic_id=1, method_type_id=None, **kw):
    return QuestionRow(
        topic_id=topic_id, method_type_id=method_type_id,
        question_text="?", options=[{"id": "A", "text": "1"}],
        correct_option_id="A", explanation="", **kw,
    )


def _lesson(topic_id=1, **kw):
    return Lesson(topic_id=topic_id, title="v", kind="micro", tg_file_id="f", **kw)


@pytest.fixture()
def db(tmp_path):
    engine, maker = _run(_make_session(tmp_path))
    yield maker
    _run(engine.dispose())


def _seed(maker, lessons, test):
    async def go():
        async with maker() as s:
            s.add(Topic(id=1, code="t1", name_uz_lat="Mavzu", name_uz_cyr="Мавзу", icon="🧮"))
            for l in lessons:
                s.add(l)
            s.add(test)
            await s.commit()
            return await _get_micro_lesson(s, test)
    return _run(go())


def test_boshqa_usul_videosi_berilmaydi(db):
    """Usul 7 ga yuklangan video, usul 9 savoliga BERILMASLIGI kerak."""
    got = _seed(db, [_lesson(id=10, method_type_id=7)], _test(id=1, method_type_id=9))
    assert got is None


def test_usul_nomalum_savolga_usul_videosi_berilmaydi(db):
    """Savolning usuli aniqlanmagan (NULL) — taxmin qilib video yuborilmaydi."""
    got = _seed(db, [_lesson(id=10, method_type_id=7)], _test(id=1, method_type_id=None))
    assert got is None


def test_mos_usul_videosi_topiladi(db):
    got = _seed(db, [_lesson(id=10, method_type_id=7)], _test(id=1, method_type_id=7))
    assert got is not None and got.id == 10


def test_savolga_biriktirilgan_video_ustun(db):
    """Aynan savolga bog'langan video, usul videosidan ustun turadi."""
    lessons = [_lesson(id=10, method_type_id=7), _lesson(id=11, test_id=1)]
    got = _seed(db, lessons, _test(id=1, method_type_id=7))
    assert got is not None and got.id == 11


def test_mavzu_darajasidagi_umumiy_video_ishlaydi(db):
    """Na usulga, na savolga bog'lanmagan video — zaxira sifatida beriladi."""
    got = _seed(db, [_lesson(id=10)], _test(id=1, method_type_id=9))
    assert got is not None and got.id == 10


def test_video_yoq(db):
    assert _seed(db, [], _test(id=1)) is None
