# -*- coding: utf-8 -*-
"""Ikki marta yiqilgan o'quvchi asos mavzuga qaytariladi.

Muammo. 80% darvozadan o'ta olmagan o'quvchi o'sha mavzuda aylanaverardi:
«qayta ishlash» va «zaif joylardan» tugmalari uni AYNAN o'sha joyga
qaytarardi. Chiqish yo'li yo'q edi — u yiqilaverib, oxiri tashlab
ketardi.

Yechim. Ikki marta ketma-ket yiqilganda bir qadam ORQAGA taklif
qilinadi: sabab ko'pincha shu mavzuda emas, undan oldingi asosda.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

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


async def _zanjir(session, savolli=(1, 2, 3)):
    """Uchta ketma-ket mavzu; `savolli` dagi mavzularda savol bor."""
    session.add(User(id=1, tg_user_id=111, first_name="Ali"))
    for i in (1, 2, 3):
        session.add(Topic(id=i, code=f"t{i}", name_uz_lat=f"Mavzu {i}",
                          name_uz_cyr="—", order=i, section_no=1,
                          subject_id=1))
    await session.commit()
    for i in savolli:
        session.add(Test(id=100 + i, topic_id=i, question_text=f"Savol {i}",
                         options="[]", correct_option_id=1,
                         explanation="—", is_published=True))
    await session.commit()
    return (await session.execute(
        __import__("sqlalchemy").select(User).where(User.id == 1))
    ).scalar_one()


@aio
async def test_bir_qadam_orqaga_qaytaradi():
    async with muhit() as s:
        u = await _zanjir(s)
        asos = await adaptiv.asos_mavzu(s, u, topic_id=3)
        assert asos is not None and asos.id == 2, "oldingi mavzu topilmadi"


@aio
async def test_birinchi_mavzudan_orqaga_yol_yoq():
    """Fanning birinchi mavzusida qaytadigan joy yo'q."""
    async with muhit() as s:
        u = await _zanjir(s)
        assert await adaptiv.asos_mavzu(s, u, topic_id=1) is None


@aio
async def test_ozlashtirilgan_mavzuga_qaytarilmaydi():
    """U yerda o'rganadigan narsa qolmagan."""
    async with muhit() as s:
        u = await _zanjir(s)
        s.add(UserTopicProgress(user_id=u.id, topic_id=2, mastered=True))
        await s.commit()
        assert await adaptiv.asos_mavzu(s, u, topic_id=3) is None


@aio
async def test_savolsiz_mavzuga_qaytarilmaydi():
    """Bo'sh mavzuga qaytarish o'quvchini devorga urib qo'yadi."""
    async with muhit() as s:
        u = await _zanjir(s, savolli=(1, 3))   # 2-mavzuda savol yo'q
        asos = await adaptiv.asos_mavzu(s, u, topic_id=3)
        assert asos is not None and asos.id == 1, (
            "savolsiz mavzu o'tkazib yuborilishi kerak edi")


def test_taklif_faqat_bir_marta_chiqadi():
    """Chegara `==` bilan tekshirilsin, `>=` bilan emas.

    `>=` bo'lsa har keyingi yiqilishda ham orqaga qaytarib turadi va
    o'quvchi oldinga umuman siljimaydi.
    """
    import ast
    import pathlib

    manba = (pathlib.Path(__file__).resolve().parents[1]
             / "bot" / "handlers" / "journey.py").read_text(encoding="utf-8")
    for tugun in ast.walk(ast.parse(manba)):
        if (isinstance(tugun, (ast.FunctionDef, ast.AsyncFunctionDef))
                and tugun.name == "_finish"):
            kod = ast.unparse(tugun)
            assert "adaptiv.asos_mavzu" in kod
            assert "== settings.MENTOR_FAIL_THRESHOLD" in kod
            return
    raise AssertionError("_finish topilmadi")
