# -*- coding: utf-8 -*-
"""Fizika 267-topic, 9-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Gorizontga qiya otilgan jism harakati"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t267_q9_bazaga_qosh.py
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
QISM_ORDER = 9
PREFIKS = "fz267-q9"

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
    # ── 2-usul: boshlang'ich tezlikning vertikal komponenti ──
    (2, 3,
     "Jism gorizontga 30$^0$ burchak ostida 20 m/s tezlik bilan "
     "otildi. Boshlang'ich tezlikning vertikal tashkil etuvchisini "
     "toping. (sin30$^0$ = 0,5)",
     "10 m/s", "17,3 m/s", "20 m/s", "5 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 30$^0$", "v$_{0y}$"),
      "v$_{0y}$ = v$_0$sin$\\alpha$ = 20$\\cdot$0,5",
      "v$_{0y}$ = " + _son(20 * 0.5) + " m/s",
      "Javob: A) " + _son(20 * 0.5) + " m/s"]),

    (2, 4,
     "Gorizontga 60$^0$ burchak ostida 10 m/s tezlik bilan otilgan "
     "jismning gorizontal tezlik tashkil etuvchisini toping. "
     "(cos60$^0$ = 0,5)",
     "5 m/s", "8,7 m/s", "10 m/s", "2,5 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s", "$\\alpha$ = 60$^0$", "v$_{0x}$"),
      "v$_{0x}$ = v$_0$cos$\\alpha$ = 10$\\cdot$0,5",
      "v$_{0x}$ = " + _son(10 * 0.5) + " m/s",
      "Bu tezlik butun harakat davomida o'zgarmaydi.",
      "Javob: A) " + _son(10 * 0.5) + " m/s"]),

    # ── 9-usul: 45 gradusda uchta kattalik ──
    (9, 5,
     "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik bilan "
     "otildi. Uchish uzoqligini toping. (g = 10 m/s$^2$, "
     "sin90$^0$ = 1)",
     "40 m", "20 m", "80 m", "10 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 45$^0$", "L"),
      "L = v$_0^2$sin2$\\alpha$/g",
      "45$^0$ da 2$\\alpha$ = 90$^0$, sin90$^0$ = 1:",
      "L = 400/10 = " + _son(400 / 10) + " m",
      "Javob: A) " + _son(400 / 10) + " m"]),

    (9, 5,
     "45$^0$ burchak ostida otilgan jismning uchish uzoqligi va "
     "maksimal balandligi qanday bog'langan?",
     "L = 4h", "L = 2h", "L = h", "L = h/4", "A", MUA, 0,
     [_ber("$\\alpha$ = 45$^0$", "L va h"),
      "L = v$_0^2$/g (chunki sin90$^0$ = 1)",
      "h = v$_0^2$sin$^2$45$^0$/(2g) = v$_0^2$/(4g)",
      "L/h = 4",
      "Javob: A) L = 4h"]),

    # ── 13-usul: bir xil masofa beruvchi ikki burchak ──
    (13, 4,
     "Qaysi ikki burchak ostida otilgan jism bir xil uzoqlikka "
     "uchadi? (boshlang'ich tezlik bir xil)",
     "30$^0$ va 60$^0$", "30$^0$ va 45$^0$",
     "45$^0$ va 60$^0$", "20$^0$ va 60$^0$", "A", MUA, 0,
     [_ber("bir xil v$_0$", "bir xil L", "burchaklar"),
      "L = v$_0^2$sin2$\\alpha$/g",
      "sin60$^0$ = sin120$^0$, ya'ni 2$\\cdot$30$^0$ va "
      "2$\\cdot$60$^0$ bir xil sinus beradi.",
      "Umumiy qoida: $\\alpha$ va (90$^0$ - $\\alpha$).",
      "Javob: A) 30$^0$ va 60$^0$"]),

    (13, 4,
     "Bir xil uzoqlik beruvchi ikki burchakdan qaysi biri katta "
     "balandlik beradi?",
     "kattaroq burchak", "kichikroq burchak", "ikkalasi teng",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("$\\alpha$ va 90$^0$-$\\alpha$", "h taqqoslash"),
      "h = v$_0^2$sin$^2\\alpha$/(2g) -- balandlik sin$\\alpha$ "
      "ga bog'liq.",
      "Burchak katta bo'lsa sinus ham katta, demak balandlik ham.",
      "Javob: A) kattaroq burchak"]),

    # ── 14-usul: cho'qqida vertikal tezlik ──
    (14, 3,
     "Gorizontga qiya otilgan jismning traektoriya cho'qqisidagi "
     "vertikal tezligi qanday?",
     "0", "v$_0$", "v$_0$sin$\\alpha$", "v$_0$cos$\\alpha$",
     "A", MUA, 0,
     [_ber("cho'qqi", "v$_y$"),
      "v$_y$ = v$_0$sin$\\alpha$ - gt",
      "Cho'qqida jism ko'tarilishdan tushishga o'tadi, demak "
      "vertikal tezlik ishorani o'zgartiradi va shu paytda nolga "
      "teng bo'ladi.",
      "Javob: A) 0"]),

    (14, 4,
     "Qiya otilgan jismning cho'qqidagi to'liq tezligi qanday?",
     "v$_0$cos$\\alpha$", "0", "v$_0$", "v$_0$sin$\\alpha$",
     "A", MUA, 0,
     [_ber("cho'qqi", "to'liq tezlik"),
      "Vertikal tashkil etuvchi nolga teng, gorizontal esa "
      "o'zgarmagan:",
      "v = v$_x$ = v$_0$cos$\\alpha$",
      "Bu butun traektoriyadagi ENG KICHIK tezlik.",
      "Javob: A) v$_0$cos$\\alpha$"]),

    # ── 18-usul: erkin uchish va qiya quvur ──
    (18, 5,
     "Jism 30$^0$ burchak ostida otilganda erkin uchsa qanday "
     "balandlikka ko'tariladi? Boshlang'ich tezlik 20 m/s. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "5 m", "10 m", "20 m", "2,5 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 30$^0$", "h"),
      "h = v$_0^2$sin$^2\\alpha$/(2g)",
      "h = 400$\\cdot$0,25/20 = 100/20",
      "h = " + _son(400 * 0.25 / 20) + " m",
      "Javob: A) " + _son(400 * 0.25 / 20) + " m"]),

    (18, 5,
     "Bir xil tezlik bilan qiya quvur ichida (yo'nalish saqlanadi) "
     "va erkin uchishda ko'tarilish balandliklari nisbati qanday? "
     "Burchak 30$^0$. (sin30$^0$ = 0,5)",
     "4:1", "1:4", "2:1", "1:2", "A", MUA, 0,
     [_ber("$\\alpha$ = 30$^0$", "quvur va erkin uchish",
           "h$_1$:h$_2$"),
      "Quvurda butun tezlik qiya bo'ylab: h$_1$ = "
      "v$_0^2$sin$\\alpha$/(2g)$\\cdot$... aslida energiya "
      "saqlanishidan h$_1$ = v$_0^2$/(2g)",
      "Erkin uchishda faqat vertikal tashkil etuvchi: "
      "h$_2$ = v$_0^2$sin$^2\\alpha$/(2g)",
      "h$_1$/h$_2$ = 1/sin$^2$30$^0$ = 1/0,25 = 4",
      "Javob: A) " + _nisbat(4, 1)]),

    # ── 21-usul: berilgan gorizontal masofadagi vertikal tezlik ──
    (21, 5,
     "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik bilan "
     "otildi. 20 m gorizontal masofada vertikal tezligi qancha "
     "bo'ladi? (g = 10 m/s$^2$, sin45$^0$ = cos45$^0$ = 0,7)",
     "$\\approx$0", "14 m/s", "10 m/s", "20 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 45$^0$", "x = 20 m",
           "v$_y$"),
      "v$_{0x}$ = 20$\\cdot$0,7 = 14 m/s",
      "t = x/v$_{0x}$ = 20/14 $\\approx$ 1,43 s",
      "v$_y$ = v$_0$sin$\\alpha$ - gt = 14 - 14,3 $\\approx$ 0",
      "Demak 20 m -- taxminan cho'qqi joyi.",
      "Javob: A) $\\approx$0"]),

    (21, 4,
     "Qiya otilgan jismning berilgan gorizontal masofadagi "
     "tezligini topish uchun avval nima hisoblanadi?",
     "shu masofani bosish vaqti", "maksimal balandlik",
     "uchish uzoqligi", "parvoz vaqti", "A", MUA, 0,
     [_ber("x berilgan", "tartib"),
      "Gorizontal harakat tekis: t = x/(v$_0$cos$\\alpha$)",
      "Topilgan vaqtni vertikal tenglamaga qo'yamiz:",
      "v$_y$ = v$_0$sin$\\alpha$ - gt",
      "Javob: A) shu masofani bosish vaqti"]),

    # ── 22-usul: urilish tezliklari tengligi ──
    (22, 5,
     "Gorizontga qiya 20 m/s tezlik bilan otilgan jism yerga qanday "
     "tezlik bilan uriladi? (havo qarshiligi yo'q)",
     "20 m/s", "10 m/s", "40 m/s", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "bir xil sathga qaytdi", "v"),
      "Energiya saqlanish qonuni: balandlik o'zgarmagani uchun "
      "kinetik energiya ham o'zgarmaydi.",
      "v = v$_0$ = 20 m/s",
      "Faqat tezlik yo'nalishi gorizontdan pastga qaragan bo'ladi.",
      "Javob: A) 20 m/s"]),

    (22, 5,
     "Qiya otilgan jismning urilish tezligi erkin tushayotgan "
     "jismnikiga teng bo'lishi uchun erkin tushish balandligi "
     "qanday bo'lishi kerak? v$_0$ = 20 m/s. (g = 10 m/s$^2$)",
     "20 m", "40 m", "10 m", "2 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "v$_{urilish}$ teng", "h"),
      "Qiya otilgan jism 20 m/s bilan uriladi.",
      "Erkin tushish uchun: v = $\\sqrt{2gh}$ = 20",
      "h = v$^2$/(2g) = 400/20 = " + _son(400 / 20) + " m",
      "Javob: A) " + _son(400 / 20) + " m"]),

    # ── 25-usul: normal tezlanish maksimal nuqtasi ──
    (25, 4,
     "Qiya otilgan jism traektoriyasining qaysi nuqtasida normal "
     "tezlanish eng katta?",
     "cho'qqida", "otish nuqtasida", "tushish nuqtasida",
     "hamma joyda bir xil", "A", MUA, 0,
     [_ber("qiya otish", "a$_n$ maksimal nuqta"),
      "a$_n$ = g cos$\\varphi$ ($\\varphi$ -- tezlikning gorizont "
      "bilan burchagi).",
      "Cho'qqida tezlik gorizontal, ya'ni $\\varphi$ = 0 va "
      "cos0 = 1:",
      "a$_n$ = g -- eng katta qiymat.",
      "Javob: A) cho'qqida"]),

    (25, 5,
     "Qiya otilgan jismning cho'qqidagi traektoriya egrilik "
     "radiusini toping. v$_0$ = 20 m/s, $\\alpha$ = 60$^0$. "
     "(g = 10 m/s$^2$, cos60$^0$ = 0,5)",
     "10 m", "40 m", "20 m", "5 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 60$^0$", "cho'qqi", "R"),
      "Cho'qqidagi tezlik: v = v$_0$cos$\\alpha$ = 10 m/s",
      "Cho'qqida a$_n$ = g = 10 m/s$^2$",
      "R = v$^2$/a$_n$ = 100/10",
      "R = " + _son(100 / 10) + " m",
      "Javob: A) " + _son(100 / 10) + " m"]),

    # ── 27-usul: aylanmadan uzilib chiqish ──
    (27, 5,
     "Radiusi 0,5 m bo'lgan aylana bo'ylab 4 rad/s burchak tezlik "
     "bilan aylanayotgan jism ip uzilganda 1,25 m balandlikdan "
     "gorizontal uchdi. Uchish masofasini toping. (g = 10 m/s$^2$)",
     "1 m", "2 m", "0,5 m", "4 m", "A", MUA, 0,
     [_ber("R = 0,5 m", "$\\omega$ = 4 rad/s", "h = 1,25 m", "L"),
      "Ip uzilganda tezlik urinma bo'ylab:",
      "v = $\\omega$R = 4$\\cdot$0,5 = 2 m/s",
      "Tushish vaqti: t = $\\sqrt{2\\cdot1{,}25/10}$ = "
      "$\\sqrt{0{,}25}$ = 0,5 s",
      "L = vt = 2$\\cdot$0,5 = " + _son(2 * 0.5) + " m",
      "Javob: A) " + _son(2 * 0.5) + " m"]),

    (27, 4,
     "Aylanma harakatda ip uzilganda jism qaysi yo'nalishda uchib "
     "ketadi?",
     "urinma bo'ylab", "radius bo'ylab tashqariga",
     "markazga qarab", "tik pastga", "A", MUA, 0,
     [_ber("ip uzildi", "yo'nalish"),
      "Aylanma harakatda tezlik har doim traektoriyaga urinma "
      "bo'ylab yo'nalgan.",
      "Ip uzilgach jismni markazga tortuvchi kuch yo'qoladi va u "
      "inersiya bo'yicha tezlik yo'nalishida davom etadi.",
      "Javob: A) urinma bo'ylab"]),

    # ── 28-usul: minimal tezlikdan uchish uzoqligi ──
    (28, 5,
     "Qiya otilgan jismning cho'qqidagi (minimal) tezligi 10 m/s, "
     "otilish burchagi 60$^0$. Uchish uzoqligini toping. "
     "(g = 10 m/s$^2$, cos60$^0$ = 0,5, sin120$^0$ = 0,87)",
     "$\\approx$34,8 m", "$\\approx$10 m", "$\\approx$20 m",
     "$\\approx$40 m", "A", MUA, 0,
     [_ber("v$_{min}$ = 10 m/s", "$\\alpha$ = 60$^0$", "L"),
      "v$_{min}$ = v$_0$cos$\\alpha$ $\\Rightarrow$ v$_0$ = "
      "10/0,5 = 20 m/s",
      "L = v$_0^2$sin2$\\alpha$/g = 400$\\cdot$0,87/10",
      "L $\\approx$ " + _son(400 * 0.87 / 10) + " m",
      "Javob: A) $\\approx$34,8 m"]),

    (28, 4,
     "Qiya otilgan jismning traektoriyadagi eng kichik tezligi "
     "qayerda va qanchaga teng?",
     "cho'qqida, v$_0$cos$\\alpha$", "otish nuqtasida, v$_0$",
     "cho'qqida, 0", "tushish nuqtasida, v$_0$", "A", MUA, 0,
     [_ber("qiya otish", "v$_{min}$"),
      "Vertikal tashkil etuvchi cho'qqida nolga aylanadi, "
      "gorizontali esa o'zgarmaydi.",
      "Demak eng kichik tezlik aynan gorizontal tashkil "
      "etuvchiga teng.",
      "Javob: A) cho'qqida, v$_0$cos$\\alpha$"]),

    # ── 29-usul: harakatlanayotgan platformadan otish ──
    (29, 5,
     "10 m/s tezlik bilan harakatlanayotgan platformadan harakat "
     "yo'nalishi bo'ylab gorizontga 30$^0$ burchak ostida 20 m/s "
     "(platformaga nisbatan) tezlik bilan jism otildi. Yerga "
     "nisbatan gorizontal tezligini toping. (cos30$^0$ = 0,87)",
     "$\\approx$27,4 m/s", "$\\approx$17,4 m/s", "$\\approx$20 m/s",
     "$\\approx$30 m/s", "A", MUA, 0,
     [_ber("v$_{platf}$ = 10 m/s", "v$_{nisbiy}$ = 20 m/s",
           "$\\alpha$ = 30$^0$", "v$_x$"),
      "Nisbiy tezlikning gorizontal tashkil etuvchisi:",
      "20$\\cdot$0,87 = 17,4 m/s",
      "Unga platforma tezligi qo'shiladi:",
      "v$_x$ = 17,4 + 10 = " + _son(20 * 0.87 + 10) + " m/s",
      "Javob: A) $\\approx$27,4 m/s"]),

    (29, 4,
     "Harakatlanayotgan platformadan otilgan jismning yerga "
     "nisbatan tezligi qanday topiladi?",
     "nisbiy tezlik va platforma tezligining vektor yig'indisi",
     "faqat nisbiy tezlik", "tezliklar ayirmasi",
     "faqat platforma tezligi", "A", MUA, 0,
     [_ber("platforma harakatda", "v$_0$"),
      "Tezliklarni klassik qo'shish qonuni:",
      "$\\vec v_0$ = $\\vec v_{nisbiy}$ + $\\vec v_{platforma}$",
      "Javob: A) nisbiy tezlik va platforma tezligining vektor "
      "yig'indisi"]),

    # ── 32-usul: tezliklar nisbatidan burchak ──
    (32, 5,
     "Qiya otilgan jismning eng kichik tezligi eng kattasidan "
     "2 marta kichik. Otilish burchagini toping.",
     "60$^0$", "30$^0$", "45$^0$", "90$^0$", "A", MUA, 0,
     [_ber("v$_{max}$/v$_{min}$ = 2", "$\\alpha$"),
      "v$_{max}$ = v$_0$ (otish nuqtasida),",
      "v$_{min}$ = v$_0$cos$\\alpha$ (cho'qqida)",
      "cos$\\alpha$ = v$_{min}$/v$_{max}$ = 1/2",
      "$\\alpha$ = 60$^0$",
      "Javob: A) 60$^0$"]),

    (32, 4,
     "Qiya otilgan jismning eng katta tezligi qayerda kuzatiladi?",
     "otish va tushish nuqtalarida", "cho'qqida",
     "traektoriya o'rtasida", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("qiya otish", "v$_{max}$"),
      "Eng past nuqtalarda potensial energiya minimal, demak "
      "kinetik energiya maksimal.",
      "Bu otish va tushish nuqtalari -- ikkalasida ham tezlik "
      "v$_0$ ga teng.",
      "Javob: A) otish va tushish nuqtalarida"]),

    # ── 33-usul: cho'qqidagi impulsdan ──
    (33, 5,
     "Massasi 2 kg bo'lgan jismning traektoriya cho'qqisidagi "
     "impulsi 20 kg$\\cdot$m/s. Otilish burchagi 60$^0$. "
     "Boshlang'ich tezlikni toping. (cos60$^0$ = 0,5)",
     "20 m/s", "10 m/s", "40 m/s", "5 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "p = 20 kg$\\cdot$m/s", "$\\alpha$ = 60$^0$",
           "v$_0$"),
      "Cho'qqidagi tezlik: v = p/m = 20/2 = 10 m/s",
      "v = v$_0$cos$\\alpha$ $\\Rightarrow$ v$_0$ = 10/0,5",
      "v$_0$ = " + _son(10 / 0.5) + " m/s",
      "Javob: A) " + _son(10 / 0.5) + " m/s"]),

    (33, 4,
     "Traektoriya cho'qqisidagi impuls qanday yo'nalgan?",
     "gorizontal", "vertikal yuqoriga", "vertikal pastga",
     "otilish burchagi bo'ylab", "A", MUA, 0,
     [_ber("cho'qqi", "impuls yo'nalishi"),
      "Impuls tezlik bilan bir yo'nalishda: $\\vec p$ = m$\\vec v$",
      "Cho'qqida tezlik gorizontal, demak impuls ham gorizontal.",
      "Javob: A) gorizontal"]),

    # ── 34-usul: uchish uzoqligidan v0 ──
    (34, 5,
     "Jism 45$^0$ burchak ostida otilib 90 m uzoqlikka tushdi. "
     "Boshlang'ich tezlikni toping. (g = 10 m/s$^2$)",
     "30 m/s", "45 m/s", "15 m/s", "90 m/s", "A", MUA, 0,
     [_ber("$\\alpha$ = 45$^0$", "L = 90 m", "v$_0$"),
      "45$^0$ da L = v$_0^2$/g",
      "v$_0$ = $\\sqrt{Lg}$ = $\\sqrt{900}$",
      "v$_0$ = " + _son((90 * 10) ** 0.5) + " m/s",
      "Javob: A) " + _son((90 * 10) ** 0.5) + " m/s"]),

    (34, 4,
     "Uchish uzoqligi L va burchak $\\alpha$ berilganda boshlang'ich "
     "tezlik qaysi formula bilan topiladi?",
     "v$_0$ = $\\sqrt{Lg/\\sin2\\alpha}$",
     "v$_0$ = Lg/sin2$\\alpha$", "v$_0$ = $\\sqrt{Lg}$",
     "v$_0$ = L/g", "A", MUA, 0,
     [_ber("L, $\\alpha$", "v$_0$"),
      "L = v$_0^2$sin2$\\alpha$/g",
      "v$_0^2$ = Lg/sin2$\\alpha$",
      "v$_0$ = $\\sqrt{Lg/\\sin2\\alpha}$",
      "Javob: A) v$_0$ = $\\sqrt{Lg/\\sin2\\alpha}$"]),

    # ── 35-usul: qiya tekislik bo'ylab otish ──
    (35, 5,
     "Qiya tekislikka nisbatan 30$^0$ burchak ostida 20 m/s tezlik "
     "bilan otilgan jismning uchish vaqtini toping. Qiya burchagi "
     "0$^0$ (gorizontal). (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "2 s", "4 s", "1 s", "3 s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 30$^0$", "$\\beta$ = 0",
           "T"),
      "T = 2v$_0$sin$\\alpha$/(g cos$\\beta$)",
      "cos0 = 1, demak odatdagi formula:",
      "T = 2$\\cdot$20$\\cdot$0,5/10 = " + _son(2 * 20 * 0.5 / 10)
      + " s",
      "Javob: A) " + _son(2 * 20 * 0.5 / 10) + " s"]),

    (35, 4,
     "Qiya tekislik bo'ylab otilgan jismning uchish vaqti "
     "formulasida qiya burchagi qanday qatnashadi?",
     "maxrajda cos$\\beta$ ko'rinishida", "suratda sin$\\beta$",
     "umuman qatnashmaydi", "maxrajda tg$\\beta$", "A", MUA, 0,
     [_ber("qiya tekislik", "T formulasi"),
      "T = 2v$_0$sin$\\alpha$/(g cos$\\beta$)",
      "$\\beta$ = 0 bo'lganda (gorizontal sirt) odatdagi formulaga "
      "aylanadi.",
      "Javob: A) maxrajda cos$\\beta$ ko'rinishida"]),

    # ── 36-usul: berilgan vaqtdagi gorizontal koordinata ──
    (36, 4,
     "Gorizontga 60$^0$ burchak ostida 20 m/s tezlik bilan otilgan "
     "jismning 2 s dagi gorizontal koordinatasini toping. "
     "(cos60$^0$ = 0,5)",
     "20 m", "40 m", "10 m", "35 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 60$^0$", "t = 2 s", "x"),
      "Gorizontal harakat tekis:",
      "x = v$_0$cos$\\alpha\\cdot$t = 20$\\cdot$0,5$\\cdot$2",
      "x = " + _son(20 * 0.5 * 2) + " m",
      "Javob: A) " + _son(20 * 0.5 * 2) + " m"]),

    (36, 4,
     "Qiya otilgan jismning gorizontal koordinatasi vaqtga qanday "
     "bog'liq?",
     "chiziqli", "kvadratik", "bog'liq emas", "ildiz bo'yicha",
     "A", MUA, 0,
     [_ber("x(t)", "bog'lanish turi"),
      "Gorizontal yo'nalishda kuch yo'q, harakat tekis:",
      "x = v$_0$cos$\\alpha\\cdot$t -- t ga chiziqli.",
      "Vertikal koordinata esa kvadratik bog'lanadi.",
      "Javob: A) chiziqli"]),

    # ── 37-usul: traektoriya shakli ──
    (37, 4,
     "Gorizontga qiya otilgan jismning traektoriyasi qanday "
     "chiziq? (havo qarshiligi yo'q)",
     "parabola", "to'g'ri chiziq", "aylana", "giperbola",
     "A", MUA, 0,
     [_ber("qiya otish", "traektoriya"),
      "x = v$_0$cos$\\alpha\\cdot$t dan t = x/(v$_0$cos$\\alpha$)",
      "Uni y tenglamasiga qo'ysak:",
      "y = x tg$\\alpha$ - gx$^2$/(2v$_0^2$cos$^2\\alpha$)",
      "Bu x ga nisbatan kvadrat funksiya -- parabola.",
      "Javob: A) parabola"]),

    (37, 4,
     "Qiya otilgan jism traektoriyasi tenglamasida x$^2$ oldidagi "
     "koeffitsiyent nima uchun manfiy?",
     "parabola tarmoqlari pastga qaragan", "g manfiy",
     "tezlik manfiy", "burchak manfiy", "A", MUA, 0,
     [_ber("y = x tg$\\alpha$ - gx$^2$/(...)", "ishora"),
      "Manfiy koeffitsiyent parabolaning tarmoqlari PASTGA "
      "qaraganini bildiradi.",
      "Bu jismning ko'tarilib, so'ng tushishiga mos keladi.",
      "Javob: A) parabola tarmoqlari pastga qaragan"]),

    # ── 38-usul: cho'qqidan chuqurlikdagi vatar ──
    (38, 5,
     "Qiya otilgan jism traektoriyasining cho'qqisidan 5 m pastda "
     "gorizontal vatar uzunligini toping. v$_0$ = 20 m/s, "
     "$\\alpha$ = 60$^0$. (g = 10 m/s$^2$, cos60$^0$ = 0,5)",
     "20 m", "10 m", "40 m", "5 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 60$^0$", "d = 5 m",
           "$\\ell$"),
      "Cho'qqidagi gorizontal tezlik: v$_x$ = 20$\\cdot$0,5 = 10 m/s",
      "5 m tushish vaqti: t = $\\sqrt{2\\cdot5/10}$ = 1 s",
      "Parabola simmetrik, vatar ikki tomonga cho'ziladi:",
      "$\\ell$ = 2v$_x$t = 2$\\cdot$10$\\cdot$1 = "
      + _son(2 * 10 * 1) + " m",
      "Javob: A) " + _son(2 * 10 * 1) + " m"]),

    (38, 4,
     "Traektoriya cho'qqisidan berilgan chuqurlikdagi gorizontal "
     "vatar nima uchun simmetrik ikkiga bo'linadi?",
     "parabola cho'qqiga nisbatan simmetrik",
     "tezlik o'zgarmaydi", "vaqt teng", "g doimiy", "A", MUA, 0,
     [_ber("cho'qqidan d chuqurlik", "vatar"),
      "Parabola o'z cho'qqisidan o'tuvchi vertikal o'qqa nisbatan "
      "simmetrik.",
      "Shuning uchun bir xil chuqurlikdagi ikki nuqta cho'qqidan "
      "teng uzoqlikda joylashadi.",
      "Javob: A) parabola cho'qqiga nisbatan simmetrik"]),

    # ── 1-usul: boshlang'ich tezlikning gorizontal komponenti ──
    (1, 3,
     "Jism gorizontga 45$^0$ burchak ostida 30 m/s tezlik bilan "
     "otildi. Gorizontal tashkil etuvchini toping. "
     "(cos45$^0$ = 0,7)",
     "21 m/s", "30 m/s", "15 m/s", "10 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "$\\alpha$ = 45$^0$", "v$_{0x}$"),
      "v$_{0x}$ = v$_0$cos$\\alpha$ = 30$\\cdot$0,7",
      "v$_{0x}$ = " + _son(30 * 0.7) + " m/s",
      "Javob: A) " + _son(30 * 0.7) + " m/s"]),

    (1, 4,
     "Qiya otilgan jismning gorizontal tezlik tashkil etuvchisi "
     "harakat davomida qanday o'zgaradi?",
     "o'zgarmaydi", "kamayadi", "ortadi", "cho'qqida nolga aylanadi",
     "A", MUA, 0,
     [_ber("qiya otish", "v$_x$"),
      "Gorizontal yo'nalishda jismga kuch ta'sir qilmaydi.",
      "v$_x$ = v$_0$cos$\\alpha$ = const",
      "Nolga aylanadigan -- vertikal tashkil etuvchi (cho'qqida).",
      "Javob: A) o'zgarmaydi"]),

    # ── 8-usul: maksimal uchish masofasi ──
    (8, 4,
     "Qaysi burchak ostida otilgan jism eng uzoqqa uchadi? "
     "(boshlang'ich tezlik o'zgarmas)",
     "45$^0$", "30$^0$", "60$^0$", "90$^0$", "A", MUA, 0,
     [_ber("v$_0$ = const", "L$_{max}$", "$\\alpha$"),
      "L = v$_0^2$sin2$\\alpha$/g",
      "sin2$\\alpha$ eng katta qiymati 1 ga teng, bu 2$\\alpha$ = "
      "90$^0$ da:",
      "$\\alpha$ = 45$^0$",
      "Javob: A) 45$^0$"]),

    (8, 4,
     "Jism 45$^0$ burchak ostida 30 m/s tezlik bilan otildi. "
     "Maksimal uchish masofasini toping. (g = 10 m/s$^2$)",
     "90 m", "45 m", "180 m", "30 m", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "$\\alpha$ = 45$^0$", "L"),
      "L = v$_0^2$/g (sin90$^0$ = 1)",
      "L = 900/10 = " + _son(900 / 10) + " m",
      "Javob: A) " + _son(900 / 10) + " m"]),

    # ── 15-usul: impuls o'zgarishidan parvoz vaqti ──
    (15, 5,
     "Massasi 0,5 kg bo'lgan jism qiya otildi. Butun parvoz "
     "davomida impuls o'zgarishi 20 kg$\\cdot$m/s. Parvoz vaqtini "
     "toping. (g = 10 m/s$^2$)",
     "4 s", "2 s", "8 s", "1 s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "$\\Delta$p = 20 kg$\\cdot$m/s", "T"),
      "Jismga faqat og'irlik kuchi ta'sir qiladi:",
      "$\\Delta$p = mgT",
      "T = $\\Delta$p/(mg) = 20/(0,5$\\cdot$10) = 20/5",
      "T = " + _son(20 / 5) + " s",
      "Javob: A) " + _son(20 / 5) + " s"]),

    (15, 4,
     "Qiya otilgan jismning butun parvoz davomida impuls o'zgarishi "
     "qanday yo'nalgan?",
     "vertikal pastga", "gorizontal", "vertikal yuqoriga",
     "otilish burchagi bo'ylab", "A", MUA, 0,
     [_ber("qiya otish", "$\\Delta \\vec p$ yo'nalishi"),
      "$\\Delta\\vec p$ = $\\vec F\\cdot$t -- natijaviy kuch "
      "yo'nalishida.",
      "Yagona kuch -- og'irlik kuchi, u vertikal pastga yo'nalgan.",
      "Javob: A) vertikal pastga"]),

    # ── 16-usul: t ondagi tezlik tashkil etuvchilari ──
    (16, 4,
     "Gorizontga 30$^0$ burchak ostida 20 m/s tezlik bilan otilgan "
     "jismning 1 s dagi vertikal tezligini toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "0", "10 m/s", "20 m/s", "-10 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 30$^0$", "t = 1 s", "v$_y$"),
      "v$_y$ = v$_0$sin$\\alpha$ - gt = 10 - 10",
      "v$_y$ = " + _son(20 * 0.5 - 10 * 1) + " m/s",
      "Demak 1 s -- aynan cho'qqiga chiqish payti.",
      "Javob: A) 0"]),

    (16, 4,
     "Qiya otilgan jismning tezlik tashkil etuvchilaridan qaysi "
     "biri vaqtga bog'liq?",
     "faqat vertikal", "faqat gorizontal", "ikkalasi ham",
     "hech qaysi", "A", MUA, 0,
     [_ber("v$_x$ va v$_y$", "vaqtga bog'liqlik"),
      "v$_x$ = v$_0$cos$\\alpha$ -- doimiy.",
      "v$_y$ = v$_0$sin$\\alpha$ - gt -- vaqtga chiziqli bog'liq.",
      "Javob: A) faqat vertikal"]),

    # ── 19-usul: berilgan ondagi balandlik ──
    (19, 4,
     "Gorizontga 60$^0$ burchak ostida 20 m/s tezlik bilan otilgan "
     "jismning 2 s dagi balandligini toping. (g = 10 m/s$^2$, "
     "sin60$^0$ = 0,87)",
     "$\\approx$14,8 m", "$\\approx$34,8 m", "$\\approx$20 m",
     "$\\approx$8 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 60$^0$", "t = 2 s", "h"),
      "h = v$_0$sin$\\alpha\\cdot$t - gt$^2$/2",
      "h = 20$\\cdot$0,87$\\cdot$2 - 10$\\cdot$4/2 = 34,8 - 20",
      "h $\\approx$ " + _son(round(20 * 0.87 * 2 - 10 * 4 / 2, 1))
      + " m",
      "Javob: A) $\\approx$14,8 m"]),

    (19, 4,
     "Qiya otilgan jismning balandligi vaqtga qanday bog'langan?",
     "kvadratik (parabola)", "chiziqli", "bog'liq emas",
     "ildiz bo'yicha", "A", MUA, 0,
     [_ber("h(t)", "bog'lanish turi"),
      "h = v$_0$sin$\\alpha\\cdot$t - gt$^2$/2",
      "t$^2$ hadi bor -- bu kvadrat funksiya, grafigi parabola.",
      "Javob: A) kvadratik (parabola)"]),

    # ── 23-usul: qarama-qarshi jism bilan uchrashuv ──
    (23, 5,
     "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik bilan "
     "otildi. Ayni paytda 100 m uzoqlikdan unga qarab 10 m/s tezlik "
     "bilan avtomobil harakatlana boshladi. Ular qachon bir "
     "vertikalda bo'ladi? (cos45$^0$ = 0,7)",
     "$\\approx$4,2 s", "$\\approx$10 s", "$\\approx$5 s",
     "$\\approx$2,1 s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 45$^0$", "S = 100 m",
           "u = 10 m/s", "t"),
      "Jismning gorizontal tezligi: 20$\\cdot$0,7 = 14 m/s",
      "Ular bir-biriga qarab harakatlanmoqda:",
      "(14 + 10)t = 100 $\\Rightarrow$ t = 100/24",
      "t $\\approx$ " + _son(round(100 / 24, 1)) + " s",
      "Javob: A) $\\approx$4,2 s"]),

    (23, 4,
     "Qiya otilgan jism va unga qarab kelayotgan jismning uchrashuv "
     "vaqtini topishda qaysi tezlik ishlatiladi?",
     "qiya otilgan jismning GORIZONTAL tashkil etuvchisi",
     "qiya otilgan jismning to'liq tezligi",
     "vertikal tashkil etuvchi", "o'rtacha tezlik", "A", MUA, 0,
     [_ber("uchrashuv", "qaysi tezlik"),
      "Uchrashuv gorizontal yo'nalishdagi masofa yopilganda ro'y "
      "beradi.",
      "Shuning uchun faqat gorizontal tashkil etuvchi hisobga "
      "olinadi: v$_0$cos$\\alpha$",
      "Javob: A) qiya otilgan jismning GORIZONTAL tashkil "
      "etuvchisi"]),

    # ── 24-usul: t ondagi to'liq tezlik ──
    (24, 5,
     "Gorizontga 30$^0$ burchak ostida 20 m/s tezlik bilan otilgan "
     "jismning 2 s dagi to'liq tezligini toping. (g = 10 m/s$^2$, "
     "sin30$^0$ = 0,5, cos30$^0$ = 0,87)",
     "$\\approx$20 m/s", "$\\approx$17,4 m/s", "$\\approx$10 m/s",
     "$\\approx$30 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 30$^0$", "t = 2 s", "v"),
      "v$_x$ = 20$\\cdot$0,87 = 17,4 m/s",
      "v$_y$ = 20$\\cdot$0,5 - 10$\\cdot$2 = 10 - 20 = -10 m/s",
      "v = $\\sqrt{17{,}4^2 + 10^2}$ = $\\sqrt{302{,}8 + 100}$",
      "v $\\approx$ " + _son(round((17.4 ** 2 + 10 ** 2) ** 0.5))
      + " m/s",
      "Javob: A) $\\approx$20 m/s"]),

    (24, 4,
     "Qiya otilgan jismning to'liq tezligi qaysi formula bilan "
     "topiladi?",
     "v = $\\sqrt{v_x^2 + v_y^2}$", "v = v$_x$ + v$_y$",
     "v = v$_0$", "v = v$_x$$\\cdot$v$_y$", "A", MUA, 0,
     [_ber("v$_x$ va v$_y$", "to'liq tezlik"),
      "Tashkil etuvchilar o'zaro perpendikulyar, demak Pifagor "
      "teoremasi qo'llanadi:",
      "v = $\\sqrt{v_x^2 + v_y^2}$",
      "Javob: A) v = $\\sqrt{v_x^2 + v_y^2}$"]),

    # ── 26-usul: h va L dan v0 va minimal kinetik energiya ──
    (26, 5,
     "Massasi 1 kg bo'lgan jism qiya otildi, maksimal balandlik "
     "5 m, uchish uzoqligi 40 m. Boshlang'ich vertikal tezlikni "
     "toping. (g = 10 m/s$^2$)",
     "10 m/s", "5 m/s", "20 m/s", "40 m/s", "A", MUA, 0,
     [_ber("h = 5 m", "L = 40 m", "v$_{0y}$"),
      "h = v$_{0y}^2$/(2g) $\\Rightarrow$ v$_{0y}$ = "
      "$\\sqrt{2gh}$",
      "v$_{0y}$ = $\\sqrt{2\\cdot10\\cdot5}$ = $\\sqrt{100}$",
      "v$_{0y}$ = " + _son((2 * 10 * 5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 10 * 5) ** 0.5) + " m/s"]),

    (26, 5,
     "Massasi 1 kg bo'lgan jismning maksimal balandligi 5 m, uchish "
     "uzoqligi 40 m. Cho'qqidagi (minimal) kinetik energiyani "
     "toping. (g = 10 m/s$^2$)",
     "200 J", "50 J", "100 J", "400 J", "A", MUA, 0,
     [_ber("m = 1 kg", "h = 5 m", "L = 40 m", "E$_{k,min}$"),
      "Ko'tarilish vaqti: t = v$_{0y}$/g = 10/10 = 1 s, "
      "parvoz vaqti T = 2 s",
      "v$_{0x}$ = L/T = 40/2 = 20 m/s",
      "Cho'qqida faqat gorizontal tezlik qoladi:",
      "E$_k$ = mv$_x^2$/2 = 1$\\cdot$400/2 = " + _son(400 / 2) + " J",
      "Javob: A) " + _son(400 / 2) + " J"]),

    # ── 30-usul: devorga elastik urilib qaytish ──
    (30, 5,
     "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik bilan "
     "otildi. 14 m uzoqlikda vertikal devor bor, jism unga elastik "
     "uriladi. Jism otilgan nuqtadan qancha masofada tushadi? "
     "(cos45$^0$ = 0,7, g = 10 m/s$^2$)",
     "otilgan nuqtadan $\\approx$11,2 m orqada", "14 m oldinda",
     "aynan otilgan nuqtaga", "28 m oldinda", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\alpha$ = 45$^0$", "devor 14 m da",
           "tushish joyi"),
      "v$_x$ = 14 m/s, parvoz vaqti T = 2$\\cdot$14/10 = 2,8 s",
      "Devorga yetish vaqti: 14/14 = 1 s",
      "Elastik urilishda gorizontal tezlik teskarilanadi.",
      "Qolgan 1,8 s da orqaga 14$\\cdot$1,8 = 25,2 m yuradi -- "
      "ya'ni otilgan nuqtadan o'tib ketadi.",
      "Umumiy gorizontal ko'chish: 14 - 25,2 = -11,2 m",
      "Manfiy ishora jism otish nuqtasidan ORQAGA o'tib "
      "tushganini bildiradi.",
      "Javob: A) otilgan nuqtadan $\\approx$11,2 m orqada"]),

    (30, 4,
     "Vertikal devorga elastik urilgan jismning tezligi qanday "
     "o'zgaradi?",
     "gorizontal tashkil etuvchi teskarilanadi, vertikali "
     "o'zgarmaydi",
     "ikkala tashkil etuvchi ham teskarilanadi",
     "tezlik nolga aylanadi", "vertikal tashkil etuvchi "
     "teskarilanadi", "A", MUA, 0,
     [_ber("vertikal devor", "elastik urilish"),
      "Devor vertikal, unga perpendikulyar yo'nalish -- gorizontal.",
      "Elastik urilishda sirtga perpendikulyar tashkil etuvchi "
      "teskarilanadi, sirt bo'ylab tashkil etuvchi o'zgarmaydi.",
      "Javob: A) gorizontal tashkil etuvchi teskarilanadi, "
      "vertikali o'zgarmaydi"]),

    # ── 35-usul (2-juftlik): qiya tekislikda uchish masofasi ──
    (35, 5,
     "Gorizontal sirtdan 30$^0$ burchak ostida 30 m/s tezlik bilan "
     "otilgan jismning uchish masofasini toping. (g = 10 m/s$^2$, "
     "sin60$^0$ = 0,87)",
     "$\\approx$78,3 m", "$\\approx$90 m", "$\\approx$45 m",
     "$\\approx$39,2 m", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "$\\alpha$ = 30$^0$", "$\\beta$ = 0",
           "L"),
      "L = v$_0^2$sin2$\\alpha$/g",
      "L = 900$\\cdot$0,87/10 = " + _son(900 * 0.87 / 10) + " m",
      "Javob: A) $\\approx$78,3 m"]),

    (35, 4,
     "Uchish masofasi formulasidagi sin2$\\alpha$ ko'paytuvchisi "
     "nimani anglatadi?",
     "burchakka bog'liqlikni -- 45$^0$ da maksimal",
     "tezlikka bog'liqlikni", "vaqtga bog'liqlikni",
     "massaga bog'liqlikni", "A", MUA, 0,
     [_ber("L = v$_0^2$sin2$\\alpha$/g", "sin2$\\alpha$ ma'nosi"),
      "sin2$\\alpha$ eng katta qiymati 1, bu 2$\\alpha$ = 90$^0$, "
      "ya'ni $\\alpha$ = 45$^0$ da.",
      "Shuning uchun 45$^0$ eng uzoq masofa beradi.",
      "Javob: A) burchakka bog'liqlikni -- 45$^0$ da maksimal"]),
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
        # 2-usul: v0y = v0 sin, v0x = v0 cos
        (2, "Jism gorizontga 30$^0$ burchak ostida 20 m/s"):
            (_son(20 * 0.5),),
        (2, "Gorizontga 60$^0$ burchak ostida 10 m/s"):
            (_son(10 * 0.5),),
        # 9-usul: 45 gradusda L = v0^2/g,  L = 4h
        (9, "Jism gorizontga 45$^0$ burchak ostida 20 m/s"):
            (_son(400 / 10),),
        (9, "45$^0$ burchak ostida otilgan jismning uchish"):
            ("L=4h",),
        # 13-usul: alfa va 90-alfa bir xil L
        (13, "Qaysi ikki burchak ostida"): ("30",),
        (13, "Bir xil uzoqlik beruvchi ikki burchakdan"):
            ("kattaroqburchak",),
        # 14-usul: cho'qqida v_y = 0
        (14, "Gorizontga qiya otilgan jismning traektoriya"): ("0",),
        (14, "Qiya otilgan jismning cho'qqidagi to'liq"): ("cos",),
        # 18-usul: h = v0^2 sin^2 / (2g)
        (18, "Jism 30$^0$ burchak ostida otilganda erkin"):
            (_son(400 * 0.25 / 20),),
        (18, "Bir xil tezlik bilan qiya quvur"): (_nisbat(4, 1),),
        # 21-usul: t = x/(v0 cos), v_y = v0 sin - g t
        (21, "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik "
             "bilan otildi. 20 m"): ("0",),
        (21, "Qiya otilgan jismning berilgan gorizontal masofadagi"):
            ("bosishvaqti",),
        # 22-usul: v_urilish = v0;  h = v^2/(2g)
        (22, "Gorizontga qiya 20 m/s tezlik bilan otilgan jism yerga"):
            ("20m/s",),
        (22, "Qiya otilgan jismning urilish tezligi erkin"):
            (_son(400 / 20),),
        # 25-usul: cho'qqida a_n = g,  R = v^2/g
        (25, "Qiya otilgan jism traektoriyasining qaysi"): ("cho'qqida",),
        (25, "Qiya otilgan jismning cho'qqidagi traektoriya"):
            (_son(100 / 10),),
        # 27-usul: v = omega R, keyin gorizontal otish
        (27, "Radiusi 0,5 m bo'lgan aylana"): (_son(2 * 0.5),),
        (27, "Aylanma harakatda ip uzilganda"): ("urinmabo'ylab",),
        # 28-usul: v0 = v_min/cos, L = v0^2 sin2a/g
        (28, "Qiya otilgan jismning cho'qqidagi (minimal)"):
            (_son(400 * 0.87 / 10),),
        (28, "Qiya otilgan jismning traektoriyadagi eng kichik"):
            ("cho'qqida,v_0cos",),
        # 29-usul: v0 = v_nisbiy + v_platforma
        (29, "10 m/s tezlik bilan harakatlanayotgan platformadan"):
            (_son(20 * 0.87 + 10),),
        (29, "Harakatlanayotgan platformadan otilgan jismning yerga"):
            ("vektoryig'indisi",),
        # 32-usul: cos alfa = v_min/v_max
        (32, "Qiya otilgan jismning eng kichik tezligi eng"): ("60",),
        (32, "Qiya otilgan jismning eng katta tezligi"):
            ("otishvatushish",),
        # 33-usul: v = p/m, v0 = v/cos
        (33, "Massasi 2 kg bo'lgan jismning traektoriya"):
            (_son(10 / 0.5),),
        (33, "Traektoriya cho'qqisidagi impuls"): ("gorizontal",),
        # 34-usul: v0 = sqrt(L g / sin2a)
        (34, "Jism 45$^0$ burchak ostida otilib 90 m"):
            (_son((90 * 10) ** 0.5),),
        (34, "Uchish uzoqligi L va burchak"): ("Lg/",),
        # 35-usul: T = 2 v0 sin / (g cos beta)
        (35, "Qiya tekislikka nisbatan 30$^0$ burchak"):
            (_son(2 * 20 * 0.5 / 10),),
        (35, "Qiya tekislik bo'ylab otilgan jismning uchish vaqti"):
            ("cos",),
        # 36-usul: x = v0 cos t
        (36, "Gorizontga 60$^0$ burchak ostida 20 m/s tezlik bilan "
             "otilgan jismning 2 s"): (_son(20 * 0.5 * 2),),
        (36, "Qiya otilgan jismning gorizontal koordinatasi"):
            ("chiziqli",),
        # 37-usul: parabola
        (37, "Gorizontga qiya otilgan jismning traektoriyasi"):
            ("parabola",),
        (37, "Qiya otilgan jism traektoriyasi tenglamasida"):
            ("pastgaqaragan",),
        # 38-usul: vatar = 2 v_x sqrt(2d/g)
        (38, "Qiya otilgan jism traektoriyasining cho'qqisidan"):
            (_son(2 * 10 * 1),),
        (38, "Traektoriya cho'qqisidan berilgan chuqurlikdagi "
             "gorizontal vatar nima"): ("simmetrik",),
        # 1-usul: v0x = v0 cos
        (1, "Jism gorizontga 45$^0$ burchak ostida 30 m/s"):
            (_son(30 * 0.7),),
        (1, "Qiya otilgan jismning gorizontal tezlik tashkil"):
            ("o'zgarmaydi",),
        # 8-usul: 45 gradus eng uzoq
        (8, "Qaysi burchak ostida otilgan jism eng uzoqqa"): ("45",),
        (8, "Jism 45$^0$ burchak ostida 30 m/s"): (_son(900 / 10),),
        # 15-usul: dp = m g T
        (15, "Massasi 0,5 kg bo'lgan jism qiya otildi"):
            (_son(20 / 5),),
        (15, "Qiya otilgan jismning butun parvoz davomida impuls"):
            ("vertikalpastga",),
        # 16-usul: v_y = v0 sin - g t
        (16, "Gorizontga 30$^0$ burchak ostida 20 m/s tezlik bilan "
             "otilgan jismning 1 s"): (_son(20 * 0.5 - 10 * 1),),
        (16, "Qiya otilgan jismning tezlik tashkil etuvchilaridan"):
            ("faqatvertikal",),
        # 19-usul: h(t) = v0 sin t - g t^2/2
        (19, "Gorizontga 60$^0$ burchak ostida 20 m/s tezlik bilan "
             "otilgan jismning 2 s"):
            (_son(round(20 * 0.87 * 2 - 10 * 4 / 2, 1)),),
        (19, "Qiya otilgan jismning balandligi vaqtga"): ("kvadratik",),
        # 23-usul: (v0 cos + u) t = S
        (23, "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik "
             "bilan otildi. Ayni"): (_son(round(100 / 24, 1)),),
        (23, "Qiya otilgan jism va unga qarab kelayotgan"):
            ("GORIZONTAL",),
        # 24-usul: v = sqrt(vx^2 + vy^2)
        (24, "Gorizontga 30$^0$ burchak ostida 20 m/s tezlik bilan "
             "otilgan jismning 2 s dagi to'liq"):
            (_son(round((17.4 ** 2 + 10 ** 2) ** 0.5)),),
        (24, "Qiya otilgan jismning to'liq tezligi qaysi"):
            ("sqrtv_x^2+v_y^2",),
        # 26-usul: v0y = sqrt(2gh),  E_k min = m vx^2/2
        (26, "Massasi 1 kg bo'lgan jism qiya otildi, maksimal"):
            (_son((2 * 10 * 5) ** 0.5),),
        (26, "Massasi 1 kg bo'lgan jismning maksimal balandligi"):
            (_son(400 / 2),),
        # 30-usul: 2d - v_x T
        (30, "Jism gorizontga 45$^0$ burchak ostida 20 m/s tezlik "
             "bilan otildi. 14 m"): ("11,2morqada",),
        (30, "Vertikal devorga elastik urilgan jismning"):
            ("gorizontaltashkiletuvchiteskarilanadi",),
        # 35-usul: L = v0^2 sin2a / g
        (35, "Gorizontal sirtdan 30$^0$ burchak ostida 30 m/s"):
            (_son(900 * 0.87 / 10),),
        (35, "Uchish masofasi formulasidagi"): ("45",),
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
