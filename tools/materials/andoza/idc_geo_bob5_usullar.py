# -*- coding: utf-8 -*-
"""IDC "Geometriya" 5-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

157-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob5_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob5_usullar.py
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

SUBTOPIC = 157

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Gipotenuzaga tushirilgan mediana (yarim gipotenuza)",
     "To'g'ri burchak uchidan gipotenuzaga tushirilgan mediana "
     "gipotenuzaning yarmiga teng",
     "Savol: AB = 6, BC = 8, BD mediana. Yechim: AC = 10, BD = 5. "
     "Javob: 5.",
     "Oson (2/5)", "Yuqori"),

    ("Katetga tushirilgan mediana",
     "Katetga tushirilgan mediana kvadrati: qarshi katet kvadrati "
     "ustiga yarim katet kvadrati qo'shiladi",
     "Savol: bir kateti 6, unga mediana ildiz(73). Yechim: b^2 + 9 = 73, "
     "b = 8. Javob: perimetr 24.",
     "Qiyin (4/5)", "O'rta"),

    ("Mediana va balandlik hosil qilgan uchburchak",
     "Gipotenuzaga tushirilgan mediana va balandlik orasidagi kesma "
     "proyeksiyalar ayirmasi orqali topiladi",
     "Savol: AB = 15, BC = 20, BDE perimetri? Yechim: BD = 12,5, "
     "BE = 12, DE = 3,5. Javob: 28.",
     "Qiyin (4/5)", "O'rta"),

    ("Zinapoyasimon siniq chiziq uchlari orasidagi masofa",
     "Ketma-ket perpendikulyar kesmalar koordinata bo'yicha "
     "qo'shilib, Pifagor teoremasi qo'llanadi",
     "Savol: CD = 5, BC = 6, BA = 3, AD =? Yechim: gorizontal 2, "
     "vertikal 6 emas -- to'g'ri hisob: ildiz(100). Javob: 10.",
     "O'rta (3/5)", "O'rta"),

    ("Ketma-ket balandliklar zanjiri",
     "Ichma-ich joylashgan to'g'ri burchakli uchburchaklarda balandlik "
     "munosabatlari ketma-ket qo'llanadi",
     "Savol: BE⊥EC, ED⊥BC, DA⊥EC, EA = 2, AC = 4, BD =? "
     "Javob: ildiz(6).",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonlari progressiya tashkil etuvchi to'g'ri burchakli uchburchak",
     "Tomonlar arifmetik yoki geometrik progressiya hadlari sifatida "
     "yozilib, Pifagor teoremasi tenglama beradi",
     "Savol: tomonlari arifmetik progressiya, katta katet : kichik "
     "katet? Yechim: 3, 4, 5. Javob: 4:3.",
     "Qiyin (4/5)", "O'rta"),

    ("Mediana yoki balandlik ajratgan perimetrlar",
     "Ikki qismning perimetrlari orqali tomonlar uchun tenglamalar "
     "tizimi tuziladi",
     "Savol: mediana ajratgan perimetrlar 32 va 36. Javob: 48.",
     "Qiyin (4/5)", "Past"),

    ("Katetlardagi nuqtalar va to'g'ri burchak sharti",
     "Katetlarda olingan nuqtalar teng yonli uchburchaklar hosil "
     "qiladi; burchaklar yig'indisi 90 daraja shartini beradi",
     "Savol: AK = BL = 2, KM = ML = x, KML = 90 daraja. Javob: 2.",
     "Qiyin (4/5)", "Past"),

    ("To'g'ri burchakli uchburchakda trigonometrik nisbatlar",
     "Sinus, kosinus va tangens katetlar nisbati orqali yoziladi",
     "Savol: katetlari 12 va 5, sinuslar yig'indisi? "
     "Yechim: 1 + 12/13 + 5/13. Javob: 2 4/13.",
     "O'rta (3/5)", "O'rta"),

    ("O'rta perpendikulyar ajratgan kesmalar nisbati",
     "O'rta perpendikulyar nuqtasidan uchlargacha masofalar teng "
     "bo'lishidan nisbat topiladi",
     "Savol: AB = 2 ildiz(3), AC = 4, BAC = 150 daraja, BD:DC? "
     "Javob: 5:2.",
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
            raise SystemExit("XATO: 157-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 157-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b5_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b5usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
