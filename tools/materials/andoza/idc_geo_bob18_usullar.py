# -*- coding: utf-8 -*-
"""IDC "Geometriya" 18-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

175-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 18-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob18_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob18_usullar.py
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

SUBTOPIC = 175

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Radius va vatar: markazdan vatargacha masofa",
     "Markazdan vatarga tushirilgan perpendikulyar uni teng ikkiga "
     "bo'ladi; radius, yarim vatar va masofa Pifagor uchburchagini "
     "hosil qiladi",
     "Savol: AB = 24, OC = 5; r =? "
     "Yechim: r^2 = 144 + 25. Javob: 13.",
     "Oson (2/5)", "Yuqori"),

    ("Diametrga tayangan ichki chizilgan burchak",
     "Diametrga tayangan burchak 90 ga teng; uchburchakning qolgan "
     "burchaklari 90 gacha to'ldiradi",
     "Savol: AB --- diametr, burchak CAB = 29; burchak ABC =? "
     "Yechim: 90 - 29. Javob: 61.",
     "Oson (2/5)", "Yuqori"),

    ("Diametrga tushirilgan perpendikulyar (proporsional kesmalar)",
     "CD^2 = AD*DB va AC^2 = AD*AB munosabatlari ishlatiladi",
     "Savol: AD = 10, DB = 2; CD =? "
     "Yechim: CD^2 = 20. Javob: 2ildiz(5).",
     "O'rta (3/5)", "Yuqori"),

    ("Urinma va radius: to'g'ri burchakli uchburchak",
     "Urinish nuqtasidagi radius urinmaga perpendikulyar; "
     "tashqi nuqtadan chiqqan ikki urinma teng",
     "Savol: OB = 7, AB = 24; AO =? "
     "Yechim: 49 + 576. Javob: 25.",
     "Oson (2/5)", "Yuqori"),

    ("Ikki aylananing o'zaro joylashuvi",
     "Tashqi urinishda markazlar orasidagi masofa radiuslar "
     "yig'indisiga, ichki urinishda ayirmasiga teng",
     "Savol: r1 = 12, r2 = 5, tashqi urinish; O1O2 =? "
     "Yechim: 12 + 5. Javob: 17.",
     "Oson (2/5)", "Yuqori"),

    ("Urinma-kesuvchi va urinmalar orasidagi burchak",
     "Urinma kvadrati kesuvchining tashqi va to'liq bo'laklari "
     "ko'paytmasiga teng; ikki urinma orasidagi burchak markaziy "
     "burchakni 180 gacha to'ldiradi",
     "Savol: AB = 6 (kesuvchi), AC = 12 (urinma); r =? "
     "Yechim: 144 = 6(6+2r). Javob: 9.",
     "O'rta (3/5)", "Yuqori"),

    ("Kesishuvchi vatarlar va parallel vatarlar",
     "AE*EB = CE*ED; parallel vatarlar orasidagi masofa markazdan "
     "olingan masofalar ayirmasi yoki yig'indisi",
     "Savol: AE = 2, EB = 12, CE = 4, ED = 6; r =? "
     "Yechim: koordinatalar bilan. Javob: 5ildiz(2).",
     "Qiyin (4/5)", "O'rta"),

    ("Burchakka ichki chizilgan aylana va urinma kesma",
     "Bir nuqtadan chiqqan urinmalar teng: DE = DB, EF = FC; "
     "shu tenglikdan perimetr yoki kesma topiladi",
     "Savol: AD = 11, BD = 3; P(ADF) =? "
     "Yechim: P = 2*AB. Javob: 28.",
     "O'rta (3/5)", "O'rta"),

    ("Bo'yalgan soha yuzi (doira, uchburchak va kvadrat orqali)",
     "Bo'yalgan soha bir necha oddiy shakl yuzalarining yig'indisi "
     "yoki ayirmasi sifatida yoziladi",
     "Savol: kvadrat AB = 12, ichki chizilgan doira; bo'yalgan "
     "soha =? Yechim: 144 - 36pi. Javob: 144-36pi.",
     "O'rta (3/5)", "Yuqori"),

    ("Yarim doiralar va egri chiziqli shakllar yuzi",
     "Bir necha yarim doira yuzalari qo'shilib-ayrilib bo'yalgan "
     "soha topiladi; teng aylanalar orasidagi egri uchburchak "
     "uchburchak minus uchta sektor",
     "Savol: AC = 12, CB = 8 diametrli yarim doiralar; S =? "
     "Yechim: 50pi - 18pi + 8pi. Javob: 40pi.",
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
            raise SystemExit("XATO: 175-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 175-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b18_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b18usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
