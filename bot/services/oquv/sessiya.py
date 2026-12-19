# -*- coding: utf-8 -*-
"""O'qish sessiyasi — zeriktirmaslik qoidalari shu yerda.

Talab §36-44: «LESS SCROLLING, MORE THINKING». Ya'ni ko'p kontent
ko'rsatish emas, qisqa vaqtda faol o'rgatish.

Bu modul uchta narsani boshqaradi:

1. MILESTONE. Har 5 savolda mini natija — o'quvchi «yana qancha
   qoldi?» degan savolga javobni doim ko'rib tursin.
2. CHARCHOQ. Ketma-ket xato, uzoq sessiya, bir xil format — bular
   to'planganda savol oqimini DAVOM ETTIRMAYMIZ, formatni
   o'zgartiramiz. Popup ko'paytirilmaydi: bitta taklif, tamom.
3. XAVFSIZ CHIQISH. «Bugunga yetarli» har doim mavjud va progress
   yo'qolmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import User
from bot.models_oquv import StudySession
from bot.services.oquv.sozlama import Sozlama, sozlama

# Charchoq belgilariga javoban taklif qilinadigan format almashinuvi
FORMAT_ALMASHUV = ("kartochka", "rasm_savol", "qisqa_review", "mikro_dars", "tanaffus")


@dataclass
class Nafas:
    """Sessiya nafasi — hozir nima bo'lishi kerak."""
    milestone: bool = False
    charchoq: bool = False
    taklif: Optional[str] = None
    xabar: str = ""


async def boshla(
    session: AsyncSession, user: User, subject_id: int, reja=None
) -> StudySession:
    """Ochiq sessiyani qaytaradi yoki yangisini ochadi."""
    ochiq = (await session.execute(
        select(StudySession).where(
            StudySession.user_id == user.id,
            StudySession.subject_id == subject_id,
            StudySession.holat == "ochiq",
        ).order_by(StudySession.id.desc())
    )).scalars().first()
    if ochiq is not None:
        return ochiq

    from bot.services.oquv.mahorat import xarita
    x = await xarita(session, user, subject_id)

    row = StudySession(
        user_id=user.id, subject_id=subject_id,
        reja_json=[b.dict() for b in reja.bandlar] if reja else None,
        boshlangich_foiz=x.umumiy_foiz,
    )
    session.add(row)
    await session.flush()
    return row


def nafas(ss: StudySession, s: Sozlama, *, hozir: Optional[datetime] = None) -> Nafas:
    """Sessiyaning hozirgi holatiga qarab keyingi qadam turini aytadi.

    Sof funksiya — testlar aynan shuni tekshiradi.
    """
    hozir = hozir or datetime.utcnow()
    n = Nafas()

    if ss.savol_soni and s.milestone_har and ss.savol_soni % s.milestone_har == 0:
        n.milestone = True
        n.xabar = f"{ss.togri_soni}/{ss.savol_soni} to'g'ri"

    davomiylik = (hozir - ss.started_at).total_seconds() / 60.0 if ss.started_at else 0.0

    sabablar = []
    if ss.ketma_ket_xato >= s.charchoq_ketma_ket_xato:
        sabablar.append("ketma_ket_xato")
    if davomiylik >= s.charchoq_daqiqa:
        sabablar.append("uzun_sessiya")
    if ss.bir_xil_ketma_ket > s.bir_xil_tur_maks:
        sabablar.append("bir_xil_format")

    if sabablar:
        n.charchoq = True
        if "uzun_sessiya" in sabablar:
            n.taklif = "tanaffus"
            n.xabar = f"{int(davomiylik)} daqiqa bo'ldi — bugunga yetarli bo'lishi mumkin"
        elif "ketma_ket_xato" in sabablar:
            n.taklif = "mikro_dars"
            n.xabar = "Ketma-ket xato — savol emas, qisqa dars foydaliroq"
        else:
            n.taklif = "kartochka"
            n.xabar = "Formatni almashtiramiz"
    return n


async def javob_qayd(
    session: AsyncSession,
    ss: StudySession,
    *,
    togri: bool,
    kompetensiya: Optional[str] = None,
) -> None:
    """Sessiya hisoblagichlarini yangilaydi."""
    ss.savol_soni += 1
    if togri:
        ss.togri_soni += 1
        ss.ketma_ket_xato = 0
    else:
        ss.ketma_ket_xato += 1

    if kompetensiya and kompetensiya == ss.oxirgi_kompetensiya:
        ss.bir_xil_ketma_ket += 1
    else:
        ss.bir_xil_ketma_ket = 1
    ss.oxirgi_kompetensiya = kompetensiya
    await session.flush()


@dataclass
class Yakun:
    daqiqa: int
    savol_soni: int
    togri_soni: int
    yangi_mahorat: int
    takror_soni: int
    boshlangich_foiz: float
    yakuniy_foiz: float

    @property
    def osish(self) -> float:
        return round(self.yakuniy_foiz - self.boshlangich_foiz, 1)


async def yakunla(session: AsyncSession, user: User, ss: StudySession) -> Yakun:
    """Sessiyani yopadi va natijani beradi.

    «Bugunga yetarli» bosilganda ham, reja tugaganda ham shu chaqiriladi:
    ikkala holatda progress bir xil saqlanadi.
    """
    from bot.models_oquv import OZLASHTIRGAN, UserSkillMastery
    from bot.services.oquv.mahorat import xarita

    x = await xarita(session, user, ss.subject_id)

    yangi = (await session.execute(
        select(UserSkillMastery).where(
            UserSkillMastery.user_id == user.id,
            UserSkillMastery.subject_id == ss.subject_id,
            UserSkillMastery.state == OZLASHTIRGAN,
            UserSkillMastery.updated_at >= ss.started_at,
        )
    )).scalars().all()

    ss.holat = "tugadi"
    ss.finished_at = datetime.utcnow()
    daqiqa = int((ss.finished_at - ss.started_at).total_seconds() // 60) if ss.started_at else 0
    await session.flush()

    return Yakun(
        daqiqa=daqiqa,
        savol_soni=ss.savol_soni,
        togri_soni=ss.togri_soni,
        yangi_mahorat=len(yangi),
        takror_soni=0,
        boshlangich_foiz=ss.boshlangich_foiz,
        yakuniy_foiz=x.umumiy_foiz,
    )
