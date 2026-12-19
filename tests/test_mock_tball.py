# -*- coding: utf-8 -*-
"""T-ball guruh statistikasidan hisoblanishi — baza ustida.

Nega bu muhim. T-ball talabgorning boshqalarga nisbatan o'rnini
ko'rsatadi: o'rtacha natija ≈ 50, bir standart og'ish yuqorisi ≈ 60.
Guruh kichik bo'lganda μ va σ ishonchsiz, shuning uchun natija
«taxminiy» deb belgilanishi SHART — aks holda o'quvchi ikki kishilik
guruhdan chiqqan sonni sertifikat balli deb o'ylaydi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, User
from bot.mock_models import MockTest, MockTestItem
from bot.services import mock_engine as me
from bot.services import mock_store as store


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


async def _mock_yasa(session, savol: int = 10) -> MockTest:
    mock = MockTest(id=1, slug="m1", name="Mock 1", subject_id=1,
                    difficulty="sodda", total_ball=100.0,
                    question_count=savol, is_published=True)
    session.add(mock)
    await session.commit()
    session.add_all([
        MockTestItem(mock_id=mock.id, slot_no=i + 1, test_kind="Y-1",
                     ball="2,2", section="Algebra", answer_key="A")
        for i in range(savol)
    ])
    await session.commit()
    return mock


async def _topshir(session, mock, tg: int, togri: int):
    user = User(tg_user_id=tg, first_name=f"O'quvchi {tg}")
    session.add(user)
    await session.commit()

    urinish = await store.urinish_boshla(session, user, mock, "submit")
    for slot in range(1, togri + 1):
        await store.javob_yoz(session, urinish, slot, "", "A")
    for slot in range(togri + 1, mock.question_count + 1):
        await store.javob_yoz(session, urinish, slot, "", "B")   # xato
    urinish.total_seconds = 600
    await session.commit()
    return await store.natija(session, urinish, saqla=True), urinish


@aio
async def test_kichik_guruhda_natija_taxminiy():
    async with muhit() as s:
        mock = await _mock_yasa(s)
        n, urinish = await _topshir(s, mock, 1, 7)
        assert n.t_taxminiy is True
        assert n.guruh_soni == 1
        assert n.daraja == me.daraja(n.t_ball)


@aio
async def test_guruh_yetganda_t_ball_qayta_hisoblanadi():
    """15 ta urinishdan keyin T haqiqiy μ va σ dan olinadi."""
    async with muhit() as s:
        mock = await _mock_yasa(s)
        # Turli natijalar: 2 tadan 9 tagacha to'g'ri
        for i in range(store.me.GURUH_MIN):
            await _topshir(s, mock, 100 + i, 2 + i % 8)

        n, urinish = await _topshir(s, mock, 999, 9)
        assert n.t_taxminiy is False
        assert n.guruh_soni >= me.GURUH_MIN
        # Eng yaxshi natija — o'rtachadan yuqori
        assert n.t_ball > 50
        assert urinish.t_ball == n.t_ball
        assert urinish.t_guruh == n.guruh_soni


@aio
async def test_guruh_statistikasi_ortacha_va_ogish():
    async with muhit() as s:
        mock = await _mock_yasa(s)
        for i, togri in enumerate((3, 5, 7)):
            await _topshir(s, mock, 200 + i, togri)

        orta, ogish, soni = await store.guruh_statistikasi(s, mock.id)
        assert soni == 3
        assert ogish > 0
        # O'rtacha θ — uch bahoning o'rtasi
        assert -4.0 < orta < 4.0


@aio
async def test_bitta_urinishda_ogish_nol():
    """σ = 0 bo'lsa T hisoblanmaydi — taxminiy shkala qoladi."""
    async with muhit() as s:
        mock = await _mock_yasa(s)
        n, _ = await _topshir(s, mock, 1, 5)
        _orta, ogish, soni = await store.guruh_statistikasi(s, mock.id)
        assert soni == 1 and ogish == 0.0
        assert n.t_taxminiy is True
