# -*- coding: utf-8 -*-
"""Bazadagi savolni ASL `.docx` manbasi bilan solishtiradi.

Nega kerak. `docx_ochish.py` ning eski versiyasi Word matematikasini
(OMML: ildiz, kasr) va daraja/indeksni JIMGINA yo'qotardi:

    n = \\sqrt{2}  ->  "n = 2"
    10^{-19}      ->  "10-19"

Xato belgisi yo'q edi -- matn to'g'ri ko'rinardi, savol esa boshqa
masalaga aylanardi. Vosita tuzatildi, ammo undan OLDIN import
qilingan savollarda yo'qotish qolgan bo'lishi mumkin.

Bu skript har `.docx` manbani qaytadan (matematikani saqlab) ochadi,
bazadagi mos savolni topadi va manbada matematik tuzilma bor-u
bazada yo'q bo'lsa -- ogohlantiradi.

    python tools/materials/docx_solishtir.py            # hammasi
    python tools/materials/docx_solishtir.py 1104 1109  # tanlangan bet
"""
from __future__ import annotations

import re
import sqlite3
import sys
import zipfile
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from docx_ochish import matn  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
RUZIYEV = (ILDIZ / "mavzularboyicha" / "fizika" /
           "Ruziyev Akram Fizika milliy sertifikat" / "Fizika testlar")
NAZORAT = RUZIYEV / "Bo'limlar bo'yicha Nazorat testlar"
MAVZULI = RUZIYEV / "Mavzular bo'yicha testlar"

# Manbadagi matematik tuzilma belgilari
MATEM = re.compile(r"\\sqrt|\\frac|\^\{|_\{")
# Bazada shu tuzilma BOSHQACHA yozilgan bo'lishi mumkin va bu to'g'ri:
# `\frac{1}{3}` -> `\rho/3`, `x^{2}` -> `x$^{2}$`. Shuning uchun
# bo'linish chizig'i ham qabul qilinadi -- aks holda tekshiruv to'g'ri
# yozuvni nuqson deb ko'rsatib, shovqin qiladi va haqiqiy xato
# ko'rinmay qoladi.
BAZADA_MATEM = re.compile(r"\\sqrt|\\frac|\^\{|_\{|\w\s*/\s*\w")


def bet_fayli(bet: int) -> Path | None:
    """`bet` kodidan asl `.docx` faylni topadi."""
    papka_kod = {11: "Mexanika 30 talik", 12: "Molekulyar 30 talik",
                 13: "Elektr 30 talik (tayyormas)"}
    if 1100 <= bet <= 1399:
        papka = MAVZULI / papka_kod[bet // 100]
        n = bet % 100
        # Fayl nomi `N.M. ...` bilan boshlanadi
        bosh = f"{bet // 1000}.{n}."
        moslar = [p for p in papka.glob("*.docx") if p.name.startswith(bosh)]
        return moslar[0] if len(moslar) == 1 else None
    if 11 <= bet <= 410:
        bosh = f"{bet // 10}.{bet % 10}." if bet < 100 else f"{bet // 100}.{bet % 100}."
        moslar = [p for p in NAZORAT.glob("*.docx") if p.name.startswith(bosh)]
        return moslar[0] if len(moslar) == 1 else None
    return None


def savollarga(t: str) -> dict[int, str]:
    """Manba matnini savol raqami bo'yicha bo'ladi."""
    natija: dict[int, str] = {}
    bolaklar = re.split(r"(?:(?<=^)|(?<=[.!?\s]))(\d{1,3})\.\s", "\n" + t)
    i = 1
    while i + 1 < len(bolaklar):
        try:
            raqam = int(bolaklar[i])
        except ValueError:
            i += 2
            continue
        natija.setdefault(raqam, bolaklar[i + 1])
        i += 2
    return natija


def main() -> int:
    tanlov = {int(a) for a in sys.argv[1:] if a.isdigit()}
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    betlar = [r[0] for r in db.execute(
        "SELECT DISTINCT manba_bet FROM savollar WHERE bolim IS NULL "
        "ORDER BY manba_bet")]

    tekshirildi = shubhali = fayl_yoq = 0
    for bet in betlar:
        if tanlov and bet not in tanlov:
            continue
        fayl = bet_fayli(bet)
        if fayl is None or not fayl.exists():
            fayl_yoq += 1
            continue
        manba = savollarga(matn(zipfile.ZipFile(fayl).read(
            "word/document.xml")))
        # `bolim IS NULL` SHART: DTM kitobining varaq raqamlari
        # (1..999) Ruziyev fayl kodlari (11..410) bilan kesishadi.
        # Filtrsiz kitobning 41-varag'i «4.1 Fotometriya» fayli bilan
        # solishtirilib, yolg'on ogohlantirish berardi.
        for r in db.execute("SELECT manba_raqam, matn, variant_a, variant_b, "
                            "variant_c, variant_d, qism_mavzu FROM savollar "
                            "WHERE manba_bet = ? AND bolim IS NULL", (bet,)):
            asl = manba.get(r["manba_raqam"])
            if not asl:
                continue
            tekshirildi += 1
            bazada = " ".join(str(r[k] or "") for k in
                              ("matn", "variant_a", "variant_b",
                               "variant_c", "variant_d"))
            # Manbaning shu savolga tegishli qismi (keyingi savolgacha)
            asl_qism = asl[:600]
            if MATEM.search(asl_qism) and not BAZADA_MATEM.search(bazada):
                shubhali += 1
                print(f"  bet {bet}/{r['manba_raqam']} ({r['qism_mavzu']}): "
                      f"manbada matematik tuzilma bor, bazada yo'q")
                print(f"      manba: {asl_qism[:110]!r}")
                print(f"      baza : {bazada[:110]!r}")

    print(f"\ntekshirildi: {tekshirildi} savol, shubhali: {shubhali}")
    if fayl_yoq:
        print(f"asl fayli topilmagan bet: {fayl_yoq} "
              f"(PDF/kitob manbalari -- bu skript faqat .docx ni ko'radi)")
    return 1 if shubhali else 0


if __name__ == "__main__":
    raise SystemExit(main())
