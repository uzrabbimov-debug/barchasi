# -*- coding: utf-8 -*-
"""Excel eksporti — varaqlar, ustunlar va savol kesimi.

Bu fayl adminning qo'lidagi asosiy hisobot: ismlar, ballar va har
qatnashchining har savolga javobi. Shuning uchun tuzilma test bilan
qulflanadi — kelajakdagi o'zgarish jimgina ustun yo'qotmasin.
"""
import asyncio
import functools
import io
from contextlib import asynccontextmanager

from openpyxl import load_workbook
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Subject, User
from bot.services import mock_engine as me
from bot.services import mock_excel, mock_store as store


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
                            name_uz_cyr="Математика", order=1, is_active=True))
        await session.commit()
        yield session
    await engine.dispose()


async def _tayyorla(s):
    """3 yopiq + 1 ochiq savol, ikki qatnashchi."""
    mock = await store.mock_yarat(
        s, nom="Sinov", subject_id=1,
        struktura=store.struktura_yasa(yopiq=3, ochiq=1),
        kalitlar=me.kalitlarni_ajrat("1A 2B 3C 4a) 12; 4b) 5"), kod="900")

    natijalar = []
    for tg, ism, tel, javoblar in (
        (1, "Ali", "+998901112233", {(1, ""): "A", (2, ""): "B", (4, "a"): "12"}),
        (2, "Bobur", "+998904445566", {(1, ""): "A", (2, ""): "D"}),
    ):
        u = User(tg_user_id=tg, first_name=ism, phone=tel)
        s.add(u)
        await s.commit()
        urinish = await store.urinish_boshla(s, u, mock, "submit")
        for (slot, part), qiymat in javoblar.items():
            await store.javob_yoz(s, urinish, slot, part, qiymat)
        urinish.total_seconds = 600
        await s.commit()
        natijalar.append(await store.natija(s, urinish, saqla=True))
    return mock


def _kitob(baytlar):
    return load_workbook(io.BytesIO(baytlar))


@aio
async def test_ikki_varaq_bor():
    async with muhit() as s:
        mock = await _tayyorla(s)
        kitob = _kitob(await mock_excel.yasa(s, mock))
        assert kitob.sheetnames == ["Umumiy", "Savol kesimi"]


@aio
async def test_umumiy_varaqda_ism_telefon_ball():
    async with muhit() as s:
        mock = await _tayyorla(s)
        varaq = _kitob(await mock_excel.yasa(s, mock))["Umumiy"]

        sarlavha = [k.value for k in varaq[1]]
        assert sarlavha[:6] == ["O'rin", "Ism", "Telefon", "Ball", "Foiz", "Daraja"]
        assert varaq.max_row == 3                     # sarlavha + 2 qatnashchi

        ismlar = [varaq.cell(row=r, column=2).value for r in (2, 3)]
        assert set(ismlar) == {"Ali", "Bobur"}
        # Ko'proq to'g'ri javob bergani birinchi qatorda
        assert varaq.cell(row=2, column=2).value == "Ali"
        assert varaq.cell(row=2, column=3).value == "+998901112233"


@aio
async def test_savol_kesimida_har_pozitsiya_ustun():
    async with muhit() as s:
        mock = await _tayyorla(s)
        varaq = _kitob(await mock_excel.yasa(s, mock))["Savol kesimi"]

        sarlavha = [k.value for k in varaq[1]]
        # Ism + 3 yopiq + ochiq savolning ikki bo'lagi
        assert sarlavha == ["Ism", "1", "2", "3", "4a", "4b"]


@aio
async def test_javobsiz_katak_chiziqcha():
    async with muhit() as s:
        mock = await _tayyorla(s)
        varaq = _kitob(await mock_excel.yasa(s, mock))["Savol kesimi"]

        # Bobur 3-savolga javob bermagan
        satr = 2 if varaq.cell(row=2, column=1).value == "Bobur" else 3
        assert varaq.cell(row=satr, column=4).value == "—"


@aio
async def test_oxirgi_qator_togri_foizi():
    async with muhit() as s:
        mock = await _tayyorla(s)
        varaq = _kitob(await mock_excel.yasa(s, mock))["Savol kesimi"]

        oxirgi = varaq.max_row
        assert varaq.cell(row=oxirgi, column=1).value == "To'g'ri ishlagan, %"
        # 1-savolni ikkalasi ham to'g'ri ishlagan
        assert varaq.cell(row=oxirgi, column=2).value == 100
        # 2-savolni faqat Ali (B), Bobur D yozgan
        assert varaq.cell(row=oxirgi, column=3).value == 50
        # 3-savolga hech kim javob bermagan
        assert varaq.cell(row=oxirgi, column=4).value == 0


@aio
async def test_fayl_nomi_slugdan():
    async with muhit() as s:
        mock = await _tayyorla(s)
        nom = mock_excel.fayl_nomi(mock)
        assert nom.endswith("_natijalar.xlsx")
        assert " " not in nom
