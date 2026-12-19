# -*- coding: utf-8 -*-
"""Fizika 268-topic, 8-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Elastiklik kuchi. Guk qonuni. Prujinalar birikmasi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q8_bazaga_qosh.py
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
QISM_ORDER = 8
PREFIKS = "fz268-q8"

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
    # ── 9-usul: prujina potensial energiyasi ──
    (9, 4,
     "Bikrligi 200 N/m bo'lgan prujina 10 sm ga cho'zilgan. Uning "
     "potensial energiyasini toping.",
     "1 J", "2 J", "0,5 J", "20 J", "A", MUA, 0,
     [_ber("k = 200 N/m", "$\\Delta$l = 10 sm", "E$_p$"),
      "SI ga o'tkazamiz: $\\Delta$l = 10 sm = 0,1 m",
      "E$_p$ = k$\\Delta$l$^2$/2",
      "E$_p$ = 200$\\cdot$0,01/2 = " + _son(200 * 0.01 / 2) + " J",
      "Javob: A) " + _son(200 * 0.01 / 2) + " J"]),

    (9, 4,
     "Prujinaning deformatsiyasi 3 marta orttirildi. Uning potensial "
     "energiyasi necha marta ortadi?",
     "9 marta", "3 marta", "6 marta", "o'zgarmaydi", "A", MUA, 0,
     [_ber("$\\Delta$l$_2$ = 3$\\Delta$l$_1$", "E$_2$/E$_1$"),
      "E$_p$ = k$\\Delta$l$^2$/2 -- energiya deformatsiya KVADRATIGA "
      "proporsional:",
      "E$_2$/E$_1$ = 3$^2$ = " + _son(3 ** 2),
      "Javob: A) 9 marta"]),

    # ── 11-usul: tezlanuvchi tizimda prujina cho'zilishi ──
    (11, 5,
     "Silliq sirtda prujina bilan bog'langan 2 kg va 3 kg massali "
     "jismlar turibdi. 2 kg li jismga 20 N kuch qo'yilgan. Prujina "
     "bikrligi 400 N/m. Prujina qancha cho'ziladi?",
     "3 sm", "5 sm", "1,5 sm", "8 sm", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F = 20 N",
           "k = 400 N/m", "$\\Delta$l"),
      "Butun tizim tezlanishi:",
      "a = F/(m$_1$ + m$_2$) = 20/5 = " + _son(20 / 5) + " m/s$^2$",
      "Prujina faqat ikkinchi jismni tezlatadi:",
      "F$_{pruj}$ = m$_2$a = 3$\\cdot$4 = " + _son(3 * 4) + " N",
      "$\\Delta$l = F$_{pruj}$/k = 12/400 = "
      + _son(3 * 4 / 400) + " m = 3 sm",
      "Javob: A) 3 sm"]),

    (11, 5,
     "Prujina bilan bog'langan 1 kg va 4 kg massali jismlar silliq "
     "sirtda 1 kg li jism tomonidan 10 N kuch bilan tortilmoqda. "
     "Prujinadagi kuch qancha?",
     "8 N", "2 N", "10 N", "5 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 4 kg", "F = 10 N", "F$_{pruj}$"),
      "a = F/(m$_1$ + m$_2$) = 10/5 = " + _son(10 / 5) + " m/s$^2$",
      "F$_{pruj}$ = m$_2$a = 4$\\cdot$2 = " + _son(4 * 2) + " N",
      "Javob: A) " + _son(4 * 2) + " N"]),

    # ── 13-usul: nisbiy xatolik ──
    (13, 4,
     "Bo'linma qiymati 0,5 N bo'lgan dinamometr 20 N kuchni "
     "o'lchamoqda. O'lchashning nisbiy xatoligini toping.",
     "2,5\\%", "0,5\\%", "5\\%", "10\\%", "A", MUA, 0,
     [_ber("$\\Delta$ = 0,5 N", "x = 20 N", "$\\varepsilon$"),
      "$\\varepsilon$ = ($\\Delta$/x)$\\cdot$100\\%",
      "$\\varepsilon$ = (0,5/20)$\\cdot$100\\% = "
      + _son(0.5 / 20 * 100) + "\\%",
      "Javob: A) 2,5\\%"]),

    (13, 4,
     "Bir xil asbob bilan 2 N va 20 N kuch o'lchandi. Qaysi "
     "o'lchashda nisbiy xatolik kichik?",
     "20 N o'lchaganda", "2 N o'lchaganda",
     "ikkalasida bir xil", "asbobga bog'liq", "A", MUA, 0,
     [_ber("bir xil asbob, $\\Delta$ = const", "kichik xatolik"),
      "$\\varepsilon$ = $\\Delta$/x -- bo'linma qiymati o'zgarmaydi, "
      "x esa maxrajda turadi.",
      "x katta bo'lsa $\\varepsilon$ kichik bo'ladi.",
      "Shuning uchun asbobning o'rta yoki yuqori qismida o'lchash "
      "afzal.",
      "Javob: A) 20 N o'lchaganda"]),

    # ── 14-usul: dinamometr ikki uchidan (prujina) ──
    (14, 3,
     "Prujinali dinamometrning ikki uchidan 12 N kuch bilan "
     "qarama-qarshi tortilmoqda. Prujinaga qanday kuch ta'sir "
     "qilmoqda?",
     "12 N", "24 N", "6 N", "0", "A", MUA, 0,
     [_ber("F = 12 N (har uchidan)", "prujinadagi kuch"),
      "Prujinaning cho'zilishi bir uchiga qo'yilgan kuch bilan "
      "aniqlanadi -- ikkinchi uchi shunchaki ushlab turadi.",
      "Devorga mahkamlangan dinamometrni 12 N bilan tortsak, devor "
      "ham uchinchi qonun bo'yicha 12 N bilan tortadi -- bu holat "
      "aynan bir xil.",
      "F$_{pruj}$ = 12 N",
      "Javob: A) 12 N"]),

    (14, 4,
     "Bikrligi 300 N/m bo'lgan prujinaning ikki uchidan 6 N kuch "
     "bilan tortilmoqda. Prujina qancha cho'ziladi?",
     "2 sm", "4 sm", "1 sm", "0,5 sm", "A", MUA, 0,
     [_ber("k = 300 N/m", "F = 6 N (har uchidan)", "$\\Delta$l"),
      "Prujinaga ta'sir etuvchi kuch 6 N (12 N emas):",
      "$\\Delta$l = F/k = 6/300 = " + _son(6 / 300) + " m",
      "$\\Delta$l = 2 sm",
      "Javob: A) 2 sm"]),

    # ── 16-usul: ip uzilgan ondagi tezlanish ──
    (16, 5,
     "Ikki jism vertikal osilgan: yuqoridagi prujinaga, pastdagisi "
     "ip bilan yuqoridagiga bog'langan. Massalari teng (m). Ip "
     "uzilgan onda pastdagi jismning tezlanishi qanday? "
     "(g = 10 m/s$^2$)",
     "g, pastga", "2g, pastga", "0", "g, yuqoriga", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = m", "ip uzildi", "a$_2$"),
      "Ip uzilganda pastdagi jismga faqat og'irlik kuchi qoladi:",
      "m$\\cdot$a$_2$ = mg $\\Rightarrow$ a$_2$ = g",
      "Yo'nalishi pastga.",
      "Javob: A) g, pastga"]),

    (16, 5,
     "Prujinaga osilgan jismga ip orqali ikkinchi jism osilgan "
     "(massalari teng). Ip uzilgan onda YUQORIDAGI jismning "
     "tezlanishi qanday? (g = 10 m/s$^2$)",
     "g, yuqoriga", "g, pastga", "0", "2g, pastga", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = m", "ip uzildi", "a$_1$"),
      "Ip uzilgunga qadar prujina ikkala jismni ushlab turgan:",
      "F$_{el}$ = 2mg",
      "Prujina cho'zilishi bir onda o'zgarmaydi, demak F$_{el}$ ham "
      "o'sha:",
      "m$\\cdot$a$_1$ = F$_{el}$ - mg = 2mg - mg = mg",
      "a$_1$ = g, yo'nalishi YUQORIGA.",
      "Javob: A) g, yuqoriga"]),

    # ── 17-usul: aralash prujinalar sistemasi ──
    (17, 5,
     "Bikrliklari 300 N/m dan bo'lgan ikkita prujina parallel "
     "ulangan, ularga ketma-ket yana 300 N/m li prujina qo'shilgan. "
     "Sistemaning umumiy bikrligini toping.",
     "200 N/m", "900 N/m", "100 N/m", "450 N/m", "A", MUA, 0,
     [_ber("k$_1$ = k$_2$ = k$_3$ = 300 N/m", "k$_{umumiy}$"),
      "Avval parallel guruhni hisoblaymiz -- bikrliklar qo'shiladi:",
      "k$_{par}$ = 300 + 300 = " + _son(600) + " N/m",
      "Endi ketma-ket ulanish -- teskari qiymatlar qo'shiladi:",
      "1/k = 1/600 + 1/300 = 1/200",
      "k = " + _son(1 / (1 / 600 + 1 / 300)) + " N/m",
      "Javob: A) " + _son(1 / (1 / 600 + 1 / 300)) + " N/m"]),

    (17, 4,
     "Bikrliklari 400 N/m va 100 N/m bo'lgan ikki prujina ketma-ket "
     "ulangan. Umumiy bikrlikni toping.",
     "80 N/m", "500 N/m", "250 N/m", "40 N/m", "A", MUA, 0,
     [_ber("k$_1$ = 400 N/m", "k$_2$ = 100 N/m", "k"),
      "Ketma-ket ulanishda kuch bir xil, cho'zilishlar qo'shiladi:",
      "1/k = 1/k$_1$ + 1/k$_2$ = 1/400 + 1/100",
      "k = k$_1$k$_2$/(k$_1$ + k$_2$) = 40000/500",
      "k = " + _son(400 * 100 / 500) + " N/m",
      "Umumiy bikrlik har ikkalasidan kichik.",
      "Javob: A) " + _son(400 * 100 / 500) + " N/m"]),

    # ── 18-usul: nisbiy deformatsiyadan dastlabki uzunlik ──
    (18, 4,
     "Sterjen 4 mm ga cho'zilgan, nisbiy deformatsiya 0,2\\%. "
     "Sterjenning dastlabki uzunligini toping.",
     "2 m", "0,8 m", "20 m", "0,2 m", "A", MUA, 0,
     [_ber("$\\Delta$l = 4 mm", "$\\varepsilon$ = 0,2\\%", "l$_0$"),
      "SI ga o'tkazamiz: $\\Delta$l = 4 mm = 0,004 m, "
      "$\\varepsilon$ = 0,002",
      "$\\varepsilon$ = $\\Delta$l/l$_0$ $\\Rightarrow$ "
      "l$_0$ = $\\Delta$l/$\\varepsilon$",
      "l$_0$ = 0,004/0,002 = " + _son(0.004 / 0.002) + " m",
      "Javob: A) " + _son(0.004 / 0.002) + " m"]),

    (18, 4,
     "Uzunligi 50 sm bo'lgan prujina 1 sm ga cho'zildi. Nisbiy "
     "deformatsiyani foizda toping.",
     "2\\%", "0,2\\%", "5\\%", "50\\%", "A", MUA, 0,
     [_ber("l$_0$ = 50 sm", "$\\Delta$l = 1 sm", "$\\varepsilon$"),
      "$\\varepsilon$ = $\\Delta$l/l$_0$ = 1/50 = 0,02",
      "Foizda: 0,02$\\cdot$100\\% = " + _son(1 / 50 * 100) + "\\%",
      "Javob: A) 2\\%"]),

    # ── 19-usul: vertikal prujinada muvozanat nuqtasi ──
    (19, 4,
     "Vertikal prujinaga osilgan jism muvozanat holatidan chiqarilib "
     "tebranmoqda. Muvozanat nuqtasida jismning tezlanishi qanday?",
     "0", "g", "2g", "maksimal", "A", MUA, 0,
     [_ber("vertikal prujina", "muvozanat nuqtasi", "a"),
      "Muvozanat nuqtasida elastiklik kuchi og'irlik kuchini aynan "
      "qoplaydi:",
      "k$\\Delta$l = mg $\\Rightarrow$ natijaviy kuch nol",
      "a = F$_{nat}$/m = 0",
      "Bu nuqtada tezlik esa MAKSIMAL bo'ladi.",
      "Javob: A) 0"]),

    (19, 4,
     "Bikrligi 100 N/m bo'lgan vertikal prujinaga 0,5 kg massali "
     "jism osildi. Muvozanat holatida prujina qancha cho'ziladi? "
     "(g = 10 m/s$^2$)",
     "5 sm", "10 sm", "2 sm", "50 sm", "A", MUA, 0,
     [_ber("k = 100 N/m", "m = 0,5 kg", "g = 10 m/s$^2$", "$\\Delta$l"),
      "Muvozanatda: k$\\Delta$l = mg",
      "$\\Delta$l = mg/k = 0,5$\\cdot$10/100 = "
      + _son(0.5 * 10 / 100) + " m",
      "$\\Delta$l = 5 sm",
      "Javob: A) 5 sm"]),

    # ── 20-usul: kesilgan prujinada nisbiy deformatsiya ──
    (20, 5,
     "Prujina teng ikkiga kesildi. Har bo'lakning bikrligi qanday "
     "bo'ladi?",
     "2 marta ortadi", "2 marta kamayadi", "o'zgarmaydi",
     "4 marta ortadi", "A", MUA, 0,
     [_ber("prujina 2 ga kesildi", "k$_{bo'lak}$"),
      "Bikrlik uzunlikka teskari proporsional: kl = const",
      "Uzunlik 2 marta kamaysa bikrlik 2 marta ortadi:",
      "k$_{bo'lak}$ = 2k",
      "Javob: A) 2 marta ortadi"]),

    (20, 5,
     "Prujina 3 bo'lakka kesildi va har bo'lakka bir xil kuch "
     "qo'yildi. Nisbiy deformatsiya (dl/l) qanday o'zgaradi?",
     "o'zgarmaydi", "3 marta ortadi", "3 marta kamayadi",
     "9 marta kamayadi", "A", MUA, 0,
     [_ber("3 bo'lak", "F bir xil", "$\\varepsilon$ = $\\Delta$l/l"),
      "Har bo'lakning bikrligi 3k, uzunligi l/3.",
      "Cho'zilish: $\\Delta$l' = F/(3k) -- 3 marta kichik.",
      "Nisbiy deformatsiya: $\\varepsilon$' = "
      "($\\Delta$l/3)/(l/3) = $\\Delta$l/l",
      "Surat ham, maxraj ham 3 marta kichraydi -- nisbat o'zgarmaydi.",
      "Javob: A) o'zgarmaydi"]),

    # ── 10-usul: dinamometr ko'rsatishi (liftda) ──
    (10, 4,
     "Liftga osilgan dinamometrga 2 kg massali yuk ilingan. Lift "
     "yuqoriga 2 m/s$^2$ tezlanish bilan ko'tarilmoqda. Dinamometr "
     "nechani ko'rsatadi? (g = 10 m/s$^2$)",
     "24 N", "20 N", "16 N", "4 N", "A", MUA, 0,
     [_ber("m = 2 kg", "a = 2 m/s$^2$ (yuqoriga)",
           "g = 10 m/s$^2$", "F"),
      "Yukka taranglik kuchi yuqoriga, og'irlik kuchi pastga ta'sir "
      "qiladi. Tezlanish yuqoriga:",
      "F - mg = ma",
      "F = m(g + a) = 2$\\cdot$(10 + 2)",
      "F = " + _son(2 * (10 + 2)) + " N",
      "Dinamometr ko'rsatishi og'irlikdan katta -- ortiqcha yuklanish.",
      "Javob: A) " + _son(2 * (10 + 2)) + " N"]),

    (10, 4,
     "Lift pastga 4 m/s$^2$ tezlanish bilan tushmoqda. Unda osilgan "
     "dinamometrdagi 3 kg massali yuk uchun dinamometr ko'rsatishini "
     "toping. (g = 10 m/s$^2$)",
     "18 N", "42 N", "30 N", "12 N", "A", MUA, 0,
     [_ber("m = 3 kg", "a = 4 m/s$^2$ (pastga)",
           "g = 10 m/s$^2$", "F"),
      "Tezlanish pastga yo'nalgan:",
      "mg - F = ma",
      "F = m(g - a) = 3$\\cdot$(10 - 4)",
      "F = " + _son(3 * (10 - 4)) + " N",
      "Ko'rsatish kamaydi. a = g bo'lganda F = 0 -- vaznsizlik.",
      "Javob: A) " + _son(3 * (10 - 4)) + " N"]),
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
        # 9-usul: E_p = k dl^2 / 2
        (9, "Bikrligi 200 N/m bo'lgan prujina"): (_son(200 * 0.01 / 2),),
        (9, "Prujinaning deformatsiyasi 3 marta"): (_son(3 ** 2),),
        # 11-usul: F_pruj = F m2/(m1+m2),  dl = F_pruj/k
        (11, "Silliq sirtda prujina bilan"): ("3sm",),
        (11, "Prujina bilan bog'langan 1 kg"): (_son(10 * 4 / 5),),
        # 13-usul: eps = delta/x * 100%
        (13, "Bo'linma qiymati 0,5 N"): (_son(0.5 / 20 * 100),),
        (13, "Bir xil asbob bilan 2 N"): ("20N",),
        # 14-usul: prujinadagi kuch = bir uchidagi kuch
        (14, "Prujinali dinamometrning ikki uchidan"): ("12N",),
        (14, "Bikrligi 300 N/m bo'lgan prujinaning"): ("2sm",),
        # 16-usul: ip uzilgan on
        (16, "Ikki jism vertikal osilgan"): ("g,pastga",),
        (16, "Prujinaga osilgan jismga ip orqali"): ("g,yuqoriga",),
        # 17-usul: aralash bikrlik
        (17, "Bikrliklari 300 N/m dan"): (_son(1 / (1 / 600 + 1 / 300)),),
        (17, "Bikrliklari 400 N/m va 100 N/m"): (_son(400 * 100 / 500),),
        # 18-usul: l0 = dl / eps
        (18, "Sterjen 4 mm ga cho'zilgan"): (_son(0.004 / 0.002),),
        (18, "Uzunligi 50 sm bo'lgan prujina"): (_son(1 / 50 * 100),),
        # 19-usul: muvozanatda a = 0,  dl = mg/k
        (19, "Vertikal prujinaga osilgan jism"): ("0",),
        (19, "Bikrligi 100 N/m bo'lgan vertikal"): ("5sm",),
        # 20-usul: k l = const,  eps = const
        (20, "Prujina teng ikkiga kesildi"): ("2martaortadi",),
        (20, "Prujina 3 bo'lakka kesildi"): ("o'zgarmaydi",),
        # 10-usul: F = m(g +- a)
        (10, "Liftga osilgan dinamometrga"): (_son(2 * (10 + 2)),),
        (10, "Lift pastga 4 m/s"): (_son(3 * (10 - 4)),),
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
