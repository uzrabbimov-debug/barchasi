# -*- coding: utf-8 -*-
"""Reyting jadvali va Rasch bahosi — baza ustida.

Tekshiriladigan qoidalar:
  • jadval ball bo'yicha, teng bo'lsa tezroq tugatgan yuqorida
  • har foydalanuvchidan faqat eng yaxshi urinish qatnashadi
  • Rasch bahosi yakunlashda saqlanadi va ko'proq to'g'ri javobda yuqori chiqadi

`pytest-asyncio` ishlatilmaydi (loyihada yo'q) — har test o'z hodisa
siklini `asyncio.run` bilan ochadi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, User
from bot.mock_models import MockTest, MockTestItem
from bot.services import mock_store as store


def aio(fn):
    """Async testni pytest tushunadigan sinxron funksiyaga aylantiradi."""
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


async def _mock_yasa(session, mock_id: int, ballar: list[str]) -> MockTest:
    mock = MockTest(id=mock_id, slug=f"m{mock_id}", name=f"Mock {mock_id}",
                    subject_id=1, difficulty="sodda", total_ball=100.0,
                    question_count=len(ballar), is_published=True)
    session.add(mock)
    await session.commit()
    session.add_all([
        MockTestItem(mock_id=mock.id, slot_no=i + 1, test_kind="Y-1", ball=b,
                     section="Algebra", answer_key="A")
        for i, b in enumerate(ballar)
    ])
    await session.commit()
    return mock


async def _user_yasa(session, tg: int, ism: str) -> User:
    u = User(tg_user_id=tg, first_name=ism)
    session.add(u)
    await session.commit()
    return u


async def _topshir(session, user, mock, togri_slotlar, sekund=600):
    urinish = await store.urinish_boshla(session, user, mock, "submit")
    for slot in togri_slotlar:
        await store.javob_yoz(session, urinish, slot, "", "A")
    urinish.total_seconds = sekund
    await session.commit()
    await store.natija(session, urinish, saqla=True)
    return urinish


@aio
async def test_reyting_ball_boyicha_saralanadi():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 4)
        a = await _user_yasa(s, 1, "Ali")
        b = await _user_yasa(s, 2, "Bobur")

        await _topshir(s, a, mock, [1, 2])         # 4,4 ball
        await _topshir(s, b, mock, [1, 2, 3])      # 6,6 ball

        jadval = await store.reyting(s, mock.id)
        assert [q["ism"] for q in jadval] == ["Bobur", "Ali"]
        assert jadval[0]["orin"] == 1 and jadval[0]["ball"] == 6.6


@aio
async def test_teng_ballda_tezroq_tugatgan_yuqorida():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 4)
        sekin = await _user_yasa(s, 1, "Sekin")
        tez = await _user_yasa(s, 2, "Tez")

        await _topshir(s, sekin, mock, [1, 2], sekund=3000)
        await _topshir(s, tez, mock, [1, 2], sekund=1200)

        assert [q["ism"] for q in await store.reyting(s, mock.id)] == ["Tez", "Sekin"]


@aio
async def test_bir_userdan_faqat_eng_yaxshi_urinish():
    """Uch marta ishlagan odam jadvalning uch qatorini egallab qo'ymasin."""
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 4)
        a = await _user_yasa(s, 1, "Ali")
        b = await _user_yasa(s, 2, "Bobur")

        await _topshir(s, a, mock, [1])
        await _topshir(s, a, mock, [1, 2, 3, 4])   # eng yaxshi
        await _topshir(s, a, mock, [1, 2])
        await _topshir(s, b, mock, [1, 2])

        jadval = await store.reyting(s, mock.id)
        assert len(jadval) == 2
        assert jadval[0]["ism"] == "Ali" and jadval[0]["ball"] == 8.8


@aio
async def test_boshqa_variant_reytingiga_aralashmaydi():
    async with muhit() as s:
        m1 = await _mock_yasa(s, 1, ["2,2"] * 4)
        m2 = await _mock_yasa(s, 2, ["2,2"] * 4)
        a = await _user_yasa(s, 1, "Ali")

        await _topshir(s, a, m1, [1, 2, 3, 4])
        assert await store.reyting(s, m2.id) == []


@aio
async def test_reytingdagi_orin_jadval_tashqarisida_ham_topiladi():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 4)
        for i in range(1, 6):
            u = await _user_yasa(s, i, f"U{i}")
            await _topshir(s, u, mock, list(range(1, i + 1)))

        oxirgi = (await store.reyting(s, mock.id, limit=0))[-1]
        orin = await store.reytingdagi_orin(s, mock.id, oxirgi["user_id"])
        assert orin["orin"] == 5 and orin["jami"] == 5


@aio
async def test_rasch_bahosi_yakunlashda_saqlanadi():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["1,3", "2,2", "2,2", "1,3"])
        a = await _user_yasa(s, 1, "Ali")
        urinish = await _topshir(s, a, mock, [1, 2])

        assert urinish.rasch_theta is not None
        assert urinish.rasch_xato is not None
        assert urinish.rasch_kutilgan is not None


@aio
async def test_kop_togri_javob_yuqori_theta_beradi():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 6)
        kam = await _user_yasa(s, 1, "Kam")
        kop = await _user_yasa(s, 2, "Ko'p")

        u_kam = await _topshir(s, kam, mock, [1, 2])
        u_kop = await _topshir(s, kop, mock, [1, 2, 3, 4, 5])

        assert u_kop.rasch_theta > u_kam.rasch_theta


@aio
async def test_oldingi_urinish_topiladi():
    async with muhit() as s:
        mock = await _mock_yasa(s, 1, ["2,2"] * 4)
        a = await _user_yasa(s, 1, "Ali")

        birinchi = await _topshir(s, a, mock, [1])
        ikkinchi = await _topshir(s, a, mock, [1, 2, 3])

        oldingi = await store.oldingi_urinish(s, a, ikkinchi)
        assert oldingi is not None and oldingi.id == birinchi.id
        assert await store.oldingi_urinish(s, a, birinchi) is None
