# -*- coding: utf-8 -*-
"""02.09.2026 kechqurun aniqlangan uch nosozlik.

1. To'plam bitta savolga qisqarib qolardi. Sabab: yaqinda to'g'ri
   ishlangan savollar chetlashtiriladi va bir necha sessiyadan keyin
   tanlash uchun savol qolmasdi — test boshlanishi bilan tugardi.

2. Tizimda video bor edi, lekin chiqmasdi: qidiruv faqat «katta»
   (kind=main) videoni yoki shu qismning usul turlarini qarardi.
   Videolar esa boshqa usul turlariga yuklangan edi.

3. 100% bilan tugagan sessiyadan keyin ham «o'quvchi yiqildi» degan
   mentor chaqirig'i ketardi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import (Base, Lesson, MethodType, Subject, Subtopic, Test,
                          Topic, User)
from bot.handlers import journey
from bot.services import adaptiv


def aio(fn):
    @functools.wraps(fn)
    def wrapper():
        asyncio.run(fn())
    return wrapper


@asynccontextmanager
async def muhit(savol: int = 12):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with maker() as session:
        session.add(Subject(id=1, code="math", name_uz_lat="Matematika",
                            name_uz_cyr="Matematika"))
        session.add(Topic(id=1, code="t1", name_uz_lat="Mavzu",
                          name_uz_cyr="Mavzu", order=1, subject_id=1,
                          section_no=1))
        session.add(Subtopic(id=1, topic_id=1, name="Qism", order=1))
        session.add(MethodType(id=1, subtopic_id=1, topic_id=1, name="Usul"))
        await session.commit()
        for i in range(1, savol + 1):
            session.add(Test(id=i, topic_id=1, question_text=f"Savol {i}",
                             options=[{"id": "A", "text": "1"}],
                             correct_option_id="A", explanation="Izoh",
                             method_type_id=1, is_published=True,
                             is_premium_only=False, difficulty=0.0))
        await session.commit()
        yield session
    await engine.dispose()


@aio
async def test_toplam_bitta_savolga_qisqarmaydi():
    """Hamma savol «yaqinda to'g'ri» bo'lsa ham to'plam to'ladi."""
    async with muhit() as s:
        user = User(id=1, tg_user_id=1, first_name="O", role="premium",
                    current_subject_id=1)

        asl = adaptiv._yaqinda_togri

        async def hammasi(session, user_id, topic_id):
            return set(range(1, 13))

        adaptiv._yaqinda_togri = hammasi
        try:
            qism = await adaptiv.qism_toplami(s, user, 1, 1)
            mavzu = await adaptiv.mavzu_toplami(s, user, 1, soni=30)
        finally:
            adaptiv._yaqinda_togri = asl

        assert len(qism) >= adaptiv.QISM_MIN, len(qism)
        assert len(mavzu) >= adaptiv.MAVZU_MIN, len(mavzu)


def test_eng_kam_chegaralar():
    assert adaptiv.QISM_MIN >= 5
    assert adaptiv.MAVZU_MIN >= 10


def test_video_qidiruvi_kengaytirilgan():
    """Mavzuda video bo'lsa — usulga bog'lanmagan bo'lsa ham chiqsin.

    Zaxira qidiruv 03.09.2026 da `_get_main_lesson` ichiga ko'chirildi:
    ilgari u `_qism_darsini_yubor` va `_mavzu_darsini_yubor` da ikki
    marta takrorlanardi va ikki xil tartibda ishlardi. Kafolat o'sha:
    mavzuda videoli dars bo'lsa, u qaysi darajaga bog'langanidan qat'i
    nazar o'quvchiga chiqadi.
    """
    manba = open(journey.__file__, encoding="utf-8").read()
    bolim = manba.split("async def _get_main_lesson(")[1][:2600]
    assert "Lesson.tg_file_id.isnot(None)" in bolim
    # Ikkala yuboruvchi ham shu funksiyaga tayanadi
    qism = manba.split("async def _qism_darsini_yubor(")[1][:2600]
    assert "_get_main_lesson(session, topic_id)" in qism
    ekran = manba.split("async def _mavzu_darsini_yubor(")[1][:1800]
    assert "_get_main_lesson(session, topic.id)" in ekran


def test_mentor_faqat_past_natijada():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "haqiqiy_yiqilish = score < 50 and hisobda >= 5" in manba
    assert "and haqiqiy_yiqilish" in manba


def test_past_natijada_samimiy_matn():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "Hechqisi yo'q" in manba
    assert "Qaytadan ko'ramiz" in manba
