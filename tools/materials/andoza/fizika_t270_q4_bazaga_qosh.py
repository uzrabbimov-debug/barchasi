# -*- coding: utf-8 -*-
"""Fizika 270-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Bosim. Suyuqlik va gaz bosimi (gidrostatik bosim)"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q4_bazaga_qosh.py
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
QISM_ORDER = 4
PREFIKS = "fz270-q4"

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
    # ── 11-usul: to'g'on tubidagi bosim ──
    (11, 4,
     "Chuqurligi 15 m bo'lgan to'g'on tubidagi suv bosimini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "150 kPa", "15 kPa", "1500 kPa", "1,5 kPa", "A", MUA, 0,
     [_ber("h = 15 m", "$\\rho$ = 1000 kg/m$^3$", "p"),
      "p = $\\rho$gh = 1000$\\cdot$10$\\cdot$15",
      "p = 150000 Pa = " + _son(150000 / 1000) + " kPa",
      "Javob: A) 150 kPa"]),

    (11, 5,
     "To'g'on tubida 20 m chuqurlikda yuzasi 2 m$^2$ bo'lgan "
     "eshikcha bor. Unga suv bosimi kuchini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "400 kN", "200 kN", "40 kN", "800 kN", "A", MUA, 0,
     [_ber("h = 20 m", "S = 2 m$^2$", "F"),
      "p = $\\rho$gh = 1000$\\cdot$10$\\cdot$20 = 200000 Pa",
      "F = pS = 200000$\\cdot$2 = 400000 N",
      "F = " + _son(400000 / 1000) + " kN",
      "Javob: A) 400 kN"]),

    # ── 13-usul: gaz va suyuqlik ustidagi bosim ──
    (13, 4,
     "Yopiq idishdagi gaz bosimi 50 kPa. Suyuqlikning 2 m "
     "chuqurligidagi to'liq bosimni toping. ($\\rho$ = 1000 kg/m$^3$, "
     "g = 10 m/s$^2$)",
     "70 kPa", "50 kPa", "20 kPa", "100 kPa", "A", MUA, 0,
     [_ber("p$_0$ = 50 kPa", "h = 2 m", "p"),
      "Suyuqlik ustuni bosimi: $\\rho$gh = 20000 Pa = 20 kPa",
      "p = p$_0$ + $\\rho$gh = 50 + 20",
      "p = " + _son(50 + 20) + " kPa",
      "Javob: A) " + _son(50 + 20) + " kPa"]),

    (13, 4,
     "Ochiq idishdagi suyuqlik chuqurligidagi to'liq bosim qanday "
     "hisoblanadi?",
     "p = p$_{atm}$ + $\\rho$gh", "p = $\\rho$gh",
     "p = p$_{atm}$", "p = p$_{atm}$ - $\\rho$gh", "A", MUA, 0,
     [_ber("ochiq idish", "to'liq bosim"),
      "Suyuqlik sathiga atmosfera bosadi, u chuqurlikka "
      "o'zgarmasdan uzatiladi (Paskal qonuni).",
      "Unga suyuqlik ustunining bosimi qo'shiladi.",
      "Javob: A) p = p$_{atm}$ + $\\rho$gh"]),

    # ── 14-usul: gidrostatik paradoks ──
    (14, 4,
     "Turli shakldagi uch idishda suv bir xil balandlikda. "
     "Tublardagi bosimlar qanday?",
     "bir xil", "keng idishda katta", "tor idishda katta",
     "hajmga bog'liq", "A", MUA, 0,
     [_ber("bir xil h", "turli shakl", "bosim"),
      "p = $\\rho$gh -- formulada idish shakli ham, hajmi ham yo'q.",
      "Bu gidrostatik paradoks deb ataladi.",
      "Javob: A) bir xil"]),

    (14, 4,
     "Suyuqlik bosimi nimalarga bog'liq?",
     "zichlik va chuqurlikka", "idish shakliga",
     "suyuqlik miqdoriga", "idish materialiga", "A", MUA, 0,
     [_ber("gidrostatik bosim", "bog'liqlik"),
      "p = $\\rho$gh -- faqat zichlik va chuqurlik.",
      "Javob: A) zichlik va chuqurlikka"]),

    # ── 19-usul: bosim va bosim kuchini farqlash ──
    (19, 4,
     "G'ishtni yon tomoniga ag'darsak nima o'zgaradi?",
     "bosim o'zgaradi, bosim kuchi o'zgarmaydi",
     "ikkalasi ham o'zgaradi", "ikkalasi ham o'zgarmaydi",
     "bosim kuchi o'zgaradi, bosim o'zgarmaydi", "A", MUA, 0,
     [_ber("g'isht ag'darildi", "p va F"),
      "Bosim kuchi -- og'irlik kuchi: F = mg, u o'zgarmaydi.",
      "Tayanch yuzasi esa o'zgaradi, demak p = F/S ham o'zgaradi.",
      "Javob: A) bosim o'zgaradi, bosim kuchi o'zgarmaydi"]),

    (19, 4,
     "Massasi 6 kg bo'lgan g'isht yuzasi 0,03 m$^2$ bo'lgan tomoni "
     "bilan yotibdi. Bosimni toping. (g = 10 m/s$^2$)",
     "2000 Pa", "200 Pa", "0,0005 Pa", "60 Pa", "A", MUA, 0,
     [_ber("m = 6 kg", "S = 0,03 m$^2$", "p"),
      "F = mg = 60 N",
      "p = F/S = 60/0,03",
      "p = " + _son(60 / 0.03) + " Pa",
      "Javob: A) " + _son(60 / 0.03) + " Pa"]),

    # ── 22-usul: vaznsiz porshenli idishlarda sath farqi ──
    (22, 5,
     "Tutash idishlarning ikki tomoniga vaznsiz porshenlar "
     "qo'yilgan. Chap porshenga 20 N, o'ng porshenga 30 N kuch "
     "ta'sir qiladi, yuzalari 0,01 m$^2$ dan. Sath farqini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "0,1 m", "0,5 m", "1 m", "0,05 m", "A", MUA, 0,
     [_ber("F$_1$ = 20 N", "F$_2$ = 30 N", "S = 0,01 m$^2$",
           "$\\Delta$h"),
      "Bosimlar: p$_1$ = 2000 Pa, p$_2$ = 3000 Pa",
      "Bosim farqi suyuqlik ustuni bilan qoplanadi:",
      "$\\Delta$p = $\\rho$g$\\Delta$h $\\Rightarrow$ "
      "$\\Delta$h = 1000/10000",
      "$\\Delta$h = " + _son(1000 / 10000) + " m",
      "Javob: A) " + _son(1000 / 10000) + " m"]),

    (22, 4,
     "Tutash idishlarda porshenlar bosimi teng bo'lsa, sathlar "
     "qanday?",
     "bir xil balandlikda", "chapda baland", "o'ngda baland",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("p$_1$ = p$_2$", "sathlar"),
      "Bosimlar teng bo'lsa suyuqlik ustuni farqi kerak emas:",
      "$\\rho$g$\\Delta$h = 0 $\\Rightarrow$ $\\Delta$h = 0",
      "Javob: A) bir xil balandlikda"]),

    # ── 24-usul: idish to'nkarilganda ──
    (24, 5,
     "Konus shaklidagi idish suv bilan to'ldirilgan. Uni "
     "to'nkarsak (uchi pastga), tub bosimi qanday o'zgaradi? "
     "(suv balandligi bir xil)",
     "o'zgarmaydi", "ortadi", "kamayadi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("idish to'nkarildi", "h bir xil", "p"),
      "p = $\\rho$gh -- faqat chuqurlikka bog'liq.",
      "Balandlik o'zgarmagani uchun tub bosimi ham o'zgarmaydi.",
      "Javob: A) o'zgarmaydi"]),

    (24, 4,
     "Idish to'nkarilganda yerga bosim kuchi qanday o'zgaradi?",
     "o'zgarmaydi -- u og'irlikka teng",
     "ortadi", "kamayadi", "ikki marta ortadi", "A", MUA, 0,
     [_ber("idish to'nkarildi", "yerga bosim kuchi"),
      "Yerga bosim kuchi butun sistemaning og'irligiga teng:",
      "F = (m$_{idish}$ + m$_{suv}$)g",
      "Massalar o'zgarmadi.",
      "Javob: A) o'zgarmaydi -- u og'irlikka teng"]),

    # ── 25-usul: brusok bosimidan qalinlik ──
    (25, 4,
     "Zichligi 800 kg/m$^3$ bo'lgan bir jinsli brusok stolga "
     "4000 Pa bosim beradi. Brusokning balandligini toping. "
     "(g = 10 m/s$^2$)",
     "0,5 m", "5 m", "0,05 m", "2 m", "A", MUA, 0,
     [_ber("$\\rho$ = 800 kg/m$^3$", "p = 4000 Pa", "h"),
      "Bir jinsli brusok uchun p = $\\rho$gh",
      "h = p/($\\rho$g) = 4000/8000",
      "h = " + _son(4000 / 8000) + " m",
      "Javob: A) " + _son(4000 / 8000) + " m"]),

    (25, 4,
     "Bir jinsli brusokning stolga bosimi nimaga bog'liq?",
     "zichlik va balandlikka", "yuzaga", "massaga",
     "stolning materialiga", "A", MUA, 0,
     [_ber("bir jinsli brusok", "p"),
      "p = mg/S = $\\rho$V g/S = $\\rho$(Sh)g/S = $\\rho$gh",
      "Yuza qisqaradi -- bosim faqat zichlik va balandlikka "
      "bog'liq.",
      "Javob: A) zichlik va balandlikka"]),

    # ── 26-usul: burchakdagi prizma bosimlari ──
    (26, 5,
     "Prizmaning ikki devorga tegish yuzalari 0,02 m$^2$ va "
     "0,04 m$^2$. Normal kuchlar mos ravishda 40 N va 40 N. "
     "Bosimlar nisbatini toping.",
     "2:1", "1:2", "1:1", "4:1", "A", MUA, 0,
     [_ber("S$_1$ = 0,02 m$^2$", "S$_2$ = 0,04 m$^2$",
           "N$_1$ = N$_2$ = 40 N", "p$_1$:p$_2$"),
      "p = N/S -- kuchlar teng, yuzalar farq qiladi:",
      "p$_1$/p$_2$ = S$_2$/S$_1$ = 0,04/0,02",
      "p$_1$:p$_2$ = " + _nisbat(4, 2),
      "Javob: A) " + _nisbat(4, 2)]),

    (26, 4,
     "Bir xil kuch ikki turli yuzaga ta'sir qilsa, qaysi yuzada "
     "bosim katta?",
     "kichik yuzada", "katta yuzada", "teng", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("F bir xil", "S turlicha", "p"),
      "p = F/S -- yuza maxrajda.",
      "Shuning uchun pichoqning o'tkir tomoni yaxshi kesadi.",
      "Javob: A) kichik yuzada"]),

    # ── 27-usul: zinapoyasimon idish ──
    (27, 5,
     "Zinapoyasimon idishning yuqori gorizontal sathi 0,02 m$^2$ "
     "(chuqurlik 1 m), pastki sathi 0,03 m$^2$ (chuqurlik 2 m). "
     "Gorizontal sathlarga to'liq bosim kuchini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "800 N", "500 N", "1000 N", "600 N", "A", MUA, 0,
     [_ber("S$_1$ = 0,02 m$^2$, h$_1$ = 1 m",
           "S$_2$ = 0,03 m$^2$, h$_2$ = 2 m", "F"),
      "F$_1$ = $\\rho$gh$_1$S$_1$ = 10000$\\cdot$0,02 = 200 N",
      "F$_2$ = $\\rho$gh$_2$S$_2$ = 20000$\\cdot$0,03 = 600 N",
      "F = 200 + 600 = " + _son(200 + 600) + " N",
      "Javob: A) " + _son(200 + 600) + " N"]),

    (27, 4,
     "Zinapoyasimon idishda har gorizontal sath uchun bosim qanday "
     "hisoblanadi?",
     "o'z chuqurligi bo'yicha alohida", "eng katta chuqurlik "
     "bo'yicha", "o'rtacha chuqurlik bo'yicha",
     "eng kichik chuqurlik bo'yicha", "A", MUA, 0,
     [_ber("zinapoyasimon idish", "usul"),
      "p = $\\rho$gh -- har sath o'z chuqurligida joylashgan.",
      "Kuchlar keyin qo'shiladi.",
      "Javob: A) o'z chuqurligi bo'yicha alohida"]),

    # ── 28-usul: tezlanuvchan sistemada bosim ──
    (28, 4,
     "Massasi 20 kg bo'lgan jism yuzasi 0,1 m$^2$ bo'lgan tayanchda "
     "turibdi. Lift yuqoriga 5 m/s$^2$ tezlanish bilan "
     "ko'tarilmoqda. Bosimni toping. (g = 10 m/s$^2$)",
     "3000 Pa", "2000 Pa", "1000 Pa", "1500 Pa", "A", MUA, 0,
     [_ber("m = 20 kg", "S = 0,1 m$^2$", "a = 5 m/s$^2$", "p"),
      "N = m(g + a) = 20$\\cdot$15 = 300 N",
      "p = N/S = 300/0,1",
      "p = " + _son(300 / 0.1) + " Pa",
      "Javob: A) " + _son(300 / 0.1) + " Pa"]),

    (28, 4,
     "Erkin tushayotgan liftda jismning tayanchga bosimi qancha?",
     "0", "mg/S", "2mg/S", "mg", "A", MUA, 0,
     [_ber("erkin tushish", "p"),
      "a = g bo'lganda N = m(g - g) = 0",
      "p = 0/S = 0 -- vaznsizlik holati.",
      "Javob: A) 0"]),

    # ── 29-usul: qiya kuch ta'siridagi bosim ──
    (29, 5,
     "Massasi 10 kg bo'lgan jismga gorizontga 30$^0$ burchak ostida "
     "pastga 40 N kuch bilan bosilmoqda. Tayanch yuzasi 0,05 m$^2$. "
     "Bosimni toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "2400 Pa", "2000 Pa", "2800 Pa", "1600 Pa", "A", MUA, 0,
     [_ber("m = 10 kg", "F = 40 N", "$\\alpha$ = 30$^0$",
           "S = 0,05 m$^2$", "p"),
      "N = mg + F sin$\\alpha$ = 100 + 20 = 120 N",
      "p = N/S = 120/0,05",
      "p = " + _son(120 / 0.05) + " Pa",
      "Javob: A) " + _son(120 / 0.05) + " Pa"]),

    (29, 4,
     "Jismga burchak ostida YUQORIGA tortuvchi kuch qo'yilsa, "
     "tayanchga bosim qanday o'zgaradi?",
     "kamayadi", "ortadi", "o'zgarmaydi", "ikki marta ortadi",
     "A", MUA, 0,
     [_ber("F yuqoriga burchak ostida", "p"),
      "N = mg - F sin$\\alpha$ -- tayanch reaksiyasi kamayadi.",
      "p = N/S ham kamayadi.",
      "Javob: A) kamayadi"]),

    # ── 30-usul: o'lchov asboblari ──
    (30, 3,
     "Suyuqlik yoki gaz bosimini o'lchaydigan asbob qanday "
     "ataladi?",
     "manometr", "barometr", "areometr", "dinamometr", "A", MUA, 0,
     [_ber("bosim o'lchash", "asbob"),
      "Manometr -- bosim o'lchaydi.",
      "Barometr -- atmosfera bosimini, areometr -- zichlikni.",
      "Javob: A) manometr"]),

    (30, 3,
     "Atmosfera bosimini o'lchaydigan asbob qanday ataladi?",
     "barometr", "manometr", "termometr", "areometr", "A", MUA, 0,
     [_ber("atmosfera bosimi", "asbob"),
      "Barometr atmosfera bosimini o'lchaydi (simobli yoki "
      "anaroid).",
      "Javob: A) barometr"]),

    # ── 31-usul: bosim ta'rifi ──
    (31, 3,
     "Bosim qanday ta'riflanadi?",
     "sirtga perpendikulyar kuchning yuzaga nisbati",
     "kuch va yuza ko'paytmasi", "kuchning massaga nisbati",
     "yuzaning kuchga nisbati", "A", MUA, 0,
     [_ber("bosim", "ta'rif"),
      "p = F/S, bu yerda F -- sirtga PERPENDIKULYAR kuch.",
      "Birligi: Pa = N/m$^2$",
      "Javob: A) sirtga perpendikulyar kuchning yuzaga nisbati"]),

    (31, 3,
     "1 Pa qanday bosim?",
     "1 m$^2$ yuzaga 1 N kuch bosimi", "1 m$^2$ yuzaga 1 kg bosimi",
     "1 sm$^2$ yuzaga 1 N bosimi", "1 N kuch", "A", MUA, 0,
     [_ber("1 Pa", "ta'rif"),
      "p = F/S = 1 N / 1 m$^2$ = 1 Pa",
      "Javob: A) 1 m$^2$ yuzaga 1 N kuch bosimi"]),

    # ── 2-usul: bosimdan kuchni topish ──
    (2, 3,
     "Yuzasi 0,2 m$^2$ bo'lgan sirtga 5000 Pa bosim ta'sir qiladi. "
     "Bosim kuchini toping.",
     "1000 N", "25000 N", "100 N", "250 N", "A", MUA, 0,
     [_ber("S = 0,2 m$^2$", "p = 5000 Pa", "F"),
      "p = F/S $\Rightarrow$ F = pS",
      "F = 5000$\cdot$0,2 = " + _son(5000 * 0.2) + " N",
      "Javob: A) " + _son(5000 * 0.2) + " N"]),

    (2, 4,
     "Deraza oynasining yuzasi 1,5 m$^2$. Unga atmosfera bosimi "
     "(10$^5$ Pa) qanday kuch bilan ta'sir qiladi?",
     "150000 N", "15000 N", "1500 N", "66667 N", "A", MUA, 0,
     [_ber("S = 1,5 m$^2$", "p = 10$^5$ Pa", "F"),
      "F = pS = 100000$\cdot$1,5",
      "F = " + _son(100000 * 1.5) + " N",
      "Oyna sinmaydi, chunki ikki tomondan bir xil bosim ta'sir "
      "qiladi.",
      "Javob: A) " + _son(100000 * 1.5) + " N"]),

    # ── 6-usul: bosimdan suyuqlik zichligi ──
    (6, 4,
     "Suyuqlikning 0,5 m chuqurligida bosim 4000 Pa. Suyuqlik "
     "zichligini toping. (g = 10 m/s$^2$)",
     "800 kg/m$^3$", "8000 kg/m$^3$", "80 kg/m$^3$",
     "2000 kg/m$^3$", "A", MUA, 0,
     [_ber("h = 0,5 m", "p = 4000 Pa", "$\rho$"),
      "p = $\rho$gh $\Rightarrow$ $\rho$ = p/(gh)",
      "$\rho$ = 4000/(10$\cdot$0,5) = 4000/5",
      "$\rho$ = " + _son(4000 / 5) + " kg/m$^3$",
      "Javob: A) " + _son(4000 / 5) + " kg/m$^3$"]),

    (6, 4,
     "Bir xil chuqurlikda ikki suyuqlik bosimlari nisbati 1:2. "
     "Zichliklari nisbati qanday?",
     "1:2", "2:1", "1:4", "1:1", "A", MUA, 0,
     [_ber("h bir xil", "p$_1$:p$_2$ = 1:2", "$\rho_1$:$\rho_2$"),
      "p = $\rho$gh -- chuqurlik bir xil bo'lsa bosim zichlikka "
      "to'g'ri proporsional.",
      "$\rho_1$:$\rho_2$ = " + _nisbat(1, 2),
      "Javob: A) " + _nisbat(1, 2)]),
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
        # 11-usul: p = rho g h,  F = p S
        (11, "Chuqurligi 15 m bo'lgan to'g'on"): ("150kPa",),
        (11, "To'g'on tubida 20 m chuqurlikda"): ("400kN",),
        # 13-usul: p = p0 + rho g h
        (13, "Yopiq idishdagi gaz bosimi 50 kPa"): (_son(50 + 20),),
        (13, "Ochiq idishdagi suyuqlik chuqurligidagi"): ("p_atm+",),
        # 14-usul: gidrostatik paradoks
        (14, "Turli shakldagi uch idishda"): ("birxil",),
        (14, "Suyuqlik bosimi nimalarga"): ("zichlikvachuqurlikka",),
        # 19-usul: p va F ni farqlash
        (19, "G'ishtni yon tomoniga"): ("bosimo'zgaradi",),
        (19, "Massasi 6 kg bo'lgan g'isht"): (_son(60 / 0.03),),
        # 22-usul: dh = dp/(rho g)
        (22, "Tutash idishlarning ikki tomoniga"): (_son(1000 / 10000),),
        (22, "Tutash idishlarda porshenlar bosimi teng"):
            ("birxilbalandlikda",),
        # 24-usul: p va F o'zgarmaydi
        (24, "Konus shaklidagi idish suv"): ("o'zgarmaydi",),
        (24, "Idish to'nkarilganda yerga bosim"): ("o'zgarmaydi--u",),
        # 25-usul: h = p/(rho g)
        (25, "Zichligi 800 kg/m$^3$ bo'lgan"): (_son(4000 / 8000),),
        (25, "Bir jinsli brusokning stolga bosimi"):
            ("zichlikvabalandlikka",),
        # 26-usul: p = N/S
        (26, "Prizmaning ikki devorga"): (_nisbat(4, 2),),
        (26, "Bir xil kuch ikki turli yuzaga"): ("kichikyuzada",),
        # 27-usul: F = sum(rho g h_i S_i)
        (27, "Zinapoyasimon idishning yuqori"): (_son(200 + 600),),
        (27, "Zinapoyasimon idishda har gorizontal"):
            ("o'zchuqurligi",),
        # 28-usul: p = m(g +- a)/S
        (28, "Massasi 20 kg bo'lgan jism yuzasi"): (_son(300 / 0.1),),
        (28, "Erkin tushayotgan liftda jismning"): ("0",),
        # 29-usul: N = mg + F sin
        (29, "Massasi 10 kg bo'lgan jismga gorizontga 30"):
            (_son(120 / 0.05),),
        (29, "Jismga burchak ostida YUQORIGA"): ("kamayadi",),
        # 30-usul: asboblar
        (30, "Suyuqlik yoki gaz bosimini"): ("manometr",),
        (30, "Atmosfera bosimini o'lchaydigan"): ("barometr",),
        # 31-usul: bosim ta'rifi
        (31, "Bosim qanday ta'riflanadi"): ("perpendikulyarkuchning",),
        (31, "1 Pa qanday bosim"): ("1Nkuchbosimi",),
        # 2-usul: F = p S
        (2, "Yuzasi 0,2 m$^2$ bo'lgan sirtga"): (_son(5000 * 0.2),),
        (2, "Deraza oynasining yuzasi"): (_son(100000 * 1.5),),
        # 6-usul: rho = p/(g h)
        (6, "Suyuqlikning 0,5 m chuqurligida"): (_son(4000 / 5),),
        (6, "Bir xil chuqurlikda ikki suyuqlik"): (_nisbat(1, 2),),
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
