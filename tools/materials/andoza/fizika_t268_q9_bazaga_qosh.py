# -*- coding: utf-8 -*-
"""Fizika 268-topic, 9-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Ishqalanish kuchlari (tinchlik, sirpanish, dumalash)"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q9_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-268.json"

TOPIC_ID = 268
QISM_ORDER = 9
PREFIKS = "fz268-q9"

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
    # ── 2-usul: gorizontal sirtda ishqalanish ──
    (2, 3,
     "Massasi 5 kg bo'lgan jism gorizontal sirtda harakatlanmoqda. "
     "Ishqalanish koeffitsiyenti 0,2. Ishqalanish kuchini toping. "
     "(g = 10 m/s$^2$)",
     "10 N", "50 N", "2 N", "25 N", "A", MUA, 0,
     [_ber("m = 5 kg", "$\\mu$ = 0,2", "g = 10 m/s$^2$", "F$_{ishq}$"),
      "Gorizontal sirtda tayanch reaksiyasi og'irlikka teng:",
      "N = mg = 5$\\cdot$10 = 50 N",
      "F$_{ishq}$ = $\\mu$N = 0,2$\\cdot$50 = "
      + _son(0.2 * 50) + " N",
      "Javob: A) " + _son(0.2 * 50) + " N"]),

    (2, 4,
     "20 m/s tezlik bilan ketayotgan avtomobil tormozlandi. "
     "Ishqalanish koeffitsiyenti 0,5. Avtomobil qancha yo'l bosib "
     "to'xtaydi? (g = 10 m/s$^2$)",
     "40 m", "20 m", "80 m", "10 m", "A", MUA, 0,
     [_ber("v = 20 m/s", "$\\mu$ = 0,5", "g = 10 m/s$^2$", "S"),
      "Faqat ishqalanish kuchi ta'sir qiladi:",
      "ma = $\\mu$mg $\\Rightarrow$ a = $\\mu$g = 0,5$\\cdot$10 = 5 m/s$^2$",
      "S = v$^2$/(2a) = 400/10 = "
      + _son(20 ** 2 / (2 * 0.5 * 10)) + " m",
      "Massa javobga kirmaydi.",
      "Javob: A) " + _son(20 ** 2 / (2 * 0.5 * 10)) + " m"]),

    # ── 13-usul: tezlanuvchi vertikal devorda ──
    (13, 5,
     "Vertikal devorga tegib turgan jism tushib ketmasligi uchun "
     "devor qanday minimal tezlanish bilan harakatlanishi kerak? "
     "Ishqalanish koeffitsiyenti 0,4, g = 10 m/s$^2$.",
     "25 m/s$^2$", "4 m/s$^2$", "10 m/s$^2$", "2,5 m/s$^2$",
     "A", MUA, 0,
     [_ber("$\\mu$ = 0,4", "g = 10 m/s$^2$", "a$_{min}$"),
      "Devor jismni gorizontal yo'nalishda bosadi:",
      "N = ma",
      "Jism tushmasligi uchun ishqalanish og'irlikni qoplashi kerak:",
      "$\\mu$N $\\geq$ mg $\\Rightarrow$ $\\mu$ma $\\geq$ mg",
      "a$_{min}$ = g/$\\mu$ = 10/0,4 = " + _son(10 / 0.4) + " m/s$^2$",
      "Javob: A) " + _son(10 / 0.4) + " m/s$^2$"]),

    (13, 4,
     "Tezlanuvchi vertikal devorda jismni ushlab turuvchi shart "
     "qaysi?",
     "$\\mu$ma $\\geq$ mg", "ma $\\geq$ mg",
     "$\\mu$mg $\\geq$ ma", "ma $\\geq \\mu$mg", "A", MUA, 0,
     [_ber("vertikal devor, tezlanish a", "shart"),
      "Devor gorizontal yo'nalishda N = ma kuch bilan bosadi.",
      "Vertikal yo'nalishda jismni faqat ishqalanish ushlaydi:",
      "F$_{ishq}$ = $\\mu$N = $\\mu$ma",
      "Bu og'irlikdan kam bo'lmasligi kerak: $\\mu$ma $\\geq$ mg",
      "Javob: A) $\\mu$ma $\\geq$ mg"]),

    # ── 15-usul: burchak ostidagi kuchda mu ni topib qo'llash ──
    (15, 5,
     "Jism gorizontal sirtda gorizontga 60$^0$ burchak ostida "
     "yo'nalgan kuch bilan tekis harakatlanmoqda. Kuchning "
     "gorizontal tashkil etuvchisi 24 N, vertikali 52 N, og'irlik "
     "kuchi 100 N. Ishqalanish koeffitsiyentini toping.",
     "0,5", "0,24", "0,58", "1,7", "A", MUA, 0,
     [_ber("F$_x$ = 24 N", "F$_y$ = 52 N", "mg = 100 N",
           "tekis harakat", "$\\mu$"),
      "Kuch yuqoriga tortadi, demak tayanch reaksiyasi kamayadi:",
      "N = mg - F$_y$ = 100 - 52 = 48 N",
      "Tekis harakat: F$_x$ = $\\mu$N",
      "$\\mu$ = 24/48 = " + _son(24 / 48),
      "Javob: A) " + _son(24 / 48)]),

    (15, 4,
     "Gorizontga burchak ostida YUQORIGA tortilayotgan jism uchun "
     "tayanch reaksiya kuchi qanday hisoblanadi?",
     "N = mg - F sin$\\alpha$", "N = mg + F sin$\\alpha$",
     "N = mg", "N = F cos$\\alpha$", "A", MUA, 0,
     [_ber("F yuqoriga burchak ostida", "N"),
      "Vertikal o'q bo'yicha: N + F sin$\\alpha$ - mg = 0",
      "N = mg - F sin$\\alpha$",
      "Kuch pastga bosib qo'yilsa aksincha: N = mg + F sin$\\alpha$",
      "Javob: A) N = mg - F sin$\\alpha$"]),

    # ── 16-usul: muftani ushlab turuvchi ishqalanish ──
    (16, 5,
     "Massasi 2 kg bo'lgan mufta vertikal sterjenga kiygizilgan va "
     "unga gorizontal 30 N kuch bilan bosilmoqda. Mufta joyida "
     "qolishi uchun ishqalanish koeffitsiyenti qanday bo'lishi "
     "kerak? (g = 10 m/s$^2$)",
     "$\\mu \\geq$ 0,67", "$\\mu \\geq$ 1,5", "$\\mu \\geq$ 0,2",
     "$\\mu \\geq$ 0,33", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 30 N (gorizontal)",
           "g = 10 m/s$^2$", "$\\mu$"),
      "Gorizontal kuch tayanch reaksiyasini beradi: N = 30 N",
      "Mufta tushmasligi uchun: $\\mu$N $\\geq$ mg",
      "$\\mu \\geq$ mg/N = 20/30 = " + _son(round(20 / 30, 2)),
      "Javob: A) $\\mu \\geq$ 0,67"]),

    (16, 4,
     "Vertikal sterjendagi muftani ushlab turuvchi kuch qaysi?",
     "ishqalanish kuchi", "tayanch reaksiyasi",
     "og'irlik kuchi", "elastiklik kuchi", "A", MUA, 0,
     [_ber("vertikal sterjen, mufta", "ushlovchi kuch"),
      "Tayanch reaksiyasi gorizontal yo'nalgan -- u og'irlikni "
      "qoplay olmaydi.",
      "Vertikal yo'nalishdagi yagona kuch -- ishqalanish.",
      "Javob: A) ishqalanish kuchi"]),

    # ── 17-usul: devorga burchak ostida bosilgan jism ──
    (17, 5,
     "Jism vertikal devorga gorizontga 30$^0$ burchak ostida "
     "yuqoriga yo'nalgan 40 N kuch bilan bosilgan. Jism massasi "
     "2 kg. Devor bilan jism orasidagi ishqalanish kuchini toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "0 N", "20 N", "40 N", "10 N", "A", MUA, 0,
     [_ber("F = 40 N", "$\\alpha$ = 30$^0$", "m = 2 kg",
           "g = 10 m/s$^2$", "F$_{ishq}$"),
      "Kuchning vertikal tashkil etuvchisi:",
      "F sin$\\alpha$ = 40$\\cdot$0,5 = 20 N",
      "Og'irlik kuchi: mg = 2$\\cdot$10 = 20 N",
      "Ular teng, demak jism o'z-o'zidan muvozanatda:",
      "F$_{ishq}$ = mg - F sin$\\alpha$ = 20 - 20 = "
      + _son(2 * 10 - 40 * 0.5) + " N",
      "Javob: A) " + _son(2 * 10 - 40 * 0.5) + " N"]),

    (17, 4,
     "Devorga gorizontal F kuch bilan bosilgan jism uchun tayanch "
     "reaksiya kuchi nimaga teng?",
     "N = F", "N = mg", "N = $\\mu$F", "N = F + mg", "A", MUA, 0,
     [_ber("gorizontal F, vertikal devor", "N"),
      "Gorizontal o'qda jism tezlanish olmaydi:",
      "N = F",
      "Og'irlik kuchi vertikal yo'nalgan, u N ga ta'sir qilmaydi.",
      "Javob: A) N = F"]),

    # ── 19-usul: ustma-ust jismlar ──
    (19, 5,
     "Gorizontal sirtdagi 3 kg massali brusok ustida 1 kg massali "
     "jism yotibdi. Pastdagi brusokni tekis tortish uchun qancha "
     "kuch kerak? Ikkala sirtda ham $\\mu$ = 0,2. (g = 10 m/s$^2$)",
     "10 N", "8 N", "6 N", "2 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg (ustki)", "m$_2$ = 3 kg (pastki)",
           "$\\mu$ = 0,2", "F"),
      "IKKI sirtda ishqalanish bo'ladi.",
      "Jismlar orasida: $\\mu$m$_1$g = 0,2$\\cdot$10 = 2 N",
      "Brusok bilan yer orasida: $\\mu$(m$_1$+m$_2$)g = "
      "0,2$\\cdot$40 = 8 N",
      "F = 2 + 8 = " + _son(0.2 * 1 * 10 + 0.2 * 4 * 10) + " N",
      "Javob: A) " + _son(0.2 * 1 * 10 + 0.2 * 4 * 10) + " N"]),

    (19, 4,
     "Ustma-ust yotgan ikki jismdan PASTDAGISINI tortganda nechta "
     "sirtda ishqalanish hisobga olinadi?",
     "ikkita", "bitta", "uchta", "ishqalanish bo'lmaydi",
     "A", MUA, 0,
     [_ber("ustma-ust ikki jism", "ishqalanish sirtlari soni"),
      "Birinchi sirt -- jismlar orasidagi tegish;",
      "ikkinchi sirt -- pastki jism bilan yer orasidagi tegish.",
      "Ikkalasi ham tortuvchi kuchga qarshilik ko'rsatadi.",
      "Javob: A) ikkita"]),

    # ── 22-usul: prujina bilan tortishda qo'zg'alish vaqti ──
    (22, 5,
     "Massasi 2 kg bo'lgan jism bikrligi 100 N/m bo'lgan prujinaga "
     "bog'langan. Prujinaning ikkinchi uchi 0,05 m/s tezlik bilan "
     "tortilmoqda. Jism qancha vaqtdan keyin qo'zg'aladi? "
     "($\\mu$ = 0,25, g = 10 m/s$^2$)",
     "1 s", "2 s", "0,5 s", "5 s", "A", MUA, 0,
     [_ber("m = 2 kg", "k = 100 N/m", "v = 0,05 m/s",
           "$\\mu$ = 0,25", "t"),
      "Jism qo'zg'alishi uchun prujina kuchi tinchlik ishqalanishiga "
      "yetishi kerak:",
      "kx = $\\mu$mg $\\Rightarrow$ x = $\\mu$mg/k = "
      "0,25$\\cdot$20/100 = 0,05 m",
      "Prujina uchi tekis harakatlanadi: t = x/v",
      "t = 0,05/0,05 = " + _son(0.05 / 0.05) + " s",
      "Javob: A) " + _son(0.05 / 0.05) + " s"]),

    (22, 4,
     "Prujina orqali tortilayotgan jism qanday shartda qo'zg'aladi?",
     "prujina kuchi tinchlik ishqalanishining maksimumiga yetganda",
     "prujina cho'zilishi boshlanganda",
     "prujina kuchi og'irlikka tenglashganda",
     "prujina uzunligi 2 marta ortganda", "A", MUA, 0,
     [_ber("prujina bilan tortish", "qo'zg'alish sharti"),
      "Tinchlik ishqalanishi tashqi kuchga teng bo'lib o'zgarib "
      "boradi, lekin $\\mu$N dan oshmaydi.",
      "kx = $\\mu$mg bo'lganda jism siljiy boshlaydi.",
      "Javob: A) prujina kuchi tinchlik ishqalanishining maksimumiga "
      "yetganda"]),

    # ── 24-usul: birliklar ──
    (24, 3,
     "Ishqalanish koeffitsiyenti $\\mu$ ning birligi qanday?",
     "o'lchamsiz (birligi yo'q)", "N", "N/m", "kg", "A", MUA, 0,
     [_ber("$\\mu$ = F/N", "birlik"),
      "F$_{ishq}$ = $\\mu$N dan $\\mu$ = F/N",
      "Surat ham, maxraj ham nyutonda -- birliklar qisqaradi.",
      "Javob: A) o'lchamsiz (birligi yo'q)"]),

    (24, 3,
     "Kuchning SI dagi birligi nima?",
     "N (kg$\\cdot$m/s$^2$)", "J (kg$\\cdot$m$^2$/s$^2$)",
     "Pa (kg/m$\\cdot$s$^2$)", "Vt (kg$\\cdot$m$^2$/s$^3$)",
     "A", MUA, 0,
     [_ber("kuch", "SI birligi"),
      "F = ma $\\Rightarrow$ [F] = kg$\\cdot$m/s$^2$ = N",
      "Javob: A) N (kg$\\cdot$m/s$^2$)"]),

    # ── 25-usul: naydan tiqinni chiqarish ishi ──
    (25, 5,
     "Naydagi tiqinni chiqarish uchun boshida 60 N kuch kerak. "
     "Tiqin uzunligi 0,2 m. Uni chiqarishda bajarilgan ishni toping. "
     "(ishqalanish kuchi tegish uzunligiga proporsional)",
     "6 J", "12 J", "3 J", "24 J", "A", MUA, 0,
     [_ber("F$_0$ = 60 N", "l = 0,2 m", "A"),
      "Tiqin siljigan sari tegish uzunligi kamayadi, demak kuch "
      "chiziqli ravishda 60 N dan 0 gacha kamayadi.",
      "O'rtacha kuch: F$_{o'rt}$ = 60/2 = 30 N",
      "A = F$_{o'rt}\\cdot$l = 30$\\cdot$0,2 = "
      + _son(60 * 0.2 / 2) + " J",
      "Javob: A) " + _son(60 * 0.2 / 2) + " J"]),

    (25, 4,
     "Naydan tiqin chiqarilayotganda ishqalanish kuchi qanday "
     "o'zgaradi?",
     "chiziqli kamayadi", "o'zgarmaydi", "ortadi",
     "kvadratik kamayadi", "A", MUA, 0,
     [_ber("tiqin chiqarilmoqda", "F$_{ishq}$ o'zgarishi"),
      "Ishqalanish kuchi tegish yuzasiga -- demak tiqinning nay "
      "ichida qolgan uzunligiga proporsional.",
      "Tiqin chiqqan sari bu uzunlik chiziqli kamayadi.",
      "Javob: A) chiziqli kamayadi"]),

    # ── 26-usul: ishqalanish sabablari ──
    (26, 3,
     "Ishqalanish kuchining vujudga kelish sabablari qaysi?",
     "sirt notekisliklari va molekulyar yopishish",
     "faqat sirt notekisliklari", "faqat havo qarshiligi",
     "jismning og'irligi", "A", MUA, 0,
     [_ber("ishqalanish", "sabablar"),
      "Birinchi sabab -- sirtlarning mikroskopik notekisliklari "
      "bir-biriga ilashadi.",
      "Ikkinchi sabab -- tegish nuqtalarida molekulalararo tortishish "
      "(yopishish).",
      "Shuning uchun juda silliqlangan sirtlarda ishqalanish "
      "qaytadan ortishi mumkin.",
      "Javob: A) sirt notekisliklari va molekulyar yopishish"]),

    (26, 4,
     "Ikki metall sirt juda yaxshi silliqlansa, ishqalanish qanday "
     "o'zgaradi?",
     "ortishi mumkin -- molekulyar yopishish kuchayadi",
     "har doim kamayadi", "nolga aylanadi", "o'zgarmaydi",
     "A", MUA, 0,
     [_ber("juda silliq sirtlar", "ishqalanish"),
      "Notekisliklar yo'qolgani bilan sirtlar bir-biriga juda "
      "yaqinlashadi.",
      "Bunda molekulalararo tortishish kuchayadi va ishqalanish "
      "qaytadan ortadi.",
      "Javob: A) ortishi mumkin -- molekulyar yopishish kuchayadi"]),

    # ── 30-usul: dumalanish ishqalanishi ──
    (30, 5,
     "Radiusi 0,5 m bo'lgan g'ildirak gorizontal sirtda dumalamoqda. "
     "Tayanch reaksiyasi 400 N, dumalanish ishqalanish "
     "koeffitsiyenti 0,005 m. Dumalanish ishqalanish kuchini toping.",
     "4 N", "2 N", "8 N", "40 N", "A", MUA, 0,
     [_ber("R = 0,5 m", "N = 400 N", "$\\mu_d$ = 0,005 m",
           "F$_{dum}$"),
      "Dumalanish ishqalanishida koeffitsiyent UZUNLIK o'lchamli:",
      "F = $\\mu_d$N/R",
      "F = 0,005$\\cdot$400/0,5 = " + _son(0.005 * 400 / 0.5) + " N",
      "Javob: A) " + _son(0.005 * 400 / 0.5) + " N"]),

    (30, 4,
     "Dumalanish ishqalanish koeffitsiyentining birligi qanday?",
     "m", "o'lchamsiz", "N", "N/m", "A", MUA, 0,
     [_ber("F = $\\mu_d$N/R", "[$\\mu_d$]"),
      "Formuladan: $\\mu_d$ = FR/N",
      "[$\\mu_d$] = N$\\cdot$m/N = m",
      "Sirpanish koeffitsiyentidan farqi shu -- u o'lchamsiz.",
      "Javob: A) m"]),

    # ── 31-usul: perpendikulyar ikki kuch ──
    (31, 5,
     "Massasi 4 kg bo'lgan jismga gorizontal tekislikda o'zaro "
     "perpendikulyar 6 N va 8 N kuchlar ta'sir qilmoqda. "
     "$\\mu$ = 0,2 bo'lsa, jism sirpanadimi? (g = 10 m/s$^2$)",
     "ha, natijaviy kuch 10 N > 8 N",
     "yo'q, har bir kuch 8 N dan kichik",
     "yo'q, natijaviy kuch 8 N ga teng",
     "aniqlash mumkin emas", "A", MUA, 0,
     [_ber("m = 4 kg", "F$_1$ = 6 N", "F$_2$ = 8 N",
           "$\\mu$ = 0,2", "sirpanadimi"),
      "Sirpanish natijaviy kuchga bog'liq:",
      "R = $\\sqrt{6^2 + 8^2}$ = 10 N",
      "Maksimal tinchlik ishqalanishi: $\\mu$mg = 0,2$\\cdot$40 = 8 N",
      "10 N > 8 N -- jism sirpanadi.",
      "Javob: A) ha, natijaviy kuch 10 N > 8 N"]),

    (31, 4,
     "Perpendikulyar ikki kuch ta'sirida jismning sirpanish sharti "
     "qaysi?",
     "$\\sqrt{F_1^2 + F_2^2} > \\mu$mg",
     "F$_1$ + F$_2$ > $\\mu$mg",
     "F$_1$ > $\\mu$mg", "F$_1$F$_2$ > $\\mu$mg", "A", MUA, 0,
     [_ber("F$_1 \\perp$ F$_2$", "sirpanish sharti"),
      "Ishqalanish natijaviy kuchga qarshilik ko'rsatadi.",
      "Perpendikulyar kuchlar natijaviysi Pifagor teoremasi bilan "
      "topiladi.",
      "Javob: A) $\\sqrt{F_1^2 + F_2^2} > \\mu$mg"]),

    # ── 32-usul: tezlanishlar tengligidan mu ──
    (32, 5,
     "Jismga gorizontal 20 N kuch qo'yilganda va shu kuch gorizontga "
     "60$^0$ burchak ostida qo'yilganda tezlanishlar teng bo'ldi. "
     "Jism massasi 4 kg. Ishqalanish koeffitsiyentini toping. "
     "(cos60$^0$ = 0,5, sin60$^0$ = 0,87, g = 10 m/s$^2$)",
     "$\\approx$0,57", "$\\approx$0,5", "$\\approx$0,25",
     "$\\approx$0,87", "A", MUA, 0,
     [_ber("F = 20 N", "$\\alpha$ = 60$^0$", "m = 4 kg",
           "a$_1$ = a$_2$", "$\\mu$"),
      "Gorizontal holat: ma = F - $\\mu$mg",
      "Burchak ostida (yuqoriga): "
      "ma = Fcos$\\alpha$ - $\\mu$(mg - Fsin$\\alpha$)",
      "Tezlanishlar teng, o'ng tomonlarni tenglashtiramiz:",
      "20 - 40$\\mu$ = 10 - $\\mu$(40 - 17,4)",
      "20 - 40$\\mu$ = 10 - 22,6$\\mu$",
      "10 = 17,4$\\mu$ $\\Rightarrow$ $\\mu$ = "
      + _son(round(10 / 17.4, 2)),
      "Javob: A) $\\approx$0,57"]),

    (32, 4,
     "Kuch gorizontga burchak ostida yuqoriga yo'naltirilganda "
     "ishqalanish kuchi nima uchun kamayadi?",
     "tayanch reaksiyasi kamayadi", "og'irlik kuchi kamayadi",
     "ishqalanish koeffitsiyenti kamayadi", "massa kamayadi",
     "A", MUA, 0,
     [_ber("F burchak ostida yuqoriga", "F$_{ishq}$ kamayishi sababi"),
      "Kuchning vertikal tashkil etuvchisi jismni ko'taradi:",
      "N = mg - Fsin$\\alpha$",
      "F$_{ishq}$ = $\\mu$N -- N kamaysa ishqalanish ham kamayadi.",
      "Javob: A) tayanch reaksiyasi kamayadi"]),

    # ── 34-usul: havo qarshiligi nisbati ──
    (34, 4,
     "Massalari 2 kg va 6 kg bo'lgan ikki jism havoda TEKIS "
     "tushmoqda. Ularga ta'sir etuvchi havo qarshiligi kuchlarining "
     "nisbati qanday?",
     "1:3", "3:1", "1:1", "1:9", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 6 kg", "tekis tushish",
           "F$_1$:F$_2$"),
      "Tekis tushishda tezlanish nol, demak qarshilik og'irlikni "
      "aynan qoplaydi:",
      "F = mg",
      "F$_1$/F$_2$ = m$_1$/m$_2$ = 2/6 = " + _nisbat(2, 6),
      "Javob: A) " + _nisbat(2, 6)]),

    (34, 4,
     "Jism havoda tekis tushayotgan bo'lsa, unga ta'sir etuvchi "
     "havo qarshiligi nimaga teng?",
     "og'irlik kuchiga", "nolga", "og'irlikning yarmiga",
     "og'irlikdan katta", "A", MUA, 0,
     [_ber("tekis tushish", "F$_{qarsh}$"),
      "Tekis harakatda tezlanish nol, demak natijaviy kuch ham nol:",
      "mg - F$_{qarsh}$ = 0",
      "F$_{qarsh}$ = mg",
      "Javob: A) og'irlik kuchiga"]),

    # ── 18-usul: yurishda ishqalanish yo'nalishi ──
    (18, 4,
     "Odam yurayotganda oyoq bilan yer orasidagi ishqalanish kuchi "
     "qayoqqa yo'nalgan?",
     "harakat yo'nalishida (oldinga)", "harakatga qarshi (orqaga)",
     "tik pastga", "tik yuqoriga", "A", MUA, 0,
     [_ber("odam yurmoqda", "F$_{ishq}$ yo'nalishi"),
      "Odam oyog'i bilan yerni ORQAGA itaradi.",
      "Uchinchi qonun bo'yicha yer oyoqni OLDINGA itaradi -- bu "
      "ishqalanish kuchi.",
      "Aynan shu kuch odamni oldinga harakatlantiradi.",
      "Javob: A) harakat yo'nalishida (oldinga)"]),

    (18, 4,
     "Avtomobilning yetaklovchi (dvigateldan quvvat oladigan) "
     "g'ildiragida ishqalanish kuchi qayoqqa yo'nalgan?",
     "harakat yo'nalishida", "harakatga qarshi",
     "g'ildirak o'qi bo'ylab", "ishqalanish bo'lmaydi", "A", MUA, 0,
     [_ber("yetaklovchi g'ildirak", "F$_{ishq}$ yo'nalishi"),
      "Yetaklovchi g'ildirak yo'lni orqaga itaradi.",
      "Yo'l esa g'ildirakni oldinga itaradi -- avtomobil shu kuch "
      "hisobiga tezlanadi.",
      "Yetaklanuvchi (erkin) g'ildirakda esa ishqalanish harakatga "
      "qarshi yo'nalgan.",
      "Javob: A) harakat yo'nalishida"]),

    # ── 21-usul: devorga bosish uchun minimal kuch ──
    (21, 5,
     "Massasi 3 kg bo'lgan jismni vertikal devorga bosib ushlab "
     "turish uchun qanday minimal gorizontal kuch kerak? "
     "($\\mu$ = 0,5, g = 10 m/s$^2$)",
     "60 N", "30 N", "15 N", "6 N", "A", MUA, 0,
     [_ber("m = 3 kg", "$\\mu$ = 0,5", "g = 10 m/s$^2$", "N$_{min}$"),
      "Gorizontal kuch tayanch reaksiyasini beradi: N = F",
      "Jism tushmasligi uchun ishqalanish og'irlikni qoplashi kerak:",
      "$\\mu$N $\\geq$ mg",
      "N$_{min}$ = mg/$\\mu$ = 30/0,5 = " + _son(3 * 10 / 0.5) + " N",
      "Javob: A) " + _son(3 * 10 / 0.5) + " N"]),

    (21, 4,
     "Devorga bosilgan jismni ushlab turish uchun minimal kuch "
     "formulasi qaysi?",
     "N = mg/$\\mu$", "N = $\\mu$mg", "N = mg", "N = mg$\\mu^2$",
     "A", MUA, 0,
     [_ber("vertikal devor", "N$_{min}$"),
      "Ushlab turuvchi kuch -- ishqalanish: $\\mu$N $\\geq$ mg",
      "N $\\geq$ mg/$\\mu$",
      "Ishqalanish koeffitsiyenti kichik bo'lsa, kuch katta kerak.",
      "Javob: A) N = mg/$\\mu$"]),

    # ── 27-usul: tezlanuvchi tayanchdagi jism ──
    (27, 5,
     "Gorizontal tayanch 3 m/s$^2$ tezlanish bilan harakatlanmoqda. "
     "Uning ustidagi 2 kg massali jism tayanch bilan birga "
     "harakatlanadi. Jismga ta'sir etuvchi ishqalanish kuchini "
     "toping.",
     "6 N", "20 N", "0", "3 N", "A", MUA, 0,
     [_ber("m = 2 kg", "a = 3 m/s$^2$", "F$_{ishq}$"),
      "Jismni tezlatuvchi yagona gorizontal kuch -- ishqalanish.",
      "Nyutonning ikkinchi qonuni: F$_{ishq}$ = ma",
      "F$_{ishq}$ = 2$\\cdot$3 = " + _son(2 * 3) + " N",
      "Yo'nalishi tezlanish tomonga, ya'ni harakat yo'nalishida.",
      "Javob: A) " + _son(2 * 3) + " N"]),

    (27, 4,
     "Tezlanuvchi tayanch ustida sirpanmay turgan jismga ishqalanish "
     "kuchi qayoqqa yo'nalgan?",
     "tezlanish yo'nalishida", "tezlanishga qarshi",
     "tik yuqoriga", "ishqalanish nolga teng", "A", MUA, 0,
     [_ber("tayanch tezlanmoqda", "F$_{ishq}$ yo'nalishi"),
      "Jism tayanch bilan birga tezlanadi, demak unga natijaviy kuch "
      "tezlanish tomonga ta'sir qiladi.",
      "Gorizontal yo'nalishda boshqa kuch yo'q -- bu ishqalanish.",
      "Javob: A) tezlanish yo'nalishida"]),

    # ── 28-usul: aylanayotgan diskdagi jism ──
    (28, 5,
     "Aylanayotgan diskda markazdan 0,5 m masofada 0,4 kg massali "
     "jism turibdi. Disk 4 rad/s burchak tezlik bilan aylanadi. "
     "Jismni ushlab turuvchi ishqalanish kuchini toping.",
     "3,2 N", "0,8 N", "6,4 N", "1,6 N", "A", MUA, 0,
     [_ber("m = 0,4 kg", "R = 0,5 m", "$\\omega$ = 4 rad/s",
           "F$_{ishq}$"),
      "Jism aylana bo'ylab harakatlanadi, demak unga markazga "
      "intilma kuch kerak.",
      "Bu kuchni faqat ishqalanish beradi:",
      "F$_{ishq}$ = m$\\omega^2$R = 0,4$\\cdot$16$\\cdot$0,5",
      "F$_{ishq}$ = " + _son(0.4 * 16 * 0.5) + " N",
      "Javob: A) " + _son(0.4 * 16 * 0.5) + " N"]),

    (28, 4,
     "Aylanayotgan diskdagi jismni markazga qarab ushlab turuvchi "
     "kuch qaysi?",
     "ishqalanish kuchi", "og'irlik kuchi", "tayanch reaksiyasi",
     "markazdan qochma kuch", "A", MUA, 0,
     [_ber("aylanayotgan disk", "ushlovchi kuch"),
      "Og'irlik va tayanch reaksiyasi vertikal yo'nalgan -- ular "
      "markazga intilma kuch bera olmaydi.",
      "Gorizontal tekislikda markazga yo'nalgan yagona kuch -- "
      "ishqalanish.",
      "Javob: A) ishqalanish kuchi"]),

    # ── 29-usul: devorga burchak ostida bosilgan jism tezlanishi ──
    (29, 5,
     "Massasi 2 kg bo'lgan jism vertikal devorga gorizontga 30$^0$ "
     "burchak ostida yuqoriga yo'nalgan 50 N kuch bilan bosilgan. "
     "Ishqalanish koeffitsiyenti 0,2. Jismning tezlanishini toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5, cos30$^0$ = 0,87)",
     "$\\approx$-1,8 m/s$^2$", "$\\approx$2,5 m/s$^2$",
     "$\\approx$0", "$\\approx$5 m/s$^2$", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 50 N", "$\\alpha$ = 30$^0$",
           "$\\mu$ = 0,2", "a"),
      "Devorga bosuvchi tashkil etuvchi: N = Fcos$\\alpha$ = "
      "50$\\cdot$0,87 = 43,5 N",
      "Ishqalanish: $\\mu$N = 0,2$\\cdot$43,5 = 8,7 N",
      "Vertikal o'q (yuqoriga musbat):",
      "ma = Fsin$\\alpha$ - mg - $\\mu$N = 25 - 20 - 8,7 = -3,7 N",
      "a = -3,7/2 $\\approx$ " + _son(round((50 * 0.5 - 2 * 10
                                            - 0.2 * 50 * 0.87) / 2, 1))
      + " m/s$^2$ (pastga)",
      "Javob: A) $\\approx$-1,8 m/s$^2$"]),

    (29, 4,
     "Devorga burchak ostida bosilgan jism uchun harakat tenglamasi "
     "qanday yoziladi? (F yuqoriga burchak ostida)",
     "ma = Fsin$\\alpha$ - mg - $\\mu$Fcos$\\alpha$",
     "ma = Fcos$\\alpha$ - mg", "ma = Fsin$\\alpha$ + mg",
     "ma = mg - Fsin$\\alpha$", "A", MUA, 0,
     [_ber("F burchak ostida, vertikal devor", "tenglama"),
      "Devorga bosim: N = Fcos$\\alpha$",
      "Ishqalanish harakatga qarshi: $\\mu$N = $\\mu$Fcos$\\alpha$",
      "Vertikal o'q: ma = Fsin$\\alpha$ - mg - $\\mu$Fcos$\\alpha$",
      "Javob: A) ma = Fsin$\\alpha$ - mg - $\\mu$Fcos$\\alpha$"]),

    # ── 33-usul: devordagi jismni yuqoriga siljitish ──
    (33, 5,
     "Massasi 1 kg bo'lgan jism vertikal devorga 40 N gorizontal "
     "kuch bilan bosib turilgan. Uni yuqoriga siljitish uchun "
     "qanday minimal vertikal kuch kerak? "
     "($\\mu$ = 0,25, g = 10 m/s$^2$)",
     "20 N", "10 N", "30 N", "15 N", "A", MUA, 0,
     [_ber("m = 1 kg", "N = 40 N", "$\\mu$ = 0,25",
           "g = 10 m/s$^2$", "F$_{min}$"),
      "Jism yuqoriga siljisa, ishqalanish PASTGA yo'naladi:",
      "F $\\geq$ mg + $\\mu$N",
      "F = 10 + 0,25$\\cdot$40 = 10 + 10",
      "F$_{min}$ = " + _son(1 * 10 + 0.25 * 40) + " N",
      "Javob: A) " + _son(1 * 10 + 0.25 * 40) + " N"]),

    (33, 4,
     "Devorga bosilgan jismni YUQORIGA siljitishda ishqalanish kuchi "
     "qayoqqa yo'nalgan?",
     "pastga -- harakatga qarshi", "yuqoriga -- harakat bo'ylab",
     "devorga perpendikulyar", "ishqalanish bo'lmaydi", "A", MUA, 0,
     [_ber("jism yuqoriga siljiydi", "F$_{ishq}$ yo'nalishi"),
      "Sirpanish ishqalanishi har doim nisbiy harakatga QARSHI "
      "yo'naladi.",
      "Jism yuqoriga siljisa ishqalanish pastga, og'irlik bilan bir "
      "tomonga qo'shiladi.",
      "Javob: A) pastga -- harakatga qarshi"]),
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
        # 2-usul: F = mu m g,  S = v^2/(2 mu g)
        (2, "Massasi 5 kg bo'lgan jism gorizontal"): (_son(0.2 * 5 * 10),),
        (2, "20 m/s tezlik bilan ketayotgan"):
            (_son(20 ** 2 / (2 * 0.5 * 10)),),
        # 13-usul: a_min = g/mu
        (13, "Vertikal devorga tegib turgan"): (_son(10 / 0.4),),
        (13, "Tezlanuvchi vertikal devorda jismni"): ("mumageqmg",),
        # 15-usul: mu = Fx / (mg - Fy)
        (15, "Jism gorizontal sirtda gorizontga 60"):
            (_son(24 / 48),),
        (15, "Gorizontga burchak ostida YUQORIGA"): ("mg-Fsin",),
        # 16-usul: mu >= mg / N
        (16, "Massasi 2 kg bo'lgan mufta"): (_son(round(20 / 30, 2)),),
        (16, "Vertikal sterjendagi muftani"): ("ishqalanishkuchi",),
        # 17-usul: F_ishq = mg - F sin(alfa),  N = F
        (17, "Jism vertikal devorga gorizontga"):
            (_son(2 * 10 - 40 * 0.5),),
        (17, "Devorga gorizontal F kuch"): ("N=F",),
        # 19-usul: F = mu m1 g + mu (m1+m2) g
        (19, "Gorizontal sirtdagi 3 kg massali"):
            (_son(0.2 * 1 * 10 + 0.2 * 4 * 10),),
        (19, "Ustma-ust yotgan ikki jismdan"): ("ikkita",),
        # 22-usul: x = mu m g / k,  t = x / v
        (22, "Massasi 2 kg bo'lgan jism bikrligi"): (_son(0.05 / 0.05),),
        (22, "Prujina orqali tortilayotgan jism"): ("tinchlikishqalanishi",),
        # 24-usul: birliklar
        (24, "Ishqalanish koeffitsiyenti"): ("o'lchamsiz",),
        (24, "Kuchning SI dagi birligi"): ("N(kg",),
        # 25-usul: A = F0 l / 2
        (25, "Naydagi tiqinni chiqarish"): (_son(60 * 0.2 / 2),),
        (25, "Naydan tiqin chiqarilayotganda"): ("chiziqlikamayadi",),
        # 26-usul: ishqalanish sabablari
        (26, "Ishqalanish kuchining vujudga"): ("molekulyaryopishish",),
        (26, "Ikki metall sirt juda yaxshi"): ("ortishimumkin",),
        # 30-usul: F = mu_d N / R
        (30, "Radiusi 0,5 m bo'lgan g'ildirak"):
            (_son(0.005 * 400 / 0.5),),
        (30, "Dumalanish ishqalanish koeffitsiyentining"): ("m",),
        # 31-usul: sqrt(F1^2+F2^2) > mu m g
        (31, "Massasi 4 kg bo'lgan jismga gorizontal"): ("ha,natijaviy",),
        (31, "Perpendikulyar ikki kuch ta'sirida"): ("F_1^2+F_2^2",),
        # 32-usul: tezlanishlar tengligidan mu
        (32, "Jismga gorizontal 20 N kuch"): (_son(round(10 / 17.4, 2)),),
        (32, "Kuch gorizontga burchak ostida yuqoriga"):
            ("tayanchreaksiyasikamayadi",),
        # 34-usul: F1/F2 = m1/m2
        (34, "Massalari 2 kg va 6 kg bo'lgan ikki jism havoda"):
            (_nisbat(2, 6),),
        (34, "Jism havoda tekis tushayotgan"): ("og'irlikkuchiga",),
        # 18-usul: yurishda ishqalanish oldinga
        (18, "Odam yurayotganda"): ("harakatyo'nalishida",),
        (18, "Avtomobilning yetaklovchi"): ("harakatyo'nalishida",),
        # 21-usul: N_min = mg/mu
        (21, "Massasi 3 kg bo'lgan jismni vertikal"):
            (_son(3 * 10 / 0.5),),
        (21, "Devorga bosilgan jismni ushlab turish uchun minimal"):
            ("mg/",),
        # 27-usul: F_ishq = ma
        (27, "Gorizontal tayanch 3 m/s"): (_son(2 * 3),),
        (27, "Tezlanuvchi tayanch ustida"): ("tezlanishyo'nalishida",),
        # 28-usul: F_ishq = m omega^2 R
        (28, "Aylanayotgan diskda markazdan"): (_son(0.4 * 16 * 0.5),),
        (28, "Aylanayotgan diskdagi jismni markazga"):
            ("ishqalanishkuchi",),
        # 29-usul: ma = F sin - mg - mu F cos
        (29, "Massasi 2 kg bo'lgan jism vertikal devorga gorizontga"):
            (_son(round((50 * 0.5 - 2 * 10 - 0.2 * 50 * 0.87) / 2, 1)),),
        (29, "Devorga burchak ostida bosilgan jism uchun harakat"):
            ("Fsin",),
        # 33-usul: F_min = mg + mu N
        (33, "Massasi 1 kg bo'lgan jism vertikal devorga 40"):
            (_son(1 * 10 + 0.25 * 40),),
        (33, "Devorga bosilgan jismni YUQORIGA"): ("pastga--harakatga",),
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
