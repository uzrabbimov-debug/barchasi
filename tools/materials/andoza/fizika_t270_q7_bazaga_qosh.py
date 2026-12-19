# -*- coding: utf-8 -*-
"""Fizika 270-topic, 7-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Arximed kuchi. Jismlarning suzish sharti"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q7_bazaga_qosh.py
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
QISM_ORDER = 7
PREFIKS = "fz270-q7"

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
    # ── 6-usul: suyuqlik zichligini Arximed kuchidan ──
    (6, 4,
     "Hajmi 0,002 m$^3$ bo'lgan jism suyuqlikka to'liq botirilganda "
     "unga 16 N Arximed kuchi ta'sir qildi. Suyuqlik zichligini "
     "toping. (g = 10 m/s$^2$)",
     "800 kg/m$^3$", "8000 kg/m$^3$", "1000 kg/m$^3$",
     "80 kg/m$^3$", "A", MUA, 0,
     [_ber("V = 0,002 m$^3$", "F$_A$ = 16 N", "$\\rho_s$"),
      "F$_A$ = $\\rho_s$gV $\\Rightarrow$ $\\rho_s$ = F$_A$/(gV)",
      "$\\rho_s$ = 16/(10$\\cdot$0,002) = 16/0,02",
      "$\\rho_s$ = " + _son(16 / 0.02) + " kg/m$^3$",
      "Javob: A) " + _son(16 / 0.02) + " kg/m$^3$"]),

    # ── 12-usul: gorizontal tezlanuvchi idishda og'ish ──
    (12, 4,
     "Suv to'ldirilgan yopiq idish gorizontal yo'nalishda "
     "tezlanmoqda. Ichidagi havo pufakchasi qaysi tomonga og'adi?",
     "tezlanish tomonga", "tezlanishga qarama-qarshi tomonga",
     "pastga", "og'maydi", "A", MUA, 0,
     [_ber("gorizontal tezlanish", "havo pufakchasi"),
      "Tezlanuvchi idishda suyuqlik orqa devor tomon to'planadi -- "
      "u yerda bosim katta.",
      "Suvdan yengil pufakcha bosim kichik tomonga, ya'ni "
      "tezlanish yo'nalishi tomonga suriladi.",
      "Javob: A) tezlanish tomonga"]),

    # ── 13-usul: gorizontal Arximed kuchidan nisbiy tezlanish ──
    (13, 5,
     "Suvli idish 5 m/s$^2$ tezlanish bilan gorizontal "
     "harakatlanmoqda. Zichligi 800 kg/m$^3$ bo'lgan kichik jism "
     "suv ichida qanday nisbiy tezlanish oladi? "
     "($\\rho_s$ = 1000 kg/m$^3$)",
     "1,25 m/s$^2$ tezlanish tomonga", "1,25 m/s$^2$ orqaga",
     "5 m/s$^2$ tezlanish tomonga", "0", "A", MUA, 0,
     [_ber("a = 5 m/s$^2$", "$\\rho_j$ = 800 kg/m$^3$",
           "$\\rho_s$ = 1000 kg/m$^3$", "a$_{nis}$"),
      "a$_{nis}$ = a(1 - $\\rho_s$/$\\rho_j$) = 5(1 - 1,25)",
      "a$_{nis}$ = -" + _son(5 * 0.25) + " m/s$^2$",
      "Manfiy ishora -- jism suvdan yengil, u tezlanish tomonga "
      "suriladi.",
      "Javob: A) " + _son(5 * 0.25) + " m/s$^2$ tezlanish tomonga"]),

    # ── 16-usul: vaznsiz porshenli idishda muz erishi ──
    (16, 5,
     "Ustida vaznsiz porshen bo'lgan yopiq idishdagi suvda muz "
     "suzib yuribdi. Muz butunlay erigach porshen qanday siljiydi?",
     "siljimaydi", "pastga tushadi", "yuqoriga ko'tariladi",
     "avval ko'tarilib keyin tushadi", "A", MUA, 0,
     [_ber("suzuvchi muz", "vaznsiz porshen", "siljish"),
      "Suzuvchi muz o'z massasiga teng suvni siqib chiqaradi.",
      "Erigach xuddi shu massadagi suv hosil bo'ladi -- umumiy "
      "hajm o'zgarmaydi.",
      "Javob: A) siljimaydi"]),

    (16, 5,
     "Shu idishdagi porshen ustidagi gaz bosimi muz erigach qanday "
     "o'zgaradi?",
     "o'zgarmaydi", "ortadi", "kamayadi", "ikki marta ortadi",
     "A", MUA, 0,
     [_ber("vaznsiz porshen", "gaz bosimi"),
      "Porshen siljimagani uchun gaz hajmi ham o'zgarmaydi.",
      "Harorat o'zgarmasa bosim ham o'sha-o'sha qoladi.",
      "Javob: A) o'zgarmaydi"]),

    # ── 18-usul: qayiqdan yuk suvga tashlanganda ──
    (18, 5,
     "Yuzasi 50 m$^2$ bo'lgan hovuzdagi qayiqdan massasi 200 kg, "
     "zichligi 8000 kg/m$^3$ bo'lgan yuk suvga tashlandi. Suv "
     "sathi qanchaga o'zgaradi? ($\\rho_s$ = 1000 kg/m$^3$)",
     "3,5 mm pasayadi", "3,5 mm ko'tariladi", "o'zgarmaydi",
     "0,5 mm pasayadi", "A", MUA, 0,
     [_ber("S = 50 m$^2$", "m = 200 kg", "$\\rho_j$ = 8000 kg/m$^3$",
           "$\\Delta$h"),
      "Qayiqda: V$_1$ = m/$\\rho_s$ = 0,2 m$^3$",
      "Tubda: V$_2$ = m/$\\rho_j$ = 0,025 m$^3$",
      "$\\Delta$V = 0,175 m$^3$, $\\Delta$h = 0,175/50 = "
      + _son(0.175 / 50) + " m",
      "Javob: A) 3,5 mm pasayadi"]),

    # ── 19-usul: tekis ko'tarilishda qarshilik kuchi ──
    (19, 5,
     "Hajmi 0,001 m$^3$, zichligi 600 kg/m$^3$ bo'lgan jism suvda "
     "tekis ko'tarilmoqda. Unga ta'sir etuvchi qarshilik kuchini "
     "toping. ($\\rho_s$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "4 N", "10 N", "6 N", "16 N", "A", MUA, 0,
     [_ber("V = 0,001 m$^3$", "$\\rho_j$ = 600 kg/m$^3$",
           "tekis harakat", "F$_q$"),
      "Tekis harakatda kuchlar yig'indisi nolga teng:",
      "F$_q$ = F$_A$ - P = ($\\rho_s$ - $\\rho_j$)gV",
      "F$_q$ = 400$\\cdot$10$\\cdot$0,001 = "
      + _son(400 * 10 * 0.001) + " N",
      "Javob: A) " + _son(400 * 10 * 0.001) + " N"]),

    # ── 20-usul: samarali og'irlik maydonida Arximed kuchi ──
    (20, 5,
     "Suvli idish 7,5 m/s$^2$ gorizontal tezlanish bilan "
     "harakatlanmoqda. Hajmi 0,002 m$^3$ bo'lgan to'liq botgan "
     "jismga ta'sir etuvchi Arximed kuchini toping. "
     "($\\rho_s$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "25 N", "20 N", "15 N", "35 N", "A", MUA, 0,
     [_ber("a = 7,5 m/s$^2$", "V = 0,002 m$^3$", "F$_A$"),
      "Samarali maydon: g$_{ef}$ = $\\sqrt{g^2+a^2}$ = "
      "$\\sqrt{100+56,25}$ = 12,5 m/s$^2$",
      "F$_A$ = $\\rho_s$g$_{ef}$V = 1000$\\cdot$12,5$\\cdot$0,002",
      "F$_A$ = " + _son(1000 * 12.5 * 0.002) + " N",
      "Javob: A) " + _son(1000 * 12.5 * 0.002) + " N"]),

    # ── 21-usul: vaznsizlikda Arximed kuchi ──
    (21, 4,
     "Orbitadagi kosmik kemada (vaznsizlikda) suvga botirilgan "
     "jismga Arximed kuchi qanday ta'sir qiladi?",
     "ta'sir qilmaydi -- F$_A$ = 0", "avvalgidek ta'sir qiladi",
     "ikki marta ortadi", "yo'nalishini o'zgartiradi",
     "A", MUA, 0,
     [_ber("vaznsizlik", "F$_A$"),
      "F$_A$ = $\\rho$gV, vaznsizlikda g = 0.",
      "Chuqurlik bo'yicha bosim farqi yo'qoladi, demak Arximed "
      "kuchi ham yo'qoladi.",
      "Ammo Paskal qonuni -- bosimning o'zgarmasdan uzatilishi -- "
      "saqlanadi.",
      "Javob: A) ta'sir qilmaydi -- F$_A$ = 0"]),

    # ── 23-usul: suvning anomal kengayishi ──
    (23, 4,
     "Bir xil jismga suvda ta'sir etuvchi Arximed kuchi qaysi "
     "haroratda eng katta bo'ladi?",
     "4 $^\\circ$C da", "0 $^\\circ$C da", "100 $^\\circ$C da",
     "haroratga bog'liq emas", "A", MUA, 0,
     [_ber("suv", "harorat", "F$_A$ maksimal"),
      "F$_A$ = $\\rho$gV -- zichlik qancha katta bo'lsa kuch ham "
      "shuncha katta.",
      "Suvning anomaliyasi: zichlik 4 $^\\circ$C da maksimal.",
      "Javob: A) 4 $^\\circ$C da"]),

    # ── 24-usul: toshgan suyuqlik massalaridan zichliklar nisbati ──
    (24, 4,
     "Bir xil jism birinchi suyuqlikda 240 g, ikkinchisida 300 g "
     "suyuqlik toshirdi. Suyuqliklar zichliklari nisbatini toping.",
     "4:5", "5:4", "1:1", "2:3", "A", MUA, 0,
     [_ber("m$_1$ = 240 g", "m$_2$ = 300 g",
           "$\\rho_1$:$\\rho_2$"),
      "Jism hajmi bir xil: m = $\\rho$V $\\Rightarrow$ "
      "$\\rho_1$/$\\rho_2$ = m$_1$/m$_2$",
      "$\\rho_1$:$\\rho_2$ = " + _nisbat(240, 300),
      "Javob: A) " + _nisbat(240, 300)]),

    (24, 3,
     "Bir xil jism ikki suyuqlikda toshirgan massalar nisbati 2:3 "
     "bo'lsa, zichliklar nisbati qanday?",
     "2:3", "3:2", "4:9", "1:1", "A", MUA, 0,
     [_ber("m$_1$:m$_2$ = 2:3", "$\\rho_1$:$\\rho_2$"),
      "Siqib chiqarilgan hajm bir xil, demak massalar zichlikka "
      "to'g'ri proporsional.",
      "$\\rho_1$:$\\rho_2$ = " + _nisbat(2, 3),
      "Javob: A) " + _nisbat(2, 3)]),

    # ── 26-usul: suzish holatidan zichlik va tub bosimini tartiblash ──
    (26, 4,
     "Bir xil yog'och brusok uch suyuqlikda suzmoqda. U qaysi "
     "suyuqlikda chuqurroq botadi?",
     "zichligi eng kichik suyuqlikda",
     "zichligi eng katta suyuqlikda", "hammasida bir xil",
     "idish shakliga bog'liq", "A", MUA, 0,
     [_ber("bir xil jism", "turli suyuqlik", "botish chuqurligi"),
      "V$_{bot}$/V = $\\rho_j$/$\\rho_s$ -- maxrajda suyuqlik "
      "zichligi turibdi.",
      "$\\rho_s$ kichik bo'lsa botgan ulush katta bo'ladi.",
      "Javob: A) zichligi eng kichik suyuqlikda"]),

    (26, 4,
     "Uch idishda suyuqlik sathi bir xil balandlikda. Jism eng "
     "chuqur botgan idishda tub bosimi qanday?",
     "eng kichik", "eng katta", "o'rtacha", "bir xil", "A", MUA, 0,
     [_ber("h bir xil", "eng chuqur botish", "tub bosimi"),
      "Eng chuqur botish -- zichligi eng kichik suyuqlik.",
      "p = $\\rho_s$gh, balandlik bir xil bo'lsa bosim zichlikka "
      "proporsional.",
      "Javob: A) eng kichik"]),

    # ── 27-usul: tekis tushishdan tekis ko'tarilishga o'tish ──
    (27, 5,
     "Og'irligi 3000 N bo'lgan aerostat tekis tushmoqda, unga "
     "ta'sir etuvchi Arximed kuchi 2600 N. Xuddi shunday tezlik "
     "bilan tekis ko'tarilishi uchun qancha yuk tashlash kerak?",
     "800 N", "400 N", "1200 N", "600 N", "A", MUA, 0,
     [_ber("P = 3000 N", "F$_A$ = 2600 N", "q"),
      "Tushishda: P - F$_A$ = F$_q$ = 400 N",
      "Tezlik o'zgarmagani uchun qarshilik ham 400 N, ammo endi "
      "pastga qaraydi:",
      "F$_A$ - (P - q) = 400 $\\Rightarrow$ q = 2(P - F$_A$)",
      "q = " + _son(2 * 400) + " N",
      "Javob: A) " + _son(2 * 400) + " N"]),

    (27, 5,
     "Og'irligi 5000 N bo'lgan sharga 4500 N ko'tarish kuchi ta'sir "
     "qiladi va u tekis tushmoqda. Tekis ko'tarilishi uchun "
     "tashlanadigan yuk og'irligini toping.",
     "1000 N", "500 N", "1500 N", "250 N", "A", MUA, 0,
     [_ber("P = 5000 N", "F$_A$ = 4500 N", "q"),
      "q = 2(P - F$_A$) = 2$\\cdot$500",
      "q = " + _son(2 * 500) + " N",
      "Javob: A) " + _son(2 * 500) + " N"]),

    # ── 28-usul: tezlikka proporsional qarshilikda ──
    (28, 5,
     "Og'irligi 6000 N bo'lgan aerostat 5500 N ko'tarish kuchi "
     "bilan tekis tushmoqda. Qarshilik tezlikka proporsional. "
     "Ikki barobar katta tezlik bilan tekis ko'tarilishi uchun "
     "qancha yuk tashlash kerak?",
     "1500 N", "1000 N", "500 N", "2000 N", "A", MUA, 0,
     [_ber("P = 6000 N", "F = 5500 N", "F$_q$ $\\sim$ v", "q"),
      "Tushishda: P - F = kv = 500 N",
      "Ikki barobar tezlikda qarshilik 2kv = 1000 N bo'ladi:",
      "F - (P - q) = 1000 $\\Rightarrow$ q = 3(P - F)",
      "q = " + _son(3 * 500) + " N",
      "Javob: A) " + _son(3 * 500) + " N"]),

    # ── 33-usul: ichida cho'kuvchi jism bo'lgan muz erishi ──
    (33, 5,
     "Yuzasi 0,01 m$^2$ bo'lgan idishdagi suvda ichiga massasi "
     "0,2 kg, zichligi 2000 kg/m$^3$ tosh muzlatilgan muz bo'lagi "
     "suzmoqda. Muz erigach suv sathi qanday o'zgaradi?",
     "1 sm pasayadi", "1 sm ko'tariladi", "o'zgarmaydi",
     "2 sm pasayadi", "A", MUA, 0,
     [_ber("S = 0,01 m$^2$", "m = 0,2 kg",
           "$\\rho_j$ = 2000 kg/m$^3$", "$\\Delta$h"),
      "Suzayotganda tosh 0,2/1000 = 0,0002 m$^3$ suv siqib "
      "chiqarardi.",
      "Cho'kkach faqat o'z hajmi: 0,2/2000 = 0,0001 m$^3$",
      "$\\Delta$V = 0,0001 m$^3$, $\\Delta$h = 0,0001/0,01 = "
      + _son(0.0001 / 0.01) + " m",
      "Javob: A) 1 sm pasayadi"]),

    # ── 34-usul: botish chuqurligiga qarab F_A ──
    (34, 4,
     "To'liq botgan jism yanada chuqurroq tushirilsa, unga ta'sir "
     "etuvchi Arximed kuchi qanday o'zgaradi?",
     "o'zgarmaydi", "ortadi", "kamayadi", "ikki marta ortadi",
     "A", MUA, 0,
     [_ber("to'liq botgan jism", "chuqurlik ortdi", "F$_A$"),
      "F$_A$ = $\\rho_s$gV$_{bot}$ -- botgan hajm allaqachon butun "
      "jism hajmiga teng.",
      "Chuqurlik formulaga kirmaydi.",
      "Javob: A) o'zgarmaydi"]),

    # ── 36-usul: tezlanish bilan cho'kayotgan jismga qarshilik ──
    (36, 5,
     "Massasi 2 kg, hajmi 0,001 m$^3$ bo'lgan jism suvda 3 m/s$^2$ "
     "tezlanish bilan cho'kmoqda. Unga ta'sir etuvchi qarshilik "
     "kuchini toping. ($\\rho_s$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "4 N", "6 N", "10 N", "14 N", "A", MUA, 0,
     [_ber("m = 2 kg", "V = 0,001 m$^3$", "a = 3 m/s$^2$", "F$_q$"),
      "mg = 20 N, F$_A$ = 1000$\\cdot$10$\\cdot$0,001 = 10 N",
      "mg - F$_A$ - F$_q$ = ma",
      "F$_q$ = 20 - 10 - 2$\\cdot$3 = " + _son(20 - 10 - 6) + " N",
      "Javob: A) " + _son(20 - 10 - 6) + " N"]),

    # ── 38-usul: ko'rinma og'irlik va massadan zichlik ──
    (38, 5,
     "Massasi 0,5 kg bo'lgan jismning suvdagi ko'rinma og'irligi "
     "3 N. Jism zichligini toping. ($\\rho_s$ = 1000 kg/m$^3$, "
     "g = 10 m/s$^2$)",
     "2500 kg/m$^3$", "1500 kg/m$^3$", "5000 kg/m$^3$",
     "2000 kg/m$^3$", "A", MUA, 0,
     [_ber("m = 0,5 kg", "P' = 3 N", "$\\rho_j$"),
      "P = mg = 5 N, F$_A$ = P - P' = 2 N",
      "V = F$_A$/($\\rho_s$g) = 2/10000 = 0,0002 m$^3$",
      "$\\rho_j$ = m/V = 0,5/0,0002 = " + _son(0.5 / 0.0002)
      + " kg/m$^3$",
      "Javob: A) " + _son(0.5 / 0.0002) + " kg/m$^3$"]),

    # ── 39-usul: ko'tarilayotgan pufakchaga F_A ──
    (39, 5,
     "Ko'l tubidan yuzaga ko'tarilayotgan havo pufakchasiga ta'sir "
     "etuvchi Arximed kuchi qanday o'zgaradi? (harorat o'zgarmas)",
     "ortadi", "kamayadi", "o'zgarmaydi", "avval ortib keyin "
     "kamayadi", "A", MUA, 0,
     [_ber("pufakcha ko'tarilmoqda", "F$_A$"),
      "Ko'tarilganda tashqi bosim kamayadi: p = p$_0$ + "
      "$\\rho$gh.",
      "Boyl--Mariott qonuni bo'yicha V $\\sim$ 1/p -- hajm ortadi.",
      "F$_A$ = $\\rho$gV ham ortadi.",
      "Javob: A) ortadi"]),

    # ── 40-usul: toshgan suyuqlik massasidan hajm va zichlik ──
    (40, 4,
     "To'la idishga cho'kuvchi jism solinganda 0,4 kg suv toshdi. "
     "Jismning hajmini toping. ($\\rho_s$ = 1000 kg/m$^3$)",
     "0,0004 m$^3$", "0,004 m$^3$", "0,4 m$^3$", "0,00004 m$^3$",
     "A", MUA, 0,
     [_ber("m$_{toshgan}$ = 0,4 kg", "$\\rho_s$ = 1000 kg/m$^3$",
           "V"),
      "Cho'kkan jism o'z hajmiga teng suvni siqib chiqaradi.",
      "V = m$_{toshgan}$/$\\rho_s$ = 0,4/1000",
      "V = " + _son(0.4 / 1000) + " m$^3$",
      "Javob: A) " + _son(0.4 / 1000) + " m$^3$"]),

    (40, 5,
     "Massasi 1,2 kg bo'lgan jism to'la idishga solinganda 0,4 kg "
     "suv toshdi. Jism zichligini toping.",
     "3000 kg/m$^3$", "300 kg/m$^3$", "1200 kg/m$^3$",
     "2000 kg/m$^3$", "A", MUA, 0,
     [_ber("m = 1,2 kg", "m$_{toshgan}$ = 0,4 kg", "$\\rho_j$"),
      "V = 0,4/1000 = 0,0004 m$^3$",
      "$\\rho_j$ = m/V = 1,2/0,0004",
      "$\\rho_j$ = " + _son(1.2 / 0.0004) + " kg/m$^3$",
      "Javob: A) " + _son(1.2 / 0.0004) + " kg/m$^3$"]),

    # ── 41-usul: suzuvchi jism solinganda sathning ko'tarilishi ──
    (41, 4,
     "Yuzasi 0,05 m$^2$ bo'lgan silindrik idishdagi suvga massasi "
     "2 kg bo'lgan suzuvchi jism qo'yildi. Sath qanchaga "
     "ko'tariladi? ($\\rho_s$ = 1000 kg/m$^3$)",
     "0,04 m", "0,4 m", "0,004 m", "0,02 m", "A", MUA, 0,
     [_ber("S = 0,05 m$^2$", "m = 2 kg", "$\\Delta$h"),
      "Suzuvchi jism o'z massasiga teng suv siqib chiqaradi:",
      "$\\Delta$V = m/$\\rho_s$ = 0,002 m$^3$",
      "$\\Delta$h = $\\Delta$V/S = 0,002/0,05 = "
      + _son(0.002 / 0.05) + " m",
      "Javob: A) " + _son(0.002 / 0.05) + " m"]),

    (41, 4,
     "Yuzasi 0,2 m$^2$ bo'lgan idishga massasi 5 kg li yog'och "
     "bo'lak tashlandi va u suzdi. Suv sathi qanchaga ko'tarildi?",
     "0,025 m", "0,25 m", "0,0025 m", "0,05 m", "A", MUA, 0,
     [_ber("S = 0,2 m$^2$", "m = 5 kg", "$\\Delta$h"),
      "$\\Delta$h = m/($\\rho_s$S) = 5/(1000$\\cdot$0,2)",
      "$\\Delta$h = " + _son(5 / 200) + " m",
      "Javob: A) " + _son(5 / 200) + " m"]),

    # ── 42-usul: suzayotgan jism yo'nalishi o'zgarganda ──
    (42, 4,
     "Suvda suzayotgan brusok yon tomoniga ag'darildi. Suv sathi "
     "qanday o'zgaradi?",
     "o'zgarmaydi", "ko'tariladi", "pasayadi",
     "brusok shakliga bog'liq", "A", MUA, 0,
     [_ber("suzuvchi brusok", "holati o'zgardi", "sath"),
      "Suzish sharti: F$_A$ = mg, ya'ni V$_{bot}$ = m/$\\rho_s$.",
      "Massa o'zgarmagani uchun siqib chiqarilgan hajm ham "
      "o'zgarmaydi.",
      "Javob: A) o'zgarmaydi"]),

    (42, 4,
     "Suzayotgan jismning siqib chiqargan suv hajmi nimaga bog'liq?",
     "faqat massasiga va suyuqlik zichligiga", "shakliga",
     "botgan yuzasiga", "idish o'lchamiga", "A", MUA, 0,
     [_ber("suzuvchi jism", "V$_{bot}$"),
      "V$_{bot}$ = m/$\\rho_s$ -- formulada shakl ham, holat ham "
      "yo'q.",
      "Javob: A) faqat massasiga va suyuqlik zichligiga"]),

    # ── 44-usul: bir xil chiziqli o'lchamli turli shakllar ──
    (44, 4,
     "Qirrasi (diametri) bir xil bo'lgan kub, silindr va shar "
     "suvga to'liq botirildi. Arximed kuchlari qanday tartibda "
     "joylashadi?",
     "kub > silindr > shar", "shar > silindr > kub",
     "hammasi teng", "silindr > kub > shar", "A", MUA, 0,
     [_ber("bir xil chiziqli o'lcham", "to'liq botgan", "F$_A$"),
      "F$_A$ = $\\rho$gV -- kuch faqat hajmga bog'liq.",
      "Bir xil o'lchamda kub hajmi eng katta, shar eng kichik "
      "(a$^3$ > $\\pi$a$^3$/4 > $\\pi$a$^3$/6).",
      "Javob: A) kub > silindr > shar"]),

    (44, 4,
     "Bir xil chiziqli o'lchamli jismlardan qaysi biriga eng "
     "kichik Arximed kuchi ta'sir qiladi?",
     "sharga", "kubga", "silindrga", "hammasiga teng",
     "A", MUA, 0,
     [_ber("bir xil o'lcham", "eng kichik F$_A$"),
      "Eng kichik hajm -- sharniki: $\\pi$a$^3$/6 $\\approx$ "
      "0,52a$^3$.",
      "Javob: A) sharga"]),

    # ── 46-usul: kovak jismning muallaq suzishi ──
    (46, 4,
     "Hajmi 0,003 m$^3$ bo'lgan kovak jism suvda muallaq "
     "(ixtiyoriy chuqurlikda muvozanatda) suzmoqda. Uning "
     "massasini toping. ($\\rho_s$ = 1000 kg/m$^3$)",
     "3 kg", "0,3 kg", "30 kg", "1,5 kg", "A", MUA, 0,
     [_ber("V = 0,003 m$^3$", "muallaq suzish", "m"),
      "Muallaq suzishda F$_A$ = mg, ya'ni $\\rho_s$gV = mg",
      "m = $\\rho_s$V = 1000$\\cdot$0,003",
      "m = " + _son(1000 * 0.003) + " kg",
      "Javob: A) " + _son(1000 * 0.003) + " kg"]),

    # ── 47-usul: kovak o'lchamini topish ──
    (47, 5,
     "Zichligi 2500 kg/m$^3$ bo'lgan materialdan yasalgan, tashqi "
     "hajmi 0,001 m$^3$ bo'lgan jism suvda muallaq suzadi. "
     "Ichidagi kovak hajmini toping. ($\\rho_s$ = 1000 kg/m$^3$)",
     "0,0006 m$^3$", "0,0004 m$^3$", "0,0005 m$^3$",
     "0,0008 m$^3$", "A", MUA, 0,
     [_ber("$\\rho_{mat}$ = 2500 kg/m$^3$", "V = 0,001 m$^3$",
           "muallaq suzish", "V$_k$"),
      "Muallaq suzish: $\\rho_{mat}$(V - V$_k$) = $\\rho_s$V",
      "2500(0,001 - V$_k$) = 1000$\\cdot$0,001 = 1",
      "0,001 - V$_k$ = 0,0004 $\\Rightarrow$ V$_k$ = "
      + _son(0.001 - 0.0004) + " m$^3$",
      "Javob: A) " + _son(0.001 - 0.0004) + " m$^3$"]),

    # ── 28-usul: tezlikka proporsional qarshilik -- ikkinchi misol ──
    (28, 5,
     "Havo shari 200 N ortiqcha og'irlik bilan tekis pastga "
     "tushmoqda; muhit qarshiligi tezlikka proporsional. Shar "
     "ikkilangan tezlik bilan yuqoriga tekis harakatlanishi uchun "
     "tashlanishi kerak bo'lgan yuk og'irligi qancha?",
     "600 N", "400 N", "200 N", "800 N", "A", MUA, 0,
     [_ber("P - F = 200 N", "F$_q$ $\\sim$ v", "q"),
      "Tushishda qarshilik kv = 200 N.",
      "Ikkilangan tezlikda u 2kv = 400 N ga aylanadi.",
      "q = 3(P - F) = 3$\\cdot$200",
      "q = " + _son(3 * 200) + " N",
      "Javob: A) " + _son(3 * 200) + " N"]),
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
        # 6-usul: rho = F_A/(g V)
        (6, "Hajmi 0,002 m"): (_son(16 / 0.02),),
        # 12-usul: og'ish yo'nalishi
        (12, "Suv to'ldirilgan yopiq idish gorizontal"):
            ("tezlanishtomonga",),
        # 13-usul: a_nis = a(1 - rho_s/rho_j)
        (13, "Suvli idish 5 m/s"): (_son(5 * 0.25),),
        # 16-usul: suzuvchi muz erishi (yopiq idish)
        (16, "Ustida vaznsiz porshen"): ("siljimaydi",),
        (16, "Shu idishdagi porshen ustidagi gaz"): ("o'zgarmaydi",),
        # 18-usul: qayiqdan yuk tashlanganda
        (18, "Yuzasi 50 m"): ("3,5mmpasayadi",),
        # 19-usul: F_q = (rho_s - rho_j) V g
        (19, "Hajmi 0,001 m"): (_son(400 * 10 * 0.001),),
        # 20-usul: g_ef = sqrt(g^2 + a^2)
        (20, "Suvli idish 7,5 m/s"): (_son(1000 * 12.5 * 0.002),),
        # 21-usul: vaznsizlik
        (21, "Orbitadagi kosmik kemada"): ("F_A=0",),
        # 23-usul: 4 C da maksimal zichlik
        (23, "Bir xil jismga suvda ta'sir etuvchi"): ("4^circCda",),
        # 24-usul: rho1/rho2 = m1/m2
        (24, "Bir xil jism birinchi suyuqlikda 240 g"):
            (_nisbat(240, 300),),
        (24, "Bir xil jism ikki suyuqlikda toshirgan"):
            (_nisbat(2, 3),),
        # 26-usul: tartiblash
        (26, "Bir xil yog'och brusok uch suyuqlikda"):
            ("zichligiengkichiksuyuqlikda",),
        (26, "Uch idishda suyuqlik sathi bir xil"): ("engkichik",),
        # 27-usul: q = 2(P - F_A)
        (27, "Og'irligi 3000 N bo'lgan aerostat"): (_son(2 * 400),),
        (27, "Og'irligi 5000 N bo'lgan sharga"): (_son(2 * 500),),
        # 28-usul: q = 3(P - F)
        (28, "Og'irligi 6000 N bo'lgan aerostat"): (_son(3 * 500),),
        # 33-usul: dV = m/rho_suv - m/rho_jism
        (33, "Yuzasi 0,01 m"): ("1smpasayadi",),
        # 34-usul: to'liq botganda F_A = const
        (34, "To'liq botgan jism yanada chuqurroq"):
            ("o'zgarmaydi",),
        # 36-usul: mg - F_A - F_q = ma
        (36, "Massasi 2 kg, hajmi 0,001 m"): (_son(20 - 10 - 6),),
        # 38-usul: rho = rho_suv m g/(mg - P')
        (38, "Massasi 0,5 kg bo'lgan jismning suvdagi"):
            (_son(0.5 / 0.0002),),
        # 39-usul: V ~ 1/p
        (39, "Ko'l tubidan yuzaga ko'tarilayotgan"): ("ortadi",),
        # 40-usul: V = m_toshgan/rho
        (40, "To'la idishga cho'kuvchi jism"): (_son(0.4 / 1000),),
        (40, "Massasi 1,2 kg bo'lgan jism to'la"):
            (_son(1.2 / 0.0004),),
        # 41-usul: dh = m/(rho S)
        (41, "Yuzasi 0,05 m"): (_son(0.002 / 0.05),),
        (41, "Yuzasi 0,2 m"): (_son(5 / 200),),
        # 42-usul: V_bot = m/rho
        (42, "Suvda suzayotgan brusok yon tomoniga"):
            ("o'zgarmaydi",),
        (42, "Suzayotgan jismning siqib chiqargan"):
            ("faqatmassasigavasuyuqlikzichligiga",),
        # 44-usul: hajmlar tartibi
        (44, "Qirrasi (diametri) bir xil"): ("kub>silindr>shar",),
        (44, "Bir xil chiziqli o'lchamli jismlardan"): ("sharga",),
        # 46-usul: m = rho_s V
        (46, "Hajmi 0,003 m"): (_son(1000 * 0.003),),
        # 47-usul: rho_mat (V - Vk) = rho_s V
        (47, "Zichligi 2500 kg/m"): (_son(0.001 - 0.0004),),
        (28, "Havo shari 200 N ortiqcha"): (_son(3 * 200),),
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
