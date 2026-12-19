# -*- coding: utf-8 -*-
"""Kontent xaritasi: darslik inventari va mock savollar ro'yxati.

KIRISH
  * `_darslik_mundarija.json` — `darslik_parser.py` (darslik bo'lim/§
    va bet raqamlari)
  * `_mock_savollar.json`     — `mock_parser.py` (namunaviy testlar)
  * darslik PDF fayllarining o'zi — sinf, bet soni, nashr yili

CHIQISH: `fanlar/biologiya/Biologiya_content_mapping.xlsx`
  Darslik_inventar    har bir darslik: sinf, bet soni, mundarija holati
  Darslik_mundarija   bir qator = bir § yoki bob, boshlanish/tugash beti
  Mock_savollar       bir qator = bir savol: raqam, tur, ball, javob,
                      rasm, darslik manbasi
  Mock_manbalari      namunaviy testda havola qilingan darsliklar

TAKSONOMIYA BOG'LANISHI ATAYLAB BO'SH
`taxonomy_id` va `skill_id` ustunlari to'ldirilmagan. Savolni qismiy
mavzuga bog'lash mazmuniy qaror — uni matn o'xshashligi bilan
avtomatik qilish noto'g'ri bog'lanishga olib keladi va butun mahorat
hisobini buzadi. Bu ustunlar mutaxassis tasdig'idan keyin to'ladi.

    venv/Scripts/python.exe tools/biologiya/kontent_xarita.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biologiya_content_mapping.xlsx"

MUNDARIJA = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
PAPKALAR = ("01_pdf", "99_archive")

SINF = re.compile(r"(\d{1,2})\s*[-–]?\s*sin[fﬁ]", re.IGNORECASE)
YIL = re.compile(r"(19|20)\d{2}")


def _darslik_haqida(yol: Path) -> dict:
    """Muqova betlaridan sinf va nashr yilini oladi."""
    import fitz

    d = fitz.open(yol)
    bosh = " ".join(d[i].get_text() for i in range(min(4, d.page_count)))
    oxir = " ".join(d[i].get_text()
                    for i in range(max(0, d.page_count - 4), d.page_count))
    d_bet = d.page_count
    d.close()
    # Sinf faqat muqovadan olinadi: kitob oxiridagi adabiyotlar
    # ro'yxatida boshqa sinf darsliklari ham tilga olinadi.
    sinflar = sorted({int(m.group(1)) for m in SINF.finditer(bosh)
                      if 1 <= int(m.group(1)) <= 11})
    yillar = sorted({int(m.group(0)) for m in YIL.finditer(bosh + " " + oxir)
                     if 1950 <= int(m.group(0)) <= 2030})
    return {"bet": d_bet, "sinf": sinflar, "yil": yillar}


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    mock = json.loads(MOCK.read_text(encoding="utf-8"))

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="2F5597")
    ogoh = PatternFill("solid", fgColor="FFF2CC")

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for harf, w in zip("ABCDEFGHIJKLMNO", kengliklar):
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Darslik inventari ----------------
    ws = wb.active
    ws.title = "Darslik_inventar"
    jadval(ws, ["Fayl", "Papka", "Sinf", "Nashr yili", "Bet soni",
                "Mundarijadagi bob", "Mundarijadagi §", "QA"],
           [14, 12, 12, 14, 10, 17, 15, 46])
    for papka in PAPKALAR:
        for yol in sorted((FAN / papka).glob("*.pdf")):
            h = _darslik_haqida(yol)
            bandlar = [b for b in mund if b["darslik"] == yol.stem]
            bob = sum(1 for b in bandlar if b["tur"] == "bob")
            par = sorted(int(b["belgi"].split("-")[0]) for b in bandlar
                         if b["tur"] == "paragraf")
            qa = []
            if not bandlar:
                qa.append("mundarija ajratilmadi — NEEDS_REVIEW")
            elif par and len(par) < par[-1]:
                # Mundarijada ba'zi § ikki qatorga bo'lingan
                yoq = sorted(set(range(par[0], par[-1] + 1)) - set(par))
                qa.append(f"§ uzilishi: {yoq} — qatori bo'lingan bo'lishi "
                          f"mumkin")
            if not h["sinf"]:
                qa.append("sinf muqovadan aniqlanmadi")
            ws.append([yol.name, papka,
                       ", ".join(str(x) for x in h["sinf"]) or None,
                       ", ".join(str(x) for x in h["yil"]) or None,
                       h["bet"], bob, len(par), "; ".join(qa) or "OK"])
            if qa:
                for k in ws[ws.max_row]:
                    k.fill = ogoh

    # ---------------- 2. Darslik mundarijasi ----------------
    ws = wb.create_sheet("Darslik_mundarija")
    jadval(ws, ["N", "Darslik", "Tur", "Belgi", "Nom", "Boshlanish beti",
                "Tugash beti", "Source", "QA"],
           [5, 12, 11, 11, 60, 15, 13, 24, 34])
    for i, b in enumerate(mund, 1):
        # Tugash beti — keyingi bandning boshlanish betidan bitta oldin.
        # Bu darslikning o'z mundarijasidan chiqadi, taxmin emas.
        keyingi = next((x for x in mund[i:] if x["darslik"] == b["darslik"]),
                       None)
        tugash = keyingi["bet"] - 1 if keyingi else None
        qa = ("keyingi band yo'q — oxirgi band" if tugash is None else "")
        if tugash is not None and tugash < b["bet"]:
            tugash, qa = None, "keyingi band bir betda boshlanadi"
        ws.append([i, b["darslik"], b["tur"], b["belgi"], b["nom"], b["bet"],
                   tugash, f"{b['darslik']}.pdf, mundarija "
                           f"{b['mundarija_beti']}-bet", qa])

    # ---------------- 3. Mock savollari ----------------
    ws = wb.create_sheet("Mock_savollar")
    jadval(ws, ["source_file", "source_question_no", "bet", "question_type",
                "ball", "variant soni", "has_image", "correct_answer",
                "darslik manbasi", "taxonomy_id", "skill_id", "status",
                "QA"],
           [13, 18, 7, 14, 8, 12, 11, 15, 46, 12, 10, 20, 44])
    for s in mock:
        # Javob kaliti bo'lmasa savol bankka kira olmaydi
        holat = ("VERIFIED_OFFICIAL" if s["togri_javob"]
                 else "INVENTAR_ONLY")
        ws.append([s["manba_fayl"], s["raqam"], s["bet"], s["turi"],
                   s["ball"], s["variant_soni"],
                   "ha" if s["rasm_yoki_jadval"] else "yo'q",
                   s["togri_javob"], s["darslik_manbasi"], None, None,
                   holat, "; ".join(s["qa"])])
        if holat != "VERIFIED_OFFICIAL":
            for k in ws[ws.max_row]:
                k.fill = ogoh
    ws.append([])
    ws.append([None, "IZOH: taxonomy_id va skill_id ataylab bo'sh — savolni "
                     "qismiy mavzuga bog'lash mutaxassis qarori. "
                     "INVENTAR_ONLY savollar test bankiga kiritilmaydi."])

    # ---------------- 4. Mock manbalari ----------------
    ws = wb.create_sheet("Mock_manbalari")
    jadval(ws, ["Darslik (namunaviy testda ko'rsatilgan)", "Nechta savolda",
                "Savol raqamlari"], [78, 16, 34])
    # Bir xil darslik havolasi turli savolda bir oz boshqacha
    # yozilgan (probel, tinish belgisi). Kalit sifatida faqat harf va
    # raqamlar olinadi, ko'rsatiladigan nom esa birinchi uchragani.
    sanoq: dict[str, dict] = {}
    for s in mock:
        if not s["darslik_manbasi"]:
            continue
        # Bitta savolga bir nechta darslik havola qilinishi mumkin
        for qism in re.split(r"(?<=\.)\s+(?=[A-ZА-Я]\.\s)",
                             s["darslik_manbasi"]):
            # Sahifa raqami kolontitul sifatida havola oxiriga
            # qo'shilib qoladi: «... Toshkent-2017. 10»
            qism = re.sub(r"\s+\d{1,3}\s*$", "", qism.strip())
            if not qism:
                continue
            kalit = re.sub(r"[^0-9a-zа-я]", "", qism.lower())
            yozuv = sanoq.setdefault(kalit, {"nom": qism, "raqam": []})
            yozuv["raqam"].append(s["raqam"])
    for yozuv in sorted(sanoq.values(), key=lambda x: -len(x["raqam"])):
        ws.append([yozuv["nom"], len(yozuv["raqam"]),
                   ", ".join(str(r) for r in sorted(set(yozuv["raqam"])))])

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    from openpyxl import load_workbook

    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    for ws in load_workbook(yol):
        print(f"   {ws.title:20s} {ws.max_row - 1:4d} qator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
