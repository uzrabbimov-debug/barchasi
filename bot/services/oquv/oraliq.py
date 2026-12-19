# -*- coding: utf-8 -*-
"""ORALIQ TEST xizmati — ko'rinish qoidasi va natija hisobi.

YAGONA KO'RINISH NUQTASI. Oraliq blok o'quvchiga faqat shu funksiya
ruxsat bergan holda ko'rinadi:

    expert_approved AND student_visible

Handler, Mini App va admin paneli ham SHU funksiyani chaqiradi. Ikki
joyda ikki xil shart yozilsa, biri yangilanib ikkinchisi qolib ketardi
va tasdiqlanmagan savol o'quvchiga chiqib ketishi mumkin edi.

MASTERY GA TEGMAYDI. `natija()` mavzu kesimini qaytaradi, lekin
`user_topic_progress` ga hech narsa yozmaydi. Oraliq test bir mavzudan
2–5 savol beradi; shu bilan mavzuni «o'zlashtirilgan» deb belgilash
mavzu statistikasini ham, takrorlash jadvalini ham buzardi.
"""
from __future__ import annotations

import json
from collections import defaultdict
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Test, User
from bot.models_oraliq import (
    OraliqJavob, OraliqQamrov, OraliqTarkib, OraliqTest, OraliqUrinish,
)

# Menyuda ko'rinadigan yozuv — bitta joyda.
TUGMA = "📋 Oraliq test"


def ko_rinadimi(blok: OraliqTest) -> bool:
    """Blok o'quvchiga ko'rinadimi. YAGONA qoida — moduldagi izohga qarang."""
    return bool(blok.expert_approved and blok.student_visible)


async def ochiq_bloklar(session: AsyncSession, subject_id: int) -> list[OraliqTest]:
    """Fan bo'yicha o'quvchiga ochiq bloklar, manba tartibida.

    Shart SQL da ham qo'yiladi (tasdiqlanmagan blok bazadan ham
    kelmasin) va `ko_rinadimi()` bilan qayta tekshiriladi.
    """
    q = (
        select(OraliqTest)
        .where(
            OraliqTest.subject_id == subject_id,
            OraliqTest.expert_approved == True,      # noqa: E712
            OraliqTest.student_visible == True,      # noqa: E712
        )
        .order_by(OraliqTest.sinf, OraliqTest.kod)
    )
    bloklar = list((await session.execute(q)).scalars().all())
    return [b for b in bloklar if ko_rinadimi(b)]


async def blok_ol(session: AsyncSession, oraliq_id: int) -> Optional[OraliqTest]:
    return (await session.execute(
        select(OraliqTest).where(OraliqTest.id == oraliq_id)
    )).scalar_one_or_none()


async def mavzuga_tegishli(session: AsyncSession, topic_id: int) -> list[OraliqTest]:
    """Shu mavzuni qoplaydigan OCHIQ bloklar.

    O'quvchi mavzuni tugatgandan keyin «📋 Oraliq test» tugmasi shu
    ro'yxat bo'sh bo'lmasa chiqadi.
    """
    q = (
        select(OraliqTest)
        .join(OraliqQamrov, OraliqQamrov.oraliq_id == OraliqTest.id)
        .where(
            OraliqQamrov.topic_id == topic_id,
            OraliqTest.expert_approved == True,      # noqa: E712
            OraliqTest.student_visible == True,      # noqa: E712
        )
        .order_by(OraliqTest.kod)
    )
    return [b for b in (await session.execute(q)).scalars().unique().all()
            if ko_rinadimi(b)]


async def savollar(session: AsyncSession, oraliq_id: int) -> list[tuple[int, Test]]:
    """Blok savollari MANBA TARTIBIDA: [(tartib, Test), ...].

    Savol `tests` jadvalidan keladi — oraliq testda nusxasi yo'q.
    """
    q = (
        select(OraliqTarkib.tartib, Test)
        .join(Test, Test.id == OraliqTarkib.test_id)
        .where(OraliqTarkib.oraliq_id == oraliq_id)
        .order_by(OraliqTarkib.tartib)
    )
    return [(t, s) for t, s in (await session.execute(q)).all()]


async def qamrov(session: AsyncSession, oraliq_id: int) -> list[OraliqQamrov]:
    q = (select(OraliqQamrov)
         .where(OraliqQamrov.oraliq_id == oraliq_id)
         .order_by(OraliqQamrov.manba_kodi))
    return list((await session.execute(q)).scalars().all())


async def urinish_boshla(session: AsyncSession, user: User,
                         blok: OraliqTest) -> OraliqUrinish:
    """Yangi urinish. Yopiq blokda urinish BOSHLANMAYDI."""
    if not ko_rinadimi(blok):
        raise PermissionError(
            f"oraliq blok {blok.kod} o'quvchiga ochiq emas "
            f"(expert_approved={blok.expert_approved}, "
            f"student_visible={blok.student_visible})")
    u = OraliqUrinish(oraliq_id=blok.id, user_id=user.id)
    session.add(u)
    await session.commit()
    return u


async def javob_yoz(session: AsyncSession, urinish: OraliqUrinish,
                    tartib: int, test_id: int, javob: str,
                    togrimi: bool) -> None:
    mavjud = (await session.execute(
        select(OraliqJavob).where(OraliqJavob.urinish_id == urinish.id,
                                  OraliqJavob.tartib == tartib)
    )).scalar_one_or_none()
    if mavjud:
        mavjud.javob = javob
        mavjud.togrimi = togrimi
    else:
        session.add(OraliqJavob(urinish_id=urinish.id, tartib=tartib,
                                test_id=test_id, javob=javob, togrimi=togrimi))
    await session.commit()


async def natija(session: AsyncSession, urinish: OraliqUrinish,
                 saqla: bool = True) -> dict:
    """Ball, aniqlik va MAVZU KESIMI.

    Mavzu kesimi shu urinish ichida qoladi — `user_topic_progress` ga
    yozilmaydi (moduldagi izohga qarang).
    """
    blok = await blok_ol(session, urinish.oraliq_id)
    jami = (await session.execute(
        select(func.count()).select_from(OraliqTarkib)
        .where(OraliqTarkib.oraliq_id == urinish.oraliq_id)
    )).scalar() or 0

    javoblar = list((await session.execute(
        select(OraliqJavob).where(OraliqJavob.urinish_id == urinish.id)
    )).scalars().all())

    # Savol -> mavzu xaritasi.
    mavzu = {r[0]: r[1] for r in (await session.execute(
        select(Test.id, Test.topic_id)
        .join(OraliqTarkib, OraliqTarkib.test_id == Test.id)
        .where(OraliqTarkib.oraliq_id == urinish.oraliq_id)
    )).all()}

    kesim = defaultdict(lambda: [0, 0])
    togri = 0
    for j in javoblar:
        tid = mavzu.get(j.test_id)
        if tid is not None:
            kesim[tid][1] += 1
            if j.togrimi:
                kesim[tid][0] += 1
        if j.togrimi:
            togri += 1
    # Javob berilmagan savollar ham mavzu kesimida jamiga qo'shiladi:
    # o'tkazib yuborilgan savol «bilmadim» degani.
    javob_berilgan = {j.test_id for j in javoblar}
    for tid_ in (mavzu[t] for t in mavzu if t not in javob_berilgan):
        if tid_ is not None:
            kesim[tid_][1] += 1

    xato = sum(1 for j in javoblar if not j.togrimi)
    javobsiz = max(0, jami - len(javoblar))
    ball = togri * (blok.ball_har_savol if blok else 1.0)
    aniqlik = (100.0 * togri / jami) if jami else 0.0

    # Kuchsiz mavzu — yarmidan kamini to'g'ri yechgan mavzu. Chegara
    # shu yerda, bitta joyda.
    kuchsiz = sorted(tid for tid, (t, j) in kesim.items()
                     if j and (t / j) < 0.5)

    natija_ = {
        "oraliq_id": urinish.oraliq_id,
        "kod": blok.kod if blok else "",
        "jami": jami, "togri": togri, "xato": xato, "javobsiz": javobsiz,
        "ball": ball, "aniqlik": round(aniqlik, 1),
        "qamrov": sorted(kesim),
        "mavzu_kesimi": {str(k): v for k, v in sorted(kesim.items())},
        "kuchsiz_mavzular": kuchsiz,
        # Ataylab: mastery yangilanmadi.
        "mastery_yangilandi": False,
    }
    if saqla:
        urinish.togri = togri
        urinish.xato = xato
        urinish.javobsiz = javobsiz
        urinish.ball = ball
        urinish.yakunlandi = True
        urinish.mavzu_kesimi = json.dumps(natija_["mavzu_kesimi"],
                                          ensure_ascii=False)
        await session.commit()
    return natija_


async def tugma_kerakmi(session: AsyncSession, topic_id: int) -> bool:
    """Mavzu ekranida `📋 Oraliq test` tugmasi chiqishi kerakmi."""
    return bool(await mavzuga_tegishli(session, topic_id))
