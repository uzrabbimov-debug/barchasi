# -*- coding: utf-8 -*-
"""Video tanlash tartibi — qism mavzu darajasi ustuvor.

03.09.2026 dan video qism mavzuga yuklanadi. Bu yerda uchta kafolat
tekshiriladi, chunki ularning har biri jimgina buzilishi mumkin —
o'quvchi «video yo'q» deb o'ylaydi, video esa bazada turadi:

  · qismga yuklangan video eski usul-turi videosidan USTUN,
  · arxivlangan (`is_published=0`) video QAYTARILMAYDI,
  · mavzu ochilganda BIRINCHI qismning videosi chiqadi.
"""
from __future__ import annotations

import asyncio

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from bot.database import Base, Lesson, MethodType, Subtopic, Topic
from bot.database import Test as QuestionRow
from bot.handlers.journey import _get_main_lesson, _get_micro_lesson, _qism_darsi


def _run(coro):
    return asyncio.run(coro)


@pytest.fixture()
def maker(tmp_path):
    async def qur():
        engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'v.db'}")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        return engine, async_sessionmaker(engine, expire_on_commit=False)

    engine, m = _run(qur())
    yield m
    _run(engine.dispose())


def _asos(s):
    """Bitta mavzu, ikkita qism, birinchi qismda bitta usul turi."""
    s.add(Topic(id=1, code="t1", name_uz_lat="Mavzu",
                name_uz_cyr="Мавзу", icon="🧮"))
    s.add(Subtopic(id=11, topic_id=1, name="Birinchi qism", order=1))
    s.add(Subtopic(id=12, topic_id=1, name="Ikkinchi qism", order=2))
    s.add(MethodType(id=21, subtopic_id=11, topic_id=1, name="Usul A"))


def _dars(**kw):
    kw.setdefault("topic_id", 1)
    kw.setdefault("title", "v")
    kw.setdefault("kind", "main")
    kw.setdefault("tg_file_id", "f")
    kw.setdefault("is_published", True)
    return Lesson(**kw)


def _bajarish(maker, darslar, ish):
    async def go():
        async with maker() as s:
            _asos(s)
            for d in darslar:
                s.add(d)
            await s.commit()
            return await ish(s)
    return _run(go())


def test_qism_videosi_usul_videosidan_ustun(maker):
    dars = _bajarish(
        maker,
        [_dars(id=1, method_type_id=21, kind="micro", tg_file_id="eski"),
         _dars(id=2, subtopic_id=11, tg_file_id="yangi")],
        lambda s: _qism_darsi(s, 11))
    assert dars is not None and dars.tg_file_id == "yangi"


def test_eski_usul_videosi_hamon_ishlaydi(maker):
    """Serverdagi mavjud videolar usul turiga bog'langan — yo'qolmasin."""
    dars = _bajarish(
        maker, [_dars(id=1, method_type_id=21, kind="micro", tg_file_id="eski")],
        lambda s: _qism_darsi(s, 11))
    assert dars is not None and dars.tg_file_id == "eski"


def test_arxivlangan_video_chiqmaydi(maker):
    dars = _bajarish(
        maker, [_dars(id=1, subtopic_id=11, is_published=False)],
        lambda s: _qism_darsi(s, 11))
    assert dars is None


def test_mavzuda_birinchi_qism_videosi(maker):
    """Ikkala qismda ham video bo'lsa — tartibi bo'yicha birinchisi."""
    dars = _bajarish(
        maker,
        [_dars(id=1, subtopic_id=12, tg_file_id="ikkinchi"),
         _dars(id=2, subtopic_id=11, tg_file_id="birinchi")],
        lambda s: _get_main_lesson(s, 1))
    assert dars is not None and dars.tg_file_id == "birinchi"


def test_eski_mavzu_videosi_orqaga_moslik(maker):
    """Qism videosi yo'q, eski `kind='main'` bor — o'sha chiqsin."""
    dars = _bajarish(
        maker, [_dars(id=1, kind="main", tg_file_id="eski_mavzu")],
        lambda s: _get_main_lesson(s, 1))
    assert dars is not None and dars.tg_file_id == "eski_mavzu"


def _savol(**kw):
    kw.setdefault("topic_id", 1)
    return QuestionRow(question_text="?", options=[{"id": "A", "text": "1"}],
                       correct_option_id="A", explanation="", **kw)


def test_yechimda_usul_videosi_ustun(maker):
    """«Yechim» bosilganda avval usul videosi — u aniqroq."""
    async def go():
        async with maker() as s:
            _asos(s)
            s.add(_dars(id=1, method_type_id=21, kind="micro", tg_file_id="usul"))
            s.add(_dars(id=2, subtopic_id=11, tg_file_id="qism"))
            savol = _savol(method_type_id=21)
            s.add(savol)
            await s.commit()
            return await _get_micro_lesson(s, savol)

    dars = _run(go())
    assert dars is not None and dars.tg_file_id == "usul"


def test_yechimda_qism_videosiga_tushadi(maker):
    """Usul videosi bo'lmasa — o'sha qismning videosi."""
    async def go():
        async with maker() as s:
            _asos(s)
            s.add(_dars(id=2, subtopic_id=11, tg_file_id="qism"))
            savol = _savol(method_type_id=21)
            s.add(savol)
            await s.commit()
            return await _get_micro_lesson(s, savol)

    dars = _run(go())
    assert dars is not None and dars.tg_file_id == "qism"


def test_hech_narsa_yoq_bolsa_none(maker):
    async def go():
        async with maker() as s:
            _asos(s)
            savol = _savol(method_type_id=21)
            s.add(savol)
            await s.commit()
            return await _get_micro_lesson(s, savol)

    assert _run(go()) is None


def test_yechim_chegarasi_shartli_va_sikldan_tashqarida():
    """Yechim ko'rish chegarasi bir marta va SHART bilan tekshirilsin.

    Regressiya: `_bilmadim_chegarasi` chaqiruvi noto'g'ri tabulyatsiya
    bilan xabar yuborish siklining ichida qolgan va shartsiz edi —
    birinchi yechimdayoq, har yuborilgan xabar uchun bir martadan ishga
    tushib, o'quvchini to'plamdan uzib nazariyaga yuborardi.
    """
    import ast
    import inspect
    import textwrap

    from bot.handlers import journey

    daraxt = ast.parse(textwrap.dedent(inspect.getsource(journey.cb_yechim)))

    topildi = []
    for tugun in ast.walk(daraxt):
        if (isinstance(tugun, ast.Call) and isinstance(tugun.func, ast.Name)
                and tugun.func.id == "_bilmadim_chegarasi"):
            topildi.append(tugun)
    assert len(topildi) == 1, "chaqiruv aynan bitta bo'lsin"

    # Sikl ichida bo'lmasin
    for tugun in ast.walk(daraxt):
        if isinstance(tugun, (ast.For, ast.While)):
            ichkari = {id(t) for t in ast.walk(tugun)}
            assert id(topildi[0]) not in ichkari, "sikl ichida qolgan"

    # Shart ostida bo'lsin
    shartli = False
    for tugun in ast.walk(daraxt):
        if isinstance(tugun, ast.If):
            if id(topildi[0]) in {id(t) for n in tugun.body for t in ast.walk(n)}:
                shartli = True
    assert shartli, "chegara sharti yo'q — birinchi yechimdayoq ishlaydi"
