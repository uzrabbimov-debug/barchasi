# -*- coding: utf-8 -*-
"""Mock natijalarini Excel'ga chiqarish (o'qituvchi/admin uchun).

Ikki varaq:

  **Umumiy** — har qatnashchi bir qator: o'rin, ism, telefon, ball, foiz,
  daraja, to'g'ri/noto'g'ri/javobsiz, sarflangan vaqt, yakunlagan sana.

  **Savol kesimi** — qatorlar qatnashchilar, ustunlar topshiriqlar
  (1, 2, … 36a, 36b …). Katakda javobning o'zi, rangi esa holatni
  ko'rsatadi: yashil — to'g'ri, qizil — noto'g'ri, kulrang — javobsiz.
  Oxirgi qator har topshiriq bo'yicha to'g'ri javob foizini beradi —
  qaysi savol qiyin kelgani shu yerdan darrov ko'rinadi.

Nega Excel. Botdagi ro'yxat ko'rish uchun, Excel esa ishlash uchun:
saralash, filtr, jurnalga ko'chirish, ota-onaga yuborish.
"""
from __future__ import annotations

import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy.ext.asyncio import AsyncSession

from bot.mock_models import MockTest
from bot.services import mock_store as store

# Ranglar — holat bir qarashda ko'rinsin
YASHIL = PatternFill("solid", fgColor="C6EFCE")
QIZIL = PatternFill("solid", fgColor="FFC7CE")
KULRANG = PatternFill("solid", fgColor="EDEDED")
SARLAVHA = PatternFill("solid", fgColor="DDEBF7")

RANG = {"togri": YASHIL, "xato": QIZIL, "bosh": KULRANG}


def _sarlavha_yoz(varaq, sarlavhalar: list[str]) -> None:
    varaq.append(sarlavhalar)
    for katak in varaq[1]:
        katak.font = Font(bold=True)
        katak.fill = SARLAVHA
        katak.alignment = Alignment(horizontal="center", vertical="center",
                                    wrap_text=True)
    varaq.freeze_panes = "A2"


def _kenglik(varaq, kengliklar: dict[int, int]) -> None:
    for ustun, kenglik in kengliklar.items():
        varaq.column_dimensions[get_column_letter(ustun)].width = kenglik


async def yasa(session: AsyncSession, mock: MockTest) -> bytes:
    """Excel faylni bayt sifatida qaytaradi."""
    qatnashchilar = await store.qatnashchilar(session, mock.id)
    items = await store.slotlar(session, mock.id)
    poz = store.pozitsiyalar_yasa(items)
    belgilar = [p.belgi for p in poz]

    kitob = Workbook()

    # ── Varaq 1: umumiy ────────────────────────────────────────────────
    umumiy = kitob.active
    umumiy.title = "Umumiy"
    _sarlavha_yoz(umumiy, [
        "O'rin", "Ism", "Telefon", "Ball", "Foiz", "Daraja",
        "To'g'ri", "Noto'g'ri", "Javobsiz", "Vaqt", "Yakunlagan",
    ])
    for q in qatnashchilar:
        umumiy.append([
            q["orin"], q["ism"], q["telefon"], q["ball"], q["percent"],
            q["daraja"], q["togri"], q["xato"], q["bosh"],
            f"{q['sekund'] // 60}:{q['sekund'] % 60:02d}",
            q["yakunlagan"].strftime("%d.%m.%Y %H:%M") if q["yakunlagan"] else "",
        ])
    _kenglik(umumiy, {1: 6, 2: 26, 3: 16, 4: 8, 5: 8, 6: 8,
                      7: 9, 8: 10, 9: 10, 10: 9, 11: 17})

    # ── Varaq 2: savol kesimi ──────────────────────────────────────────
    kesim = kitob.create_sheet("Savol kesimi")
    _sarlavha_yoz(kesim, ["Ism"] + belgilar)

    # Har topshiriq bo'yicha to'g'ri javoblar sanog'i
    togri_sanoq = {b: 0 for b in belgilar}

    for q in qatnashchilar:
        javoblar = await store.qatnashchi_javoblari(session, q["urinish_id"])
        xarita = {j["belgi"]: j for j in javoblar}
        qator = [q["ism"]]
        for belgi in belgilar:
            j = xarita.get(belgi)
            qator.append((j or {}).get("javob") or "—")
            if j and j["holat"] == "togri":
                togri_sanoq[belgi] += 1
        kesim.append(qator)

        # Ranglash
        satr = kesim.max_row
        for i, belgi in enumerate(belgilar, start=2):
            j = xarita.get(belgi)
            if j:
                kesim.cell(row=satr, column=i).fill = RANG.get(j["holat"], KULRANG)

    # Yakuniy qator: to'g'ri javob foizi
    if qatnashchilar:
        foiz_qator = ["To'g'ri ishlagan, %"]
        for belgi in belgilar:
            foiz_qator.append(round(100 * togri_sanoq[belgi] / len(qatnashchilar)))
        kesim.append(foiz_qator)
        for katak in kesim[kesim.max_row]:
            katak.font = Font(bold=True)

    _kenglik(kesim, {1: 26})
    for i in range(2, len(belgilar) + 2):
        kesim.column_dimensions[get_column_letter(i)].width = 9

    xotira = io.BytesIO()
    kitob.save(xotira)
    return xotira.getvalue()


def fayl_nomi(mock: MockTest) -> str:
    tozalangan = "".join(ch if ch.isalnum() or ch in "-_" else "_"
                         for ch in (mock.slug or mock.name))
    return f"{tozalangan}_natijalar.xlsx"
