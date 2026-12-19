# -*- coding: utf-8 -*-
"""OCR natijasini Excelga chiqaradi (blok darajasida, to'liq metadata).

Har blok uchun §6 talab qilgan maydonlar saqlanadi:
  source_book, edition_year, source_page, pdf_page, paragraph_no,
  ocr_text, verified_text, ocr_status, ocr_reviewed_by,
  ocr_reviewed_at, ocr_note

`verified_text` bo'sh: uni faqat ekspert to'ldiradi. `ocr_status`
barcha qatorlarda `OCR_DRAFT`.

RASM VA SXEMALAR
Sahifadagi chizma va rasmlar OCR matniga QO'SHILMAYDI. Ular
`Rasmlar` varag'ida alohida sanaladi va `IMAGE_LABEL_REVIEW`
bayrog'i bilan chiqadi: rasm ichidagi yozuv kerak bo'lsa, u alohida
ko'rikdan o'tadi.

    venv/Scripts/python.exe tools/biologiya/ocr_hisobot.py drs06a 2017
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
OCR_PAPKA = FAN / "06_ocr"

# Sahifa raqami blokidan kitob betini aniqlash uchun
FAQAT_SON = re.compile(r"^\s*(\d{1,3})\s*$")


def _mundarija(kitob: str) -> list[dict]:
    yol = OCR_PAPKA / f"{kitob}_mundarija.json"
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else []


def _paragraf(bet: int, mund: list[dict]) -> dict | None:
    eng = None
    for b in mund:
        if b["kitob_bet"] and b["kitob_bet"] <= bet:
            if eng is None or b["kitob_bet"] >= eng["kitob_bet"]:
                eng = b
    return eng


def _kitob_beti(y: dict) -> int | None:
    """Sahifa oyog'idagi raqam — kitobning o'z bet raqami."""
    nomzod = []
    for b in y["bloklar"]:
        m = FAQAT_SON.match(b["normal_text"])
        if m:
            nomzod.append(int(m.group(1)))
    # PDF betiga eng yaqin nomzod (kolontitulda boshqa sonlar ham bo'ladi)
    if not nomzod:
        return None
    return min(nomzod, key=lambda n: abs(n - y["pdf_bet"]))


def qur(kitob: str, yil: int) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    papka = OCR_PAPKA / kitob
    fayllar = sorted(papka.glob("p*.json"))
    if not fayllar:
        raise SystemExit(f"OCR natijasi yo'q: {papka}")
    mund = _mundarija(kitob)
    chiqish = FAN / f"Biology_OCR_{int(kitob[3:5])}_{yil}.xlsx"

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="264478")
    qizil = PatternFill("solid", fgColor="FFC7CE")
    sariq = PatternFill("solid", fgColor="FFEB9C")

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(kengliklar):
            harf = chr(ord("A") + i) if i < 26 else "A" + chr(ord("A") + i - 26)
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Bloklar ----------------
    ws = wb.active
    ws.title = "OCR_Blocks"
    jadval(ws, ["source_book", "edition_year", "source_page", "pdf_page",
                "paragraph_no", "paragraph_nom", "block_no", "ocr_text",
                "normal_text", "verified_text", "ishonch", "sifat",
                "normalizatsiya", "xavf", "ocr_status", "ocr_reviewed_by",
                "ocr_reviewed_at", "ocr_note"],
           [12, 12, 11, 9, 12, 30, 9, 56, 56, 46, 9, 8, 34, 44, 12, 15, 15,
            30])

    betlar, past, xavfli = [], 0, 0
    for yol in fayllar:
        y = json.loads(yol.read_text(encoding="utf-8"))
        kitob_bet = _kitob_beti(y)
        par = _paragraf(kitob_bet or y["pdf_bet"], mund)
        n_past = n_xavf = 0
        for b in y["bloklar"]:
            if b["sifat"] == "LOW":
                n_past += 1
            if b["xavf"]:
                n_xavf += 1
            ws.append([kitob, yil, kitob_bet, y["pdf_bet"],
                       par["belgi"] if par else None,
                       par["nom"] if par else None,
                       b["no"], b["ocr_text"], b["normal_text"],
                       b["verified_text"], b["ishonch"], b["sifat"],
                       "; ".join(b["ozgarish"])[:200],
                       "; ".join(b["xavf"])[:200],
                       y["ocr_status"], y["ocr_reviewed_by"],
                       y["ocr_reviewed_at"], y["ocr_note"]])
            if b["sifat"] == "LOW":
                ws.cell(ws.max_row, 12).fill = qizil
            elif b["xavf"]:
                ws.cell(ws.max_row, 14).fill = sariq
        past += n_past
        xavfli += n_xavf
        betlar.append({"pdf": y["pdf_bet"], "kitob": kitob_bet,
                       "blok": len(y["bloklar"]), "past": n_past,
                       "xavf": n_xavf, "chizma": y["sahifadagi_chizma"],
                       "rasm": y["sahifadagi_rasm"],
                       "par": par["belgi"] if par else None})

    # ---------------- 2. Betlar ----------------
    ws = wb.create_sheet("Pages")
    jadval(ws, ["pdf_page", "source_page", "paragraph_no", "bloklar",
                "LOW blok", "xavfli blok", "chizma", "rasm",
                "review_required", "sabab"],
           [10, 12, 12, 10, 10, 12, 9, 8, 17, 50])
    korik = 0
    for b in betlar:
        sabab = []
        if b["past"]:
            sabab.append(f"{b['past']} ta LOW blok")
        if b["xavf"] >= 3:
            sabab.append(f"{b['xavf']} ta xavfli blok")
        if b["kitob"] != b["pdf"]:
            sabab.append("bet raqami PDF beti bilan mos emas")
        kerak = bool(sabab)
        korik += kerak
        ws.append([b["pdf"], b["kitob"], b["par"], b["blok"], b["past"],
                   b["xavf"], b["chizma"], b["rasm"],
                   "HA" if kerak else "yo'q", "; ".join(sabab)])
        if kerak:
            ws.cell(ws.max_row, 9).fill = sariq

    # ---------------- 3. Rasmlar ----------------
    ws = wb.create_sheet("Rasmlar")
    jadval(ws, ["pdf_page", "source_page", "chizma soni", "rasm soni",
                "holat", "izoh"], [10, 12, 13, 12, 22, 62])
    for b in betlar:
        if b["chizma"] or b["rasm"]:
            ws.append([b["pdf"], b["kitob"], b["chizma"], b["rasm"],
                       "IMAGE_LABEL_REVIEW",
                       "rasm ichidagi yozuv OCR matniga qo'shilmagan; "
                       "kerak bo'lsa alohida ko'rikdan o'tsin"])

    # ---------------- 4. Atamalar ----------------
    ws = wb.create_sheet("Atamalar")
    jadval(ws, ["pdf_page", "blok", "xavf turi", "matn"],
           [10, 8, 46, 90])
    for yol in fayllar:
        y = json.loads(yol.read_text(encoding="utf-8"))
        for b in y["bloklar"]:
            for x in b["xavf"]:
                ws.append([y["pdf_bet"], b["no"], x, b["normal_text"][:200]])

    # ---------------- 5. Xulosa ----------------
    ws = wb.create_sheet("Xulosa")
    jadval(ws, ["Ko'rsatkich", "Qiymat", "Izoh"], [40, 12, 66])
    jami_blok = sum(b["blok"] for b in betlar)
    for k, v, izoh in [
        ("Kitob", kitob, f"{yil}-nashr"),
        ("OCR qilingan bet", len(betlar), "maqsadli tanlangan betlar"),
        ("Jami blok", jami_blok, ""),
        ("LOW sifatli blok", past, "majburiy qo'lda ko'rik"),
        ("Xavfli blok", xavfli, "lotincha nom, son+birlik, l/I/1 va h.k."),
        ("Ko'rik talab qiladigan bet", korik, ""),
        ("Tasdiqlangan bet", 0, "verified_text hali to'ldirilmagan"),
        ("ocr_status", "OCR_DRAFT", "kanonik matn EMAS"),
    ]:
        ws.append([k, v, izoh])

    wb.save(chiqish)
    return chiqish


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("yil", type=int)
    a = p.parse_args()

    from openpyxl import load_workbook
    yol = qur(a.kitob, a.yil)
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    for ws in load_workbook(yol):
        print(f"   {ws.title:14s} {ws.max_row - 1:5d} qator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
