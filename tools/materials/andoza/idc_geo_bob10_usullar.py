# -*- coding: utf-8 -*-
"""IDC "Geometriya" 10-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

167-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob10_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob10_usullar.py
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

SUBTOPIC = 167

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Kesishuvchi kesmalarda CD || AB (kapalak)",
     "Vertikal burchaklar va parallellikdan hosil bo'lgan almashinuvchi "
     "burchaklar ikki uchburchakni o'xshash qiladi",
     "Savol: CD || AB, CD = 8, AB = 20, OB = 10, CO =? "
     "Yechim: CO/OB = CD/AB. Javob: 4.",
     "Oson (2/5)", "Yuqori"),

    ("Uchburchakni ikkita parallel kesma uchga bo'lishi",
     "Har bir parallel kesma o'zining kichik uchburchagini hosil "
     "qiladi; kesmalar nisbati uchdan chiqqan masofalar nisbatiga teng",
     "Savol: AE = 8, EG = 6, GC = 12; DE:FG:BC =? "
     "Javob: 4:7:13.",
     "O'rta (3/5)", "Yuqori"),

    ("Vertikal burchak va teng burchak sharti",
     "Kesishgan kesmalarda vertikal burchaklar teng; yana bitta teng "
     "burchak berilsa uchburchaklar o'xshash bo'ladi",
     "Savol: burchak BAD = burchak BCD, BE = 8, DE = 6, DC = 9, AB =? "
     "Yechim: AB/CD = BE/DE. Javob: 12.",
     "O'rta (3/5)", "Yuqori"),

    ("To'g'ri burchakli uchburchaklarda o'xshashlik",
     "Umumiy o'tkir burchak va to'g'ri burchak ikki uchburchakni "
     "o'xshash qiladi; tomonlar nisbati gipotenuzalar nisbatiga teng",
     "Savol: burchak ABC = burchak CDE = 90, AD = 7, DC = 8, DE = 6, "
     "BE =? Yechim: EC = 10, BC = 12. Javob: 2.",
     "O'rta (3/5)", "Yuqori"),

    ("Trapetsiyada asoslarga parallel kesma",
     "Yon tomonni k:m nisbatda bo'luvchi kesma uzunligi "
     "(a*m + b*k)/(k+m) formulasi bilan topiladi",
     "Savol: AB = 10, CD = 25, AE = k, EC = 2k, EF =? "
     "Yechim: (10*2 + 25*1)/3. Javob: 15.",
     "O'rta (3/5)", "Yuqori"),

    ("Trapetsiya diagonallari va ular orqali o'tuvchi kesma",
     "Diagonallar kesishgan nuqtadan yon tomongacha bo'lgan kesma "
     "asoslar ko'paytmasining yig'indisiga nisbatiga teng",
     "Savol: BC = 5, AD = 20, FE =? "
     "Yechim: 5*20/25. Javob: 4.",
     "O'rta (3/5)", "Yuqori"),

    ("Bissektrisa va unga parallel kesma",
     "Parallellik va bissektrisa teng burchaklar hosil qilib, teng "
     "yonli uchburchak beradi",
     "Savol: AD bissektrisa, DE || AC, BE = 4, AE = 6, AC =? "
     "Yechim: ED = EA = 6, BE/BA = ED/AC. Javob: 15.",
     "Qiyin (4/5)", "Yuqori"),

    ("To'g'ri burchakka ichki chizilgan kvadrat",
     "Kvadrat tomoni katetlar bo'yicha a*b/(a+b) formulasi bilan "
     "topiladi",
     "Savol: katetlar 4 va 12, kvadrat tomoni? "
     "Yechim: 4*12/16. Javob: 3.",
     "O'rta (3/5)", "Yuqori"),

    ("Uchburchak asosiga o'tirgan to'rtburchak",
     "To'rtburchakning yuqori tomoni asosga parallel; hosil bo'lgan "
     "kichik uchburchaklar asosiy uchburchakka o'xshash",
     "Savol: AC = 12, BH = 6, ichki kvadrat tomoni? "
     "Yechim: 12*6/18. Javob: 4.",
     "O'rta (3/5)", "Yuqori"),

    ("Teng kesmalar sharti bilan parallel kesma",
     "Parallellikdan nisbat, teng kesmalar shartidan esa tenglama "
     "tuziladi",
     "Savol: BA = 5, BC = 7, MN || AC, BM = CN, BN =? "
     "Yechim: t/5 = (7-t)/7. Javob: 49/12.",
     "Qiyin (4/5)", "O'rta"),

    ("Kvadrat va to'g'ri to'rtburchakda o'xshashlik",
     "Koordinatalar yoki o'xshash to'g'ri burchakli uchburchaklar "
     "orqali masofa va nisbat topiladi",
     "Savol: kvadrat tomoni 10, CK:KD = 1:3, C dan AK gacha masofa? "
     "Javob: 2.",
     "Qiyin (4/5)", "O'rta"),

    ("Ichki markaz, og'irlik markazi va parallellik",
     "IG || AC sharti r = h/3 tenglikni beradi, bundan perimetr "
     "asos orqali ifodalanadi",
     "Savol: IG || AC, AC = 12, P(ABC) =? "
     "Yechim: 3*AC = 2p. Javob: 36.",
     "Qiyin (4/5)", "Past"),

    ("O'xshash kesmalar ketma-ketligi yig'indisi",
     "Yon tomon n ta teng bo'lakka bo'linganda kesmalar uzunligi "
     "arifmetik progressiya hosil qiladi",
     "Savol: asos 1, yon tomon 100 ta bo'lak, kesmalar yig'indisi? "
     "Yechim: (1+2+...+99)/100. Javob: 49,5.",
     "Qiyin (4/5)", "Past"),

    ("Parallel va kesishuvchi kesmalar kombinatsiyasi",
     "Bitta chizmada bir necha o'xshash juftlik bo'ladi; har biri "
     "alohida nisbat beradi va natijalar birlashtiriladi",
     "Savol: BC || ED, BC = 5, EF = 6, FO = 3, OC = 3, AD =? "
     "Yechim: DE = 15, AE = 5. Javob: 10.",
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
            raise SystemExit("XATO: 167-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 167-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b10_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b10usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
