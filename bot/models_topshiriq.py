# -*- coding: utf-8 -*-
"""📌 Kunlik topshiriq — mutaxassis premium o'quvchilarga beradi (10.10.2026).

Mutaxassis botda bitta umumiy topshiriq yozadi. Bot uni fokus guruhga
HAR O'QUVCHI UCHUN ALOHIDA xabar qilib chiqaradi: umumiy matn + shu
o'quvchining zaif mavzusi + kunlik test maqsadi. O'quvchi «✅ Bajardim»
ni bosadi, mutaxassis esa natijani (holat, bugun ishlagan testlari,
aniqligi) botdan ko'radi.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text, BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base


class KunlikTopshiriq(Base):
    __tablename__ = "kunlik_topshiriqlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(Integer, index=True)
    author_tg_id: Mapped[int] = mapped_column(BigInteger)
    matn: Mapped[str] = mapped_column(Text)
    sana: Mapped[str] = mapped_column(String(10), index=True)      # YYYY-MM-DD (Toshkent)
    maqsad_test: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TopshiriqIjro(Base):
    __tablename__ = "topshiriq_ijrolari"

    id: Mapped[int] = mapped_column(primary_key=True)
    topshiriq_id: Mapped[int] = mapped_column(Integer, index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    shaxsiy: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    holat: Mapped[str] = mapped_column(String(16), default="berildi")   # berildi | bajarildi
    bajarildi_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    chat_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    msg_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
