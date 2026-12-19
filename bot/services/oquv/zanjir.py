# -*- coding: utf-8 -*-
"""Prerequisite graf — «asl muammo qayerda?».

O'quvchi genetik masalada yiqilsa, unga genetik masala berishni
davom ettirish foydasiz: asl sabab «gameta tuzishni bilmaslik»
bo'lishi mumkin. Bu modul aynan shu ASOSNI topadi.

Graf `skill_prerequisites` jadvalida: `skill_id` ← `prerequisite_skill_id`.
Sikl bo'lsa (noto'g'ri kiritilgan bog'lanish) o'tish TO'XTAYDI —
`korilgan` to'plami buni kafolatlaydi. Aks holda bot cheksiz
aylanib qolardi: xuddi shu tuzoq tarixda savoli kam mavzuda
bo'lgan edi.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType
from bot.models_oquv import (BILMAYDI, OZLASHTIRGAN, QISMAN, SkillPrerequisite,
                             TEKSHIRILMAGAN)
from bot.services.oquv.mahorat import mahorat_holatlari

# Grafda qancha chuqurga tushamiz. Tajriba: 4 dan chuqur zanjir
# o'quvchiga «men bu yerga qanday tushib qoldim?» hissini beradi.
MAKS_CHUQUR = 4


async def asoslar(session: AsyncSession, skill_id: int) -> list[SkillPrerequisite]:
    """Bevosita asoslar — muhimligi bo'yicha kamayish tartibida."""
    return list((await session.execute(
        select(SkillPrerequisite)
        .where(SkillPrerequisite.skill_id == skill_id)
        .order_by(SkillPrerequisite.importance.desc(), SkillPrerequisite.id)
    )).scalars().all())


async def barcha_asoslar(
    session: AsyncSession, skill_id: int, chuqur: int = MAKS_CHUQUR
) -> list[int]:
    """Zanjirdagi hamma asos — yaqindan uzoqqa, takrorsiz, siklsiz."""
    natija: list[int] = []
    korilgan = {skill_id}
    qatlam = [skill_id]
    for _ in range(max(0, chuqur)):
        if not qatlam:
            break
        rows = (await session.execute(
            select(SkillPrerequisite.prerequisite_skill_id, SkillPrerequisite.skill_id)
            .where(SkillPrerequisite.skill_id.in_(qatlam))
            .order_by(SkillPrerequisite.importance.desc())
        )).all()
        keyingi = []
        for pid, _sid in rows:
            if pid in korilgan:
                continue
            korilgan.add(pid)
            natija.append(pid)
            keyingi.append(pid)
        qatlam = keyingi
    return natija


@dataclass
class Bosliq:
    """Topilgan bilim bo'shlig'i."""
    skill_id: int
    nomi: str
    state: str
    score: float
    chuqurlik: int      # 0 = savolning o'zi, 1 = uning asosi ...
    importance: int = 3


async def ildizni_top(
    session: AsyncSession,
    user_id: int,
    skill_id: int,
    *,
    chuqur: int = MAKS_CHUQUR,
) -> Optional[Bosliq]:
    """Yiqilgan mahoratning ENG CHUQUR zaif asosini topadi.

    Qaytadi: o'rganishni qayerdan boshlash kerakligi. Hamma asos
    joyida bo'lsa — mahoratning o'zi qaytariladi (muammo aynan shu
    darajada).
    """
    zanjir = [skill_id] + await barcha_asoslar(session, skill_id, chuqur)
    holatlar = await mahorat_holatlari(session, user_id, zanjir)
    nomlar = {
        m.id: m.name for m in (await session.execute(
            select(MethodType).where(MethodType.id.in_(zanjir))
        )).scalars().all()
    }

    eng_chuqur: Optional[Bosliq] = None
    for daraja, sid in enumerate(zanjir):
        h = holatlar.get(sid)
        holat = h.state if h else TEKSHIRILMAGAN
        # Asos O'ZLASHTIRILGAN bo'lsa u muammo emas. Tekshirilmagan
        # asos esa gumondor: uni tekshirmasdan yuqoriga chiqish —
        # xuddi o'sha xatoni takrorlash.
        if holat == OZLASHTIRGAN:
            continue
        nomzod = Bosliq(
            skill_id=sid,
            nomi=nomlar.get(sid, f"#{sid}"),
            state=holat,
            score=h.mastery_score if h else 0.0,
            chuqurlik=daraja,
        )
        if eng_chuqur is None or daraja > eng_chuqur.chuqurlik:
            eng_chuqur = nomzod

    if eng_chuqur is None:
        return Bosliq(
            skill_id=skill_id, nomi=nomlar.get(skill_id, f"#{skill_id}"),
            state=OZLASHTIRGAN, score=100.0, chuqurlik=0,
        )
    return eng_chuqur


async def tayyormi(
    session: AsyncSession, user_id: int, skill_id: int
) -> tuple[bool, list[Bosliq]]:
    """Shu mahoratni o'rganishga TAYYORmi (asoslari joyidami).

    Faqat `importance >= 4` bo'lgan asoslar to'suvchi hisoblanadi:
    aks holda har bir yumshoq bog'lanish o'quvchini orqaga tashlab,
    u hech qachon oldinga siljimasdi.
    """
    bevosita = await asoslar(session, skill_id)
    if not bevosita:
        return True, []
    holatlar = await mahorat_holatlari(
        session, user_id, [p.prerequisite_skill_id for p in bevosita])
    nomlar = {
        m.id: m.name for m in (await session.execute(
            select(MethodType).where(
                MethodType.id.in_([p.prerequisite_skill_id for p in bevosita]))
        )).scalars().all()
    }

    kamchilik = []
    for p in bevosita:
        h = holatlar.get(p.prerequisite_skill_id)
        holat = h.state if h else TEKSHIRILMAGAN
        if holat in (OZLASHTIRGAN, QISMAN):
            continue
        if p.importance < 4:
            continue
        kamchilik.append(Bosliq(
            skill_id=p.prerequisite_skill_id,
            nomi=nomlar.get(p.prerequisite_skill_id, f"#{p.prerequisite_skill_id}"),
            state=holat,
            score=h.mastery_score if h else 0.0,
            chuqurlik=1,
            importance=p.importance,
        ))
    return (not kamchilik), kamchilik


async def bogla(
    session: AsyncSession, skill_id: int, prerequisite_skill_id: int,
    importance: int = 3,
) -> Optional[SkillPrerequisite]:
    """Bog'lanish qo'shadi. O'z-o'ziga va takroriy bog'lanish — jim rad."""
    if skill_id == prerequisite_skill_id:
        return None
    bor = (await session.execute(
        select(SkillPrerequisite).where(
            SkillPrerequisite.skill_id == skill_id,
            SkillPrerequisite.prerequisite_skill_id == prerequisite_skill_id,
        )
    )).scalar_one_or_none()
    if bor is not None:
        bor.importance = importance
        return bor
    # Sikl yaratmaslik: yangi asos allaqachon shu mahoratga bog'liq bo'lsa rad
    yuqori = await barcha_asoslar(session, prerequisite_skill_id)
    if skill_id in yuqori:
        return None
    row = SkillPrerequisite(
        skill_id=skill_id, prerequisite_skill_id=prerequisite_skill_id,
        importance=importance,
    )
    session.add(row)
    await session.flush()
    return row
