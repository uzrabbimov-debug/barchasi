# -*- coding: utf-8 -*-
"""«💎 Premium berish» tugmasi ishlashi kerak.

Ilgari tugma «O'quvchining Telegram ID sini yozing» deb yozardi, lekin
yozilgan ID ni hech kim kutmasdi: bot «Buni tushunmadim 🤔» derdi va
admin premium bera olmasdi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, User
from bot.handlers import admin_grant, admin_menyu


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
        session.add(User(id=5, tg_user_id=8885718176, first_name="Ali",
                         tg_username="fizikaruziyevadmin", role="free"))
        await session.commit()
        yield session
    await engine.dispose()


def test_holat_va_handler_bor():
    nomlar = [h.callback.__name__ for h in admin_menyu.router.message.handlers]
    assert "btn_premium" in nomlar and "msg_premium_kim" in nomlar
    assert hasattr(admin_menyu.PremiumBerish, "kim_kutilmoqda")


@aio
async def test_username_bilan_topiladi():
    async with muhit() as s:
        u = await admin_grant._topish(s, "@fizikaruziyevadmin")
        assert u is not None and u.id == 5
        # @ siz ham
        assert (await admin_grant._topish(s, "fizikaruziyevadmin")).id == 5


@aio
async def test_telegram_id_bilan_topiladi():
    async with muhit() as s:
        u = await admin_grant._topish(s, "8885718176")
        assert u is not None and u.id == 5


@aio
async def test_yoq_odam_none():
    async with muhit() as s:
        assert await admin_grant._topish(s, "@yoqodam") is None
        assert await admin_grant._topish(s, "999999999") is None


def test_bosh_admin_ham_bera_oladi():
    """Huquq `rollar` orqali — rol nomi qattiq yozilmagan."""
    manba = open(admin_grant.__file__, encoding="utf-8").read()
    assert "rollar.admin_mi(user)" in manba
    # Rol nomi endi faqat izohda eslatiladi, tekshiruvda emas
    kod = "\n".join(q for q in manba.splitlines()
                    if not q.strip().startswith("#"))
    assert 'return user.role == "admin"' not in kod


def test_bepul_qoldiq_aytiladi():
    """O'quvchi bugun yana nechta savol qolganini KO'RSIN.

    Matn `bot/services/tarif.py` ga ko'chdi (bot va mini ilova bitta
    manbadan foydalanadi), shuning uchun endi handler manbasidan emas,
    funksiyaning O'ZIDAN tekshiriladi — bu ishonchliroq: matn qayerda
    yozilganidan qat'i nazar, o'quvchi uni ko'radi.
    """
    from bot.database import User
    from bot.services import tarif

    u = User(id=-1, tg_user_id=-1, role="free", daily_test_count=0)
    xabar = tarif.bepul_xabari(u, tarif.BEPUL_SESSIYA)
    qoladi = tarif.KUNLIK_BEPUL - tarif.BEPUL_SESSIYA
    assert str(tarif.BEPUL_SESSIYA) in xabar
    assert str(qoladi) in xabar and "qoladi" in xabar

    # Oxirgi to'plamda «yana shuncha qoladi» deyilmasin
    oxirgi = User(id=-2, tg_user_id=-2, role="free",
                  daily_test_count=tarif.KUNLIK_BEPUL - tarif.BEPUL_SESSIYA)
    assert "oxirgi" in tarif.bepul_xabari(oxirgi, tarif.BEPUL_SESSIYA).lower()
