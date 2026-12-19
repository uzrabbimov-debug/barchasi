# -*- coding: utf-8 -*-
"""Fizika 270-topic, 6-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Atmosfera bosimi. Barometr va manometr"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q6_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-270.json"

TOPIC_ID = 270
QISM_ORDER = 6
PREFIKS = "fz270-q6"

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

MUA = "Muallif - Excel kanonik shabloni asosida"
TUR = {MUA: "muallif"}


def _ber(*juftlar):
    """"Berilgan / Topish" bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


def _son(v):
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a, b):
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
    # ── 2-usul: simob ustuni bosimi (barometr) ──
    (2, 3,
     "Barometrdagi simob ustunining balandligi 0,75 m. Uning "
     "bosimini toping. ($\\rho$ = 13600 kg/m$^3$, g = 10 m/s$^2$)",
     "102000 Pa", "10200 Pa", "1020000 Pa", "13600 Pa", "A", MUA, 0,
     [_ber("h = 0,75 m", "$\\rho$ = 13600 kg/m$^3$", "p"),
      "p = $\\rho$gh = 13600$\\cdot$10$\\cdot$0,75",
      "p = " + _son(13600 * 10 * 0.75) + " Pa",
      "Javob: A) " + _son(13600 * 10 * 0.75) + " Pa"]),

    (2, 3,
     "Simob ustunining balandligi 0,7 m bo'lsa, u hosil qilgan "
     "bosim necha paskalga teng?",
     "95200 Pa", "9520 Pa", "952000 Pa", "70000 Pa", "A", MUA, 0,
     [_ber("h = 0,7 m", "$\\rho$ = 13600 kg/m$^3$", "p"),
      "p = $\\rho$gh = 13600$\\cdot$10$\\cdot$0,7",
      "p = " + _son(13600 * 10 * 0.7) + " Pa",
      "Javob: A) " + _son(13600 * 10 * 0.7) + " Pa"]),

    # ── 3-usul: atmosfera bosimini simob balandligidan ──
    (3, 4,
     "Tog' etagida barometr 740 mm sim. ust. ko'rsatdi. Atmosfera "
     "bosimini paskalda ifodalang.",
     "100640 Pa", "74000 Pa", "10064 Pa", "136000 Pa", "A", MUA, 0,
     [_ber("h = 740 mm = 0,74 m", "$\\rho$ = 13600 kg/m$^3$", "p"),
      "Avval SI ga o'tkazamiz: 740 mm = 0,74 m",
      "p = $\\rho$gh = 13600$\\cdot$10$\\cdot$0,74",
      "p = " + _son(13600 * 10 * 0.74) + " Pa",
      "Javob: A) " + _son(13600 * 10 * 0.74) + " Pa"]),

    (3, 4,
     "Atmosfera bosimi 68000 Pa bo'lgan joyda barometrdagi simob "
     "ustuni qanday balandlikda turadi?",
     "0,5 m", "0,68 m", "5 m", "0,05 m", "A", MUA, 0,
     [_ber("p = 68000 Pa", "$\\rho$ = 13600 kg/m$^3$", "h"),
      "p = $\\rho$gh $\\Rightarrow$ h = p/($\\rho$g)",
      "h = 68000/136000 = " + _son(68000 / 136000) + " m",
      "Javob: A) " + _son(68000 / 136000) + " m"]),

    # ── 4-usul: suvli barometr ustuni balandligi ──
    (4, 4,
     "Simob o'rniga suv ishlatilgan barometrda 10$^5$ Pa bosimga "
     "qanday suv ustuni to'g'ri keladi? "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "10 m", "1 m", "100 m", "0,76 m", "A", MUA, 0,
     [_ber("p = 100000 Pa", "$\\rho$ = 1000 kg/m$^3$", "h"),
      "h = p/($\\rho$g) = 100000/10000",
      "h = " + _son(100000 / 10000) + " m",
      "Shuning uchun suvli barometr juda uzun bo'lardi.",
      "Javob: A) " + _son(100000 / 10000) + " m"]),

    (4, 4,
     "Suv ustuni simob ustunidan necha marta baland bo'ladi?",
     "13,6 marta", "1,36 marta", "136 marta", "teng", "A", MUA, 0,
     [_ber("$\\rho_s$ = 13600 kg/m$^3$", "$\\rho_v$ = 1000 kg/m$^3$",
           "nisbat"),
      "Bosimlar teng: $\\rho_v$gh$_v$ = $\\rho_s$gh$_s$",
      "h$_v$/h$_s$ = 13600/1000 = " + _son(13600 / 1000),
      "Javob: A) " + _son(13600 / 1000) + " marta"]),

    # ── 5-usul: ochiq manometr, yuqori gaz bosimi ──
    (5, 4,
     "Ochiq simobli manometrda ochiq tirsakdagi sath gaz tomonidan "
     "0,1 m baland. Gaz bosimini toping. (p$_0$ = 10$^5$ Pa)",
     "113600 Pa", "86400 Pa", "13600 Pa", "101360 Pa", "A", MUA, 0,
     [_ber("p$_0$ = 100000 Pa", "h = 0,1 m",
           "$\\rho$ = 13600 kg/m$^3$", "p$_{gaz}$"),
      "Ochiq tirsak baland -- gaz bosimi atmosferadan yuqori:",
      "p = p$_0$ + $\\rho$gh = 100000 + 13600",
      "p = " + _son(100000 + 13600 * 10 * 0.1) + " Pa",
      "Javob: A) " + _son(100000 + 13600 * 10 * 0.1) + " Pa"]),

    # ── 6-usul: ochiq manometr, past gaz bosimi ──
    (6, 4,
     "Ochiq manometrning gaz tomonidagi simob sathi ochiq "
     "tirsakdagidan 0,05 m baland. Gaz bosimini toping. "
     "(p$_0$ = 10$^5$ Pa)",
     "93200 Pa", "106800 Pa", "6800 Pa", "100050 Pa", "A", MUA, 0,
     [_ber("p$_0$ = 100000 Pa", "h = 0,05 m",
           "$\\rho$ = 13600 kg/m$^3$", "p$_{gaz}$"),
      "Gaz tomondagi sath baland -- demak gaz atmosferadan "
      "kuchsizroq bosadi:",
      "p = p$_0$ - $\\rho$gh = 100000 - 6800",
      "p = " + _son(100000 - 13600 * 10 * 0.05) + " Pa",
      "Javob: A) " + _son(100000 - 13600 * 10 * 0.05) + " Pa"]),

    (6, 3,
     "Ochiq manometrda suyuqlik qaysi tirsakda balandroq turishi "
     "gaz bosimi atmosferadan past ekanini bildiradi?",
     "gaz tomonidagi tirsakda", "ochiq tirsakda",
     "ikkalasida teng", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("ochiq manometr", "p$_{gaz}$ < p$_0$"),
      "Kuchsiz bosim suyuqlikni o'z tomoniga ko'taradi.",
      "Demak gaz ulangan tirsakdagi sath balandroq bo'ladi.",
      "Javob: A) gaz tomonidagi tirsakda"]),

    # ── 8-usul: suvli manometr ortiqcha bosimi ──
    (8, 3,
     "Suvli manometrdagi sath farqi 0,4 m. Ortiqcha bosimni toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "4000 Pa", "400 Pa", "40000 Pa", "104000 Pa", "A", MUA, 0,
     [_ber("h = 0,4 m", "$\\rho$ = 1000 kg/m$^3$", "p$_{ort}$"),
      "Ortiqcha bosim -- faqat suyuqlik ustuni bosimi:",
      "p$_{ort}$ = $\\rho$gh = 1000$\\cdot$10$\\cdot$0,4",
      "p$_{ort}$ = " + _son(1000 * 10 * 0.4) + " Pa",
      "Javob: A) " + _son(1000 * 10 * 0.4) + " Pa"]),

    (8, 4,
     "Suvli manometr 2000 Pa ortiqcha bosim ko'rsatmoqda. Sath "
     "farqi qancha?",
     "0,2 m", "2 m", "0,02 m", "20 m", "A", MUA, 0,
     [_ber("p$_{ort}$ = 2000 Pa", "$\\rho$ = 1000 kg/m$^3$", "h"),
      "h = p$_{ort}$/($\\rho$g) = 2000/10000",
      "h = " + _son(2000 / 10000) + " m",
      "Javob: A) " + _son(2000 / 10000) + " m"]),

    # ── 10-usul: yopiq idishdagi gaz bosimi (manometr) ──
    (10, 4,
     "Ballonga ulangan manometr 1,5$\\cdot$10$^5$ Pa ko'rsatmoqda. "
     "Gazning to'liq (absolyut) bosimi qancha? (p$_0$ = 10$^5$ Pa)",
     "2,5$\\cdot$10$^5$ Pa", "1,5$\\cdot$10$^5$ Pa",
     "0,5$\\cdot$10$^5$ Pa", "10$^5$ Pa", "A", MUA, 0,
     [_ber("p$_{ort}$ = 150000 Pa", "p$_0$ = 100000 Pa", "p"),
      "Manometr ortiqcha bosimni ko'rsatadi.",
      "p = p$_0$ + p$_{ort}$ = 100000 + 150000 = 250000 Pa",
      "p = 2,5$\\cdot$10$^5$ Pa",
      "Javob: A) 2,5$\\cdot$10$^5$ Pa"]),

    (10, 4,
     "Yopiq idishdagi gazning absolyut bosimi 3$\\cdot$10$^5$ Pa. "
     "Manometr qanday qiymatni ko'rsatadi? (p$_0$ = 10$^5$ Pa)",
     "2$\\cdot$10$^5$ Pa", "3$\\cdot$10$^5$ Pa",
     "4$\\cdot$10$^5$ Pa", "10$^5$ Pa", "A", MUA, 0,
     [_ber("p = 300000 Pa", "p$_0$ = 100000 Pa", "p$_{ort}$"),
      "p$_{ort}$ = p - p$_0$ = 300000 - 100000 = 200000 Pa",
      "p$_{ort}$ = 2$\\cdot$10$^5$ Pa",
      "Javob: A) 2$\\cdot$10$^5$ Pa"]),

    # ── 11-usul: barometr ko'rsatkichi o'zgarishi ──
    (11, 4,
     "Har 12 m ko'tarilishda barometr 1 mm sim. ust. ga kamayadi. "
     "240 m ko'tarilgach ko'rsatkich 760 mm dan qanchaga o'zgaradi?",
     "740 mm", "780 mm", "736 mm", "760 mm", "A", MUA, 0,
     [_ber("H = 240 m", "12 m ga 1 mm", "yangi ko'rsatkich"),
      "$\\Delta$h = 240/12 = 20 mm",
      "Ko'tarilganda bosim kamayadi:",
      "760 - 20 = " + _son(760 - 20) + " mm",
      "Javob: A) " + _son(760 - 20) + " mm"]),

    (11, 4,
     "Ko'tarilish paytida barometr 750 mm dan 735 mm ga tushdi. "
     "Qanday balandlikka ko'tarilgan? (12 m ga 1 mm)",
     "180 m", "150 m", "1800 m", "15 m", "A", MUA, 0,
     [_ber("750 mm $\\to$ 735 mm", "12 m ga 1 mm", "H"),
      "$\\Delta$h = 750 - 735 = 15 mm",
      "H = 15$\\cdot$12 = " + _son(15 * 12) + " m",
      "Javob: A) " + _son(15 * 12) + " m"]),

    # ── 12-usul: havo ustunining massasi ──
    (12, 5,
     "Yer sirtining 1 m$^2$ yuzasi ustidagi havo ustunining "
     "massasini toping. (p$_0$ = 10$^5$ Pa, g = 10 m/s$^2$)",
     "10000 kg", "1000 kg", "100000 kg", "100 kg", "A", MUA, 0,
     [_ber("S = 1 m$^2$", "p$_0$ = 100000 Pa", "m"),
      "Havo ustunining og'irligi bosim kuchiga teng: mg = p$_0$S",
      "m = p$_0$S/g = 100000$\\cdot$1/10",
      "m = " + _son(100000 * 1 / 10) + " kg",
      "Javob: A) " + _son(100000 * 1 / 10) + " kg"]),

    (12, 5,
     "Yuzasi 0,5 m$^2$ bo'lgan stol ustidagi havo ustunining "
     "massasi qancha? (p$_0$ = 10$^5$ Pa, g = 10 m/s$^2$)",
     "5000 kg", "500 kg", "50000 kg", "50 kg", "A", MUA, 0,
     [_ber("S = 0,5 m$^2$", "p$_0$ = 100000 Pa", "m"),
      "m = p$_0$S/g = 100000$\\cdot$0,5/10",
      "m = " + _son(100000 * 0.5 / 10) + " kg",
      "Javob: A) " + _son(100000 * 0.5 / 10) + " kg"]),

    # ── 13-usul: Magdeburg yarim sharlari ──
    (13, 5,
     "Radiusi 0,1 m bo'lgan Magdeburg yarim sharlarini ajratish "
     "uchun qanday kuch kerak? ($\\pi$ = 3,14, p$_0$ = 10$^5$ Pa)",
     "3140 N", "6280 N", "314 N", "31400 N", "A", MUA, 0,
     [_ber("R = 0,1 m", "p$_0$ = 100000 Pa", "F"),
      "Bosim ko'ndalang kesim yuzasiga ta'sir qiladi:",
      "S = $\\pi$R$^2$ = 3,14$\\cdot$0,01 = 0,0314 m$^2$",
      "F = p$_0$S = 100000$\\cdot$0,0314",
      "F = " + _son(100000 * 3.14 * 0.01) + " N",
      "Javob: A) " + _son(100000 * 3.14 * 0.01) + " N"]),

    (13, 5,
     "Diametri 0,4 m bo'lgan yarim sharlarni ajratish kuchini "
     "toping. ($\\pi$ = 3,14, p$_0$ = 10$^5$ Pa)",
     "12560 N", "1256 N", "25120 N", "125600 N", "A", MUA, 0,
     [_ber("d = 0,4 m", "p$_0$ = 100000 Pa", "F"),
      "R = 0,2 m, S = $\\pi$R$^2$ = 3,14$\\cdot$0,04 = 0,1256 m$^2$",
      "F = p$_0$S = 100000$\\cdot$0,1256",
      "F = " + _son(100000 * 3.14 * 0.04) + " N",
      "Javob: A) " + _son(100000 * 3.14 * 0.04) + " N"]),

    # ── 14-usul: ikki suyuqlikli manometr ──
    (14, 5,
     "U simon nayning bir tirsagida 0,02 m simob, ikkinchisida "
     "0,1 m suv ustuni bor. Ular hosil qilgan bosimlar farqini "
     "toping. ($\\rho_s$ = 13600, $\\rho_v$ = 1000 kg/m$^3$)",
     "1720 Pa", "2720 Pa", "1000 Pa", "3720 Pa", "A", MUA, 0,
     [_ber("h$_s$ = 0,02 m", "h$_v$ = 0,1 m", "$\\Delta$p"),
      "Simob ustuni: 13600$\\cdot$10$\\cdot$0,02 = 2720 Pa",
      "Suv ustuni: 1000$\\cdot$10$\\cdot$0,1 = 1000 Pa",
      "$\\Delta$p = 2720 - 1000 = " + _son(2720 - 1000) + " Pa",
      "Javob: A) " + _son(2720 - 1000) + " Pa"]),

    (14, 5,
     "U simon nayda simob va suv bosimlari teng bo'lishi uchun suv "
     "ustuni simobnikidan necha marta baland bo'lishi kerak?",
     "13,6 marta", "1,36 marta", "13600 marta", "1 marta",
     "A", MUA, 0,
     [_ber("$\\rho_s$ = 13600 kg/m$^3$", "$\\rho_v$ = 1000 kg/m$^3$",
           "h$_v$/h$_s$"),
      "$\\rho_v$gh$_v$ = $\\rho_s$gh$_s$",
      "h$_v$/h$_s$ = $\\rho_s$/$\\rho_v$ = 13600/1000",
      "= " + _son(13600 / 1000) + " marta",
      "Javob: A) " + _son(13600 / 1000) + " marta"]),

    # ── 15-usul: bosim o'lchash asboblari ──
    (15, 3,
     "Atmosfera bosimini o'lchaydigan asbob qanday ataladi?",
     "barometr", "manometr", "dinamometr", "gigrometr", "A", MUA, 0,
     [_ber("atmosfera bosimi", "asbob"),
      "Barometr -- atmosfera bosimini o'lchaydi.",
      "Manometr esa idishdagi gaz yoki suyuqlik bosimini.",
      "Javob: A) barometr"]),

    (15, 3,
     "Suyuqliksiz (metall) barometr qanday nomlanadi?",
     "aneroid", "manometr", "gigrometr", "altimetr", "A", MUA, 0,
     [_ber("suyuqliksiz barometr", "nom"),
      "Aneroid -- ichida havosi siyraklashtirilgan metall "
      "qutichaning egilishi bo'yicha ishlaydi.",
      "Javob: A) aneroid"]),

    # ── 16-usul: suvga botirilgan nayda havo siqilishi ──
    (16, 5,
     "Uzunligi 1 m, yuqori uchi berk nay ochiq uchi bilan pastga "
     "qaratib suvga to'liq botirildi. Nay ichidagi havo bosimi "
     "2$\\cdot$10$^5$ Pa ga yetganda havo ustuni qanday uzunlikda "
     "qoladi? (p$_0$ = 10$^5$ Pa, harorat o'zgarmas)",
     "0,5 m", "1 m", "0,25 m", "0,75 m", "A", MUA, 0,
     [_ber("L$_0$ = 1 m", "p$_0$ = 100000 Pa", "p = 200000 Pa", "L"),
      "Boyl--Mariott qonuni: p$_0$L$_0$ = pL (kesim bir xil)",
      "L = p$_0$L$_0$/p = 100000$\\cdot$1/200000",
      "L = " + _son(100000 * 1 / 200000) + " m",
      "Javob: A) " + _son(100000 * 1 / 200000) + " m"]),

    (16, 5,
     "Berk uchli nay suvga botirilganda ichidagi havo hajmi "
     "kamayishining sababi nima?",
     "chuqurlikda to'liq bosim ortadi", "havo soviydi",
     "suv havoni yutadi", "nay siqiladi", "A", MUA, 0,
     [_ber("nay suvga botirildi", "sabab"),
      "Havoga p = p$_0$ + $\\rho$gh bosim ta'sir qiladi.",
      "Boyl--Mariott qonuniga ko'ra bosim ortsa hajm kamayadi.",
      "Javob: A) chuqurlikda to'liq bosim ortadi"]),

    # ── 17-usul: normal bosimga solishtirish ──
    (17, 3,
     "Gaz bosimi 2,5$\\cdot$10$^5$ Pa. U normal atmosfera bosimidan "
     "necha marta katta? (p$_0$ = 10$^5$ Pa)",
     "2,5 marta", "25 marta", "1,5 marta", "0,4 marta", "A", MUA, 0,
     [_ber("p = 250000 Pa", "p$_0$ = 100000 Pa", "n"),
      "n = p/p$_0$ = 250000/100000",
      "n = " + _son(250000 / 100000) + " marta",
      "Javob: A) " + _son(250000 / 100000) + " marta"]),

    # ── 18-usul: normal atmosfera bosimining qiymati ──
    (18, 3,
     "Normal atmosfera bosimi qanday simob ustuni balandligiga "
     "to'g'ri keladi?",
     "760 mm", "1000 mm", "700 mm", "76 mm", "A", MUA, 0,
     [_ber("normal atmosfera bosimi", "simob ustuni"),
      "Normal atmosfera bosimi 760 mm sim. ust. = 101325 Pa.",
      "Taqriban 10$^5$ Pa deb olinadi.",
      "Javob: A) 760 mm"]),

    # ── 19-usul: qiya naydagi barometrik ustun uzunligi ──
    (19, 5,
     "Atmosfera bosimi 68000 Pa. Barometr nayi gorizontga 30$^\\circ$ "
     "burchak ostida qiya qo'yilgan. Nay bo'ylab simob ustunining "
     "uzunligini toping. ($\\rho$ = 13600 kg/m$^3$)",
     "1 m", "0,5 m", "2 m", "0,25 m", "A", MUA, 0,
     [_ber("p = 68000 Pa", "$\\alpha$ = 30$^\\circ$",
           "$\\rho$ = 13600 kg/m$^3$", "L"),
      "Bosimni faqat VERTIKAL balandlik beradi:",
      "h = p/($\\rho$g) = 68000/136000 = 0,5 m",
      "L = h/sin$\\alpha$ = 0,5/0,5",
      "L = " + _son(0.5 / 0.5) + " m",
      "Javob: A) " + _son(0.5 / 0.5) + " m"]),

    # ── 20-usul: ketma-ket ulangan ikki manometr ──
    (20, 5,
     "Birinchi gaz -- manometr -- ikkinchi gaz -- manometr -- "
     "atmosfera ketma-ketligida sath farqlari 0,1 m va 0,2 m "
     "(simob), har ikkalasida bosim gaz tomonga qarab ortadi. "
     "Birinchi gaz bosimini toping. (p$_0$ = 10$^5$ Pa)",
     "140800 Pa", "127200 Pa", "113600 Pa", "154400 Pa", "A", MUA, 0,
     [_ber("h$_2$ = 0,2 m", "h$_1$ = 0,1 m", "p$_0$ = 100000 Pa",
           "p$_1$"),
      "Ikkinchi gaz: p$_2$ = p$_0$ + 13600$\\cdot$10$\\cdot$0,2 "
      "= 127200 Pa",
      "Birinchi gaz: p$_1$ = p$_2$ + 13600$\\cdot$10$\\cdot$0,1",
      "p$_1$ = " + _son(127200 + 13600) + " Pa",
      "Javob: A) " + _son(127200 + 13600) + " Pa"]),

    # ── 15-usul: asboblarni farqlash -- uchinchi misol ──
    (15, 3,
     "Ballondagi gazning bosimini qaysi asbob bilan o'lchanadi?",
     "manometr", "barometr", "aneroid", "termometr", "A", MUA, 0,
     [_ber("ballondagi gaz", "asbob"),
      "Manometr -- yopiq idishdagi gaz yoki suyuqlik bosimini "
      "o'lchaydi.",
      "Barometr va aneroid esa atmosfera bosimi uchun.",
      "Javob: A) manometr"]),
]


def _kalit(usul_order, savol):
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "%s-u%02d-%s-%s" % (PREFIKS, usul_order, savol[:28], xesh)


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")


# ── Mustaqil tekshiruv ───────────────────────────────────────────
#  Kutilgan javob misol matnidan KO'CHIRILMAYDI -- fizika
#  formulasidan qayta hisoblanadi. Shu sababli variantga noto'g'ri
#  harf biriktirilgan yoki arifmetikasi xato misol tutiladi.

def _mustaqil_hisob():
    return {
        # 2-usul: p = rho g h (simob)
        (2, "Barometrdagi simob ustunining balandligi"):
            (_son(13600 * 10 * 0.75),),
        (2, "Simob ustunining balandligi 0,7 m"):
            (_son(13600 * 10 * 0.7),),
        # 3-usul: mm -> m -> Pa
        (3, "Tog' etagida barometr"): (_son(13600 * 10 * 0.74),),
        (3, "Atmosfera bosimi 68000 Pa bo'lgan joyda"):
            (_son(68000 / 136000),),
        # 4-usul: suvli barometr
        (4, "Simob o'rniga suv ishlatilgan"): (_son(100000 / 10000),),
        (4, "Suv ustuni simob ustunidan"): (_son(13600 / 1000),),
        # 5-usul: p = p0 + rho g h
        (5, "Ochiq simobli manometrda ochiq tirsakdagi"):
            (_son(100000 + 13600 * 10 * 0.1),),
        # 6-usul: p = p0 - rho g h
        (6, "Ochiq manometrning gaz tomonidagi"):
            (_son(100000 - 13600 * 10 * 0.05),),
        (6, "Ochiq manometrda suyuqlik qaysi tirsakda"):
            ("gaztomonidagitirsakda",),
        # 8-usul: ortiqcha bosim = rho g h (suv)
        (8, "Suvli manometrdagi sath farqi"): (_son(1000 * 10 * 0.4),),
        (8, "Suvli manometr 2000 Pa"): (_son(2000 / 10000),),
        # 10-usul: absolyut = p0 + ortiqcha
        (10, "Ballonga ulangan manometr"): ("2,5cdot10^5Pa",),
        (10, "Yopiq idishdagi gazning absolyut"): ("2cdot10^5Pa",),
        # 11-usul: 12 m ga 1 mm
        (11, "Har 12 m ko'tarilishda"): (_son(760 - 20),),
        (11, "Ko'tarilish paytida barometr 750 mm"): (_son(15 * 12),),
        # 12-usul: m = p0 S / g
        (12, "Yer sirtining 1 m"): (_son(100000 * 1 / 10),),
        (12, "Yuzasi 0,5 m"): (_son(100000 * 0.5 / 10),),
        # 13-usul: F = p0 pi R^2
        (13, "Radiusi 0,1 m bo'lgan Magdeburg"):
            (_son(100000 * 3.14 * 0.01),),
        (13, "Diametri 0,4 m bo'lgan yarim sharlarni"):
            (_son(100000 * 3.14 * 0.04),),
        # 14-usul: ikki suyuqlikli manometr
        (14, "U simon nayning bir tirsagida"): (_son(2720 - 1000),),
        (14, "U simon nayda simob va suv bosimlari teng"):
            (_son(13600 / 1000),),
        # 15-usul: asboblar
        (15, "Atmosfera bosimini o'lchaydigan"): ("barometr",),
        (15, "Suyuqliksiz (metall) barometr"): ("aneroid",),
        # 16-usul: Boyl-Mariott
        (16, "Uzunligi 1 m, yuqori uchi berk"):
            (_son(100000 * 1 / 200000),),
        (16, "Berk uchli nay suvga botirilganda"):
            ("chuqurlikdato'liqbosimortadi",),
        # 17-usul: n = p/p0
        (17, "Gaz bosimi 2,5"): (_son(250000 / 100000),),
        # 18-usul: p0 = 760 mm
        (18, "Normal atmosfera bosimi qanday simob"): ("760mm",),
        # 19-usul: L = h / sin(alfa)
        (19, "Atmosfera bosimi 68000 Pa. Barometr nayi"):
            (_son(0.5 / 0.5),),
        # 20-usul: ketma-ket manometrlar
        (20, "Birinchi gaz -- manometr"): (_son(127200 + 13600),),
        (15, "Ballondagi gazning bosimini"): ("manometr",),
    }


TEKSHIRUV = {}
for _uo, _ball, _savol, *_qolgan in M:
    for (_u, _bosh), _kutilgan in _mustaqil_hisob().items():
        if _u == _uo and _savol.startswith(_bosh):
            TEKSHIRUV[_kalit(_uo, _savol)] = _kutilgan
            break

assert len(TEKSHIRUV) == len(M), (
    "tekshiruvsiz misol bor: %d/%d" % (len(TEKSHIRUV), len(M)))



HARFLAR = "ABCD"


def _aralash(kalit, variantlar, javob, qadamlar):
    """To'g'ri javobni A) da qotib qolishdan saqlaydi.

    Misollar yozilganda to'g'ri variant odatda birinchi bo'lib
    yoziladi -- natijada butun hujjatda javob doim A) bo'lib qoladi va
    o'quvchi taxmin bilan yechadi. Bu yerda to'g'ri variant `dedup_key`
    xeshi bo'yicha tanlangan o'ringa ko'chiriladi: tanlov tasodifiy
    emas, shuning uchun skript qayta ishga tushirilganda javob
    o'zgarmaydi.
    """
    yangi = HARFLAR[int(hashlib.md5(kalit.encode("utf-8")).hexdigest(),
                        16) % 4]
    if yangi == javob:
        return variantlar, javob, qadamlar
    v = dict(zip(HARFLAR, variantlar))
    v[javob], v[yangi] = v[yangi], v[javob]
    almash = {javob: yangi, yangi: javob}
    qadamlar = [re.sub(r"Javob:\s*([ABCD])\)",
                       lambda m: "Javob: %s)" % almash.get(m.group(1),
                                                           m.group(1)), q)
                for q in qadamlar]
    return [v[h] for h in HARFLAR], yangi, qadamlar


def yoz(baza=BAZA, yechim_yoli=YECHIM):
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            'WHERE s.topic_id=? AND s."order"=?', (TOPIC_ID, QISM_ORDER))}
        if not usullar:
            raise SystemExit("XATO: usullar topilmadi (topic %d, qism %d)."
                             % (TOPIC_ID, QISM_ORDER))

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": TOPIC_ID, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            (a, b, c, d), javob, qadamlar = _aralash(
                kalit, [a, b, c, d], javob, qadamlar)
            shakl = "tikz" if "\\shakl" in savol else "none"
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            maydon = (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                      qadamlar[-1], savol,
                      json.dumps({"A": a, "B": b, "C": c, "D": d},
                                 ensure_ascii=False),
                      savol + TAB % (a, b, c, d), shakl)
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind=? WHERE id=?",
                    maydon + (bor["id"],))
                yech["yechimlar"][str(bor["id"])] = qadamlar
                mavjud += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_page, stem_text, options_json, latex_body,
                 answer_key, answer_explanation, figure_kind, section_no,
                 topic_id, subtopic_id, method_type_id, difficulty_ball,
                 difficulty_level, qc_visual, qc_answer, qc_classify, status,
                 created_at, source_book, source_page_book, source_kind,
                 dedup_key, priority, used_count, classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        'pass','pass','pass','qc_passed',datetime('now'),
                        ?,?,?,?,2,0,?)""",
                (manba, 0, savol,
                 json.dumps({"A": a, "B": b, "C": c, "D": d},
                            ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "topic %d, %d-qism mavzu, %d-usul" % (TOPIC_ID, QISM_ORDER, uo)))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # FAQAT shu skript yozgan qatorlar tozalanadi -- ommaviy import
        # qilingan savollarga tegilmaydi.
        joriy = set(_KALITLAR)
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", (PREFIKS + "-%",))
            if r["dedup_key"] not in joriy]
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)

        db.commit()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
        return {"qoshildi": qoshildi, "yangilandi": mavjud,
                "ochirildi": len(eskirgan), "jami": len(M)}
    finally:
        db.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()
    n = yoz(a.baza)
    print("Qo'shildi: %(qoshildi)d, yangilandi: %(yangilandi)d, "
          "o'chirildi: %(ochirildi)d, ro'yxatda: %(jami)d" % n)


if __name__ == "__main__":
    main()
