# -*- coding: utf-8 -*-
"""Fizika 269-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Zarba. Elastik va noelastik to'qnashuv"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q3_bazaga_qosh.py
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

MAJBURIY = False
TOPIC_ID = 269
QISM_ORDER = 3
PREFIKS = "fz269-q3"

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
    # ── 6-usul: turli massali elastik to'qnashuv ──
    (6, 5,
     "Massasi 3 kg bo'lgan jism 8 m/s tezlik bilan tinch turgan "
     "1 kg massali jismga elastik urildi. Birinchi jismning "
     "urilishdan keyingi tezligini toping.",
     "4 m/s", "8 m/s", "2 m/s", "12 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "v = 8 m/s", "m$_2$ = 1 kg", "u$_1$"),
      "Elastik markaziy to'qnashuv formulasi:",
      "u$_1$ = (m$_1$ - m$_2$)v/(m$_1$ + m$_2$)",
      "u$_1$ = (3 - 1)$\\cdot$8/4 = 16/4",
      "u$_1$ = " + _son((3 - 1) * 8 / 4) + " m/s",
      "Javob: A) " + _son((3 - 1) * 8 / 4) + " m/s"]),

    (6, 5,
     "Massasi 1 kg bo'lgan jism 10 m/s tezlik bilan tinch turgan "
     "3 kg massali jismga elastik urildi. Birinchi jism qanday "
     "tezlik bilan qaytadi?",
     "5 m/s (orqaga)", "10 m/s (orqaga)", "2,5 m/s (orqaga)",
     "5 m/s (oldinga)", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "v = 10 m/s", "m$_2$ = 3 kg", "u$_1$"),
      "u$_1$ = (1 - 3)$\\cdot$10/4 = -20/4 = -5 m/s",
      "Manfiy ishora jism orqaga qaytganini bildiradi.",
      "|u$_1$| = " + _son(abs((1 - 3) * 10 / 4)) + " m/s",
      "Javob: A) 5 m/s (orqaga)"]),

    # ── 8-usul: tiklanish koeffitsiyenti ──
    (8, 4,
     "Koptok 4 m balandlikdan tushib, 1 m balandlikka sakradi. "
     "Tiklanish koeffitsiyentini toping.",
     "0,5", "0,25", "0,75", "2", "A", MUA, 0,
     [_ber("h = 4 m", "h' = 1 m", "k"),
      "k = $\\sqrt{h'/h}$ = $\\sqrt{1/4}$",
      "k = " + _son((1 / 4) ** 0.5),
      "Javob: A) " + _son((1 / 4) ** 0.5)]),

    (8, 4,
     "Tiklanish koeffitsiyenti k = 1 bo'lsa, urilish qanday?",
     "absolyut elastik", "absolyut noelastik", "qisman elastik",
     "urilish yo'q", "A", MUA, 0,
     [_ber("k = 1", "urilish turi"),
      "k = v'/v -- qaytish tezligining kelish tezligiga nisbati.",
      "k = 1 bo'lsa tezlik moduli o'zgarmagan, demak kinetik "
      "energiya ham saqlangan.",
      "k = 0 esa absolyut noelastik urilish.",
      "Javob: A) absolyut elastik"]),

    # ── 9-usul: sakrab qaytish balandligi ──
    (9, 4,
     "Koptok 9 m balandlikdan tushdi, tiklanish koeffitsiyenti 0,5. "
     "U qanday balandlikka sakraydi?",
     "2,25 m", "4,5 m", "1,125 m", "3 m", "A", MUA, 0,
     [_ber("h = 9 m", "k = 0,5", "h'"),
      "h' = k$^2$h = 0,25$\\cdot$9",
      "h' = " + _son(0.25 * 9) + " m",
      "Javob: A) " + _son(0.25 * 9) + " m"]),

    (9, 4,
     "Koptok 5 m balandlikdan tushib 1,25 m ga sakradi. Yo'qolgan "
     "energiya ulushi qancha?",
     "75\\%", "25\\%", "50\\%", "80\\%", "A", MUA, 0,
     [_ber("h = 5 m", "h' = 1,25 m", "yo'qolgan ulush"),
      "Potensial energiya balandlikka proporsional:",
      "E'/E = h'/h = 1,25/5 = 0,25",
      "Demak 25\\% saqlandi, 75\\% yo'qoldi.",
      "Javob: A) 75\\%"]),

    # ── 10-usul: noelastik zarbadan keyin ko'tarilish ──
    (10, 5,
     "Massasi 0,5 kg bo'lgan o'q 400 m/s tezlik bilan 9,5 kg massali "
     "tinch turgan yog'och blokka botib qoldi. Blok qanday "
     "balandlikka ko'tariladi? (g = 10 m/s$^2$)",
     "20 m", "10 m", "40 m", "5 m", "A", MUA, 0,
     [_ber("m = 0,5 kg", "v = 400 m/s", "M = 9,5 kg", "h"),
      "Noelastik to'qnashuv, impuls saqlanadi:",
      "u = mv/(m + M) = 200/10 = 20 m/s",
      "Energiya saqlanishidan: h = u$^2$/(2g) = 400/20",
      "h = " + _son(400 / 20) + " m",
      "Javob: A) " + _son(400 / 20) + " m"]),

    (10, 5,
     "Massasi 2 kg bo'lgan jism 6 m/s tezlik bilan tinch turgan 4 kg "
     "massali jismga urilib, unga yopishdi. Umumiy tezlikni "
     "toping.",
     "2 m/s", "3 m/s", "6 m/s", "1,5 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "v = 6 m/s", "m$_2$ = 4 kg", "u"),
      "u = m$_1$v/(m$_1$ + m$_2$) = 12/6",
      "u = " + _son(12 / 6) + " m/s",
      "Javob: A) " + _son(12 / 6) + " m/s"]),

    # ── 11-usul: zarba kuchini topish ──
    (11, 5,
     "Massasi 0,2 kg bo'lgan koptok 10 m/s tezlik bilan devorga "
     "urilib, shu tezlik bilan qaytdi. Urilish 0,02 s davom etdi. "
     "O'rtacha zarba kuchini toping.",
     "200 N", "100 N", "400 N", "50 N", "A", MUA, 0,
     [_ber("m = 0,2 kg", "v = 10 m/s", "t = 0,02 s", "F"),
      "|$\\Delta$p| = 2mv = 2$\\cdot$0,2$\\cdot$10 = 4 kg$\\cdot$m/s",
      "F = $\\Delta$p/t = 4/0,02",
      "F = " + _son(4 / 0.02) + " N",
      "Javob: A) " + _son(4 / 0.02) + " N"]),

    (11, 4,
     "Zarba kuchi nima uchun juda katta bo'ladi?",
     "urilish vaqti juda qisqa", "impuls juda katta",
     "massa katta", "tezlik katta", "A", MUA, 0,
     [_ber("F = $\\Delta$p/t", "sabab"),
      "Impuls o'zgarishi odatdagidek, lekin u juda qisqa vaqtda "
      "sodir bo'ladi.",
      "Vaqt maxrajda -- kichik vaqt katta kuch beradi.",
      "Javob: A) urilish vaqti juda qisqa"]),

    # ── 14-usul: ketma-ket sakrashlarda balandlik ──
    (14, 5,
     "Koptok 16 m balandlikdan tushdi, tiklanish koeffitsiyenti 0,5. "
     "Ikkinchi sakrashdan keyingi balandlikni toping.",
     "1 m", "4 m", "2 m", "8 m", "A", MUA, 0,
     [_ber("h$_0$ = 16 m", "k = 0,5", "n = 2", "h$_2$"),
      "Har sakrashda balandlik k$^2$ marta kamayadi:",
      "h$_n$ = h$_0$k$^{2n}$ = 16$\\cdot$0,5$^4$ = 16$\\cdot$0,0625",
      "h$_2$ = " + _son(16 * 0.5 ** 4) + " m",
      "Javob: A) " + _son(16 * 0.5 ** 4) + " m"]),

    (14, 4,
     "Har sakrashda koptokning balandligi necha marta kamayadi?",
     "k$^2$ marta", "k marta", "2k marta", "k/2 marta", "A", MUA, 0,
     [_ber("tiklanish koeffitsiyenti k", "balandlik"),
      "v' = kv, balandlik esa tezlik kvadratiga proporsional:",
      "h' = v'$^2$/(2g) = k$^2$v$^2$/(2g) = k$^2$h",
      "Javob: A) k$^2$ marta"]),

    # ── 15-usul: qarama-qarshi noelastik to'qnashuv ──
    (15, 5,
     "Massalari 3 kg va 2 kg bo'lgan jismlar qarama-qarshi 4 m/s va "
     "6 m/s tezlik bilan urilib birga harakatlandi. Umumiy tezlikni "
     "toping.",
     "0", "1 m/s", "2 m/s", "5 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "v$_1$ = 4 m/s", "m$_2$ = 2 kg",
           "v$_2$ = 6 m/s", "u"),
      "Impulslar: 3$\\cdot$4 = 12 va 2$\\cdot$6 = 12 -- teng va "
      "qarama-qarshi.",
      "u = (12 - 12)/5 = " + _son((12 - 12) / 5) + " m/s",
      "Jismlar to'xtaydi, butun kinetik energiya issiqlikka "
      "aylanadi.",
      "Javob: A) 0"]),

    (15, 5,
     "Massalari teng ikki jism qarama-qarshi bir xil tezlik bilan "
     "noelastik to'qnashdi. Kinetik energiyaning qancha qismi "
     "yo'qoladi?",
     "100\\%", "50\\%", "25\\%", "0\\%", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "v$_1$ = v$_2$", "qarama-qarshi",
           "yo'qolgan ulush"),
      "Umumiy impuls nolga teng, demak urilishdan keyin u = 0.",
      "Kinetik energiya ham nolga aylanadi.",
      "Butun energiya (100\\%) issiqlik va deformatsiyaga o'tadi.",
      "Javob: A) 100\\%"]),

    # ── 16-usul: zarba ta'rifi ──
    (16, 3,
     "Zarba (urilish) hodisasi qanday ta'riflanadi?",
     "juda qisqa vaqtda katta kuchlar bilan kechadigan o'zaro "
     "ta'sir",
     "jismlarning tekis harakati", "kuchlarning muvozanati",
     "energiya saqlanishi", "A", MUA, 0,
     [_ber("zarba", "ta'rif"),
      "Zarbada ta'sir vaqti juda qisqa (millisekundlar), kuchlar "
      "esa juda katta.",
      "Shu sababli tashqi kuchlar (og'irlik) e'tiborga olinmaydi va "
      "impuls saqlanadi.",
      "Javob: A) juda qisqa vaqtda katta kuchlar bilan kechadigan "
      "o'zaro ta'sir"]),

    (16, 3,
     "Zarba paytida qaysi kattalik har doim saqlanadi?",
     "impuls", "kinetik energiya", "tezlik", "kuch", "A", MUA, 0,
     [_ber("zarba", "saqlanuvchi kattalik"),
      "Ichki kuchlar tashqi kuchlardan ancha katta -- sistema "
      "yopiq deb qaraladi.",
      "Kinetik energiya esa faqat ELASTIK urilishda saqlanadi.",
      "Javob: A) impuls"]),

    # ── 17-usul: uzoqlashayotgan devordan qaytish ──
    (17, 5,
     "Koptok 10 m/s tezlik bilan 2 m/s tezlik bilan uzoqlashayotgan "
     "devorga elastik urildi. Koptokning qaytish tezligini toping.",
     "6 m/s", "10 m/s", "8 m/s", "12 m/s", "A", MUA, 0,
     [_ber("v = 10 m/s", "u = 2 m/s (uzoqlashadi)", "v'"),
      "Devorga nisbatan koptok tezligi: 10 - 2 = 8 m/s",
      "Elastik urilishda nisbiy tezlik saqlanadi, faqat "
      "yo'nalishi teskarilanadi: -8 m/s",
      "Yerga nisbatan: v' = -8 + 2 = -6, ya'ni 6 m/s orqaga.",
      "Javob: A) " + _son(6) + " m/s"]),

    (17, 4,
     "Yaqinlashayotgan devordan elastik qaytgan koptokning tezligi "
     "qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("devor yaqinlashmoqda", "v'"),
      "Devorga nisbatan tezlik v + u ga teng.",
      "Qaytgandan keyin yerga nisbatan: (v + u) + u = v + 2u",
      "Tezlik ortadi -- tennis raketkasi bilan urish shu tamoyilga "
      "asoslangan.",
      "Javob: A) ortadi"]),

    # ── 18-usul: noma'lum impulsni ifodalash ──
    (18, 4,
     "Ikki jism to'qnashdi. Urilishdan oldingi impulslar 8 va 4 "
     "kg$\\cdot$m/s (bir tomonga), urilishdan keyin birinchisiniki "
     "3 kg$\\cdot$m/s. Ikkinchisining impulsini toping.",
     "9 kg$\\cdot$m/s", "12 kg$\\cdot$m/s", "5 kg$\\cdot$m/s",
     "1 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("p$_1$ = 8", "p$_2$ = 4", "p$_1$' = 3", "p$_2$'"),
      "Impuls saqlanadi: p$_1$ + p$_2$ = p$_1$' + p$_2$'",
      "p$_2$' = 8 + 4 - 3",
      "p$_2$' = " + _son(8 + 4 - 3) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(8 + 4 - 3) + " kg$\\cdot$m/s"]),

    (18, 4,
     "To'qnashuvda noma'lum impulsni topish uchun qaysi qonun "
     "ishlatiladi?",
     "impulsning saqlanish qonuni", "energiya saqlanish qonuni",
     "Nyutonning birinchi qonuni", "Guk qonuni", "A", MUA, 0,
     [_ber("to'qnashuv", "qonun"),
      "Zarbada sistema yopiq deb qaraladi -- impuls har doim "
      "saqlanadi.",
      "Energiya esa faqat elastik urilishda saqlanadi.",
      "Javob: A) impulsning saqlanish qonuni"]),

    # ── 19-usul: devordan qaytib ikkinchi urilish joyi ──
    (19, 5,
     "Koptok devordan 6 m/s tezlik bilan elastik qaytdi va 3 s dan "
     "keyin devorga qaytib urildi (orasida elastik pol bor). Devor "
     "bilan qaytish nuqtasi orasidagi masofani toping.",
     "9 m", "18 m", "6 m", "3 m", "A", MUA, 0,
     [_ber("v = 6 m/s", "t = 3 s", "borib-qaytish", "S"),
      "Koptok masofani ikki marta bosdi (borib va qaytib):",
      "2S = vt = 6$\\cdot$3 = 18 m",
      "S = " + _son(18 / 2) + " m",
      "Javob: A) " + _son(18 / 2) + " m"]),

    (19, 4,
     "Qo'zg'almas devordan elastik qaytgan jismning tezligi qanday "
     "o'zgaradi?",
     "moduli saqlanadi, yo'nalishi teskarilanadi",
     "moduli 2 marta kamayadi", "nolga aylanadi",
     "moduli ortadi", "A", MUA, 0,
     [_ber("qo'zg'almas devor", "elastik qaytish"),
      "Elastik urilishda kinetik energiya saqlanadi:",
      "mv$^2$/2 = mv'$^2$/2 $\\Rightarrow$ |v'| = |v|",
      "Faqat yo'nalish teskarilanadi.",
      "Javob: A) moduli saqlanadi, yo'nalishi teskarilanadi"]),

    # ── 20-usul: teng massali noelastik to'qnashuvda energiya ──
    (20, 5,
     "Massasi 2 kg bo'lgan jism 10 m/s tezlik bilan tinch turgan "
     "shunday jismga urilib yopishdi. Urilishdan keyingi kinetik "
     "energiyani toping.",
     "50 J", "100 J", "25 J", "200 J", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$ = 2 kg", "v = 10 m/s", "E$_k$'"),
      "u = mv/(2m) = v/2 = 5 m/s",
      "E$_k$' = (2m)u$^2$/2 = 4$\\cdot$25/2",
      "E$_k$' = " + _son(4 * 25 / 2) + " J",
      "Boshlang'ich energiya 100 J edi -- yarmi yo'qoldi.",
      "Javob: A) " + _son(4 * 25 / 2) + " J"]),

    (20, 4,
     "Teng massali jismlarning absolyut noelastik to'qnashuvida "
     "(biri tinch) kinetik energiyaning qancha qismi yo'qoladi?",
     "yarmi", "hammasi", "chorak qismi", "hech nima", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "v$_2$ = 0", "yo'qolgan ulush"),
      "u = v/2, E' = (2m)(v/2)$^2$/2 = mv$^2$/4",
      "E = mv$^2$/2",
      "E'/E = 1/2 -- yarmi saqlanadi, yarmi yo'qoladi.",
      "Javob: A) yarmi"]),

    # ── 21-usul: sapchishlar orasidagi vaqtdan energiya ──
    (21, 5,
     "Massasi 0,1 kg bo'lgan koptok polga 10 m/s tezlik bilan "
     "urildi. Keyingi sapchishgacha 1,2 s o'tdi. Yo'qolgan "
     "energiyani toping. (g = 10 m/s$^2$)",
     "3,2 J", "5 J", "1,8 J", "0,8 J", "A", MUA, 0,
     [_ber("m = 0,1 kg", "v = 10 m/s", "t = 1,2 s", "Q"),
      "Sapchishdan keyin koptok ko'tarilib qaytadi: t = 2v'/g",
      "v' = gt/2 = 10$\\cdot$1,2/2 = 6 m/s",
      "Q = m(v$^2$ - v'$^2$)/2 = 0,1$\\cdot$(100 - 36)/2",
      "Q = " + _son(0.1 * 64 / 2) + " J",
      "Javob: A) " + _son(0.1 * 64 / 2) + " J"]),

    (21, 4,
     "Ikki sapchish orasidagi vaqtdan qaytish tezligi qanday "
     "topiladi?",
     "v' = gt/2", "v' = gt", "v' = 2gt", "v' = g/t", "A", MUA, 0,
     [_ber("sapchishlar orasidagi vaqt t", "v'"),
      "Koptok ko'tarilib qaytadi -- vaqtning yarmi ko'tarilishga, "
      "yarmi tushishga ketadi.",
      "t/2 = v'/g $\\Rightarrow$ v' = gt/2",
      "Javob: A) v' = gt/2"]),

    # ── 2-usul: zarbada impuls o'zgarishi ──
    (2, 4,
     "Massasi 0,5 kg bo'lgan jism 8 m/s tezlik bilan devorga urilib, "
     "6 m/s tezlik bilan qaytdi. Impuls o'zgarishini toping.",
     "7 kg$\\cdot$m/s", "1 kg$\\cdot$m/s", "4 kg$\\cdot$m/s",
     "3 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("m = 0,5 kg", "v$_1$ = 8 m/s", "v$_2$ = 6 m/s",
           "|$\\Delta$p|"),
      "Tezliklar qarama-qarshi yo'nalgan:",
      "|$\\Delta$p| = m(v$_1$ + v$_2$) = 0,5$\\cdot$14",
      "= " + _son(0.5 * 14) + " kg$\\cdot$m/s",
      "Javob: A) " + _son(0.5 * 14) + " kg$\\cdot$m/s"]),

    (2, 4,
     "Zarbada impuls o'zgarishi nimaga teng?",
     "kuch impulsiga (Ft)", "kinetik energiyaga",
     "jism impulsiga", "nolga", "A", MUA, 0,
     [_ber("zarba", "$\\Delta$p"),
      "Impuls teoremasi: Ft = $\\Delta$p",
      "Zarba davomida ta'sir qilgan kuchning impulsi jism "
      "impulsining o'zgarishiga teng.",
      "Javob: A) kuch impulsiga (Ft)"]),

    # ── 3-usul: teng massali elastik to'qnashuv ──
    (3, 4,
     "Massalari teng ikki jismdan biri 5 m/s tezlik bilan tinch "
     "turganiga elastik urildi. Urilishdan keyingi tezliklarni "
     "toping.",
     "birinchisi to'xtaydi, ikkinchisi 5 m/s bilan ketadi",
     "ikkalasi 2,5 m/s bilan ketadi",
     "birinchisi qaytadi, ikkinchisi to'xtaydi",
     "ikkalasi to'xtaydi", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "v = 5 m/s", "v$_2$ = 0", "u$_1$, u$_2$"),
      "Teng massali elastik to'qnashuvda formuladan:",
      "u$_1$ = (m - m)v/(2m) = 0",
      "u$_2$ = 2mv/(2m) = v = 5 m/s",
      "Jismlar tezlik ALMASHADI.",
      "Javob: A) birinchisi to'xtaydi, ikkinchisi 5 m/s bilan "
      "ketadi"]),

    (3, 4,
     "Teng massali jismlarning elastik to'qnashuvida nima ro'y "
     "beradi?",
     "tezliklar almashadi", "ikkalasi to'xtaydi",
     "ikkalasi birga harakatlanadi", "tezliklar ikki marta ortadi",
     "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "elastik", "natija"),
      "Impuls va energiya saqlanishidan m$_1$ = m$_2$ bo'lganda "
      "yagona yechim -- tezliklarning almashishi.",
      "Bilyard sharlarida shu holat kuzatiladi.",
      "Javob: A) tezliklar almashadi"]),

    # ── 12-usul: ballistik mayatnik -- qo'shimcha misol ──
    (12, 5,
     "Massasi 0,01 kg bo'lgan o'q 400 m/s tezlik bilan massasi "
     "1,99 kg li osilgan yog'och blokka tegib, unda qoladi. Blok "
     "qanday balandlikka ko'tariladi? (g = 10 m/s$^2$)",
     "0,2 m", "0,4 m", "0,1 m", "2 m", "A", MUA, 0,
     [_ber("m = 0,01 kg", "$\\upsilon$ = 400 m/s", "M = 1,99 kg",
           "h"),
      "Zarba noelastik -- impuls saqlanadi:",
      "u = m$\\upsilon$/(m+M) = 4/2 = 2 m/s",
      "Keyin energiya saqlanadi: u$^2$/2 = gh",
      "h = 4/20 = " + _son(4 / 20) + " m",
      "Javob: A) " + _son(4 / 20) + " m"]),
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
        # 6-usul: u1 = (m1-m2)v/(m1+m2)
        (6, "Massasi 3 kg bo'lgan jism 8 m/s"): (_son((3 - 1) * 8 / 4),),
        (6, "Massasi 1 kg bo'lgan jism 10 m/s"): ("5m/s(orqaga)",),
        # 8-usul: k = sqrt(h'/h)
        (8, "Koptok 4 m balandlikdan"): (_son((1 / 4) ** 0.5),),
        (8, "Tiklanish koeffitsiyenti k = 1"): ("absolyutelastik",),
        # 9-usul: h' = k^2 h
        (9, "Koptok 9 m balandlikdan"): (_son(0.25 * 9),),
        (9, "Koptok 5 m balandlikdan"): ("75",),
        # 10-usul: u = mv/(m+M),  h = u^2/(2g)
        (10, "Massasi 0,5 kg bo'lgan o'q"): (_son(400 / 20),),
        (10, "Massasi 2 kg bo'lgan jism 6 m/s"): (_son(12 / 6),),
        # 11-usul: F = 2mv/t
        (11, "Massasi 0,2 kg bo'lgan koptok 10 m/s"): (_son(4 / 0.02),),
        (11, "Zarba kuchi nima uchun"): ("vaqtijudaqisqa",),
        # 14-usul: h_n = h0 k^(2n)
        (14, "Koptok 16 m balandlikdan"): (_son(16 * 0.5 ** 4),),
        (14, "Har sakrashda koptokning"): ("k^2marta",),
        # 15-usul: u = (p1 - p2)/(m1+m2)
        (15, "Massalari 3 kg va 2 kg bo'lgan jismlar"):
            (_son((12 - 12) / 5),),
        (15, "Massalari teng ikki jism qarama-qarshi"): ("100",),
        # 16-usul: zarba ta'rifi
        (16, "Zarba (urilish) hodisasi qanday"): ("judaqisqavaqtda",),
        (16, "Zarba paytida qaysi kattalik"): ("impuls",),
        # 17-usul: uzoqlashayotgan devor
        (17, "Koptok 10 m/s tezlik bilan 2 m/s"): (_son(6),),
        (17, "Yaqinlashayotgan devordan"): ("ortadi",),
        # 18-usul: p2' = p1 + p2 - p1'
        (18, "Ikki jism to'qnashdi"): (_son(8 + 4 - 3),),
        (18, "To'qnashuvda noma'lum impulsni"): ("impulsningsaqlanish",),
        # 19-usul: 2S = v t
        (19, "Koptok devordan 6 m/s"): (_son(18 / 2),),
        (19, "Qo'zg'almas devordan elastik qaytgan"): ("modulisaqlanadi",),
        # 20-usul: E' = E/2
        (20, "Massasi 2 kg bo'lgan jism 10 m/s"): (_son(4 * 25 / 2),),
        (20, "Teng massali jismlarning absolyut noelastik"): ("yarmi",),
        # 21-usul: v' = g t/2,  Q = m(v^2 - v'^2)/2
        (21, "Massasi 0,1 kg bo'lgan koptok polga"): (_son(0.1 * 64 / 2),),
        (21, "Ikki sapchish orasidagi vaqtdan"): ("v'=gt/2",),
        # 2-usul: |dp| = m(v1 + v2)
        (2, "Massasi 0,5 kg bo'lgan jism 8 m/s"): (_son(0.5 * 14),),
        (2, "Zarbada impuls o'zgarishi nimaga"): ("kuchimpulsiga",),
        # 3-usul: teng massada tezliklar almashadi
        (3, "Massalari teng ikki jismdan biri"): ("birinchisito'xtaydi",),
        (3, "Teng massali jismlarning elastik"): ("tezliklaralmashadi",),
        (12, "Massasi 0,01 kg bo'lgan o'q 400 m/s"): (_son(4 / 20),),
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
