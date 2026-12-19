# -*- coding: utf-8 -*-
"""01.09.2026 qo'lyozmasidagi bandlar bajarilganini tekshiradi.

Har band uchun bitta test: keyinchalik refaktor paytida ulardan biri
tasodifan yo'qolib qolmasin. Bandlar raqami izohda turadi — qo'lyozma
bilan solishtirish oson bo'lsin.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Subtopic, Test, Topic, User
from bot.handlers import journey, mavzu_tahrir, test_tekshir
from bot.services import rollar, ui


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


async def _baza(session, savol: int = 5) -> User:
    user = User(id=1, tg_user_id=1, first_name="Admin", role="admin",
                current_subject_id=1)
    session.add(user)
    session.add(Topic(id=1, code="t1", name_uz_lat="Eski nom",
                      name_uz_cyr="Eski nom", order=1, subject_id=1,
                      section_no=1))
    session.add(Subtopic(id=1, topic_id=1, name="Qism 1", order=1))
    await session.commit()
    for i in range(1, savol + 1):
        session.add(Test(id=i, topic_id=1, question_text=f"Savol {i}",
                         options=[{"id": "A", "text": "1"}],
                         correct_option_id="A", explanation="Yechim",
                         is_published=True))
    await session.commit()
    return user


# ---------- 1-band: o'qituvchi tekshiruvi ----------

@aio
async def test_tekshiruvga_faqat_korilmagan_savol_chiqadi():
    from datetime import datetime

    async with muhit() as s:
        user = await _baza(s, savol=3)
        # Ikkitasini tekshirilgan deb belgilaymiz
        for i in (1, 2):
            t = await s.get(Test, i)
            t.reviewed_at = datetime.utcnow()
        await s.commit()

        savol = await test_tekshir._tasodifiy_savol(s, user)
        assert savol is not None and savol.id == 3


@aio
async def test_hammasi_tekshirilganda_none():
    from datetime import datetime

    async with muhit() as s:
        user = await _baza(s, savol=2)
        for i in (1, 2):
            t = await s.get(Test, i)
            t.reviewed_at = datetime.utcnow()
        await s.commit()
        assert await test_tekshir._tasodifiy_savol(s, user) is None


def test_tekshiruv_faqat_xodimlarga():
    oquvchi = User(id=2, tg_user_id=2, first_name="O'quvchi", role="free")
    admin = User(id=3, tg_user_id=3, first_name="Admin", role="admin")
    assert not test_tekshir._huquq(oquvchi)
    assert test_tekshir._huquq(admin)


# ---------- 2-band: brend ----------

def test_brend_qatorida_sayt_va_bot_bor():
    from bot.config import settings

    matn = ui.brend()
    assert settings.BRAND_SITE in matn
    assert settings.BRAND_BOT_USERNAME in matn


def test_salomlashuvda_brend():
    from bot.handlers.common import WELCOME_TEXT

    assert "uzzehn.uz" in WELCOME_TEXT
    assert "UZZEHN" in WELCOME_TEXT


# ---------- 6-band: mavzu tahriri ----------

@aio
async def test_mavzu_nomini_ozgartirish_huquqi():
    async with muhit() as s:
        await _baza(s)
        admin = User(id=9, tg_user_id=9, first_name="A", role="admin")
        videochi = User(id=10, tg_user_id=10, first_name="V", role="video",
                        role_subject_id=4)
        oquvchi = User(id=11, tg_user_id=11, first_name="O", role="free")

        assert mavzu_tahrir._huquq(admin)
        assert not mavzu_tahrir._huquq(oquvchi)
        # Video admin faqat o'z fanida
        assert mavzu_tahrir._huquq(videochi, subject_id=4)
        assert not mavzu_tahrir._huquq(videochi, subject_id=5)


def test_tahrir_tugmasi_mavzuga_bogliq():
    tugma = mavzu_tahrir.tahrir_tugmasi(42)
    assert tugma.callback_data == "mt:menu:42"


def test_tahrir_handlerlari_royxatda():
    nomlar = [h.callback.__name__
              for h in mavzu_tahrir.router.callback_query.handlers]
    assert {"cb_menyu", "cb_nom_sora", "cb_qism_qosh"} <= set(nomlar)


# ---------- 7-band: matnli dars betlari ----------

def test_dars_betlarga_bolinadi():
    from bot.services.nazariya import BET_HAJMI, _betlarga_bol

    uzun = "\n\n".join(f"Abzats {i}. " + "matn " * 40 for i in range(6))
    betlar = _betlarga_bol(uzun)
    assert len(betlar) > 1
    assert all(len(b) <= BET_HAJMI + 200 for b in betlar)


def test_dars_varaqlash_handleri_bor():
    nomlar = [h.callback.__name__ for h in journey.router.callback_query.handlers]
    assert "cb_dars_bet" in nomlar


# ---------- 14-band: bot o'zi keyingi mavzuga o'tadi ----------

def test_royxat_ornida_keyingi_mavzu():
    manba = open(journey.__file__, encoding="utf-8").read()
    assert "keyingi_mavzu(session, user)" in manba
    assert "_mavzu_ekrani(target, session, user, keyingi.id" in manba
