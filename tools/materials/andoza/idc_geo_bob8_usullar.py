# -*- coding: utf-8 -*-
"""IDC "Geometriya" 8-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

163-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob8_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob8_usullar.py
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

SUBTOPIC = 163

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("To'g'ri burchakli uchburchakda bissektrisa asosi orqali tomon",
     "AD bissektrisa gipotenuzani emas, katetni bo'ladi: BD/DC = AB/AC; "
     "AC ni Pifagor teoremasi bilan bog'lab tenglama tuziladi",
     "Savol: burchak B = 90, BD = 3, DC = 5, AC =? "
     "Yechim: AB = 3AC/5, AB^2 + 64 = AC^2. Javob: 10.",
     "O'rta (3/5)", "Yuqori"),

    ("Bissektrisa uzunligi burchak orqali (l = 2ab cos(a/2)/(a+b))",
     "Uchburchak yuzalari ayniyatidan kelib chiqadi: S(ABL) + S(ALC) "
     "= S(ABC); burchak 60, 90 yoki 120 bo'lganda qulay",
     "Savol: burchak A = 120, AB = 4, AC = 8, AL =? "
     "Yechim: 2*4*8*cos60/12. Javob: 8/3.",
     "O'rta (3/5)", "Yuqori"),

    ("Bissektrisada teng kesmalar sharti (AL = BL, LC = AL)",
     "Teng yonlilik shartini bissektrisa uzunligi formulasi bilan "
     "birlashtirib, noma'lum kesma uchun tenglama tuziladi",
     "Savol: AB = 6, AC = 12, AL = BL, AL =? "
     "Yechim: t^2 = 72 - 2t^2. Javob: 2 ildiz(6).",
     "Qiyin (4/5)", "O'rta"),

    ("Bissektrisa uchburchak yuzini tomonlarga proporsional bo'ladi",
     "ABD va ADC uchburchaklarning balandligi umumiy, shuning uchun "
     "yuzalar nisbati BD:DC = AB:AC ga teng",
     "Savol: AB = 12, AC = 16, S(ABD) = 36, S(ADC) =? "
     "Yechim: 36*16/12. Javob: 48.",
     "Oson (2/5)", "Yuqori"),

    ("Bissektrisa hosil qilgan teng uchburchaklar",
     "Bissektrisa bo'ylab ikki uchburchak teng bo'ladi (burchak-tomon-"
     "burchak), shuning uchun mos tomonlar teng deb olinadi",
     "Savol: burchak DAB = burchak DCB = 90, AD = 8, CB = 6, AB*DC =? "
     "Yechim: DC = AD, AB = CB. Javob: 48.",
     "Qiyin (4/5)", "O'rta"),

    ("Bissektrisa nuqtasidan tomonlargacha teng masofa",
     "Bissektrisadagi nuqta burchak tomonlaridan bir xil uzoqlikda; "
     "perpendikulyar asoslari teng uchburchaklar hosil qiladi",
     "Savol: DE = 5, EC = 8, BC = 17, BD =? "
     "Yechim: CF = 8, DF = 5, BF = 9. Javob: ildiz(106).",
     "Qiyin (4/5)", "O'rta"),

    ("45 gradusli bissektrisa va uchburchak yuzi",
     "To'g'ri burchak bissektrisasi uni ikki 45 gradusga bo'ladi; "
     "yuzalar nisbati qo'shni tomonlar nisbatiga teng",
     "Savol: CA = 10, AB = 15, burchak A = 90, S(CAD) =? "
     "Yechim: S = 75, nisbat 10:15. Javob: 30.",
     "O'rta (3/5)", "Yuqori"),

    ("Ichki markaz orqali yuza (S = P*r/2)",
     "Ichki markaz uchburchakni uchta uchburchakka ajratadi; ularning "
     "yuzalari mos tomonlarga proporsional",
     "Savol: AB = AC = 10, BC = 12, S(AOC) =? "
     "Yechim: S = 48, nisbat 10/32. Javob: 15.",
     "O'rta (3/5)", "Yuqori"),

    ("Bissektrisa asoslari bo'yicha perimetr chegaralari",
     "Tomonlar nisbati bissektrisa asosidan olinadi, uchburchak "
     "tengsizligi esa koeffitsientga chegara qo'yadi",
     "Savol: BD = 5, DC = 8, P ning eng katta va eng kichik butun "
     "qiymati? Yechim: 1 < k < 13/3, P = 13(1+k). Javob: 69 va 27.",
     "Qiyin (4/5)", "Past"),

    ("Bissektrisa uzunligi va Geron formulasi bilan yuza",
     "Bissektrisa kesmalaridan tomonlar topiladi, so'ng yuza Geron "
     "formulasi bilan hisoblanadi",
     "Savol: AE = 10, EB = 15, CE = 24, S(ABC) =? "
     "Yechim: CA = 22, CB = 33, AB = 25. Javob: 60 ildiz(21).",
     "Qiyin (4/5)", "O'rta"),

    ("Uchdan ichki markazgacha masofa (AI = r/sin(A/2))",
     "Ichki aylana radiusi Geron formulasidan, yarim burchak sinusi "
     "esa kosinuslar teoremasidan topiladi",
     "Savol: AB = 6, AC = 8, BC = 7, AI =? "
     "Yechim: r = ildiz(15)/2, sin(A/2) = ildiz(15)/8. Javob: 4.",
     "Qiyin (4/5)", "Past"),

    ("Bissektrisa hosil qilgan burchaklar va trigonometriya",
     "Bissektrisa yasagan burchaklar sinuslar teoremasi bilan "
     "bog'lanadi; balandlik va proyeksiyalar nisbati chiqariladi",
     "Savol: burchak DBC = 30, BC = ildiz(3), AD =? "
     "Yechim: CD = (3ildiz2-ildiz6)/2, AD = CD*ildiz6/3. "
     "Javob: ildiz(3) - 1.",
     "Qiyin (4/5)", "Past"),

    ("Perimetrlar orqali tomonlarni topish",
     "Bo'lakcha uchburchaklar perimetrlari yig'indisi va ayirmasidan "
     "bissektrisa uzunligi hamda tomonlar nisbati chiqariladi",
     "Savol: P(ABC) = 63, P(ABE) = 45, P(AEC) = 54, tomonlar? "
     "Yechim: AE = 18, c:b = 3:4. Javob: 18; 21; 24.",
     "Qiyin (4/5)", "Past"),

    ("Ikki o'tkir burchak bissektrisalari (to'g'ri burchakli uchburchak)",
     "Bir bissektrisa katetni bo'lgan nisbatdan tomonlar topiladi, "
     "so'ng ikkinchi bissektrisa uzunligi hisoblanadi",
     "Savol: bissektrisa katetni 8 va 10 ga bo'ladi, ikkinchisi? "
     "Yechim: tomonlar 18, 24, 30. Javob: 9 ildiz(5).",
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
            raise SystemExit("XATO: 163-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 163-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b8_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b8usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
