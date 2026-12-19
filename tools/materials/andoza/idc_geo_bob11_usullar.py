# -*- coding: utf-8 -*-
"""IDC "Geometriya" 11-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

167-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob11_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob11_usullar.py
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
    ("Parallel kesmalar hosil qilgan qatlamlar yuzalari",
     "Uchdan boshlab masofalar nisbati k1:k2:k3 bo'lsa, qatlamlar "
     "yuzalari k1^2 : (k2^2-k1^2) : (k3^2-k2^2) kabi bo'linadi",
     "Savol: AD:DH:HB = 1:2:3, S(ADE):S(HDEG):S(BHGC) =? "
     "Yechim: 1 : 9-1 : 36-9. Javob: 1:8:27.",
     "O'rta (3/5)", "Yuqori"),

    ("Ikki kichik uchburchak orqali butun yuza",
     "Tomonga parallel ikki kesma ikkita o'xshash uchburchak hosil "
     "qiladi: ildizlar yig'indisining kvadrati butun yuzani beradi",
     "Savol: S(AED) = 4, S(DFC) = 9, S(ABC) =? "
     "Yechim: (2+3)^2. Javob: 25.",
     "O'rta (3/5)", "Yuqori"),

    ("Ichki nuqtadan uchta parallel: uchta kichik uchburchak",
     "Uchburchak ichidagi nuqtadan tomonlarga parallel uchta to'g'ri "
     "chiziq uchta o'xshash uchburchak beradi; ildizlar yig'indisi "
     "kvadrati butun yuzaga teng",
     "Savol: 1, 4 va 9; S(ABC) =? Yechim: (1+2+3)^2. Javob: 36.",
     "Qiyin (4/5)", "Yuqori"),

    ("Ichki nuqtadan hosil bo'lgan uchta parallelogramm",
     "Parallelogramm yuzalari 2xy*S ko'rinishida bo'ladi; ulardan "
     "kichik uchburchaklar yuzasi tiklanadi",
     "Savol: 24, 30, 40; S(ABC) =? "
     "Yechim: x^2S = 16, y^2S = 9, z^2S = 25. Javob: 144.",
     "Qiyin (4/5)", "O'rta"),

    ("Uchta chevian hosil qilgan ichki uchburchak (Rout)",
     "Chevianlar tomonlarni lambda:1 nisbatda bo'lsa, ichki "
     "uchburchak yuzasi S(lambda-1)^2/(lambda^2+lambda+1) ga teng",
     "Savol: chevianlar tomonni 2:1 bo'ladi, S(EDF) = 5, S(ABC) =? "
     "Yechim: ichki uchburchak S/7. Javob: 35.",
     "Qiyin (4/5)", "Yuqori"),

    ("Muntazam uchburchak va to'g'ri burchakli bo'lak",
     "Berilgan kesmalardan tomon topiladi, so'ng muntazam "
     "uchburchak yuzasidan bo'lak ayiriladi",
     "Savol: AD = 6, BD = 8, burchak ADB = 90, S(ACBD) =? "
     "Yechim: AB = 10, 25 ildiz(3) - 24. Javob: 25ildiz(3)-24.",
     "Qiyin (4/5)", "O'rta"),

    ("Muntazam uchburchak ichidagi nuqta",
     "Ichki nuqtadan tomonlargacha masofalar yig'indisi balandlikka "
     "teng; tomonlarga parallel kesmalar yig'indisi esa tomonga teng",
     "Savol: masofalar 3ildiz(3), ildiz(3), 2ildiz(3); S(ABC) =? "
     "Yechim: h = 6ildiz(3), a = 12. Javob: 36 ildiz(3).",
     "Qiyin (4/5)", "Yuqori"),

    ("Mediana va bissektrisa orasidagi uchburchak yuzi",
     "Mediana va bissektrisa asoslari orasidagi kesma topiladi; "
     "yuza asosga proporsional",
     "Savol: burchak B = 60, AB = 4, BC = 8, S(BED) =? "
     "Yechim: DE/AC = 1/6, S = 8ildiz(3). Javob: 4ildiz(3)/3.",
     "Qiyin (4/5)", "O'rta"),

    ("Asosga parallel chiziq yuzani berilgan nisbatda bo'lishi",
     "Kichik uchburchak yuzasi k^2*S, trapetsiya esa (1-k^2)*S; "
     "shartdan k topiladi",
     "Savol: yuzani teng ikkiga bo'luvchi kesma, asos a. "
     "Yechim: k = 1/ildiz(2). Javob: a/ildiz(2).",
     "O'rta (3/5)", "Yuqori"),

    ("Tomonlardagi nuqtalar orqali yuzalar nisbati",
     "Umumiy burchakli uchburchaklar yuzalari nisbati shu burchak "
     "tomonlaridagi kesmalar ko'paytmalari nisbatiga teng",
     "Savol: AD:AB = 1:3, AE:AC = 1:4, S(AED) = 6, S(ABC) =? "
     "Yechim: 6*3*4. Javob: 72.",
     "O'rta (3/5)", "Yuqori"),

    ("To'g'ri burchakli uchburchakda og'irlik markazi va yuza",
     "Gipotenuzaga mediana yarim gipotenuzaga teng; G dan "
     "gipotenuzagacha masofa balandlikning uchdan biri",
     "Savol: AG = 20, G dan masofa 8; S(ABC) =? "
     "Yechim: BC = 60, h = 24. Javob: 720.",
     "Qiyin (4/5)", "O'rta"),

    ("Bissektrisa va mediana kesishishi hosil qilgan yuza",
     "Kesishish nuqtasi vektorlar bilan topiladi, so'ng yuza "
     "nisbati hisoblanadi",
     "Savol: AB = 3AC, S(AFD) = 20, S(ABC) =? "
     "Yechim: F = (B+3C)/7, S(AFD) = S/14. Javob: 280.",
     "Qiyin (4/5)", "Past"),

    ("Medianalar orqali uchburchak yuzi",
     "Medianalardan tuzilgan uchburchak yuzasi asosiy yuzaning "
     "to'rtdan uch qismiga teng",
     "Savol: medianalar 6, 8, 10; S(ABC) =? "
     "Yechim: (4/3)*24. Javob: 32.",
     "Qiyin (4/5)", "O'rta"),

    ("Balandlik va bissektrisa orasidagi burchak",
     "Balandlik bilan bissektrisa orasidagi burchak (B-C)/2 ga "
     "teng; bundan tomonlar nisbati chiqadi",
     "Savol: AD = 8 (balandlik), AE = 10 (bissektrisa), S(ABC) =? "
     "Javob: 1600/7.",
     "Qiyin (4/5)", "Past"),

    ("Medianalar va o'rta chiziq hosil qilgan kichik yuzalar",
     "Medianalar kesishish nuqtasi va o'rta chiziq orqali kichik "
     "shakllar yuzasi koordinatalar bilan topiladi",
     "Savol: FE || AC, S(FEG) = 3, S(ABC) =? "
     "Yechim: nisbat 1/24. Javob: 72.",
     "Qiyin (4/5)", "O'rta"),

    ("Uchdan o'tkazilgan parallel va bissektrisa",
     "Parallellik va bissektrisa teng yonli uchburchak beradi; "
     "hosil bo'lgan uchburchaklar o'xshash",
     "Savol: AB = 6, AC = 10, S(BKD) = 36, S(ABC) =? "
     "Yechim: BD = 6, k = 3/5. Javob: 160.",
     "Qiyin (4/5)", "Past"),

    ("Tomonlar davomidagi nuqtalar orqali yuza",
     "Uchburchak tomonlarini tashqariga davom ettirib olingan "
     "nuqtalar uchun yuza koordinatalar bilan hisoblanadi",
     "Savol: CD = 2BC, EA = 3CA, AB = BF; S(DEF):S(ABC) =? "
     "Javob: 18.",
     "Qiyin (4/5)", "Past"),

    ("Uch teng bo'lak va kesishuvchi to'g'ri chiziqlar",
     "Tomonlar uch teng bo'lakka bo'linganda hosil bo'lgan "
     "to'rtburchak yuzasi koordinatalar bilan topiladi",
     "Savol: AD = DE = EB va h.k.; to'rtburchak yuzi? "
     "Javob: S/9.",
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
            XLS.stem + "_zaxira_b11_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b11usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
