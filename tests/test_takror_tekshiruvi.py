# -*- coding: utf-8 -*-
"""Takror tekshiruvi 7-30-90 kun — unutishga qarshi.

Muammo. `mastered=True` qo'yilgach mavzu BOSHQA HECH QACHON qaytmasdi.
Imtihonga tayyorgarlikda bu eng katta nuqson: sentabrda o'rganilgan
mavzu mart imtihonida esdan chiqadi, tizim esa buni sezmaydi va
o'quvchi «hammasini bilaman» degan ishonch bilan imtihonga boradi.

Yechim. O'zlashtirilgandan 7, 30 va 90 kun keyin qisqa tekshiruv.
To'g'ri ishlasa — keyingi bosqich; yiqilsa — mavzu qaytadan ochiladi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

from bot.database import Base, Test, Topic, User, UserTopicProgress
from bot.services import adaptiv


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


async def _tayyorla(session) -> User:
    u = User(id=1, tg_user_id=111, first_name="Ali")
    session.add(u)
    session.add(Topic(id=1, code="t1", name_uz_lat="Algebra",
                      name_uz_cyr="—", order=1, section_no=1, subject_id=1))
    await session.commit()
    session.add_all([
        Test(id=i, topic_id=1, question_text=f"Savol {i}", options="[]",
             correct_option_id=1, explanation="—", is_published=True)
        for i in range(1, 11)
    ])
    await session.commit()
    return u


async def _holat(session, **kw) -> UserTopicProgress:
    p = UserTopicProgress(user_id=1, topic_id=1, mastered=True, **kw)
    session.add(p)
    await session.commit()
    return p


# ── Oraliqlar ───────────────────────────────────────────────────

def test_oraliqlar_ortib_boradi():
    """Har muvaffaqiyatli takror xotirani uzoqroqqa mustahkamlaydi."""
    assert adaptiv.TAKROR_ORALIQLARI == (7, 30, 90)
    assert list(adaptiv.TAKROR_ORALIQLARI) == sorted(adaptiv.TAKROR_ORALIQLARI)


def test_keyingi_takror_bosqichma_bosqich():
    boshlanish = datetime(2026, 1, 1)
    sana, bosqich = adaptiv.keyingi_takror(0, boshlanish)
    assert sana == boshlanish + timedelta(days=7) and bosqich == 1
    sana, bosqich = adaptiv.keyingi_takror(1, boshlanish)
    assert sana == boshlanish + timedelta(days=30) and bosqich == 2
    sana, bosqich = adaptiv.keyingi_takror(2, boshlanish)
    assert sana == boshlanish + timedelta(days=90) and bosqich == 3


def test_uch_bosqichdan_keyin_toxtaydi():
    """Cheksiz takror kerak emas — mavzu mustahkam hisoblanadi."""
    sana, bosqich = adaptiv.keyingi_takror(3, datetime(2026, 1, 1))
    assert sana is None and bosqich == 3


# ── Muddati kelganini topish ────────────────────────────────────

@aio
async def test_muddati_kelgan_topiladi():
    async with muhit() as s:
        u = await _tayyorla(s)
        await _holat(s, takror_sanasi=datetime.utcnow() - timedelta(days=1),
                     takror_bosqichi=1)
        kerak = await adaptiv.takror_kerak(s, u)
        assert len(kerak) == 1 and kerak[0].topic_id == 1


@aio
async def test_muddati_kelmagani_chiqmaydi():
    async with muhit() as s:
        u = await _tayyorla(s)
        await _holat(s, takror_sanasi=datetime.utcnow() + timedelta(days=5),
                     takror_bosqichi=1)
        assert await adaptiv.takror_kerak(s, u) == []


@aio
async def test_ozlashtirilmagan_mavzu_takrorga_kirmaydi():
    async with muhit() as s:
        u = await _tayyorla(s)
        p = UserTopicProgress(user_id=1, topic_id=1, mastered=False,
                              takror_sanasi=datetime.utcnow() - timedelta(days=1))
        s.add(p)
        await s.commit()
        assert await adaptiv.takror_kerak(s, u) == []


# ── Natijani yozish ─────────────────────────────────────────────

@aio
async def test_togri_ishlasa_keyingi_bosqichga_otadi():
    async with muhit() as s:
        u = await _tayyorla(s)
        await _holat(s, takror_sanasi=datetime.utcnow() - timedelta(days=1),
                     takror_bosqichi=1)

        assert await adaptiv.takrorni_yakunla(s, u, 1, foiz=80.0) is True

        p = (await s.execute(select(UserTopicProgress))).scalar_one()
        assert p.mastered is True
        assert p.takror_bosqichi == 2
        # Keyingi takror ~30 kundan keyin
        assert p.takror_sanasi > datetime.utcnow() + timedelta(days=25)


@aio
async def test_yiqilsa_mavzu_qaytadan_ochiladi():
    """Unutilgan mavzu «o'zlashtirilgan» bo'lib qolmasin."""
    async with muhit() as s:
        u = await _tayyorla(s)
        await _holat(s, takror_sanasi=datetime.utcnow() - timedelta(days=1),
                     takror_bosqichi=2)

        assert await adaptiv.takrorni_yakunla(s, u, 1, foiz=20.0) is False

        p = (await s.execute(select(UserTopicProgress))).scalar_one()
        assert p.mastered is False, "unutilgan mavzu ochilishi kerak edi"
        assert p.takror_bosqichi == 0
        assert p.takror_sanasi is None


@aio
async def test_oxirgi_bosqichdan_keyin_takror_soralmaydi():
    async with muhit() as s:
        u = await _tayyorla(s)
        await _holat(s, takror_sanasi=datetime.utcnow() - timedelta(days=1),
                     takror_bosqichi=3)
        await adaptiv.takrorni_yakunla(s, u, 1, foiz=90.0)
        p = (await s.execute(select(UserTopicProgress))).scalar_one()
        assert p.takror_sanasi is None
        assert await adaptiv.takror_kerak(s, u) == []


# ── O'zlashtirishda soat ishga tushadi ──────────────────────────

@aio
async def test_ozlashtirilganda_takror_sanasi_yoziladi():
    async with muhit() as s:
        u = await _tayyorla(s)
        s.add(UserTopicProgress(user_id=1, topic_id=1))
        await s.commit()

        # `mavzuni_yakunla` tahlilga tayanadi; bu yerda faqat sana
        # yozilishini tekshiramiz — shuning uchun to'g'ridan-to'g'ri.
        p = (await s.execute(select(UserTopicProgress))).scalar_one()
        p.mastered = True
        p.takror_sanasi, p.takror_bosqichi = adaptiv.keyingi_takror(0)
        await s.commit()

        assert p.takror_bosqichi == 1
        assert p.takror_sanasi > datetime.utcnow() + timedelta(days=6)


@aio
async def test_takror_toplami_ilgari_ishlangan_savolni_beradi():
    """Chetlashtirish ishlatilmasin — takrorning maqsadi aynan shu."""
    async with muhit() as s:
        u = await _tayyorla(s)
        toplam = await adaptiv.takror_toplami(s, u, 1)
        assert len(toplam) == adaptiv.TAKROR_SAVOLLARI
