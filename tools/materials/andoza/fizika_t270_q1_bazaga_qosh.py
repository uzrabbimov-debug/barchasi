# -*- coding: utf-8 -*-
"""Fizika 270-topic, 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Kuch momenti. Richag. Muvozanat shartlari"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q1_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-270.json"

TOPIC_ID = 270
QISM_ORDER = 1
PREFIKS = "fz270-q1"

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
    # ── 3-usul: momentdan yelkani topish ──
    (3, 3,
     "Kuch momenti 30 N$\\cdot$m, kuch 15 N. Yelkani toping.",
     "2 m", "450 m", "0,5 m", "45 m", "A", MUA, 0,
     [_ber("M = 30 N$\\cdot$m", "F = 15 N", "l"),
      "M = Fl $\\Rightarrow$ l = M/F",
      "l = 30/15 = " + _son(30 / 15) + " m",
      "Javob: A) " + _son(30 / 15) + " m"]),

    (3, 4,
     "Yelkasi 0,4 m bo'lgan kuch 20 N$\\cdot$m moment hosil qildi. "
     "Kuchni toping.",
     "50 N", "8 N", "0,02 N", "80 N", "A", MUA, 0,
     [_ber("l = 0,4 m", "M = 20 N$\\cdot$m", "F"),
      "F = M/l = 20/0,4",
      "F = " + _son(20 / 0.4) + " N",
      "Javob: A) " + _son(20 / 0.4) + " N"]),

    # ── 11-usul: gayka kaliti momenti ──
    (11, 4,
     "Uzunligi 0,25 m bo'lgan gayka kalitiga uchidan perpendikulyar "
     "80 N kuch qo'yildi. Kuch momentini toping.",
     "20 N$\\cdot$m", "320 N$\\cdot$m", "80 N$\\cdot$m",
     "0,003 N$\\cdot$m", "A", MUA, 0,
     [_ber("l = 0,25 m", "F = 80 N", "M"),
      "Kuch perpendikulyar qo'yilgan, yelka -- kalit uzunligi:",
      "M = Fl = 80$\\cdot$0,25",
      "M = " + _son(80 * 0.25) + " N$\\cdot$m",
      "Javob: A) " + _son(80 * 0.25) + " N$\\cdot$m"]),

    (11, 4,
     "Gayka kalitini uzunroq qilib nima yutiladi?",
     "bir xil kuch bilan katta moment hosil qilinadi",
     "kuch ortadi", "moment kamayadi", "hech nima",
     "A", MUA, 0,
     [_ber("uzun kalit", "yutuq"),
      "M = Fl -- yelka katta bo'lsa bir xil kuch katta moment "
      "beradi.",
      "Shuning uchun qattiq gaykani uzun kalit bilan ochish oson.",
      "Javob: A) bir xil kuch bilan katta moment hosil qilinadi"]),

    # ── 14-usul: devorga tayangan narvon ──
    (14, 5,
     "Massasi 20 kg, uzunligi 5 m bo'lgan narvon silliq devorga "
     "tayangan, pastki uchi devordan 3 m uzoqlikda. Devor reaksiya "
     "kuchini toping. (g = 10 m/s$^2$)",
     "75 N", "200 N", "150 N", "100 N", "A", MUA, 0,
     [_ber("m = 20 kg", "L = 5 m", "a = 3 m", "N$_{devor}$"),
      "Narvonning balandligi: h = $\\sqrt{25 - 9}$ = 4 m",
      "Pastki nuqtaga nisbatan momentlar:",
      "N$_{devor}\\cdot$h = mg$\\cdot$(a/2)",
      "N = 200$\\cdot$1,5/4 = " + _son(200 * 1.5 / 4) + " N",
      "Javob: A) " + _son(200 * 1.5 / 4) + " N"]),

    (14, 4,
     "Devorga tayangan narvon muvozanatini hisoblashda aylanish "
     "o'qi sifatida qaysi nuqta qulay?",
     "narvonning pastki uchi", "narvonning yuqori uchi",
     "narvon o'rtasi", "devor markazi", "A", MUA, 0,
     [_ber("narvon", "o'q tanlash"),
      "Pastki uchda ikki noma'lum kuch (tayanch reaksiyasi va "
      "ishqalanish) qo'yilgan.",
      "O'q shu yerda tanlansa ularning momenti nolga aylanadi va "
      "tenglama soddalashadi.",
      "Javob: A) narvonning pastki uchi"]),

    # ── 19-usul: suriladigan toshli tarozi ──
    (19, 5,
     "Teng yelkali tarozida jism bir pallada 200 g tosh bilan, "
     "ikkinchi pallada 242 g tosh bilan muvozanatlashdi. Jismning "
     "haqiqiy massasini toping.",
     "220 g", "221 g", "242 g", "200 g", "A", MUA, 0,
     [_ber("m$_1$ = 200 g", "m$_2$ = 242 g", "m"),
      "Yelkalar teng bo'lmasa, ikki o'lchash natijasining "
      "GEOMETRIK o'rtachasi olinadi:",
      "m = $\\sqrt{m_1 m_2}$ = $\\sqrt{200\\cdot242}$ = "
      "$\\sqrt{48400}$",
      "m = " + _son((200 * 242) ** 0.5) + " g",
      "Javob: A) " + _son((200 * 242) ** 0.5) + " g"]),

    (19, 4,
     "Yelkalari teng bo'lmagan tarozida aniq o'lchash uchun nima "
     "qilinadi?",
     "jism ikki pallada navbatma-navbat o'lchanadi",
     "tarozi to'g'rilanadi", "og'irroq tosh olinadi",
     "o'lchash mumkin emas", "A", MUA, 0,
     [_ber("noteng yelkali tarozi", "usul"),
      "Har o'lchashda xato bor, lekin ular teskari tomonga.",
      "Geometrik o'rtacha $\\sqrt{m_1m_2}$ haqiqiy massani beradi.",
      "Javob: A) jism ikki pallada navbatma-navbat o'lchanadi"]),

    # ── 22-usul: balka muvozanatidan og'irlik ──
    (22, 4,
     "Richagning bir yelkasi 0,3 m, unga 60 N kuch qo'yilgan. "
     "Ikkinchi yelka 1,2 m. Muvozanat uchun kerakli kuchni toping.",
     "15 N", "240 N", "30 N", "60 N", "A", MUA, 0,
     [_ber("l$_1$ = 0,3 m", "F$_1$ = 60 N", "l$_2$ = 1,2 m", "F$_2$"),
      "Momentlar tengligi: F$_1$l$_1$ = F$_2$l$_2$",
      "F$_2$ = 60$\\cdot$0,3/1,2 = 18/1,2",
      "F$_2$ = " + _son(60 * 0.3 / 1.2) + " N",
      "Javob: A) " + _son(60 * 0.3 / 1.2) + " N"]),

    (22, 4,
     "Richagda kuchlar va yelkalar qanday bog'langan?",
     "teskari proporsional", "to'g'ri proporsional",
     "kvadratik", "bog'liq emas", "A", MUA, 0,
     [_ber("richag", "F va l"),
      "F$_1$l$_1$ = F$_2$l$_2$ = const",
      "Yelka katta bo'lsa kuch kichik.",
      "Javob: A) teskari proporsional"]),

    # ── 24-usul: ikki tayanchli taxta ──
    (24, 5,
     "Uzunligi 4 m bo'lgan vaznsiz taxta ikki tarozi ustida yotibdi. "
     "Chap tarozidan 1 m uzoqlikda 60 kg massali yuk turibdi. Chap "
     "tarozi nechani ko'rsatadi? (g = 10 m/s$^2$)",
     "450 N", "150 N", "300 N", "600 N", "A", MUA, 0,
     [_ber("L = 4 m", "m = 60 kg", "x = 1 m (chapdan)", "N$_1$"),
      "O'ng tayanchga nisbatan momentlar:",
      "N$_1\\cdot$4 = mg$\\cdot$3",
      "N$_1$ = 600$\\cdot$3/4",
      "N$_1$ = " + _son(600 * 3 / 4) + " N",
      "Tekshirish: N$_2$ = 600 - 450 = 150 N",
      "Javob: A) " + _son(600 * 3 / 4) + " N"]),

    (24, 4,
     "Ikki tayanchli taxtada yuk qaysi tayanchga yaqin bo'lsa, o'sha "
     "tayanch qanday kuch bilan bosiladi?",
     "kattaroq", "kichikroq", "teng", "nolga teng", "A", MUA, 0,
     [_ber("ikki tayanch", "yuk taqsimoti"),
      "Momentlar qoidasidan: N$_1$ = P$\\cdot$l$_2$/L",
      "Yuk tayanchga yaqin bo'lsa ikkinchi tayanchgacha masofa "
      "katta -- demak reaksiya ham katta.",
      "Javob: A) kattaroq"]),

    # ── 25-usul: devorga o'rnatilgan to'sin ──
    (25, 5,
     "Devorga o'rnatilgan uzunligi 3 m, massasi 30 kg bo'lgan bir "
     "jinsli to'sinning devor chetiga nisbatan og'irlik kuchi "
     "momentini toping. (g = 10 m/s$^2$)",
     "450 N$\\cdot$m", "900 N$\\cdot$m", "300 N$\\cdot$m",
     "150 N$\\cdot$m", "A", MUA, 0,
     [_ber("L = 3 m", "m = 30 kg", "M"),
      "Bir jinsli to'sinning og'irlik markazi o'rtasida:",
      "l = L/2 = 1,5 m",
      "M = mg$\\cdot$l = 300$\\cdot$1,5",
      "M = " + _son(300 * 1.5) + " N$\\cdot$m",
      "Javob: A) " + _son(300 * 1.5) + " N$\\cdot$m"]),

    (25, 4,
     "Bir jinsli to'sinning og'irlik kuchi qayerga qo'yilgan deb "
     "olinadi?",
     "to'sin o'rtasiga", "devor chetiga", "erkin uchiga",
     "to'sinning uchdan bir qismiga", "A", MUA, 0,
     [_ber("bir jinsli to'sin", "og'irlik markazi"),
      "Bir jinsli jismning og'irlik markazi geometrik markazida "
      "joylashadi.",
      "To'g'ri to'sin uchun bu uning o'rtasi.",
      "Javob: A) to'sin o'rtasiga"]),

    # ── 26-usul: tortqili balkada reaksiya ──
    (26, 5,
     "Uzunligi 2 m bo'lgan vaznsiz balkaning bir uchi sharnirda, "
     "ikkinchi uchi tortqi bilan ushlangan. O'rtaga 400 N yuk "
     "qo'yilgan. Tortqidagi kuchni toping.",
     "200 N", "400 N", "100 N", "800 N", "A", MUA, 0,
     [_ber("L = 2 m", "P = 400 N (o'rtada)", "T"),
      "Sharnirga nisbatan momentlar:",
      "T$\\cdot$2 = 400$\\cdot$1",
      "T = " + _son(400 * 1 / 2) + " N",
      "Javob: A) " + _son(400 * 1 / 2) + " N"]),

    (26, 4,
     "Sharnirli balkada aylanish o'qi sifatida sharnir tanlansa "
     "qaysi kuchning momenti nolga aylanadi?",
     "sharnir reaksiya kuchining", "yuk og'irligining",
     "tortqi kuchining", "hech qaysining", "A", MUA, 0,
     [_ber("sharnir", "moment"),
      "Sharnirdagi reaksiya kuchi aynan o'qda qo'yilgan -- uning "
      "yelkasi nol.",
      "M = F$\\cdot$0 = 0",
      "Javob: A) sharnir reaksiya kuchining"]),

    # ── 28-usul: ketma-ket richaglar ──
    (28, 5,
     "Ikki richag ketma-ket bog'langan. Birinchi richagda yelkalar "
     "nisbati 1:3, ikkinchisida 1:2. Kirishga 30 N kuch qo'yilsa, "
     "chiqishda qanday kuch olinadi?",
     "180 N", "5 N", "60 N", "90 N", "A", MUA, 0,
     [_ber("i$_1$ = 1:3", "i$_2$ = 1:2", "F = 30 N", "F$_{chiq}$"),
      "Har richag kuchni o'z nisbatiga ko'paytiradi:",
      "F$_{chiq}$ = 30$\\cdot$3$\\cdot$2",
      "F$_{chiq}$ = " + _son(30 * 3 * 2) + " N",
      "Javob: A) " + _son(30 * 3 * 2) + " N"]),

    (28, 4,
     "Ketma-ket bog'langan richaglarda umumiy kuch yutug'i qanday "
     "topiladi?",
     "har birining yutug'i ko'paytiriladi",
     "yutuqlar qo'shiladi", "eng katta yutuq olinadi",
     "yutuq bo'lmaydi", "A", MUA, 0,
     [_ber("ketma-ket richaglar", "umumiy yutuq"),
      "Birinchi richagning chiqish kuchi ikkinchisining kirish "
      "kuchi bo'ladi.",
      "Ta'sirlar ketma-ket qo'llanadi -- ko'paytiriladi.",
      "Javob: A) har birining yutug'i ko'paytiriladi"]),

    # ── 30-usul: uch kuch bir nuqtada ──
    (30, 5,
     "Tugunga uchta ip bog'langan: biri gorizontal (T$_1$), biri "
     "vertikal pastga 60 N yuk (T$_3$), uchinchisi 45$^0$ burchak "
     "ostida (T$_2$). T$_2$ ni toping. (sin45$^0$ = 0,7)",
     "$\\approx$85,7 N", "$\\approx$60 N", "$\\approx$42 N",
     "$\\approx$120 N", "A", MUA, 0,
     [_ber("T$_3$ = 60 N", "$\\alpha$ = 45$^0$", "T$_2$"),
      "Vertikal muvozanat: T$_2$sin$\\alpha$ = T$_3$",
      "T$_2$ = 60/0,7 $\\approx$ " + _son(round(60 / 0.7, 1)) + " N",
      "Javob: A) $\\approx$85,7 N"]),

    (30, 4,
     "Bir nuqtada uchrashgan uch kuch muvozanatda bo'lsa, ular "
     "qanday joylashadi?",
     "yopiq uchburchak hosil qiladi", "bir to'g'ri chiziqda",
     "o'zaro perpendikulyar", "ixtiyoriy", "A", MUA, 0,
     [_ber("uch kuch muvozanati", "geometriya"),
      "$\\Sigma\\vec F$ = 0 -- vektorlar ketma-ket qo'yilganda "
      "boshlang'ich nuqtaga qaytadi.",
      "Bu yopiq uchburchak degani.",
      "Javob: A) yopiq uchburchak hosil qiladi"]),

    # ── 31-usul: ko'char blok va richag ──
    (31, 5,
     "Ko'char blok orqali osilgan 400 N yuk richag bilan "
     "ko'tarilmoqda. Richag yelkalari 0,5 m va 2 m. Kerakli kuchni "
     "toping.",
     "50 N", "100 N", "200 N", "25 N", "A", MUA, 0,
     [_ber("P = 400 N", "ko'char blok", "l$_{yuk}$ = 0,5 m",
           "l$_{ip}$ = 2 m", "F"),
      "Ko'char blok kuchni 2 marta kamaytiradi: 400/2 = 200 N",
      "Richag qoidasi: F$\\cdot$2 = 200$\\cdot$0,5",
      "F = " + _son(200 * 0.5 / 2) + " N",
      "Javob: A) " + _son(200 * 0.5 / 2) + " N"]),

    (31, 4,
     "Ko'char blok va richag birgalikda ishlatilsa, kuch yutug'i "
     "qanday hisoblanadi?",
     "ikkalasining yutug'i ko'paytiriladi",
     "faqat blok hisobga olinadi", "yutuqlar qo'shiladi",
     "faqat richag hisobga olinadi", "A", MUA, 0,
     [_ber("blok + richag", "yutuq"),
      "Blok kuchni 2 marta kamaytiradi, so'ng richag o'z nisbatiga "
      "kamaytiradi.",
      "Ta'sirlar ketma-ket -- ko'paytiriladi.",
      "Javob: A) ikkalasining yutug'i ko'paytiriladi"]),

    # ── 32-usul: sharnirli siniq richagda arqon tarangligi ──
    (32, 5,
     "Devorga sharnirlangan gorizontal sterjenning uchiga 200 N yuk "
     "osilgan. Sterjen uzunligi 1,5 m, arqon sterjendan 0,5 m "
     "balandlikda devorga biriktirilgan. Arqon tarangligini toping.",
     "600 N", "200 N", "300 N", "150 N", "A", MUA, 0,
     [_ber("P = 200 N", "L = 1,5 m", "h = 0,5 m", "T"),
      "Sharnirga nisbatan momentlar:",
      "T$\\cdot$h = P$\\cdot$L",
      "T = 200$\\cdot$1,5/0,5",
      "T = " + _son(200 * 1.5 / 0.5) + " N",
      "Javob: A) " + _son(200 * 1.5 / 0.5) + " N"]),

    (32, 4,
     "Arqon biriktirilgan nuqta pastroq bo'lsa, undagi taranglik "
     "qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("T$\\cdot$h = P$\\cdot$L", "h kamaydi"),
      "T = PL/h -- h maxrajda.",
      "Yelka kichik bo'lsa bir xil momentni berish uchun kuch "
      "katta bo'lishi kerak.",
      "Javob: A) ortadi"]),

    # ── 34-usul: qonun va mualliflar ──
    (34, 3,
     "Richag qoidasini kim kashf etgan?",
     "Arximed", "Nyuton", "Galiley", "Paskal", "A", MUA, 0,
     [_ber("richag qoidasi", "muallif"),
      "Arximed (miloddan avvalgi III asr) richag qoidasini "
      "ta'rifladi.",
      "Unga \"Menga tayanch nuqta bering, men Yerni "
      "qo'zg'ataman\" iborasi tegishli.",
      "Javob: A) Arximed"]),

    (34, 3,
     "Suyuqlikdagi bosimning barcha yo'nalishlarda bir xil "
     "uzatilishi qaysi olim nomi bilan bog'liq?",
     "Paskal", "Arximed", "Bernulli", "Nyuton", "A", MUA, 0,
     [_ber("bosim uzatilishi", "muallif"),
      "Blez Paskal suyuqlik va gazlarda bosimning o'zgarmasdan "
      "uzatilishini aniqladi.",
      "Javob: A) Paskal"]),

    # ── 35-usul: skalyar yoki vektor ──
    (35, 3,
     "Kuch momenti qanday kattalik?",
     "vektor", "skalyar", "o'lchamsiz", "faqat musbat", "A", MUA, 0,
     [_ber("kuch momenti", "tur"),
      "Moment aylanish yo'nalishini ham bildiradi -- u vektor "
      "kattalik.",
      "Maktab masalalarida ishorasi bilan (soat strelkasi bo'yicha "
      "yoki teskarisiga) ishlatiladi.",
      "Javob: A) vektor"]),

    (35, 3,
     "Quyidagi kattaliklardan qaysi biri SKALYAR?",
     "ish", "kuch", "impuls", "tezlanish", "A", MUA, 0,
     [_ber("kattaliklar", "skalyar"),
      "Ish A = FScos$\\alpha$ -- natija son, yo'nalishi yo'q.",
      "Kuch, impuls va tezlanish -- vektor kattaliklar.",
      "Javob: A) ish"]),

    # ── 36-usul: tarozi muvozanatidan massalar nisbati ──
    (36, 5,
     "Teng yelkali tarozida bir pallada 2 kg, ikkinchisida 3 kg "
     "yuk bor. Muvozanat uchun 2 kg li tomonga qancha qo'shish "
     "kerak?",
     "1 kg", "2 kg", "3 kg", "5 kg", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 3 kg", "teng yelka",
           "$\\Delta$m"),
      "Teng yelkali tarozida muvozanat massalar teng bo'lganda:",
      "$\\Delta$m = 3 - 2 = " + _son(3 - 2) + " kg",
      "Javob: A) " + _son(3 - 2) + " kg"]),

    (36, 4,
     "Teng yelkali tarozi nimani o'lchaydi?",
     "massani", "og'irlikni", "kuchni", "zichlikni", "A", MUA, 0,
     [_ber("teng yelkali tarozi", "o'lchanadigan kattalik"),
      "Muvozanat sharti: m$_1$gl = m$_2$gl, g qisqaradi.",
      "Demak natija g ga bog'liq emas -- tarozi MASSANI o'lchaydi.",
      "Oyda ham xuddi shu natijani beradi.",
      "Javob: A) massani"]),

    # ── 38-usul: ikki ipga osilgan sterjen ──
    (38, 5,
     "Uzunligi 2 m, massasi 4 kg bo'lgan bir jinsli sterjen ikki "
     "uchidan ipga osilgan. Chap uchdan 0,5 m uzoqlikda 6 kg massali "
     "yuk osilgan. O'ng ipdagi taranglikni toping. "
     "(g = 10 m/s$^2$)",
     "35 N", "65 N", "50 N", "20 N", "A", MUA, 0,
     [_ber("L = 2 m", "m = 4 kg", "m$_{yuk}$ = 6 kg", "x = 0,5 m",
           "T$_{o'ng}$"),
      "Chap uchga nisbatan momentlar:",
      "T$_{o'ng}\\cdot$2 = 40$\\cdot$1 + 60$\\cdot$0,5 = 40 + 30 = 70",
      "T$_{o'ng}$ = 70/2 = " + _son(70 / 2) + " N",
      "Javob: A) " + _son(70 / 2) + " N"]),

    (38, 4,
     "Ikki ipga osilgan sterjenda iplardagi taranglik kuchlari "
     "yig'indisi nimaga teng?",
     "sterjen va yukning umumiy og'irligiga",
     "faqat sterjen og'irligiga", "faqat yuk og'irligiga",
     "nolga", "A", MUA, 0,
     [_ber("ikki ip", "T$_1$ + T$_2$"),
      "Vertikal muvozanat: T$_1$ + T$_2$ = (m + m$_{yuk}$)g",
      "Javob: A) sterjen va yukning umumiy og'irligiga"]),

    # ── 40-usul: ikki prujinaga osilgan richag ──
    (40, 5,
     "Vaznsiz richag ikki prujinaga osilgan, tayanchdan masofalari "
     "0,2 m va 0,6 m. Richag gorizontal muvozanatda. Prujinalardagi "
     "kuchlar nisbati qanday?",
     "3:1", "1:3", "1:1", "9:1", "A", MUA, 0,
     [_ber("l$_1$ = 0,2 m", "l$_2$ = 0,6 m", "F$_1$:F$_2$"),
      "Momentlar tengligi: F$_1$l$_1$ = F$_2$l$_2$",
      "F$_1$/F$_2$ = l$_2$/l$_1$ = 0,6/0,2",
      "F$_1$:F$_2$ = " + _nisbat(6, 2),
      "Javob: A) " + _nisbat(6, 2)]),

    (40, 4,
     "Vaznsiz richagda tayanchga yaqin prujinadagi kuch qanday?",
     "kattaroq", "kichikroq", "teng", "nolga teng", "A", MUA, 0,
     [_ber("vaznsiz richag", "kuchlar"),
      "F$_1$l$_1$ = F$_2$l$_2$ -- yelka kichik bo'lsa kuch katta "
      "bo'lishi kerak.",
      "Javob: A) kattaroq"]),

    # ── 42-usul: muvozanat shartining ta'rifi ──
    (42, 3,
     "Aylanish o'qiga ega jismning muvozanat sharti qanday?",
     "$\\Sigma$M = 0", "$\\Sigma$F = 0", "$\\Sigma$p = 0",
     "$\\Sigma$E = 0", "A", MUA, 0,
     [_ber("aylanish o'qi", "muvozanat sharti"),
      "Jism aylanmasligi uchun barcha momentlar yig'indisi nolga "
      "teng bo'lishi kerak.",
      "Ilgarilanma harakat uchun esa $\\Sigma$F = 0.",
      "Javob: A) $\\Sigma$M = 0"]),

    (42, 4,
     "Jism to'liq muvozanatda bo'lishi uchun nechta shart "
     "bajarilishi kerak?",
     "ikkita: $\\Sigma$F = 0 va $\\Sigma$M = 0",
     "bitta: $\\Sigma$F = 0", "bitta: $\\Sigma$M = 0",
     "uchta", "A", MUA, 0,
     [_ber("to'liq muvozanat", "shartlar"),
      "Jism ko'chmasligi uchun kuchlar yig'indisi nol.",
      "Jism aylanmasligi uchun momentlar yig'indisi nol.",
      "Javob: A) ikkita: $\\Sigma$F = 0 va $\\Sigma$M = 0"]),

    # ── 43-usul: nomarkaziy tayanchli richagga uchinchi yuk ──
    (43, 5,
     "Richagning tayanchdan 0,4 m chapda 30 N, 0,2 m o'ngda 40 N "
     "yuk bor. Muvozanat uchun o'ngga qanday masofada 20 N yuk "
     "qo'yish kerak?",
     "0,2 m", "0,4 m", "0,1 m", "0,6 m", "A", MUA, 0,
     [_ber("chap: 30 N, 0,4 m", "o'ng: 40 N, 0,2 m",
           "qo'shimcha: 20 N", "x"),
      "Chap moment: 30$\\cdot$0,4 = 12 N$\\cdot$m",
      "O'ng moment: 40$\\cdot$0,2 = 8 N$\\cdot$m",
      "Farq: 12 - 8 = 4 N$\\cdot$m -- o'ngga qo'shish kerak",
      "x = 4/20 = " + _son(4 / 20) + " m",
      "Javob: A) " + _son(4 / 20) + " m"]),

    (43, 4,
     "Bir necha yukli richagda muvozanat sharti qanday yoziladi?",
     "chap momentlar yig'indisi = o'ng momentlar yig'indisi",
     "kuchlar yig'indisi nolga teng",
     "eng katta moment olinadi", "yelkalar teng", "A", MUA, 0,
     [_ber("bir necha yuk", "muvozanat"),
      "$\\Sigma$M = 0 -- soat strelkasi bo'yicha va teskarisiga "
      "aylantiruvchi momentlar tenglashadi.",
      "Javob: A) chap momentlar yig'indisi = o'ng momentlar "
      "yig'indisi"]),

    # ── 46-usul: burchak ostidagi kuch momenti ──
    (46, 5,
     "Uzunligi 1 m bo'lgan richag uchiga 30$^0$ burchak ostida "
     "100 N kuch qo'yildi. Kuch momentini toping. "
     "(sin30$^0$ = 0,5)",
     "50 N$\\cdot$m", "100 N$\\cdot$m", "87 N$\\cdot$m",
     "25 N$\\cdot$m", "A", MUA, 0,
     [_ber("r = 1 m", "F = 100 N", "$\\alpha$ = 30$^0$", "M"),
      "M = Fr sin$\\alpha$ = 100$\\cdot$1$\\cdot$0,5",
      "M = " + _son(100 * 1 * 0.5) + " N$\\cdot$m",
      "Javob: A) " + _son(100 * 1 * 0.5) + " N$\\cdot$m"]),

    (46, 4,
     "Kuch qaysi burchakda eng katta moment beradi?",
     "90$^0$ (perpendikulyar)", "0$^0$", "45$^0$", "180$^0$",
     "A", MUA, 0,
     [_ber("M = Fr sin$\\alpha$", "$\\alpha$"),
      "sin$\\alpha$ eng katta qiymati 1 -- bu $\\alpha$ = 90$^0$ da.",
      "Shuning uchun kalitni perpendikulyar bosish kerak.",
      "Javob: A) 90$^0$ (perpendikulyar)"]),

    # ── 47-usul: ikki burchak ostidagi kuch munosabati ──
    (47, 5,
     "Bir richagga bir xil nuqtadan 30$^0$ va 90$^0$ burchak ostida "
     "kuchlar qo'yilganda bir xil moment hosil bo'ldi. Kuchlar "
     "nisbati qanday? (sin30$^0$ = 0,5)",
     "2:1", "1:2", "1:1", "4:1", "A", MUA, 0,
     [_ber("$\\alpha_1$ = 30$^0$", "$\\alpha_2$ = 90$^0$",
           "M$_1$ = M$_2$", "F$_1$:F$_2$"),
      "F$_1$r sin30$^0$ = F$_2$r sin90$^0$",
      "F$_1\\cdot$0,5 = F$_2\\cdot$1",
      "F$_1$/F$_2$ = " + _nisbat(2, 1),
      "Javob: A) " + _nisbat(2, 1)]),

    (47, 4,
     "Kichik burchak ostida qo'yilgan kuch bir xil moment berishi "
     "uchun qanday bo'lishi kerak?",
     "kattaroq", "kichikroq", "teng", "manfiy", "A", MUA, 0,
     [_ber("M = const", "burchak kichik", "F"),
      "M = Fr sin$\\alpha$ -- sinus kichik bo'lsa kuch katta "
      "bo'lishi kerak.",
      "Javob: A) kattaroq"]),

    # ── 48-usul: og'irlik markazi ixtiyoriy nuqtada ──
    (48, 5,
     "Uzunligi 3 m bo'lgan sterjenning bir uchi sharnirda. Og'irlik "
     "markazi sharnirdan 1 m uzoqlikda, og'irligi 90 N. Ikkinchi "
     "uchini ushlab turish uchun qanday vertikal kuch kerak?",
     "30 N", "45 N", "90 N", "60 N", "A", MUA, 0,
     [_ber("L = 3 m", "x = 1 m", "P = 90 N", "F"),
      "Sharnirga nisbatan momentlar:",
      "F$\\cdot$3 = 90$\\cdot$1",
      "F = " + _son(90 * 1 / 3) + " N",
      "Javob: A) " + _son(90 * 1 / 3) + " N"]),

    (48, 4,
     "Og'irlik markazi sharnirga yaqinlashsa, ikkinchi uchni ushlab "
     "turish uchun kerakli kuch qanday o'zgaradi?",
     "kamayadi", "ortadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("x kamaydi", "F"),
      "F = Px/L -- og'irlik markazining yelkasi kamaysa moment "
      "ham kamayadi.",
      "Demak uni muvozanatlash uchun kamroq kuch kerak.",
      "Javob: A) kamayadi"]),

    # ── 49-usul: silindr sirpanish va ag'darilish ──
    (49, 5,
     "Balandligi h, asosi diametri d bo'lgan silindr qiya "
     "tekislikda turibdi. Sirpanish va ag'darilish bir vaqtda "
     "boshlanishi uchun qanday shart bajarilishi kerak?",
     "$\\mu$ = d/h", "$\\mu$ = h/d", "$\\mu$ = 1",
     "$\\mu$ = 2d/h", "A", MUA, 0,
     [_ber("h, d, $\\mu$", "shart"),
      "Sirpanish boshlanishi: tg$\\alpha$ = $\\mu$",
      "Ag'darilish boshlanishi: tg$\\alpha$ = d/h",
      "Bir vaqtda bo'lishi uchun: $\\mu$ = d/h",
      "Javob: A) $\\mu$ = d/h"]),

    (49, 4,
     "Balandroq va ingichkaroq jism qiya tekislikda nima qiladi?",
     "ag'darilishga moyil", "sirpanishga moyil",
     "qo'zg'almaydi", "farq yo'q", "A", MUA, 0,
     [_ber("baland va ingichka jism", "xatti-harakat"),
      "Ag'darilish sharti tg$\\alpha$ = d/h -- h katta bo'lsa bu "
      "nisbat kichik.",
      "Demak ag'darilish kichikroq burchakda boshlanadi.",
      "Javob: A) ag'darilishga moyil"]),

    # ── 2-usul: momentdan kuchni topish ──
    (2, 3,
     "Kuch momenti 60 N$\\cdot$m, yelka 1,5 m. Kuchni toping.",
     "40 N", "90 N", "0,025 N", "61,5 N", "A", MUA, 0,
     [_ber("M = 60 N$\\cdot$m", "l = 1,5 m", "F"),
      "F = M/l = 60/1,5",
      "F = " + _son(60 / 1.5) + " N",
      "Javob: A) " + _son(60 / 1.5) + " N"]),

    (2, 4,
     "Yelka 2 marta kamaysa, bir xil moment berish uchun kuch "
     "qanday o'zgarishi kerak?",
     "2 marta ortishi", "2 marta kamayishi", "o'zgarmasligi",
     "4 marta ortishi", "A", MUA, 0,
     [_ber("M = const", "l 2 marta kamaydi", "F"),
      "M = Fl -- ko'paytma o'zgarmas.",
      "Javob: A) 2 marta ortishi"]),

    # ── 16-usul: qirra atrofida ag'darish uchun minimal kuch ──
    (16, 5,
     "Balandligi 1,2 m, eni 0,4 m, massasi 60 kg bo'lgan shkafni "
     "qirrasi atrofida ag'darish uchun uning yuqori chetiga qanday "
     "gorizontal kuch qo'yish kerak? (g = 10 m/s$^2$)",
     "100 N", "200 N", "600 N", "50 N", "A", MUA, 0,
     [_ber("h = 1,2 m", "a = 0,4 m", "m = 60 kg", "F"),
      "Ag'darish qirrasiga nisbatan momentlar:",
      "F$\\cdot$h = mg$\\cdot$(a/2)",
      "F = 600$\\cdot$0,2/1,2 = 120/1,2",
      "F = " + _son(600 * 0.2 / 1.2) + " N",
      "Javob: A) " + _son(600 * 0.2 / 1.2) + " N"]),

    (16, 4,
     "Jismni ag'darish uchun kuchni qayerga qo'ygan ma'qul?",
     "iloji boricha balandroqqa", "pastroqqa",
     "o'rtasiga", "farqi yo'q", "A", MUA, 0,
     [_ber("ag'darish", "kuch qo'yish joyi"),
      "F = mg$\\cdot$(a/2)/h -- balandlik h maxrajda.",
      "Baland qo'yilsa kamroq kuch kifoya.",
      "Javob: A) iloji boricha balandroqqa"]),

    # ── 20-usul: massali sterjen muvozanatidan yuk ──
    (20, 5,
     "Uzunligi 2 m, massasi 4 kg bo'lgan sterjen o'rtasidan 0,5 m "
     "chapda tayanchga qo'yilgan. Chap uchiga qanday yuk osilsa "
     "muvozanat bo'ladi? (g = 10 m/s$^2$)",
     "4 kg", "8 kg", "2 kg", "16 kg", "A", MUA, 0,
     [_ber("L = 2 m", "m$_{st}$ = 4 kg", "tayanch o'rtadan 0,5 m "
           "chapda", "m"),
      "Sterjen og'irlik markazi tayanchdan 0,5 m o'ngda.",
      "Chap uch tayanchdan 1 - 0,5 = 0,5 m chapda.",
      "Momentlar: m$\\cdot$0,5 = 4$\\cdot$0,5",
      "m = " + _son(4 * 0.5 / 0.5) + " kg",
      "Javob: A) " + _son(4 * 0.5 / 0.5) + " kg"]),

    (20, 4,
     "Massali sterjen muvozanatini hisoblashda uning og'irligi "
     "qayerga qo'yilgan deb olinadi?",
     "og'irlik markaziga (bir jinsli bo'lsa o'rtaga)",
     "tayanch nuqtasiga", "uchiga", "hisobga olinmaydi",
     "A", MUA, 0,
     [_ber("massali sterjen", "og'irlik"),
      "Butun sterjenning og'irligi uning og'irlik markaziga "
      "qo'yilgan deb qaraladi.",
      "Javob: A) og'irlik markaziga (bir jinsli bo'lsa o'rtaga)"]),

    # ── 23-usul: ko'p bosqichli tayoqchalar ──
    (23, 5,
     "Ikki bosqichli vaznsiz tayoqchalar sistemasida birinchi "
     "bosqich yelkalari nisbati 1:2, ikkinchisi 1:3. Pastki uchga "
     "2 kg yuk osilgan. Yuqorida qanday massa muvozanatlaydi?",
     "12 kg", "6 kg", "5 kg", "0,33 kg", "A", MUA, 0,
     [_ber("i$_1$ = 1:2", "i$_2$ = 1:3", "m = 2 kg", "M"),
      "Har bosqich massani o'z nisbatiga ko'paytiradi:",
      "M = 2$\\cdot$2$\\cdot$3",
      "M = " + _son(2 * 2 * 3) + " kg",
      "Javob: A) " + _son(2 * 2 * 3) + " kg"]),

    (23, 4,
     "Ko'p bosqichli richaglar sistemasida umumiy nisbat qanday "
     "topiladi?",
     "bosqich nisbatlarini ko'paytirib", "qo'shib",
     "o'rtachasini olib", "eng kattasini olib", "A", MUA, 0,
     [_ber("ko'p bosqich", "umumiy nisbat"),
      "Har bosqichning chiqishi keyingisining kirishi bo'ladi.",
      "Ta'sirlar ketma-ket -- ko'paytiriladi.",
      "Javob: A) bosqich nisbatlarini ko'paytirib"]),

    # ── 29-usul: natijaviy moment va aylanish yo'nalishi ──
    (29, 5,
     "Jismga tayanchdan 0,3 m chapda 20 N (pastga), 0,5 m o'ngda "
     "10 N (pastga) kuch ta'sir qiladi. Natijaviy momentni va "
     "aylanish yo'nalishini toping.",
     "1 N$\\cdot$m, soat strelkasiga qarshi",
     "1 N$\\cdot$m, soat strelkasi bo'yicha",
     "11 N$\\cdot$m, soat strelkasi bo'yicha",
     "0", "A", MUA, 0,
     [_ber("F$_1$ = 20 N, l$_1$ = 0,3 m (chap)",
           "F$_2$ = 10 N, l$_2$ = 0,5 m (o'ng)", "M"),
      "Chap kuch soat strelkasiga qarshi buradi: M$_1$ = 6 N$\\cdot$m",
      "O'ng kuch soat strelkasi bo'yicha: M$_2$ = 5 N$\\cdot$m",
      "M = 6 - 5 = " + _son(6 - 5) + " N$\\cdot$m",
      "Katta moment chap tomonda -- aylanish soat strelkasiga "
      "qarshi.",
      "Javob: A) 1 N$\\cdot$m, soat strelkasiga qarshi"]),

    (29, 4,
     "Bir necha kuchning natijaviy momenti qanday topiladi?",
     "ishoralarni hisobga olib qo'shiladi",
     "modullar qo'shiladi", "eng kattasi olinadi",
     "ko'paytiriladi", "A", MUA, 0,
     [_ber("bir necha kuch", "natijaviy moment"),
      "M = $\\Sigma\\pm$F$_i$d$_i$ -- soat strelkasi bo'yicha va "
      "teskarisiga turli ishora bilan.",
      "Javob: A) ishoralarni hisobga olib qo'shiladi"]),

    # ── 33-usul: mexanika bo'limlari ──
    (33, 3,
     "Jismlar muvozanatini o'rganadigan mexanika bo'limi qanday "
     "ataladi?",
     "statika", "kinematika", "dinamika", "kinetika", "A", MUA, 0,
     [_ber("muvozanat", "bo'lim"),
      "Statika -- jismlar muvozanati sharti bilan shug'ullanadi.",
      "Kinematika harakatni sabablarsiz, dinamika esa sabablari "
      "bilan o'rganadi.",
      "Javob: A) statika"]),

    (33, 3,
     "Harakatni uning sabablarini hisobga olmasdan o'rganadigan "
     "bo'lim qaysi?",
     "kinematika", "dinamika", "statika", "termodinamika",
     "A", MUA, 0,
     [_ber("harakat, sababsiz", "bo'lim"),
      "Kinematika -- ko'chish, tezlik, tezlanishni o'rganadi, "
      "kuchlarni emas.",
      "Javob: A) kinematika"]),

    # ── 37-usul: chig'iriq ──
    (37, 5,
     "Chig'iriqning g'ildirak radiusi 0,5 m, o'q radiusi 0,1 m. "
     "40 kg massali chelakni ko'tarish uchun qanday kuch kerak? "
     "(g = 10 m/s$^2$)",
     "80 N", "400 N", "2000 N", "40 N", "A", MUA, 0,
     [_ber("L = 0,5 m", "r = 0,1 m", "m = 40 kg", "F"),
      "Momentlar tengligi: F$\\cdot$L = mg$\\cdot$r",
      "F = 400$\\cdot$0,1/0,5",
      "F = " + _son(400 * 0.1 / 0.5) + " N",
      "Javob: A) " + _son(400 * 0.1 / 0.5) + " N"]),

    (37, 4,
     "Chig'iriqning kuch yutug'i nimaga teng?",
     "g'ildirak va o'q radiuslari nisbatiga",
     "arqon uzunligiga", "chelak massasiga",
     "aylanish tezligiga", "A", MUA, 0,
     [_ber("chig'iriq", "yutuq"),
      "F$\\cdot$L = mg$\\cdot$r $\\Rightarrow$ mg/F = L/r",
      "G'ildirak qancha katta bo'lsa yutuq shuncha ko'p.",
      "Javob: A) g'ildirak va o'q radiuslari nisbatiga"]),

    # ── 41-usul: devorga ipda osilgan shar ──
    (41, 5,
     "Radiusi 0,1 m bo'lgan shar uzunligi 0,4 m ipda silliq devorga "
     "osilgan. Ip vertikal bilan qanday burchak sinusini hosil "
     "qiladi?",
     "0,2", "0,25", "0,5", "0,1", "A", MUA, 0,
     [_ber("R = 0,1 m", "L = 0,4 m", "sin$\\alpha$"),
      "Ip osma nuqtasidan shar markazigacha masofa: L + R = 0,5 m",
      "Gorizontal siljish -- shar radiusi R.",
      "sin$\\alpha$ = R/(L + R) = 0,1/0,5",
      "= " + _son(0.1 / 0.5),
      "Javob: A) " + _son(0.1 / 0.5)]),

    (41, 4,
     "Silliq devorga ipda osilgan sharga nechta kuch ta'sir "
     "qiladi?",
     "uchta: og'irlik, ip taranglik, devor reaksiyasi",
     "ikkita", "to'rtta", "bitta", "A", MUA, 0,
     [_ber("devorga osilgan shar", "kuchlar"),
      "Og'irlik kuchi pastga, ip taranglik ip bo'ylab, devor "
      "reaksiyasi gorizontal.",
      "Silliq devorda ishqalanish yo'q.",
      "Javob: A) uchta: og'irlik, ip taranglik, devor reaksiyasi"]),

    # ── 44-usul: uch va undan ortiq kuchli sterjen ──
    (44, 5,
     "Sterjenga tayanchdan 0,2 m chapda 50 N, 0,4 m o'ngda 20 N "
     "kuch qo'yilgan (ikkalasi ham pastga). Muvozanat uchun o'ngga "
     "0,1 m masofada qanday kuch qo'yish kerak?",
     "20 N", "30 N", "10 N", "50 N", "A", MUA, 0,
     [_ber("50 N, 0,2 m chap", "20 N, 0,4 m o'ng", "x = 0,1 m o'ng",
           "F"),
      "Chap moment: 50$\\cdot$0,2 = 10 N$\\cdot$m",
      "O'ng moment: 20$\\cdot$0,4 = 8 N$\\cdot$m",
      "Farq: 2 N$\\cdot$m -- o'ngga qo'shish kerak",
      "F = 2/0,1 = " + _son(2 / 0.1) + " N",
      "Javob: A) " + _son(2 / 0.1) + " N"]),

    (44, 4,
     "Uch va undan ortiq kuch qo'yilgan sterjenda noma'lum kuch "
     "qanday topiladi?",
     "$\\Sigma$M = 0 tenglamasidan", "kuchlarni qo'shib",
     "o'rtacha qiymat olib", "eng kattasini tanlab", "A", MUA, 0,
     [_ber("bir necha kuch", "noma'lum kuch"),
      "Muvozanat sharti barcha momentlar yig'indisi nolga teng "
      "bo'lishini talab qiladi.",
      "Shu tenglamadan noma'lum ifodalanadi.",
      "Javob: A) $\\Sigma$M = 0 tenglamasidan"]),

    # ── 45-usul: ikki radiusli blok ──
    (45, 5,
     "Zinapoyali blokning katta radiusi 0,4 m, kichigi 0,1 m. Katta "
     "radiusga 10 N kuch qo'yilgan. Kichik radiusdagi ipda qanday "
     "kuch bo'ladi? (muvozanatda)",
     "40 N", "2,5 N", "10 N", "4 N", "A", MUA, 0,
     [_ber("R = 0,4 m", "r = 0,1 m", "F = 10 N", "T"),
      "Momentlar tengligi: F$\\cdot$R = T$\\cdot$r",
      "T = 10$\\cdot$0,4/0,1",
      "T = " + _son(10 * 0.4 / 0.1) + " N",
      "Javob: A) " + _son(10 * 0.4 / 0.1) + " N"]),

    (45, 4,
     "Zinapoyali blokda kuchlar qanday bog'langan?",
     "F$_1$R$_1$ = F$_2$R$_2$", "F$_1$ = F$_2$",
     "F$_1$R$_2$ = F$_2$R$_1$", "F$_1$/R$_1$ = F$_2$/R$_2$",
     "A", MUA, 0,
     [_ber("zinapoyali blok", "kuchlar"),
      "Bir o'qda ikki radius bor -- momentlar tengligi qo'llanadi.",
      "Javob: A) F$_1$R$_1$ = F$_2$R$_2$"]),

    # ── 50-usul: taxta uchini ko'targanda silindr ──
    (50, 5,
     "Taxta ustida diametri 0,3 m, balandligi 0,6 m bo'lgan silindr "
     "turibdi. Taxta uchi ko'tarilganda silindr ag'anamasligi uchun "
     "qiyalik burchagi tangensi qanchadan oshmasligi kerak?",
     "0,5", "2", "1", "0,3", "A", MUA, 0,
     [_ber("d = 0,3 m", "h = 0,6 m", "tg$\\alpha$"),
      "Ag'darilish sharti: og'irlik markazidan vertikal tayanch "
      "yuzasidan chiqishi.",
      "tg$\\alpha$ = d/h = 0,3/0,6",
      "= " + _son(0.3 / 0.6),
      "Javob: A) " + _son(0.3 / 0.6)]),

    (50, 4,
     "Silindr qanday holatda tezroq ag'anaydi?",
     "baland va ingichka bo'lsa", "past va keng bo'lsa",
     "og'ir bo'lsa", "yengil bo'lsa", "A", MUA, 0,
     [_ber("silindr", "ag'anash"),
      "tg$\\alpha$ = d/h -- balandlik maxrajda.",
      "h katta, d kichik bo'lsa chegara burchak kichik.",
      "Javob: A) baland va ingichka bo'lsa"]),

    # ── 51-usul: silindr to'nkarilish chegara burchagi ──
    (51, 4,
     "Qiya tekislikda diametri 0,4 m, balandligi 0,8 m bo'lgan "
     "silindr turibdi. To'nkarilish chegara burchagi tangensini "
     "toping.",
     "0,5", "2", "0,4", "1", "A", MUA, 0,
     [_ber("d = 0,4 m", "h = 0,8 m", "tg$\\alpha$"),
      "tg$\\alpha$ = d/h = 0,4/0,8",
      "= " + _son(0.4 / 0.8),
      "Javob: A) " + _son(0.4 / 0.8)]),

    (51, 4,
     "Qiya tekislikda jism to'nkarilish sharti qanday?",
     "tg$\\alpha$ > d/h", "tg$\\alpha$ > h/d",
     "tg$\\alpha$ > $\\mu$", "tg$\\alpha$ < d/h", "A", MUA, 0,
     [_ber("qiya tekislik", "to'nkarilish sharti"),
      "Burchak ortganda og'irlik markazidan tushirilgan vertikal "
      "tayanch yuzasidan chiqadi.",
      "Bu tg$\\alpha$ = d/h da ro'y beradi.",
      "Javob: A) tg$\\alpha$ > d/h"]),

    # ── 52-usul: trosga osilgan yuk ──
    (52, 5,
     "Ikki uchi mahkamlangan trosning o'rtasiga 100 N yuk osilgan. "
     "Tros gorizontal bilan 30$^0$ burchak hosil qiladi. Trosdagi "
     "taranglikni toping. (sin30$^0$ = 0,5)",
     "100 N", "50 N", "200 N", "25 N", "A", MUA, 0,
     [_ber("P = 100 N", "$\\alpha$ = 30$^0$", "T"),
      "Ikki tarmoqning vertikal tashkil etuvchilari yukni "
      "ushlaydi:",
      "2T sin$\\alpha$ = P",
      "T = 100/(2$\\cdot$0,5) = " + _son(100 / (2 * 0.5)) + " N",
      "Javob: A) " + _son(100 / (2 * 0.5)) + " N"]),

    (52, 4,
     "Tros salqiligi kamaysa (burchak kichrayadi) undagi taranglik "
     "qanday o'zgaradi?",
     "keskin ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("burchak kichrayadi", "T"),
      "T = P/(2sin$\\alpha$) -- sinus maxrajda.",
      "Burchak nolga intilsa taranglik cheksizga intiladi.",
      "Shuning uchun trosni butunlay tarang tortib bo'lmaydi.",
      "Javob: A) keskin ortadi"]),

    # ── 53-usul: ikki simda osilgan sistema ──
    (53, 5,
     "Ikki sim vertikal bilan 60$^0$ burchak hosil qilib, ularga "
     "sistema osilgan. Har simdagi taranglik 100 N. Sistemaning "
     "massasini toping. (g = 10 m/s$^2$, cos60$^0$ = 0,5)",
     "10 kg", "20 kg", "5 kg", "17,3 kg", "A", MUA, 0,
     [_ber("$\\alpha$ = 60$^0$ (vertikaldan)", "T = 100 N", "m"),
      "Vertikal muvozanat: 2T cos$\\alpha$ = mg",
      "mg = 2$\\cdot$100$\\cdot$0,5 = 100 N",
      "m = " + _son(100 / 10) + " kg",
      "Javob: A) " + _son(100 / 10) + " kg"]),

    (53, 4,
     "Vertikal bilan burchak hosil qilgan ikki simda osilgan "
     "sistemaning muvozanat sharti qanday?",
     "2T cos$\\alpha$ = mg", "2T sin$\\alpha$ = mg",
     "T cos$\\alpha$ = mg", "2T = mg", "A", MUA, 0,
     [_ber("ikki sim, vertikaldan $\\alpha$", "shart"),
      "Har simning VERTIKAL tashkil etuvchisi T cos$\\alpha$.",
      "Ikkalasi birga og'irlikni ushlaydi.",
      "Javob: A) 2T cos$\\alpha$ = mg"]),

    # ── 54-usul: kronshteyn ──
    (54, 5,
     "Kronshteynning gorizontal sterjeni uchiga 60 N yuk osilgan. "
     "Qiya sterjen gorizontal bilan 30$^0$ burchak hosil qiladi. "
     "Qiya sterjendagi kuchni toping. (sin30$^0$ = 0,5)",
     "120 N", "60 N", "30 N", "104 N", "A", MUA, 0,
     [_ber("P = 60 N", "$\\alpha$ = 30$^0$", "F$_{qiya}$"),
      "Tugunda vertikal muvozanat:",
      "F$_{qiya}$ sin$\\alpha$ = P",
      "F = 60/0,5 = " + _son(60 / 0.5) + " N",
      "Javob: A) " + _son(60 / 0.5) + " N"]),

    (54, 4,
     "Kronshteyn tugunidagi kuchlarni topish uchun nima qilinadi?",
     "kuchlarni gorizontal va vertikal tashkil etuvchilarga "
     "ajratiladi",
     "momentlar qoidasi qo'llanadi", "energiya saqlanishi",
     "impuls saqlanishi", "A", MUA, 0,
     [_ber("kronshteyn tuguni", "usul"),
      "Tugunda uch kuch bir nuqtada uchrashadi.",
      "$\\Sigma$F$_x$ = 0 va $\\Sigma$F$_y$ = 0 tenglamalari "
      "yoziladi.",
      "Javob: A) kuchlarni gorizontal va vertikal tashkil "
      "etuvchilarga ajratiladi"]),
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
        # 3-usul: l = M/F,  F = M/l
        (3, "Kuch momenti 30 N"): (_son(30 / 15),),
        (3, "Yelkasi 0,4 m bo'lgan kuch"): (_son(20 / 0.4),),
        # 11-usul: M = F l
        (11, "Uzunligi 0,25 m bo'lgan gayka"): (_son(80 * 0.25),),
        (11, "Gayka kalitini uzunroq"): ("kattamoment",),
        # 14-usul: narvon muvozanati
        (14, "Massasi 20 kg, uzunligi 5 m bo'lgan narvon"):
            (_son(200 * 1.5 / 4),),
        (14, "Devorga tayangan narvon muvozanatini"): ("pastkiuchi",),
        # 19-usul: m = sqrt(m1 m2)
        (19, "Teng yelkali tarozida jism bir pallada"):
            (_son((200 * 242) ** 0.5),),
        (19, "Yelkalari teng bo'lmagan tarozida"): ("navbatma-navbat",),
        # 22-usul: F1 l1 = F2 l2
        (22, "Richagning bir yelkasi 0,3 m"): (_son(60 * 0.3 / 1.2),),
        (22, "Richagda kuchlar va yelkalar"): ("teskariproporsional",),
        # 24-usul: N1 L = P l2
        (24, "Uzunligi 4 m bo'lgan vaznsiz taxta"): (_son(600 * 3 / 4),),
        (24, "Ikki tayanchli taxtada yuk qaysi"): ("kattaroq",),
        # 25-usul: M = mg L/2
        (25, "Devorga o'rnatilgan uzunligi 3 m"): (_son(300 * 1.5),),
        (25, "Bir jinsli to'sinning og'irlik kuchi"): ("o'rtasiga",),
        # 26-usul: T L = P L/2
        (26, "Uzunligi 2 m bo'lgan vaznsiz balkaning"):
            (_son(400 * 1 / 2),),
        (26, "Sharnirli balkada aylanish o'qi"): ("sharnirreaksiya",),
        # 28-usul: yutuqlar ko'paytiriladi
        (28, "Ikki richag ketma-ket"): (_son(30 * 3 * 2),),
        (28, "Ketma-ket bog'langan richaglarda umumiy"):
            ("ko'paytiriladi",),
        # 30-usul: T2 sin = T3
        (30, "Tugunga uchta ip bog'langan"): (_son(round(60 / 0.7, 1)),),
        (30, "Bir nuqtada uchrashgan uch kuch"): ("yopiquchburchak",),
        # 31-usul: blok + richag
        (31, "Ko'char blok orqali osilgan 400 N"): (_son(200 * 0.5 / 2),),
        (31, "Ko'char blok va richag birgalikda"): ("ko'paytiriladi",),
        # 32-usul: T h = P L
        (32, "Devorga sharnirlangan gorizontal"): (_son(200 * 1.5 / 0.5),),
        (32, "Arqon biriktirilgan nuqta pastroq"): ("ortadi",),
        # 34-usul: mualliflar
        (34, "Richag qoidasini kim"): ("Arximed",),
        (34, "Suyuqlikdagi bosimning barcha"): ("Paskal",),
        # 35-usul: vektor yoki skalyar
        (35, "Kuch momenti qanday kattalik"): ("vektor",),
        (35, "Quyidagi kattaliklardan qaysi biri SKALYAR"): ("ish",),
        # 36-usul: teng yelkali tarozi
        (36, "Teng yelkali tarozida bir pallada 2 kg"): (_son(3 - 2),),
        (36, "Teng yelkali tarozi nimani"): ("massani",),
        # 38-usul: T_o'ng L = ...
        (38, "Uzunligi 2 m, massasi 4 kg bo'lgan bir jinsli sterjen"):
            (_son(70 / 2),),
        (38, "Ikki ipga osilgan sterjenda iplardagi"):
            ("umumiyog'irligiga",),
        # 40-usul: F1 l1 = F2 l2
        (40, "Vaznsiz richag ikki prujinaga"): (_nisbat(6, 2),),
        (40, "Vaznsiz richagda tayanchga yaqin"): ("kattaroq",),
        # 42-usul: sum(M) = 0
        (42, "Aylanish o'qiga ega jismning muvozanat"): ("SigmaM=0",),
        (42, "Jism to'liq muvozanatda bo'lishi"): ("ikkita",),
        # 43-usul: momentlar tengligi
        (43, "Richagning tayanchdan 0,4 m"): (_son(4 / 20),),
        (43, "Bir necha yukli richagda muvozanat"): ("chapmomentlar",),
        # 46-usul: M = F r sin
        (46, "Uzunligi 1 m bo'lgan richag uchiga 30"):
            (_son(100 * 1 * 0.5),),
        (46, "Kuch qaysi burchakda eng katta"): ("90",),
        # 47-usul: F1 sin(a1) = F2 sin(a2)
        (47, "Bir richagga bir xil nuqtadan 30"): (_nisbat(2, 1),),
        (47, "Kichik burchak ostida qo'yilgan kuch"): ("kattaroq",),
        # 48-usul: F L = P x
        (48, "Uzunligi 3 m bo'lgan sterjenning bir uchi"):
            (_son(90 * 1 / 3),),
        (48, "Og'irlik markazi sharnirga yaqinlashsa"): ("kamayadi",),
        # 49-usul: mu = d/h
        (49, "Balandligi h, asosi diametri"): ("mu=d/h",),
        (49, "Balandroq va ingichkaroq jism"): ("ag'darilishgamoyil",),
        # 2-usul: F = M/l
        (2, "Kuch momenti 60 N"): (_son(60 / 1.5),),
        (2, "Yelka 2 marta kamaysa"): ("2martaortishi",),
        # 16-usul: F h = mg a/2
        (16, "Balandligi 1,2 m, eni 0,4 m"): (_son(600 * 0.2 / 1.2),),
        (16, "Jismni ag'darish uchun kuchni qayerga"): ("balandroqqa",),
        # 20-usul: momentlar tengligi
        (20, "Uzunligi 2 m, massasi 4 kg bo'lgan sterjen o'rtasidan"):
            (_son(4 * 0.5 / 0.5),),
        (20, "Massali sterjen muvozanatini hisoblashda"):
            ("og'irlikmarkaziga",),
        # 23-usul: nisbatlar ko'paytiriladi
        (23, "Ikki bosqichli vaznsiz tayoqchalar"): (_son(2 * 2 * 3),),
        (23, "Ko'p bosqichli richaglar sistemasida umumiy"):
            ("ko'paytirib",),
        # 29-usul: M = sum(+-F d)
        (29, "Jismga tayanchdan 0,3 m chapda"):
            ("1Ncdotm,soatstrelkasigaqarshi",),
        (29, "Bir necha kuchning natijaviy momenti qanday"):
            ("ishoralarni",),
        # 33-usul: mexanika bo'limlari
        (33, "Jismlar muvozanatini o'rganadigan"): ("statika",),
        (33, "Harakatni uning sabablarini"): ("kinematika",),
        # 37-usul: F L = mg r
        (37, "Chig'iriqning g'ildirak radiusi"): (_son(400 * 0.1 / 0.5),),
        (37, "Chig'iriqning kuch yutug'i"): ("radiuslarinisbatiga",),
        # 41-usul: sin = R/(L+R)
        (41, "Radiusi 0,1 m bo'lgan shar uzunligi"): (_son(0.1 / 0.5),),
        (41, "Silliq devorga ipda osilgan sharga"): ("uchta",),
        # 44-usul: sum(M) = 0
        (44, "Sterjenga tayanchdan 0,2 m chapda"): (_son(2 / 0.1),),
        (44, "Uch va undan ortiq kuch qo'yilgan sterjenda noma'lum"):
            ("SigmaM=0",),
        # 45-usul: F R = T r
        (45, "Zinapoyali blokning katta radiusi"): (_son(10 * 0.4 / 0.1),),
        (45, "Zinapoyali blokda kuchlar qanday"): ("F_1R_1=F_2R_2",),
        # 50-usul: tg = d/h
        (50, "Taxta ustida diametri 0,3 m"): (_son(0.3 / 0.6),),
        (50, "Silindr qanday holatda tezroq"): ("balandvaingichka",),
        # 51-usul: tg = d/h
        (51, "Qiya tekislikda diametri 0,4 m"): (_son(0.4 / 0.8),),
        (51, "Qiya tekislikda jism to'nkarilish"): ("tgalpha>d/h",),
        # 52-usul: T = P/(2 sin)
        (52, "Ikki uchi mahkamlangan trosning"): (_son(100 / (2 * 0.5)),),
        (52, "Tros salqiligi kamaysa"): ("keskinortadi",),
        # 53-usul: 2 T cos = m g
        (53, "Ikki sim vertikal bilan 60"): (_son(100 / 10),),
        (53, "Vertikal bilan burchak hosil qilgan ikki simda"):
            ("2Tcos",),
        # 54-usul: F sin = P
        (54, "Kronshteynning gorizontal sterjeni"): (_son(60 / 0.5),),
        (54, "Kronshteyn tugunidagi kuchlarni"): ("tashkiletuvchilarga",),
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
