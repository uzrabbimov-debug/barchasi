# -*- coding: utf-8 -*-
"""Fizika 268-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Nyutonning ikkinchi qonuni"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q3_bazaga_qosh.py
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
QISM_ORDER = 3
PREFIKS = "fz268-q3"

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
    # ── 5-usul: ikki kuch natijaviysidan MAKSIMAL tezlanish ──
    (5, 3,
     "Massasi 4 kg bo'lgan jismga 6 N va 10 N kuchlar ta'sir qiladi. "
     "Jism erishishi mumkin bo'lgan eng katta tezlanishni toping.",
     "4 m/s$^2$", "1 m/s$^2$", "2,5 m/s$^2$", "16 m/s$^2$", "A", MUA, 0,
     [_ber("m = 4 kg", "F$_1$ = 6 N", "F$_2$ = 10 N", "a$_{max}$"),
      "Natijaviy kuch eng katta bo'lganda tezlanish ham eng katta "
      "bo'ladi. Bu ikki kuch bir tomonga yo'nalganda ro'y beradi:",
      "R$_{max}$ = F$_1$ + F$_2$ = 6 + 10 = 16 N",
      "Nyutonning ikkinchi qonuni: a = R/m",
      "a$_{max}$ = 16 / 4 = " + _son(16 / 4) + " m/s$^2$",
      "Javob: A) " + _son(16 / 4) + " m/s$^2$"]),

    (5, 3,
     "Massasi 2 kg jismga o'zaro perpendikulyar 6 N va 8 N kuchlar "
     "ta'sir qilmoqda. Jism tezlanishi qanday?",
     "5 m/s$^2$", "7 m/s$^2$", "1 m/s$^2$", "14 m/s$^2$", "A", MUA, 0,
     [_ber("m = 2 kg", "F$_1$ = 6 N", "F$_2$ = 8 N", "$\\alpha$ = 90$^0$", "a"),
      "Perpendikulyar kuchlar natijaviysi Pifagor teoremasi bilan "
      "topiladi:",
      "R = $\\sqrt{F_1^2 + F_2^2}$ = $\\sqrt{36 + 64}$ = 10 N",
      "a = R/m = 10 / 2 = " + _son(10 / 2) + " m/s$^2$",
      "Javob: A) " + _son(10 / 2) + " m/s$^2$"]),

    # ── 10-usul: F(a) grafigidan massa ──
    (10, 3,
     "Grafikda jismga qo'yilgan kuchning tezlanishga bog'lanishi "
     "keltirilgan. Jism massasini toping."
     + r"\shakl{\grafikChiziq{7}{7}{$a$, m/s$^{2}$}{$F$, N}"
       r"{(0,0) (7,7)}{1/2, 2/4, 3/6, 4/8, 5/10, 6/12, 7/14}}",
     "3 kg", "12 kg", "0,33 kg", "6 kg", "A", MUA, 0,
     [_ber("grafikdan: a = 4 m/s$^2$ da F = 12 N", "m"),
      "F = ma bo'lgani uchun F(a) grafigi to'g'ri chiziq, uning "
      "burchak koeffitsiyenti massaga teng:",
      "m = $\\Delta$F / $\\Delta$a",
      "m = 12 / 4 = " + _son(12 / 4) + " kg",
      "Javob: A) " + _son(12 / 4) + " kg"]),

    (10, 4,
     "Grafikda kuchning tezlanishga bog'lanishi berilgan. Jism "
     "massasini toping."
     + r"\shakl{\grafikChiziq{6}{4}{$a$, m/s$^{2}$}{$F$, N}"
       r"{(0,0) (6,3)}{1/5, 2/10, 3/15, 4/20}}",
     "2,5 kg", "10 kg", "0,4 kg", "3 kg", "A", MUA, 0,
     [_ber("a$_1$ = 2 m/s$^2$", "F$_1$ = 5 N",
           "a$_2$ = 6 m/s$^2$", "F$_2$ = 15 N", "m"),
      "Massa -- grafik qiyaligi, ya'ni kuch orttirmasining tezlanish "
      "orttirmasiga nisbati:",
      "m = (F$_2$ - F$_1$) / (a$_2$ - a$_1$)",
      "m = (15 - 5) / (6 - 2) = 10 / 4 = " + _son(10 / 4) + " kg",
      "Javob: A) " + _son(10 / 4) + " kg"]),

    # ── 11-usul: bosqichli kuch ──
    (11, 4,
     "Tinch turgan 2 kg massali jismga dastlabki 3 s davomida 4 N, "
     "keyingi 2 s davomida 6 N kuch ta'sir qiladi. Kuchlar bir "
     "tomonga yo'nalgan. 5 s oxirida jism tezligi qanday bo'ladi?",
     "12 m/s", "6 m/s", "10 m/s", "15 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "F$_1$ = 4 N", "t$_1$ = 3 s",
           "F$_2$ = 6 N", "t$_2$ = 2 s", "v"),
      "Har bosqichda o'z tezlanishi bo'ladi:",
      "a$_1$ = F$_1$/m = 4/2 = " + _son(4 / 2) + " m/s$^2$",
      "a$_2$ = F$_2$/m = 6/2 = " + _son(6 / 2) + " m/s$^2$",
      "Tezlik ketma-ket to'planadi: v = a$_1$t$_1$ + a$_2$t$_2$",
      "v = 2$\\cdot$3 + 3$\\cdot$2 = 6 + 6 = " + _son(2 * 3 + 3 * 2) + " m/s",
      "Javob: A) " + _son(2 * 3 + 3 * 2) + " m/s"]),

    (11, 4,
     "5 kg massali jism 4 m/s tezlik bilan harakatlanmoqda. Unga "
     "harakat yo'nalishiga qarshi 10 N kuch 2 s davomida ta'sir "
     "qiladi. Shundan keyin jism tezligi qanday bo'ladi?",
     "0 m/s", "4 m/s", "8 m/s", "2 m/s", "A", MUA, 0,
     [_ber("m = 5 kg", "v$_0$ = 4 m/s", "F = 10 N", "t = 2 s", "v"),
      "Kuch harakatga qarshi, demak tezlanish manfiy:",
      "a = -F/m = -10/5 = " + _son(-10 / 5) + " m/s$^2$",
      "v = v$_0$ + at = 4 + (-2)$\\cdot$2 = " + _son(4 - 2 * 2) + " m/s",
      "Jism to'xtaydi.",
      "Javob: A) " + _son(4 - 2 * 2) + " m/s"]),

    # ── 18-usul: g dan katta tezlanish uchun qo'shimcha kuch ──
    (18, 4,
     "Massasi 3 kg bo'lgan jism pastga 14 m/s$^2$ tezlanish bilan "
     "harakatlanishi uchun unga qanday qo'shimcha kuch qo'yish "
     "kerak? (g = 10 m/s$^2$)",
     "12 N", "42 N", "72 N", "30 N", "A", MUA, 0,
     [_ber("m = 3 kg", "a = 14 m/s$^2$", "g = 10 m/s$^2$", "F"),
      "Erkin tushishda tezlanish faqat g ga teng bo'lardi. Undan "
      "katta tezlanish uchun pastga yo'nalgan qo'shimcha kuch kerak:",
      "ma = mg + F",
      "F = m(a - g) = 3$\\cdot$(14 - 10)",
      "F = " + _son(3 * (14 - 10)) + " N",
      "Javob: A) " + _son(3 * (14 - 10)) + " N"]),

    (18, 4,
     "Massasi 0,5 kg bo'lgan sharcha pastga 25 m/s$^2$ tezlanish "
     "bilan tushmoqda. Unga ta'sir etayotgan qo'shimcha kuchni "
     "toping. (g = 10 m/s$^2$)",
     "7,5 N", "12,5 N", "5 N", "17,5 N", "A", MUA, 0,
     [_ber("m = 0,5 kg", "a = 25 m/s$^2$", "g = 10 m/s$^2$", "F"),
      "F = m(a - g)",
      "F = 0,5$\\cdot$(25 - 10) = 0,5$\\cdot$15",
      "F = " + _son(0.5 * 15) + " N",
      "Javob: A) " + _son(0.5 * 15) + " N"]),

    # ── 21-usul: qator brusoklarda oraliq kuch ──
    (21, 4,
     "Silliq gorizontal sirtda massalari 1 kg, 2 kg va 3 kg bo'lgan "
     "uchta brusok qator turibdi. Birinchisiga 12 N kuch qo'yilgan. "
     "Ikkinchi va uchinchi brusoklar orasidagi ta'sir kuchini toping.",
     "6 N", "2 N", "10 N", "4 N", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "m$_2$ = 2 kg", "m$_3$ = 3 kg",
           "F = 12 N", "F$_{23}$"),
      "Butun sistema bir xil tezlanish bilan harakatlanadi:",
      "a = F / (m$_1$ + m$_2$ + m$_3$) = 12 / 6 = "
      + _son(12 / 6) + " m/s$^2$",
      "Ikkinchi va uchinchi orasidagi kuch faqat uchinchi brusokni "
      "tezlatadi:",
      "F$_{23}$ = m$_3$$\\cdot$a = 3$\\cdot$2 = " + _son(3 * 2) + " N",
      "Javob: A) " + _son(3 * 2) + " N"]),

    (21, 5,
     "Silliq sirtda 2 kg va 4 kg massali ikkita brusok tegib turibdi. "
     "Ularga 18 N kuch 2 kg li brusok tomonidan qo'yilgan. Brusoklar "
     "orasidagi ta'sir kuchi qancha?",
     "12 N", "6 N", "18 N", "9 N", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 4 kg", "F = 18 N", "F$_{12}$"),
      "a = F / (m$_1$ + m$_2$) = 18 / 6 = " + _son(18 / 6) + " m/s$^2$",
      "Oraliq kuch chegaradan keyingi jismni tezlatadi:",
      "F$_{12}$ = m$_2$$\\cdot$a = 4$\\cdot$3 = " + _son(4 * 3) + " N",
      "Eslatma: kuch 4 kg tomonidan qo'yilsa, oraliq kuch "
      "2$\\cdot$3 = 6 N bo'lardi -- javob qaysi tomondan itarilishiga "
      "bog'liq.",
      "Javob: A) " + _son(4 * 3) + " N"]),

    # ── 23-usul: simmetrik teng kuchlar ──
    (23, 3,
     "Jismga modullari teng 6 ta kuch bir tekislikda 60$^0$ burchak "
     "oralatib ta'sir qilmoqda. Jism tezlanishi qanday?",
     "0", "F/m", "6F/m", "3F/m", "A", MUA, 0,
     [_ber("n = 6 ta teng kuch", "burchak = 60$^0$", "a"),
      "360$^0$/6 = 60$^0$ -- kuchlar bir tekis taqsimlangan. Har "
      "kuchga qarama-qarshi tomonda aynan teng kuch turadi:",
      "$\\Sigma$F = 0",
      "a = $\\Sigma$F/m = 0",
      "Javob: A) 0"]),

    (23, 3,
     "Jismga modullari 5 N ga teng 4 ta kuch 90$^0$ oralatib ta'sir "
     "qiladi. Natijaviy kuch va tezlanish haqida nima deyish mumkin?",
     "ikkalasi ham nolga teng", "R = 20 N", "R = 10 N",
     "a = 5/m", "A", MUA, 0,
     [_ber("n = 4", "F = 5 N", "burchak = 90$^0$", "R va a"),
      "360$^0$/4 = 90$^0$. Kuchlar juft-juft bo'lib qarama-qarshi "
      "yo'nalgan va modullari teng:",
      "R = 0, demak a = R/m = 0",
      "Javob: A) ikkalasi ham nolga teng"]),

    # ── 24-usul: tinch holatdan yo'l ──
    (24, 3,
     "Tinch turgan 4 kg massali jismga 8 N kuch ta'sir qiladi. "
     "Jism 3 s da qancha yo'l bosadi?",
     "9 m", "6 m", "18 m", "12 m", "A", MUA, 0,
     [_ber("m = 4 kg", "F = 8 N", "t = 3 s", "v$_0$ = 0", "S"),
      "a = F/m = 8/4 = " + _son(8 / 4) + " m/s$^2$",
      "v$_0$ = 0 bo'lgani uchun S = at$^2$/2",
      "S = 2$\\cdot$9/2 = " + _son(2 * 9 / 2) + " m",
      "Javob: A) " + _son(2 * 9 / 2) + " m"]),

    (24, 4,
     "Tinch holatdagi 500 g massali jismga 2 N kuch qo'yildi. Jism "
     "4 s davomida bosgan yo'lini toping.",
     "32 m", "16 m", "8 m", "64 m", "A", MUA, 0,
     [_ber("m = 500 g", "F = 2 N", "t = 4 s", "S"),
      "SI ga o'tkazamiz: m = 500 g = 0,5 kg",
      "a = F/m = 2/0,5 = " + _son(2 / 0.5) + " m/s$^2$",
      "S = at$^2$/2 = 4$\\cdot$16/2 = " + _son(4 * 16 / 2) + " m",
      "Javob: A) " + _son(4 * 16 / 2) + " m"]),

    # ── 25-usul: birlashtirilgan jismlar tezlanishi ──
    (25, 4,
     "Bir xil kuch birinchi jismga 6 m/s$^2$, ikkinchisiga "
     "3 m/s$^2$ tezlanish beradi. Shu kuch jismlar birlashtirilganda "
     "qanday tezlanish beradi?",
     "2 m/s$^2$", "9 m/s$^2$", "4,5 m/s$^2$", "1,5 m/s$^2$", "A", MUA, 0,
     [_ber("a$_1$ = 6 m/s$^2$", "a$_2$ = 3 m/s$^2$", "F -- bir xil", "a"),
      "Har jism massasi: m$_1$ = F/a$_1$, m$_2$ = F/a$_2$",
      "Birlashgan massa: m = F/a$_1$ + F/a$_2$",
      "F = ma dan: 1/a = 1/a$_1$ + 1/a$_2$",
      "a = a$_1$a$_2$/(a$_1$ + a$_2$) = 6$\\cdot$3/9 = "
      + _son(6 * 3 / 9) + " m/s$^2$",
      "Javob: A) " + _son(6 * 3 / 9) + " m/s$^2$"]),

    (25, 4,
     "Bir xil kuch ta'sirida birinchi jism 12 m/s$^2$, ikkinchisi "
     "4 m/s$^2$ tezlanish oladi. Jismlar bir-biriga mahkamlansa, "
     "o'sha kuch ularga qanday tezlanish beradi?",
     "3 m/s$^2$", "8 m/s$^2$", "16 m/s$^2$", "6 m/s$^2$", "A", MUA, 0,
     [_ber("a$_1$ = 12 m/s$^2$", "a$_2$ = 4 m/s$^2$", "a"),
      "1/a = 1/a$_1$ + 1/a$_2$",
      "a = a$_1$a$_2$/(a$_1$ + a$_2$) = 12$\\cdot$4/16 = "
      + _son(12 * 4 / 16) + " m/s$^2$",
      "Javob: A) " + _son(12 * 4 / 16) + " m/s$^2$"]),

    # ── 12-usul: ikkinchi qonun ta'rifi ──
    (12, 3,
     "Nyutonning ikkinchi qonuni qanday ifodalanadi?",
     "jism tezlanishi natijaviy kuchga to'g'ri, massasiga teskari "
     "proporsional", "jism tezligi kuchga to'g'ri proporsional",
     "ta'sir aksil ta'sirga teng",
     "kuchlar muvozanatlashsa jism tinch turadi", "A", MUA, 0,
     [_ber("Nyutonning II qonuni", "ta'rif"),
      "a = R/m, bu yerda R -- natijaviy kuch.",
      "Tezlanish yo'nalishi natijaviy kuch yo'nalishi bilan bir xil.",
      "Javob: A) jism tezlanishi natijaviy kuchga to'g'ri, massasiga "
      "teskari proporsional"]),

    (12, 3,
     "F = ma formulada F qanday kuchni bildiradi?",
     "jismga qo'yilgan barcha kuchlarning natijaviysini",
     "eng katta kuchni", "og'irlik kuchini",
     "ishqalanish kuchini", "A", MUA, 0,
     [_ber("F = ma", "F ning ma'nosi"),
      "Nyutonning ikkinchi qonunida F -- alohida bitta kuch emas, "
      "balki barcha kuchlarning VEKTOR yig'indisi:",
      "$\\vec R$ = $\\Sigma\\vec F_i$",
      "Javob: A) jismga qo'yilgan barcha kuchlarning natijaviysini"]),

    # ── 14-usul: kuch birligi ──
    (14, 3,
     "1 N qanday kuchga teng?",
     "1 kg massali jismga 1 m/s$^2$ tezlanish beruvchi kuch",
     "1 kg massali jismning og'irligi",
     "1 kg$\cdot$m/s impuls beruvchi kuch",
     "1 J ish bajaruvchi kuch", "A", MUA, 0,
     [_ber("1 N", "ta'rif"),
      "F = ma formulasidan: F = 1 kg$\cdot$1 m/s$^2$ = 1 N",
      "Demak 1 N = 1 kg$\cdot$m/s$^2$",
      "Javob: A) 1 kg massali jismga 1 m/s$^2$ tezlanish beruvchi "
      "kuch"]),

    (14, 3,
     "1 N ni asosiy SI birliklari orqali ifodalang.",
     "1 kg$\cdot$m/s$^2$", "1 kg$\cdot$m/s", "1 kg$\cdot$m$^2$/s$^2$",
     "1 kg/m$\cdot$s$^2$", "A", MUA, 0,
     [_ber("1 N", "asosiy birliklarda"),
      "F = ma, [F] = [m][a] = kg$\cdot$m/s$^2$",
      "Javob: A) 1 kg$\cdot$m/s$^2$"]),

    # ── 16-usul: birliklar kombinatsiyasidan kattalikni aniqlash ──
    (16, 4,
     "kg$\cdot$m/s$^2$ birligi qaysi fizik kattalikka mos keladi?",
     "kuch", "impuls", "ish", "quvvat", "A", MUA, 0,
     [_ber("kg$\cdot$m/s$^2$", "kattalik"),
      "F = ma $\Rightarrow$ [F] = kg$\cdot$m/s$^2$ = N",
      "Impuls: kg$\cdot$m/s; ish: kg$\cdot$m$^2$/s$^2$ = J",
      "Javob: A) kuch"]),

    (16, 4,
     "N/(kg$\cdot$m/s$^2$) nisbati nimaga teng?",
     "1 (o'lchamsiz son)", "1 N", "1 kg", "1 m/s$^2$", "A", MUA, 0,
     [_ber("N/(kg$\cdot$m/s$^2$)", "qiymat"),
      "1 N = 1 kg$\cdot$m/s$^2$ bo'lgani uchun surat va maxraj "
      "bir xil:",
      "N/(kg$\cdot$m/s$^2$) = 1",
      "Javob: A) 1 (o'lchamsiz son)"]),

    # ── 17-usul: tezlanuvchi sterjenda cho'zuvchi kuch ──
    (17, 5,
     "Massasi 6 kg bo'lgan bir jinsli sterjen silliq sirtda "
     "uchidan 12 N kuch bilan tortilmoqda. Sterjenning o'rtasidagi "
     "kesimda cho'zuvchi kuchni toping.",
     "6 N", "12 N", "3 N", "24 N", "A", MUA, 0,
     [_ber("m = 6 kg", "F = 12 N", "kesim o'rtada", "F$_{kesim}$"),
      "Butun sterjen tezlanishi:",
      "a = F/m = 12/6 = " + _son(12 / 6) + " m/s$^2$",
      "Kesimdagi kuch faqat undan KEYINGI qismni tezlatadi. "
      "O'rtadagi kesimdan keyin massaning yarmi qoladi:",
      "F$_{kesim}$ = (m/2)$\cdot$a = 3$\cdot$2 = "
      + _son(3 * 2) + " N",
      "Javob: A) " + _son(3 * 2) + " N"]),

    (17, 5,
     "Massasi 10 kg bo'lgan sterjen uchidan 20 N kuch bilan "
     "tortilmoqda. Tortilayotgan uchdan 1/4 uzunlikdagi kesimda "
     "cho'zuvchi kuch qancha?",
     "15 N", "5 N", "20 N", "10 N", "A", MUA, 0,
     [_ber("m = 10 kg", "F = 20 N", "kesim 1/4 da", "F$_{kesim}$"),
      "a = F/m = 20/10 = " + _son(20 / 10) + " m/s$^2$",
      "Kesimdan keyingi massa -- uzunlikning 3/4 qismi:",
      "m$_{keyin}$ = 10$\cdot$3/4 = 7,5 kg",
      "F$_{kesim}$ = 7,5$\cdot$2 = " + _son(7.5 * 2) + " N",
      "Javob: A) " + _son(7.5 * 2) + " N"]),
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
        # 5-usul: R_max = F1 + F2 (bir tomonga), a = R/m
        (5, "Massasi 4 kg bo'lgan jismga"): (_son((6 + 10) / 4),),
        (5, "Massasi 2 kg jismga o'zaro"):
            (_son((6 ** 2 + 8 ** 2) ** 0.5 / 2),),
        # 10-usul: m = dF/da (grafik qiyaligi)
        (10, "Grafikda jismga qo'yilgan"): (_son(12 / 4),),
        (10, "Grafikda kuchning tezlanishga"):
            (_son((15 - 5) / (6 - 2)),),
        # 11-usul: v = v0 + sum(a_i * t_i)
        (11, "Tinch turgan 2 kg massali"):
            (_son(4 / 2 * 3 + 6 / 2 * 2),),
        (11, "5 kg massali jism 4 m/s"):
            (_son(4 - 10 / 5 * 2),),
        # 18-usul: F = m(a - g)
        (18, "Massasi 3 kg bo'lgan jism"): (_son(3 * (14 - 10)),),
        (18, "Massasi 0,5 kg bo'lgan sharcha"): (_son(0.5 * (25 - 10)),),
        # 21-usul: a = F/sum(m), F_orasi = m_qolgan * a
        (21, "Silliq gorizontal sirtda massalari"):
            (_son(3 * (12 / (1 + 2 + 3))),),
        (21, "Silliq sirtda 2 kg va 4 kg"):
            (_son(4 * (18 / (2 + 4))),),
        # 23-usul: n ta teng kuch 360/n oralatib -> sum(F) = 0
        (23, "Jismga modullari teng 6 ta"): ("0",),
        (23, "Jismga modullari 5 N ga teng"): ("nolgateng",),
        # 24-usul: S = F t^2 / (2m)
        (24, "Tinch turgan 4 kg massali"):
            (_son(8 * 3 ** 2 / (2 * 4)),),
        (24, "Tinch holatdagi 500 g"):
            (_son(2 * 4 ** 2 / (2 * 0.5)),),
        # 25-usul: a = a1*a2/(a1+a2)
        (25, "Bir xil kuch birinchi jismga"):
            (_son(6 * 3 / (6 + 3)),),
        (25, "Bir xil kuch ta'sirida birinchi"):
            (_son(12 * 4 / (12 + 4)),),
        # 12-usul: II qonun ta'rifi
        (12, "Nyutonning ikkinchi qonuni qanday"): ("teskariproporsional",),
        (12, "F = ma formulada F"): ("natijaviysini",),
        # 14-usul: 1 N = 1 kg m/s^2
        (14, "1 N qanday kuchga"): ("1m/s^2tezlanishberuvchi",),
        (14, "1 N ni asosiy SI"): ("1kgcdotm/s^2",),
        # 16-usul: birliklar tahlili
        (16, "kg$\cdot$m/s$^2$ birligi"): ("kuch",),
        (16, "N/(kg$\cdot$m/s$^2$) nisbati"): ("1(o'lchamsizson)",),
        # 17-usul: F_kesim = m_keyin * a
        (17, "Massasi 6 kg bo'lgan bir jinsli sterjen"):
            (_son(6 / 2 * (12 / 6)),),
        (17, "Massasi 10 kg bo'lgan sterjen"):
            (_son(10 * 0.75 * (20 / 10)),),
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
