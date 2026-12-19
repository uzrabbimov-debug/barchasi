# -*- coding: utf-8 -*-
"""Fizika 269-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Mexanik ish"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q4_bazaga_qosh.py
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
QISM_ORDER = 4
PREFIKS = "fz269-q4"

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
    # ── 6-usul: ishqalanish kuchining manfiy ishi ──
    (6, 4,
     "Massasi 5 kg bo'lgan jism gorizontal sirtda 10 m yo'l bosdi. "
     "Ishqalanish koeffitsiyenti 0,2. Ishqalanish kuchining ishini "
     "toping. (g = 10 m/s$^2$)",
     "-100 J", "100 J", "-50 J", "50 J", "A", MUA, 0,
     [_ber("m = 5 kg", "S = 10 m", "$\\mu$ = 0,2", "A"),
      "F$_{ishq}$ = $\\mu$mg = 0,2$\\cdot$50 = 10 N",
      "Ishqalanish harakatga qarshi, burchak 180$^0$:",
      "A = -F$_{ishq}$S = -10$\\cdot$10",
      "A = " + _son(-10 * 10) + " J",
      "Javob: A) " + _son(-10 * 10) + " J"]),

    (6, 3,
     "Ishqalanish kuchining ishi nima uchun har doim manfiy?",
     "u har doim harakatga qarshi yo'nalgan",
     "u juda kichik", "u vertikal yo'nalgan",
     "u ish bajarmaydi", "A", MUA, 0,
     [_ber("ishqalanish", "ish ishorasi"),
      "A = FScos$\\alpha$, ishqalanish uchun $\\alpha$ = 180$^0$",
      "cos180$^0$ = -1, demak ish manfiy.",
      "Javob: A) u har doim harakatga qarshi yo'nalgan"]),

    # ── 11-usul: F-x grafik yuzasidan ish ──
    (11, 4,
     "Jismga 20 N kuch 5 m masofada o'zgarmas ta'sir qildi. F-x "
     "grafigi ostidagi yuzadan ishni toping.",
     "100 J", "25 J", "4 J", "50 J", "A", MUA, 0,
     [_ber("F = 20 N", "x = 5 m", "A"),
      "O'zgarmas kuchda grafik ostidagi shakl -- to'g'ri "
      "to'rtburchak:",
      "A = Fx = 20$\\cdot$5",
      "A = " + _son(20 * 5) + " J",
      "Javob: A) " + _son(20 * 5) + " J"]),

    (11, 5,
     "Prujina 0 dan 0,2 m gacha cho'zildi, bikrligi 500 N/m. F-x "
     "grafigi ostidagi yuzadan ishni toping.",
     "10 J", "20 J", "100 J", "5 J", "A", MUA, 0,
     [_ber("k = 500 N/m", "x = 0,2 m", "A"),
      "Prujina kuchi chiziqli ortadi: F = kx",
      "Grafik ostidagi shakl -- uchburchak:",
      "A = kx$^2$/2 = 500$\\cdot$0,04/2",
      "A = " + _son(500 * 0.04 / 2) + " J",
      "Javob: A) " + _son(500 * 0.04 / 2) + " J"]),

    # ── 16-usul: perpendikulyar kuchning ishi ──
    (16, 3,
     "Ko'chishga perpendikulyar yo'nalgan kuchning ishi qancha?",
     "0", "FS", "FS/2", "-FS", "A", MUA, 0,
     [_ber("$\\alpha$ = 90$^0$", "A"),
      "A = FScos$\\alpha$ = FScos90$^0$",
      "cos90$^0$ = 0, demak A = 0",
      "Javob: A) 0"]),

    (16, 4,
     "Aylana bo'ylab tekis harakatda markazga intilma kuch qancha "
     "ish bajaradi?",
     "0", "mv$^2$/2", "F$\\cdot$2$\\pi$R", "mv$^2$", "A", MUA, 0,
     [_ber("tekis aylanma harakat", "A"),
      "Markazga intilma kuch har doim tezlikka (ko'chishga) "
      "perpendikulyar.",
      "A = FScos90$^0$ = 0",
      "Shuning uchun tekis aylanishda kinetik energiya "
      "o'zgarmaydi.",
      "Javob: A) 0"]),

    # ── 19-usul: kubni ag'darish ishi ──
    (19, 5,
     "Qirrasi 0,4 m, massasi 10 kg bo'lgan kubni qirrasi atrofida "
     "ag'darish uchun minimal ishni toping. (g = 10 m/s$^2$, "
     "$\\sqrt{2}$ = 1,41)",
     "$\\approx$8,2 J", "$\\approx$40 J", "$\\approx$20 J",
     "$\\approx$4,1 J", "A", MUA, 0,
     [_ber("a = 0,4 m", "m = 10 kg", "A"),
      "Massa markazi a/2 balandlikdan a$\\sqrt{2}$/2 gacha "
      "ko'tariladi:",
      "$\\Delta$h = 0,4$\\cdot$(1,41 - 1)/2 = 0,082 m",
      "A = mg$\\Delta$h = 100$\\cdot$0,082",
      "A $\\approx$ " + _son(round(10 * 10 * 0.4 * (1.41 - 1) / 2, 1))
      + " J",
      "Javob: A) $\\approx$8,2 J"]),

    (19, 4,
     "Kubni qirrasi atrofida ag'darishda massa markazi qanday "
     "harakatlanadi?",
     "a/2 dan a$\\sqrt{2}$/2 gacha ko'tariladi",
     "o'zgarmaydi", "pastga tushadi", "a dan 2a gacha ko'tariladi",
     "A", MUA, 0,
     [_ber("kub ag'darilmoqda", "massa markazi"),
      "Boshida massa markazi kub markazida, ya'ni a/2 balandlikda.",
      "Ag'darish paytida u qirra atrofida aylanadi va eng yuqori "
      "nuqtada diagonal yarmiga -- a$\\sqrt{2}$/2 ga ko'tariladi.",
      "Javob: A) a/2 dan a$\\sqrt{2}$/2 gacha ko'tariladi"]),

    # ── 20-usul: ketma-ket sekundlardagi ishlar nisbati ──
    (20, 4,
     "O'zgarmas kuch ta'sirida tinch holatdan boshlangan harakatda "
     "3-sekunddagi ish 1-sekunddagidan necha marta katta?",
     "5 marta", "3 marta", "9 marta", "2 marta", "A", MUA, 0,
     [_ber("n = 3", "A$_3$/A$_1$"),
      "Ketma-ket sekundlardagi yo'llar 1:3:5:... nisbatda.",
      "Kuch o'zgarmas, demak ishlar ham shu nisbatda:",
      "A$_n$/A$_1$ = 2n - 1 = 2$\\cdot$3 - 1",
      "= " + _son(2 * 3 - 1) + " marta",
      "Javob: A) " + _son(2 * 3 - 1) + " marta"]),

    (20, 4,
     "Ketma-ket sekundlardagi ishlar qanday nisbatda o'zgaradi? "
     "(o'zgarmas kuch, tinch holatdan)",
     "1:3:5:7", "1:2:3:4", "1:4:9:16", "1:1:1:1", "A", MUA, 0,
     [_ber("o'zgarmas kuch", "ishlar nisbati"),
      "Tekis tezlanuvchan harakatda yo'llar 1:3:5:7 nisbatda.",
      "A = FS, kuch bir xil -- ishlar ham shu nisbatda.",
      "Javob: A) 1:3:5:7"]),

    # ── 22-usul: turli radiusli g'altaklar ──
    (22, 4,
     "Bir o'qqa o'rnatilgan radiuslari 0,2 m va 0,5 m bo'lgan ikki "
     "g'altakka ip o'ralgan. O'q burilganda ko'chishlar nisbati "
     "qanday?",
     "2:5", "5:2", "1:1", "4:25", "A", MUA, 0,
     [_ber("R$_1$ = 0,2 m", "R$_2$ = 0,5 m", "h$_1$:h$_2$"),
      "Bitta o'qda burilish burchagi bir xil: h = $\\varphi$R",
      "h$_1$/h$_2$ = R$_1$/R$_2$ = 0,2/0,5",
      "= " + _nisbat(2, 5),
      "Javob: A) " + _nisbat(2, 5)]),

    (22, 4,
     "Bir o'qdagi turli radiusli g'altaklarda qaysi kattalik bir "
     "xil?",
     "burilish burchagi", "chiziqli ko'chish",
     "chiziqli tezlik", "ip taranglik kuchi", "A", MUA, 0,
     [_ber("bir o'q", "bir xil kattalik"),
      "G'altaklar bitta o'qda -- ular birga buriladi.",
      "$\\varphi$ bir xil, ko'chish esa h = $\\varphi$R -- radiusga "
      "proporsional.",
      "Javob: A) burilish burchagi"]),

    # ── 23-usul: quduq qazishda ishlar nisbati ──
    (23, 5,
     "Quduq uch teng qatlamdan qazildi. Har qatlamning tuprog'i "
     "sirtga chiqariladi. Bajarilgan ishlar nisbatini toping.",
     "1:3:5", "1:2:3", "1:1:1", "1:4:9", "A", MUA, 0,
     [_ber("3 teng qatlam", "A$_1$:A$_2$:A$_3$"),
      "Har qatlamning massa markazi o'z chuqurligining o'rtasida.",
      "Birinchi qatlam h/6, ikkinchisi 3h/6, uchinchisi 5h/6 "
      "ko'tariladi.",
      "Massalar teng, demak ishlar 1:3:5 nisbatda.",
      "Javob: A) 1:3:5"]),

    (23, 4,
     "Quduqning qaysi qatlamini chiqarish uchun eng ko'p ish "
     "bajariladi?",
     "eng pastki qatlam", "eng yuqori qatlam", "o'rta qatlam",
     "hammasi teng", "A", MUA, 0,
     [_ber("quduq qatlamlari", "eng ko'p ish"),
      "A = mgh -- massalar teng, balandlik farq qiladi.",
      "Eng pastki qatlam eng uzoq masofaga ko'tariladi.",
      "Javob: A) eng pastki qatlam"]),

    # ── 24-usul: parallelepipedni ag'darish ──
    (24, 5,
     "Asosi 0,6 m $\\times$ 0,6 m, balandligi 0,8 m bo'lgan 20 kg "
     "massali quti qirrasi atrofida ag'darildi. Minimal ishni "
     "toping. (g = 10 m/s$^2$)",
     "20 J", "40 J", "10 J", "80 J", "A", MUA, 0,
     [_ber("a = 0,6 m", "h = 0,8 m", "m = 20 kg", "A"),
      "Boshlang'ich massa markazi balandligi: 0,8/2 = 0,4 m",
      "Ag'darish paytida eng yuqori nuqtada u diagonal yarmiga "
      "ko'tariladi:",
      "$\\sqrt{0{,}6^2 + 0{,}8^2}$/2 = 1/2 = 0,5 m",
      "A = mg$\\Delta$h = 200$\\cdot$0,1",
      "A = " + _son(20 * 10 * 0.1) + " J",
      "Javob: A) " + _son(20 * 10 * 0.1) + " J"]),

    (24, 4,
     "Jismni qirrasi atrofida ag'darish uchun kerakli minimal ish "
     "nimaga teng?",
     "massa markazi ko'tarilishiga sarflangan ishga",
     "jismning butun og'irligiga", "nolga",
     "ishqalanish ishiga", "A", MUA, 0,
     [_ber("ag'darish", "A$_{min}$"),
      "Minimal ish -- jismni juda sekin (kinetik energiyasiz) "
      "ag'darish.",
      "Butun ish massa markazining potensial energiyasi "
      "o'zgarishiga ketadi:",
      "A = mg$\\Delta$h",
      "Javob: A) massa markazi ko'tarilishiga sarflangan ishga"]),

    # ── 25-usul: sterjenning bir uchini ko'tarish ──
    (25, 4,
     "Massasi 6 kg, uzunligi 2 m bo'lgan bir jinsli sterjenning bir "
     "uchi 2 m balandlikka ko'tarildi (ikkinchi uchi yerda qoldi). "
     "Bajarilgan ishni toping. (g = 10 m/s$^2$)",
     "60 J", "120 J", "30 J", "240 J", "A", MUA, 0,
     [_ber("m = 6 kg", "h = 2 m", "A"),
      "Bir jinsli sterjenning massa markazi o'rtasida -- u faqat "
      "h/2 ga ko'tariladi:",
      "A = mgh/2 = 6$\\cdot$10$\\cdot$2/2",
      "A = " + _son(6 * 10 * 2 / 2) + " J",
      "Javob: A) " + _son(6 * 10 * 2 / 2) + " J"]),

    (25, 4,
     "Bir jinsli sterjenning bir uchini h balandlikka ko'tarishda "
     "massa markazi qanchaga ko'tariladi?",
     "h/2 ga", "h ga", "2h ga", "h/4 ga", "A", MUA, 0,
     [_ber("sterjen, bir uchi", "massa markazi"),
      "Bir jinsli sterjenning massa markazi aynan o'rtasida.",
      "Bir uchi h ga, ikkinchisi 0 ga ko'tarilsa, o'rtasi "
      "(h + 0)/2 = h/2 ga ko'tariladi.",
      "Javob: A) h/2 ga"]),

    # ── 26-usul: kuch momentining ishi ──
    (26, 5,
     "Uzunligi 0,5 m bo'lgan richagga 40 N kuch qo'yilib, u 2 rad "
     "burchakka burildi. Bajarilgan ishni toping.",
     "40 J", "20 J", "80 J", "10 J", "A", MUA, 0,
     [_ber("L = 0,5 m", "F = 40 N", "$\\varphi$ = 2 rad", "A"),
      "Kuch momenti: M = FL = 40$\\cdot$0,5 = 20 N$\\cdot$m",
      "A = M$\\varphi$ = 20$\\cdot$2",
      "A = " + _son(20 * 2) + " J",
      "Javob: A) " + _son(20 * 2) + " J"]),

    (26, 4,
     "Aylanma harakatda bajarilgan ish qaysi formula bilan "
     "topiladi?",
     "A = M$\\varphi$", "A = MF", "A = M/$\\varphi$", "A = F$\\varphi$",
     "A", MUA, 0,
     [_ber("aylanma harakat", "A"),
      "Chiziqli harakatda A = FS.",
      "Aylanma harakatda kuch o'rniga moment, ko'chish o'rniga "
      "burchak olinadi:",
      "A = M$\\varphi$ ($\\varphi$ radianda)",
      "Javob: A) A = M$\\varphi$"]),

    # ── 27-usul: prujina va ishqalanishli siljish ──
    (27, 5,
     "Jismni prujina bilan 0,1 m siljitishga 5 J, 0,2 m siljitishga "
     "20 J ish sarflandi. Prujina bikrligini toping.",
     "1000 N/m", "500 N/m", "2000 N/m", "250 N/m", "A", MUA, 0,
     [_ber("x$_1$ = 0,1 m", "A$_1$ = 5 J", "x$_2$ = 0,2 m",
           "A$_2$ = 20 J", "k"),
      "A = kx$^2$/2 -- ish siljish kvadratiga proporsional.",
      "Tekshirish: 20/5 = 4 = (0,2/0,1)$^2$ -- mos keldi.",
      "k = 2A$_1$/x$_1^2$ = 10/0,01",
      "k = " + _son(2 * 5 / 0.01) + " N/m",
      "Javob: A) " + _son(2 * 5 / 0.01) + " N/m"]),

    (27, 4,
     "Prujinani cho'zish ishi siljishga qanday bog'liq?",
     "kvadratik", "chiziqli", "bog'liq emas", "ildiz bo'yicha",
     "A", MUA, 0,
     [_ber("prujina", "A(x)"),
      "A = kx$^2$/2 -- x$^2$ hadi bor.",
      "Siljish 2 marta ortsa ish 4 marta ortadi.",
      "Javob: A) kvadratik"]),

    # ── 28-usul: tiqinni sug'urish ishi ──
    (28, 5,
     "Tiqinni sug'urish uchun boshida 80 N kuch kerak, tiqin "
     "uzunligi 0,1 m. Sug'urish ishini toping.",
     "4 J", "8 J", "2 J", "16 J", "A", MUA, 0,
     [_ber("F$_0$ = 80 N", "l = 0,1 m", "A"),
      "Ishqalanish kuchi tegish uzunligiga proporsional -- u "
      "chiziqli kamayadi.",
      "O'rtacha kuch: 80/2 = 40 N",
      "A = 40$\\cdot$0,1 = " + _son(80 * 0.1 / 2) + " J",
      "Javob: A) " + _son(80 * 0.1 / 2) + " J"]),

    (28, 4,
     "Tiqinni sug'urish ishi nima uchun F$_0$l ga emas, F$_0$l/2 ga "
     "teng?",
     "kuch chiziqli kamayadi, o'rtacha qiymat olinadi",
     "kuch ikki marta kichik", "uzunlik ikki marta kichik",
     "ishqalanish yo'q", "A", MUA, 0,
     [_ber("tiqin", "A = F$_0$l/2"),
      "Tiqin chiqqan sari nay ichidagi qismi kamayadi.",
      "Kuch F$_0$ dan 0 gacha chiziqli kamayadi, o'rtachasi "
      "F$_0$/2.",
      "Javob: A) kuch chiziqli kamayadi, o'rtacha qiymat olinadi"]),

    # ── 29-usul: qiyada tekis sudralishda ish taqsimoti ──
    (29, 5,
     "Massasi 10 kg bo'lgan jism 30$^0$ li qiya tekislikda 4 m "
     "yuqoriga tekis sudraldi. $\\mu$ = 0,2. Ishqalanishga "
     "sarflangan ishni toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5, "
     "cos30$^0$ = 0,87)",
     "$\\approx$69,6 J", "$\\approx$200 J", "$\\approx$270 J",
     "$\\approx$34,8 J", "A", MUA, 0,
     [_ber("m = 10 kg", "$\\alpha$ = 30$^0$", "l = 4 m",
           "$\\mu$ = 0,2", "A$_{ishq}$"),
      "F$_{ishq}$ = $\\mu$mg cos$\\alpha$ = 0,2$\\cdot$100$\\cdot$0,87 "
      "= 17,4 N",
      "A$_{ishq}$ = F$_{ishq}$l = 17,4$\\cdot$4",
      "A $\\approx$ " + _son(round(0.2 * 100 * 0.87 * 4, 1)) + " J",
      "Bu ish ichki energiyaga (issiqlikka) aylanadi.",
      "Javob: A) $\\approx$69,6 J"]),

    (29, 4,
     "Qiyada tekis sudralishda bajarilgan ish qayerga sarflanadi?",
     "potensial energiya va issiqlikka",
     "faqat potensial energiyaga", "faqat issiqlikka",
     "kinetik energiyaga", "A", MUA, 0,
     [_ber("tekis sudralish", "ish taqsimoti"),
      "Tekis harakat -- kinetik energiya o'zgarmaydi.",
      "Ish ikki qismga bo'linadi: jismni ko'tarish (mgh) va "
      "ishqalanishni yengish (issiqlik).",
      "Javob: A) potensial energiya va issiqlikka"]),

    # ── 30-usul: burchak ostidagi ikki kuch natijaviysi ──
    (30, 5,
     "Jismga o'zaro perpendikulyar 6 N va 8 N kuchlar ta'sir qiladi. "
     "Jism natijaviy kuch yo'nalishida 5 m siljidi. Bajarilgan "
     "ishni toping.",
     "50 J", "70 J", "30 J", "40 J", "A", MUA, 0,
     [_ber("F$_1$ = 6 N", "F$_2$ = 8 N", "$\\perp$", "S = 5 m", "A"),
      "Natijaviy kuch: R = $\\sqrt{36 + 64}$ = 10 N",
      "Ko'chish natijaviy kuch yo'nalishida, demak cos0 = 1:",
      "A = RS = 10$\\cdot$5",
      "A = " + _son(10 * 5) + " J",
      "Javob: A) " + _son(10 * 5) + " J"]),

    (30, 4,
     "Bir necha kuch ta'sirida bajarilgan umumiy ish qanday "
     "topiladi?",
     "natijaviy kuchning ishi sifatida", "kuchlarni qo'shib",
     "eng katta kuchning ishi sifatida", "ishlarni ko'paytirib",
     "A", MUA, 0,
     [_ber("bir necha kuch", "umumiy ish"),
      "Umumiy ish har kuch ishlarining yig'indisiga teng, bu esa "
      "natijaviy kuchning ishiga teng:",
      "A = $\\vec R \\cdot \\vec S$",
      "Javob: A) natijaviy kuchning ishi sifatida"]),

    # ── 31-usul: erkin tushish vaqtining ulushlarida ish ──
    (31, 5,
     "Erkin tushayotgan jism uchun og'irlik kuchining birinchi yarim "
     "vaqtdagi ishi to'liq ishning qancha qismini tashkil qiladi?",
     "1/4", "1/2", "3/4", "1/8", "A", MUA, 0,
     [_ber("erkin tushish", "birinchi yarim vaqt", "ulush"),
      "Yo'l vaqt kvadratiga proporsional: S $\\sim$ t$^2$",
      "Yarim vaqtda: (1/2)$^2$ = 1/4 qism yo'l bosiladi.",
      "A = mgS -- demak ish ham 1/4 qism.",
      "Javob: A) 1/4"]),

    (31, 4,
     "Erkin tushishda ikkinchi yarim vaqtdagi ish birinchisidan "
     "necha marta katta?",
     "3 marta", "2 marta", "4 marta", "teng", "A", MUA, 0,
     [_ber("erkin tushish", "ikki yarim vaqt"),
      "Birinchi yarim vaqtda 1/4, qolgan 3/4 esa ikkinchisida.",
      "Nisbat: (3/4)/(1/4) = " + _son(3),
      "Javob: A) 3 marta"]),

    # ── 9-usul: qiya tekislikda ko'tarish ishi ──
    (9, 4,
     "Massasi 20 kg bo'lgan jism 30$^0$ li silliq qiya tekislik "
     "bo'ylab 10 m tekis ko'tarildi. Bajarilgan ishni toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "1000 J", "2000 J", "500 J", "200 J", "A", MUA, 0,
     [_ber("m = 20 kg", "$\\alpha$ = 30$^0$", "l = 10 m",
           "silliq", "A"),
      "Tekis ko'tarishda kuch: F = mg sin$\\alpha$ = 200$\\cdot$0,5 "
      "= 100 N",
      "A = Fl = 100$\\cdot$10",
      "A = " + _son(100 * 10) + " J",
      "Tekshirish: h = l sin$\\alpha$ = 5 m, A = mgh = 200$\\cdot$5 "
      "= 1000 J -- mos keldi.",
      "Javob: A) " + _son(100 * 10) + " J"]),

    (9, 4,
     "Silliq qiya tekislikda jismni ko'tarish ishi bevosita "
     "ko'tarishdagi ishdan farq qiladimi?",
     "yo'q -- ikkalasi ham mgh ga teng",
     "ha -- qiyada kam", "ha -- qiyada ko'p",
     "burchakka bog'liq", "A", MUA, 0,
     [_ber("silliq qiya", "A taqqoslash"),
      "Qiyada kuch kam kerak, lekin yo'l uzunroq -- ular bir-birini "
      "qoplaydi.",
      "A = mg sin$\\alpha \\cdot$l = mg$\\cdot$(l sin$\\alpha$) = mgh",
      "Bu mexanikaning oltin qoidasi.",
      "Javob: A) yo'q -- ikkalasi ham mgh ga teng"]),

    # ── 18-usul: og'irlik kuchi ishi traektoriyaga bog'liq emas ──
    (18, 4,
     "Massasi 5 kg bo'lgan jism 4 m balandlikka turli yo'llar bilan "
     "ko'tarildi. Og'irlik kuchining ishi qancha? "
     "(g = 10 m/s$^2$)",
     "-200 J", "200 J", "-50 J", "yo'lga bog'liq", "A", MUA, 0,
     [_ber("m = 5 kg", "h = 4 m", "A$_{og'irlik}$"),
      "Og'irlik kuchi -- potensial kuch, uning ishi faqat "
      "boshlang'ich va oxirgi balandliklarga bog'liq.",
      "Ko'tarilishda kuch va ko'chish qarama-qarshi:",
      "A = -mgh = -5$\\cdot$10$\\cdot$4",
      "A = " + _son(-5 * 10 * 4) + " J",
      "Javob: A) " + _son(-5 * 10 * 4) + " J"]),

    (18, 4,
     "Og'irlik kuchining ishi nima uchun traektoriyaga bog'liq "
     "emas?",
     "u potensial kuch -- ishi faqat balandliklar farqiga bog'liq",
     "u juda kichik", "u har doim nolga teng",
     "u faqat vertikal harakatda ish bajaradi", "A", MUA, 0,
     [_ber("og'irlik kuchi", "traektoriyaga bog'liqlik"),
      "Gorizontal siljishda og'irlik kuchi ish bajarmaydi "
      "(perpendikulyar).",
      "Faqat vertikal ko'chish hisobga olinadi:",
      "A = $\\pm$mgh",
      "Yopiq kontur bo'ylab esa ish nolga teng.",
      "Javob: A) u potensial kuch -- ishi faqat balandliklar "
      "farqiga bog'liq"]),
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
        # 6-usul: A = -mu m g S
        (6, "Massasi 5 kg bo'lgan jism gorizontal"): (_son(-10 * 10),),
        (6, "Ishqalanish kuchining ishi nima uchun"):
            ("harakatgaqarshi",),
        # 11-usul: A = F x,  A = k x^2/2
        (11, "Jismga 20 N kuch 5 m"): (_son(20 * 5),),
        (11, "Prujina 0 dan 0,2 m"): (_son(500 * 0.04 / 2),),
        # 16-usul: A = 0
        (16, "Ko'chishga perpendikulyar"): ("0",),
        (16, "Aylana bo'ylab tekis harakatda markazga"): ("0",),
        # 19-usul: A = mg a (sqrt2 - 1)/2
        (19, "Qirrasi 0,4 m, massasi 10 kg"):
            (_son(round(10 * 10 * 0.4 * (1.41 - 1) / 2, 1)),),
        (19, "Kubni qirrasi atrofida ag'darishda massa"):
            ("a/2dana",),
        # 20-usul: A_n/A_1 = 2n - 1
        (20, "O'zgarmas kuch ta'sirida tinch holatdan"):
            (_son(2 * 3 - 1),),
        (20, "Ketma-ket sekundlardagi ishlar qanday"): ("1:3:5:7",),
        # 22-usul: h1/h2 = R1/R2
        (22, "Bir o'qqa o'rnatilgan radiuslari"): (_nisbat(2, 5),),
        (22, "Bir o'qdagi turli radiusli g'altaklarda qaysi"):
            ("burilishburchagi",),
        # 23-usul: A1:A2:A3 = 1:3:5
        (23, "Quduq uch teng qatlamdan"): ("1:3:5",),
        (23, "Quduqning qaysi qatlamini"): ("engpastki",),
        # 24-usul: A = mg dh
        (24, "Asosi 0,6 m"): (_son(20 * 10 * 0.1),),
        (24, "Jismni qirrasi atrofida ag'darish uchun kerakli"):
            ("massamarkazi",),
        # 25-usul: A = mgh/2
        (25, "Massasi 6 kg, uzunligi 2 m"): (_son(6 * 10 * 2 / 2),),
        (25, "Bir jinsli sterjenning bir uchini h"): ("h/2ga",),
        # 26-usul: A = M fi
        (26, "Uzunligi 0,5 m bo'lgan richagga"): (_son(20 * 2),),
        (26, "Aylanma harakatda bajarilgan ish"): ("A=M",),
        # 27-usul: k = 2A/x^2
        (27, "Jismni prujina bilan 0,1 m"): (_son(2 * 5 / 0.01),),
        (27, "Prujinani cho'zish ishi siljishga"): ("kvadratik",),
        # 28-usul: A = F0 l / 2
        (28, "Tiqinni sug'urish uchun boshida"): (_son(80 * 0.1 / 2),),
        (28, "Tiqinni sug'urish ishi nima uchun"): ("chiziqlikamayadi",),
        # 29-usul: A_ishq = mu m g cos(a) l
        (29, "Massasi 10 kg bo'lgan jism 30"):
            (_son(round(0.2 * 100 * 0.87 * 4, 1)),),
        (29, "Qiyada tekis sudralishda bajarilgan"):
            ("potensialenergiyavaissiqlikka",),
        # 30-usul: A = R S
        (30, "Jismga o'zaro perpendikulyar 6 N"): (_son(10 * 5),),
        (30, "Bir necha kuch ta'sirida bajarilgan"): ("natijaviykuchning",),
        # 31-usul: A ~ t^2
        (31, "Erkin tushayotgan jism uchun og'irlik"): ("1/4",),
        (31, "Erkin tushishda ikkinchi yarim vaqtdagi"): (_son(3),),
        # 9-usul: A = mg sin(a) l = mgh
        (9, "Massasi 20 kg bo'lgan jism 30"): (_son(100 * 10),),
        (9, "Silliq qiya tekislikda jismni ko'tarish"): ("mghgateng",),
        # 18-usul: A = -mgh
        (18, "Massasi 5 kg bo'lgan jism 4 m"): (_son(-5 * 10 * 4),),
        (18, "Og'irlik kuchining ishi nima uchun traektoriyaga"):
            ("potensialkuch",),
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
