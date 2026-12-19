# -*- coding: utf-8 -*-
"""IDC "Geometriya" 9-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

164-qism mavzuda 10 ta usul bor edi; kitobning 3-mavzusida ularga to'g'ri
kelmaydigan yana 9 ta tip uchraydi. Skript ularni `method_types` jadvaliga
va Excel mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob9_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob9_usullar.py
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

SUBTOPIC = 164

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Mediana asosi tomonni teng ikkiga bo'lishi",
     "Mediana asosi o'rta nuqta bo'lgani uchun ikki bo'lak teng; "
     "bo'laklar ifoda bilan berilsa tenglama tuziladi",
     "Savol: AD = x + 2, DB = 2x - 4, x =? "
     "Yechim: x + 2 = 2x - 4. Javob: 6.",
     "Oson (2/5)", "Yuqori"),

    ("Og'irlik markazidan chiquvchi kesmalar (vektor usuli)",
     "G ni boshlanish nuqtasi deb olsak A + B + C = 0; kesmalar "
     "uzunligi skalyar ko'paytma orqali bog'lanadi",
     "Savol: AG = 16, CG = 18, AC = 20, BG =? "
     "Yechim: |B|^2 = |A|^2 + |C|^2 + 2A*C. Javob: 2 ildiz(190).",
     "Qiyin (4/5)", "O'rta"),

    ("O'zaro perpendikulyar medianalar",
     "Og'irlik markazida hosil bo'lgan to'g'ri burchak uchburchak "
     "tomonlarini medianalar bo'laklari orqali ifodalaydi",
     "Savol: AG = 16, CG = 12, AG perpendikulyar CG, BG =? "
     "Yechim: B = -(A + C), |B|^2 = |A|^2 + |C|^2. Javob: 20.",
     "Qiyin (4/5)", "Yuqori"),

    ("Og'irlik markazidan tomongacha masofa va yuza",
     "G uchburchakni yuzalari teng uch qismga ajratadi, shuning "
     "uchun G dan tomongacha masofa balandlikning uchdan biri",
     "Savol: S(ABC) = 100, AC = 20, FG perpendikulyar AC, FG =? "
     "Yechim: S(AGC) = S/3 = (1/2)*AC*FG. Javob: 10/3.",
     "O'rta (3/5)", "Yuqori"),

    ("Medianalar orasidagi burchak orqali yuza",
     "Og'irlik markazida hosil bo'lgan burchak va kesmalar "
     "(1/2)ab sin(alfa) formulasi bilan kichik yuzani beradi; "
     "u butun yuzaning oltidan yoki uchdan biri",
     "Savol: GE = 6, GD = 8, burchak AGC = 120, S(ABC) =? "
     "Yechim: S(AGC) = (1/2)*12*16*sin120 = 48 ildiz(3), S = 3*S(AGC). "
     "Javob: 144 ildiz(3).",
     "Qiyin (4/5)", "Yuqori"),

    ("Teng yonli uchburchakda mediana ayni vaqtda balandlik",
     "Asosga tushirilgan mediana balandlik bo'lgani uchun "
     "og'irlik markazi shu balandlikda yotadi",
     "Savol: BC = 25, AB = 40 (CA = CB), CG =? "
     "Yechim: CD = 15, CG = (2/3)*15. Javob: 10.",
     "O'rta (3/5)", "Yuqori"),

    ("Og'irlik markazidan tomonga perpendikulyar",
     "G dan tomonga tushirilgan perpendikulyar medianani va o'rta "
     "nuqtani bog'laydi; hosil bo'lgan to'g'ri burchakli uchburchak "
     "Pifagor teoremasi bilan yechiladi",
     "Savol: CD = 16, BD = 20, GD perpendikulyar BC, GD =? "
     "Yechim: GM = 6, DM = 2. Javob: 4 ildiz(2).",
     "Qiyin (4/5)", "O'rta"),

    ("Mediana va burchak orqali yuza",
     "Mediana hosil qilgan uchburchak yuzasi butun yuzaning yarmi; "
     "yuza (1/2)ab sin(alfa) bilan hisoblanadi",
     "Savol: AC = 10, CD = 8, burchak ACD = 60, S(ABC) =? "
     "Yechim: S(ACD) = 20 ildiz(3), S = 2*S(ACD). Javob: 40 ildiz(3).",
     "O'rta (3/5)", "Yuqori"),

    ("Ikki uchburchakning og'irlik markazlari",
     "Ikkala markaz asosga parallel to'g'ri chiziqda yotadi; "
     "yuzalar nisbati koordinatalar bilan topiladi",
     "Savol: G1 va G2 - ACD va BCD markazlari, AD = BD, "
     "S(CG1G2)/S(ACB) =? Javob: 2/9.",
     "Qiyin (4/5)", "Past"),

    ("Mediana va trigonometrik munosabatlar",
     "Mediana ikki teng yuzali uchburchak hosil qiladi; sinuslar "
     "teoremasi burchaklar bilan tomonlarni bog'laydi",
     "Savol: BM mediana, burchak ABM = 45, burchak CBM = 15, "
     "BM = ildiz(6), BC =? Javob: 4.",
     "Qiyin (4/5)", "Past"),

    ("Og'irlik markazi va ichki markaz orasidagi masofa",
     "Ikkala nuqta ham teng yonli uchburchakning simmetriya o'qida "
     "yotadi; masofa balandlik va radius orqali topiladi",
     "Savol: tomonlari 10, 10, 12; masofa =? "
     "Yechim: G = h/3 = 8/3, r = 3. Javob: 1/3.",
     "Qiyin (4/5)", "Past"),

    ("Kesma kvadratlari ayirmasi (Stewart natijasi)",
     "Tomonda olingan nuqtalar uchun AX^2 ayirmalari nuqta "
     "koordinatasiga chiziqli bog'liq bo'ladi",
     "Savol: D va E BC ni uch teng qismga bo'ladi, "
     "AD^2 - AE^2 = 1, |AB^2 - AC^2| =? Javob: 3.",
     "Qiyin (4/5)", "Past"),

    ("Medianada olingan nuqtalar va yuza nisbati",
     "Nuqtalar medianani berilgan nisbatda bo'ladi; yuza "
     "koordinatalar usuli bilan hisoblanadi",
     "Savol: AP:PD = 1:2, BQ:QE = 2:3, S(ABC) = 30, S(PQG) =? "
     "Javob: 2.",
     "Qiyin (4/5)", "Past"),

    ("Mediana va balandlik asoslari orasidagi kesma",
     "Gipotenuzaning o'rta nuqtasi uchlardan teng uzoqlikda; "
     "to'g'ri burchakli uchburchakda bu kesma yarim tomonga teng",
     "Savol: AD balandlik, BM mediana, AC = 24, MD =? "
     "Yechim: ADC to'g'ri burchakli, M gipotenuza o'rtasi. Javob: 12.",
     "O'rta (3/5)", "O'rta"),
]




def qo_sh(tekshir: bool = False) -> dict:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 164-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 164-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b9_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b9usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
