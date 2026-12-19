# -*- coding: utf-8 -*-
"""«Mavzu va qism mavzular» faylini 6-sinf NAMUNASI shaklida yozadi.

NAMUNA — `fanlar/tarix/Namuna/6-sinf. Mavzu va qism mavzular.doc`
(foydalanuvchi, 2026-09-04). Uch ustun, varaq boshida bo'lim nomi:

    №  | Katta mavzular                      | Mavzu ichidagi qism mavzular
       | Eng qadimgi tuzumdan sivilizatsiya  |
    1  | Qadimgi tarix ildizlari             | QADIMGI TARIXNI O'RGANISH
       |                                     | QADIMGI TARIX BO'YICHA MANBALAR
       |                                     | ENG QADIMGI TUZUMNI DAVRLASHTIRISH

Qism mavzular BIR KATAKKA emas, har biri o'z QATORIGA yoziladi va
«Katta mavzular» ustuni bo'sh qoladi — namunadagi shakl shu.

SINF BO'YICHA BIRLASHTIRISH. 7-sinfdan boshlab O'zbekiston va Jahon
tarixi BIR VARAQQA chiqadi: «davri to'g'ri keladi» (foydalanuvchi
qarori 2026-09-04). 6-sinfda esa bitta kitob — Qadimgi dunyo tarixi.
Varaq ichida avval O'zbekiston, keyin Jahon tarixi keladi va har
kitob o'z sarlavha qatori bilan ajratiladi.

    python tools/qbank/tarix_namuna_excel.py
    python tools/qbank/tarix_namuna_excel.py --sinf 7
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_excel as TE  # noqa: E402

QISM_MAVZULAR = ILDIZ / "data" / "tarix_qism_mavzular.json"
CHIQISH = ILDIZ / "Tarix_Mavzu_va_qism_mavzular_YANGI.xlsx"

SARLAVHA_FON = PatternFill("solid", fgColor="1F4E79")
SARLAVHA_SHRIFT = Font(color="FFFFFF", bold=True, size=11)
BOLIM_FON = PatternFill("solid", fgColor="DDEBF7")
BOLIM_SHRIFT = Font(bold=True, size=11)

USTUNLAR = [("№", 6), ("Katta mavzular", 56), ("Mavzu ichidagi qism mavzular", 62)]


def kitoblar() -> list[dict]:
    """Qism mavzu natijasi — sinf va kurs tartibida.

    Tartib `tarix_excel.KITOB` jadvalidan olinadi: sinf o'sish
    bo'yicha, sinf ichida avval O'zbekiston, keyin Jahon tarixi.
    """
    xom = json.loads(QISM_MAVZULAR.read_text(encoding="utf-8"))
    natija = []
    for k in xom:
        belgi = TE.KITOB.get(k["kitob"])
        if not belgi:
            print("!! KITOB jadvalida yo'q:", k["kitob"][:52])
            continue
        if not k.get("darslar"):
            continue
        sinf, kurs, nom = belgi
        natija.append({"sinf": sinf, "kurs": kurs, "nom": nom,
                       "kitob": k["kitob"], "darslar": k["darslar"]})
    natija.sort(key=lambda d: (d["sinf"], d["kurs"]))
    return natija


def _varaq(wb, nom: str):
    ws = wb.create_sheet(nom[:31])
    ws.append([u for u, _ in USTUNLAR])
    for i, (_, kenglik) in enumerate(USTUNLAR, start=1):
        ws.column_dimensions[get_column_letter(i)].width = kenglik
        h = ws.cell(row=1, column=i)
        h.fill = SARLAVHA_FON
        h.font = SARLAVHA_SHRIFT
        h.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    return ws


def _kitobni_yoz(ws, kitob: dict) -> tuple[int, int]:
    """Bitta kitobni varaqqa yozadi. (dars soni, qism mavzu soni)."""
    ws.append(["", kitob["nom"], ""])
    for ustun in range(1, len(USTUNLAR) + 1):
        katak = ws.cell(row=ws.max_row, column=ustun)
        katak.fill = BOLIM_FON
        katak.font = BOLIM_SHRIFT

    dars_soni = qism_soni = 0
    for i, x in enumerate(kitob["darslar"], start=1):
        qm = x.get("qism_mavzular") or []
        ws.append([i, x["mavzu"], qm[0] if qm else ""])
        ws.cell(row=ws.max_row, column=2).alignment = Alignment(wrap_text=True)
        # Qolgan qism mavzular «Katta mavzular» ustuni BO'SH holda
        # o'z qatoriga tushadi — namunadagi shakl aynan shunday.
        for q in qm[1:]:
            ws.append(["", "", q])
        dars_soni += 1
        qism_soni += len(qm)
    return dars_soni, qism_soni


def yoz(kitoblar_royxati: list[dict]) -> Path:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Sinf bo'yicha guruhlash: 7-sinfdan boshlab O'zbekiston va Jahon
    # bitta varaqda. Guruhlash sinf raqami bo'yicha, kitob nomi
    # bo'yicha emas — nomlar kitobdan kitobga o'zgaradi.
    sinflar: dict[int, list[dict]] = {}
    for k in kitoblar_royxati:
        sinflar.setdefault(k["sinf"], []).append(k)

    jami_dars = jami_qism = 0
    for sinf in sorted(sinflar):
        guruh = sinflar[sinf]
        ws = _varaq(wb, "%d-sinf" % sinf)
        for k in guruh:
            d, q = _kitobni_yoz(ws, k)
            jami_dars += d
            jami_qism += q
            print("   %-34s %3d dars, %4d qism mavzu" % (k["nom"], d, q))

    wb.save(CHIQISH)
    print("\nJami: %d dars, %d qism mavzu" % (jami_dars, jami_qism))
    return CHIQISH


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sinf", type=int, help="faqat shu sinf")
    a = p.parse_args(argv)

    ks = kitoblar()
    if a.sinf:
        ks = [k for k in ks if k["sinf"] == a.sinf]
        if not ks:
            raise SystemExit("%d-sinf uchun ma'lumot yo'q" % a.sinf)
    print("Yozilmoqda:")
    print("Yozildi:", yoz(ks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
