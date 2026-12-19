# -*- coding: utf-8 -*-
"""Qism-mavzu oqimi — 02.09.2026 ovozli talab.

  1. O'quvchi kirganda BIRINCHI mavzudan emas, sinov testida bilmagani
     aniqlangan mavzudan boshlanadi.
  2. Mavzu o'lchov testida yechim/tushuntirish yo'q — faqat variantlar
     va «Bilmadim».
  3. «Bilmadim» 5 marta (ketma-ket yoki oralab) bosilsa — qism-mavzular
     bir boshidan.
  4. Qism ochilganda avval video dars (bo'lmasa nazariya rasmi).
  5. 80% dan yuqori — keyingi qismga o'tiladi.
"""
import asyncio

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.database import Base, Subject, Test, Topic, User, UserTopicProgress
from bot.handlers import journey
from bot.services import adaptiv


def _manba() -> str:
    return open(journey.__file__, encoding="utf-8").read()


def test_olchov_testida_yechim_tugmasi_yoq():
    from bot.keyboards import journey_answer_kb

    variantlar = [{"id": "A", "text": "1"}]
    olchov = journey_answer_kb(1, variantlar, bilmadim_bor=True,
                               yechim_bor=False)
    matnlar = [b.text for q in olchov.inline_keyboard for b in q]
    assert "💡 Yechim" not in matnlar
    assert "🤷 Bilmadim" in matnlar


def test_organishda_yechim_bor_bilmadim_yoq():
    from bot.keyboards import journey_answer_kb

    variantlar = [{"id": "A", "text": "1"}]
    organish = journey_answer_kb(1, variantlar, bilmadim_bor=False,
                                 yechim_bor=True)
    matnlar = [b.text for q in organish.inline_keyboard for b in q]
    assert "💡 Yechim" in matnlar and "🤷 Bilmadim" not in matnlar


def test_hisob_nolga_qaytarilmaydi():
    """«Ketma-ket yoki oralab» — har to'g'ri javob zanjirni uzmasin."""
    manba = _manba()
    assert 'yangilash["jrn_ketma_ket_yechim"] = 0' not in manba


def test_qism_ochilganda_dars_yuboriladi():
    manba = _manba()
    assert "async def _qism_darsini_yubor(" in manba
    # Dars test boshlanishidan OLDIN yuboriladi
    bolim = manba.split("async def _qism_testini_boshla(")[1][:3000]
    assert "_qism_darsini_yubor(callback, state, session, topic_id, qism_id)" in bolim
    assert bolim.index("await _qism_darsini_yubor(") < bolim.index("await _send_question(")


def test_saksondan_keyin_keyingi_qism():
    manba = _manba()
    assert "async def _keyingi_qism(" in manba
    assert "➡️ Keyingi qism:" in manba
    assert "otdi = score >= settings.TOPIC_PASS_THRESHOLD" in manba


def test_sinovda_bilinmagan_mavzudan_boshlanadi():
    async def ish():
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        maker = async_sessionmaker(engine, expire_on_commit=False,
                                   class_=AsyncSession)
        async with maker() as s:
            s.add(Subject(id=1, code="math", name_uz_lat="Matematika",
                          name_uz_cyr="Matematika"))
            for i, nom in ((1, "Birinchi mavzu"), (2, "Uchinchi mavzu"),
                           (3, "Zaif mavzu")):
                s.add(Topic(id=i, code=f"t{i}", name_uz_lat=nom,
                            name_uz_cyr=nom, order=i, subject_id=1,
                            section_no=1))
            await s.commit()
            for i in (1, 2, 3):
                s.add(Test(id=i, topic_id=i, question_text="Savol",
                           options=[{"id": "A", "text": "1"}],
                           correct_option_id="A", explanation="Izoh",
                           is_published=True))
            await s.commit()

            user = User(id=1, tg_user_id=1, first_name="O", role="premium",
                        current_subject_id=1, placement_weak=["Zaif mavzu"])
            mavzu = await adaptiv.keyingi_mavzu(s, user)
            assert mavzu is not None and mavzu.name_uz_lat == "Zaif mavzu"

            # O'zlashtirilgan bo'lsa — endi navbatdagisi
            s.add(UserTopicProgress(user_id=1, topic_id=3, mastered=True))
            await s.commit()
            mavzu = await adaptiv.keyingi_mavzu(s, user)
            assert mavzu.name_uz_lat == "Birinchi mavzu"
        await engine.dispose()

    asyncio.run(ish())


def test_qism_darrov_boshlanadi():
    """«Avval nazariya» / «Barcha qismlar» tugmalari yo'q."""
    manba = _manba()
    assert "Avval nazariya" not in manba
    assert "📚 Barcha qismlar" not in manba
    assert "async def _qism_testini_boshla(" in manba


def test_video_dan_keyin_nazariya_tugmasi():
    manba = _manba()
    bolim = manba.split("async def _qism_darsini_yubor(")[1][:2500]
    assert 'text="📖 Nazariya"' in bolim
    assert "npdf.qism_fayli(qism_id) is not None" in bolim


def test_har_usuldan_ikkita_savol():
    from bot.services import adaptiv

    assert adaptiv.USUL_KVOTASI == 2
    manba = open(adaptiv.__file__, encoding="utf-8").read()
    bolim = manba.split("async def qism_rejasi(")[1][:1600]
    assert "for usul in usullar:" in bolim
    assert "USUL_KVOTASI, premium)" in bolim
