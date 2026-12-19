# -*- coding: utf-8 -*-
"""Bazadagi bitta jadvalni Excel faylga chiqaradi (admin uchun).

Nega jadval BITTALAB. Bazada 30 dan ortiq jadval bor, eng kattasida
36 mingdan ko'p qator. Hammasini bitta kitobga solish fayl hajmini ham,
yasash vaqtini ham keraksiz oshiradi — admin amalda bir vaqtda bitta
jadvalga qaraydi.

Nega xom `.db` yetmaydi. Botdagi «Baza faylini olish» SQLite faylini
yuboradi — uni ochish uchun alohida dastur kerak. Excel esa telefonda
ham ochiladi: saralash, filtr, izlash darrov ishlaydi.
"""
from __future__ import annotations

import io
import re
from datetime import date, datetime
from decimal import Decimal

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

SARLAVHA = PatternFill("solid", fgColor="DDEBF7")

# Excel bitta katakka 32 767 belgidan ko'pini olmaydi. Savol matni va
# LaTeX yechimlari shu chegaraga yetishi mumkin, shuning uchun kesamiz —
# aks holda openpyxl butun faylni yasay olmay to'xtaydi.
KATAK_CHEGARA = 32_000
KESILDI = "… [kesildi]"

# Boshqaruv belgilari (\x00-\x08 va h.k.) xlsx uchun yaroqsiz. Ular
# odatda import paytida PDF dan tushib qolgan chiqindi bo'ladi.
YAROQSIZ = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

# Bir chiqarishda beriladigan eng ko'p qator. Chegaraga yetilsa fayl
# baribir yasaladi, faqat oxiri kesiladi va admin bu haqda ogohlantiriladi.
QATOR_CHEGARA = 200_000


def _katak(qiymat):
    """Bitta qiymatni Excel qabul qiladigan ko'rinishga keltiradi."""
    if qiymat is None or isinstance(qiymat, (int, float, bool, Decimal)):
        return qiymat
    if isinstance(qiymat, (datetime, date)):
        # Vaqt mintaqasi bor sana openpyxl'ni yiqitadi — mintaqani olib
        # tashlaymiz, baza baribir UTC da yozadi.
        if isinstance(qiymat, datetime) and qiymat.tzinfo is not None:
            return qiymat.replace(tzinfo=None)
        return qiymat
    if isinstance(qiymat, (bytes, bytearray, memoryview)):
        return "<%d bayt>" % len(bytes(qiymat))
    matn = YAROQSIZ.sub("", str(qiymat))
    if len(matn) > KATAK_CHEGARA:
        matn = matn[:KATAK_CHEGARA] + KESILDI
    return matn


async def jadvallar(session: AsyncSession) -> list[tuple[str, int]]:
    """Jadval nomlari va qator soni — menyuni chizish uchun."""
    nomlar = [r[0] for r in (await session.execute(text(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"))).all()]
    natija = []
    for nom in nomlar:
        soni = (await session.execute(
            text('SELECT COUNT(*) FROM "%s"' % nom))).scalar() or 0
        natija.append((nom, soni))
    return natija


async def yasa(session: AsyncSession, jadval: str) -> tuple[bytes, int, bool]:
    """Jadvalni xlsx baytlariga aylantiradi.

    Qaytaradi: (fayl baytlari, yozilgan qator soni, kesildimi).
    """
    natija = await session.execute(
        text('SELECT * FROM "%s" LIMIT :n' % jadval),
        {"n": QATOR_CHEGARA + 1})
    ustunlar = list(natija.keys())
    qatorlar = natija.all()
    kesildi = len(qatorlar) > QATOR_CHEGARA
    if kesildi:
        qatorlar = qatorlar[:QATOR_CHEGARA]

    kitob = Workbook(write_only=False)
    varaq = kitob.active
    varaq.title = jadval[:31]                 # Excel varaq nomi 31 belgi

    varaq.append(ustunlar)
    for katak in varaq[1]:
        katak.font = Font(bold=True)
        katak.fill = SARLAVHA
        katak.alignment = Alignment(horizontal="center", vertical="center")
    varaq.freeze_panes = "A2"

    for qator in qatorlar:
        varaq.append([_katak(q) for q in qator])

    # Kenglik sarlavha uzunligiga qarab — matnli ustunlar baribir uzun,
    # ularni odam o'zi kengaytiradi.
    for i, nom in enumerate(ustunlar, start=1):
        varaq.column_dimensions[get_column_letter(i)].width = \
            min(max(len(str(nom)) + 2, 10), 40)

    if qatorlar:
        varaq.auto_filter.ref = "A1:%s%d" % (
            get_column_letter(len(ustunlar)), len(qatorlar) + 1)

    xotira = io.BytesIO()
    kitob.save(xotira)
    return xotira.getvalue(), len(qatorlar), kesildi


def fayl_nomi(jadval: str) -> str:
    return "%s_%s.xlsx" % (jadval, datetime.utcnow().strftime("%Y%m%d_%H%M"))
