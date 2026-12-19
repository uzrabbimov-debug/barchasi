# -*- coding: utf-8 -*-
"""IDC "Geometriya" 12-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

169-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob12_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob12_usullar.py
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

SUBTOPIC = 169

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("To'rtburchak burchaklari yig'indisi (360 daraja)",
     "To'rtburchakning ichki burchaklari yig'indisi 360 ga teng; "
     "tashqi burchak berilsa qo'shni ichki burchak 180 dan ayiriladi",
     "Savol: x+20, 80, 100 va 3x; x =? "
     "Yechim: 4x + 200 = 360. Javob: 40.",
     "Oson (2/5)", "Yuqori"),

    ("To'rtburchakda ikki bissektrisa orasidagi burchak",
     "Ikki qo'shni uchdan chiqqan bissektrisalar orasidagi burchak "
     "qolgan ikki burchak yarim yig'indisiga teng",
     "Savol: burchak AGB = 80, BCD = 120, ADC =? "
     "Yechim: A + B = 200, demak C + D = 160. Javob: 40.",
     "O'rta (3/5)", "Yuqori"),

    ("Diagonallar va ular orasidagi burchak orqali yuza",
     "To'rtburchak yuzi (1/2)*d1*d2*sin(alfa) formulasi bilan "
     "hisoblanadi; bo'lak uchburchaklar alohida qo'shiladi",
     "Savol: AE = 4, EB = 6, ED = 3, EC = 7, burchak 60; S =? "
     "Yechim: d1 = 11, d2 = 9. Javob: 99ildiz(3)/4.",
     "O'rta (3/5)", "Yuqori"),

    ("To'rtburchakni diagonal bilan ikki uchburchakka ajratish",
     "Bir uchida to'g'ri burchak bo'lsa, diagonal Pifagor teoremasi "
     "bilan topiladi va ikkinchi uchburchak alohida hisoblanadi",
     "Savol: AD = 6, AB = 8, DC = CB = 13; S =? "
     "Yechim: BD = 10, S = 24 + 60. Javob: 84.",
     "O'rta (3/5)", "Yuqori"),

    ("To'g'ri to'rtburchak diagonallarining bo'laklari va burchagi",
     "Diagonallar teng va kesishish nuqtasida teng ikkiga bo'linadi; "
     "hosil bo'lgan uchburchaklar teng yonli",
     "Savol: burchak CEB = 60, EC = 8; S =? "
     "Yechim: d = 16, S = (1/2)*16*16*sin60. Javob: 64ildiz(3).",
     "O'rta (3/5)", "Yuqori"),

    ("Britaniya bayrog'i teoremasi",
     "To'g'ri to'rtburchak ichidagi nuqta uchun qarama-qarshi "
     "uchlargacha masofalar kvadratlari yig'indisi teng",
     "Savol: ED = 3, EC = 5, EA = 4, EB =? "
     "Yechim: 16 + 25 = x^2 + 9. Javob: 4ildiz(2).",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonlar bo'yicha tenglama (perimetr va yuza)",
     "Tomonlar ifoda bilan berilganda qarama-qarshi tomonlar "
     "tengligidan yoki yuza shartidan tenglama tuziladi",
     "Savol: DC = x+4, CB = x+2, S = 48; x =? "
     "Yechim: (x+4)(x+2) = 48. Javob: 4.",
     "Oson (2/5)", "Yuqori"),

    ("Tomondagi nuqta va Pifagor teoremasi",
     "Tomonda olingan nuqtadan chiqqan kesma to'g'ri burchakli "
     "uchburchak hosil qiladi",
     "Savol: AE = 17, EC = 10, CD = 15; S =? "
     "Yechim: BE = 8, BC = 18. Javob: 270.",
     "O'rta (3/5)", "Yuqori"),

    ("Diagonalga tushirilgan perpendikulyar",
     "Gipotenuzaga tushirilgan balandlik xossalari to'g'ri "
     "to'rtburchak diagonaliga ham tatbiq etiladi",
     "Savol: AE perpendikulyar BD, BE = 8, ED = 18; S =? "
     "Yechim: AE = 12, S = BD*AE. Javob: 312.",
     "Qiyin (4/5)", "O'rta"),

    ("Bissektrisa va teng yonli uchburchak (to'g'ri to'rtburchak)",
     "Bissektrisa va parallel tomon almashinuvchi burchaklar orqali "
     "teng yonli uchburchak beradi",
     "Savol: AD = 15, EB = 8, burchak ADE = EDC; S =? "
     "Yechim: AE = AD = 15, AB = 23. Javob: 345.",
     "O'rta (3/5)", "Yuqori"),

    ("Kvadratda diagonal va burchaklar",
     "Diagonal kvadrat burchagini teng ikkiga bo'ladi (45 daraja); "
     "hosil bo'lgan uchburchakda burchaklar yig'indisi qo'llaniladi",
     "Savol: burchak AFD = 60; FDC =? "
     "Yechim: ADF = 75. Javob: 15.",
     "O'rta (3/5)", "Yuqori"),

    ("Kvadrat diagonali orqali yuza va perimetr",
     "Kvadrat diagonali a*ildiz(2) ga, yuzi esa d^2/2 ga teng",
     "Savol: BD = 12; S =? Yechim: 144/2. Javob: 72.",
     "Oson (2/5)", "Yuqori"),

    ("Kvadratda bo'lak (trapetsiya) yuzasi",
     "Diagonal 45 gradusli uchburchaklar hosil qiladi; bo'lak yuzi "
     "trapetsiya formulasi bilan topiladi",
     "Savol: EF = 10, BC = 12; S(BEFC) =? "
     "Yechim: DF = 10, FC = 2. Javob: 22.",
     "Qiyin (4/5)", "O'rta"),

    ("Varignon parallelogrammi (o'rta nuqtalar to'rtburchagi)",
     "O'rta nuqtalar to'rtburchagi yuzi asosiy yuzaning yarmiga, "
     "qarama-qarshi burchak uchburchaklari yig'indisi esa choragiga "
     "teng",
     "Savol: S(FGHI) = 20; S(ABCD) =? Javob: 40.",
     "O'rta (3/5)", "Yuqori"),

    ("O'rta nuqtalardan keyin qolgan soha yuzasi",
     "Butun yuzadan burchak uchburchaklari ayiriladi; har bir "
     "burchak uchburchagi mos yarim yuzaning choragi",
     "Savol: AD = 6, DC = 8, CB = BA = 13; S(AKLCHI) =? "
     "Yechim: 84 - 6 - 15. Javob: 63.",
     "Qiyin (4/5)", "O'rta"),

    ("Diagonal uchburchaklari yuzalari ko'paytmasi",
     "Diagonallar kesishganda S(AEC)*S(BED) = S(CEB)*S(AED) "
     "tenglik o'rinli",
     "Savol: S(AEC) = 6, S(CEB) = 9, S(BED) = 12; S(AED) =? "
     "Yechim: 6*12 = 9*x. Javob: 8.",
     "O'rta (3/5)", "Yuqori"),

    ("Markazlari umumiy ikki kvadrat kesishmasi",
     "45 daraja burilgan teng kvadratlar kesishmasi muntazam "
     "sakkizburchak bo'lib, yuzi 2a^2(ildiz(2)-1) ga teng",
     "Savol: a = 6; bo'yalgan soha? Javob: 72(ildiz(2)-1).",
     "Qiyin (4/5)", "O'rta"),

    ("Diagonallar orasidagi burchak (sinus va kosinus)",
     "Yuza (1/2)d^2 sin(alfa) formulasidan yoki tomonlar nisbati "
     "orqali burchak topiladi",
     "Savol: tomonlari 20 va 21; diagonallar orasidagi burchak "
     "sinusi? Javob: 840/841.",
     "Qiyin (4/5)", "O'rta"),

    ("Ichki chizilgan kvadrat va to'rtburchak",
     "Ichki chizilgan shakl tomoni o'xshashlikdan a*h/(a+h) yoki "
     "shunga o'xshash formula bilan topiladi",
     "Savol: asos 6, balandlik 4; kvadrat tomoni? Javob: 2,4.",
     "Qiyin (4/5)", "O'rta"),

    ("Romb sharti bilan tomonni topish",
     "Romb tomonlari teng bo'lgani uchun Pifagor teoremasi bilan "
     "tenglama tuziladi",
     "Savol: BC = 16, AB = 20, AECF romb; AE =? "
     "Yechim: (20-m)^2 + 256 = m^2. Javob: 16,4.",
     "Qiyin (4/5)", "O'rta"),

    ("Tomonlarga yasalgan kvadratlar markazlari",
     "Kvadratlar markazlari koordinatalar bilan topilib, hosil "
     "bo'lgan uchburchak yuzi hisoblanadi",
     "Savol: katetlari 4 va 6; markazlar uchburchagi yuzi? "
     "Javob: 25.",
     "Qiyin (4/5)", "Past"),

    ("Kesma davomi va yuzalar nisbati",
     "Kesishish nuqtasi koordinatalar bilan topiladi; kichik "
     "uchburchak yuzasi butun yuzaning ulushi sifatida yoziladi",
     "Savol: BE:EC = 3:1, S(ECF) = 12; S(ABCD) =? "
     "Yechim: S(ECF) = bh/24. Javob: 288.",
     "Qiyin (4/5)", "Past"),

    ("Burchak orqali to'g'ri to'rtburchak yuzi",
     "Berilgan burchak tangensi tomonlar nisbatini beradi",
     "Savol: E --- BC o'rtasi, burchak EAD = alfa, BA = a; S =? "
     "Javob: 2a^2 ctg(alfa).",
     "Qiyin (4/5)", "Past"),

    ("Cheksiz kvadratlar ketma-ketligi",
     "Har bir keyingi kvadrat tomoni oldingisining 1/ildiz(2) "
     "qismiga teng; geometrik progressiya yig'indisi olinadi",
     "Savol: perimetrlar yig'indisi 32+16ildiz(2); yuzalar "
     "yig'indisi? Javob: 32.",
     "Qiyin (4/5)", "Past"),

    ("Diagonalda teng kesmalar sharti",
     "Teng yonli uchburchaklar va kosinuslar orqali diagonal "
     "uzunligi topiladi",
     "Savol: BC = CP, PQ = QC, BQ = a, QC = b; AP =? "
     "Yechim: AC = 2b. Javob: b - a.",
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
            raise SystemExit("XATO: 169-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 169-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b12_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b12usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
