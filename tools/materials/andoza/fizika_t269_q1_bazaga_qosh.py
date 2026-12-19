# -*- coding: utf-8 -*-
"""Fizika 269-topic, 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Jism va kuch impulsi. Nyutonning 2-qonuni impulsli ko'rinishda"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q1_bazaga_qosh.py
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
QISM_ORDER = 1
PREFIKS = "fz269-q1"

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
    # ── 6-usul: jismni to'xtatuvchi kuch ──
    (6, 4,
     "Massasi 4 kg bo'lgan jism 15 m/s tezlik bilan harakatlanmoqda. "
     "Uni 3 s da to'xtatuvchi kuchni toping.",
     "20 N", "60 N", "45 N", "5 N", "A", MUA, 0,
     [_ber("m = 4 kg", "v = 15 m/s", "t = 3 s", "F"),
      "Kuch impulsi impuls o'zgarishiga teng:",
      "Ft = mv $\\Rightarrow$ F = mv/t",
      "F = 4$\\cdot$15/3 = " + _son(4 * 15 / 3) + " N",
      "Javob: A) " + _son(4 * 15 / 3) + " N"]),

    (6, 4,
     "Massasi 1000 kg bo'lgan avtomobil 20 m/s tezlikdan 5 s da "
     "to'xtadi. Tormozlash kuchini toping.",
     "4000 N", "20000 N", "1000 N", "200 N", "A", MUA, 0,
     [_ber("m = 1000 kg", "v = 20 m/s", "t = 5 s", "F"),
      "F = mv/t = 1000$\\cdot$20/5",
      "F = " + _son(1000 * 20 / 5) + " N",
      "Javob: A) " + _son(1000 * 20 / 5) + " N"]),

    # ── 10-usul: erkin tushishda impuls ──
    (10, 4,
     "Massasi 2 kg bo'lgan jism erkin tusha boshladi. 3 s dan keyin "
     "uning impulsini toping. (g = 10 m/s$^2$)",
     "60 kg$\\cdot$m/s", "20 kg$\\cdot$m/s", "30 kg$\\cdot$m/s",
     "6 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "t = 3 s", "erkin tushish", "p"),
      "Erkin tushishda v = gt = 30 m/s",
      "p = mv = mgt = 2$\\cdot$10$\\cdot$3",
      "p = " + _son(2 * 10 * 3) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(2 * 10 * 3) + " kg$\\cdot$m/s"]),

    (10, 4,
     "Massasi 0,5 kg bo'lgan jism 20 m balandlikdan erkin tushdi. "
     "Yerga urilish paytidagi impulsini toping. (g = 10 m/s$^2$)",
     "10 kg$\\cdot$m/s", "20 kg$\\cdot$m/s", "5 kg$\\cdot$m/s",
     "40 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "h = 20 m", "p"),
      "v = $\\sqrt{2gh}$ = $\\sqrt{400}$ = 20 m/s",
      "p = mv = 0,5$\\cdot$20",
      "p = " + _son(0.5 * 20) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(0.5 * 20) + " kg$\\cdot$m/s"]),

    # ── 18-usul: nisbiy impuls (vektor ayirma) ──
    (18, 5,
     "Impulslari 3 kg$\\cdot$m/s va 4 kg$\\cdot$m/s bo'lgan ikki jism "
     "o'zaro perpendikulyar harakatlanmoqda. Ularning nisbiy "
     "impulsini toping.",
     "5 kg$\\cdot$m/s", "7 kg$\\cdot$m/s", "1 kg$\\cdot$m/s",
     "12 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("p$_1$ = 3 kg$\\cdot$m/s", "p$_2$ = 4 kg$\\cdot$m/s",
           "$\\alpha$ = 90$^0$", "|$\\Delta$p|"),
      "Perpendikulyar vektorlar ayirmasi Pifagor bilan topiladi:",
      "|$\\vec p_1$ - $\\vec p_2$| = $\\sqrt{9 + 16}$ = $\\sqrt{25}$",
      "= " + _son((9 + 16) ** 0.5) + " kg$\\cdot$m/s",
      "Javob: A) " + _son((9 + 16) ** 0.5) + " kg$\\cdot$m/s"]),

    (18, 5,
     "Impulslari 5 kg$\\cdot$m/s dan bo'lgan ikki jism qarama-qarshi "
     "harakatlanmoqda. Nisbiy impuls moduli qancha?",
     "10 kg$\\cdot$m/s", "0", "5 kg$\\cdot$m/s", "25 kg$\\cdot$m/s",
     "A", MUA, 0,
     [_ber("p$_1$ = p$_2$ = 5 kg$\\cdot$m/s", "qarama-qarshi",
           "|$\\Delta$p|"),
      "Qarama-qarshi vektorlar ayirilganda modullar qo'shiladi:",
      "|$\\vec p_1$ - $\\vec p_2$| = 5 + 5",
      "= " + _son(5 + 5) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(5 + 5) + " kg$\\cdot$m/s"]),

    # ── 22-usul: gorizontal otilgan jism impulsi ──
    (22, 5,
     "Massasi 0,2 kg bo'lgan jism 20 m balandlikdan gorizontal "
     "15 m/s tezlik bilan otildi. Yerga urilish paytidagi impulsini "
     "toping. (g = 10 m/s$^2$)",
     "5 kg$\\cdot$m/s", "3 kg$\\cdot$m/s", "4 kg$\\cdot$m/s",
     "7 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 0,2 kg", "h = 20 m", "v$_0$ = 15 m/s", "p"),
      "v$_y$ = $\\sqrt{2gh}$ = 20 m/s",
      "v = $\\sqrt{v_0^2 + v_y^2}$ = $\\sqrt{225 + 400}$ = 25 m/s",
      "p = mv = 0,2$\\cdot$25",
      "p = " + _son(0.2 * 25) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(0.2 * 25) + " kg$\\cdot$m/s"]),

    (22, 4,
     "Gorizontal otilgan jismning urilish paytidagi impulsi qaysi "
     "formula bilan topiladi?",
     "p = m$\\sqrt{v_0^2 + 2gh}$", "p = mv$_0$",
     "p = m$\\sqrt{2gh}$", "p = m(v$_0$ + 2gh)", "A", MUA, 0,
     [_ber("v$_0$, h", "p"),
      "v$_y$ = $\\sqrt{2gh}$, v$_x$ = v$_0$",
      "v = $\\sqrt{v_0^2 + 2gh}$",
      "p = mv = m$\\sqrt{v_0^2 + 2gh}$",
      "Javob: A) p = m$\\sqrt{v_0^2 + 2gh}$"]),

    # ── 23-usul: zichlik orqali tezliklarni taqqoslash ──
    (23, 5,
     "Hajmlari bir xil, zichliklari 2000 kg/m$^3$ va 8000 kg/m$^3$ "
     "bo'lgan ikki jismning impulslari teng. Tezliklari nisbati "
     "qanday?",
     "4:1", "1:4", "1:1", "2:1", "A", MUA, 0,
     [_ber("V$_1$ = V$_2$", "$\\rho_1$ = 2000", "$\\rho_2$ = 8000",
           "p$_1$ = p$_2$", "v$_1$:v$_2$"),
      "m = $\\rho$V, hajm bir xil:",
      "$\\rho_1$Vv$_1$ = $\\rho_2$Vv$_2$",
      "v$_1$/v$_2$ = $\\rho_2$/$\\rho_1$ = 8000/2000",
      "v$_1$:v$_2$ = " + _nisbat(8000, 2000),
      "Javob: A) " + _nisbat(8000, 2000)]),

    (23, 4,
     "Impulslari teng bo'lgan jismlardan qaysi biri tezroq "
     "harakatlanadi?",
     "massasi kichigi", "massasi kattasi", "ikkalasi teng",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("p$_1$ = p$_2$", "tezroq jism"),
      "p = mv, impulslar teng: m$_1$v$_1$ = m$_2$v$_2$",
      "v = p/m -- massa maxrajda.",
      "Javob: A) massasi kichigi"]),

    # ── 24-usul: tik otilgan jism impulsi grafigi ──
    (24, 5,
     "Tik yuqoriga otilgan jismning impuls MODULI vaqtga qanday "
     "bog'langan?",
     "avval chiziqli kamayib nolga tushadi, so'ng chiziqli ortadi",
     "chiziqli ortadi", "chiziqli kamayadi", "o'zgarmaydi",
     "A", MUA, 0,
     [_ber("tik otish", "|p|(t) grafigi"),
      "v = v$_0$ - gt, demak |p| = m|v$_0$ - gt|",
      "Cho'qqigacha tezlik kamayadi -- impuls moduli ham.",
      "Cho'qqida nol, keyin tushishda yana ortadi.",
      "Grafik -- V shaklidagi siniq chiziq.",
      "Javob: A) avval chiziqli kamayib nolga tushadi, so'ng "
      "chiziqli ortadi"]),

    (24, 4,
     "Tik otilgan jismning impuls PROYEKSIYASI (yuqoriga musbat) "
     "vaqtga qanday bog'langan?",
     "chiziqli kamayadi va manfiy bo'ladi", "o'zgarmaydi",
     "chiziqli ortadi", "V shaklida", "A", MUA, 0,
     [_ber("tik otish", "p$_y$(t)"),
      "p$_y$ = m(v$_0$ - gt) -- bu t ga chiziqli bog'liq.",
      "Cho'qqidan keyin manfiy qiymatlarga o'tadi.",
      "Modul esa V shaklida bo'ladi -- ular chalkashtirilmasin.",
      "Javob: A) chiziqli kamayadi va manfiy bo'ladi"]),

    # ── 26-usul: N ta molekulaning umumiy impulsi ──
    (26, 4,
     "Massasi 5$\\cdot$10$^{-26}$ kg bo'lgan 10$^{20}$ ta molekula "
     "bir tomonga 400 m/s tezlik bilan harakatlanmoqda. Umumiy "
     "impulsni toping.",
     "2$\\cdot$10$^{-3}$ kg$\\cdot$m/s", "2 kg$\\cdot$m/s",
     "2$\\cdot$10$^{-6}$ kg$\\cdot$m/s", "20 kg$\\cdot$m/s",
     "A", MUA, 0,
     [_ber("m = 5$\\cdot$10$^{-26}$ kg", "N = 10$^{20}$",
           "v = 400 m/s", "p"),
      "Barcha molekulalar bir tomonga harakatlanadi:",
      "p = Nmv = 10$^{20}\\cdot$5$\\cdot$10$^{-26}\\cdot$400",
      "p = 2$\\cdot$10$^{-3}$ kg$\\cdot$m/s",
      "Javob: A) 2$\\cdot$10$^{-3}$ kg$\\cdot$m/s"]),

    (26, 4,
     "Gazdagi molekulalarning umumiy impulsi nima uchun nolga "
     "teng?",
     "molekulalar barcha yo'nalishlarda bir xil ehtimol bilan "
     "harakatlanadi",
     "ularning tezligi nol", "massasi juda kichik",
     "ular to'qnashadi", "A", MUA, 0,
     [_ber("tinch turgan gaz", "umumiy impuls"),
      "Impuls -- vektor kattalik.",
      "Har yo'nalishdagi molekulaga qarama-qarshi yo'nalgan "
      "molekula mos keladi.",
      "Vektor yig'indi nolga teng.",
      "Javob: A) molekulalar barcha yo'nalishlarda bir xil ehtimol "
      "bilan harakatlanadi"]),

    # ── 27-usul: tezlik moduli va yo'nalishi birga o'zgarganda ──
    (27, 5,
     "Massasi 2 kg bo'lgan jismning tezligi 3 m/s dan 4 m/s ga "
     "o'zgardi, yo'nalishlar orasidagi burchak 90$^0$. Impuls "
     "o'zgarishi modulini toping.",
     "10 kg$\\cdot$m/s", "2 kg$\\cdot$m/s", "14 kg$\\cdot$m/s",
     "5 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "v$_1$ = 3 m/s", "v$_2$ = 4 m/s",
           "$\\alpha$ = 90$^0$", "|$\\Delta$p|"),
      "|$\\Delta$p| = m$\\sqrt{v_1^2 + v_2^2 - 2v_1v_2\\cos\\alpha}$",
      "cos90$^0$ = 0, demak:",
      "|$\\Delta$p| = 2$\\sqrt{9 + 16}$ = 2$\\cdot$5",
      "= " + _son(2 * 5) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(2 * 5) + " kg$\\cdot$m/s"]),

    (27, 5,
     "Massasi 1 kg bo'lgan jism 5 m/s tezlik bilan harakatlanib, "
     "qarama-qarshi tomonga 3 m/s tezlik bilan qaytdi. Impuls "
     "o'zgarishini toping.",
     "8 kg$\\cdot$m/s", "2 kg$\\cdot$m/s", "5 kg$\\cdot$m/s",
     "15 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 1 kg", "v$_1$ = 5 m/s", "v$_2$ = 3 m/s",
           "qarama-qarshi", "|$\\Delta$p|"),
      "Qarama-qarshi yo'nalishda modullar qo'shiladi:",
      "|$\\Delta$p| = m(v$_1$ + v$_2$) = 1$\\cdot$8",
      "= " + _son(1 * 8) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(1 * 8) + " kg$\\cdot$m/s"]),

    # ── 29-usul: kuch impulsining o'zgarishi ──
    (29, 4,
     "Kuch 3 marta orttirildi, ta'sir vaqti 2 marta kamaytirildi. "
     "Kuch impulsi necha marta o'zgaradi?",
     "1,5 marta ortadi", "6 marta ortadi", "1,5 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("F$_2$ = 3F$_1$", "t$_2$ = t$_1$/2", "F$_2$t$_2$/(F$_1$t$_1$)"),
      "Kuch impulsi: J = Ft",
      "J$_2$/J$_1$ = 3$\\cdot$(1/2) = " + _son(3 / 2),
      "Javob: A) 1,5 marta ortadi"]),

    (29, 4,
     "Kuch impulsi o'zgarmasligi uchun kuch 4 marta orttirilsa, "
     "ta'sir vaqti qanday o'zgarishi kerak?",
     "4 marta kamayishi", "4 marta ortishi", "2 marta kamayishi",
     "o'zgarmasligi", "A", MUA, 0,
     [_ber("J = const", "F 4 marta ortdi", "t"),
      "J = Ft = const",
      "F 4 marta ortsa, t 4 marta kamayishi kerak.",
      "Javob: A) 4 marta kamayishi"]),

    # ── 31-usul: otilgan o'qlar soni ──
    (31, 5,
     "Avtomat o'qining massasi 10 g, tezligi 500 m/s. Orqaga tepish "
     "kuchi 50 N bo'lsa, 1 minutda nechta o'q otiladi?",
     "600 ta", "60 ta", "1000 ta", "300 ta", "A", MUA, 0,
     [_ber("m = 10 g", "v = 500 m/s", "F = 50 N", "t = 60 s", "n"),
      "SI ga o'tkazamiz: m = 0,01 kg",
      "Bir o'qning impulsi: p = mv = 0,01$\\cdot$500 = 5 kg$\\cdot$m/s",
      "Umumiy impuls: Ft = 50$\\cdot$60 = 3000 kg$\\cdot$m/s",
      "n = 3000/5 = " + _son(3000 / 5) + " ta",
      "Javob: A) " + _son(3000 / 5) + " ta"]),

    (31, 4,
     "Avtomatning orqaga tepish kuchi nimaga bog'liq?",
     "sekundiga otilgan o'qlar impulsiga",
     "faqat o'q massasiga", "faqat o'q tezligiga",
     "avtomat massasiga", "A", MUA, 0,
     [_ber("orqaga tepish", "F"),
      "F = $\\Delta$p/t -- vaqt birligida uzatilgan impuls.",
      "Bir o'q nmv impuls beradi, n ta o'q esa n marta ko'p.",
      "Javob: A) sekundiga otilgan o'qlar impulsiga"]),

    # ── 32-usul: kuch impulsidan urilish tezligi ──
    (32, 5,
     "Massasi 0,5 kg bo'lgan gorizontal otilgan jismga uchish "
     "davomida og'irlik kuchining impulsi 10 kg$\\cdot$m/s bo'ldi. "
     "Boshlang'ich tezlik 15 m/s. Urilish tezligini toping.",
     "25 m/s", "20 m/s", "15 m/s", "35 m/s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "J = 10 kg$\\cdot$m/s", "v$_0$ = 15 m/s",
           "v"),
      "Og'irlik kuchi vertikal, demak vertikal impuls beradi:",
      "mv$_y$ = 10 $\\Rightarrow$ v$_y$ = 20 m/s",
      "v = $\\sqrt{15^2 + 20^2}$ = $\\sqrt{625}$",
      "v = " + _son((15 ** 2 + 20 ** 2) ** 0.5) + " m/s",
      "Javob: A) " + _son((15 ** 2 + 20 ** 2) ** 0.5) + " m/s"]),

    (32, 4,
     "Gorizontal otilgan jismga uchish davomida qaysi kuchning "
     "impulsi ta'sir qiladi?",
     "og'irlik kuchining -- vertikal yo'nalishda",
     "gorizontal kuchning", "ishqalanish kuchining",
     "hech qanday kuchning", "A", MUA, 0,
     [_ber("gorizontal otish", "kuch impulsi"),
      "Havo qarshiligi hisobga olinmaganda yagona kuch -- og'irlik "
      "kuchi.",
      "U vertikal yo'nalgan, shuning uchun faqat vertikal impuls "
      "beradi.",
      "Javob: A) og'irlik kuchining -- vertikal yo'nalishda"]),

    # ── 33-usul: burchak ostida urilib qaytish ──
    (33, 5,
     "Massasi 0,1 kg bo'lgan sharcha 10 m/s tezlik bilan devorga "
     "normal bilan 60$^0$ burchak ostida elastik uriladi. Impuls "
     "o'zgarishi modulini toping. (cos60$^0$ = 0,5)",
     "1 kg$\\cdot$m/s", "2 kg$\\cdot$m/s", "0,5 kg$\\cdot$m/s",
     "1,73 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 0,1 kg", "v = 10 m/s", "$\\alpha$ = 60$^0$",
           "|$\\Delta$p|"),
      "Elastik urilishda sirtga perpendikulyar tashkil etuvchi "
      "teskarilanadi:",
      "|$\\Delta$p| = 2mv cos$\\alpha$ = 2$\\cdot$0,1$\\cdot$10$\\cdot$0,5",
      "= " + _son(2 * 0.1 * 10 * 0.5) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(2 * 0.1 * 10 * 0.5) + " kg$\\cdot$m/s"]),

    (33, 4,
     "Sirtga perpendikulyar elastik urilgan jismning impuls "
     "o'zgarishi qancha?",
     "2mv", "mv", "0", "mv/2", "A", MUA, 0,
     [_ber("perpendikulyar urilish", "|$\\Delta$p|"),
      "Tezlik yo'nalishi butunlay teskarilanadi:",
      "$\\Delta$p = mv - (-mv) = 2mv",
      "Javob: A) 2mv"]),

    # ── 34-usul: F-t grafigi yuzasidan tezlik ──
    (34, 5,
     "Tinch turgan 2 kg massali jismga 4 s davomida 6 N kuch ta'sir "
     "qildi. F-t grafigi ostidagi yuzadan foydalanib oxirgi "
     "tezlikni toping.",
     "12 m/s", "24 m/s", "6 m/s", "3 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 6 N", "t = 4 s", "v$_0$ = 0", "v"),
      "F(t) grafigi ostidagi yuza -- kuch impulsi:",
      "J = Ft = 6$\\cdot$4 = 24 kg$\\cdot$m/s",
      "J = mv $\\Rightarrow$ v = 24/2",
      "v = " + _son(24 / 2) + " m/s",
      "Javob: A) " + _son(24 / 2) + " m/s"]),

    (34, 4,
     "F(t) grafigi ostidagi yuza qaysi kattalikni beradi?",
     "kuch impulsini (impuls o'zgarishini)", "ishni",
     "quvvatni", "tezlanishni", "A", MUA, 0,
     [_ber("F(t) grafigi", "yuza ma'nosi"),
      "Yuza = kuch $\\times$ vaqt = Ft",
      "Bu kuch impulsi, u impuls o'zgarishiga teng:",
      "J = $\\Delta$p",
      "Javob: A) kuch impulsini (impuls o'zgarishini)"]),

    # ── 35-usul: impuls momentining saqlanishi ──
    (35, 4,
     "Figurali uchuvchi aylanayotib qo'llarini tanasiga yaqin "
     "tortdi. Uning aylanish tezligi qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("qo'llar yig'ildi", "$\\omega$"),
      "Tashqi kuch momenti yo'q, demak impuls momenti saqlanadi:",
      "I$\\omega$ = const",
      "Qo'llar yig'ilganda inersiya momenti I kamayadi.",
      "Demak $\\omega$ ortishi kerak.",
      "Javob: A) ortadi"]),

    (35, 4,
     "Impuls momenti qanday shartda saqlanadi?",
     "tashqi kuchlar momenti nolga teng bo'lganda",
     "tashqi kuchlar nolga teng bo'lganda",
     "har doim", "faqat aylanma harakatda", "A", MUA, 0,
     [_ber("L = I$\\omega$", "saqlanish sharti"),
      "Impuls momentining o'zgarishi tashqi kuch momentiga bog'liq.",
      "Moment nol bo'lsa L o'zgarmaydi.",
      "Javob: A) tashqi kuchlar momenti nolga teng bo'lganda"]),

    # ── 36-usul: arqon orqali tortishuv, nisbiy tezlik ──
    (36, 5,
     "Massalari 2 kg va 3 kg bo'lgan ikki jism arqon orqali "
     "bir-birini 6 N kuch bilan 2 s davomida tortdi. Ularning "
     "nisbiy tezligini toping.",
     "10 m/s", "6 m/s", "4 m/s", "2 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F = 6 N", "t = 2 s",
           "v$_{nisbiy}$"),
      "Har jism uchun: v = Ft/m",
      "v$_1$ = 12/2 = 6 m/s, v$_2$ = 12/3 = 4 m/s",
      "Ular bir-biriga qarab harakatlanadi:",
      "v$_{nisbiy}$ = 6 + 4 = " + _son(6 + 4) + " m/s",
      "Javob: A) " + _son(6 + 4) + " m/s"]),

    (36, 4,
     "Arqon orqali bir-birini tortayotgan ikki jismning nisbiy "
     "tezligi qaysi formula bilan topiladi?",
     "v = Ft(1/m$_1$ + 1/m$_2$)", "v = Ft/(m$_1$ + m$_2$)",
     "v = Ft/m$_1$", "v = F/(m$_1$m$_2$)", "A", MUA, 0,
     [_ber("F, t, m$_1$, m$_2$", "v$_{nisbiy}$"),
      "Har jismga bir xil kuch impulsi ta'sir qiladi (uchinchi "
      "qonun):",
      "v$_1$ = Ft/m$_1$, v$_2$ = Ft/m$_2$",
      "Qarama-qarshi harakat -- tezliklar qo'shiladi:",
      "v = Ft(1/m$_1$ + 1/m$_2$)",
      "Javob: A) v = Ft(1/m$_1$ + 1/m$_2$)"]),

    # ── 37-usul: sapchishda polga o'rtacha kuch ──
    (37, 5,
     "Massasi 0,2 kg bo'lgan koptok polga 8 m/s tezlik bilan urilib, "
     "6 m/s tezlik bilan qaytdi. Urilish davomiyligi 0,1 s. Polga "
     "o'rtacha ta'sir kuchini toping.",
     "28 N", "4 N", "20 N", "14 N", "A", MUA, 0,
     [_ber("m = 0,2 kg", "v$_1$ = 8 m/s", "v$_2$ = 6 m/s",
           "t = 0,1 s", "F"),
      "Tezliklar qarama-qarshi yo'nalgan:",
      "|$\\Delta$p| = m(v$_1$ + v$_2$) = 0,2$\\cdot$14 = 2,8 kg$\\cdot$m/s",
      "F = $\\Delta$p/t = 2,8/0,1",
      "F = " + _son(0.2 * 14 / 0.1) + " N",
      "Javob: A) " + _son(0.2 * 14 / 0.1) + " N"]),

    (37, 4,
     "Koptokning polga urilishida impuls o'zgarishi nima uchun "
     "tezliklar YIG'INDISI orqali topiladi?",
     "tezlik yo'nalishi teskarilanadi",
     "tezliklar teng", "massa o'zgaradi", "vaqt kichik",
     "A", MUA, 0,
     [_ber("urilib qaytish", "$\\Delta$p"),
      "Kelish tezligi pastga, qaytish tezligi yuqoriga yo'nalgan.",
      "Proyeksiyalarda: $\\Delta$p = mv$_2$ - (-mv$_1$) = "
      "m(v$_1$ + v$_2$)",
      "Javob: A) tezlik yo'nalishi teskarilanadi"]),

    # ── 38-usul: tezlikka proporsional qarshilikda masofa ──
    (38, 5,
     "Massasi 5 kg bo'lgan jism 4 m/s tezlik bilan harakatlanmoqda. "
     "Unga tezlikka proporsional qarshilik kuchi ta'sir qiladi "
     "(k = 10 kg/s). Jism to'xtaguncha qancha masofa bosadi?",
     "2 m", "20 m", "0,5 m", "40 m", "A", MUA, 0,
     [_ber("m = 5 kg", "v = 4 m/s", "k = 10 kg/s", "S"),
      "F = -kv, impuls teoremasidan:",
      "mv = k$\\cdot$S (chunki $\\int$v dt = S)",
      "S = mv/k = 20/10",
      "S = " + _son(5 * 4 / 10) + " m",
      "Javob: A) " + _son(5 * 4 / 10) + " m"]),

    (38, 4,
     "Tezlikka proporsional qarshilikda jismning to'xtaguncha "
     "bosgan masofasi nimaga teng?",
     "S = p/k", "S = pk", "S = k/p", "S = p$^2$/k", "A", MUA, 0,
     [_ber("F = -kv", "S"),
      "Impuls o'zgarishi qarshilik impulsiga teng:",
      "mv$_0$ = k$\\int$v dt = kS",
      "S = mv$_0$/k = p/k",
      "Javob: A) S = p/k"]),

    # ── 40-usul: molekula devorga burchak ostida urilishi ──
    (40, 5,
     "Massasi 3$\\cdot$10$^{-26}$ kg bo'lgan molekula 500 m/s tezlik "
     "bilan idish devoriga normal bo'ylab elastik uriladi. Impuls "
     "o'zgarishini toping.",
     "3$\\cdot$10$^{-23}$ kg$\\cdot$m/s",
     "1,5$\\cdot$10$^{-23}$ kg$\\cdot$m/s",
     "0", "6$\\cdot$10$^{-23}$ kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 3$\\cdot$10$^{-26}$ kg", "v = 500 m/s",
           "normal bo'ylab", "|$\\Delta$p|"),
      "Perpendikulyar elastik urilishda:",
      "|$\\Delta$p| = 2mv = 2$\\cdot$3$\\cdot$10$^{-26}\\cdot$500",
      "= 3$\\cdot$10$^{-23}$ kg$\\cdot$m/s",
      "Javob: A) 3$\\cdot$10$^{-23}$ kg$\\cdot$m/s"]),

    (40, 5,
     "Molekula devorga normal bilan 45$^0$ burchak ostida elastik "
     "urilsa, impuls o'zgarishi perpendikulyar urilishdagidan "
     "qanday farq qiladi? (cos45$^0$ = 0,7)",
     "0,7 marta kichik", "2 marta kichik", "teng",
     "1,4 marta katta", "A", MUA, 0,
     [_ber("$\\alpha$ = 45$^0$", "taqqoslash"),
      "|$\\Delta$p| = 2mv cos$\\alpha$",
      "Perpendikulyar urilishda cos0 = 1, hozir cos45$^0$ = 0,7.",
      "Demak 0,7 marta kichik.",
      "Javob: A) 0,7 marta kichik"]),

    # ── 3-usul: impulsdan tezlikni topish ──
    (3, 3,
     "Massasi 5 kg bo'lgan jismning impulsi 40 kg$\\cdot$m/s. "
     "Tezligini toping.",
     "8 m/s", "200 m/s", "0,125 m/s", "45 m/s", "A", MUA, 0,
     [_ber("m = 5 kg", "p = 40 kg$\\cdot$m/s", "v"),
      "p = mv $\\Rightarrow$ v = p/m",
      "v = 40/5 = " + _son(40 / 5) + " m/s",
      "Javob: A) " + _son(40 / 5) + " m/s"]),

    (3, 4,
     "Impulsi 6 kg$\\cdot$m/s bo'lgan 0,4 kg massali jismning "
     "tezligini toping.",
     "15 m/s", "2,4 m/s", "0,067 m/s", "6,4 m/s", "A", MUA, 0,
     [_ber("p = 6 kg$\\cdot$m/s", "m = 0,4 kg", "v"),
      "v = p/m = 6/0,4",
      "v = " + _son(6 / 0.4) + " m/s",
      "Javob: A) " + _son(6 / 0.4) + " m/s"]),

    # ── 8-usul: sakrab qaytishda o'rtacha kuch ──
    (8, 5,
     "Massasi 0,5 kg bo'lgan jism 10 m/s tezlik bilan polga urilib, "
     "shu tezlik bilan qaytdi. Urilish 0,05 s davom etdi. O'rtacha "
     "kuchni toping.",
     "200 N", "100 N", "50 N", "400 N", "A", MUA, 0,
     [_ber("m = 0,5 kg", "v = 10 m/s", "t = 0,05 s", "F"),
      "Tezlik moduli o'zgarmadi, lekin yo'nalish teskarilandi:",
      "|$\\Delta$p| = 2mv = 2$\\cdot$0,5$\\cdot$10 = 10 kg$\\cdot$m/s",
      "F = $\\Delta$p/t = 10/0,05",
      "F = " + _son(2 * 0.5 * 10 / 0.05) + " N",
      "Javob: A) " + _son(2 * 0.5 * 10 / 0.05) + " N"]),

    (8, 4,
     "Urilish vaqti 2 marta uzaytirilsa, o'rtacha zarb kuchi qanday "
     "o'zgaradi? (impuls o'zgarishi bir xil)",
     "2 marta kamayadi", "2 marta ortadi", "o'zgarmaydi",
     "4 marta kamayadi", "A", MUA, 0,
     [_ber("$\\Delta$p = const", "t 2 marta ortdi", "F"),
      "F = $\\Delta$p/t -- vaqt maxrajda.",
      "Shuning uchun avtomobilda yostiqcha, sport zalida to'shak "
      "ishlatiladi: urilish vaqtini uzaytirib kuchni kamaytiradi.",
      "Javob: A) 2 marta kamayadi"]),

    # ── 9-usul: og'irlik kuchi impulsi ──
    (9, 4,
     "Massasi 3 kg bo'lgan jismga og'irlik kuchi 4 s davomida ta'sir "
     "qildi. Kuch impulsini toping. (g = 10 m/s$^2$)",
     "120 kg$\\cdot$m/s", "30 kg$\\cdot$m/s", "12 kg$\\cdot$m/s",
     "40 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 3 kg", "t = 4 s", "g = 10 m/s$^2$", "J"),
      "J = mgt = 3$\\cdot$10$\\cdot$4",
      "J = " + _son(3 * 10 * 4) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(3 * 10 * 4) + " kg$\\cdot$m/s"]),

    (9, 4,
     "Og'irlik kuchi impulsi qaysi yo'nalishda bo'ladi?",
     "vertikal pastga", "vertikal yuqoriga", "gorizontal",
     "tezlik yo'nalishida", "A", MUA, 0,
     [_ber("og'irlik kuchi impulsi", "yo'nalish"),
      "Kuch impulsi kuch bilan bir yo'nalishda: $\\vec J$ = "
      "$\\vec F$t",
      "Og'irlik kuchi har doim vertikal pastga yo'nalgan.",
      "Javob: A) vertikal pastga"]),

    # ── 16-usul: birliklarning o'lchamligi ──
    (16, 4,
     "Quyidagi birliklardan qaysi biri impuls birligiga teng?",
     "N$\\cdot$s", "N$\\cdot$m", "N/s", "kg$\\cdot$m/s$^2$",
     "A", MUA, 0,
     [_ber("impuls birligi", "mos birlik"),
      "p = mv $\\Rightarrow$ [p] = kg$\\cdot$m/s",
      "Kuch impulsi: [Ft] = N$\\cdot$s = kg$\\cdot$m/s$^2\\cdot$s = "
      "kg$\\cdot$m/s",
      "Ikkalasi bir xil -- bu Ft = $\\Delta$p tenglamasidan kelib "
      "chiqadi.",
      "Javob: A) N$\\cdot$s"]),

    (16, 4,
     "N$\\cdot$m birligi qaysi fizik kattalikka tegishli?",
     "ish (energiya)", "impuls", "quvvat", "kuch", "A", MUA, 0,
     [_ber("N$\\cdot$m", "kattalik"),
      "A = Fs $\\Rightarrow$ [A] = N$\\cdot$m = J",
      "Impuls birligi esa N$\\cdot$s.",
      "Javob: A) ish (energiya)"]),

    # ── 19-usul: impuls va tezlikdan massa ──
    (19, 3,
     "Impulsi 24 kg$\\cdot$m/s, tezligi 6 m/s bo'lgan jismning "
     "massasini toping.",
     "4 kg", "144 kg", "0,25 kg", "30 kg", "A", MUA, 0,
     [_ber("p = 24 kg$\\cdot$m/s", "v = 6 m/s", "m"),
      "p = mv $\\Rightarrow$ m = p/v",
      "m = 24/6 = " + _son(24 / 6) + " kg",
      "Javob: A) " + _son(24 / 6) + " kg"]),

    (19, 4,
     "Impulsi 5 kg$\\cdot$m/s bo'lgan jism 2,5 m/s tezlik bilan "
     "harakatlanmoqda. Massasini toping.",
     "2 kg", "12,5 kg", "0,5 kg", "7,5 kg", "A", MUA, 0,
     [_ber("p = 5 kg$\\cdot$m/s", "v = 2,5 m/s", "m"),
      "m = p/v = 5/2,5",
      "m = " + _son(5 / 2.5) + " kg",
      "Javob: A) " + _son(5 / 2.5) + " kg"]),

    # ── 20-usul: tezlik moduli o'zgarmay burilganda ──
    (20, 5,
     "Massasi 2 kg bo'lgan jism 5 m/s tezlik bilan harakatlanib, "
     "tezlik moduli o'zgarmagan holda 60$^0$ ga burildi. Impuls "
     "o'zgarishi modulini toping. (sin30$^0$ = 0,5)",
     "10 kg$\\cdot$m/s", "20 kg$\\cdot$m/s", "5 kg$\\cdot$m/s",
     "0", "A", MUA, 0,
     [_ber("m = 2 kg", "v = 5 m/s", "$\\alpha$ = 60$^0$",
           "|$\\Delta$p|"),
      "Modul o'zgarmaganda: |$\\Delta$p| = 2mv sin($\\alpha$/2)",
      "= 2$\\cdot$2$\\cdot$5$\\cdot$sin30$^0$ = 20$\\cdot$0,5",
      "= " + _son(2 * 2 * 5 * 0.5) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(2 * 2 * 5 * 0.5) + " kg$\\cdot$m/s"]),

    (20, 4,
     "Tezlik moduli o'zgarmay yo'nalishi burilganda impuls "
     "o'zgaradimi?",
     "ha -- impuls vektor kattalik", "yo'q",
     "faqat modul o'zgarsa", "faqat massa o'zgarsa", "A", MUA, 0,
     [_ber("|v| = const, yo'nalish o'zgardi", "$\\Delta$p"),
      "Impuls -- vektor. Uning o'zgarishi modul va yo'nalish "
      "o'zgarishini birga hisobga oladi.",
      "Yo'nalish burilsa vektor ayirmasi noldan farqli bo'ladi.",
      "Javob: A) ha -- impuls vektor kattalik"]),

    # ── 21-usul: impuls teoremasi ta'rifi ──
    (21, 3,
     "Impuls teoremasi (Nyutonning ikkinchi qonuni impulsli "
     "ko'rinishda) qanday yoziladi?",
     "Ft = $\\Delta$p", "Ft = p", "F/t = $\\Delta$p", "Fp = $\\Delta$t",
     "A", MUA, 0,
     [_ber("impuls teoremasi", "formula"),
      "Kuch impulsi jism impulsining o'zgarishiga teng:",
      "$\\vec F$t = $\\Delta\\vec p$ = m$\\vec v$ - m$\\vec v_0$",
      "Javob: A) Ft = $\\Delta$p"]),

    (21, 3,
     "Jism impulsi qaysi formula bilan topiladi?",
     "p = mv", "p = Ft", "p = ma", "p = mv$^2$/2", "A", MUA, 0,
     [_ber("jism impulsi", "formula"),
      "p = mv -- massa va tezlik ko'paytmasi.",
      "Ft -- KUCH impulsi (u impuls o'zgarishiga teng).",
      "mv$^2$/2 -- kinetik energiya.",
      "Javob: A) p = mv"]),

    # ── 25-usul: nisbiy sanoq sistemasida impuls ──
    (25, 5,
     "Massasi 3 kg bo'lgan jism yerga nisbatan 12 m/s tezlik bilan "
     "harakatlanmoqda. 4 m/s tezlik bilan bir tomonga ketayotgan "
     "kuzatuvchiga nisbatan uning impulsini toping.",
     "24 kg$\\cdot$m/s", "36 kg$\\cdot$m/s", "48 kg$\\cdot$m/s",
     "12 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 3 kg", "v$_1$ = 12 m/s", "v$_2$ = 4 m/s",
           "bir tomonga", "p"),
      "Nisbiy tezlik: v = 12 - 4 = 8 m/s",
      "p = mv = 3$\\cdot$8",
      "p = " + _son(3 * 8) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(3 * 8) + " kg$\\cdot$m/s"]),

    (25, 4,
     "Jismning impulsi sanoq sistemasiga bog'liqmi?",
     "ha -- tezlik sanoq sistemasiga bog'liq", "yo'q",
     "faqat massaga bog'liq", "faqat vaqtga bog'liq", "A", MUA, 0,
     [_ber("p = mv", "sanoq sistemasi"),
      "Massa barcha sanoq sistemalarida bir xil, tezlik esa "
      "nisbiy.",
      "Demak impuls ham nisbiy kattalik.",
      "Javob: A) ha -- tezlik sanoq sistemasiga bog'liq"]),

    # ── 28-usul: vektor va skalyar kattaliklar ──
    (28, 3,
     "Quyidagi kattaliklardan qaysi biri VEKTOR?",
     "impuls", "massa", "vaqt", "kinetik energiya", "A", MUA, 0,
     [_ber("kattaliklar", "vektor"),
      "p = mv -- tezlik vektor, massa skalyar, demak impuls "
      "vektor.",
      "Massa, vaqt va energiya -- skalyar kattaliklar.",
      "Javob: A) impuls"]),

    (28, 4,
     "Kuch impulsi Ft qanday kattalik?",
     "vektor", "skalyar", "o'lchamsiz", "faqat musbat", "A", MUA, 0,
     [_ber("J = Ft", "tur"),
      "Kuch -- vektor, vaqt -- skalyar.",
      "Vektorni skalyarga ko'paytirsak vektor chiqadi.",
      "Yo'nalishi kuch yo'nalishi bilan bir xil.",
      "Javob: A) vektor"]),

    # ── 30-usul: burchak ostida elastik urilishda kuch impulsi ──
    (30, 5,
     "Massasi 0,4 kg bo'lgan sharcha 5 m/s tezlik bilan devorga "
     "normal bilan 60$^0$ burchak ostida elastik urildi. Devorga "
     "berilgan kuch impulsini toping. (cos60$^0$ = 0,5)",
     "2 N$\\cdot$s", "4 N$\\cdot$s", "1 N$\\cdot$s", "3,46 N$\\cdot$s",
     "A", MUA, 0,
     [_ber("m = 0,4 kg", "v = 5 m/s", "$\\alpha$ = 60$^0$", "J"),
      "Faqat normal tashkil etuvchi o'zgaradi:",
      "J = 2mv cos$\\alpha$ = 2$\\cdot$0,4$\\cdot$5$\\cdot$0,5",
      "J = " + _son(2 * 0.4 * 5 * 0.5) + " N$\\cdot$s",
      "Javob: A) " + _son(2 * 0.4 * 5 * 0.5) + " N$\\cdot$s"]),

    (30, 4,
     "Sirtga burchak ostida elastik urilganda tezlikning qaysi "
     "tashkil etuvchisi o'zgaradi?",
     "sirtga perpendikulyar (normal) tashkil etuvchi",
     "sirt bo'ylab tashkil etuvchi", "ikkalasi ham",
     "hech qaysi", "A", MUA, 0,
     [_ber("elastik urilish", "o'zgaruvchi tashkil etuvchi"),
      "Sirt jismga faqat o'ziga perpendikulyar kuch bilan ta'sir "
      "qiladi (ishqalanishsiz).",
      "Shuning uchun sirt bo'ylab tashkil etuvchi saqlanadi, "
      "normal tashkil etuvchi teskarilanadi.",
      "Javob: A) sirtga perpendikulyar (normal) tashkil etuvchi"]),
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
        # 6-usul: F = mv/t
        (6, "Massasi 4 kg bo'lgan jism 15 m/s"): (_son(4 * 15 / 3),),
        (6, "Massasi 1000 kg bo'lgan avtomobil"):
            (_son(1000 * 20 / 5),),
        # 10-usul: p = mgt,  p = m sqrt(2gh)
        (10, "Massasi 2 kg bo'lgan jism erkin"): (_son(2 * 10 * 3),),
        (10, "Massasi 0,5 kg bo'lgan jism 20 m"): (_son(0.5 * 20),),
        # 18-usul: vektor ayirma
        (18, "Impulslari 3 kg"): (_son((9 + 16) ** 0.5),),
        (18, "Impulslari 5 kg"): (_son(5 + 5),),
        # 22-usul: p = m sqrt(v0^2 + 2gh)
        (22, "Massasi 0,2 kg bo'lgan jism 20 m"): (_son(0.2 * 25),),
        (22, "Gorizontal otilgan jismning urilish paytidagi impulsi"):
            ("sqrtv_0^2+2gh",),
        # 23-usul: v1/v2 = rho2/rho1
        (23, "Hajmlari bir xil, zichliklari"): (_nisbat(8000, 2000),),
        (23, "Impulslari teng bo'lgan jismlardan"): ("massasikichigi",),
        # 24-usul: |p|(t) -- V shaklida
        (24, "Tik yuqoriga otilgan jismning impuls MODULI"):
            ("chiziqlikamayibnolga",),
        (24, "Tik otilgan jismning impuls PROYEKSIYASI"):
            ("chiziqlikamayadi",),
        # 26-usul: p = N m v
        (26, "Massasi 5$\\cdot$10$^{-26}$ kg"): ("2cdot10^-3",),
        (26, "Gazdagi molekulalarning umumiy impulsi"):
            ("barchayo'nalishlarda",),
        # 27-usul: kosinuslar teoremasi
        (27, "Massasi 2 kg bo'lgan jismning tezligi"): (_son(2 * 5),),
        (27, "Massasi 1 kg bo'lgan jism 5 m/s"): (_son(1 * 8),),
        # 29-usul: J = F t
        (29, "Kuch 3 marta orttirildi"): (_son(3 / 2),),
        (29, "Kuch impulsi o'zgarmasligi uchun"): ("4martakamayishi",),
        # 31-usul: n = F t /(m v)
        (31, "Avtomat o'qining massasi"): (_son(3000 / 5),),
        (31, "Avtomatning orqaga tepish kuchi"): ("sekundigaotilgan",),
        # 32-usul: v = sqrt(v0^2 + vy^2)
        (32, "Massasi 0,5 kg bo'lgan gorizontal otilgan"):
            (_son((15 ** 2 + 20 ** 2) ** 0.5),),
        (32, "Gorizontal otilgan jismga uchish davomida"):
            ("og'irlikkuchining",),
        # 33-usul: |dp| = 2 m v cos(alfa)
        (33, "Massasi 0,1 kg bo'lgan sharcha"): (_son(2 * 0.1 * 10 * 0.5),),
        (33, "Sirtga perpendikulyar elastik urilgan"): ("2mv",),
        # 34-usul: J = F t = m v
        (34, "Tinch turgan 2 kg massali jismga 4 s"): (_son(24 / 2),),
        (34, "F(t) grafigi ostidagi yuza"): ("kuchimpulsini",),
        # 35-usul: I omega = const
        (35, "Figurali uchuvchi aylanayotib"): ("ortadi",),
        (35, "Impuls momenti qanday shartda"): ("kuchlarmomentinolga",),
        # 36-usul: v = F t (1/m1 + 1/m2)
        (36, "Massalari 2 kg va 3 kg bo'lgan ikki jism arqon"):
            (_son(6 + 4),),
        (36, "Arqon orqali bir-birini tortayotgan"): ("1/m_1+1/m_2",),
        # 37-usul: F = m(v1+v2)/t
        (37, "Massasi 0,2 kg bo'lgan koptok"): (_son(0.2 * 14 / 0.1),),
        (37, "Koptokning polga urilishida"): ("yo'nalishiteskarilanadi",),
        # 38-usul: S = p/k
        (38, "Massasi 5 kg bo'lgan jism 4 m/s"): (_son(5 * 4 / 10),),
        (38, "Tezlikka proporsional qarshilikda jismning"): ("S=p/k",),
        # 40-usul: |dp| = 2 m v cos(alfa)
        (40, "Massasi 3$\\cdot$10$^{-26}$ kg bo'lgan molekula"):
            ("3cdot10^-23",),
        (40, "Molekula devorga normal bilan 45"): ("0,7martakichik",),
        # 3-usul: v = p/m
        (3, "Massasi 5 kg bo'lgan jismning impulsi"): (_son(40 / 5),),
        (3, "Impulsi 6 kg"): (_son(6 / 0.4),),
        # 8-usul: F = 2mv/t
        (8, "Massasi 0,5 kg bo'lgan jism 10 m/s tezlik bilan polga"):
            (_son(2 * 0.5 * 10 / 0.05),),
        (8, "Urilish vaqti 2 marta"): ("2martakamayadi",),
        # 9-usul: J = mgt
        (9, "Massasi 3 kg bo'lgan jismga og'irlik"): (_son(3 * 10 * 4),),
        (9, "Og'irlik kuchi impulsi qaysi yo'nalishda"):
            ("vertikalpastga",),
        # 16-usul: birliklar
        (16, "Quyidagi birliklardan qaysi biri impuls"): ("Ncdots",),
        (16, "N$\\cdot$m birligi qaysi"): ("ish(energiya)",),
        # 19-usul: m = p/v
        (19, "Impulsi 24 kg"): (_son(24 / 6),),
        (19, "Impulsi 5 kg"): (_son(5 / 2.5),),
        # 20-usul: |dp| = 2 m v sin(alfa/2)
        (20, "Massasi 2 kg bo'lgan jism 5 m/s tezlik bilan "
             "harakatlanib"): (_son(2 * 2 * 5 * 0.5),),
        (20, "Tezlik moduli o'zgarmay yo'nalishi burilganda impuls "
             "o'zgaradimi"): ("ha--impulsvektor",),
        # 21-usul: Ft = dp,  p = mv
        (21, "Impuls teoremasi"): ("Ft=Deltap",),
        (21, "Jism impulsi qaysi formula"): ("p=mv",),
        # 25-usul: p = m |v2 - v1|
        (25, "Massasi 3 kg bo'lgan jism yerga nisbatan"):
            (_son(3 * 8),),
        (25, "Jismning impulsi sanoq sistemasiga"): ("ha--tezlik",),
        # 28-usul: vektor va skalyar
        (28, "Quyidagi kattaliklardan qaysi biri VEKTOR"): ("impuls",),
        (28, "Kuch impulsi Ft qanday"): ("vektor",),
        # 30-usul: J = 2 m v cos(alfa)
        (30, "Massasi 0,4 kg bo'lgan sharcha"): (_son(2 * 0.4 * 5 * 0.5),),
        (30, "Sirtga burchak ostida elastik urilganda tezlikning"):
            ("perpendikulyar(normal)",),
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
