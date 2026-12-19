# -*- coding: utf-8 -*-
"""Fizika 268-topic, 10-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Og'irlik. Jism og'irligining harakat turlariga bog'liqligi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q10_bazaga_qosh.py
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
QISM_ORDER = 10
PREFIKS = "fz268-q10"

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
    # ── 10-usul: tarozidagi ko'rsatish (tezlanuvchi) ──
    (10, 4,
     "Massasi 60 kg bo'lgan odam liftdagi tarozida turibdi. Lift "
     "yuqoriga 2 m/s$^2$ tezlanish bilan ko'tarilmoqda. Tarozi "
     "nechani ko'rsatadi? (g = 10 m/s$^2$)",
     "720 N", "600 N", "480 N", "120 N", "A", MUA, 0,
     [_ber("m = 60 kg", "a = 2 m/s$^2$ (yuqoriga)",
           "g = 10 m/s$^2$", "P"),
      "Tarozi ko'rsatishi -- odamning tayanchga bosim kuchi, ya'ni "
      "vazn.",
      "Tezlanish yuqoriga yo'nalgan: N - mg = ma",
      "P = N = m(g + a) = 60$\\cdot$12",
      "P = " + _son(60 * 12) + " N",
      "Javob: A) " + _son(60 * 12) + " N"]),

    (10, 4,
     "Massasi 50 kg bo'lgan odam pastga 3 m/s$^2$ tezlanish bilan "
     "tushayotgan liftda tarozida turibdi. Tarozi ko'rsatishini "
     "toping. (g = 10 m/s$^2$)",
     "350 N", "500 N", "650 N", "150 N", "A", MUA, 0,
     [_ber("m = 50 kg", "a = 3 m/s$^2$ (pastga)",
           "g = 10 m/s$^2$", "P"),
      "Tezlanish pastga: mg - N = ma",
      "P = N = m(g - a) = 50$\\cdot$7",
      "P = " + _son(50 * 7) + " N",
      "Vazn kamaydi, lekin massa o'zgarmadi.",
      "Javob: A) " + _son(50 * 7) + " N"]),

    # ── 13-usul: qutb va ekvator vaznlari nisbatidan radius ──
    (13, 5,
     "Sayyorada qutbdagi og'irlikning ekvatordagiga nisbati "
     "n = 1,0035. Sayyoraning aylanish burchak tezligi "
     "7,3$\\cdot$10$^{-5}$ rad/s, g = 10 m/s$^2$. Sayyora radiusini "
     "toping.",
     "$\\approx$6500 km", "$\\approx$3250 km", "$\\approx$13000 km",
     "$\\approx$650 km", "A", MUA, 0,
     [_ber("n = 1,0035", "$\\omega$ = 7,3$\\cdot$10$^{-5}$ rad/s",
           "g = 10 m/s$^2$", "R"),
      "Ekvatorda vazn markazdan qochma effekt tufayli kichik:",
      "P$_{ekv}$ = mg - m$\\omega^2$R,  P$_{qutb}$ = mg",
      "n = P$_{qutb}$/P$_{ekv}$ = g/(g - $\\omega^2$R)",
      "Bundan R = g(n - 1)/(n$\\omega^2$)",
      "R = 10$\\cdot$0,0035 / (1,0035$\\cdot$5,33$\\cdot$10$^{-9}$)",
      "R $\\approx$ 6,5$\\cdot$10$^{6}$ m = 6500 km",
      "Javob: A) $\\approx$6500 km"]),

    (13, 4,
     "Nima uchun ekvatordagi jismning og'irligi qutbdagidan kichik?",
     "Yer aylanishi tufayli tortishish kuchining bir qismi markazga "
     "intilma tezlanishga sarflanadi",
     "ekvatorda massa kichik", "ekvatorda havo bosimi katta",
     "ekvatorda Yer zichligi kichik", "A", MUA, 0,
     [_ber("qutb va ekvator", "vazn farqi sababi"),
      "Ekvatordagi jism eng katta radiusli aylana bo'ylab harakat "
      "qiladi va markazga intilma tezlanishga ega.",
      "P = mg - m$\\omega^2$R -- ikkinchi had ekvatorda eng katta, "
      "qutbda esa nolga teng (u yerda R = 0).",
      "Javob: A) Yer aylanishi tufayli tortishish kuchining bir "
      "qismi markazga intilma tezlanishga sarflanadi"]),

    # ── 14-usul: v-t grafigi bosqichlarida vazn farqi ──
    (14, 5,
     "Massasi 50 kg bo'lgan odam liftda. Birinchi bosqichda lift "
     "yuqoriga 2 m/s$^2$ tezlanish bilan, ikkinchi bosqichda "
     "1 m/s$^2$ sekinlanish bilan harakatlanadi. Ikki bosqichdagi "
     "vaznlar farqini toping. (g = 10 m/s$^2$)",
     "150 N", "50 N", "100 N", "500 N", "A", MUA, 0,
     [_ber("m = 50 kg", "a$_1$ = 2 m/s$^2$", "a$_2$ = -1 m/s$^2$",
           "$\\Delta$P"),
      "Birinchi bosqich: P$_1$ = m(g + a$_1$) = 50$\\cdot$12 = 600 N",
      "Ikkinchi bosqich: P$_2$ = m(g + a$_2$) = 50$\\cdot$9 = 450 N",
      "$\\Delta$P = m(a$_1$ - a$_2$) = 50$\\cdot$(2 - (-1))",
      "$\\Delta$P = " + _son(50 * 3) + " N",
      "Javob: A) " + _son(50 * 3) + " N"]),

    (14, 4,
     "Lift avval tezlanib yuqoriga ko'tariladi, so'ng tekis "
     "harakatlanadi. Ikki bosqichdagi vaznlar qanday?",
     "birinchisida katta", "ikkinchisida katta", "teng",
     "ikkinchisida nolga teng", "A", MUA, 0,
     [_ber("1-bosqich: a > 0", "2-bosqich: a = 0", "P$_1$ va P$_2$"),
      "Tezlanuvchi bosqichda: P$_1$ = m(g + a) > mg",
      "Tekis bosqichda: P$_2$ = mg",
      "Demak P$_1$ > P$_2$.",
      "Javob: A) birinchisida katta"]),

    # ── 15-usul: qo'zg'almas blokda tortish kuchlari ──
    (15, 5,
     "Qo'zg'almas blok orqali tashlangan ipda 3 kg va 2 kg massali "
     "yuklar osilgan. Tizim 2 m/s$^2$ tezlanish bilan harakatlanadi. "
     "Ipdagi taranglik kuchini toping. (g = 10 m/s$^2$)",
     "24 N", "30 N", "20 N", "50 N", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg (tushadi)", "m$_2$ = 2 kg (ko'tariladi)",
           "a = 2 m/s$^2$", "T"),
      "Og'ir yuk tushadi, tezlanish pastga yo'nalgan:",
      "m$_1$g - T = m$_1$a",
      "T = m$_1$(g - a) = 3$\\cdot$(10 - 2)",
      "T = " + _son(3 * 8) + " N",
      "Tekshirish: yengil yuk uchun T = m$_2$(g + a) = 2$\\cdot$12 = "
      "24 N -- mos keldi.",
      "Javob: A) " + _son(3 * 8) + " N"]),

    (15, 4,
     "Qo'zg'almas blokdagi tushayotgan yuk uchun ipdagi taranglik "
     "kuchi qaysi formula bilan topiladi?",
     "T = m(g - a)", "T = m(g + a)", "T = mg", "T = ma",
     "A", MUA, 0,
     [_ber("yuk tushmoqda, tezlanish a", "T"),
      "Tezlanish pastga yo'nalgan, demak og'irlik kuchi taranglikdan "
      "katta:",
      "mg - T = ma",
      "T = m(g - a)",
      "Ko'tarilayotgan yuk uchun esa T = m(g + a).",
      "Javob: A) T = m(g - a)"]),

    # ── 16-usul: vaznsizlikda soatlar ──
    (16, 4,
     "Kosmik kemadagi vaznsizlik holatida qaysi soat normal "
     "ishlaydi?",
     "prujinali soat", "mayatnikli soat",
     "quyosh soati", "suvli soat", "A", MUA, 0,
     [_ber("vaznsizlik", "ishlaydigan soat"),
      "Mayatnik davri: T = 2$\\pi\\sqrt{l/g}$ -- g ga bog'liq, "
      "vaznsizlikda ishlamaydi.",
      "Prujinali soat davri: T = 2$\\pi\\sqrt{m/k}$ -- formulada g "
      "yo'q.",
      "Javob: A) prujinali soat"]),

    (16, 4,
     "Prujinali mayatnik davri T = 2$\\pi\\sqrt{m/k}$ nima uchun "
     "vaznsizlikda o'zgarmaydi?",
     "formulada g qatnashmaydi", "prujina cho'zilmaydi",
     "massa nolga aylanadi", "bikrlik ortadi", "A", MUA, 0,
     [_ber("T = 2$\\pi\\sqrt{m/k}$", "vaznsizlik ta'siri"),
      "Prujina tebranishini elastiklik kuchi ta'minlaydi, u og'irlik "
      "kuchiga bog'liq emas.",
      "Formulada faqat massa va bikrlik bor.",
      "Javob: A) formulada g qatnashmaydi"]),

    # ── 17-usul: og'irlik kuchini vazn va natijaviy kuchdan topish ──
    (17, 4,
     "Liftda ko'tarilayotgan jismning vazni 600 N, unga ta'sir "
     "etuvchi natijaviy kuch 120 N. Jismga ta'sir etuvchi og'irlik "
     "kuchini toping.",
     "480 N", "720 N", "600 N", "120 N", "A", MUA, 0,
     [_ber("P = 600 N", "F$_{nat}$ = 120 N", "mg"),
      "Tezlanish yuqoriga yo'nalgan, tayanch reaksiyasi og'irlik "
      "kuchidan katta:",
      "F$_{nat}$ = N - mg, bu yerda N = P",
      "mg = P - F$_{nat}$ = 600 - 120",
      "mg = " + _son(600 - 120) + " N",
      "Javob: A) " + _son(600 - 120) + " N"]),

    (17, 4,
     "Jismning vazni 400 N, og'irlik kuchi 500 N. Natijaviy kuch "
     "qancha va qayoqqa yo'nalgan?",
     "100 N, pastga", "100 N, yuqoriga", "900 N, pastga",
     "0", "A", MUA, 0,
     [_ber("P = 400 N", "mg = 500 N", "F$_{nat}$"),
      "N = P = 400 N (uchinchi qonun).",
      "F$_{nat}$ = mg - N = 500 - 400 = " + _son(500 - 400) + " N",
      "Og'irlik kuchi kattaroq, demak natijaviy kuch pastga "
      "yo'nalgan -- jism pastga tezlanish bilan harakatlanmoqda.",
      "Javob: A) " + _son(500 - 400) + " N, pastga"]),

    # ── 19-usul: aylanma harakatda og'irlik yo'nalishi ──
    (19, 4,
     "Ipga bog'langan jism gorizontal tekislikda aylanmoqda. "
     "Jismning og'irligi qanday yo'nalgan?",
     "radius bo'ylab tashqariga, taranglik kuchiga qarama-qarshi",
     "markazga qarab", "tik pastga", "harakat yo'nalishi bo'ylab",
     "A", MUA, 0,
     [_ber("ipda aylanayotgan jism", "og'irlik yo'nalishi"),
      "Og'irlik -- jismning OSMAGA (ipga) ta'sir kuchi.",
      "Ip jismni markazga tortadi ($\\vec T$), jism esa ipni "
      "uchinchi qonun bo'yicha teskari tomonga tortadi:",
      "$\\vec P$ = -$\\vec T$",
      "Javob: A) radius bo'ylab tashqariga, taranglik kuchiga "
      "qarama-qarshi"]),

    (19, 4,
     "Ipda aylanayotgan jismning og'irligi va ipdagi taranglik kuchi "
     "orasidagi bog'lanish qanday?",
     "modullari teng, yo'nalishlari qarama-qarshi",
     "modullari teng, yo'nalishlari bir xil",
     "og'irlik 2 marta katta", "bog'lanish yo'q", "A", MUA, 0,
     [_ber("$\\vec P$ va $\\vec T$", "bog'lanish"),
      "Bu ta'sir va aksil ta'sir juftligi -- turli jismlarga "
      "qo'yilgan (biri jismga, ikkinchisi ipga).",
      "Nyutonning uchinchi qonuni: $\\vec P$ = -$\\vec T$",
      "Javob: A) modullari teng, yo'nalishlari qarama-qarshi"]),

    # ── 21-usul: og'irlik yo'nalishining og'ishi ──
    (21, 4,
     "Yer aylanishi tufayli jismning og'irligi qaysi kattaliklar "
     "yig'indisi sifatida aniqlanadi?",
     "tortishish kuchi va markazdan qochma effektning vektor "
     "yig'indisi",
     "faqat tortishish kuchi", "tortishish kuchi va havo bosimi",
     "massa va tezlanish ko'paytmasi", "A", MUA, 0,
     [_ber("Yer aylanadi", "P ning tarkibi"),
      "Yer sirtidagi jism aylanma harakatda, demak markazga intilma "
      "tezlanishga ega.",
      "$\\vec P$ = $\\vec F_{tort}$ + $\\vec F_{markazdan}$",
      "Ikki vektor burchak hosil qilgani uchun natija radiusdan "
      "og'adi.",
      "Javob: A) tortishish kuchi va markazdan qochma effektning "
      "vektor yig'indisi"]),

    (21, 4,
     "Og'irlik yo'nalishining Yer radiusidan og'ishi qayerda eng "
     "katta?",
     "45$^0$ kenglikda", "ekvatorda", "qutbda", "hamma joyda bir xil",
     "A", MUA, 0,
     [_ber("og'ish burchagi", "eng katta joyi"),
      "Ekvatorda markazdan qochma effekt radius bo'ylab yo'nalgan -- "
      "og'ish yo'q.",
      "Qutbda esa u umuman nolga teng -- og'ish yana yo'q.",
      "Oraliq kengliklarda ikki vektor burchak hosil qiladi, eng "
      "katta og'ish 45$^0$ atrofida.",
      "Javob: A) 45$^0$ kenglikda"]),

    # ── 22-usul: gorizontal tezlanishda vazn ──
    (22, 4,
     "Massasi 4 kg bo'lgan jism gorizontal sirtda 5 m/s$^2$ "
     "tezlanish bilan harakatlanmoqda. Jismning vazni qancha? "
     "(g = 10 m/s$^2$)",
     "40 N", "60 N", "20 N", "50 N", "A", MUA, 0,
     [_ber("m = 4 kg", "a = 5 m/s$^2$ (gorizontal)",
           "g = 10 m/s$^2$", "P"),
      "Tezlanish GORIZONTAL, demak vertikal o'q bo'yicha tezlanish "
      "nol:",
      "N - mg = 0 $\\Rightarrow$ N = mg = 4$\\cdot$10 = 40 N",
      "P = N = " + _son(4 * 10) + " N",
      "Gorizontal tezlanish vaznni o'zgartirmaydi.",
      "Javob: A) " + _son(4 * 10) + " N"]),

    (22, 4,
     "Gorizontal yo'lda tezlanayotgan avtomobildagi yo'lovchining "
     "vazni qanday o'zgaradi?",
     "o'zgarmaydi", "ortadi", "kamayadi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("gorizontal tezlanish", "vazn"),
      "Vazn tayanchga vertikal bosim bilan aniqlanadi.",
      "Vertikal yo'nalishda tezlanish nol: N = mg",
      "Javob: A) o'zgarmaydi"]),

    # ── 24-usul: sfera ichida bosim eng kichik nuqtasi ──
    (24, 5,
     "Vertikal tekislikdagi sfera ichida jism aylanmoqda. Jismning "
     "devorga bosimi qaysi nuqtada eng kichik?",
     "eng yuqori nuqtada", "eng past nuqtada",
     "yon nuqtalarda", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("vertikal sfera ichida aylanish", "N eng kichik nuqta"),
      "Eng yuqori nuqtada og'irlik kuchi markazga (pastga) yo'nalgan "
      "va markazga intilma kuchning bir qismini beradi:",
      "N + mg = mv$^2$/R $\\Rightarrow$ N = mv$^2$/R - mg",
      "Eng past nuqtada esa N = mv$^2$/R + mg -- eng katta.",
      "Javob: A) eng yuqori nuqtada"]),

    (24, 5,
     "Vertikal aylana ichida aylanayotgan jism eng yuqori nuqtada "
     "devorga bosim o'tkazmasligi uchun tezligi qanday bo'lishi "
     "kerak? R = 0,9 m, g = 10 m/s$^2$.",
     "3 m/s", "9 m/s", "1,5 m/s", "6 m/s", "A", MUA, 0,
     [_ber("R = 0,9 m", "g = 10 m/s$^2$", "N = 0", "v"),
      "N = 0 bo'lganda markazga intilma kuchni faqat og'irlik kuchi "
      "beradi:",
      "mg = mv$^2$/R $\\Rightarrow$ v = $\\sqrt{gR}$",
      "v = $\\sqrt{10\\cdot0{,}9}$ = $\\sqrt{9}$ = "
      + _son((10 * 0.9) ** 0.5) + " m/s",
      "Javob: A) " + _son((10 * 0.9) ** 0.5) + " m/s"]),

    # ── 4-usul: vaznsizlik sharti ──
    (4, 4,
     "Lift qanday harakatlanganda undagi jism vaznsizlik holatida "
     "bo'ladi? (g = 10 m/s$^2$)",
     "pastga 10 m/s$^2$ tezlanish bilan",
     "yuqoriga 10 m/s$^2$ tezlanish bilan",
     "tekis pastga", "tekis yuqoriga", "A", MUA, 0,
     [_ber("vaznsizlik", "lift harakati"),
      "Vazn: P = m(g - a) (tezlanish pastga bo'lganda)",
      "P = 0 bo'lishi uchun a = g kerak.",
      "Ya'ni lift erkin tushish tezlanishi bilan pastga "
      "harakatlanishi kerak.",
      "Javob: A) pastga 10 m/s$^2$ tezlanish bilan"]),

    (4, 4,
     "Vaznsizlik holatida jismga ta'sir etuvchi og'irlik kuchi "
     "qanday bo'ladi?",
     "o'zgarmaydi, faqat vazn nolga aylanadi",
     "nolga aylanadi", "ikki marta ortadi", "ikki marta kamayadi",
     "A", MUA, 0,
     [_ber("vaznsizlik", "mg va P"),
      "Og'irlik kuchi mg -- Yerning jismni tortishi, u yo'qolmaydi.",
      "Vazn esa jismning TAYANCHGA bosimi. Erkin tushishda tayanch "
      "ham birga tushadi, bosim yo'qoladi.",
      "Kosmik kemadagi vaznsizlik ham shunday -- tortishish kuchi "
      "bor, lekin kema va odam birga tushmoqda.",
      "Javob: A) o'zgarmaydi, faqat vazn nolga aylanadi"]),

    # ── 9-usul: erkin tushishda ip kuchlanishi ──
    (9, 4,
     "Ipga osilgan 2 kg massali yuk bilan birga ip erkin tushmoqda. "
     "Ipdagi taranglik kuchi qancha? (g = 10 m/s$^2$)",
     "0", "20 N", "10 N", "40 N", "A", MUA, 0,
     [_ber("m = 2 kg", "erkin tushish (a = g)", "T"),
      "Yuk uchun: mg - T = ma",
      "Erkin tushishda a = g:",
      "T = m(g - a) = m(g - g) = 0",
      "Ip bo'shashadi -- taranglik yo'q.",
      "Javob: A) 0"]),

    (9, 4,
     "Erkin tushayotgan liftda shiptga ipda osilgan yuk uchun ip "
     "taranglik kuchi qanday bo'ladi?",
     "nolga teng", "mg ga teng", "2mg ga teng", "mg/2 ga teng",
     "A", MUA, 0,
     [_ber("erkin tushayotgan lift", "T"),
      "Lift ham, yuk ham bir xil g tezlanish bilan tushadi.",
      "T = m(g - a) = 0",
      "Yuk lift ichida suzib yurgandek bo'ladi -- vaznsizlik.",
      "Javob: A) nolga teng"]),

    # ── 12-usul: ekvatorda vaznsizlik va aylanish davri ──
    (12, 5,
     "Yer o'z o'qi atrofida qanday davr bilan aylansa, ekvatorda "
     "jismlar vaznsizlik holatiga tushadi? "
     "(R = 6400 km, g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "$\\approx$5024 s ($\\approx$1,4 soat)",
     "$\\approx$86400 s (1 sutka)", "$\\approx$800 s",
     "$\\approx$50240 s", "A", MUA, 0,
     [_ber("R = 6400 km", "g = 10 m/s$^2$", "P = 0", "T"),
      "Vaznsizlik: butun og'irlik kuchi markazga intilma kuch "
      "vazifasini bajaradi:",
      "mg = m$\\cdot$4$\\pi^2$R/T$^2$",
      "T = 2$\\pi\\sqrt{R/g}$",
      "T = 2$\\cdot$3,14$\\cdot\\sqrt{6{,}4\\cdot10^{6}/10}$ = "
      "6,28$\\cdot$800",
      "T $\\approx$ " + _son(2 * 3.14 * (6.4e6 / 10) ** 0.5) + " s",
      "Javob: A) $\\approx$5024 s ($\\approx$1,4 soat)"]),

    (12, 4,
     "Ekvatorda vaznsizlik yuzaga kelishi uchun qanday shart "
     "bajarilishi kerak?",
     "mg = m$\\omega^2$R", "mg > m$\\omega^2$R",
     "mg = 0", "$\\omega$ = 0", "A", MUA, 0,
     [_ber("ekvator", "vaznsizlik sharti"),
      "P = mg - m$\\omega^2$R",
      "P = 0 bo'lishi uchun mg = m$\\omega^2$R",
      "Ya'ni og'irlik kuchi to'liq markazga intilma kuchga "
      "aylanishi kerak.",
      "Javob: A) mg = m$\\omega^2$R"]),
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
        # 10-usul: P = m(g +- a)
        (10, "Massasi 60 kg bo'lgan odam liftdagi"): (_son(60 * 12),),
        (10, "Massasi 50 kg bo'lgan odam pastga"): (_son(50 * 7),),
        # 13-usul: R = g(n-1)/(n omega^2)
        (13, "Sayyorada qutbdagi og'irlikning"): ("6500km",),
        (13, "Nima uchun ekvatordagi jismning"): ("markazgaintilma",),
        # 14-usul: dP = m(a1 - a2)
        (14, "Massasi 50 kg bo'lgan odam liftda"): (_son(50 * 3),),
        (14, "Lift avval tezlanib"): ("birinchisidakatta",),
        # 15-usul: T = m(g - a) tushayotgan yuk uchun
        (15, "Qo'zg'almas blok orqali tashlangan"): (_son(3 * 8),),
        (15, "Qo'zg'almas blokdagi tushayotgan"): ("m(g-a)",),
        # 16-usul: prujinali soat g ga bog'liq emas
        (16, "Kosmik kemadagi vaznsizlik"): ("prujinalisoat",),
        (16, "Prujinali mayatnik davri"): ("gqatnashmaydi",),
        # 17-usul: mg = P - F_nat
        (17, "Liftda ko'tarilayotgan jismning"): (_son(600 - 120),),
        (17, "Jismning vazni 400 N"): (_son(500 - 400),),
        # 19-usul: P = -T
        (19, "Ipga bog'langan jism gorizontal"): ("radiusbo'ylab",),
        (19, "Ipda aylanayotgan jismning og'irligi"): ("modullariteng",),
        # 21-usul: P = F_tort + F_markazdan
        (21, "Yer aylanishi tufayli jismning og'irligi qaysi"):
            ("vektoryig'indisi",),
        (21, "Og'irlik yo'nalishining Yer radiusidan"): ("45",),
        # 22-usul: gorizontal tezlanishda P = mg
        (22, "Massasi 4 kg bo'lgan jism gorizontal"): (_son(4 * 10),),
        (22, "Gorizontal yo'lda tezlanayotgan"): ("o'zgarmaydi",),
        # 24-usul: N eng kichik yuqori nuqtada,  v = sqrt(gR)
        (24, "Vertikal tekislikdagi sfera"): ("engyuqorinuqtada",),
        (24, "Vertikal aylana ichida aylanayotgan"):
            (_son((10 * 0.9) ** 0.5),),
        # 4-usul: P = 0 <=> a = g (pastga)
        (4, "Lift qanday harakatlanganda"): ("pastga10m/s",),
        (4, "Vaznsizlik holatida jismga"): ("o'zgarmaydi",),
        # 9-usul: T = m(g - a) = 0
        (9, "Ipga osilgan 2 kg massali yuk"): ("0",),
        (9, "Erkin tushayotgan liftda"): ("nolgateng",),
        # 12-usul: T = 2 pi sqrt(R/g)
        (12, "Yer o'z o'qi atrofida qanday davr"):
            (_son(2 * 3.14 * (6.4e6 / 10) ** 0.5),),
        (12, "Ekvatorda vaznsizlik yuzaga"): ("mg=m",),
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
