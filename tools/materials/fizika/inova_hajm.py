"""143 mavzuning real hajmini baholaydi — savol turlariga qarab.

Har mavzuga bir xil bet soni berilmaydi: savol matni uzunligi, grafik
o'lchami va savol turining ish maydoni alohida hisoblanadi.

Natija: `Hajm_bahosi` varag'i INOVA_mundarija.xlsx ichida + konsol xulosa.

Ishlatish:  python tools/materials/fizika/inova_hajm.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import fitz
import openpyxl

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inova_kochir as kochir  # noqa: E402
import inova_workbook as workbook  # noqa: E402
import inova_qa as qa  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
EXCEL = FIZIKA / "INOVA_mundarija.xlsx"

# ── Layout o'lchamlari (uzzehn-fizika.sty bilan bir xil) ───────
BET_BALANDLIGI = 297.0
CHEKKA = 16.0 + 15.0          # yuqori + pastki kolontitul
FOYDALI = BET_BALANDLIGI - CHEKKA
USTUN_BELGI = 62              # 97 mm enli ustunda 10pt shriftda bir qator
QATOR_BALANDLIGI = 4.4        # mm
SAVOL_ORALIGI = 4.5           # mm — bloklar orasidagi bo'shliq
NAZARIYA_BETI = 1.5           # namuna bo'yicha o'lchangan

# Savol turlari va ularning ish maydoni (mm) — sty dagi \joy* bilan bir xil.
TUR_JOYI = {"A": 26.0, "B": 38.0, "C": 55.0, "D": 78.0, "E": 115.0, "F": 165.0}

# Bir mavzudagi rasmlarning o'rtacha PNG hajmi (namunadan o'lchangan).
RASM_KB = 24.0
ASOS_KB = 120.0               # shrift va uslub


def savol_turi(shart: str, variantlar: list[str], rasmlar: list[dict]) -> str:
    """Savolni A–F turiga ajratadi — generatordagi mantiq bilan bir xil."""
    raqamli = sum(1 for v in variantlar if re.search(r"\d", v))
    uzun = any(len(v) > 40 for v in variantlar)
    if uzun or raqamli <= 1:
        return "A"
    if not rasmlar:
        return "B"
    kop_bosqich = re.search(r"yo'l.*ko'chish|ikki|A va B|orasidagi masofa",
                            shart, re.IGNORECASE)
    return "D" if kop_bosqich else "C"


def mavzuni_sana(hujjat: fitz.Document, raqam: int) -> dict:
    """Mavzuning savol va grafiklarini sanaydi — fayl yozmasdan."""
    (boshi, bet0, _), (oxiri, bet1, _) = kochir.mavzu_chegarasi(hujjat, raqam)

    matnlar: list[tuple[float, str]] = []
    rasm_royxati: list[dict] = []
    for bet in range(bet0, bet1 + 1):
        sahifa = hujjat[bet]
        matnlar += [q for q in kochir.qatorlab(sahifa, bet) if boshi <= q[0] < oxiri]
        rasm_royxati += [r for r in kochir.chizmalar(sahifa, bet)
                         if boshi <= r["tartib"] < oxiri]
    matnlar.sort()
    rasm_royxati.sort(key=lambda r: r["tartib"])

    savollar = kochir.savollarga_bol(matnlar)
    for rasm in rasm_royxati:
        oldingi = [s for s in savollar if s["y"] <= rasm["tartib"]]
        if oldingi:
            hudud = rasm["hudud"]
            oldingi[-1].setdefault("rasmlar", []).append(
                {"en": hudud.width, "bal": hudud.height}
            )

    turlar = {t: 0 for t in TUR_JOYI}
    balandlik = 0.0
    for savol in savollar:
        shart, variantlar = workbook.savolni_bol(savol["matn"])
        rasmlar = savol.get("rasmlar", [])
        tur = savol_turi(shart, variantlar, rasmlar)
        turlar[tur] += 1

        belgi = len(shart) + sum(len(v) for v in variantlar)
        matn_bal = max(2, -(-belgi // USTUN_BELGI)) * QATOR_BALANDLIGI
        grafik_bal = sum(r["bal"] / 72 * 25.4 for r in rasmlar)
        balandlik += matn_bal + grafik_bal + TUR_JOYI[tur] + SAVOL_ORALIGI

    grafik_soni = sum(len(s.get("rasmlar", [])) for s in savollar)
    # Chizma coverage (23-band): savol chizmaga ishora qilyaptimi va
    # chizma haqiqatan biriktirilganmi.
    chizmali = sum(1 for s in savollar if s.get("rasmlar"))
    # Chizma talab qiladigan savol: matnda konkret ishora bor,
    # yoki chizma allaqachon biriktirilgan.
    talab = sum(
        1 for s in savollar
        if s.get("rasmlar") or qa.CHIZMAGA_ISHORA.search(s["matn"])
    )
    yetishmaydi = sum(
        1 for s in savollar
        if qa.CHIZMAGA_ISHORA.search(s["matn"]) and not s.get("rasmlar")
    )
    # Savol bloki bet chegarasida bo'linmaydi va oxirgi blok sig'masa
    # butun betga o'tadi. Koeffitsient pilot bo'yicha kalibrlangan:
    # 9-mavzu — baho 29.5 bet, real 35.5 bet (nazariyasiz), nisbat 1.20.
    betlar = balandlik * 1.30 / FOYDALI + NAZARIYA_BETI
    return {
        "savol": len(savollar),
        "grafik": grafik_soni,
        "turlar": turlar,
        "betlar": max(1, round(betlar)),
        "kb": round(ASOS_KB + grafik_soni * RASM_KB),
        "manba_betlar": bet1 - bet0 + 1,
        "chizmali": chizmali,
        "talab": talab,
        "yetishmaydi": yetishmaydi,
    }


def yasa() -> None:
    hujjat = fitz.open(kochir.MANBA)
    kitob = openpyxl.load_workbook(EXCEL)
    if "Hajm_bahosi" in kitob.sheetnames:
        del kitob["Hajm_bahosi"]
    varaq = kitob.create_sheet("Hajm_bahosi")
    varaq.append(["N", "Bo'lim", "Mavzu", "question_count", "graph_count",
                  "theory_pages", "TYPE_A", "TYPE_B", "TYPE_C", "TYPE_D",
                  "TYPE_E", "TYPE_F", "estimated_workbook_pages",
                  "estimated_file_size_KB", "INOVA betlari",
                  "has_diagram", "diagram_mode", "missing_diagram"])

    mund = kitob["Mundarija"]
    jami = {"savol": 0, "grafik": 0, "bet": 0, "kb": 0,
            "chizmali": 0, "talab": 0, "yetishmaydi": 0}
    turlar_jami = {t: 0 for t in TUR_JOYI}
    xatolar = []

    for qator in mund.iter_rows(min_row=2, values_only=True):
        raqam, bolim, mavzu = qator[0], qator[1], qator[2]
        try:
            olcham = mavzuni_sana(hujjat, raqam)
        except SystemExit as xato:
            xatolar.append(f"{raqam}. {mavzu}: {xato}")
            continue
        varaq.append([
            raqam, bolim, mavzu, olcham["savol"], olcham["grafik"], NAZARIYA_BETI,
            *[olcham["turlar"][t] for t in ("A", "B", "C", "D", "E", "F")],
            olcham["betlar"], olcham["kb"], olcham["manba_betlar"],
            olcham["chizmali"], "ORIGINAL_CROP", olcham["yetishmaydi"],
        ])
        jami["savol"] += olcham["savol"]
        jami["grafik"] += olcham["grafik"]
        jami["bet"] += olcham["betlar"]
        jami["kb"] += olcham["kb"]
        jami["chizmali"] += olcham["chizmali"]
        jami["talab"] += olcham["talab"]
        jami["yetishmaydi"] += olcham["yetishmaydi"]
        for t, n in olcham["turlar"].items():
            turlar_jami[t] += n
        print(f"  {raqam:3}. {mavzu[:46]:46} {olcham['savol']:3} savol  "
              f"{olcham['betlar']:3} bet", flush=True)

    from openpyxl.styles import Font, PatternFill
    for katak in varaq[1]:
        katak.fill = PatternFill("solid", fgColor="0B1F3A")
        katak.font = Font(color="FFFFFF", bold=True, size=10)
    varaq.freeze_panes = "A2"
    for ustun, en in zip("ABCDEFGHIJKLMNOPQR",
                         [5, 30, 46, 15, 13, 13, 9, 9, 9, 9, 9, 9, 25, 21, 14,
                          13, 17, 17]):
        varaq.column_dimensions[ustun].width = en
    kitob.save(EXCEL)

    print(f"\nJami: {jami['savol']} savol, {jami['grafik']} grafik, "
          f"{jami['bet']} bet, ~{jami['kb'] / 1024:.0f} MB")
    print("Savol turlari: " + ", ".join(f"{t}={n}" for t, n in turlar_jami.items()))
    print("")
    print("CHIZMA COVERAGE")
    print("  — SAVOLLAR —")
    print(f"  Questions total:                  {jami['savol']}")
    print(f"  Questions requiring diagram:      {jami['talab']}")
    print(f"  Questions with complete diagram:  {jami['chizmali']}")
    print(f"  Questions missing diagram:        {jami['yetishmaydi']}")
    print("  — ASSETLAR —")
    print(f"  Diagram assets total:             {jami['grafik']}")
    print(f"  Original crop assets:             {jami['grafik']}")
    print("  Reconstructed vector assets:      0")
    # Bitta savolda bir nechta chizma bo'lishi mumkin, shuning uchun
    # assetlar soni savollar sonidan ko'p bo'lishi normal.
    print("  — COVERAGE —")
    hammasi = jami["yetishmaydi"] / max(jami["savol"], 1) * 100
    talabga = jami["yetishmaydi"] / max(jami["talab"], 1) * 100
    print(f"  Missing / all questions:          {hammasi:.2f}%")
    print(f"  Missing / diagram-required:       {talabga:.2f}%   <- QA uchun muhimi")
    if xatolar:
        print("")
        print(f"Sanab bo'lmagan {len(xatolar)} mavzu:")
        for x in xatolar:
            print("  -", x)


if __name__ == "__main__":
    yasa()
