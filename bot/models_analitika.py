# -*- coding: utf-8 -*-
"""Admin analytics v2 — foydalanuvchi faoliyati jurnali.

NIMA UCHUN ALOHIDA JADVAL. Akademik natija (`test_attempts`,
`mock_attempts`, `user_topic_progress`) — kanonik manba, u
takrorlanmaydi. Bu yerda faqat NAVIGATSIYA: qaysi tugma bosildi,
qaysi ekrandan qaysi ekranga o'tildi, sessiya qachon boshlandi.

SQL DEFAULT QO'YILGAN. `init_db` yaratgan jadvalda standart qiymat
faqat Pythonda bo'lib, xom `INSERT` li ko'chirma `NOT NULL` bilan
yiqilgan edi (13.09.2026). Shuning uchun har `NOT NULL` ustunda
`server_default` bor — jadvalni kim yaratgan bo'lsa ham bir xil.

Erkin matn SAQLANMAYDI: `button_text` faqat tugma yozuvi,
`metadata_json` faqat tuzilgan qiymatlar (`bot/services/analitika/jurnal.py`).
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (JSON, BigInteger, Boolean, DateTime, ForeignKey, Index, Integer, String,
                        UniqueConstraint, text)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base

_HOZIR = text("CURRENT_TIMESTAMP")


class UserSession(Base):
    """30 daqiqa harakatsizlikdan keyin yangi sessiya boshlanadi."""
    __tablename__ = "user_sessions"

    session_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    source: Mapped[str] = mapped_column(
        String(10), nullable=False, default="BOT", server_default=text("'BOT'"))
    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    __table_args__ = (
        Index("ix_user_sessions_user_last", "user_id", "last_activity_at"),
        Index("ix_user_sessions_last", "last_activity_at"),
    )


class UserEvent(Base):
    """Bitta foydalanuvchi harakati (tugma, javob natijasi, buyruq)."""
    __tablename__ = "user_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    session_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    event_time: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)

    source: Mapped[str] = mapped_column(
        String(10), nullable=False, default="BOT", server_default=text("'BOT'"))

    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    topic_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    test_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    question_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mock_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    screen: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    previous_screen: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)

    event_type: Mapped[str] = mapped_column(String(32), nullable=False)

    button_text: Mapped[Optional[str]] = mapped_column(String(96), nullable=True)
    button_code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    previous_button: Mapped[Optional[str]] = mapped_column(String(96), nullable=True)

    result: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    app_version: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)

    __table_args__ = (
        Index("ix_user_events_user_time", "user_id", "event_time"),
        Index("ix_user_events_type_time", "event_type", "event_time"),
        Index("ix_user_events_subject_time", "subject_id", "event_time"),
        Index("ix_user_events_user_subject_time", "user_id", "subject_id", "event_time"),
        Index("ix_user_events_session", "session_id"),
        Index("ix_user_events_time", "event_time"),
    )


class AdminAuditLog(Base):
    """Admin analytics ichida kim nimani ko'rgani."""
    __tablename__ = "admin_audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(40), nullable=False)
    target_user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    target_subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("ix_admin_audit_admin_time", "admin_id", "timestamp"),
        Index("ix_admin_audit_target_time", "target_user_id", "timestamp"),
    )


class AdminReportSetting(Base):
    """Admin × fan × hisobot turi sozlamasi. Qator yo'q — rol sukuti (`hisobot_yetkazish.sukut`).

    `subject_id=0` — fanga tegishli bo'lmagan qator (umumiy taqqoslash, yuborish vaqti):
    SQLite UNIQUE da NULL lar takrorlanadi, 0 esa takrorlanmaydi.
    """
    __tablename__ = "admin_report_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    subject_id: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    report_type: Mapped[str] = mapped_column(String(16), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("1"))
    send_time: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)

    __table_args__ = (
        UniqueConstraint("tg_user_id", "subject_id", "report_type", name="uq_admin_report_setting"),
    )


class AdminReportDelivery(Base):
    """Yuborilgan hisobot auditi. `delivery_key` UNIQUE — AUTO yuborish bir marta.

    Kalit: admin_tg:rol:fan:tur:davr_turi:davr_boshi. FAILED bo'lsa kalit bo'shatiladi
    (keyingi aylanishda qayta urinadi); MANUAL yuborishda kalit yo'q.
    """
    __tablename__ = "admin_report_deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[str] = mapped_column(String(32), nullable=False)
    admin_tg: Mapped[int] = mapped_column(BigInteger, nullable=False)
    admin_user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    role: Mapped[str] = mapped_column(String(24), nullable=False)
    subject_id: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    report_type: Mapped[str] = mapped_column(String(16), nullable=False)
    period_type: Mapped[str] = mapped_column(String(8), nullable=False)
    period_start: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(12), nullable=False)
    kanal: Mapped[str] = mapped_column(String(8), nullable=False, default="AUTO", server_default=text("'AUTO'"))
    error: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    delivery_key: Mapped[Optional[str]] = mapped_column(String(96), nullable=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, server_default=_HOZIR)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        Index("ix_admin_report_deliveries_admin_time", "admin_tg", "created_at"),
        Index("ix_admin_report_deliveries_subject_type", "subject_id", "report_type", "period_start"),
    )
