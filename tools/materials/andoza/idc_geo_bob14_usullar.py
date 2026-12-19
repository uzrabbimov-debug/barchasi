# -*- coding: utf-8 -*-
"""IDC "Geometriya" 14-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

168-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 14-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob14_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob14_usullar.py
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
    ("Parallelogrammda bissektrisa teng yonli uchburchak hosil qiladi",
     "Bissektrisa qarama-qarshi tomonni kesganda almashinuvchi "
     "burchaklar tengligidan teng yonli uchburchak chiqadi; kesma "
     "yon tomonga teng bo'ladi",
     "Savol: AE --- bissektrisa, BE = 7, EC = 3; P =? "
     "Yechim: AB = BE = 7, AD = 10. Javob: 34.",
     "O'rta (3/5)", "Yuqori"),

    ("Parallelogramm balandligi va burchaklari",
     "Balandlik hosil qilgan to'g'ri burchakli uchburchakdan "
     "burchak yoki tomon topiladi; qo'shni burchaklar yig'indisi 180",
     "Savol: BE ⟂ AD, burchak ABE = 42; burchak BCD =? "
     "Yechim: burchak A = 48. Javob: 48.",
     "Oson (2/5)", "Yuqori"),

    ("Diagonallar va ular orasidagi burchak orqali yuza",
     "Parallelogramm yuzi S = (1/2)*d1*d2*sin(alfa); yarim "
     "diagonallar berilsa to'liq diagonallarga o'tiladi",
     "Savol: BO = 4, AO = 4ildiz(2), burchak BOA = 45; S =? "
     "Yechim: d1 = 8, d2 = 8ildiz(2). Javob: 32.",
     "O'rta (3/5)", "Yuqori"),

    ("Diagonallar kesishmasidagi uchburchaklar yuzi",
     "Diagonallar parallelogrammni yuzi teng to'rt uchburchakka "
     "ajratadi; ixtiyoriy nuqta uchun qarama-qarshi uchburchaklar "
     "yig'indisi teng",
     "Savol: S(ABO) = 11, S(AOD) = 13, S(DOC) = 9; S(BOC) =? "
     "Yechim: 11 + 9 = 13 + x. Javob: 7.",
     "O'rta (3/5)", "Yuqori"),

    ("Ichki shakl yuzining butun yuzaga nisbati",
     "Tomon yoki diagonaldagi nuqtalar hosil qilgan uchburchak va "
     "to'rtburchak yuzi butun yuzaning aniq ulushi bo'ladi",
     "Savol: E --- BC o'rtasi, S(BFE) = 6; S(ABCD) =? "
     "Yechim: S(BFE) = S/12. Javob: 72.",
     "Qiyin (4/5)", "Yuqori"),

    ("Diagonal va tomondagi nisbatlar (o'xshashlik)",
     "Parallel tomonlar hosil qilgan o'xshash uchburchaklardan "
     "kesmalar nisbati yoziladi",
     "Savol: AE = ED, AF = 6; FC =? "
     "Yechim: AF:FC = AE:BC = 1:2. Javob: 12.",
     "O'rta (3/5)", "Yuqori"),

    ("Teng kesmalardan uchburchaklar tengligi",
     "BE = DC kabi shartlar teng yonli uchburchak yoki teng "
     "uchburchaklar beradi; burchaklar shu tenglikdan topiladi",
     "Savol: BE = DC, burchak ABE = 42; burchak ADC =? "
     "Yechim: ABE teng yonli. Javob: 111.",
     "Qiyin (4/5)", "O'rta"),

    ("Parallelogrammda metrik munosabatlar",
     "Diagonal, tomon va burchak orasidagi bog'lanish kosinuslar "
     "teoremasi yoki d1^2 + d2^2 = 2(a^2 + b^2) ayniyati bilan "
     "yoziladi",
     "Savol: tomonlari 10 va 12, burchak 60; katta diagonal =? "
     "Yechim: d^2 = 100 + 144 + 120. Javob: 2ildiz(91).",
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
            XLS.stem + "_zaxira_b14_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b14usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
