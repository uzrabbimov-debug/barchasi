# -*- coding: utf-8 -*-
"""Sinov (daraja aniqlash) testi qoidalari.

Talab: savollar bazadan olinsin, «Bilmadim» tugmasi bo'lsin va tavakkal
belgilashga undamasin. Sabab oddiy: sinovning maqsadi — o'quvchi qaysi
mavzuni bilmasligini ANIQ topish. Tasodifan to'g'ri tushgan javob yoki
o'sha zahoti AI to'qigan savol shu maqsadni buzadi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Test, Topic, User
from bot.handlers import placement


def aio(fn):
    @functools.wraps(fn)
    def wrapper():
        asyncio.run(fn())
    return wrapper


@asynccontextmanager
async def muhit():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with maker() as session:
        yield session
    await engine.dispose()


async def _fan(session, mavzu_soni: int = 5, savolli: int = 3) -> User:
    """Mavzular; faqat birinchi `savolli` tasida savol bor."""
    user = User(id=1, tg_user_id=1, first_name="Ali", current_subject_id=1)
    session.add(user)
    for m in range(1, mavzu_soni + 1):
        session.add(Topic(id=m, code=f"t{m}", name_uz_lat=f"Mavzu {m}",
                          name_uz_cyr=f"Mavzu {m}", order=m, subject_id=1,
                          section_no=1))
    await session.commit()
    for m in range(1, savolli + 1):
        session.add(Test(id=m, topic_id=m, question_text=f"Savol {m}",
                         options=[{"id": "A", "text": "1"},
                                  {"id": "B", "text": "2"},
                                  {"id": "C", "text": "3"},
                                  {"id": "D", "text": "4"}],
                         correct_option_id="A", explanation="Yechim",
                         is_published=True, is_premium_only=False))
    await session.commit()
    return user


@aio
async def test_savollar_faqat_bazadan():
    """Savoli yo'q mavzu o'tkazib yuboriladi — AI savol to'qimaydi."""
    async with muhit() as s:
        user = await _fan(s, mavzu_soni=5, savolli=3)
        testlar = await placement._pick_placement_tests(s, user)

        assert len(testlar) == 3                  # 5 emas: ikkitasida savol yo'q
        assert all(t.id for t in testlar)         # hammasi bazadagi yozuv
        assert {t.topic_id for t in testlar} == {1, 2, 3}


@aio
async def test_ai_generator_olib_tashlangan():
    """Modul endi AI ga umuman murojaat qilmaydi."""
    manba = placement.__file__
    matn = open(manba, encoding="utf-8").read()
    assert "_ai_generate_for_topics" not in matn
    assert "generate_test" not in matn


def test_bilmadim_tugmasi_bor():
    """Tugma matni «Bilmadim» — «Bilmayman» yoki «Tushunmadim» emas."""
    matn = open(placement.__file__, encoding="utf-8").read()
    assert '"🤷 Bilmadim"' in matn
    assert "Bilmayman" not in matn


def test_tavakkalga_qarshi_korsatma_bor():
    matn = open(placement.__file__, encoding="utf-8").read()
    assert "tavakkal qilmang" in matn.lower()


def test_bilmadim_javob_sifatida_yozilmaydi():
    """«Bilmadim» bosilganda `record_attempt` chaqirilmaydi.

    Bu muhim: aks holda tan olingan bilmaslik statistikada «noto'g'ri
    javob» bo'lib qolardi va usul kesimini buzardi.
    """
    matn = open(placement.__file__, encoding="utf-8").read()
    bolak = matn[matn.index('if sel == "_skip":'):]
    bolak = bolak[:bolak.index("else:")]
    assert "record_attempt" not in bolak
    assert "plc_bilmadim" in bolak
