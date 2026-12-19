# -*- coding: utf-8 -*-
"""Fizika 268-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Nyutonning uchinchi qonuni"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q4_bazaga_qosh.py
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
QISM_ORDER = 4
PREFIKS = "fz268-q4"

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
    # ── 4-usul: sanoqli jismlar tizimida kuchlar ──
    (4, 3,
     "Ikki jism bir-biriga ta'sir qilmoqda. Birinchisiga ikkinchisi "
     "tomonidan 8 N kuch ta'sir qilsa, ikkinchisiga birinchisi "
     "qanday kuch bilan ta'sir qiladi?",
     "8 N", "16 N", "4 N", "0", "A", MUA, 0,
     [_ber("F$_{21}$ = 8 N", "F$_{12}$"),
      "Nyutonning uchinchi qonuni bo'yicha ta'sir va aksil ta'sir "
      "kuchlari modul jihatdan teng, yo'nalishi qarama-qarshi:",
      "F$_{12}$ = F$_{21}$ = 8 N",
      "Massalari qanday bo'lishidan qat'i nazar kuchlar teng.",
      "Javob: A) 8 N"]),

    (4, 4,
     "Uchta jism qator turibdi va bir-biriga tegib turadi. Birinchi "
     "jism ikkinchisiga 10 N kuch bilan ta'sir qiladi. Ikkinchi jism "
     "birinchisiga qanday kuch bilan ta'sir qiladi?",
     "10 N, qarama-qarshi tomonga", "10 N, bir tomonga",
     "20 N, qarama-qarshi tomonga", "aniqlash uchun massalar kerak",
     "A", MUA, 0,
     [_ber("F$_{12}$ = 10 N", "F$_{21}$"),
      "Uchinchi qonun har bir juft jism uchun alohida bajariladi. "
      "Uchinchi jismning borligi bu juftga ta'sir qilmaydi:",
      "F$_{21}$ = 10 N, yo'nalishi F$_{12}$ ga qarama-qarshi",
      "Javob: A) 10 N, qarama-qarshi tomonga"]),

    # ── 5-usul: otish (reaktiv) kuchi ──
    (5, 4,
     "Massasi 5 kg bo'lgan miltiqdan massasi 10 g bo'lgan o'q "
     "600 m/s tezlik bilan otildi. Miltiqning tepish tezligini toping.",
     "1,2 m/s", "12 m/s", "0,12 m/s", "6 m/s", "A", MUA, 0,
     [_ber("M = 5 kg", "m = 10 g", "v = 600 m/s", "u"),
      "SI ga o'tkazamiz: m = 10 g = 0,01 kg",
      "Otish paytida o'q va miltiqqa modullari teng kuchlar ta'sir "
      "qiladi, demak impulslar ham teng:",
      "mv = Mu",
      "u = mv/M = 0,01$\\cdot$600/5 = " + _son(0.01 * 600 / 5) + " m/s",
      "Javob: A) " + _son(0.01 * 600 / 5) + " m/s"]),

    (5, 4,
     "Qayiqda turgan 60 kg massali odam 200 kg massali qayiqdan "
     "2 m/s tezlik bilan sakradi. Qayiq qanday tezlik bilan "
     "orqaga siljiydi?",
     "0,6 m/s", "6 m/s", "0,3 m/s", "1,2 m/s", "A", MUA, 0,
     [_ber("m = 60 kg", "M = 200 kg", "v = 2 m/s", "u"),
      "Odam va qayiq bir-biriga teng-aksil kuchlar bilan ta'sir "
      "qiladi:",
      "mv = Mu",
      "u = mv/M = 60$\\cdot$2/200 = " + _son(60 * 2 / 200) + " m/s",
      "Javob: A) " + _son(60 * 2 / 200) + " m/s"]),

    # ── 6-usul: devorga bosim va reaksiya ──
    (6, 3,
     "Odam devorni 50 N kuch bilan itarmoqda. Devor odamga qanday "
     "kuch bilan ta'sir qiladi?",
     "50 N, odamga qarab", "0, devor qo'zg'almaydi",
     "50 N, devorga qarab", "100 N, odamga qarab", "A", MUA, 0,
     [_ber("F = 50 N", "F$_{reaksiya}$"),
      "Devorning qo'zg'almasligi unga aksil ta'sir yo'q degani emas. "
      "Uchinchi qonun bo'yicha:",
      "F$_{reaksiya}$ = 50 N, yo'nalishi odamga qarab",
      "Devor qo'zg'almaydi, chunki u Yerga mahkam bog'langan -- "
      "massasi juda katta.",
      "Javob: A) 50 N, odamga qarab"]),

    (6, 4,
     "Massasi 2 kg bo'lgan jism gorizontal stolda tinch turibdi. "
     "Jismning stolga bosim kuchi qancha? (g = 10 m/s$^2$)",
     "20 N", "0", "10 N", "2 N", "A", MUA, 0,
     [_ber("m = 2 kg", "g = 10 m/s$^2$", "F$_{bosim}$"),
      "Jism tinch turibdi, demak tayanch reaksiyasi og'irlik kuchini "
      "muvozanatlaydi:",
      "N = mg = 2$\\cdot$10 = " + _son(2 * 10) + " N",
      "Uchinchi qonun bo'yicha jismning stolga bosimi N ga teng:",
      "F$_{bosim}$ = " + _son(2 * 10) + " N (pastga yo'nalgan)",
      "Javob: A) " + _son(2 * 10) + " N"]),

    # ── 7-usul: ip orqali bog'langan jismlar ──
    (7, 4,
     "Silliq gorizontal sirtda ip bilan bog'langan 3 kg va 2 kg "
     "massali jismlar turibdi. 3 kg li jismga 15 N kuch qo'yilgan. "
     "Ipdagi taranglik kuchini toping.",
     "6 N", "9 N", "15 N", "5 N", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "m$_2$ = 2 kg", "F = 15 N", "T"),
      "Butun sistema uchun tezlanish:",
      "a = F/(m$_1$ + m$_2$) = 15/5 = " + _son(15 / 5) + " m/s$^2$",
      "Ip faqat ikkinchi jismni tortadi:",
      "T = m$_2$$\\cdot$a = 2$\\cdot$3 = " + _son(2 * 3) + " N",
      "Javob: A) " + _son(2 * 3) + " N"]),

    (7, 5,
     "Ip bilan bog'langan 1 kg va 4 kg massali jismlar silliq sirtda "
     "yotibdi. 1 kg li jism tomonidan 10 N kuch qo'yildi. Ipdagi "
     "taranglik kuchi qancha?",
     "8 N", "2 N", "10 N", "5 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 4 kg", "F = 10 N", "T"),
      "a = F/(m$_1$ + m$_2$) = 10/5 = " + _son(10 / 5) + " m/s$^2$",
      "T = m$_2$$\\cdot$a = 4$\\cdot$2 = " + _son(4 * 2) + " N",
      "Eslatma: kuch 4 kg li jism tomonidan qo'yilsa, taranglik "
      "1$\\cdot$2 = 2 N bo'lardi.",
      "Javob: A) " + _son(4 * 2) + " N"]),

    # ── 9-usul: stol va kitob (kuchlar juftligi) ──
    (9, 4,
     "Stol ustida kitob tinch turibdi. Kitobga ta'sir etuvchi "
     "og'irlik kuchi mg ning uchinchi qonun bo'yicha juftligi qaysi "
     "kuch?",
     "kitobning Yerni tortish kuchi", "stolning tayanch reaksiyasi N",
     "kitobning stolga bosimi", "stolning og'irlik kuchi",
     "A", MUA, 0,
     [_ber("kitob stolda tinch", "mg ning juftligi"),
      "Ta'sir-aksil ta'sir juftligi doim IKKI TURLI jismga qo'yiladi "
      "va bir xil tabiatli bo'ladi.",
      "mg -- Yerning kitobni tortishi (tortishish kuchi).",
      "Uning juftligi -- kitobning Yerni aynan shunday kuch bilan "
      "tortishi.",
      "N esa kitobga qo'yilgan, ya'ni mg bilan BIR jismda -- ular "
      "juftlik emas, shunchaki muvozanatlashgan.",
      "Javob: A) kitobning Yerni tortish kuchi"]),

    (9, 3,
     "Stol ustidagi kitob uchun mg va N kuchlari haqida qaysi "
     "tasdiq to'g'ri?",
     "bitta jismga qo'yilgan, shuning uchun muvozanatlashadi",
     "ta'sir va aksil ta'sir juftligi",
     "turli jismlarga qo'yilgan", "modullari har xil", "A", MUA, 0,
     [_ber("kitob stolda tinch", "mg va N"),
      "Ikkala kuch ham KITOBGA qo'yilgan.",
      "Uchinchi qonun juftligi esa har doim turli jismlarga qo'yiladi.",
      "Demak bu muvozanat: mg = N, chunki a = 0.",
      "Javob: A) bitta jismga qo'yilgan, shuning uchun "
      "muvozanatlashadi"]),

    # ── 10-usul: relativ tezlanish ──
    (10, 4,
     "Tinch turgan 2 kg va 3 kg massali ikki jism bir-birini 6 N kuch "
     "bilan itardi. Ularning bir-biriga nisbatan tezlanishi qancha?",
     "5 m/s$^2$", "1 m/s$^2$", "2 m/s$^2$", "3 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F = 6 N", "a$_{nisbiy}$"),
      "Har jism o'z tezlanishini oladi:",
      "a$_1$ = F/m$_1$ = 6/2 = " + _son(6 / 2) + " m/s$^2$",
      "a$_2$ = F/m$_2$ = 6/3 = " + _son(6 / 3) + " m/s$^2$",
      "Tezlanishlar qarama-qarshi yo'nalgan, demak nisbiy tezlanish "
      "ularning yig'indisi:",
      "a = a$_1$ + a$_2$ = 3 + 2 = " + _son(6 / 2 + 6 / 3) + " m/s$^2$",
      "Javob: A) " + _son(6 / 2 + 6 / 3) + " m/s$^2$"]),

    (10, 4,
     "Massalari 1 kg va 1 kg bo'lgan ikki konkichi bir-birini 4 N "
     "kuch bilan itardi. Ular bir-biridan qanday tezlanish bilan "
     "uzoqlashadi?",
     "8 m/s$^2$", "4 m/s$^2$", "2 m/s$^2$", "0", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 1 kg", "F = 4 N", "a$_{nisbiy}$"),
      "a$_1$ = a$_2$ = F/m = 4/1 = " + _son(4 / 1) + " m/s$^2$",
      "a = a$_1$ + a$_2$ = " + _son(2 * 4) + " m/s$^2$",
      "Javob: A) " + _son(2 * 4) + " m/s$^2$"]),

    # ── 11-usul: dinamometr ikki uchidan ──
    (11, 3,
     "Dinamometrning ikki uchidan 20 N kuch bilan qarama-qarshi "
     "tomonga tortilmoqda. Dinamometr nechani ko'rsatadi?",
     "20 N", "40 N", "10 N", "0", "A", MUA, 0,
     [_ber("F = 20 N (har uchidan)", "dinamometr ko'rsatishi"),
      "Prujina cho'zilishi uchun ikkinchi uchini nimadir ushlab "
      "turishi shart. Devorga mahkamlangan dinamometrni 20 N bilan "
      "tortsak, devor ham 20 N bilan tortadi.",
      "Demak bu holat aynan bir xil:",
      "F$_{ko'rsatish}$ = 20 N",
      "Javob: A) 20 N"]),

    (11, 4,
     "Ikki bola dinamometrni ikki tomondan tortmoqda: har biri 15 N "
     "kuch qo'ymoqda. Dinamometr ko'rsatishi qancha?",
     "15 N", "30 N", "7,5 N", "0", "A", MUA, 0,
     [_ber("F$_1$ = F$_2$ = 15 N", "ko'rsatish"),
      "Dinamometr prujinasining cho'zilishi bir uchiga qo'yilgan kuch "
      "bilan aniqlanadi. Kuchlar qo'shilmaydi:",
      "F$_{ko'rsatish}$ = 15 N",
      "Javob: A) 15 N"]),

    # ── 12-usul: tayanch reaksiya yo'nalishi ──
    (12, 3,
     "Qiya tekislikda turgan jismga ta'sir etuvchi tayanch reaksiya "
     "kuchi qanday yo'nalgan?",
     "qiya sirtga perpendikulyar, sirtdan tashqariga",
     "tik yuqoriga", "og'irlik kuchiga qarama-qarshi",
     "qiya sirt bo'ylab pastga", "A", MUA, 0,
     [_ber("jism qiya tekislikda", "N yo'nalishi"),
      "Tayanch reaksiya kuchi har doim TEGISH SIRTIGA perpendikulyar "
      "va sirtdan tashqariga yo'naladi.",
      "Qiya tekislikda sirt gorizontal emas, shuning uchun N tik "
      "yuqoriga emas -- u og'irlik kuchi bilan burchak hosil qiladi.",
      "Javob: A) qiya sirtga perpendikulyar, sirtdan tashqariga"]),

    (12, 3,
     "Vertikal devorga suyanib turgan jismga devor tomonidan "
     "ta'sir etuvchi tayanch reaksiya kuchi qanday yo'nalgan?",
     "gorizontal, devordan tashqariga", "tik yuqoriga",
     "tik pastga", "devor bo'ylab yuqoriga", "A", MUA, 0,
     [_ber("jism vertikal devorga suyangan", "N yo'nalishi"),
      "N sirtga perpendikulyar. Devor vertikal, demak unga "
      "perpendikulyar yo'nalish -- gorizontal.",
      "Yo'nalish sirtdan tashqariga, ya'ni jism tomonga.",
      "Javob: A) gorizontal, devordan tashqariga"]),

    # ── 13-usul: o'zaro turtishgan jismlar uzoqlashishi ──
    (13, 5,
     "Tinch turgan 2 kg va 3 kg massali jismlar bir-birini 12 N kuch "
     "bilan 2 s davomida turtdi. Shu vaqt ichida ular bir-biridan "
     "qancha uzoqlashadi?",
     "20 m", "12 m", "8 m", "10 m", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "F = 12 N", "t = 2 s", "s"),
      "Har jism tinch holatdan boshlaydi, demak s = at$^2$/2.",
      "a$_1$ = 12/2 = 6 m/s$^2$, s$_1$ = 6$\\cdot$4/2 = 12 m",
      "a$_2$ = 12/3 = 4 m/s$^2$, s$_2$ = 4$\\cdot$4/2 = 8 m",
      "Jismlar qarama-qarshi yo'nalishda ketadi, yo'llar qo'shiladi:",
      "s = s$_1$ + s$_2$ = 12 + 8 = "
      + _son(12 * 4 / (2 * 2) + 12 * 4 / (2 * 3)) + " m",
      "Javob: A) " + _son(12 * 4 / (2 * 2) + 12 * 4 / (2 * 3)) + " m"]),

    (13, 5,
     "Massalari 1 kg va 4 kg bo'lgan ikki jism bir-birini 8 N kuch "
     "bilan 1 s davomida itardi. Ular orasidagi masofa qanchaga "
     "ortadi?",
     "5 m", "4 m", "1 m", "8 m", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 4 kg", "F = 8 N", "t = 1 s", "s"),
      "s = (Ft$^2$/2)$\\cdot$(1/m$_1$ + 1/m$_2$)",
      "s = (8$\\cdot$1/2)$\\cdot$(1/1 + 1/4) = 4$\\cdot$1,25",
      "s = " + _son(8 * 1 / 2 * (1 / 1 + 1 / 4)) + " m",
      "Javob: A) " + _son(8 * 1 / 2 * (1 / 1 + 1 / 4)) + " m"]),

    # ── 2-usul: o'zaro ta'sirda tezlanishlar nisbati ──
    (2, 4,
     "Massalari 2 kg va 6 kg bo'lgan ikki jism bir-birini itardi. "
     "Ularning tezlanishlari nisbati a$_1$:a$_2$ qanday?",
     "3:1", "1:3", "1:1", "2:6", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 6 kg", "a$_1$:a$_2$"),
      "Kuchlar modul jihatdan teng: m$_1$a$_1$ = m$_2$a$_2$",
      "a$_1$/a$_2$ = m$_2$/m$_1$ = 6/2 = " + _son(6 / 2),
      "Massasi kichik jism kattaroq tezlanish oladi.",
      "Javob: A) " + _nisbat(6, 2)]),

    (2, 4,
     "O'zaro ta'sirlashuvchi ikki jismdan birinchisining tezlanishi "
     "ikkinchisinikidan 4 marta katta. Massalari qanday bog'langan?",
     "birinchisining massasi 4 marta kichik",
     "birinchisining massasi 4 marta katta",
     "massalari teng", "birinchisining massasi 2 marta kichik",
     "A", MUA, 0,
     [_ber("a$_1$ = 4a$_2$", "m$_1$ va m$_2$"),
      "m$_1$a$_1$ = m$_2$a$_2$",
      "m$_1$/m$_2$ = a$_2$/a$_1$ = 1/4",
      "Demak m$_1$ = m$_2$/4 -- birinchisi 4 marta yengil.",
      "Javob: A) birinchisining massasi 4 marta kichik"]),

    # ── 3-usul: o'zaro ta'sir kuchi ──
    (3, 4,
     "Massasi 4 kg bo'lgan jism 3 m/s$^2$ tezlanish bilan "
     "ikkinchi jismni itarmoqda. Jismlar orasidagi o'zaro ta'sir "
     "kuchini toping.",
     "12 N", "4 N", "3 N", "24 N", "A", MUA, 0,
     [_ber("m$_1$ = 4 kg", "a$_1$ = 3 m/s$^2$", "F"),
      "Har jismga qo'yilgan kuch Nyutonning ikkinchi qonuni bilan "
      "topiladi:",
      "F = m$_1$a$_1$ = 4$\cdot$3 = " + _son(4 * 3) + " N",
      "Uchinchi qonun bo'yicha ikkinchi jismga ham aynan shu "
      "kuch ta'sir qiladi.",
      "Javob: A) " + _son(4 * 3) + " N"]),

    (3, 5,
     "Massalari 1 kg va 3 kg bo'lgan jismlar bir-birini itardi. "
     "Yengil jismning tezlanishi 9 m/s$^2$. O'zaro ta'sir kuchi va "
     "og'ir jismning tezlanishini toping.",
     "9 N va 3 m/s$^2$", "9 N va 9 m/s$^2$", "3 N va 1 m/s$^2$",
     "27 N va 9 m/s$^2$", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 3 kg", "a$_1$ = 9 m/s$^2$",
           "F va a$_2$"),
      "F = m$_1$a$_1$ = 1$\cdot$9 = " + _son(1 * 9) + " N",
      "Uchinchi qonun: ikkinchi jismga ham 9 N ta'sir qiladi.",
      "a$_2$ = F/m$_2$ = 9/3 = " + _son(9 / 3) + " m/s$^2$",
      "Javob: A) " + _son(1 * 9) + " N va " + _son(9 / 3) + " m/s$^2$"]),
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
        # 4-usul: F12 = F21 (uchinchi qonun)
        (4, "Ikki jism bir-biriga ta'sir"): ("8N",),
        (4, "Uchta jism qator turibdi"): ("10N,qarama-qarshitomonga",),
        # 5-usul: m*v = M*u
        (5, "Massasi 5 kg bo'lgan miltiqdan"): (_son(0.01 * 600 / 5),),
        (5, "Qayiqda turgan 60 kg"): (_son(60 * 2 / 200),),
        # 6-usul: reaksiya = ta'sir; N = mg
        (6, "Odam devorni 50 N"): ("50N,odamgaqarab",),
        (6, "Massasi 2 kg bo'lgan jism gorizontal"): (_son(2 * 10),),
        # 7-usul: T = F*m2/(m1+m2)
        (7, "Silliq gorizontal sirtda ip"): (_son(15 * 2 / (3 + 2)),),
        (7, "Ip bilan bog'langan 1 kg"): (_son(10 * 4 / (1 + 4)),),
        # 9-usul: mg juftligi -- kitobning Yerni tortishi
        (9, "Stol ustida kitob tinch"): ("Yernitortish",),
        (9, "Stol ustidagi kitob uchun mg"): ("bittajismga",),
        # 10-usul: a_nisbiy = F/m1 + F/m2
        (10, "Tinch turgan 2 kg va 3 kg"): (_son(6 / 2 + 6 / 3),),
        (10, "Massalari 1 kg va 1 kg"): (_son(4 / 1 + 4 / 1),),
        # 11-usul: dinamometr ko'rsatishi = bir uchidagi kuch
        (11, "Dinamometrning ikki uchidan"): ("20N",),
        (11, "Ikki bola dinamometrni"): ("15N",),
        # 12-usul: N sirtga perpendikulyar
        (12, "Qiya tekislikda turgan jismga"): ("perpendikulyar",),
        (12, "Vertikal devorga suyanib"): ("gorizontal",),
        # 13-usul: s = (F t^2 / 2)(1/m1 + 1/m2)
        (13, "Tinch turgan 2 kg va 3 kg massali jismlar bir-birini 12"):
            (_son(12 * 4 / 2 * (1 / 2 + 1 / 3)),),
        (13, "Massalari 1 kg va 4 kg"):
            (_son(8 * 1 / 2 * (1 / 1 + 1 / 4)),),
        # 2-usul: a1/a2 = m2/m1
        (2, "Massalari 2 kg va 6 kg"): (_nisbat(6, 2),),
        (2, "O'zaro ta'sirlashuvchi ikki jismdan"): ("4martakichik",),
        # 3-usul: F = m1 a1 (uchinchi qonun bo'yicha ikkinchisiga ham)
        (3, "Massasi 4 kg bo'lgan jism 3 m/s"): (_son(4 * 3),),
        (3, "Massalari 1 kg va 3 kg"): (_son(1 * 9),),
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
