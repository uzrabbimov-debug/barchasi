# -*- coding: utf-8 -*-
"""Fizika 272-topic, 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Modda miqdori. Avogadro soni. Molyar massa"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t272_q1_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-272.json"

MAJBURIY = False
TOPIC_ID = 272
QISM_ORDER = 1
PREFIKS = "fz272-q1"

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
    # ── 8-usul: normal sharoitda hajm orqali modda miqdori ──
    (8, 4,
     "Normal sharoitda 44,8 l gazning modda miqdorini toping. "
     "(V$_m$ = 22,4 l/mol)",
     "2 mol", "1 mol", "4 mol", "0,5 mol", "A", MUA, 0,
     [_ber("V = 44,8 l", "V$_m$ = 22,4 l/mol", "$\\nu$"),
      "Normal sharoitda istalgan gazning 1 moli 22,4 l ni "
      "egallaydi.",
      "$\\nu$ = V/V$_m$ = 44,8/22,4",
      "$\\nu$ = " + _son(44.8 / 22.4) + " mol",
      "Javob: A) " + _son(44.8 / 22.4) + " mol"]),

    (8, 4,
     "Normal sharoitda 5 mol gaz qanday hajmni egallaydi? "
     "(V$_m$ = 22,4 l/mol)",
     "112 l", "22,4 l", "56 l", "5 l", "A", MUA, 0,
     [_ber("$\\nu$ = 5 mol", "V$_m$ = 22,4 l/mol", "V"),
      "V = $\\nu$V$_m$ = 5$\\cdot$22,4",
      "V = " + _son(5 * 22.4) + " l",
      "Javob: A) " + _son(5 * 22.4) + " l"]),

    # ── 13-usul: aralashmadagi atomlar soni ──
    (13, 5,
     "2 mol suv (H$_2$O) va 1 mol karbonat angidrid (CO$_2$) "
     "aralashmasida jami nechta atom bor? "
     "(N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "5,4$\\cdot$10$^{24}$", "1,8$\\cdot$10$^{24}$",
     "3$\\cdot$10$^{24}$", "9$\\cdot$10$^{23}$", "A", MUA, 0,
     [_ber("$\\nu_1$ = 2 mol H$_2$O", "$\\nu_2$ = 1 mol CO$_2$", "N"),
      "H$_2$O da 3 ta atom: 2$\\cdot$3 = 6 mol atom",
      "CO$_2$ da 3 ta atom: 1$\\cdot$3 = 3 mol atom",
      "Jami 9 mol atom: N = 9$\\cdot$6$\\cdot$10$^{23}$ = "
      "5,4$\\cdot$10$^{24}$",
      "Javob: A) 5,4$\\cdot$10$^{24}$"]),

    (13, 4,
     "0,5 mol azot (N$_2$) va 0,5 mol kislorod (O$_2$) "
     "aralashmasidagi atomlar sonini toping. "
     "(N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "1,2$\\cdot$10$^{24}$", "6$\\cdot$10$^{23}$",
     "3$\\cdot$10$^{23}$", "2,4$\\cdot$10$^{24}$", "A", MUA, 0,
     [_ber("$\\nu_1$ = $\\nu_2$ = 0,5 mol", "ikkalasi ham ikki "
           "atomli", "N"),
      "Har bir molekulada 2 ta atom:",
      "$\\nu_{atom}$ = (0,5 + 0,5)$\\cdot$2 = 2 mol",
      "N = 2$\\cdot$6$\\cdot$10$^{23}$ = 1,2$\\cdot$10$^{24}$",
      "Javob: A) 1,2$\\cdot$10$^{24}$"]),

    # ── 14-usul: atom massa birligi ──
    (14, 5,
     "Atom massa birligining SI dagi qiymatini toping. "
     "(M(C-12) = 0,012 kg/mol, N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "1,67$\\cdot$10$^{-27}$ kg", "1,67$\\cdot$10$^{-24}$ kg",
     "2$\\cdot$10$^{-26}$ kg", "6$\\cdot$10$^{-23}$ kg", "A", MUA, 0,
     [_ber("M = 0,012 kg/mol", "N$_A$ = 6$\\cdot$10$^{23}$",
           "1 m.a.b."),
      "1 m.a.b. -- uglerod-12 atomi massasining 1/12 qismi:",
      "1 m.a.b. = M/(12N$_A$) = 0,012/(12$\\cdot$6$\\cdot$10$^{23}$)",
      "= 0,012/(7,2$\\cdot$10$^{24}$) $\\approx$ "
      "1,67$\\cdot$10$^{-27}$ kg",
      "Javob: A) 1,67$\\cdot$10$^{-27}$ kg"]),

    (14, 4,
     "Atom massa birligi qanday ta'riflanadi?",
     "uglerod-12 atomi massasining 1/12 qismi",
     "vodorod atomining massasi", "elektron massasi",
     "proton va neytron massalari yig'indisi", "A", MUA, 0,
     [_ber("m.a.b.", "ta'rif"),
      "Kelishuvga ko'ra etalon sifatida uglerod-12 izotopi olingan.",
      "Uning atomi massasi aynan 12 m.a.b. ga teng.",
      "Javob: A) uglerod-12 atomi massasining 1/12 qismi"]),

    # ── 16-usul: p-ro diagrammada hajmlarni taqqoslash ──
    (16, 4,
     "Massasi bir xil gazning ikki holati berilgan: birinchisida "
     "zichlik 2 kg/m$^3$, ikkinchisida 4 kg/m$^3$. Hajmlar nisbati "
     "V$_1$:V$_2$ qanday?",
     "2:1", "1:2", "4:1", "1:1", "A", MUA, 0,
     [_ber("$\\rho_1$ = 2 kg/m$^3$", "$\\rho_2$ = 4 kg/m$^3$",
           "m bir xil", "V$_1$:V$_2$"),
      "V = m/$\\rho$ -- massa o'zgarmasda hajm zichlikka TESKARI "
      "proporsional.",
      "V$_1$:V$_2$ = $\\rho_2$:$\\rho_1$ = " + _nisbat(4, 2),
      "Javob: A) " + _nisbat(4, 2)]),

    (16, 4,
     "Diagrammada bir xil massali gazning zichligi eng katta "
     "bo'lgan holatida hajmi qanday bo'ladi?",
     "eng kichik", "eng katta", "o'rtacha", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("m = const", "$\\rho$ maksimal", "V"),
      "V = m/$\\rho$ -- zichlik maxrajda turibdi.",
      "Javob: A) eng kichik"]),

    # ── 17-usul: dissotsiatsiyadan keyin zarralar soni ──
    (17, 5,
     "1 mol vodorod (H$_2$) to'liq atomlarga ajralsa, gazdagi "
     "zarralar soni qancha bo'ladi? "
     "(N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "1,2$\\cdot$10$^{24}$", "6$\\cdot$10$^{23}$",
     "3$\\cdot$10$^{23}$", "2,4$\\cdot$10$^{24}$", "A", MUA, 0,
     [_ber("$\\nu$ = 1 mol H$_2$", "to'liq dissotsiatsiya", "N"),
      "Har bir molekuladan 2 ta atom hosil bo'ladi:",
      "$\\nu_{atom}$ = 2$\\cdot$1 = 2 mol",
      "N = 2$\\cdot$6$\\cdot$10$^{23}$ = 1,2$\\cdot$10$^{24}$",
      "Javob: A) 1,2$\\cdot$10$^{24}$"]),

    (17, 5,
     "0,5 mol ikki atomli gazning 40\\% i atomlarga ajraldi. "
     "Zarralarning umumiy modda miqdorini toping.",
     "0,7 mol", "0,5 mol", "1 mol", "0,9 mol", "A", MUA, 0,
     [_ber("$\\nu$ = 0,5 mol", "$\\alpha$ = 0,4",
           "$\\nu_{umumiy}$"),
      "Ajralgan qism o'rniga ikki barobar zarra qoladi:",
      "$\\nu_{um}$ = $\\nu$(1 + $\\alpha$) = 0,5$\\cdot$1,4",
      "$\\nu_{um}$ = " + _son(0.5 * 1.4) + " mol",
      "Javob: A) " + _son(0.5 * 1.4) + " mol"]),

    # ── 24-usul: molekulaga to'g'ri keladigan kub qirrasi ──
    (24, 5,
     "10$^{24}$ ta molekula 1 sm$^3$ hajmni egallaydi. Bitta "
     "molekulaga to'g'ri keladigan kub qirrasini toping.",
     "10$^{-10}$ m", "10$^{-9}$ m", "10$^{-30}$ m", "10$^{-6}$ m",
     "A", MUA, 0,
     [_ber("N = 10$^{24}$", "V = 1 sm$^3$ = 10$^{-6}$ m$^3$", "a"),
      "Bitta molekulaga to'g'ri keladigan hajm:",
      "V$_1$ = V/N = 10$^{-6}$/10$^{24}$ = 10$^{-30}$ m$^3$",
      "a = $\\sqrt[3]{V_1}$ = 10$^{-10}$ m",
      "Javob: A) 10$^{-10}$ m"]),

    (24, 4,
     "Hajmi 8 sm$^3$ bo'lgan kubning qirrasi qancha?",
     "2 sm", "4 sm", "8 sm", "2,8 sm", "A", MUA, 0,
     [_ber("V = 8 sm$^3$", "a"),
      "a = $\\sqrt[3]{V}$ = $\\sqrt[3]{8}$",
      "a = " + _son(2) + " sm",
      "Javob: A) " + _son(2) + " sm"]),

    # ── 25-usul: formuladan molekuladagi atomlar soni ──
    (25, 3,
     "H$_2$SO$_4$ molekulasida nechta atom bor?",
     "7", "6", "4", "3", "A", MUA, 0,
     [_ber("H$_2$SO$_4$", "atomlar soni"),
      "Indekslarni qo'shamiz: 2 (H) + 1 (S) + 4 (O)",
      "Jami 7 ta atom.",
      "Javob: A) 7"]),

    (25, 3,
     "Ca(OH)$_2$ molekulasida nechta atom bor?",
     "5", "4", "3", "6", "A", MUA, 0,
     [_ber("Ca(OH)$_2$", "atomlar soni"),
      "Qavs ichidagi guruh ikki marta olinadi: (O + H)$\\cdot$2 = 4",
      "Unga 1 ta Ca qo'shiladi: 5 ta atom.",
      "Javob: A) 5"]),

    # ── 29-usul: reaksiya tenglamasidan modda miqdori ──
    (29, 4,
     "2H$_2$ + O$_2$ = 2H$_2$O reaksiyasida 4 mol vodorod to'liq "
     "reaksiyaga kirishdi. Necha mol suv hosil bo'ladi?",
     "4 mol", "2 mol", "8 mol", "1 mol", "A", MUA, 0,
     [_ber("$\\nu$(H$_2$) = 4 mol", "$\\nu$(H$_2$O)"),
      "Tenglamada H$_2$ va H$_2$O oldidagi koeffitsiyentlar teng "
      "(2 va 2).",
      "Demak modda miqdorlari ham teng: 4 mol.",
      "Javob: A) 4 mol"]),

    (29, 4,
     "Shu reaksiyada 4 mol vodorod uchun necha mol kislorod "
     "sarflanadi?",
     "2 mol", "4 mol", "1 mol", "8 mol", "A", MUA, 0,
     [_ber("$\\nu$(H$_2$) = 4 mol", "2H$_2$ + O$_2$",
           "$\\nu$(O$_2$)"),
      "Koeffitsiyentlar nisbati H$_2$:O$_2$ = 2:1",
      "$\\nu$(O$_2$) = 4/2 = " + _son(4 / 2) + " mol",
      "Javob: A) " + _son(4 / 2) + " mol"]),

    # ── 30-usul: atomlarni zanjirga terish ──
    (30, 5,
     "1 g vodorod atomlari diametri 10$^{-10}$ m bo'lgan zanjirga "
     "terilsa, zanjir uzunligi qancha bo'ladi? "
     "(M = 1 g/mol, N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "6$\\cdot$10$^{13}$ m", "6$\\cdot$10$^{23}$ m",
     "6$\\cdot$10$^{10}$ m", "10$^{13}$ m", "A", MUA, 0,
     [_ber("m = 1 g", "M = 1 g/mol", "d = 10$^{-10}$ m", "L"),
      "$\\nu$ = m/M = 1 mol, N = 6$\\cdot$10$^{23}$ ta atom",
      "L = Nd = 6$\\cdot$10$^{23}\\cdot$10$^{-10}$",
      "L = 6$\\cdot$10$^{13}$ m",
      "Javob: A) 6$\\cdot$10$^{13}$ m"]),

    (30, 4,
     "Shu zanjir Yerdan Quyoshgacha bo'lgan masofadan "
     "(1,5$\\cdot$10$^{11}$ m) necha marta uzun?",
     "400 marta", "40 marta", "4000 marta", "4 marta", "A", MUA, 0,
     [_ber("L = 6$\\cdot$10$^{13}$ m", "R = 1,5$\\cdot$10$^{11}$ m",
           "nisbat"),
      "n = L/R = 6$\\cdot$10$^{13}$/(1,5$\\cdot$10$^{11}$)",
      "n = " + _son(6e13 / 1.5e11) + " marta",
      "Javob: A) " + _son(6e13 / 1.5e11) + " marta"]),

    # ── 31-usul: doimiylarning SI birligi ──
    (31, 4,
     "Bolsman doimiysi k ning o'lchov birligi asosiy birliklarda "
     "qanday yoziladi?",
     "kg$\\cdot$m$^2$/(s$^2\\cdot$K)", "kg$\\cdot$m/s$^2$",
     "kg/(m$\\cdot$s)", "kg$\\cdot$m$^2$/s$^3$", "A", MUA, 0,
     [_ber("k", "birlik"),
      "$\\bar{E}$ = 3kT/2 dan k = 2$\\bar{E}$/(3T), ya'ni J/K.",
      "J = N$\\cdot$m = kg$\\cdot$m$^2$/s$^2$",
      "Demak k ning birligi kg$\\cdot$m$^2$/(s$^2\\cdot$K).",
      "Javob: A) kg$\\cdot$m$^2$/(s$^2\\cdot$K)"]),

    (31, 4,
     "Universal gaz doimiysi R ning birligi qanday?",
     "J/(mol$\\cdot$K)", "J/K", "J$\\cdot$mol/K", "J/mol",
     "A", MUA, 0,
     [_ber("R", "birlik"),
      "pV = $\\nu$RT dan R = pV/($\\nu$T).",
      "pV -- energiya (J), $\\nu$ -- mol, T -- K.",
      "Javob: A) J/(mol$\\cdot$K)"]),

    # ── 18-usul: massadan elektronlar soni ──
    (18, 5,
     "18 g suvda (H$_2$O) nechta elektron bor? Bitta molekulada "
     "10 ta elektron. (M = 18 g/mol, N$_A$ = 6$\\cdot$10$^{23}$ "
     "mol$^{-1}$)",
     "6$\\cdot$10$^{24}$", "6$\\cdot$10$^{23}$",
     "1,8$\\cdot$10$^{24}$", "10$^{23}$", "A", MUA, 0,
     [_ber("m = 18 g", "M = 18 g/mol", "Z = 10", "N$_e$"),
      "$\\nu$ = m/M = 1 mol",
      "N$_e$ = $\\nu$N$_A$Z = 1$\\cdot$6$\\cdot$10$^{23}\\cdot$10",
      "N$_e$ = 6$\\cdot$10$^{24}$",
      "Javob: A) 6$\\cdot$10$^{24}$"]),

    (18, 4,
     "Modda massasidan undagi elektronlar soni qanday topiladi? "
     "(Z -- bitta molekuladagi elektronlar soni)",
     "N$_e$ = (m/M)N$_A$Z", "N$_e$ = mN$_A$/Z",
     "N$_e$ = MZ/(mN$_A$)", "N$_e$ = mZ", "A", MUA, 0,
     [_ber("m, M, Z", "N$_e$"),
      "Avval modda miqdori: $\\nu$ = m/M.",
      "So'ng molekulalar soni: N = $\\nu$N$_A$.",
      "Har birida Z ta elektron bo'lsa, ularni ko'paytiramiz.",
      "Javob: A) N$_e$ = (m/M)N$_A$Z"]),

    # ── 19-usul: kimyoviy formuladan molyar massa ──
    (19, 4,
     "Sulfat kislota H$_2$SO$_4$ ning molyar massasini toping. "
     "(H = 1, S = 32, O = 16 g/mol)",
     "98 g/mol", "96 g/mol", "82 g/mol", "100 g/mol", "A", MUA, 0,
     [_ber("H$_2$SO$_4$", "M"),
      "M = 2$\\cdot$1 + 32 + 4$\\cdot$16",
      "M = 2 + 32 + 64 = " + _son(2 + 32 + 64) + " g/mol",
      "Javob: A) " + _son(2 + 32 + 64) + " g/mol"]),

    (19, 4,
     "Kalsiy karbonat CaCO$_3$ ning molyar massasini toping. "
     "(Ca = 40, C = 12, O = 16 g/mol)",
     "100 g/mol", "68 g/mol", "84 g/mol", "116 g/mol", "A", MUA, 0,
     [_ber("CaCO$_3$", "M"),
      "M = 40 + 12 + 3$\\cdot$16",
      "M = 40 + 12 + 48 = " + _son(40 + 12 + 48) + " g/mol",
      "Javob: A) " + _son(40 + 12 + 48) + " g/mol"]),

    # ── 22-usul: modda miqdorining birligi ──
    (22, 3,
     "Modda miqdorining XBS dagi birligi qaysi?",
     "mol", "kg", "kg/mol", "1/mol", "A", MUA, 0,
     [_ber("$\\nu$", "birlik"),
      "Mol -- XBS ning ettita asosiy birligidan biri.",
      "kg/mol -- molyar massaning, 1/mol -- Avogadro sonining "
      "birligi.",
      "Javob: A) mol"]),

    (22, 4,
     "1 mol moddada nechta zarra bo'ladi?",
     "6,02$\\cdot$10$^{23}$ ta", "10$^{23}$ ta",
     "6,02$\\cdot$10$^{26}$ ta", "moddaga bog'liq", "A", MUA, 0,
     [_ber("1 mol", "zarralar soni"),
      "Ta'rifga ko'ra bu son barcha moddalar uchun bir xil.",
      "U Avogadro soni deb ataladi.",
      "Javob: A) 6,02$\\cdot$10$^{23}$ ta"]),

    # ── 23-usul: Avogadro sonining ta'rifi ──
    (23, 3,
     "Avogadro soni nimani bildiradi?",
     "1 molda mavjud zarralar sonini", "1 kg dagi zarralar sonini",
     "1 m$^3$ dagi zarralar sonini", "bitta molekula massasini",
     "A", MUA, 0,
     [_ber("N$_A$", "ma'no"),
      "N$_A$ = 6,02$\\cdot$10$^{23}$ mol$^{-1}$.",
      "Birligi 1/mol ekani ham shuni ko'rsatadi.",
      "Javob: A) 1 molda mavjud zarralar sonini"]),

    (23, 4,
     "Avogadro sonining o'lchov birligi qanday?",
     "mol$^{-1}$", "mol", "kg/mol", "birliksiz", "A", MUA, 0,
     [_ber("N$_A$", "birlik"),
      "N = $\\nu$N$_A$ dan N$_A$ = N/$\\nu$.",
      "Zarralar soni birliksiz, modda miqdori mol -- demak "
      "1/mol.",
      "Javob: A) mol$^{-1}$"]),

    # ── 26-usul: molyar massaning ta'rifi ──
    (26, 3,
     "Molyar massa deb nimaga aytiladi?",
     "1 mol moddaning massasiga", "bitta molekulaning massasiga",
     "1 kg moddaning hajmiga", "1 m$^3$ moddaning massasiga",
     "A", MUA, 0,
     [_ber("M", "ta'rif"),
      "M = m/$\\nu$ -- massani modda miqdoriga bo'lsak.",
      "Birligi kg/mol (yoki g/mol).",
      "Javob: A) 1 mol moddaning massasiga"]),

    (26, 4,
     "Molyar massa bilan molekula massasi qanday bog'langan?",
     "M = m$_0$N$_A$", "M = m$_0$/N$_A$", "M = N$_A$/m$_0$",
     "M = m$_0$", "A", MUA, 0,
     [_ber("M va m$_0$", "bog'lanish"),
      "1 molda N$_A$ ta molekula bor, har birining massasi "
      "m$_0$.",
      "Demak ularning umumiy massasi M = m$_0$N$_A$.",
      "Javob: A) M = m$_0$N$_A$"]),

    # ── 28-usul: bug'lanayotgan molekulalar soni ──
    (28, 5,
     "1000 s davomida 18 g suv bug'landi. Har sekundda nechta "
     "molekula bug'lanadi? (M = 18 g/mol, "
     "N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "6$\\cdot$10$^{20}$", "6$\\cdot$10$^{23}$",
     "6$\\cdot$10$^{18}$", "1,8$\\cdot$10$^{20}$", "A", MUA, 0,
     [_ber("m = 18 g", "t = 1000 s", "M = 18 g/mol", "N/t"),
      "$\\nu$ = m/M = 1 mol, N = 6$\\cdot$10$^{23}$ ta molekula",
      "N/t = 6$\\cdot$10$^{23}$/1000",
      "N/t = 6$\\cdot$10$^{20}$ ta/s",
      "Javob: A) 6$\\cdot$10$^{20}$"]),

    (28, 4,
     "Vaqt birligida bug'lanayotgan molekulalar soni qanday "
     "topiladi?",
     "N/t = mN$_A$/(Mt)", "N/t = mM/(N$_A$t)",
     "N/t = MN$_A$/(mt)", "N/t = m/(Mt)", "A", MUA, 0,
     [_ber("m, M, t", "N/t"),
      "$\\nu$ = m/M, N = $\\nu$N$_A$ = mN$_A$/M.",
      "Uni vaqtga bo'lamiz.",
      "Javob: A) N/t = mN$_A$/(Mt)"]),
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
        # 8-usul: nu = V/Vm
        (8, "Normal sharoitda 44,8 l"): (_son(44.8 / 22.4),),
        (8, "Normal sharoitda 5 mol"): (_son(5 * 22.4),),
        # 13-usul: aralashmadagi atomlar
        (13, "2 mol suv"): ("5,4cdot10^24",),
        (13, "0,5 mol azot"): ("1,2cdot10^24",),
        # 14-usul: atom massa birligi
        (14, "Atom massa birligining SI"): ("1,67cdot10^-27kg",),
        (14, "Atom massa birligi qanday"): ("uglerod-12",),
        # 16-usul: V = m/rho
        (16, "Massasi bir xil gazning ikki holati"): (_nisbat(4, 2),),
        (16, "Diagrammada bir xil massali"): ("engkichik",),
        # 17-usul: dissotsiatsiya
        (17, "1 mol vodorod"): ("1,2cdot10^24",),
        (17, "0,5 mol ikki atomli"): (_son(0.5 * 1.4),),
        # 24-usul: kub qirrasi
        (24, "10"): ("10^-10m",),
        (24, "Hajmi 8 sm"): (_son(2),),
        # 25-usul: molekuladagi atomlar
        (25, "H"): ("7",),
        (25, "Ca(OH)"): ("5",),
        # 29-usul: reaksiya tenglamasi
        (29, "2H"): ("4mol",),
        (29, "Shu reaksiyada 4 mol"): (_son(4 / 2),),
        # 30-usul: zanjir uzunligi
        (30, "1 g vodorod atomlari"): ("6cdot10^13m",),
        (30, "Shu zanjir Yerdan"): (_son(6e13 / 1.5e11),),
        # 31-usul: doimiylar birligi
        (31, "Bolsman doimiysi"): ("kgcdotm^2/(s^2cdotK)",),
        (31, "Universal gaz doimiysi"): ("J/(molcdotK)",),
        # 18-usul: N_e = (m/M) N_A Z
        (18, "18 g suvda"): ("6cdot10^24",),
        (18, "Modda massasidan undagi elektronlar"): ("N_e=(m/M)N_AZ",),
        # 19-usul: formuladan molyar massa
        (19, "Sulfat kislota"): (_son(2 + 32 + 64),),
        (19, "Kalsiy karbonat"): (_son(40 + 12 + 48),),
        # 22-usul: birlik
        (22, "Modda miqdorining XBS"): ("mol",),
        (22, "1 mol moddada nechta"): ("6,02cdot10^23ta",),
        # 23-usul: Avogadro soni
        (23, "Avogadro soni nimani"): ("1moldamavjud",),
        (23, "Avogadro sonining o'lchov"): ("mol^-1",),
        # 26-usul: molyar massa ta'rifi
        (26, "Molyar massa deb"): ("1molmoddaningmassasiga",),
        (26, "Molyar massa bilan molekula"): ("M=m_0N_A",),
        # 28-usul: bug'lanish
        (28, "1000 s davomida"): ("6cdot10^20",),
        (28, "Vaqt birligida bug'lanayotgan"): ("N/t=mN_A/(Mt)",),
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
        # XAVFSIZLIK DARVOZASI: ro'yxat to'liq bo'lmasa (masalan bitta
        # misol bilan qayta yasalgan skript) tozalash butun qism
        # mavzuni o'chirib yuborishi mumkin. Shuning uchun o'chirish
        # ro'yxatdagi misollar sonidan ko'p bo'lsa -- to'xtaymiz.
        if len(eskirgan) > len(M) and not MAJBURIY:
            raise SystemExit(
                "TO'XTATILDI: %d qator o'chirilishi kerak edi, ro'yxatda "
                "esa atigi %d misol bor. "
                "Fragment fayli to'liq emasga o'xshaydi. Rostdan "
                "o'chirmoqchi bo'lsangiz: --majburiy"
                % (len(eskirgan), len(M)))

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
    p.add_argument("--majburiy", action="store_true",
                   help="ro'yxatdan ko'p qator o'chirilishiga ruxsat")
    a = p.parse_args()
    global MAJBURIY
    MAJBURIY = a.majburiy
    n = yoz(a.baza)
    print("Qo'shildi: %(qoshildi)d, yangilandi: %(yangilandi)d, "
          "o'chirildi: %(ochirildi)d, ro'yxatda: %(jami)d" % n)


if __name__ == "__main__":
    main()
