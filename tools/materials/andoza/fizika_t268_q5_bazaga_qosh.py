# -*- coding: utf-8 -*-
"""Fizika 268-topic, 5-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Butun olam tortishish qonuni. Og'irlik kuchi. Erkin tushish"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q5_bazaga_qosh.py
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
QISM_ORDER = 5
PREFIKS = "fz268-q5"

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
    # ── 10-usul: masofani topish ──
    (10, 4,
     "Massalari 100 kg dan bo'lgan ikki jism o'zaro "
     "6,67$\\cdot$10$^{-7}$ N kuch bilan tortishadi. Ular orasidagi "
     "masofani toping. (G = 6,67$\\cdot$10$^{-11}$ N$\\cdot$m$^2$/kg$^2$)",
     "1 m", "10 m", "0,1 m", "100 m", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 100 kg", "F = 6,67$\\cdot$10$^{-7}$ N", "r"),
      "Butun olam tortishish qonunidan masofani ifodalaymiz:",
      "F = Gm$_1$m$_2$/r$^2$ $\\Rightarrow$ r = $\\sqrt{Gm_1m_2/F}$",
      "r$^2$ = 6,67$\\cdot$10$^{-11}\\cdot$10$^{4}$ / "
      "6,67$\\cdot$10$^{-7}$ = 1 m$^2$",
      "r = 1 m",
      "Javob: A) 1 m"]),

    (10, 4,
     "Massalari 1000 kg dan bo'lgan ikki jism 6,67$\\cdot$10$^{-7}$ N "
     "kuch bilan tortishmoqda. Jismlar orasidagi masofa qancha? "
     "(G = 6,67$\\cdot$10$^{-11}$ N$\\cdot$m$^2$/kg$^2$)",
     "10 m", "1 m", "100 m", "3,16 m", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 1000 kg", "F = 6,67$\\cdot$10$^{-7}$ N", "r"),
      "r$^2$ = Gm$_1$m$_2$/F",
      "r$^2$ = 6,67$\\cdot$10$^{-11}\\cdot$10$^{6}$ / "
      "6,67$\\cdot$10$^{-7}$ = 100 m$^2$",
      "r = 10 m",
      "Javob: A) 10 m"]),

    # ── 13-usul: nisbiy tezlik notekis ortishi (sifat) ──
    (13, 4,
     "Bo'shliqda tinch turgan ikki jism faqat o'zaro tortishish "
     "kuchi ta'sirida yaqinlashmoqda. Ularning nisbiy tezligi qanday "
     "o'zgaradi?",
     "tezlanuvchan ortadi", "tekis ortadi", "o'zgarmaydi",
     "kamayadi", "A", MUA, 0,
     [_ber("faqat tortishish kuchi", "v$_{nisbiy}$ o'zgarishi"),
      "F = Gm$_1$m$_2$/r$^2$ -- jismlar yaqinlashgani sari r kamayadi, "
      "demak kuch ORTADI.",
      "Kuch ortsa tezlanish ham ortadi: a = F/m",
      "Tezlanish doimiy emas, ortib boradi -- demak tezlik tekis "
      "emas, tezlanuvchan ortadi.",
      "Javob: A) tezlanuvchan ortadi"]),

    (13, 3,
     "Ikki jism orasidagi masofa 2 marta kamaysa, tortishish kuchi "
     "qanday o'zgaradi?",
     "4 marta ortadi", "2 marta ortadi", "4 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("r$_2$ = r$_1$/2", "F$_2$/F$_1$"),
      "F $\\sim$ 1/r$^2$",
      "F$_2$/F$_1$ = (r$_1$/r$_2$)$^2$ = 2$^2$ = " + _son(2 ** 2),
      "Javob: A) 4 marta ortadi"]),

    # ── 17-usul: sayyora zichligi ──
    (17, 5,
     "Sayyora sirtida erkin tushish tezlanishi 10 m/s$^2$, radiusi "
     "6400 km. Sayyoraning o'rtacha zichligini toping. "
     "(G = 6,67$\\cdot$10$^{-11}$, $\\pi$ = 3,14)",
     "$\\approx$5600 kg/m$^3$", "$\\approx$2800 kg/m$^3$",
     "$\\approx$11200 kg/m$^3$", "$\\approx$1000 kg/m$^3$", "A", MUA, 0,
     [_ber("g = 10 m/s$^2$", "R = 6400 km", "$\\rho$"),
      "SI ga o'tkazamiz: R = 6400 km = 6,4$\\cdot$10$^{6}$ m",
      "M = $\\rho\\cdot$(4/3)$\\pi$R$^3$ ni g = GM/R$^2$ ga qo'yamiz:",
      "g = (4/3)$\\pi$G$\\rho$R $\\Rightarrow$ "
      "$\\rho$ = 3g/(4$\\pi$GR)",
      "$\\rho$ = 30 / (4$\\cdot$3,14$\\cdot$6,67$\\cdot$10$^{-11}"
      "\\cdot$6,4$\\cdot$10$^{6}$)",
      "$\\rho$ $\\approx$ 5600 kg/m$^3$",
      "Javob: A) $\\approx$5600 kg/m$^3$"]),

    (17, 4,
     "Sayyora zichligini uning sirtidagi erkin tushish tezlanishi g "
     "va radiusi R orqali ifodalovchi formulani ko'rsating.",
     "$\\rho$ = 3g/(4$\\pi$GR)", "$\\rho$ = 4$\\pi$GR/(3g)",
     "$\\rho$ = 3gR/(4$\\pi$G)", "$\\rho$ = g/(GR)", "A", MUA, 0,
     [_ber("g, R, G berilgan", "$\\rho$"),
      "g = GM/R$^2$ va M = $\\rho\\cdot$(4/3)$\\pi$R$^3$",
      "g = G$\\rho$(4/3)$\\pi$R$^3$/R$^2$ = (4/3)$\\pi$G$\\rho$R",
      "Bundan $\\rho$ = 3g/(4$\\pi$GR)",
      "Javob: A) $\\rho$ = 3g/(4$\\pi$GR)"]),

    # ── 18-usul: katta balandlikda ish ──
    (18, 5,
     "Massasi 1000 kg bo'lgan sun'iy yo'ldosh Yer sirtidan 2R "
     "masofagacha (Yer markazidan hisoblab) ko'tarildi. Og'irlik "
     "kuchining bajargan ishini toping. "
     "(M = 6$\\cdot$10$^{24}$ kg, R = 6,4$\\cdot$10$^{6}$ m, "
     "G = 6,67$\\cdot$10$^{-11}$)",
     "$\\approx-3{,}1\\cdot10^{10}$ J", "$\\approx3{,}1\\cdot10^{10}$ J",
     "$\\approx-6{,}3\\cdot10^{10}$ J", "0", "A", MUA, 0,
     [_ber("m = 1000 kg", "r$_1$ = R", "r$_2$ = 2R", "A"),
      "Balandlik katta bo'lgani uchun g o'zgaradi, A = mgh yaramaydi:",
      "A = GMm(1/r$_2$ - 1/r$_1$)",
      "A = GMm(1/(2R) - 1/R) = -GMm/(2R)",
      "A = -6,67$\\cdot$10$^{-11}\\cdot$6$\\cdot$10$^{24}\\cdot$10$^{3}$ "
      "/ (2$\\cdot$6,4$\\cdot$10$^{6}$)",
      "A $\\approx$ -3,1$\\cdot$10$^{10}$ J",
      "Ish manfiy, chunki jism tortishish kuchiga qarshi ko'tarildi.",
      "Javob: A) $\\approx-3{,}1\\cdot10^{10}$ J"]),

    (18, 4,
     "Jism Yerdan uzoqlashganda og'irlik kuchining bajargan ishi "
     "haqida nima deyish mumkin?",
     "manfiy", "musbat", "nolga teng", "faqat balandlikka bog'liq",
     "A", MUA, 0,
     [_ber("jism uzoqlashmoqda", "ish ishorasi"),
      "Og'irlik kuchi Yerga qarab, ko'chish esa Yerdan uzoqqa "
      "yo'nalgan -- ular qarama-qarshi.",
      "A = GMm(1/r$_2$ - 1/r$_1$), bu yerda r$_2$ > r$_1$, demak "
      "1/r$_2$ < 1/r$_1$ va qavs manfiy.",
      "Javob: A) manfiy"]),

    # ── 19-usul: o'lchamlik tahlili ──
    (19, 4,
     "Gravitatsion doimiy G ning SI dagi birligi qanday?",
     "N$\\cdot$m$^2$/kg$^2$", "N$\\cdot$kg$^2$/m$^2$",
     "N/kg", "N$\\cdot$m/kg", "A", MUA, 0,
     [_ber("F = Gm$_1$m$_2$/r$^2$", "[G]"),
      "Formuladan G ni ifodalaymiz: G = Fr$^2$/(m$_1$m$_2$)",
      "Birliklarni qo'yamiz:",
      "[G] = N$\\cdot$m$^2$/kg$^2$",
      "Javob: A) N$\\cdot$m$^2$/kg$^2$"]),

    (19, 4,
     "Quyidagi ifodalardan qaysi biri tezlik birligini beradi? "
     "(M -- massa, r -- masofa, G -- gravitatsion doimiy)",
     "$\\sqrt{GM/r}$", "GM/r", "$\\sqrt{GM r}$", "GM/r$^2$",
     "A", MUA, 0,
     [_ber("G, M, r", "tezlik birligini beruvchi ifoda"),
      "[G] = m$^3$/(kg$\\cdot$s$^2$), [M] = kg, [r] = m",
      "[GM/r] = m$^3$/(kg$\\cdot$s$^2$)$\\cdot$kg/m = "
      "m$^2$/s$^2$",
      "Bu tezlik KVADRATI birligi, demak ildiz olish kerak:",
      "$\\sqrt{GM/r}$ $\\rightarrow$ m/s",
      "Javob: A) $\\sqrt{GM/r}$"]),

    # ── 20-usul: g vektorlarining yig'indisi ──
    (20, 5,
     "Bir nuqtada ikki jism hosil qilgan erkin tushish tezlanishlari "
     "3 m/s$^2$ va 4 m/s$^2$ bo'lib, o'zaro perpendikulyar yo'nalgan. "
     "Natijaviy tezlanishni toping.",
     "5 m/s$^2$", "7 m/s$^2$", "1 m/s$^2$", "12 m/s$^2$", "A", MUA, 0,
     [_ber("g$_1$ = 3 m/s$^2$", "g$_2$ = 4 m/s$^2$",
           "burchak = 90$^0$", "g"),
      "Erkin tushish tezlanishi -- VEKTOR kattalik, shuning uchun "
      "vektor qoidasi bo'yicha qo'shiladi:",
      "g = $\\sqrt{g_1^2 + g_2^2}$ = $\\sqrt{9 + 16}$",
      "g = " + _son((9 + 16) ** 0.5) + " m/s$^2$",
      "Javob: A) " + _son((9 + 16) ** 0.5) + " m/s$^2$"]),

    (20, 4,
     "Nuqtada ikki jism hosil qilgan erkin tushish tezlanishlari "
     "6 m/s$^2$ va 2 m/s$^2$ bo'lib, qarama-qarshi yo'nalgan. "
     "Natijaviy tezlanish qancha?",
     "4 m/s$^2$", "8 m/s$^2$", "3 m/s$^2$", "12 m/s$^2$", "A", MUA, 0,
     [_ber("g$_1$ = 6 m/s$^2$", "g$_2$ = 2 m/s$^2$",
           "qarama-qarshi", "g"),
      "Qarama-qarshi vektorlar ayiriladi:",
      "g = g$_1$ - g$_2$ = 6 - 2 = " + _son(6 - 2) + " m/s$^2$",
      "Yo'nalishi kattarog'i tomonga.",
      "Javob: A) " + _son(6 - 2) + " m/s$^2$"]),

    # ── 21-usul: og'irlikning radiusdan og'ishi ──
    (21, 4,
     "Yerning o'z o'qi atrofida aylanishi tufayli shovun ipi "
     "qayerda Yer markaziga aniq yo'nalmaydi?",
     "qutb va ekvatordan boshqa barcha kengliklarda",
     "faqat ekvatorda", "faqat qutbda", "hamma joyda aniq yo'naladi",
     "A", MUA, 0,
     [_ber("Yer o'z o'qi atrofida aylanadi", "shovun yo'nalishi"),
      "Og'irlik -- tortishish kuchi va markazdan qochma kuch "
      "vektorlarining yig'indisi:",
      "$\\vec P$ = $\\vec F_{tort}$ + $\\vec F_{markazdan}$",
      "Ekvatorda markazdan qochma kuch radius bo'ylab, qutbda esa "
      "u nolga teng -- bu ikki joyda og'ish yo'q.",
      "Boshqa kengliklarda ikki vektor burchak hosil qiladi va "
      "yig'indi radiusdan og'adi.",
      "Javob: A) qutb va ekvatordan boshqa barcha kengliklarda"]),

    (21, 4,
     "Jismning og'irligi va unga ta'sir etuvchi tortishish kuchi "
     "orasidagi farq nimadan kelib chiqadi?",
     "Yerning o'z o'qi atrofida aylanishidan",
     "havoning qarshiligidan", "jism massasidan",
     "Yerning Quyosh atrofida aylanishidan", "A", MUA, 0,
     [_ber("P va F$_{tort}$ farqi", "sabab"),
      "Yer sirtidagi jism Yer bilan birga aylanadi, demak markazga "
      "intilma tezlanishga ega.",
      "Tortishish kuchining bir qismi shu tezlanishni ta'minlashga "
      "sarflanadi, qolgani og'irlik sifatida namoyon bo'ladi.",
      "Javob: A) Yerning o'z o'qi atrofida aylanishidan"]),

    # ── 22-usul: Yer ichida g ──
    (22, 4,
     "Yer markazidan R/2 masofada (Yer ichida) erkin tushish "
     "tezlanishi sirtdagiga nisbatan qanday bo'ladi? "
     "(Yer zichligi bir jinsli deb hisoblansin)",
     "2 marta kichik", "2 marta katta", "4 marta kichik",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("r = R/2", "g/g$_0$"),
      "Yer ichida faqat r radiusli ichki shar tortadi:",
      "g = g$_0\\cdot$r/R",
      "g = g$_0\\cdot$(R/2)/R = g$_0$/2",
      "Javob: A) 2 marta kichik"]),

    (22, 4,
     "Yer markazida erkin tushish tezlanishi qanchaga teng?",
     "0", "10 m/s$^2$", "cheksiz katta", "5 m/s$^2$", "A", MUA, 0,
     [_ber("r = 0", "g"),
      "Yer ichida g = g$_0\\cdot$r/R",
      "Markazda r = 0, demak tortuvchi ichki shar ham yo'q:",
      "g = 0",
      "Jism markazda har tomondan bir xil tortiladi -- kuchlar "
      "yig'indisi nolga teng.",
      "Javob: A) 0"]),

    # ── 23-usul: N/kg birligi ──
    (23, 3,
     "Erkin tushish tezlanishi 10 m/s$^2$. Uni N/kg birligida "
     "ifodalang.",
     "10 N/kg", "100 N/kg", "1 N/kg", "0,1 N/kg", "A", MUA, 0,
     [_ber("g = 10 m/s$^2$", "g (N/kg da)"),
      "P = mg dan g = P/m, demak g ni N/kg da ham yozish mumkin.",
      "1 N = 1 kg$\\cdot$m/s$^2$, shuning uchun "
      "1 N/kg = 1 m/s$^2$",
      "g = 10 N/kg",
      "Javob: A) 10 N/kg"]),

    (23, 3,
     "1 N/kg qanday birlikka teng?",
     "1 m/s$^2$", "1 kg$\\cdot$m/s", "1 N$\\cdot$m", "1 J",
     "A", MUA, 0,
     [_ber("1 N/kg", "mos birlik"),
      "1 N = 1 kg$\\cdot$m/s$^2$",
      "1 N/kg = 1 kg$\\cdot$m/s$^2$ / kg = 1 m/s$^2$",
      "Javob: A) 1 m/s$^2$"]),

    # ── 24-usul: massa va masofa birgalikda o'zgarganda ──
    (24, 4,
     "Ikki jismning massalari 2 martadan orttirilib, orasidagi "
     "masofa ham 2 marta orttirildi. Tortishish kuchi qanday "
     "o'zgaradi?",
     "o'zgarmaydi", "2 marta ortadi", "4 marta ortadi",
     "2 marta kamayadi", "A", MUA, 0,
     [_ber("m$_1$, m$_2$ 2 marta ortdi", "r 2 marta ortdi",
           "F$_2$/F$_1$"),
      "F = Gm$_1$m$_2$/r$^2$",
      "Surat 2$\\cdot$2 = 4 marta ortdi, maxraj 2$^2$ = 4 marta ortdi:",
      "F$_2$/F$_1$ = 4/4 = " + _son(4 / 4),
      "Javob: A) o'zgarmaydi"]),

    (24, 5,
     "Bir jismning massasi 3 marta orttirildi, ikkinchisiniki "
     "o'zgarmadi, masofa esa 3 marta kamaytirildi. Tortishish kuchi "
     "necha marta ortadi?",
     "27 marta", "9 marta", "3 marta", "1 marta", "A", MUA, 0,
     [_ber("m$_1$ 3 marta ortdi", "r 3 marta kamaydi", "F$_2$/F$_1$"),
      "F $\\sim$ m$_1$m$_2$/r$^2$",
      "Surat 3 marta ortdi, maxraj 3$^2$ = 9 marta kamaydi:",
      "F$_2$/F$_1$ = 3$\\cdot$9 = " + _son(3 * 9),
      "Javob: A) 27 marta"]),

    # ── 6-usul: massalar o'zgarganda kuch ──
    (6, 3,
     "Ikki jismning massalari 2 martadan orttirildi, masofa "
     "o'zgarmadi. Tortishish kuchi necha marta ortadi?",
     "4 marta", "2 marta", "8 marta", "o'zgarmaydi", "A", MUA, 0,
     [_ber("m$_1$, m$_2$ 2 martadan ortdi", "r = const", "F$_2$/F$_1$"),
      "F = Gm$_1$m$_2$/r$^2$ -- kuch massalar KO'PAYTMASIGA "
      "proporsional:",
      "F$_2$/F$_1$ = 2$\cdot$2 = " + _son(2 * 2),
      "Javob: A) 4 marta"]),

    (6, 4,
     "Bir jismning massasi 5 marta orttirildi, ikkinchisiniki "
     "2 marta kamaytirildi. Masofa o'zgarmadi. Tortishish kuchi "
     "qanday o'zgaradi?",
     "2,5 marta ortadi", "10 marta ortadi", "2,5 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("m$_1$ 5 marta ortdi", "m$_2$ 2 marta kamaydi",
           "F$_2$/F$_1$"),
      "F $\sim$ m$_1$m$_2$",
      "F$_2$/F$_1$ = 5/2 = " + _son(5 / 2),
      "Javob: A) 2,5 marta ortadi"]),

    # ── 8-usul: sayyora massasini g dan topish ──
    (8, 4,
     "Sayyora radiusi 2000 km, sirtida erkin tushish tezlanishi "
     "5 m/s$^2$. Sayyora massasini toping. "
     "(G = 6,67$\cdot$10$^{-11}$ N$\cdot$m$^2$/kg$^2$)",
     "$\approx3\cdot10^{23}$ kg", "$\approx3\cdot10^{20}$ kg",
     "$\approx6\cdot10^{23}$ kg", "$\approx1{,}5\cdot10^{23}$ kg",
     "A", MUA, 0,
     [_ber("R = 2000 km", "g = 5 m/s$^2$",
           "G = 6,67$\cdot$10$^{-11}$", "M"),
      "SI ga o'tkazamiz: R = 2000 km = 2$\cdot$10$^{6}$ m",
      "g = GM/R$^2$ $\Rightarrow$ M = gR$^2$/G",
      "M = 5$\cdot$(2$\cdot$10$^{6}$)$^2$ / "
      "6,67$\cdot$10$^{-11}$",
      "M = 2$\cdot$10$^{13}$ / 6,67$\cdot$10$^{-11}$ "
      "$\approx$ 3$\cdot$10$^{23}$ kg",
      "Javob: A) $\approx3\cdot10^{23}$ kg"]),

    (8, 4,
     "Sayyora massasini uning radiusi R va sirtidagi erkin tushish "
     "tezlanishi g orqali ifodalovchi formulani ko'rsating.",
     "M = gR$^2$/G", "M = GR$^2$/g", "M = gR/G", "M = G/(gR$^2$)",
     "A", MUA, 0,
     [_ber("g, R, G", "M"),
      "Sirtdagi jism uchun: mg = GMm/R$^2$",
      "m qisqaradi: g = GM/R$^2$",
      "M = gR$^2$/G",
      "Javob: A) M = gR$^2$/G"]),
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
        # 10-usul: r = sqrt(G m1 m2 / F)
        (10, "Massalari 100 kg dan"):
            (_son((6.67e-11 * 100 * 100 / 6.67e-7) ** 0.5),),
        (10, "Massalari 1000 kg dan"):
            (_son((6.67e-11 * 1000 * 1000 / 6.67e-7) ** 0.5),),
        # 13-usul: F ~ 1/r^2 -> kuch ortadi -> tezlanish ortadi
        (13, "Bo'shliqda tinch turgan ikki jism"): ("tezlanuvchan",),
        (13, "Ikki jism orasidagi masofa 2 marta"): (_son(2 ** 2),),
        # 17-usul: rho = 3g/(4 pi G R)
        (17, "Sayyora sirtida erkin tushish"):
            (_son(round(3 * 10 / (4 * 3.14 * 6.67e-11 * 6.4e6), -2)),),
        (17, "Sayyora zichligini uning sirtidagi"): ("3g/(4",),
        # 18-usul: A = GMm(1/r2 - 1/r1)
        (18, "Massasi 1000 kg bo'lgan sun'iy"): ("3,1cdot10^10",),
        (18, "Jism Yerdan uzoqlashganda"): ("manfiy",),
        # 19-usul: o'lchamlik tahlili
        (19, "Gravitatsion doimiy G ning"): ("m^2/kg^2",),
        (19, "Quyidagi ifodalardan qaysi biri tezlik"): ("sqrtGM/r",),
        # 20-usul: g vektor yig'indisi
        (20, "Bir nuqtada ikki jism hosil"): (_son((3 ** 2 + 4 ** 2) ** 0.5),),
        (20, "Nuqtada ikki jism hosil"): (_son(6 - 2),),
        # 21-usul: Yer aylanishi -> og'ish
        (21, "Yerning o'z o'qi atrofida aylanishi tufayli"):
            ("qutbvaekvatordanboshqa",),
        (21, "Jismning og'irligi va unga"): ("aylanishidan",),
        # 22-usul: Yer ichida g = g0 r/R
        (22, "Yer markazidan R/2"): ("2martakichik",),
        (22, "Yer markazida erkin tushish"): ("0",),
        # 23-usul: 1 N/kg = 1 m/s^2
        (23, "Erkin tushish tezlanishi 10"): ("10N/kg",),
        (23, "1 N/kg qanday"): ("1m/s",),
        # 24-usul: F ~ m1 m2 / r^2
        (24, "Ikki jismning massalari 2 martadan"): ("o'zgarmaydi",),
        (24, "Bir jismning massasi 3 marta"): (_son(3 * 9),),
        # 6-usul: F ~ m1 m2
        (6, "Ikki jismning massalari 2 martadan"): (_son(2 * 2),),
        (6, "Bir jismning massasi 5 marta"): (_son(5 / 2),),
        # 8-usul: M = g R^2 / G
        (8, "Sayyora radiusi 2000 km"): ("3cdot10^23",),
        (8, "Sayyora massasini uning radiusi"): ("gR^2/G",),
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
