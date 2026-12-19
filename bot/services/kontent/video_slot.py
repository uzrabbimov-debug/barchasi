# -*- coding: utf-8 -*-
"""Video SLOTI — qaysi yangi video qaysi eskisining o'rnini bosadi.

MUAMMO (reviewer, 64-band). Qism videosi qayta yuklanganda kod shu
qism bilan bog'liq BARCHA nashr qilingan darslarni yopib qo'yardi:

    UPDATE lessons SET is_published = 0 WHERE subtopic_id = ?

Lekin bitta qismga bir nechta har xil dars biriktiriladi — qismning
o'z videosi VA har misol turi (usul) uchun alohida ishlangan misol
videolari. Natijada mutaxassis qism videosini yangilaganda, o'nlab
misol videosi jimgina yo'qolardi: ular bazada qolardi, lekin
o'quvchiga ko'rinmasdi.

QOIDA. Har videoning O'Z SLOTI bor va almashtirish faqat AYNI slot
ichida bo'ladi:

    mavzu videosi     (topic_id, kind)                   — qism/usul yo'q
    qism videosi      (topic_id, subtopic_id)            — usul yo'q
    usul/misol videosi(topic_id, method_type_id, example_code)

Eski versiya O'CHIRILMAYDI — faqat `is_published=False` bo'ladi, ya'ni
tarix saqlanadi va kerak bo'lsa qaytarib nashr qilinadi.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Lesson


async def eskisini_yop(
    session: AsyncSession,
    *,
    topic_id: int,
    kind: str = "main",
    subtopic_id: Optional[int] = None,
    method_type_id: Optional[int] = None,
    example_code: Optional[str] = None,
) -> int:
    """Ayni SLOTdagi nashr qilingan darslarni yopadi. Nechtasi — qaytadi.

    Slot tor: berilmagan daraja `IS NULL` bilan tekshiriladi, ya'ni
    qism videosi usul videolariga TEGMAYDI va aksincha.
    """
    shart = [Lesson.topic_id == int(topic_id),
             Lesson.is_published.is_(True)]

    if example_code:
        # Eng tor slot: aynan shu misol.
        shart += [Lesson.method_type_id == int(method_type_id or 0),
                  Lesson.example_code == example_code]
    elif method_type_id:
        shart += [Lesson.method_type_id == int(method_type_id),
                  Lesson.example_code.is_(None)]
    elif subtopic_id:
        # Qismning O'Z videosi: usulga biriktirilganlar tegilmaydi.
        shart += [Lesson.subtopic_id == int(subtopic_id),
                  Lesson.method_type_id.is_(None),
                  Lesson.example_code.is_(None)]
    else:
        shart += [Lesson.kind == kind,
                  Lesson.subtopic_id.is_(None),
                  Lesson.method_type_id.is_(None)]

    natija = await session.execute(
        update(Lesson).where(*shart).values(is_published=False))
    return int(natija.rowcount or 0)


async def tarix(session: AsyncSession, *, topic_id: int,
                subtopic_id: Optional[int] = None,
                method_type_id: Optional[int] = None) -> list[Lesson]:
    """Slotdagi barcha versiyalar — yangisi birinchi (nashrdan chiqqani ham)."""
    shart = [Lesson.topic_id == int(topic_id)]
    if subtopic_id:
        shart.append(Lesson.subtopic_id == int(subtopic_id))
    if method_type_id:
        shart.append(Lesson.method_type_id == int(method_type_id))
    return list((await session.execute(
        select(Lesson).where(*shart).order_by(Lesson.id.desc()))).scalars().all())
