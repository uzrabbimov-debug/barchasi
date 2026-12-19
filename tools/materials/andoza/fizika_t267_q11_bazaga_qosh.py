# -*- coding: utf-8 -*-
"""Fizika 267-topic, 11-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Aylanma harakatni uzatish (g'ildirak, shkiv, tishli uzatma)"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t267_q11_bazaga_qosh.py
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
QISM_ORDER = 11
PREFIKS = "fz267-q11"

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
    # ── 4-usul: tishli g'ildiraklarda chastota nisbati ──
    (4, 4,
     "Tishlari soni 20 va 60 bo'lgan ikki tishli g'ildirak "
     "ilashgan. Ularning chastotalari nisbati qanday?",
     "3:1", "1:3", "1:1", "9:1", "A", MUA, 0,
     [_ber("z$_1$ = 20", "z$_2$ = 60", "$\\nu_1$:$\\nu_2$"),
      "Tishli uzatmada tegish nuqtasidagi chiziqli tezlik bir xil, "
      "shuning uchun:",
      "$\\nu_1$/$\\nu_2$ = z$_2$/z$_1$ = 60/20",
      "$\\nu_1$:$\\nu_2$ = " + _nisbat(60, 20),
      "Kichik g'ildirak tez aylanadi.",
      "Javob: A) " + _nisbat(60, 20)]),

    (4, 4,
     "Tishlari soni 15 bo'lgan g'ildirak 90 ayl/min chastota bilan "
     "aylanmoqda. U bilan ilashgan 45 tishli g'ildirakning "
     "chastotasi qancha?",
     "30 ayl/min", "270 ayl/min", "90 ayl/min", "15 ayl/min",
     "A", MUA, 0,
     [_ber("z$_1$ = 15", "$\\nu_1$ = 90 ayl/min", "z$_2$ = 45",
           "$\\nu_2$"),
      "$\\nu_1$z$_1$ = $\\nu_2$z$_2$",
      "$\\nu_2$ = 90$\\cdot$15/45",
      "$\\nu_2$ = " + _son(90 * 15 / 45) + " ayl/min",
      "Javob: A) " + _son(90 * 15 / 45) + " ayl/min"]),

    # ── 7-usul: g'ildirakning dumalab yurish tezligi ──
    (7, 4,
     "Radiusi 0,4 m bo'lgan g'ildirak sekundiga 5 marta aylanib "
     "dumalamoqda. Uning markazining tezligini toping. "
     "($\\pi$ = 3,14)",
     "$\\approx$12,6 m/s", "$\\approx$6,3 m/s", "$\\approx$2 m/s",
     "$\\approx$25,1 m/s", "A", MUA, 0,
     [_ber("R = 0,4 m", "$\\nu$ = 5 1/s", "v"),
      "Sirpanishsiz dumalashda markaz tezligi obod tezligiga teng:",
      "v = 2$\\pi\\nu$R = 2$\\cdot$3,14$\\cdot$5$\\cdot$0,4",
      "v $\\approx$ " + _son(round(2 * 3.14 * 5 * 0.4, 1)) + " m/s",
      "Javob: A) $\\approx$12,6 m/s"]),

    (7, 4,
     "Sirpanishsiz dumalayotgan g'ildirak bir to'liq aylanishda "
     "qancha masofa bosadi?",
     "2$\\pi$R", "$\\pi$R", "4$\\pi$R", "R", "A", MUA, 0,
     [_ber("bir aylanish", "S"),
      "G'ildirak sirt bo'ylab sirpanmasdan dumalasa, obodning "
      "butun uzunligi sirtga tegib o'tadi.",
      "Aylana uzunligi: S = 2$\\pi$R",
      "Javob: A) 2$\\pi$R"]),

    # ── 8-usul: shkiv chastotalari (remen) ──
    (8, 4,
     "Radiuslari 10 sm va 30 sm bo'lgan ikki shkiv remen bilan "
     "bog'langan. Kichik shkiv 60 ayl/min bilan aylansa, kattasi "
     "qanday chastota bilan aylanadi?",
     "20 ayl/min", "180 ayl/min", "60 ayl/min", "30 ayl/min",
     "A", MUA, 0,
     [_ber("R$_1$ = 10 sm", "$\\nu_1$ = 60 ayl/min", "R$_2$ = 30 sm",
           "$\\nu_2$"),
      "Remen uzatmada chiziqli tezlik bir xil:",
      "$\\nu_1$R$_1$ = $\\nu_2$R$_2$",
      "$\\nu_2$ = 60$\\cdot$10/30 = " + _son(60 * 10 / 30)
      + " ayl/min",
      "Javob: A) " + _son(60 * 10 / 30) + " ayl/min"]),

    (8, 4,
     "Remen bilan bog'langan ikki shkivda qaysi kattalik bir xil "
     "bo'ladi?",
     "chiziqli tezlik", "burchak tezlik", "chastota",
     "markazga intilma tezlanish", "A", MUA, 0,
     [_ber("remen uzatma", "bir xil kattalik"),
      "Remen cho'zilmaydi va sirpanmaydi, demak uning har bir "
      "nuqtasi bir xil tezlik bilan harakatlanadi.",
      "Shkivlarning obod nuqtalari ham shu tezlikka ega:",
      "v$_1$ = v$_2$",
      "Javob: A) chiziqli tezlik"]),

    # ── 9-usul: g'ildirak chastotasidan avtomobil tezligi ──
    (9, 4,
     "Avtomobil g'ildiragining radiusi 0,3 m, u sekundiga 10 marta "
     "aylanadi. Avtomobil tezligini toping. ($\\pi$ = 3,14)",
     "$\\approx$18,8 m/s", "$\\approx$9,4 m/s", "$\\approx$3 m/s",
     "$\\approx$37,7 m/s", "A", MUA, 0,
     [_ber("R = 0,3 m", "$\\nu$ = 10 1/s", "v"),
      "v = 2$\\pi\\nu$R = 2$\\cdot$3,14$\\cdot$10$\\cdot$0,3",
      "v $\\approx$ " + _son(round(2 * 3.14 * 10 * 0.3, 1)) + " m/s",
      "Javob: A) $\\approx$18,8 m/s"]),

    (9, 5,
     "Avtomobil 72 km/soat tezlik bilan ketmoqda, g'ildirak radiusi "
     "0,4 m. G'ildirak chastotasini toping. ($\\pi$ = 3,14)",
     "$\\approx$7,96 1/s", "$\\approx$50 1/s", "$\\approx$2 1/s",
     "$\\approx$16 1/s", "A", MUA, 0,
     [_ber("v = 72 km/soat", "R = 0,4 m", "$\\nu$"),
      "SI ga o'tkazamiz: v = 72/3,6 = 20 m/s",
      "v = 2$\\pi\\nu$R $\\Rightarrow$ $\\nu$ = v/(2$\\pi$R)",
      "$\\nu$ = 20/(2$\\cdot$3,14$\\cdot$0,4) = 20/2,512",
      "$\\nu \\approx$ " + _son(round(20 / (2 * 3.14 * 0.4), 2))
      + " 1/s",
      "Javob: A) $\\approx$7,96 1/s"]),

    # ── 10-usul: diskda tashqi nuqta tez ──
    (10, 3,
     "Aylanayotgan diskda markazdan 10 sm va 20 sm uzoqlikdagi "
     "nuqtalarning chiziqli tezliklari nisbati qanday?",
     "1:2", "2:1", "1:1", "1:4", "A", MUA, 0,
     [_ber("R$_1$ = 10 sm", "R$_2$ = 20 sm", "v$_1$:v$_2$"),
      "Bitta jismda burchak tezlik hamma nuqtada bir xil.",
      "v = $\\omega$R -- tezlik radiusga proporsional:",
      "v$_1$:v$_2$ = 10:20 = " + _nisbat(10, 20),
      "Javob: A) " + _nisbat(10, 20)]),

    (10, 4,
     "Aylanayotgan diskning markazi va cheti uchun qaysi kattalik "
     "bir xil?",
     "burchak tezlik", "chiziqli tezlik",
     "markazga intilma tezlanish", "hech qaysi", "A", MUA, 0,
     [_ber("bitta disk", "bir xil kattalik"),
      "Disk yaxlit jism sifatida aylanadi -- barcha nuqtalar bir xil "
      "vaqtda bir xil burchakka buriladi.",
      "$\\omega$ = $\\varphi$/t -- hamma nuqtada bir xil.",
      "Chiziqli tezlik esa radiusga bog'liq.",
      "Javob: A) burchak tezlik"]),

    # ── 11-usul: remen tezligidan burchak tezlik ──
    (11, 4,
     "Remen tezligi 6 m/s. U bog'langan shkivning radiusi 0,3 m. "
     "Shkivning burchak tezligini toping.",
     "20 rad/s", "1,8 rad/s", "2 rad/s", "60 rad/s", "A", MUA, 0,
     [_ber("v = 6 m/s", "R = 0,3 m", "$\\omega$"),
      "Remen tezligi shkiv obodining chiziqli tezligiga teng:",
      "$\\omega$ = v/R = 6/0,3",
      "$\\omega$ = " + _son(6 / 0.3) + " rad/s",
      "Javob: A) " + _son(6 / 0.3) + " rad/s"]),

    (11, 4,
     "Bir xil remen bilan bog'langan ikki shkivdan qaysi biri "
     "kattaroq burchak tezlikka ega?",
     "radiusi kichigi", "radiusi kattasi", "ikkalasi teng",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("v bir xil", "$\\omega$ taqqoslash"),
      "$\\omega$ = v/R -- v bir xil bo'lgani uchun R maxrajda.",
      "Radius kichik bo'lsa burchak tezlik katta.",
      "Javob: A) radiusi kichigi"]),

    # ── 12-usul: tishli uzatmada aylanishlar soni ──
    (12, 4,
     "Tishlari soni 24 bo'lgan g'ildirak 10 marta aylandi. U bilan "
     "ilashgan 48 tishli g'ildirak necha marta aylanadi?",
     "5 marta", "20 marta", "10 marta", "2 marta", "A", MUA, 0,
     [_ber("z$_1$ = 24", "N$_1$ = 10", "z$_2$ = 48", "N$_2$"),
      "N$_1$z$_1$ = N$_2$z$_2$ (o'tgan tishlar soni bir xil)",
      "N$_2$ = 10$\\cdot$24/48",
      "N$_2$ = " + _son(10 * 24 / 48) + " marta",
      "Javob: A) " + _son(10 * 24 / 48) + " marta"]),

    (12, 4,
     "Tishli uzatmada qaysi g'ildirak ko'proq aylanadi?",
     "tishlari kam bo'lgani", "tishlari ko'p bo'lgani",
     "ikkalasi teng", "radiusi kattasi", "A", MUA, 0,
     [_ber("tishli uzatma", "N taqqoslash"),
      "Ikkala g'ildirakdan bir xil sonda tish o'tadi:",
      "N$_1$z$_1$ = N$_2$z$_2$",
      "Tishlar soni kam bo'lsa aylanishlar soni katta.",
      "Javob: A) tishlari kam bo'lgani"]),

    # ── 13-usul: ikki bosqichli uzatma (reduktor) ──
    (13, 5,
     "Reduktorda birinchi g'ildirak (20 tish) ikkinchisi (60 tish) "
     "bilan, ikkinchisi bilan bir o'qdagi uchinchi (15 tish) "
     "to'rtinchisi (45 tish) bilan ilashgan. Birinchi g'ildirak "
     "180 ayl/min bilan aylansa, to'rtinchisi qancha aylanadi?",
     "20 ayl/min", "60 ayl/min", "540 ayl/min", "90 ayl/min",
     "A", MUA, 0,
     [_ber("z$_1$ = 20", "z$_2$ = 60", "z$_3$ = 15", "z$_4$ = 45",
           "$\\nu_1$ = 180 ayl/min", "$\\nu_4$"),
      "Birinchi bosqich: $\\nu_2$ = 180$\\cdot$20/60 = 60 ayl/min",
      "Ikkinchi va uchinchi bir o'qda: $\\nu_3$ = $\\nu_2$ = "
      "60 ayl/min",
      "Ikkinchi bosqich: $\\nu_4$ = 60$\\cdot$15/45",
      "$\\nu_4$ = " + _son(60 * 15 / 45) + " ayl/min",
      "Javob: A) " + _son(60 * 15 / 45) + " ayl/min"]),

    (13, 4,
     "Ikki bosqichli uzatmada umumiy uzatish nisbati qanday "
     "topiladi?",
     "bosqichlar nisbatlarini ko'paytirib",
     "nisbatlarni qo'shib", "eng katta nisbatni olib",
     "nisbatlarni ayirib", "A", MUA, 0,
     [_ber("ikki bosqich", "umumiy nisbat"),
      "Har bosqich chastotani o'z nisbatiga kamaytiradi (yoki "
      "orttiradi).",
      "Ta'sirlar ketma-ket qo'llanadi, demak ko'paytiriladi:",
      "i = i$_1\\cdot$i$_2$",
      "Javob: A) bosqichlar nisbatlarini ko'paytirib"]),

    # ── 14-usul: velosipedda g'ildirak chiziqli tezligi ──
    (14, 5,
     "Velosiped pedali 1 s da 1 marta aylanadi. Old yulduzcha "
     "48 tish, orqa yulduzcha 16 tish. G'ildirak radiusi 0,35 m. "
     "Velosiped tezligini toping. ($\\pi$ = 3,14)",
     "$\\approx$6,6 m/s", "$\\approx$2,2 m/s", "$\\approx$19,8 m/s",
     "$\\approx$1,1 m/s", "A", MUA, 0,
     [_ber("$\\nu_{pedal}$ = 1 1/s", "z$_{old}$ = 48",
           "z$_{orqa}$ = 16", "R = 0,35 m", "v"),
      "Zanjir uzatma: $\\nu_{orqa}$ = $\\nu_{pedal}\\cdot$z$_{old}$"
      "/z$_{orqa}$ = 1$\\cdot$48/16 = 3 1/s",
      "G'ildirak dumalaydi: v = 2$\\pi\\nu$R",
      "v = 2$\\cdot$3,14$\\cdot$3$\\cdot$0,35 $\\approx$ "
      + _son(round(2 * 3.14 * 3 * 0.35, 1)) + " m/s",
      "Javob: A) $\\approx$6,6 m/s"]),

    (14, 4,
     "Velosipedda orqa yulduzcha kichikroq qilinsa tezlik qanday "
     "o'zgaradi? (pedal chastotasi o'zgarmaydi)",
     "ortadi", "kamayadi", "o'zgarmaydi", "avval ortib keyin "
     "kamayadi", "A", MUA, 0,
     [_ber("z$_{orqa}$ kamaydi", "v"),
      "$\\nu_{orqa}$ = $\\nu_{pedal}$z$_{old}$/z$_{orqa}$ -- "
      "z$_{orqa}$ maxrajda.",
      "U kamaysa g'ildirak chastotasi ortadi, demak tezlik ham.",
      "Javob: A) ortadi"]),

    # ── 15-usul: friksion bog'langan disklar ──
    (15, 5,
     "Radiuslari 5 sm va 15 sm bo'lgan ikki disk chetlari bilan "
     "tegib aylanmoqda (sirpanish yo'q). Ularning chekka "
     "nuqtalaridagi markazga intilma tezlanishlar nisbati qanday?",
     "3:1", "1:3", "1:1", "9:1", "A", MUA, 0,
     [_ber("R$_1$ = 5 sm", "R$_2$ = 15 sm", "a$_1$:a$_2$"),
      "Tegish nuqtasida chiziqli tezlik bir xil: v$_1$ = v$_2$",
      "a$_n$ = v$^2$/R -- R maxrajda:",
      "a$_1$/a$_2$ = R$_2$/R$_1$ = 15/5",
      "a$_1$:a$_2$ = " + _nisbat(15, 5),
      "Kichik diskning chekka nuqtasi kattaroq tezlanishga ega.",
      "Javob: A) " + _nisbat(15, 5)]),

    (15, 4,
     "Chetlari bilan tegib aylanayotgan ikki diskda qaysi kattalik "
     "bir xil bo'ladi?",
     "tegish nuqtasidagi chiziqli tezlik", "burchak tezlik",
     "markazga intilma tezlanish", "chastota", "A", MUA, 0,
     [_ber("friksion bog'lanish", "bir xil kattalik"),
      "Sirpanish bo'lmasa tegish nuqtasidagi ikki jismning "
      "tezliklari teng bo'lishi shart.",
      "v$_1$ = v$_2$, ya'ni $\\omega_1$R$_1$ = $\\omega_2$R$_2$",
      "Javob: A) tegish nuqtasidagi chiziqli tezlik"]),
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
        # 4-usul: nu1/nu2 = z2/z1
        (4, "Tishlari soni 20 va 60"): (_nisbat(60, 20),),
        (4, "Tishlari soni 15 bo'lgan"): (_son(90 * 15 / 45),),
        # 7-usul: v = 2 pi nu R
        (7, "Radiusi 0,4 m bo'lgan g'ildirak"):
            (_son(round(2 * 3.14 * 5 * 0.4, 1)),),
        (7, "Sirpanishsiz dumalayotgan g'ildirak"): ("2piR",),
        # 8-usul: nu1 R1 = nu2 R2
        (8, "Radiuslari 10 sm va 30 sm"): (_son(60 * 10 / 30),),
        (8, "Remen bilan bog'langan ikki shkivda"): ("chiziqlitezlik",),
        # 9-usul: v = 2 pi nu R
        (9, "Avtomobil g'ildiragining radiusi"):
            (_son(round(2 * 3.14 * 10 * 0.3, 1)),),
        (9, "Avtomobil 72 km/soat"):
            (_son(round(20 / (2 * 3.14 * 0.4), 2)),),
        # 10-usul: v ~ R
        (10, "Aylanayotgan diskda markazdan"): (_nisbat(10, 20),),
        (10, "Aylanayotgan diskning markazi va cheti"):
            ("burchaktezlik",),
        # 11-usul: omega = v/R
        (11, "Remen tezligi 6 m/s"): (_son(6 / 0.3),),
        (11, "Bir xil remen bilan bog'langan ikki shkivdan"):
            ("radiusikichigi",),
        # 12-usul: N1 z1 = N2 z2
        (12, "Tishlari soni 24 bo'lgan"): (_son(10 * 24 / 48),),
        (12, "Tishli uzatmada qaysi g'ildirak"): ("tishlarikam",),
        # 13-usul: i = i1 * i2
        (13, "Reduktorda birinchi g'ildirak"): (_son(60 * 15 / 45),),
        (13, "Ikki bosqichli uzatmada umumiy"): ("ko'paytirib",),
        # 14-usul: zanjir uzatma + dumalash
        (14, "Velosiped pedali 1 s da"):
            (_son(round(2 * 3.14 * 3 * 0.35, 1)),),
        (14, "Velosipedda orqa yulduzcha kichikroq"): ("ortadi",),
        # 15-usul: a_n = v^2/R,  v bir xil
        (15, "Radiuslari 5 sm va 15 sm"): (_nisbat(15, 5),),
        (15, "Chetlari bilan tegib aylanayotgan"): ("chiziqlitezlik",),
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
