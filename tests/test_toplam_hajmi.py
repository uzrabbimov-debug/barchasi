# -*- coding: utf-8 -*-
"""To'plam hajmi mavzu kattaligiga moslashadi.

Ilgari har mavzuga qat'iy 30 ta savol berilardi. Lekin mavzular teng
emas: 2 qismli mavzuda 30 savol bir qismdan 15 tadan bo'ladi (o'quvchi
zerikadi, savollar takrorlanadi), 33 qismli mavzuda esa bir qismdan
1 tadan — qaysi qismda qoqilgani statistik ko'rinmaydi.

Endi hajm qism-mavzular soniga qarab hisoblanadi va chegaralar ichida
ushlanadi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

from bot.database import Base, MethodType, Subtopic, Test, Topic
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


async def _mavzu(session, topic_id: int, qism_soni: int):
    session.add(Topic(id=topic_id, code=f"t{topic_id}",
                      name_uz_lat=f"Mavzu {topic_id}",
                      name_uz_cyr="—", order=topic_id, subject_id=1))
    for i in range(qism_soni):
        session.add(Subtopic(id=topic_id * 1000 + i, topic_id=topic_id,
                             name=f"Qism {i}", order=i))
    await session.commit()


@aio
async def test_kichik_mavzuga_kam_savol():
    """2 qismli mavzuga 30 ta savol ortiqcha."""
    async with muhit() as s:
        await _mavzu(s, 1, qism_soni=2)
        hajm = await adaptiv.toplam_hajmi(s, 1)
        assert hajm == adaptiv.HAJM_ENG_KAM
        assert hajm < 30


@aio
async def test_orta_mavzu_qism_soniga_proporsional():
    """5 qism × 3 = 15 savol."""
    async with muhit() as s:
        await _mavzu(s, 2, qism_soni=5)
        assert await adaptiv.toplam_hajmi(s, 2) == 5 * adaptiv.QISM_ULUSHI


@aio
async def test_katta_mavzu_chegaradan_oshmaydi():
    """33 qismli mavzu ham bir o'tirishda charchatmasin."""
    async with muhit() as s:
        await _mavzu(s, 3, qism_soni=33)
        assert await adaptiv.toplam_hajmi(s, 3) == adaptiv.HAJM_ENG_KOP


@aio
async def test_qismsiz_mavzuda_eski_qiymat():
    """Qism-mavzusi yo'q mavzu (eski import) o'zgarishsiz qoladi."""
    async with muhit() as s:
        await _mavzu(s, 4, qism_soni=0)
        assert await adaptiv.toplam_hajmi(s, 4, zaxira=30) == 30


@aio
async def test_hajm_har_doim_chegara_ichida():
    async with muhit() as s:
        for i, qism in enumerate((1, 2, 3, 7, 12, 20, 50, 100), start=10):
            await _mavzu(s, i, qism_soni=qism)
            hajm = await adaptiv.toplam_hajmi(s, i)
            assert adaptiv.HAJM_ENG_KAM <= hajm <= adaptiv.HAJM_ENG_KOP, (
                f"{qism} qism → {hajm} savol (chegaradan tashqarida)")


# ── Bo'sh qism-mavzular ro'yxatga kirmaydi ──────────────────────
#
# Taksonomiya savol bankasidan oldinda: tarixda 426 qism-mavzu
# qurilgan, savoli borlari esa atigi 51 ta (02.09.2026 o'lchovi).
# To'liq ro'yxat o'quvchini aldaydi — u qismni ochadi va «savol yo'q»
# devoriga uriladi.


async def _mavzu_qismlar(session):
    """Bitta mavzu, ikkita qism: birida savol bor, ikkinchisida yo'q."""
    session.add(Topic(id=1, code="t1", name_uz_lat="Tarix mavzusi",
                      name_uz_cyr="—", order=1, section_no=1, subject_id=5))
    session.add_all([
        Subtopic(id=1, topic_id=1, name="Savolli qism", order=1),
        Subtopic(id=2, topic_id=1, name="Bo'sh qism", order=2),
    ])
    session.add_all([
        MethodType(id=1, subtopic_id=1, topic_id=1, name="Usul A"),
        MethodType(id=2, subtopic_id=2, topic_id=1, name="Usul B"),
    ])
    await session.commit()
    session.add(Test(id=1, topic_id=1, method_type_id=1,
                     question_text="Savol", options="[]",
                     correct_option_id=1, explanation="—",
                     is_published=True))
    await session.commit()


@aio
async def test_bosh_qism_oquvchiga_korsatilmaydi():
    async with muhit() as s:
        await _mavzu_qismlar(s)
        qismlar = await adaptiv.qismlar_royxati(s, 1)
        assert [q.name for q in qismlar] == ["Savolli qism"]


@aio
async def test_xodimga_toliq_royxat_korinadi():
    """Mutaxassis aynan BO'SH joyni ko'rishi kerak."""
    async with muhit() as s:
        await _mavzu_qismlar(s)
        qismlar = await adaptiv.qismlar_royxati(s, 1, faqat_savolli=False)
        assert len(qismlar) == 2


@aio
async def test_nashr_qilinmagan_savol_hisobga_olinmaydi():
    """Qoralama savol qismni «tayyor» qilib ko'rsatmasin."""
    async with muhit() as s:
        await _mavzu_qismlar(s)
        test = (await s.execute(
            select(Test).where(Test.id == 1))).scalar_one()
        test.is_published = False
        await s.commit()
        assert await adaptiv.qismlar_royxati(s, 1) == []
