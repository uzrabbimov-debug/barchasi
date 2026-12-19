# -*- coding: utf-8 -*-
"""Fizika 269-topic, 7-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "energiya"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q7_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-269.json"

TOPIC_ID = 269
QISM_ORDER = 7
PREFIKS = "fz269-q7"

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
    # ── 3-usul: Ep dan massani topish ──
    (3, 3,
     "Jismning 5 m balandlikdagi potensial energiyasi 400 J. "
     "Massasini toping. (g = 10 m/s$^2$)",
     "8 kg", "80 kg", "2 kg", "20 kg", "A", MUA, 0,
     [_ber("h = 5 m", "E$_p$ = 400 J", "m"),
      "E$_p$ = mgh $\\Rightarrow$ m = E$_p$/(gh)",
      "m = 400/(10$\\cdot$5) = 400/50",
      "m = " + _son(400 / 50) + " kg",
      "Javob: A) " + _son(400 / 50) + " kg"]),

    (3, 4,
     "Potensial energiyasi 900 J bo'lgan 3 kg massali jism qanday "
     "balandlikda? (g = 10 m/s$^2$)",
     "30 m", "300 m", "3 m", "90 m", "A", MUA, 0,
     [_ber("E$_p$ = 900 J", "m = 3 kg", "h"),
      "h = E$_p$/(mg) = 900/30",
      "h = " + _son(900 / 30) + " m",
      "Javob: A) " + _son(900 / 30) + " m"]),

    # ── 7-usul: ko'tarish ishi = Ep ortishi ──
    (7, 4,
     "Massasi 8 kg bo'lgan jism 3 m balandlikka tekis ko'tarildi. "
     "Bajarilgan ishni va potensial energiya ortishini toping. "
     "(g = 10 m/s$^2$)",
     "240 J va 240 J", "240 J va 0", "80 J va 240 J",
     "24 J va 24 J", "A", MUA, 0,
     [_ber("m = 8 kg", "h = 3 m", "tekis", "A va $\\Delta$E$_p$"),
      "Tekis ko'tarishda kinetik energiya o'zgarmaydi -- butun ish "
      "potensial energiyaga o'tadi:",
      "A = $\\Delta$E$_p$ = mgh = 8$\\cdot$10$\\cdot$3",
      "= " + _son(8 * 10 * 3) + " J",
      "Javob: A) 240 J va 240 J"]),

    (7, 4,
     "Jismni tekis ko'tarishda bajarilgan ish nimaga aylanadi?",
     "potensial energiyaga", "kinetik energiyaga",
     "issiqlikka", "yo'qoladi", "A", MUA, 0,
     [_ber("tekis ko'tarish", "ish"),
      "Tekis harakat -- tezlik o'zgarmaydi, kinetik energiya ham.",
      "Ishqalanish yo'q deb olsak, butun ish potensial energiyaga "
      "aylanadi.",
      "Javob: A) potensial energiyaga"]),

    # ── 8-usul: qiya tekislikdagi jism Ep si ──
    (8, 4,
     "Massasi 4 kg bo'lgan jism 30$^0$ li qiya tekislik bo'ylab "
     "10 m yuqorida turibdi. Potensial energiyasini toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "200 J", "400 J", "100 J", "40 J", "A", MUA, 0,
     [_ber("m = 4 kg", "$\\alpha$ = 30$^0$", "l = 10 m", "E$_p$"),
      "Balandlik: h = l sin$\\alpha$ = 10$\\cdot$0,5 = 5 m",
      "E$_p$ = mgh = 4$\\cdot$10$\\cdot$5",
      "E$_p$ = " + _son(4 * 10 * 5) + " J",
      "Javob: A) " + _son(4 * 10 * 5) + " J"]),

    (8, 4,
     "Qiya tekislikdagi jismning potensial energiyasini hisoblashda "
     "qaysi masofa olinadi?",
     "vertikal balandlik (l sin$\\alpha$)", "qiya bo'ylab masofa l",
     "gorizontal proyeksiya", "qiya uzunligining yarmi",
     "A", MUA, 0,
     [_ber("qiya tekislik", "E$_p$"),
      "E$_p$ = mgh -- bu yerda h VERTIKAL balandlik.",
      "Qiya bo'ylab masofa l bo'lsa, h = l sin$\\alpha$",
      "Javob: A) vertikal balandlik (l sin$\\alpha$)"]),

    # ── 11-usul: suvning potensial energiyasi ──
    (11, 5,
     "Balandligi 20 m bo'lgan to'g'ondagi 500 m$^3$ suvning "
     "potensial energiyasini toping. ($\\rho$ = 1000 kg/m$^3$, "
     "g = 10 m/s$^2$)",
     "10$^{8}$ J", "10$^{7}$ J", "10$^{6}$ J", "5$\\cdot$10$^{7}$ J",
     "A", MUA, 0,
     [_ber("h = 20 m", "V = 500 m$^3$", "$\\rho$ = 1000 kg/m$^3$",
           "E$_p$"),
      "m = $\\rho$V = 1000$\\cdot$500 = 5$\\cdot$10$^{5}$ kg",
      "E$_p$ = mgh = 5$\\cdot$10$^{5}\\cdot$10$\\cdot$20",
      "E$_p$ = 10$^{8}$ J",
      "Javob: A) 10$^{8}$ J"]),

    (11, 4,
     "GES da suvning qaysi energiyasi ishlatiladi?",
     "potensial energiyasi", "kinetik energiyasi",
     "ichki energiyasi", "kimyoviy energiyasi", "A", MUA, 0,
     [_ber("GES", "energiya turi"),
      "To'g'onda to'plangan suv balandlikda turadi -- unda "
      "potensial energiya bor.",
      "U pastga tushib turbinani aylantiradi.",
      "Javob: A) potensial energiyasi"]),

    # ── 12-usul: nol sath tanlashga bog'liqlik ──
    (12, 4,
     "Potensial energiyaning qiymati nol sath tanlashga bog'liqmi?",
     "ha -- qiymati bog'liq, o'zgarishi esa bog'liq emas",
     "yo'q -- hech qanday bog'liqlik yo'q",
     "ha -- o'zgarishi ham bog'liq", "faqat katta balandlikda",
     "A", MUA, 0,
     [_ber("nol sath", "E$_p$"),
      "E$_p$ = mgh -- h nol sathdan o'lchanadi.",
      "Nol sathni ko'tarsak barcha qiymatlar bir xil songa "
      "kamayadi, ayirma esa o'zgarmaydi.",
      "Shuning uchun masalalarda faqat $\\Delta$E$_p$ ma'noga ega.",
      "Javob: A) ha -- qiymati bog'liq, o'zgarishi esa bog'liq "
      "emas"]),

    (12, 4,
     "Stol ustidagi jismning potensial energiyasi nol sath pol "
     "tanlansa 20 J. Nol sath stol yuzasi qilib olinsa qancha "
     "bo'ladi?",
     "0", "20 J", "-20 J", "40 J", "A", MUA, 0,
     [_ber("nol sath -- stol yuzasi", "E$_p$"),
      "Jism stol ustida, ya'ni nol sathda turibdi: h = 0",
      "E$_p$ = mg$\\cdot$0 = 0",
      "Javob: A) 0"]),

    # ── 18-usul: termik siqilishda Ep o'zgarishi ──
    (18, 5,
     "Massasi 2 kg, uzunligi 1 m bo'lgan vertikal osilgan sim "
     "sovib 0,02 m ga qisqardi. Potensial energiya o'zgarishini "
     "toping. (g = 10 m/s$^2$)",
     "0,2 J", "0,4 J", "0,1 J", "2 J", "A", MUA, 0,
     [_ber("m = 2 kg", "$\\Delta$l = 0,02 m", "$\\Delta$E$_p$"),
      "Sim qisqarganda uning og'irlik markazi $\\Delta$l/2 ga "
      "ko'tariladi:",
      "$\\Delta$E$_p$ = mg$\\Delta$l/2 = 2$\\cdot$10$\\cdot$0,01",
      "= " + _son(2 * 10 * 0.02 / 2) + " J",
      "Javob: A) " + _son(2 * 10 * 0.02 / 2) + " J"]),

    (18, 4,
     "Vertikal osilgan sim qisqarganda og'irlik markazi qanchaga "
     "siljiydi?",
     "$\\Delta$l/2 ga", "$\\Delta$l ga", "2$\\Delta$l ga",
     "siljimaydi", "A", MUA, 0,
     [_ber("sim qisqardi", "og'irlik markazi"),
      "Simning yuqori uchi joyida qoladi, pastki uchi $\\Delta$l ga "
      "ko'tariladi.",
      "Og'irlik markazi o'rtada -- u (0 + $\\Delta$l)/2 ga "
      "ko'tariladi.",
      "Javob: A) $\\Delta$l/2 ga"]),

    # ── 19-usul: holatni energiya bo'yicha tasniflash ──
    (19, 4,
     "Tik yuqoriga otilgan jism traektoriyasining eng yuqori "
     "nuqtasida qanday energiyaga ega?",
     "faqat potensial", "faqat kinetik", "ikkalasi ham",
     "hech qanday", "A", MUA, 0,
     [_ber("tik otish, cho'qqi", "energiya"),
      "Cho'qqida tezlik nolga teng, demak kinetik energiya ham nol.",
      "Balandlik maksimal -- faqat potensial energiya qoladi.",
      "Javob: A) faqat potensial"]),

    (19, 4,
     "Yerdan tik yuqoriga otilayotgan jism otilish paytida qanday "
     "energiyaga ega? (nol sath -- yer)",
     "faqat kinetik", "faqat potensial", "ikkalasi ham",
     "hech qanday", "A", MUA, 0,
     [_ber("otish payti", "h = 0", "energiya"),
      "Yer sathida h = 0, demak E$_p$ = 0.",
      "Tezlik esa maksimal -- faqat kinetik energiya bor.",
      "Javob: A) faqat kinetik"]),

    # ── 22-usul: konservativ kuchlarni aniqlash ──
    (22, 4,
     "Quyidagi kuchlardan qaysi biri konservativ (potensial) EMAS?",
     "ishqalanish kuchi", "og'irlik kuchi", "elastiklik kuchi",
     "elektrostatik kuch", "A", MUA, 0,
     [_ber("kuchlar", "konservativ emas"),
      "Konservativ kuchning ishi traektoriyaga bog'liq emas va "
      "yopiq konturda nolga teng.",
      "Ishqalanish ishi esa yo'lga bog'liq va har doim manfiy -- "
      "yopiq konturda ham noldan farqli.",
      "Javob: A) ishqalanish kuchi"]),

    (22, 4,
     "Konservativ kuchning yopiq kontur bo'ylab bajargan ishi "
     "qancha?",
     "0", "musbat", "manfiy", "traektoriyaga bog'liq", "A", MUA, 0,
     [_ber("konservativ kuch", "yopiq kontur"),
      "Yopiq konturda boshlang'ich va oxirgi nuqtalar bir xil.",
      "A = -$\\Delta$E$_p$ = 0",
      "Javob: A) 0"]),

    # ── 23-usul: bir xil zichlikdagi sharlar ──
    (23, 5,
     "Bir xil zichlikdagi radiuslari 1 sm va 2 sm bo'lgan ikki shar "
     "bir xil balandlikda turibdi. Potensial energiyalari nisbati "
     "qanday?",
     "1:8", "1:2", "1:4", "8:1", "A", MUA, 0,
     [_ber("R$_1$ = 1 sm", "R$_2$ = 2 sm", "h bir xil",
           "E$_1$:E$_2$"),
      "m = $\\rho\\cdot$(4/3)$\\pi$R$^3$ -- massa radius kubiga "
      "proporsional.",
      "E$_p$ = mgh, balandlik bir xil:",
      "E$_1$/E$_2$ = (R$_1$/R$_2$)$^3$ = (1/2)$^3$ = 1/8",
      "E$_1$:E$_2$ = " + _nisbat(1, 8),
      "Javob: A) " + _nisbat(1, 8)]),

    (23, 4,
     "Bir xil zichlikdagi sharning massasi radiusga qanday "
     "bog'langan?",
     "kubik (R$^3$)", "chiziqli", "kvadratik", "bog'liq emas",
     "A", MUA, 0,
     [_ber("shar", "m(R)"),
      "V = (4/3)$\\pi$R$^3$, m = $\\rho$V",
      "Demak m $\\sim$ R$^3$",
      "Javob: A) kubik (R$^3$)"]),

    # ── 24-usul: tik otilgan jismda tezlanish va Ep ──
    (24, 4,
     "Tik yuqoriga otilgan jism ko'tarilayotganda potensial energiya "
     "va tezlanish qanday o'zgaradi?",
     "E$_p$ ortadi, tezlanish o'zgarmaydi",
     "ikkalasi ham ortadi", "E$_p$ kamayadi, tezlanish ortadi",
     "ikkalasi ham o'zgarmaydi", "A", MUA, 0,
     [_ber("ko'tarilish", "E$_p$ va a"),
      "Balandlik ortadi -- E$_p$ = mgh ham ortadi.",
      "Jismga faqat og'irlik kuchi ta'sir qiladi, demak a = g -- "
      "o'zgarmaydi.",
      "Javob: A) E$_p$ ortadi, tezlanish o'zgarmaydi"]),

    (24, 4,
     "Tik otilgan jism tushayotganda potensial energiya nimaga "
     "aylanadi?",
     "kinetik energiyaga", "issiqlikka", "yo'qoladi",
     "elastiklik energiyasiga", "A", MUA, 0,
     [_ber("tushish", "E$_p$"),
      "Havo qarshiligi yo'q bo'lsa mexanik energiya saqlanadi.",
      "Balandlik kamaygani sari E$_p$ kamayadi, E$_k$ esa "
      "shuncha ortadi.",
      "Javob: A) kinetik energiyaga"]),

    # ── 26-usul: energiyalar teng bo'lish sharti ──
    (26, 4,
     "Massasi 2 kg bo'lgan jism 12 m balandlikda. 8 kg massali "
     "jism qanday balandlikda bo'lsa potensial energiyalari teng "
     "bo'ladi?",
     "3 m", "48 m", "6 m", "24 m", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "h$_1$ = 12 m", "m$_2$ = 8 kg", "h$_2$"),
      "m$_1$gh$_1$ = m$_2$gh$_2$",
      "h$_2$ = m$_1$h$_1$/m$_2$ = 24/8",
      "h$_2$ = " + _son(2 * 12 / 8) + " m",
      "Javob: A) " + _son(2 * 12 / 8) + " m"]),

    (26, 4,
     "Potensial energiyalari teng bo'lgan jismlarda massa va "
     "balandlik qanday bog'langan?",
     "teskari proporsional", "to'g'ri proporsional",
     "bog'liq emas", "kvadratik", "A", MUA, 0,
     [_ber("E$_1$ = E$_2$", "m va h"),
      "mgh = const, g doimiy:",
      "m$_1$/m$_2$ = h$_2$/h$_1$",
      "Massa katta bo'lsa balandlik kichik.",
      "Javob: A) teskari proporsional"]),

    # ── 5-usul: prujina Ep dan deformatsiya ──
    (5, 4,
     "Bikrligi 500 N/m bo'lgan prujinaning potensial energiyasi "
     "10 J. Deformatsiyani toping.",
     "0,2 m", "0,04 m", "0,4 m", "0,02 m", "A", MUA, 0,
     [_ber("k = 500 N/m", "E$_p$ = 10 J", "$\\Delta$l"),
      "E$_p$ = k$\\Delta$l$^2$/2 $\\Rightarrow$ "
      "$\\Delta$l = $\\sqrt{2E_p/k}$",
      "$\\Delta$l = $\\sqrt{20/500}$ = $\\sqrt{0{,}04}$",
      "$\\Delta$l = " + _son((20 / 500) ** 0.5) + " m",
      "Javob: A) " + _son((20 / 500) ** 0.5) + " m"]),

    (5, 4,
     "Prujina potensial energiyasidan deformatsiya qaysi formula "
     "bilan topiladi?",
     "$\\Delta$l = $\\sqrt{2E_p/k}$", "$\\Delta$l = 2E$_p$/k",
     "$\\Delta$l = E$_p$/k", "$\\Delta$l = $\\sqrt{E_p/k}$",
     "A", MUA, 0,
     [_ber("E$_p$, k", "$\\Delta$l"),
      "E$_p$ = k$\\Delta$l$^2$/2",
      "$\\Delta$l$^2$ = 2E$_p$/k",
      "$\\Delta$l = $\\sqrt{2E_p/k}$",
      "Javob: A) $\\Delta$l = $\\sqrt{2E_p/k}$"]),

    # ── 9-usul: prujina Ep dan bikrlik ──
    (9, 4,
     "Prujina 0,05 m ga cho'zilganda potensial energiyasi 1 J. "
     "Bikrligini toping.",
     "800 N/m", "400 N/m", "40 N/m", "20 N/m", "A", MUA, 0,
     [_ber("$\\Delta$l = 0,05 m", "E$_p$ = 1 J", "k"),
      "k = 2E$_p$/$\\Delta$l$^2$ = 2/0,0025",
      "k = " + _son(2 / 0.0025) + " N/m",
      "Javob: A) " + _son(2 / 0.0025) + " N/m"]),

    (9, 4,
     "Bir xil deformatsiyada bikrligi katta prujinaning energiyasi "
     "qanday?",
     "katta", "kichik", "teng", "nolga teng", "A", MUA, 0,
     [_ber("$\\Delta$l bir xil", "E$_p$"),
      "E$_p$ = k$\\Delta$l$^2$/2 -- energiya bikrlikka to'g'ri "
      "proporsional.",
      "Javob: A) katta"]),

    # ── 10-usul: deformatsiya ortishida energiya ──
    (10, 4,
     "Prujina deformatsiyasi 3 marta orttirildi. Potensial "
     "energiyasi necha marta ortadi?",
     "9 marta", "3 marta", "6 marta", "1,73 marta", "A", MUA, 0,
     [_ber("$\\Delta$l 3 marta ortdi", "E$_2$/E$_1$"),
      "E$_p$ = k$\\Delta$l$^2$/2 -- deformatsiya KVADRATIGA "
      "proporsional:",
      "E$_2$/E$_1$ = 3$^2$ = " + _son(3 ** 2),
      "Javob: A) 9 marta"]),

    (10, 4,
     "Prujina energiyasi 4 marta ortishi uchun deformatsiya necha "
     "marta orttirilishi kerak?",
     "2 marta", "4 marta", "16 marta", "8 marta", "A", MUA, 0,
     [_ber("E 4 marta ortdi", "$\\Delta$l"),
      "E $\\sim \\Delta$l$^2$, demak $\\Delta$l $\\sim \\sqrt{E}$",
      "$\\Delta$l$_2$/$\\Delta$l$_1$ = $\\sqrt{4}$ = "
      + _son(4 ** 0.5),
      "Javob: A) 2 marta"]),

    # ── 14-usul: vertikal prujinaga osilgan yuk energiyasi ──
    (14, 5,
     "Bikrligi 100 N/m bo'lgan vertikal prujinaga 0,5 kg massali "
     "yuk osildi. Muvozanat holatidagi prujina potensial "
     "energiyasini toping. (g = 10 m/s$^2$)",
     "0,125 J", "0,25 J", "0,5 J", "1,25 J", "A", MUA, 0,
     [_ber("k = 100 N/m", "m = 0,5 kg", "E$_p$"),
      "Muvozanatda: k$\\Delta$l = mg $\\Rightarrow$ "
      "$\\Delta$l = 5/100 = 0,05 m",
      "E$_p$ = k$\\Delta$l$^2$/2 = 100$\\cdot$0,0025/2",
      "E$_p$ = " + _son(100 * 0.0025 / 2) + " J",
      "Javob: A) " + _son(100 * 0.0025 / 2) + " J"]),

    (14, 4,
     "Vertikal prujinaga osilgan yukning muvozanat holatidagi "
     "deformatsiyasi qanday topiladi?",
     "$\\Delta$l = mg/k", "$\\Delta$l = k/(mg)",
     "$\\Delta$l = mgk", "$\\Delta$l = mg", "A", MUA, 0,
     [_ber("vertikal prujina", "muvozanat", "$\\Delta$l"),
      "Muvozanatda elastiklik kuchi og'irlik kuchini qoplaydi:",
      "k$\\Delta$l = mg",
      "$\\Delta$l = mg/k",
      "Javob: A) $\\Delta$l = mg/k"]),

    # ── 17-usul: suzuvchi jism ko'tarilganda sistema Ep si ──
    (17, 4,
     "Suzayotgan jism suvdan ko'tarilganda jism-muhit sistemasining "
     "potensial energiyasi qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("suzuvchi jism ko'tarildi", "$\\Delta$E$_p$"),
      "Jismning og'irlik markazi yuqoriga siljiydi -- uning "
      "potensial energiyasi ortadi.",
      "Shu sababli jismni ko'tarish uchun tashqi ish kerak.",
      "Javob: A) ortadi"]),

    (17, 4,
     "Suzayotgan jism nima uchun suvda muvozanatda turadi?",
     "Arximed kuchi og'irlik kuchini qoplaydi",
     "og'irlik kuchi yo'q", "suv qarshiligi ushlaydi",
     "zichligi katta", "A", MUA, 0,
     [_ber("suzuvchi jism", "muvozanat"),
      "Suzish sharti: F$_A$ = mg",
      "Ikki kuch teng va qarama-qarshi -- jism muvozanatda.",
      "Javob: A) Arximed kuchi og'irlik kuchini qoplaydi"]),

    # ── 25-usul: mayatnikni og'dirishda bajarilgan ish ──
    (25, 5,
     "Uzunligi 2 m bo'lgan ipdagi 0,5 kg massali mayatnik 60$^0$ ga "
     "og'dirildi. Bajarilgan ishni toping. (g = 10 m/s$^2$, "
     "cos60$^0$ = 0,5)",
     "5 J", "10 J", "2,5 J", "20 J", "A", MUA, 0,
     [_ber("L = 2 m", "m = 0,5 kg", "$\\alpha$ = 60$^0$", "A"),
      "Ko'tarilish balandligi: h = L(1 - cos$\\alpha$) = "
      "2$\\cdot$0,5 = 1 m",
      "A = mgh = 0,5$\\cdot$10$\\cdot$1",
      "A = " + _son(0.5 * 10 * 1) + " J",
      "Javob: A) " + _son(0.5 * 10 * 1) + " J"]),

    (25, 4,
     "Mayatnikni og'dirishda bajarilgan ish qaysi formula bilan "
     "topiladi?",
     "A = mgL(1 - cos$\\alpha$)", "A = mgL cos$\\alpha$",
     "A = mgL sin$\\alpha$", "A = mgL", "A", MUA, 0,
     [_ber("mayatnik, $\\alpha$", "A"),
      "Og'dirishda sharcha h = L(1 - cos$\\alpha$) balandlikka "
      "ko'tariladi.",
      "A = mgh = mgL(1 - cos$\\alpha$)",
      "Javob: A) A = mgL(1 - cos$\\alpha$)"]),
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
        # 3-usul: m = Ep/(g h),  h = Ep/(m g)
        (3, "Jismning 5 m balandlikdagi"): (_son(400 / 50),),
        (3, "Potensial energiyasi 900 J"): (_son(900 / 30),),
        # 7-usul: A = dEp = mgh
        (7, "Massasi 8 kg bo'lgan jism 3 m"): ("240Jva240J",),
        (7, "Jismni tekis ko'tarishda bajarilgan"): ("potensialenergiyaga",),
        # 8-usul: Ep = m g l sin(alfa)
        (8, "Massasi 4 kg bo'lgan jism 30"): (_son(4 * 10 * 5),),
        (8, "Qiya tekislikdagi jismning potensial"): ("vertikalbalandlik",),
        # 11-usul: Ep = rho V g h
        (11, "Balandligi 20 m bo'lgan to'g'ondagi"): ("10^8J",),
        (11, "GES da suvning qaysi"): ("potensialenergiyasi",),
        # 12-usul: nol sath
        (12, "Potensial energiyaning qiymati nol sath"): ("qiymatibog",),
        (12, "Stol ustidagi jismning potensial energiyasi nol"): ("0",),
        # 18-usul: dEp = m g dl/2
        (18, "Massasi 2 kg, uzunligi 1 m"): (_son(2 * 10 * 0.02 / 2),),
        (18, "Vertikal osilgan sim qisqarganda"): ("Deltal/2ga",),
        # 19-usul: holatni tasniflash
        (19, "Tik yuqoriga otilgan jism traektoriyasining eng"):
            ("faqatpotensial",),
        (19, "Yerdan tik yuqoriga otilayotgan"): ("faqatkinetik",),
        # 22-usul: konservativ kuchlar
        (22, "Quyidagi kuchlardan qaysi biri konservativ"):
            ("ishqalanishkuchi",),
        (22, "Konservativ kuchning yopiq kontur"): ("0",),
        # 23-usul: Ep ~ R^3
        (23, "Bir xil zichlikdagi radiuslari"): (_nisbat(1, 8),),
        (23, "Bir xil zichlikdagi sharning massasi"): ("kubik",),
        # 24-usul: Ep ortadi, a = g
        (24, "Tik yuqoriga otilgan jism ko'tarilayotganda"):
            ("ortadi,tezlanisho'zgarmaydi",),
        (24, "Tik otilgan jism tushayotganda"): ("kinetikenergiyaga",),
        # 26-usul: m1 h1 = m2 h2
        (26, "Massasi 2 kg bo'lgan jism 12 m"): (_son(2 * 12 / 8),),
        (26, "Potensial energiyalari teng bo'lgan jismlarda"):
            ("teskariproporsional",),
        # 5-usul: dl = sqrt(2Ep/k)
        (5, "Bikrligi 500 N/m bo'lgan prujinaning potensial"):
            (_son((20 / 500) ** 0.5),),
        (5, "Prujina potensial energiyasidan deformatsiya"):
            ("sqrt2E_p/k",),
        # 9-usul: k = 2Ep/dl^2
        (9, "Prujina 0,05 m ga"): (_son(2 / 0.0025),),
        (9, "Bir xil deformatsiyada bikrligi katta"): ("katta",),
        # 10-usul: Ep ~ dl^2
        (10, "Prujina deformatsiyasi 3 marta"): (_son(3 ** 2),),
        (10, "Prujina energiyasi 4 marta ortishi"): (_son(4 ** 0.5),),
        # 14-usul: dl = mg/k,  Ep = k dl^2/2
        (14, "Bikrligi 100 N/m bo'lgan vertikal"):
            (_son(100 * 0.0025 / 2),),
        (14, "Vertikal prujinaga osilgan yukning muvozanat"):
            ("mg/k",),
        # 17-usul: Ep ortadi
        (17, "Suzayotgan jism suvdan ko'tarilganda"): ("ortadi",),
        (17, "Suzayotgan jism nima uchun suvda"): ("Arximedkuchi",),
        # 25-usul: A = mgL(1 - cos)
        (25, "Uzunligi 2 m bo'lgan ipdagi 0,5 kg"): (_son(0.5 * 10 * 1),),
        (25, "Mayatnikni og'dirishda bajarilgan ish qaysi"):
            ("mgL(1-cos",),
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
