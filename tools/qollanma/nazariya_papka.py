# -*- coding: utf-8 -*-
"""Qo'llanma varaqlarini MAVZU PAPKALARIGA joylaydi.

Foydalanuvchi talabi (2026-09-04): `fanlar/tarix/nazariya/` ichida
har mavzu uchun alohida papka ochilsin va PDF o'sha yerda saqlansin;
papka nomi EXCELDAGIDEK bo'lsin.

PAPKA NOMI QAYERDAN OLINADI. Varaq JSON'ida `excel_id` maydoni bor
va u `Tarix_..._DARSLIK.xlsx` ning «Mavzular» varag'idagi ID ustuniga
to'g'ri keladi. Nom shu qatordagi «Qism mavzu» katagidan AYNAN
ko'chiriladi — JSON'dagi `mavzu` sarlavhasidan emas, chunki unda
«6-Mavzu: » kabi prefiks bor va u Excel bilan mos tushmaydi.

NOM O'ZGARTIRILMAYDI, faqat fayl tizimi taqiqlagan belgilar
almashtiriladi (`\\ / : * ? " < > |`). Windows papka nomi nuqta yoki
bo'shliq bilan tugay olmaydi — u ham kesiladi. Boshqa hech narsa
tegilmaydi: apostrof (`o‘`) va tire nom qanday bo'lsa shunday qoladi.

    python tools/qollanma/nazariya_papka.py --korish
    python tools/qollanma/nazariya_papka.py
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[2]
JSON_PAPKA = ILDIZ / "data" / "qollanma"
VARAQLAR = ILDIZ / "data" / "qollanma_varaqlari"
EXCEL = ILDIZ / "Tarix_Milliy_Sertifikat_Mavzular_savol_turlari_DARSLIK.xlsx"
NISHON = ILDIZ / "fanlar" / "tarix" / "nazariya"

TAQIQ = re.compile(r'[\\/:*?"<>|]')


def excel_mavzulari() -> dict[int, dict]:
    """ID -> {bolim, mavzu, qism_mavzu}."""
    wb = openpyxl.load_workbook(EXCEL, read_only=True)
    ws = wb["Mavzular"]
    natija: dict[int, dict] = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or r[0] is None:
            continue
        try:
            nomer = int(r[0])
        except (TypeError, ValueError):
            continue
        natija[nomer] = {"bolim": r[1] or "", "mavzu": r[2] or "",
                         "qism_mavzu": (r[3] or "").strip()}
    wb.close()
    return natija


def papka_nomi(nom: str) -> str:
    return TAQIQ.sub("-", nom).rstrip(" .")


def rejalar() -> list[dict]:
    """Har varaq uchun (manba PDF, nishon papka) rejasi."""
    mavzular = excel_mavzulari()
    reja = []
    for yol in sorted(JSON_PAPKA.glob("*.json")):
        d = json.loads(yol.read_text(encoding="utf-8"))
        nomer = d.get("excel_id")
        pdf = VARAQLAR / (d["fayl"] + ".pdf")
        qator = {"json": yol.name, "pdf": pdf, "excel_id": nomer,
                 "papka": "", "xato": ""}
        if nomer is None:
            qator["xato"] = "JSON'da excel_id yo'q"
        elif nomer not in mavzular:
            qator["xato"] = "Excel'da %s ID topilmadi" % nomer
        elif not pdf.exists():
            qator["xato"] = "PDF yasalmagan"
        else:
            qator["papka"] = papka_nomi(mavzular[nomer]["qism_mavzu"])
        reja.append(qator)
    return reja


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--korish", action="store_true",
                   help="hech narsa yozmaydi, faqat rejani ko'rsatadi")
    a = p.parse_args(argv)

    reja = rejalar()
    kochirildi = 0
    for q in reja:
        if q["xato"]:
            print("!! %-34s %s" % (q["json"], q["xato"]))
            continue
        nishon = NISHON / q["papka"]
        print("%2s  %-46s <- %s" % (q["excel_id"], q["papka"][:46],
                                    q["pdf"].name))
        if a.korish:
            continue
        nishon.mkdir(parents=True, exist_ok=True)
        shutil.copy2(q["pdf"], nishon / q["pdf"].name)
        kochirildi += 1

    if a.korish:
        print("\n(--korish: hech narsa yozilmadi)")
    else:
        print("\n%d ta varaq joylandi -> %s" % (kochirildi, NISHON))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
