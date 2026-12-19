# -*- coding: utf-8 -*-
"""Qamrov (coverage) va bo'shliq (gap) hisoboti.

KIRISH
  * `_spec_taksonomiya.json`   — 9 bo'lim, 30 mavzu, 196 qismiy mavzu
  * `_mock_savollar.json`      — namunaviy testlardagi savollar
  * `_darslik_mundarija.json`  — mavjud darsliklar

CHIQISH: `fanlar/biologiya/Biologiya_coverage_gap.xlsx`
  Coverage_Gap   bir qator = bir qismiy mavzu, rangi YASHIL/SARIQ/QIZIL
  Darslik_gap    imtihon havola qiladigan, ammo bizda yo'q darsliklar
  Xulosa         raqamlar bilan qisqacha holat

RANG QOIDASI
  YASHIL  qismiy mavzuga bog'langan, javob kaliti bor savol bor
  SARIQ   savol yo'q, lekin mavzuni qoplaydigan darslik mavjud
  QIZIL   na savol, na darslik

Hozircha bironta savol qismiy mavzuga BOG'LANMAGAN: bog'lash
mutaxassis qarori (`Biologiya_content_mapping.xlsx`,
`taxonomy_id` ustuni). Shuning uchun YASHIL qator bo'lmasligi
kutilgan natija — bu xato emas, bosqichning holati.

    venv/Scripts/python.exe tools/biologiya/qamrov_hisobot.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biologiya_coverage_gap.xlsx"

SPEC = FAN / "05_taksonomiya" / "_spec_taksonomiya.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
MUNDARIJA = FAN / "05_taksonomiya" / "_darslik_mundarija.json"

# Havoladagi «10-sinf o'quvchilari uchun darslik» dan sinfni oladi
SINF = re.compile(r"(\d{1,2})\s*[-–]\s*sinf", re.IGNORECASE)


def _mavjud_sinflar() -> dict[int, list[str]]:
    """Bizda mundarijasi ajratilgan darsliklar: sinf -> fayllar."""
    import fitz

    natija: dict[int, list[str]] = {}
    for papka in ("01_pdf", "99_archive"):
        for yol in sorted((FAN / papka).glob("*.pdf")):
            d = fitz.open(yol)
            bosh = " ".join(d[i].get_text() for i in range(min(4, d.page_count)))
            d.close()
            # Muqovada boshqa sinflar ham tilga olinadi («5-, 6-, 7-,
            # 8- sinflardan ma'lum»). Darslikning o'z sinfi — eng ko'p
            # takrorlangani.
            sanoq = Counter(int(m.group(1)) for m in SINF.finditer(bosh)
                            if 1 <= int(m.group(1)) <= 11)
            if not sanoq:
                continue
            eng = max(sanoq.values())
            for s, k in sanoq.items():
                if k == eng:
                    natija.setdefault(s, []).append(yol.name)
    return natija


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    mavjud = _mavjud_sinflar()

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="2F5597")
    ranglar = {"YASHIL": PatternFill("solid", fgColor="C6EFCE"),
               "SARIQ": PatternFill("solid", fgColor="FFEB9C"),
               "QIZIL": PatternFill("solid", fgColor="FFC7CE")}

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for harf, w in zip("ABCDEFGHIJ", kengliklar):
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Coverage_Gap ----------------
    ws = wb.active
    ws.title = "Coverage_Gap"
    jadval(ws, ["N", "Bo'lim", "Mavzu", "Qismiy mavzu",
                "Bog'langan tasdiqlangan savol", "Darslik qoplaydimi",
                "Rang", "Sabab"],
           [5, 32, 38, 50, 15, 18, 10, 52])

    n = qizil = sariq = yashil = 0
    for bolim in spec["taksonomiya"]:
        for mavzu in bolim["mavzular"]:
            for q in (mavzu["qismiy"] or [""]):
                n += 1
                # Savol bog'lash hali qilinmagan — 0. Bu haqiqiy holat.
                savol = 0
                rang = "QIZIL"
                sabab = ("savol taksonomiyaga bog'lanmagan "
                         "(taxonomy_id bo'sh)")
                if not q:
                    sabab += "; qismiy mavzu spec01 da berilmagan"
                ws.append([n, bolim["nom"], mavzu["nom"], q, savol,
                           "aniqlanmagan", rang, sabab])
                ws[ws.max_row][6].fill = ranglar[rang]
                qizil += 1

    # ---------------- 2. Darslik gap ----------------
    ws = wb.create_sheet("Darslik_gap")
    jadval(ws, ["Sinf", "Namunaviy testda havola qilingan darslik",
                "Nechta savolda", "Bizda bormi", "Bizdagi fayl", "Holat"],
           [7, 66, 15, 12, 26, 16])
    # Namunaviy test qaysi darsliklarga tayanishini o'zi aytadi —
    # shu ro'yxat bizda bor-yo'qligi bilan solishtiriladi.
    havolalar: dict[str, dict] = {}
    for s in mock:
        if not s["darslik_manbasi"]:
            continue
        for qism in re.split(r"(?<=\.)\s+(?=[A-ZА-Я]\.\s)",
                             s["darslik_manbasi"]):
            qism = re.sub(r"\s+\d{1,3}\s*$", "", qism.strip())
            if not qism:
                continue
            kalit = re.sub(r"[^0-9a-zа-я]", "", qism.lower())
            yozuv = havolalar.setdefault(kalit, {"nom": qism, "savol": set()})
            yozuv["savol"].add(s["raqam"])

    yoq_sinflar = []
    for yozuv in sorted(havolalar.values(), key=lambda x: -len(x["savol"])):
        m = SINF.search(yozuv["nom"])
        sinf = int(m.group(1)) if m else None
        fayllar = mavjud.get(sinf, []) if sinf else []
        bor = bool(fayllar)
        if sinf and not bor:
            yoq_sinflar.append(sinf)
        ws.append([sinf, yozuv["nom"], len(yozuv["savol"]),
                   "ha" if bor else "YO'Q", ", ".join(fayllar) or None,
                   "OK" if bor else "MATERIAL YETISHMAYDI"])
        ws[ws.max_row][5].fill = ranglar["YASHIL" if bor else "QIZIL"]

    # ---------------- 3. Xulosa ----------------
    ws = wb.create_sheet("Xulosa")
    jadval(ws, ["Ko'rsatkich", "Qiymat", "Izoh"], [46, 12, 62])
    kalitli = sum(1 for s in mock if s["togri_javob"])
    satrlar = [
        ("Qismiy mavzu (spec01)", n, "kanonik taksonomiya hajmi"),
        ("YASHIL qismiy mavzu", yashil, "bog'langan tasdiqlangan savol bor"),
        ("SARIQ qismiy mavzu", sariq, "savol yo'q, darslik bor"),
        ("QIZIL qismiy mavzu", qizil, "savol ham, bog'lanish ham yo'q"),
        ("Namunaviy test savoli", len(mock), "nmt01 + nmt02"),
        ("Javob kaliti bor savol", kalitli,
         "faqat nmt02; nmt01 da kalit yo'q"),
        ("Darslik mundarija bandi", len(mund),
         "bob va § lar, bet raqami bilan"),
        ("Mavjud darslik sinflari", ", ".join(str(s) for s in sorted(mavjud)),
         "muqovadan aniqlangan"),
        ("Yetishmayotgan darslik sinflari",
         ", ".join(str(s) for s in sorted(set(yoq_sinflar))) or "yo'q",
         "namunaviy test havola qiladi, bizda yo'q"),
    ]
    for k, v, izoh in satrlar:
        ws.append([k, v, izoh])

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    from openpyxl import load_workbook

    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    wb = load_workbook(yol)
    for ws in wb:
        print(f"   {ws.title:16s} {ws.max_row - 1:4d} qator")
    ws = wb["Xulosa"]
    for r in range(2, ws.max_row + 1):
        print(f"   {ws.cell(r, 1).value:36s} {ws.cell(r, 2).value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
