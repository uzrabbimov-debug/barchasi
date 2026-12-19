# -*- coding: utf-8 -*-
"""Adaptiv dvigatel: bot mavzuni o'zi topadi, bilganini qayta bermaydi.

Uch qoida shu yerda qat'iy tekshiriladi:

1. O'zlashtirilgan qism-mavzu keyingi to'plamga kirmaydi.
2. Yechim ko'rib belgilangan javob o'zlashtirish deb hisoblanmaydi.
3. Mavzu «tugallandi» bo'lishi uchun umumiy foiz ham, har bir qism ham
   yetarli bo'lishi kerak.
"""
import asyncio
import functools
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import (
    Base, MethodType, Subtopic, Test, TestAttempt, Topic, User,
    UserTopicProgress,
)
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


async def _fan(session, mavzu_soni: int = 3, qism_soni: int = 3,
               savol_soni: int = 12) -> User:
    """Bitta fan: mavzular, qism-mavzular, usullar va savollar."""
    user = User(id=1, tg_user_id=111, first_name="Ali", current_subject_id=1)
    session.add(user)

    test_id = 1
    for m in range(1, mavzu_soni + 1):
        # section_no — haqiqiy mavzularda doim bor; usiz mavzu bo'lim
        # ro'yxatiga ham tushmaydi, bot uni tanlamaydi ham.
        session.add(Topic(id=m, code=f"t{m}", name_uz_lat=f"Mavzu {m}",
                          name_uz_cyr=f"Mavzu {m}", order=m, subject_id=1,
                          section_no=1))
        for q in range(1, qism_soni + 1):
            qid = m * 10 + q
            session.add(Subtopic(id=qid, topic_id=m, name=f"Qism {m}.{q}",
                                 order=q))
            session.add(MethodType(id=qid, subtopic_id=qid, topic_id=m,
                                   name=f"Usul {m}.{q}"))
            for _ in range(savol_soni):
                session.add(Test(id=test_id, topic_id=m,
                                 question_text=f"Savol {test_id}", options="[]",
                                 correct_option_id="A", explanation="Yechim",
                                 method_type_id=qid, is_published=True,
                                 is_premium_only=False, difficulty=0.0))
                test_id += 1
    await session.commit()
    return user


async def _javob(session, user_id: int, test_id: int, topic_id: int,
                 togri: bool, yechim: bool = False, kun_oldin: int = 0):
    session.add(TestAttempt(
        user_id=user_id, test_id=test_id, topic_id=topic_id,
        selected_option_id="A", is_correct=togri, time_seconds=20,
        solution_used=yechim,
        attempted_at=datetime.utcnow() - timedelta(days=kun_oldin)))
    await session.commit()


async def _qism_ishla(session, user, topic_id: int, subtopic_id: int,
                      togri_soni: int, xato_soni: int = 0, yechim: bool = False):
    """Berilgan qism-mavzudagi savollarga javob yozadi."""
    from sqlalchemy import select

    savollar = (await session.execute(
        select(Test).where(Test.topic_id == topic_id,
                           Test.method_type_id == subtopic_id))).scalars().all()
    for t in savollar[:togri_soni]:
        await _javob(session, user.id, t.id, topic_id, True, yechim)
    for t in savollar[togri_soni:togri_soni + xato_soni]:
        await _javob(session, user.id, t.id, topic_id, False, yechim)


# ---------- Mavzu tanlash ----------

@aio
async def test_bot_birinchi_ishlanmagan_mavzuni_beradi():
    """O'quvchi mavzu tanlamaydi — bot tartib bo'yicha topadi."""
    async with muhit() as s:
        user = await _fan(s)
        mavzu = await adaptiv.keyingi_mavzu(s, user)
        assert mavzu is not None and mavzu.id == 1


@aio
async def test_tugallanmagan_mavzu_ishlanmaganidan_ustun():
    """Yarim qolgan mavzu — birinchi navbatda o'sha tugatiladi."""
    async with muhit() as s:
        user = await _fan(s)
        s.add(UserTopicProgress(user_id=user.id, topic_id=1, mastered=True))
        s.add(UserTopicProgress(user_id=user.id, topic_id=2, mastered=False))
        await s.commit()

        mavzu = await adaptiv.keyingi_mavzu(s, user)
        assert mavzu.id == 2


@aio
async def test_hammasi_ozlashtirilganda_none():
    async with muhit() as s:
        user = await _fan(s, mavzu_soni=2)
        for m in (1, 2):
            s.add(UserTopicProgress(user_id=user.id, topic_id=m, mastered=True))
        await s.commit()
        assert await adaptiv.keyingi_mavzu(s, user) is None


# ---------- To'plam tanlash ----------

@aio
async def test_toplam_qism_mavzular_boylab_taqsimlanadi():
    """30 ta savol bitta qismdan emas, hamma qismlardan olinadi."""
    async with muhit() as s:
        user = await _fan(s, qism_soni=3, savol_soni=20)
        toplam = await adaptiv.mavzu_toplami(s, user, topic_id=1, soni=30)

        assert len(toplam) == 30
        qismlar = {t.method_type_id for t in toplam}
        assert qismlar == {11, 12, 13}          # uchala qism ham qatnashdi


@aio
async def test_ozlashtirilgan_qism_toplamga_kirmaydi():
    """Bilgan narsa qayta berilmaydi — asosiy talab."""
    async with muhit() as s:
        user = await _fan(s, qism_soni=3, savol_soni=20)
        await _qism_ishla(s, user, topic_id=1, subtopic_id=11, togri_soni=5)

        toplam = await adaptiv.mavzu_toplami(s, user, topic_id=1, soni=20)
        assert 11 not in {t.method_type_id for t in toplam}
        assert {12, 13} <= {t.method_type_id for t in toplam}


@aio
async def test_yaqinda_togri_ishlangan_savol_qaytarilmaydi():
    async with muhit() as s:
        user = await _fan(s, qism_soni=1, savol_soni=12)
        await _javob(s, user.id, 1, 1, True)

        toplam = await adaptiv.mavzu_toplami(s, user, topic_id=1, soni=10)
        assert 1 not in {t.id for t in toplam}


@aio
async def test_eski_togri_javob_takrorlashga_qaytadi():
    """Bir oydan eski to'g'ri javob — takrorlash uchun qaytariladi."""
    async with muhit() as s:
        user = await _fan(s, qism_soni=1, savol_soni=3)
        for t_id in (1, 2, 3):
            await _javob(s, user.id, t_id, 1, True, kun_oldin=60)

        toplam = await adaptiv.mavzu_toplami(s, user, topic_id=1, soni=3)
        assert len(toplam) == 3


# ---------- Yechim ----------

@aio
async def test_yechim_korilgan_javob_ozlashtirish_emas():
    """Yechimdan ko'chirilgan to'g'ri javob qismni «bilaman» qilmaydi."""
    async with muhit() as s:
        user = await _fan(s, qism_soni=1, savol_soni=20)
        await _qism_ishla(s, user, topic_id=1, subtopic_id=11,
                          togri_soni=10, yechim=True)

        tahlil = await adaptiv.mavzu_tahlili(s, user.id, topic_id=1)
        assert tahlil.urinish == 0                    # hisobga olinmadi
        toplam = await adaptiv.mavzu_toplami(s, user, topic_id=1, soni=5)
        assert len(toplam) == 5                       # qism yopilmadi


# ---------- Qo'shimcha to'plam va yakun ----------

@aio
async def test_qoshimcha_toplam_faqat_zaif_qismlardan():
    async with muhit() as s:
        user = await _fan(s, qism_soni=3, savol_soni=20)
        await _qism_ishla(s, user, 1, 11, togri_soni=5)              # bildi
        await _qism_ishla(s, user, 1, 12, togri_soni=1, xato_soni=4)  # bilmadi

        toplam = await adaptiv.qoshimcha_toplam(s, user, topic_id=1, soni=6)
        qismlar = {t.method_type_id for t in toplam}
        assert 11 not in qismlar
        assert 12 in qismlar


@aio
async def test_mavzu_yakuni_zaif_qism_qolsa_tugallanmaydi():
    """Umumiy foiz yuqori bo'lsa ham, zaif qism qolsa mavzu ochilmaydi."""
    async with muhit() as s:
        user = await _fan(s, qism_soni=2, savol_soni=20)
        await _qism_ishla(s, user, 1, 11, togri_soni=10)             # 100%
        await _qism_ishla(s, user, 1, 12, togri_soni=2, xato_soni=1)  # 66%

        tahlil = await adaptiv.mavzuni_yakunla(s, user, topic_id=1)
        assert tahlil.foiz >= 80                       # umumiy yaxshi
        assert tahlil.zaif_qismlar                     # lekin qism zaif

        from sqlalchemy import select
        p = (await s.execute(select(UserTopicProgress).where(
            UserTopicProgress.topic_id == 1))).scalar_one()
        assert p.mastered is False


@aio
async def test_hamma_qism_yaxshi_bolsa_mavzu_tugallanadi():
    async with muhit() as s:
        user = await _fan(s, qism_soni=2, savol_soni=20)
        await _qism_ishla(s, user, 1, 11, togri_soni=5)
        await _qism_ishla(s, user, 1, 12, togri_soni=5)

        tahlil = await adaptiv.mavzuni_yakunla(s, user, topic_id=1)
        assert tahlil.ozlashtirilganmi and not tahlil.zaif_qismlar

        from sqlalchemy import select
        p = (await s.execute(select(UserTopicProgress).where(
            UserTopicProgress.topic_id == 1))).scalar_one()
        assert p.mastered is True

        # Endi bot keyingi mavzuga o'tadi
        keyingi = await adaptiv.keyingi_mavzu(s, user)
        assert keyingi.id == 2
