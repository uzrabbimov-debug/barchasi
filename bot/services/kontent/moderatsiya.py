# -*- coding: utf-8 -*-
"""Kontent moderatsiyasi — QORALAMA → KUTILMOQDA → TASDIQ / RAD.

MUAMMO (reviewer, 61-band). Mutaxassis video yuklashi bilan dars
darrov `is_published=True` bo'lardi: hech kim ko'rmasdan, hech qanday
qarorsiz o'quvchiga chiqib ketardi. Xato video yoki begona fan
materiali ham shu yo'l bilan efirga tushardi va uni faqat kimdir
sezib qolgandagina qaytarish mumkin edi.

QOIDA.

    qoralama     mutaxassis yozyapti — hech kimga ko'rinmaydi
    kutilmoqda   tasdiqqa yuborilgan — fan admini navbatida
    tasdiq       efirda
    rad          qaytarilgan, SABABI bilan (`moderatsiya_izoh`)

ORQAGA MOSLIK. Mavjud darslarda ustun NULL. NULL = TASDIQ deb
qaraladi: aks holda yangi ustun qo'shilgan kuni butun kutubxona
o'quvchidan yopilib qolardi. Ya'ni qoida faqat YANGI kontentga
qo'llanadi.

HUQUQ. Tasdiq/rad — fan admini yoki bosh admin ishi. Fan tekshiruvi
chaqiruvchida (`huquq.hal_qil`) qoladi: bu modul faqat holat va
audit bilan shug'ullanadi, parallel huquq zanjiri yaratmaydi
(3-band: BITTA kanonik amalga oshirish).

Har qaror `admin_audit_log` ga yoziladi (71-band).
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Lesson
from bot.services.umumiy import audit

QORALAMA = "qoralama"
KUTILMOQDA = "kutilmoqda"
TASDIQ = "tasdiq"
RAD = "rad"

# NULL ham shu ro'yxatda: eski qator efirda qoladi.
KORINADIGAN = (TASDIQ,)


def korinadimi(dars: Lesson) -> bool:
    """O'quvchiga ko'rinadimi (nashr + moderatsiya)."""
    holat = getattr(dars, "moderatsiya", None)
    return bool(dars.is_published) and (holat is None or holat == TASDIQ)


def efir_sharti():
    """SQL shart: `select(Lesson).where(*efir_sharti())` uchun."""
    return (Lesson.is_published.is_(True),
            or_(Lesson.moderatsiya.is_(None), Lesson.moderatsiya == TASDIQ))


def yoqilganmi() -> bool:
    """Moderatsiya rejimi yoqiqmi (`KONTENT_MODERATSIYA`).

    O'chiq bo'lsa yangi dars avvalgidek darrov efirga chiqadi —
    bayroq yoqilmagan tizimda jamoaning ishi to'xtab qolmaydi.
    """
    from bot.config import settings

    return bool(getattr(settings, "KONTENT_MODERATSIYA", False))


async def yangi_kontent(session: AsyncSession, dars: Lesson, *,
                        kim: int) -> str:
    """Yangi yuklangan dars qayerga tushadi — YAGONA qaror nuqtasi.

    Qaytaradi: `TASDIQ` (darrov efirda) yoki `KUTILMOQDA` (navbatda).
    """
    if not yoqilganmi():
        dars.moderatsiya = None          # eski semantika: efirda
        return TASDIQ
    await yubor(session, dars, kim=kim)
    return KUTILMOQDA


async def qoralama_qil(session: AsyncSession, dars: Lesson) -> Lesson:
    """Yangi kontent — hali hech kimga ko'rinmaydi."""
    dars.moderatsiya = QORALAMA
    dars.is_published = False
    await session.flush()
    return dars


async def yubor(session: AsyncSession, dars: Lesson, *, kim: int) -> bool:
    """Mutaxassis tasdiqqa yuboradi. Tasdiqlangan darsni qayta yubormaydi."""
    if dars.moderatsiya == TASDIQ:
        return False
    dars.moderatsiya = KUTILMOQDA
    dars.is_published = False
    dars.moderatsiya_vaqti = datetime.utcnow()
    await session.flush()
    await audit.yoz(session, kim=kim, harakat=audit.KONTENT_YUBORILDI,
                    fan_id=await _fan(session, dars),
                    izoh={"lesson_id": dars.id})
    return True


async def tasdiqla(session: AsyncSession, dars: Lesson, *, kim: int) -> bool:
    """Fan admini tasdiqlaydi — SHU PAYT dars efirga chiqadi."""
    if dars.moderatsiya == TASDIQ:
        return False
    dars.moderatsiya = TASDIQ
    dars.moderator_id = int(kim)
    dars.moderatsiya_izoh = None
    dars.moderatsiya_vaqti = datetime.utcnow()
    dars.is_published = True
    await session.flush()
    await audit.yoz(session, kim=kim, harakat=audit.KONTENT_TASDIQ,
                    fan_id=await _fan(session, dars),
                    izoh={"lesson_id": dars.id})
    return True


async def rad_et(session: AsyncSession, dars: Lesson, *, kim: int,
                 sabab: str) -> bool:
    """Rad etish SABABSIZ bo'lmaydi: mutaxassis nimani tuzatishni bilishi kerak."""
    sabab = (sabab or "").strip()
    if not sabab:
        return False
    dars.moderatsiya = RAD
    dars.moderator_id = int(kim)
    dars.moderatsiya_izoh = sabab
    dars.moderatsiya_vaqti = datetime.utcnow()
    dars.is_published = False
    await session.flush()
    await audit.yoz(session, kim=kim, harakat=audit.KONTENT_RAD,
                    fan_id=await _fan(session, dars),
                    izoh={"lesson_id": dars.id, "sabab": sabab[:200]})
    return True


async def navbat(session: AsyncSession, *, fanlar: Optional[list[int]] = None,
                 soni: int = 20) -> list[Lesson]:
    """Tasdiq kutayotgan darslar — FAQAT ruxsat berilgan fanlardan.

    `fanlar=None` — barcha fanlar (bosh admin). Bo'sh ro'yxat — hech
    narsa: huquqsiz odam «tasodifan hammasini» ko'rib qolmasin.
    """
    from bot.database import Topic

    if fanlar is not None and not fanlar:
        return []
    shart = [Lesson.moderatsiya == KUTILMOQDA]
    so = select(Lesson).where(*shart)
    if fanlar is not None:
        so = so.where(Lesson.topic_id.in_(
            select(Topic.id).where(Topic.subject_id.in_([int(f) for f in fanlar]))))
    return list((await session.execute(
        so.order_by(Lesson.moderatsiya_vaqti.asc(), Lesson.id.asc())
        .limit(int(soni)))).scalars().all())


async def _fan(session: AsyncSession, dars: Lesson) -> Optional[int]:
    from bot.database import Topic

    return (await session.execute(
        select(Topic.subject_id).where(Topic.id == dars.topic_id)
    )).scalar_one_or_none()
