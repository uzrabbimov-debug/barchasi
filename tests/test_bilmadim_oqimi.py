# -*- coding: utf-8 -*-
"""«Bilmadim» oqimi va qism-mavzu rejimi.

Talab (01.09.2026): 30 talik mavzu testida 5 marta «Bilmadim» bosilsa,
to'plam to'liq yopiladi va mavzu qism-mavzularga bo'lib o'rgatiladi.

Nega chegara kerak. Mavzuni bilmagan o'quvchiga aralash 30 ta savol
berish uni charchatadi va hech narsa o'rgatmaydi — u faqat «bilmadim»
bosib chiqadi. Qismlarga bo'lingan kichik to'plam esa aniq bir joyni
o'rgatadi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import (
    Base, MethodType, Subtopic, Test, Topic, User,
)
from bot.handlers import journey
from bot.keyboards import journey_after_answer_kb, journey_answer_kb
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
    maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with maker() as session:
        yield session
    await engine.dispose()


async def _mavzu(session, qism_soni: int = 3, savol: int = 10) -> User:
    user = User(id=1, tg_user_id=1, first_name="Ali", current_subject_id=1)
    session.add(user)
    session.add(Topic(id=1, code="t1", name_uz_lat="Mavzu", name_uz_cyr="Mavzu",
                      order=1, subject_id=1, section_no=1))
    await session.commit()

    test_id = 1
    for q in range(1, qism_soni + 1):
        session.add(Subtopic(id=q, topic_id=1, name=f"Qism {q}", order=q))
        session.add(MethodType(id=q, subtopic_id=q, topic_id=1, name=f"Usul {q}"))
        for _ in range(savol):
            session.add(Test(id=test_id, topic_id=1,
                             question_text=f"Savol {test_id}",
                             options=[{"id": "A", "text": "1"}],
                             correct_option_id="A", explanation="Yechim",
                             method_type_id=q, is_published=True,
                             is_premium_only=False, difficulty=0.0))
            test_id += 1
    await session.commit()
    return user


# ---------- Tugma nomlari ----------

def _tugmalar(kb):
    return [b.text for qator in kb.inline_keyboard for b in qator]


def test_bilmadim_faqat_video_bor_savolda():
    """Qisqa video yuklanmagan savolda tugma umuman chiqmaydi.

    Talab (9-band): video yo'q joyda «Bilmadim» bosgan odam bo'sh javob
    oladi — shuning uchun tugma ham ko'rinmasin.
    """
    videosiz = _tugmalar(journey_after_answer_kb(1, False))
    videoli = _tugmalar(journey_after_answer_kb(1, False, bilmadim_bor=True))

    assert "🤷 Bilmadim" not in videosiz
    assert "🤷 Bilmadim" in videoli
    assert not any("Tushunmadim" in t for t in videoli)


def test_savol_ekranida_yechim_doim_bor():
    """«Yechim» har doim bor, «Bilmadim» — faqat videoli savolda."""
    savol = [{"id": "A", "text": "1"}]
    videosiz = _tugmalar(journey_answer_kb(1, savol))
    videoli = _tugmalar(journey_answer_kb(1, savol, bilmadim_bor=True))

    assert "💡 Yechim" in videosiz and "💡 Yechim" in videoli
    assert "🤷 Bilmadim" not in videosiz
    assert "🤷 Bilmadim" in videoli


def test_chegara_besh():
    assert journey.BILMADIM_CHEGARA == 5


# ---------- Qism-mavzu rejimi ----------

@aio
async def test_qismlar_royxati_tartib_boyicha():
    async with muhit() as s:
        await _mavzu(s, qism_soni=3)
        qismlar = await adaptiv.qismlar_royxati(s, topic_id=1)
        assert [q.name for q in qismlar] == ["Qism 1", "Qism 2", "Qism 3"]


@aio
async def test_qism_toplami_faqat_shu_qismdan():
    """Qism rejimida boshqa qismning savoli aralashmaydi."""
    async with muhit() as s:
        user = await _mavzu(s, qism_soni=3, savol=10)
        toplam = await adaptiv.qism_toplami(s, user, topic_id=1, subtopic_id=2)

        assert toplam
        assert {t.method_type_id for t in toplam} == {2}
        assert len(toplam) <= adaptiv.QISM_TESTI


@aio
async def test_qism_toplami_har_usuldan_kvota_beradi():
    """Har misol turidan kvota, lekin to'plam juda kichik bo'lmasin.

    Bitta misol turi bor qismda kvota 2 ta savol beradi — bu esa
    o'quvchi uchun «test boshlanmasdan tugadi» degani. Shuning uchun
    to'plam `QISM_MIN` gacha to'ldiriladi (savol yetsa).
    """
    async with muhit() as s:
        user = await _mavzu(s, qism_soni=1, savol=10)
        toplam = await adaptiv.qism_toplami(s, user, topic_id=1, subtopic_id=1)
        assert len(toplam) >= adaptiv.QISM_MIN


@aio
async def test_qism_toplami_usul_kam_savolli_bolsa():
    """Misol turida kvotadan kam savol bo'lsa — borini beradi."""
    async with muhit() as s:
        user = await _mavzu(s, qism_soni=1, savol=1)
        toplam = await adaptiv.qism_toplami(s, user, topic_id=1, subtopic_id=1)
        assert len(toplam) == 1


def test_qism_handlerlari_royxatdan_otgan():
    nomlar = [h.callback.__name__ for h in journey.router.callback_query.handlers]
    assert "cb_qismlar" in nomlar
    assert "cb_qism_boshla" in nomlar
