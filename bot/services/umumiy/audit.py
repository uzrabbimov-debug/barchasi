# -*- coding: utf-8 -*-
"""Audit yozuvi — «kim, qachon, nimani o'zgartirdi» degan YAGONA nuqta.

MUAMMO (reviewer, 71-band). `admin_audit_log` jadvali bor edi, lekin
unga faqat analitika KO'RISHLARI yozilardi (`analitika/kirish.py`).
Ya'ni eng muhim harakatlar — rol berish/olib qo'yish, premium berish,
obunani bekor qilish, kontentni tasdiqlash yoki rad etish — hech qayerda
qolmasdi. Nizo chiqqanda «kim qildi» degan savolga javob yo'q edi.

QOIDA. Har bir O'ZGARTIRUVCHI admin harakati shu modul orqali
yoziladi. Yozuv MUVAFFAQIYATLI o'zgarishdan KEYIN, lekin ayni
tranzaksiya ichida qo'yiladi: o'zgarish qaytsa audit ham qaytadi,
ya'ni bo'lmagan ish haqida yolg'on yozuv qolmaydi.

Audit yozuvi ASOSIY ishni buzmaydi: yozishda xato chiqsa u faqat
log'ga tushadi — rol berish audit tufayli bekor bo'lmaydi.
"""
from __future__ import annotations

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

log = logging.getLogger(__name__)

# ── Harakat nomlari (40 belgigacha) ──
ROL_BERILDI = "rol_berildi"
ROL_OLINDI = "rol_olindi"
FAN_BIRIKTIRILDI = "fan_biriktirildi"
FAN_OLINDI = "fan_olindi"
PREMIUM_BERILDI = "premium_berildi"
OBUNA_BEKOR = "obuna_bekor"
KONTENT_YUBORILDI = "kontent_yuborildi"
KONTENT_TASDIQ = "kontent_tasdiq"
KONTENT_RAD = "kontent_rad"
EXCEL_YUKLANDI = "excel_yuklandi"
EXCEL_EKSPORT = "excel_eksport"
MIGRATSIYA = "migratsiya"


async def _ichki_id(session: AsyncSession, kim: int) -> Optional[int]:
    """Telegram ID ni `users.id` ga aylantiradi (FK shuni kutadi).

    Admin bazada o'quvchi sifatida yo'q bo'lishi mumkin (faqat
    `staff_roles` da) — unda `None` qaytadi va yozuv `admin_id` siz
    yoziladi, ya'ni harakat baribir yo'qolmaydi.
    """
    from bot.database import User

    if not kim:
        return None
    # Ba'zi chaqiriqlar allaqachon ichki id beradi.
    agar = (await session.execute(
        select(User.id).where(User.tg_user_id == int(kim)))).scalar_one_or_none()
    if agar:
        return int(agar)
    bor = (await session.execute(
        select(User.id).where(User.id == int(kim)))).scalar_one_or_none()
    return int(bor) if bor else None


async def yoz(session: AsyncSession, *, kim: int, harakat: str,
              kim_uchun: Optional[int] = None,
              fan_id: Optional[int] = None,
              izoh: Optional[dict] = None) -> bool:
    """Audit qatorini qo'yadi. `flush` qilinadi, `commit` QILINMAYDI.

    Commit ni chaqiruvchi qiladi — shunda audit asosiy o'zgarish bilan
    bitta tranzaksiyada bo'ladi.
    """
    from bot.models_analitika import AdminAuditLog

    # SAVEPOINT: audit yozuvi yiqilsa FAQAT o'zi qaytadi. Oddiy
    # `flush` da xato butun sessiyani `PendingRollbackError` ga
    # qamab qo'yardi — ya'ni audit asosiy ishni o'ldirardi. Eski
    # bazalarda `admin_id` hali NOT NULL bo'lishi mumkin; shunda
    # yozuv tushmaydi, lekin rol berish davom etadi.
    try:
        async with session.begin_nested():
            session.add(AdminAuditLog(
                admin_id=await _ichki_id(session, kim),
                action=str(harakat)[:40],
                target_user_id=int(kim_uchun) if kim_uchun else None,
                target_subject_id=int(fan_id) if fan_id else None,
                metadata_json=izoh or None,
            ))
        return True
    except Exception as e:  # audit asosiy ishni yiqitmaydi
        log.warning("Audit yozilmadi (%s): %s", harakat, e)
        return False


async def tarix(session: AsyncSession, *, kim: Optional[int] = None,
                kim_uchun: Optional[int] = None, soni: int = 50) -> list:
    """Oxirgi yozuvlar — yangisi birinchi."""
    from bot.models_analitika import AdminAuditLog

    shart = []
    if kim:
        ichki = await _ichki_id(session, kim)
        shart.append(AdminAuditLog.admin_id == ichki)
    if kim_uchun:
        shart.append(AdminAuditLog.target_user_id == int(kim_uchun))
    return list((await session.execute(
        select(AdminAuditLog).where(*shart)
        .order_by(AdminAuditLog.id.desc()).limit(int(soni)))).scalars().all())
