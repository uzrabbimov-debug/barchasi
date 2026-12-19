# -*- coding: utf-8 -*-
"""Admin qo'lda yaratgan mock: kalitdan mock, kod bilan kirish, qatnashchilar.

Bu oqim savol bankasiga bog'lanmaydi — savollar PDF da, botda faqat kalit.
Shuning uchun tekshiriladigan narsa: kalit to'g'ri joylashdimi, ball to'g'ri
hisoblandimi va kod bo'yicha mock topiladimi.
"""
import asyncio
import functools
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Subject, User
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
        session.add_all([
            Subject(id=1, code="math", name_uz_lat="Matematika",
                    name_uz_cyr="Математика", order=1, is_active=True),
            Subject(id=3, code="tarix", name_uz_lat="Tarix",
                    name_uz_cyr="Тарих", order=3, is_active=True),
        ])
        await session.commit()
        yield session
    await engine.dispose()


# ---------- Tuzilma va ball ----------

@aio
async def test_rasmiy_struktura_100_ball():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="MS MOCK 3", subject_id=1, struktura=store.MS_STRUKTURA,
            kalitlar=me.kalitlarni_ajrat("1A"), kod="275")
        assert mock.question_count == 45
        assert mock.total_ball == 100.0


@aio
async def test_erkin_struktura():
    async with muhit() as s:
        struktura = store.struktura_yasa(yopiq=30, ochiq=5)
        mock = await store.mock_yarat(
            s, nom="Nazorat ishi", subject_id=3, struktura=struktura,
            kalitlar={}, kod="A1")
        assert mock.question_count == 35
        # 30 x 1,0 + 5 x (1,0 + 1,0) = 40,0
        assert mock.total_ball == 40.0


@aio
async def test_yangi_mock_yopiq_holatda_yaratiladi():
    """Tekshirilmagan kalit o'quvchiga ketib qolmasin — adminning o'zi ochadi."""
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(5, 0),
            kalitlar=me.kalitlarni_ajrat("1A 2B 3C 4D 5A"), kod="777")
        assert mock.is_published is False
        assert await store.ochiq_mocklar(s, 1) == []


# ---------- Kalit ----------

@aio
async def test_kalit_slotlarga_tarqaladi():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(3, 1),
            kalitlar=me.kalitlarni_ajrat("1A 2B 3C 4a) 12; 4b) 5"), kod="101")
        items = {i.slot_no: i.answer_key for i in await store.slotlar(s, mock.id)}
        assert items[1] == "A" and items[3] == "C"
        assert items[4] == "a) 12; b) 5"


@aio
async def test_yetishmagan_kalit_bosh_qoladi_va_ball_bermaydi():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(3, 0),
            kalitlar=me.kalitlarni_ajrat("1A"), kod="102")
        items = {i.slot_no: i.answer_key for i in await store.slotlar(s, mock.id)}
        assert items[2] == "" and items[3] == ""

        u = User(tg_user_id=1, first_name="Ali")
        s.add(u)
        await s.commit()
        urinish = await store.urinish_boshla(s, u, mock, "submit")
        for slot in (1, 2, 3):
            await store.javob_yoz(s, urinish, slot, "", "A")
        n = await store.natija(s, urinish, saqla=True)
        assert n.togri == 1                    # faqat kaliti bor savol sanaladi


@aio
async def test_kalitni_qayta_yuklash():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(3, 0),
            kalitlar=me.kalitlarni_ajrat("1A"), kod="103")
        soni = await store.kalitni_yangila(s, mock, me.kalitlarni_ajrat("1B 2C 3D"))
        assert soni == 3
        items = {i.slot_no: i.answer_key for i in await store.slotlar(s, mock.id)}
        assert items[1] == "B" and items[3] == "D"


# ---------- Kod ----------

@aio
async def test_kod_bilan_topiladi_elon_qilinmagan_bolsa_ham():
    """Yopiq tarqatish: kod bilan ochiladi, ro'yxatda ko'rinmaydi."""
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="Vebinar testi", subject_id=1,
            struktura=store.struktura_yasa(5, 0), kalitlar={}, kod="275")
        topildi = await store.kod_bilan_top(s, "275")
        assert topildi is not None and topildi.id == mock.id
        assert await store.ochiq_mocklar(s, 1) == []


@aio
async def test_band_kod_qayta_berilmaydi():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(2, 0),
            kalitlar={}, kod="275")
        assert await store.kod_band(s, "275") is True
        assert await store.kod_band(s, "275", bundan_tashqari=mock.id) is False
        assert await store.kod_band(s, "999") is False


# ---------- Fan va klaviatura ----------

@aio
async def test_klaviatura_fandan_aniqlanadi():
    async with muhit() as s:
        matem = await store.mock_yarat(
            s, nom="M", subject_id=1, struktura=store.struktura_yasa(2, 0),
            kalitlar={}, kod="201")
        tarix = await store.mock_yarat(
            s, nom="T", subject_id=3, struktura=store.struktura_yasa(2, 0),
            kalitlar={}, kod="202")

        assert store.klaviatura_turi(matem, "math") == "math"
        assert store.klaviatura_turi(tarix, "tarix") == "text"


@aio
async def test_klaviaturani_qolda_bekor_qilish():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="T", subject_id=3, struktura=store.struktura_yasa(2, 0),
            kalitlar={}, kod="203")
        mock.keyboard_mode = "math"
        assert store.klaviatura_turi(mock, "tarix") == "math"


# ---------- Qatnashchilar ----------

@aio
async def test_qatnashchilar_hamma_urinishni_beradi():
    """Reyting eng yaxshisini oladi, admin ro'yxati esa hammasini."""
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(4, 0),
            kalitlar=me.kalitlarni_ajrat("1A 2A 3A 4A"), kod="301")
        u = User(tg_user_id=1, first_name="Ali", phone="+998901234567")
        s.add(u)
        await s.commit()

        for togri in ([1], [1, 2, 3]):
            urinish = await store.urinish_boshla(s, u, mock, "submit")
            for slot in togri:
                await store.javob_yoz(s, urinish, slot, "", "A")
            await store.natija(s, urinish, saqla=True)

        royxat = await store.qatnashchilar(s, mock.id)
        assert len(royxat) == 2                       # ikkala urinish ham
        assert len(await store.reyting(s, mock.id)) == 1   # reytingda bittasi
        assert royxat[0]["telefon"] == "+998901234567"
        # 1–3 to'g'ri javob berilgan, 4-savol umuman belgilanmagan:
        # u "javobsiz" bo'lib qoladi, "noto'g'ri" emas.
        assert royxat[0]["togri"] == 3
        assert royxat[0]["xato"] == 0 and royxat[0]["bosh"] == 1


@aio
async def test_qatnashchi_javoblari_vaqt_bilan():
    async with muhit() as s:
        mock = await store.mock_yarat(
            s, nom="X", subject_id=1, struktura=store.struktura_yasa(3, 0),
            kalitlar=me.kalitlarni_ajrat("1A 2B 3C"), kod="302")
        u = User(tg_user_id=1, first_name="Ali")
        s.add(u)
        await s.commit()

        urinish = await store.urinish_boshla(s, u, mock, "submit")
        await store.javob_yoz(s, urinish, 1, "", "A")     # to'g'ri
        await store.javob_yoz(s, urinish, 2, "", "D")     # xato
        await store.natija(s, urinish, saqla=True)

        javoblar = await store.qatnashchi_javoblari(s, urinish.id)
        holatlar = {j["belgi"]: j["holat"] for j in javoblar}
        assert holatlar == {"1": "togri", "2": "xato", "3": "bosh"}
        assert javoblar[0]["vaqt"] is not None           # qachon javob bergani
        assert javoblar[2]["vaqt"] is None               # javobsizda vaqt yo'q
