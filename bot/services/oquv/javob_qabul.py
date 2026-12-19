# -*- coding: utf-8 -*-
"""Javob qabul qilish — bot va Mini App uchun YAGONA kirish nuqtasi.

`record_attempt` mahorat, streak va mavzu progressi uchun yagona
YOZUVCHI bo'lib qoladi (xotira: mahorat = method_types). Bu modul
uning USTIGA qo'yiladi va o'sha qarorlarni beradi:

    1. javob JORIY o'lchovnikimi (eskirgan/begona emasmi);
    2. bu javob TAKRORMI (ikki marta bosilgan tugma, Mini App retry);
    3. bugungi KVOTA yetadimi;
    4. urinish hisoblagichlari.

NEGA BITTA NUQTA. Ilgari bu qarorlar yetti oqimda (journey, `/test`,
`birga`, xatolar, takror, Mini App, webapp) alohida yozilgan edi va
ularning har biri boshqacha edi — natijada `/test` va «birga» oqimida
HAQIQIY javob «eskirgan» deb rad etilardi, kvota esa ba'zi yo'llarda
umuman sanalmasdi.

ROLLBACK XAVFSIZLIGI (reviewer: `MissingGreenlet`). Dublikat javobda
`IntegrityError` chiqishi mumkin. `session.rollback()` sessiyadagi
HAMMA obyektni eskirtiradi (`expire_on_commit=False` buni to'xtatmaydi),
shundan keyin `user.xp` yoki `test.options` ga tegish async sessiyada
yashirin lazy-load qiladi va `MissingGreenlet` ko'taradi. Shuning
uchun kerakli qiymatlar rollbackdan OLDIN oddiy tur sifatida olinadi,
obyektlar esa rollbackdan KEYIN qayta o'qiladi.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Test, TestAttempt, User
from bot.models_oquv import TopicAttempt
from bot.services.oquv import kvota as kvota_srv
from bot.services.oquv import urinish as urinish_srv

log = logging.getLogger(__name__)

QABUL = "qabul"          # javob yozildi
DUBLIKAT = "dublikat"    # ayni savolga ayni urinishda javob bor
KVOTA = "kvota"          # bugungi bepul zaxira tugagan
BEGONA = "begona"        # savol bu urinishning rejasida yo'q
YOPIQ = "yopiq"          # urinish allaqachon yakunlangan


@dataclass(frozen=True)
class Qabul:
    holat: str
    togri: bool = False
    xp: int = 0
    urinish_id: Optional[int] = None
    qolgan: int = -1

    @property
    def qabul_qilindi(self) -> bool:
        return self.holat == QABUL


async def _dublikatmi(session: AsyncSession, user_id: int, test_id: int,
                      urinish: Optional[TopicAttempt]) -> bool:
    """Shu savolga javob allaqachon yozilganmi (takror bosish).

    IKKI QOIDA, ikkita boshqacha oqim uchun:

      · o'lchov urinishi bor bo'lsa — ANIQ qoida: shu urinishda shu
        savolga javob bormi;
      · urinish YO'Q bo'lsa (`/test`, xato daftari, katta takror,
        Mini App) — 19.09.2026 gacha bu funksiya shunchaki `False`
        qaytarardi, ya'ni bu oqimlarda dublikat NAZORATI UMUMAN
        YO'Q edi: ikki marta bosilgan tugma kvotani ikki marta
        yeb, Zehan Coin ni ikki marta berardi. Endi `DUBLIKAT_OYNA`
        ichidagi ayni savolga kelgan javob takror hisoblanadi.
        TANLANGAN VARIANT E'TIBORGA OLINMAYDI: odam bir savolni
        besh soniyada qayta o'qib, fikrini o'zgartira olmaydi —
        bu ikkinchi bosish yoki Mini App retry.
    """
    if urinish is not None:
        mavjud = (await session.execute(
            select(TestAttempt.id).where(
                TestAttempt.user_id == user_id,
                TestAttempt.test_id == int(test_id),
                TestAttempt.topic_attempt_id == urinish.id).limit(1))).first()
        return mavjud is not None

    from bot.services.oquv.test_engine import DUBLIKAT_OYNA

    mavjud = (await session.execute(
        select(TestAttempt.id).where(
            TestAttempt.user_id == user_id,
            TestAttempt.test_id == int(test_id),
            TestAttempt.attempted_at >= datetime.utcnow() - DUBLIKAT_OYNA,
        ).limit(1))).first()
    return mavjud is not None


async def qabul_qil(
    session: AsyncSession,
    user: User,
    test: Test,
    tanlov: str,
    soniya: int,
    *,
    urinish: Optional[TopicAttempt] = None,
    kvota: bool = True,
    award_xp: bool = True,
    solution_used: bool = False,
) -> Qabul:
    """Bitta javobni qabul qiladi va nima bo'lganini aytadi.

    `kvota=False` — mock va joylashtirish testi: ular o'quvchining
    kunlik zaxirasini yemaydi (o'lchov, mashq emas).
    """
    from bot.services.oquv.test_engine import DublikatJavob, record_attempt

    togri = (tanlov == test.correct_option_id)
    test_id = int(test.id)
    fan_id = int(urinish.subject_id) if urinish is not None else None

    if urinish is not None:
        if (urinish.holat or "ochiq") != "ochiq":
            return Qabul(YOPIQ, togri=togri, urinish_id=urinish.id)
        # SAVOL HOVUZDAN CHIQARILGANI ≠ JAVOB HAQIQIY EMAS.
        # Reja ichidagi savol — joriy, tashqarisidagi — begona.
        if urinish_srv.savol_holati(urinish, test_id) == "begona":
            return Qabul(BEGONA, togri=togri, urinish_id=urinish.id)

    if await _dublikatmi(session, user.id, test_id, urinish):
        # Takror so'rov: kvota YEMAYDI, ball va progress QAYTA
        # o'zgarmaydi. Xato emas — oddiy javob.
        return Qabul(DUBLIKAT, togri=togri, urinish_id=getattr(urinish, "id", None))

    if kvota:
        if not await kvota_srv.band_qil(session, user, fan_id):
            holat = await kvota_srv.holat(session, user, fan_id)
            return Qabul(KVOTA, togri=togri,
                         urinish_id=getattr(urinish, "id", None),
                         qolgan=holat.qolgan)

    try:
        togri, xp = await record_attempt(
            session, user, test, tanlov, soniya,
            award_xp=award_xp, solution_used=solution_used,
            topic_attempt_id=getattr(urinish, "id", None),
            dublikat_xato=True)
    except DublikatJavob:
        # 5 soniyalik oyna ichidagi takror. Urinish YOZILMADI —
        # demak band qilingan kvota ham qaytarilishi kerak, aks holda
        # ikki marta bosilgan tugma zaxirani jimgina yeb ketardi.
        if kvota:
            await kvota_srv.qaytar(session, user, fan_id)
            await session.commit()
        return Qabul(DUBLIKAT, togri=togri,
                     urinish_id=getattr(urinish, "id", None))
    except IntegrityError:
        # Poyga: bir xil javob ikki yo'ldan bir vaqtda keldi. Bu
        # ODATIY biznes holati, xato emas.
        await session.rollback()
        # Rollback obyektlarni eskirtirdi — ularni QAYTA o'qiymiz,
        # aks holda chaqiruvchi `user.xp` ga tegib yiqiladi.
        await _tiklash(session, user, test)
        await kvota_srv.qaytar(session, user, fan_id)
        await session.commit()
        return Qabul(DUBLIKAT, togri=togri, urinish_id=getattr(urinish, "id", None))
    except Exception:
        # Javob yozilmadi — band qilingan kvota qaytariladi, aks holda
        # o'quvchi zaxirasini bekorga yo'qotadi.
        log.exception("javob yozilmadi (user=%s test=%s)", user.id, test_id)
        if kvota:
            try:
                await kvota_srv.qaytar(session, user, fan_id)
                await session.commit()
            except Exception:
                log.exception("kvota qaytarilmadi")
        raise

    if urinish is not None:
        await urinish_srv.javob_qoshildi(
            session, urinish, is_correct=togri, solution_used=solution_used)
        await session.commit()

    qolgan = (await kvota_srv.holat(session, user, fan_id)).qolgan if kvota else -1
    return Qabul(QABUL, togri=togri, xp=xp,
                 urinish_id=getattr(urinish, "id", None), qolgan=qolgan)


async def _tiklash(session: AsyncSession, user: User, test: Test) -> None:
    """Rollbackdan keyin obyektlarni yangilaydi (lazy-load bo'lmasin)."""
    for obyekt in (user, test):
        try:
            await session.refresh(obyekt)
        except Exception:
            log.exception("obyekt tiklanmadi: %r", type(obyekt).__name__)
