# -*- coding: utf-8 -*-
"""Sessiya bitta savol bilan tugab qolmasin.

Foydalanuvchi xabari (03.09.2026): «bepulda 1 test, keyin boshqa test
chiqmayapti» va skrinshot — bitta savoldan keyin darrov «Natijani
ko'rish».

Savol tanlashda bir necha suzgich bor: o'zlashtirilgan qismlar
tushadi, yaqinda to'g'ri ishlangan savol chetlashtiriladi, qismga
kvota bo'linadi. Ularning birortasi kutilmagan holatda deyarli
hammasini kesib tashlasa, o'quvchi bitta savolli «sessiya» oladi.

Shuning uchun tanlash natijasidan QAT'I NAZAR, mavzuda savol yetarli
bo'lsa, to'plam eng kam chegaragacha to'ldiriladi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

from bot.database import Base, Test, Topic, User
from bot.handlers.journey import SESSIYA_ENG_KAM, _kamida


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
    maker = async_sessionmaker(engine, expire_on_commit=False,
                               class_=AsyncSession)
    async with maker() as session:
        yield session
    await engine.dispose()


async def _mavzu(session, savol_soni: int) -> User:
    u = User(id=1, tg_user_id=111, first_name="Ali", role="premium",
             premium_until=datetime.utcnow() + timedelta(days=30))
    session.add(u)
    session.add(Topic(id=1, code="t1", name_uz_lat="Algebra",
                      name_uz_cyr="—", order=1, section_no=1, subject_id=1))
    await session.commit()
    session.add_all([
        Test(id=i, topic_id=1, question_text=f"Savol {i}", options="[]",
             correct_option_id=1, explanation="—", is_published=True,
             is_premium_only=False)
        for i in range(1, savol_soni + 1)
    ])
    await session.commit()
    return u


@aio
async def test_bitta_savol_toldiriladi():
    """Aynan xabar qilingan holat: dvigatel 1 ta savol qaytardi."""
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=50)
        birinchi = [(await s.get(Test, 1))]
        toldirilgan = await _kamida(s, u, 1, birinchi, n=30)
        assert len(toldirilgan) >= SESSIYA_ENG_KAM, (
            f"{len(toldirilgan)} ta savol — o'quvchi darrov «Natijani "
            f"ko'rish» ga uriladi")


@aio
async def test_bosh_toplam_ham_toldiriladi():
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=50)
        assert len(await _kamida(s, u, 1, [], n=30)) >= SESSIYA_ENG_KAM


@aio
async def test_yetarli_toplam_tegilmaydi():
    """Dvigatel yaxshi ishlagan bo'lsa, aralashilmaydi."""
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=50)
        toplam = [await s.get(Test, i) for i in range(1, 21)]
        assert len(await _kamida(s, u, 1, toplam, n=30)) == 20


@aio
async def test_mavzuda_savol_kam_bolsa_borini_beradi():
    """3 savolli mavzuda 5 ta talab qilib bo'lmaydi — bori beriladi."""
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=3)
        toplam = await _kamida(s, u, 1, [], n=30)
        assert len(toplam) == 3


@aio
async def test_takror_savol_qoshilmaydi():
    """To'ldirish allaqachon tanlangan savolni ikkinchi marta qo'ymasin."""
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=50)
        bor = [await s.get(Test, i) for i in (1, 2)]
        toldirilgan = await _kamida(s, u, 1, bor, n=30)
        idlar = [t.id for t in toldirilgan]
        assert len(idlar) == len(set(idlar)), "takroriy savol qo'shildi"


@aio
async def test_kichik_sorovda_chegara_oshirilmaydi():
    """`n` kichik bo'lsa (masalan bepulda 3 ta qoldi) — undan oshmaydi."""
    async with muhit() as s:
        u = await _mavzu(s, savol_soni=50)
        assert len(await _kamida(s, u, 1, [], n=3)) == 3
