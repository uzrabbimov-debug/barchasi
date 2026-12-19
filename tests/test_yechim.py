# -*- coding: utf-8 -*-
"""Yechim: avval bazadan, AI faqat kerak bo'lganda va natijasi keshlanadi.

Nega tekshiriladi. Har «Yechim» bosilganda AI ga murojaat qilish uchta
narsani buzadi: pul ketadi, javob sekin keladi va bir xil savolga har
gal boshqacha yechim chiqadi. Shuning uchun bazadagi yaroqli tushuntirish
har doim ustun, AI natijasi esa darhol bazaga yoziladi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Test, Topic
from bot.services import yechim as yx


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


async def _savol(session, tushuntirish: str) -> Test:
    session.add(Topic(id=1, code="t1", name_uz_lat="Mavzu", name_uz_cyr="Mavzu",
                      order=1, subject_id=1))
    test = Test(id=1, topic_id=1, question_text="2+2=?",
                options=[{"id": "A", "text": "4"}, {"id": "B", "text": "5"}],
                correct_option_id="A", explanation=tushuntirish,
                is_published=True)
    session.add(test)
    await session.commit()
    return test


TOLIQ = ("Ikkala sonni qo'shamiz: 2 + 2 = 4. Demak to'g'ri javob A "
         "variantida turibdi.")


@aio
async def test_bazadagi_yechim_ishlatiladi():
    async with muhit() as s:
        test = await _savol(s, TOLIQ)
        natija = await yx.yechim_ol(s, test)
        assert natija.manba == "baza"
        assert natija.matn == TOLIQ


@aio
async def test_qisqa_tushuntirish_yechim_hisoblanmaydi():
    """«Javob: A» — bu yechim emas, AI ga murojaat qilinadi."""
    async with muhit() as s:
        test = await _savol(s, "Javob: A")
        assert yx._yaroqli(test.explanation) is False


@aio
async def test_shablon_matn_rad_etiladi():
    async with muhit() as s:
        await _savol(s, "Tushuntirish keyinroq qo'shiladi.")
        assert yx._yaroqli("Tushuntirish keyinroq qo'shiladi.") is False


@asynccontextmanager
async def soxta_ai(mavjud: bool, matn: str = ""):
    """`bot.services.ai` ni vaqtincha almashtiradi va qaytarib qo'yadi.

    `sys.modules` ni almashtirish yetarli emas: `from bot.services import ai`
    paket ATRIBUTINI o'qiydi. Tiklash ham shart — aks holda keyingi
    testlar soxta modul bilan ishlaydi.
    """
    import bot.services as paket

    chaqiruv = {"soni": 0}

    class Soxta:
        @staticmethod
        def is_available():
            return mavjud

        @staticmethod
        async def chat_tutor(sorov):
            chaqiruv["soni"] += 1
            return {"text": matn}

    asli = getattr(paket, "ai", None)
    paket.ai = Soxta
    try:
        yield chaqiruv
    finally:
        if asli is not None:
            paket.ai = asli


@aio
async def test_ai_yechimi_bazaga_saqlanadi():
    """AI bir marta chaqiriladi, natija keshlanadi."""
    javob = "Ikkala sonni qo'shamiz, 2+2=4 bo'ladi. Demak javob A variantida."
    async with muhit() as s:
        test = await _savol(s, "Javob: A")
        async with soxta_ai(True, javob) as chaqiruv:
            birinchi = await yx.yechim_ol(s, test)
            assert birinchi.manba == "ai"
            assert chaqiruv["soni"] == 1

            ikkinchi = await yx.yechim_ol(s, test)     # endi bazadan
            assert ikkinchi.manba == "baza"
            assert ikkinchi.matn == birinchi.matn
            assert chaqiruv["soni"] == 1


@aio
async def test_ai_yoq_bolsa_bor_narsa_beriladi():
    """Model ishlamasa ham o'quvchi bo'sh ekran ko'rmasin."""
    async with muhit() as s:
        test = await _savol(s, "Javob: A")
        async with soxta_ai(False):
            natija = await yx.yechim_ol(s, test)
        assert natija.matn == "Javob: A"
        assert natija.bormi
