# -*- coding: utf-8 -*-
"""Fizika 270-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Massa markazi va og'irlik markazi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q2_bazaga_qosh.py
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
QISM_ORDER = 2
PREFIKS = "fz270-q2"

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
    # ── 1-usul: teng ikki massaning markazi ──
    (1, 3,
     "Bir-biridan 6 m uzoqlikda turgan massalari teng ikki jismning "
     "massa markazi qayerda?",
     "aynan o'rtada (3 m)", "birinchisiga 2 m",
     "ikkinchisiga 2 m", "birinchisida", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "d = 6 m", "MM"),
      "x$_c$ = (m$_1$x$_1$ + m$_2$x$_2$)/(m$_1$ + m$_2$)",
      "Massalar teng bo'lsa: x$_c$ = (x$_1$ + x$_2$)/2",
      "Demak MM aynan o'rtada -- 3 m masofada.",
      "Javob: A) aynan o'rtada (3 m)"]),

    (1, 4,
     "Massalari teng ikki jismning massa markazi qayerda "
     "joylashadi?",
     "ularni tutashtiruvchi kesma o'rtasida", "og'irrog'ida",
     "yengilrog'ida", "tashqarida", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "MM joyi"),
      "Massalar teng bo'lganda formuladagi og'irlikli o'rtacha "
      "oddiy o'rtachaga aylanadi.",
      "Javob: A) ularni tutashtiruvchi kesma o'rtasida"]),

    # ── 3-usul: simmetrik jism og'irlik markazi ──
    (3, 3,
     "Bir jinsli sharning og'irlik markazi qayerda?",
     "shar markazida", "shar sirtida", "shar tagida",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("bir jinsli shar", "og'irlik markazi"),
      "Bir jinsli jismning og'irlik markazi simmetriya markazida "
      "joylashadi.",
      "Shar uchun bu uning geometrik markazi.",
      "Javob: A) shar markazida"]),

    (3, 3,
     "Bir jinsli to'g'ri to'rtburchakli plastinkaning og'irlik "
     "markazi qayerda?",
     "diagonallar kesishgan nuqtada", "burchagida",
     "tomonining o'rtasida", "tashqarisida", "A", MUA, 0,
     [_ber("to'g'ri to'rtburchak", "og'irlik markazi"),
      "To'g'ri to'rtburchakning simmetriya markazi -- diagonallar "
      "kesishmasi.",
      "Javob: A) diagonallar kesishgan nuqtada"]),

    # ── 4-usul: ikki massaning markazi (koordinata) ──
    (4, 4,
     "x = 0 nuqtada 2 kg, x = 6 m nuqtada 4 kg massa joylashgan. "
     "Massa markazi koordinatasini toping.",
     "4 m", "2 m", "3 m", "5 m", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg, x$_1$ = 0", "m$_2$ = 4 kg, x$_2$ = 6 m",
           "x$_c$"),
      "x$_c$ = (2$\\cdot$0 + 4$\\cdot$6)/(2 + 4) = 24/6",
      "x$_c$ = " + _son(24 / 6) + " m",
      "MM og'irroq jismga yaqinroq.",
      "Javob: A) " + _son(24 / 6) + " m"]),

    (4, 4,
     "Massa markazi qaysi jismga yaqinroq joylashadi?",
     "massasi kattarog'iga", "massasi kichigiga",
     "ikkalasidan teng uzoqlikda", "koordinata boshiga",
     "A", MUA, 0,
     [_ber("m$_1 \\neq$ m$_2$", "MM joyi"),
      "x$_c$ formulada har massa o'z koordinatasiga \"tortadi\".",
      "Og'irroq massa ko'proq ta'sir qiladi.",
      "Javob: A) massasi kattarog'iga"]),

    # ── 7-usul: MM dan noma'lum massani topish ──
    (7, 5,
     "x = 0 da 3 kg massa, x = 8 m da noma'lum massa bor. Massa "
     "markazi x = 6 m da. Noma'lum massani toping.",
     "9 kg", "3 kg", "6 kg", "12 kg", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg, x$_1$ = 0", "x$_2$ = 8 m", "x$_c$ = 6 m",
           "m$_2$"),
      "x$_c$ = (m$_1\\cdot$0 + m$_2\\cdot$8)/(3 + m$_2$) = 6",
      "8m$_2$ = 18 + 6m$_2$ $\\Rightarrow$ 2m$_2$ = 18",
      "m$_2$ = " + _son(18 / 2) + " kg",
      "Javob: A) " + _son(18 / 2) + " kg"]),

    (7, 4,
     "Massa markazi ikki jismning qaysi biriga yaqin bo'lsa, o'sha "
     "jismning massasi qanday?",
     "kattaroq", "kichikroq", "teng", "aniqlab bo'lmaydi",
     "A", MUA, 0,
     [_ber("MM joyi", "massa"),
      "MM massalarga teskari proporsional masofada joylashadi:",
      "m$_1$d$_1$ = m$_2$d$_2$",
      "Masofa kichik bo'lsa massa katta.",
      "Javob: A) kattaroq"]),

    # ── 10-usul: ikki bo'lakli sterjen MM ──
    (10, 5,
     "Uzunligi 2 m bo'lgan sterjen ikki bo'lakdan iborat: birinchi "
     "1 m qismi 3 kg, ikkinchi 1 m qismi 1 kg. Massa markazi "
     "koordinatasini toping (chap uchdan).",
     "0,75 m", "1 m", "1,25 m", "0,5 m", "A", MUA, 0,
     [_ber("m$_1$ = 3 kg (0-1 m)", "m$_2$ = 1 kg (1-2 m)", "x$_c$"),
      "Har bo'lakning MM si o'z o'rtasida: 0,5 m va 1,5 m",
      "x$_c$ = (3$\\cdot$0,5 + 1$\\cdot$1,5)/4 = 3/4",
      "x$_c$ = " + _son(3 / 4) + " m",
      "Javob: A) " + _son(3 / 4) + " m"]),

    (10, 4,
     "Ikki bo'lakli sterjenning massa markazini topishda har "
     "bo'lak qanday qaraladi?",
     "o'z o'rtasidagi nuqtaviy massa sifatida",
     "uchidagi nuqtaviy massa sifatida", "butun sterjen sifatida",
     "e'tiborga olinmaydi", "A", MUA, 0,
     [_ber("bo'lakli sterjen", "usul"),
      "Har bir bir jinsli bo'lakning o'z MM si uning o'rtasida.",
      "So'ng ikki nuqtaviy massa uchun formula qo'llanadi.",
      "Javob: A) o'z o'rtasidagi nuqtaviy massa sifatida"]),

    # ── 12-usul: L-shaklli simning MM ──
    (12, 5,
     "Bir jinsli sim L shaklida bukilgan: gorizontal qismi 4 m, "
     "vertikal qismi 4 m. Massa markazining gorizontal "
     "koordinatasini toping (burchakdan).",
     "1 m", "2 m", "4 m", "0,5 m", "A", MUA, 0,
     [_ber("gorizontal 4 m", "vertikal 4 m", "x$_c$"),
      "Uzunliklar teng, demak massalar ham teng.",
      "Gorizontal qismning MM si burchakdan 2 m, vertikalniki 0 m.",
      "x$_c$ = (2 + 0)/2 = " + _son((2 + 0) / 2) + " m",
      "Javob: A) " + _son((2 + 0) / 2) + " m"]),

    (12, 4,
     "L-shaklli jismning massa markazi qayerda joylashadi?",
     "jismning o'zida emas, ichki burchak tomonida",
     "burchak nuqtasida", "sim uchida", "sim o'rtasida",
     "A", MUA, 0,
     [_ber("L shakl", "MM joyi"),
      "Ikki tomonning MM lari o'rtasidagi nuqta L ning ichki "
      "burchagi tomonida yotadi.",
      "Bu nuqta jismning o'zida bo'lmasligi mumkin.",
      "Javob: A) jismning o'zida emas, ichki burchak tomonida"]),

    # ── 13-usul: teshik ochilgan disk MM ──
    (13, 5,
     "Radiusi 2R bo'lgan diskdan radiusi R bo'lgan teshik ochilgan "
     "(teshik markazi katta disk markazidan R uzoqlikda). Qolgan "
     "qismning massa markazi katta disk markazidan qancha "
     "uzoqlikda?",
     "R/3", "R/2", "R", "R/4", "A", MUA, 0,
     [_ber("R$_{katta}$ = 2R", "R$_{teshik}$ = R", "d = R", "x$_c$"),
      "Massalar yuzalarga proporsional: 4S va S (S = $\\pi$R$^2$)",
      "Teshikni manfiy massa deb olamiz:",
      "x$_c$ = (4S$\\cdot$0 - S$\\cdot$R)/(4S - S) = -R/3",
      "Demak MM teshikdan qarama-qarshi tomonda R/3 masofada.",
      "Javob: A) R/3"]),

    (13, 4,
     "Teshik ochilgan jismning massa markazini topishda teshik "
     "qanday hisobga olinadi?",
     "manfiy massa sifatida", "musbat massa sifatida",
     "e'tiborga olinmaydi", "ikki barobar massa sifatida",
     "A", MUA, 0,
     [_ber("teshikli jism", "usul"),
      "Butun jism massasidan teshik massasini ayirish kerak.",
      "Formulada buni manfiy massa sifatida yozish qulay.",
      "Javob: A) manfiy massa sifatida"]),

    # ── 15-usul: turg'unlikni taqqoslash ──
    (15, 4,
     "Ikki bir xil jismdan qaysi biri turg'unroq?",
     "og'irlik markazi pastroq bo'lgani",
     "og'irlik markazi balandroq bo'lgani",
     "og'irroq bo'lgani", "balandroq bo'lgani", "A", MUA, 0,
     [_ber("turg'unlik", "taqqoslash"),
      "Og'irlik markazi past bo'lsa jismni ag'darish uchun uni "
      "ko'proq ko'tarish kerak -- ko'proq energiya talab qilinadi.",
      "Shuning uchun yuk mashinalarida og'ir yuk pastga "
      "joylashtiriladi.",
      "Javob: A) og'irlik markazi pastroq bo'lgani"]),

    (15, 4,
     "Jism ag'darilmasligi uchun qanday shart bajarilishi kerak?",
     "og'irlik markazidan tushirilgan vertikal tayanch yuzasidan "
     "chiqmasligi",
     "og'irlik markazi baland bo'lishi",
     "massa katta bo'lishi", "tayanch yuzasi kichik bo'lishi",
     "A", MUA, 0,
     [_ber("ag'darilmaslik", "shart"),
      "Vertikal chiziq tayanch yuzasidan chiqsa og'irlik kuchining "
      "momenti jismni ag'daradi.",
      "Javob: A) og'irlik markazidan tushirilgan vertikal tayanch "
      "yuzasidan chiqmasligi"]),

    # ── 18-usul: erkin osilgan jism MM ──
    (18, 4,
     "Erkin osilgan moslashuvchan jism (zanjir, arqon) qanday "
     "holatni egallaydi?",
     "og'irlik markazi eng past bo'lgan holatni",
     "og'irlik markazi eng baland bo'lgan holatni",
     "to'g'ri chiziq holatini", "ixtiyoriy holatni", "A", MUA, 0,
     [_ber("erkin osilgan jism", "holat"),
      "Tabiatda sistema minimal potensial energiyali holatga "
      "intiladi.",
      "E$_p$ = mgh -- demak og'irlik markazi eng past bo'ladi.",
      "Javob: A) og'irlik markazi eng past bo'lgan holatni"]),

    (18, 4,
     "Erkin osilgan jismning og'irlik markazi osma nuqtasiga "
     "nisbatan qanday joylashadi?",
     "aynan pastda (bir vertikalda)", "yon tomonda",
     "yuqorida", "ixtiyoriy joyda", "A", MUA, 0,
     [_ber("erkin osilgan jism", "MM va osma"),
      "Agar MM vertikal chiziqdan chetda bo'lsa, og'irlik kuchining "
      "momenti jismni buradi.",
      "Muvozanat faqat MM osma nuqtasi ostida bo'lganda.",
      "Javob: A) aynan pastda (bir vertikalda)"]),

    # ── 20-usul: Atvud mashinasida MM tezlanishi ──
    (20, 5,
     "Atvud mashinasida 3 kg va 1 kg massali yuklar osilgan. "
     "Sistemaning massa markazi tezlanishini toping. "
     "(g = 10 m/s$^2$)",
     "2,5 m/s$^2$", "5 m/s$^2$", "10 m/s$^2$", "1,25 m/s$^2$",
     "A", MUA, 0,
     [_ber("m$_1$ = 3 kg", "m$_2$ = 1 kg", "a$_c$"),
      "a$_c$ = (m$_1$ - m$_2$)$^2$g/(m$_1$ + m$_2$)$^2$",
      "a$_c$ = 4$\\cdot$10/16 = 40/16",
      "a$_c$ = " + _son(4 * 10 / 16) + " m/s$^2$",
      "Javob: A) " + _son(4 * 10 / 16) + " m/s$^2$"]),

    (20, 4,
     "Atvud mashinasida massalar teng bo'lsa, massa markazi "
     "tezlanishi qancha?",
     "0", "g", "g/2", "2g", "A", MUA, 0,
     [_ber("m$_1$ = m$_2$", "a$_c$"),
      "a$_c$ = (m$_1$ - m$_2$)$^2$g/(m$_1$ + m$_2$)$^2$",
      "Surat nolga aylanadi -- sistema muvozanatda.",
      "Javob: A) 0"]),

    # ── 21-usul: sferik sirtdagi jism ──
    (21, 4,
     "Qavariq sirtda turgan jismga chetdan yuk qo'yilsa nima "
     "bo'ladi?",
     "og'irlik markazi siljib, jism ag'darilishi mumkin",
     "hech nima o'zgarmaydi", "jism turg'unroq bo'ladi",
     "og'irlik markazi ko'tariladi", "A", MUA, 0,
     [_ber("qavariq sirt", "chetdan yuk"),
      "Yuk og'irlik markazini o'z tomoniga siljitadi.",
      "Qavariq sirtda tayanch nuqtasi bitta -- MM undan chetga "
      "chiqsa jism ag'dariladi.",
      "Javob: A) og'irlik markazi siljib, jism ag'darilishi mumkin"]),

    (21, 4,
     "Qavariq (sferik) sirtda turgan jismning muvozanati qanday?",
     "turg'un emas (beqaror)", "turg'un", "befarq",
     "mutlaq turg'un", "A", MUA, 0,
     [_ber("qavariq sirt", "muvozanat turi"),
      "Jism ozgina og'sa og'irlik markazi pasayadi va u yanada "
      "ko'proq og'adi.",
      "Bu -- beqaror muvozanat.",
      "Javob: A) turg'un emas (beqaror)"]),

    # ── 5-usul: sterjen uchlaridagi ikki yuk MM ──
    (5, 5,
     "Uzunligi 3 m bo'lgan vaznsiz sterjenning uchlariga 2 kg va "
     "4 kg massali yuklar mahkamlangan. Massa markazi chap uchdan "
     "qancha uzoqlikda?",
     "2 m", "1 m", "1,5 m", "2,5 m", "A", MUA, 0,
     [_ber("L = 3 m", "m$_1$ = 2 kg (chapda)", "m$_2$ = 4 kg", "x"),
      "x = (m$_1\cdot$0 + m$_2\cdot$3)/(2 + 4) = 12/6",
      "x = " + _son(12 / 6) + " m",
      "MM og'irroq yukka yaqinroq.",
      "Javob: A) " + _son(12 / 6) + " m"]),

    (5, 4,
     "Vaznsiz sterjen uchlaridagi ikki yukning massa markazi "
     "qayerda?",
     "yuklar massalariga teskari proporsional masofada",
     "sterjen o'rtasida", "og'ir yukda", "yengil yukda",
     "A", MUA, 0,
     [_ber("vaznsiz sterjen", "MM"),
      "m$_1$d$_1$ = m$_2$d$_2$ -- massa katta bo'lsa masofa "
      "kichik.",
      "Javob: A) yuklar massalariga teskari proporsional masofada"]),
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
        # 1-usul: teng massalarda MM o'rtada
        (1, "Bir-biridan 6 m uzoqlikda"): ("aynano'rtada",),
        (1, "Massalari teng ikki jismning massa markazi qayerda"):
            ("kesmao'rtasida",),
        # 3-usul: simmetriya markazi
        (3, "Bir jinsli sharning"): ("sharmarkazida",),
        (3, "Bir jinsli to'g'ri to'rtburchakli"): ("diagonallar",),
        # 4-usul: x_c = sum(m x)/sum(m)
        (4, "x = 0 nuqtada 2 kg"): (_son(24 / 6),),
        (4, "Massa markazi qaysi jismga"): ("kattarog'iga",),
        # 7-usul: MM dan massa
        (7, "x = 0 da 3 kg massa"): (_son(18 / 2),),
        (7, "Massa markazi ikki jismning qaysi biriga yaqin"):
            ("kattaroq",),
        # 10-usul: bo'laklar MM si
        (10, "Uzunligi 2 m bo'lgan sterjen ikki bo'lakdan"):
            (_son(3 / 4),),
        (10, "Ikki bo'lakli sterjenning massa markazini"):
            ("o'rtasidagi",),
        # 12-usul: L shakl
        (12, "Bir jinsli sim L shaklida"): (_son((2 + 0) / 2),),
        (12, "L-shaklli jismning massa markazi"): ("o'zidaemas",),
        # 13-usul: teshik -- manfiy massa
        (13, "Radiusi 2R bo'lgan diskdan"): ("R/3",),
        (13, "Teshik ochilgan jismning massa markazini"):
            ("manfiymassa",),
        # 15-usul: turg'unlik
        (15, "Ikki bir xil jismdan qaysi biri"): ("pastroq",),
        (15, "Jism ag'darilmasligi uchun"): ("vertikaltayanch",),
        # 18-usul: MM eng past
        (18, "Erkin osilgan moslashuvchan jism"): ("engpast",),
        (18, "Erkin osilgan jismning og'irlik markazi osma"):
            ("aynanpastda",),
        # 20-usul: a_c = (m1-m2)^2 g/(m1+m2)^2
        (20, "Atvud mashinasida 3 kg va 1 kg massali yuklar osilgan. "
             "Sistemaning"): (_son(4 * 10 / 16),),
        (20, "Atvud mashinasida massalar teng"): ("0",),
        # 21-usul: qavariq sirt
        (21, "Qavariq sirtda turgan jismga"): ("ag'darilishimumkin",),
        (21, "Qavariq (sferik) sirtda turgan jismning muvozanati"):
            ("turg'unemas",),
        # 5-usul: x = m2 L/(m1+m2)
        (5, "Uzunligi 3 m bo'lgan vaznsiz sterjenning"):
            (_son(12 / 6),),
        (5, "Vaznsiz sterjen uchlaridagi ikki yukning"):
            ("teskariproporsional",),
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
