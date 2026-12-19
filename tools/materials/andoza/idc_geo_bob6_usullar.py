# -*- coding: utf-8 -*-
"""IDC "Geometriya" 6-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

160-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob6_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob6_usullar.py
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

SUBTOPIC = 160

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Maxsus burchakli to'g'ri burchakli uchburchak (30, 45, 60 daraja)",
     "Katet va gipotenuza maxsus burchak sinus/kosinusi orqali "
     "bog'lanadi",
     "Savol: AC = 4, CBA = 30 daraja, AB =? Yechim: 4/sin30. Javob: 8.",
     "Oson (2/5)", "Yuqori"),

    ("15 va 75 darajali to'g'ri burchakli uchburchak",
     "tg15 = 2 - ildiz(3) va tg75 = 2 + ildiz(3) qiymatlaridan "
     "foydalaniladi",
     "Savol: AC = 2 - ildiz(3), ABC = 15 daraja, CB =? "
     "Yechim: AC/tg15. Javob: 1.",
     "Qiyin (4/5)", "O'rta"),

    ("Sinuslar teoremasi bilan tomon topish",
     "a/sinA = b/sinB = c/sinC munosabatidan noma'lum tomon topiladi",
     "Savol: BAC = 30, BCA = 45 daraja, BC = 4 ildiz(2), AB =? "
     "Javob: 8.",
     "O'rta (3/5)", "Yuqori"),

    ("Gipotenuzaga balandlik va maxsus burchaklar",
     "Balandlik gipotenuzani ikki proyeksiyaga bo'ladi; burchaklar "
     "orqali har biri hisoblanadi",
     "Savol: CD balandlik, CD = 6, ABC = 30 daraja, AC =? "
     "Javob: 4 ildiz(3).",
     "O'rta (3/5)", "Yuqori"),

    ("Ichma-ich to'g'ri burchakli uchburchaklar zanjiri",
     "Bir necha perpendikulyar hosil qilgan uchburchaklarda "
     "burchaklar ko'chirilib, tomonlar ketma-ket topiladi",
     "Savol: AB perp BC, DE perp AC, BAC = 60 daraja, BD = 4, DE = 4, "
     "AB =? Javob: 4 ildiz(3).",
     "Qiyin (4/5)", "O'rta"),

    ("Kesishuvchi kesmalar: vertikal burchak orqali kosinus teoremasi",
     "Kesishish nuqtasidagi vertikal burchaklar teng, shuning uchun "
     "bir uchburchakdan topilgan kosinus ikkinchisida ishlatiladi",
     "Savol: AB = 4, AE = 3, BE = 4, ED = 6, EC = 8, CD =? Javob: 8.",
     "Qiyin (4/5)", "Yuqori"),

    ("To'rtburchakda kosinuslar teoremasi",
     "To'rtburchak diagonal yoki koordinata bilan ikki uchburchakka "
     "ajratilib, kosinus teoremasi qo'llanadi",
     "Savol: DAB = 120 daraja, AD = 6, AB = 9, BC = 4 ildiz(3), DC =? "
     "Javob: 7 ildiz(3).",
     "Qiyin (4/5)", "O'rta"),

    ("Styuart teoremasi (ichki kesma uzunligi)",
     "AB^2*DC + AC^2*BD - AD^2*BC = BC*BD*DC munosabati",
     "Savol: AB = 7, BD = 1, CD = 4, AC = 8, AD =? Javob: 4 ildiz(3).",
     "Qiyin (4/5)", "O'rta"),

    ("Burchak turiga ko'ra tomon oralig'i",
     "Burchak 90 yoki 60 darajadan kichik/katta bo'lishi kosinus "
     "teoremasida tomonga chegara qo'yadi",
     "Savol: AB = 6, AC = 8, alfa < 90 daraja, BC oralig'i? "
     "Javob: (2;10).",
     "O'rta (3/5)", "Yuqori"),

    ("Bissektrisalar kesishmasi orqali tomon topish",
     "Ichki markazda BIC = 90 + A/2, tashqi markazda BKC = 90 - A/2; "
     "so'ng kosinus teoremasi",
     "Savol: BI = 2 ildiz(3), CI = 2, BAC = 120 daraja, BC =? "
     "Javob: 2 ildiz(7).",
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
            raise SystemExit("XATO: 160-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 160-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b6_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b6usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
