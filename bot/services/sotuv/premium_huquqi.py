# -*- coding: utf-8 -*-
"""Premium kirish — FAN kesimida, yagona savol: `has_premium_access(user, subject_id)`.

NEGA (PROMPT 2, 17.09.2026). Premium tekshiruvlarining deyarli hammasi
o'quvchining TANLAGAN fanini (`users.current_subject_id`) tekshirardi,
resursning fanini emas. Tanlangan fanni esa o'quvchi o'zi almashtiradi
yoki callback/API'ga boshqa fanning `topic_id` sini yuboradi — ya'ni
matematika obunachisi fizika videosini ochardi. Endi resursni beradigan
joy uning O'Z fanini uzatadi.

MANBALAR (ikkalasi ham, hech biri toraytirilmaydi — to'lagan odamning
kirishini yopish mumkin emas, bkz. `obuna-fanga-boglangan` xotirasi):

    users.premium_until + premium_subject_id   eski maydon; subject NULL = hamma fan
    user_subject_subscriptions (status=active)  har fanga alohida obuna

Ikkinchisi sinxron o'qib bo'lmaydi, shuning uchun `yukla` uni har
yangilanishda `user` ga yopishtiradi (`UserMiddleware`, Mini App
`get_db_user`). Yuklanmagan bo'lsa faqat eski maydon ishlaydi.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import select

_KESH = "_obuna_fanlari_keshi"


async def yukla(session, user) -> frozenset[int]:
    """Faol fan obunalari (`user_subject_subscriptions`) — keshga."""
    from bot.models_sotuv import UserSubjectSubscription as S

    uid = getattr(user, "id", None)
    fanlar: frozenset[int] = frozenset()
    if uid:
        hozir = datetime.utcnow()
        qatorlar = (await session.execute(
            select(S.subject_id).where(
                S.user_id == uid,
                S.status == "active",
                S.ends_at > hozir,
            ))).scalars().all()
        fanlar = frozenset(int(f) for f in qatorlar if f)
    try:
        setattr(user, _KESH, fanlar)
    except Exception:
        pass
    return fanlar


def _jamoa(user) -> bool:
    from bot.services import rollar

    return rollar.jamoa_mi(user)


def has_premium_access(user, subject_id: Optional[int]) -> bool:
    """Shu FANNING pullik resursi ochiqmi.

    `subject_id` — RESURSNING fani (mavzu, qism, test, mock). Noma'lum
    bo'lsa (`None`) faqat barcha fanli obuna yoki xodim o'tadi.
    """
    if user is None:
        return False
    if _jamoa(user):
        return True

    fan = None
    if subject_id is not None:
        try:
            fan = int(subject_id)
        except (TypeError, ValueError):
            return False

    muddat = getattr(user, "premium_until", None)
    if not (muddat and muddat > datetime.utcnow()):
        # Eski maydon — «premium bormi» ning bosh kaliti. Admin premiumni
        # olib qo'yganda (`adv:revoke_prem`) faqat shu maydon tozalanadi;
        # jadvaldagi obuna qatori qolib ketsa ham kirish OCHILMAYDI.
        return False

    ochiq = getattr(user, "premium_subject_id", None)
    if not ochiq:
        return True                         # eski / to'liq tarif: hamma fan
    if fan is None:
        return False
    if int(ochiq) == fan:
        return True
    # Bir odamda ikki fan obunasi: eski maydon faqat eng kech tugaydiganini
    # saqlaydi, ikkinchisi jadvaldan olinadi.
    kesh = getattr(user, _KESH, None)
    return bool(kesh and fan in kesh)
