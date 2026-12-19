# -*- coding: utf-8 -*-
"""IDC "Geometriya" 15-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

171-qism mavzuda ("Parallelogramm, romb va ularning xossalari") 10 ta
usul bor edi. Kitobning 15-mavzusida ularga to'g'ri kelmaydigan yana
10 ta tip uchraydi. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob15_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob15_usullar.py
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

SUBTOPIC = 171

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Trapetsiya bissektrisalari hosil qilgan burchak",
     "Yon tomondagi burchaklar yig'indisi 180 bo'lgani uchun ikkita "
     "bissektrisa orasidagi burchak 90 ga teng; boshqa uchlardan "
     "chiqqan bissektrisalar uchburchak burchaklaridan topiladi",
     "Savol: A va B dan bissektrisalar; burchak AEB =? "
     "Yechim: (A + B)/2 = 90. Javob: 90.",
     "O'rta (3/5)", "Yuqori"),

    ("Trapetsiyada teng yonli uchburchaklar (bissektrisa yoki "
     "teng tomonlar)",
     "Asoslar parallel bo'lgani uchun almashinuvchi burchaklar teng; "
     "bissektrisa yoki teng tomon teng yonli uchburchak beradi",
     "Savol: AB = BC, AC = AD, burchak ABC = 112; burchak ADC =? "
     "Yechim: burchak BCA = 34 = burchak CAD. Javob: 73.",
     "O'rta (3/5)", "Yuqori"),

    ("O'rta chiziq va diagonallar hosil qilgan kesmalar",
     "Diagonallar o'rta chiziqni uchta bo'lakka ajratadi: chetkilari "
     "kichik asosning yarmi, o'rtasi asoslar ayirmasining yarmi",
     "Savol: BC = 10, AD = 26; GH =? "
     "Yechim: (26-10)/2. Javob: 8.",
     "O'rta (3/5)", "Yuqori"),

    ("Balandlik tushirib to'g'ri burchakli uchburchak hosil qilish",
     "Kichik asosdan balandlik tushirilsa katta asos uch bo'lakka "
     "ajraladi; teng yonli trapetsiyada chetki bo'laklar teng",
     "Savol: AB = CD, AE = 5, ED = 15; BC =? "
     "Yechim: AD = 20, BC = 20 - 2*5. Javob: 10.",
     "O'rta (3/5)", "Yuqori"),

    ("Trapetsiya burchaklari va yon tomonlar (proyeksiyalar)",
     "Yon tomonlarning asosdagi proyeksiyalari asoslar ayirmasini "
     "beradi; balandlik ikkala tomondan bir xil yoziladi",
     "Savol: burchak A = 60, burchak D = 45, AB = 4ildiz(2); CD =? "
     "Yechim: h = 2ildiz(6). Javob: 4ildiz(3).",
     "Qiyin (4/5)", "Yuqori"),

    ("Diagonallar kesishmasi va o'xshash uchburchaklar",
     "Diagonallar kesishmasi ularni asoslar nisbatida bo'ladi; "
     "kesishmadan o'tuvchi parallel kesma garmonik o'rtaga teng",
     "Savol: BC = 9, AD = 18, OC = 7; AO =? "
     "Yechim: AO:OC = 2:1. Javob: 14.",
     "O'rta (3/5)", "Yuqori"),

    ("Asoslarga parallel kesma va yon tomon nisbati",
     "Yon tomonni k:(1-k) nisbatda bo'luvchi parallel kesma "
     "asoslarning shu nisbatdagi o'rtacha qiymatiga teng",
     "Savol: BC = 20, AD = 45, AE:EB = 3:2; EF =? "
     "Yechim: 20*(3/5) + 45*(2/5). Javob: 30.",
     "Qiyin (4/5)", "Yuqori"),

    ("Diagonallari perpendikulyar trapetsiya",
     "Diagonallar perpendikulyar bo'lsa balandlik asoslar yarim "
     "yig'indisiga teng; teng yonli holda yon tomon Pifagor bilan "
     "topiladi",
     "Savol: BC = 6, AD = 12, AC ⟂ BD; AB =? "
     "Yechim: h = 9, yarim ayirma 3. Javob: 3ildiz(10).",
     "Qiyin (4/5)", "O'rta"),

    ("Trapetsiya diagonali va yon tomon orasidagi to'g'ri burchak",
     "AC ⟂ CD bo'lsa AC^2 = AD * AE (E --- C ning asosdagi "
     "proyeksiyasi); teng yonli trapetsiyada AE = (AD + BC)/2",
     "Savol: BC = 8, AD = 20, AC ⟂ CD; AC =? "
     "Yechim: AC^2 = 20*14. Javob: 2ildiz(70).",
     "Qiyin (4/5)", "O'rta"),

    ("Trapetsiyaning metrik va aralash masalalari",
     "Asoslar ayirmasi bo'yicha uchburchak yasash, o'rta chiziq va "
     "asoslar o'rtalarini tutashtiruvchi kesma munosabatlari "
     "ishlatiladi",
     "Savol: yon tomonlari 30 va 40, asoslari 20 va 70; balandlik =? "
     "Yechim: 30-40-50 uchburchak. Javob: 24.",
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
            raise SystemExit("XATO: 171-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 171-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b15_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b15usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
