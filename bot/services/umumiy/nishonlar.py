# -*- coding: utf-8 -*-
"""Nishon (badge) berish dvigeli — 19.12.2026.

Bazada 10 ta nishon ta'riflangan edi (first_test, streak_7 ...), lekin
berish kodi umuman yo'q edi: birorta UserBadge yozilmagan, ya'ni butun
tizim «o'lik» turardi. Bu modul shartlarni tekshiradi, loyiq nishonni
beradi, Zehan Coin bonusini qo'shadi va tabrik matnini tayyorlaydi.

Idempotent: allaqachon berilgan nishon qayta berilmaydi. `bonus=False`
backfill uchun — eski foydalanuvchilarga nishon beriladi, lekin balans
(Zehan Coin) retroaktiv oshib ketmasin; bonus faqat yangi hodisalarda.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select, func

from bot.database import Badge, UserBadge, TestAttempt
from bot.services.oquv.test_engine import is_premium

TASHKENT = ZoneInfo("Asia/Tashkent")


async def _berilgan_kodlar(session, user) -> set[str]:
    r = await session.execute(
        select(Badge.code)
        .join(UserBadge, UserBadge.badge_id == Badge.id)
        .where(UserBadge.user_id == user.id)
    )
    return set(r.scalars().all())


async def _testlar_soni(session, user) -> int:
    return (await session.execute(
        select(func.count()).select_from(TestAttempt)
        .where(TestAttempt.user_id == user.id)
    )).scalar() or 0


def _shartlar(user, testlar: int, premium: bool, *,
              perfect: bool, topic_mastered: bool, soat: int) -> dict[str, bool]:
    """code -> foydalanuvchi shu nishonga hozir loyiqmi."""
    streak = user.streak_days or 0
    return {
        "first_test": testlar >= 1,
        "tests_100": testlar >= 100,
        "tests_1000": testlar >= 1000,
        "streak_7": streak >= 7,
        "streak_30": streak >= 30,
        "premium_join": premium,
        "perfect_10": perfect,            # hodisa: 10/10 sessiya
        "topic_master": topic_mastered,   # hodisa: mavzu o'zlashtirildi
        "early_bird": 4 <= soat < 7,      # faol vaqt bo'yicha
        "night_owl": soat >= 23 or soat < 2,
    }


async def tekshir(session, user, *, perfect: bool = False,
                  topic_mastered: bool = False, soat: int | None = None,
                  bonus: bool = True) -> list[Badge]:
    """Yangi loyiq nishonlarni beradi va ro'yxatini qaytaradi.

    Hech narsa bermasa bo'sh ro'yxat qaytaradi (commit ham qilmaydi).
    """
    try:
        bor = await _berilgan_kodlar(session, user)
        defs = {b.code: b for b in (await session.execute(select(Badge))).scalars()}
        if not defs:
            return []
        testlar = await _testlar_soni(session, user)
        premium = is_premium(user)
        if soat is None:
            soat = datetime.now(TASHKENT).hour
        shart = _shartlar(user, testlar, premium, perfect=perfect,
                          topic_mastered=topic_mastered, soat=soat)
        yangi: list[Badge] = []
        for code, loyiq in shart.items():
            if loyiq and code not in bor and code in defs:
                b = defs[code]
                session.add(UserBadge(user_id=user.id, badge_id=b.id,
                                      awarded_at=datetime.utcnow()))
                if bonus and b.xp_reward:
                    user.xp = (user.xp or 0) + b.xp_reward
                yangi.append(b)
        if yangi:
            await session.commit()
        return yangi
    except Exception:
        # Nishon — qo'shimcha qatlam; xatolik asosiy oqimni to'xtatmasin.
        return []


def tabrik_matni(badges: list[Badge]) -> str:
    """Bir yoki bir nechta yangi nishon uchun tabrik xabari."""
    if not badges:
        return ""
    if len(badges) == 1:
        b = badges[0]
        s = f"🏅 <b>Yangi nishon!</b>\n\n{b.icon or '🏅'} <b>{b.name}</b>"
        if b.description:
            s += f"\n<i>{b.description}</i>"
        if b.xp_reward:
            s += f"\n\n💎 +{b.xp_reward} Zehan Coin"
        return s
    s = "🏅 <b>Yangi nishonlar!</b>\n"
    jami = 0
    for b in badges:
        s += f"\n{b.icon or '🏅'} <b>{b.name}</b>"
        jami += b.xp_reward or 0
    if jami:
        s += f"\n\n💎 +{jami} Zehan Coin"
    return s


async def foydalanuvchi_nishonlari(session, user) -> tuple[list, list]:
    """(olingan, qulflangan) — har biri Badge ro'yxati, ta'rif tartibida."""
    hammasi = list((await session.execute(select(Badge).order_by(Badge.id))).scalars())
    bor = await _berilgan_kodlar(session, user)
    olingan = [b for b in hammasi if b.code in bor]
    qulf = [b for b in hammasi if b.code not in bor]
    return olingan, qulf
