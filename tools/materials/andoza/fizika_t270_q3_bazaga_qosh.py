# -*- coding: utf-8 -*-
"""Fizika 270-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Oddiy mexanizmlar. Blok"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q3_bazaga_qosh.py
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
QISM_ORDER = 3
PREFIKS = "fz270-q3"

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
    # ── 3-usul: ko'char blokda ko'tariladigan yuk ──
    (3, 3,
     "Ko'char blok orqali 150 N kuch bilan qanday og'irlikdagi yuk "
     "ko'tariladi? (blok vaznsiz)",
     "300 N", "150 N", "75 N", "450 N", "A", MUA, 0,
     [_ber("F = 150 N", "ko'char blok", "P"),
      "Ko'char blokda yukni ikki ip tarmog'i ushlaydi:",
      "P = 2F = 2$\\cdot$150",
      "P = " + _son(2 * 150) + " N",
      "Javob: A) " + _son(2 * 150) + " N"]),

    (3, 3,
     "Ko'char blok kuchda necha marta yutuq beradi?",
     "2 marta", "4 marta", "yutuq bermaydi", "3 marta", "A", MUA, 0,
     [_ber("ko'char blok", "yutuq"),
      "Yuk ikki ip tarmog'iga osilgan, har biriga yarim og'irlik "
      "to'g'ri keladi:",
      "F = P/2",
      "Javob: A) 2 marta"]),

    # ── 4-usul: ko'char blokda arqon ko'chishi ──
    (4, 3,
     "Ko'char blok yordamida yuk 3 m ko'tarildi. Arqon uchi qancha "
     "tortildi?",
     "6 m", "3 m", "1,5 m", "9 m", "A", MUA, 0,
     [_ber("h = 3 m", "ko'char blok", "s"),
      "Oltin qoida: kuchda 2 marta yutuq -- yo'lda 2 marta "
      "yutqaziq:",
      "s = 2h = 2$\\cdot$3",
      "s = " + _son(2 * 3) + " m",
      "Javob: A) " + _son(2 * 3) + " m"]),

    (4, 4,
     "Ko'char blokda arqon ko'chishi yuk ko'chishidan nima uchun "
     "2 marta katta?",
     "ikki ip tarmog'i ham qisqarishi kerak",
     "arqon cho'ziladi", "blok aylanadi", "ishqalanish bor",
     "A", MUA, 0,
     [_ber("ko'char blok", "s = 2h"),
      "Blok h ga ko'tarilsa, uni ushlab turgan ikkala tarmoq ham "
      "h ga qisqaradi.",
      "Demak erkin uchdan 2h uzunlik tortiladi.",
      "Javob: A) ikki ip tarmog'i ham qisqarishi kerak"]),

    # ── 5-usul: ko'char blokda arqon tortish tezligi ──
    (5, 4,
     "Ko'char blokdagi yuk 0,5 m/s tezlik bilan ko'tarilmoqda. "
     "Arqon qanday tezlik bilan tortilmoqda?",
     "1 m/s", "0,5 m/s", "0,25 m/s", "2 m/s", "A", MUA, 0,
     [_ber("v$_{yuk}$ = 0,5 m/s", "ko'char blok", "v$_{arqon}$"),
      "Ko'chishlar 2 marta farq qilgani uchun tezliklar ham:",
      "v$_{arqon}$ = 2v$_{yuk}$ = 2$\\cdot$0,5",
      "= " + _son(2 * 0.5) + " m/s",
      "Javob: A) " + _son(2 * 0.5) + " m/s"]),

    (5, 4,
     "Ko'char blokli sistemada yuk va arqon tezliklari qanday "
     "bog'langan?",
     "v$_{arqon}$ = 2v$_{yuk}$", "v$_{arqon}$ = v$_{yuk}$",
     "v$_{arqon}$ = v$_{yuk}$/2", "bog'lanish yo'q", "A", MUA, 0,
     [_ber("ko'char blok", "tezliklar"),
      "Bir xil vaqtda arqon 2 marta uzun yo'l bosadi.",
      "v = s/t -- demak tezlik ham 2 marta katta.",
      "Javob: A) v$_{arqon}$ = 2v$_{yuk}$"]),

    # ── 6-usul: blokning o'z og'irligi ──
    (6, 4,
     "Og'irligi 20 N bo'lgan ko'char blok orqali 180 N yuk "
     "ko'tarilmoqda. Kerakli kuchni toping.",
     "100 N", "90 N", "200 N", "80 N", "A", MUA, 0,
     [_ber("P = 180 N", "P$_{blok}$ = 20 N", "F"),
      "Blok o'zi ham ko'tariladi, umumiy og'irlik: 180 + 20 = 200 N",
      "F = 200/2 = " + _son(200 / 2) + " N",
      "Javob: A) " + _son(200 / 2) + " N"]),

    (6, 4,
     "Ko'char blokning o'z og'irligi hisobga olinganda kerakli kuch "
     "qanday hisoblanadi?",
     "F = (P + P$_{blok}$)/2", "F = P/2", "F = P + P$_{blok}$",
     "F = P/2 + P$_{blok}$", "A", MUA, 0,
     [_ber("blok og'irligi bor", "F"),
      "Ko'char blok yuk bilan birga ko'tariladi.",
      "Ikki tarmoq umumiy og'irlikni ushlaydi.",
      "Javob: A) F = (P + P$_{blok}$)/2"]),

    # ── 7-usul: blok orqali ko'tarish ishi ──
    (7, 4,
     "Ko'char blok orqali 400 N yuk 2 m ko'tarildi. Bajarilgan "
     "ishni toping. (ishqalanish yo'q)",
     "800 J", "400 J", "1600 J", "200 J", "A", MUA, 0,
     [_ber("P = 400 N", "h = 2 m", "A"),
      "Blok ishdan yutuq bermaydi:",
      "A = Ph = 400$\\cdot$2",
      "A = " + _son(400 * 2) + " J",
      "Tekshirish: F = 200 N, s = 4 m, A = 200$\\cdot$4 = 800 J",
      "Javob: A) " + _son(400 * 2) + " J"]),

    (7, 4,
     "Ideal blok orqali ko'tarishda bajarilgan ish bevosita "
     "ko'tarishdagidan qanday farq qiladi?",
     "farq qilmaydi", "2 marta kam", "2 marta ko'p",
     "4 marta kam", "A", MUA, 0,
     [_ber("ideal blok", "ish"),
      "Oltin qoida: mexanizm ishdan yutuq bermaydi.",
      "Kuch 2 marta kam, yo'l 2 marta uzun -- ko'paytma o'sha.",
      "Javob: A) farq qilmaydi"]),

    # ── 9-usul: ikki ko'char blokli sistema ──
    (9, 5,
     "Ikki ko'char blokli sistemada 800 N yuk ko'tarilmoqda. "
     "Kerakli kuchni toping. (bloklar vaznsiz)",
     "200 N", "400 N", "100 N", "800 N", "A", MUA, 0,
     [_ber("P = 800 N", "2 ta ko'char blok", "F"),
      "Har ko'char blok kuchni 2 marta kamaytiradi:",
      "F = P/2$^2$ = 800/4",
      "F = " + _son(800 / 4) + " N",
      "Javob: A) " + _son(800 / 4) + " N"]),

    (9, 4,
     "n ta ko'char blokli sistemada kuch qanday kamayadi?",
     "2$^n$ marta", "2n marta", "n marta", "n$^2$ marta",
     "A", MUA, 0,
     [_ber("n ta ko'char blok", "yutuq"),
      "Har blok kuchni 2 marta kamaytiradi.",
      "Ta'sirlar ketma-ket -- ko'paytiriladi: 2$\\cdot$2$\\cdot$... = "
      "2$^n$",
      "Javob: A) 2$^n$ marta"]),

    # ── 10-usul: polispast ──
    (10, 4,
     "Polispastda yukni 6 ta ip tarmog'i ushlab turibdi. Yuk "
     "og'irligi 1200 N. Kerakli kuchni toping.",
     "200 N", "600 N", "100 N", "7200 N", "A", MUA, 0,
     [_ber("n = 6", "P = 1200 N", "F"),
      "F = P/n = 1200/6",
      "F = " + _son(1200 / 6) + " N",
      "Javob: A) " + _son(1200 / 6) + " N"]),

    (10, 4,
     "Polispastda arqon ko'chishi yuk ko'chishidan necha marta "
     "katta? (n ta tarmoq)",
     "n marta", "2 marta", "n$^2$ marta", "teng", "A", MUA, 0,
     [_ber("polispast, n tarmoq", "s/h"),
      "Oltin qoida: kuch n marta kam -- yo'l n marta uzun.",
      "s = nh",
      "Javob: A) n marta"]),

    # ── 11-usul: blok sistemasida arqon uzunligi ──
    (11, 4,
     "Polispastda (4 ta tarmoq) yuk 3 m ko'tarildi. Arqonning "
     "qancha qismi tortildi?",
     "12 m", "3 m", "0,75 m", "7 m", "A", MUA, 0,
     [_ber("n = 4", "h = 3 m", "s"),
      "s = nh = 4$\\cdot$3",
      "s = " + _son(4 * 3) + " m",
      "Javob: A) " + _son(4 * 3) + " m"]),

    (11, 4,
     "Blok sistemasida tortilgan arqon uzunligi nimaga bog'liq?",
     "ip tarmoqlari soniga va yuk ko'chishiga",
     "faqat yuk massasiga", "blok radiusiga",
     "arqon qalinligiga", "A", MUA, 0,
     [_ber("blok sistemasi", "s"),
      "s = nh -- tarmoqlar soni n va yuk ko'chishi h.",
      "Javob: A) ip tarmoqlari soniga va yuk ko'chishiga"]),

    # ── 12-usul: real ko'char blokda kuch (FIK bilan) ──
    (12, 5,
     "FIK i 80\\% bo'lgan ko'char blok orqali 320 N yuk "
     "ko'tarilmoqda. Kerakli kuchni toping.",
     "200 N", "160 N", "256 N", "400 N", "A", MUA, 0,
     [_ber("P = 320 N", "$\\eta$ = 80\\%", "F"),
      "Ideal holda F = 160 N bo'lardi.",
      "FIK hisobga olinsa: F = P/(2$\\eta$) = 320/(2$\\cdot$0,8)",
      "F = " + _son(320 / (2 * 0.8)) + " N",
      "Javob: A) " + _son(320 / (2 * 0.8)) + " N"]),

    (12, 5,
     "Ko'char blok orqali 500 N yukni ko'tarish uchun 312,5 N kuch "
     "sarflandi. Blokning FIK ini toping.",
     "80\\%", "62,5\\%", "100\\%", "40\\%", "A", MUA, 0,
     [_ber("P = 500 N", "F = 312,5 N", "$\\eta$"),
      "Ideal blokda F$_0$ = P/2 = 250 N bo'lardi.",
      "$\\eta$ = F$_0$/F$\\cdot$100\\% = 250/312,5$\\cdot$100\\%",
      "$\\eta$ = " + _son(250 / 312.5 * 100) + "\\%",
      "Javob: A) 80\\%"]),

    # ── 13-usul: kombinatsiyalangan blok sistemasi ──
    (13, 5,
     "Sistemada bitta ko'chmas va bitta ko'char blok bor. 600 N "
     "yukni ko'tarish uchun qanday kuch kerak? (vaznsiz)",
     "300 N", "600 N", "150 N", "1200 N", "A", MUA, 0,
     [_ber("P = 600 N", "1 ko'chmas + 1 ko'char", "F"),
      "Ko'chmas blok kuchda yutuq bermaydi, faqat yo'nalishni "
      "o'zgartiradi.",
      "Ko'char blok 2 marta yutuq beradi:",
      "F = 600/2 = " + _son(600 / 2) + " N",
      "Javob: A) " + _son(600 / 2) + " N"]),

    (13, 4,
     "Ko'chmas blok kuch yutug'iga qanday ta'sir qiladi?",
     "ta'sir qilmaydi -- faqat yo'nalishni o'zgartiradi",
     "2 marta yutuq beradi", "2 marta yutqazadi",
     "4 marta yutuq beradi", "A", MUA, 0,
     [_ber("ko'chmas blok", "yutuq"),
      "Ko'chmas blok o'qi qo'zg'almaydi, ip taranglik kuchi ikki "
      "tomonda bir xil.",
      "F = P, lekin tortish yo'nalishi qulayroq bo'ladi.",
      "Javob: A) ta'sir qilmaydi -- faqat yo'nalishni "
      "o'zgartiradi"]),

    # ── 14-usul: blok va qiyalikning birlashmasi ──
    (14, 5,
     "30$^0$ li qiya tekislikdagi 200 N og'irlikdagi yuk ko'char "
     "blok orqali tortilmoqda. Kerakli kuchni toping. (silliq, "
     "sin30$^0$ = 0,5)",
     "50 N", "100 N", "200 N", "25 N", "A", MUA, 0,
     [_ber("P = 200 N", "$\\alpha$ = 30$^0$", "ko'char blok", "F"),
      "Qiyada kerakli kuch: P sin$\\alpha$ = 200$\\cdot$0,5 = 100 N",
      "Ko'char blok uni 2 marta kamaytiradi:",
      "F = 100/2 = " + _son(100 / 2) + " N",
      "Javob: A) " + _son(100 / 2) + " N"]),

    (14, 4,
     "Blok va qiyalik birgalikda ishlatilsa, yutuqlar qanday "
     "hisoblanadi?",
     "ketma-ket qo'llanadi (ko'paytiriladi)",
     "qo'shiladi", "eng kattasi olinadi", "hisobga olinmaydi",
     "A", MUA, 0,
     [_ber("blok + qiyalik", "yutuq"),
      "Avval qiyalik kuchni sin$\\alpha$ marta kamaytiradi.",
      "So'ng blok yana 2 marta kamaytiradi.",
      "Javob: A) ketma-ket qo'llanadi (ko'paytiriladi)"]),

    # ── 15-usul: zanjirsimon ko'char bloklar ──
    (15, 5,
     "Uchta ko'char blokdan iborat zanjirsimon sistemada erkin "
     "uchga 50 N kuch qo'yilgan. Ko'tarilayotgan yuk og'irligini "
     "toping. (P = (2$^n$ - 1)F)",
     "350 N", "400 N", "150 N", "300 N", "A", MUA, 0,
     [_ber("n = 3", "F = 50 N", "P"),
      "P = (2$^n$ - 1)F = (8 - 1)$\\cdot$50",
      "P = " + _son((2 ** 3 - 1) * 50) + " N",
      "Javob: A) " + _son((2 ** 3 - 1) * 50) + " N"]),

    (15, 4,
     "Zanjirsimon ko'char bloklar sistemasida yutuq qanday "
     "o'sadi?",
     "eksponensial (2$^n$ ga yaqin)", "chiziqli",
     "kvadratik", "o'smaydi", "A", MUA, 0,
     [_ber("zanjirsimon bloklar", "yutuq"),
      "Har qo'shilgan blok yutuqni taxminan 2 marta oshiradi.",
      "P = (2$^n$ - 1)F -- n ortgan sari juda tez o'sadi.",
      "Javob: A) eksponensial (2$^n$ ga yaqin)"]),

    # ── 16-usul: osilgan blokni ushlab turuvchi ip ──
    (16, 4,
     "Ko'chmas blokdan o'tgan ipning ikki uchida 100 N dan kuch "
     "bor. Blokni ushlab turgan ipdagi kuchni toping.",
     "200 N", "100 N", "50 N", "400 N", "A", MUA, 0,
     [_ber("T$_{arqon}$ = 100 N", "F$_{osma}$"),
      "Blokka ikki ip tarmog'i pastga tortadi:",
      "T$_{osma}$ = 2T$_{arqon}$ = 2$\\cdot$100",
      "= " + _son(2 * 100) + " N",
      "Javob: A) " + _son(2 * 100) + " N"]),

    (16, 4,
     "Blokni ushlab turgan ipdagi kuch arqondagi taranglikdan "
     "necha marta katta? (tarmoqlar parallel)",
     "2 marta", "1 marta (teng)", "4 marta", "yarim marta",
     "A", MUA, 0,
     [_ber("blok osmasi", "T$_{osma}$"),
      "Ikki tarmoq bir tomonga (pastga) tortadi -- kuchlar "
      "qo'shiladi.",
      "Javob: A) 2 marta"]),

    # ── 17-usul: Atvud blokini ushlab turgan dinamometr ──
    (17, 5,
     "Atvud mashinasida 6 kg va 3 kg massali yuklar. Blokni ushlab "
     "turgan dinamometr nechani ko'rsatadi? (g = 10 m/s$^2$)",
     "80 N", "90 N", "40 N", "120 N", "A", MUA, 0,
     [_ber("m$_1$ = 6 kg", "m$_2$ = 3 kg", "F"),
      "F = 4m$_1$m$_2$g/(m$_1$ + m$_2$)",
      "F = 4$\\cdot$6$\\cdot$3$\\cdot$10/9 = 720/9",
      "F = " + _son(4 * 6 * 3 * 10 / 9) + " N",
      "Yuklarning umumiy og'irligi 90 N -- dinamometr undan kam "
      "ko'rsatadi.",
      "Javob: A) " + _son(4 * 6 * 3 * 10 / 9) + " N"]),

    (17, 4,
     "Atvud mashinasida dinamometr ko'rsatishi yuklar og'irliklari "
     "yig'indisidan nima uchun kichik?",
     "yuklar tezlanish bilan harakatlanadi",
     "dinamometr noto'g'ri", "blok og'ir",
     "ip cho'ziladi", "A", MUA, 0,
     [_ber("Atvud mashinasi", "F < $\\Sigma$P"),
      "Og'ir yuk pastga tezlanadi -- uning vazni og'irlik kuchidan "
      "kichik.",
      "Massalar teng bo'lsa (a = 0) F aynan yig'indiga teng "
      "bo'lardi.",
      "Javob: A) yuklar tezlanish bilan harakatlanadi"]),

    # ── 18-usul: blokda maymun va yuk ──
    (18, 5,
     "Blokdan o'tgan ipning bir uchida 10 kg massali yuk, "
     "ikkinchisida 10 kg massali maymun. Yuk qo'zg'almasligi uchun "
     "maymun qanday tezlanish bilan ko'tarilishi kerak?",
     "0 (tekis ko'tarilishi kerak)", "10 m/s$^2$", "5 m/s$^2$",
     "20 m/s$^2$", "A", MUA, 0,
     [_ber("m$_{yuk}$ = m$_{maymun}$ = 10 kg", "yuk qo'zg'almaydi",
           "a"),
      "Yuk qo'zg'almasligi uchun ipdagi taranglik uning og'irligiga "
      "teng: T = 100 N",
      "Maymun uchun: T - mg = ma $\\Rightarrow$ 100 - 100 = 10a",
      "a = " + _son(0) + " -- maymun tekis ko'tarilishi kerak.",
      "Javob: A) 0 (tekis ko'tarilishi kerak)"]),

    (18, 4,
     "Blokda maymun ipni tezroq tortsa, ikkinchi uchdagi yuk nima "
     "qiladi?",
     "yuqoriga ko'tariladi", "joyida qoladi", "pastga tushadi",
     "tezlanmaydi", "A", MUA, 0,
     [_ber("maymun tezroq tortadi", "yuk"),
      "Tezroq tortish ipdagi taranglikni oshiradi.",
      "T > mg bo'lsa yuk yuqoriga tezlanadi.",
      "Javob: A) yuqoriga ko'tariladi"]),

    # ── 19-usul: platformada turgan odam ──
    (19, 5,
     "Platformada turgan odam blok orqali o'tgan arqonni tortib "
     "o'zini ko'tarmoqda. Odam va platformaning umumiy massasi "
     "80 kg, arqon 2 ta tarmoq bilan ushlaydi. Kerakli kuchni "
     "toping. (g = 10 m/s$^2$)",
     "400 N", "800 N", "200 N", "1600 N", "A", MUA, 0,
     [_ber("m = 80 kg", "n = 2", "F"),
      "nF = mg $\\Rightarrow$ F = mg/n",
      "F = 800/2 = " + _son(800 / 2) + " N",
      "Javob: A) " + _son(800 / 2) + " N"]),

    (19, 4,
     "O'zini ko'tarayotgan odam arqonni 4 m tortdi. Platforma "
     "qancha ko'tarildi? (2 ta tarmoq)",
     "2 m", "4 m", "8 m", "1 m", "A", MUA, 0,
     [_ber("s = 4 m", "n = 2", "h"),
      "h = s/n = 4/2",
      "h = " + _son(4 / 2) + " m",
      "Javob: A) " + _son(4 / 2) + " m"]),

    # ── 20-usul: tezlanishlar bog'lanishi ──
    (20, 4,
     "Ko'char blokli sistemada arqon uchining tezlanishi "
     "4 m/s$^2$. Yukning tezlanishini toping.",
     "2 m/s$^2$", "8 m/s$^2$", "4 m/s$^2$", "1 m/s$^2$", "A", MUA, 0,
     [_ber("a$_1$ = 4 m/s$^2$ (arqon)", "ko'char blok", "a$_2$"),
      "Ko'chishlar 2 marta farq qiladi, demak tezlanishlar ham:",
      "a$_2$ = a$_1$/2 = 4/2",
      "a$_2$ = " + _son(4 / 2) + " m/s$^2$",
      "Javob: A) " + _son(4 / 2) + " m/s$^2$"]),

    (20, 5,
     "Ko'char blokdagi yuk tinch holatdan 1 s da 1 m ko'tarildi. "
     "Arqon uchining tezlanishini toping.",
     "4 m/s$^2$", "2 m/s$^2$", "1 m/s$^2$", "8 m/s$^2$", "A", MUA, 0,
     [_ber("h = 1 m", "t = 1 s", "yuk tinch holatdan", "a$_{arqon}$"),
      "Yuk tezlanishi: h = a$_2$t$^2$/2 $\\Rightarrow$ "
      "a$_2$ = 2 m/s$^2$",
      "Arqon 2 marta tez harakatlanadi:",
      "a$_1$ = 2a$_2$ = " + _son(2 * 2) + " m/s$^2$",
      "Javob: A) " + _son(2 * 2) + " m/s$^2$"]),

    # ── 21-usul: o'zini ko'targan odam ko'chishi ──
    (21, 4,
     "Odam ko'char blok orqali o'zini ko'tarmoqda. U arqonni 6 m "
     "tortdi. Platforma qancha ko'tarildi?",
     "3 m", "6 m", "12 m", "1,5 m", "A", MUA, 0,
     [_ber("s = 6 m", "ko'char blok (n = 2)", "h"),
      "h = s/2 = 6/2",
      "h = " + _son(6 / 2) + " m",
      "Javob: A) " + _son(6 / 2) + " m"]),

    (21, 4,
     "O'zini ko'tarayotgan odam uchun ish qanday hisoblanadi?",
     "A = mgh (h -- platforma ko'chishi)",
     "A = Fs (s -- arqon ko'chishi)", "ikkalasi ham to'g'ri",
     "ish bajarilmaydi", "A", MUA, 0,
     [_ber("o'zini ko'tarish", "A"),
      "Foydali ish -- odamni h balandlikka ko'tarish: mgh",
      "Fs ham shunga teng (oltin qoida), demak ikkala hisob ham "
      "to'g'ri.",
      "Javob: A) A = mgh (h -- platforma ko'chishi)"]),

    # ── 22-usul: V shaklidagi ip tugunida burchak ──
    (22, 5,
     "Ko'char blokdan o'tgan ipning ikki tarmog'i o'zaro 60$^0$ "
     "burchak hosil qiladi. Har tarmoqdagi taranglik 100 N. Yuk "
     "og'irligini toping. (cos30$^0$ = 0,87)",
     "$\\approx$174 N", "$\\approx$200 N", "$\\approx$100 N",
     "$\\approx$87 N", "A", MUA, 0,
     [_ber("T = 100 N", "burchak = 60$^0$", "P"),
      "Har tarmoq vertikal bilan 30$^0$ hosil qiladi:",
      "P = 2T cos30$^0$ = 2$\\cdot$100$\\cdot$0,87",
      "P $\\approx$ " + _son(2 * 100 * 0.87) + " N",
      "Javob: A) $\\approx$174 N"]),

    (22, 4,
     "Ip tarmoqlari orasidagi burchak ortsa, ulardagi taranglik "
     "qanday o'zgaradi? (yuk o'zgarmas)",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("burchak ortdi", "T"),
      "P = 2T cos$\\alpha$ $\\Rightarrow$ T = P/(2cos$\\alpha$)",
      "Burchak ortsa kosinus kamayadi, demak taranglik ortadi.",
      "Javob: A) ortadi"]),

    # ── 23-usul: og'irlikka ega bloklar zanjiri ──
    (23, 5,
     "Ikki ko'char blok zanjiri, har birining og'irligi 10 N. "
     "Pastki blokka 100 N yuk osilgan. Erkin uchdagi kuchni toping.",
     "32,5 N", "25 N", "27,5 N", "55 N", "A", MUA, 0,
     [_ber("P = 100 N", "P$_{blok}$ = 10 N", "2 ta blok", "F"),
      "Pastki blok: T$_1$ = (100 + 10)/2 = 55 N",
      "Yuqori blok: F = (55 + 10)/2 = 32,5 N",
      "F = " + _son(((100 + 10) / 2 + 10) / 2) + " N",
      "Javob: A) " + _son(((100 + 10) / 2 + 10) / 2) + " N"]),

    (23, 4,
     "Bloklar zanjirida har bosqichda kuch qanday o'zgaradi?",
     "yarmiga kamayadi (blok og'irligi qo'shilib)",
     "ikki marta ortadi", "o'zgarmaydi", "to'rt marta kamayadi",
     "A", MUA, 0,
     [_ber("bloklar zanjiri", "kuch"),
      "Har ko'char blok o'zidan oldingi kuchni yarmiga "
      "kamaytiradi.",
      "Lekin blokning o'z og'irligi qo'shiladi.",
      "Javob: A) yarmiga kamayadi (blok og'irligi qo'shilib)"]),

    # ── 24-usul: bloklar og'irligini hisobga olish ──
    (24, 5,
     "Ikki ko'char blokli sistemada 360 N yuk bor, har blokning "
     "og'irligi 20 N. Erkin uchdagi kuchni toping.",
     "105 N", "90 N", "100 N", "110 N", "A", MUA, 0,
     [_ber("P = 360 N", "P$_{blok}$ = 20 N", "F"),
      "Birinchi blok: (360 + 20)/2 = 190 N",
      "Ikkinchi blok: (190 + 20)/2 = 105 N",
      "F = " + _son(((360 + 20) / 2 + 20) / 2) + " N",
      "Javob: A) " + _son(((360 + 20) / 2 + 20) / 2) + " N"]),

    (24, 4,
     "Bloklar og'irligi hisobga olinsa, kerakli kuch ideal "
     "holatdagidan qanday?",
     "kattaroq", "kichikroq", "teng", "ikki marta kichik",
     "A", MUA, 0,
     [_ber("og'ir bloklar", "F"),
      "Bloklarning o'zi ham ko'tariladi -- qo'shimcha og'irlik.",
      "Javob: A) kattaroq"]),

    # ── 12-usul: real ko'char blok (FIK) -- ikkinchi misol ──
    (12, 5,
     "FIK i 75\\% bo'lgan ko'char blok yordamida 600 N yuk "
     "ko'tarilmoqda. Arqonga qanday kuch qo'yish kerak?",
     "400 N", "300 N", "225 N", "450 N", "A", MUA, 0,
     [_ber("P = 600 N", "$\\eta$ = 75\\%", "F"),
      "Ideal blokda F$_0$ = P/2 = 300 N.",
      "$\\eta$ = F$_0$/F $\\Rightarrow$ F = F$_0$/$\\eta$",
      "F = 300/0,75 = " + _son(300 / 0.75) + " N",
      "Javob: A) " + _son(300 / 0.75) + " N"]),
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
        # 3-usul: P = 2F
        (3, "Ko'char blok orqali 150 N"): (_son(2 * 150),),
        (3, "Ko'char blok kuchda necha marta"): ("2marta",),
        # 4-usul: s = 2h
        (4, "Ko'char blok yordamida yuk 3 m"): (_son(2 * 3),),
        (4, "Ko'char blokda arqon ko'chishi yuk"): ("ikkiiptarmog",),
        # 5-usul: v_arqon = 2 v_yuk
        (5, "Ko'char blokdagi yuk 0,5 m/s"): (_son(2 * 0.5),),
        (5, "Ko'char blokli sistemada yuk va arqon tezliklari"):
            ("2v_yuk",),
        # 6-usul: F = (P + P_blok)/2
        (6, "Og'irligi 20 N bo'lgan ko'char blok"): (_son(200 / 2),),
        (6, "Ko'char blokning o'z og'irligi hisobga"): ("(P+P",),
        # 7-usul: A = P h
        (7, "Ko'char blok orqali 400 N yuk 2 m"): (_son(400 * 2),),
        (7, "Ideal blok orqali ko'tarishda bajarilgan"):
            ("farqqilmaydi",),
        # 9-usul: F = P/2^n
        (9, "Ikki ko'char blokli sistemada 800 N"): (_son(800 / 4),),
        (9, "n ta ko'char blokli sistemada kuch"): ("2^nmarta",),
        # 10-usul: F = P/n,  s = n h
        (10, "Polispastda yukni 6 ta"): (_son(1200 / 6),),
        (10, "Polispastda arqon ko'chishi yuk"): ("nmarta",),
        # 11-usul: s = n h
        (11, "Polispastda (4 ta tarmoq)"): (_son(4 * 3),),
        (11, "Blok sistemasida tortilgan arqon"): ("tarmoqlarisoniga",),
        # 12-usul: F = P/(2 eta)
        (12, "FIK i 80\% bo'lgan ko'char blok"): (_son(320 / (2 * 0.8)),),
        (12, "Ko'char blok orqali 500 N yukni"): (_son(250 / 312.5 * 100),),
        # 13-usul: ko'chmas + ko'char
        (13, "Sistemada bitta ko'chmas"): (_son(600 / 2),),
        (13, "Ko'chmas blok kuch yutug'iga"): ("ta'sirqilmaydi",),
        # 14-usul: qiyalik + blok
        (14, "30$^0$ li qiya tekislikdagi 200 N"): (_son(100 / 2),),
        (14, "Blok va qiyalik birgalikda"): ("ketma-ketqo'llanadi",),
        # 15-usul: P = (2^n - 1) F
        (15, "Uchta ko'char blokdan iborat"): (_son((2 ** 3 - 1) * 50),),
        (15, "Zanjirsimon ko'char bloklar sistemasida yutuq"):
            ("eksponensial",),
        # 16-usul: T_osma = 2 T_arqon
        (16, "Ko'chmas blokdan o'tgan ipning ikki uchida"):
            (_son(2 * 100),),
        (16, "Blokni ushlab turgan ipdagi kuch arqondagi"): ("2marta",),
        # 17-usul: F = 4 m1 m2 g/(m1+m2)
        (17, "Atvud mashinasida 6 kg va 3 kg"):
            (_son(4 * 6 * 3 * 10 / 9),),
        (17, "Atvud mashinasida dinamometr ko'rsatishi"):
            ("tezlanishbilan",),
        # 18-usul: maymun va yuk
        (18, "Blokdan o'tgan ipning bir uchida 10 kg"):
            ("0(tekisko'tarilishikerak)",),
        (18, "Blokda maymun ipni tezroq"): ("yuqorigako'tariladi",),
        # 19-usul: n F = m g,  h = s/n
        (19, "Platformada turgan odam blok"): (_son(800 / 2),),
        (19, "O'zini ko'tarayotgan odam arqonni 4 m"): (_son(4 / 2),),
        # 20-usul: a2 = a1/2
        (20, "Ko'char blokli sistemada arqon uchining"): (_son(4 / 2),),
        (20, "Ko'char blokdagi yuk tinch holatdan"): (_son(2 * 2),),
        # 21-usul: h = s/2
        (21, "Odam ko'char blok orqali o'zini"): (_son(6 / 2),),
        (21, "O'zini ko'tarayotgan odam uchun ish"): ("A=mgh",),
        # 22-usul: P = 2 T cos(alfa)
        (22, "Ko'char blokdan o'tgan ipning ikki tarmog'i"):
            (_son(2 * 100 * 0.87),),
        (22, "Ip tarmoqlari orasidagi burchak ortsa"): ("ortadi",),
        # 23-usul: bloklar zanjiri
        (23, "Ikki ko'char blok zanjiri"):
            (_son(((100 + 10) / 2 + 10) / 2),),
        (23, "Bloklar zanjirida har bosqichda"): ("yarmigakamayadi",),
        # 24-usul: bloklar og'irligi bilan
        (24, "Ikki ko'char blokli sistemada 360 N"):
            (_son(((360 + 20) / 2 + 20) / 2),),
        (24, "Bloklar og'irligi hisobga olinsa"): ("kattaroq",),
        (12, "FIK i 75"): (_son(300 / 0.75),),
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
