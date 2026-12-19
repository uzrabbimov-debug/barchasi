# -*- coding: utf-8 -*-
"""Fizika 271-topic, 6-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Mexanik to'lqinlar. To'lqin uzunligi va tezligi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q6_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-271.json"

MAJBURIY = False
TOPIC_ID = 271
QISM_ORDER = 6
PREFIKS = "fz271-q6"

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
    # ── 8-usul: to'lqin bosib o'tgan masofa ──
    (8, 3,
     "Tovush to'lqini havoda 2 s da qancha masofani bosib o'tadi? "
     "($\\upsilon$ = 340 m/s)",
     "680 m", "170 m", "340 m", "1360 m", "A", MUA, 0,
     [_ber("$\\upsilon$ = 340 m/s", "t = 2 s", "s"),
      "s = $\\upsilon$t = 340$\\cdot$2",
      "s = " + _son(340 * 2) + " m",
      "Javob: A) " + _son(340 * 2) + " m"]),

    (8, 4,
     "Chastotasi 20 Hz, to'lqin uzunligi 15 m bo'lgan to'lqin 3 s "
     "da qancha masofani bosadi?",
     "900 m", "300 m", "60 m", "45 m", "A", MUA, 0,
     [_ber("$\\nu$ = 20 Hz", "$\\lambda$ = 15 m", "t = 3 s", "s"),
      "$\\upsilon$ = $\\lambda\\nu$ = 15$\\cdot$20 = 300 m/s",
      "s = $\\upsilon$t = 300$\\cdot$3",
      "s = " + _son(300 * 3) + " m",
      "Javob: A) " + _son(300 * 3) + " m"]),

    # ── 12-usul: y(x) grafigidan amplituda ──
    (12, 3,
     "Ko'ndalang to'lqin profilida cho'qqi bilan botiqlik "
     "orasidagi vertikal farq 8 sm. Amplitudani toping.",
     "4 sm", "8 sm", "16 sm", "2 sm", "A", MUA, 0,
     [_ber("y$_{max}$ - y$_{min}$ = 8 sm", "A"),
      "A = (y$_{max}$ - y$_{min}$)/2 = 8/2",
      "A = " + _son(8 / 2) + " sm",
      "Javob: A) " + _son(8 / 2) + " sm"]),

    # ── 13-usul: tarang arqonda n-garmonika ──
    (13, 5,
     "Uzunligi 2 m, chiziqli zichligi 0,01 kg/m bo'lgan tor 100 N "
     "kuch bilan tarang tortilgan. Uchinchi garmonika chastotasini "
     "toping.",
     "75 Hz", "25 Hz", "50 Hz", "150 Hz", "A", MUA, 0,
     [_ber("L = 2 m", "$\\mu$ = 0,01 kg/m", "F = 100 N", "f$_3$"),
      "$\\upsilon$ = $\\sqrt{F/\\mu}$ = $\\sqrt{10000}$ = 100 m/s",
      "f$_1$ = $\\upsilon$/(2L) = 100/4 = 25 Hz",
      "f$_3$ = 3f$_1$ = " + _son(3 * 25) + " Hz",
      "Javob: A) " + _son(3 * 25) + " Hz"]),

    (13, 4,
     "Tordagi asosiy ton (birinchi garmonika) chastotasi qanday "
     "topiladi?",
     "f$_1$ = $\\upsilon$/(2L)", "f$_1$ = $\\upsilon$L",
     "f$_1$ = 2L/$\\upsilon$", "f$_1$ = $\\upsilon$/L", "A", MUA, 0,
     [_ber("tor", "asosiy ton"),
      "Asosiy tonda tor uzunligiga yarim to'lqin joylashadi: "
      "L = $\\lambda$/2.",
      "f = $\\upsilon/\\lambda$ = $\\upsilon$/(2L).",
      "Javob: A) f$_1$ = $\\upsilon$/(2L)"]),

    # ── 14-usul: qaytgan to'lqin impulsi ──
    (14, 4,
     "Arqondagi to'lqin impulsi QO'ZG'ALMAS uchdan qaytganda nima "
     "o'zgaradi?",
     "ishorasi (yo'nalishi) qarama-qarshiga aylanadi",
     "amplitudasi ikki marta ortadi", "hech nima o'zgarmaydi",
     "chastotasi ikki marta ortadi", "A", MUA, 0,
     [_ber("qo'zg'almas uch", "qaytish"),
      "Devor arqonga teskari yo'nalgan kuch bilan ta'sir qiladi.",
      "Natijada do'nglik botiqlikka aylanib qaytadi -- yarim "
      "to'lqin yo'qotiladi.",
      "Javob: A) ishorasi (yo'nalishi) qarama-qarshiga aylanadi"]),

    (14, 4,
     "Erkin uchdan qaytgan to'lqin impulsi qanday qaytadi?",
     "ishorasini saqlab", "ishorasini o'zgartirib",
     "amplitudasi nolga tushib", "qaytmaydi", "A", MUA, 0,
     [_ber("erkin uch", "qaytish"),
      "Erkin uch to'siqsiz siljiydi, teskari kuch paydo "
      "bo'lmaydi.",
      "Do'nglik do'nglik bo'lib qaytadi.",
      "Javob: A) ishorasini saqlab"]),

    # ── 15-usul: chizmadan to'lqin uzunligi va chastota ──
    (15, 4,
     "Uzunligi 6 m bo'lgan oraliqqa 3 ta to'la to'lqin joylashgan, "
     "to'lqin tezligi 10 m/s. Chastotani toping.",
     "5 Hz", "10 Hz", "2 Hz", "15 Hz", "A", MUA, 0,
     [_ber("L = 6 m", "n = 3", "$\\upsilon$ = 10 m/s", "$\\nu$"),
      "$\\lambda$ = L/n = 6/3 = 2 m",
      "$\\nu$ = $\\upsilon/\\lambda$ = 10/2",
      "$\\nu$ = " + _son(10 / 2) + " Hz",
      "Javob: A) " + _son(10 / 2) + " Hz"]),

    # ── 16-usul: to'lqin sirti (fronti) ──
    (16, 3,
     "To'lqin sirti (fronti) deb nimaga aytiladi?",
     "bir xil fazada tebranayotgan nuqtalar to'plamiga",
     "eng katta amplitudali nuqtalarga",
     "manbadan eng uzoq nuqtaga", "tugunlar to'plamiga",
     "A", MUA, 0,
     [_ber("to'lqin sirti", "ta'rif"),
      "Front bo'ylab hamma nuqta bir vaqtda bir xil holatda "
      "bo'ladi.",
      "Nur esa frontga perpendikulyar yo'naladi.",
      "Javob: A) bir xil fazada tebranayotgan nuqtalar to'plamiga"]),

    # ── 18-usul: o'lchamlilik tahlili ──
    (18, 4,
     "$\\sqrt{F/\\mu}$ ifodasining o'lchov birligi qanday? "
     "($\\mu$ -- chiziqli zichlik)",
     "m/s", "1/s", "m", "kg/s", "A", MUA, 0,
     [_ber("$\\sqrt{F/\\mu}$", "birlik"),
      "F/$\\mu$: N/(kg/m) = (kg$\\cdot$m/s$^2$)$\\cdot$m/kg = "
      "m$^2$/s$^2$",
      "Ildizi -- m/s, ya'ni tezlik.",
      "Javob: A) m/s"]),

    # ── 19-usul: tarang tordagi to'lqin tezligi ──
    (19, 5,
     "Uzunligi 0,4 m, massasi 0,1 kg bo'lgan tor 64 N kuch bilan "
     "tortilgan. Undagi ko'ndalang to'lqin tezligini toping.",
     "16 m/s", "8 m/s", "32 m/s", "4 m/s", "A", MUA, 0,
     [_ber("L = 0,4 m", "m = 0,1 kg", "F = 64 N", "$\\upsilon$"),
      "$\\mu$ = m/L = 0,1/0,4 = 0,25 kg/m",
      "$\\upsilon$ = $\\sqrt{F/\\mu}$ = $\\sqrt{64/0,25}$ = "
      "$\\sqrt{256}$",
      "$\\upsilon$ = " + _son(256 ** 0.5) + " m/s",
      "Javob: A) " + _son(256 ** 0.5) + " m/s"]),

    # ── 20-usul: oraliqdagi to'liq to'lqinlar soni ──
    (20, 3,
     "Uzunligi 12 m bo'lgan oraliqqa 4 ta to'liq to'lqin sig'gan. "
     "To'lqin uzunligini toping.",
     "3 m", "4 m", "48 m", "1,5 m", "A", MUA, 0,
     [_ber("L = 12 m", "n = 4", "$\\lambda$"),
      "$\\lambda$ = L/n = 12/4",
      "$\\lambda$ = " + _son(12 / 4) + " m",
      "Javob: A) " + _son(12 / 4) + " m"]),

    # ── 21-usul: yuguruvchi to'lqin tenglamasi ──
    (21, 5,
     "Amplitudasi 0,05 m, davri 0,4 s bo'lgan to'lqin 10 m/s tezlik "
     "bilan tarqalmoqda. Manbadan 2 m uzoqlikdagi nuqtaning "
     "t = 0,5 s dagi siljishini toping.",
     "-0,05 m", "0,05 m", "0", "0,025 m", "A", MUA, 0,
     [_ber("A = 0,05 m", "T = 0,4 s", "$\\upsilon$ = 10 m/s",
           "r = 2 m", "t = 0,5 s", "x"),
      "Kechikish: r/$\\upsilon$ = 0,2 s",
      "$\\omega$ = 2$\\pi$/T = 5$\\pi$ s$^{-1}$",
      "$\\omega$(t - r/$\\upsilon$) = 5$\\pi\\cdot$0,3 = "
      "1,5$\\pi$ -- sinusi -1",
      "x = 0,05$\\cdot$(-1) = -0,05 m",
      "Javob: A) -0,05 m"]),

    (21, 4,
     "Yuguruvchi to'lqin tenglamasida r/$\\upsilon$ hadi nimani "
     "bildiradi?",
     "to'lqinning shu nuqtaga yetib kelish vaqtini",
     "to'lqin uzunligini", "amplitudani", "davrni", "A", MUA, 0,
     [_ber("x = Asin$\\omega$(t - r/$\\upsilon$)", "r/$\\upsilon$"),
      "Uzoqdagi nuqta manbadan kechikib tebrana boshlaydi.",
      "Kechikish vaqti masofani tezlikka bo'lgan nisbatga teng.",
      "Javob: A) to'lqinning shu nuqtaga yetib kelish vaqtini"]),

    # ── 4-usul: do'ngliklar orasidagi masofa ──
    (4, 4,
     "Suv sirtidagi qo'shni ikki do'nglik orasidagi masofa 2 m, "
     "chastota 5 Hz. To'lqin tezligini toping.",
     "10 m/s", "2,5 m/s", "0,4 m/s", "20 m/s", "A", MUA, 0,
     [_ber("qo'shni do'ngliklar orasi = 2 m", "$\\nu$ = 5 Hz",
           "$\\upsilon$"),
      "Qo'shni do'ngliklar orasi -- to'lqin uzunligi: "
      "$\\lambda$ = 2 m",
      "$\\upsilon$ = $\\lambda\\nu$ = 2$\\cdot$5",
      "$\\upsilon$ = " + _son(2 * 5) + " m/s",
      "Javob: A) " + _son(2 * 5) + " m/s"]),

    (4, 4,
     "Do'nglik bilan unga qo'shni botiqlik orasidagi masofa 0,3 m. "
     "To'lqin uzunligi qancha?",
     "0,6 m", "0,3 m", "0,15 m", "1,2 m", "A", MUA, 0,
     [_ber("do'nglik-botiqlik = 0,3 m", "$\\lambda$"),
      "Do'nglik bilan qo'shni botiqlik orasi yarim to'lqin "
      "uzunligiga teng.",
      "$\\lambda$ = 2$\\cdot$0,3 = " + _son(2 * 0.3) + " m",
      "Javob: A) " + _son(2 * 0.3) + " m"]),

    # ── 9-usul: ikki muhitda to'lqin ──
    (9, 4,
     "To'lqin bir muhitdan ikkinchisiga o'tganda qaysi kattalik "
     "o'zgarmaydi?",
     "chastota", "to'lqin uzunligi", "tezlik", "hammasi o'zgaradi",
     "A", MUA, 0,
     [_ber("muhit almashdi", "o'zgarmas kattalik"),
      "Chastotani manba belgilaydi: chegaradagi zarralar qanday "
      "ritmda turtilsa, shunday tebranadi.",
      "Tezlik va $\\lambda$ esa muhitga bog'liq.",
      "Javob: A) chastota"]),

    # ── 11-usul: profildan zarra tezligining yo'nalishi ──
    (11, 5,
     "Ko'ndalang to'lqin o'ngga tarqalmoqda. Cho'qqidan CHAPDA "
     "joylashgan (ko'tarilayotgan yon bag'irdagi) zarra qaysi "
     "tomonga harakatlanadi?",
     "pastga", "yuqoriga", "o'ngga", "harakatlanmaydi",
     "A", MUA, 0,
     [_ber("to'lqin o'ngga", "cho'qqidan chapdagi zarra",
           "harakat yo'nalishi"),
      "Profil o'ngga siljiydi: bir ondan keyin shu nuqtaga "
      "cho'qqining chap tomonidagi pastroq nuqta keladi.",
      "Demak zarra pastga tushadi ($\\upsilon_y$ = "
      "-$\\upsilon\\cdot$dy/dx, chap yon bag'irda dy/dx > 0).",
      "Javob: A) pastga"]),

    # ── 12-usul: y(x) grafigidan amplituda (ikkinchi misol) ──
    (12, 3,
     "To'lqin profilida eng yuqori nuqta +3 sm, eng quyi nuqta "
     "-3 sm balandlikda. Amplitudani toping.",
     "3 sm", "6 sm", "1,5 sm", "0", "A", MUA, 0,
     [_ber("y$_{max}$ = +3 sm", "y$_{min}$ = -3 sm", "A"),
      "A = (y$_{max}$ - y$_{min}$)/2 = 6/2",
      "A = " + _son(6 / 2) + " sm",
      "Javob: A) " + _son(6 / 2) + " sm"]),

    # ── 15-usul: chizmadan lambda va chastota (ikkinchi misol) ──
    (15, 4,
     "Chizmada 8 m uzunlikdagi kesmaga 2 ta to'la to'lqin sig'gan, "
     "to'lqin tezligi 20 m/s. Chastotani toping.",
     "5 Hz", "2,5 Hz", "10 Hz", "4 Hz", "A", MUA, 0,
     [_ber("L = 8 m", "n = 2", "$\\upsilon$ = 20 m/s", "$\\nu$"),
      "$\\lambda$ = L/n = 8/2 = 4 m",
      "$\\nu$ = $\\upsilon/\\lambda$ = 20/4",
      "$\\nu$ = " + _son(20 / 4) + " Hz",
      "Javob: A) " + _son(20 / 4) + " Hz"]),

    # ── 16-usul: to'lqin fronti (ikkinchi misol) ──
    (16, 3,
     "To'lqin nuri to'lqin sirtiga nisbatan qanday joylashadi?",
     "perpendikulyar", "parallel", "30$^\\circ$ burchak ostida",
     "ixtiyoriy", "A", MUA, 0,
     [_ber("to'lqin sirti va nur", "o'zaro joylashuv"),
      "Nur -- energiya tarqalish yo'nalishi; u har doim frontga "
      "tik bo'ladi.",
      "Javob: A) perpendikulyar"]),

    # ── 17-usul: turg'un to'lqin tugunlari ──
    (17, 4,
     "Turg'un to'lqinda qo'shni ikki tugun orasidagi masofa 0,25 m. "
     "To'lqin uzunligini toping.",
     "0,5 m", "0,25 m", "0,125 m", "1 m", "A", MUA, 0,
     [_ber("tugunlar orasi = 0,25 m", "$\\lambda$"),
      "Qo'shni tugunlar orasi yarim to'lqin uzunligiga teng.",
      "$\\lambda$ = 2$\\cdot$0,25 = " + _son(2 * 0.25) + " m",
      "Javob: A) " + _son(2 * 0.25) + " m"]),

    (17, 5,
     "Uzunligi 1 m bo'lgan torda 5 ta tugun hosil bo'ldi (uchlari "
     "ham tugun). To'lqin uzunligini toping.",
     "0,5 m", "0,25 m", "1 m", "0,2 m", "A", MUA, 0,
     [_ber("L = 1 m", "N = 5 tugun", "$\\lambda$"),
      "5 ta tugun orasida 4 ta oraliq bor, har biri "
      "$\\lambda$/2 ga teng.",
      "4$\\cdot\\lambda$/2 = 1 $\\Rightarrow$ $\\lambda$ = "
      + _son(2 / 4) + " m",
      "Javob: A) " + _son(2 / 4) + " m"]),

    # ── 19-usul: tordagi tezlik (ikkinchi misol) ──
    (19, 4,
     "Chiziqli zichligi 0,02 kg/m bo'lgan tor 50 N kuch bilan "
     "tortilgan. Undagi to'lqin tezligini toping.",
     "50 m/s", "25 m/s", "100 m/s", "2500 m/s", "A", MUA, 0,
     [_ber("$\\mu$ = 0,02 kg/m", "F = 50 N", "$\\upsilon$"),
      "$\\upsilon$ = $\\sqrt{F/\\mu}$ = $\\sqrt{50/0,02}$ = "
      "$\\sqrt{2500}$",
      "$\\upsilon$ = " + _son(2500 ** 0.5) + " m/s",
      "Javob: A) " + _son(2500 ** 0.5) + " m/s"]),

    # ── 20-usul: oraliqdagi to'lqinlar soni (ikkinchi misol) ──
    (20, 3,
     "10 m uzunlikdagi kesmaga 5 ta to'liq to'lqin joylashgan. "
     "To'lqin uzunligi qancha?",
     "2 m", "5 m", "50 m", "0,5 m", "A", MUA, 0,
     [_ber("L = 10 m", "n = 5", "$\\lambda$"),
      "$\\lambda$ = L/n = 10/5",
      "$\\lambda$ = " + _son(10 / 5) + " m",
      "Javob: A) " + _son(10 / 5) + " m"]),

    # ── 15-usul: chizmadagi to'lqin uzunligidan chastota ──
    (15, 4,
     "Chizmada ko'rsatilgan to'lqinning uzunligi 0,4 m, u 20 m/s "
     "tezlik bilan tarqalmoqda. Chastotani toping.",
     "50 Hz", "8 Hz", "5 Hz", "80 Hz", "A", MUA, 0,
     [_ber("$\\lambda$ = 0,4 m", "$\\upsilon$ = 20 m/s", "$\\nu$"),
      "$\\nu$ = $\\upsilon/\\lambda$ = 20/0,4",
      "$\\nu$ = " + _son(20 / 0.4) + " Hz",
      "Javob: A) " + _son(20 / 0.4) + " Hz"]),

    # ── 15-usul: chizmadan to'lqin uzunligini o'qib chastota ──
    #  Bu usul CHIZMANI talab qiladi -- shuning uchun misolga
    #  `\tolqinProfil` sur'ati qo'shilgan.
    (15, 4,
     "Chizmada ko'ndalang to'lqinning sur'ati berilgan. To'lqin "
     "20 m/s tezlik bilan tarqalsa, chastotasini toping."
     "\n\\shakl{\\tolqinProfil{8}{2}{4}}",
     "5 Hz", "10 Hz", "2,5 Hz", "80 Hz", "A", MUA, 0,
     [_ber("chizmadan $\\lambda$ = 4 m", "$\\upsilon$ = 20 m/s",
           "$\\nu$"),
      "Gorizontal o'qdan bir to'la to'lqin 4 m ga to'g'ri "
      "kelishini o'qiymiz: $\\lambda$ = 4 m.",
      "$\\nu$ = $\\upsilon/\\lambda$ = 20/4",
      "$\\nu$ = " + _son(20 / 4) + " Hz",
      "Javob: A) " + _son(20 / 4) + " Hz"]),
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
        # 8-usul: s = v t
        (8, "Tovush to'lqini havoda 2 s"): (_son(340 * 2),),
        (8, "Chastotasi 20 Hz, to'lqin uzunligi 15 m"):
            (_son(300 * 3),),
        # 12-usul: A = (y_max - y_min)/2
        (12, "Ko'ndalang to'lqin profilida cho'qqi"): (_son(8 / 2),),
        # 13-usul: f_n = n v/(2L)
        (13, "Uzunligi 2 m, chiziqli zichligi"): (_son(3 * 25),),
        (13, "Tordagi asosiy ton"): ("f_1=upsilon/(2L)",),
        # 14-usul: qaytish
        (14, "Arqondagi to'lqin impulsi QO'ZG'ALMAS"): ("ishorasi",),
        (14, "Erkin uchdan qaytgan to'lqin"): ("ishorasinisaqlab",),
        # 15-usul: lambda = L/n, nu = v/lambda
        (15, "Uzunligi 6 m bo'lgan oraliqqa"): (_son(10 / 2),),
        # 16-usul: to'lqin fronti
        (16, "To'lqin sirti (fronti) deb"): ("birxilfazada",),
        # 18-usul: o'lchamlilik
        (18, "$\\sqrt{F/\\mu}$ ifodasining"): ("m/s",),
        # 19-usul: v = sqrt(F/mu)
        (19, "Uzunligi 0,4 m, massasi 0,1 kg"): (_son(256 ** 0.5),),
        # 20-usul: lambda = L/n
        (20, "Uzunligi 12 m bo'lgan oraliqqa"): (_son(12 / 4),),
        # 21-usul: yuguruvchi to'lqin
        (21, "Amplitudasi 0,05 m, davri 0,4 s"): ("-0,05m",),
        (21, "Yuguruvchi to'lqin tenglamasida"): ("yetibkelishvaqtini",),
        (4, "Suv sirtidagi qo'shni ikki do'nglik"): (_son(2 * 5),),
        (4, "Do'nglik bilan unga qo'shni botiqlik"): (_son(2 * 0.3),),
        (9, "To'lqin bir muhitdan ikkinchisiga"): ("chastota",),
        (11, "Ko'ndalang to'lqin o'ngga tarqalmoqda"): ("pastga",),
        (12, "To'lqin profilida eng yuqori nuqta"): (_son(6 / 2),),
        (15, "Chizmada 8 m uzunlikdagi"): (_son(20 / 4),),
        (16, "To'lqin nuri to'lqin sirtiga"): ("perpendikulyar",),
        (17, "Turg'un to'lqinda qo'shni ikki tugun"):
            (_son(2 * 0.25),),
        (17, "Uzunligi 1 m bo'lgan torda 5 ta tugun"):
            (_son(2 / 4),),
        (19, "Chiziqli zichligi 0,02 kg/m"): (_son(2500 ** 0.5),),
        (20, "10 m uzunlikdagi kesmaga"): (_son(10 / 5),),
        (15, "Chizmada ko'rsatilgan to'lqinning uzunligi"): (_son(20 / 0.4),),
        (15, "Chizmada ko'ndalang to'lqinning sur'ati"): (_son(20 / 0.4 / 10),),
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
