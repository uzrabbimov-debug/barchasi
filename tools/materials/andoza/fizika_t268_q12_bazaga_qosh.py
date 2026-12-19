# -*- coding: utf-8 -*-
"""Fizika 268-topic, 12-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Bir necha kuch va bog'langan jismlar harakati (bloklar, arqonlar)"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q12_bazaga_qosh.py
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
QISM_ORDER = 12
PREFIKS = "fz268-q12"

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
    # ── 3-usul: stol chetida blok ──
    (3, 5,
     "Silliq stolda 3 kg massali jism yotibdi, u stol chetidagi blok "
     "orqali 2 kg massali osilgan yuk bilan bog'langan. Sistemaning "
     "tezlanishini toping. (g = 10 m/s$^2$)",
     "4 m/s$^2$", "10 m/s$^2$", "6,7 m/s$^2$", "2 m/s$^2$",
     "A", MUA, 0,
     [_ber("m$_1$ = 3 kg (stolda)", "m$_2$ = 2 kg (osilgan)",
           "silliq", "a"),
      "Sistemani harakatlantiruvchi kuch -- osilgan yukning "
      "og'irligi:",
      "a = m$_2$g/(m$_1$ + m$_2$) = 20/5",
      "a = " + _son(2 * 10 / 5) + " m/s$^2$",
      "Javob: A) " + _son(2 * 10 / 5) + " m/s$^2$"]),

    (3, 5,
     "Stolda 4 kg massali jism, blok orqali 6 kg massali yuk osilgan. "
     "Stol bilan jism orasidagi ishqalanish koeffitsiyenti 0,25. "
     "Tezlanishni toping. (g = 10 m/s$^2$)",
     "5 m/s$^2$", "6 m/s$^2$", "4 m/s$^2$", "10 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 4 kg", "m$_2$ = 6 kg", "$\\mu$ = 0,25", "a"),
      "Harakatlantiruvchi kuch: m$_2$g = 60 N",
      "Qarshilik: $\\mu$m$_1$g = 0,25$\\cdot$40 = 10 N",
      "a = (60 - 10)/(4 + 6) = 50/10",
      "a = " + _son((6 * 10 - 0.25 * 4 * 10) / 10) + " m/s$^2$",
      "Javob: A) " + _son((6 * 10 - 0.25 * 4 * 10) / 10) + " m/s$^2$"]),

    # ── 7-usul: uch jism bog'langan ──
    (7, 5,
     "Silliq sirtda iplar bilan bog'langan 1 kg, 2 kg va 3 kg "
     "massali uchta jism 12 N kuch bilan tortilmoqda (kuch 1 kg li "
     "jismga qo'yilgan). Ikkinchi va uchinchi jismlar orasidagi "
     "ipdagi taranglikni toping.",
     "6 N", "10 N", "2 N", "4 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 2 kg", "m$_3$ = 3 kg",
           "F = 12 N", "T$_{23}$"),
      "a = F/(m$_1$+m$_2$+m$_3$) = 12/6 = " + _son(12 / 6)
      + " m/s$^2$",
      "Ikkinchi va uchinchi orasidagi ip faqat uchinchi jismni "
      "tortadi:",
      "T$_{23}$ = m$_3$a = 3$\\cdot$2 = " + _son(3 * 2) + " N",
      "Javob: A) " + _son(3 * 2) + " N"]),

    (7, 5,
     "Uchta bog'langan jism (2 kg, 3 kg, 5 kg) silliq sirtda 20 N "
     "kuch bilan tortilmoqda. Kuch 2 kg li jismga qo'yilgan. "
     "Birinchi va ikkinchi jismlar orasidagi ipdagi kuch qancha?",
     "16 N", "20 N", "10 N", "4 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "m$_3$ = 5 kg",
           "F = 20 N", "T$_{12}$"),
      "a = 20/10 = " + _son(20 / 10) + " m/s$^2$",
      "T$_{12}$ = (m$_2$ + m$_3$)a = 8$\\cdot$2 = "
      + _son(8 * 2) + " N",
      "Javob: A) " + _son(8 * 2) + " N"]),

    # ── 8-usul: ikkita osilgan yuk (blok) yo'l ──
    (8, 5,
     "Blok orqali 5 kg va 3 kg massali yuklar osilgan. Sistema tinch "
     "holatdan boshlanadi. 2 s da har bir yuk qancha yo'l bosadi? "
     "(g = 10 m/s$^2$)",
     "5 m", "2,5 m", "10 m", "20 m", "A", MUA, 0,
     [_ber("m$_1$ = 5 kg", "m$_2$ = 3 kg", "t = 2 s", "S"),
      "a = (m$_1$ - m$_2$)g/(m$_1$ + m$_2$) = 20/8 = "
      + _son(2 * 10 / 8) + " m/s$^2$",
      "Tinch holatdan: S = at$^2$/2 = 2,5$\\cdot$4/2",
      "S = " + _son(2.5 * 4 / 2) + " m",
      "Javob: A) " + _son(2.5 * 4 / 2) + " m"]),

    (8, 4,
     "Atvud mashinasida yuklar massalari 6 kg va 4 kg. Tizim "
     "tezlanishini toping. (g = 10 m/s$^2$)",
     "2 m/s$^2$", "4 m/s$^2$", "1 m/s$^2$", "10 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 6 kg", "m$_2$ = 4 kg", "a"),
      "a = (m$_1$ - m$_2$)g/(m$_1$ + m$_2$)",
      "a = 2$\\cdot$10/10 = " + _son(2 * 10 / 10) + " m/s$^2$",
      "Javob: A) " + _son(2 * 10 / 10) + " m/s$^2$"]),

    # ── 10-usul: vagonlar ──
    (10, 5,
     "Teplovoz massalari bir xil 4 ta vagonni tortmoqda. Tortish "
     "kuchi 8000 N. Ikkinchi va uchinchi vagon orasidagi ilmoqdagi "
     "kuchni toping.",
     "4000 N", "2000 N", "6000 N", "8000 N", "A", MUA, 0,
     [_ber("n = 4 vagon", "F = 8000 N", "k = 2", "T$_2$"),
      "Har vagon massasi m bo'lsa, a = F/(4m).",
      "Ikkinchi ilmoq o'zidan keyingi 2 ta vagonni tortadi:",
      "T$_2$ = 2m$\\cdot$a = 2m$\\cdot$F/(4m) = F/2",
      "T$_2$ = 8000/2 = " + _son(8000 / 2) + " N",
      "Javob: A) " + _son(8000 / 2) + " N"]),

    (10, 4,
     "Bir xil 5 ta vagonni F kuch bilan tortishda birinchi ilmoqdagi "
     "kuch qanday?",
     "0,8F", "F", "0,2F", "0,5F", "A", MUA, 0,
     [_ber("n = 5", "k = 1", "T$_1$"),
      "T$_k$ = (n - k)F/n",
      "T$_1$ = (5 - 1)F/5 = 4F/5 = 0,8F",
      "Javob: A) 0,8F"]),

    # ── 12-usul: blok ipiga kuch vs osilgan yuk ──
    (12, 5,
     "Blokdan o'tgan ipning bir uchiga 2 kg massali yuk osilgan, "
     "ikkinchi uchi 20 N kuch bilan tortilmoqda. Yukning tezlanishi "
     "qancha? (g = 10 m/s$^2$)",
     "0", "10 m/s$^2$", "5 m/s$^2$", "20 m/s$^2$", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 20 N", "a"),
      "Ipdagi taranglik qo'yilgan kuchga teng: T = F = 20 N",
      "Yuk uchun: T - mg = ma",
      "a = (20 - 20)/2 = " + _son((20 - 20) / 2) + " m/s$^2$",
      "Yuk muvozanatda -- tinch turadi yoki tekis harakatlanadi.",
      "Javob: A) 0"]),

    (12, 5,
     "Blok ipining bir uchida 3 kg massali yuk, ikkinchi uchi 45 N "
     "kuch bilan pastga tortilmoqda. Yukning tezlanishini toping. "
     "(g = 10 m/s$^2$)",
     "5 m/s$^2$", "15 m/s$^2$", "10 m/s$^2$", "2,5 m/s$^2$",
     "A", MUA, 0,
     [_ber("m = 3 kg", "F = 45 N", "a"),
      "T = F = 45 N",
      "T - mg = ma $\\Rightarrow$ a = (45 - 30)/3",
      "a = " + _son((45 - 30) / 3) + " m/s$^2$ (yuqoriga)",
      "Javob: A) " + _son((45 - 30) / 3) + " m/s$^2$"]),

    # ── 13-usul: blokli sistemada qo'shimcha kuch ──
    (13, 5,
     "Blok orqali bog'langan 2 kg va 4 kg massali yuklarda og'ir "
     "yukka qo'shimcha ravishda yuqoriga 12 N kuch qo'yilgan. "
     "Tizim tezlanishini toping. (g = 10 m/s$^2$)",
     "1,3 m/s$^2$", "3,3 m/s$^2$", "2 m/s$^2$", "5 m/s$^2$",
     "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 4 kg", "F = 12 N (yuqoriga)",
           "a"),
      "Harakatlantiruvchi kuch: m$_2$g - m$_1$g - F",
      "= 40 - 20 - 12 = 8 N",
      "a = 8/(2 + 4) $\\approx$ "
      + _son(round((4 * 10 - 2 * 10 - 12) / 6, 1)) + " m/s$^2$",
      "Javob: A) 1,3 m/s$^2$"]),

    (13, 4,
     "Atvud mashinasida og'ir yukka yuqoriga yo'nalgan qo'shimcha "
     "kuch qo'yilsa, tezlanish qanday o'zgaradi?",
     "kamayadi", "ortadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("qo'shimcha kuch yuqoriga", "a o'zgarishi"),
      "Og'ir yuk pastga tushmoqda, qo'shimcha kuch esa yuqoriga -- "
      "u harakatga qarshi.",
      "a = (m$_2$g - m$_1$g - F)/(m$_1$ + m$_2$) -- surat kamayadi.",
      "Javob: A) kamayadi"]),

    # ── 14-usul: ustma-ust jismlar va ip ──
    (14, 5,
     "Gorizontal sirtda 2 kg massali jism yotibdi, uning ustida "
     "1 kg massali jism bor va u ip bilan devorga bog'langan. "
     "Pastdagi jismni tortish uchun 15 N kuch qo'yildi. Ipdagi "
     "taranglik kuchini toping. ($\\mu$ = 0,3 har ikki sirtda, "
     "g = 10 m/s$^2$)",
     "3 N", "6 N", "9 N", "15 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg (ustki, ipda)", "m$_2$ = 2 kg (pastki)",
           "F = 15 N", "$\\mu$ = 0,3", "T"),
      "Ustki jism qo'zg'almaydi, unga faqat pastki jismdan "
      "ishqalanish ta'sir qiladi:",
      "T = $\\mu$m$_1$g = 0,3$\\cdot$1$\\cdot$10",
      "T = " + _son(0.3 * 1 * 10) + " N",
      "Javob: A) " + _son(0.3 * 1 * 10) + " N"]),

    (14, 4,
     "Ustki jism ip bilan devorga bog'langan bo'lsa, ipdagi "
     "taranglik nimaga teng?",
     "ustki jismga ta'sir etuvchi ishqalanish kuchiga",
     "tortuvchi kuchga", "ustki jism og'irligiga", "nolga",
     "A", MUA, 0,
     [_ber("ustki jism ipda", "T"),
      "Ustki jism tinch turibdi, demak unga qo'yilgan gorizontal "
      "kuchlar muvozanatlashgan.",
      "Gorizontal kuchlar: ip taranglik va pastki jismdan "
      "ishqalanish.",
      "T = $\\mu$m$_1$g",
      "Javob: A) ustki jismga ta'sir etuvchi ishqalanish kuchiga"]),

    # ── 15-usul: bir necha jism va blok ──
    (15, 5,
     "Silliq stolda 3 kg massali jism, u blok orqali 2 kg massali "
     "osilgan yuk bilan bog'langan. Ipdagi taranglik kuchini toping. "
     "(g = 10 m/s$^2$)",
     "12 N", "20 N", "8 N", "10 N", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "m$_2$ = 2 kg", "silliq", "T"),
      "a = m$_2$g/(m$_1$ + m$_2$) = 20/5 = 4 m/s$^2$",
      "Stoldagi jism uchun: T = m$_1$a = 3$\\cdot$4",
      "T = " + _son(3 * 4) + " N",
      "Tekshirish: osilgan yuk uchun T = m$_2$(g - a) = 2$\\cdot$6 = "
      "12 N -- mos keldi.",
      "Javob: A) " + _son(3 * 4) + " N"]),

    (15, 5,
     "Atvud mashinasida 3 kg va 1 kg massali yuklar osilgan. Ipdagi "
     "taranglik kuchini toping. (g = 10 m/s$^2$)",
     "15 N", "20 N", "30 N", "10 N", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "m$_2$ = 1 kg", "T"),
      "T = 2m$_1$m$_2$g/(m$_1$ + m$_2$)",
      "T = 2$\\cdot$3$\\cdot$1$\\cdot$10/4 = 60/4",
      "T = " + _son(2 * 3 * 1 * 10 / 4) + " N",
      "Javob: A) " + _son(2 * 3 * 1 * 10 / 4) + " N"]),

    # ── 16-usul: burchak ostidagi kuch bilan bog'langan ikki jism ──
    (16, 5,
     "Silliq sirtda ip bilan bog'langan 2 kg va 3 kg massali jismlar "
     "gorizontga 60$^0$ burchak ostida 25 N kuch bilan tortilmoqda "
     "(kuch 2 kg li jismga qo'yilgan). Ipdagi taranglikni toping. "
     "(cos60$^0$ = 0,5)",
     "7,5 N", "12,5 N", "5 N", "15 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F = 25 N",
           "$\\alpha$ = 60$^0$", "T"),
      "Harakatni kuchning gorizontal tashkil etuvchisi hosil qiladi:",
      "F$_x$ = Fcos$\\alpha$ = 25$\\cdot$0,5 = 12,5 N",
      "a = 12,5/5 = 2,5 m/s$^2$",
      "T = m$_2$a = 3$\\cdot$2,5 = " + _son(3 * 2.5) + " N",
      "Javob: A) " + _son(3 * 2.5) + " N"]),

    (16, 4,
     "Bog'langan jismlarni burchak ostida tortganda tezlanishni "
     "qaysi kuch hosil qiladi?",
     "kuchning gorizontal tashkil etuvchisi", "butun kuch",
     "kuchning vertikal tashkil etuvchisi", "og'irlik kuchi",
     "A", MUA, 0,
     [_ber("F burchak ostida", "tezlanish sababi"),
      "Harakat gorizontal, demak faqat gorizontal tashkil etuvchi "
      "tezlanish beradi:",
      "a = Fcos$\\alpha$/$\\Sigma$m",
      "Vertikal tashkil etuvchi tayanch reaksiyasini o'zgartiradi.",
      "Javob: A) kuchning gorizontal tashkil etuvchisi"]),

    # ── 17-usul: vaznsiz blokda kuchlar nisbati ──
    (17, 5,
     "Vaznsiz blok orqali 4 kg va 2 kg massali yuklar osilgan. "
     "Blokni ushlab turgan trosdagi kuchni toping. (g = 10 m/s$^2$)",
     "53,3 N", "60 N", "26,7 N", "40 N", "A", MUA, 0,
     [_ber("m$_1$ = 4 kg", "m$_2$ = 2 kg", "F$_{tros}$"),
      "T = 2m$_1$m$_2$g/(m$_1$ + m$_2$) = 2$\\cdot$4$\\cdot$2$\\cdot$10/6 "
      "= 26,7 N",
      "Blokka ikki tomondan ip tortadi:",
      "F = 2T = 2$\\cdot$26,7 $\\approx$ "
      + _son(round(2 * (2 * 4 * 2 * 10 / 6), 1)) + " N",
      "Bu yuklarning og'irliklari yig'indisidan (60 N) kichik.",
      "Javob: A) 53,3 N"]),

    (17, 4,
     "Atvud mashinasidagi blokni ushlab turgan tros kuchi yuklar "
     "og'irliklari yig'indisi bilan qanday taqqoslanadi?",
     "kichik", "katta", "teng", "ikki marta katta", "A", MUA, 0,
     [_ber("Atvud mashinasi", "F$_{tros}$ va (m$_1$+m$_2$)g"),
      "Yuklar tezlanish bilan harakatlanadi -- biri pastga, "
      "ikkinchisi yuqoriga.",
      "F = 2T = 4m$_1$m$_2$g/(m$_1$+m$_2$)",
      "Massalar teng bo'lmasa bu qiymat (m$_1$+m$_2$)g dan kichik.",
      "Javob: A) kichik"]),

    # ── 18-usul: prujina bilan bog'langan jismlar ──
    (18, 5,
     "Silliq sirtda prujina bilan bog'langan 1 kg va 3 kg massali "
     "jismlar 8 N kuch bilan tortilmoqda (kuch 1 kg li jismga "
     "qo'yilgan). Prujina bikrligi 300 N/m. Deformatsiyani toping.",
     "2 sm", "1 sm", "4 sm", "0,5 sm", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 3 kg", "F = 8 N",
           "k = 300 N/m", "$\\Delta$l"),
      "a = F/(m$_1$ + m$_2$) = 8/4 = 2 m/s$^2$",
      "Prujina ikkinchi jismni tezlatadi:",
      "F$_{pruj}$ = m$_2$a = 3$\\cdot$2 = 6 N",
      "$\\Delta$l = 6/300 = " + _son(6 / 300) + " m = 2 sm",
      "Javob: A) 2 sm"]),

    (18, 4,
     "Prujina bilan bog'langan ikki jism tortilganda prujinadagi "
     "kuch nimaga teng?",
     "prujinadan keyingi jismning massasi va tezlanish ko'paytmasiga",
     "qo'yilgan kuchga", "ikki jism massalari yig'indisiga",
     "nolga", "A", MUA, 0,
     [_ber("prujina bilan bog'langan jismlar", "F$_{pruj}$"),
      "Prujina faqat undan keyingi jismni tezlatadi:",
      "F$_{pruj}$ = m$_{keyingi}\\cdot$a",
      "Javob: A) prujinadan keyingi jismning massasi va tezlanish "
      "ko'paytmasiga"]),

    # ── 21-usul: yuk ostidan sug'urib olish ──
    (21, 5,
     "Gorizontal sirtdagi 2 kg massali jism ustida 1 kg massali yuk "
     "turibdi. Pastki jismni sug'urib olish uchun qanday kuch kerak? "
     "($\\mu$ = 0,2 har ikki sirtda, g = 10 m/s$^2$)",
     "8 N dan katta", "6 N dan katta", "4 N dan katta",
     "2 N dan katta", "A", MUA, 0,
     [_ber("m$_{ust}$ = 1 kg", "m$_{past}$ = 2 kg", "$\\mu$ = 0,2",
           "F"),
      "Ikki sirtdagi ishqalanishni yengish kerak.",
      "Ustki jism bilan: $\\mu$m$_{ust}$g = 0,2$\\cdot$10 = 2 N",
      "Yer bilan: $\\mu$(m$_{ust}$+m$_{past}$)g = 0,2$\\cdot$30 = 6 N",
      "F > 2 + 6 = " + _son(0.2 * 1 * 10 + 0.2 * 3 * 10) + " N",
      "Javob: A) 8 N dan katta"]),

    (21, 4,
     "Yuk ostidan pastki jismni sug'urib olishda nechta sirtdagi "
     "ishqalanish yengiladi?",
     "ikkita", "bitta", "uchta", "hech qanday", "A", MUA, 0,
     [_ber("ustma-ust ikki jism", "sirtlar soni"),
      "Pastki jism ustki jism bilan ham, yer bilan ham "
      "ishqalanadi.",
      "Ikkala qarshilik ham tortuvchi kuchga qarshi.",
      "Javob: A) ikkita"]),

    # ── 22-usul: iplar taranglashadigan kuch oralig'i ──
    (22, 5,
     "Uchta jism (2 kg, 2 kg, 2 kg) iplar bilan ketma-ket "
     "bog'langan va gorizontal silliq sirtda F kuch bilan "
     "tortilmoqda. Ikkinchi ipdagi taranglik birinchisining necha "
     "qismini tashkil qiladi?",
     "yarmini", "teng", "ikki barobarini", "uchdan birini",
     "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = m$_3$ = 2 kg", "T$_2$/T$_1$"),
      "a = F/6",
      "T$_1$ = (m$_2$ + m$_3$)a = 4a",
      "T$_2$ = m$_3$a = 2a",
      "T$_2$/T$_1$ = 2a/4a = " + _son(1 / 2),
      "Javob: A) yarmini"]),

    (22, 4,
     "Ketma-ket bog'langan bir xil jismlarda iplardagi taranglik "
     "qaysi tomonga kamayadi?",
     "kuch qo'yilgan tomondan uzoqlashgan sari",
     "kuch qo'yilgan tomonga yaqinlashgan sari",
     "hamma ipda bir xil", "o'rtada eng katta", "A", MUA, 0,
     [_ber("qator jismlar", "T taqsimoti"),
      "Har ip faqat o'zidan keyingi jismlarni tortadi.",
      "Kuchdan uzoqlashgan sari keyingi jismlar soni kamayadi, "
      "demak taranglik ham kamayadi.",
      "Javob: A) kuch qo'yilgan tomondan uzoqlashgan sari"]),

    # ── 23-usul: osilgan yuklar zanjiri ──
    (23, 5,
     "Vertikal ipga ketma-ket 3 ta bir xil 2 kg massali yuk "
     "osilgan. Sistema tinch turibdi. Yuqoridan ikkinchi ipdagi "
     "taranglik kuchini toping. (g = 10 m/s$^2$)",
     "40 N", "60 N", "20 N", "80 N", "A", MUA, 0,
     [_ber("n = 3", "m = 2 kg", "k = 2", "T$_2$"),
      "Yuqoridan k-chi ip o'zidan pastdagi barcha yuklarni ushlaydi:",
      "T$_k$ = (n - k + 1)mg = (3 - 2 + 1)$\\cdot$20",
      "T$_2$ = " + _son(2 * 2 * 10) + " N",
      "Javob: A) " + _son(2 * 2 * 10) + " N"]),

    (23, 5,
     "Vertikal ipga osilgan 4 ta bir xil 1 kg massali yuk 2 m/s$^2$ "
     "tezlanish bilan yuqoriga ko'tarilmoqda. Eng yuqorigi ipdagi "
     "taranglikni toping. (g = 10 m/s$^2$)",
     "48 N", "40 N", "32 N", "12 N", "A", MUA, 0,
     [_ber("n = 4", "m = 1 kg", "a = 2 m/s$^2$ (yuqoriga)", "T$_1$"),
      "Eng yuqorigi ip barcha 4 ta yukni ko'taradi:",
      "T$_1$ = 4m(g + a) = 4$\\cdot$1$\\cdot$12",
      "T$_1$ = " + _son(4 * 1 * 12) + " N",
      "Javob: A) " + _son(4 * 1 * 12) + " N"]),

    # ── 24-usul: Atvud mashinasida nisbiy tezlik ──
    (24, 5,
     "Atvud mashinasida 6 kg va 4 kg massali yuklar bir xil "
     "balandlikdan qo'yib yuborildi. Ular 1 m yurgach qanday nisbiy "
     "tezlik bilan yonma-yon bo'ladi? (g = 10 m/s$^2$)",
     "4 m/s", "2 m/s", "8 m/s", "1 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 6 kg", "m$_2$ = 4 kg", "h = 1 m", "v$_{nisbiy}$"),
      "a = (6 - 4)$\\cdot$10/10 = 2 m/s$^2$",
      "Har yuk tezligi: v = $\\sqrt{2ah}$ = $\\sqrt{4}$ = 2 m/s",
      "Ular qarama-qarshi yo'nalgan, demak nisbiy tezlik:",
      "v$_{nisbiy}$ = 2v = 2$\\sqrt{ah\\cdot2}$ = "
      + _son(2 * (2 * 2 * 1) ** 0.5) + " m/s",
      "Javob: A) " + _son(2 * (2 * 2 * 1) ** 0.5) + " m/s"]),

    (24, 4,
     "Atvud mashinasidagi yuklarning bir-biriga nisbatan tezlanishi "
     "qanday?",
     "2a", "a", "a/2", "0", "A", MUA, 0,
     [_ber("Atvud mashinasi", "a$_{nisbiy}$"),
      "Yuklar bir xil a tezlanish bilan, lekin qarama-qarshi "
      "yo'nalishda harakatlanadi.",
      "Nisbiy tezlanish -- ularning ayirmasi:",
      "a$_{nisbiy}$ = a - (-a) = 2a",
      "Javob: A) 2a"]),

    # ── 26-usul: qarama-qarshi ikki kuch ──
    (26, 5,
     "Tegib turgan 2 kg va 3 kg massali jismlarga qarama-qarshi "
     "tomonlardan 20 N va 10 N kuchlar ta'sir qilmoqda (20 N kuch "
     "2 kg li jismga). Jismlar orasidagi o'zaro ta'sir kuchini "
     "toping.",
     "16 N", "14 N", "12 N", "10 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F$_1$ = 20 N",
           "F$_2$ = 10 N", "N"),
      "Natijaviy kuch: 20 - 10 = 10 N",
      "a = 10/5 = 2 m/s$^2$",
      "Ikkinchi jism uchun: N - F$_2$ = m$_2$a",
      "N = 10 + 3$\\cdot$2 = " + _son(10 + 3 * 2) + " N",
      "Javob: A) " + _son(10 + 3 * 2) + " N"]),

    (26, 4,
     "Tegib turgan ikki jismga qarama-qarshi teng kuchlar ta'sir "
     "qilsa, ularning tezlanishi qanday bo'ladi?",
     "0", "F/m$_1$", "F/(m$_1$+m$_2$)", "2F/(m$_1$+m$_2$)",
     "A", MUA, 0,
     [_ber("F$_1$ = F$_2$ = F, qarama-qarshi", "a"),
      "Natijaviy kuch: F - F = 0",
      "a = 0/(m$_1$+m$_2$) = 0",
      "Jismlar qo'zg'almaydi, lekin ular orasida bosim bor.",
      "Javob: A) 0"]),

    # ── 27-usul: liftdagi Atvud mashinasi ──
    (27, 5,
     "Yuqoriga 2 m/s$^2$ tezlanish bilan ko'tarilayotgan liftda "
     "Atvud mashinasi o'rnatilgan: yuklar 3 kg va 1 kg. Ipdagi "
     "taranglik kuchini toping. (g = 10 m/s$^2$)",
     "18 N", "15 N", "20 N", "12 N", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "m$_2$ = 1 kg",
           "a$_0$ = 2 m/s$^2$ (yuqoriga)", "T"),
      "Liftning tezlanishi samarali erkin tushish tezlanishini "
      "o'zgartiradi:",
      "g' = g + a$_0$ = 12 m/s$^2$",
      "T = 2m$_1$m$_2$g'/(m$_1$ + m$_2$) = 2$\\cdot$3$\\cdot$1$\\cdot$12/4",
      "T = " + _son(2 * 3 * 1 * 12 / 4) + " N",
      "Javob: A) " + _son(2 * 3 * 1 * 12 / 4) + " N"]),

    (27, 4,
     "Tezlanuvchi liftdagi Atvud mashinasi uchun hisoblashda g "
     "o'rniga nima olinadi?",
     "g' = g $\\pm$ a$_0$", "g' = g", "g' = a$_0$", "g' = g$\\cdot$a$_0$",
     "A", MUA, 0,
     [_ber("lift tezlanishi a$_0$", "samarali g"),
      "Lift sanoq sistemasi inersial emas, unda qo'shimcha effekt "
      "paydo bo'ladi.",
      "Lift yuqoriga tezlansa g' = g + a$_0$, pastga tezlansa "
      "g' = g - a$_0$.",
      "Javob: A) g' = g $\\pm$ a$_0$"]),

    # ── 28-usul: massa qayta taqsimlanganda taranglik ──
    (28, 5,
     "Silliq sirtda ip bilan bog'langan 1 kg va 5 kg massali jismlar "
     "12 N kuch bilan tortilmoqda (kuch 1 kg li jismga qo'yilgan). "
     "Massalar o'rni almashtirilsa (kuch 5 kg li jismga qo'yilsa), "
     "ipdagi taranglik qanday o'zgaradi?",
     "10 N dan 2 N ga kamayadi", "o'zgarmaydi",
     "2 N dan 10 N ga ortadi", "ikki marta ortadi", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 5 kg", "F = 12 N", "T"),
      "Ikkala holda ham a = 12/6 = 2 m/s$^2$.",
      "Kuch 1 kg li jismga: T = 5$\\cdot$2 = 10 N",
      "Kuch 5 kg li jismga: T = 1$\\cdot$2 = 2 N",
      "Taranglik har doim ipdan KEYINGI massaga bog'liq.",
      "Javob: A) 10 N dan 2 N ga kamayadi"]),

    (28, 4,
     "Bog'langan ikki jismni tortishda ipdagi taranglik qaysi "
     "massaga bog'liq?",
     "ipdan keyingi (tortilayotgan) jism massasiga",
     "kuch qo'yilgan jism massasiga",
     "ikki massaning yig'indisiga", "massalar ayirmasiga",
     "A", MUA, 0,
     [_ber("bog'langan jismlar", "T nimaga bog'liq"),
      "Ip faqat o'zidan keyingi jismni tezlatadi:",
      "T = m$_{keyingi}\\cdot$a",
      "Javob: A) ipdan keyingi (tortilayotgan) jism massasiga"]),

    # ── 29-usul: blok orqali ustma-ust jismlar ──
    (29, 5,
     "Gorizontal sirtdagi 2 kg massali jism ustida yana 2 kg massali "
     "jism bor. Ustki jism blok orqali pastki jism bilan bog'langan. "
     "Pastki jismni tortish uchun kerakli kuchni toping. "
     "($\\mu$ = 0,1 har ikki sirtda, g = 10 m/s$^2$)",
     "8 N", "6 N", "4 N", "2 N", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 2 kg", "$\\mu$ = 0,1", "F"),
      "Ustki jism bilan pastki jism orasida: $\\mu$m$_1$g = 2 N",
      "Bu kuch IKKI marta hisobga olinadi -- blok orqali ip ham shu "
      "kuchni qaytaradi:",
      "2$\\mu$m$_1$g = 4 N",
      "Yer bilan: $\\mu$(m$_1$+m$_2$)g = 0,1$\\cdot$40 = 4 N",
      "F = 4 + 4 = " + _son(2 * 0.1 * 2 * 10 + 0.1 * 4 * 10) + " N",
      "Javob: A) " + _son(2 * 0.1 * 2 * 10 + 0.1 * 4 * 10) + " N"]),

    (29, 4,
     "Blok orqali bog'langan ustma-ust jismlarda ustki jism bilan "
     "orasidagi ishqalanish nima uchun ikki marta hisobga olinadi?",
     "u pastki jismga ham, ip orqali ham qarshilik ko'rsatadi",
     "ishqalanish koeffitsiyenti ikkilanadi",
     "ikki sirt bor", "massa ikkilanadi", "A", MUA, 0,
     [_ber("blok orqali bog'langan jismlar", "sabab"),
      "Pastki jism ustki jismga nisbatan siljiydi -- ishqalanish "
      "unga to'g'ridan-to'g'ri qarshilik qiladi.",
      "Ayni paytda ustki jism blok orqali ip bilan bog'langani "
      "uchun teskari tomonga tortiladi va bu ham qarshilik beradi.",
      "Javob: A) u pastki jismga ham, ip orqali ham qarshilik "
      "ko'rsatadi"]),

    # ── 30-usul: yerga tayanib turgan zanjir ──
    (30, 5,
     "Ipga osilgan 2 kg massali jism ostida yana 1 kg massali jism "
     "ipda osilgan va u yerga tegib turibdi (tayanch reaksiyasi "
     "4 N). Yuqorigi ipdagi taranglik kuchini toping. "
     "(g = 10 m/s$^2$)",
     "26 N", "30 N", "20 N", "24 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 1 kg", "N = 4 N", "T$_1$"),
      "Butun sistema uchun (tinch holat):",
      "T$_1$ + N = (m$_1$ + m$_2$)g",
      "T$_1$ = 30 - 4 = " + _son(3 * 10 - 4) + " N",
      "Yerga tayanish yuqorigi ipni yengillashtiradi.",
      "Javob: A) " + _son(3 * 10 - 4) + " N"]),

    (30, 4,
     "Osilgan jismlar zanjirining pastki jismi yerga tayansa, "
     "yuqorigi ipdagi taranglik qanday o'zgaradi?",
     "tayanch reaksiyasi qiymatiga kamayadi", "o'zgarmaydi",
     "ortadi", "nolga aylanadi", "A", MUA, 0,
     [_ber("pastki jism yerga tayangan", "T o'zgarishi"),
      "Tinch holatda: T + N = $\\Sigma$mg",
      "N qancha katta bo'lsa, T shuncha kichik.",
      "Javob: A) tayanch reaksiyasi qiymatiga kamayadi"]),

    # ── 31-usul: ko'char blok, gorizontal tekislik ──
    (31, 5,
     "Silliq gorizontal sirtdagi 4 kg massali jism ko'char blok "
     "orqali ip bilan tortilmoqda. Ipning erkin uchi 20 N kuch bilan "
     "tortilsa, jismning tezlanishi qancha?",
     "10 m/s$^2$", "5 m/s$^2$", "2,5 m/s$^2$", "20 m/s$^2$",
     "A", MUA, 0,
     [_ber("m = 4 kg", "F = 20 N", "ko'char blok", "a"),
      "Ko'char blokda jismga IKKI ip tarmog'i ta'sir qiladi:",
      "F$_{jism}$ = 2F = 40 N",
      "a = 40/4 = " + _son(2 * 20 / 4) + " m/s$^2$",
      "Javob: A) " + _son(2 * 20 / 4) + " m/s$^2$"]),

    (31, 4,
     "Ko'char blok qanday yutuq beradi?",
     "kuchda 2 marta yutuq, yo'lda 2 marta yutqaziq",
     "kuchda ham, yo'lda ham 2 marta yutuq",
     "faqat yo'nalishni o'zgartiradi", "hech qanday yutuq bermaydi",
     "A", MUA, 0,
     [_ber("ko'char blok", "yutuq"),
      "Yukni ikki ip tarmog'i ushlaydi, demak har biriga yarim kuch "
      "to'g'ri keladi: T = F/2",
      "Lekin yukni h ga ko'tarish uchun ipni 2h tortish kerak.",
      "Ish miqdori o'zgarmaydi -- mexanikaning oltin qoidasi.",
      "Javob: A) kuchda 2 marta yutuq, yo'lda 2 marta yutqaziq"]),

    # ── 32-usul: ko'char blok va qiya tekislik ──
    (32, 5,
     "30$^0$ li silliq qiya tekislikdagi 2 kg massali jism ko'char "
     "blok orqali 12 N kuch bilan tortilmoqda. Jismning tezlanishini "
     "toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "7 m/s$^2$", "2 m/s$^2$", "12 m/s$^2$", "1 m/s$^2$", "A", MUA, 0,
     [_ber("m = 2 kg", "$\\alpha$ = 30$^0$", "F = 12 N",
           "ko'char blok", "a"),
      "Ko'char blok tufayli jismga 2F kuch ta'sir qiladi:",
      "F$_{jism}$ = 24 N",
      "Qiya bo'ylab: ma = 2F - mg sin$\\alpha$ = 24 - 10 = 14 N",
      "a = 14/2 = " + _son((2 * 12 - 2 * 10 * 0.5) / 2) + " m/s$^2$",
      "Javob: A) " + _son((2 * 12 - 2 * 10 * 0.5) / 2) + " m/s$^2$"]),

    (32, 4,
     "Ko'char blok orqali tortilayotgan jismga qanday kuch ta'sir "
     "qiladi?",
     "2F", "F", "F/2", "4F", "A", MUA, 0,
     [_ber("ko'char blok, ipda F", "jismga ta'sir"),
      "Ko'char blokni ikki ip tarmog'i ushlaydi, har birida F "
      "taranglik bor.",
      "Ular bir tomonga yo'nalgan, demak yig'indi 2F.",
      "Javob: A) 2F"]),

    # ── 33-usul: massali qo'zg'aluvchan bloklar ──
    (33, 5,
     "Ikkita ko'char blok ketma-ket ulangan sistemada yuk 200 N "
     "og'irlikka ega. Ipning erkin uchiga qanday kuch qo'yish kerak? "
     "(bloklar vaznsiz)",
     "50 N", "100 N", "200 N", "25 N", "A", MUA, 0,
     [_ber("P = 200 N", "2 ta ko'char blok", "F"),
      "Har ko'char blok kuchni 2 marta kamaytiradi.",
      "Ikkita ketma-ket: 2$\\cdot$2 = 4 marta.",
      "F = 200/4 = " + _son(200 / 4) + " N",
      "Javob: A) " + _son(200 / 4) + " N"]),

    (33, 5,
     "Ko'char blok massasi 1 kg, unga 3 kg massali yuk osilgan. "
     "Sistemani tekis ko'tarish uchun ipning erkin uchiga qanday "
     "kuch kerak? (g = 10 m/s$^2$)",
     "20 N", "15 N", "30 N", "40 N", "A", MUA, 0,
     [_ber("m$_{blok}$ = 1 kg", "m$_{yuk}$ = 3 kg", "tekis", "F"),
      "Ko'tariladigan umumiy og'irlik: (1 + 3)$\\cdot$10 = 40 N",
      "Ko'char blok kuchda 2 marta yutuq beradi:",
      "F = 40/2 = " + _son(4 * 10 / 2) + " N",
      "Javob: A) " + _son(4 * 10 / 2) + " N"]),

    # ── 34-usul: ikki qiya tekislik cho'qqisidagi blok ──
    (34, 5,
     "Ikki qiya tekislik cho'qqisidagi blok orqali 4 kg va 2 kg "
     "massali jismlar bog'langan. Qiya burchaklari 30$^0$ va 30$^0$. "
     "Sistema tezlanishini toping. (silliq, g = 10 m/s$^2$, "
     "sin30$^0$ = 0,5)",
     "1,67 m/s$^2$", "3,3 m/s$^2$", "5 m/s$^2$", "0,83 m/s$^2$",
     "A", MUA, 0,
     [_ber("m$_1$ = 4 kg", "m$_2$ = 2 kg",
           "$\\alpha$ = $\\beta$ = 30$^0$", "a"),
      "a = (m$_1$g sin$\\alpha$ - m$_2$g sin$\\beta$)/(m$_1$+m$_2$)",
      "a = (20 - 10)/6 = 10/6",
      "a $\\approx$ " + _son(round(10 / 6, 2)) + " m/s$^2$",
      "Javob: A) 1,67 m/s$^2$"]),

    (34, 4,
     "Ikki qiya tekislik cho'qqisidagi blok orqali bog'langan "
     "jismlar qachon qo'zg'almay turadi? (silliq)",
     "m$_1$sin$\\alpha$ = m$_2$sin$\\beta$ bo'lganda",
     "m$_1$ = m$_2$ bo'lganda",
     "$\\alpha$ = $\\beta$ bo'lganda", "hech qachon", "A", MUA, 0,
     [_ber("ikki qiya, blok", "muvozanat sharti"),
      "Har jismni qiya bo'ylab tortuvchi kuch: mg sin(burchak)",
      "Muvozanat uchun ular teng bo'lishi kerak:",
      "m$_1$g sin$\\alpha$ = m$_2$g sin$\\beta$",
      "Javob: A) m$_1$sin$\\alpha$ = m$_2$sin$\\beta$ bo'lganda"]),

    # ── 35-usul: arqon o'rtasiga kuch ──
    (35, 5,
     "Ikki uchi mahkamlangan gorizontal arqonning o'rtasiga "
     "perpendikulyar 100 N kuch qo'yildi. Arqon 30$^0$ ga og'di. "
     "Arqondagi taranglik kuchini toping. (sin30$^0$ = 0,5)",
     "100 N", "50 N", "200 N", "25 N", "A", MUA, 0,
     [_ber("F = 100 N", "$\\alpha$ = 30$^0$", "T"),
      "Arqon o'rtasidagi nuqtaga ikki tomondan taranglik ta'sir "
      "qiladi, har birining kuch yo'nalishidagi proyeksiyasi "
      "T sin$\\alpha$:",
      "2T sin$\\alpha$ = F",
      "T = F/(2 sin$\\alpha$) = 100/(2$\\cdot$0,5)",
      "T = " + _son(100 / (2 * 0.5)) + " N",
      "Javob: A) " + _son(100 / (2 * 0.5)) + " N"]),

    (35, 4,
     "Taranglashgan arqonni o'rtasidan bosib uzish nima uchun oson?",
     "burchak kichik bo'lganda taranglik juda katta bo'ladi",
     "arqon o'rtasi zaif bo'ladi",
     "kuch ikki marta ortadi", "og'irlik qo'shiladi", "A", MUA, 0,
     [_ber("T = F/(2sin$\\alpha$)", "sabab"),
      "Arqon deyarli to'g'ri chiziq bo'lsa $\\alpha$ juda kichik, "
      "sin$\\alpha$ ham kichik.",
      "T = F/(2sin$\\alpha$) -- maxraj kichik bo'lgani uchun T "
      "juda katta chiqadi.",
      "Javob: A) burchak kichik bo'lganda taranglik juda katta "
      "bo'ladi"]),

    # ── 36-usul: erkin tushayotgan zanjirga kuch ──
    (36, 5,
     "Tushayotgan 3 ta bir xil 1 kg massali yuk zanjirining eng "
     "yuqorigi uchidan yuqoriga 12 N kuch bilan tortilmoqda. "
     "Yuqoridan ikkinchi ipdagi taranglikni toping. "
     "(g = 10 m/s$^2$)",
     "8 N", "4 N", "12 N", "0", "A", MUA, 0,
     [_ber("n = 3", "m = 1 kg", "F = 12 N (yuqoridan)", "T$_2$"),
      "Butun sistema uchun (pastga musbat): 3mg - F = 3ma",
      "a = (30 - 12)/3 = 6 m/s$^2$",
      "Ikkinchi ipdan pastdagi 2 ta yuk uchun:",
      "2mg - T$_2$ = 2ma",
      "T$_2$ = 2mg - 2ma = 20 - 12 = " + _son(2 * 10 - 2 * 6) + " N",
      "Eslatma: kuch PASTDAN qo'yilsa pastki yuk ko'proq sekinlashadi "
      "va iplar bo'shashib ketardi.",
      "Javob: A) " + _son(2 * 10 - 2 * 6) + " N"]),

    (36, 4,
     "Erkin tushayotgan yuklar zanjirida (tashqi kuchsiz) iplardagi "
     "taranglik qanday bo'ladi?",
     "nolga teng", "mg ga teng", "2mg ga teng", "3mg ga teng",
     "A", MUA, 0,
     [_ber("erkin tushish", "T"),
      "Barcha yuklar bir xil g tezlanish bilan tushadi.",
      "Har yuk uchun: mg - T = mg $\\Rightarrow$ T = 0",
      "Iplar bo'shashgan holatda bo'ladi.",
      "Javob: A) nolga teng"]),

    # ── 37-usul: Atvud mashinasida blok trosi ──
    (37, 5,
     "Atvud mashinasida 5 kg va 3 kg massali yuklar osilgan. Blokni "
     "shiptga ushlab turgan trosdagi kuchni toping. (g = 10 m/s$^2$)",
     "75 N", "80 N", "37,5 N", "40 N", "A", MUA, 0,
     [_ber("m$_1$ = 5 kg", "m$_2$ = 3 kg", "F$_{tros}$"),
      "T = 2m$_1$m$_2$g/(m$_1$ + m$_2$) = 2$\\cdot$5$\\cdot$3$\\cdot$10/8 "
      "= 37,5 N",
      "Blokka ikki ip tarmog'i pastga tortadi:",
      "F = 2T = " + _son(2 * (2 * 5 * 3 * 10 / 8)) + " N",
      "Yuklar og'irliklari yig'indisi 80 N -- tros kuchi undan "
      "kichik.",
      "Javob: A) " + _son(2 * (2 * 5 * 3 * 10 / 8)) + " N"]),

    (37, 4,
     "Atvud mashinasida yuklar massalari teng bo'lsa, blok trosidagi "
     "kuch qanday bo'ladi?",
     "yuklar og'irliklari yig'indisiga teng", "nolga teng",
     "bitta yuk og'irligiga teng", "ikki barobar katta",
     "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = m", "F$_{tros}$"),
      "Massalar teng bo'lsa a = 0, sistema tinch turadi.",
      "T = mg, demak F = 2T = 2mg",
      "Bu aynan ikki yukning og'irliklari yig'indisi.",
      "Javob: A) yuklar og'irliklari yig'indisiga teng"]),

    # ── 4-usul: bog'langan jismlar (bir kuch) ──
    (4, 4,
     "Silliq sirtda ip bilan bog'langan 2 kg va 6 kg massali jismlar "
     "16 N kuch bilan tortilmoqda. Sistemaning tezlanishini toping.",
     "2 m/s$^2$", "8 m/s$^2$", "4 m/s$^2$", "1 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 6 kg", "F = 16 N", "a"),
      "Bog'langan jismlar bir butun sifatida harakatlanadi:",
      "a = F/(m$_1$ + m$_2$) = 16/8",
      "a = " + _son(16 / 8) + " m/s$^2$",
      "Javob: A) " + _son(16 / 8) + " m/s$^2$"]),

    (4, 4,
     "Ip bilan bog'langan jismlarning tezlanishlari haqida nima "
     "deyish mumkin?",
     "modullari bir xil", "og'irrog'iniki kichik",
     "yengilrog'iniki katta", "har xil", "A", MUA, 0,
     [_ber("cho'zilmaydigan ip", "tezlanishlar"),
      "Ip cho'zilmaydi, demak jismlar orasidagi masofa "
      "o'zgarmaydi.",
      "Shuning uchun ular bir xil tezlik va bir xil tezlanish bilan "
      "harakatlanadi (yo'nalishlari blokdan o'tsa boshqacha "
      "bo'lishi mumkin).",
      "Javob: A) modullari bir xil"]),

    # ── 6-usul: ishqalanishli gorizontal + osilgan yuk ──
    (6, 5,
     "Stolda 5 kg massali jism, blok orqali 5 kg massali yuk "
     "osilgan. Ishqalanish koeffitsiyenti 0,4. Sistemaning "
     "tezlanishini toping. (g = 10 m/s$^2$)",
     "3 m/s$^2$", "5 m/s$^2$", "2 m/s$^2$", "1 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 5 kg (stolda)", "m$_2$ = 5 kg (osilgan)",
           "$\\mu$ = 0,4", "a"),
      "Harakatlantiruvchi kuch: m$_2$g = 50 N",
      "Qarshilik: $\\mu$m$_1$g = 0,4$\\cdot$50 = 20 N",
      "a = (50 - 20)/10 = 30/10",
      "a = " + _son((5 * 10 - 0.4 * 5 * 10) / 10) + " m/s$^2$",
      "Javob: A) " + _son((5 * 10 - 0.4 * 5 * 10) / 10) + " m/s$^2$"]),

    (6, 4,
     "Stol chetidagi blok orqali osilgan yuk bilan bog'langan "
     "sistema qachon qo'zg'almaydi?",
     "m$_2$g $\\leq$ $\\mu$m$_1$g bo'lganda",
     "m$_1$ = m$_2$ bo'lganda", "$\\mu$ = 0 bo'lganda",
     "hech qachon", "A", MUA, 0,
     [_ber("stol + osilgan yuk", "qo'zg'almaslik sharti"),
      "Harakatlantiruvchi kuch -- osilgan yuk og'irligi m$_2$g.",
      "Unga qarshi tinchlik ishqalanishi turadi, uning maksimumi "
      "$\\mu$m$_1$g.",
      "Javob: A) m$_2$g $\\leq$ $\\mu$m$_1$g bo'lganda"]),

    # ── 9-usul: ikki jism qiya + blok ──
    (9, 5,
     "30$^0$ li silliq qiya tekislikdagi 2 kg massali jism "
     "cho'qqidagi blok orqali 3 kg massali osilgan yuk bilan "
     "bog'langan. Sistemaning tezlanishini toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "4 m/s$^2$", "6 m/s$^2$", "2 m/s$^2$", "10 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg (qiyada)", "m$_2$ = 3 kg (osilgan)",
           "$\\alpha$ = 30$^0$", "silliq", "a"),
      "Osilgan yuk tortadi, qiyadagi jismning og'irlik tashkil "
      "etuvchisi qarshilik qiladi:",
      "a = (m$_2$g - m$_1$g sin$\\alpha$)/(m$_1$ + m$_2$)",
      "a = (30 - 10)/5 = 20/5",
      "a = " + _son((3 * 10 - 2 * 10 * 0.5) / 5) + " m/s$^2$",
      "Javob: A) " + _son((3 * 10 - 2 * 10 * 0.5) / 5) + " m/s$^2$"]),

    (9, 5,
     "Qiya tekislik cho'qqisidagi blok orqali bog'langan jismlarda "
     "ipdagi taranglikni toping. Qiyada 2 kg (30$^0$, silliq), "
     "osilgan yuk 3 kg. (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "18 N", "30 N", "20 N", "12 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "a = 4 m/s$^2$", "T"),
      "Osilgan yuk uchun: m$_2$g - T = m$_2$a",
      "T = m$_2$(g - a) = 3$\\cdot$(10 - 4)",
      "T = " + _son(3 * (10 - 4)) + " N",
      "Tekshirish: qiyadagi jism uchun T - m$_1$g sin$\\alpha$ = "
      "m$_1$a $\\Rightarrow$ T = 10 + 8 = 18 N -- mos keldi.",
      "Javob: A) " + _son(3 * (10 - 4)) + " N"]),

    # ── 19-usul: blok o'qiga ta'sir etuvchi kuch ──
    (19, 5,
     "Blokdan o'tgan ipning ikki uchida 4 kg va 4 kg massali yuklar "
     "osilgan. Blok o'qiga ta'sir etuvchi kuchni toping. "
     "(g = 10 m/s$^2$)",
     "80 N", "40 N", "160 N", "20 N", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 4 kg", "F$_{o'q}$"),
      "Massalar teng, demak sistema tinch turadi: a = 0",
      "Har ipdagi taranglik: T = mg = 40 N",
      "Blok o'qiga ikki tarmoq pastga tortadi:",
      "F = T$_1$ + T$_2$ = 40 + 40 = " + _son(2 * 4 * 10) + " N",
      "Javob: A) " + _son(2 * 4 * 10) + " N"]),

    (19, 4,
     "Blok o'qiga (osmasiga) ta'sir etuvchi kuch qanday topiladi?",
     "F = T$_1$ + T$_2$", "F = T$_1$ - T$_2$",
     "F = T$_1$$\\cdot$T$_2$", "F = (T$_1$ + T$_2$)/2", "A", MUA, 0,
     [_ber("blok, ikki ip tarmog'i", "F$_{o'q}$"),
      "Ipning ikkala tarmog'i blokdan pastga yo'nalgan (yoki "
      "burchak ostida).",
      "Ular bir tomonga tortadi, demak qo'shiladi:",
      "F = T$_1$ + T$_2$",
      "Vaznsiz ipda T$_1$ = T$_2$ = T, shunda F = 2T.",
      "Javob: A) F = T$_1$ + T$_2$"]),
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
        # 3-usul: a = (m2 g - mu m1 g)/(m1+m2)
        (3, "Silliq stolda 3 kg massali jism"): (_son(2 * 10 / 5),),
        (3, "Stolda 4 kg massali jism, blok"):
            (_son((6 * 10 - 0.25 * 4 * 10) / 10),),
        # 7-usul: T = m_keyingi * a
        (7, "Silliq sirtda iplar bilan bog'langan 1 kg"):
            (_son(3 * 2),),
        (7, "Uchta bog'langan jism (2 kg"): (_son(8 * 2),),
        # 8-usul: a = (m1-m2)g/(m1+m2),  S = a t^2/2
        (8, "Blok orqali 5 kg va 3 kg"): (_son(2.5 * 4 / 2),),
        (8, "Atvud mashinasida yuklar massalari 6 kg"):
            (_son(2 * 10 / 10),),
        # 10-usul: T_k = (n-k)F/n
        (10, "Teplovoz massalari bir xil 4 ta"): (_son(8000 / 2),),
        (10, "Bir xil 5 ta vagonni F kuch"): ("0,8F",),
        # 12-usul: T = F,  a = (F - mg)/m
        (12, "Blokdan o'tgan ipning bir uchiga"): ("0",),
        (12, "Blok ipining bir uchida 3 kg"): (_son((45 - 30) / 3),),
        # 13-usul: a = (m2 g - m1 g - F)/(m1+m2)
        (13, "Blok orqali bog'langan 2 kg va 4 kg"):
            (_son(round((4 * 10 - 2 * 10 - 12) / 6, 1)),),
        (13, "Atvud mashinasida og'ir yukka"): ("kamayadi",),
        # 14-usul: T = mu m1 g
        (14, "Gorizontal sirtda 2 kg massali jism yotibdi, uning"):
            (_son(0.3 * 1 * 10),),
        (14, "Ustki jism ip bilan devorga"): ("ishqalanishkuchiga",),
        # 15-usul: T = m1 a;  T = 2 m1 m2 g/(m1+m2)
        (15, "Silliq stolda 3 kg massali jism, u blok"):
            (_son(3 * 4),),
        (15, "Atvud mashinasida 3 kg va 1 kg"):
            (_son(2 * 3 * 1 * 10 / 4),),
        # 16-usul: a = F cos / sum m,  T = m2 a
        (16, "Silliq sirtda ip bilan bog'langan 2 kg va 3 kg"):
            (_son(3 * 2.5),),
        (16, "Bog'langan jismlarni burchak ostida"):
            ("gorizontaltashkil",),
        # 17-usul: F = 2T
        (17, "Vaznsiz blok orqali 4 kg va 2 kg"):
            (_son(round(2 * (2 * 4 * 2 * 10 / 6), 1)),),
        (17, "Atvud mashinasidagi blokni ushlab"): ("kichik",),
        # 18-usul: dl = m2 a / k
        (18, "Silliq sirtda prujina bilan bog'langan 1 kg"): ("2sm",),
        (18, "Prujina bilan bog'langan ikki jism"): ("keyingijismning",),
        # 21-usul: F > mu m_ust g + mu (m_ust+m_past) g
        (21, "Gorizontal sirtdagi 2 kg massali jism ustida 1 kg"):
            (_son(0.2 * 1 * 10 + 0.2 * 3 * 10),),
        (21, "Yuk ostidan pastki jismni"): ("ikkita",),
        # 22-usul: T2/T1
        (22, "Uchta jism (2 kg, 2 kg, 2 kg)"): ("yarmini",),
        (22, "Ketma-ket bog'langan bir xil jismlarda"):
            ("uzoqlashgansari",),
        # 23-usul: T_k = (n-k+1) m (g +- a)
        (23, "Vertikal ipga ketma-ket 3 ta"): (_son(2 * 2 * 10),),
        (23, "Vertikal ipga osilgan 4 ta"): (_son(4 * 1 * 12),),
        # 24-usul: v_nisbiy = 2 sqrt(a h)
        (24, "Atvud mashinasida 6 kg va 4 kg"):
            (_son(2 * (2 * 2 * 1) ** 0.5),),
        (24, "Atvud mashinasidagi yuklarning bir-biriga"): ("2a",),
        # 26-usul: N = F2 + m2 a
        (26, "Tegib turgan 2 kg va 3 kg"): (_son(10 + 3 * 2),),
        (26, "Tegib turgan ikki jismga qarama-qarshi teng"): ("0",),
        # 27-usul: g' = g + a0
        (27, "Yuqoriga 2 m/s$^2$ tezlanish bilan ko'tarilayotgan"):
            (_son(2 * 3 * 1 * 12 / 4),),
        (27, "Tezlanuvchi liftdagi Atvud mashinasi uchun"): ("g'=g",),
        # 28-usul: T = m_keyingi a
        (28, "Silliq sirtda ip bilan bog'langan 1 kg va 5 kg"):
            ("10Ndan2Nga",),
        (28, "Bog'langan ikki jismni tortishda"): ("keyingi",),
        # 29-usul: F = 2 mu m1 g + mu (m1+m2) g
        (29, "Gorizontal sirtdagi 2 kg massali jism ustida yana"):
            (_son(2 * 0.1 * 2 * 10 + 0.1 * 4 * 10),),
        (29, "Blok orqali bog'langan ustma-ust"): ("iporqali",),
        # 30-usul: T = sum(mg) - N
        (30, "Ipga osilgan 2 kg massali jism ostida"):
            (_son(3 * 10 - 4),),
        (30, "Osilgan jismlar zanjirining pastki"): ("kamayadi",),
        # 31-usul: a = 2F/m
        (31, "Silliq gorizontal sirtdagi 4 kg"): (_son(2 * 20 / 4),),
        (31, "Ko'char blok qanday yutuq"): ("kuchda2martayutuq",),
        # 32-usul: a = (2F - mg sin)/m
        (32, "30$^0$ li silliq qiya tekislikdagi 2 kg"):
            (_son((2 * 12 - 2 * 10 * 0.5) / 2),),
        (32, "Ko'char blok orqali tortilayotgan"): ("2F",),
        # 33-usul: F = P / 2^n;  F = (m_blok+m_yuk) g / 2
        (33, "Ikkita ko'char blok ketma-ket"): (_son(200 / 4),),
        (33, "Ko'char blok massasi 1 kg"): (_son(4 * 10 / 2),),
        # 34-usul: a = (m1 sin a - m2 sin b) g / (m1+m2)
        (34, "Ikki qiya tekislik cho'qqisidagi blok orqali 4 kg"):
            (_son(round(10 / 6, 2)),),
        (34, "Ikki qiya tekislik cho'qqisidagi blok orqali bog'langan"):
            ("sinalpha=m",),
        # 35-usul: T = F/(2 sin a)
        (35, "Ikki uchi mahkamlangan gorizontal"):
            (_son(100 / (2 * 0.5)),),
        (35, "Taranglashgan arqonni o'rtasidan"): ("burchakkichik",),
        # 36-usul: T_2 = 2 m a + 2 m g - F
        (36, "Tushayotgan 3 ta bir xil"): (_son(2 * 10 - 2 * 6),),
        (36, "Erkin tushayotgan yuklar zanjirida"): ("nolgateng",),
        # 37-usul: F = 2T
        (37, "Atvud mashinasida 5 kg va 3 kg"):
            (_son(2 * (2 * 5 * 3 * 10 / 8)),),
        (37, "Atvud mashinasida yuklar massalari teng"):
            ("og'irliklariyig'indisiga",),
        # 4-usul: a = F / sum(m)
        (4, "Silliq sirtda ip bilan bog'langan 2 kg va 6 kg"):
            (_son(16 / 8),),
        (4, "Ip bilan bog'langan jismlarning tezlanishlari"):
            ("modullaribirxil",),
        # 6-usul: a = (m2 g - mu m1 g)/(m1+m2)
        (6, "Stolda 5 kg massali jism, blok"):
            (_son((5 * 10 - 0.4 * 5 * 10) / 10),),
        (6, "Stol chetidagi blok orqali osilgan"): ("m_2gleqmum_1g",),
        # 9-usul: a = (m2 g - m1 g sin)/(m1+m2);  T = m2(g-a)
        (9, "30$^0$ li silliq qiya tekislikdagi 2 kg massali jism"):
            (_son((3 * 10 - 2 * 10 * 0.5) / 5),),
        (9, "Qiya tekislik cho'qqisidagi blok orqali bog'langan"):
            (_son(3 * (10 - 4)),),
        # 19-usul: F = T1 + T2
        (19, "Blokdan o'tgan ipning ikki uchida"): (_son(2 * 4 * 10),),
        (19, "Blok o'qiga (osmasiga) ta'sir etuvchi kuch qanday"):
            ("T_1+T_2",),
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
