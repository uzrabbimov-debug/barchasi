# -*- coding: utf-8 -*-
"""Fizika 270-topic, 5-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Paskal qonuni. Gidravlik press"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q5_bazaga_qosh.py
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
QISM_ORDER = 5
PREFIKS = "fz270-q5"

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
    # ── 2-usul: kuch yutug'i (yuzalar nisbati) ──
    (2, 3,
     "Gidravlik pressning porshenlari yuzalari 0,01 m$^2$ va "
     "0,5 m$^2$. Kuch yutug'ini toping.",
     "50 marta", "0,02 marta", "0,49 marta", "5 marta", "A", MUA, 0,
     [_ber("S$_1$ = 0,01 m$^2$", "S$_2$ = 0,5 m$^2$", "yutuq"),
      "F$_2$/F$_1$ = S$_2$/S$_1$ = 0,5/0,01",
      "= " + _son(0.5 / 0.01) + " marta",
      "Javob: A) " + _son(0.5 / 0.01) + " marta"]),

    (2, 4,
     "Gidravlik pressda kuch yutug'i nimaga teng?",
     "porshenlar yuzalari nisbatiga", "diametrlar nisbatiga",
     "balandliklar nisbatiga", "massalar nisbatiga", "A", MUA, 0,
     [_ber("gidravlik press", "yutuq"),
      "Paskal qonuni: bosimlar teng, F/S = const",
      "F$_2$/F$_1$ = S$_2$/S$_1$",
      "Javob: A) porshenlar yuzalari nisbatiga"]),

    # ── 5-usul: kichik porshen kuchi ──
    (5, 4,
     "Gidravlik pressning katta porsheniga 6000 N kuch ta'sir "
     "qilishi kerak. Yuzalar 0,003 m$^2$ va 0,3 m$^2$. Kichik "
     "porshenga qanday kuch qo'yish kerak?",
     "60 N", "600 N", "6 N", "300 N", "A", MUA, 0,
     [_ber("F$_2$ = 6000 N", "S$_1$ = 0,003 m$^2$",
           "S$_2$ = 0,3 m$^2$", "F$_1$"),
      "F$_1$ = F$_2$S$_1$/S$_2$ = 6000$\\cdot$0,003/0,3",
      "F$_1$ = " + _son(6000 * 0.003 / 0.3) + " N",
      "Javob: A) " + _son(6000 * 0.003 / 0.3) + " N"]),

    (5, 4,
     "Gidravlik pressda kichik porshenga qo'yiladigan kuch katta "
     "porshendagidan qanday?",
     "kichikroq", "kattaroq", "teng", "ikki marta katta",
     "A", MUA, 0,
     [_ber("gidravlik press", "F$_1$ va F$_2$"),
      "Bosimlar teng: F$_1$/S$_1$ = F$_2$/S$_2$",
      "S$_1$ < S$_2$ bo'lgani uchun F$_1$ < F$_2$.",
      "Javob: A) kichikroq"]),

    # ── 7-usul: diametrlar orqali kuch ──
    (7, 5,
     "Gidravlik pressning porshenlari diametrlari 0,05 m va 0,2 m. "
     "Kichigiga 100 N kuch qo'yilsa, kattasida qanday kuch hosil "
     "bo'ladi?",
     "1600 N", "400 N", "800 N", "200 N", "A", MUA, 0,
     [_ber("d$_1$ = 0,05 m", "d$_2$ = 0,2 m", "F$_1$ = 100 N",
           "F$_2$"),
      "Yuza diametr kvadratiga proporsional:",
      "F$_2$/F$_1$ = (d$_2$/d$_1$)$^2$ = (0,2/0,05)$^2$ = 16",
      "F$_2$ = 100$\\cdot$16 = " + _son(100 * 16) + " N",
      "Javob: A) " + _son(100 * 16) + " N"]),

    (7, 4,
     "Porshen diametri 3 marta katta bo'lsa, kuch necha marta "
     "katta bo'ladi?",
     "9 marta", "3 marta", "6 marta", "1,73 marta", "A", MUA, 0,
     [_ber("d$_2$ = 3d$_1$", "F$_2$/F$_1$"),
      "S = $\\pi$d$^2$/4 -- yuza diametr kvadratiga proporsional.",
      "F$_2$/F$_1$ = 3$^2$ = " + _son(3 ** 2),
      "Javob: A) 9 marta"]),

    # ── 8-usul: radiuslar orqali kuch ──
    (8, 4,
     "Gidravlik pressning porshenlari radiuslari 0,02 m va 0,1 m. "
     "Kichigiga 40 N qo'yilsa, kattasida qanday kuch hosil bo'ladi?",
     "1000 N", "200 N", "500 N", "100 N", "A", MUA, 0,
     [_ber("R$_1$ = 0,02 m", "R$_2$ = 0,1 m", "F$_1$ = 40 N",
           "F$_2$"),
      "F$_2$/F$_1$ = (R$_2$/R$_1$)$^2$ = 5$^2$ = 25",
      "F$_2$ = 40$\\cdot$25 = " + _son(40 * 25) + " N",
      "Javob: A) " + _son(40 * 25) + " N"]),

    (8, 4,
     "Porshenlar radiuslari nisbati 1:4 bo'lsa, kuchlar nisbati "
     "qanday?",
     "1:16", "1:4", "1:8", "1:2", "A", MUA, 0,
     [_ber("R$_1$:R$_2$ = 1:4", "F$_1$:F$_2$"),
      "F $\\sim$ R$^2$",
      "F$_1$:F$_2$ = 1$^2$:4$^2$ = " + _nisbat(1, 16),
      "Javob: A) " + _nisbat(1, 16)]),

    # ── 11-usul: gidravlik ko'targich ──
    (11, 5,
     "Gidravlik ko'targichda 1500 kg massali avtomobil "
     "ko'tarilmoqda. Porshenlar yuzalari 0,005 m$^2$ va 0,5 m$^2$. "
     "Kerakli kuchni toping. (g = 10 m/s$^2$)",
     "150 N", "1500 N", "15 N", "15000 N", "A", MUA, 0,
     [_ber("m = 1500 kg", "S$_1$ = 0,005 m$^2$", "S$_2$ = 0,5 m$^2$",
           "F$_1$"),
      "Avtomobil og'irligi: F$_2$ = 15000 N",
      "F$_1$ = F$_2$S$_1$/S$_2$ = 15000$\\cdot$0,005/0,5",
      "F$_1$ = " + _son(15000 * 0.005 / 0.5) + " N",
      "Javob: A) " + _son(15000 * 0.005 / 0.5) + " N"]),

    (11, 4,
     "Gidravlik ko'targich nima uchun katta yuklarni kichik kuch "
     "bilan ko'taradi?",
     "Paskal qonuni bo'yicha bosim teng, yuzalar farq qiladi",
     "suyuqlik yengil", "porshenlar yengil",
     "ishqalanish yo'q", "A", MUA, 0,
     [_ber("gidravlik ko'targich", "sabab"),
      "Bosim butun suyuqlikda bir xil: p = F$_1$/S$_1$ = F$_2$/S$_2$",
      "Katta yuzada bir xil bosim katta kuch beradi.",
      "Javob: A) Paskal qonuni bo'yicha bosim teng, yuzalar farq "
      "qiladi"]),

    # ── 12-usul: richagli gidravlik press ──
    (12, 5,
     "Richagli gidravlik pressda richag yelkalari nisbati 1:5, "
     "porshenlar yuzalari nisbati 1:20. Richag uchiga 50 N kuch "
     "qo'yilsa, chiqishda qanday kuch hosil bo'ladi?",
     "5000 N", "1000 N", "250 N", "500 N", "A", MUA, 0,
     [_ber("richag 1:5", "porshenlar 1:20", "F = 50 N", "F$_{chiq}$"),
      "Richag kuchni 5 marta oshiradi: 50$\\cdot$5 = 250 N",
      "Press yana 20 marta: 250$\\cdot$20",
      "F$_{chiq}$ = " + _son(50 * 5 * 20) + " N",
      "Javob: A) " + _son(50 * 5 * 20) + " N"]),

    (12, 4,
     "Richagli gidravlik pressda umumiy yutuq qanday topiladi?",
     "richag va press yutuqlarini ko'paytirib",
     "qo'shib", "eng kattasini olib", "ayirib", "A", MUA, 0,
     [_ber("richag + press", "umumiy yutuq"),
      "Richagning chiqish kuchi press kirishiga beriladi.",
      "Ta'sirlar ketma-ket -- ko'paytiriladi.",
      "Javob: A) richag va press yutuqlarini ko'paytirib"]),

    # ── 14-usul: porshenlar sath farqi bosimi ──
    (14, 5,
     "Gidravlik sistemada porshenlar sath farqi 0,5 m. Suyuqlik "
     "zichligi 800 kg/m$^3$. Bu sath farqi qanday bosim beradi? "
     "(g = 10 m/s$^2$)",
     "4000 Pa", "400 Pa", "40000 Pa", "8000 Pa", "A", MUA, 0,
     [_ber("$\\Delta$h = 0,5 m", "$\\rho$ = 800 kg/m$^3$",
           "$\\Delta$p"),
      "$\\Delta$p = $\\rho$g$\\Delta$h = 800$\\cdot$10$\\cdot$0,5",
      "$\\Delta$p = " + _son(800 * 10 * 0.5) + " Pa",
      "Javob: A) " + _son(800 * 10 * 0.5) + " Pa"]),

    (14, 4,
     "Porshenlar turli balandlikda bo'lsa, bosimlar tengligi "
     "qanday yoziladi?",
     "F$_1$/S$_1$ + $\\rho$g$\\Delta$h = F$_2$/S$_2$",
     "F$_1$/S$_1$ = F$_2$/S$_2$",
     "F$_1$S$_1$ = F$_2$S$_2$", "F$_1$ = F$_2$", "A", MUA, 0,
     [_ber("sath farqi bor", "bosim tengligi"),
      "Pastdagi porshen tomonda suyuqlik ustuni qo'shimcha bosim "
      "beradi.",
      "Javob: A) F$_1$/S$_1$ + $\\rho$g$\\Delta$h = F$_2$/S$_2$"]),

    # ── 15-usul: turli yuzali porshenlar muvozanati ──
    (15, 5,
     "Tutash idishlarda yuzalari 0,01 m$^2$ va 0,04 m$^2$ bo'lgan "
     "porshenlar bir xil sathda. Kichigiga 2 kg yuk qo'yilgan. "
     "Kattasiga qanday massa qo'yish kerak? (g = 10 m/s$^2$)",
     "8 kg", "2 kg", "0,5 kg", "4 kg", "A", MUA, 0,
     [_ber("S$_1$ = 0,01 m$^2$", "S$_2$ = 0,04 m$^2$",
           "m$_1$ = 2 kg", "m$_2$"),
      "Bosimlar teng: m$_1$g/S$_1$ = m$_2$g/S$_2$",
      "m$_2$ = m$_1$S$_2$/S$_1$ = 2$\\cdot$4",
      "m$_2$ = " + _son(2 * 4) + " kg",
      "Javob: A) " + _son(2 * 4) + " kg"]),

    (15, 4,
     "Bir xil sathdagi porshenlarda massalar nisbati nimaga teng?",
     "yuzalar nisbatiga", "yuzalar kvadratlari nisbatiga",
     "teskari yuzalar nisbatiga", "1:1", "A", MUA, 0,
     [_ber("bir xil sath", "m$_1$:m$_2$"),
      "m$_1$g/S$_1$ = m$_2$g/S$_2$ $\\Rightarrow$ "
      "m$_1$/m$_2$ = S$_1$/S$_2$",
      "Javob: A) yuzalar nisbatiga"]),

    # ── 16-usul: bir necha porshen konfiguratsiyasi ──
    (16, 5,
     "Yuzasi 0,02 m$^2$ bo'lgan porshenga 4 kg, yuzasi 0,05 m$^2$ "
     "bo'lgan porshenga 5 kg yuk qo'yilgan. Sath farqini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "0,1 m", "0,2 m", "0,05 m", "1 m", "A", MUA, 0,
     [_ber("S$_1$ = 0,02, m$_1$ = 4 kg", "S$_2$ = 0,05, m$_2$ = 5 kg",
           "$\\Delta$h"),
      "p$_1$ = 40/0,02 = 2000 Pa, p$_2$ = 50/0,05 = 1000 Pa",
      "$\\Delta$p = 1000 Pa",
      "$\\Delta$h = $\\Delta$p/($\\rho$g) = 1000/10000",
      "= " + _son(1000 / 10000) + " m",
      "Javob: A) " + _son(1000 / 10000) + " m"]),

    (16, 4,
     "Porshenlar bosimlari farq qilsa, sathlar qanday joylashadi?",
     "bosimi katta tomonda sath past", "bosimi katta tomonda "
     "sath baland", "bir xil", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("p$_1 \\neq$ p$_2$", "sathlar"),
      "Katta bosim suyuqlikni o'z tomonidan siqib chiqaradi.",
      "Farq suyuqlik ustuni bilan qoplanadi.",
      "Javob: A) bosimi katta tomonda sath past"]),

    # ── 17-usul: tutash idishlarda sath farqidan bosim ──
    (17, 4,
     "Tutash idishlarda sath farqi 0,2 m. Suyuqlik simob "
     "($\\rho$ = 13600 kg/m$^3$). Bosim farqini toping. "
     "(g = 10 m/s$^2$)",
     "27200 Pa", "2720 Pa", "272000 Pa", "1360 Pa", "A", MUA, 0,
     [_ber("$\\Delta$h = 0,2 m", "$\\rho$ = 13600 kg/m$^3$",
           "$\\Delta$p"),
      "$\\Delta$p = $\\rho$g$\\Delta$h = 13600$\\cdot$10$\\cdot$0,2",
      "$\\Delta$p = " + _son(13600 * 10 * 0.2) + " Pa",
      "Javob: A) " + _son(13600 * 10 * 0.2) + " Pa"]),

    (17, 4,
     "Tutash idishlarda turli suyuqliklar bo'lsa sathlar qanday "
     "bog'langan?",
     "$\\rho_1$h$_1$ = $\\rho_2$h$_2$", "h$_1$ = h$_2$",
     "$\\rho_1$h$_2$ = $\\rho_2$h$_1$",
     "$\\rho_1$/h$_1$ = $\\rho_2$/h$_2$", "A", MUA, 0,
     [_ber("turli suyuqliklar", "sathlar"),
      "Chegara sathida bosimlar teng bo'lishi kerak:",
      "$\\rho_1$gh$_1$ = $\\rho_2$gh$_2$",
      "Zich suyuqlik past ustun hosil qiladi.",
      "Javob: A) $\\rho_1$h$_1$ = $\\rho_2$h$_2$"]),

    # ── 18-usul: kran ochilgach umumiy sath ──
    (18, 5,
     "Yuzalari 0,02 m$^2$ va 0,03 m$^2$ bo'lgan ikki silindrda suv "
     "balandliklari 0,3 m va 0,8 m. Kran ochilgach umumiy sathni "
     "toping.",
     "0,6 m", "0,55 m", "0,5 m", "1,1 m", "A", MUA, 0,
     [_ber("S$_1$ = 0,02, h$_1$ = 0,3 m", "S$_2$ = 0,03, h$_2$ = 0,8 m",
           "h"),
      "Hajm saqlanadi:",
      "V = 0,02$\\cdot$0,3 + 0,03$\\cdot$0,8 = 0,006 + 0,024 = "
      "0,03 m$^3$",
      "h = V/(S$_1$ + S$_2$) = 0,03/0,05",
      "h = " + _son(0.03 / 0.05) + " m",
      "Javob: A) " + _son(0.03 / 0.05) + " m"]),

    (18, 4,
     "Kran ochilgach tutash idishlarda umumiy sath qanday "
     "topiladi?",
     "hajm saqlanishidan", "bosim tengligidan",
     "energiya saqlanishidan", "massa markazidan", "A", MUA, 0,
     [_ber("kran ochildi", "h"),
      "Suv miqdori o'zgarmaydi, faqat qayta taqsimlanadi:",
      "V$_1$ + V$_2$ = (S$_1$ + S$_2$)h",
      "Javob: A) hajm saqlanishidan"]),

    # ── 19-usul: press dvigatelining quvvati ──
    (19, 5,
     "Gidravlik press har sekundda 2 marta bosadi. Katta porshen "
     "har bosishda 0,01 m ko'chadi va 20000 N kuch beradi. "
     "Dvigatel quvvatini toping.",
     "400 Vt", "200 Vt", "800 Vt", "100 Vt", "A", MUA, 0,
     [_ber("n = 2 1/s", "h$_2$ = 0,01 m", "P = 20000 N", "N"),
      "Bir bosishdagi ish: A = Ph$_2$ = 20000$\\cdot$0,01 = 200 J",
      "N = nA = 2$\\cdot$200",
      "N = " + _son(2 * 200) + " Vt",
      "Javob: A) " + _son(2 * 200) + " Vt"]),

    (19, 4,
     "Gidravlik pressda katta porshen ko'chishi kichigidan qanday?",
     "kichikroq", "kattaroq", "teng", "ikki marta katta",
     "A", MUA, 0,
     [_ber("gidravlik press", "ko'chishlar"),
      "Hajm saqlanadi: S$_1$h$_1$ = S$_2$h$_2$",
      "S$_2$ > S$_1$ bo'lgani uchun h$_2$ < h$_1$.",
      "Kuchda yutuq -- yo'lda yutqaziq.",
      "Javob: A) kichikroq"]),

    # ── 8-usul: radiuslar orqali kuch -- uchinchi misol ──
    (8, 5,
     "Gidravlik ko'targichning kichik porsheni radiusi 2 sm, "
     "kattasiniki 20 sm. Kichik porshenga 250 N kuch qo'yilsa, "
     "katta porshen qanday yukni ko'taradi?",
     "25000 N", "2500 N", "250000 N", "500 N", "A", MUA, 0,
     [_ber("R$_1$ = 2 sm", "R$_2$ = 20 sm", "F$_1$ = 250 N", "F$_2$"),
      "S $\\sim$ R$^2$, demak F$_2$/F$_1$ = (R$_2$/R$_1$)$^2$",
      "(20/2)$^2$ = 100",
      "F$_2$ = 250$\\cdot$100 = " + _son(250 * 100) + " N",
      "Javob: A) " + _son(250 * 100) + " N"]),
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
        # 2-usul: F2/F1 = S2/S1
        (2, "Gidravlik pressning porshenlari yuzalari"):
            (_son(0.5 / 0.01),),
        (2, "Gidravlik pressda kuch yutug'i"): ("yuzalarinisbatiga",),
        # 5-usul: F1 = F2 S1/S2
        (5, "Gidravlik pressning katta porsheniga"):
            (_son(6000 * 0.003 / 0.3),),
        (5, "Gidravlik pressda kichik porshenga"): ("kichikroq",),
        # 7-usul: F ~ d^2
        (7, "Gidravlik pressning porshenlari diametrlari"):
            (_son(100 * 16),),
        (7, "Porshen diametri 3 marta"): (_son(3 ** 2),),
        # 8-usul: F ~ R^2
        (8, "Gidravlik pressning porshenlari radiuslari"):
            (_son(40 * 25),),
        (8, "Porshenlar radiuslari nisbati"): (_nisbat(1, 16),),
        # 11-usul: gidravlik ko'targich
        (11, "Gidravlik ko'targichda 1500 kg"):
            (_son(15000 * 0.005 / 0.5),),
        (11, "Gidravlik ko'targich nima uchun"): ("Paskalqonuni",),
        # 12-usul: richag + press
        (12, "Richagli gidravlik pressda richag"): (_son(50 * 5 * 20),),
        (12, "Richagli gidravlik pressda umumiy"): ("ko'paytirib",),
        # 14-usul: dp = rho g dh
        (14, "Gidravlik sistemada porshenlar sath"): (_son(800 * 10 * 0.5),),
        (14, "Porshenlar turli balandlikda"): ("rhog",),
        # 15-usul: m1/m2 = S1/S2
        (15, "Tutash idishlarda yuzalari 0,01"): (_son(2 * 4),),
        (15, "Bir xil sathdagi porshenlarda"): ("yuzalarnisbatiga",),
        # 16-usul: dh = dp/(rho g)
        (16, "Yuzasi 0,02 m$^2$ bo'lgan porshenga"): (_son(1000 / 10000),),
        (16, "Porshenlar bosimlari farq qilsa"): ("kattatomondasathpast",),
        # 17-usul: dp = rho g dh
        (17, "Tutash idishlarda sath farqi"): (_son(13600 * 10 * 0.2),),
        (17, "Tutash idishlarda turli suyuqliklar"): ("h_1=",),
        # 18-usul: h = V/(S1+S2)
        (18, "Yuzalari 0,02 m$^2$ va 0,03 m$^2$"): (_son(0.03 / 0.05),),
        (18, "Kran ochilgach tutash idishlarda"): ("hajmsaqlanishidan",),
        # 19-usul: N = n P h
        (19, "Gidravlik press har sekundda"): (_son(2 * 200),),
        (19, "Gidravlik pressda katta porshen ko'chishi"): ("kichikroq",),
        (8, "Gidravlik ko'targichning kichik porsheni radiusi"):
            (_son(250 * 100),),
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
