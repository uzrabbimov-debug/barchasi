"""INOVA_mundarija.xlsx ni yasaydi — Fizikaning canonical taksonomiyasi.

Uch varaq:
  Mundarija  — INOVA mundarijasidagi bo'lim va mavzular, bet diapazoni bilan
  Coverage   — har mavzuning tayyorlik holati
  Source_Map — har kontent bo'lagi qaysi manbadan olingani (admin uchun)

Nomlar INOVA mundarijasidan aynan ko'chiriladi — qisqartirilmaydi va
"tuzatilmaydi". Gumonli imlo `Izoh` ustuniga yoziladi.

Ishlatish:  python tools/materials/fizika/inova_excel.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inova_qa import DIAGRAM_MISSING  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
ESKI = FIZIKA / "PREMIUM_INNOVA" / "00_INDEX" / "innova_mundarija.xlsx"
ASL = FIZIKA / "asl"
CHIQISH = FIZIKA / "INOVA_mundarija.xlsx"

SARLAVHA_FON = PatternFill("solid", fgColor="0B1F3A")
SARLAVHA_SHRIFT = Font(color="FFFFFF", bold=True, size=10)

# INOVA mundarijasi ikki darajali: BO'LIM -> raqamlangan mavzu.
# Qismiy mavzu darajasi manbada yo'q, shuning uchun ustun bo'sh qoladi —
# uni model o'zi to'qib to'ldirmaydi.
QISMIY_IZOH = "INOVA mundarijasida qismiy mavzu darajasi yo'q"


def eski_mundarija() -> list[dict]:
    """Tekshirilgan mundarijani (143 mavzu) o'qiydi."""
    varaq = openpyxl.load_workbook(ESKI, read_only=True).active
    qatorlar = []
    for q in varaq.iter_rows(min_row=2, values_only=True):
        if q[0] is None:
            continue
        qatorlar.append(
            {
                "id": q[0],
                "raqam": q[1],
                "bolim": q[2],
                "mavzu": q[3],
                "bet0": q[4],
                "bet1": q[5],
            }
        )
    return qatorlar


def kochirilgan(raqam: int) -> dict | None:
    fayl = ASL / f"{raqam:03d}" / "asl.json"
    return json.loads(fayl.read_text(encoding="utf-8")) if fayl.exists() else None


def varaq_bezash(varaq, kengliklar: list[int]) -> None:
    for katak in varaq[1]:
        katak.fill = SARLAVHA_FON
        katak.font = SARLAVHA_SHRIFT
        katak.alignment = Alignment(vertical="center", wrap_text=True)
    varaq.row_dimensions[1].height = 30
    for i, en in enumerate(kengliklar, start=1):
        varaq.column_dimensions[get_column_letter(i)].width = en
    varaq.freeze_panes = "A2"


def yasa() -> Path:
    mavzular = eski_mundarija()
    kitob = openpyxl.Workbook()

    # ── Mundarija ────────────────────────────────────────────────
    mund = kitob.active
    mund.title = "Mundarija"
    mund.append(["N", "Bo'lim", "Mavzu", "Qismiy mavzu", "Boshlanish beti",
                 "Tugash beti", "INOVA qism/fayl", "Holat", "Izoh"])
    manba_nomi = "Innova to'plam 2023.pdf"
    for qator in mavzular:
        tayyor = kochirilgan(qator["raqam"])
        mund.append([
            qator["raqam"], qator["bolim"], qator["mavzu"], None,
            qator["bet0"], qator["bet1"], manba_nomi,
            "IN_PROGRESS" if tayyor else "NOT_STARTED",
            QISMIY_IZOH,
        ])
    varaq_bezash(mund, [5, 34, 52, 22, 15, 13, 24, 14, 42])

    # ── Coverage ─────────────────────────────────────────────────
    qamrov = kitob.create_sheet("Coverage")
    qamrov.append(["N", "Bo'lim", "Mavzu", "Qismiy mavzu", "Nazariya",
                   "Formula", "Rasm/Sxema", "Original savol soni", "Workbook",
                   "Mutaxassis review", "QA", "Holat",
                   # Chizma ustunlari (22-band): mutaxassis o'lchamni
                   # SMALL/MEDIUM/LARGE qilib qo'lda o'zgartira oladi;
                   # generator `diagram_size_final` ni o'qiydi.
                   "has_diagram", "diagram_asset_count", "diagram_mode",
                   "diagram_size_auto", "diagram_size_expert",
                   "diagram_size_final", "diagram_review_status",
                   "diagram_note",
                   # Ish maydoni: yorliq va tur alohida parametr.
                   # E va F faqat expert ustunida qo'yiladi.
                   "work_area_auto", "work_area_expert", "work_area_final",
                   "work_area_label",
                   "Usul turi / Skill"])
    for qator in mavzular:
        tayyor = kochirilgan(qator["raqam"])
        rasm_soni = (
            sum(len(s.get("rasmlar", [])) for s in tayyor["savollar"]) if tayyor else 0
        )
        naz = (FIZIKA / "nazariya" / f"{qator['raqam']:03d}.json").exists()
        bloklovchi = DIAGRAM_MISSING.get(qator["raqam"], [])
        bloklangan = "DIAGRAM_MISSING / EXPERT_REVIEW_REQUIRED" if bloklovchi else None
        wb = (FIZIKA / "workbook" / f"{qator['raqam']:03d}" /
              f"{qator['raqam']:03d}_workbook.pdf").exists()
        qamrov.append([
            qator["raqam"], qator["bolim"], qator["mavzu"], None,
            "BOR" if naz else "YO'Q",
            "BOR" if naz else "YO'Q",
            rasm_soni,
            tayyor["savollar_soni"] if tayyor else 0,
            "BOR" if wb else "YO'Q",
            "KUTILMOQDA" if wb else "-",
            "AUTO_QA" if wb else "-",
            "PUBLISH_BLOCK" if bloklovchi else
            ("READY_FOR_REVIEW" if wb else "NOT_STARTED"),
            "HA" if rasm_soni else "YO'Q", rasm_soni,
            "ORIGINAL_CROP" if rasm_soni else "NO_DIAGRAM",
            "AUTO", None, "AUTO",
            bloklangan or ("KUTILMOQDA" if rasm_soni else "-"),
            "Chizmasi topilmagan savollar: " + ", ".join(map(str, bloklovchi))
            if bloklovchi else None,
            "AUTO (A-D)", None, "AUTO", "ISHLASH UCHUN JOY",
            # INOVAda qismiy mavzu yo'q; UZZEHN pedagogik usullari
            # shu ustunda saqlanadi va taksonomiyaga aralashmaydi.
            None,
        ])
    varaq_bezash(qamrov, [5, 30, 46, 20, 11, 10, 13, 18, 11, 19, 12, 22,
                          12, 20, 16, 17, 19, 17, 34, 40,
                          14, 17, 16, 24, 22])

    # ── Source_Map ───────────────────────────────────────────────
    # Bu varaq admin/mutaxassis uchun: o'quvchining PDFida manba fayl
    # va bet ko'rsatilmaydi.
    xarita = kitob.create_sheet("Source_Map")
    xarita.append(["content_id", "Bo'lim", "Mavzu", "Qismiy mavzu",
                   "source_file", "source_page_start", "source_page_end",
                   "source_question_no", "source_type"])
    for qator in mavzular:
        tayyor = kochirilgan(qator["raqam"])
        if not tayyor:
            continue
        for savol in tayyor["savollar"]:
            betlar = sorted({r["bet"] for r in savol.get("rasmlar", [])}) or tayyor["betlar"]
            xarita.append([
                f"INNOVA_{qator['raqam']:03d}_S{savol['raqam']:03d}",
                qator["bolim"], qator["mavzu"], None, manba_nomi,
                betlar[0], betlar[-1], savol["raqam"], "INNOVA",
            ])
        if (FIZIKA / "nazariya" / f"{qator['raqam']:03d}.json").exists():
            xarita.append([
                f"UZZEHN_{qator['raqam']:03d}_NAZ", qator["bolim"], qator["mavzu"],
                None, "—", qator["bet0"], qator["bet1"], "—", "UZZEHN",
            ])
    varaq_bezash(xarita, [24, 30, 46, 20, 24, 17, 16, 18, 13])

    kitob.save(CHIQISH)
    return CHIQISH


if __name__ == "__main__":
    yol = yasa()
    kitob = openpyxl.load_workbook(yol)
    print(yol)
    for nom in kitob.sheetnames:
        print(f"  {nom}: {kitob[nom].max_row - 1} qator")
