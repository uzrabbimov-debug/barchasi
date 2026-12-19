# -*- coding: utf-8 -*-
"""📚 Kitoblar moduli — darslik va qo'llanmalarni Mini App ichida o'qish (04.10.2026).

Jadvallar (hammasi YANGI — mavjud jadvallarga tegilmaydi):

    books              — kitob kartasi (fan, sinf, nom, holat, tartib, kirish siyosati)
    book_assets        — fayllar (PDF, muqova) VERSIYALARI bilan: almashtirishda eski fayl
                         o'chirilmaydi, faqat `is_current=0` bo'ladi (safe replacement)
    user_book_progress — har o'quvchining har kitobdagi joyi (oxirgi bet, foiz, tugatilgan)
    book_access        — individual ruxsatlar (kelajakdagi INDIVIDUAL_PURCHASE/PAID uchun)
    book_access_log    — kim qachon qaysi kitobni ochdi (suiiste'mol monitoringi)

Kirish siyosati (`books.access_policy`): hozir faqat 'free' ishlatiladi. 'paid', 'premium',
'individual' qiymatlari ARXITEKTURA uchun — narx belgilanmagan, to'lov ulanmagan, mavjud
Premium obunalariga tegilmaydi (`bot/services/kitob/ruxsat.py`).

Fayllar PUBLIC papkada emas: `storage_path` — yopiq ombor ildiziga nisbatan yo'l
(`bot/services/kitob/ombor.py`), Mini App faqat avtorizatsiyali API orqali oladi.

`server_default` ataylab qo'yilgan: `init_db` yaratgan jadvalda SQL DEFAULT bo'lmasa xom
INSERT jimgina yiqiladi (init_db NOT NULL tuzog'i).
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func, text,
)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base

HOLATLAR = ("draft", "published", "archived")
SIYOSATLAR = ("free", "paid", "premium", "individual")


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    grade: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cover_asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    pdf_asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    page_count: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    status: Mapped[str] = mapped_column(String(16), default="draft", server_default=text("'draft'"), index=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    access_policy: Mapped[str] = mapped_column(String(16), default="free", server_default=text("'free'"))
    # Manba izi (repo ichidagi asl fayl yoki «admin_upload») — kontent qayerdan kelganini bilish uchun
    source_ref: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # TEST/STAGING fixture — production kontent bilan aralashmasin, ro'yxatlarda ko'rinmaydi
    is_test_fixture: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow,
                                                 server_default=func.now())


class BookAsset(Base):
    __tablename__ = "book_assets"
    __table_args__ = (UniqueConstraint("book_id", "kind", "version", name="uq_book_asset_versiya"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    kind: Mapped[str] = mapped_column(String(16))                 # 'pdf' | 'cover'
    version: Mapped[int] = mapped_column(Integer, default=1, server_default=text("1"))
    storage_path: Mapped[str] = mapped_column(Text)              # yopiq ombor ildiziga nisbatan
    mime: Mapped[str] = mapped_column(String(64))
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    sha256: Mapped[str] = mapped_column(String(64))
    page_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))
    created_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)   # tg_id
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now())


class UserBookProgress(Base):
    __tablename__ = "user_book_progress"
    __table_args__ = (UniqueConstraint("user_id", "book_id", name="uq_user_book_progress"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    last_page: Mapped[int] = mapped_column(Integer, default=1, server_default=text("1"))
    total_pages: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    progress_percent: Mapped[float] = mapped_column(Float, default=0.0, server_default=text("0"))
    last_opened_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now())


class BookAccess(Base):
    """Individual ruxsat (kelajak: sotib olish, sovg'a). Hozir hech kim yozmaydi."""
    __tablename__ = "book_access"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    source: Mapped[str] = mapped_column(String(32), default="manual", server_default=text("'manual'"))
    granted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now())
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class BookAccessLog(Base):
    """O'qish sessiyasi ochilgan har safar bitta qator (har bet so'rovi emas)."""
    __tablename__ = "book_access_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    book_id: Mapped[int] = mapped_column(Integer, index=True)
    asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ip: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, server_default=func.now(),
                                                 index=True)
