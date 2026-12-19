# -*- coding: utf-8 -*-
"""Sotuv va obuna hisobotlari — Excel.

NEGA `baza_excel.py` YETMAYDI. U bitta jadvalni XOM holda chiqaradi:
`sales` varag'ida `customer_id`, `subject_id`, `tariff_id` degan
raqamlar turadi va ular bilan ishlab bo'lmaydi. Bu yerdagi hisobot
esa BOG'LANGAN: mijoz ismi, telefoni, Telegram hisobi, fan nomi,
tarifning standart narxi va yonida REAL to'langan summa, obuna
sanalari va kim sotgani — bitta qatorda.

FAN VA DAVR SUZGICHI. Bosh admin butun tizimni ko'radi; fan admini
va sotuv admini esa faqat o'z fanini — `fan_idlari` shuning uchun
majburiy parametr (`None` = chegara yo'q).
"""
from __future__ import annotations

import io
from datetime import datetime, timedelta
from typing import Iterable, Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import func, select

from bot.database import Subject, User
from bot.models_sotuv import (Customer, Sale, Tariff, TOLOV_NOMLARI,
                              UserSubjectSubscription)

SARLAVHA = PatternFill("solid", fgColor="DDEBF7")

# Davrlar — ekranda ham, hisobotda ham AYNAN shu ro'yxat.
DAVRLAR = (
    ("bugun", "Bugun", 1),
    ("7", "7 kun", 7),
    ("30", "30 kun", 30),
    ("90", "90 kun", 90),
    ("hammasi", "Barchasi", None),
)
DAVR_NOMLARI = {kod: nom for kod, nom, _ in DAVRLAR}


def davr_boshi(kod: str) -> Optional[datetime]:
    kunlar = next((k for c, _n, k in DAVRLAR if c == kod), None)
    if kunlar is None:
        return None
    hozir = datetime.utcnow()
    if kunlar == 1:
        return hozir.replace(hour=0, minute=0, second=0, microsecond=0)
    return hozir - timedelta(days=kunlar)


def _varaq(wb: Workbook, nom: str, sarlavhalar: list[str], qatorlar: list[list]):
    ws = wb.create_sheet(nom[:31])
    ws.append(sarlavhalar)
    for katak in ws[1]:
        katak.font = Font(bold=True)
        katak.fill = SARLAVHA
        katak.alignment = Alignment(vertical="center")
    for q in qatorlar:
        ws.append(q)
    for i, sarlavha in enumerate(sarlavhalar, start=1):
        eng_uzun = max([len(str(sarlavha))]
                       + [len(str(q[i - 1])) for q in qatorlar[:200]] or [10])
        ws.column_dimensions[get_column_letter(i)].width = min(45, max(10, eng_uzun + 2))
    ws.freeze_panes = "A2"
    return ws


async def _sotuv_qatorlari(session, fan_idlari: Optional[Iterable[int]],
                           boshi: Optional[datetime],
                           sales_admin_id: Optional[int] = None) -> list[list]:
    """Buyurtmadagi ustunlar — birortasi tushib qolmasin."""
    so = (select(Sale, Customer, Subject, Tariff, User)
          .join(Customer, Customer.id == Sale.customer_id)
          .outerjoin(Subject, Subject.id == Sale.subject_id)
          .outerjoin(Tariff, Tariff.id == Sale.tariff_id)
          .outerjoin(User, User.id == Customer.user_id))
    if fan_idlari is not None:
        so = so.where(Sale.subject_id.in_(list(fan_idlari) or [-1]))
    if boshi is not None:
        so = so.where(Sale.created_at >= boshi)
    if sales_admin_id is not None:
        so = so.where(Sale.sales_admin_id == sales_admin_id)

    qatorlar = []
    for sale, mijoz, fan, tarif, u in (await session.execute(
            so.order_by(Sale.created_at.desc()))).all():
        # Obuna sanalari — shu sotuvdan kelib chiqqani.
        obuna = (await session.execute(
            select(UserSubjectSubscription)
            .where(UserSubjectSubscription.sale_id == sale.id))).scalars().first()
        admin = (await session.execute(
            select(User).where(User.id == sale.sales_admin_id))).scalar_one_or_none()

        qatorlar.append([
            sale.id,
            sale.created_at,
            fan.name_uz_lat if fan else sale.subject_id,
            mijoz.first_name,
            mijoz.last_name,
            mijoz.phone or "",
            u.tg_user_id if u else "",
            (u.tg_username or "") if u else "",
            tarif.name if tarif else "",
            tarif.price if tarif else "",
            sale.amount_paid,
            TOLOV_NOMLARI.get(sale.payment_method or "", sale.payment_method or ""),
            obuna.starts_at if obuna else "",
            obuna.ends_at if obuna else "",
            (admin.first_name or str(admin.tg_user_id)) if admin else "",
            sale.note or "",
            "kitob" if sale.product == "kitob" else "kurs",
            sale.product_name or (tarif.name if tarif else ""),
            sale.days or "",
            "bor" if sale.receipt_file_id else "",
        ])
    return qatorlar


SOTUV_USTUNLARI = [
    "sale_id", "sana", "fan", "ism", "familiya", "telefon",
    "telegram_user_id", "telegram_username", "tarif", "standart_narx",
    "real_tolangan_summa", "payment_method", "subscription_start",
    "subscription_end", "sales_admin", "note",
    "mahsulot", "mahsulot_nomi", "muddat_kun", "chek",
]


async def sotuvlar(session, *, fan_idlari: Optional[Iterable[int]] = None,
                   davr: str = "hammasi",
                   sales_admin_id: Optional[int] = None) -> tuple[bytes, int]:
    """Sotuvlar hisoboti. Qaytaradi: (fayl, qatorlar soni)."""
    boshi = davr_boshi(davr)
    qatorlar = await _sotuv_qatorlari(session, fan_idlari, boshi, sales_admin_id)

    wb = Workbook()
    wb.remove(wb.active)
    _varaq(wb, "Sotuvlar", SOTUV_USTUNLARI, qatorlar)

    # Fan kesimi — bosh admin eng avval shuni ko'radi.
    kesim = await fan_kesimi(session, fan_idlari, davr)
    _varaq(wb, "Fanlar kesimi",
           ["fan", "sotuv_soni", "summa", "ortacha_chek", "aktiv_obuna"],
           [[k["nom"], k["soni"], k["summa"], k["ortacha"], k["obuna"]]
            for k in kesim])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue(), len(qatorlar)


async def obunalar(session, *, fan_idlari: Optional[Iterable[int]] = None
                   ) -> tuple[bytes, int]:
    """Faol obunalar — fan kesimida."""
    so = (select(UserSubjectSubscription, User, Subject, Tariff)
          .outerjoin(User, User.id == UserSubjectSubscription.user_id)
          .outerjoin(Subject, Subject.id == UserSubjectSubscription.subject_id)
          .outerjoin(Tariff, Tariff.id == UserSubjectSubscription.tariff_id)
          .where(UserSubjectSubscription.status == "active"))
    if fan_idlari is not None:
        so = so.where(UserSubjectSubscription.subject_id.in_(list(fan_idlari) or [-1]))

    qatorlar = []
    for ob, u, fan, tarif in (await session.execute(
            so.order_by(UserSubjectSubscription.ends_at.desc()))).all():
        qatorlar.append([
            ob.id,
            fan.name_uz_lat if fan else ob.subject_id,
            (u.first_name or "") if u else "",
            (u.tg_user_id if u else ""),
            (u.phone or "") if u else "",
            tarif.name if tarif else "",
            ob.starts_at, ob.ends_at, ob.status, ob.source,
            ob.sale_id or "",
        ])

    wb = Workbook()
    wb.remove(wb.active)
    _varaq(wb, "Obunalar",
           ["id", "fan", "ism", "telegram_user_id", "telefon", "tarif",
            "boshlanish", "tugash", "holat", "manba", "sale_id"], qatorlar)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue(), len(qatorlar)


async def sotuv_adminlari(session, *, fan_idlari: Optional[Iterable[int]] = None,
                          davr: str = "hammasi") -> tuple[bytes, int]:
    """Kim qancha sotgan."""
    boshi = davr_boshi(davr)
    so = (select(Sale.sales_admin_id, func.count(Sale.id),
                 func.coalesce(func.sum(Sale.amount_paid), 0))
          .group_by(Sale.sales_admin_id))
    if fan_idlari is not None:
        so = so.where(Sale.subject_id.in_(list(fan_idlari) or [-1]))
    if boshi is not None:
        so = so.where(Sale.created_at >= boshi)

    qatorlar = []
    for admin_id, soni, summa in (await session.execute(so)).all():
        u = (await session.execute(
            select(User).where(User.id == admin_id))).scalar_one_or_none()
        qatorlar.append([
            admin_id,
            (u.first_name or "") if u else "",
            (u.tg_user_id if u else ""),
            soni, summa, int(summa / soni) if soni else 0,
        ])
    qatorlar.sort(key=lambda q: q[4], reverse=True)

    wb = Workbook()
    wb.remove(wb.active)
    _varaq(wb, "Sotuv adminlari",
           ["user_id", "ism", "telegram_user_id", "sotuv_soni", "summa",
            "ortacha_chek"], qatorlar)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue(), len(qatorlar)


async def fan_kesimi(session, fan_idlari: Optional[Iterable[int]] = None,
                     davr: str = "hammasi") -> list[dict]:
    """Fan bo'yicha: sotuv soni, summa, o'rtacha chek, aktiv obuna."""
    boshi = davr_boshi(davr)
    so = (select(Sale.subject_id, func.count(Sale.id),
                 func.coalesce(func.sum(Sale.amount_paid), 0))
          .group_by(Sale.subject_id))
    if fan_idlari is not None:
        so = so.where(Sale.subject_id.in_(list(fan_idlari) or [-1]))
    if boshi is not None:
        so = so.where(Sale.created_at >= boshi)

    natija = []
    for fan_id, soni, summa in (await session.execute(so)).all():
        fan = (await session.execute(
            select(Subject).where(Subject.id == fan_id))).scalar_one_or_none()
        obuna = (await session.execute(
            select(func.count(UserSubjectSubscription.id))
            .where(UserSubjectSubscription.subject_id == fan_id,
                   UserSubjectSubscription.status == "active",
                   UserSubjectSubscription.ends_at > datetime.utcnow()))).scalar() or 0
        natija.append({
            "fan_id": fan_id,
            "nom": f"{fan.icon} {fan.name_uz_lat}" if fan else f"fan #{fan_id}",
            "soni": soni,
            "summa": summa,
            "ortacha": int(summa / soni) if soni else 0,
            "obuna": obuna,
        })
    natija.sort(key=lambda k: k["summa"], reverse=True)
    return natija


def fayl_nomi(tur: str, davr: str = "hammasi") -> str:
    vaqt = datetime.now().strftime("%Y%m%d_%H%M")
    return f"uzzehn_{tur}_{davr}_{vaqt}.xlsx"
