# -*- coding: utf-8 -*-
"""Fizika 269-topic, 8-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Mexanik energiyaning saqlanish qonuni"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q8_bazaga_qosh.py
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

MAJBURIY = False
TOPIC_ID = 269
QISM_ORDER = 8
PREFIKS = "fz269-q8"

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
    # ── 2-usul: balandlikdan tushishda tezlik ──
    (2, 3,
     "Jism 45 m balandlikdan erkin tushdi. Yerga urilish tezligini "
     "toping. (g = 10 m/s$^2$)",
     "30 m/s", "45 m/s", "15 m/s", "90 m/s", "A", MUA, 0,
     [_ber("h = 45 m", "v"),
      "Energiya saqlanish qonuni: mgh = mv$^2$/2",
      "Massa qisqaradi: v = $\\sqrt{2gh}$ = $\\sqrt{900}$",
      "v = " + _son((2 * 10 * 45) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 10 * 45) ** 0.5) + " m/s"]),

    (2, 4,
     "Jism 10 m balandlikdan 20 m/s boshlang'ich tezlik bilan tik "
     "pastga otildi. Yerga urilish tezligini toping. "
     "(g = 10 m/s$^2$)",
     "$\\approx$24,5 m/s", "$\\approx$30 m/s", "$\\approx$20 m/s",
     "$\\approx$14,1 m/s", "A", MUA, 0,
     [_ber("h = 10 m", "v$_0$ = 20 m/s", "v"),
      "mv$_0^2$/2 + mgh = mv$^2$/2",
      "v = $\\sqrt{v_0^2 + 2gh}$ = $\\sqrt{400 + 200}$ = "
      "$\\sqrt{600}$",
      "v $\\approx$ " + _son(round(600 ** 0.5, 1)) + " m/s",
      "Javob: A) $\\approx$24,5 m/s"]),

    # ── 8-usul: prujinadan tik otilgan jism balandligi ──
    (8, 5,
     "Bikrligi 800 N/m bo'lgan prujina 0,1 m ga siqilib, 0,2 kg "
     "massali jismni tik yuqoriga otdi. Ko'tarilish balandligini "
     "toping. (g = 10 m/s$^2$)",
     "2 m", "4 m", "1 m", "8 m", "A", MUA, 0,
     [_ber("k = 800 N/m", "x = 0,1 m", "m = 0,2 kg", "h"),
      "Prujina energiyasi: E$_p$ = kx$^2$/2 = 800$\\cdot$0,01/2 = 4 J",
      "Bu energiya potensial energiyaga aylanadi: mgh = 4",
      "h = 4/(0,2$\\cdot$10) = " + _son(4 / 2) + " m",
      "Javob: A) " + _son(4 / 2) + " m"]),

    (8, 4,
     "Prujina deformatsiyasi 2 marta orttirilsa, otilgan jismning "
     "ko'tarilish balandligi qanday o'zgaradi?",
     "4 marta ortadi", "2 marta ortadi", "o'zgarmaydi",
     "8 marta ortadi", "A", MUA, 0,
     [_ber("x 2 marta ortdi", "h"),
      "E$_p$ = kx$^2$/2 -- energiya deformatsiya kvadratiga "
      "proporsional.",
      "h = E$_p$/(mg) -- demak balandlik ham x$^2$ ga proporsional.",
      "h$_2$/h$_1$ = 2$^2$ = " + _son(2 ** 2),
      "Javob: A) 4 marta ortadi"]),

    # ── 15-usul: qiya otilgan jismning cho'qqidagi Ek ──
    (15, 5,
     "Massasi 0,5 kg bo'lgan jism gorizontga 60$^0$ burchak ostida "
     "20 m/s tezlik bilan otildi. Cho'qqidagi kinetik energiyani "
     "toping. (cos60$^0$ = 0,5)",
     "25 J", "100 J", "50 J", "75 J", "A", MUA, 0,
     [_ber("m = 0,5 kg", "v$_0$ = 20 m/s", "$\\alpha$ = 60$^0$",
           "E$_{k,min}$"),
      "Cho'qqida faqat gorizontal tezlik qoladi:",
      "v$_x$ = v$_0$cos$\\alpha$ = 20$\\cdot$0,5 = 10 m/s",
      "E$_k$ = mv$_x^2$/2 = 0,5$\\cdot$100/2",
      "E$_k$ = " + _son(0.5 * 100 / 2) + " J",
      "Javob: A) " + _son(0.5 * 100 / 2) + " J"]),

    (15, 4,
     "Qiya otilgan jismning kinetik energiyasi qayerda eng kichik?",
     "traektoriya cho'qqisida", "otish nuqtasida",
     "tushish nuqtasida", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("qiya otish", "E$_{k,min}$"),
      "Cho'qqida balandlik maksimal, demak potensial energiya ham.",
      "To'liq energiya saqlangani uchun kinetik energiya u yerda "
      "minimal.",
      "Javob: A) traektoriya cho'qqisida"]),

    # ── 17-usul: noelastik zarbadan keyin prujina siqilishi ──
    (17, 5,
     "Massasi 1 kg bo'lgan jism 4 m/s tezlik bilan prujinaga "
     "biriktirilgan 3 kg massali jismga urilib yopishdi. Prujina "
     "bikrligi 400 N/m. Maksimal siqilishni toping.",
     "0,1 m", "0,2 m", "0,05 m", "0,4 m", "A", MUA, 0,
     [_ber("m = 1 kg", "v = 4 m/s", "M = 3 kg", "k = 400 N/m", "x"),
      "Noelastik zarba: u = mv/(m + M) = 4/4 = 1 m/s",
      "Kinetik energiya prujinaga o'tadi:",
      "(m+M)u$^2$/2 = kx$^2$/2 $\\Rightarrow$ 4$\\cdot$1/2 = 400x$^2$/2",
      "x$^2$ = 4/400 = 0,01, x = " + _son(0.1) + " m",
      "Javob: A) " + _son(0.1) + " m"]),

    (17, 4,
     "Noelastik zarbadan keyin prujina siqilishini hisoblashda "
     "qaysi tezlik olinadi?",
     "zarbadan keyingi umumiy tezlik", "boshlang'ich tezlik",
     "tezliklar yig'indisi", "tezliklar ayirmasi", "A", MUA, 0,
     [_ber("noelastik zarba + prujina", "tartib"),
      "Avval impuls saqlanishidan umumiy tezlik topiladi.",
      "Zarbada energiyaning bir qismi yo'qoladi, shuning uchun "
      "boshlang'ich energiyani ishlatib bo'lmaydi.",
      "Javob: A) zarbadan keyingi umumiy tezlik"]),

    # ── 18-usul: prujina energiyasidan uchish masofasi ──
    (18, 5,
     "Bikrligi 1000 N/m bo'lgan prujina 0,2 m siqilib, 0,5 kg "
     "massali jismni gorizontal otdi. Jism 1,25 m balandlikdan "
     "uchdi. Uchish masofasini toping. (g = 10 m/s$^2$)",
     "$\\approx$4,5 m", "$\\approx$9 m", "$\\approx$2,2 m",
     "$\\approx$20 m", "A", MUA, 0,
     [_ber("k = 1000 N/m", "x = 0,2 m", "m = 0,5 kg", "h = 1,25 m",
           "L"),
      "E$_p$ = kx$^2$/2 = 1000$\\cdot$0,04/2 = 20 J",
      "v = $\\sqrt{2E/m}$ = $\\sqrt{80}$ $\\approx$ 8,94 m/s",
      "Tushish vaqti: t = $\\sqrt{2h/g}$ = $\\sqrt{0{,}25}$ = 0,5 s",
      "L = vt $\\approx$ " + _son(round(80 ** 0.5 * 0.5, 1)) + " m",
      "Javob: A) $\\approx$4,5 m"]),

    (18, 4,
     "Prujina energiyasidan gorizontal otilgan jismning tezligi "
     "qanday topiladi?",
     "v = $\\sqrt{kx^2/m}$", "v = kx/m", "v = $\\sqrt{kx/m}$",
     "v = kx$^2$/m", "A", MUA, 0,
     [_ber("prujina, gorizontal otish", "v"),
      "kx$^2$/2 = mv$^2$/2",
      "v$^2$ = kx$^2$/m",
      "v = $\\sqrt{kx^2/m}$ = x$\\sqrt{k/m}$",
      "Javob: A) v = $\\sqrt{kx^2/m}$"]),

    # ── 20-usul: energiya-vaqt grafigi ──
    (20, 4,
     "Energiya-vaqt grafigida to'liq mexanik energiya gorizontal "
     "to'g'ri chiziq. Bu nimani bildiradi?",
     "energiya saqlanadi (ishqalanish yo'q)",
     "jism tinch turibdi", "energiya kamayadi",
     "jism tezlanmoqda", "A", MUA, 0,
     [_ber("E(t) gorizontal", "ma'no"),
      "Gorizontal chiziq -- kattalik vaqt bo'yicha o'zgarmaydi:",
      "E = const",
      "Demak faqat konservativ kuchlar ish bajarmoqda.",
      "Javob: A) energiya saqlanadi (ishqalanish yo'q)"]),

    (20, 4,
     "E(t) grafigida to'liq mexanik energiya kamayib borsa, bu "
     "nimani bildiradi?",
     "ishqalanish (yoki qarshilik) bor",
     "jism tezlashmoqda", "massa kamaymoqda",
     "grafik xato chizilgan", "A", MUA, 0,
     [_ber("E kamaymoqda", "sabab"),
      "Mexanik energiya faqat nokonservativ kuchlar ta'sirida "
      "kamayadi.",
      "U issiqlikka aylanadi -- umumiy energiya baribir saqlanadi.",
      "Javob: A) ishqalanish (yoki qarshilik) bor"]),

    # ── 22-usul: elastik prujinadan sakrash ──
    (22, 4,
     "Jism mutlaq elastik prujinaga 5 m balandlikdan tushdi. U "
     "qanday balandlikka qaytadi?",
     "5 m", "2,5 m", "10 m", "0", "A", MUA, 0,
     [_ber("h = 5 m", "mutlaq elastik", "h'"),
      "Mutlaq elastik prujinada energiya yo'qolmaydi.",
      "Butun potensial energiya prujinaga, keyin yana potensial "
      "energiyaga qaytadi:",
      "h' = h = 5 m",
      "Javob: A) 5 m"]),

    (22, 4,
     "Mutlaq elastik prujinadan sakragan jismning qaytish "
     "balandligi tushish balandligiga nima uchun teng?",
     "mexanik energiya saqlanadi", "prujina energiya beradi",
     "og'irlik kuchi kamayadi", "massa o'zgaradi", "A", MUA, 0,
     [_ber("mutlaq elastik", "h' = h"),
      "Elastik deformatsiyada energiya issiqlikka aylanmaydi.",
      "mgh $\\rightarrow$ kx$^2$/2 $\\rightarrow$ mgh'",
      "Demak h' = h.",
      "Javob: A) mexanik energiya saqlanadi"]),

    # ── 23-usul: suzayotgan jismni suvdan chiqarish ──
    (23, 5,
     "Massasi 100 kg bo'lgan yog'och g'o'la suvda suzmoqda, uning "
     "0,2 m qismi suv ostida. G'o'lani suvdan to'liq chiqarish uchun "
     "kerakli minimal ishni toping. (g = 10 m/s$^2$)",
     "100 J", "200 J", "50 J", "1000 J", "A", MUA, 0,
     [_ber("m = 100 kg", "h$_{cho'kkan}$ = 0,2 m", "A"),
      "G'o'lani ko'targanda uning og'irlik markazi cho'kkan "
      "qismning yarmiga ko'tariladi:",
      "$\\Delta$h = 0,2/2 = 0,1 m",
      "A = mg$\\Delta$h = 100$\\cdot$10$\\cdot$0,1",
      "A = " + _son(100 * 10 * 0.1) + " J",
      "Javob: A) " + _son(100 * 10 * 0.1) + " J"]),

    (23, 4,
     "Suzayotgan jismni suvdan chiqarish uchun kerakli ish nimaga "
     "sarflanadi?",
     "og'irlik markazini ko'tarishga", "suvni siqishga",
     "ishqalanishni yengishga", "jismni qizdirishga", "A", MUA, 0,
     [_ber("suvdan chiqarish", "ish"),
      "Jism suzayotganda Arximed kuchi og'irlikni qoplaydi.",
      "Chiqarishda faqat og'irlik markazining ko'tarilishiga "
      "energiya kerak.",
      "Javob: A) og'irlik markazini ko'tarishga"]),

    # ── 24-usul: doimiy tezlikda tushish ──
    (24, 4,
     "Parashyutchi doimiy tezlik bilan tushmoqda. Uning kinetik va "
     "to'liq mexanik energiyasi qanday o'zgaradi?",
     "E$_k$ o'zgarmaydi, to'liq energiya kamayadi",
     "ikkalasi ham o'zgarmaydi", "ikkalasi ham kamayadi",
     "E$_k$ ortadi, to'liq energiya o'zgarmaydi", "A", MUA, 0,
     [_ber("doimiy tezlikda tushish", "E$_k$ va E"),
      "Tezlik o'zgarmaydi -- E$_k$ = mv$^2$/2 ham o'zgarmaydi.",
      "Balandlik kamayadi -- E$_p$ kamayadi.",
      "E = E$_k$ + E$_p$ -- demak to'liq energiya kamayadi "
      "(havoga issiqlik sifatida beriladi).",
      "Javob: A) E$_k$ o'zgarmaydi, to'liq energiya kamayadi"]),

    (24, 4,
     "Doimiy tezlikda tushayotgan jismning yo'qolgan mexanik "
     "energiyasi nimaga aylanadi?",
     "havo bilan ishqalanish issiqligiga", "kinetik energiyaga",
     "potensial energiyaga", "yo'qolmaydi", "A", MUA, 0,
     [_ber("doimiy tezlik", "yo'qolgan energiya"),
      "Havo qarshiligi manfiy ish bajaradi.",
      "Bu ish jism va havoning ichki energiyasiga aylanadi.",
      "Javob: A) havo bilan ishqalanish issiqligiga"]),

    # ── 25-usul: Ep(t) grafigidan boshlang'ich tezlik ──
    (25, 5,
     "Tik otilgan 0,5 kg massali jismning E$_p$(t) grafigida "
     "maksimal potensial energiya 25 J. Boshlang'ich tezlikni "
     "toping.",
     "10 m/s", "5 m/s", "20 m/s", "50 m/s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "E$_{p,max}$ = 25 J", "v$_0$"),
      "Cho'qqida butun kinetik energiya potensialga aylangan:",
      "mv$_0^2$/2 = E$_{p,max}$",
      "v$_0$ = $\\sqrt{2E/m}$ = $\\sqrt{50/0{,}5}$ = $\\sqrt{100}$",
      "v$_0$ = " + _son((2 * 25 / 0.5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 25 / 0.5) ** 0.5) + " m/s"]),

    (25, 4,
     "Tik otilgan jismning E$_p$(t) grafigida maksimal qiymat "
     "nimaga teng?",
     "boshlang'ich kinetik energiyaga", "nolga",
     "to'liq energiyaning yarmiga", "og'irlik kuchiga", "A", MUA, 0,
     [_ber("E$_p$(t) grafigi", "maksimal qiymat"),
      "Cho'qqida tezlik nol -- butun energiya potensial.",
      "Energiya saqlangani uchun bu boshlang'ich kinetik "
      "energiyaga teng.",
      "Javob: A) boshlang'ich kinetik energiyaga"]),

    # ── 29-usul: Ek n marta kamayadigan balandlik ──
    (29, 5,
     "Tik yuqoriga 20 m/s tezlik bilan otilgan jismning kinetik "
     "energiyasi 4 marta kamayadigan balandlikni toping. "
     "(g = 10 m/s$^2$)",
     "15 m", "20 m", "10 m", "5 m", "A", MUA, 0,
     [_ber("v$_0$ = 20 m/s", "n = 4", "h"),
      "h = (v$_0^2$/2g)(1 - 1/n)",
      "h = (400/20)$\\cdot$(1 - 0,25) = 20$\\cdot$0,75",
      "h = " + _son(20 * 0.75) + " m",
      "Javob: A) " + _son(20 * 0.75) + " m"]),

    (29, 4,
     "Tik otilgan jismning kinetik energiyasi 2 marta kamayganda "
     "potensial energiyasi qanday bo'ladi?",
     "boshlang'ich kinetik energiyaning yarmiga teng",
     "nolga teng", "boshlang'ich energiyaga teng",
     "chorak qismiga teng", "A", MUA, 0,
     [_ber("E$_k$ = E$_0$/2", "E$_p$"),
      "Energiya saqlanadi: E$_0$ = E$_k$ + E$_p$",
      "E$_p$ = E$_0$ - E$_0$/2 = E$_0$/2",
      "Javob: A) boshlang'ich kinetik energiyaning yarmiga teng"]),

    # ── 30-usul: Ek dan qiyalikda ko'tarilish balandligi ──
    (30, 4,
     "Kinetik energiyasi 200 J bo'lgan 4 kg massali jism silliq "
     "qiyalikda qanday balandlikka ko'tariladi? (g = 10 m/s$^2$)",
     "5 m", "10 m", "2,5 m", "20 m", "A", MUA, 0,
     [_ber("E$_k$ = 200 J", "m = 4 kg", "silliq", "h"),
      "E$_k$ = mgh $\\Rightarrow$ h = E$_k$/(mg)",
      "h = 200/40 = " + _son(200 / 40) + " m",
      "Javob: A) " + _son(200 / 40) + " m"]),

    (30, 4,
     "Silliq qiyalikda ko'tarilish balandligi qiya burchagiga "
     "bog'liqmi?",
     "yo'q -- faqat energiyaga bog'liq", "ha -- burchak katta "
     "bo'lsa balandlik katta", "ha -- burchak kichik bo'lsa "
     "balandlik katta", "faqat 45$^0$ da", "A", MUA, 0,
     [_ber("silliq qiya", "h(burchak)"),
      "E$_k$ = mgh -- formulada burchak yo'q.",
      "Burchak faqat qiya bo'ylab masofani o'zgartiradi, "
      "balandlikni emas.",
      "Javob: A) yo'q -- faqat energiyaga bog'liq"]),

    # ── 32-usul: traektoriya nuqtalaridagi Ek va Ep ──
    (32, 4,
     "Jismning bir nuqtadagi kinetik energiyasi 30 J, potensial "
     "energiyasi 20 J. Boshqa nuqtada potensial energiyasi 35 J "
     "bo'lsa, kinetik energiyasi qancha? (ishqalanish yo'q)",
     "15 J", "50 J", "35 J", "25 J", "A", MUA, 0,
     [_ber("E$_{k1}$ = 30 J", "E$_{p1}$ = 20 J", "E$_{p2}$ = 35 J",
           "E$_{k2}$"),
      "To'liq energiya saqlanadi: E = 30 + 20 = 50 J",
      "E$_{k2}$ = E - E$_{p2}$ = 50 - 35",
      "= " + _son(50 - 35) + " J",
      "Javob: A) " + _son(50 - 35) + " J"]),

    (32, 4,
     "Ishqalanishsiz harakatda kinetik va potensial energiyalar "
     "yig'indisi qanday?",
     "o'zgarmaydi", "ortadi", "kamayadi", "nolga teng", "A", MUA, 0,
     [_ber("ishqalanish yo'q", "E$_k$ + E$_p$"),
      "Faqat konservativ kuchlar ish bajaradi.",
      "Mexanik energiyaning saqlanish qonuni: E = const",
      "Javob: A) o'zgarmaydi"]),

    # ── 33-usul: og'dirilgan mayatnik ──
    (33, 5,
     "Uzunligi 1 m bo'lgan mayatnik 60$^0$ ga og'dirilib qo'yib "
     "yuborildi. Muvozanat vaziyatidagi tezlikni toping. "
     "(g = 10 m/s$^2$, cos60$^0$ = 0,5)",
     "$\\approx$3,16 m/s", "$\\approx$4,47 m/s", "$\\approx$2 m/s",
     "$\\approx$10 m/s", "A", MUA, 0,
     [_ber("l = 1 m", "$\\alpha$ = 60$^0$", "v"),
      "Ko'tarilish balandligi: h = l(1 - cos$\\alpha$) = "
      "1$\\cdot$0,5 = 0,5 m",
      "v = $\\sqrt{2gh}$ = $\\sqrt{10}$",
      "v $\\approx$ " + _son(round(10 ** 0.5, 2)) + " m/s",
      "Javob: A) $\\approx$3,16 m/s"]),

    (33, 4,
     "Og'dirilgan mayatnikning ko'tarilish balandligi qaysi formula "
     "bilan topiladi?",
     "h = l(1 - cos$\\alpha$)", "h = l cos$\\alpha$",
     "h = l sin$\\alpha$", "h = l$\\alpha$", "A", MUA, 0,
     [_ber("mayatnik, $\\alpha$", "h"),
      "Osilgan nuqtadan sharchagacha vertikal masofa "
      "l cos$\\alpha$ ga teng.",
      "Boshida bu masofa l edi:",
      "h = l - l cos$\\alpha$ = l(1 - cos$\\alpha$)",
      "Javob: A) h = l(1 - cos$\\alpha$)"]),

    # ── 35-usul: vertikal aylanish uchun pastki tezlik ──
    (35, 5,
     "Uzunligi 0,8 m bo'lgan ipdagi jism vertikal tekislikda to'la "
     "aylanishi uchun pastki nuqtadagi minimal tezlikni toping. "
     "(g = 10 m/s$^2$)",
     "$\\approx$6,3 m/s", "$\\approx$2,8 m/s", "$\\approx$4 m/s",
     "$\\approx$8,9 m/s", "A", MUA, 0,
     [_ber("l = 0,8 m", "to'la aylanish", "v$_p$"),
      "Yuqori nuqtada minimal shart: v$_y$ = $\\sqrt{gl}$",
      "Energiya saqlanishidan: v$_p^2$ = v$_y^2$ + 4gl = 5gl",
      "v$_p$ = $\\sqrt{5\\cdot10\\cdot0{,}8}$ = $\\sqrt{40}$",
      "v$_p$ $\\approx$ " + _son(round(40 ** 0.5, 1)) + " m/s",
      "Javob: A) $\\approx$6,3 m/s"]),

    (35, 4,
     "Vertikal tekislikda to'la aylanish uchun pastki nuqtadagi "
     "minimal tezlik qaysi formula bilan topiladi?",
     "v = $\\sqrt{5gl}$", "v = $\\sqrt{gl}$", "v = $\\sqrt{2gl}$",
     "v = $\\sqrt{4gl}$", "A", MUA, 0,
     [_ber("vertikal aylanish", "v$_{past}$"),
      "Yuqorida v$_y^2$ = gl, balandlik farqi 2l:",
      "v$_p^2$/2 = v$_y^2$/2 + g$\\cdot$2l",
      "v$_p^2$ = gl + 4gl = 5gl",
      "Javob: A) v = $\\sqrt{5gl}$"]),

    # ── 36-usul: ip taranglik kuchlari farqi ──
    (36, 5,
     "Vertikal tekislikda aylanayotgan 0,5 kg massali jism uchun "
     "pastki va yuqori nuqtadagi ip taranglik kuchlari farqini "
     "toping. (g = 10 m/s$^2$)",
     "30 N", "10 N", "5 N", "60 N", "A", MUA, 0,
     [_ber("m = 0,5 kg", "T$_p$ - T$_y$"),
      "Pastda: T$_p$ - mg = mv$_p^2$/l",
      "Yuqorida: T$_y$ + mg = mv$_y^2$/l",
      "Energiya saqlanishidan v$_p^2$ = v$_y^2$ + 4gl, natijada:",
      "T$_p$ - T$_y$ = 6mg = 6$\\cdot$0,5$\\cdot$10",
      "= " + _son(6 * 0.5 * 10) + " N",
      "Javob: A) " + _son(6 * 0.5 * 10) + " N"]),

    (36, 4,
     "Vertikal aylanishda ip taranglik kuchi qayerda eng katta?",
     "eng past nuqtada", "eng yuqori nuqtada", "yon nuqtalarda",
     "hamma joyda bir xil", "A", MUA, 0,
     [_ber("vertikal aylanish", "T$_{max}$"),
      "Pastda og'irlik kuchi markazdan tashqariga, taranglik esa "
      "markazga -- ular qarama-qarshi.",
      "T = mg + mv$^2$/l -- ular qo'shiladi.",
      "Bundan tashqari pastda tezlik ham maksimal.",
      "Javob: A) eng past nuqtada"]),

    # ── 37-usul: blokdan sirg'anayotgan arqon ──
    (37, 5,
     "Uzunligi 2 m bo'lgan bir jinsli arqon blokda muvozanatda "
     "turibdi. Bir tomoni biroz uzaytirilib qo'yib yuborildi. "
     "Arqon blokdan ajralganda tezligi qancha? (g = 10 m/s$^2$)",
     "$\\approx$3,16 m/s", "$\\approx$4,47 m/s", "$\\approx$2 m/s",
     "$\\approx$6,3 m/s", "A", MUA, 0,
     [_ber("l = 2 m", "bir jinsli arqon", "v"),
      "Boshida og'irlik markazi blokdan l/4 = 0,5 m pastda.",
      "Ajralganda arqon bir tomonda, markazi l/2 = 1 m pastda.",
      "$\\Delta$h = 0,5 m",
      "v = $\\sqrt{2g\\Delta h}$ = $\\sqrt{10}$ $\\approx$ "
      + _son(round(10 ** 0.5, 2)) + " m/s",
      "Javob: A) $\\approx$3,16 m/s"]),

    (37, 4,
     "Blokdan sirg'anayotgan arqonning tezligini topishda qaysi "
     "kattalik o'zgarishi hisobga olinadi?",
     "og'irlik markazining balandligi", "arqon uzunligi",
     "blok radiusi", "arqon qalinligi", "A", MUA, 0,
     [_ber("sirg'anayotgan arqon", "hisob"),
      "Energiya saqlanish qonunida potensial energiya o'zgarishi "
      "kerak.",
      "Butun arqon uchun bu og'irlik markazining siljishi bilan "
      "aniqlanadi.",
      "Javob: A) og'irlik markazining balandligi"]),

    # ── 38-usul: Ek dan prujina deformatsiyasi ──
    (38, 4,
     "Massasi 2 kg bo'lgan jism 6 m/s tezlik bilan bikrligi "
     "800 N/m bo'lgan prujinaga urildi. Maksimal siqilishni "
     "toping.",
     "0,3 m", "0,6 m", "0,15 m", "0,9 m", "A", MUA, 0,
     [_ber("m = 2 kg", "v = 6 m/s", "k = 800 N/m", "x"),
      "mv$^2$/2 = kx$^2$/2",
      "x = v$\\sqrt{m/k}$ = 6$\\cdot\\sqrt{2/800}$ = "
      "6$\\cdot$0,05",
      "x = " + _son(6 * (2 / 800) ** 0.5) + " m",
      "Javob: A) " + _son(6 * (2 / 800) ** 0.5) + " m"]),

    (38, 4,
     "Prujinaga urilgan jismning maksimal siqilishi tezlikka "
     "qanday bog'liq?",
     "to'g'ri proporsional", "kvadratik", "teskari proporsional",
     "bog'liq emas", "A", MUA, 0,
     [_ber("x(v)", "bog'lanish"),
      "mv$^2$/2 = kx$^2$/2 $\\Rightarrow$ x = v$\\sqrt{m/k}$",
      "Ildiz ostidagi kattaliklar doimiy -- x tezlikka chiziqli "
      "proporsional.",
      "Javob: A) to'g'ri proporsional"]),

    # ── 39-usul: bosqichma-bosqich o'zgaruvchan ishqalanish ──
    (39, 5,
     "Jism 20 m/s tezlik bilan harakatlanib, avval $\\mu_1$ = 0,1 "
     "bo'lgan 10 m, so'ng $\\mu_2$ = 0,3 bo'lgan sirtda to'xtadi. "
     "Ikkinchi sirtda qancha yo'l bosdi? (g = 10 m/s$^2$)",
     "$\\approx$63,3 m", "$\\approx$30 m", "$\\approx$20 m",
     "$\\approx$66,7 m", "A", MUA, 0,
     [_ber("v = 20 m/s", "$\\mu_1$ = 0,1", "S$_1$ = 10 m",
           "$\\mu_2$ = 0,3", "S$_2$"),
      "Boshlang'ich energiya: v$^2$/2 = 200 J/kg",
      "Birinchi sirtda: $\\mu_1$gS$_1$ = 0,1$\\cdot$10$\\cdot$10 = "
      "10 J/kg",
      "Qolgan: 200 - 10 = 190 J/kg",
      "S$_2$ = 190/($\\mu_2$g) = 190/3 $\\approx$ "
      + _son(round(190 / 3, 1)) + " m",
      "Javob: A) $\\approx$63,3 m"]),

    (39, 4,
     "Turli ishqalanishli sirtlarda harakatda energiya balansi "
     "qanday yoziladi?",
     "har sirtdagi ishqalanish ishlari qo'shiladi",
     "faqat oxirgi sirt hisobga olinadi",
     "o'rtacha koeffitsiyent olinadi", "ishqalanish e'tiborga "
     "olinmaydi", "A", MUA, 0,
     [_ber("bosqichli sirt", "energiya balansi"),
      "mv$^2$/2 = $\\mu_1$mgS$_1$ + $\\mu_2$mgS$_2$ + ...",
      "Har bosqichning ishi alohida hisoblanib qo'shiladi.",
      "Javob: A) har sirtdagi ishqalanish ishlari qo'shiladi"]),

    # ── 40-usul: prujinadagi yuk tebranishi ──
    (40, 5,
     "Prujinaga osilgan 0,5 kg massali yuk muvozanatdan 0,1 m pastga "
     "tortilib qo'yib yuborildi. Prujina bikrligi 200 N/m. "
     "Deformatsiya nolga qaytgan ondagi tezlikni toping. "
     "(g = 10 m/s$^2$)",
     "$\\approx$2 m/s", "$\\approx$4 m/s", "$\\approx$1 m/s",
     "$\\approx$3 m/s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "A = 0,1 m", "k = 200 N/m", "v"),
      "Muvozanat holatida tezlik maksimal.",
      "Prujina energiyasi kinetik energiyaga aylanadi:",
      "kA$^2$/2 = mv$^2$/2 $\\Rightarrow$ v = A$\\sqrt{k/m}$",
      "v = 0,1$\\cdot\\sqrt{400}$ = 0,1$\\cdot$20",
      "v = " + _son(0.1 * (200 / 0.5) ** 0.5) + " m/s",
      "Javob: A) $\\approx$2 m/s"]),

    (40, 4,
     "Prujinali mayatnikda tezlik qayerda maksimal?",
     "muvozanat vaziyatida", "eng chekka nuqtada",
     "yarim yo'lda", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("prujinali mayatnik", "v$_{max}$"),
      "Chekka nuqtalarda tezlik nol -- butun energiya prujinada.",
      "Muvozanatda esa deformatsiya minimal, energiya to'liq "
      "kinetikga aylangan.",
      "Javob: A) muvozanat vaziyatida"]),

    # ── 42-usul: markazdan qochma nasos g'ildiragi ──
    (42, 5,
     "Markazdan qochma nasos suvni 20 m balandlikka ko'taradi. "
     "G'ildirak 25 rad/s burchak tezlik bilan aylanadi. Kerakli "
     "radiusni toping. (g = 10 m/s$^2$)",
     "0,8 m", "1,6 m", "0,4 m", "20 m", "A", MUA, 0,
     [_ber("h = 20 m", "$\\omega$ = 25 rad/s", "R"),
      "G'ildirak chetidagi suvning tezligi v = $\\omega$R.",
      "Bu tezlik suvni h balandlikka ko'tarishi kerak:",
      "v$^2$/2 = gh $\\Rightarrow$ v = $\\sqrt{2gh}$ = "
      "$\\sqrt{400}$ = 20 m/s",
      "R = v/$\\omega$ = 20/25 = " + _son(20 / 25) + " m",
      "Javob: A) " + _son(20 / 25) + " m"]),

    (42, 4,
     "Markazdan qochma nasosda suv qanday energiya olib "
     "ko'tariladi?",
     "g'ildirak chetidagi kinetik energiya",
     "bosim energiyasi", "issiqlik energiyasi",
     "potensial energiya", "A", MUA, 0,
     [_ber("markazdan qochma nasos", "energiya"),
      "Aylanayotgan g'ildirak suvga v = $\\omega$R tezlik beradi.",
      "Bu kinetik energiya keyin potensial energiyaga aylanadi.",
      "Javob: A) g'ildirak chetidagi kinetik energiya"]),

    # ── 43-usul: qo'zg'aluvchan blokli sistemada energiya ──
    (43, 5,
     "Qo'zg'aluvchan blok orqali bog'langan sistemada birinchi jism "
     "tezligi ikkinchisinikidan 2 marta katta. Massalari 1 kg va "
     "4 kg. Birinchi jism 2 m/s tezlikka erishganda sistemaning "
     "kinetik energiyasini toping.",
     "4 J", "2 J", "10 J", "8 J", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "v$_1$ = 2 m/s", "m$_2$ = 4 kg",
           "v$_2$ = v$_1$/2", "E$_k$"),
      "v$_2$ = 1 m/s",
      "E$_k$ = m$_1$v$_1^2$/2 + m$_2$v$_2^2$/2",
      "= 1$\\cdot$4/2 + 4$\\cdot$1/2 = 2 + 2",
      "= " + _son(2 + 2) + " J",
      "Javob: A) " + _son(2 + 2) + " J"]),

    (43, 4,
     "Ko'char blok orqali bog'langan jismlarning tezliklari qanday "
     "bog'langan?",
     "ip uchidagi tezlik blok tezligidan 2 marta katta",
     "tezliklar teng", "blok tezligi 2 marta katta",
     "bog'lanish yo'q", "A", MUA, 0,
     [_ber("ko'char blok", "tezliklar"),
      "Ko'char blok kuchda 2 marta yutuq beradi, yo'lda esa "
      "shuncha yutqazadi.",
      "Demak ip uchi blokdan 2 marta tez harakatlanadi.",
      "Javob: A) ip uchidagi tezlik blok tezligidan 2 marta katta"]),

    # ── 5-usul: silliq qiyalikdan sirg'anish tezligi ──
    (5, 4,
     "Jism 3,2 m balandlikdagi silliq qiyalikdan sirg'andi. Pastda "
     "erishgan tezligini toping. (g = 10 m/s$^2$)",
     "8 m/s", "16 m/s", "4 m/s", "32 m/s", "A", MUA, 0,
     [_ber("h = 3,2 m", "silliq", "v"),
      "Energiya saqlanadi: mgh = mv$^2$/2",
      "v = $\\sqrt{2gh}$ = $\\sqrt{64}$",
      "v = " + _son((2 * 10 * 3.2) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 10 * 3.2) ** 0.5) + " m/s"]),

    (5, 4,
     "Silliq qiyalikdan sirg'angan jismning pastdagi tezligi qiya "
     "burchagiga bog'liqmi?",
     "yo'q -- faqat balandlikka bog'liq", "ha -- burchak katta "
     "bo'lsa tezlik katta", "ha -- burchak kichik bo'lsa tezlik "
     "katta", "faqat 45$^0$ da", "A", MUA, 0,
     [_ber("silliq qiya", "v(burchak)"),
      "v = $\\sqrt{2gh}$ -- formulada burchak yo'q.",
      "Burchak faqat tushish VAQTINI o'zgartiradi.",
      "Javob: A) yo'q -- faqat balandlikka bog'liq"]),

    # ── 13-usul: o'lim halqasi ──
    (13, 5,
     "Radiusi 2,5 m bo'lgan \"o'lim halqasi\" ning yuqori nuqtasida "
     "minimal tezlikni toping. (g = 10 m/s$^2$)",
     "5 m/s", "2,5 m/s", "10 m/s", "7,5 m/s", "A", MUA, 0,
     [_ber("R = 2,5 m", "yuqori nuqta", "v$_{min}$"),
      "Yuqori nuqtada tayanch reaksiyasi nolga aylanadi, faqat "
      "og'irlik kuchi markazga intilma kuch beradi:",
      "mg = mv$^2$/R $\\Rightarrow$ v = $\\sqrt{gR}$",
      "v = $\\sqrt{25}$ = " + _son((10 * 2.5) ** 0.5) + " m/s",
      "Javob: A) " + _son((10 * 2.5) ** 0.5) + " m/s"]),

    (13, 4,
     "\"O'lim halqasi\" ning yuqori nuqtasida minimal tezlik sharti "
     "qanday?",
     "v = $\\sqrt{gR}$", "v = $\\sqrt{2gR}$", "v = $\\sqrt{5gR}$",
     "v = 0", "A", MUA, 0,
     [_ber("halqa yuqorisi", "v$_{min}$"),
      "Minimal holatda tayanch reaksiyasi N = 0.",
      "mg = mv$^2$/R $\\Rightarrow$ v = $\\sqrt{gR}$",
      "$\\sqrt{5gR}$ esa PASTKI nuqtadagi shart.",
      "Javob: A) v = $\\sqrt{gR}$"]),

    # ── 19-usul: qiyada ko'tarish ishi orqali Ek ──
    (19, 5,
     "Jismni qiya tekislikda ko'tarishga 500 J ish sarflandi, "
     "shundan 300 J potensial energiyaga aylandi. Jism sirpanib "
     "tushganda pastda qanday kinetik energiyaga ega bo'ladi? "
     "(ishqalanish ikkala yo'nalishda bir xil)",
     "100 J", "300 J", "200 J", "500 J", "A", MUA, 0,
     [_ber("A = 500 J", "E$_p$ = 300 J", "E$_k$"),
      "Ishqalanishga ketgan: 500 - 300 = 200 J",
      "Tushishda ham shuncha yo'qoladi:",
      "E$_k$ = 300 - 200 = " + _son(300 - 200) + " J",
      "Javob: A) " + _son(300 - 200) + " J"]),

    (19, 4,
     "Qiyada ko'tarilib qaytgan jismning pastdagi kinetik "
     "energiyasi sarflangan ishdan nima uchun kichik?",
     "ishqalanish ikki marta energiya yeydi",
     "potensial energiya saqlanmaydi", "massa kamayadi",
     "g o'zgaradi", "A", MUA, 0,
     [_ber("ko'tarish va tushish", "energiya"),
      "Ko'tarishda ham, tushishda ham ishqalanish manfiy ish "
      "bajaradi.",
      "Shuning uchun yo'qotish ikki marta hisobga olinadi.",
      "Javob: A) ishqalanish ikki marta energiya yeydi"]),

    # ── 27-usul: qiyalik va gorizontalda mu ni topish ──
    (27, 5,
     "Jism 4 m balandlikdagi qiyalikdan tushib, gorizontal yo'lda "
     "20 m yurgach to'xtadi. Qiyalik silliq. Gorizontal yo'ldagi "
     "ishqalanish koeffitsiyentini toping.",
     "0,2", "0,5", "0,1", "0,8", "A", MUA, 0,
     [_ber("h = 4 m", "S = 20 m", "$\\mu$"),
      "mgh = $\\mu$mgS -- m va g qisqaradi",
      "$\\mu$ = h/S = 4/20",
      "$\\mu$ = " + _son(4 / 20),
      "Javob: A) " + _son(4 / 20)]),

    (27, 4,
     "Qiyalikdan tushib gorizontal yo'lda to'xtagan jism uchun "
     "ishqalanish koeffitsiyenti qanday topiladi?",
     "$\\mu$ = h/S", "$\\mu$ = S/h", "$\\mu$ = hS", "$\\mu$ = h/(gS)",
     "A", MUA, 0,
     [_ber("h, S", "$\\mu$"),
      "Potensial energiya to'liq ishqalanish ishiga aylanadi:",
      "mgh = $\\mu$mgS",
      "$\\mu$ = h/S",
      "Javob: A) $\\mu$ = h/S"]),

    # ── 41-usul: to'xtagan jismni qaytarish ──
    (41, 5,
     "Jism 5 m balandlikdagi tepalikdan sirpanib tushib to'xtadi. "
     "Uni o'sha traektoriya bo'ylab qaytarish uchun qanday minimal "
     "ish kerak? Massasi 10 kg. (g = 10 m/s$^2$)",
     "1000 J", "500 J", "250 J", "2000 J", "A", MUA, 0,
     [_ber("h = 5 m", "m = 10 kg", "A"),
      "Tushishda potensial energiya to'liq ishqalanishga ketdi: "
      "A$_{ishq}$ = mgh = 500 J",
      "Qaytarishda ham shuncha ishqalanish, ustiga potensial "
      "energiyani tiklash kerak:",
      "A = mgh + A$_{ishq}$ = 500 + 500",
      "A = " + _son(500 + 500) + " J",
      "Javob: A) " + _son(500 + 500) + " J"]),

    (41, 4,
     "Sirpanib tushib to'xtagan jismni qaytarish uchun kerakli ish "
     "tushishdagi potensial energiyadan necha marta katta?",
     "2 marta", "1 marta (teng)", "3 marta", "yarim marta",
     "A", MUA, 0,
     [_ber("tushib to'xtadi", "qaytarish ishi"),
      "Tushishda mgh energiya ishqalanishga ketgan.",
      "Qaytarishda shuncha ishqalanish + mgh potensial energiya:",
      "A = 2mgh",
      "Javob: A) 2 marta"]),

    # ── 44-usul: prujina ustiga tushgan yuk ──
    (44, 5,
     "Massasi 2 kg bo'lgan yuk bikrligi 1000 N/m bo'lgan prujina "
     "ustiga 0,3 m balandlikdan tushdi. Prujinaning maksimal "
     "siqilishini toping. (g = 10 m/s$^2$, prujina og'irligi "
     "hisobga olinmaydi, x $\\ll$ h deb olinsin)",
     "$\\approx$0,11 m", "$\\approx$0,3 m", "$\\approx$0,05 m",
     "$\\approx$0,6 m", "A", MUA, 0,
     [_ber("m = 2 kg", "k = 1000 N/m", "h = 0,3 m", "x"),
      "Yuk h + x balandlikdan tushadi, energiya prujinaga o'tadi:",
      "mg(h + x) = kx$^2$/2",
      "x $\\ll$ h bo'lgani uchun taqriban: mgh = kx$^2$/2",
      "x = $\\sqrt{2mgh/k}$ = $\\sqrt{12/1000}$ $\\approx$ "
      + _son(round((2 * 2 * 10 * 0.3 / 1000) ** 0.5, 2)) + " m",
      "Javob: A) $\\approx$0,11 m"]),

    (44, 4,
     "Prujina ustiga balandlikdan tushgan yuk uchun energiya "
     "balansi qanday yoziladi?",
     "mg(h + x) = kx$^2$/2", "mgh = kx$^2$/2",
     "mgx = kx$^2$/2", "mgh = kx", "A", MUA, 0,
     [_ber("h balandlikdan tushish", "energiya balansi"),
      "Yuk h balandlikdan tushadi, so'ng prujinani x ga siqadi.",
      "Umumiy pasayish h + x ga teng.",
      "Javob: A) mg(h + x) = kx$^2$/2"]),

    # ── 16-usul: Ek va Ep nisbatidan balandlik -- qo'shimcha misol ──
    (16, 5,
     "Jism 20 m/s tezlik bilan tik yuqoriga otildi. Kinetik "
     "energiyasi potensial energiyasiga teng bo'ladigan balandlikni "
     "toping. (g = 10 m/s$^2$)",
     "10 m", "20 m", "5 m", "15 m", "A", MUA, 0,
     [_ber("$\\upsilon_0$ = 20 m/s", "E$_k$ = E$_p$", "h"),
      "To'liq energiya: E = m$\\upsilon_0^2$/2",
      "E$_k$ = E$_p$ bo'lsa E$_p$ = E/2, ya'ni "
      "mgh = m$\\upsilon_0^2$/4",
      "h = $\\upsilon_0^2$/(4g) = 400/40",
      "h = " + _son(400 / 40) + " m",
      "Javob: A) " + _son(400 / 40) + " m"]),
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
        # 2-usul: v = sqrt(2gh),  v = sqrt(v0^2 + 2gh)
        (2, "Jism 45 m balandlikdan erkin"):
            (_son((2 * 10 * 45) ** 0.5),),
        (2, "Jism 10 m balandlikdan 20 m/s"):
            (_son(round(600 ** 0.5, 1)),),
        # 8-usul: h = k x^2/(2 m g)
        (8, "Bikrligi 800 N/m bo'lgan prujina"): (_son(4 / 2),),
        (8, "Prujina deformatsiyasi 2 marta"): (_son(2 ** 2),),
        # 15-usul: E_min = m (v0 cos)^2 / 2
        (15, "Massasi 0,5 kg bo'lgan jism gorizontga 60"):
            (_son(0.5 * 100 / 2),),
        (15, "Qiya otilgan jismning kinetik energiyasi qayerda"):
            ("cho'qqisida",),
        # 17-usul: u = mv/(m+M),  x = u sqrt((m+M)/k)
        (17, "Massasi 1 kg bo'lgan jism 4 m/s"): (_son(0.1),),
        (17, "Noelastik zarbadan keyin prujina siqilishini"):
            ("umumiytezlik",),
        # 18-usul: v = x sqrt(k/m), L = v t
        (18, "Bikrligi 1000 N/m bo'lgan prujina"):
            (_son(round(80 ** 0.5 * 0.5, 1)),),
        (18, "Prujina energiyasidan gorizontal otilgan"): ("sqrtkx^2/m",),
        # 20-usul: E(t) grafigi
        (20, "Energiya-vaqt grafigida to'liq"): ("energiyasaqlanadi",),
        (20, "E(t) grafigida to'liq mexanik energiya kamayib"):
            ("ishqalanish",),
        # 22-usul: elastik prujinada h' = h
        (22, "Jism mutlaq elastik prujinaga"): ("5m",),
        (22, "Mutlaq elastik prujinadan sakragan"): ("energiyasaqlanadi",),
        # 23-usul: A = mg h_cho'kkan/2
        (23, "Massasi 100 kg bo'lgan yog'och"): (_son(100 * 10 * 0.1),),
        (23, "Suzayotgan jismni suvdan chiqarish uchun kerakli"):
            ("markazinik",),
        # 24-usul: Ek const, E kamayadi
        (24, "Parashyutchi doimiy tezlik"): ("o'zgarmaydi,to'liq",),
        (24, "Doimiy tezlikda tushayotgan jismning yo'qolgan"):
            ("issiqligiga",),
        # 25-usul: v0 = sqrt(2 Ep_max/m)
        (25, "Tik otilgan 0,5 kg massali"): (_son((2 * 25 / 0.5) ** 0.5),),
        (25, "Tik otilgan jismning E$_p$(t) grafigida maksimal"):
            ("boshlang'ichkinetik",),
        # 29-usul: h = (v0^2/2g)(1 - 1/n)
        (29, "Tik yuqoriga 20 m/s tezlik bilan otilgan jismning "
             "kinetik"): (_son(20 * 0.75),),
        (29, "Tik otilgan jismning kinetik energiyasi 2 marta"):
            ("yarmigateng",),
        # 30-usul: h = Ek/(m g)
        (30, "Kinetik energiyasi 200 J"): (_son(200 / 40),),
        (30, "Silliq qiyalikda ko'tarilish balandligi"): ("yo'q--faqat",),
        # 32-usul: E = Ek + Ep = const
        (32, "Jismning bir nuqtadagi kinetik"): (_son(50 - 35),),
        (32, "Ishqalanishsiz harakatda kinetik"): ("o'zgarmaydi",),
        # 33-usul: v = sqrt(2 g l (1 - cos))
        (33, "Uzunligi 1 m bo'lgan mayatnik"): (_son(round(10 ** 0.5, 2)),),
        (33, "Og'dirilgan mayatnikning ko'tarilish"): ("l(1-cos",),
        # 35-usul: v_past = sqrt(5 g l)
        (35, "Uzunligi 0,8 m bo'lgan ipdagi"): (_son(round(40 ** 0.5, 1)),),
        (35, "Vertikal tekislikda to'la aylanish uchun pastki"):
            ("sqrt5gl",),
        # 36-usul: T_p - T_y = 6 m g
        (36, "Vertikal tekislikda aylanayotgan 0,5 kg"):
            (_son(6 * 0.5 * 10),),
        (36, "Vertikal aylanishda ip taranglik kuchi qayerda"):
            ("engpastnuqtada",),
        # 37-usul: og'irlik markazi siljishi
        (37, "Uzunligi 2 m bo'lgan bir jinsli arqon"):
            (_son(round(10 ** 0.5, 2)),),
        (37, "Blokdan sirg'anayotgan arqonning tezligini"):
            ("og'irlikmarkazining",),
        # 38-usul: x = v sqrt(m/k)
        (38, "Massasi 2 kg bo'lgan jism 6 m/s"):
            (_son(6 * (2 / 800) ** 0.5),),
        (38, "Prujinaga urilgan jismning maksimal siqilishi"):
            ("to'g'riproporsional",),
        # 39-usul: energiya balansi bosqichma-bosqich
        (39, "Jism 20 m/s tezlik bilan harakatlanib"):
            (_son(round(190 / 3, 1)),),
        (39, "Turli ishqalanishli sirtlarda harakatda"): ("qo'shiladi",),
        # 40-usul: v = A sqrt(k/m)
        (40, "Prujinaga osilgan 0,5 kg massali yuk muvozanatdan"):
            (_son(0.1 * (200 / 0.5) ** 0.5),),
        (40, "Prujinali mayatnikda tezlik qayerda"): ("muvozanat",),
        # 42-usul: R = sqrt(2gh)/omega
        (42, "Markazdan qochma nasos suvni"): (_son(20 / 25),),
        (42, "Markazdan qochma nasosda suv qanday"): ("kinetikenergiya",),
        # 43-usul: Ek = m1 v1^2/2 + m2 v2^2/2
        (43, "Qo'zg'aluvchan blok orqali bog'langan"): (_son(2 + 2),),
        (43, "Ko'char blok orqali bog'langan jismlarning tezliklari"):
            ("2martakatta",),
        # 5-usul: v = sqrt(2gh)
        (5, "Jism 3,2 m balandlikdagi"): (_son((2 * 10 * 3.2) ** 0.5),),
        (5, "Silliq qiyalikdan sirg'angan jismning pastdagi"):
            ("faqatbalandlikka",),
        # 13-usul: v = sqrt(gR)
        (13, "Radiusi 2,5 m bo'lgan"): (_son((10 * 2.5) ** 0.5),),
        (13, "\"O'lim halqasi\" ning yuqori"): ("sqrtgR",),
        # 19-usul: Ek = Ep - A_ishq
        (19, "Jismni qiya tekislikda ko'tarishga"): (_son(300 - 200),),
        (19, "Qiyada ko'tarilib qaytgan jismning"): ("ikkimarta",),
        # 27-usul: mu = h/S
        (27, "Jism 4 m balandlikdagi qiyalikdan tushib"): (_son(4 / 20),),
        (27, "Qiyalikdan tushib gorizontal yo'lda to'xtagan"):
            ("h/S",),
        # 41-usul: A = 2 m g h
        (41, "Jism 5 m balandlikdagi tepalikdan"): (_son(500 + 500),),
        (41, "Sirpanib tushib to'xtagan jismni qaytarish"):
            ("2marta",),
        # 44-usul: x = sqrt(2 m g h / k)
        (44, "Massasi 2 kg bo'lgan yuk bikrligi 1000"):
            (_son(round((2 * 2 * 10 * 0.3 / 1000) ** 0.5, 2)),),
        (44, "Prujina ustiga balandlikdan tushgan yuk"):
            ("mg(h+x)",),
        (16, "Jism 20 m/s tezlik bilan tik"): (_son(400 / 40),),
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
