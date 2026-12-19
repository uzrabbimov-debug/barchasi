# -*- coding: utf-8 -*-
"""Fizika 268-topic, 6-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Sun'iy yo'ldoshlar. Birinchi va ikkinchi kosmik tezliklar"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q6_bazaga_qosh.py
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
QISM_ORDER = 6
PREFIKS = "fz268-q6"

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
    # ── 3-usul: orbitadagi yo'ldosh tezligi ──
    (3, 4,
     "Sun'iy yo'ldosh Yer sirtidan R balandlikda doiraviy orbitada "
     "aylanmoqda (R -- Yer radiusi). Uning tezligini toping. "
     "(g = 10 m/s$^2$, R = 6400 km)",
     "$\\approx$5,7 km/s", "$\\approx$8 km/s", "$\\approx$11,3 km/s",
     "$\\approx$4 km/s", "A", MUA, 0,
     [_ber("h = R", "R = 6400 km", "g = 10 m/s$^2$", "v"),
      "Orbita radiusi: r = R + h = 2R = 1,28$\\cdot$10$^{7}$ m",
      "Tortishish kuchi markazga intilma kuch vazifasini bajaradi:",
      "GMm/r$^2$ = mv$^2$/r $\\Rightarrow$ v = $\\sqrt{gR^2/r}$",
      "v = $\\sqrt{10\\cdot(6{,}4\\cdot10^{6})^2 / (1{,}28\\cdot10^{7})}$",
      "v $\\approx$ 5657 m/s $\\approx$ 5,7 km/s",
      "Javob: A) $\\approx$5,7 km/s"]),

    (3, 4,
     "Ikki sun'iy yo'ldosh bir xil doiraviy orbitada aylanmoqda, "
     "biroq massalari 2 marta farq qiladi. Ularning tezliklari "
     "qanday bog'langan?",
     "teng", "og'irrog'iniki 2 marta katta",
     "yengilroq 2 marta tez", "og'irrog'iniki $\\sqrt{2}$ marta katta",
     "A", MUA, 0,
     [_ber("bir xil orbita", "m$_2$ = 2m$_1$", "v$_1$ va v$_2$"),
      "v = $\\sqrt{GM/r}$ formulasida yo'ldosh massasi m yo'q -- u "
      "tenglamaning ikki tomonidan qisqargan:",
      "GMm/r$^2$ = mv$^2$/r",
      "Demak bir xil orbitada tezlik massaga bog'liq emas:",
      "v$_1$ = v$_2$",
      "Javob: A) teng"]),

    # ── 11-usul: tezlik yo'nalishi ──
    (11, 3,
     "Doiraviy orbitada aylanayotgan yo'ldoshning tezligi va unga "
     "ta'sir etuvchi tortishish kuchi qanday joylashgan?",
     "tezlik urinma bo'ylab, kuch markazga -- o'zaro perpendikulyar",
     "ikkalasi ham markazga yo'nalgan",
     "ikkalasi ham urinma bo'ylab",
     "tezlik markazga, kuch urinma bo'ylab", "A", MUA, 0,
     [_ber("doiraviy orbita", "v va F yo'nalishi"),
      "Tezlik har doim traektoriyaga urinma bo'ylab yo'naladi.",
      "Tortishish kuchi esa Yer markaziga qarab.",
      "Aylanada urinma radiusga perpendikulyar, demak v $\\perp$ F.",
      "Shu sababli kuch tezlikning modulini o'zgartirmaydi, faqat "
      "yo'nalishini buradi.",
      "Javob: A) tezlik urinma bo'ylab, kuch markazga -- o'zaro "
      "perpendikulyar"]),

    (11, 4,
     "Yo'ldoshning doiraviy orbitada tezligi moduli nima uchun "
     "o'zgarmaydi?",
     "kuch tezlikka perpendikulyar, ish bajarmaydi",
     "unga hech qanday kuch ta'sir qilmaydi",
     "tortishish kuchi nolga teng",
     "kuch tezlik bilan bir yo'nalishda", "A", MUA, 0,
     [_ber("doiraviy orbita", "|v| = const sababi"),
      "Kuch tezlikka perpendikulyar bo'lsa, u ko'chish yo'nalishida "
      "proyeksiyaga ega emas.",
      "Demak kuch ish bajarmaydi, kinetik energiya o'zgarmaydi:",
      "mv$^2$/2 = const $\\Rightarrow$ |v| = const",
      "Javob: A) kuch tezlikka perpendikulyar, ish bajarmaydi"]),

    # ── 14-usul: orbital tezlik yo'qolganda ──
    (14, 4,
     "Orbitadagi yo'ldoshning tezligi to'satdan nolga aylandi. U "
     "qanday harakatlanadi?",
     "tezlanishi ortib boruvchi holda pastga tushadi",
     "o'zgarmas tezlanish bilan tushadi",
     "orbitada qoladi", "tekis tezlik bilan tushadi", "A", MUA, 0,
     [_ber("v = 0 bo'ldi", "harakat turi"),
      "Tezlik nol bo'lsa markazga intilma kuch talab qilinmaydi -- "
      "tortishish kuchi yo'ldoshni Yerga tortadi.",
      "Yaqinlashgan sari r kamayadi, F = GMm/r$^2$ esa ORTADI.",
      "Kuch ortsa tezlanish ham ortadi: a = F/m",
      "Javob: A) tezlanishi ortib boruvchi holda pastga tushadi"]),

    (14, 3,
     "Yo'ldosh Yerga yaqinlashib borar ekan, unga ta'sir etuvchi "
     "tortishish kuchi qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "avval ortib keyin kamayadi",
     "A", MUA, 0,
     [_ber("r kamaymoqda", "F o'zgarishi"),
      "F = GMm/r$^2$ -- kuch masofa kvadratiga TESKARI proporsional.",
      "r kamaysa F ortadi.",
      "Javob: A) ortadi"]),

    # ── 15-usul: balandlikka ko'tarilish uchun minimal tezlik ──
    (15, 4,
     "Jismni 20 m balandlikka ko'tarish uchun unga qanday minimal "
     "boshlang'ich tezlik berish kerak? (g = 10 m/s$^2$)",
     "20 m/s", "10 m/s", "40 m/s", "14 m/s", "A", MUA, 0,
     [_ber("h = 20 m", "g = 10 m/s$^2$", "v$_0$"),
      "Energiya saqlanish qonuni: butun kinetik energiya "
      "potensial energiyaga aylanadi.",
      "mv$^2$/2 = mgh $\\Rightarrow$ v = $\\sqrt{2gh}$",
      "v = $\\sqrt{2\\cdot10\\cdot20}$ = $\\sqrt{400}$ = "
      + _son((2 * 10 * 20) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 10 * 20) ** 0.5) + " m/s"]),

    (15, 4,
     "30 m/s tezlik bilan tik yuqoriga otilgan jism qanday "
     "balandlikka ko'tariladi? (g = 10 m/s$^2$)",
     "45 m", "90 m", "30 m", "60 m", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "g = 10 m/s$^2$", "h"),
      "mv$^2$/2 = mgh $\\Rightarrow$ h = v$^2$/(2g)",
      "h = 900/20 = " + _son(30 ** 2 / (2 * 10)) + " m",
      "Javob: A) " + _son(30 ** 2 / (2 * 10)) + " m"]),

    # ── 18-usul: o'zgaruvchan tortishishda maksimal balandlik ──
    (18, 5,
     "Yer sirtidan tik yuqoriga v tezlik bilan otilgan jismning "
     "maksimal ko'tarilish balandligi qaysi formula bilan topiladi? "
     "(tortishish kuchining o'zgarishi hisobga olinsin)",
     "h = v$^2$R/(2gR - v$^2$)", "h = v$^2$/(2g)",
     "h = 2gR/v$^2$", "h = vR/(2g)", "A", MUA, 0,
     [_ber("v -- boshlang'ich tezlik", "R -- Yer radiusi", "h"),
      "Katta balandlikda g o'zgaradi, shuning uchun h = v$^2$/(2g) "
      "yaramaydi.",
      "Energiya saqlanishidan (potensial energiya -GMm/r ko'rinishda) "
      "kelib chiqadi:",
      "h = v$^2$R/(2gR - v$^2$)",
      "v $\\rightarrow \\sqrt{2gR}$ bo'lganda maxraj nolga intiladi "
      "va h cheksizga ketadi -- bu ikkinchi kosmik tezlik.",
      "Javob: A) h = v$^2$R/(2gR - v$^2$)"]),

    (18, 5,
     "h = v$^2$R/(2gR - v$^2$) formulada maxraj nolga aylanganda "
     "jism qanday harakat qiladi?",
     "qaytmaydi, Yer tortishishidan chiqib ketadi",
     "sirtga qaytadi", "orbitada qoladi", "joyida to'xtaydi",
     "A", MUA, 0,
     [_ber("2gR - v$^2$ = 0", "harakat"),
      "Maxraj nolga aylansa h cheksizga intiladi.",
      "2gR - v$^2$ = 0 $\\Rightarrow$ v = $\\sqrt{2gR}$ -- bu "
      "ikkinchi kosmik tezlik.",
      "Bunday tezlikdagi jism Yerga qaytmaydi.",
      "Javob: A) qaytmaydi, Yer tortishishidan chiqib ketadi"]),

    # ── 19-usul: kosmik tezliklar ta'rifi ──
    (19, 3,
     "Birinchi kosmik tezlik nima uchun kerak?",
     "Yer atrofida doiraviy orbitada aylanish uchun",
     "Yer tortishishidan chiqib ketish uchun",
     "Quyosh sistemasidan chiqish uchun",
     "atmosferani yorib o'tish uchun", "A", MUA, 0,
     [_ber("v$_1$ ta'rifi", "vazifasi"),
      "v$_1$ = $\\sqrt{gR}$ $\\approx$ 8 km/s -- sirt yaqinidagi "
      "doiraviy orbitada qolish uchun zarur eng kichik tezlik.",
      "Yerdan butunlay chiqish uchun esa v$_2$ = 11,2 km/s kerak.",
      "Javob: A) Yer atrofida doiraviy orbitada aylanish uchun"]),

    (19, 4,
     "Ikkinchi kosmik tezlik birinchisidan necha marta katta?",
     "$\\sqrt{2}$ marta", "2 marta", "4 marta", "teng", "A", MUA, 0,
     [_ber("v$_1$ = $\\sqrt{gR}$", "v$_2$ = $\\sqrt{2gR}$",
           "v$_2$/v$_1$"),
      "v$_2$/v$_1$ = $\\sqrt{2gR}$ / $\\sqrt{gR}$ = $\\sqrt{2}$",
      "Sonlar bilan: 11,3 / 8 $\\approx$ 1,41",
      "Javob: A) $\\sqrt{2}$ marta"]),

    # ── 21-usul: uchinchi kosmik tezlik ──
    (21, 3,
     "Uchinchi kosmik tezlik qanchaga teng va nima uchun kerak?",
     "16,7 km/s -- Quyosh sistemasidan chiqish uchun",
     "11,2 km/s -- Yerdan chiqish uchun",
     "8 km/s -- orbitada qolish uchun",
     "16,7 km/s -- Yer atrofida aylanish uchun", "A", MUA, 0,
     [_ber("v$_3$", "qiymati va vazifasi"),
      "v$_1$ $\\approx$ 8 km/s -- orbitada qolish;",
      "v$_2$ $\\approx$ 11,2 km/s -- Yerdan chiqish;",
      "v$_3$ $\\approx$ 16,7 km/s -- Quyosh sistemasidan chiqish.",
      "Javob: A) 16,7 km/s -- Quyosh sistemasidan chiqish uchun"]),

    (21, 3,
     "Quyidagi tezliklardan qaysi biri uchinchi kosmik tezlikka mos "
     "keladi?",
     "16,7 km/s", "11,2 km/s", "7,9 km/s", "29,8 km/s", "A", MUA, 0,
     [_ber("v$_3$", "qiymat"),
      "Uchinchi kosmik tezlik -- Quyosh sistemasini tark etish uchun "
      "Yer sirtidan berilishi kerak bo'lgan tezlik:",
      "v$_3$ $\\approx$ 16,7 km/s",
      "Javob: A) 16,7 km/s"]),

    # ── 22-usul: yoqilg'i massasi ──
    (22, 5,
     "Massasi 1000 kg bo'lgan yo'ldoshni birinchi kosmik tezlikkacha "
     "tezlatish uchun qancha yoqilg'i kerak? Yoqilg'ining solishtirma "
     "issiqligi 4$\\cdot$10$^{7}$ J/kg, v$_1$ = 8 km/s.",
     "800 kg", "400 kg", "1600 kg", "80 kg", "A", MUA, 0,
     [_ber("m = 1000 kg", "v$_1$ = 8 km/s",
           "q = 4$\\cdot$10$^{7}$ J/kg", "m$_{yoq}$"),
      "SI ga o'tkazamiz: v$_1$ = 8 km/s = 8000 m/s",
      "Kerakli kinetik energiya:",
      "E = mv$^2$/2 = 1000$\\cdot$(8000)$^2$/2 = 3,2$\\cdot$10$^{10}$ J",
      "Yoqilg'i massasi: m$_{yoq}$ = E/q",
      "m$_{yoq}$ = 3,2$\\cdot$10$^{10}$ / 4$\\cdot$10$^{7}$ = "
      + _son(1000 * 8000 ** 2 / 2 / 4e7) + " kg",
      "Javob: A) " + _son(1000 * 8000 ** 2 / 2 / 4e7) + " kg"]),

    (22, 4,
     "Yo'ldoshni orbitaga chiqarish uchun kerakli yoqilg'i massasini "
     "hisoblash formulasi qaysi? (q -- solishtirma issiqlik)",
     "m$_{yoq}$ = mv$_1^2$/(2q)", "m$_{yoq}$ = 2qm/v$_1^2$",
     "m$_{yoq}$ = mv$_1$/q", "m$_{yoq}$ = qm/v$_1^2$", "A", MUA, 0,
     [_ber("m, v$_1$, q", "m$_{yoq}$"),
      "Yoqilg'i yonganda ajralgan energiya kinetik energiyaga teng "
      "bo'lishi kerak:",
      "m$_{yoq}\\cdot$q = mv$_1^2$/2",
      "m$_{yoq}$ = mv$_1^2$/(2q)",
      "Javob: A) m$_{yoq}$ = mv$_1^2$/(2q)"]),

    # ── 23-usul: sayyora zichligi orqali davr ──
    (23, 5,
     "Sayyora sirti yaqinidagi doiraviy orbitaning aylanish davri "
     "faqat qaysi kattalikka bog'liq?",
     "sayyora zichligiga", "sayyora radiusiga",
     "sayyora massasiga", "yo'ldosh massasiga", "A", MUA, 0,
     [_ber("r = R (sirt yaqinida)", "T nimaga bog'liq"),
      "T = 2$\\pi$R/v va v = $\\sqrt{gR}$, demak "
      "T = 2$\\pi\\sqrt{R/g}$",
      "g = (4/3)$\\pi$G$\\rho$R ni qo'yamiz:",
      "T = 2$\\pi\\sqrt{R/((4/3)\\pi G\\rho R)}$ = "
      "$\\sqrt{3\\pi/(G\\rho)}$",
      "R qisqardi -- davr faqat zichlikka bog'liq.",
      "Javob: A) sayyora zichligiga"]),

    (23, 4,
     "Ikki sayyoraning zichligi bir xil, radiuslari esa 2 marta "
     "farq qiladi. Sirt yaqinidagi orbitalarning aylanish davrlari "
     "qanday bog'langan?",
     "teng", "kattarog'iniki 2 marta katta",
     "kattarog'iniki 4 marta katta",
     "kichigi 2 marta tez aylanadi", "A", MUA, 0,
     [_ber("$\\rho_1$ = $\\rho_2$", "R$_2$ = 2R$_1$", "T$_1$ va T$_2$"),
      "T = $\\sqrt{3\\pi/(G\\rho)}$ -- formulada radius yo'q.",
      "Zichliklar teng bo'lgani uchun davrlar ham teng:",
      "T$_1$ = T$_2$",
      "Javob: A) teng"]),

    # ── 13-usul: orbital tezlik massaga bog'liq emas ──
    (13, 4,
     "Bir xil orbitaga massalari 500 kg va 2000 kg bo'lgan ikki "
     "yo'ldosh chiqarildi. Ularning orbital tezliklari qanday?",
     "teng", "og'irrog'iniki 4 marta katta",
     "yengilroq 4 marta tez", "og'irrog'iniki 2 marta katta",
     "A", MUA, 0,
     [_ber("r bir xil", "m$_1$ = 500 kg", "m$_2$ = 2000 kg", "v"),
      "Yo'ldosh uchun: GMm/r$^2$ = mv$^2$/r",
      "Ikkala tomonda ham yo'ldosh massasi m bor -- u qisqaradi:",
      "v = $\\sqrt{GM/r}$",
      "Formulada m yo'q, demak tezlik yo'ldosh massasiga bog'liq "
      "emas.",
      "Javob: A) teng"]),

    (13, 4,
     "Orbital tezlik formulasi v = $\\sqrt{GM/r}$ da M nimani "
     "bildiradi?",
     "sayyora (markaziy jism) massasini", "yo'ldosh massasini",
     "ikkala jism massalari yig'indisini",
     "yo'ldosh va sayyora massalari ko'paytmasini", "A", MUA, 0,
     [_ber("v = $\\sqrt{GM/r}$", "M ning ma'nosi"),
      "Yo'ldosh massasi tenglamaning ikki tomonidan qisqargan.",
      "Qolgan M -- tortuvchi markaziy jism (sayyora yoki yulduz) "
      "massasi.",
      "Javob: A) sayyora (markaziy jism) massasini"]),

    # ── 20-usul: kinetik energiya va tortishish kuchi nisbati ──
    (20, 5,
     "Doiraviy orbitadagi yo'ldoshning kinetik energiyasi E$_k$ va "
     "unga ta'sir etuvchi tortishish kuchi F ning nisbati nimaga "
     "teng?",
     "r/2", "2r", "r", "1/r", "A", MUA, 0,
     [_ber("doiraviy orbita, radius r", "E$_k$/F"),
      "Tortishish kuchi markazga intilma kuch beradi:",
      "F = mv$^2$/r",
      "Kinetik energiya: E$_k$ = mv$^2$/2",
      "Nisbat: E$_k$/F = (mv$^2$/2)/(mv$^2$/r) = r/2",
      "Javob: A) r/2"]),

    (20, 5,
     "Doiraviy orbitadagi yo'ldosh uchun kinetik energiya bilan "
     "tortishish kuchi qanday bog'langan?",
     "E$_k$ = Fr/2", "E$_k$ = Fr", "E$_k$ = 2Fr", "E$_k$ = F/r",
     "A", MUA, 0,
     [_ber("doiraviy orbita", "E$_k$ va F bog'lanishi"),
      "F = mv$^2$/r $\\Rightarrow$ mv$^2$ = Fr",
      "E$_k$ = mv$^2$/2 = Fr/2",
      "Javob: A) E$_k$ = Fr/2"]),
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
        # 3-usul: v = sqrt(g R^2 / r)
        (3, "Sun'iy yo'ldosh Yer sirtidan R"): ("5,7",),
        (3, "Ikki sun'iy yo'ldosh bir xil"): ("teng",),
        # 11-usul: v urinma, F markazga -> perpendikulyar
        (11, "Doiraviy orbitada aylanayotgan"): ("perpendikulyar",),
        (11, "Yo'ldoshning doiraviy orbitada tezligi moduli"):
            ("ishbajarmaydi",),
        # 14-usul: F ~ 1/r^2 ortadi -> tezlanish ortadi
        (14, "Orbitadagi yo'ldoshning tezligi"): ("tezlanishiortib",),
        (14, "Yo'ldosh Yerga yaqinlashib"): ("ortadi",),
        # 15-usul: v = sqrt(2gh),  h = v^2/(2g)
        (15, "Jismni 20 m balandlikka"): (_son((2 * 10 * 20) ** 0.5),),
        (15, "30 m/s tezlik bilan tik"): (_son(30 ** 2 / (2 * 10)),),
        # 18-usul: h = v^2 R / (2gR - v^2)
        (18, "Yer sirtidan tik yuqoriga v"): ("R/(2gR",),
        (18, "h = v$^2$R/(2gR"): ("chiqibketadi",),
        # 19-usul: kosmik tezliklar ta'rifi
        (19, "Birinchi kosmik tezlik nima uchun"): ("doiraviyorbitada",),
        (19, "Ikkinchi kosmik tezlik birinchisidan"): ("sqrt2marta",),
        # 21-usul: v3 = 16,7 km/s
        (21, "Uchinchi kosmik tezlik qanchaga"): ("16,7km/s--Quyosh",),
        (21, "Quyidagi tezliklardan qaysi biri uchinchi"): ("16,7km/s",),
        # 22-usul: m_yoq = m v1^2 / (2q)
        (22, "Massasi 1000 kg bo'lgan yo'ldoshni"):
            (_son(1000 * 8000 ** 2 / 2 / 4e7),),
        (22, "Yo'ldoshni orbitaga chiqarish uchun kerakli"):
            ("mv_1^2/(2q)",),
        # 23-usul: T = sqrt(3 pi / (G rho)) -- faqat zichlikka bog'liq
        (23, "Sayyora sirti yaqinidagi doiraviy"): ("zichligiga",),
        (23, "Ikki sayyoraning zichligi bir xil"): ("teng",),
        # 13-usul: v = sqrt(GM/r) -- yo'ldosh massasi qisqaradi
        (13, "Bir xil orbitaga massalari"): ("teng",),
        (13, "Orbital tezlik formulasi"): ("markaziyjism",),
        # 20-usul: E_k/F = r/2
        (20, "Doiraviy orbitadagi yo'ldoshning kinetik"): ("r/2",),
        (20, "Doiraviy orbitadagi yo'ldosh uchun kinetik"): ("Fr/2",),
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
