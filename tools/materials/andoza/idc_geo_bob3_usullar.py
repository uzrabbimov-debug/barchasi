# -*- coding: utf-8 -*-
"""IDC "Geometriya" 3-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

155-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob3_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob3_usullar.py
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

SUBTOPIC = 155

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Besh burchakli yulduz uchlaridagi burchaklar",
     "Yulduzning besh uchidagi burchaklar yig'indisi 180 darajaga teng; "
     "kesishma nuqtalari uchun tashqi burchak qoidasi ishlatiladi",
     "Savol: uchlardagi burchaklar 20, 30, 30, 40 daraja, beshinchisi? "
     "Yechim: 180 - 120. Javob: 60 daraja.",
     "O'rta (3/5)", "Yuqori"),

    ("Tashqi bissektrisalar orasidagi burchak",
     "Ikki tashqi bissektrisa orasidagi burchak 90 daraja - A/2 ga teng; "
     "ichki va tashqi bissektrisalar o'zaro perpendikulyar",
     "Savol: A burchagi 70 daraja, tashqi bissektrisalar orasidagi "
     "burchak? Yechim: 90 - 35. Javob: 55 daraja.",
     "Qiyin (4/5)", "O'rta"),

    ("Balandlik va bissektrisa orasidagi burchak",
     "Bir uchdan tushirilgan balandlik va bissektrisa orasidagi burchak "
     "qolgan ikki burchak ayirmasining yarmiga teng",
     "Savol: B = 50, C = 70 daraja, DAE burchagi? Yechim: (70-50)/2. "
     "Javob: 10 daraja.",
     "Qiyin (4/5)", "O'rta"),

    ("Kvadrat va muntazam uchburchak birikmasi",
     "Kvadratning 90 darajasi va muntazam uchburchakning 60 darajasi "
     "birlashadi; hosil bo'lgan teng yonli uchburchaklar orqali topiladi",
     "Savol: ABCD kvadrat, ABE muntazam uchburchak, EAD burchagi? "
     "Yechim: 90 - 60. Javob: 30 daraja.",
     "O'rta (3/5)", "O'rta"),

    ("Teng kesmalar zanjiri bo'lgan to'rtburchak (AB = BC = CD)",
     "Diagonal o'tkazilib, ikkita teng yonli uchburchakka bo'linadi va "
     "burchaklar ketma-ket topiladi",
     "Savol: AB=BC=CD, ABC=60, BCD=110 daraja, BAD? "
     "Yechim: 60 + 65. Javob: 125 daraja.",
     "Qiyin (4/5)", "O'rta"),

    ("Teng yonli uchburchaklar zanjiri (teng kesmalar bilan berilgan)",
     "Teng kesmalar teng yonli uchburchaklar hosil qiladi; tashqi burchak "
     "qoidasi bilan burchak zanjir bo'ylab ko'chiriladi",
     "Savol: BD=AD=AC, ABD=36 daraja, DAC? Yechim: ADC=72, ACD=72. "
     "Javob: 36 daraja.",
     "Qiyin (4/5)", "Yuqori"),

    ("Tashqi chizilgan aylana markazi orqali burchak (OA=OB=OC)",
     "OA=OB=OC bo'lsa O tashqi chizilgan aylana markazi; markaziy "
     "burchak ichki chizilgan burchakdan ikki marta katta",
     "Savol: AOC = 140 daraja, ABC? Yechim: 140/2. Javob: 70 daraja.",
     "O'rta (3/5)", "O'rta"),

    ("To'g'ri burchakli uchburchakda mediana va balandlik burchagi",
     "Gipotenuzaga o'tkazilgan mediana uning yarmiga teng; hosil bo'lgan "
     "teng yonli uchburchak orqali burchak topiladi",
     "Savol: CAB = 20 daraja, ECM? Yechim: 70 - 20. Javob: 50 daraja.",
     "Qiyin (4/5)", "O'rta"),

    ("Ichkariga qaragan to'rtburchak (bumerang)",
     "Ichkariga qaragan uchdagi burchak qolgan uchta burchak "
     "yig'indisiga teng",
     "Savol: BAD=30, ABC=60, BCD=40 daraja, ADC? Yechim: 30+60+40. "
     "Javob: 130 daraja.",
     "O'rta (3/5)", "Yuqori"),
]


def qo_sh(tekshir: bool = False) -> dict:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 155-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 155-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b3_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b3usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
