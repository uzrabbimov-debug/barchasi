# -*- coding: utf-8 -*-
"""IDC "Geometriya" 1-bobidagi kesma/masofa usullarini taksonomiyaga qo'shadi.

Sabab: 153-qism mavzu ("Burchaklar va ular orasidagi munosabatlar; masofalar")
usullarining deyarli hammasi burchakka oid. IDC 1-bobining yarmi esa kesma va
masofalarga oid -- ular uchun shablon yo'q edi.

Skript ham `method_types` jadvaliga, ham Excel taksonomiyasiga BIR XIL
tartib raqami bilan yozadi -- shunda ikkalasi parallel turadi.

Qayta ishga tushirilsa takror yaratmaydi (usul nomi bo'yicha tekshiriladi).

Ishlatish:
    python tools/materials/andoza/idc_geo_bob1_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob1_usullar.py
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

SUBTOPIC = 153

# (nom, kanonik shablon, namunaviy ishlangan misol, qiyinlik, chastota)
USULLAR = [
    ("Kesma qismlari: AC = AB + BC",
     "B nuqta A va C orasida yotsa AC = AB + BC; bo'laklar algebraik "
     "ifoda bilan berilsa tenglama tuziladi",
     "Savol: AB = 15, BC = 9, AC =? Yechim: B nuqta A va C orasida, "
     "shuning uchun AC = AB + BC = 15 + 9. Javob: AC = 24.",
     "Oson (1/5)", "Yuqori"),

    ("Kesmalar nisbati bo'yicha bo'laklarni topish",
     "AB : BC = m : n bo'lsa AB = m*k, BC = n*k; AC = (m+n)*k",
     "Savol: AB : BC = 5 : 2, AC = 42, BC =? Yechim: 5k + 2k = 42, "
     "k = 6. Javob: BC = 12.",
     "O'rta (3/5)", "Yuqori"),

    ("Teng bo'laklarga ega kesma (AD = DE, EC = CB)",
     "Teng bo'laklar juftlab guruhlanadi: AB = 2*(DE + EC) = 2*DC",
     "Savol: AD = DE, EC = CB, AB = 60, DC =? Yechim: AB = 2*DC, "
     "demak DC = 30. Javob: DC = 30.",
     "O'rta (3/5)", "O'rta"),

    ("Ustma-ust tushuvchi kesmalar",
     "Ikki kesma bir bo'lakda ustma-ust tushsa: AG + EB = AB + EG",
     "Savol: AB = 40, AG = 22, EB = 26, EG =? Yechim: EG = 22 + 26 - 40. "
     "Javob: EG = 8.",
     "Qiyin (4/5)", "O'rta"),

    ("Nuqtalar orasidagi masofa va nuqtalar tartibi",
     "Tartib berilgan bo'lsa AC = AB + BC yoki AC = BC - AB; tartib "
     "berilmagan bo'lsa ikkala qiymat ham javob bo'ladi",
     "Savol: AB = 600 cm, BC = 200 cm, AC =? Yechim: tartib noma'lum, "
     "shuning uchun AC = 800 cm yoki AC = 400 cm.",
     "O'rta (3/5)", "Yuqori"),

    ("Kesma o'rtalari orasidagi masofa",
     "Har kesmaning o'rtasi boshlang'ich nuqtadan hisoblanadi, keyin "
     "ayirma olinadi",
     "Savol: AB = BC = CD = 10, AB va CD o'rtalari orasidagi masofa? "
     "Yechim: 25 - 5. Javob: 20.",
     "Qiyin (4/5)", "O'rta"),

    ("Yoyiq yoki to'g'ri burchakning berilgan qismi",
     "Yoyiq burchak 180 daraja, to'g'ri burchak 90 daraja; berilgan kasr "
     "shu songa ko'paytiriladi",
     "Savol: Yoyiq burchakning 2/3 qismi necha gradus? Yechim: "
     "(2/3)*180 = 120. Javob: 120 daraja.",
     "Oson (2/5)", "O'rta"),

    ("Qo'shni burchaklarning trigonometrik funksiyalari",
     "beta = 180 - alfa bo'lsa: sin beta = sin alfa, cos beta = -cos alfa, "
     "tg beta = -tg alfa",
     "Savol: Burchakning sinusi 4/5. Qo'shni burchakning sinusi? "
     "Yechim: sin(180 - alfa) = sin alfa. Javob: 4/5.",
     "Qiyin (4/5)", "Past"),
]


def qo_sh(baza: Path | str = BAZA, tekshir: bool = False) -> dict:
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 153-qism mavzu usullari topilmadi")

        tartib = (s["oxirgi"] or 0)
        yangi, mavjud, qatorlar = 0, 0, []
        for nom, shab, namuna, qiy, chas in USULLAR:
            bor = db.execute("SELECT id, \"order\" FROM method_types "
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
    """Excel taksonomiyasining "Misol turlari" varag'iga qo'shadi."""
    import openpyxl

    wb = openpyxl.load_workbook(XLS)
    ws = wb["Misol turlari"]
    bor = {r[5].value for r in ws.iter_rows(min_row=2)
           if r[1].value == SUBTOPIC}

    # 153-qism mavzuning oxirgi qatori va ustun qiymatlari
    oxirgi_qator, namuna = None, None
    for r in ws.iter_rows(min_row=2):
        if r[1].value == SUBTOPIC:
            oxirgi_qator, namuna = r[0].row, r
    if oxirgi_qator is None:
        raise SystemExit("XATO: Excelda 153-qism mavzu topilmadi")

    bolim = namuna[2].value
    mavzu = namuna[3].value
    qism = namuna[4].value

    qoshildi = 0
    for tartib, nom, shab, misol, qiy, chas in qatorlar:
        if nom in bor:
            continue
        qoshildi += 1
        if tekshir:
            continue
        oxirgi_qator += 1
        ws.insert_rows(oxirgi_qator)
        qiymatlar = [None, SUBTOPIC, bolim, mavzu, qism, nom, shab, misol,
                     qiy, chas]
        for i, v in enumerate(qiymatlar, 1):
            ws.cell(oxirgi_qator, i, v)

    if not tekshir and qoshildi:
        # T/r ustunini qaytadan raqamlaymiz -- Excel va baza parallel qolsin
        for i, r in enumerate(ws.iter_rows(min_row=2), 1):
            r[0].value = i
        zaxira = XLS.with_name(
            XLS.stem + "_zaxira_" + datetime.now().strftime("%Y%m%d_%H%M")
            + XLS.suffix)
        shutil.copyfile(XLS, zaxira)
        wb.save(XLS)
        print("Excel zaxirasi:", zaxira.name)
    return qoshildi


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 1-bob usullarini qo'shadi")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    n = qo_sh(a.db, a.tekshir)
    for tartib, nom, *_ in n["qatorlar"]:
        print(f"  u{tartib:<3} {nom}")
    e = excelga_yoz(n["qatorlar"], a.tekshir)
    print(f"\nBazada yangi usul: {n['yangi']}, allaqachon bor: {n['mavjud']}")
    print(f"Excelga qo'shilgan qator: {e}")


if __name__ == "__main__":
    main()
