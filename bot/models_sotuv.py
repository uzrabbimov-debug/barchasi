# -*- coding: utf-8 -*-
"""Sotuv, obuna va xodim rollari — yangi modellar.

NEGA ALOHIDA FAYL. `bot/database.py` allaqachon 900 satr va u
o'quv sikli modellarini saqlaydi. Sotuv/rol o'lchami esa mustaqil:
uni o'sha faylga qo'shish ikkalasini ham o'qib bo'lmas holga
keltirardi. `Base` bir xil, ya'ni `create_all` ikkalasini ham
ko'radi — fayl chegarasi faqat odam uchun.

ESKI MODEL JOYIDA QOLADI. `users.premium_until`, `users.role`,
`users.premium_subject_id` va `sotuvlar` jadvali o'chirilmagan va
eski kod ular bilan ishlashda davom etadi. Bu yerdagi jadvallar
ULARNING USTIGA qo'shiladi:

    users.premium_until        bitta sana, bitta fan
    UserSubjectSubscription    har fan uchun alohida obuna

    users.role                 bitta satr, bitta rol
    StaffRole                  bir odamda bir nechta rol

    Sotuv (sotuvlar)           ism + telefon + summa
    Customer → Sale            mijoz, tarif, real to'langan summa,
                               to'lov usuli, kim sotgani

Ko'chirma: `migrations/sotuv_rollar_20260909.py`.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (BigInteger, Boolean, DateTime, Integer, String, Text,
                        UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base

# ─────────────────────────── rollar ───────────────────────────

SUPER_ADMIN = "super_admin"
SUBJECT_ADMIN = "subject_admin"
EXPERT = "expert"
VIDEO_ADMIN = "video_admin"
SALES_ADMIN = "sales_admin"

ROL_NOMLARI = {
    SUPER_ADMIN: "👑 Bosh admin",
    SUBJECT_ADMIN: "🧑‍💼 Fan administratori",
    EXPERT: "🔬 Mutaxassis",
    VIDEO_ADMIN: "🎬 Kontent admin",
    SALES_ADMIN: "💰 Sotuv admini",
}

# Rolning bosh menyudagi tugmasi — «bir odamda ikki rol» ekranida
# aynan shular chiqadi.
ROL_TUGMALARI = {
    SUPER_ADMIN: "👑 Bosh admin",
    SUBJECT_ADMIN: "🧑‍💼 Fan admini",
    EXPERT: "🔬 Mutaxassis",
    VIDEO_ADMIN: "🎬 Kontent",
    SALES_ADMIN: "💰 Sotuv",
}


class StaffRole(Base):
    """Kimda qanday rol bor. Bir odamda bir NECHTA qator bo'ladi.

    `tg_user_id` — YAGONA kalit, `user_id` emas. Sabab: rol odam
    botga kirmasdan OLDIN berilishi mumkin (bosh admin ro'yxatga
    qo'shadi, odam ertaga kiradi). O'shanda `users` da hali qator
    yo'q; `user_id` odam kirganda to'ldiriladi.
    """

    __tablename__ = "staff_roles"
    __table_args__ = (UniqueConstraint("tg_user_id", "role", name="ux_staff_roles"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    role: Mapped[str] = mapped_column(String(24))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class StaffSubjectPermission(Base):
    """Rol + fan + huquqlar.

    `all_subjects=True` bo'lsa `subject_id` NULL bo'ladi va odam
    barcha fanlarda ishlaydi (bosh admin, kontent admini). Aks holda
    huquq AYNAN shu fan bilan chegaralanadi: matematika sotuvchisi
    fizika sotuvlarini ko'rmaydi.
    """

    __tablename__ = "staff_subject_permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    role: Mapped[str] = mapped_column(String(24))
    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    all_subjects: Mapped[bool] = mapped_column(Boolean, default=False)

    can_view_students: Mapped[bool] = mapped_column(Boolean, default=False)
    can_review_tests: Mapped[bool] = mapped_column(Boolean, default=False)
    can_manage_content: Mapped[bool] = mapped_column(Boolean, default=False)
    can_manage_sales: Mapped[bool] = mapped_column(Boolean, default=False)
    can_grant_subscription: Mapped[bool] = mapped_column(Boolean, default=False)
    can_export: Mapped[bool] = mapped_column(Boolean, default=False)
    can_manage_roles: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ─────────────────────────── sotuv ───────────────────────────

class Tariff(Base):
    """Tarif — narx va muddat BAZADA turadi.

    Ilgari `PACKAGES` lug'ati kodda edi: narxni o'zgartirish uchun
    fayl tahrirlanib, bot qayta yuklanishi kerak edi va sotuv
    admini ekranidagi ro'yxat o'quvchi ekranidagidan ajralib
    qolish xavfi bor edi.

    `subject_id` — NULL bo'lsa tarif barcha fanlarga yaraydi.
    """

    __tablename__ = "tariffs"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(128))
    price: Mapped[int] = mapped_column(BigInteger, default=0)
    days: Mapped[int] = mapped_column(Integer, default=30)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # O'quvchi o'zi ola olmaydigan tarif (masalan 55 kunlik bepul).
    admin_only: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    order: Mapped[int] = mapped_column("order", Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Customer(Base):
    """Mijoz — botda hisobi BO'LMASA ham yoziladi.

    `user_id` ataylab ixtiyoriy. Sotuv marketingdan oldin ham
    kiritiladi: admin ism va telefonni yozadi, odam ertaga botga
    kiradi va telefon orqali bog'lanadi. Majburiy bog'lash sotuvni
    kiritishning o'zini imkonsiz qilardi.
    """

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    first_name: Mapped[str] = mapped_column(String(128), default="")
    last_name: Mapped[str] = mapped_column(String(128), default="")
    phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    @property
    def toliq_ism(self) -> str:
        return " ".join(x for x in (self.first_name, self.last_name) if x).strip()


class Sale(Base):
    """Sotuv yozuvi.

    `amount_paid` — REAL to'langan summa, tarif narxi EMAS. Chegirma
    berilgan bo'lsa ikkisi farq qiladi va hisobotda haqiqiy pul
    ko'rinishi kerak; tarifning standart narxi `tariff_id` orqali
    baribir topiladi.

    `legacy_sale_id` — eski `sotuvlar` jadvalidagi qator raqami.
    Ko'chirma shu kalit bo'yicha dublikat yaratmaydi va eski yozuv
    bilan bog'lanish saqlanadi.
    """

    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(Integer, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    subject_id: Mapped[int] = mapped_column(Integer, index=True)
    tariff_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    amount_paid: Mapped[int] = mapped_column(BigInteger, default=0)
    payment_method: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    payment_status: Mapped[str] = mapped_column(String(16), default="paid")

    sales_admin_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    legacy_sale_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # Chek (Telegram file_id) va sotuvdagi haqiqiy muddat (kun) — 10.10.2026.
    receipt_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    receipt_kind: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # Mahsulot: «kurs» (obuna ochiladi) yoki «kitob» (qo'llanma — faqat
    # sotuv yoziladi). Eski yozuvlarda NULL = kurs.
    product: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    product_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


# To'lov usullari — ekranda ham, Excelda ham shu ro'yxat.
TOLOV_USULLARI = (
    ("karta", "💳 Karta"),
    ("naqd", "💵 Naqd"),
    ("click", "🔵 Click"),
    ("payme", "🟢 Payme"),
    ("boshqa", "❓ Boshqa"),
)
TOLOV_NOMLARI = dict(TOLOV_USULLARI)


class UserSubjectSubscription(Base):
    """Obuna — FAN kesimida.

    Bitta odamda parallel holat bo'lishi mumkin:

        Matematika → Premium (30.10 gacha)
        Fizika     → bepul
        Tarix      → Premium (12.12 gacha)

    `users.premium_until` buni ifodalay olmasdi: bitta sana va
    bitta `premium_subject_id`. Eski ustunlar o'chirilmagan va
    ular bilan ishlaydigan kod ishlashda davom etadi; yangi
    ekranlar shu jadvalni o'qiydi.

    `source`:
        sale           — sotuv orqali (sale_id to'ldirilgan)
        manual_admin   — admin qo'lda bergan
        legacy_premium — eski `users.premium_until` dan ko'chirilgan
        promocode      — promokod orqali
    """

    __tablename__ = "user_subject_subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    customer_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    subject_id: Mapped[int] = mapped_column(Integer, index=True)
    tariff_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    starts_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ends_at: Mapped[datetime] = mapped_column(DateTime)

    status: Mapped[str] = mapped_column(String(16), default="active")
    source: Mapped[str] = mapped_column(String(24), default="manual_admin")

    sale_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    granted_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    legacy_key: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


# ─────────────────────── savol nazorati ───────────────────────

# Mutaxassisning qarori.
TASDIQ = "tasdiq"
TUZATISH = "tuzatish"
XATO = "xato"

# «Tuzatish kerak» sabablari — tugmalar shu ro'yxatdan quriladi.
SABABLAR = (
    ("kalit", "🔑 Javob kaliti"),
    ("yechim", "🧮 Yechim"),
    ("matn", "📝 Savol matni"),
    ("rasm", "🖼 Rasm"),
    ("mavzu", "🏷 Mavzu"),
    ("qism", "🧩 Qismiy mavzu"),
    ("usul", "🧠 Usul turi"),
    ("qiyinlik", "📊 Qiyinlik"),
    ("dublikat", "♻️ Dublikat"),
    ("boshqa", "❓ Boshqa"),
)
SABAB_NOMLARI = dict(SABABLAR)


class TestReview(Base):
    """Savol nazorati tarixi — kim, qachon, qanday qaror.

    `tests.reviewed_at` / `reviewed_by` faqat OXIRGI holatni
    saqlaydi. Tarix esa kerak: savol bir marta «xato» deb
    belgilanib, tuzatilgach «tasdiq» olgan bo'lishi mumkin va
    kim nima qilganini keyin ko'rish kerak bo'ladi.
    """

    __tablename__ = "test_reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    test_id: Mapped[int] = mapped_column(Integer, index=True)
    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    reviewer_id: Mapped[int] = mapped_column(Integer, index=True)
    verdict: Mapped[str] = mapped_column(String(16))
    reason: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
