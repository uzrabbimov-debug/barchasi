# -*- coding: utf-8 -*-
"""«Bugungi dars» — individual o'quv rejasi.

ASOSIY PEDAGOGIK QOIDA (talab): hech kim 1-mavzudan boshlamaydi.

    BILADI          → skip + keyinchalik takror
    QISMAN BILADI   → faqat bilim bo'shlig'i
    BILMAYDI        → asosidan boshlab noldan

Reja har kuni QAYTA tuziladi va uzunligi `sessiya_daqiqa` ga
moslanadi (sukut 15 daqiqa). Uzun ro'yxat tuzish oson, lekin
o'quvchi uni ochib «bugun ham ulgurmayman» deb yopadi — shuning
uchun reja ATAYLAB kalta.

Reja ELEMENTLARI tartibi ham qoida: bir xil format ketma-ket
kelmaydi (nazariya → mashq → kartochka → takror), chunki 20 ta bir
xil savol o'quvchini formatning o'zidan charchatadi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Topic, User
from bot.models_oquv import (BILMAYDI, OZLASHTIRGAN, QISMAN, TEKSHIRILMAGAN,
                             AttemptError, Flashcard, LessonBlock,
                             UserSkillMastery)
from bot.services.oquv.sozlama import Sozlama, sozlama
from bot.services.oquv.zanjir import tayyormi

# Reja bandlarining turlari
ORGANISH = "organish"        # noldan o'qitish (ZERO)
BOSLIQ = "bosliq"            # faqat bo'sh joyni yopish (PARTIAL)
MASHQ = "mashq"
TAKROR = "takror"            # muddati kelgan mahorat
KARTOCHKA = "kartochka"
XATO_USTIDA = "xato"         # kechagi xatolar
CHALLENGE = "challenge"      # MASTERED uchun qiyinroq savollar


@dataclass
class Band:
    """Rejaning bitta qatori."""
    kind: str
    skill_id: Optional[int] = None
    nomi: str = ""
    daqiqa: int = 5
    soni: int = 0            # savol/kartochka soni
    sabab: str = ""

    def dict(self) -> dict:
        return {
            "kind": self.kind, "skill_id": self.skill_id, "nomi": self.nomi,
            "daqiqa": self.daqiqa, "soni": self.soni, "sabab": self.sabab,
        }


@dataclass
class Reja:
    subject_id: int
    bandlar: list = field(default_factory=list)
    daqiqa: int = 0
    umumiy_foiz: float = 0.0
    # Xulosa — «siz allaqachon biladigan qismlar» ekrani uchun
    biladi: list = field(default_factory=list)
    mustahkamlash: list = field(default_factory=list)
    noldan: list = field(default_factory=list)

    @property
    def bosh(self) -> bool:
        return not self.bandlar


async def _mahorat_holatlari(
    session: AsyncSession, user: User, subject_id: int
) -> tuple[list[MethodType], dict[int, UserSkillMastery]]:
    mahoratlar = list((await session.execute(
        select(MethodType)
        .join(Topic, Topic.id == MethodType.topic_id)
        .where(Topic.subject_id == subject_id)
        .order_by(Topic.order, MethodType.order, MethodType.id)
    )).scalars().all())
    if not mahoratlar:
        return [], {}
    rows = (await session.execute(
        select(UserSkillMastery).where(
            UserSkillMastery.user_id == user.id,
            UserSkillMastery.skill_id.in_([m.id for m in mahoratlar]),
        )
    )).scalars().all()
    return mahoratlar, {r.skill_id: r for r in rows}


async def _darsi_bormi(session: AsyncSession, skill_id: int) -> bool:
    """Mahorat uchun nazariya/mikro dars bormi.

    Video YO'Q bo'lsa ham o'quvchi bloklanmaydi (talab §25): dars
    bloklari bo'lsa yetadi. Ikkalasi ham bo'lmasa mahorat rejaga
    «o'rganish» sifatida CHIQMAYDI — o'quvchini bo'sh ekranga
    olib borish yomonroq.
    """
    bor = (await session.execute(
        select(LessonBlock.id).where(
            LessonBlock.skill_id == skill_id,
            LessonBlock.is_published == True,  # noqa: E712
        ).limit(1)
    )).scalar_one_or_none()
    return bor is not None


async def tuz(
    session: AsyncSession, user: User, subject_id: int,
    *, daqiqa: Optional[int] = None,
) -> Reja:
    """Bugungi rejani tuzadi."""
    s = await sozlama(session, subject_id)
    limit = daqiqa or s.sessiya_daqiqa

    mahoratlar, holatlar = await _mahorat_holatlari(session, user, subject_id)
    reja = Reja(subject_id=subject_id)
    if not mahoratlar:
        return reja

    hozir = datetime.utcnow()
    ball, soni = 0.0, 0
    muddati_kelgan: list[MethodType] = []
    bosliqlar: list[MethodType] = []
    yangilar: list[MethodType] = []
    kuchlilar: list[MethodType] = []

    for m in mahoratlar:
        h = holatlar.get(m.id)
        holat = h.state if h else TEKSHIRILMAGAN
        if h is not None and holat != TEKSHIRILMAGAN:
            ball += h.mastery_score
            soni += 1
        if h is not None and h.next_review_at and h.next_review_at <= hozir:
            muddati_kelgan.append(m)
            continue
        if holat == QISMAN:
            bosliqlar.append(m)
        elif holat in (BILMAYDI, TEKSHIRILMAGAN):
            yangilar.append(m)
        elif holat == OZLASHTIRGAN:
            kuchlilar.append(m)

    reja.umumiy_foiz = round(ball / soni, 1) if soni else 0.0
    reja.biladi = [m.name for m in kuchlilar[:5]]
    reja.mustahkamlash = [m.name for m in bosliqlar[:5]]
    reja.noldan = [m.name for m in yangilar[:5]]

    # ── 1. Kechagi xatolar (yopilmagan intervention) ──
    ochiq_xato = (await session.execute(
        select(AttemptError)
        .where(AttemptError.user_id == user.id,
               AttemptError.subject_id == subject_id,
               AttemptError.bajarildi == False)  # noqa: E712
        .order_by(AttemptError.created_at.desc()).limit(5)
    )).scalars().all()
    if ochiq_xato:
        reja.bandlar.append(Band(
            kind=XATO_USTIDA, daqiqa=5, soni=len(ochiq_xato),
            nomi="Kechagi xatolar",
            sabab=f"{len(ochiq_xato)} ta xato ustida ishlanmagan",
        ))

    # ── 2. Muddati kelgan takror (unutish oldini oladi — birinchi) ──
    if muddati_kelgan:
        reja.bandlar.append(Band(
            kind=TAKROR, daqiqa=5, soni=min(len(muddati_kelgan), 8),
            skill_id=muddati_kelgan[0].id,
            nomi=muddati_kelgan[0].name,
            sabab="takror muddati keldi",
        ))

    # ── 3. Bilim bo'shliqlari — QISMAN mahoratlar ──
    #    Butun mavzu qayta berilmaydi, faqat bo'sh joy.
    for m in bosliqlar[:2]:
        tayyor, kamchilik = await tayyormi(session, user.id, m.id)
        if not tayyor:
            asos = kamchilik[0]
            reja.bandlar.append(Band(
                kind=ORGANISH, skill_id=asos.skill_id, nomi=asos.nomi,
                daqiqa=8, soni=5,
                sabab=f"«{m.name}» ning asosi",
            ))
            continue
        reja.bandlar.append(Band(
            kind=BOSLIQ, skill_id=m.id, nomi=m.name, daqiqa=6, soni=5,
            sabab="qisman biladi — faqat bo'sh joy",
        ))

    # ── 4. Noldan o'rganish — asoslari joyida bo'lganlaridan ──
    qoshildi = 0
    for m in yangilar:
        if qoshildi >= 2:
            break
        tayyor, kamchilik = await tayyormi(session, user.id, m.id)
        nishon_id, nishon_nomi = m.id, m.name
        if not tayyor:
            nishon_id, nishon_nomi = kamchilik[0].skill_id, kamchilik[0].nomi
        if not await _darsi_bormi(session, nishon_id):
            continue
        reja.bandlar.append(Band(
            kind=ORGANISH, skill_id=nishon_id, nomi=nishon_nomi,
            daqiqa=8, soni=3,
            sabab="noldan o'rganish" if tayyor else f"«{m.name}» ning asosi",
        ))
        qoshildi += 1

    # ── 5. Mashq ──
    reja.bandlar.append(Band(
        kind=MASHQ, daqiqa=6, soni=8, nomi="Mashq",
        sabab="bugungi mavzular bo'yicha",
    ))

    # ── 6. Kartochka (termin xotirasi) ──
    kartochka_bor = (await session.execute(
        select(Flashcard.id).where(
            Flashcard.subject_id == subject_id,
            Flashcard.is_published == True,  # noqa: E712
        ).limit(1)
    )).scalar_one_or_none()
    if kartochka_bor:
        reja.bandlar.append(Band(
            kind=KARTOCHKA, daqiqa=4, soni=8, nomi="Kartochkalar",
            sabab="terminlarni mustahkamlash",
        ))

    # ── 7. O'zlashtirganlar uchun challenge (faqat joy qolsa) ──
    if kuchlilar and not yangilar and not bosliqlar:
        reja.bandlar.append(Band(
            kind=CHALLENGE, daqiqa=6, soni=6, nomi="Mini challenge",
            sabab="o'zlashtirilgan mavzular — qiyinroq savollar",
        ))

    # Vaqt chegarasiga sig'dirish: oxiridan kesamiz, boshidagi
    # takror/xato bandlari eng qimmatlisi.
    yigindi, kesilgan = 0, []
    for b in reja.bandlar:
        if yigindi + b.daqiqa > limit and kesilgan:
            break
        kesilgan.append(b)
        yigindi += b.daqiqa
    reja.bandlar = kesilgan
    reja.daqiqa = yigindi
    return reja


async def mockdan_reja(
    session: AsyncSession, user: User, subject_id: int, natija: dict
) -> list[dict]:
    """MOCK natijasidan keyingi ustuvorliklar ro'yxati.

    `natija` — mock dvigatelidan kelgan xulosa; undan mavzu/mahorat
    kesimidagi foizlar olinadi. Ball emas, KEYINGI QADAM chiqadi:
    o'quvchi mockdan «72 ball» degan raqam bilan emas, «ertaga
    nimadan boshlayman» degan javob bilan chiqsin.
    """
    from bot.services.oquv.mahorat import xarita

    x = await xarita(session, user, subject_id)
    ustuvor = []
    for b in x.bolimlar:
        if b.tekshirilmagan == b.jami:
            continue
        if b.foiz < 50:
            daraja = "HIGH"
        elif b.foiz < 75:
            daraja = "MEDIUM"
        else:
            daraja = "repetition"
        ustuvor.append({
            "bolim": b.nom, "foiz": b.foiz, "daraja": daraja,
            "bilmaydi": b.bilmaydi, "qisman": b.qisman,
        })
    ustuvor.sort(key=lambda u: u["foiz"])
    return ustuvor
