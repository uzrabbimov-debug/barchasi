# -*- coding: utf-8 -*-
"""IDC "Geometriya" 16-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

172-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 16-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob16_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob16_usullar.py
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

SUBTOPIC = 172

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Trapetsiya yuzi: o'rta chiziq va balandlik",
     "S = (a+b)/2 * h = m * h; berilganlardan biri noma'lum bo'lsa "
     "shu tenglikdan topiladi",
     "Savol: o'rta chiziq 6, balandlik 4; S =? "
     "Yechim: 6*4. Javob: 24.",
     "Oson (2/5)", "Yuqori"),

    ("Yuza orqali asos yoki balandlikni topish",
     "Yuza formulasidan noma'lum asos yoki balandlik uchun "
     "tenglama tuziladi",
     "Savol: DC = 9, AB = 13, S = 88; h =? "
     "Yechim: 11h = 88. Javob: 8.",
     "Oson (2/5)", "Yuqori"),

    ("Yon tomonlar bo'yicha balandlikni topish",
     "Ikkala uchidan balandlik tushirilib, asoslar ayirmasi ikki "
     "to'g'ri burchakli uchburchakka bo'linadi",
     "Savol: AB = 4, AD = 13, BC = 20, DC = 25; S =? "
     "Yechim: proyeksiyalar 5 va 16, h = 12. Javob: 174.",
     "O'rta (3/5)", "Yuqori"),

    ("Burchak orqali balandlik va yuza",
     "Balandlik yon tomon va burchak orqali h = c*sin(alfa) "
     "ko'rinishida yoziladi",
     "Savol: AB = 6, burchak ABC = 45, asoslar 3 va 11; S =? "
     "Yechim: h = 3ildiz(2). Javob: 21ildiz(2).",
     "O'rta (3/5)", "Yuqori"),

    ("Diagonal yon tomonga perpendikulyar bo'lgan trapetsiya",
     "To'g'ri burchakli uchburchakda balandlik xossasi "
     "h^2 = p*q ishlatiladi",
     "Savol: DH = 9, HC = 4, burchak DBC = 90; S =? "
     "Yechim: BH = 6, asoslar 5 va 13. Javob: 54.",
     "Qiyin (4/5)", "O'rta"),

    ("Diagonallar hosil qilgan uchburchaklar yuzi",
     "S(AOB) va S(DOC) berilsa butun yuza (ildiz(S1)+ildiz(S2))^2 "
     "ga teng; yon uchburchaklar geometrik o'rtaga teng",
     "Savol: S(AOB) = 9, S(DOC) = 16; S =? "
     "Yechim: (3+4)^2. Javob: 49.",
     "O'rta (3/5)", "Yuqori"),

    ("Asoslar nisbati va yuzalar nisbati",
     "Diagonallar kesishmasi asoslar nisbatida bo'ladi; "
     "uchburchaklar yuzalari shu nisbat kvadratida bog'lanadi",
     "Savol: AB:DC = 1:3, S(AOB) = 2; S =? "
     "Yechim: 2 + 18 + 6 + 6. Javob: 32.",
     "O'rta (3/5)", "Yuqori"),

    ("Yon tomon o'rtasi orqali yuza",
     "Yon tomon o'rtasidan chizilgan uchburchak yuzi butun "
     "trapetsiya yuzasining yarmiga teng",
     "Savol: BE = EC, S(ADE) = 10; S =? "
     "Yechim: S = 2*10. Javob: 20.",
     "O'rta (3/5)", "O'rta"),

    ("Diagonallar va ular orasidagi burchak orqali yuza",
     "S = (1/2)*d1*d2*sin(fi); diagonallar perpendikulyar bo'lsa "
     "S = (1/2)*d1*d2 va balandlik asoslar yarim yig'indisiga teng",
     "Savol: d1 = 12, d2 = 10ildiz(3), burchak 60; S =? "
     "Yechim: (1/2)*12*10ildiz(3)*sin60. Javob: 90.",
     "O'rta (3/5)", "Yuqori"),

    ("Asoslarga parallel kesma yuzani bo'lishi",
     "Kesma uzunligi x^2 = (n*b^2 + m*a^2)/(m+n) formulasi bilan "
     "topiladi; yuzalar nisbati kesma va balandlik bo'laklari "
     "orqali yoziladi",
     "Savol: asoslar 8 va 12, yuzani teng ikkiga bo'luvchi kesma? "
     "Yechim: x^2 = (64+144)/2. Javob: ildiz(104).",
     "Qiyin (4/5)", "O'rta"),
]


def qo_sh(tekshir: bool = False) -> dict:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 172-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 172-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b16_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b16usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
