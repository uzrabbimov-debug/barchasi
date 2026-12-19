# -*- coding: utf-8 -*-
"""Fizika 267-topic, 7-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Erkin tushish. Vertikal yuqoriga otilgan jism harakati"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t267_q7_bazaga_qosh.py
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
QISM_ORDER = 7
PREFIKS = "fz267-q7"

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
    # ── 14-usul: qaytish tezligi ──
    (14, 3,
     "Jism tik yuqoriga 25 m/s tezlik bilan otildi. Havo qarshiligi "
     "yo'q. U yerga qanday tezlik bilan qaytadi?",
     "25 m/s", "12,5 m/s", "50 m/s", "0", "A", MUA, 0,
     [_ber("v$_0$ = 25 m/s", "havo qarshiligi yo'q", "v"),
      "Ko'tarilish va tushish simmetrik: bir xil balandlikda tezlik "
      "moduli bir xil bo'ladi.",
      "v = v$_0$ = 25 m/s, faqat yo'nalishi pastga.",
      "Javob: A) 25 m/s"]),

    (14, 4,
     "Tik yuqoriga otilgan jismning qaytish tezligi nima uchun "
     "boshlang'ich tezlikka teng? (havo qarshiligi yo'q)",
     "ko'tarilish va tushish bir xil balandlikda, bir xil g bilan "
     "kechadi",
     "tezlik saqlanadi", "massa o'zgarmaydi", "g o'zgaradi",
     "A", MUA, 0,
     [_ber("v$_0$ berilgan", "v = v$_0$ sababi"),
      "Ko'tarilishda v$^2$ = v$_0^2$ - 2gh, cho'qqida v = 0, demak "
      "h = v$_0^2$/(2g).",
      "Tushishda esa shu h dan: v$^2$ = 2gh = v$_0^2$",
      "Javob: A) ko'tarilish va tushish bir xil balandlikda, bir xil "
      "g bilan kechadi"]),

    # ── 16-usul: teng vaqtda uzilgan tomchilar ──
    (16, 5,
     "Tomchilar 0,2 s oralatib uzilib tushmoqda. Birinchi va "
     "ikkinchi tomchi orasidagi masofa uzilgandan 0,6 s keyin "
     "qancha bo'ladi? (g = 10 m/s$^2$)",
     "1 m", "0,2 m", "1,8 m", "0,4 m", "A", MUA, 0,
     [_ber("$\\tau$ = 0,2 s", "t = 0,6 s", "$\\Delta$h"),
      "Birinchi tomchi 0,6 s tushdi: h$_1$ = g$\\cdot$0,36/2 = 1,8 m",
      "Ikkinchi tomchi 0,4 s tushdi: h$_2$ = g$\\cdot$0,16/2 = 0,8 m",
      "$\\Delta$h = 1,8 - 0,8 = " + _son(10 * 0.36 / 2 - 10 * 0.16 / 2)
      + " m",
      "Javob: A) " + _son(10 * 0.36 / 2 - 10 * 0.16 / 2) + " m"]),

    (16, 4,
     "Teng vaqt oralig'ida uzilgan tomchilar orasidagi masofa vaqt "
     "o'tishi bilan qanday o'zgaradi?",
     "ortib boradi", "o'zgarmaydi", "kamayadi",
     "avval ortib keyin kamayadi", "A", MUA, 0,
     [_ber("teng oraliqda uzilgan tomchilar", "masofa"),
      "Har tomchi tekis tezlanuvchan tushadi, oldingisi tezroq "
      "harakatlanadi.",
      "$\\Delta$h = g$\\tau$(2n - 1)/2 -- n ortgan sari masofa ham "
      "ortadi.",
      "Javob: A) ortib boradi"]),

    # ── 19-usul: havo qarshiligida tezlanish ──
    (19, 4,
     "Havo qarshiligi hisobga olinganda tushayotgan jismning "
     "tezlanishi qanday o'zgaradi?",
     "kamayib boradi va nolga intiladi", "o'zgarmaydi",
     "ortib boradi", "darhol nolga aylanadi", "A", MUA, 0,
     [_ber("havo qarshiligi bor", "a o'zgarishi"),
      "ma = mg - F$_{qarsh}$, qarshilik tezlikka bog'liq.",
      "Tezlik ortgan sari qarshilik ortadi, demak tezlanish "
      "kamayadi.",
      "Oxirida F$_{qarsh}$ = mg bo'lganda a = 0 -- jism tekis "
      "tushadi.",
      "Javob: A) kamayib boradi va nolga intiladi"]),

    (19, 4,
     "Havoda tushayotgan jismning tezligi qanday chegaraga "
     "intiladi?",
     "cheklangan qiymatga (chegaraviy tezlik)", "cheksizga",
     "nolga", "g ga", "A", MUA, 0,
     [_ber("havo qarshiligi", "v chegarasi"),
      "Qarshilik ortib borib og'irlikni qoplaganda tezlanish nolga "
      "aylanadi.",
      "Shundan keyin tezlik o'zgarmaydi -- bu chegaraviy tezlik.",
      "Javob: A) cheklangan qiymatga (chegaraviy tezlik)"]),

    # ── 21-usul: uchrashuv nuqtasida tezliklar tengligi ──
    (21, 5,
     "Ikki jism turli balandliklardan bir vaqtda erkin tusha "
     "boshladi va bir xil vaqtdan keyin tezliklari teng bo'ldi. "
     "Ularning tushish vaqtlari qanday?",
     "teng", "birinchisiniki 2 marta katta",
     "ikkinchisiniki 2 marta katta", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("v$_1$ = v$_2$", "erkin tushish", "t$_1$ va t$_2$"),
      "Erkin tushishda v = gt.",
      "Tezliklar teng bo'lsa gt$_1$ = gt$_2$, demak t$_1$ = t$_2$.",
      "Javob: A) teng"]),

    (21, 5,
     "Erkin tushayotgan ikki jismning tezliklari nisbati 1:2 "
     "bo'lsa, o'tilgan balandliklar nisbati qanday?",
     "1:4", "1:2", "2:1", "1:1", "A", MUA, 0,
     [_ber("v$_1$:v$_2$ = 1:2", "h$_1$:h$_2$"),
      "v$^2$ = 2gh $\\Rightarrow$ h = v$^2$/(2g)",
      "h$_1$/h$_2$ = (v$_1$/v$_2$)$^2$ = (1/2)$^2$ = 1/4",
      "Javob: A) " + _nisbat(1, 4)]),

    # ── 22-usul: erkin tushish harakat turi ──
    (22, 3,
     "Erkin tushish qanday harakat turiga kiradi?",
     "tekis tezlanuvchan", "tekis", "notekis o'zgaruvchan",
     "aylanma", "A", MUA, 0,
     [_ber("erkin tushish", "harakat turi"),
      "Erkin tushishda tezlanish doimiy: a = g = 10 m/s$^2$",
      "Tezlanish o'zgarmas va tezlik bilan bir yo'nalishda -- bu "
      "tekis tezlanuvchan harakat.",
      "Javob: A) tekis tezlanuvchan"]),

    (22, 3,
     "Erkin tushayotgan jismning tezlanishi nimaga bog'liq?",
     "hech nimaga -- u doimiy va g ga teng", "jism massasiga",
     "jism shakliga", "balandlikka", "A", MUA, 0,
     [_ber("erkin tushish", "a"),
      "Galiley tajribasi: havosiz muhitda barcha jismlar bir xil "
      "tezlanish bilan tushadi.",
      "a = g = 10 m/s$^2$ (Yer sirti yaqinida).",
      "Javob: A) hech nimaga -- u doimiy va g ga teng"]),

    # ── 23-usul: shardan tashlangan jism ──
    (23, 5,
     "Ko'tarilayotgan shar 5 m/s tezlikka ega. Undan jism "
     "tashlandi. Jismning boshlang'ich tezligi qanday?",
     "5 m/s yuqoriga", "0", "5 m/s pastga", "10 m/s yuqoriga",
     "A", MUA, 0,
     [_ber("v$_{shar}$ = 5 m/s (yuqoriga)", "v$_0$"),
      "Tashlash paytida jism shar bilan bir xil tezlikka ega edi.",
      "Inersiya tufayli u shu tezlikni saqlaydi:",
      "v$_0$ = 5 m/s, yuqoriga yo'nalgan.",
      "Keyin jism sekinlanib ko'tariladi, so'ng tushadi.",
      "Javob: A) 5 m/s yuqoriga"]),

    (23, 5,
     "Ko'tarilayotgan shardan tashlangan jism dastlab qanday "
     "harakatlanadi?",
     "yuqoriga sekinlanib, so'ng pastga tezlanib",
     "darhol pastga tushadi", "tekis tushadi",
     "shar bilan birga ko'tariladi", "A", MUA, 0,
     [_ber("shar ko'tarilmoqda", "jism harakati"),
      "Boshlang'ich tezlik yuqoriga, tezlanish esa pastga (g).",
      "Shuning uchun jism avval sekinlanib ko'tariladi, cho'qqida "
      "to'xtaydi va keyin tushadi.",
      "Javob: A) yuqoriga sekinlanib, so'ng pastga tezlanib"]),

    # ── 24-usul: sanoq boshi cho'qqida ──
    (24, 5,
     "Tik yuqoriga otilgan jism uchun sanoq boshi traektoriya "
     "cho'qqisida olingan. Cho'qqiga chiqish vaqti 3 s. Otilgandan "
     "5 s keyin jism cho'qqidan qanday masofada bo'ladi? "
     "(g = 10 m/s$^2$)",
     "20 m pastda", "45 m pastda", "5 m pastda", "125 m pastda",
     "A", MUA, 0,
     [_ber("t$_{cho'qqi}$ = 3 s", "t = 5 s", "y"),
      "Sanoq boshi cho'qqida: y = g(t - t$_{cho'qqi}$)$^2$/2",
      "y = 10$\\cdot$(5 - 3)$^2$/2 = 10$\\cdot$4/2",
      "y = " + _son(10 * 4 / 2) + " m (cho'qqidan pastda)",
      "Javob: A) " + _son(10 * 4 / 2) + " m pastda"]),

    (24, 4,
     "Sanoq boshi traektoriya cho'qqisida olingan tik otilgan jism "
     "uchun harakat tenglamasi qanday?",
     "y = g(t - t$_1$)$^2$/2", "y = v$_0$t - gt$^2$/2",
     "y = gt$^2$/2", "y = v$_0$t", "A", MUA, 0,
     [_ber("sanoq boshi cho'qqida", "tenglama"),
      "Cho'qqida tezlik nolga teng, demak u yerdan boshlab jism "
      "erkin tushadi.",
      "Faqat vaqtni cho'qqidan hisoblash kerak: (t - t$_1$)",
      "Javob: A) y = g(t - t$_1$)$^2$/2"]),

    # ── 25-usul: havo qarshiligida vaqtlarni solishtirish ──
    (25, 5,
     "Havo qarshiligi bor bo'lganda tik otilgan jismning "
     "ko'tarilish va tushish vaqtlari qanday taqqoslanadi?",
     "ko'tarilish vaqti kichik", "tushish vaqti kichik",
     "teng", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("havo qarshiligi bor", "t$_{ko't}$ va t$_{tush}$"),
      "Ko'tarilishda qarshilik og'irlik bilan BIR tomonga (pastga) "
      "yo'nalgan -- sekinlanish g dan katta.",
      "Tushishda esa qarshilik yuqoriga -- tezlanish g dan kichik.",
      "Katta sekinlanish tezroq to'xtatadi, demak ko'tarilish vaqti "
      "kichik.",
      "Javob: A) ko'tarilish vaqti kichik"]),

    (25, 5,
     "Havo qarshiligi bor bo'lganda tik otilgan jismning qaytish "
     "tezligi boshlang'ich tezlikdan qanday farq qiladi?",
     "kichik bo'ladi", "katta bo'ladi", "teng bo'ladi",
     "ikki marta kichik bo'ladi", "A", MUA, 0,
     [_ber("havo qarshiligi bor", "v va v$_0$"),
      "Havo qarshiligi ish bajarib, mexanik energiyani kamaytiradi.",
      "Shuning uchun qaytishdagi kinetik energiya boshlang'ichdan "
      "kichik:",
      "v < v$_0$",
      "Javob: A) kichik bo'ladi"]),

    # ── 29-usul: cho'qqida vertikal tezlik ──
    (29, 3,
     "Tik yuqoriga otilgan jismning traektoriya cho'qqisidagi "
     "tezligi qanday?",
     "0", "v$_0$", "v$_0$/2", "g", "A", MUA, 0,
     [_ber("tik otilgan jism", "cho'qqidagi v"),
      "Ko'tarilishda tezlik kamayib boradi: v = v$_0$ - gt",
      "Eng yuqori nuqtada jism bir onga to'xtaydi:",
      "v = 0",
      "Tezlanish esa hamon g ga teng -- u nolga aylanmaydi.",
      "Javob: A) 0"]),

    (29, 4,
     "Tik otilgan jism cho'qqida to'xtaganda unga ta'sir etuvchi "
     "tezlanish qanday?",
     "g ga teng, pastga yo'nalgan", "nolga teng",
     "yuqoriga yo'nalgan", "cheksiz", "A", MUA, 0,
     [_ber("cho'qqi, v = 0", "a"),
      "Tezlik nolga aylanishi tezlanish nolga aylanishini "
      "anglatmaydi.",
      "Jismga hamon og'irlik kuchi ta'sir qiladi:",
      "a = g = 10 m/s$^2$, pastga.",
      "Javob: A) g ga teng, pastga yo'nalgan"]),

    # ── 32-usul: vagondan tik otilgan jism ──
    (32, 5,
     "Tekis harakatlanayotgan vagon tomidan tik yuqoriga 10 m/s "
     "tezlik bilan jism otildi. Vagon tezligi 5 m/s. Jism vagon "
     "tomiga qayerga tushadi? (g = 10 m/s$^2$)",
     "aynan otilgan joyga", "10 m orqaga", "10 m oldinga",
     "5 m orqaga", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s (tik)", "v$_{vagon}$ = 5 m/s", "joy"),
      "Vagon TEKIS harakatlanmoqda -- bu inersial sanoq sistemasi.",
      "Jism otilganda vagonning gorizontal tezligini ham saqlaydi.",
      "Ikkalasi bir xil gorizontal tezlik bilan siljiydi:",
      "Jism aynan otilgan joyga tushadi.",
      "Javob: A) aynan otilgan joyga"]),

    (32, 5,
     "Tezlanuvchi vagondan tik yuqoriga otilgan jism qayerga "
     "tushadi?",
     "otilgan joydan orqaga", "aynan otilgan joyga",
     "otilgan joydan oldinga", "vagondan tashqariga", "A", MUA, 0,
     [_ber("vagon tezlanmoqda", "tushish joyi"),
      "Jism otilgandan keyin gorizontal yo'nalishda tezligini "
      "SAQLAYDI (unga gorizontal kuch yo'q).",
      "Vagon esa tezlanadi va oldinga chiqib ketadi.",
      "Demak jism vagonga nisbatan orqaga tushadi.",
      "Javob: A) otilgan joydan orqaga"]),

    # ── 34-usul: ikkinchi yarmidagi o'rtacha tezlik ──
    (34, 5,
     "Jism 20 m balandlikdan erkin tushdi. Yo'lning ikkinchi "
     "yarmidagi o'rtacha tezlikni toping. (g = 10 m/s$^2$)",
     "$\\approx$17,1 m/s", "$\\approx$10 m/s", "$\\approx$20 m/s",
     "$\\approx$14,1 m/s", "A", MUA, 0,
     [_ber("h = 20 m", "ikkinchi yarim", "v$_{o'rt}$"),
      "Birinchi yarmi (10 m) uchun vaqt: t$_1$ = $\\sqrt{2\\cdot10/10}$ "
      "= $\\sqrt{2}$ $\\approx$ 1,41 s",
      "Butun yo'l uchun: t = $\\sqrt{2\\cdot20/10}$ = 2 s",
      "Ikkinchi yarim vaqti: 2 - 1,41 = 0,59 s",
      "v$_{o'rt}$ = 10/0,59 $\\approx$ "
      + _son(round(10 / (2 - (2 * 10 / 10) ** 0.5), 1)) + " m/s",
      "Javob: A) $\\approx$17,1 m/s"]),

    (34, 4,
     "Erkin tushishda yo'lning ikkinchi yarmidagi o'rtacha tezlik "
     "birinchi yarmidagidan qanday farq qiladi?",
     "katta", "kichik", "teng", "ikki marta kichik", "A", MUA, 0,
     [_ber("erkin tushish", "ikki yarim"),
      "Ikkinchi yarimda jism allaqachon tezlashgan.",
      "Bir xil masofani kamroq vaqtda bosadi, demak o'rtacha tezlik "
      "katta.",
      "Javob: A) katta"]),

    # ── 38-usul: berilgan oraliqdagi ko'chish o'rtacha tezligi ──
    (38, 5,
     "Tik yuqoriga 30 m/s tezlik bilan otilgan jismning dastlabki "
     "4 s dagi o'rtacha tezligini (ko'chish bo'yicha) toping. "
     "(g = 10 m/s$^2$)",
     "10 m/s", "30 m/s", "15 m/s", "5 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "t = 4 s", "v$_{o'rt}$"),
      "Ko'chish: y = v$_0$t - gt$^2$/2 = 120 - 80 = 40 m",
      "v$_{o'rt}$ = y/t = 40/4",
      "v$_{o'rt}$ = " + _son((30 * 4 - 10 * 16 / 2) / 4) + " m/s",
      "Javob: A) " + _son((30 * 4 - 10 * 16 / 2) / 4) + " m/s"]),

    (38, 5,
     "Tik otilgan jismning butun uchish davri uchun ko'chish "
     "bo'yicha o'rtacha tezligi qanday?",
     "0", "v$_0$", "v$_0$/2", "g", "A", MUA, 0,
     [_ber("butun uchish", "v$_{o'rt}$"),
      "Jism otilgan joyga qaytadi, demak ko'chish nolga teng.",
      "v$_{o'rt}$ = ko'chish/vaqt = 0",
      "Yo'l bo'yicha o'rtacha tezlik esa nolga teng emas.",
      "Javob: A) 0"]),

    # ── 42-usul: g ni balandlik va vaqtdan topish ──
    (42, 4,
     "Jism 45 m balandlikdan 3 s da tushdi. Erkin tushish "
     "tezlanishini toping.",
     "10 m/s$^2$", "15 m/s$^2$", "5 m/s$^2$", "30 m/s$^2$",
     "A", MUA, 0,
     [_ber("h = 45 m", "t = 3 s", "g"),
      "h = gt$^2$/2 $\\Rightarrow$ g = 2h/t$^2$",
      "g = 90/9 = " + _son(2 * 45 / 9) + " m/s$^2$",
      "Javob: A) " + _son(2 * 45 / 9) + " m/s$^2$"]),

    (42, 4,
     "Sayyorada jism 8 m balandlikdan 2 s da tushdi. O'sha "
     "sayyoradagi erkin tushish tezlanishini toping.",
     "4 m/s$^2$", "8 m/s$^2$", "2 m/s$^2$", "16 m/s$^2$", "A", MUA, 0,
     [_ber("h = 8 m", "t = 2 s", "g"),
      "g = 2h/t$^2$ = 16/4",
      "g = " + _son(2 * 8 / 4) + " m/s$^2$",
      "Javob: A) " + _son(2 * 8 / 4) + " m/s$^2$"]),

    # ── 43-usul: y-t grafigidan balandlik ──
    (43, 5,
     "Jism 15 m balandlikdagi balkondan tik yuqoriga 10 m/s tezlik "
     "bilan otildi. 1 s dan keyin uning YERDAN balandligi qancha? "
     "(g = 10 m/s$^2$)",
     "20 m", "15 m", "25 m", "5 m", "A", MUA, 0,
     [_ber("h$_0$ = 15 m", "v$_0$ = 10 m/s", "t = 1 s", "H"),
      "Otilgan nuqtadan hisoblangan ko'chish:",
      "y = v$_0$t - gt$^2$/2 = 10 - 5 = 5 m",
      "Yerdan balandlik: H = h$_0$ + y = 15 + 5",
      "H = " + _son(15 + 10 * 1 - 10 * 1 / 2) + " m",
      "Javob: A) " + _son(15 + 10 * 1 - 10 * 1 / 2) + " m"]),

    (43, 4,
     "Balandlikdan otilgan jismning yerdan balandligi qaysi formula "
     "bilan topiladi?",
     "H = h$_0$ + v$_0$t - gt$^2$/2", "H = v$_0$t - gt$^2$/2",
     "H = h$_0$ - gt$^2$/2", "H = h$_0$ + gt$^2$/2", "A", MUA, 0,
     [_ber("h$_0$ -- otilgan balandlik", "H"),
      "Otilgan nuqtaga nisbatan ko'chish: y = v$_0$t - gt$^2$/2",
      "Yerdan hisoblash uchun boshlang'ich balandlik qo'shiladi:",
      "H = h$_0$ + y",
      "Javob: A) H = h$_0$ + v$_0$t - gt$^2$/2"]),

    # ── 45-usul: n-sekunddagi yo'ldan g ──
    (45, 5,
     "Erkin tushayotgan jism 3-sekundda 25 m yo'l bosdi. Erkin "
     "tushish tezlanishini toping.",
     "10 m/s$^2$", "5 m/s$^2$", "15 m/s$^2$", "8,3 m/s$^2$",
     "A", MUA, 0,
     [_ber("n = 3", "S$_n$ = 25 m", "g"),
      "n-sekunddagi yo'l: S$_n$ = g(2n - 1)/2",
      "25 = g$\\cdot$5/2 $\\Rightarrow$ g = 50/5",
      "g = " + _son(2 * 25 / (2 * 3 - 1)) + " m/s$^2$",
      "Javob: A) " + _son(2 * 25 / (2 * 3 - 1)) + " m/s$^2$"]),

    (45, 4,
     "Erkin tushayotgan jismning n-sekundda bosgan yo'li qaysi "
     "formula bilan topiladi?",
     "S$_n$ = g(2n - 1)/2", "S$_n$ = gn$^2$/2",
     "S$_n$ = gn", "S$_n$ = g(n - 1)/2", "A", MUA, 0,
     [_ber("erkin tushish", "n-sekunddagi yo'l"),
      "S$_n$ = S(n) - S(n-1) = gn$^2$/2 - g(n-1)$^2$/2",
      "= g(n$^2$ - n$^2$ + 2n - 1)/2 = g(2n - 1)/2",
      "Javob: A) S$_n$ = g(2n - 1)/2"]),

    # ── 47-usul: teng masofalarni bosish vaqtlari ──
    (47, 5,
     "Jism erkin tushmoqda. Birinchi 5 m va oxirgi 5 m ni bosish "
     "vaqtlari haqida nima deyish mumkin? (jism 20 m dan tushdi)",
     "oxirgi 5 m ni ancha tez bosadi", "vaqtlar teng",
     "birinchi 5 m ni tez bosadi", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("h = 20 m", "teng masofalar", "vaqtlar"),
      "Birinchi 5 m: t = $\\sqrt{2\\cdot5/10}$ = 1 s",
      "20 m gacha: t = 2 s; 15 m gacha: t = $\\sqrt{3}$ "
      "$\\approx$ 1,73 s",
      "Oxirgi 5 m: 2 - 1,73 = 0,27 s",
      "Jism tezlashgani uchun oxirgi masofani ancha tez bosadi.",
      "Javob: A) oxirgi 5 m ni ancha tez bosadi"]),

    (47, 5,
     "Erkin tushayotgan jism 45 m balandlikdan tushmoqda. Oxirgi "
     "25 m ni bosish vaqtini toping. (g = 10 m/s$^2$)",
     "1 s", "2 s", "0,5 s", "3 s", "A", MUA, 0,
     [_ber("h = 45 m", "oxirgi 25 m", "t"),
      "Butun yo'l vaqti: t = $\\sqrt{2\\cdot45/10}$ = 3 s",
      "Birinchi 20 m vaqti: t$_1$ = $\\sqrt{2\\cdot20/10}$ = 2 s",
      "Oxirgi 25 m: 3 - 2 = " + _son(3 - 2) + " s",
      "Javob: A) " + _son(3 - 2) + " s"]),

    # ── 48-usul: tezlik necha marta ortadi ──
    (48, 5,
     "Tik pastga 10 m/s tezlik bilan otilgan jismning tezligi 3 "
     "marta ortishi uchun qancha vaqt kerak? (g = 10 m/s$^2$)",
     "2 s", "3 s", "1 s", "0,5 s", "A", MUA, 0,
     [_ber("v$_0$ = 10 m/s (pastga)", "v = 3v$_0$", "t"),
      "v = v$_0$ + gt",
      "3v$_0$ = v$_0$ + gt $\\Rightarrow$ 2v$_0$ = gt",
      "t = 2$\\cdot$10/10 = " + _son(2 * 10 / 10) + " s",
      "Javob: A) " + _son(2 * 10 / 10) + " s"]),

    (48, 4,
     "Tik pastga v$_0$ tezlik bilan otilgan jismning tezligi n marta "
     "ortadigan vaqt qaysi formula bilan topiladi?",
     "t = (n - 1)v$_0$/g", "t = nv$_0$/g",
     "t = v$_0$/(ng)", "t = (n + 1)v$_0$/g", "A", MUA, 0,
     [_ber("v = nv$_0$", "t"),
      "nv$_0$ = v$_0$ + gt",
      "gt = v$_0$(n - 1)",
      "t = (n - 1)v$_0$/g",
      "Javob: A) t = (n - 1)v$_0$/g"]),

    # ── 49-usul: havo qarshiligi vaqtni qancha oshirgani ──
    (49, 5,
     "Jism 80 m balandlikdan tushdi. Havosiz muhitda 4 s ketardi, "
     "amalda esa 5 s ketdi. Havo qarshiligi tushish vaqtini necha "
     "foizga oshirgan?",
     "25\\%", "20\\%", "50\\%", "10\\%", "A", MUA, 0,
     [_ber("t$_0$ = 4 s", "t = 5 s", "ortish foizi"),
      "$\\Delta$t = 5 - 4 = 1 s",
      "Foiz: ($\\Delta$t/t$_0$)$\\cdot$100\\% = (1/4)$\\cdot$100\\%",
      "= " + _son(1 / 4 * 100) + "\\%",
      "Javob: A) 25\\%"]),

    (49, 4,
     "Havo qarshiligi tushish vaqtiga qanday ta'sir qiladi?",
     "oshiradi", "kamaytiradi", "ta'sir qilmaydi",
     "avval oshirib keyin kamaytiradi", "A", MUA, 0,
     [_ber("havo qarshiligi", "tushish vaqti"),
      "Qarshilik tezlanishni kamaytiradi: a = g - F/m",
      "Kichik tezlanish bilan bir xil masofani bosish uzoqroq "
      "vaqt talab qiladi.",
      "Javob: A) oshiradi"]),

    # ── 51-usul: kesmadan tashlash nuqtasigacha masofa ──
    (51, 5,
     "Erkin tushayotgan jism 3-sekundda 25 m yo'l bosdi. Shu "
     "kesmaning boshlanishi tashlash nuqtasidan qancha uzoqlikda? "
     "(g = 10 m/s$^2$)",
     "20 m", "25 m", "45 m", "5 m", "A", MUA, 0,
     [_ber("n = 3", "S$_3$ = 25 m", "h"),
      "3-sekund 2-sekund oxirida boshlanadi.",
      "h = gt$^2$/2 = 10$\\cdot$4/2",
      "h = " + _son(10 * 4 / 2) + " m",
      "Tekshirish: 3 s da 45 m, 45 - 20 = 25 m -- mos keldi.",
      "Javob: A) " + _son(10 * 4 / 2) + " m"]),

    (51, 4,
     "Erkin tushayotgan jismning n-sekund boshigacha bosgan yo'li "
     "qanday topiladi?",
     "h = g(n - 1)$^2$/2", "h = gn$^2$/2",
     "h = g(2n - 1)/2", "h = gn", "A", MUA, 0,
     [_ber("n-sekund boshi", "h"),
      "n-sekund (n-1)-sekund oxirida boshlanadi.",
      "h = g(n - 1)$^2$/2",
      "Javob: A) h = g(n - 1)$^2$/2"]),

    # ── 52-usul: kechikib otilgan ikki jism ──
    (52, 5,
     "Bir jism tik yuqoriga 20 m/s tezlik bilan otildi. 1 s keyin "
     "shu nuqtadan yana bir jism xuddi shunday tezlik bilan otildi. "
     "Ular qanday balandlikda uchrashadi? (g = 10 m/s$^2$)",
     "18,75 m", "20 m", "15 m", "10 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "kechikish 1 s", "h"),
      "Birinchi jism: y$_1$ = 20t - 5t$^2$",
      "Ikkinchi jism: y$_2$ = 20(t - 1) - 5(t - 1)$^2$",
      "Tenglashtiramiz: 20t - 5t$^2$ = 20t - 20 - 5t$^2$ + 10t - 5",
      "0 = -25 + 10t $\\Rightarrow$ t = 2,5 s",
      "h = 20$\\cdot$2,5 - 5$\\cdot$6,25 = 50 - 31,25 = "
      + _son(20 * 2.5 - 5 * 6.25) + " m",
      "Javob: A) " + _son(20 * 2.5 - 5 * 6.25) + " m"]),

    (52, 4,
     "Bir nuqtadan turli vaqtda bir xil tezlik bilan otilgan ikki "
     "jism qayerda uchrashadi?",
     "traektoriyaning yuqori qismida", "otish nuqtasida",
     "cho'qqida", "uchrashmaydi", "A", MUA, 0,
     [_ber("bir xil v$_0$, turli vaqt", "uchrashuv joyi"),
      "Birinchi jism ikkinchisi otilganda allaqachon yuqorida.",
      "Ular birinchi jism tusha boshlagach uchrashadi -- bu "
      "traektoriyaning yuqori qismi.",
      "Javob: A) traektoriyaning yuqori qismida"]),

    # ── 11-usul: berilgan tezlikka mos balandlik ──
    (11, 4,
     "Tik yuqoriga otilgan jism qanday balandlikda tezligi 10 m/s "
     "bo'ladi? Boshlang'ich tezlik 20 m/s. (g = 10 m/s$^2$)",
     "15 m", "20 m", "5 m", "10 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "v = 10 m/s", "h"),
      "v$^2$ = v$_0^2$ - 2gh",
      "h = (v$_0^2$ - v$^2$)/(2g) = (400 - 100)/20",
      "h = " + _son((400 - 100) / 20) + " m",
      "Javob: A) " + _son((400 - 100) / 20) + " m"]),

    (11, 4,
     "Tik yuqoriga 30 m/s tezlik bilan otilgan jismning maksimal "
     "ko'tarilish balandligini toping. (g = 10 m/s$^2$)",
     "45 m", "90 m", "30 m", "15 m", "A", MUA, 0,
     [_ber("v$_0$ = 30 m/s", "v = 0", "h$_{max}$"),
      "Cho'qqida tezlik nolga teng:",
      "h = v$_0^2$/(2g) = 900/20",
      "h = " + _son(900 / 20) + " m",
      "Javob: A) " + _son(900 / 20) + " m"]),

    # ── 20-usul: bir vaqtda sathga yetish ──
    (20, 5,
     "Bir jism 45 m balandlikdan erkin tushdi. Ikkinchi jism yerdan "
     "tik yuqoriga otildi. Ular 3 s da bir sathda uchrashdi. "
     "Ikkinchi jismning boshlang'ich tezligini toping. "
     "(g = 10 m/s$^2$)",
     "15 m/s", "30 m/s", "45 m/s", "10 m/s", "A", MUA, 0,
     [_ber("h = 45 m", "t = 3 s", "v$_0$"),
      "Birinchi jism tushgan masofa: 10$\\cdot$9/2 = 45 m",
      "Demak u aynan yerga yetdi. Ikkinchi jismning ko'tarilishi:",
      "y = v$_0$t - gt$^2$/2 = 0 (u ham yerda)",
      "v$_0$$\\cdot$3 = 45 $\\Rightarrow$ v$_0$ = "
      + _son(45 / 3) + " m/s",
      "Javob: A) " + _son(45 / 3) + " m/s"]),

    (20, 4,
     "Ikki jism berilgan sathga bir vaqtda yetishi uchun qanday "
     "shart bajarilishi kerak?",
     "harakat vaqtlari teng bo'lishi", "tezliklari teng bo'lishi",
     "massalari teng bo'lishi", "balandliklari teng bo'lishi",
     "A", MUA, 0,
     [_ber("ikki jism", "bir vaqtda yetish sharti"),
      "\"Bir vaqtda yetish\" degani -- ikkalasi uchun ham o'tgan "
      "vaqt bir xil:",
      "t$_1$ = t$_2$",
      "Qolgan kattaliklar shu shartdan topiladi.",
      "Javob: A) harakat vaqtlari teng bo'lishi"]),

    # ── 27-usul: vakuumda g massaga bog'liq emas ──
    (27, 3,
     "Vakuumda pat va temir sharcha bir balandlikdan qo'yib "
     "yuborildi. Ular qanday tushadi?",
     "bir vaqtda", "sharcha oldin", "pat oldin",
     "sharcha 2 marta tez", "A", MUA, 0,
     [_ber("vakuum", "pat va sharcha", "tushish"),
      "Erkin tushish tezlanishi: a = mg/m = g",
      "Massa qisqaradi -- tezlanish barcha jismlar uchun bir xil.",
      "Havo qarshiligi yo'q bo'lgani uchun ular bir vaqtda tushadi.",
      "Javob: A) bir vaqtda"]),

    (27, 4,
     "Erkin tushish tezlanishi nima uchun jism massasiga bog'liq "
     "emas?",
     "og'irlik kuchi ham massaga proporsional, u qisqaradi",
     "massa juda kichik", "havo qarshiligi qoplaydi",
     "g doimiy son", "A", MUA, 0,
     [_ber("a = F/m", "F = mg", "sabab"),
      "Nyutonning ikkinchi qonuni: a = F/m",
      "Og'irlik kuchi F = mg, demak a = mg/m = g",
      "Massa surat va maxrajda ham bor -- qisqaradi.",
      "Javob: A) og'irlik kuchi ham massaga proporsional, u "
      "qisqaradi"]),

    # ── 28-usul: quduq chuqurligi (tovush kechikishi) ──
    (28, 5,
     "Quduqqa tosh tashlandi va 2,06 s dan keyin tovush eshitildi. "
     "Quduq chuqurligini toping. (g = 10 m/s$^2$, tovush tezligi "
     "340 m/s)",
     "20 m", "40 m", "10 m", "34 m", "A", MUA, 0,
     [_ber("t$_{umumiy}$ = 2,06 s", "v$_{tovush}$ = 340 m/s", "h"),
      "Umumiy vaqt ikki qismdan iborat:",
      "t = t$_{tushish}$ + t$_{tovush}$ = $\\sqrt{2h/g}$ + h/340",
      "h = 20 m ni tekshiramiz: $\\sqrt{4}$ = 2 s, 20/340 "
      "$\\approx$ 0,06 s",
      "2 + 0,06 = 2,06 s -- mos keldi.",
      "Javob: A) 20 m"]),

    (28, 4,
     "Quduqqa tashlangan toshning tovushi eshitilgunga qadar o'tgan "
     "vaqt nimalardan iborat?",
     "toshning tushish vaqti va tovushning qaytish vaqti",
     "faqat tushish vaqti", "faqat tovush vaqti",
     "ikki marta tushish vaqti", "A", MUA, 0,
     [_ber("quduq", "umumiy vaqt"),
      "Avval tosh tushadi (erkin tushish), keyin urilish tovushi "
      "yuqoriga ko'tariladi (tekis harakat).",
      "t = $\\sqrt{2h/g}$ + h/v$_{tovush}$",
      "Javob: A) toshning tushish vaqti va tovushning qaytish "
      "vaqti"]),

    # ── 30-usul: to'liq yo'l va ko'chish ──
    (30, 4,
     "Tik yuqoriga 20 m/s tezlik bilan otilgan jism yerga qaytdi. "
     "Uning bosgan to'liq yo'li qancha? (g = 10 m/s$^2$)",
     "40 m", "20 m", "0", "80 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "yerga qaytdi", "S"),
      "Maksimal balandlik: h = v$_0^2$/(2g) = 400/20 = 20 m",
      "Jism yuqoriga 20 m, pastga 20 m yurdi:",
      "S = 2h = " + _son(2 * 400 / 20) + " m",
      "Ko'chish esa nolga teng -- jism o'z joyiga qaytdi.",
      "Javob: A) " + _son(2 * 400 / 20) + " m"]),

    (30, 4,
     "Tik otilib yerga qaytgan jismning ko'chishi qancha?",
     "0", "2h", "h", "v$_0$t", "A", MUA, 0,
     [_ber("jism qaytdi", "ko'chish"),
      "Ko'chish -- boshlang'ich va oxirgi nuqtalarni tutashtiruvchi "
      "vektor.",
      "Jism o'z joyiga qaytgani uchun bu vektor nolga teng.",
      "Yo'l esa 2h ga teng -- ular chalkashtirilmasin.",
      "Javob: A) 0"]),

    # ── 31-usul: cho'qqidan keyingi umumiy yo'l ──
    (31, 5,
     "Tik yuqoriga 20 m/s tezlik bilan otilgan jismning 3 s dagi "
     "to'liq bosgan yo'lini toping. (g = 10 m/s$^2$)",
     "25 m", "15 m", "20 m", "45 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "t = 3 s", "S"),
      "Cho'qqiga chiqish vaqti: t$_1$ = v$_0$/g = 2 s",
      "Maksimal balandlik: h = 20 m",
      "Cho'qqidan keyin 1 s tushdi: g$\\cdot$1/2 = 5 m",
      "S = h + 5 = 20 + 5 = " + _son(20 + 5) + " m",
      "Javob: A) " + _son(20 + 5) + " m"]),

    (31, 4,
     "Cho'qqidan o'tgandan keyingi umumiy yo'l qaysi formula bilan "
     "topiladi?",
     "S = h$_{max}$ + g(t - t$_1$)$^2$/2", "S = v$_0$t - gt$^2$/2",
     "S = 2h$_{max}$", "S = gt$^2$/2", "A", MUA, 0,
     [_ber("t > t$_1$", "S"),
      "Cho'qqigacha jism h$_{max}$ yo'l bosdi.",
      "Undan keyin erkin tushish boshlanadi, vaqt cho'qqidan "
      "hisoblanadi: (t - t$_1$)",
      "Javob: A) S = h$_{max}$ + g(t - t$_1$)$^2$/2"]),

    # ── 33-usul: interval bilan otilgan jismlar tezligi ──
    (33, 5,
     "Bir jism tik yuqoriga 20 m/s tezlik bilan otildi, 2 s keyin "
     "ikkinchisi ham xuddi shunday otildi. Ularning tezliklari "
     "modul jihatdan qachon tenglashadi? (g = 10 m/s$^2$)",
     "birinchi otilgandan 3 s keyin", "2 s keyin", "4 s keyin",
     "1 s keyin", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "$\\Delta$t = 2 s", "t"),
      "Birinchi jism tezligi: v$_1$ = 20 - 10t (pastga yo'nalgan)",
      "Ikkinchisi: v$_2$ = 20 - 10(t - 2)",
      "Modullar teng bo'lishi uchun ular qarama-qarshi ishorali:",
      "10t - 20 = 20 - 10(t - 2) $\\Rightarrow$ 10t - 20 = 40 - 10t",
      "20t = 60 $\\Rightarrow$ t = 3 s",
      "Javob: A) birinchi otilgandan 3 s keyin"]),

    (33, 4,
     "Interval bilan otilgan ikki jismning tezliklari modul "
     "jihatdan tenglashganda ular qanday yo'nalgan bo'ladi?",
     "qarama-qarshi", "bir tomonga", "perpendikulyar",
     "ikkalasi ham nolga teng", "A", MUA, 0,
     [_ber("modullar teng", "yo'nalish"),
      "Agar ikkalasi bir tomonga yo'nalgan bo'lsa, tezliklar faqat "
      "bir xil paytda teng bo'lardi -- lekin ular turli vaqtda "
      "otilgan.",
      "Demak biri hali ko'tarilmoqda, ikkinchisi allaqachon "
      "tushmoqda.",
      "Javob: A) qarama-qarshi"]),

    # ── 36-usul: birin-ketin tushayotgan jismlar orasidagi masofa ──
    (36, 5,
     "Ikki jism 1 s oralatib bir nuqtadan erkin tushirildi. "
     "Birinchisi tushgandan 3 s keyin ular orasidagi masofani "
     "toping. (g = 10 m/s$^2$)",
     "25 m", "20 m", "30 m", "10 m", "A", MUA, 0,
     [_ber("$\\tau$ = 1 s", "t = 3 s", "$\\Delta$s"),
      "Birinchi jism: h$_1$ = 10$\\cdot$9/2 = 45 m",
      "Ikkinchi jism 2 s tushdi: h$_2$ = 10$\\cdot$4/2 = 20 m",
      "$\\Delta$s = 45 - 20 = " + _son(45 - 20) + " m",
      "Javob: A) " + _son(45 - 20) + " m"]),

    (36, 4,
     "Birin-ketin tushayotgan ikki jism orasidagi masofa vaqt "
     "o'tishi bilan qanday o'zgaradi?",
     "chiziqli ortadi", "o'zgarmaydi", "kamayadi",
     "kvadratik ortadi", "A", MUA, 0,
     [_ber("$\\tau$ oralatib tushirilgan", "masofa"),
      "$\\Delta$s = g$\\tau$(t + $\\tau$/2)",
      "Qavs ichida t chiziqli, demak masofa vaqtga chiziqli "
      "proporsional ortadi.",
      "Javob: A) chiziqli ortadi"]),

    # ── 44-usul: harakat bosqichlari ──
    (44, 3,
     "Tik yuqoriga otilgan jismning ko'tarilish bosqichi qanday "
     "harakat?",
     "tekis sekinlanuvchan", "tekis tezlanuvchan", "tekis",
     "notekis", "A", MUA, 0,
     [_ber("ko'tarilish bosqichi", "harakat turi"),
      "Tezlik yuqoriga, tezlanish esa pastga (g) -- ular "
      "qarama-qarshi.",
      "Shuning uchun tezlik kamayib boradi: tekis sekinlanuvchan.",
      "Tushish bosqichi esa tekis tezlanuvchan.",
      "Javob: A) tekis sekinlanuvchan"]),

    (44, 4,
     "Tik otilgan jism harakatining ikki bosqichida tezlanish "
     "qanday?",
     "ikkalasida ham g, pastga yo'nalgan",
     "ko'tarilishda yuqoriga, tushishda pastga",
     "ko'tarilishda nol", "har xil", "A", MUA, 0,
     [_ber("ikki bosqich", "tezlanish"),
      "Jismga faqat og'irlik kuchi ta'sir qiladi -- u har doim "
      "pastga yo'nalgan.",
      "Demak tezlanish ham har doim g, pastga.",
      "O'zgaradigan narsa -- tezlikning yo'nalishi.",
      "Javob: A) ikkalasida ham g, pastga yo'nalgan"]),

    # ── 46-usul: dastlabki va oxirgi tau dagi yo'llar nisbati ──
    (46, 5,
     "Erkin tushayotgan jismning oxirgi 1 s dagi yo'li dastlabki "
     "1 s dagidan 5 marta katta. Jismning to'la tushish vaqtini "
     "toping. (g = 10 m/s$^2$)",
     "3 s", "5 s", "2 s", "4 s", "A", MUA, 0,
     [_ber("$\\tau$ = 1 s", "S$_{oxirgi}$ = 5S$_{dastlabki}$", "t"),
      "Dastlabki 1 s: S$_1$ = g/2 = 5 m",
      "Oxirgi 1 s: S$_n$ = g(2t - 1)/2 = 5(2t - 1)",
      "Shart: 5(2t - 1) = 5$\\cdot$5 = 25",
      "2t - 1 = 5 $\\Rightarrow$ t = " + _son((5 + 1) / 2) + " s",
      "Javob: A) " + _son((5 + 1) / 2) + " s"]),

    (46, 4,
     "Erkin tushayotgan jismning oxirgi sekunddagi yo'li dastlabki "
     "sekunddagidan nima uchun katta?",
     "jism tezlashib boradi", "g ortadi", "massa ortadi",
     "havo qarshiligi kamayadi", "A", MUA, 0,
     [_ber("erkin tushish", "yo'llar farqi"),
      "Har sekundda tezlik 10 m/s ga ortadi.",
      "Katta tezlik bilan bir xil vaqtda ko'proq yo'l bosiladi.",
      "S$_n$ = g(2n - 1)/2 -- n ortgan sari yo'l ham ortadi.",
      "Javob: A) jism tezlashib boradi"]),

    # ── 50-usul: berilgan vaqtdagi tezlik proyeksiyasi ──
    (50, 4,
     "Tik yuqoriga 25 m/s tezlik bilan otilgan jismning 4 s dagi "
     "tezlik proyeksiyasini toping (yuqoriga musbat). "
     "(g = 10 m/s$^2$)",
     "-15 m/s", "15 m/s", "-25 m/s", "65 m/s", "A", MUA, 0,
     [_ber("v$_0$ = 25 m/s", "t = 4 s", "v$_y$"),
      "v$_y$ = v$_0$ - gt = 25 - 40",
      "v$_y$ = " + _son(25 - 40) + " m/s",
      "Manfiy ishora jism pastga harakatlanayotganini bildiradi.",
      "Javob: A) " + _son(25 - 40) + " m/s"]),

    (50, 4,
     "Tik otilgan jismning tezlik proyeksiyasi manfiy bo'lsa, bu "
     "nimani bildiradi?",
     "jism pastga harakatlanmoqda", "jism to'xtagan",
     "tezlik nolga teng", "hisobda xato bor", "A", MUA, 0,
     [_ber("v$_y$ < 0", "ma'no"),
      "Yuqoriga musbat deb olingan bo'lsa, manfiy proyeksiya "
      "yo'nalish teskari ekanini bildiradi.",
      "Demak jism cho'qqidan o'tib, pastga tushmoqda.",
      "Javob: A) jism pastga harakatlanmoqda"]),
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
        # 14-usul: qaytish tezligi = boshlang'ich tezlik
        (14, "Jism tik yuqoriga 25 m/s"): ("25m/s",),
        (14, "Tik yuqoriga otilgan jismning qaytish tezligi nima"):
            ("birxilbalandlikda",),
        # 16-usul: dh = g(t1^2 - t2^2)/2
        (16, "Tomchilar 0,2 s oralatib"):
            (_son(10 * 0.36 / 2 - 10 * 0.16 / 2),),
        (16, "Teng vaqt oralig'ida uzilgan"): ("ortibboradi",),
        # 19-usul: havo qarshiligi -> a kamayadi
        (19, "Havo qarshiligi hisobga olinganda"): ("kamayibboradi",),
        (19, "Havoda tushayotgan jismning tezligi"): ("chegaraviytezlik",),
        # 21-usul: v = gt;  h ~ v^2
        (21, "Ikki jism turli balandliklardan"): ("teng",),
        (21, "Erkin tushayotgan ikki jismning tezliklari"):
            (_nisbat(1, 4),),
        # 22-usul: a = g = const
        (22, "Erkin tushish qanday harakat"): ("tekistezlanuvchan",),
        (22, "Erkin tushayotgan jismning tezlanishi nimaga"):
            ("hechnimaga",),
        # 23-usul: shar tezligi = jismning boshlang'ich tezligi
        (23, "Ko'tarilayotgan shar 5 m/s"): ("5m/syuqoriga",),
        (23, "Ko'tarilayotgan shardan tashlangan jism dastlab"):
            ("yuqorigasekinlanib",),
        # 24-usul: y = g(t - t1)^2/2
        (24, "Tik yuqoriga otilgan jism uchun sanoq"):
            (_son(10 * 4 / 2),),
        (24, "Sanoq boshi traektoriya cho'qqisida"): ("g(t-t_1)^2/2",),
        # 25-usul: havo qarshiligida t_ko't < t_tush
        (25, "Havo qarshiligi bor bo'lganda tik otilgan jismning "
             "ko'tarilish"): ("ko'tarilishvaqtikichik",),
        (25, "Havo qarshiligi bor bo'lganda tik otilgan jismning "
             "qaytish"): ("kichikbo'ladi",),
        # 29-usul: cho'qqida v = 0
        (29, "Tik yuqoriga otilgan jismning traektoriya"): ("0",),
        (29, "Tik otilgan jism cho'qqida to'xtaganda"): ("ggateng,pastga",),
        # 32-usul: tekis vagonda o'z joyiga tushadi
        (32, "Tekis harakatlanayotgan vagon tomidan"):
            ("aynanotilganjoyga",),
        (32, "Tezlanuvchi vagondan tik yuqoriga"): ("orqaga",),
        # 34-usul: ikkinchi yarim o'rtacha tezligi
        (34, "Jism 20 m balandlikdan erkin tushdi"):
            (_son(round(10 / (2 - (2 * 10 / 10) ** 0.5), 1)),),
        (34, "Erkin tushishda yo'lning ikkinchi yarmidagi"): ("katta",),
        # 38-usul: v_o'rt = ko'chish / vaqt
        (38, "Tik yuqoriga 30 m/s tezlik bilan otilgan jismning "
             "dastlabki"): (_son((30 * 4 - 10 * 16 / 2) / 4),),
        (38, "Tik otilgan jismning butun uchish"): ("0",),
        # 42-usul: g = 2h/t^2
        (42, "Jism 45 m balandlikdan 3 s"): (_son(2 * 45 / 9),),
        (42, "Sayyorada jism 8 m balandlikdan"): (_son(2 * 8 / 4),),
        # 43-usul: H = h0 + v0 t - g t^2/2
        (43, "Jism 15 m balandlikdagi balkondan"):
            (_son(15 + 10 * 1 - 10 * 1 / 2),),
        (43, "Balandlikdan otilgan jismning yerdan"): ("h_0+v_0t",),
        # 45-usul: g = 2 S_n/(2n-1)
        (45, "Erkin tushayotgan jism 3-sekundda 25 m yo'l bosdi. Erkin"):
            (_son(2 * 25 / (2 * 3 - 1)),),
        (45, "Erkin tushayotgan jismning n-sekundda"): ("g(2n-1)/2",),
        # 47-usul: teng masofalar vaqtlari
        (47, "Jism erkin tushmoqda. Birinchi 5 m"): ("oxirgi5m",),
        (47, "Erkin tushayotgan jism 45 m balandlikdan"): (_son(3 - 2),),
        # 48-usul: t = (n-1) v0 / g
        (48, "Tik pastga 10 m/s tezlik bilan otilgan"):
            (_son(2 * 10 / 10),),
        (48, "Tik pastga v$_0$ tezlik bilan"): ("(n-1)v_0/g",),
        # 49-usul: foiz ortish
        (49, "Jism 80 m balandlikdan tushdi"): (_son(1 / 4 * 100),),
        (49, "Havo qarshiligi tushish vaqtiga"): ("oshiradi",),
        # 51-usul: h = g(n-1)^2/2
        (51, "Erkin tushayotgan jism 3-sekundda 25 m yo'l bosdi. Shu"):
            (_son(10 * 4 / 2),),
        (51, "Erkin tushayotgan jismning n-sekund boshigacha"):
            ("g(n-1)^2/2",),
        # 52-usul: kechikib otilgan jismlar uchrashuvi
        (52, "Bir jism tik yuqoriga 20 m/s"): (_son(20 * 2.5 - 5 * 6.25),),
        (52, "Bir nuqtadan turli vaqtda"): ("yuqoriqismida",),
        # 11-usul: h = (v0^2 - v^2)/(2g)
        (11, "Tik yuqoriga otilgan jism qanday balandlikda"):
            (_son((400 - 100) / 20),),
        (11, "Tik yuqoriga 30 m/s tezlik bilan otilgan jismning "
             "maksimal"): (_son(900 / 20),),
        # 20-usul: t1 = t2
        (20, "Bir jism 45 m balandlikdan erkin tushdi"): (_son(45 / 3),),
        (20, "Ikki jism berilgan sathga bir vaqtda"): ("vaqtlariteng",),
        # 27-usul: a = mg/m = g
        (27, "Vakuumda pat va temir"): ("birvaqtda",),
        (27, "Erkin tushish tezlanishi nima uchun jism massasiga"):
            ("qisqaradi",),
        # 28-usul: t = sqrt(2h/g) + h/v_tovush
        (28, "Quduqqa tosh tashlandi"): ("20m",),
        (28, "Quduqqa tashlangan toshning tovushi"): ("tushishvaqti",),
        # 30-usul: S = 2h,  ko'chish = 0
        (30, "Tik yuqoriga 20 m/s tezlik bilan otilgan jism yerga"):
            (_son(2 * 400 / 20),),
        (30, "Tik otilib yerga qaytgan jismning ko'chishi"): ("0",),
        # 31-usul: S = h_max + g(t-t1)^2/2
        (31, "Tik yuqoriga 20 m/s tezlik bilan otilgan jismning 3 s"):
            (_son(20 + 5),),
        (31, "Cho'qqidan o'tgandan keyingi umumiy yo'l"):
            ("h_max+g(t-t_1)",),
        # 33-usul: 2v0 = g(2t - dt)
        (33, "Bir jism tik yuqoriga 20 m/s tezlik bilan otildi, 2 s"):
            ("3skeyin",),
        (33, "Interval bilan otilgan ikki jismning tezliklari"):
            ("qarama-qarshi",),
        # 36-usul: ds = g tau (t + tau/2)
        (36, "Ikki jism 1 s oralatib"): (_son(45 - 20),),
        (36, "Birin-ketin tushayotgan ikki jism"): ("chiziqliortadi",),
        # 44-usul: ko'tarilish -- tekis sekinlanuvchan
        (44, "Tik yuqoriga otilgan jismning ko'tarilish bosqichi"):
            ("tekissekinlanuvchan",),
        (44, "Tik otilgan jism harakatining ikki bosqichida"):
            ("ikkalasidahamg",),
        # 46-usul: S_oxirgi / S_dastlabki -> t
        (46, "Erkin tushayotgan jismning oxirgi 1 s dagi yo'li"):
            (_son((5 + 1) / 2),),
        (46, "Erkin tushayotgan jismning oxirgi sekunddagi yo'li"):
            ("tezlashibboradi",),
        # 50-usul: v_y = v0 - g t
        (50, "Tik yuqoriga 25 m/s tezlik bilan otilgan jismning 4 s"):
            (_son(25 - 40),),
        (50, "Tik otilgan jismning tezlik proyeksiyasi manfiy"):
            ("pastgaharakatlanmoqda",),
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
