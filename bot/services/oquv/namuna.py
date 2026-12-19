# -*- coding: utf-8 -*-
"""Misol turi bo'yicha ISHLANGAN NAMUNA — o'rganish bosqichi uchun.

Nega. O'quvchi bilmagan narsasini ishlay olmaydi. Shuning uchun
qism-mavzu testidan OLDIN har misol turi bo'yicha bitta ishlangan
namuna ko'rsatiladi: shart, yechilishi va javobi bilan.

Namuna to'rt manbadan izlanadi — SIFATI bo'yicha tartiblangan
(02.09.2026 da ikkitasi bor edi, 03.09.2026 da yana ikkitasi
qo'shildi):

    1. Kitob qo'llanmasi — `fanlar/<fan>/yechimlar/…pdf` dan shu usul
       turining bo'lagi kesib olinadi (hozircha matematikada bor);
    2. `MethodType.sample_solved` — dastur Excelidan kelgan namunaviy
       ishlangan misol;
    3. `Lesson.example_question` + `example_answer` — mutaxassis video
       yuklaganda o'z qo'li bilan yozgan misol;
    4. Bo'lmasa — BAZADAN: shu usul turining eng oson savoli va uning
       yechimi rasm qilib chiziladi.

2 va 3 — odam yozgan namunalar, shuning uchun avtomatik tanlangan
4-manbadan yuqorida turadi. Ikkalasi ham bazada allaqachon bor edi,
lekin o'quv oqimida umuman o'qilmasdi.

Hech biri topilmasa bo'sh ro'yxat qaytadi va oqim namunasiz davom
etadi — test baribir beriladi.
"""
from __future__ import annotations

import logging
from typing import Optional

from sqlalchemy import select

from bot.database import Lesson, MethodType, Test, Topic

log = logging.getLogger(__name__)

# Yechim shundan qisqa bo'lsa namuna bo'lolmaydi («Javob: B» kabi)
MIN_YECHIM = 40

# NAMUNA BOSQICHI O'TKAZILADIGAN FANLAR.
#
# Tarixda «misol turi» degan tushuncha YO'Q: `method_types` yozuvlari
# faqat test filtri uchun ishlatiladi (savol qism mavzuga
# `tests.method_type_id -> method_types.subtopic_id` zanjiri orqali
# bog'lanadi). Ular «ishlangan misol» bermaydi.
#
# `sample_solved` ustuni tarixda to'la ko'rinadi — 4938/4938 — lekin
# ichida misol emas, TASNIF TA'RIFI turadi:
#
#     «Savol: «Nil vodiysi va uning aholisi» mavzusi bo'yicha —
#      mavzuga oid voqeaning yili yoki tarixiy davri so'raladi;
#      4 muqobildan bittasi to'g'ri  Javob: 4 ta muqobildan bittasi.»
#
# Shu sababli o'quvchi bitta qism mavzuda 15 ta deyarli bir xil,
# hech narsa o'rgatmaydigan karta olardi va oldidan «15 ta misol turi.
# Har biriga tayyor yechim» degan yozuv chiqardi (foydalanuvchi
# skrinshoti, 05.09.2026). Matematika va fizikada `sample_solved`
# haqiqiy ishlangan misol — ularda bosqich o'z kuchida qoladi.
NAMUNASIZ_FANLAR = {5, 9}       # 5 — tarix, 9 — geografiya (06.10.2026)


def namuna_bosqichi_bormi(topic: Optional[Topic]) -> bool:
    """Shu mavzuda «KO'RAMIZ» (namuna) bosqichi o'tkaziladimi."""
    return topic is not None and topic.subject_id not in NAMUNASIZ_FANLAR


def _matn(usul_nomi: str, shart: str, yechim: str, javob: str = "") -> str:
    """Namuna kartasining yagona matn shakli.

    Uch manba ham shu shakldan foydalanadi — o'quvchi qayerdan
    kelganini sezmasin, ko'rinish bir xil bo'lsin.
    """
    qismlar = [f"Namuna: {usul_nomi}", "", shart.strip()]
    if yechim.strip():
        qismlar += ["", "Yechilishi:", yechim.strip()]
    if javob.strip():
        qismlar += ["", f"Javob: {javob.strip()}"]
    return "\n".join(qismlar)


async def _dastur_namunasi(usul: MethodType) -> Optional[bytes]:
    """`MethodType.sample_solved` — Excel dasturidagi ishlangan misol."""
    from bot.services import latex_render

    tayyor = (usul.sample_solved or "").strip()
    if len(tayyor) < MIN_YECHIM:
        return None
    return await latex_render.render_test_card_png_async(
        _matn(usul.name, tayyor, ""))


async def _mutaxassis_namunasi(session, usul: MethodType) -> Optional[bytes]:
    """Mutaxassis video bilan birga yozgan misol (`lessons` jadvali).

    Avval shu usul turiga, bo'lmasa shu qism mavzuga yuklangan darsdan
    olinadi — ikkalasi ham o'sha mutaxassisning qo'li.
    """
    from bot.services import latex_render

    dars = (await session.execute(
        select(Lesson).where(
            Lesson.method_type_id == usul.id,
            Lesson.is_published.is_(True),
            Lesson.example_question.isnot(None),
        ).order_by(Lesson.id.desc()))).scalars().first()
    if dars is None:
        dars = (await session.execute(
            select(Lesson).where(
                Lesson.subtopic_id == usul.subtopic_id,
                Lesson.is_published.is_(True),
                Lesson.example_question.isnot(None),
            ).order_by(Lesson.id.desc()))).scalars().first()
    if dars is None:
        return None

    shart = (dars.example_question or "").strip()
    if not shart:
        return None
    return await latex_render.render_test_card_png_async(
        _matn(usul.name, shart, "", dars.example_answer or ""))


async def _bazadan(session, topic_id: int, usul: MethodType) -> Optional[bytes]:
    """Usul turining eng oson savoli + yechimi — rasm."""
    from bot.services import latex_render

    savol = (await session.execute(
        select(Test).where(
            Test.is_published.is_(True),
            # Namuna kartasi javob VARIANTINI ko'rsatadi — ochiq
            # savolda ko'rsatadigan variant yo'q.
            Test.answer_kind == "mcq",
            Test.topic_id == topic_id,
            Test.method_type_id == usul.id,
        ).order_by(Test.difficulty, Test.id).limit(5))).scalars().all()

    namuna = next(
        (t for t in savol
         if t.explanation and len(t.explanation.strip()) >= MIN_YECHIM),
        None)
    if namuna is None:
        return None

    javob = next((o.get("text", "") for o in (namuna.options or [])
                  if o.get("id") == namuna.correct_option_id), "")

    return await latex_render.render_test_card_png_async(_matn(
        usul.name, namuna.question_text, namuna.explanation,
        f"{namuna.correct_option_id}) {javob}"))


async def usul_namunasi(session, topic: Topic,
                        usul: MethodType) -> list[bytes]:
    """Bitta misol turi bo'yicha namuna rasm(lar)i.

    Manbalar modul boshidagi tartibda sinaladi. Bo'sh ro'yxat — hech
    qayerdan namuna topilmadi degani.
    """
    from bot.services import misol_kesish

    kitobdan = await misol_kesish.usul_misoli(
        topic.subject_id, topic.id, usul.name, usul.id)
    if kitobdan:
        return kitobdan

    # Har manba alohida o'raladi: bittasi yiqilsa keyingisi sinalsin.
    # Namuna chizilmagani o'quvchi uchun halokat emas, lekin butun
    # sessiyani uzib qo'ymasligi kerak.
    for nomi, chaqiruv in (
        ("dastur", lambda: _dastur_namunasi(usul)),
        ("mutaxassis", lambda: _mutaxassis_namunasi(session, usul)),
        ("baza", lambda: _bazadan(session, topic.id, usul)),
    ):
        try:
            png = await chaqiruv()
        except Exception:
            log.exception("%s namunasi chizilmadi (usul %s)", nomi, usul.id)
            continue
        if png:
            return [png]
    return []


async def qism_namunalari(session, topic: Topic,
                          subtopic_id: int) -> list[tuple[MethodType, list[bytes]]]:
    """Qism-mavzudagi HAR misol turi uchun namuna — dastur tartibida."""
    usullar = (await session.execute(
        select(MethodType).where(MethodType.subtopic_id == subtopic_id)
        .order_by(MethodType.order, MethodType.id))).scalars().all()

    natija: list[tuple[MethodType, list[bytes]]] = []
    for usul in usullar:
        rasmlar = await usul_namunasi(session, topic, usul)
        if rasmlar:
            natija.append((usul, rasmlar))
    return natija
