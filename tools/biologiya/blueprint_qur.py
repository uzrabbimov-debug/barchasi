# -*- coding: utf-8 -*-
"""Imtihon blueprinti — taksonomiyadan ALOHIDA model.

NEGA ALOHIDA
  Taksonomiya  — NIMANI O'RGANAMIZ (BIO_MS_TAXONOMY_V1)
  Blueprint    — IMTIHONDA NIMA VA QANCHA SO'RALADI (spec01, IV bo'lim)

Ikkisi bir jadvalga qo'shilsa, «mavzu» va «imtihon bandi» aralashib
ketadi: bitta mavzu bir nechta bandda so'ralishi ham, umuman
so'ralmasligi ham mumkin. Shuning uchun blueprint o'z fayliga
chiqariladi, taksonomiyaga esa faqat HAVOLA (id) orqali bog'lanadi.

BOG'LASH USULI (§15)
Har bog'lanish uchun saqlanadi:
  source_section_id     spec01 IV bo'limidagi band tartibi
  taxonomy_section_id   BIO_MS_TAXONOMY_V1 dagi bo'lim id si
  mapping_method        ORDER_MATCH | NAME_MATCH | EXPERT_CONFIRMED
  mapping_confidence    0..1
  review_status         OK | NEEDS_REVIEW

ORDER_MATCH — spec01 da IV va V bo'limlar bir xil tartibda yozilgani.
NAME_MATCH  — band nomining bo'lim matnida uchrash ulushi.
EXPERT_CONFIRMED hozircha yo'q: ekspert tasdig'i keyingi bosqichda.

CHIQISH: `fanlar/biologiya/Biology_Exam_Blueprint_v1.xlsx`

    venv/Scripts/python.exe tools/biologiya/blueprint_qur.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

FAN = ILDIZ / "fanlar" / "biologiya"
PAPKA = FAN / "05_taksonomiya"
CHIQISH = FAN / "Biology_Exam_Blueprint_v1.xlsx"

SPEC = PAPKA / "_spec_taksonomiya.json"
TAKSONOMIYA = PAPKA / "BIO_MS_TAXONOMY_V1.json"

VERSIYA = "BIO_MS_BLUEPRINT_V1"

# spec01, VI bo'lim: O2 topshiriqlarining ball taqsimoti
O2_BALL = {41: 30, 42: 35, 43: 10}

# spec01, IV bo'lim: Y1/Y2/O1 Rash modeli bilan baholanadi
BAHOLASH = {"Y1": "Rash modeli", "Y2": "Rash modeli", "O1": "Rash modeli",
            "O2": "qat'iy ball (30/35/10)"}

# spec01, IV bo'lim: kognitiv daraja
DARAJA = {"Y1": "I (quyi) / II (yuqori)", "Y2": "II (yuqori)",
          "O1": "II (yuqori)", "O2": "II (yuqori)"}


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    from taksonomiya_qur import MOSLIK_CHEGARA, _bandlar, _tasdiq

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    taks = json.loads(TAKSONOMIYA.read_text(encoding="utf-8"))
    matritsa = spec["imtihon_matritsasi"]
    bolimlar = [t for t in taks["tugunlar"] if t["daraja"] == "bolim"]
    jami = sum(m["savol_soni"] for m in matritsa)

    # Bo'lim -> bandlar bog'lanishini teskarisiga aylantiramiz
    bogliq = _bandlar(spec["taksonomiya"], matritsa)
    band_bolim: dict[int, int] = {}
    for i, bandlar in bogliq.items():
        for b in bandlar:
            band_bolim[matritsa.index(b)] = i

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="7030A0")
    ogoh = PatternFill("solid", fgColor="FFF2CC")

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for harf, w in zip("ABCDEFGHIJKLMNOP", kengliklar):
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Blueprint ----------------
    ws = wb.active
    ws.title = "Blueprint"
    jadval(ws, ["blueprint_cell_id", "source_section_id",
                "Spetsifikatsiyadagi nom", "savol_soni", "ulush_%",
                "savol_raqamlari", "savol_turi", "kognitiv_daraja",
                "baholash", "ball", "taxonomy_section_id",
                "taxonomy_section_nom", "mapping_method",
                "mapping_confidence", "review_status", "source"],
           [17, 17, 44, 10, 9, 16, 10, 18, 18, 8, 18, 30, 17, 15, 15, 22])

    for i, m in enumerate(matritsa):
        bidx = band_bolim.get(i)
        bolim = bolimlar[bidx] if bidx is not None else None
        if bolim is None:
            usul, ishonch, holat = None, None, "NEEDS_REVIEW"
        else:
            # Bo'lim matni = bo'lim nomi + uning mavzulari nomlari
            mavzular = [t["nom"] for t in taks["tugunlar"]
                        if t["daraja"] == "mavzu" and t["ota"] == bolim["id"]]
            ishonch = round(_tasdiq(m["bolim"],
                                    bolim["nom"] + " " + " ".join(mavzular)), 2)
            usul = ("ORDER_MATCH + NAME_MATCH" if ishonch >= MOSLIK_CHEGARA
                    else "ORDER_MATCH")
            holat = "OK" if ishonch >= MOSLIK_CHEGARA else "NEEDS_REVIEW"

        raqamlar = m["raqamlar"]
        ball = (sum(O2_BALL.get(r, 0) for r in raqamlar)
                if m["turi"] == "O2" else None)
        ws.append([f"BP{i + 1:02d}", f"spec01.IV.{i + 1:02d}", m["bolim"],
                   m["savol_soni"], round(m["savol_soni"] / jami * 100, 1),
                   f"{raqamlar[0]}-{raqamlar[-1]}" if len(raqamlar) > 1
                   else str(raqamlar[0]),
                   m["turi"], DARAJA.get(m["turi"]), BAHOLASH.get(m["turi"]),
                   ball, bolim["id"] if bolim else None,
                   bolim["nom"] if bolim else None, usul, ishonch, holat,
                   f"spec01.pdf, {m.get('bet')}-bet"])
        if holat != "OK":
            for k in ws[ws.max_row]:
                k.fill = ogoh

    # ---------------- 2. Imtihon qoidalari ----------------
    ws = wb.create_sheet("Imtihon_qoidalari")
    jadval(ws, ["Ko'rsatkich", "Qiymat", "Source"], [40, 46, 26])
    yopiq = sum(m["savol_soni"] for m in matritsa if m["turi"].startswith("Y"))
    ochiq = jami - yopiq
    for k, v in [
        ("Jami topshiriq", jami),
        ("Yopiq (Y1 + Y2)", yopiq),
        ("Ochiq (O1 + O2)", ochiq),
        ("Y1 — bitta to'g'ri javobli yopiq",
         sum(m["savol_soni"] for m in matritsa if m["turi"] == "Y1")),
        ("Y2 — moslashtirish, yopiq",
         sum(m["savol_soni"] for m in matritsa if m["turi"] == "Y2")),
        ("O1 — qisqa javobli ochiq",
         sum(m["savol_soni"] for m in matritsa if m["turi"] == "O1")),
        ("O2 — kengaytirilgan javob (yozma ish)",
         sum(m["savol_soni"] for m in matritsa if m["turi"] == "O2")),
        ("O2 ball taqsimoti", "41→30, 42→35, 43→10; jami 75 ball"),
        ("Y1/Y2/O1 baholash", "Rash (Rasch) modeli"),
        ("Item kalibratsiyasi", "YO'Q — spec04 da faqat rasm "
                                "(Rasch_mapping_report.md)"),
    ]:
        ws.append([k, v, "spec01.pdf"])

    # ---------------- 3. Versiya ----------------
    ws = wb.create_sheet("Versiya")
    jadval(ws, ["Maydon", "Qiymat"], [30, 76])
    for k, v in [
        ("blueprint_versiya", VERSIYA),
        ("taksonomiya_versiya", taks["versiya"]),
        ("taksonomiya_yaratilgan", taks["yaratilgan"]),
        ("manba_fayl", "spec01.pdf"),
        ("manba_sha256", taks["manba_sha256"]),
        ("izoh", "Blueprint va taksonomiya alohida modellar. "
                 "Bog'lanish faqat taxonomy_section_id orqali."),
    ]:
        ws.append([k, v])

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    from openpyxl import load_workbook

    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    wb = load_workbook(yol)
    for ws in wb:
        print(f"   {ws.title:20s} {ws.max_row - 1:3d} qator")
    ws = wb["Blueprint"]
    kerak = sum(1 for r in range(2, ws.max_row + 1)
                if ws.cell(r, 15).value == "NEEDS_REVIEW")
    print(f"   NEEDS_REVIEW band: {kerak}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
