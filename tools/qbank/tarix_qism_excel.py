# -*- coding: utf-8 -*-
"""«Mavzu va qism mavzular» Excel faylini yasaydi.

NAMUNA — `mavzularboyicha/tarix/6-sinf. Mavzu va qism mavzular.doc`.
Uch daraja, har sinf uchun alohida varaq:

    №  | Katta mavzular              | Mavzu ichidagi qism mavzular
    ───┼────────────────────────────┼──────────────────────────────
    I BO'LIM. Eng qadimgi tuzumdan sivilizatsiya sari
    1  | Qadimgi tarix ildizlari    | QADIMGI TARIXNI O'RGANISH
       |                            | QADIMGI TARIX BO'YICHA MANBALAR
       |                            | ENG QADIMGI TUZUMNI DAVRLASHTIRISH

Manba:
    data/tarix_mundarija.json      — bo'lim va darslar (mundarijadan)
    data/tarix_qism_mavzular.json  — dars ichidagi sarlavhalar

    python tools/qbank/tarix_qism_excel.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_excel as TE  # noqa: E402

QISM = ILDIZ / "data" / "tarix_qism_mavzular.json"
CHIQISH = ILDIZ / "Tarix_Mavzu_va_qism_mavzular.xlsx"

SARLAVHA_FON = PatternFill("solid", fgColor="1F4E79")
BOLIM_FON = PatternFill("solid", fgColor="DCE9D5")
CHEGARA = Border(*[Side(style="thin", color="808080")] * 4)


def _qism_xarita() -> dict:
    """(kitob, dars nomi) -> qism mavzular ro'yxati."""
    if not QISM.exists():
        raise SystemExit("avval: python tools/qbank/tarix_qism_mavzu.py --barchasi")
    xarita = {}
    for r in json.loads(QISM.read_text(encoding="utf-8")):
        for x in r.get("darslar", []):
            xarita[(r["kitob"], x["mavzu"])] = x.get("qism_mavzular", [])
    return xarita


def yoz() -> Path:
    darslar = TE.darslar()
    xarita = _qism_xarita()

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Bo'lim (sinf) bo'yicha guruhlash — har biriga alohida varaq.
    bolimlar: list[str] = []
    for d in darslar:
        if d["bolim"] not in bolimlar:
            bolimlar.append(d["bolim"])

    jami_dars = jami_qism = 0
    for bolim in bolimlar:
        # Varaq nomi 31 belgidan oshmasligi kerak (Excel cheklovi).
        nom = bolim.replace("-sinf. ", " ")[:31]
        ws = wb.create_sheet(nom)
        ws.append(["№", "Katta mavzular", "Mavzu ichidagi qism mavzular"])
        for i, kenglik in enumerate((6, 46, 60), start=1):
            ws.column_dimensions[get_column_letter(i)].width = kenglik
            h = ws.cell(row=1, column=i)
            h.fill = SARLAVHA_FON
            h.font = Font(color="FFFFFF", bold=True)
            h.alignment = Alignment(horizontal="center", vertical="center")

        joriy_bob = None
        raqam = 0
        for d in [x for x in darslar if x["bolim"] == bolim]:
            if d["mavzu"] != joriy_bob:
                joriy_bob = d["mavzu"]
                ws.append([joriy_bob])
                q = ws.max_row
                ws.merge_cells(start_row=q, start_column=1,
                               end_row=q, end_column=3)
                k = ws.cell(row=q, column=1)
                k.fill = BOLIM_FON
                k.font = Font(bold=True)
                k.alignment = Alignment(horizontal="center")
                k.border = CHEGARA

            raqam += 1
            jami_dars += 1
            qismlar = xarita.get((d["kitob"], d["qism_mavzu"]), [])
            jami_qism += len(qismlar)
            birinchi = ws.max_row + 1
            for j, qm in enumerate(qismlar or [""]):
                ws.append([raqam if j == 0 else "",
                           d["qism_mavzu"] if j == 0 else "", qm])
            oxirgi = ws.max_row
            if oxirgi > birinchi:
                for ustun in (1, 2):
                    ws.merge_cells(start_row=birinchi, start_column=ustun,
                                   end_row=oxirgi, end_column=ustun)
            for q in range(birinchi, oxirgi + 1):
                for ustun in (1, 2, 3):
                    yacheyka = ws.cell(row=q, column=ustun)
                    yacheyka.border = CHEGARA
                    yacheyka.alignment = Alignment(
                        vertical="center", wrap_text=True,
                        horizontal="center" if ustun == 1 else "left")
                ws.cell(row=q, column=2).font = Font(bold=True)
        ws.freeze_panes = "A2"

    wb.save(CHIQISH)
    print("Varaqlar: %d,  darslar: %d,  qism mavzular: %d"
          % (len(bolimlar), jami_dars, jami_qism))
    return CHIQISH


if __name__ == "__main__":
    print("Yozildi:", yoz())
