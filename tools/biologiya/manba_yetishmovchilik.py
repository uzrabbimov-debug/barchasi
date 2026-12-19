# -*- coding: utf-8 -*-
"""Yetishmayotgan manbalar va ular bo'yicha qidiruv natijasi.

Phase 2A da namunaviy test (nmt02) o'zi havola qilgan darsliklardan
uchtasi bizda yo'q edi: 6-sinf botanika, 8-sinf odam, 11-sinf.
Bu skript qidiruv natijasini va qolgan to'siqlarni bir joyga yig'adi.

MUHIM AJRATISH
  «darslik bor»  ≠  «darslikdan foydalanish mumkin»
6-sinf va 8-sinf (2019) nusxalari SKAN: matn qatlami yo'q, shuning
uchun mundarija ham, bet chegarasi ham avtomatik olinmaydi. Ular
«topildi» deb yopilmaydi — `OCR_KERAK` bo'lib qoladi.

CHIQISH: `fanlar/biologiya/Biology_Missing_Sources.xlsx`

    venv/Scripts/python.exe tools/biologiya/manba_yetishmovchilik.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biology_Missing_Sources.xlsx"

MANBALAR = FAN / "05_taksonomiya" / "_darslik_manbalari.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"

SINF = re.compile(r"(\d{1,2})\s*[-–]\s*sinf", re.IGNORECASE)

# Phase 2A da aniqlangan uchta bo'shliq va ularning yopilish holati
TALAB = [6, 8, 11]

# Qidiruv davomida ko'rilgan, lekin ishlatilmagan manbalar —
# nega ishlatilmagani bilan
RAD = [
    ("6-sinf", "n.ziyouz.com/.../botanika_6_2009.djvu",
     "DjVu format o'qilmaydi; 2009-nashr, namunaviy test 2017-nashrga "
     "havola qiladi"),
    ("8-sinf", "n.ziyouz.com/.../odam_va_uning_salomatligi_8_2010.djvu",
     "DjVu format; 2010-nashr"),
    ("11-sinf", "ziyouz.com kutubxona katalogi",
     "katalogda alohida 11-sinf darsligi yo'q, faqat 1990-yilgi "
     "10-11 sinf birlashgan kitobi"),
    ("umumiy", "obuchalka.org, scribd.com, kutubxonachi.uz",
     "huquqiy holati noaniq ko'chirma saytlar — kanonik manba "
     "sifatida olinmadi"),
]


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    manbalar = json.loads(MANBALAR.read_text(encoding="utf-8"))
    mock = json.loads(MOCK.read_text(encoding="utf-8"))

    # Har sinf uchun nechta namunaviy test savoli havola qiladi
    talab_savol: dict[int, set[int]] = {}
    for s in mock:
        if not s["darslik_manbasi"]:
            continue
        for m in SINF.finditer(s["darslik_manbasi"]):
            talab_savol.setdefault(int(m.group(1)), set()).add(s["raqam"])

    sinf_fayl: dict[int, list[dict]] = {}
    for m in manbalar:
        sinf_fayl.setdefault(m["sinf"], []).append(m)

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="833C00")
    yashil = PatternFill("solid", fgColor="C6EFCE")
    sariq = PatternFill("solid", fgColor="FFEB9C")
    qizil = PatternFill("solid", fgColor="FFC7CE")

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(kengliklar):
            harf = chr(ord("A") + i) if i < 26 else "A" + chr(ord("A") + i - 26)
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Qidiruv natijasi ----------------
    ws = wb.active
    ws.title = "Qidiruv_natijasi"
    jadval(ws, ["Sinf", "Talab qilgan savol", "Holat", "Fayl", "Yil",
                "Nashr mosligi", "Matn qatlami", "Manba (URL)",
                "Huquqiy holat", "Qolgan ish"],
           [7, 20, 18, 12, 7, 34, 14, 60, 52, 34])
    for sinf in TALAB:
        fayllar = sinf_fayl.get(sinf, [])
        savollar = sorted(talab_savol.get(sinf, []))
        if not fayllar:
            ws.append([sinf, len(savollar), "TOPILMADI", None, None, None,
                       None, None, None, "qidiruv davom etadi"])
            for k in ws[ws.max_row]:
                k.fill = qizil
            continue
        for f in fayllar:
            matnli = f["matn_qatlami"]
            holat = "TOPILDI" if matnli else "TOPILDI — OCR_KERAK"
            qolgan = ("yo'q" if matnli
                      else "OCR qilinmaguncha bet darajasidagi "
                           "tekshiruv mumkin emas")
            ws.append([sinf, len(savollar), holat, f["kod"], f.get("yil"),
                       f.get("nashr_mosligi"),
                       "bor" if matnli else "YO'Q (skan)",
                       f.get("url"), f.get("huquq"), qolgan])
            for k in ws[ws.max_row]:
                k.fill = yashil if matnli else sariq

    # ---------------- 2. Darslik inventari ----------------
    ws = wb.create_sheet("Darslik_inventari")
    jadval(ws, ["Kod", "Sinf", "Sarlavha", "Nashriyot", "Yil", "MB",
                "Matn qatlami", "Bosqich", "SHA-256", "Manba (URL)"],
           [9, 7, 56, 30, 7, 8, 14, 10, 22, 60])
    for m in sorted(manbalar, key=lambda x: (x["sinf"] or 0, x["kod"])):
        ws.append([m["kod"], m["sinf"], m.get("sarlavha"),
                   m.get("nashriyot"), m.get("yil"),
                   round(m["bayt"] / 1024 / 1024, 1),
                   "bor" if m["matn_qatlami"] else "YO'Q (skan)",
                   m["qoshilgan_bosqich"], m["sha256"][:16] + "...",
                   m.get("url")])
        if not m["matn_qatlami"]:
            for k in ws[ws.max_row]:
                k.fill = sariq

    # ---------------- 3. Rad etilgan manbalar ----------------
    ws = wb.create_sheet("Rad_etilgan")
    jadval(ws, ["Sinf", "Manba", "Rad etish sababi"], [10, 60, 76])
    for sinf, manba, sabab in RAD:
        ws.append([sinf, manba, sabab])

    # ---------------- 4. Qolgan to'siqlar ----------------
    ws = wb.create_sheet("Qolgan_tosiqlar")
    jadval(ws, ["To'siq", "Ta'siri", "Yechim"], [40, 60, 52])
    for t, ta, y in [
        ("6-sinf darsligi skan (drs06a)",
         "6-sinfga havola qiluvchi 7 savolda bet tasdig'i yo'q",
         "OCR yoki matnli nashrni topish"),
        ("8-sinf 2019-nashri skan (drs08a)",
         "aynan havola qilingan nashrdan bet olinmaydi",
         "OCR; hozircha 2014-nashr (drs08b) matn manbai sifatida"),
        ("nmt01 javob kaliti yo'q",
         "45 savol INVENTAR_ONLY, bankka kirmaydi",
         "rasmiy kalit so'ralsin"),
        ("spec04 item kalibratsiyasi yo'q",
         "Rasch difficulty mapping DISABLED",
         "UzBMB/BMBA ga rasmiy so'rov"),
        ("drs1011 (1990) mundarijasi yo'q",
         "arxiv nusxasi, joriy dasturga mos emas",
         "99_archive da qoladi, ishlatilmaydi"),
    ]:
        ws.append([t, ta, y])

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    from openpyxl import load_workbook

    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    for ws in load_workbook(yol):
        print(f"   {ws.title:20s} {ws.max_row - 1:3d} qator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
