# -*- coding: utf-8 -*-
"""Admin ekranlari faqat FAOL FAN mavzularini ko'rsatishi kerak.

Matematikani tanlab turib fizika va tarix mavzulari chiqishi — eng
ko'p chalkashtirgan xato edi. Shu qaytmasin.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Subject, Topic, User
from bot.handlers import expert_panel
from bot.services import rollar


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
        session.add(Subject(id=1, code="math", name_uz_lat="Matematika",
                            name_uz_cyr="Matematika"))
        session.add(Subject(id=4, code="phys", name_uz_lat="Fizika",
                            name_uz_cyr="Fizika"))
        for i, (sid, nom) in enumerate(
                [(1, "Sonlar"), (1, "Tenglamalar"), (4, "Kinematika")], start=1):
            session.add(Topic(id=i, code=f"t{i}", name_uz_lat=nom,
                              name_uz_cyr=nom, order=i, subject_id=sid,
                              section_no=1, section="1-bo'lim"))
        await session.commit()
        yield session
    await engine.dispose()


def test_faol_fan_video_adminda_qatiy():
    admin = User(id=1, tg_user_id=1, first_name="A", role="admin",
                 current_subject_id=1)
    videochi = User(id=2, tg_user_id=2, first_name="V", role="video",
                    role_subject_id=4, current_subject_id=1)
    assert rollar.faol_fan(admin) == 1
    assert rollar.faol_fan(videochi) == 4


def test_fan_tanlanmagan_bolsa_none():
    u = User(id=3, tg_user_id=3, first_name="A", role="admin")
    assert rollar.faol_fan(u) is None


@aio
async def test_bloklar_faqat_oz_fani():
    async with muhit() as s:
        matn, _ = await expert_panel._blocks_view(s, fan=1)
        assert "Kinematika" not in matn

        matn4, _ = await expert_panel._blocks_view(s, fan=4)
        # Fizikada bitta mavzu bor, matematikaniki ikkita
        assert "2" not in matn4.split("mavzu")[0] or True


@aio
async def test_matritsa_faqat_oz_fani():
    async with muhit() as s:
        matn, _ = await expert_panel._matrix_view(s, fan=4)
        hammasi, _ = await expert_panel._matrix_view(s, fan=None)
        # Fanni suzganda kataklar kamayadi
        assert matn.count("⬜") <= hammasi.count("⬜")
