# -*- coding: utf-8 -*-
"""Darslik MUNDARIJASIDAN dars ro'yxatini oladi.

NEGA MUNDARIJA. Dars sarlavhasini bet ichidan qidirish (`tarix_darslik_
sarlavha.py`) TASNIFLASH uchun yetarli signal beradi, lekin ro'yxat
sifatida shovqinli: 7-sinf Jahon tarixida u «MUALLIFLAR», «SHIMOLIY
DENGIZ» (xarita yozuvi), «TARIXIY MUSHOHADA!» va atama izohlarini ham
sarlavha deb topadi. Bunday ro'yxatni Excel'ning «Qism mavzu» ustuni
qilib bo'lmaydi.

Mundarija esa muallif tuzgan RASMIY ro'yxat: har dars nomi va bet
raqami. Aynan shu darslikning haqiqiy tuzilishi.

Mundarija beti naqsh bilan emas, SHAKL bilan topiladi: nuqtali
yetakchi + bet raqami bilan tugaydigan qatorlar ko'p bo'lgan bet.
«MUNDARIJA» so'zini qidirish ishonchsiz — 11 kitobning 4 tasida u
umuman yozilmagan yoki boshqacha yozilgan.

    python tools/qbank/tarix_mundarija.py --barchasi
    python tools/qbank/tarix_mundarija.py "7-sinf Jahon tarixi - 2022.pdf"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402

CHIQISH = ILDIZ / "data" / "tarix_mundarija.json"

# Mundarija qatori: nom ... nuqtalar ... bet raqami.
#
# `[.…]{1,}` ATAYIN bitta nuqtadan boshlanadi: `TD._tozala()` takroriy
# tinish belgilarini qisqartiradi (savol matnidagi «iborat? ?» uchun
# kerak edi) va nuqtali yetakchini bitta nuqtaga aylantiradi. Shu
# sababli `{3,}` sharti mundarijani BUTUNLAY topolmasdi.
QATOR = re.compile(r"^(.{6,120}?)\s*[.…]{1,}\s*(\d{1,3})\s*$")
# Ba'zi kitoblarda nuqta yo'q, faqat bo'shliq va bet raqami
QATOR_NUQTASIZ = re.compile(r"^(.{10,110}?)\s{2,}(\d{1,3})\s*$")
# Dars raqami: «1-mavzu:», «2-3-mavzu:», «§ 5», «5-§»
DARS_RAQAMI = re.compile(r"^\s*(\d+(?:-\d+)?)\s*[-–]?\s*(?:mavzu|§|dars)\s*[:.]?\s*",
                         re.IGNORECASE)


def _qatorlar(bet: fitz.Page) -> list[str]:
    """Bet matnini qatorlarga bo'ladi, span'lar bo'shliqsiz qo'shiladi."""
    natija = []
    for b in bet.get_text("dict", sort=True)["blocks"]:
        if b["type"] != 0:
            continue
        for l in b.get("lines", []):
            s = "".join(x["text"] for x in l["spans"])
            if s.strip():
                natija.append(s)
    return natija


# «MUNDARIJA» sarlavhasi. 8-sinf O'zbekiston tarixida u harflari
# ajratib yozilgan («M U N D A R I J A»), shuning uchun harflar orasida
# bo'shliqqa yo'l qo'yiladi.
MUNDARIJA_SOZI = re.compile(r"M\s*U\s*N\s*D\s*A\s*R\s*I\s*J\s*A", re.IGNORECASE)


def _mundarija_bali(qatorlar: list[str]) -> int:
    return sum(1 for q in qatorlar
               if QATOR.match(q.strip()) or QATOR_NUQTASIZ.match(q.strip()))


def mundarija_betlari(d: fitz.Document, chegara: int = 6) -> list[int]:
    """Mundarija betlari (1 dan boshlab).

    IKKI yo'l bilan topiladi, chunki mundarijaning shakli kitobdan
    kitobga farq qiladi (2026-08-26 o'lchandi):

      * shakl bo'yicha — nuqtali yetakchi + bet raqami bo'lgan qatorlar
      * SO'Z bo'yicha — «MUNDARIJA» sarlavhasi

    Faqat shaklga tayanish 3 kitobni bo'sh qoldirgan edi: 8-sinf
    O'zbekiston tarixi mundarijasida bet raqami UMUMAN yo'q (faqat
    darslar ro'yxati), 9-sinf O'zbekiston va Jahon tarixida esa
    nuqtali yetakchi yo'q va raqam bitta bo'shliqdan keyin turadi.
    """
    # FAQAT kitobning boshi va oxiri qaraladi. Mundarija hech qachon
    # o'rtada bo'lmaydi, butun kitobni skanerlash esa bekorga vaqt
    # yeydi: `9-sinf jahon tarixi 2024.pdf` da o'rnatilgan shrift
    # buzuq va bet boshiga ~12 soniya ketadi — 180 bet = 35 daqiqa.
    # O'lchangan mundarija betlari: 3-5 yoki 141-190 oralig'ida.
    qaraladi = list(range(0, min(12, d.page_count)))
    qaraladi += [i for i in range(max(0, d.page_count - 20), d.page_count)
                 if i not in qaraladi]

    topilgan = []
    for i in qaraladi:
        qatorlar = _qatorlar(d[i])
        if _mundarija_bali(qatorlar) >= chegara:
            topilgan.append(i + 1)
            continue
        # Sarlavha topilsa — shu bet va undan keyingi 2 bet (mundarija
        # ko'pincha bir necha betga yoyiladi).
        if any(MUNDARIJA_SOZI.search(q) for q in qatorlar[:6]):
            for j in (i + 1, i + 2, i + 3):
                if j <= d.page_count and j not in topilgan:
                    topilgan.append(j)
    return sorted(topilgan)


def _davomini_qosh(qatorlar: list[str]) -> list[str]:
    """Ko'chirilgan mundarija qatorlarini birlashtiradi.

    Bet raqamsiz mundarijada (8-sinf O'zbekiston tarixi) uzun dars nomi
    ikki-uch qatorga bo'linadi:

        «XIII asr boshlarida Xorazm»
        «davlatida siyosiy vaziyat»

    Har qatorni alohida dars deb olish ro'yxatni buzadi (123 ta «dars»
    chiqdi, aslida ~40). Qoida: keyingi qator KICHIK harf bilan
    boshlansa — u oldingisining davomi. Yangi dars nomi har doim bosh
    harf yoki raqam bilan boshlanadi.
    """
    natija: list[str] = []
    for q in qatorlar:
        s = q.strip()
        if not s:
            continue
        if natija and s[:1].islower() and not re.match(r"^\d", s):
            natija[-1] = natija[-1].rstrip() + " " + s
        else:
            natija.append(s)
    return natija


def darslar(d: fitz.Document, betlar: list[int]) -> list[dict]:
    """Mundarija betlaridan (dars nomi, bet) juftliklarini oladi."""
    natija = []
    kutilayotgan_raqam = ""
    for bet in betlar:
        for xom in _davomini_qosh(_qatorlar(d[bet - 1])):
            q = TD._tozala(xom)
            if not q or MUNDARIJA_SOZI.search(q):
                continue
            m = QATOR.match(q) or QATOR_NUQTASIZ.match(q)
            if m:
                nom, sahifa = m.group(1).strip(" .…"), int(m.group(2))
            else:
                # Bet raqamsiz mundarija (8-sinf O'zbekiston tarixi) yoki
                # raqam bitta bo'shliqdan keyin (9-sinf). Oxiridagi sonni
                # ajratamiz; bo'lmasa nomning o'zi qoladi.
                r2 = re.match(r"^(.{6,120}?)\s+(\d{1,3})$", q)
                if r2:
                    nom, sahifa = r2.group(1).strip(" .…"), int(r2.group(2))
                else:
                    r3 = DARS_RAQAMI.match(q)
                    if r3 and len(q) - r3.end() < 4:
                        kutilayotgan_raqam = r3.group(1)
                        continue
                    # Sarlavhaga o'xshamasa tashlanadi: juda qisqa,
                    # juda uzun yoki harfsiz qatorlar mundarija emas.
                    harf = sum(1 for c in q if c.isalpha())
                    if not (12 <= len(q) <= 110) or harf < len(q) * 0.6:
                        continue
                    nom, sahifa = q, 0
            raqam = ""
            r = DARS_RAQAMI.match(nom)
            if r:
                raqam, nom = r.group(1), nom[r.end():].strip(" .:…")
            elif kutilayotgan_raqam:
                raqam, kutilayotgan_raqam = kutilayotgan_raqam, ""
            if len(nom) < 5 or TD.AXLAT.search(nom):
                continue
            # Nashriyot suv belgisi mundarijaga ham tushadi va u
            # `AXLAT` da BUTUN ibora sifatida yozilgan; mundarijada esa
            # qatorga bo'lingan («RESPUBLIKA TA'LIM» / «MARKAZI»).
            if re.match(r"^RESPUBLIKA\s+TA|^MARKAZI$", nom, re.IGNORECASE):
                continue
            # BOSH HARFLI qator — bo'lim sarlavhasi, dars emas.
            # Excel'da ular «Mavzu» darajasiga tushadi, darslar esa
            # «Qism mavzu» bo'ladi.
            harflar = [c for c in nom if c.isalpha()]
            bolimmi = bool(harflar) and all(c.isupper() for c in harflar)
            natija.append({"tur": "bolim" if bolimmi else "dars",
                           "dars": raqam, "nom": nom, "kitob_beti": sahifa})
    return natija


def kitob(nom: str) -> dict:
    """`nom` to'liq fayl nomi yoki uning bo'lagi bo'lishi mumkin."""
    yol = TD.pdf_yoli(nom)
    if not yol:
        mos = [y for y in TD.manbalar() if nom.lower() in y.lower()]
        if len(mos) != 1:
            return {"kitob": nom, "darslar": [],
                    "xato": "PDF topilmadi" if not mos else "bir nechta mos: %d" % len(mos)}
        yol = mos[0]
        nom = Path(yol).name
    d = fitz.open(yol)
    betlar = mundarija_betlari(d)
    ds = darslar(d, betlar) if betlar else []
    d.close()
    return {"kitob": nom, "mundarija_betlari": betlar, "darslar": ds}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob", nargs="?")
    p.add_argument("--barchasi", action="store_true")
    a = p.parse_args(argv)

    if a.kitob:
        natija = [kitob(a.kitob)]
    else:
        natija = [kitob(Path(y).name) for y in TD.manbalar()]

    jami = 0
    for r in natija:
        hammasi = r.get("darslar", [])
        n = sum(1 for x in hammasi if x.get("tur") != "bolim")
        jami += n
        print("%-44s betlar=%-14s dars=%d"
              % (r["kitob"][:42],
                 str(r.get("mundarija_betlari", r.get("xato", "?")))[:14], n),
              flush=True)
        if a.kitob:
            for x in r.get("darslar", []):
                print("   %-6s %-6s b%-4d %s"
                      % (x.get("tur", "")[:6], x["dars"] or "-",
                         x["kitob_beti"], x["nom"][:64]))
    if not a.kitob:
        CHIQISH.write_text(json.dumps(natija, ensure_ascii=False, indent=1),
                           encoding="utf-8")
        print("-" * 56)
        print("JAMI dars: %d  ->  %s" % (jami, CHIQISH))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
