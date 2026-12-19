# -*- coding: utf-8 -*-
"""Qamrov hisoboti v2 — o'lchamlar ajratilgan, chegaralar configda.

v1 dan farqi
  * rang bilan birga HAR DOIM real son yoziladi;
  * «qamrov» bitta son emas, bir nechta mustaqil o'lcham:
      theory_source_count       nazariya bloki
      textbook_source_count     tasdiqlangan darslik havolasi
      verified_question_count   tasdiqlangan, bog'langan savol
      image_count               manbasi ko'rsatilgan rasm
      mock_eligible_count       mockda ishlatish mumkin bo'lgan savol
      diagnostic_eligible_count diagnostikaga yaroqli savol
    Mavzuda nazariya bo'lib, savol bo'lmasligi mumkin — bu holat
    «qamrov bor» deb yashirilmaydi;
  * chegaralar `qamrov_sozlama.json` da, kodda emas.

RANG faqat `verified_question_count` bo'yicha beriladi, chunki
o'quvchi uchun hal qiluvchi narsa — mashq qiladigan savol bormi.

TAKLIF USTUNI
`textbook_suggested_count` — darslik mundarijasi nomlari bilan
nom o'xshashligi. Bu TAKLIF, tasdiqlangan havola emas; shuning
uchun alohida ustunda turadi va rangga ta'sir qilmaydi.

CHIQISH: `fanlar/biologiya/Biology_Coverage_Gap_v2.xlsx`

    venv/Scripts/python.exe tools/biologiya/qamrov_v2.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biology_Coverage_Gap_v2.xlsx"

TAKSONOMIYA = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
MUNDARIJA = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
MANBALAR = FAN / "05_taksonomiya" / "_darslik_manbalari.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
SOZLAMA = Path(__file__).resolve().parent / "qamrov_sozlama.json"

SUKUT_SOZLAMA = {
    "izoh": "verified_question_count bo'yicha rang chegaralari",
    "qizil_maks": 0,
    "sariq_maks": 2,
    "och_yashil_maks": 4,
    "taklif_chegara": 0.50,
}

OZAK = 5
SHOVQIN = {"asosl", "haqid", "umumi", "hayot", "qonun", "topsh", "daraj",
           "biolo", "uning", "ularn"}


def sozlama() -> dict:
    if SOZLAMA.exists():
        return {**SUKUT_SOZLAMA,
                **json.loads(SOZLAMA.read_text(encoding="utf-8"))}
    SOZLAMA.write_text(json.dumps(SUKUT_SOZLAMA, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    return dict(SUKUT_SOZLAMA)


def _kalitlar(matn: str) -> set[str]:
    matn = matn.lower()
    for x in ("‘", "’", "ʻ", "`"):
        matn = matn.replace(x, "'")
    return {s[:OZAK] for s in re.findall(r"[a-zа-я']{4,}", matn)} - SHOVQIN


def _rang(soni: int, s: dict) -> str:
    if soni <= s["qizil_maks"]:
        return "QIZIL"
    if soni <= s["sariq_maks"]:
        return "SARIQ"
    if soni <= s["och_yashil_maks"]:
        return "OCH YASHIL"
    return "YASHIL"


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    s = sozlama()
    taks = json.loads(TAKSONOMIYA.read_text(encoding="utf-8"))
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    manbalar = json.loads(MANBALAR.read_text(encoding="utf-8"))
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    tugun_id = {t["id"]: t for t in taks["tugunlar"]}

    # Darslik mundarijasi kalitlari — taklif hisoblash uchun
    band_kalit = [(b, _kalitlar(b["nom"])) for b in mund]

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="C00000")
    ranglar = {
        "QIZIL": PatternFill("solid", fgColor="FFC7CE"),
        "SARIQ": PatternFill("solid", fgColor="FFEB9C"),
        "OCH YASHIL": PatternFill("solid", fgColor="E2EFDA"),
        "YASHIL": PatternFill("solid", fgColor="C6EFCE"),
    }

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(kengliklar):
            harf = chr(ord("A") + i) if i < 26 else "A" + chr(ord("A") + i - 26)
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "E2"

    # ---------------- Coverage_Gap ----------------
    ws = wb.active
    ws.title = "Coverage_Gap"
    jadval(ws, ["taxonomy_id", "Bo'lim", "Mavzu", "Qismiy mavzu",
                "theory_source_count", "textbook_source_count",
                "verified_question_count", "image_count",
                "mock_eligible_count", "diagnostic_eligible_count",
                "rang", "textbook_suggested_count",
                "textbook_suggested_example", "review_status", "izoh"],
           [16, 30, 34, 46, 14, 14, 15, 11, 14, 16, 12, 15, 46, 15, 44])

    sanoq = {"QIZIL": 0, "SARIQ": 0, "OCH YASHIL": 0, "YASHIL": 0}
    for t in taks["tugunlar"]:
        if t["daraja"] != "qismiy":
            continue
        mavzu = tugun_id[t["ota"]]
        bolim = tugun_id[mavzu["ota"]]

        # Hozircha hech biri to'ldirilmagan — bu bosqichning holati
        nazariya = darslik = savol = rasm = mock_yar = diag_yar = 0
        rang = _rang(savol, s)
        sanoq[rang] += 1

        kalit = _kalitlar(t["nom"])
        takliflar = []
        if len(kalit) >= 2:
            for b, bk in band_kalit:
                if len(bk) < 2:
                    continue
                ball = len(kalit & bk) / len(kalit)
                if ball >= s["taklif_chegara"]:
                    takliflar.append((ball, b))
        takliflar.sort(key=lambda x: -x[0])
        namuna = (f"{takliflar[0][1]['darslik']} {takliflar[0][1]['belgi']} "
                  f"{takliflar[0][1]['bet']}-bet ({takliflar[0][0]:.2f})"
                  if takliflar else None)

        izoh = ["savol taksonomiyaga bog'lanmagan"]
        if t["korib_chiqish"] == "NEEDS_REVIEW":
            izoh.append("taksonomiya tuguni NEEDS_REVIEW")
        ws.append([t["id"], bolim["nom"], mavzu["nom"], t["nom"],
                   nazariya, darslik, savol, rasm, mock_yar, diag_yar,
                   rang, len(takliflar), namuna,
                   t["korib_chiqish"], "; ".join(izoh)])
        ws.cell(ws.max_row, 11).fill = ranglar[rang]

    # ---------------- O'lchamlar ta'rifi ----------------
    ws2 = wb.create_sheet("Olchamlar")
    jadval(ws2, ["O'lcham", "Ta'rifi", "Hozirgi manba", "Qiymat"],
           [26, 62, 40, 10])
    for nom, tarif, manba, qiymat in [
        ("theory_source_count",
         "qismiy mavzu uchun tayyorlangan nazariya bloki soni",
         "hali yaratilmagan (Phase 2B)", 0),
        ("textbook_source_count",
         "TASDIQLANGAN darslik § havolasi soni", "ekspert kutilmoqda", 0),
        ("verified_question_count",
         "javob kaliti bor va shu tugunga bog'langan savol",
         "ekspert mapping kutilmoqda", 0),
        ("image_count", "manbasi ko'rsatilgan rasm soni",
         "rasm bazasi yaratilmagan", 0),
        ("mock_eligible_count",
         "mockda ishlatish mumkin (bog'langan + kaliti bor)",
         "0 — INSUFFICIENT_MOCK_POOL", 0),
        ("diagnostic_eligible_count",
         "diagnostikaga yaroqli savol", "0 — adaptiv diagnostika OFF", 0),
        ("textbook_suggested_count",
         "nom o'xshashligi bo'yicha TAKLIF — dalil emas, rangga "
         "ta'sir qilmaydi", "darslik mundarijasi", None),
    ]:
        ws2.append([nom, tarif, manba, qiymat])

    # ---------------- Xulosa ----------------
    ws3 = wb.create_sheet("Xulosa")
    jadval(ws3, ["Ko'rsatkich", "Qiymat", "Izoh"], [44, 12, 66])
    kalitli = sum(1 for x in mock if x["togri_javob"])
    for k, v, izoh in [
        ("Qismiy mavzu", sum(sanoq.values()), "BIO_MS_TAXONOMY_V1"),
        ("QIZIL (0 savol)", sanoq["QIZIL"], "hozircha hammasi"),
        ("SARIQ (1-2 savol)", sanoq["SARIQ"], ""),
        ("OCH YASHIL (3-4 savol)", sanoq["OCH YASHIL"], ""),
        ("YASHIL (5+ savol)", sanoq["YASHIL"], ""),
        ("Javob kaliti bor savol", kalitli, "nmt02 — hali bog'lanmagan"),
        ("Darslik fayli", len(manbalar), "01_pdf"),
        ("Matn qatlami bor darslik",
         sum(1 for m in manbalar if m["matn_qatlami"]), "mundarija o'qiladi"),
        ("Skan darslik (OCR kerak)",
         sum(1 for m in manbalar if not m["matn_qatlami"]), ""),
        ("mock_pool_status", "INSUFFICIENT_MOCK_POOL",
         "blueprint kataklari qoplanmagan"),
        ("adaptive_diagnosis", "OFF", "minimal qamrov chegarasi yo'q"),
    ]:
        ws3.append([k, v, izoh])

    # ---------------- Sozlama ----------------
    ws4 = wb.create_sheet("Sozlama")
    jadval(ws4, ["Kalit", "Qiymat", "Fayl"], [24, 16, 60])
    for k, v in s.items():
        ws4.append([k, v, str(SOZLAMA.relative_to(ILDIZ))])

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    from openpyxl import load_workbook

    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    wb = load_workbook(yol)
    for ws in wb:
        print(f"   {ws.title:16s} {ws.max_row - 1:4d} qator")
    ws = wb["Coverage_Gap"]
    taklifli = sum(1 for r in range(2, ws.max_row + 1)
                   if (ws.cell(r, 12).value or 0) > 0)
    print(f"   darslik taklifi topilgan qismiy mavzu: {taklifli}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
