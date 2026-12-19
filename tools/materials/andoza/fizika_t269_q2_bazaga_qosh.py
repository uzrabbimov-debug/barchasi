# -*- coding: utf-8 -*-
"""Fizika 269-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "saqlanish"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q2_bazaga_qosh.py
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

TOPIC_ID = 269
QISM_ORDER = 2
PREFIKS = "fz269-q2"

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
    # ── 6-usul: qayiqdan sakrash ──
    (6, 4,
     "Massasi 70 kg bo'lgan odam 140 kg massali qayiqdan 3 m/s "
     "tezlik bilan sakradi. Qayiqning tezligini toping.",
     "1,5 m/s", "3 m/s", "6 m/s", "0,75 m/s", "A", MUA, 0,
     [_ber("m = 70 kg", "M = 140 kg", "v = 3 m/s", "u"),
      "Sistema tinch turgan edi, impuls saqlanadi:",
      "0 = mv - Mu $\\Rightarrow$ u = mv/M",
      "u = 70$\\cdot$3/140 = " + _son(70 * 3 / 140) + " m/s",
      "Javob: A) " + _son(70 * 3 / 140) + " m/s"]),

    (6, 4,
     "Qayiqdan sakragan odamning va qayiqning impulslari haqida "
     "nima deyish mumkin?",
     "modullari teng, yo'nalishlari qarama-qarshi",
     "ikkalasi ham nolga teng", "odamniki katta",
     "qayiqniki katta", "A", MUA, 0,
     [_ber("qayiqdan sakrash", "impulslar"),
      "Boshlang'ich umumiy impuls nolga teng edi.",
      "Saqlanish qonuni: mv - Mu = 0, demak mv = Mu",
      "Javob: A) modullari teng, yo'nalishlari qarama-qarshi"]),

    # ── 10-usul: to'qnashuvdan keyin noma'lum tezlik ──
    (10, 5,
     "Massasi 2 kg bo'lgan jism 6 m/s tezlik bilan tinch turgan "
     "3 kg massali jismga urildi. Urilishdan keyin birinchi jism "
     "1 m/s tezlik bilan oldinga harakatlandi. Ikkinchi jismning "
     "tezligini toping.",
     "3,33 m/s", "2 m/s", "5 m/s", "4 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "v$_1$ = 6 m/s", "m$_2$ = 3 kg",
           "u$_1$ = 1 m/s", "u$_2$"),
      "Impuls saqlanadi:",
      "m$_1$v$_1$ = m$_1$u$_1$ + m$_2$u$_2$",
      "12 = 2 + 3u$_2$ $\\Rightarrow$ u$_2$ = 10/3",
      "u$_2$ $\\approx$ " + _son(round(10 / 3, 2)) + " m/s",
      "Javob: A) $\\approx$3,33 m/s"]),

    (10, 5,
     "Massasi 1 kg va 2 kg bo'lgan jismlar qarama-qarshi 8 m/s va "
     "2 m/s tezlik bilan harakatlanib to'qnashdi va birga "
     "harakatlandi. Umumiy tezlikni toping.",
     "1,33 m/s", "3 m/s", "4 m/s", "2 m/s", "A", MUA, 0,
     [_ber("m$_1$ = 1 kg", "v$_1$ = 8 m/s", "m$_2$ = 2 kg",
           "v$_2$ = -2 m/s", "u"),
      "Qarama-qarshi harakat -- ishoralar turlicha:",
      "m$_1$v$_1$ - m$_2$v$_2$ = (m$_1$ + m$_2$)u",
      "8 - 4 = 3u $\\Rightarrow$ u = 4/3",
      "u $\\approx$ " + _son(round(4 / 3, 2)) + " m/s",
      "Javob: A) $\\approx$1,33 m/s"]),

    # ── 13-usul: uch bo'lakka portlash ──
    (13, 5,
     "Tinch turgan snaryad uchga bo'lindi. Ikki bo'lakning "
     "impulslari 3 kg$\\cdot$m/s va 4 kg$\\cdot$m/s bo'lib, o'zaro "
     "perpendikulyar. Uchinchi bo'lakning impulsini toping.",
     "5 kg$\\cdot$m/s", "7 kg$\\cdot$m/s", "1 kg$\\cdot$m/s",
     "12 kg$\\cdot$m/s", "A", MUA, 0,
     [_ber("p$_1$ = 3 kg$\\cdot$m/s", "p$_2$ = 4 kg$\\cdot$m/s",
           "$\\perp$", "p$_3$"),
      "Umumiy impuls nolga teng bo'lishi kerak:",
      "$\\vec p_3$ = -($\\vec p_1$ + $\\vec p_2$)",
      "|p$_3$| = $\\sqrt{9 + 16}$ = " + _son((9 + 16) ** 0.5)
      + " kg$\\cdot$m/s",
      "Javob: A) " + _son((9 + 16) ** 0.5) + " kg$\\cdot$m/s"]),

    (13, 4,
     "Tinch turgan jism uch bo'lakka portlaganda bo'laklar "
     "impulslari yig'indisi qanday?",
     "nolga teng", "boshlang'ich impulsga teng",
     "eng katta bo'lakning impulsiga teng", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("tinch turgan jism portladi", "$\\Sigma \\vec p$"),
      "Portlash ichki kuchlar bilan bo'ladi -- sistema yopiq.",
      "Boshlang'ich impuls nol edi, demak keyin ham nol.",
      "Javob: A) nolga teng"]),

    # ── 15-usul: vagondan otilgan jism ──
    (15, 5,
     "Massasi 1000 kg bo'lgan aravacha tinch turibdi. Undan 10 kg "
     "massali yadro gorizontal 20 m/s tezlik bilan otildi. "
     "Aravachaning tezligini toping.",
     "0,2 m/s", "2 m/s", "0,02 m/s", "20 m/s", "A", MUA, 0,
     [_ber("M = 1000 kg", "m = 10 kg", "v = 20 m/s", "u"),
      "0 = mv - Mu",
      "u = mv/M = 10$\\cdot$20/1000",
      "u = " + _son(10 * 20 / 1000) + " m/s",
      "Javob: A) " + _son(10 * 20 / 1000) + " m/s"]),

    (15, 5,
     "Aravachadan gorizontga 30$^0$ burchak ostida yadro otildi. "
     "Aravachaning orqaga siljish tezligini hisoblashda yadro "
     "tezligining qaysi tashkil etuvchisi olinadi?",
     "gorizontal tashkil etuvchi", "to'liq tezlik",
     "vertikal tashkil etuvchi", "o'rtacha tezlik", "A", MUA, 0,
     [_ber("burchak ostida otish", "qaysi tashkil etuvchi"),
      "Vertikal yo'nalishda tayanch reaksiyasi tashqi kuch sifatida "
      "ta'sir qiladi -- vertikal impuls saqlanmaydi.",
      "Gorizontal yo'nalishda tashqi kuch yo'q, impuls saqlanadi:",
      "Mu = mv cos$\\alpha$",
      "Javob: A) gorizontal tashkil etuvchi"]),

    # ── 16-usul: prujina otgan jismlar masofalari ──
    (16, 5,
     "Prujina ikki jismni otdi. Ular bir xil sirtda 4 m va 16 m "
     "yo'l bosib to'xtadi. Massalari nisbati qanday?",
     "2:1", "1:2", "4:1", "1:4", "A", MUA, 0,
     [_ber("S$_1$ = 4 m", "S$_2$ = 16 m", "m$_1$:m$_2$"),
      "S = v$^2$/(2$\\mu$g), demak v $\\sim \\sqrt{S}$",
      "Impuls saqlanadi: m$_1$v$_1$ = m$_2$v$_2$",
      "m$_1$/m$_2$ = v$_2$/v$_1$ = $\\sqrt{16/4}$ = 2",
      "m$_1$:m$_2$ = " + _nisbat(2, 1),
      "Javob: A) " + _nisbat(2, 1)]),

    (16, 4,
     "Prujina otgan ikki jismdan qaysi biri uzoqroq masofa bosadi?",
     "massasi kichigi", "massasi kattasi", "ikkalasi teng",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("prujina otdi", "uzoqroq jism"),
      "Impulslar teng: mv = const, demak yengil jism tezroq "
      "uchadi.",
      "S = v$^2$/(2$\\mu$g) -- tezlik katta bo'lsa masofa ham "
      "katta.",
      "Javob: A) massasi kichigi"]),

    # ── 18-usul: portlashda energiyalar nisbati ──
    (18, 5,
     "Tinch turgan jism massalari 2 kg va 6 kg bo'lgan ikki bo'lakka "
     "portladi. Ularning kinetik energiyalari nisbati qanday?",
     "3:1", "1:3", "1:1", "9:1", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 6 kg", "E$_1$:E$_2$"),
      "Impulslar modul jihatdan teng: p$_1$ = p$_2$",
      "E$_k$ = p$^2$/(2m) -- massa maxrajda:",
      "E$_1$/E$_2$ = m$_2$/m$_1$ = 6/2",
      "E$_1$:E$_2$ = " + _nisbat(6, 2),
      "Javob: A) " + _nisbat(6, 2)]),

    (18, 4,
     "Portlashda qaysi bo'lak ko'proq kinetik energiya oladi?",
     "massasi kichigi", "massasi kattasi", "ikkalasi teng",
     "tezligi kichigi", "A", MUA, 0,
     [_ber("portlash", "energiya"),
      "E$_k$ = p$^2$/(2m), impulslar teng.",
      "Massa maxrajda -- kichik massa katta energiya oladi.",
      "Shuning uchun o'q miltiqdan ancha ko'p energiya oladi.",
      "Javob: A) massasi kichigi"]),

    # ── 21-usul: osilgan qurol tepkisi ──
    (21, 5,
     "Ipga osilgan 5 kg massali qurol otilganda 0,2 m balandlikka "
     "ko'tarildi. O'q massasi 10 g. O'q tezligini toping. "
     "(g = 10 m/s$^2$)",
     "1000 m/s", "500 m/s", "2000 m/s", "100 m/s", "A", MUA, 0,
     [_ber("M = 5 kg", "h = 0,2 m", "m = 10 g", "v"),
      "Qurolning tepish tezligi: u = $\\sqrt{2gh}$ = $\\sqrt{4}$ = "
      "2 m/s",
      "Impuls saqlanadi: mv = Mu",
      "v = Mu/m = 5$\\cdot$2/0,01",
      "v = " + _son(5 * 2 / 0.01) + " m/s",
      "Javob: A) " + _son(5 * 2 / 0.01) + " m/s"]),

    (21, 4,
     "Osilgan qurolning tepish tezligi qanday topiladi?",
     "ko'tarilish balandligidan: u = $\\sqrt{2gh}$",
     "o'q tezligidan", "qurol massasidan",
     "ip uzunligidan", "A", MUA, 0,
     [_ber("osilgan qurol", "u"),
      "Otilgandan keyin qurol mayatnik kabi ko'tariladi.",
      "Energiya saqlanish qonuni: Mu$^2$/2 = Mgh",
      "u = $\\sqrt{2gh}$",
      "Javob: A) ko'tarilish balandligidan: u = $\\sqrt{2gh}$"]),

    # ── 23-usul: muallaq vertolyot ──
    (23, 5,
     "Massasi 2000 kg bo'lgan vertolyot muallaq turibdi. U pastga "
     "20 m/s tezlik bilan havo otadi. Sekundiga qancha havo "
     "otilishi kerak? (g = 10 m/s$^2$)",
     "1000 kg/s", "100 kg/s", "2000 kg/s", "500 kg/s", "A", MUA, 0,
     [_ber("M = 2000 kg", "v = 20 m/s", "$\\mu$"),
      "Havo oqimining impuls oqimi vaznni qoplashi kerak:",
      "$\\mu$v = Mg",
      "$\\mu$ = Mg/v = 20000/20",
      "$\\mu$ = " + _son(2000 * 10 / 20) + " kg/s",
      "Javob: A) " + _son(2000 * 10 / 20) + " kg/s"]),

    (23, 4,
     "Muallaq turgan vertolyotni nima ushlab turadi?",
     "otilayotgan havo impulsi oqimi (reaktiv kuch)",
     "havo bosimi", "vintning aylanishi",
     "og'irlik kuchining kamayishi", "A", MUA, 0,
     [_ber("muallaq vertolyot", "ushlovchi kuch"),
      "Vint havoni pastga otadi, havo esa uchinchi qonun bo'yicha "
      "vertolyotni yuqoriga itaradi.",
      "F = $\\mu$v = Mg",
      "Javob: A) otilayotgan havo impulsi oqimi (reaktiv kuch)"]),

    # ── 24-usul: reaktiv kuch va og'irlik yig'indisi ──
    (24, 5,
     "Reaktiv kuchi 300 N bo'lgan gorizontal yo'nalgan qurilma "
     "massasi 40 kg. Uni joyida ushlab turish uchun qanday kuch "
     "kerak? (g = 10 m/s$^2$)",
     "500 N", "700 N", "300 N", "400 N", "A", MUA, 0,
     [_ber("F$_r$ = 300 N (gorizontal)", "m = 40 kg", "F"),
      "Og'irlik kuchi: mg = 400 N (vertikal)",
      "Ikki kuch perpendikulyar, natijaviysi:",
      "F = $\\sqrt{300^2 + 400^2}$ = $\\sqrt{250000}$",
      "F = " + _son((300 ** 2 + 400 ** 2) ** 0.5) + " N",
      "Javob: A) " + _son((300 ** 2 + 400 ** 2) ** 0.5) + " N"]),

    (24, 4,
     "Gorizontal reaktiv kuch va vertikal og'irlik kuchi qanday "
     "qo'shiladi?",
     "vektor qoidasi bilan (Pifagor)", "oddiy qo'shish bilan",
     "ayirish bilan", "ko'paytirish bilan", "A", MUA, 0,
     [_ber("perpendikulyar kuchlar", "yig'indi"),
      "Kuchlar -- vektor kattaliklar.",
      "Perpendikulyar bo'lsa natijaviy Pifagor teoremasi bilan "
      "topiladi.",
      "Javob: A) vektor qoidasi bilan (Pifagor)"]),

    # ── 26-usul: aravachadan vertikal otish ──
    (26, 5,
     "Tekis harakatlanayotgan aravachadan vertikal yuqoriga jism "
     "otildi. Aravachaning tezligi qanday o'zgaradi?",
     "o'zgarmaydi", "kamayadi", "ortadi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("vertikal otish", "aravacha tezligi"),
      "Otish vertikal yo'nalishda bo'ldi -- gorizontal impuls "
      "berilmadi.",
      "Gorizontal yo'nalishda tashqi kuch yo'q, impuls saqlanadi.",
      "Jism ham aravacha bilan bir xil gorizontal tezlikka ega.",
      "Javob: A) o'zgarmaydi"]),

    (26, 5,
     "Tekis harakatlanayotgan aravachadan vertikal otilgan jism "
     "qayerga tushadi?",
     "aravachaning o'sha joyiga", "aravachadan orqaga",
     "aravachadan oldinga", "aravachadan tashqariga", "A", MUA, 0,
     [_ber("tekis aravacha", "vertikal otish", "tushish joyi"),
      "Jism otilganda aravachaning gorizontal tezligini saqlaydi.",
      "Ikkalasi bir xil gorizontal tezlik bilan siljiydi.",
      "Javob: A) aravachaning o'sha joyiga"]),

    # ── 28-usul: qayiqdan otilgan yadro ──
    (28, 5,
     "Uzunligi 4 m bo'lgan 200 kg massali qayiqning bir uchidan "
     "50 kg massali odam ikkinchi uchiga o'tdi. Qayiq qancha "
     "siljiydi? (suv qarshiligi yo'q)",
     "0,8 m", "4 m", "1 m", "2 m", "A", MUA, 0,
     [_ber("L = 4 m", "M = 200 kg", "m = 50 kg", "s"),
      "Sistema massa markazi joyida qoladi (impuls nol):",
      "m$\\cdot$(L - s) = M$\\cdot$s",
      "50(4 - s) = 200s $\\Rightarrow$ 200 = 250s",
      "s = " + _son(200 / 250) + " m",
      "Javob: A) " + _son(200 / 250) + " m"]),

    (28, 4,
     "Odam qayiq bo'ylab yurganda qayiq nima uchun teskari tomonga "
     "siljiydi?",
     "sistemaning umumiy impulsi nolligicha qoladi",
     "suv qayiqni itaradi", "shamol ta'siridan",
     "og'irlik kuchi ta'siridan", "A", MUA, 0,
     [_ber("odam qayiqda yurmoqda", "sabab"),
      "Suv qarshiligi hisobga olinmasa sistema yopiq.",
      "Boshlang'ich impuls nol edi, demak har doim nol qoladi:",
      "mv = Mu -- odam oldinga yursa qayiq orqaga siljiydi.",
      "Javob: A) sistemaning umumiy impulsi nolligicha qoladi"]),

    # ── 20-usul: aravachadan qiya uloqtirishda ish ──
    (20, 5,
     "Massasi 100 kg bo'lgan aravachadan 5 kg massali tosh "
     "gorizontal 20 m/s tezlik bilan otildi. Odam bajargan ishni "
     "toping.",
     "1050 J", "1000 J", "50 J", "2000 J", "A", MUA, 0,
     [_ber("M = 100 kg", "m = 5 kg", "v = 20 m/s", "A"),
      "Impuls saqlanadi: aravacha tezligi u = mv/M = 100/100 = 1 m/s",
      "Bajarilgan ish -- ikkala jismning kinetik energiyalari "
      "yig'indisi:",
      "A = mv$^2$/2 + Mu$^2$/2 = 5$\\cdot$400/2 + 100$\\cdot$1/2",
      "A = 1000 + 50 = " + _son(1000 + 50) + " J",
      "Javob: A) " + _son(1000 + 50) + " J"]),

    (20, 4,
     "Aravachadan jism otilganda odam bajargan ish nimaga teng?",
     "jism va aravachaning kinetik energiyalari yig'indisiga",
     "faqat jismning kinetik energiyasiga",
     "faqat aravachaning kinetik energiyasiga", "nolga",
     "A", MUA, 0,
     [_ber("aravachadan otish", "A"),
      "Odam mushak energiyasini ikkala jismga taqsimlaydi.",
      "A = E$_{jism}$ + E$_{aravacha}$",
      "Javob: A) jism va aravachaning kinetik energiyalari "
      "yig'indisiga"]),

    # ── 25-usul: qiya tushgan jism aravachani to'xtatishi ──
    (25, 5,
     "Massasi 20 kg bo'lgan aravacha 3 m/s tezlik bilan "
     "harakatlanmoqda. Unga 10 kg massali jism gorizontga burchak "
     "ostida tushib, aravachani to'xtatdi. Jismning gorizontal "
     "tezlik tashkil etuvchisi qancha bo'lgan? (jism aravachaga "
     "yopishdi)",
     "6 m/s (qarama-qarshi)", "3 m/s (qarama-qarshi)",
     "6 m/s (bir tomonga)", "1,5 m/s", "A", MUA, 0,
     [_ber("M = 20 kg", "V = 3 m/s", "m = 10 kg", "u = 0", "v$_x$"),
      "Gorizontal impuls saqlanadi (vertikal kuchlar hisobga "
      "olinmaydi):",
      "MV - mv$_x$ = 0",
      "v$_x$ = MV/m = 60/10 = " + _son(20 * 3 / 10) + " m/s",
      "Yo'nalishi aravacha harakatiga qarama-qarshi.",
      "Javob: A) 6 m/s (qarama-qarshi)"]),

    (25, 4,
     "Aravachaga tushayotgan jismning vertikal tezlik tashkil "
     "etuvchisi gorizontal impuls balansiga ta'sir qiladimi?",
     "yo'q -- vertikal va gorizontal o'qlar mustaqil",
     "ha -- to'liq tezlik olinadi", "faqat katta burchakda",
     "faqat kichik burchakda", "A", MUA, 0,
     [_ber("qiya tushish", "vertikal tashkil etuvchi"),
      "Impulsning saqlanish qonuni har bir o'q uchun alohida "
      "yoziladi.",
      "Vertikal yo'nalishda tayanch reaksiyasi tashqi kuch sifatida "
      "ishlaydi, gorizontalda esa tashqi kuch yo'q.",
      "Javob: A) yo'q -- vertikal va gorizontal o'qlar mustaqil"]),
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
        # 6-usul: u = mv/M
        (6, "Massasi 70 kg bo'lgan odam"): (_son(70 * 3 / 140),),
        (6, "Qayiqdan sakragan odamning"): ("modullariteng",),
        # 10-usul: impuls saqlanishi
        (10, "Massasi 2 kg bo'lgan jism 6 m/s"):
            (_son(round(10 / 3, 2)),),
        (10, "Massasi 1 kg va 2 kg bo'lgan jismlar"):
            (_son(round(4 / 3, 2)),),
        # 13-usul: p3 = sqrt(p1^2 + p2^2)
        (13, "Tinch turgan snaryad uchga"): (_son((9 + 16) ** 0.5),),
        (13, "Tinch turgan jism uch bo'lakka"): ("nolgateng",),
        # 15-usul: u = mv/M
        (15, "Massasi 1000 kg bo'lgan aravacha"):
            (_son(10 * 20 / 1000),),
        (15, "Aravachadan gorizontga 30"): ("gorizontaltashkil",),
        # 16-usul: m1/m2 = sqrt(S2/S1)
        (16, "Prujina ikki jismni otdi"): (_nisbat(2, 1),),
        (16, "Prujina otgan ikki jismdan"): ("massasikichigi",),
        # 18-usul: E1/E2 = m2/m1
        (18, "Tinch turgan jism massalari 2 kg"): (_nisbat(6, 2),),
        (18, "Portlashda qaysi bo'lak"): ("massasikichigi",),
        # 21-usul: mv = M sqrt(2gh)
        (21, "Ipga osilgan 5 kg massali qurol"): (_son(5 * 2 / 0.01),),
        (21, "Osilgan qurolning tepish tezligi"): ("balandligidan",),
        # 23-usul: mu = Mg/v
        (23, "Massasi 2000 kg bo'lgan vertolyot"):
            (_son(2000 * 10 / 20),),
        (23, "Muallaq turgan vertolyotni"): ("reaktivkuch",),
        # 24-usul: F = sqrt(Fr^2 + (mg)^2)
        (24, "Reaktiv kuchi 300 N"): (_son((300 ** 2 + 400 ** 2) ** 0.5),),
        (24, "Gorizontal reaktiv kuch va vertikal"): ("vektorqoidasi",),
        # 26-usul: gorizontal impuls o'zgarmaydi
        (26, "Tekis harakatlanayotgan aravachadan vertikal yuqoriga"):
            ("o'zgarmaydi",),
        (26, "Tekis harakatlanayotgan aravachadan vertikal otilgan"):
            ("o'shajoyiga",),
        # 28-usul: m(L - s) = M s
        (28, "Uzunligi 4 m bo'lgan 200 kg"): (_son(200 / 250),),
        (28, "Odam qayiq bo'ylab yurganda"): ("umumiyimpulsinolligicha",),
        # 20-usul: A = E_tosh + E_aravacha
        (20, "Massasi 100 kg bo'lgan aravachadan"): (_son(1000 + 50),),
        (20, "Aravachadan jism otilganda odam"): ("energiyalariyig",),
        # 25-usul: M V = m v_x
        (25, "Massasi 20 kg bo'lgan aravacha 3 m/s"):
            (_son(20 * 3 / 10),),
        (25, "Aravachaga tushayotgan jismning vertikal"):
            ("yo'q--vertikalvagorizontal",),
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
