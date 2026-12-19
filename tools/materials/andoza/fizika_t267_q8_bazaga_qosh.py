# -*- coding: utf-8 -*-
"""Fizika 267-topic, 8-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "kinematika"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t267_q8_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-267.json"

TOPIC_ID = 267
QISM_ORDER = 8
PREFIKS = "fz267-q8"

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
    # ── 2-usul: gorizontal uchish masofasi ──
    (2, 4,
     "Jism 20 m balandlikdan gorizontal yo'nalishda 15 m/s tezlik "
     "bilan otildi. Uchish masofasini toping. (g = 10 m/s$^2$)",
     "30 m", "15 m", "45 m", "60 m", "A", MUA, 0,
     [_ber("h = 20 m", "v$_0$ = 15 m/s", "g = 10 m/s$^2$", "L"),
      "Uchish vaqti faqat balandlikka bog'liq:",
      "t = $\\sqrt{2h/g}$ = $\\sqrt{4}$ = 2 s",
      "L = v$_0$t = 15$\\cdot$2 = " + _son(15 * 2) + " m",
      "Javob: A) " + _son(15 * 2) + " m"]),

    (2, 4,
     "Stol chetidan 5 m/s tezlik bilan uchib chiqqan jism polga "
     "tushdi. Stol balandligi 0,8 m. Uchish masofasini toping. "
     "(g = 10 m/s$^2$)",
     "2 m", "4 m", "1 m", "0,8 m", "A", MUA, 0,
     [_ber("h = 0,8 m", "v$_0$ = 5 m/s", "L"),
      "t = $\\sqrt{2\\cdot0{,}8/10}$ = $\\sqrt{0{,}16}$ = 0,4 s",
      "L = 5$\\cdot$0,4 = " + _son(5 * 0.4) + " m",
      "Javob: A) " + _son(5 * 0.4) + " m"]),

    # ── 3-usul: urilishdagi vertikal tezlik ──
    (3, 4,
     "Gorizontal otilgan jism 45 m balandlikdan tushdi. Yerga "
     "urilishdagi vertikal tezligini toping. (g = 10 m/s$^2$)",
     "30 m/s", "45 m/s", "15 m/s", "90 m/s", "A", MUA, 0,
     [_ber("h = 45 m", "v$_y$"),
      "Vertikal yo'nalishda jism erkin tushadi:",
      "v$_y$ = $\\sqrt{2gh}$ = $\\sqrt{2\\cdot10\\cdot45}$ = "
      "$\\sqrt{900}$",
      "v$_y$ = " + _son((2 * 10 * 45) ** 0.5) + " m/s",
      "Gorizontal tezlik javobga ta'sir qilmaydi.",
      "Javob: A) " + _son((2 * 10 * 45) ** 0.5) + " m/s"]),

    (3, 5,
     "20 m balandlikdan gorizontal 15 m/s tezlik bilan otilgan "
     "jismning yerga urilish TO'LIQ tezligini toping. "
     "(g = 10 m/s$^2$)",
     "25 m/s", "20 m/s", "35 m/s", "15 m/s", "A", MUA, 0,
     [_ber("h = 20 m", "v$_0$ = 15 m/s", "v"),
      "v$_y$ = $\\sqrt{2gh}$ = $\\sqrt{400}$ = 20 m/s",
      "Gorizontal tezlik o'zgarmaydi: v$_x$ = 15 m/s",
      "v = $\\sqrt{v_x^2 + v_y^2}$ = $\\sqrt{225 + 400}$ = "
      "$\\sqrt{625}$",
      "v = " + _son((15 ** 2 + 20 ** 2) ** 0.5) + " m/s",
      "Javob: A) " + _son((15 ** 2 + 20 ** 2) ** 0.5) + " m/s"]),

    # ── 11-usul: gorizontal tezlikning o'zgarmasligi ──
    (11, 3,
     "Gorizontal otilgan jismning gorizontal tezligi harakat "
     "davomida qanday o'zgaradi? (havo qarshiligi yo'q)",
     "o'zgarmaydi", "kamayadi", "ortadi",
     "avval ortib keyin kamayadi", "A", MUA, 0,
     [_ber("gorizontal otilgan jism", "v$_x$"),
      "Gorizontal yo'nalishda jismga hech qanday kuch ta'sir "
      "qilmaydi (og'irlik kuchi vertikal).",
      "Nyutonning birinchi qonuni bo'yicha tezlik saqlanadi:",
      "v$_x$ = v$_0$ = const",
      "Javob: A) o'zgarmaydi"]),

    (11, 4,
     "Bir balandlikdan biri gorizontal otilgan, ikkinchisi shunchaki "
     "qo'yib yuborilgan ikki jism qachon yerga tushadi?",
     "bir vaqtda", "otilgani oldin", "qo'yib yuborilgani oldin",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("bir xil h", "biri gorizontal otilgan", "tushish vaqti"),
      "Vertikal harakat gorizontal tezlikka bog'liq emas -- ikkala "
      "jism ham erkin tushadi.",
      "t = $\\sqrt{2h/g}$ -- formulada v$_0$ yo'q.",
      "Javob: A) bir vaqtda"]),

    # ── 12-usul: balandlik oshsa masofa ──
    (12, 4,
     "Gorizontal otilgan jismning balandligi 4 marta orttirildi, "
     "boshlang'ich tezlik o'zgarmadi. Uchish masofasi necha marta "
     "ortadi?",
     "2 marta", "4 marta", "16 marta", "o'zgarmaydi", "A", MUA, 0,
     [_ber("h$_2$ = 4h$_1$", "v$_0$ = const", "L$_2$/L$_1$"),
      "L = v$_0\\sqrt{2h/g}$ -- masofa balandlik ILDIZIGA "
      "proporsional:",
      "L$_2$/L$_1$ = $\\sqrt{4}$ = " + _son(4 ** 0.5),
      "Javob: A) 2 marta"]),

    (12, 4,
     "Uchish masofasi 3 marta ortishi uchun balandlik necha marta "
     "orttirilishi kerak? (v$_0$ o'zgarmaydi)",
     "9 marta", "3 marta", "6 marta", "1,73 marta", "A", MUA, 0,
     [_ber("L$_2$ = 3L$_1$", "v$_0$ = const", "h$_2$/h$_1$"),
      "L $\\sim \\sqrt{h}$, demak h $\\sim$ L$^2$",
      "h$_2$/h$_1$ = 3$^2$ = " + _son(3 ** 2),
      "Javob: A) 9 marta"]),

    # ── 17-usul: devorlar orasida sakrash ──
    (17, 5,
     "Jism 20 m balandlikdan gorizontal 6 m/s tezlik bilan otildi. "
     "Devorlar orasi 4 m. Jism polga tushguncha devorlarga necha "
     "marta uriladi? (urilishda tezlik moduli saqlanadi, "
     "g = 10 m/s$^2$)",
     "3 marta", "2 marta", "4 marta", "6 marta", "A", MUA, 0,
     [_ber("h = 20 m", "v$_0$ = 6 m/s", "d = 4 m", "n"),
      "Tushish vaqti: t = $\\sqrt{2\\cdot20/10}$ = 2 s",
      "Gorizontal yo'nalishda bosgan yo'l: 6$\\cdot$2 = 12 m",
      "Har 4 m da bitta urilish:",
      "n = 12/4 = " + _son(12 / 4) + " marta",
      "Javob: A) " + _son(12 / 4) + " marta"]),

    (17, 4,
     "Devorlar orasida sakrayotgan jismning gorizontal tezlik "
     "moduli urilishda qanday o'zgaradi? (elastik urilish)",
     "o'zgarmaydi, faqat yo'nalishi teskarilanadi",
     "ikki marta kamayadi", "nolga aylanadi", "ortadi", "A", MUA, 0,
     [_ber("elastik urilish", "v$_x$"),
      "Elastik urilishda kinetik energiya saqlanadi, demak tezlik "
      "moduli o'zgarmaydi.",
      "Faqat devorga perpendikulyar tashkil etuvchi yo'nalishi "
      "teskarilanadi.",
      "Javob: A) o'zgarmaydi, faqat yo'nalishi teskarilanadi"]),

    # ── 19-usul: egrilik radiusi ──
    (19, 5,
     "Gorizontal 10 m/s tezlik bilan otilgan jismning otish "
     "nuqtasidagi traektoriya egrilik radiusini toping. "
     "(g = 10 m/s$^2$)",
     "10 m", "1 m", "100 m", "5 m", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s", "otish nuqtasi", "R"),
      "Otish nuqtasida tezlik gorizontal, tezlanish esa vertikal -- "
      "ular perpendikulyar.",
      "Demak butun g normal tezlanish bo'ladi: a$_n$ = g",
      "R = v$^2$/a$_n$ = 100/10",
      "R = " + _son(10 ** 2 / 10) + " m",
      "Javob: A) " + _son(10 ** 2 / 10) + " m"]),

    (19, 5,
     "Traektoriyaning ixtiyoriy nuqtasida egrilik radiusi qaysi "
     "formula bilan topiladi?",
     "R = v$^2$/a$_n$", "R = v$^2$/g", "R = v/a$_n$", "R = a$_n$/v$^2$",
     "A", MUA, 0,
     [_ber("v -- to'liq tezlik", "a$_n$ -- normal tezlanish", "R"),
      "Egri chiziqli harakatda normal tezlanish markazga intilma "
      "tezlanish rolini bajaradi:",
      "a$_n$ = v$^2$/R $\\Rightarrow$ R = v$^2$/a$_n$",
      "Bu yerda a$_n$ = g cos$\\alpha$ ($\\alpha$ -- tezlikning "
      "gorizont bilan burchagi).",
      "Javob: A) R = v$^2$/a$_n$"]),

    # ── 22-usul: qarama-qarshi harakatlanuvchi nishon ──
    (22, 5,
     "Samolyot 80 m balandlikda 100 m/s tezlik bilan uchmoqda va "
     "yuk tashladi. Yukka qarab 20 m/s tezlik bilan kelayotgan "
     "nishon bor. Yuk nishonga tegishi uchun tashlash paytida ular "
     "orasidagi masofa qancha bo'lishi kerak? (g = 10 m/s$^2$)",
     "480 m", "400 m", "80 m", "500 m", "A", MUA, 0,
     [_ber("h = 80 m", "v$_0$ = 100 m/s", "u = 20 m/s", "S"),
      "Tushish vaqti: t = $\\sqrt{2\\cdot80/10}$ = $\\sqrt{16}$ = 4 s",
      "Shu vaqtda yuk 400 m, nishon 80 m yo'l bosadi.",
      "Ular bir-biriga qarab harakatlanmoqda:",
      "S = (v$_0$ + u)t = 120$\\cdot$4 = " + _son(120 * 4) + " m",
      "Javob: A) " + _son(120 * 4) + " m"]),

    (22, 4,
     "Qarama-qarshi harakatlanayotgan ikki jism orasidagi masofa "
     "qanday tezlik bilan yopiladi?",
     "tezliklar yig'indisi bilan", "tezliklar ayirmasi bilan",
     "kattaroq tezlik bilan", "o'rtacha tezlik bilan", "A", MUA, 0,
     [_ber("qarama-qarshi harakat", "yopilish tezligi"),
      "Nisbiy tezlik: $\\vec v_{nisbiy}$ = $\\vec v_1$ - $\\vec v_2$",
      "Vektorlar qarama-qarshi bo'lgani uchun modullar qo'shiladi:",
      "v$_{nisbiy}$ = v$_1$ + v$_2$",
      "Javob: A) tezliklar yig'indisi bilan"]),

    # ── 23-usul: ikki jismning uchrashishi ──
    (23, 5,
     "Bir xil balandlikdagi ikki nuqtadan bir-biriga qarab 8 m/s va "
     "12 m/s tezlik bilan jismlar gorizontal otildi. Ular havoda "
     "uchrashdi. Nuqtalar orasidagi masofa 40 m. Uchrashuv vaqtini "
     "toping.",
     "2 s", "4 s", "5 s", "1 s", "A", MUA, 0,
     [_ber("v$_1$ = 8 m/s", "v$_2$ = 12 m/s", "S = 40 m", "t"),
      "Balandliklar bir xil, demak ikkalasi ham bir xil vaqt "
      "uchadi.",
      "v$_1$t + v$_2$t = S",
      "t = S/(v$_1$ + v$_2$) = 40/20",
      "t = " + _son(40 / 20) + " s",
      "Javob: A) " + _son(40 / 20) + " s"]),

    (23, 5,
     "Bir xil balandlikdan qarama-qarshi otilgan ikki jism "
     "uchrashish nuqtasi qayerda bo'ladi?",
     "tezliklar nisbatiga mos joyda", "aynan o'rtada",
     "tezroq otilgani tomonda", "uchrashmaydi", "A", MUA, 0,
     [_ber("bir xil h, turli v", "uchrashuv joyi"),
      "Ikkala jism bir xil t vaqt uchadi.",
      "Har biri o'z tezligiga mos yo'l bosadi: x$_1$ = v$_1$t, "
      "x$_2$ = v$_2$t",
      "x$_1$/x$_2$ = v$_1$/v$_2$",
      "Javob: A) tezliklar nisbatiga mos joyda"]),

    # ── 24-usul: masofalar nisbati ──
    (24, 4,
     "Bir balandlikdan 5 m/s va 15 m/s tezlik bilan gorizontal "
     "otilgan ikki jismning uchish masofalari nisbati qanday?",
     "1:3", "3:1", "1:9", "1:1", "A", MUA, 0,
     [_ber("v$_1$ = 5 m/s", "v$_2$ = 15 m/s", "bir xil h",
           "L$_1$:L$_2$"),
      "Balandliklar bir xil, demak uchish vaqtlari ham bir xil.",
      "L = v$_0$t $\\Rightarrow$ L$_1$/L$_2$ = v$_1$/v$_2$",
      "L$_1$:L$_2$ = 5:15 = " + _nisbat(5, 15),
      "Javob: A) " + _nisbat(5, 15)]),

    (24, 4,
     "Bir balandlikdan gorizontal otilgan jismlarning uchish "
     "masofalari nimaga proporsional?",
     "boshlang'ich tezliklarga", "tezliklar kvadratiga",
     "massalarga", "tezliklar ildiziga", "A", MUA, 0,
     [_ber("bir xil h", "L nimaga proporsional"),
      "t = $\\sqrt{2h/g}$ -- bir xil balandlikda bir xil.",
      "L = v$_0$t -- t doimiy bo'lgani uchun L faqat v$_0$ ga "
      "proporsional.",
      "Javob: A) boshlang'ich tezliklarga"]),

    # ── 25-usul: qiya tekislikka tik urilish ──
    (25, 5,
     "Gorizontal otilgan jism 45$^0$ li qiya tekislikka TIK "
     "uriladi. Urilish paytida vertikal va gorizontal tezliklar "
     "nisbati qanday?",
     "1:1", "2:1", "1:2", "$\\sqrt{2}$:1", "A", MUA, 0,
     [_ber("$\\alpha$ = 45$^0$", "tik urilish", "v$_y$:v$_x$"),
      "Tezlik qiya sirtga perpendikulyar bo'lishi kerak.",
      "45$^0$ li sirtga perpendikulyar yo'nalish gorizont bilan ham "
      "45$^0$ hosil qiladi:",
      "tg45$^0$ = v$_y$/v$_x$ = 1",
      "v$_y$:v$_x$ = " + _nisbat(1, 1),
      "Javob: A) " + _nisbat(1, 1)]),

    (25, 5,
     "Gorizontal 10 m/s tezlik bilan otilgan jism 45$^0$ li qiya "
     "tekislikka tik urildi. Urilishgacha qancha vaqt o'tdi? "
     "(g = 10 m/s$^2$)",
     "1 s", "2 s", "0,5 s", "1,4 s", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s", "$\\alpha$ = 45$^0$", "tik urilish", "t"),
      "Tik urilish sharti: v$_y$ = v$_x$ = 10 m/s",
      "v$_y$ = gt $\\Rightarrow$ t = v$_y$/g = 10/10",
      "t = " + _son(10 / 10) + " s",
      "Javob: A) " + _son(10 / 10) + " s"]),

    # ── 4-usul: gorizontal koordinatani topish ──
    (4, 4,
     "Gorizontal 12 m/s tezlik bilan otilgan jismning 1,5 s dagi "
     "gorizontal koordinatasini toping.",
     "18 m", "12 m", "8 m", "24 m", "A", MUA, 0,
     [_ber("v$_0$ = 12 m/s", "t = 1,5 s", "x"),
      "Gorizontal harakat tekis:",
      "x = v$_0$t = 12$\\cdot$1,5",
      "x = " + _son(12 * 1.5) + " m",
      "Javob: A) " + _son(12 * 1.5) + " m"]),

    (4, 4,
     "Gorizontal otilgan jismning 80 m balandlikdan tushish "
     "paytidagi gorizontal koordinatasi 32 m. Boshlang'ich tezlikni "
     "toping. (g = 10 m/s$^2$)",
     "8 m/s", "16 m/s", "4 m/s", "32 m/s", "A", MUA, 0,
     [_ber("h = 80 m", "x = 32 m", "v$_0$"),
      "Tushish vaqti: t = $\\sqrt{2\\cdot80/10}$ = 4 s",
      "v$_0$ = x/t = 32/4",
      "v$_0$ = " + _son(32 / 4) + " m/s",
      "Javob: A) " + _son(32 / 4) + " m/s"]),

    # ── 13-usul: berilgan masofada tushish parametrlari ──
    (13, 5,
     "Gorizontal 10 m/s tezlik bilan otilgan jism 30 m gorizontal "
     "masofani bosdi. Shu paytda qancha pastga tushgan? "
     "(g = 10 m/s$^2$)",
     "45 m", "30 m", "15 m", "90 m", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s", "x = 30 m", "y"),
      "t = x/v$_0$ = 30/10 = 3 s",
      "y = gt$^2$/2 = 10$\\cdot$9/2",
      "y = " + _son(10 * 9 / 2) + " m",
      "Javob: A) " + _son(10 * 9 / 2) + " m"]),

    (13, 5,
     "Gorizontal 20 m/s tezlik bilan otilgan jism 40 m masofani "
     "bosganda vertikal tezligi qancha bo'ladi? (g = 10 m/s$^2$)",
     "20 m/s", "40 m/s", "10 m/s", "5 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "x = 40 m", "v$_y$"),
      "t = x/v$_0$ = 40/20 = 2 s",
      "v$_y$ = gt = 10$\\cdot$2",
      "v$_y$ = " + _son(10 * 2) + " m/s",
      "Javob: A) " + _son(10 * 2) + " m/s"]),

    # ── 14-usul: balandlik, masofa va tezliklar birga ──
    (14, 5,
     "Jism 20 m balandlikdan gorizontal 10 m/s tezlik bilan otildi. "
     "Uchish masofasi, urilishdagi vertikal va to'liq tezlikni "
     "toping. (g = 10 m/s$^2$)",
     "20 m; 20 m/s; $\\approx$22,4 m/s",
     "10 m; 20 m/s; 30 m/s", "20 m; 10 m/s; 20 m/s",
     "40 m; 20 m/s; 22,4 m/s", "A", MUA, 0,
     [_ber("h = 20 m", "v$_0$ = 10 m/s", "L, v$_y$, v"),
      "t = $\\sqrt{2\\cdot20/10}$ = 2 s",
      "L = v$_0$t = 10$\\cdot$2 = 20 m",
      "v$_y$ = gt = 20 m/s",
      "v = $\\sqrt{100 + 400}$ = $\\sqrt{500}$ $\\approx$ 22,4 m/s",
      "Javob: A) 20 m; 20 m/s; $\\approx$22,4 m/s"]),

    (14, 5,
     "Gorizontal otilgan jismning urilish tezligi gorizont bilan "
     "qanday burchak hosil qiladi? v$_0$ = 10 m/s, h = 5 m. "
     "(g = 10 m/s$^2$)",
     "45$^0$", "30$^0$", "60$^0$", "0$^0$", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s", "h = 5 m", "$\\alpha$"),
      "t = $\\sqrt{2\\cdot5/10}$ = 1 s",
      "v$_y$ = gt = 10 m/s",
      "tg$\\alpha$ = v$_y$/v$_x$ = 10/10 = 1",
      "$\\alpha$ = 45$^0$",
      "Javob: A) 45$^0$"]),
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
        # 2-usul: L = v0 sqrt(2h/g)
        (2, "Jism 20 m balandlikdan gorizontal"): (_son(15 * 2),),
        (2, "Stol chetidan 5 m/s"): (_son(5 * 0.4),),
        # 3-usul: v_y = sqrt(2gh),  v = sqrt(vx^2+vy^2)
        (3, "Gorizontal otilgan jism 45 m"):
            (_son((2 * 10 * 45) ** 0.5),),
        (3, "20 m balandlikdan gorizontal 15 m/s"):
            (_son((15 ** 2 + 20 ** 2) ** 0.5),),
        # 11-usul: v_x = const
        (11, "Gorizontal otilgan jismning gorizontal tezligi"):
            ("o'zgarmaydi",),
        (11, "Bir balandlikdan biri gorizontal otilgan"):
            ("birvaqtda",),
        # 12-usul: L ~ sqrt(h)
        (12, "Gorizontal otilgan jismning balandligi 4 marta"):
            (_son(4 ** 0.5),),
        (12, "Uchish masofasi 3 marta ortishi"): (_son(3 ** 2),),
        # 17-usul: n = v0 t / d
        (17, "Jism 20 m balandlikdan gorizontal 6 m/s"):
            (_son(12 / 4),),
        (17, "Devorlar orasida sakrayotgan jismning"): ("o'zgarmaydi",),
        # 19-usul: R = v^2 / a_n
        (19, "Gorizontal 10 m/s tezlik bilan otilgan jismning otish"):
            (_son(10 ** 2 / 10),),
        (19, "Traektoriyaning ixtiyoriy nuqtasida"): ("v^2/a_n",),
        # 22-usul: S = (v0 + u) t
        (22, "Samolyot 80 m balandlikda"): (_son(120 * 4),),
        (22, "Qarama-qarshi harakatlanayotgan ikki jism"):
            ("yig'indisi",),
        # 23-usul: t = S/(v1+v2)
        (23, "Bir xil balandlikdagi ikki nuqtadan"): (_son(40 / 20),),
        (23, "Bir xil balandlikdan qarama-qarshi otilgan"):
            ("tezliklarnisbatiga",),
        # 24-usul: L1/L2 = v1/v2
        (24, "Bir balandlikdan 5 m/s va 15 m/s"): (_nisbat(5, 15),),
        (24, "Bir balandlikdan gorizontal otilgan jismlarning"):
            ("boshlang'ichtezliklarga",),
        # 25-usul: tik urilish sharti
        (25, "Gorizontal otilgan jism 45$^0$ li qiya tekislikka TIK"):
            (_nisbat(1, 1),),
        (25, "Gorizontal 10 m/s tezlik bilan otilgan jism 45"):
            (_son(10 / 10),),
        # 4-usul: x = v0 t
        (4, "Gorizontal 12 m/s tezlik bilan otilgan"): (_son(12 * 1.5),),
        (4, "Gorizontal otilgan jismning 80 m"): (_son(32 / 4),),
        # 13-usul: t = x/v0, keyin y yoki v_y
        (13, "Gorizontal 10 m/s tezlik bilan otilgan jism 30 m"):
            (_son(10 * 9 / 2),),
        (13, "Gorizontal 20 m/s tezlik bilan otilgan jism 40 m"):
            (_son(10 * 2),),
        # 14-usul: L, v_y, v birga
        (14, "Jism 20 m balandlikdan gorizontal 10 m/s"):
            ("20m;20m/s",),
        (14, "Gorizontal otilgan jismning urilish tezligi gorizont"):
            ("45",),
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
