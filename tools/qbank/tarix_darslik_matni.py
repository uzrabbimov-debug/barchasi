# -*- coding: utf-8 -*-
"""Maktab darsligini DARSLARGA bo'lib, matnini chiqarish.

NEGA IKKI SABAB.

1. Botda o'quvchi mavzu ichiga kirganda «mavzu teksti» ko'rishi kerak
   (talab 06.09.2026). Hozir tarixda faqat 38 ta darsning qo'llanma PDF si
   bor, qolgan 300 dars bo'sh.
2. Testni to'g'ri darsga bog'lash uchun tayanch kerak. NOM bo'yicha
   moslashtirish ishlamadi (o'lchandi: testli 93 qism mavzudan atigi 11
   tasi 0.75 dan yuqori ball oldi) va natijada botda «Nil vodiysi»
   darsida franklar haqidagi savol chiqib qoldi. Dars MATNI esa
   savolning o'zidagi atamalarni saqlaydi — bu ancha kuchli belgi.

QANDAY BO'LINADI. Excel mundarijasidagi «Mavzu ichidagi qism mavzular»
ustuni darslikdagi ichki sarlavhalar bilan AYNAN bir xil yozilgan
(o'lchandi 6-sinfda: 134 sarlavhadan 132 tasi PDF matnida topildi).
Shuning uchun sarlavhalar tartib bilan qidiriladi va dars chegarasi
shu joylardan olinadi. Sarlavhasi yo'q dars oldingi darsning oxiridan
keyingi topilgan sarlavhagacha bo'lgan betlarni oladi.

    python tools/qbank/tarix_darslik_matni.py --sinf 6
    python tools/qbank/tarix_darslik_matni.py --hammasi
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import fitz
import openpyxl

ILDIZ = Path(__file__).resolve().parents[2]
MANBA = ILDIZ / "fanlar" / "tarix" / "mundarija" / \
    "Tarix_Mavzu_va_qism_mavzular.xlsx"
KITOBLAR_PAPKA = ILDIZ / "mavzularboyicha" / "tarix"
CHIQISH = ILDIZ / "data" / "tarix_darslik_matn"

# Excel varag'i + kitob tartibi -> darslik fayli.
# Nomlar qo'lda yozilgan: papkadagi fayl nomlari bir xil qolipda emas
# («9-sinf jahon tarixi 2024.pdf», «11-sinf Jahon tarixi.pdf»).
FAYLLAR = {
    (6, 1): "yangikitob/6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf",
    (7, 1): "yangikitob/7-sinf O'zbekiston tarix - 2022.pdf",
    (7, 2): "yangikitob/7-sinf Jahon tarixi - 2022.pdf",
    (8, 1): "yangikitob/8 uzb 2023 @Tarixchi_Usmonov.pdf",
    (8, 2): "yangikitob/8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf",
    (9, 1): "yangikitob/9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf",
    (9, 2): "yangikitob/9-sinf jahon tarixi 2024.pdf",
    (10, 1): "yangikitob/10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    (10, 2): "yangikitob/10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    # 11-SINF BOSHQA PAPKADAN. `yangikitob` dagi nusxasi skaner —
    # matn qatlami yo'q va dars chegarasi topilmaydi (o'lchandi
    # 06.09.2026: 52 darsdan 0 tasi). `maktab darsliklari` dagi
    # nusxasida matn bor.
    (11, 1): "maktab darsliklari/11-sinf 11-Sinf O‘zbekiston tarixi.pdf",
    (11, 2): "maktab darsliklari/11-sinf 11-Sinf Jahon tarixi.pdf",
}


def norm(s: str) -> str:
    """Qidirish uchun bir xil shaklga keltirish.

    Darslikda apostrof va tire belgilari turlicha yoziladi
    («o‘», «o’», «o`»), so'z orasida yumshoq defis ham uchraydi —
    shuning uchun harf va raqamdan boshqa hamma narsa bo'sh joyga
    aylantiriladi.
    """
    s = unicodedata.normalize("NFKD", str(s or ""))
    for a in "‘’ʼ`´": 
        s = s.replace(a, "'")
    s = re.sub(r"[^A-Za-z0-9']+", " ", s)
    return " ".join(s.upper().split())


def _matn(v) -> str:
    return " ".join(str(v or "").split())


def mundarija(sinf: int) -> list[dict]:
    """Excel varag'i -> [{kitob, tartib, nom, qismlar}]."""
    wb = openpyxl.load_workbook(MANBA, read_only=True, data_only=True)
    darslar: list[dict] = []
    joriy: dict | None = None
    kitob = 0
    tartib = 0
    for r in wb[f"{sinf}-sinf"].iter_rows(min_row=2, values_only=True):
        v = (list(r) + [None, None, None])[:3]
        no, katta, qism = _matn(v[0]), _matn(v[1]), _matn(v[2])
        if not no and katta and not qism and re.match(r"^\d+-sinf", katta):
            kitob += 1
            continue
        if no.isdigit() and katta:
            tartib += 1
            joriy = {"kitob": max(kitob, 1), "tartib": tartib,
                     "kod": f"trd_{sinf}_{tartib:03d}", "nom": katta,
                     "qismlar": []}
            darslar.append(joriy)
        if qism and joriy is not None:
            joriy["qismlar"].append(qism)
    return darslar


def betlarni_ajrat(betlar: list[str], darslar: list[dict]) -> None:
    """Har darsga boshlanish beti belgilanadi (`bet` kaliti).

    Sarlavhalar TARTIB BILAN qidiriladi: keyingi sarlavha oldingisidan
    oldin turgan bet raqamini ololmaydi. Bu takroriy sarlavhaga
    («KIRISH») qarshi eng oddiy va ishonchli himoya.
    """
    n = [norm(b) for b in betlar]
    kursor = 0
    for d in darslar:
        topildi = None
        for q in d["qismlar"] or [d["nom"]]:
            kalit = norm(q)
            if len(kalit) < 6:
                continue
            for i in range(kursor, len(n)):
                if kalit in n[i]:
                    topildi = i
                    break
            if topildi is not None:
                break
        d["bet"] = topildi
        if topildi is not None:
            kursor = topildi


def chiqar(sinf: int) -> list[dict]:
    darslar = mundarija(sinf)
    natija: list[dict] = []
    for kitob in sorted({d["kitob"] for d in darslar}):
        fayl = FAYLLAR.get((sinf, kitob))
        if not fayl or not (KITOBLAR_PAPKA / fayl).exists():
            print(f"  ! {sinf}-sinf, {kitob}-kitob: darslik fayli yo'q")
            continue
        hujjat = fitz.open(KITOBLAR_PAPKA / fayl)
        betlar = [p.get_text() for p in hujjat]
        guruh = [d for d in darslar if d["kitob"] == kitob]
        betlarni_ajrat(betlar, guruh)

        # Dars matni — o'z beti va keyingi darsning betigacha.
        joylar = [d["bet"] for d in guruh]
        for i, d in enumerate(guruh):
            if d["bet"] is None:
                d["matn"] = ""
                continue
            keyingi = next((j for j in joylar[i + 1:] if j is not None),
                           len(betlar))
            d["oxiri"] = max(keyingi, d["bet"] + 1)
            d["matn"] = "\n".join(betlar[d["bet"]:d["oxiri"]])
        topildi = sum(1 for d in guruh if d["bet"] is not None)
        print(f"  {sinf}-sinf {kitob}-kitob: {len(guruh)} dars, "
              f"matni topildi: {topildi} ({fayl[:38]})")
        natija += guruh
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sinf", type=int)
    p.add_argument("--hammasi", action="store_true")
    a = p.parse_args()
    if not a.sinf and not a.hammasi:
        p.error("--sinf yoki --hammasi bering")

    CHIQISH.mkdir(parents=True, exist_ok=True)
    sinflar = [a.sinf] if a.sinf else [6, 7, 8, 9, 10, 11]
    for sinf in sinflar:
        darslar = chiqar(sinf)
        if not darslar:
            continue
        yol = CHIQISH / f"{sinf}-sinf.json"
        yol.write_text(json.dumps(darslar, ensure_ascii=False), 
                       encoding="utf-8")
        belgi = sum(len(d.get("matn", "")) for d in darslar)
        print(f"→ {yol.name}  ({belgi // 1000} ming belgi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
