# -*- coding: utf-8 -*-
"""IDC "Geometriya" 7-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

161-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob7_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob7_usullar.py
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

SUBTOPIC = 161

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Mediana yuzani teng ikkiga bo'ladi",
     "Mediana uchburchakni yuzalari teng ikki uchburchakka ajratadi; "
     "yarim yuza Geron formulasi bilan hisoblanadi",
     "Savol: AB = 10, AC = 14, BD = 9 mediana, S(ABD) =? "
     "Yechim: AD = 7, Geron. Javob: 6 ildiz(26).",
     "O'rta (3/5)", "Yuqori"),

    ("O'rta chiziq hosil qilgan uchburchak yuzi",
     "O'rta chiziq uchburchakni to'rt teng yuzali qismga bo'ladi: "
     "kichik uchburchak yuzi asosiy yuzaning choragiga teng",
     "Savol: BD = 2, DE = 3, BE = 4 (DE o'rta chiziq), S(ABC) =? "
     "Yechim: 4 * S(BDE). Javob: 3 ildiz(15).",
     "O'rta (3/5)", "O'rta"),

    ("Kesishuvchi kesmalar hosil qilgan uchburchaklar yuzalari nisbati",
     "Vertikal burchaklar teng bo'lgani uchun yuzalar nisbati "
     "yon tomonlar ko'paytmalari nisbatiga teng",
     "Savol: AE = 6, DE = 5, BE = 4, CE = 3, S(ADE) = 10, S(BEC) =? "
     "Yechim: 10 * (4*3)/(6*5). Javob: 4.",
     "O'rta (3/5)", "Yuqori"),

    ("Gipotenuzaga balandlik va o'xshashlik orqali yuza",
     "Balandlik hosil qilgan uchburchaklar asosiyga o'xshash; "
     "proyeksiyalar orqali kerakli tomon topiladi",
     "Savol: CD = 8, DB = 18 (AD balandlik), S(ABC) =? "
     "Yechim: AD = 12, CB = 26. Javob: 156.",
     "O'rta (3/5)", "Yuqori"),

    ("Ichki nuqtadan tomonlargacha masofalar orqali yuza",
     "Ichki nuqta uchburchakni uchta uchburchakka bo'ladi; ularning "
     "yuzalari yig'indisi umumiy yuzaga teng",
     "Savol: tomonlari 25, 17, 28; masofalar 4 va 5, uchinchisi? "
     "Javob: 180/17.",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonlardagi nuqtalar nisbati orqali yuza",
     "Umumiy burchakli uchburchaklar yuzalari nisbati shu burchak "
     "tomonlaridagi kesmalar ko'paytmalari nisbatiga teng",
     "Savol: AD:AB = 1:3, AP:AC = 2:5, S(ADP):S(ABC) =? "
     "Javob: 2/15.",
     "Qiyin (4/5)", "O'rta"),

    ("Balandliklar bo'yicha uchburchak mavjudligi",
     "Balandliklar teskari proporsional tomonlarni beradi; "
     "uchburchak tengsizligi tekshiriladi",
     "Savol: balandliklari 2, 4, 5 bo'lgan uchburchak bormi? "
     "Yechim: tomonlar 10:5:4, 5+4 < 10. Javob: yo'q.",
     "Qiyin (4/5)", "Past"),

    ("Mediana va tomon orasidagi burchak orqali yuza",
     "Mediana ikki teng yuzali uchburchak hosil qiladi; sinuslar "
     "orqali tomonlar bog'lanadi",
     "Savol: BM mediana AB bilan 45, BC bilan 30 daraja; BC = 12 "
     "ildiz(2), BA =? Javob: 12.",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonga yasalgan kvadrat va uchburchak yuzi",
     "Kvadratning qarshi tomoni asosga parallel; masofalar ayirmasi "
     "yangi balandlikni beradi",
     "Savol: tomonlari 26, 17, 25; BC ga kvadrat yasalgan, S(ADE) =? "
     "Javob: 119/2.",
     "Qiyin (4/5)", "Past"),

    ("Perimetr va yuza bo'yicha tomonlarni topish",
     "To'g'ri burchakli uchburchak uchun P va S dan tenglamalar "
     "tizimi tuziladi",
     "Savol: P = 48, S = 96; tomonlar? Yechim: c = 20, a+b = 28, "
     "ab = 192. Javob: 12; 16; 20.",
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
            raise SystemExit("XATO: 161-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 161-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b7_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b7usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
