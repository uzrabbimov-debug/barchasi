# -*- coding: utf-8 -*-
"""IDC "Geometriya" 19-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

177-qism mavzuda ("Aylanada burchaklar") 8 ta usul bor edi -- ular faqat
markaziy va ichki chizilgan burchakni qamraydi. Kitobning 19-mavzusida
(245--257-betlar, 89 masala) ularga to'g'ri kelmaydigan yana 12 ta tip
uchraydi: vatarlar kesishmasi, kesuvchilar, urinma-vatar, ikki urinma,
yoylar nisbati va hokazo. Skript ularni `method_types` jadvaliga va Excel
mundarijasiga BIR VAQTDA, bir xil tartib raqami bilan qo'shadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob19_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob19_usullar.py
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

SUBTOPIC = 177

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Aylana ichida kesishgan vatarlar orasidagi burchak",
     "Kesishma nuqtadagi burchak o'zi va qarshisidagi vertikal burchak "
     "tayangan ikki yoyning yarim yig'indisiga teng",
     "Savol: yoy AD = 70, yoy BC = 40; burchak AED =? "
     "Yechim: (70+40)/2. Javob: 55.",
     "O'rta (3/5)", "Yuqori"),

    ("Tashqi nuqtadan chiqqan ikki kesuvchi orasidagi burchak",
     "Aylanadan tashqaridagi uchdagi burchak katta va kichik yoylarning "
     "yarim ayirmasiga teng",
     "Savol: yoy BD = 100, yoy AC = 40; burchak BED =? "
     "Yechim: (100-40)/2. Javob: 30.",
     "O'rta (3/5)", "Yuqori"),

    ("Urinma va vatar orasidagi burchak",
     "Urinish nuqtasidagi urinma bilan vatar orasidagi burchak vatar "
     "tortib turgan yoyning yarmiga teng",
     "Savol: yoy AB = 70; urinma bilan AB orasidagi burchak =? "
     "Yechim: 70/2. Javob: 35.",
     "Oson (2/5)", "Yuqori"),

    ("Tashqi nuqtadan o'tkazilgan ikki urinma orasidagi burchak",
     "Ikki urinma orasidagi burchak markaziy burchakni 180 gacha "
     "to'ldiradi; urinish nuqtalaridagi radiuslar urinmalarga "
     "perpendikulyar",
     "Savol: kichik yoy BC = 100; urinmalar orasidagi burchak =? "
     "Yechim: 180-100. Javob: 80.",
     "O'rta (3/5)", "Yuqori"),

    ("Radiuslar hosil qilgan teng yonli uchburchak (markazli burchak "
     "zanjiri)",
     "Aylana markazi bilan vatar uchlarini tutashtirganda OA = OB "
     "bo'lgani uchun uchburchak teng yonli; asosdagi burchaklar teng "
     "va markaziy burchak ular orqali topiladi",
     "Savol: burchak BAC = 50, burchak ABO = 30; burchak ACO =? "
     "Yechim: 50-30. Javob: 20.",
     "O'rta (3/5)", "Yuqori"),

    ("Yoylar nisbati bo'yicha burchak topish",
     "Aylanadagi yoylar yig'indisi 360; berilgan nisbat bo'yicha har "
     "yoy topilib, so'ng ichki yoki kesishma burchagi hisoblanadi",
     "Savol: yoy AB : BC : CA = 1:2:2; burchak CAB =? "
     "Yechim: yoy BC = 144, burchak = 144/2. Javob: 72.",
     "O'rta (3/5)", "Yuqori"),

    ("Teng vatarlar teng yoylarni tortadi",
     "Teng vatarlar teng yoylarga mos keladi; qolgan yoy 360 dan "
     "ayirib topiladi va izlanayotgan burchak yoyning yarmi bo'ladi",
     "Savol: AB = BC = CD, yoy AD = 120; burchak BCD =? "
     "Yechim: har yoy 80, burchak = (80+120)/2. Javob: 100.",
     "O'rta (3/5)", "O'rta"),

    ("Parallel vatarlar orasidagi yoylar teng",
     "Parallel ikki vatar orasida qolgan yoylar teng; shundan "
     "ichki yoki markaziy burchak chiqariladi",
     "Savol: AB || CD, burchak ADC = 20; burchak BCD =? "
     "Yechim: yoy AD = yoy BC. Javob: 20.",
     "Oson (2/5)", "O'rta"),

    ("Urinuvchi ikki aylana va umumiy urinmadagi burchak",
     "Urinish nuqtasidan o'tkazilgan umumiy urinma har ikki aylanada "
     "urinma-vatar burchagini beradi; shu burchak orqali ikki aylana "
     "burchaklari bog'lanadi",
     "Savol: burchak BAC = 40 (birinchi aylana); burchak BDC =? "
     "Yechim: umumiy urinma orqali teng burchaklar. Javob: 40.",
     "Qiyin (4/5)", "O'rta"),

    ("Aylanadagi burchaklar zanjiri (aralash konfiguratsiya)",
     "Diametr, vatar va kesishma burchaklari ketma-ket bog'lanadi: "
     "har qadamda ichki burchak yoyga, tashqi burchak yoylar "
     "ayirmasiga almashtiriladi",
     "Savol: burchak APD = 40, burchak AOD = 70; burchak BDC =? "
     "Yechim: yoylar orqali zanjir. Javob: 15.",
     "Qiyin (4/5)", "O'rta"),

    ("Uchburchak markazini tomonga nisbatan aks ettirish va aylana",
     "Ortomarkaz yoki ichki chizilgan aylana markazini tomonga "
     "nisbatan aks ettirilgan nuqta uchburchakka tashqi chizilgan "
     "aylanada yotadi; hosil bo'lgan burchaklar yoylar orqali topiladi",
     "Savol: burchaklar 40, 65, 75; H ning aks ettirilgan uchta "
     "nuqtasi hosil qilgan uchburchak burchaklari =? "
     "Yechim: yoylar 2A, 2B, 2C. Javob: 40; 65; 75.",
     "Qiyin (4/5)", "Past"),

    ("Vatarni kichik va katta yoy nuqtasidan ko'rish burchagi",
     "Vatar katta yoy nuqtasidan yoyning yarmi ostida, kichik yoy "
     "nuqtasidan esa 180 dan shu yarimni ayirgan burchak ostida "
     "ko'rinadi",
     "Savol: vatar 140 li yoyni tortadi; kichik yoy nuqtasidan "
     "ko'rish burchagi =? Yechim: 180-70. Javob: 110.",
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
            raise SystemExit("XATO: 177-qism mavzu usullari topilmadi")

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
        raise SystemExit("XATO: Excelda 177-qism mavzu topilmadi")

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
            XLS.stem + "_zaxira_b19_" + datetime.now().strftime("%Y%m%d_%H%M")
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
                                + "_b19usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] Excelga yangi usul: {x}")


if __name__ == "__main__":
    main()
