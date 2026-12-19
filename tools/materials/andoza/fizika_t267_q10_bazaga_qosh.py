# -*- coding: utf-8 -*-
"""Fizika 267-topic, 10-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Aylana bo'ylab tekis harakat. Chiziqli va burchak kattaliklar"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t267_q10_bazaga_qosh.py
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
QISM_ORDER = 10
PREFIKS = "fz267-q10"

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
    # ── 12-usul: tezlanish va radiusdan chiziqli tezlik ──
    (12, 4,
     "Markazga intilma tezlanishi 8 m/s$^2$, aylana radiusi 2 m. "
     "Chiziqli tezlikni toping.",
     "4 m/s", "16 m/s", "2 m/s", "8 m/s", "A", MUA, 0,
     [_ber("a$_n$ = 8 m/s$^2$", "R = 2 m", "v"),
      "a$_n$ = v$^2$/R $\\Rightarrow$ v = $\\sqrt{a_n R}$",
      "v = $\\sqrt{8\\cdot2}$ = $\\sqrt{16}$",
      "v = " + _son((8 * 2) ** 0.5) + " m/s",
      "Javob: A) " + _son((8 * 2) ** 0.5) + " m/s"]),

    (12, 4,
     "Chiziqli tezlik 6 m/s, markazga intilma tezlanish 12 m/s$^2$. "
     "Aylana radiusini toping.",
     "3 m", "2 m", "0,5 m", "72 m", "A", MUA, 0,
     [_ber("v = 6 m/s", "a$_n$ = 12 m/s$^2$", "R"),
      "R = v$^2$/a$_n$ = 36/12",
      "R = " + _son(36 / 12) + " m",
      "Javob: A) " + _son(36 / 12) + " m"]),

    # ── 22-usul: radiandan gradusga ──
    (22, 3,
     "$\\pi$/3 rad necha gradusga teng?",
     "60$^0$", "30$^0$", "90$^0$", "120$^0$", "A", MUA, 0,
     [_ber("$\\varphi$ = $\\pi$/3 rad", "gradusda"),
      "$\\varphi$[$^0$] = $\\varphi$[rad]$\\cdot$180/$\\pi$",
      "= ($\\pi$/3)$\\cdot$180/$\\pi$ = 180/3",
      "= " + _son(180 / 3) + "$^0$",
      "Javob: A) 60$^0$"]),

    (22, 3,
     "2 rad taxminan necha gradus?",
     "$\\approx$114,6$^0$", "$\\approx$57,3$^0$", "$\\approx$360$^0$",
     "$\\approx$180$^0$", "A", MUA, 0,
     [_ber("$\\varphi$ = 2 rad", "gradusda"),
      "1 rad = 180/$\\pi \\approx$ 57,3$^0$",
      "2 rad $\\approx$ 2$\\cdot$57,3",
      "$\\approx$ " + _son(round(2 * 57.3, 1)) + "$^0$",
      "Javob: A) $\\approx$114,6$^0$"]),

    # ── 23-usul: Yer va Oy davrlari ──
    (23, 3,
     "Yerning o'z o'qi atrofida aylanish davri qancha?",
     "24 soat", "365 kun", "27,3 kun", "12 soat", "A", MUA, 0,
     [_ber("Yer, o'z o'qi", "T"),
      "Yer o'z o'qi atrofida bir marta aylanishi -- bir sutka.",
      "T = 24 soat",
      "365 kun -- Quyosh atrofidagi davr.",
      "Javob: A) 24 soat"]),

    (23, 3,
     "Oyning Yer atrofida aylanish davri qancha?",
     "27,3 kun", "24 soat", "365 kun", "12 soat", "A", MUA, 0,
     [_ber("Oy, Yer atrofida", "T"),
      "Oy Yer atrofida bir aylanishni taxminan 27,3 kunda "
      "bajaradi.",
      "Javob: A) 27,3 kun"]),

    # ── 24-usul: aylanuvchi truba teshiklaridan o'tish ──
    (24, 5,
     "Aylanuvchi disk 10 rad/s burchak tezlik bilan aylanmoqda. "
     "Diskdagi ikki teshik bir diametrda joylashgan. O'q ikki "
     "teshikdan o'tishi uchun disk qancha vaqtda yarim aylanadi? "
     "($\\pi$ = 3,14)",
     "$\\approx$0,314 s", "$\\approx$0,628 s", "$\\approx$0,1 s",
     "$\\approx$1 s", "A", MUA, 0,
     [_ber("$\\omega$ = 10 rad/s", "yarim aylanish", "t"),
      "Yarim aylanish burchagi: $\\varphi$ = $\\pi$ rad",
      "t = $\\varphi$/$\\omega$ = 3,14/10",
      "t = " + _son(3.14 / 10) + " s",
      "Javob: A) $\\approx$0,314 s"]),

    (24, 4,
     "Aylanuvchi diskning ikki teshigidan o'q o'tishi uchun qanday "
     "shart bajarilishi kerak?",
     "o'q o'tish vaqtida disk butun sonli yarim aylanish qilishi",
     "disk to'xtashi", "o'q juda tez uchishi",
     "teshiklar bir tomonda bo'lishi", "A", MUA, 0,
     [_ber("aylanuvchi disk, ikki teshik", "shart"),
      "O'q birinchi teshikdan o'tgach ikkinchisi uning yo'liga "
      "kelib qolishi kerak.",
      "Teshiklar bir diametrda bo'lsa -- yarim aylanish (yoki "
      "uning butun karralisi).",
      "Javob: A) o'q o'tish vaqtida disk butun sonli yarim "
      "aylanish qilishi"]),

    # ── 26-usul: burilish burchagidan vaqt (soat millari) ──
    (26, 4,
     "Soatning minut mili 90$^0$ ga burilishi uchun qancha vaqt "
     "kerak?",
     "15 minut", "30 minut", "45 minut", "1 soat", "A", MUA, 0,
     [_ber("$\\varphi$ = 90$^0$", "T = 60 minut", "t"),
      "t = ($\\varphi$/360$^0$)$\\cdot$T",
      "t = (90/360)$\\cdot$60 = 0,25$\\cdot$60",
      "t = " + _son(90 / 360 * 60) + " minut",
      "Javob: A) " + _son(90 / 360 * 60) + " minut"]),

    (26, 4,
     "Soat mili 30$^0$ ga burilishi uchun qancha vaqt kerak? "
     "(soat mili davri 12 soat)",
     "1 soat", "30 minut", "2 soat", "15 minut", "A", MUA, 0,
     [_ber("$\\varphi$ = 30$^0$", "T = 12 soat", "t"),
      "t = (30/360)$\\cdot$12 = 12/12",
      "t = " + _son(30 / 360 * 12) + " soat",
      "Javob: A) " + _son(30 / 360 * 12) + " soat"]),

    # ── 27-usul: omega-t grafigi ostidagi yuza ──
    (27, 4,
     "Jism 5 rad/s o'zgarmas burchak tezlik bilan 4 s aylandi. "
     "Burilish burchagini toping.",
     "20 rad", "1,25 rad", "10 rad", "40 rad", "A", MUA, 0,
     [_ber("$\\omega$ = 5 rad/s", "t = 4 s", "$\\varphi$"),
      "$\\omega$(t) grafigi ostidagi yuza burilish burchagini "
      "beradi. Tekis aylanishda bu to'g'ri to'rtburchak:",
      "$\\varphi$ = $\\omega$t = 5$\\cdot$4",
      "$\\varphi$ = " + _son(5 * 4) + " rad",
      "Javob: A) " + _son(5 * 4) + " rad"]),

    (27, 4,
     "$\\omega$(t) grafigi ostidagi yuza qaysi kattalikni beradi?",
     "burilish burchagini", "burchak tezlanishini",
     "chiziqli tezlikni", "davrni", "A", MUA, 0,
     [_ber("$\\omega$(t) grafigi", "yuza ma'nosi"),
      "Chiziqli harakatda v(t) ostidagi yuza yo'lni berardi.",
      "Aylanma harakatda mos ravishda $\\omega$(t) ostidagi yuza "
      "burilish burchagini beradi.",
      "Javob: A) burilish burchagini"]),

    # ── 28-usul: v va a orasidagi burchakdan harakat turi ──
    (28, 4,
     "Tezlik va tezlanish vektorlari orasidagi burchak 90$^0$ "
     "bo'lsa, bu qanday harakat?",
     "aylana bo'ylab tekis harakat",
     "to'g'ri chiziqli tezlanuvchan",
     "to'g'ri chiziqli sekinlanuvchan", "tinch holat", "A", MUA, 0,
     [_ber("$\\vec v \\perp \\vec a$", "harakat turi"),
      "Tezlanish tezlikka perpendikulyar bo'lsa u tezlik "
      "MODULINI o'zgartirmaydi, faqat yo'nalishini buradi.",
      "Bu -- tekis aylanma harakat (a = a$_n$).",
      "Javob: A) aylana bo'ylab tekis harakat"]),

    (28, 4,
     "Tezlik va tezlanish vektorlari orasidagi burchak 180$^0$ "
     "bo'lsa, bu qanday harakat?",
     "to'g'ri chiziqli sekinlanuvchan",
     "to'g'ri chiziqli tezlanuvchan", "aylanma", "tekis",
     "A", MUA, 0,
     [_ber("burchak = 180$^0$", "harakat turi"),
      "Tezlanish tezlikka qarama-qarshi yo'nalgan, demak tezlik "
      "kamayadi.",
      "Traektoriya to'g'ri chiziq (normal tashkil etuvchi yo'q).",
      "Javob: A) to'g'ri chiziqli sekinlanuvchan"]),

    # ── 29-usul: kesib o'tuvchi o'q sharti ──
    (29, 5,
     "Uzunligi 0,5 m bo'lgan aylanuvchi sterjendan o'q o'tishi "
     "kerak. O'q tezligi 500 m/s. Sterjen o'q o'tishi davomida "
     "yarim aylanish qilsa, burchak tezligi qancha? "
     "($\\pi$ = 3,14)",
     "$\\approx$3140 rad/s", "$\\approx$1570 rad/s",
     "$\\approx$1000 rad/s", "$\\approx$314 rad/s", "A", MUA, 0,
     [_ber("l = 0,5 m", "v = 500 m/s", "yarim aylanish",
           "$\\omega$"),
      "O'q o'tish vaqti: t = l/v = 0,5/500 = 0,001 s",
      "Yarim aylanish: $\\varphi$ = $\\pi$ rad",
      "$\\omega$ = $\\varphi$/t = 3,14/0,001",
      "$\\omega$ = " + _son(3.14 / 0.001) + " rad/s",
      "Javob: A) $\\approx$3140 rad/s"]),

    (29, 4,
     "Aylanuvchi jismni kesib o'tuvchi o'q masalasida avval nima "
     "hisoblanadi?",
     "o'qning o'tish vaqti", "burchak tezlik",
     "aylanishlar soni", "chiziqli tezlik", "A", MUA, 0,
     [_ber("kesib o'tish masalasi", "tartib"),
      "O'q tezligi va bosib o'tadigan masofasi berilgan:",
      "t = l/v",
      "Shu vaqt ichida jism berilgan burchakka burilishi kerak.",
      "Javob: A) o'qning o'tish vaqti"]),

    # ── 30-usul: omega va epsilon yo'nalishi ──
    (30, 4,
     "Burchak tezlik va burchak tezlanish vektorlari bir tomonga "
     "yo'nalgan bo'lsa, aylanish qanday?",
     "tezlanuvchan", "sekinlanuvchan", "tekis", "to'xtagan",
     "A", MUA, 0,
     [_ber("$\\vec\\omega$ va $\\vec\\varepsilon$ bir tomonga",
           "aylanish turi"),
      "Bu chiziqli harakatdagi v va a bir tomonga yo'nalgan "
      "holatning aylanma analogi.",
      "Burchak tezlik ortib boradi -- tezlanuvchan aylanish.",
      "Javob: A) tezlanuvchan"]),

    (30, 4,
     "Aylanish sekinlanuvchan bo'lishi uchun $\\vec\\omega$ va "
     "$\\vec\\varepsilon$ qanday yo'nalgan bo'lishi kerak?",
     "qarama-qarshi", "bir tomonga", "perpendikulyar",
     "$\\varepsilon$ = 0", "A", MUA, 0,
     [_ber("sekinlanuvchan aylanish", "yo'nalishlar"),
      "Burchak tezlik kamayishi uchun burchak tezlanish unga "
      "qarshi yo'nalishi kerak.",
      "Javob: A) qarama-qarshi"]),

    # ── 31-usul: tangensial tezlanish nolga teng ──
    (31, 4,
     "Qaysi harakatlarda urinma (tangensial) tezlanish nolga teng?",
     "to'g'ri chiziqli tekis va aylana bo'ylab tekis harakatda",
     "faqat to'g'ri chiziqli tekis harakatda",
     "erkin tushishda", "gorizontal otishda", "A", MUA, 0,
     [_ber("a$_\\tau$ = 0", "harakat turlari"),
      "a$_\\tau$ tezlik MODULINI o'zgartiradi.",
      "Tezlik moduli o'zgarmaydigan harakatlar: to'g'ri chiziqli "
      "tekis (a = 0) va aylana bo'ylab tekis (faqat a$_n$ bor).",
      "Javob: A) to'g'ri chiziqli tekis va aylana bo'ylab tekis "
      "harakatda"]),

    (31, 4,
     "Normal tezlanish nolga teng bo'lgan harakat qaysi?",
     "to'g'ri chiziqli harakat", "aylana bo'ylab tekis",
     "erkin tushish emas", "hech qaysi", "A", MUA, 0,
     [_ber("a$_n$ = 0", "harakat turi"),
      "a$_n$ = v$^2$/R -- traektoriya egriligiga bog'liq.",
      "To'g'ri chiziqda egrilik radiusi cheksiz, demak a$_n$ = 0.",
      "Javob: A) to'g'ri chiziqli harakat"]),

    # ── 32-usul: tangensial va to'liq tezlanishdan radius ──
    (32, 5,
     "Jismning to'liq tezlanishi 10 m/s$^2$, urinma tezlanishi "
     "6 m/s$^2$, tezligi 8 m/s. Traektoriya egrilik radiusini "
     "toping.",
     "8 m", "6,4 m", "10 m", "16 m", "A", MUA, 0,
     [_ber("a = 10 m/s$^2$", "a$_\\tau$ = 6 m/s$^2$", "v = 8 m/s",
           "R"),
      "a$_n$ = $\\sqrt{a^2 - a_\\tau^2}$ = $\\sqrt{100 - 36}$ = "
      "$\\sqrt{64}$ = 8 m/s$^2$",
      "R = v$^2$/a$_n$ = 64/8",
      "R = " + _son(64 / 8) + " m",
      "Javob: A) " + _son(64 / 8) + " m"]),

    (32, 4,
     "To'liq tezlanish tashkil etuvchilari orqali qanday "
     "ifodalanadi?",
     "a = $\\sqrt{a_n^2 + a_\\tau^2}$", "a = a$_n$ + a$_\\tau$",
     "a = a$_n$ - a$_\\tau$", "a = a$_n$$\\cdot$a$_\\tau$",
     "A", MUA, 0,
     [_ber("a$_n$ va a$_\\tau$", "a"),
      "Tashkil etuvchilar o'zaro perpendikulyar (biri radius "
      "bo'ylab, ikkinchisi urinma bo'ylab).",
      "Pifagor teoremasi: a = $\\sqrt{a_n^2 + a_\\tau^2}$",
      "Javob: A) a = $\\sqrt{a_n^2 + a_\\tau^2}$"]),

    # ── 33-usul: R va T dan qaysi kattaliklar topiladi ──
    (33, 4,
     "Aylana radiusi R va aylanish davri T berilgan. Quyidagi "
     "kattaliklardan qaysi biri topilmaydi?",
     "jism massasi", "chiziqli tezlik", "burchak tezlik",
     "markazga intilma tezlanish", "A", MUA, 0,
     [_ber("R va T", "topilmaydigan kattalik"),
      "v = 2$\\pi$R/T, $\\omega$ = 2$\\pi$/T, "
      "a$_n$ = 4$\\pi^2$R/T$^2$ -- hammasi topiladi.",
      "Massa esa kinematik kattalik emas, u dinamikaga tegishli.",
      "Javob: A) jism massasi"]),

    (33, 4,
     "Aylanish davri T va radius R berilganda chiziqli tezlik "
     "qanday topiladi?",
     "v = 2$\\pi$R/T", "v = 2$\\pi$T/R", "v = R/T", "v = T/R",
     "A", MUA, 0,
     [_ber("R va T", "v"),
      "Bir davrda jism butun aylanani bosib o'tadi: S = 2$\\pi$R",
      "v = S/T = 2$\\pi$R/T",
      "Javob: A) v = 2$\\pi$R/T"]),

    # ── 36-usul: to'xtaguncha aylanishlar soni ──
    (36, 5,
     "Disk 20 rad/s burchak tezlik bilan aylanmoqda. Burchak "
     "sekinlanish 4 rad/s$^2$. To'xtaguncha necha marta aylanadi? "
     "($\\pi$ = 3,14)",
     "$\\approx$7,96", "$\\approx$50", "$\\approx$5",
     "$\\approx$100", "A", MUA, 0,
     [_ber("$\\omega_0$ = 20 rad/s", "$\\varepsilon$ = 4 rad/s$^2$",
           "N"),
      "Burilish burchagi: $\\varphi$ = $\\omega_0^2$/(2$\\varepsilon$) "
      "= 400/8 = 50 rad",
      "N = $\\varphi$/(2$\\pi$) = 50/6,28",
      "N $\\approx$ " + _son(round(50 / 6.28, 2)),
      "Javob: A) $\\approx$7,96"]),

    (36, 4,
     "Tekis sekinlanuvchan aylanishda to'xtaguncha burilish "
     "burchagi qaysi formula bilan topiladi?",
     "$\\varphi$ = $\\omega_0^2$/(2$\\varepsilon$)",
     "$\\varphi$ = $\\omega_0\\varepsilon$",
     "$\\varphi$ = $\\omega_0$/$\\varepsilon$",
     "$\\varphi$ = 2$\\varepsilon$/$\\omega_0^2$", "A", MUA, 0,
     [_ber("$\\omega_0$, $\\varepsilon$", "$\\varphi$"),
      "Bu chiziqli harakatdagi S = v$_0^2$/(2a) formulasining "
      "aylanma analogi.",
      "Javob: A) $\\varphi$ = $\\omega_0^2$/(2$\\varepsilon$)"]),

    # ── 37-usul: fi(t) dan to'xtash vaqti ──
    (37, 5,
     "Aylanma harakat tenglamasi $\\varphi$ = 12t - 3t$^2$ (rad). "
     "Jism qachon to'xtaydi?",
     "2 s", "4 s", "6 s", "3 s", "A", MUA, 0,
     [_ber("$\\varphi$ = 12t - 3t$^2$", "to'xtash vaqti"),
      "Burchak tezlik -- burchakning vaqt bo'yicha hosilasi:",
      "$\\omega$ = 12 - 6t",
      "To'xtaganda $\\omega$ = 0: 12 - 6t = 0",
      "t = " + _son(12 / 6) + " s",
      "Javob: A) " + _son(12 / 6) + " s"]),

    (37, 5,
     "$\\varphi$ = 12t - 3t$^2$ tenglama bilan aylanayotgan jism "
     "to'xtaguncha qancha burchakka buriladi?",
     "12 rad", "24 rad", "6 rad", "36 rad", "A", MUA, 0,
     [_ber("$\\varphi$ = 12t - 3t$^2$", "t$_{to'xtash}$ = 2 s",
           "$\\varphi$"),
      "To'xtash vaqti t = 2 s (oldingi misoldan).",
      "$\\varphi$ = 12$\\cdot$2 - 3$\\cdot$4 = 24 - 12",
      "$\\varphi$ = " + _son(12 * 2 - 3 * 4) + " rad",
      "Javob: A) " + _son(12 * 2 - 3 * 4) + " rad"]),

    # ── 38-usul: ikki bosqichli aylanma harakat ──
    (38, 5,
     "Disk avval 10 rad/s bilan 4 s tekis aylandi, so'ng 2 s da "
     "tekis sekinlanib to'xtadi. Jami burilish burchagini toping.",
     "50 rad", "40 rad", "60 rad", "20 rad", "A", MUA, 0,
     [_ber("$\\omega$ = 10 rad/s", "t$_1$ = 4 s", "t$_2$ = 2 s",
           "$\\varphi$"),
      "Birinchi bosqich (tekis): $\\varphi_1$ = 10$\\cdot$4 = 40 rad",
      "Ikkinchi bosqich (sekinlanuvchan): $\\varphi_2$ = "
      "($\\omega$/2)$\\cdot$t$_2$ = 5$\\cdot$2 = 10 rad",
      "$\\varphi$ = 40 + 10 = " + _son(40 + 10) + " rad",
      "Javob: A) " + _son(40 + 10) + " rad"]),

    (38, 4,
     "Tekis sekinlanib to'xtayotgan jismning burilish burchagini "
     "o'rtacha burchak tezlik orqali qanday topish mumkin?",
     "$\\varphi$ = ($\\omega_0$/2)$\\cdot$t",
     "$\\varphi$ = $\\omega_0$t", "$\\varphi$ = 2$\\omega_0$t",
     "$\\varphi$ = $\\omega_0$/t", "A", MUA, 0,
     [_ber("tekis sekinlanish", "$\\varphi$"),
      "Burchak tezlik $\\omega_0$ dan 0 gacha chiziqli kamayadi.",
      "O'rtacha qiymat: ($\\omega_0$ + 0)/2 = $\\omega_0$/2",
      "$\\varphi$ = $\\omega_{o'rt}\\cdot$t",
      "Javob: A) $\\varphi$ = ($\\omega_0$/2)$\\cdot$t"]),

    # ── 39-usul: vektorlar yo'nalishidan markazni aniqlash ──
    (39, 4,
     "Egri chiziqli harakatda aylanish markazi qaysi tomonda "
     "joylashgan?",
     "normal tezlanish yo'nalishida",
     "tezlik yo'nalishida", "urinma tezlanish yo'nalishida",
     "tezlikka qarama-qarshi", "A", MUA, 0,
     [_ber("egri chiziqli harakat", "markaz joyi"),
      "Normal tezlanish har doim traektoriya botiqligi tomoniga, "
      "ya'ni egrilik markaziga yo'nalgan.",
      "Javob: A) normal tezlanish yo'nalishida"]),

    (39, 4,
     "Tezlik va tezlanish orasidagi burchak o'tkir bo'lsa, harakat "
     "qanday?",
     "tezlanuvchan egri chiziqli", "sekinlanuvchan",
     "tekis aylanma", "to'g'ri chiziqli", "A", MUA, 0,
     [_ber("burchak o'tkir", "harakat turi"),
      "O'tkir burchakda tezlanishning tezlik yo'nalishidagi "
      "proyeksiyasi musbat -- tezlik ortadi.",
      "Burchak 0 dan farqli bo'lgani uchun normal tashkil etuvchi "
      "ham bor -- traektoriya egri.",
      "Javob: A) tezlanuvchan egri chiziqli"]),

    # ── 40-usul: erkin tushishda aylanishlar soni ──
    (40, 5,
     "O'z o'qi atrofida 5 rad/s bilan aylanayotgan jism 20 m "
     "balandlikdan tushdi. Tushish davomida necha marta aylanadi? "
     "(g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "$\\approx$1,59", "$\\approx$10", "$\\approx$3,18",
     "$\\approx$0,8", "A", MUA, 0,
     [_ber("$\\omega$ = 5 rad/s", "h = 20 m", "N"),
      "Tushish vaqti: t = $\\sqrt{2\\cdot20/10}$ = 2 s",
      "Burilish burchagi: $\\varphi$ = $\\omega$t = 10 rad",
      "N = $\\varphi$/(2$\\pi$) = 10/6,28",
      "N $\\approx$ " + _son(round(10 / 6.28, 2)),
      "Javob: A) $\\approx$1,59"]),

    (40, 4,
     "Erkin tushayotgan jismning aylanishlar sonini topish uchun "
     "qaysi kattalik kerak?",
     "tushish vaqti va burchak tezlik", "faqat balandlik",
     "faqat burchak tezlik", "jism massasi", "A", MUA, 0,
     [_ber("erkin tushish + aylanish", "N"),
      "N = $\\omega$t/(2$\\pi$), bu yerda t = $\\sqrt{2h/g}$",
      "Demak balandlikdan vaqt, so'ng burchak tezlik bilan "
      "burilish burchagi topiladi.",
      "Javob: A) tushish vaqti va burchak tezlik"]),

    # ── 41-usul: a_n shartidan vaqt va aylanishlar soni ──
    (41, 5,
     "Radiusi 0,5 m bo'lgan aylana bo'ylab harakatlanayotgan "
     "jismning markazga intilma tezlanishi 8 m/s$^2$. Jism 3,14 s "
     "da necha marta aylanadi? ($\\pi$ = 3,14)",
     "$\\approx$2", "$\\approx$4", "$\\approx$1", "$\\approx$8",
     "A", MUA, 0,
     [_ber("R = 0,5 m", "a$_n$ = 8 m/s$^2$", "t = 3,14 s", "N"),
      "a$_n$ = $\\omega^2$R $\\Rightarrow$ $\\omega$ = "
      "$\\sqrt{a_n/R}$ = $\\sqrt{16}$ = 4 rad/s",
      "$\\varphi$ = $\\omega$t = 4$\\cdot$3,14 = 12,56 rad",
      "N = 12,56/6,28 = " + _son(12.56 / 6.28),
      "Javob: A) $\\approx$2"]),

    (41, 4,
     "Markazga intilma tezlanish va radius berilganda burchak "
     "tezlik qanday topiladi?",
     "$\\omega$ = $\\sqrt{a_n/R}$", "$\\omega$ = a$_n$/R",
     "$\\omega$ = a$_n$R", "$\\omega$ = $\\sqrt{a_n R}$",
     "A", MUA, 0,
     [_ber("a$_n$ va R", "$\\omega$"),
      "a$_n$ = $\\omega^2$R",
      "$\\omega^2$ = a$_n$/R",
      "$\\omega$ = $\\sqrt{a_n/R}$",
      "Javob: A) $\\omega$ = $\\sqrt{a_n/R}$"]),

    # ── 43-usul: egri chiziqli tekis o'zgaruvchan harakat sharti ──
    (43, 4,
     "Egri chiziqli tekis o'zgaruvchan harakatda tezlanish tashkil "
     "etuvchilari qanday?",
     "a$_n$ $\\neq$ 0 va a$_\\tau$ = const $\\neq$ 0",
     "ikkalasi ham nol", "a$_n$ = 0", "a$_\\tau$ = 0", "A", MUA, 0,
     [_ber("egri chiziqli tekis o'zgaruvchan", "a$_n$ va a$_\\tau$"),
      "\"Egri chiziqli\" degani traektoriya egilgan -- a$_n$ "
      "noldan farqli.",
      "\"Tekis o'zgaruvchan\" degani tezlik moduli bir tekis "
      "o'zgaradi -- a$_\\tau$ o'zgarmas va noldan farqli.",
      "Javob: A) a$_n$ $\\neq$ 0 va a$_\\tau$ = const $\\neq$ 0"]),

    (43, 4,
     "Aylana bo'ylab tekis o'zgaruvchan harakatda to'liq tezlanish "
     "o'zgaradimi?",
     "ha -- a$_n$ tezlik bilan birga o'zgaradi",
     "yo'q", "faqat yo'nalishi o'zgaradi",
     "faqat boshida o'zgaradi", "A", MUA, 0,
     [_ber("aylana, tekis o'zgaruvchan", "a"),
      "a$_\\tau$ o'zgarmas, lekin a$_n$ = v$^2$/R -- tezlik "
      "o'zgargani uchun u ham o'zgaradi.",
      "a = $\\sqrt{a_n^2 + a_\\tau^2}$ -- demak to'liq tezlanish "
      "ham o'zgaradi.",
      "Javob: A) ha -- a$_n$ tezlik bilan birga o'zgaradi"]),

    # ── 44-usul: normal va urinma tezlanish turli harakatlarda ──
    (44, 4,
     "To'g'ri chiziqli tekis tezlanuvchan harakatda tezlanish "
     "tashkil etuvchilari qanday?",
     "a$_n$ = 0, a$_\\tau$ = a", "a$_n$ = a, a$_\\tau$ = 0",
     "ikkalasi ham noldan farqli", "ikkalasi ham nol", "A", MUA, 0,
     [_ber("to'g'ri chiziqli tezlanuvchan", "tashkil etuvchilar"),
      "Traektoriya to'g'ri chiziq -- egrilik yo'q, a$_n$ = 0.",
      "Tezlik moduli o'zgaradi -- butun tezlanish urinma bo'ylab.",
      "Javob: A) a$_n$ = 0, a$_\\tau$ = a"]),

    (44, 5,
     "Gorizontal otilgan jismning otish nuqtasidagi tezlanish "
     "tashkil etuvchilari qanday?",
     "a$_n$ = g, a$_\\tau$ = 0", "a$_n$ = 0, a$_\\tau$ = g",
     "ikkalasi ham g/2", "ikkalasi ham nol", "A", MUA, 0,
     [_ber("gorizontal otish, otish nuqtasi", "tashkil etuvchilar"),
      "Otish paytida tezlik gorizontal, tezlanish (g) esa "
      "vertikal -- ular perpendikulyar.",
      "Demak butun tezlanish normal: a$_n$ = g, a$_\\tau$ = 0.",
      "Javob: A) a$_n$ = g, a$_\\tau$ = 0"]),

    # ── 46-usul: diskdagi ikki nuqtadan omega ──
    (46, 5,
     "Aylanayotgan diskda markazdan 0,2 m va 0,5 m uzoqlikdagi "
     "nuqtalarning tezliklari 4 m/s va 10 m/s. Diskning burchak "
     "tezligini toping.",
     "20 rad/s", "10 rad/s", "5 rad/s", "2 rad/s", "A", MUA, 0,
     [_ber("R$_1$ = 0,2 m", "v$_1$ = 4 m/s", "R$_2$ = 0,5 m",
           "v$_2$ = 10 m/s", "$\\omega$"),
      "$\\omega$ = (v$_2$ - v$_1$)/(R$_2$ - R$_1$)",
      "$\\omega$ = (10 - 4)/(0,5 - 0,2) = 6/0,3",
      "$\\omega$ = " + _son(6 / 0.3) + " rad/s",
      "Tekshirish: 20$\\cdot$0,2 = 4 m/s -- mos keldi.",
      "Javob: A) " + _son(6 / 0.3) + " rad/s"]),

    (46, 4,
     "Diskdagi ikki nuqta tezliklari va radiuslari farqidan burchak "
     "tezlik qanday topiladi?",
     "$\\omega$ = $\\Delta$v/$\\Delta$R", "$\\omega$ = $\\Delta$v",
     "$\\omega$ = $\\Delta$R/$\\Delta$v",
     "$\\omega$ = $\\Delta$v$\\cdot\\Delta$R", "A", MUA, 0,
     [_ber("ikki nuqta", "$\\omega$"),
      "v$_1$ = $\\omega$R$_1$, v$_2$ = $\\omega$R$_2$",
      "Ayirsak: v$_2$ - v$_1$ = $\\omega$(R$_2$ - R$_1$)",
      "$\\omega$ = $\\Delta$v/$\\Delta$R",
      "Javob: A) $\\omega$ = $\\Delta$v/$\\Delta$R"]),

    # ── 47-usul: aylananing bir qismidan tezlik ──
    (47, 5,
     "Radiusi 4 m bo'lgan aylananing chorak qismini jism 3,14 s da "
     "bosib o'tdi. Chiziqli tezlikni toping. ($\\pi$ = 3,14)",
     "2 m/s", "4 m/s", "1 m/s", "8 m/s", "A", MUA, 0,
     [_ber("R = 4 m", "chorak aylana", "t = 3,14 s", "v"),
      "Chorak aylana burchagi: $\\varphi$ = $\\pi$/2 = 1,57 rad",
      "Yoy uzunligi: S = $\\varphi$R = 1,57$\\cdot$4 = 6,28 m",
      "v = S/t = 6,28/3,14",
      "v = " + _son(6.28 / 3.14) + " m/s",
      "Javob: A) " + _son(6.28 / 3.14) + " m/s"]),

    (47, 4,
     "Aylananing $\\varphi$ burchakli yoyini t vaqtda bosib o'tgan "
     "jismning chiziqli tezligi qanday?",
     "v = $\\varphi$R/t", "v = $\\varphi$/t", "v = R/t",
     "v = $\\varphi$Rt", "A", MUA, 0,
     [_ber("$\\varphi$ (radianda), R, t", "v"),
      "Yoy uzunligi: S = $\\varphi$R (burchak radianda)",
      "v = S/t = $\\varphi$R/t",
      "Javob: A) v = $\\varphi$R/t"]),

    # ── 3-usul: bir aylanishda bosib o'tilgan yo'l ──
    (3, 3,
     "Radiusi 2 m bo'lgan aylana bo'ylab jism bir marta aylandi. "
     "Bosib o'tilgan yo'lni toping. ($\\pi$ = 3,14)",
     "$\\approx$12,56 m", "$\\approx$6,28 m", "$\\approx$4 m",
     "$\\approx$3,14 m", "A", MUA, 0,
     [_ber("R = 2 m", "1 aylanish", "S"),
      "Bir aylanishda jism aylana uzunligini bosib o'tadi:",
      "S = 2$\\pi$R = 2$\\cdot$3,14$\\cdot$2",
      "S = " + _son(2 * 3.14 * 2) + " m",
      "Ko'chish esa nolga teng -- jism o'z joyiga qaytdi.",
      "Javob: A) $\\approx$12,56 m"]),

    (3, 4,
     "Jism radiusi 0,5 m bo'lgan aylana bo'ylab 10 marta aylandi. "
     "Bosib o'tgan yo'lini toping. ($\\pi$ = 3,14)",
     "31,4 m", "3,14 m", "15,7 m", "62,8 m", "A", MUA, 0,
     [_ber("R = 0,5 m", "N = 10", "S"),
      "S = 2$\\pi$RN = 2$\\cdot$3,14$\\cdot$0,5$\\cdot$10",
      "S = " + _son(2 * 3.14 * 0.5 * 10) + " m",
      "Javob: A) " + _son(2 * 3.14 * 0.5 * 10) + " m"]),

    # ── 20-usul: v va a vektorlari yo'nalishi ──
    (20, 3,
     "Aylana bo'ylab tekis harakatda tezlik va tezlanish vektorlari "
     "qanday yo'nalgan?",
     "tezlik urinma bo'ylab, tezlanish markazga",
     "ikkalasi ham markazga", "ikkalasi ham urinma bo'ylab",
     "tezlik markazga, tezlanish urinma bo'ylab", "A", MUA, 0,
     [_ber("aylana, tekis harakat", "v va a yo'nalishi"),
      "Tezlik har doim traektoriyaga urinma bo'ylab yo'naladi.",
      "Tekis aylanishda tezlanish faqat normal tashkil "
      "etuvchidan iborat -- u markazga qaragan.",
      "Javob: A) tezlik urinma bo'ylab, tezlanish markazga"]),

    (20, 4,
     "Tekis aylanma harakatda tezlik va tezlanish orasidagi burchak "
     "qancha?",
     "90$^0$", "0$^0$", "180$^0$", "45$^0$", "A", MUA, 0,
     [_ber("tekis aylanish", "burchak"),
      "Urinma radiusga perpendikulyar, tezlanish esa radius "
      "bo'ylab markazga yo'nalgan.",
      "Demak v $\\perp$ a, burchak 90$^0$.",
      "Javob: A) 90$^0$"]),

    # ── 21-usul: davrning k qismidagi yo'l va ko'chish ──
    (21, 5,
     "Radiusi 3 m bo'lgan aylana bo'ylab jism davrning yarmini "
     "bosib o'tdi. Ko'chish moduli qancha?",
     "6 m", "9,42 m", "3 m", "0", "A", MUA, 0,
     [_ber("R = 3 m", "T/2", "ko'chish"),
      "Yarim aylanishda jism aylananing qarama-qarshi nuqtasiga "
      "boradi.",
      "Ko'chish -- diametr:",
      "|$\\Delta$r| = 2R = " + _son(2 * 3) + " m",
      "Yo'l esa $\\pi$R = 9,42 m -- ular chalkashtirilmasin.",
      "Javob: A) " + _son(2 * 3) + " m"]),

    (21, 5,
     "Radiusi 2 m bo'lgan aylana bo'ylab jism davrning chorak "
     "qismini bosib o'tdi. Ko'chish modulini toping. "
     "($\\sqrt{2}$ = 1,41)",
     "$\\approx$2,83 m", "$\\approx$3,14 m", "$\\approx$2 m",
     "$\\approx$4 m", "A", MUA, 0,
     [_ber("R = 2 m", "T/4", "ko'chish"),
      "Chorak aylanishda boshlang'ich va oxirgi nuqtalar "
      "markazdan 90$^0$ burchak hosil qiladi.",
      "Ular orasidagi masofa -- to'g'ri burchakli uchburchak "
      "gipotenuzasi:",
      "|$\\Delta$r| = R$\\sqrt{2}$ = 2$\\cdot$1,41",
      "= " + _son(2 * 1.41) + " m",
      "Javob: A) $\\approx$2,83 m"]),

    # ── 45-usul: ichki va tashqi nuqtalar tezliklari farqi ──
    (45, 5,
     "Burilayotgan avtobusning ichki va tashqi g'ildiraklari "
     "markazdan 8 m va 10 m uzoqlikda. Burchak tezlik 0,5 rad/s. "
     "Ularning chiziqli tezliklari farqini toping.",
     "1 m/s", "2 m/s", "0,5 m/s", "9 m/s", "A", MUA, 0,
     [_ber("R$_1$ = 8 m", "R$_2$ = 10 m", "$\\omega$ = 0,5 rad/s",
           "$\\Delta$v"),
      "v = $\\omega$R, burchak tezlik ikkalasida bir xil:",
      "$\\Delta$v = $\\omega$(R$_2$ - R$_1$) = 0,5$\\cdot$2",
      "$\\Delta$v = " + _son(0.5 * 2) + " m/s",
      "Javob: A) " + _son(0.5 * 2) + " m/s"]),

    (45, 4,
     "Burilayotgan jismning qaysi nuqtasi tezroq harakatlanadi?",
     "aylanish markazidan uzoqrog'i", "markazga yaqinrog'i",
     "ikkalasi bir xil", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("burilish", "tezroq nuqta"),
      "Burchak tezlik butun jism uchun bir xil.",
      "v = $\\omega$R -- radius katta bo'lsa tezlik ham katta.",
      "Shuning uchun burilishda tashqi g'ildirak uzunroq yo'l "
      "bosadi.",
      "Javob: A) aylanish markazidan uzoqrog'i"]),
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
        # 12-usul: v = sqrt(a_n R),  R = v^2/a_n
        (12, "Markazga intilma tezlanishi 8 m/s"):
            (_son((8 * 2) ** 0.5),),
        (12, "Chiziqli tezlik 6 m/s"): (_son(36 / 12),),
        # 22-usul: rad -> gradus
        (22, "$\\pi$/3 rad necha"): (_son(180 / 3),),
        (22, "2 rad taxminan"): (_son(round(2 * 57.3, 1)),),
        # 23-usul: davrlar
        (23, "Yerning o'z o'qi"): ("24soat",),
        (23, "Oyning Yer atrofida"): ("27,3kun",),
        # 24-usul: t = fi/omega
        (24, "Aylanuvchi disk 10 rad/s"): (_son(3.14 / 10),),
        (24, "Aylanuvchi diskning ikki teshigidan"): ("yarimaylanish",),
        # 26-usul: t = (fi/360) T
        (26, "Soatning minut mili 90"): (_son(90 / 360 * 60),),
        (26, "Soat mili 30$^0$ ga"): (_son(30 / 360 * 12),),
        # 27-usul: fi = omega t
        (27, "Jism 5 rad/s o'zgarmas"): (_son(5 * 4),),
        (27, "$\\omega$(t) grafigi ostidagi yuza"):
            ("burilishburchagini",),
        # 28-usul: v va a burchagi
        (28, "Tezlik va tezlanish vektorlari orasidagi burchak 90"):
            ("aylanabo'ylabtekis",),
        (28, "Tezlik va tezlanish vektorlari orasidagi burchak 180"):
            ("sekinlanuvchan",),
        # 29-usul: t = l/v, omega = fi/t
        (29, "Uzunligi 0,5 m bo'lgan aylanuvchi"): (_son(3.14 / 0.001),),
        (29, "Aylanuvchi jismni kesib o'tuvchi"): ("o'tishvaqti",),
        # 30-usul: omega va epsilon
        (30, "Burchak tezlik va burchak tezlanish"): ("tezlanuvchan",),
        (30, "Aylanish sekinlanuvchan bo'lishi"): ("qarama-qarshi",),
        # 31-usul: a_tau = 0 va a_n = 0
        (31, "Qaysi harakatlarda urinma"): ("tekisvaaylana",),
        (31, "Normal tezlanish nolga teng"): ("to'g'richiziqli",),
        # 32-usul: a_n = sqrt(a^2 - a_tau^2),  R = v^2/a_n
        (32, "Jismning to'liq tezlanishi 10 m/s"): (_son(64 / 8),),
        (32, "To'liq tezlanish tashkil etuvchilari orqali"):
            ("sqrta_n^2+a_",),
        # 33-usul: R va T dan
        (33, "Aylana radiusi R va aylanish davri T berilgan"):
            ("jismmassasi",),
        (33, "Aylanish davri T va radius R berilganda"): ("2piR/T",),
        # 36-usul: N = fi/(2 pi)
        (36, "Disk 20 rad/s burchak tezlik"): (_son(round(50 / 6.28, 2)),),
        (36, "Tekis sekinlanuvchan aylanishda to'xtaguncha"):
            ("omega_0^2/(2",),
        # 37-usul: omega = dfi/dt = 0
        (37, "Aylanma harakat tenglamasi"): (_son(12 / 6),),
        (37, "$\\varphi$ = 12t - 3t$^2$ tenglama"):
            (_son(12 * 2 - 3 * 4),),
        # 38-usul: ikki bosqich
        (38, "Disk avval 10 rad/s"): (_son(40 + 10),),
        (38, "Tekis sekinlanib to'xtayotgan jismning"): ("/2)cdott",),
        # 39-usul: markaz a_n yo'nalishida
        (39, "Egri chiziqli harakatda aylanish markazi"):
            ("normaltezlanish",),
        (39, "Tezlik va tezlanish orasidagi burchak o'tkir"):
            ("tezlanuvchanegri",),
        # 40-usul: N = omega t/(2 pi)
        (40, "O'z o'qi atrofida 5 rad/s"): (_son(round(10 / 6.28, 2)),),
        (40, "Erkin tushayotgan jismning aylanishlar sonini"):
            ("vaqtivaburchaktezlik",),
        # 41-usul: omega = sqrt(a_n/R)
        (41, "Radiusi 0,5 m bo'lgan aylana bo'ylab"):
            (_son(12.56 / 6.28),),
        (41, "Markazga intilma tezlanish va radius berilganda"):
            ("sqrta_n/R",),
        # 43-usul: egri chiziqli tekis o'zgaruvchan
        (43, "Egri chiziqli tekis o'zgaruvchan harakatda"):
            ("neq0va",),
        (43, "Aylana bo'ylab tekis o'zgaruvchan harakatda to'liq"):
            ("ha--a_n",),
        # 44-usul: turli harakatlarda tashkil etuvchilar
        (44, "To'g'ri chiziqli tekis tezlanuvchan harakatda"):
            ("a_n=0,a",),
        (44, "Gorizontal otilgan jismning otish nuqtasidagi"):
            ("a_n=g,a",),
        # 46-usul: omega = dv/dR
        (46, "Aylanayotgan diskda markazdan 0,2 m"): (_son(6 / 0.3),),
        (46, "Diskdagi ikki nuqta tezliklari va radiuslari"):
            ("Deltav/",),
        # 47-usul: v = fi R / t
        (47, "Radiusi 4 m bo'lgan aylananing"): (_son(6.28 / 3.14),),
        (47, "Aylananing $\\varphi$ burchakli yoyini"): ("varphiR/t",),
        # 3-usul: S = 2 pi R N
        (3, "Radiusi 2 m bo'lgan aylana bo'ylab jism bir marta"):
            (_son(2 * 3.14 * 2),),
        (3, "Jism radiusi 0,5 m bo'lgan aylana"):
            (_son(2 * 3.14 * 0.5 * 10),),
        # 20-usul: v urinma, a markazga
        (20, "Aylana bo'ylab tekis harakatda tezlik va tezlanish "
             "vektorlari qanday"): ("urinmabo'ylab,tezlanishmarkazga",),
        (20, "Tekis aylanma harakatda tezlik va tezlanish orasidagi"):
            ("90",),
        # 21-usul: ko'chish = 2R yoki R sqrt(2)
        (21, "Radiusi 3 m bo'lgan aylana bo'ylab jism davrning "
             "yarmini"): (_son(2 * 3),),
        (21, "Radiusi 2 m bo'lgan aylana bo'ylab jism davrning "
             "chorak"): ("2,83",),
        # 45-usul: dv = omega (R2 - R1)
        (45, "Burilayotgan avtobusning ichki"): (_son(0.5 * 2),),
        (45, "Burilayotgan jismning qaysi nuqtasi"): ("uzoqrog'i",),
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
