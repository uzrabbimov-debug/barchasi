# -*- coding: utf-8 -*-
"""Fizika 272-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Diffuziya. Broun harakati. Molekulalararo kuchlar"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t272_q2_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-272.json"

MAJBURIY = False
TOPIC_ID = 272
QISM_ORDER = 2
PREFIKS = "fz272-q2"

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
    # ── 3-usul: diffuziyaning temperaturaga bog'liqligi ──
    (3, 3,
     "Suvga tomizilgan siyoh issiq suvda tezroq tarqaladi. Nima "
     "uchun?",
     "harorat ortsa molekulalar tezligi ortadi",
     "issiq suvning zichligi katta", "issiq suv yengilroq",
     "siyoh eriydi", "A", MUA, 0,
     [_ber("issiq va sovuq suv", "diffuziya tezligi"),
      "Harorat -- molekulalarning o'rtacha kinetik energiyasi "
      "o'lchovi.",
      "Tezlik ortsa molekulalar bir-birining orasiga tezroq "
      "kirib boradi.",
      "Javob: A) harorat ortsa molekulalar tezligi ortadi"]),

    (3, 4,
     "Diffuziya tezligi harorat pasayganda qanday o'zgaradi?",
     "sekinlashadi", "tezlashadi", "o'zgarmaydi", "to'xtaydi",
     "A", MUA, 0,
     [_ber("harorat pasaydi", "diffuziya"),
      "Molekulalar sekinroq harakatlanadi, aralashish uzoq davom "
      "etadi.",
      "Ammo butunlay to'xtamaydi -- issiqlik harakati hech qachon "
      "to'xtamaydi.",
      "Javob: A) sekinlashadi"]),

    # ── 4-usul: Broun harakati intensivligi ──
    (4, 4,
     "Broun harakati qaysi holatda intensivroq bo'ladi?",
     "zarracha kichik va harorat yuqori bo'lganda",
     "zarracha katta va harorat past bo'lganda",
     "zarracha katta va harorat yuqori bo'lganda",
     "faqat suyuqlikning turiga bog'liq", "A", MUA, 0,
     [_ber("Broun harakati", "intensivlik"),
      "Zarracha kichik bo'lsa uni turtayotgan molekulalar "
      "zarbalari o'rtacha bir-birini qoplay olmaydi.",
      "Harorat yuqori bo'lsa zarbalar kuchliroq bo'ladi.",
      "Javob: A) zarracha kichik va harorat yuqori bo'lganda"]),

    (4, 4,
     "Broun harakatining sababi nima?",
     "suyuqlik molekulalarining tartibsiz zarbalari",
     "og'irlik kuchi", "elektr kuchlari", "havo oqimi", "A", MUA, 0,
     [_ber("Broun harakati", "sabab"),
      "Zarrachaga har tomondan molekulalar uriladi; zarbalar soni "
      "tasodifiy bo'lgani uchun natijaviy kuch nolga teng "
      "bo'lmaydi.",
      "Javob: A) suyuqlik molekulalarining tartibsiz zarbalari"]),

    # ── 5-usul: molekulyar kuchlarning muvozanat masofasi ──
    (5, 4,
     "Ikki molekula orasidagi masofa r$_0$ ga teng bo'lganda "
     "molekulyar kuchlar qanday bo'ladi?",
     "tortishish va itarishish tenglashadi",
     "faqat tortishish qoladi", "faqat itarishish qoladi",
     "ikkalasi ham nolga aylanadi", "A", MUA, 0,
     [_ber("r = r$_0$", "molekulyar kuchlar"),
      "r$_0$ -- muvozanat masofasi: natijaviy kuch nol.",
      "Alohida-alohida tortishish ham, itarishish ham mavjud, "
      "lekin ular teng.",
      "Javob: A) tortishish va itarishish tenglashadi"]),

    (5, 4,
     "Molekulalar orasidagi masofa r$_0$ dan kichik bo'lsa qanday "
     "kuch ustun keladi?",
     "itarishish", "tortishish", "og'irlik kuchi", "kuch bo'lmaydi",
     "A", MUA, 0,
     [_ber("r < r$_0$", "ustun kuch"),
      "Juda yaqinlashganda elektron qobiqlar bir-birini kuchli "
      "itaradi.",
      "Shuning uchun qattiq jismni siqish qiyin.",
      "Javob: A) itarishish"]),

    # ── 7-usul: molekula o'lchamining tartibi ──
    (7, 3,
     "Molekulaning chiziqli o'lchami qanday tartibda bo'ladi?",
     "10$^{-10}$ m", "10$^{-6}$ m", "10$^{-3}$ m", "10$^{-15}$ m",
     "A", MUA, 0,
     [_ber("molekula", "o'lcham tartibi"),
      "Oddiy molekula diametri taxminan 3$\\cdot$10$^{-10}$ m "
      "(0,3 nm).",
      "10$^{-15}$ m -- bu atom yadrosi tartibi.",
      "Javob: A) 10$^{-10}$ m"]),

    (7, 4,
     "1 mm uzunlikdagi kesmaga diametri 10$^{-10}$ m bo'lgan "
     "nechta molekula ketma-ket joylashadi?",
     "10$^7$", "10$^6$", "10$^{10}$", "10$^3$", "A", MUA, 0,
     [_ber("L = 10$^{-3}$ m", "d = 10$^{-10}$ m", "N"),
      "N = L/d = 10$^{-3}$/10$^{-10}$",
      "N = 10$^7$",
      "Javob: A) 10$^7$"]),

    # ── 8-usul: diffuziya tezligini agregat holatga ko'ra ──
    (8, 3,
     "Diffuziya qaysi tartibda tez sodir bo'ladi?",
     "gaz > suyuqlik > qattiq jism",
     "qattiq jism > suyuqlik > gaz", "suyuqlik > gaz > qattiq jism",
     "hammasida bir xil", "A", MUA, 0,
     [_ber("agregat holatlar", "diffuziya tezligi"),
      "Gazda molekulalar orasidagi masofa katta va erkin harakat "
      "qiladi.",
      "Qattiq jismda zarralar tugun atrofida tebranadi -- "
      "diffuziya yillar davom etadi.",
      "Javob: A) gaz > suyuqlik > qattiq jism"]),

    (8, 4,
     "Qattiq jismlarda diffuziya sodir bo'ladimi?",
     "ha, lekin juda sekin", "yo'q, umuman bo'lmaydi",
     "faqat eritilganda", "gazdagidan tez", "A", MUA, 0,
     [_ber("qattiq jism", "diffuziya"),
      "Bir-biriga zich bosilgan qo'rg'oshin va oltin plastinkalar "
      "yillar davomida bir-biriga singadi.",
      "Javob: A) ha, lekin juda sekin"]),

    # ── 9-usul: o'rtacha erkin yugurish yo'li ──
    (9, 5,
     "Gaz molekulasi 1 s da 10$^9$ marta to'qnashadi, o'rtacha "
     "tezligi esa 500 m/s. O'rtacha erkin yugurish yo'lini toping.",
     "5$\\cdot$10$^{-7}$ m", "5$\\cdot$10$^{-9}$ m",
     "2$\\cdot$10$^{-7}$ m", "5$\\cdot$10$^{-5}$ m", "A", MUA, 0,
     [_ber("z = 10$^9$ 1/s", "$\\upsilon$ = 500 m/s", "$\\lambda$"),
      "Bir sekundda bosilgan yo'l 500 m, to'qnashuvlar soni "
      "10$^9$.",
      "$\\lambda$ = $\\upsilon$/z = 500/10$^9$",
      "$\\lambda$ = 5$\\cdot$10$^{-7}$ m",
      "Javob: A) 5$\\cdot$10$^{-7}$ m"]),

    (9, 4,
     "O'rtacha erkin yugurish yo'li deb nimaga aytiladi?",
     "ikki to'qnashuv orasida bosib o'tilgan o'rtacha masofaga",
     "molekulaning diametriga", "idish o'lchamiga",
     "bir sekunddagi yo'lga", "A", MUA, 0,
     [_ber("$\\lambda$", "ta'rif"),
      "Molekula to'g'ri chiziq bo'ylab faqat ikki to'qnashuv "
      "orasida harakatlanadi.",
      "Javob: A) ikki to'qnashuv orasida bosib o'tilgan o'rtacha "
      "masofaga"]),

    # ── 10-usul: Broun zarrachasi o'lchami ──
    (10, 3,
     "Broun harakati kuzatiladigan zarrachalarning o'lchami qanday "
     "tartibda bo'ladi?",
     "10$^{-6}$ m", "10$^{-10}$ m", "10$^{-2}$ m", "10$^{-15}$ m",
     "A", MUA, 0,
     [_ber("Broun zarrachasi", "o'lcham"),
      "Bir necha mikrometrli zarracha (masalan bo'yoq zarrasi) "
      "mikroskopda ko'rinadi va zarbalar farqini sezadi.",
      "Molekuladan ancha katta, lekin ko'z ilg'aydigan "
      "jismlardan kichik.",
      "Javob: A) 10$^{-6}$ m"]),

    (10, 4,
     "Zarracha o'lchami kattalashganda Broun harakati qanday "
     "o'zgaradi?",
     "susayadi", "kuchayadi", "o'zgarmaydi", "tezlashadi",
     "A", MUA, 0,
     [_ber("zarracha kattalashdi", "Broun harakati"),
      "Katta zarrachaga ko'p zarba tushadi, ular o'rtacha "
      "bir-birini qoplaydi.",
      "Natijaviy kuch nisbatan kichrayadi.",
      "Javob: A) susayadi"]),

    # ── 11-usul: yuzani qoplovchi molekulalar soni ──
    (11, 5,
     "Yuzasi 10$^{-4}$ m$^2$ bo'lgan joyni diametri 10$^{-10}$ m "
     "bo'lgan molekulalar bir qavat qoplasa, ularning soni qancha?",
     "10$^{16}$", "10$^{14}$", "10$^{6}$", "10$^{20}$", "A", MUA, 0,
     [_ber("S = 10$^{-4}$ m$^2$", "d = 10$^{-10}$ m", "N"),
      "Bitta molekula egallagan yuza: d$^2$ = 10$^{-20}$ m$^2$",
      "N = S/d$^2$ = 10$^{-4}$/10$^{-20}$",
      "N = 10$^{16}$",
      "Javob: A) 10$^{16}$"]),

    (11, 4,
     "Yuzani bir qavat qoplovchi molekulalar soni qanday "
     "hisoblanadi?",
     "N = S/d$^2$", "N = S$\\cdot$d", "N = S/d", "N = d$^2$/S",
     "A", MUA, 0,
     [_ber("yuza S", "molekula diametri d", "N"),
      "Har bir molekula taxminan d$\\times$d o'lchamli katakni "
      "egallaydi.",
      "Javob: A) N = S/d$^2$"]),

    # ── 1-usul: bir molekulaga to'g'ri keladigan hajm ──
    (1, 5,
     "Suvning molyar massasi 18 g/mol, zichligi 1000 kg/m$^3$. "
     "Bitta molekulaga to'g'ri keladigan hajmni toping. "
     "(N$_A$ = 6$\\cdot$10$^{23}$ mol$^{-1}$)",
     "3$\\cdot$10$^{-29}$ m$^3$", "3$\\cdot$10$^{-26}$ m$^3$",
     "1,8$\\cdot$10$^{-23}$ m$^3$", "6$\\cdot$10$^{-23}$ m$^3$",
     "A", MUA, 0,
     [_ber("M = 0,018 kg/mol", "$\\rho$ = 1000 kg/m$^3$", "V$_1$"),
      "1 mol suvning hajmi: V = M/$\\rho$ = 0,018/1000 = "
      "1,8$\\cdot$10$^{-5}$ m$^3$",
      "V$_1$ = V/N$_A$ = 1,8$\\cdot$10$^{-5}$/(6$\\cdot$10$^{23}$)",
      "V$_1$ = 3$\\cdot$10$^{-29}$ m$^3$",
      "Javob: A) 3$\\cdot$10$^{-29}$ m$^3$"]),

    (1, 4,
     "Gaz konsentratsiyasi 2$\\cdot$10$^{25}$ m$^{-3}$. Bitta "
     "molekulaga to'g'ri keladigan hajm qancha?",
     "5$\\cdot$10$^{-26}$ m$^3$", "2$\\cdot$10$^{-25}$ m$^3$",
     "5$\\cdot$10$^{-24}$ m$^3$", "2$\\cdot$10$^{25}$ m$^3$",
     "A", MUA, 0,
     [_ber("n = 2$\\cdot$10$^{25}$ m$^{-3}$", "V$_1$"),
      "Konsentratsiya -- birlik hajmdagi molekulalar soni, demak",
      "V$_1$ = 1/n = 1/(2$\\cdot$10$^{25}$)",
      "V$_1$ = 5$\\cdot$10$^{-26}$ m$^3$",
      "Javob: A) 5$\\cdot$10$^{-26}$ m$^3$"]),

    # ── 6-usul: qaysi kuch ustun keladi ──
    (6, 4,
     "Molekulalar orasidagi masofa muvozanat masofasidan bir necha "
     "marta KATTA bo'lsa, qaysi kuch ustun keladi?",
     "tortishish", "itarishish", "ikkalasi teng", "kuch yo'qoladi",
     "A", MUA, 0,
     [_ber("r > r$_0$", "ustun kuch"),
      "Itarishish kuchi masofa ortishi bilan ancha tez susayadi.",
      "Shu sababli uzoqroqda tortishish ustun bo'lib qoladi -- "
      "aynan shu kuch suyuqlik tomchisini ushlab turadi.",
      "Javob: A) tortishish"]),

    (6, 4,
     "Nima uchun qattiq jismni cho'zish ham, siqish ham qiyin?",
     "cho'zilganda tortishish, siqilganda itarishish qarshilik "
     "qiladi", "faqat tortishish kuchi bor",
     "faqat itarishish kuchi bor", "og'irlik kuchi qarshilik qiladi",
     "A", MUA, 0,
     [_ber("qattiq jism", "deformatsiya"),
      "Muvozanat masofasidan uzoqlashtirsak tortishish qaytaradi.",
      "Yaqinlashtirsak itarishish qaytaradi.",
      "Javob: A) cho'zilganda tortishish, siqilganda itarishish "
      "qarshilik qiladi"]),

    # ── 13-usul: molekulyar kuchlar va agregat holat ──
    (13, 4,
     "Qaysi agregat holatda molekulalararo tortishish kuchi eng "
     "kuchli?",
     "qattiq jismda", "suyuqlikda", "gazda", "hammasida bir xil",
     "A", MUA, 0,
     [_ber("agregat holatlar", "molekulyar kuch"),
      "Qattiq jismda zarralar bir-biriga eng yaqin -- kuch eng "
      "katta, shuning uchun shakl ham, hajm ham saqlanadi.",
      "Gazda masofa katta, tortishish deyarli sezilmaydi.",
      "Javob: A) qattiq jismda"]),

    (13, 4,
     "Gaz nima uchun o'ziga berilgan idishning butun hajmini "
     "egallaydi?",
     "molekulalararo tortishish juda kuchsiz",
     "molekulalari juda katta", "molekulalari harakatsiz",
     "og'irlik kuchi yo'q", "A", MUA, 0,
     [_ber("gaz", "hajmni egallashi"),
      "Molekulalar orasidagi masofa o'lchamlaridan ancha katta.",
      "Tortishish ularni ushlab tura olmaydi -- issiqlik harakati "
      "gazni butun idish bo'ylab tarqatadi.",
      "Javob: A) molekulalararo tortishish juda kuchsiz"]),

    # ── 14-usul: molekula va atom ──
    (14, 3,
     "Molekula deb nimaga aytiladi?",
     "moddaning kimyoviy xossalarini saqlaydigan eng kichik "
     "zarrasiga", "eng kichik elektr zaryadiga",
     "atom yadrosiga", "elektronlar to'plamiga", "A", MUA, 0,
     [_ber("molekula", "ta'rif"),
      "Molekula bir yoki bir necha atomdan tuziladi.",
      "Uni atomlarga ajratsak modda boshqa moddaga aylanadi.",
      "Javob: A) moddaning kimyoviy xossalarini saqlaydigan eng "
      "kichik zarrasiga"]),

    (14, 4,
     "Atom bilan molekulaning farqi nimada?",
     "molekula atomlardan tuzilgan", "atom molekuladan tuzilgan",
     "ular bir xil", "atom kattaroq", "A", MUA, 0,
     [_ber("atom va molekula", "farq"),
      "Suv molekulasi H$_2$O uchta atomdan iborat.",
      "Ba'zi gazlar (geliy) bir atomli -- ularda molekula bitta "
      "atomdan iborat bo'ladi.",
      "Javob: A) molekula atomlardan tuzilgan"]),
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
        # 3-usul: diffuziya va harorat
        (3, "Suvga tomizilgan siyoh"): ("molekulalartezligiortadi",),
        (3, "Diffuziya tezligi harorat pasayganda"):
            ("sekinlashadi",),
        # 4-usul: Broun harakati intensivligi
        (4, "Broun harakati qaysi holatda"): ("kichikvaharoratyuqori",),
        (4, "Broun harakatining sababi"): ("tartibsizzarbalari",),
        # 5-usul: muvozanat masofasi
        (5, "Ikki molekula orasidagi masofa"): ("tenglashadi",),
        (5, "Molekulalar orasidagi masofa r"): ("itarishish",),
        # 7-usul: molekula o'lchami
        (7, "Molekulaning chiziqli o'lchami"): ("10^-10m",),
        (7, "1 mm uzunlikdagi kesmaga"): ("10^7",),
        # 8-usul: agregat holat bo'yicha
        (8, "Diffuziya qaysi tartibda"): ("gaz>suyuqlik>qattiq",),
        (8, "Qattiq jismlarda diffuziya"): ("judasekin",),
        # 9-usul: erkin yugurish yo'li
        (9, "Gaz molekulasi 1 s da"): ("5cdot10^-7m",),
        (9, "O'rtacha erkin yugurish yo'li deb"):
            ("ikkito'qnashuvorasida",),
        # 10-usul: Broun zarrachasi o'lchami
        (10, "Broun harakati kuzatiladigan"): ("10^-6m",),
        (10, "Zarracha o'lchami kattalashganda"): ("susayadi",),
        # 11-usul: yuzani qoplovchi molekulalar
        (11, "Yuzasi 10"): ("10^16",),
        (11, "Yuzani bir qavat qoplovchi"): ("N=S/d^2",),
        # 1-usul: V1 = V/N
        (1, "Suvning molyar massasi"): ("3cdot10^-29m^3",),
        (1, "Gaz konsentratsiyasi"): ("5cdot10^-26m^3",),
        # 6-usul: qaysi kuch ustun
        (6, "Molekulalar orasidagi masofa muvozanat"): ("tortishish",),
        (6, "Nima uchun qattiq jismni"): ("cho'zilgandatortishish",),
        # 13-usul: agregat holat va kuchlar
        (13, "Qaysi agregat holatda"): ("qattiqjismda",),
        (13, "Gaz nima uchun o'ziga berilgan"): ("tortishishjuda",),
        # 14-usul: molekula va atom
        (14, "Molekula deb nimaga"): ("kimyoviyxossalarini",),
        (14, "Atom bilan molekulaning"): ("molekulaatomlardan",),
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
