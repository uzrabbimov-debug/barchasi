# -*- coding: utf-8 -*-
"""IDC "Geometriya" 2-bobidagi yangi misol tiplarini taksonomiyaga qo'shadi.

Bazadagi 154-qism mavzuda 9 ta usul bor edi; kitobning 2-mavzusida
ularga to'g'ri kelmaydigan yana 8 ta tip uchraydi. Skript ularni
`method_types` jadvaliga va Excel mundarijasiga BIR VAQTDA, bir xil
tartib raqami bilan qo'shadi -- shunda ikkala manba parallel qoladi.

Bundan tashqari qism mavzu nomi kitobdagi sarlavhaga moslashtiriladi va
belgisi buzilgan ikkita usul nomi tuzatiladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob2_usullar.py --tekshir
    python tools/materials/andoza/idc_geo_bob2_usullar.py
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

SUBTOPIC = 154
YANGI_NOM = "Parallel to'g'ri chiziqlarda burchaklar"
ESKI_NOM = "Parallel to'g'ri chiziqlarda hosil bo'lgan burchaklar"

# (nom, shablon, ishlangan namuna, qiyinlik, chastota) -- tartib bilan
USULLAR = [
    ("Uchburchak uchidan parallel to'g'ri chiziq o'tkazish",
     "Uchburchak uchidan asosga parallel chiziq o'tkaziladi; hosil bo'lgan "
     "ikkita ichki almashinuvchi burchak asosdagi burchaklarga teng",
     "Savol: l || AB, A = 30 daraja, B = 50 daraja, alfa - beta =? "
     "Yechim: alfa = 50, beta = 30. Javob: 20 daraja.",
     "Oson (2/5)", "Yuqori"),

    ("Parallellar orasida teng burchaklarga bo'lingan burchak",
     "Bir uchdagi burchak ikkita teng burchakka bo'linadi; to'liq burchak "
     "ikkinchi parallel chiziqdagi burchakka almashinuvchi bo'ladi",
     "Savol: d1 || d2, quyi burchak 64 daraja, yuqori burchak ikkiga "
     "bo'lingan, alfa =? Yechim: 2*alfa = 64. Javob: 32 daraja.",
     "O'rta (3/5)", "Yuqori"),

    ("Uchta parallel to'g'ri chiziq orasidagi burchaklar",
     "Uch parallel chiziq va bitta uchdan chiqqan ikki kesma; har bir "
     "kesma uchun ichki bir tomonli burchaklar yig'indisi 180 daraja",
     "Savol: d1 || d2 || d3, o'rtadagi burchak 100 daraja, teng ikki "
     "burchak, alfa =? Yechim: 180 - 2*(180-100). Javob: 20 daraja.",
     "O'rta (3/5)", "O'rta"),

    ("Ikki bukilishli siniq chiziq (yig'indi 360 daraja)",
     "Ikki parallel orasidagi ikkita bukilishda uchta burchak yig'indisi "
     "360 darajaga teng",
     "Savol: m1 || m2, burchaklar 120, alfa va 100 daraja. Yechim: "
     "alfa = 360 - 120 - 100. Javob: 140 daraja.",
     "O'rta (3/5)", "Yuqori"),

    ("Zinapoyasimon siniq chiziq burchagi",
     "Cho'qqidagi burchak ikki chekka burchak orqali topiladi: "
     "alfa = a1 + a2 - 180 daraja",
     "Savol: l1 || l2, chekka burchaklar 100 va 120 daraja, cho'qqi "
     "burchagi alfa =? Yechim: 100 + 120 - 180. Javob: 40 daraja.",
     "Qiyin (4/5)", "Yuqori"),

    ("Ikkita nurli murakkab siniq chiziq",
     "Bir nuqtadan ikkita nur chiqadi va ikkalasi ham qarshi parallelga "
     "boradi; har bir nur uchun bukilish qoidasi alohida yoziladi",
     "Savol: n1 || n2, teng ikki burchak, o'rtadagi burchak 90 daraja, "
     "quyi burchak 20 daraja, alfa =? Javob: 70 daraja.",
     "Qiyin (4/5)", "O'rta"),

    ("Parallel chiziqlardagi burchaklar ayirmasi",
     "Bir chiziqdagi ikki nuqtadan ikkinchi chiziqdagi nuqtaga kesma "
     "o'tkazilsa, hosil bo'lgan burchak ikki burchak ayirmasiga teng",
     "Savol: a || b, ABD = 80 daraja, ACD = 35 daraja, BDC =? "
     "Yechim: 80 - 35. Javob: 45 daraja.",
     "O'rta (3/5)", "O'rta"),

    ("Bissektrisa va parallel to'g'ri chiziq",
     "Bissektrisa parallel chiziqni kesganda almashinuvchi burchaklar "
     "tengligidan teng yonli uchburchak hosil bo'ladi",
     "Savol: a || b, BAC bissektrisasi b ni D da kesadi, ADC = 30 daraja, "
     "ACD =? Yechim: BAC = 60, ACD = 180 - 60. Javob: 120 daraja.",
     "Qiyin (4/5)", "O'rta"),
]

# Belgisi buzilgan nomlar: tartib -> to'g'ri nom
TUZATISH = {
    4: "Ichki bir tomonli burchaklar yig'indisi 180°",
    7: "Parallellik shartini topish (ichki bir tomonli 180°)",
}


def qo_sh(tekshir: bool = False) -> dict:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    try:
        s = db.execute('SELECT topic_id, section_no, MAX("order") oxirgi '
                       "FROM method_types WHERE subtopic_id=?",
                       (SUBTOPIC,)).fetchone()
        if s is None or s["topic_id"] is None:
            raise SystemExit("XATO: 154-qism mavzu usullari topilmadi")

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

        # Belgisi buzilgan nomlar
        tuzatildi = 0
        for t, nom in TUZATISH.items():
            bor = db.execute('SELECT id, name FROM method_types '
                             'WHERE subtopic_id=? AND "order"=?',
                             (SUBTOPIC, t)).fetchone()
            if bor and bor["name"] != nom:
                tuzatildi += 1
                if not tekshir:
                    db.execute("UPDATE method_types SET name=? WHERE id=?",
                               (nom, bor["id"]))

        # Qism mavzu nomi kitobdagidek
        eski = db.execute("SELECT name FROM subtopics WHERE id=?",
                          (SUBTOPIC,)).fetchone()[0]
        nom_ozgardi = eski != YANGI_NOM
        if nom_ozgardi and not tekshir:
            db.execute("UPDATE subtopics SET name=? WHERE id=?",
                       (YANGI_NOM, SUBTOPIC))

        if not tekshir:
            db.commit()
        return {"yangi": yangi, "mavjud": mavjud, "qatorlar": qatorlar,
                "tuzatildi": tuzatildi, "eski_nom": eski,
                "nom_ozgardi": nom_ozgardi}
    finally:
        db.close()


def excelga_yoz(qatorlar, tekshir: bool = False) -> int:
    """Excel taksonomiyasining "Misol turlari" varag'iga qo'shadi."""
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
        raise SystemExit("XATO: Excelda 154-qism mavzu topilmadi")

    bolim, mavzu = namuna[2].value, namuna[3].value

    qoshildi = 0
    for tartib, nom, shab, misol, qiy, chas in qatorlar:
        if nom in bor:
            continue
        qoshildi += 1
        if tekshir:
            continue
        oxirgi_qator += 1
        ws.insert_rows(oxirgi_qator)
        qiymatlar = [None, SUBTOPIC, bolim, mavzu, YANGI_NOM, nom, shab,
                     misol, qiy, chas]
        for i, v in enumerate(qiymatlar, 1):
            ws.cell(oxirgi_qator, i, v)

    # Qism mavzu nomi barcha varaqlarda kitobdagidek bo'lsin
    nomlandi = 0
    for varaq in wb.worksheets:
        for qator in varaq.iter_rows():
            for h in qator:
                if isinstance(h.value, str) and h.value.strip() == ESKI_NOM:
                    nomlandi += 1
                    if not tekshir:
                        h.value = YANGI_NOM

    if not tekshir and (qoshildi or nomlandi):
        for i, r in enumerate(ws.iter_rows(min_row=2), 1):
            r[0].value = i
        zaxira = XLS.with_name(
            XLS.stem + "_zaxira_b2_" + datetime.now().strftime("%Y%m%d_%H%M")
            + XLS.suffix)
        shutil.copyfile(XLS, zaxira)
        wb.save(XLS)
        print("Excel zaxirasi:", zaxira.name)
    print(f"Excelda nomi yangilangan katak: {nomlandi}")
    return qoshildi


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--tekshir", action="store_true",
                   help="hech narsa yozmasdan nima o'zgarishini ko'rsatadi")
    a = p.parse_args()

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b2usul.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    b = qo_sh(a.tekshir)
    x = excelga_yoz(b["qatorlar"], a.tekshir)
    holat = "TEKSHIRUV" if a.tekshir else "BAJARILDI"
    print(f"[{holat}] bazaga yangi usul : {b['yangi']} (mavjud: {b['mavjud']})")
    print(f"[{holat}] nomi tuzatilgan   : {b['tuzatildi']}")
    print(f"[{holat}] Excelga yangi usul: {x}")
    print(f"[{holat}] qism mavzu nomi   : {b['eski_nom']!r}"
          + (f" -> {YANGI_NOM!r}" if b["nom_ozgardi"] else " (o'zgarmadi)"))


if __name__ == "__main__":
    main()
