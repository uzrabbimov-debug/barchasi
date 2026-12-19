# -*- coding: utf-8 -*-
"""IDC "Geometriya" 13-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

168-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 13-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob13_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob13_usullar.py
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

SUBTOPIC = 168

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Romb diagonali burchakni teng ikkiga bo'ladi",
     "Romb diagonali uchidagi burchakni teng ikkiga bo'ladi; "
     "qo'shni burchaklar yig'indisi 180 ekanidan qolgani topiladi",
     "Savol: burchak CAD = 30; burchak BDA =? "
     "Yechim: burchak A = 60, burchak D = 120. Javob: 60.",
     "Oson (2/5)", "Yuqori"),

    ("Romb balandligi tomon va burchak orqali",
     "Rombning balandligi h = a*sin(alfa); balandlik va tomon "
     "berilsa burchak sinusi orqali topiladi",
     "Savol: AB = 6, burchak BAD = 60; BF =? "
     "Yechim: h = 6*sin60. Javob: 3ildiz(3).",
     "Oson (2/5)", "Yuqori"),

    ("Diagonallar kesishmasidan tomongacha masofa",
     "Diagonallar perpendikulyar bo'lgani uchun yarim diagonallar "
     "to'g'ri burchakli uchburchak katetlari; markazdan tomonga "
     "tushirilgan perpendikulyar gipotenuzaga balandlikdir",
     "Savol: AO = 12, OD = 5; OE =? "
     "Yechim: AD = 13, OE = 12*5/13. Javob: 60/13.",
     "O'rta (3/5)", "Yuqori"),

    ("Balandlik tomonni bo'lgan bo'laklari",
     "Balandlik tushgan tomon bo'laklari qo'shilib tomonni beradi; "
     "Pifagor teoremasi balandlikni yoki bo'lakni topadi",
     "Savol: AH = 10, HD = 16; BH =? "
     "Yechim: AB = 26, BH^2 = 26^2 - 10^2. Javob: 24.",
     "O'rta (3/5)", "Yuqori"),

    ("Diagonal bo'laklari orqali burchak trigonometriyasi",
     "Yarim diagonallar to'g'ri burchakli uchburchak katetlari "
     "bo'lgani uchun sinus va kosinus bevosita yoziladi; "
     "sin2alfa = 2*sin*cos bilan hisoblanadi",
     "Savol: AE = 4, BE = 3; sin2alfa =? "
     "Yechim: sin = 3/5, cos = 4/5. Javob: 24/25.",
     "O'rta (3/5)", "O'rta"),

    ("Romb ichidagi uchburchak yuzining butun yuzaga nisbati",
     "Tomon o'rtasi yoki nisbatda olingan nuqta yasagan uchburchak "
     "yuzi butun romb yuzasining aniq ulushi bo'ladi",
     "Savol: M --- BC o'rtasi, S(BAM) = 30; S(ABCD) =? "
     "Yechim: S(BAM) = S/4. Javob: 120.",
     "O'rta (3/5)", "Yuqori"),

    ("Uchburchakka ichki chizilgan romb",
     "Romb tomonlari uchburchak tomonlariga parallel bo'lgani uchun "
     "o'xshashlikdan a = b*c/(b+c) chiqadi",
     "Savol: AB = 5, BC = 7, BDEF romb; P =? "
     "Yechim: a = 35/12. Javob: 35/3.",
     "Qiyin (4/5)", "O'rta"),

    ("Diagonallar va tomon munosabati (d1^2 + d2^2 = 4a^2)",
     "Diagonallar kvadratlari yig'indisi tomon kvadratining to'rt "
     "barobariga teng; perimetr yoki yig'indi berilsa shu ayniyat "
     "orqali yuza topiladi",
     "Savol: P = 30, d1 + d2 = 21; S =? "
     "Yechim: d1*d2 = 108. Javob: 54.",
     "Qiyin (4/5)", "O'rta"),

    ("Romb burchaklari va balandliklar orasidagi burchak",
     "Bir uchdan chiqqan ikki balandlik orasidagi burchak romb "
     "burchagini to'ldiradi; bissektrisa va perpendikulyarlar "
     "hosil qilgan burchaklar shu munosabatdan topiladi",
     "Savol: balandliklar orasidagi burchak 72; o'tkir burchak =? "
     "Yechim: 180 - 108. Javob: 72.",
     "Qiyin (4/5)", "O'rta"),

    ("Rombga ichki chizilgan kvadrat va tomondagi nuqtalar",
     "Diagonallarga parallel tomonli kvadrat uchun s = 2pq/(p+q); "
     "tomonlarda teng kesmalar olinsa hosil bo'lgan uchburchak "
     "muntazam bo'ladi",
     "Savol: diagonallar 12 va 10; kvadrat perimetri =? "
     "Yechim: s = 60/11. Javob: 240/11.",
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
            raise SystemExit("XATO: 168-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 168-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b13_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b13usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
