# -*- coding: utf-8 -*-
"""Xato daftari — `test_attempts` dan HOSILA. Alohida jadval yo'q.

Har savol uchun (o'quvchi × fan) urinishlar tarixi o'qiladi:

    kamida bitta xato bor, oxirgi urinish xato  → UNRESOLVED (mashqqa chiqadi)
    kamida bitta xato bor, oxirgi urinish to'g'ri → RELEARNED  (tarixda qoladi)

Hech narsa o'chirilmaydi: to'g'ri ishlangan savolning oldingi xatolari
`test_attempts` da turadi va tahlilda ko'rinadi.

QAMAB QO'YMASLIK. Mashq to'plamida bitta savol bir marta. Tartib — eng
ESKI urinish birinchi: hozirgina yana xato qilingan savol navbat oxiriga
tushadi va keyingi mashqda darrov qaytib kelmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from bot.services.oquv import savol_siyosati

UNRESOLVED = "UNRESOLVED"
RELEARNED = "RELEARNED"
MASHQ_HAJMI = 10


@dataclass
class XatoSavol:
    test_id: int
    topic_id: int
    subject_id: int
    birinchi_xato_at: datetime
    oxirgi_urinish_at: datetime
    xato_soni: int
    urinish_soni: int
    holat: str
    nashrda: bool


async def xato_daftari(session, user_id: int, subject_id: int, *, faqat_variantli: bool = True
                       ) -> list[XatoSavol]:
    """Shu fandagi xato qilingan barcha savollar (holati bilan)."""
    from bot.database import Test, TestAttempt, Topic

    sorov = (select(TestAttempt.test_id, Test.topic_id, TestAttempt.is_correct,
                    TestAttempt.attempted_at, TestAttempt.id, Test.is_published,
                    Test.review_status, Test.is_ai_generated)
             .join(Test, Test.id == TestAttempt.test_id)
             .join(Topic, Topic.id == Test.topic_id)
             .where(TestAttempt.user_id == user_id, Topic.subject_id == subject_id)
             .order_by(TestAttempt.attempted_at, TestAttempt.id))
    if faqat_variantli:
        # Xato daftari savolni A/B/C/D tugmalari bilan qayta beradi — ochiq savol javobsiz qolardi.
        sorov = sorov.where(Test.answer_kind == "mcq")
    guruh: dict[int, dict] = {}
    for tid, mid, togri, vaqt, _aid, nashr, holat, ai in (
            await session.execute(sorov)).all():
        # «Nashrda» = QAYTA BERISH MUMKIN. Mutaxassis rad etgan yoki AI
        # to'qigan savol tarixda qoladi, lekin mashqqa chiqmaydi.
        qayta_beriladi = bool(nashr) and holat not in savol_siyosati.RAD_HOLATLAR and not ai
        g = guruh.setdefault(tid, {"mid": mid, "xato": 0, "soni": 0, "bir": None,
                                   "oxirgi": None, "oxirgi_togri": None, "nashr": qayta_beriladi})
        g["soni"] += 1
        g["oxirgi"], g["oxirgi_togri"] = vaqt, bool(togri)
        if not togri:
            g["xato"] += 1
            g["bir"] = g["bir"] or vaqt
    natija = [XatoSavol(tid, g["mid"], subject_id, g["bir"], g["oxirgi"], g["xato"], g["soni"],
                        RELEARNED if g["oxirgi_togri"] else UNRESOLVED, g["nashr"])
              for tid, g in guruh.items() if g["xato"]]
    natija.sort(key=lambda x: (x.oxirgi_urinish_at, x.test_id))
    return natija


async def mashq_toplami(session, user_id: int, subject_id: int, limit: int = MASHQ_HAJMI,
                        *, premium: bool = True) -> list[int]:
    """Qayta ishlanadigan savollar: UNRESOLVED, nashrda, eng eskisi birinchi.

    `premium=False` — obunasi tugagan o'quvchiga faqat bepul savollar qaytadi
    (ilgari ishlagan bo'lsa ham: kirish huquqi obunaga bog'liq).
    """
    from bot.database import Test

    savollar = [x.test_id for x in await xato_daftari(session, user_id, subject_id)
                if x.holat == UNRESOLVED and x.nashrda]
    if not premium and savollar:
        ochiq = set((await session.execute(select(Test.id).where(
            Test.id.in_(savollar), Test.is_premium_only.is_(False)))).scalars())
        savollar = [t for t in savollar if t in ochiq]
    return savollar[:limit]


async def xatoli_fanlar(session, user_id: int) -> dict[int, int]:
    """{subject_id: UNRESOLVED soni} — fan tanlash ekrani uchun."""
    from bot.database import Test, TestAttempt, Topic

    oxirgi = (select(TestAttempt.test_id, func.max(TestAttempt.id).label("aid"))
              .where(TestAttempt.user_id == user_id)
              .group_by(TestAttempt.test_id).subquery())
    qatorlar = (await session.execute(
        select(Topic.subject_id, func.count())
        .select_from(oxirgi)
        .join(TestAttempt, TestAttempt.id == oxirgi.c.aid)
        .join(Test, Test.id == oxirgi.c.test_id)
        .join(Topic, Topic.id == Test.topic_id)
        .where(TestAttempt.is_correct.is_(False), Test.answer_kind == "mcq",
               Test.is_published.is_(True), *savol_siyosati.sql_sharti())
        .group_by(Topic.subject_id))).all()
    return {int(s): int(n) for s, n in qatorlar if n}


def holat_hisobi(savollar: list[XatoSavol]) -> dict[str, int]:
    return {UNRESOLVED: sum(1 for x in savollar if x.holat == UNRESOLVED),
            RELEARNED: sum(1 for x in savollar if x.holat == RELEARNED)}
