# -*- coding: utf-8 -*-
"""Fan konteksti — bitta joydan.

Ilgari har handler `getattr(user, "current_subject_id", 1) or 1` ni o'zicha
takrorlardi (14 fayl), ba'zilari esa fanni umuman hisobga olmasdi va qaysi
fan tanlangan bo'lsa ham matematika savollarini chiqarardi.

Bu yerda barcha so'rovlar joriy fan bilan cheklanadi, kontenti yo'q fan uchun
esa bir xil "tayyorlanmoqda" holati beriladi.
"""
from __future__ import annotations

from dataclasses import dataclass

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import func, select

from bot.database import Subject, Test, Topic, User

# Fan tanlanmagan bo'lsa — matematika
STANDART_FAN_ID = 1


async def _obuna_faniga_tort(session, user: User) -> None:
    """Fanni tanlamagan obunachini to'lagan faniga tortadi.

    `current_subject_id` sukut bo'yicha 1 (matematika), obuna esa
    fanga bog'langan. Fanni hech qachon tanlamagan o'quvchi shu
    sababli butun botni qulfda ko'rardi — to'lagani holda
    (06.09.2026 da serverda 2 ta shunday o'quvchi topildi).

    Faqat `fan_tanlandi` bo'sh bo'lganda ishlaydi: o'zi ataylab
    boshqa fanga o'tgan odamni joyidan surmaydi.
    """
    from datetime import datetime

    if getattr(user, "fan_tanlandi", False):
        return
    fan_id = getattr(user, "premium_subject_id", None)
    if not fan_id:
        return
    tugash = getattr(user, "premium_until", None)
    if not (tugash and tugash > datetime.utcnow()):
        return
    if getattr(user, "current_subject_id", None) == fan_id:
        return

    user.current_subject_id = fan_id
    user.fan_tanlandi = True
    await session.commit()


async def joriy_fan(session, user: User) -> Subject | None:
    """Foydalanuvchining joriy fani. Fan o'chirilgan bo'lsa — matematika."""
    await _obuna_faniga_tort(session, user)
    sid = getattr(user, "current_subject_id", None) or STANDART_FAN_ID
    fan = (await session.execute(
        select(Subject).where(Subject.id == sid)
    )).scalar_one_or_none()

    if fan is None or not fan.is_active:
        fan = (await session.execute(
            select(Subject).where(Subject.id == STANDART_FAN_ID)
        )).scalar_one_or_none()
        if fan is not None and getattr(user, "current_subject_id", None) != fan.id:
            user.current_subject_id = fan.id
            await session.commit()
    return fan


async def faol_fanlar(session) -> list[Subject]:
    return list((await session.execute(
        select(Subject).where(Subject.is_active == True).order_by(Subject.order)  # noqa: E712
    )).scalars().all())


async def fan_mavzulari(session, user: User) -> list[Topic]:
    """Joriy fanning mavzulari — dastur tartibida."""
    fan = await joriy_fan(session, user)
    if fan is None:
        return []
    return list((await session.execute(
        select(Topic)
        .where(Topic.subject_id == fan.id)
        .order_by(Topic.section_no, Topic.order)
    )).scalars().all())


async def fan_mavzu_idlari(session, user: User) -> list[int]:
    """Joriy fan mavzularining id ro'yxati — savol so'rovlarini cheklash uchun."""
    fan = await joriy_fan(session, user)
    if fan is None:
        return []
    return list((await session.execute(
        select(Topic.id).where(Topic.subject_id == fan.id)
    )).scalars().all())


def savol_sorovi(mavzu_idlari: list[int]):
    """Testlarni joriy fan bilan cheklaydigan SELECT.

    Handlerlar shu so'rovdan boshlab o'z filtrlarini qo'shadi — shunda
    fan filtri esdan chiqib qolmaydi.
    """
    return select(Test).where(Test.topic_id.in_(mavzu_idlari))


# ─────────────────────── kontent holati ───────────────────────

@dataclass
class FanHolati:
    """Fanda ish boshlash uchun yetarli kontent bormi."""
    fan: Subject | None
    mavzu_soni: int
    savol_soni: int

    @property
    def tayyor(self) -> bool:
        return self.mavzu_soni > 0 and self.savol_soni > 0


async def fan_holati(session, user: User) -> FanHolati:
    fan = await joriy_fan(session, user)
    if fan is None:
        return FanHolati(None, 0, 0)

    mavzu = (await session.execute(
        select(func.count(Topic.id)).where(Topic.subject_id == fan.id)
    )).scalar() or 0

    savol = (await session.execute(
        select(func.count(Test.id))
        .select_from(Test).join(Topic, Topic.id == Test.topic_id)
        .where(Topic.subject_id == fan.id)
        # Arxivdagi (eski darslik) testlar ham hisobga olinadi: fan va mavzular
        # ochiq qolsin; test boshlanganda «yangilanmoqda» xabari chiqadi (01.12.2026).
        .execution_options(arxiv_korinsin=True)
    )).scalar() or 0

    return FanHolati(fan, mavzu, savol)


def tayyorlanmoqda_matni(holat: FanHolati) -> str:
    """Kontenti yo'q fan uchun xabar — bot buzilgandek ko'rinmasin."""
    nom = holat.fan.name_uz_lat if holat.fan else "Bu fan"
    icon = holat.fan.icon if holat.fan else "📚"

    if holat.mavzu_soni == 0:
        sabab = "Mavzular hali kiritilmagan."
    else:
        sabab = f"Mavzular tayyor ({holat.mavzu_soni} ta), savollar tayyorlanmoqda."

    return (
        f"{icon} <b>{nom}</b>\n\n"
        f"{sabab}\n\n"
        f"Tayyor bo'lgach xabar beramiz. Hozircha boshqa fanda davom eting."
    )


def boshqa_fan_tugmasi() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Boshqa fan tanlash", callback_data="open_subject_menu")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])


async def tayyormi(session, user: User) -> tuple[bool, str, InlineKeyboardMarkup | None]:
    """Handler boshida bitta chaqiruv bilan tekshirish.

    Qaytaradi: (davom etsa bo'ladimi, xabar matni, tugmalar)
    """
    holat = await fan_holati(session, user)
    if holat.tayyor:
        return True, "", None
    return False, tayyorlanmoqda_matni(holat), boshqa_fan_tugmasi()


# ─────────────────────── tez orada ochiladigan fanlar ───────────────────────
#
# Ro'yxatda faqat faol fanlar chiqsa, o'quvchi «ingliz tili yo'q ekan» deb
# ketadi. Faolsizlarning hammasini ko'rsatish ham to'g'ri emas: `math_sert`
# o'z sotuv oqimiga ega va ro'yxatda ikkinchi matematika bo'lib ko'rinardi.
# Shuning uchun oq ro'yxat — faqat haqiqatan yo'lda turgan fanlar.
# Bugungi ro'yxat: Matematika, Fizika, Tarix (ochiq) + Biologiya,
# Ona tili (savol bazasi tayyorlanmoqda).

KUTILAYOTGAN_KODLAR = ("biology", "ona_tili")


async def kutilayotgan_fanlar(session) -> list[Subject]:
    """Hali ochilmagan, lekin ro'yxatda «tez orada» deb ko'rsatiladiganlar."""
    return list((await session.execute(
        select(Subject)
        .where(Subject.is_active == False)  # noqa: E712
        .where(Subject.code.in_(KUTILAYOTGAN_KODLAR))
        .order_by(Subject.order)
    )).scalars().all())
