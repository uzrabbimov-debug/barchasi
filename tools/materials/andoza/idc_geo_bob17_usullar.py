# -*- coding: utf-8 -*-
"""IDC "Geometriya" 17-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

173-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 17-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob17_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob17_usullar.py
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
XLS = (ILDIZ / "mavzularboyicha" / "matematika" /
       "Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx")

SUBTOPIC = 173

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Diagonallar soni va tomonlar soni orasidagi tenglama",
     "d = n(n-3)/2 tengligidan tomonlar soni yoki diagonallar soni "
     "uchun kvadrat tenglama tuziladi",
     "Savol: diagonallari soni tomonlari sonidan 12 ta ko'p; "
     "ichki burchaklar yig'indisi =? "
     "Yechim: n^2-5n-24 = 0, n = 8. Javob: 1080.",
     "O'rta (3/5)", "Yuqori"),

    ("Muntazam ko'pburchak markazidagi burchaklar",
     "Markazdan uchlarga chizilgan kesmalar 360/n li burchaklar "
     "hosil qiladi; markaz va ikki uch teng yonli uchburchak beradi",
     "Savol: G --- markaz, burchak DGE + CGB + AGF =? "
     "Yechim: har biri 60. Javob: 180.",
     "Oson (2/5)", "Yuqori"),

    ("Muntazam ko'pburchakda diagonal va tomon orasidagi burchak",
     "Teng yonli uchburchak va ichki burchak orqali topiladi; "
     "ichki chizilgan burchak yoyning yarmiga teng",
     "Savol: muntazam oltiburchakda burchak DFC =? "
     "Yechim: DC yoyi 60. Javob: 30.",
     "O'rta (3/5)", "Yuqori"),

    ("Umumiy tomonli ikki muntazam ko'pburchak",
     "Umumiy tomonga tayangan ikkita muntazam ko'pburchakning "
     "burchaklari ayirmasi izlanadi",
     "Savol: oltiburchak va kvadrat, burchak BAG =? "
     "Yechim: 120 - 90. Javob: 30.",
     "O'rta (3/5)", "Yuqori"),

    ("Muntazam oltiburchak diagonallari uzunligi",
     "Kichik diagonal a*ildiz(3), katta diagonal 2a; markazdan "
     "uchgacha masofa tomonga teng",
     "Savol: ED = 6; EC + EB =? "
     "Yechim: 6ildiz(3) + 12. Javob: 6(2+ildiz3).",
     "O'rta (3/5)", "Yuqori"),

    ("Ichki nuqtadan tomonlargacha masofalar yig'indisi",
     "Muntazam n burchakda bu yig'indi n*apofemaga teng va nuqta "
     "joyiga bog'liq emas",
     "Savol: EF = 6ildiz(3); masofalar yig'indisi =? "
     "Yechim: 6*(a*ildiz3/2) = 3a*ildiz3. Javob: 54.",
     "Qiyin (4/5)", "O'rta"),

    ("Muntazam ko'pburchak yuzi (tomon yoki diagonal orqali)",
     "Muntazam oltiburchak yuzi (3ildiz3/2)a^2, sakkizburchak yuzi "
     "2(1+ildiz2)a^2; diagonal berilsa avval tomon topiladi",
     "Savol: FE = 6; S =? Yechim: (3ildiz3/2)*36. Javob: 54ildiz3.",
     "O'rta (3/5)", "Yuqori"),

    ("Muntazam ko'pburchak ichidagi shakl yuzi",
     "Uchlari ko'pburchak uchlari bo'lgan uchburchak yoki "
     "to'rtburchak yuzi butun yuzaning ulushi sifatida yoziladi",
     "Savol: oltiburchakda DE = 12; S(EDC) =? "
     "Yechim: (1/2)*144*sin120. Javob: 36ildiz3.",
     "O'rta (3/5)", "Yuqori"),

    ("Tomonlar o'rtalaridan hosil bo'lgan ko'pburchak",
     "O'rta nuqtalar ko'pburchagi ham muntazam bo'ladi; uning "
     "radiusi asl ko'pburchak apofemasiga teng",
     "Savol: oltiburchak EF = 8; o'rtalar oltiburchagi yuzi =? "
     "Yechim: tomoni 4ildiz3. Javob: 72ildiz3.",
     "Qiyin (4/5)", "O'rta"),

    ("Ko'pburchak burchaklari bo'yicha nostandart masalalar",
     "Tashqi burchaklar yig'indisi 360 va butun sonli shartlar "
     "yordamida tomonlar soni chegaralanadi",
     "Savol: barcha tashqi burchaklar har xil butun son; n eng ko'pi "
     "bilan nechta? Yechim: 1+2+...+n <= 360. Javob: 26.",
     "Qiyin (4/5)", "Past"),
]


def qo_sh(tekshir: bool = False) -> dict:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 173-qism mavzu usullari topilmadi")

        tartib = s["oxirgi"] or 0
        yangi, mavjud, qatorlar = 0, 0, []
        for nom, shab, namuna, qiy, chas in USULLAR:
            bor = db.execute('SELECT id, "order" FROM method_types '
                             "WHERE subtopic_id=? AND name=?",
                             (SUBTOPIC, nom)).fetchone()
            if bor:
                mavjud += 1
                qatorlar.append((bor["order"], nom, shab, namuna, qiy, chas))
                continue
            tartib += 1
            if not tekshir:
                db.execute(
                    'INSERT INTO method_types (subtopic_id, topic_id, '
                    'section_no, name, canonical_template, sample_solved, '
                    'difficulty, frequency, "order", created_at, name_locked) '
                    "VALUES (?,?,?,?,?,?,?,?,?,datetime('now'),1)",
                    (SUBTOPIC, s["topic_id"], s["section_no"], nom, shab,
                     namuna, qiy, chas, tartib))
            yangi += 1
            qatorlar.append((tartib, nom, shab, namuna, qiy, chas))

        if not tekshir:
            db.commit()
        return {"yangi": yangi, "mavjud": mavjud, "qatorlar": qatorlar}
    finally:
        db.close()


def excelga_yoz(qatorlar, tekshir: bool = False) -> int:
    import openpyxl

    wb = openpyxl.load_workbook(XLS)
    ws = wb["Misol turlari"]
    bor = {r[5].value for r in ws.iter_rows(min_row=2)
           if r[1].value == SUBTOPIC}

    oxirgi_qator, namuna = None, None
    for r in ws.iter_rows(min_row=2):
        if r[1].value == SUBTOPIC:
            oxirgi_qator, namuna = r[0].row, r
    if oxirgi_qator is None:
        raise SystemExit("XATO: Excelda 173-qism mavzu topilmadi")

    bolim, mavzu, qism = namuna[2].value, namuna[3].value, namuna[4].value

    qoshildi = 0
    for tartib, nom, shab, misol, qiy, chas in qatorlar:
        if nom in bor:
            continue
        qoshildi += 1
        if tekshir:
            continue
        oxirgi_qator += 1
        ws.insert_rows(oxirgi_qator)
        qiymat = [None, SUBTOPIC, bolim, mavzu, qism, nom, shab, misol,
                  qiy, chas]
        for i, v in enumerate(qiymat, 1):
            ws.cell(oxirgi_qator, i, v)

    if not tekshir and qoshildi:
        for i, r in enumerate(ws.iter_rows(min_row=2), 1):
            r[0].value = i
        zaxira = XLS.with_name(
            XLS.stem + "_zaxira_b17_" + datetime.now().strftime("%Y%m%d_%H%M")
            + XLS.suffix)
        shutil.copyfile(XLS, zaxira)
        wb.save(XLS)
        print("Excel zaxirasi:", zaxira.name)
    return qoshildi


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b17usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
