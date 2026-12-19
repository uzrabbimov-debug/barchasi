# -*- coding: utf-8 -*-
"""Obuna va sotuv yozish — bitta tranzaksiyada.

NEGA BITTA JOYDA. Sotuv besh narsani birdan o'zgartiradi: mijoz,
sotuv yozuvi, fan obunasi, eski `users.premium_*` maydonlari va
audit. Ular handler ichida yozilsa, yarim yozilib qolgan holat
paydo bo'lishi mumkin edi — mijoz bor, sotuv bor, obuna yo'q. Bu
yerda hammasi bir `flush` oqimida bo'ladi va xatoda chaqiruvchi
`rollback` qiladi.

ESKI MAYDONLAR YANGILANADI. `users.premium_until` va
`users.premium_subject_id` o'chirilmagan va butun bot ular orqali
«premiummi» deb tekshiradi (`test_engine.is_premium`). Yangi obuna
yozilganda ular ham yangilanadi — aks holda odam pul to'lab,
botda hech narsa ochilmagan bo'lardi. Ya'ni yangi jadval eski
tizimning USTIGA qo'shiladi, o'rniga emas.

Eski maydon faqat BITTA fanni ko'taradi. Bir odamda ikki fan
obunasi bo'lsa, `premium_until` eng KECH tugaydiganini oladi va
`premium_subject_id` o'shanikini ko'rsatadi — eski kod uchun eng
kam zarar keltiradigan yaqinlashtirish. To'liq manzara yangi
jadvalda va yangi ekranlar o'sha yerdan o'qiydi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select

from bot.database import User
from bot.models_sotuv import (Customer, Sale, Tariff, UserSubjectSubscription)

# Obuna manbai
MANBA_SOTUV = "sale"
MANBA_QOLDA = "manual_admin"


# ─────────────────────────── telefon ───────────────────────────

def telefon_normal(xom: str) -> str:
    """«90 123 45 67», «901234567», «+998901234567» → «+998901234567».

    Bo'sh satr qaytsa — raqam yaroqsiz. Bir ko'rinishga keltirish
    shart: aks holda bitta odam ro'yxatda ikki marta chiqadi va
    «bu mijoz bormi» degan tekshiruv ishlamaydi.
    """
    raqam = re.sub(r"\D", "", xom or "")
    if len(raqam) == 9:
        raqam = "998" + raqam
    if len(raqam) == 12 and raqam.startswith("998"):
        return "+" + raqam
    return ""


def pul(son: int) -> str:
    """199000 → «199 000 so'm»."""
    return f"{int(son or 0):,}".replace(",", " ") + " so'm"


def sana(dt: Optional[datetime]) -> str:
    return dt.strftime("%d.%m.%Y") if dt else "—"


# ─────────────────────────── tariflar ───────────────────────────

async def tariflar(session, subject_id: Optional[int] = None,
                   admin_uchun: bool = False) -> list[Tariff]:
    """Faol tariflar — BAZADAN.

    `admin_uchun=False` bo'lsa `admin_only` tariflar chiqmaydi:
    o'quvchi 55 kunlik bepul tarifni o'zi ola olmasin.
    """
    so = select(Tariff).where(Tariff.is_active == True)  # noqa: E712
    if not admin_uchun:
        so = so.where(Tariff.admin_only == False)  # noqa: E712
    qatorlar = list((await session.execute(so.order_by(Tariff.order))).scalars().all())
    if subject_id is None:
        return qatorlar
    # Fanga xos tarif bo'lsa — o'sha; bo'lmasa umumiylar.
    fanga_xos = [t for t in qatorlar if t.subject_id == subject_id]
    # Fanga xos tariflar (masalan intensiv) UMUMIYLAR bilan birga chiqadi.
    return fanga_xos + [t for t in qatorlar if t.subject_id is None]


async def tarif_top(session, tariff_id: int) -> Optional[Tariff]:
    return (await session.execute(
        select(Tariff).where(Tariff.id == tariff_id))).scalar_one_or_none()


# ─────────────────────────── mijoz ───────────────────────────

async def mijoz_top_yoki_yarat(session, first_name: str, last_name: str,
                               phone: str) -> Customer:
    """Telefon bo'yicha izlaydi, topilmasa yaratadi.

    Telefon UNIKAL EMAS (jadvalda `unique` yo'q): eski ma'lumotda
    bir raqam ikki odamga yozilgan bo'lishi mumkin va ko'chirma
    ularni jimgina birlashtirib yuborishi noto'g'ri bo'lardi.
    Shuning uchun bu yerda «birinchi mos kelgani» olinadi, dublikat
    esa qo'lda birlashtiriladi.
    """
    mijoz = None
    if phone:
        mijoz = (await session.execute(
            select(Customer).where(Customer.phone == phone)
            .order_by(Customer.id))).scalars().first()

    if mijoz is None:
        mijoz = Customer(first_name=first_name or "", last_name=last_name or "",
                         phone=phone or None)
        session.add(mijoz)
        await session.flush()
    else:
        # Ism to'ldirilmagan eski yozuvni to'ldiramiz, lekin
        # mavjud ismni ALMASHTIRMAYMIZ.
        if first_name and not mijoz.first_name:
            mijoz.first_name = first_name
        if last_name and not mijoz.last_name:
            mijoz.last_name = last_name

    # Telegram hisobi topilsa — bog'laymiz. Topilmasa NULL qoladi
    # va keyin telefon orqali bog'lanadi.
    if mijoz.user_id is None and phone:
        u = (await session.execute(
            select(User).where(User.phone == phone))).scalars().first()
        if u is not None:
            mijoz.user_id = u.id
    return mijoz


async def telegram_bogla(session, mijoz: Customer) -> Optional[User]:
    """Mijozni telefon bo'yicha Telegram hisobiga bog'laydi."""
    if mijoz.user_id:
        return (await session.execute(
            select(User).where(User.id == mijoz.user_id))).scalar_one_or_none()
    if not mijoz.phone:
        return None
    u = (await session.execute(
        select(User).where(User.phone == mijoz.phone))).scalars().first()
    if u is not None:
        mijoz.user_id = u.id
    return u


# ─────────────────────────── obuna ───────────────────────────

@dataclass
class ObunaNatijasi:
    obuna: UserSubjectSubscription
    boshlandi: datetime
    tugaydi: datetime
    uzaytirildi: bool


async def _faol_obuna(session, user_id: Optional[int], customer_id: Optional[int],
                      subject_id: int) -> Optional[UserSubjectSubscription]:
    """Shu fandagi faol obuna (bo'lsa)."""
    so = select(UserSubjectSubscription).where(
        UserSubjectSubscription.subject_id == subject_id,
        UserSubjectSubscription.status == "active",
        UserSubjectSubscription.ends_at > datetime.utcnow(),
    )
    if user_id:
        so = so.where(UserSubjectSubscription.user_id == user_id)
    elif customer_id:
        so = so.where(UserSubjectSubscription.customer_id == customer_id)
    else:
        return None
    return (await session.execute(
        so.order_by(UserSubjectSubscription.ends_at.desc()))).scalars().first()


async def obuna_ber(session, *, subject_id: int, kunlar: int,
                    user_id: Optional[int] = None,
                    customer_id: Optional[int] = None,
                    tariff_id: Optional[int] = None,
                    source: str = MANBA_QOLDA,
                    sale_id: Optional[int] = None,
                    granted_by: Optional[int] = None) -> ObunaNatijasi:
    """Obuna ochadi yoki UZAYTIRADI.

    Uzaytirish muhim: faol obunasi bor odam yana to'lasa, yangi
    muddat bugundan emas, MAVJUD tugash sanasidan boshlanishi kerak
    — aks holda u to'lagan kunlarining bir qismini yo'qotadi.

    Yozuv `flush` qilinadi, `commit` QILINMAYDI: chaqiruvchi butun
    sotuvni bitta tranzaksiyada yopadi.
    """
    hozir = datetime.utcnow()
    mavjud = await _faol_obuna(session, user_id, customer_id, subject_id)

    if mavjud is not None:
        boshlandi = mavjud.starts_at
        mavjud.ends_at = mavjud.ends_at + timedelta(days=kunlar)
        mavjud.updated_at = hozir
        if tariff_id:
            mavjud.tariff_id = tariff_id
        if sale_id:
            mavjud.sale_id = sale_id
        # Manba yangilanadi: oxirgi harakat nima bo'lganini ko'rsatadi.
        mavjud.source = source
        if granted_by:
            mavjud.granted_by = granted_by
        if user_id and not mavjud.user_id:
            mavjud.user_id = user_id
        if customer_id and not mavjud.customer_id:
            mavjud.customer_id = customer_id
        obuna = mavjud
        uzaytirildi = True
    else:
        obuna = UserSubjectSubscription(
            user_id=user_id, customer_id=customer_id, subject_id=subject_id,
            tariff_id=tariff_id, starts_at=hozir,
            ends_at=hozir + timedelta(days=kunlar),
            status="active", source=source, sale_id=sale_id,
            granted_by=granted_by)
        session.add(obuna)
        boshlandi = hozir
        uzaytirildi = False

    await session.flush()

    if user_id:
        await _eski_maydonlarni_yangila(session, user_id)

    return ObunaNatijasi(obuna=obuna, boshlandi=boshlandi,
                         tugaydi=obuna.ends_at, uzaytirildi=uzaytirildi)


async def _eski_maydonlarni_yangila(session, user_id: int) -> None:
    """`users.premium_until` / `premium_subject_id` ni moslashtiradi.

    Butun eski kod «premiummi» degan savolga shu ikki maydondan
    javob oladi. Yangi obuna yozilib, ular yangilanmasa — odam pul
    to'lab, botda hech narsa ochilmagan bo'lardi.

    Eng KECH tugaydigan faol obuna olinadi: eski model bitta sanani
    ko'taradi va odamning haqi bor kunini qisqartirmaslik kerak.
    """
    u = (await session.execute(
        select(User).where(User.id == user_id))).scalar_one_or_none()
    if u is None:
        return

    eng_kech = (await session.execute(
        select(UserSubjectSubscription)
        .where(UserSubjectSubscription.user_id == user_id,
               UserSubjectSubscription.status == "active",
               UserSubjectSubscription.ends_at > datetime.utcnow())
        .order_by(UserSubjectSubscription.ends_at.desc())
    )).scalars().first()

    if eng_kech is None:
        return

    # Faqat UZAYTIRAMIZ. Eski sanani qisqartirish — ma'lumot
    # yo'qotish bilan barobar: boshqa yo'l bilan berilgan obuna
    # (promokod, qo'lda) shu maydonda turgan bo'lishi mumkin.
    if u.premium_until is None or eng_kech.ends_at > u.premium_until:
        u.premium_until = eng_kech.ends_at
        u.premium_subject_id = eng_kech.subject_id
    if (u.role or "free") == "free":
        u.role = "premium"


async def faol_obunalar(session, user_id: int) -> list[UserSubjectSubscription]:
    """Odamning barcha faol obunalari — fan kesimida."""
    return list((await session.execute(
        select(UserSubjectSubscription)
        .where(UserSubjectSubscription.user_id == user_id,
               UserSubjectSubscription.status == "active",
               UserSubjectSubscription.ends_at > datetime.utcnow())
        .order_by(UserSubjectSubscription.ends_at.desc())
    )).scalars().all())


# ─────────────────────────── sotuv ───────────────────────────

@dataclass
class SotuvNatijasi:
    sale: Sale
    mijoz: Customer
    obuna: ObunaNatijasi
    user: Optional[User]


async def sotuv_qayd(session, *, first_name: str, last_name: str, phone: str,
                     subject_id: int, product: str, product_name: Optional[str],
                     amount_paid: int, payment_method: Optional[str],
                     note: Optional[str], sales_admin_id: Optional[int],
                     tariff: Optional[Tariff] = None, kunlar: Optional[int] = None,
                     receipt_file_id: Optional[str] = None,
                     receipt_kind: Optional[str] = None,
                     created_at: Optional[datetime] = None):
    """Faqat SOTUV yozuvi — obuna OCHILMAYDI va UZAYTIRILMAYDI.

    Kitob (qo'llanma) sotuvi uchun va chatlardan eski sotuvlarni
    import qilish uchun: u o'quvchilarga ruxsat allaqachon qo'lda
    berilgan, qayta obuna berish muddatni ikki baravar uzaytirardi.
    `commit` QILINMAYDI.
    """
    mijoz = await mijoz_top_yoki_yarat(session, first_name, last_name, phone)
    await telegram_bogla(session, mijoz)
    sale = Sale(
        customer_id=mijoz.id, user_id=mijoz.user_id, subject_id=subject_id,
        tariff_id=tariff.id if tariff else None,
        amount_paid=int(amount_paid or 0), payment_method=payment_method,
        payment_status="paid", sales_admin_id=sales_admin_id,
        note=note or None, receipt_file_id=receipt_file_id,
        receipt_kind=receipt_kind, days=kunlar,
        product=product, product_name=product_name,
    )
    if created_at is not None:
        sale.created_at = created_at
    session.add(sale)
    await session.flush()
    return sale, mijoz


async def sotuv_yoz(session, *, first_name: str, last_name: str, phone: str,
                    subject_id: int, tariff: Tariff, amount_paid: int,
                    payment_method: Optional[str], note: Optional[str],
                    sales_admin_id: int, kunlar: Optional[int] = None,
                    receipt_file_id: Optional[str] = None,
                    receipt_kind: Optional[str] = None) -> SotuvNatijasi:
    """Mijoz + sotuv + obuna — bitta oqimda.

    `commit` QILINMAYDI. Chaqiruvchi commit qiladi yoki xatoda
    rollback: yarim yozilgan sotuv qolmasin.
    """
    mijoz = await mijoz_top_yoki_yarat(session, first_name, last_name, phone)
    u = await telegram_bogla(session, mijoz)

    sale = Sale(
        customer_id=mijoz.id,
        user_id=mijoz.user_id,
        subject_id=subject_id,
        tariff_id=tariff.id,
        amount_paid=int(amount_paid or 0),
        payment_method=payment_method,
        payment_status="paid",
        sales_admin_id=sales_admin_id,
        note=note or None,
        receipt_file_id=receipt_file_id,
        receipt_kind=receipt_kind,
        days=int(kunlar or tariff.days),
        product="kurs",
        product_name=tariff.name,
    )
    session.add(sale)
    await session.flush()

    obuna = await obuna_ber(
        session, subject_id=subject_id, kunlar=int(kunlar or tariff.days),
        user_id=mijoz.user_id, customer_id=mijoz.id, tariff_id=tariff.id,
        source=MANBA_SOTUV, sale_id=sale.id, granted_by=sales_admin_id)

    return SotuvNatijasi(sale=sale, mijoz=mijoz, obuna=obuna, user=u)
