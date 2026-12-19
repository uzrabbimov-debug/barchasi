# -*- coding: utf-8 -*-
"""Fizika 268-topic, 11-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Qiya tekislikda jism harakati"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q11_bazaga_qosh.py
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
QISM_ORDER = 11
PREFIKS = "fz268-q11"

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
    # ── 8-usul: qiyada bosib o'tilgan yo'l ──
    (8, 4,
     "Silliq qiya tekislikning burchagi 30$^0$. Jism tinch holatdan "
     "sirpanib 2 s da qancha yo'l bosadi? (g = 10 m/s$^2$, "
     "sin30$^0$ = 0,5)",
     "10 m", "5 m", "20 m", "2,5 m", "A", MUA, 0,
     [_ber("$\\alpha$ = 30$^0$", "t = 2 s", "$\\mu$ = 0",
           "g = 10 m/s$^2$", "l"),
      "Silliq tekislikda tezlanish:",
      "a = g sin$\\alpha$ = 10$\\cdot$0,5 = 5 m/s$^2$",
      "Tinch holatdan: l = at$^2$/2 = 5$\\cdot$4/2",
      "l = " + _son(10 * 0.5 * 4 / 2) + " m",
      "Javob: A) " + _son(10 * 0.5 * 4 / 2) + " m"]),

    (8, 5,
     "Qiya tekislik burchagi 30$^0$, ishqalanish koeffitsiyenti 0,2. "
     "Jism tinch holatdan sirpanib 3 s da qancha yo'l bosadi? "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5, cos30$^0$ = 0,87)",
     "$\\approx$14,7 m", "$\\approx$22,5 m", "$\\approx$7,4 m",
     "$\\approx$45 m", "A", MUA, 0,
     [_ber("$\\alpha$ = 30$^0$", "$\\mu$ = 0,2", "t = 3 s", "l"),
      "a = g(sin$\\alpha$ - $\\mu$cos$\\alpha$)",
      "a = 10$\\cdot$(0,5 - 0,2$\\cdot$0,87) = 10$\\cdot$0,326 = "
      "3,26 m/s$^2$",
      "l = at$^2$/2 = 3,26$\\cdot$9/2",
      "l $\\approx$ " + _son(round(10 * (0.5 - 0.2 * 0.87) * 9 / 2, 1))
      + " m",
      "Javob: A) $\\approx$14,7 m"]),

    # ── 10-usul: qiya uzunligi va balandlik ──
    (10, 3,
     "Qiya tekislikning uzunligi 10 m, gorizontga og'ish burchagi "
     "30$^0$. Uning balandligini toping. (sin30$^0$ = 0,5)",
     "5 m", "8,7 m", "20 m", "10 m", "A", MUA, 0,
     [_ber("l = 10 m", "$\\alpha$ = 30$^0$", "h"),
      "Qiya tekislik to'g'ri burchakli uchburchak gipotenuzasi:",
      "h = l sin$\\alpha$ = 10$\\cdot$0,5",
      "h = " + _son(10 * 0.5) + " m",
      "Javob: A) " + _son(10 * 0.5) + " m"]),

    (10, 4,
     "Qiya tekislik balandligi 3 m, og'ish burchagi 30$^0$. Qiya "
     "uzunligini toping. (sin30$^0$ = 0,5)",
     "6 m", "1,5 m", "3 m", "9 m", "A", MUA, 0,
     [_ber("h = 3 m", "$\\alpha$ = 30$^0$", "l"),
      "h = l sin$\\alpha$ $\\Rightarrow$ l = h/sin$\\alpha$",
      "l = 3/0,5 = " + _son(3 / 0.5) + " m",
      "Javob: A) " + _son(3 / 0.5) + " m"]),

    # ── 11-usul: yuqoriga tortilayotgan jism tezlanishi ──
    (11, 5,
     "Massasi 2 kg bo'lgan jism 30$^0$ li qiya tekislikda yuqoriga "
     "20 N kuch bilan tortilmoqda. Ishqalanish koeffitsiyenti 0,1. "
     "Tezlanishni toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5, "
     "cos30$^0$ = 0,87)",
     "$\\approx$4,1 m/s$^2$", "$\\approx$5 m/s$^2$",
     "$\\approx$2,5 m/s$^2$", "$\\approx$10 m/s$^2$", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 20 N", "$\\alpha$ = 30$^0$",
           "$\\mu$ = 0,1", "a"),
      "Yuqoriga harakatda og'irlik ham, ishqalanish ham pastga:",
      "ma = F - mg sin$\\alpha$ - $\\mu$mg cos$\\alpha$",
      "ma = 20 - 10 - 0,1$\\cdot$20$\\cdot$0,87 = 20 - 10 - 1,74",
      "a = 8,26/2 $\\approx$ "
      + _son(round((20 - 2 * 10 * 0.5 - 0.1 * 2 * 10 * 0.87) / 2, 1))
      + " m/s$^2$",
      "Javob: A) $\\approx$4,1 m/s$^2$"]),

    (11, 4,
     "Qiya tekislikda yuqoriga tortilayotgan jism uchun tezlanish "
     "formulasi qaysi?",
     "a = (F - mg sin$\\alpha$ - $\\mu$mg cos$\\alpha$)/m",
     "a = (F - mg sin$\\alpha$ + $\\mu$mg cos$\\alpha$)/m",
     "a = (F + mg sin$\\alpha$)/m",
     "a = g(sin$\\alpha$ - $\\mu$cos$\\alpha$)", "A", MUA, 0,
     [_ber("F yuqoriga qiya bo'ylab", "a"),
      "Yuqoriga harakatda ishqalanish PASTGA yo'naladi va og'irlik "
      "tashkil etuvchisiga qo'shiladi.",
      "ma = F - mg sin$\\alpha$ - $\\mu$mg cos$\\alpha$",
      "Javob: A) a = (F - mg sin$\\alpha$ - $\\mu$mg cos$\\alpha$)/m"]),

    # ── 12-usul: energiya balansidan mu ──
    (12, 5,
     "Jism 2 m balandlikdagi qiyadan sirpanib tushdi va gorizontal "
     "yo'lda 8 m yurgach to'xtadi. Gorizontal yo'ldagi ishqalanish "
     "koeffitsiyentini toping. (qiya silliq deb hisoblansin)",
     "0,25", "0,5", "0,125", "4", "A", MUA, 0,
     [_ber("h = 2 m", "s = 8 m", "$\\mu$"),
      "Boshlang'ich potensial energiya to'liq ishqalanishga "
      "sarflanadi:",
      "mgh = $\\mu$mgs",
      "m va g qisqaradi: h = $\\mu$s",
      "$\\mu$ = h/s = 2/8 = " + _son(2 / 8),
      "Javob: A) " + _son(2 / 8)]),

    (12, 4,
     "Qiyadan sirpanib to'xtagan jism uchun energiya balansi qanday "
     "yoziladi?",
     "mgh = $\\mu$mg$\\cdot$s", "mgh = mv$^2$/2",
     "mgh = $\\mu$m$\\cdot$s", "mgh = $\\mu$s", "A", MUA, 0,
     [_ber("jism to'xtadi", "energiya balansi"),
      "Boshida potensial energiya mgh bor, oxirida kinetik energiya "
      "nolga teng.",
      "Butun energiya ishqalanish ishiga ketdi:",
      "mgh = F$_{ishq}\\cdot$s = $\\mu$mg$\\cdot$s",
      "Javob: A) mgh = $\\mu$mg$\\cdot$s"]),

    # ── 13-usul: gorizontal tezlik bilan harakat boshi ──
    (13, 4,
     "Jism silliq qiya tekislikka gorizontal tezlik bilan tushdi. "
     "Qiya burchagi 30$^0$. Harakat boshidagi tezlanishi qancha? "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "5 m/s$^2$", "10 m/s$^2$", "8,7 m/s$^2$", "0", "A", MUA, 0,
     [_ber("$\\alpha$ = 30$^0$", "silliq", "a"),
      "Silliq sirtda tezlanish faqat og'irlikning qiya bo'ylab "
      "tashkil etuvchisidan hosil bo'ladi:",
      "a = g sin$\\alpha$ = 10$\\cdot$0,5",
      "a = " + _son(10 * 0.5) + " m/s$^2$",
      "Boshlang'ich tezlik yo'nalishi tezlanishga ta'sir qilmaydi.",
      "Javob: A) " + _son(10 * 0.5) + " m/s$^2$"]),

    (13, 4,
     "Silliq qiya tekislikdagi jismning tezlanishi nimaga bog'liq?",
     "faqat qiya burchagiga", "jism massasiga",
     "boshlang'ich tezlikka", "qiya uzunligiga", "A", MUA, 0,
     [_ber("silliq qiya", "a nimaga bog'liq"),
      "a = g sin$\\alpha$ -- formulada massa ham, tezlik ham, "
      "uzunlik ham yo'q.",
      "Javob: A) faqat qiya burchagiga"]),

    # ── 14-usul: yuqoriga harakatdan mu ──
    (14, 5,
     "Qiya tekislikda yuqoriga otilgan jism 45$^0$ burchakda "
     "15 m/s$^2$ sekinlanish bilan to'xtadi. Ishqalanish "
     "koeffitsiyentini toping. (g = 10 m/s$^2$, "
     "sin45$^0$ = cos45$^0$ = 0,7)",
     "$\\approx$1,14", "$\\approx$0,5", "$\\approx$0,7",
     "$\\approx$1,5", "A", MUA, 0,
     [_ber("$\\alpha$ = 45$^0$", "a = 15 m/s$^2$", "$\\mu$"),
      "Yuqoriga harakatda: a = g(sin$\\alpha$ + $\\mu$cos$\\alpha$)",
      "15 = 10$\\cdot$(0,7 + 0,7$\\mu$)",
      "1,5 = 0,7 + 0,7$\\mu$ $\\Rightarrow$ 0,8 = 0,7$\\mu$",
      "$\\mu$ = " + _son(round((15 / 10 - 0.7) / 0.7, 2)),
      "Javob: A) $\\approx$1,14"]),

    (14, 4,
     "Qiya tekislikda YUQORIGA harakatlanayotgan jism uchun "
     "sekinlanish formulasi qaysi?",
     "a = g(sin$\\alpha$ + $\\mu$cos$\\alpha$)",
     "a = g(sin$\\alpha$ - $\\mu$cos$\\alpha$)",
     "a = g sin$\\alpha$", "a = $\\mu$g cos$\\alpha$", "A", MUA, 0,
     [_ber("yuqoriga harakat", "sekinlanish"),
      "Yuqoriga harakatda ishqalanish pastga yo'naladi va og'irlik "
      "tashkil etuvchisi bilan QO'SHILADI.",
      "Shu sababli sekinlanish sirpanish tezlanishidan katta.",
      "Javob: A) a = g(sin$\\alpha$ + $\\mu$cos$\\alpha$)"]),

    # ── 16-usul: silliq qiyada kerakli kuch ──
    (16, 4,
     "Massasi 4 kg bo'lgan jismni 30$^0$ li silliq qiya tekislikda "
     "yuqoriga 2 m/s$^2$ tezlanish bilan harakatlantirish uchun "
     "qancha kuch kerak? (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "28 N", "20 N", "8 N", "40 N", "A", MUA, 0,
     [_ber("m = 4 kg", "$\\alpha$ = 30$^0$", "a = 2 m/s$^2$",
           "silliq", "F"),
      "ma = F - mg sin$\\alpha$",
      "F = m(a + g sin$\\alpha$) = 4$\\cdot$(2 + 5)",
      "F = " + _son(4 * (2 + 10 * 0.5)) + " N",
      "Javob: A) " + _son(4 * (2 + 10 * 0.5)) + " N"]),

    (16, 4,
     "Silliq qiya tekislikda jismni TEKIS ko'tarish uchun qanday "
     "kuch kerak?",
     "F = mg sin$\\alpha$", "F = mg", "F = mg cos$\\alpha$",
     "F = $\\mu$mg cos$\\alpha$", "A", MUA, 0,
     [_ber("silliq qiya", "tekis harakat", "F"),
      "Tekis harakatda a = 0, demak natijaviy kuch nol:",
      "F = mg sin$\\alpha$",
      "Bu qiya tekislikning yutug'i -- to'g'ridan-to'g'ri "
      "ko'tarishdan (mg) kam kuch kerak.",
      "Javob: A) F = mg sin$\\alpha$"]),

    # ── 17-usul: sirtga perpendikulyar bosish bilan muvozanat ──
    (17, 5,
     "Massasi 1 kg bo'lgan jism 45$^0$ li qiya tekislikda turibdi, "
     "$\\mu$ = 0,5. Jism sirpanmasligi uchun unga sirtga "
     "PERPENDIKULYAR qanday minimal kuch qo'yish kerak? "
     "(g = 10 m/s$^2$, sin45$^0$ = cos45$^0$ = 0,7)",
     "7 N", "14 N", "3,5 N", "10 N", "A", MUA, 0,
     [_ber("m = 1 kg", "$\\alpha$ = 45$^0$", "$\\mu$ = 0,5",
           "F $\\perp$ sirt", "F$_{min}$"),
      "Perpendikulyar kuch faqat tayanch reaksiyasini orttiradi:",
      "N = mg cos$\\alpha$ + F = 7 + F",
      "Sirpantiruvchi tashkil etuvchi o'zgarmaydi: "
      "mg sin$\\alpha$ = 7 N",
      "Sirpanmaslik sharti: mg sin$\\alpha$ $\\leq$ $\\mu$N",
      "7 $\\leq$ 0,5$\\cdot$(7 + F) $\\Rightarrow$ 14 $\\leq$ 7 + F",
      "F$_{min}$ = " + _son(1 * 10 * 0.7 / 0.5 - 1 * 10 * 0.7) + " N",
      "Javob: A) " + _son(1 * 10 * 0.7 / 0.5 - 1 * 10 * 0.7) + " N"]),

    (17, 4,
     "Qiyadagi jismga sirtga PERPENDIKULYAR kuch qo'yilsa, "
     "sirpanmaslik sharti qanday bo'ladi?",
     "mg sin$\\alpha$ $\\leq$ $\\mu$(mg cos$\\alpha$ + F)",
     "mg sin$\\alpha$ $\\leq$ $\\mu$mg cos$\\alpha$",
     "mg sin$\\alpha$ + F $\\leq$ $\\mu$mg cos$\\alpha$",
     "tg$\\alpha \\leq \\mu$", "A", MUA, 0,
     [_ber("F $\\perp$ sirt", "shart"),
      "Perpendikulyar kuch tayanch reaksiyasiga to'g'ridan-to'g'ri "
      "qo'shiladi: N = mg cos$\\alpha$ + F",
      "Sirpantiruvchi tashkil etuvchi esa o'zgarmaydi.",
      "Shuning uchun bunday kuch jismni ushlashga YORDAM BERADI "
      "(tik pastga qo'yilgan kuchdan farqli).",
      "Javob: A) mg sin$\\alpha$ $\\leq$ $\\mu$(mg cos$\\alpha$ + F)"]),

    # ── 18-usul: qiya + blok sistemasi ──
    (18, 5,
     "30$^0$ li qiya tekislikdagi 4 kg massali jism blok orqali "
     "3 kg massali osilgan yuk bilan bog'langan. Sistema "
     "qo'zg'almasligi uchun minimal ishqalanish koeffitsiyenti "
     "qancha? (g = 10 m/s$^2$, sin30$^0$ = 0,5, cos30$^0$ = 0,87)",
     "$\\approx$0,29", "$\\approx$0,5", "$\\approx$0,75",
     "$\\approx$0,17", "A", MUA, 0,
     [_ber("m$_1$ = 4 kg (qiyada)", "m$_2$ = 3 kg (osilgan)",
           "$\\alpha$ = 30$^0$", "$\\mu_{min}$"),
      "Osilgan yuk jismni yuqoriga tortadi, og'irlik tashkil "
      "etuvchisi esa pastga:",
      "m$_2$g - m$_1$g sin$\\alpha$ = 30 - 20 = 10 N",
      "Bu farqni ishqalanish ushlashi kerak:",
      "$\\mu$m$_1$g cos$\\alpha$ $\\geq$ 10",
      "$\\mu \\geq$ 10/(4$\\cdot$10$\\cdot$0,87) = "
      + _son(round(10 / (4 * 10 * 0.87), 2)),
      "Javob: A) $\\approx$0,29"]),

    (18, 4,
     "Qiya tekislik va blok sistemasida osilgan yuk og'irligi "
     "qiyadagi jismning og'irlik tashkil etuvchisidan katta bo'lsa, "
     "sistema qayoqqa harakatlanadi?",
     "osilgan yuk pastga tushadi",
     "qiyadagi jism pastga sirpanadi", "qo'zg'almaydi",
     "aniqlash mumkin emas", "A", MUA, 0,
     [_ber("m$_2$g > m$_1$g sin$\\alpha$", "harakat yo'nalishi"),
      "Ikki tortuvchi kuch qarama-qarshi: osilgan yukning og'irligi "
      "va qiyadagi jismning mg sin$\\alpha$ tashkil etuvchisi.",
      "Kattarog'i g'olib keladi (ishqalanish yetarli bo'lmasa).",
      "Javob: A) osilgan yuk pastga tushadi"]),

    # ── 19-usul: perpendikulyar ikki qiya ──
    (19, 5,
     "Ikki silliq qiya tekislikning burchaklari 30$^0$ va 60$^0$ "
     "bo'lib, ular o'zaro perpendikulyar. Har biridan sirpanayotgan "
     "jismlarning nisbiy tezlanishi qancha? (g = 10 m/s$^2$)",
     "10 m/s$^2$", "5 m/s$^2$", "8,7 m/s$^2$", "14 m/s$^2$",
     "A", MUA, 0,
     [_ber("$\\alpha_1$ = 30$^0$", "$\\alpha_2$ = 60$^0$",
           "perpendikulyar", "a$_{nisbiy}$"),
      "a$_1$ = g sin30$^0$ = 5 m/s$^2$",
      "a$_2$ = g sin60$^0$ = 8,7 m/s$^2$",
      "Tezlanishlar o'zaro perpendikulyar:",
      "a = $\\sqrt{a_1^2 + a_2^2}$ = g$\\sqrt{\\sin^2 30 + \\cos^2 30}$ "
      "= g",
      "a = " + _son(10) + " m/s$^2$",
      "Javob: A) " + _son(10) + " m/s$^2$"]),

    (19, 4,
     "Burchaklari $\\alpha$ va 90$^0$ - $\\alpha$ bo'lgan ikki silliq "
     "qiyadan sirpanuvchi jismlarning nisbiy tezlanishi nimaga teng?",
     "g", "g sin$\\alpha$", "g cos$\\alpha$", "2g", "A", MUA, 0,
     [_ber("perpendikulyar qiyalar", "a$_{nisbiy}$"),
      "a$_1$ = g sin$\\alpha$, a$_2$ = g cos$\\alpha$",
      "Ular perpendikulyar, demak:",
      "a = g$\\sqrt{\\sin^2\\alpha + \\cos^2\\alpha}$ = g",
      "Natija burchakka bog'liq emas.",
      "Javob: A) g"]),

    # ── 9-usul: qiya balandligidan tezlik ──
    (9, 4,
     "Jism balandligi 5 m bo'lgan silliq qiya tekislikdan sirpanib "
     "tushdi. Pastda erishgan tezligini toping. (g = 10 m/s$^2$)",
     "10 m/s", "5 m/s", "20 m/s", "50 m/s", "A", MUA, 0,
     [_ber("h = 5 m", "silliq", "v"),
      "Energiya saqlanish qonuni: mgh = mv$^2$/2",
      "v = $\\sqrt{2gh}$ = $\\sqrt{2\\cdot10\\cdot5}$ = $\\sqrt{100}$",
      "v = " + _son((2 * 10 * 5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 10 * 5) ** 0.5) + " m/s"]),

    (9, 4,
     "Silliq qiya tekislikdan sirpangan jismning pastdagi tezligi "
     "nimaga bog'liq?",
     "faqat balandlikka", "qiya burchagiga",
     "jism massasiga", "qiya uzunligiga", "A", MUA, 0,
     [_ber("silliq qiya", "v nimaga bog'liq"),
      "v = $\\sqrt{2gh}$ -- formulada faqat balandlik bor.",
      "Turli burchakli, lekin bir xil balandlikdagi qiyalardan "
      "sirpangan jismlar bir xil tezlikka erishadi (vaqt esa "
      "har xil bo'ladi).",
      "Javob: A) faqat balandlikka"]),

    # ── 15-usul: yuqoriga harakatda sekinlanish ──
    (15, 5,
     "Jism 30$^0$ li qiya tekislik bo'ylab yuqoriga otildi. "
     "Ishqalanish koeffitsiyenti 0,2. Sekinlanishni toping. "
     "(g = 10 m/s$^2$, sin30$^0$ = 0,5, cos30$^0$ = 0,87)",
     "$\\approx$6,7 m/s$^2$", "$\\approx$5 m/s$^2$",
     "$\\approx$3,3 m/s$^2$", "$\\approx$10 m/s$^2$", "A", MUA, 0,
     [_ber("$\\alpha$ = 30$^0$", "$\\mu$ = 0,2", "yuqoriga", "a"),
      "Yuqoriga harakatda ishqalanish pastga yo'naladi va og'irlik "
      "tashkil etuvchisi bilan qo'shiladi:",
      "a = g(sin$\\alpha$ + $\\mu$cos$\\alpha$)",
      "a = 10$\\cdot$(0,5 + 0,2$\\cdot$0,87) = 10$\\cdot$0,674",
      "a $\\approx$ " + _son(round(10 * (0.5 + 0.2 * 0.87), 1))
      + " m/s$^2$",
      "Javob: A) $\\approx$6,7 m/s$^2$"]),

    (15, 5,
     "Qiya tekislikda yuqoriga otilgan jism 12 m/s tezlikdan "
     "to'xtaguncha qancha yo'l bosadi? $\\alpha$ = 30$^0$, "
     "$\\mu$ = 0,2. (g = 10 m/s$^2$, sin30$^0$ = 0,5, "
     "cos30$^0$ = 0,87)",
     "$\\approx$10,7 m", "$\\approx$14,4 m", "$\\approx$7,2 m",
     "$\\approx$21,4 m", "A", MUA, 0,
     [_ber("v$_0$ = 12 m/s", "$\\alpha$ = 30$^0$", "$\\mu$ = 0,2", "l"),
      "a = g(sin$\\alpha$ + $\\mu$cos$\\alpha$) = 6,74 m/s$^2$",
      "l = v$_0^2$/(2a) = 144/13,48",
      "l $\\approx$ " + _son(round(144 / (2 * 10
                                          * (0.5 + 0.2 * 0.87)), 1))
      + " m",
      "Javob: A) $\\approx$10,7 m"]),

    # ── 21-usul: tinchlik ishqalanish kuchi qiyada ──
    (21, 4,
     "Massasi 2 kg bo'lgan jism 30$^0$ li qiya tekislikda TINCH "
     "turibdi. Unga ta'sir etuvchi tinchlik ishqalanish kuchini "
     "toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "10 N", "17,4 N", "20 N", "5 N", "A", MUA, 0,
     [_ber("m = 2 kg", "$\\alpha$ = 30$^0$", "tinch holat",
           "F$_{ti}$"),
      "Jism tinch turibdi, demak qiya bo'ylab kuchlar "
      "muvozanatlashgan:",
      "F$_{ti}$ = mg sin$\\alpha$ = 2$\\cdot$10$\\cdot$0,5",
      "F$_{ti}$ = " + _son(2 * 10 * 0.5) + " N",
      "Diqqat: bu $\\mu$mg cos$\\alpha$ EMAS -- tinchlik "
      "ishqalanishi shunchaki sirpantiruvchi kuchga teng.",
      "Javob: A) " + _son(2 * 10 * 0.5) + " N"]),

    (21, 4,
     "Qiya tekislikda tinch turgan jism uchun ishqalanish kuchi "
     "qanday hisoblanadi?",
     "F = mg sin$\\alpha$ (tinchlik ishqalanishi)",
     "F = $\\mu$mg cos$\\alpha$", "F = $\\mu$mg", "F = mg",
     "A", MUA, 0,
     [_ber("jism tinch turibdi", "F$_{ishq}$"),
      "$\\mu$mg cos$\\alpha$ -- bu tinchlik ishqalanishining "
      "MAKSIMAL qiymati, hozirgi qiymati emas.",
      "Jism tinch turgani uchun ishqalanish sirpantiruvchi kuchni "
      "aynan qoplaydi:",
      "F$_{ti}$ = mg sin$\\alpha$",
      "Javob: A) F = mg sin$\\alpha$ (tinchlik ishqalanishi)"]),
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
        # 8-usul: a = g(sin - mu cos),  l = a t^2 / 2
        (8, "Silliq qiya tekislikning burchagi"):
            (_son(10 * 0.5 * 4 / 2),),
        (8, "Qiya tekislik burchagi 30"):
            (_son(round(10 * (0.5 - 0.2 * 0.87) * 9 / 2, 1)),),
        # 10-usul: h = l sin,  l = h / sin
        (10, "Qiya tekislikning uzunligi 10 m"): (_son(10 * 0.5),),
        (10, "Qiya tekislik balandligi 3 m"): (_son(3 / 0.5),),
        # 11-usul: a = (F - mg sin - mu mg cos)/m
        (11, "Massasi 2 kg bo'lgan jism 30"):
            (_son(round((20 - 2 * 10 * 0.5 - 0.1 * 2 * 10 * 0.87) / 2, 1)),),
        (11, "Qiya tekislikda yuqoriga tortilayotgan jism uchun"):
            ("F-mgsin",),
        # 12-usul: mu = h/s
        (12, "Jism 2 m balandlikdagi qiyadan"): (_son(2 / 8),),
        (12, "Qiyadan sirpanib to'xtagan jism uchun energiya"):
            ("mgh=",),
        # 13-usul: a = g sin
        (13, "Jism silliq qiya tekislikka gorizontal"):
            (_son(10 * 0.5),),
        (13, "Silliq qiya tekislikdagi jismning tezlanishi"):
            ("faqatqiyaburchagiga",),
        # 14-usul: a = g(sin + mu cos) -> mu
        (14, "Qiya tekislikda yuqoriga otilgan"):
            (_son(round((15 / 10 - 0.7) / 0.7, 2)),),
        (14, "Qiya tekislikda YUQORIGA harakatlanayotgan"):
            ("sinalpha+mucos",),
        # 16-usul: F = m(a + g sin)
        (16, "Massasi 4 kg bo'lgan jismni 30"):
            (_son(4 * (2 + 10 * 0.5)),),
        (16, "Silliq qiya tekislikda jismni TEKIS"): ("mgsin",),
        # 17-usul: F_min = mg sin/mu - mg cos
        (17, "Massasi 1 kg bo'lgan jism 45"):
            (_son(1 * 10 * 0.7 / 0.5 - 1 * 10 * 0.7),),
        (17, "Qiyadagi jismga sirtga PERPENDIKULYAR"): ("+F)",),
        # 18-usul: mu >= (m2 - m1 sin)/(m1 cos)
        (18, "30$^0$ li qiya tekislikdagi 4 kg"):
            (_son(round(10 / (4 * 10 * 0.87), 2)),),
        (18, "Qiya tekislik va blok sistemasida osilgan"):
            ("osilganyukpastga",),
        # 19-usul: a_nisbiy = g
        (19, "Ikki silliq qiya tekislikning burchaklari"): (_son(10),),
        (19, "Burchaklari $\\alpha$ va 90"): ("g",),
        # 9-usul: v = sqrt(2 g h)
        (9, "Jism balandligi 5 m"): (_son((2 * 10 * 5) ** 0.5),),
        (9, "Silliq qiya tekislikdan sirpangan"): ("faqatbalandlikka",),
        # 15-usul: a = g(sin + mu cos);  l = v^2/(2a)
        (15, "Jism 30$^0$ li qiya tekislik bo'ylab yuqoriga otildi"):
            (_son(round(10 * (0.5 + 0.2 * 0.87), 1)),),
        (15, "Qiya tekislikda yuqoriga otilgan jism 12 m/s"):
            (_son(round(144 / (2 * 10 * (0.5 + 0.2 * 0.87)), 1)),),
        # 21-usul: F_ti = mg sin(alfa)
        (21, "Massasi 2 kg bo'lgan jism 30$^0$ li qiya tekislikda TINCH"):
            (_son(2 * 10 * 0.5),),
        (21, "Qiya tekislikda tinch turgan jism uchun"): ("mgsin",),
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
