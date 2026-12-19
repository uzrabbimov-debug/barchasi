# -*- coding: utf-8 -*-
"""Mini App uchun umumiy bog'liqliklar: autentifikatsiya va foydalanuvchi.

Nega alohida fayl. Bu funksiyalar ilgari `server.py` ichida edi va boshqa
API modullari ularni import qila olmasdi (aylanma import). Endi ikkalasi
ham shu yerdan oladi — nusxa ko'chirish shart emas.
"""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.database import SessionLocal, User, get_or_create_user
from webapp.auth import validate_init_data

log = logging.getLogger(__name__)


class AuthUser(BaseModel):
    tg_id: int
    first_name: Optional[str] = None
    username: Optional[str] = None


async def get_current_user(
    x_telegram_init_data: Optional[str] = Header(None, alias="X-Telegram-Init-Data"),
    x_uzzehn_belgi: Optional[str] = Header(None, alias="X-Uzzehn-Belgi"),
) -> AuthUser:
    """Mini ilova kirishi: Telegram imzosi yoki bot yasagan belgi.

    Asosiy yo'l — `initData` (Telegram imzosi). Lekin amalda u
    bo'lmasligi mumkin: iOS'da ilova fonda saqlanib, qayta ochilganda
    imzosiz kelgan holat kuzatildi (02.09.2026). Shunda bot havolaga
    qo'shgan qisqa muddatli belgi ishlaydi — u ham HMAC bilan
    imzolangan, tashqaridan yasab bo'lmaydi.
    """
    from webapp.auth import tekshir

    if x_telegram_init_data:
        user_data, sabab = tekshir(x_telegram_init_data)
        if user_data:
            return AuthUser(
                tg_id=user_data["id"],
                first_name=user_data.get("first_name"),
                username=user_data.get("username"),
            )
        log.warning("initData rad etildi: %s — belgiga o'tamiz", sabab)

    # Zaxira yo'l: bot yasagan belgi
    if x_uzzehn_belgi:
        from webapp.belgi import tekshir as belgini_tekshir

        tg_id, sabab = belgini_tekshir(x_uzzehn_belgi)
        if tg_id:
            return AuthUser(tg_id=tg_id)
        log.warning("Belgi rad etildi: %s", sabab)
        raise HTTPException(401, f"Kirish tasdiqlanmadi ({sabab})")

    # Dev-only bypass: FAQAT DEV_AUTH_BYPASS=true bo'lsa.
    if settings.DEV_AUTH_BYPASS and settings.admin_ids_list:
        return AuthUser(tg_id=settings.admin_ids_list[0], first_name="Dev")

    if not x_telegram_init_data:
        raise HTTPException(401, "Kirish tasdiqlanmadi (imzo yo'q)")
    raise HTTPException(401, "Kirish tasdiqlanmadi (imzo mos emas)")

async def require_admin(auth: AuthUser = Depends(get_current_user)) -> AuthUser:
    """Faqat admin: ADMIN_IDS ro'yxatida yoki bazada role='admin'."""
    if auth.tg_id in settings.admin_ids_list:
        return auth
    async with SessionLocal() as session:
        u = (await session.execute(
            select(User).where(User.tg_user_id == auth.tg_id)
        )).scalar_one_or_none()
        if u and u.role == "admin":
            return auth
    raise HTTPException(403, "Admin only")


async def get_db_user(auth: AuthUser, session: AsyncSession) -> User:
    user = await get_or_create_user(
        session,
        tg_user_id=auth.tg_id,
        first_name=auth.first_name,
        tg_username=auth.username,
    )
    if auth.tg_id in settings.admin_ids_list and user.role != "admin":
        user.role = "admin"
        await session.commit()
    return user
