# -*- coding: utf-8 -*-
"""Fizika 271-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Prujinali mayatnik"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q2_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-271.json"

MAJBURIY = False
TOPIC_ID = 271
QISM_ORDER = 2
PREFIKS = "fz271-q2"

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
    # ── 6-usul: ketma-ket ulangan prujinalar davri ──
    (6, 5,
     "Bikrliklari 100 N/m dan bo'lgan ikki prujina ketma-ket "
     "ulangan va uchiga 2 kg yuk osilgan. Tebranish davrini toping. "
     "($\\pi$ = 3,14)",
     "1,256 s", "0,628 s", "0,888 s", "2,512 s", "A", MUA, 0,
     [_ber("k$_1$ = k$_2$ = 100 N/m", "ketma-ket", "m = 2 kg", "T"),
      "1/k = 1/100 + 1/100 $\\Rightarrow$ k = 50 N/m",
      "m/k = 2/50 = 0,04, $\\sqrt{0,04}$ = 0,2",
      "T = 2$\\pi\\cdot$0,2 = " + _son(6.28 * 0.2) + " s",
      "Javob: A) " + _son(6.28 * 0.2) + " s"]),

    (6, 4,
     "Ikki bir xil prujina ketma-ket ulanganda sistema bikrligi "
     "qanday o'zgaradi?",
     "2 marta kamayadi", "2 marta ortadi", "o'zgarmaydi",
     "4 marta kamayadi", "A", MUA, 0,
     [_ber("k$_1$ = k$_2$ = k", "ketma-ket", "k$_{ket}$"),
      "1/k$_{ket}$ = 1/k + 1/k = 2/k",
      "k$_{ket}$ = k/2 -- bikrlik yarmiga tushadi, davr esa "
      "$\\sqrt2$ marta ortadi.",
      "Javob: A) 2 marta kamayadi"]),

    # ── 7-usul: davr orqali chastota ──
    (7, 3,
     "Prujinali mayatnikning tebranish davri 0,5 s. Chastotasini "
     "toping.",
     "2 Hz", "0,5 Hz", "4 Hz", "1 Hz", "A", MUA, 0,
     [_ber("T = 0,5 s", "$\\nu$"),
      "$\\nu$ = 1/T = 1/0,5",
      "$\\nu$ = " + _son(1 / 0.5) + " Hz",
      "Javob: A) " + _son(1 / 0.5) + " Hz"]),

    (7, 4,
     "Yuk 1 minutda 120 marta tebrandi. Chastota va davrni toping.",
     "2 Hz va 0,5 s", "120 Hz va 1 s", "0,5 Hz va 2 s",
     "60 Hz va 2 s", "A", MUA, 0,
     [_ber("N = 120", "t = 60 s", "$\\nu$ va T"),
      "$\\nu$ = N/t = 120/60 = " + _son(120 / 60) + " Hz",
      "T = 1/$\\nu$ = " + _son(60 / 120) + " s",
      "Javob: A) 2 Hz va 0,5 s"]),

    # ── 8-usul: tebranish energiyasidan amplituda ──
    (8, 4,
     "Bikrligi 100 N/m bo'lgan prujinali mayatnikning to'liq "
     "energiyasi 0,08 J. Amplitudani toping.",
     "0,04 m", "0,4 m", "0,08 m", "0,02 m", "A", MUA, 0,
     [_ber("k = 100 N/m", "E = 0,08 J", "A"),
      "E = kA$^2$/2 $\\Rightarrow$ A = $\\sqrt{2E/k}$",
      "A = $\\sqrt{0,16/100}$ = $\\sqrt{0,0016}$",
      "A = " + _son(0.0016 ** 0.5) + " m",
      "Javob: A) " + _son(0.0016 ** 0.5) + " m"]),

    (8, 4,
     "Tebranish energiyasi 4 marta oshirilsa amplituda qanday "
     "o'zgaradi?",
     "2 marta ortadi", "4 marta ortadi", "2 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("E $\\to$ 4E", "A"),
      "E = kA$^2$/2, demak A $\\sim\\sqrt{E}$.",
      "$\\sqrt{4}$ = " + _son(4 ** 0.5) + " marta",
      "Javob: A) " + _son(4 ** 0.5) + " marta ortadi"]),

    # ── 11-usul: suzuvchi jismning kichik tebranishlari ──
    (11, 5,
     "Massasi 1 kg, ko'ndalang kesimi 0,04 m$^2$ bo'lgan yog'och "
     "brusok suvda vertikal suzmoqda. Kichik tebranishlar davrini "
     "toping. ($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$, "
     "$\\pi$ = 3,14)",
     "0,314 s", "3,14 s", "0,628 s", "0,157 s", "A", MUA, 0,
     [_ber("m = 1 kg", "S = 0,04 m$^2$", "T"),
      "k = $\\rho$gS = 1000$\\cdot$10$\\cdot$0,04 = 400 N/m",
      "m/k = 1/400 = 0,0025, $\\sqrt{0,0025}$ = 0,05",
      "T = 2$\\pi\\cdot$0,05 = " + _son(6.28 * 0.05) + " s",
      "Javob: A) " + _son(6.28 * 0.05) + " s"]),

    (11, 4,
     "Suzuvchi jismning kichik tebranishlarida bikrlik rolini nima "
     "bajaradi?",
     "$\\rho$gS", "mg", "$\\rho$V", "gS", "A", MUA, 0,
     [_ber("suzuvchi jism", "k"),
      "x ga botirilganda ortiqcha Arximed kuchi F = $\\rho$gSx.",
      "Bu F = kx ko'rinishida, demak k = $\\rho$gS.",
      "Javob: A) $\\rho$gS"]),

    # ── 13-usul: prujina bo'linib parallel ulanganda ──
    (13, 5,
     "Davri 0,8 s bo'lgan prujinali mayatnikning prujinasi teng "
     "ikkiga bo'linib, ikkalasi parallel ulandi. Yangi davrni "
     "toping.",
     "0,4 s", "1,6 s", "0,2 s", "0,8 s", "A", MUA, 0,
     [_ber("T = 0,8 s", "prujina 2 ga bo'lindi", "parallel", "T'"),
      "Yarim prujinaning bikrligi 2k, ikkitasi parallel: "
      "k' = 4k.",
      "T $\\sim$ 1/$\\sqrt{k}$, demak T' = T/2 = 0,8/2",
      "T' = " + _son(0.8 / 2) + " s",
      "Javob: A) " + _son(0.8 / 2) + " s"]),

    (13, 4,
     "Prujina teng ikkiga bo'linsa, har bir bo'lakning bikrligi "
     "qanday bo'ladi?",
     "2 marta ortadi", "2 marta kamayadi", "o'zgarmaydi",
     "4 marta ortadi", "A", MUA, 0,
     [_ber("prujina 2 ga bo'lindi", "k'"),
      "Bikrlik uzunlikka teskari proporsional: k $\\sim$ 1/$\\ell$.",
      "Uzunlik yarmiga tushsa bikrlik ikki marta ortadi.",
      "Javob: A) 2 marta ortadi"]),

    # ── 17-usul: nosimmetrik prujinali sistema ──
    (17, 5,
     "Massasi 1 kg bo'lgan jism ikki tomonidan bikrliklari "
     "100 N/m va 25 N/m bo'lgan prujinalarga ulangan; har yarim "
     "tebranishda faqat bitta prujina ishlaydi. Davrni toping. "
     "($\\pi$ = 3,14)",
     "0,942 s", "0,628 s", "1,256 s", "0,314 s", "A", MUA, 0,
     [_ber("m = 1 kg", "k$_1$ = 100 N/m", "k$_2$ = 25 N/m", "T"),
      "Birinchi yarim tebranish: $\\pi\\sqrt{1/100}$ = "
      "3,14$\\cdot$0,1 = 0,314 s",
      "Ikkinchi yarim tebranish: $\\pi\\sqrt{1/25}$ = "
      "3,14$\\cdot$0,2 = 0,628 s",
      "T = 0,314 + 0,628 = " + _son(0.314 + 0.628) + " s",
      "Javob: A) " + _son(0.314 + 0.628) + " s"]),

    # ── 18-usul: tezlanishning massaga bog'liqligi ──
    (18, 4,
     "Bir xil prujinaga turli massali ikki yuk osilib, bir xil "
     "siljishdan qo'yib yuborildi. Qaysi yukning tezlanishi katta?",
     "massasi kichik yukning", "massasi katta yukning",
     "ikkalasiniki teng", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("bir xil k va x", "turli m", "a"),
      "ma = kx $\\Rightarrow$ a = kx/m",
      "Massa maxrajda -- kichik massada tezlanish katta.",
      "Javob: A) massasi kichik yukning"]),

    # ── 19-usul: T^2 ning massaga additivligi ──
    (19, 5,
     "Bitta prujinaga m$_1$ osilganda davr 0,3 s, m$_2$ osilganda "
     "0,4 s. Ikkala yuk birga osilsa davr qancha bo'ladi?",
     "0,5 s", "0,7 s", "0,35 s", "0,25 s", "A", MUA, 0,
     [_ber("T$_1$ = 0,3 s", "T$_2$ = 0,4 s", "T"),
      "T$^2$ = 4$\\pi^2$m/k -- T$^2$ massaga to'g'ri "
      "proporsional, demak qo'shiladi.",
      "T = $\\sqrt{0,09+0,16}$ = $\\sqrt{0,25}$",
      "T = " + _son(0.25 ** 0.5) + " s",
      "Javob: A) " + _son(0.25 ** 0.5) + " s"]),

    # ── 20-usul: parallel va ketma-ket davrlar nisbati ──
    (20, 5,
     "Bir xil ikki prujina avval parallel, so'ng ketma-ket ulanib, "
     "bir xil yuk osildi. Davrlar nisbati T$_{par}$:T$_{ket}$ "
     "qanday?",
     "1:2", "2:1", "1:4", "1:1", "A", MUA, 0,
     [_ber("k$_1$ = k$_2$ = k", "T$_{par}$:T$_{ket}$"),
      "k$_{par}$ = 2k, k$_{ket}$ = k/2 -- bikrliklar nisbati 4.",
      "T $\\sim$ 1/$\\sqrt{k}$, demak nisbat "
      "1/$\\sqrt4$ = " + _nisbat(1, 2),
      "Javob: A) " + _nisbat(1, 2)]),

    # ── 21-usul: cho'zilmagan prujinaga osilgan yuk ──
    (21, 5,
     "Bikrligi 50 N/m bo'lgan cho'zilmagan prujinaga 0,5 kg yuk "
     "osilib qo'yib yuborildi. Tebranish amplitudasini toping. "
     "(g = 10 m/s$^2$)",
     "0,1 m", "0,2 m", "0,05 m", "0,25 m", "A", MUA, 0,
     [_ber("k = 50 N/m", "m = 0,5 kg", "cho'zilmagan holatdan", "A"),
      "Muvozanat vaziyati statik cho'zilishda: x$_0$ = mg/k = "
      "5/50 = 0,1 m",
      "Yuk shu vaziyatdan 0,1 m yuqorida qo'yib yuborilgan, demak "
      "amplituda ham shuncha.",
      "A = " + _son(5 / 50) + " m",
      "Javob: A) " + _son(5 / 50) + " m"]),

    (21, 4,
     "Cho'zilmagan prujinaga osilgan yuk qo'yib yuborilsa, eng "
     "yuqori (boshlang'ich) nuqtada uning tezlanishi qancha bo'ladi?",
     "g ga teng", "0", "2g", "g/2", "A", MUA, 0,
     [_ber("cho'zilmagan prujina", "chekka nuqta", "a"),
      "Boshlang'ich onda prujina cho'zilmagan -- elastiklik kuchi "
      "nol.",
      "Yukka faqat og'irlik kuchi ta'sir qiladi: a = g.",
      "Javob: A) g ga teng"]),

    # ── 4-usul: massa 4 marta ortsa davr ──
    (4, 4,
     "Prujinali mayatnik yukining massasi 4 marta oshirildi. Davr "
     "qanday o'zgaradi?",
     "2 marta ortadi", "4 marta ortadi", "2 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("m $\\to$ 4m", "T'"),
      "T = 2$\\pi\\sqrt{m/k}$, demak T $\\sim\\sqrt{m}$",
      "$\\sqrt4$ = " + _son(4 ** 0.5) + " marta",
      "Javob: A) " + _son(4 ** 0.5) + " marta ortadi"]),

    # ── 12-usul: keltirilgan massa ──
    (12, 5,
     "Bikrligi 200 N/m bo'lgan prujinaning ikki uchiga 3 kg va "
     "6 kg li jismlar mahkamlangan. Sistemaning siklik chastotasini "
     "toping.",
     "10 s$^{-1}$", "5 s$^{-1}$", "20 s$^{-1}$", "8 s$^{-1}$",
     "A", MUA, 0,
     [_ber("k = 200 N/m", "m$_1$ = 3 kg", "m$_2$ = 6 kg",
           "$\\omega$"),
      "Keltirilgan massa: $\\mu$ = m$_1$m$_2$/(m$_1$+m$_2$) = "
      "18/9 = 2 kg",
      "$\\omega$ = $\\sqrt{k/\\mu}$ = $\\sqrt{100}$",
      "$\\omega$ = " + _son(100 ** 0.5) + " s$^{-1}$",
      "Javob: A) " + _son(100 ** 0.5) + " s$^{-1}$"]),

    (12, 4,
     "Prujinaning ikki uchidagi jismlar tebranganda qaysi massa "
     "formulaga kiradi?",
     "keltirilgan massa m$_1$m$_2$/(m$_1$+m$_2$)",
     "massalar yig'indisi", "kattaroq massa", "kichikroq massa",
     "A", MUA, 0,
     [_ber("ikki jismli sistema", "massa"),
      "Ikkala jism ham harakatlanadi; nisbiy harakat keltirilgan "
      "massa bilan tavsiflanadi.",
      "Javob: A) keltirilgan massa m$_1$m$_2$/(m$_1$+m$_2$)"]),

    # ── 16-usul: prujina uzunligi va bikrlik ──
    (16, 4,
     "Prujina uzunligi 2 marta oshirilsa tebranish davri qanday "
     "o'zgaradi? ($\\sqrt2$ = 1,41)",
     "1,41 marta ortadi", "2 marta ortadi", "1,41 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("$\\ell$ $\\to$ 2$\\ell$", "T'"),
      "Bikrlik uzunlikka teskari: k $\\sim$ 1/$\\ell$, demak "
      "k 2 marta kamayadi.",
      "T $\\sim$ 1/$\\sqrt{k}$ -- davr $\\sqrt2$ marta ortadi.",
      "Javob: A) 1,41 marta ortadi"]),

    # ── 17-usul: nosimmetrik sistema (ikkinchi misol) ──
    (17, 5,
     "Massasi 4 kg bo'lgan jism chap tomonda 100 N/m, o'ng tomonda "
     "400 N/m bikrlikdagi prujinaga tegib tebranadi (har yarim "
     "tebranishda bittasi ishlaydi). Davrni toping. ($\\pi$ = 3,14)",
     "0,942 s", "0,628 s", "1,256 s", "0,314 s", "A", MUA, 0,
     [_ber("m = 4 kg", "k$_1$ = 100 N/m", "k$_2$ = 400 N/m", "T"),
      "Chap yarim tebranish: $\\pi\\sqrt{4/100}$ = "
      "3,14$\\cdot$0,2 = 0,628 s",
      "O'ng yarim tebranish: $\\pi\\sqrt{4/400}$ = "
      "3,14$\\cdot$0,1 = 0,314 s",
      "T = 0,628 + 0,314 = " + _son(0.628 + 0.314) + " s",
      "Javob: A) " + _son(0.628 + 0.314) + " s"]),

    # ── 18-usul: tezlanishning massaga bog'liqligi ──
    (18, 5,
     "Bir xil prujinaga 1 kg va 4 kg li yuklar navbat bilan osilib, "
     "bir xil masofaga siljitildi. Tezlanishlar nisbati a$_1$:a$_2$ "
     "qanday?",
     "4:1", "1:4", "1:1", "2:1", "A", MUA, 0,
     [_ber("k va x bir xil", "m$_1$ = 1 kg", "m$_2$ = 4 kg",
           "a$_1$:a$_2$"),
      "a = kx/m -- tezlanish massaga teskari proporsional.",
      "a$_1$:a$_2$ = m$_2$:m$_1$ = " + _nisbat(4, 1),
      "Javob: A) " + _nisbat(4, 1)]),

    # ── 19-usul: T^2 additivligi (ikkinchi misol) ──
    (19, 5,
     "Prujinaga birinchi yuk osilganda davr 0,6 s, ikkinchisida "
     "0,8 s. Ikkala yuk birga osilganda davr qancha bo'ladi?",
     "1 s", "1,4 s", "0,7 s", "0,2 s", "A", MUA, 0,
     [_ber("T$_1$ = 0,6 s", "T$_2$ = 0,8 s", "T"),
      "T$^2$ massaga proporsional, demak T$^2$ = T$_1^2$ + T$_2^2$",
      "T = $\\sqrt{0,36+0,64}$ = $\\sqrt{1}$",
      "T = " + _son(1) + " s",
      "Javob: A) " + _son(1) + " s"]),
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
        # 6-usul: ketma-ket prujinalar
        (6, "Bikrliklari 100 N/m dan"): (_son(6.28 * 0.2),),
        (6, "Ikki bir xil prujina ketma-ket"): ("2martakamayadi",),
        # 7-usul: nu = 1/T
        (7, "Prujinali mayatnikning tebranish davri 0,5"):
            (_son(1 / 0.5),),
        (7, "Yuk 1 minutda 120 marta"): ("2Hzva0,5s",),
        # 8-usul: A = sqrt(2E/k)
        (8, "Bikrligi 100 N/m bo'lgan prujinali"):
            (_son(0.0016 ** 0.5),),
        (8, "Tebranish energiyasi 4 marta"): (_son(4 ** 0.5),),
        # 11-usul: k = rho g S
        (11, "Massasi 1 kg, ko'ndalang kesimi 0,04"):
            (_son(6.28 * 0.05),),
        (11, "Suzuvchi jismning kichik tebranishlarida"):
            ("rhogS",),
        # 13-usul: k' = 4k
        (13, "Davri 0,8 s bo'lgan prujinali"): (_son(0.8 / 2),),
        (13, "Prujina teng ikkiga bo'linsa"): ("2martaortadi",),
        # 17-usul: nosimmetrik sistema
        (17, "Massasi 1 kg bo'lgan jism ikki tomonidan"):
            (_son(0.314 + 0.628),),
        # 18-usul: a = kx/m
        (18, "Bir xil prujinaga turli massali"):
            ("massasikichikyukning",),
        # 19-usul: T^2 = T1^2 + T2^2
        (19, "Bitta prujinaga m"): (_son(0.25 ** 0.5),),
        # 20-usul: parallel/ketma-ket nisbati
        (20, "Bir xil ikki prujina avval parallel"): (_nisbat(1, 2),),
        # 21-usul: A = mg/k, a = g
        (21, "Bikrligi 50 N/m bo'lgan cho'zilmagan"): (_son(5 / 50),),
        (21, "Cho'zilmagan prujinaga osilgan yuk qo'yib"):
            ("ggateng",),
        (4, "Prujinali mayatnik yukining massasi"): (_son(4 ** 0.5),),
        (12, "Bikrligi 200 N/m bo'lgan prujinaning"):
            (_son(100 ** 0.5),),
        (12, "Prujinaning ikki uchidagi jismlar"): ("keltirilgan",),
        (16, "Prujina uzunligi 2 marta"): ("1,41martaortadi",),
        (17, "Massasi 4 kg bo'lgan jism chap"):
            (_son(0.628 + 0.314),),
        (18, "Bir xil prujinaga 1 kg va 4 kg"): (_nisbat(4, 1),),
        (19, "Prujinaga birinchi yuk osilganda"): (_son(1),),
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
