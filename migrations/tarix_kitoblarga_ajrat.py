# -*- coding: utf-8 -*-
"""Tarixni SINF emas, DARSLIK (kitob) bo'yicha bo'laklarga ajratish.

NEGA. `seed_tarix_darslik.py` har Excel varag'ini bitta blok qilgan edi
(`section_no` = sinf). Lekin 7–11-sinflarda varaq ICHIDA ikkita darslik
bor: «7-sinf. O'zbekiston tarixi» va «7-sinf. Jahon tarixi». Botda
ikkalasi bitta «7-sinf» ro'yxatiga qo'shilib ketardi va o'quvchi qaysi
kitobni o'qiyotganini bilmasdi (foydalanuvchi talabi 06.09.2026:
«7-sinf O'zbekiston tarixi xuddi shu tartibda, 7-sinf Jahon tarixi
xuddi shu tartibda»).

Yangi bo'lim raqami = sinf*10 + kitob tartibi:

    61  6-sinf. Qadimgi dunyo tarixi        49 dars
    71  7-sinf. O'zbekiston tarixi          30
    72  7-sinf. Jahon tarixi                23
    81 / 82, 91 / 92, 101 / 102, 111 / 112

Raqamlar o'sish tartibida — botdagi blok ro'yxati (`_blocks_keyboard`)
`sorted(blocks)` qiladi, ya'ni kitoblar sinf bo'yicha ketma-ket chiqadi.

NOMLARNI TIKLASH. Excelning o'zida 25 ta 7-sinf mavzusi nomi buzuq:
«5–6-mavzular. Eftaliylar» dan faqat «lar. Eftaliylar» qolgan (raqamli
bo'lak qirqilib ketgan). Botda o'quvchi «lar. Xorazmshohlar davlati va
uning yuksalishi» degan sarlavhani ko'rardi. Shuning uchun boshidagi
raqam/qoldiq bo'lagi olib tashlanadi: «Eftaliylar», «19–20-§. O'zbekiston
hududidagi qadimiy davlatlar» -> «O'zbekiston hududidagi qadimiy
davlatlar». Mavzu MAZMUNI o'zgarmaydi, faqat sarlavha tozalanadi.

`method_types.section_no` ham birga yangilanadi: mutaxassis panelidagi
blok ro'yxati aynan shu ustun bo'yicha guruhlanadi
(`bot/handlers/ekspert/expert_flow.py`).

    python -m migrations.tarix_kitoblarga_ajrat            # ko'rish
    python -m migrations.tarix_kitoblarga_ajrat --yoz
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MANBA = ILDIZ / "fanlar" / "tarix" / "mundarija" / \
    "Tarix_Mavzu_va_qism_mavzular.xlsx"
FAN_ID = 5

# Mavzu nomi boshidagi raqamlash: «12–13-mavzular.», «19–20-§.»,
# «1-§.» va Excelda qirqilib qolgan «lar.» / «-§.» qoldiqlari.
BOSH_RAQAM = re.compile(
    r"^\s*(?:\d+\s*[–—-]\s*\d+|\d+)?\s*[-–—]?\s*"
    r"(?:mavzular?|lar|§|§)\s*[.‐-―:]?\s*",
    re.IGNORECASE)


def _matn(v) -> str:
    return " ".join(str(v or "").split())


def nomni_tozala(nom: str) -> str:
    """«lar. Eftaliylar» -> «Eftaliylar». Toza nom bo'lsa tegilmaydi."""
    yangi = BOSH_RAQAM.sub("", nom, count=1).strip()
    # Bo'sh qolib ketmasin: «1-§.» dan boshqa hech narsa bo'lmasa,
    # asl nom yaxshiroq.
    return yangi if len(yangi) >= 3 else nom


def kitoblar(manba: Path) -> dict[str, tuple[int, str]]:
    """`topics.code` -> (yangi bo'lim raqami, kitob nomi).

    Kod `seed_tarix_darslik.py` dagi bilan bir xil qoida bo'yicha
    qayta yasaladi: `trd_<sinf>_<varaq ichidagi tartib>`.
    """
    wb = openpyxl.load_workbook(manba, read_only=True, data_only=True)
    natija: dict[str, tuple[int, str]] = {}
    for varaq in wb.sheetnames:
        sinf = int(_matn(varaq).split("-")[0])
        nomer = 0          # varaq ichidagi kitob tartibi
        sarlavha = ""
        tartib = 0
        for r in wb[varaq].iter_rows(min_row=2, values_only=True):
            v = (list(r) + [None, None, None])[:3]
            no, katta, qism = _matn(v[0]), _matn(v[1]), _matn(v[2])
            if not no and katta and not qism and re.match(r"^\d+-sinf", katta):
                nomer += 1
                sarlavha = katta
                continue
            if no.isdigit() and katta:
                tartib += 1
                natija[f"trd_{sinf}_{tartib:03d}"] = (
                    sinf * 10 + max(nomer, 1), sarlavha or varaq)
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    xarita = kitoblar(MANBA)
    db = sqlite3.connect(a.baza)
    qatorlar = db.execute(
        "SELECT id, code, name_uz_lat, section_no, section FROM topics "
        "WHERE subject_id=? AND code LIKE 'trd|_%' ESCAPE '|' "
        'ORDER BY "order"', (FAN_ID,)).fetchall()

    bolim = nom = topilmadi = 0
    kitob_soni: dict[tuple[int, str], int] = {}
    misol = []
    for tid, kod, eski_nom, eski_bolim, eski_sarlavha in qatorlar:
        yangi = xarita.get(kod)
        if yangi is None:
            topilmadi += 1
            continue
        yangi_no, yangi_sarlavha = yangi
        kitob_soni[yangi] = kitob_soni.get(yangi, 0) + 1
        toza = nomni_tozala(eski_nom)

        if (yangi_no, yangi_sarlavha) != (eski_bolim, eski_sarlavha):
            bolim += 1
        if toza != eski_nom:
            nom += 1
            if len(misol) < 6:
                misol.append(f"{eski_nom[:46]}  ->  {toza[:46]}")

        if a.yoz:
            db.execute(
                "UPDATE topics SET section_no=?, section=?, name_uz_lat=? "
                "WHERE id=?", (yangi_no, yangi_sarlavha, toza, tid))
            db.execute(
                "UPDATE method_types SET section_no=? WHERE subtopic_id IN "
                "(SELECT id FROM subtopics WHERE topic_id=?)",
                (yangi_no, tid))

    if a.yoz:
        db.commit()

    print(f"Mavzu: {len(qatorlar)}, kitobga ko'chdi: {bolim}, "
          f"nomi tozalandi: {nom}, Excelda topilmadi: {topilmadi}")
    for k in sorted(kitob_soni):
        print(f"  {k[0]:>4}  {k[1][:42]:<42} {kitob_soni[k]:>3} dars")
    if misol:
        print("Nom tuzatishga misol:")
        for m in misol:
            print("   ", m)
    if not a.yoz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
