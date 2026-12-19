# -*- coding: utf-8 -*-
"""Xatolar matritsasi va mutaxassis hisoboti.

Nega bu testlar kerak. Matritsa admin uchun ish rejasining manbai:
noto'g'ri hisoblansa, mutaxassis bor mavzuni qayta tushuntiradi va yo'q
muammoni «tuzatadi». Shuning uchun uch narsa qat'iy tekshiriladi:
foizning to'g'riligi, kam urinishli qatorning chiqmasligi va usul
biriktirilmagan javoblarda mavzu darajasiga tushish.
"""
import asyncio
import functools
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import (
    Base, MethodType, Subtopic, Test, TestAttempt, Topic, User,
)
from bot.services import matritsa as mx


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


async def _tayyorla(session, usul_bilan: bool = True):
    """Bitta mavzu, bitta qism-mavzu, ikkita usul va ularga savollar."""
    session.add(Topic(id=1, code="algebra", name_uz_lat="Algebra",
                      name_uz_cyr="Алгебра", order=1, subject_id=1))
    session.add(Subtopic(id=1, topic_id=1, name="Kvadrat tenglama", order=1))
    session.add_all([
        MethodType(id=1, subtopic_id=1, topic_id=1, name="Diskriminant"),
        MethodType(id=2, subtopic_id=1, topic_id=1, name="Viet teoremasi"),
    ])
    session.add(User(id=1, tg_user_id=111, first_name="Ali"))
    await session.commit()

    savollar = []
    for i in range(1, 11):
        savollar.append(Test(
            id=i, topic_id=1, question_text=f"Savol {i}", options="[]",
            correct_option_id=1, explanation="Yechim",
            method_type_id=(1 if i <= 6 else 2) if usul_bilan else None))
    session.add_all(savollar)
    await session.commit()


async def _javob(session, test_id: int, togri: bool, user_id: int = 1):
    session.add(TestAttempt(user_id=user_id, test_id=test_id, topic_id=1,
                            selected_option_id=1, is_correct=togri,
                            time_seconds=10, attempted_at=datetime.utcnow()))
    await session.commit()


@aio
async def test_usul_kesimi_foizni_togri_hisoblaydi():
    async with muhit() as s:
        await _tayyorla(s)
        # Diskriminant: 1 to'g'ri, 3 xato → 25%
        for i, togri in ((1, True), (2, False), (3, False), (4, False)):
            await _javob(s, i, togri)
        # Viet: 3 to'g'ri, 1 xato → 75%
        for i, togri in ((7, True), (8, True), (9, True), (10, False)):
            await _javob(s, i, togri)

        q = await mx.matritsa(s, user_id=1)
        assert len(q) == 2
        assert q[0].usul == "Diskriminant" and q[0].foiz == 25.0   # zaifi yuqorida
        assert q[1].usul == "Viet teoremasi" and q[1].foiz == 75.0
        assert q[0].zaifmi and not q[1].zaifmi
        assert q[0].qism_mavzu == "Kvadrat tenglama"


@aio
async def test_kam_urinishli_qator_chiqmaydi():
    """Bitta xato «0% o'zlashtirildi» degani emas."""
    async with muhit() as s:
        await _tayyorla(s)
        await _javob(s, 1, False)          # bitta urinish
        assert await mx.matritsa(s, user_id=1) == []


@aio
async def test_usulsiz_javoblarda_mavzu_darajasiga_tushadi():
    """Eski savollarda usul yo'q — ekran bo'sh qolmasin."""
    async with muhit() as s:
        await _tayyorla(s, usul_bilan=False)
        for i, togri in ((1, True), (2, False), (3, False)):
            await _javob(s, i, togri)

        qatorlar, daraja = await mx.kesim(s, user_id=1)
        assert daraja == "mavzu"
        assert len(qatorlar) == 1
        assert qatorlar[0].mavzu == "Algebra"
        assert qatorlar[0].foiz == 33.3


@aio
async def test_boshqa_oquvchining_javoblari_aralashmaydi():
    async with muhit() as s:
        await _tayyorla(s)
        s.add(User(id=2, tg_user_id=222, first_name="Vali"))
        await s.commit()

        for i in (1, 2, 3):
            await _javob(s, i, False, user_id=1)
        for i in (1, 2, 3):
            await _javob(s, i, True, user_id=2)

        birinchi = await mx.matritsa(s, user_id=1)
        ikkinchi = await mx.matritsa(s, user_id=2)
        assert birinchi[0].foiz == 0.0
        assert ikkinchi[0].foiz == 100.0

        umumiy = await mx.matritsa(s)          # user_id berilmasa — hammasi
        assert umumiy[0].urinish == 6 and umumiy[0].foiz == 50.0


@aio
async def test_eski_javoblar_hisobga_olinmaydi():
    """Kesim davri: uch oy oldingi xato bugungi rasmni buzmasin."""
    async with muhit() as s:
        await _tayyorla(s)
        eski = datetime.utcnow() - timedelta(days=120)
        for i in (1, 2, 3):
            s.add(TestAttempt(user_id=1, test_id=i, topic_id=1,
                              selected_option_id=1, is_correct=False,
                              time_seconds=10, attempted_at=eski))
        await s.commit()
        assert await mx.matritsa(s, user_id=1, kunlar=60) == []
        assert await mx.matritsa(s, user_id=1, kunlar=365) != []


@aio
async def test_digest_faqat_premium_va_ishlaganlarni_oladi():
    async with muhit() as s:
        await _tayyorla(s)
        oddiy = User(id=2, tg_user_id=222, first_name="Bepul")
        prem = User(id=3, tg_user_id=333, first_name="Premium",
                    premium_until=datetime.utcnow() + timedelta(days=30))
        jim = User(id=4, tg_user_id=444, first_name="Jim",
                   premium_until=datetime.utcnow() + timedelta(days=30))
        s.add_all([oddiy, prem, jim])
        await s.commit()

        for i in (1, 2, 3):
            await _javob(s, i, False, user_id=2)      # bepul — chiqmasin
        for i in (1, 2, 3):
            await _javob(s, i, True, user_id=3)       # premium — chiqsin

        matn = await mx.digest(s, kunlar=3)
        assert "Premium" in matn
        assert "Bepul" not in matn
        assert "Jim" not in matn                      # ishlamagan


@aio
async def test_matn_bosh_kesimda_ham_tushunarli():
    async with muhit() as s:
        await _tayyorla(s)
        matn = mx.matn([], "Sinov")
        assert "yetarli ma'lumot yo'q" in matn


# ── Fan cheklovi va yangi kesimlar ────────────────────────────────
#
# Nega bu testlar kerak. Mutaxassis o'z faniga biriktirilgan: fizika
# mutaxassisiga tarix o'quvchilarining ro'yxati ko'rinsa, u begona
# ma'lumot ustida ish rejasi tuzadi. Suzgich ishlamay qolsa, buni
# ekranda payqash qiyin — ro'yxat baribir «to'la» ko'rinadi.


async def _ikki_fan(session):
    """Ikki fan, har birida bitta mavzu, ikkita o'quvchi."""
    session.add_all([
        Topic(id=1, code="algebra", name_uz_lat="Algebra",
              name_uz_cyr="Алгебра", order=1, subject_id=1),
        Topic(id=2, code="kinematika", name_uz_lat="Kinematika",
              name_uz_cyr="Кинематика", order=1, subject_id=4),
    ])
    session.add_all([
        User(id=1, tg_user_id=111, first_name="Ali"),
        User(id=2, tg_user_id=222, first_name="Vali"),
    ])
    await session.commit()

    session.add_all([
        Test(id=i, topic_id=(1 if i <= 10 else 2),
             question_text=f"Savol {i}", options="[]",
             correct_option_id=1, explanation="Yechim")
        for i in range(1, 21)
    ])
    await session.commit()


async def _javob_fanga(session, test_id: int, topic_id: int, togri: bool,
                       user_id: int):
    session.add(TestAttempt(user_id=user_id, test_id=test_id,
                            topic_id=topic_id, selected_option_id=1,
                            is_correct=togri, time_seconds=10,
                            attempted_at=datetime.utcnow()))
    await session.commit()


@aio
async def test_oqsayotganlar_fan_boyicha_suziladi():
    """Fizika mutaxassisi matematika o'quvchisini ko'rmasin."""
    async with muhit() as s:
        await _ikki_fan(s)
        # Ali — matematikada oqsayapti (1/4 = 25%)
        for i, togri in ((1, True), (2, False), (3, False), (4, False)):
            await _javob_fanga(s, i, 1, togri, user_id=1)
        # Vali — fizikada oqsayapti (0/3)
        for i in (11, 12, 13):
            await _javob_fanga(s, i, 2, False, user_id=2)

        hammasi = await mx.oqsayotganlar(s)
        assert {q.ism for q in hammasi} == {"Ali", "Vali"}

        matem = await mx.oqsayotganlar(s, subject_id=1)
        assert [q.ism for q in matem] == ["Ali"]
        assert matem[0].mavzu == "Algebra" and matem[0].foiz == 25.0

        fizika = await mx.oqsayotganlar(s, subject_id=4)
        assert [q.ism for q in fizika] == ["Vali"]
        assert fizika[0].mavzu == "Kinematika"


@aio
async def test_oqsayotganlar_yaxshi_natijani_korsatmaydi():
    """Ro'yxat muammoli joylar uchun — 100% ishlagan qator to'ldirmasin."""
    async with muhit() as s:
        await _ikki_fan(s)
        for i in (1, 2, 3, 4):
            await _javob_fanga(s, i, 1, True, user_id=1)
        assert await mx.oqsayotganlar(s) == []


@aio
async def test_oqsayotganlar_kam_urinishni_hisobga_olmaydi():
    """Ikkita xato «bu odam mavzuni bilmaydi» degani emas."""
    async with muhit() as s:
        await _ikki_fan(s)
        for i in (1, 2):
            await _javob_fanga(s, i, 1, False, user_id=1)
        assert await mx.oqsayotganlar(s) == []


@aio
async def test_zaif_savol_kalit_shubhasini_belgilaydi():
    """Hech kim topolmagan savol — kalit xato bo'lishi mumkin."""
    async with muhit() as s:
        await _ikki_fan(s)
        # 1-savolni 6 kishi ishladi, hammasi xato → 0%
        for uid in range(1, 3):
            for _ in range(3):
                await _javob_fanga(s, 1, 1, False, user_id=uid)
        # 2-savol: 6 urinishdan 2 tasi to'g'ri → 33.3%. Zaif, lekin
        # kalit shubhasi yo'q: topa olganlar bor, demak javob to'g'ri.
        for uid in range(1, 3):
            for togri in (True, False, False):
                await _javob_fanga(s, 2, 1, togri, user_id=uid)

        q = await mx.zaif_savollar(s)
        kesim = {x.test_id: x for x in q}
        assert kesim[1].foiz == 0.0 and kesim[1].shubhali
        assert kesim[2].foiz == 33.3 and not kesim[2].shubhali


@aio
async def test_zaif_savollar_fan_boyicha_suziladi():
    async with muhit() as s:
        await _ikki_fan(s)
        for _ in range(5):
            await _javob_fanga(s, 1, 1, False, user_id=1)      # matematika
            await _javob_fanga(s, 11, 2, False, user_id=2)     # fizika

        assert {x.test_id for x in await mx.zaif_savollar(s)} == {1, 11}
        assert {x.test_id for x in await mx.zaif_savollar(s, subject_id=1)} == {1}
        assert {x.test_id for x in await mx.zaif_savollar(s, subject_id=4)} == {11}


@aio
async def test_matritsa_fan_boyicha_suziladi():
    """Usul kesimi ham fanga bo'ysunsin."""
    async with muhit() as s:
        await _ikki_fan(s)
        s.add_all([
            Subtopic(id=1, topic_id=1, name="Kvadrat tenglama", order=1),
            Subtopic(id=2, topic_id=2, name="Tezlik", order=1),
        ])
        s.add_all([
            MethodType(id=1, subtopic_id=1, topic_id=1, name="Diskriminant"),
            MethodType(id=2, subtopic_id=2, topic_id=2, name="O'rtacha tezlik"),
        ])
        await s.commit()

        for test_id, usul_id in ((1, 1), (11, 2)):
            test = (await s.execute(
                select(Test).where(Test.id == test_id))).scalar_one()
            test.method_type_id = usul_id
        await s.commit()

        for _ in range(4):
            await _javob_fanga(s, 1, 1, False, user_id=1)
            await _javob_fanga(s, 11, 2, False, user_id=2)

        assert {q.usul for q in await mx.matritsa(s)} == {"Diskriminant",
                                                          "O'rtacha tezlik"}
        assert [q.usul for q in await mx.matritsa(s, subject_id=1)] == ["Diskriminant"]
        assert [q.usul for q in await mx.matritsa(s, subject_id=4)] == ["O'rtacha tezlik"]
