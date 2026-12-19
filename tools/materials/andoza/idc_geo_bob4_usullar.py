# -*- coding: utf-8 -*-
"""IDC "Geometriya" 4-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

156-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob4_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob4_usullar.py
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

SUBTOPIC = 156

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("O'rta chiziq va uning uzunligi",
     "Uchburchak o'rta chizig'i uchinchi tomonga parallel va uning "
     "yarmiga teng",
     "Savol: EF o'rta chiziq, EF = 6, AC =? Yechim: 2*6. Javob: 12.",
     "Oson (2/5)", "Yuqori"),

    ("O'rta chiziqlar uchburchagi perimetri",
     "Tomonlar o'rtalarini tutashtirishdan hosil bo'lgan uchburchak "
     "perimetri asosiy uchburchak perimetrining yarmiga teng",
     "Savol: P(EFD) = 25, P(ABC) =? Yechim: 2*25. Javob: 50.",
     "Oson (2/5)", "Yuqori"),

    ("Mediana asosining teng bo'laklari",
     "Mediana asosi tomonni teng ikkiga bo'ladi, shundan tenglama "
     "tuziladi",
     "Savol: BD mediana, AD = 18, DC = x + 2, x =? Yechim: x + 2 = 18. "
     "Javob: 16.",
     "Oson (2/5)", "Yuqori"),

    ("Teng yonli uchburchakda balandlik va mediana ustma-ust tushishi",
     "Teng yonli uchburchakda asosga tushirilgan balandlik ayni vaqtda "
     "mediana bo'ladi",
     "Savol: AB = BC, BE balandlik, AE = x + 3, EC = 2x - 1, x =? "
     "Yechim: x + 3 = 2x - 1. Javob: 4.",
     "Oson (2/5)", "Yuqori"),

    ("Perpendikulyar va og'malar: masofalar tartibi",
     "Nuqtadan to'g'ri chiziqqacha perpendikulyar eng qisqa; og'ma "
     "asosdan uzoqlashgan sari og'ma uzayadi",
     "Savol: CA = 6, CG = x + 2, CB = 10 va F asos, A, F, G, B tartibda. "
     "Yechim: 6 < x + 2 < 10. Javob: 4 < x < 8.",
     "O'rta (3/5)", "Yuqori"),

    ("Parametrli (harfli) tomonlar uchun uchburchak sharti",
     "Har uch tengsizlik va musbatlik shartlari tizim sifatida "
     "yechiladi",
     "Savol: 10 + a, 20 - 2a, 3a + 1. Yechim: uchta tengsizlik. "
     "Javob: a in (3/2; 29/4).",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonlari arifmetik progressiya tashkil etuvchi uchburchak",
     "Tomonlar a - d, a, a + d ko'rinishida yozilib, uchburchak "
     "tengsizligi ayirmaga chegara qo'yadi",
     "Savol: eng kichik tomon 10, perimetrning eng katta butun qiymati? "
     "Yechim: d < 10, P = 30 + 3d < 60. Javob: 59.",
     "Qiyin (4/5)", "O'rta"),

    ("Ketma-ket o'rta chiziq uchburchaklari (cheksiz yig'indi)",
     "Har qadamda perimetr ikki baravar kichrayadi: geometrik "
     "progressiya yig'indisi ishlatiladi",
     "Savol: P(ABC) = 2, barcha perimetrlar yig'indisi? "
     "Yechim: 2/(1 - 1/2). Javob: 4.",
     "Qiyin (4/5)", "Past"),

    ("Varignon parallelogrammi (tomonlar o'rtalari to'rtburchagi)",
     "To'rtburchak tomonlari o'rtalarini tutashtirsa hosil bo'lgan "
     "parallelogramm perimetri diagonallar yig'indisiga teng",
     "Savol: AC + BD = 32, MNKL perimetri? Javob: 32.",
     "O'rta (3/5)", "O'rta"),

    ("Nuqtadan uchlargacha masofalar mumkinligi",
     "Kvadrat uchun Britan bayrog'i tengligi, muntazam uchburchak "
     "uchun ichki nuqtadan masofalar uchburchak tuzishi sharti "
     "tekshiriladi",
     "Savol: muntazam uchburchak ichidagi nuqtadan masofalar 2, 5, 10 "
     "bo'la oladimi? Yechim: 2 + 5 < 10. Javob: yo'q.",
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
            raise SystemExit("XATO: 156-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 156-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b4_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b4usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
