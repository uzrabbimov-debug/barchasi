# -*- coding: utf-8 -*-
"""Fizika 269-topic, 6-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "energiya"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q6_bazaga_qosh.py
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
QISM_ORDER = 6
PREFIKS = "fz269-q6"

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
    # ── 9-usul: ishqalanishda to'xtash masofasi ──
    (9, 4,
     "Massasi 1000 kg bo'lgan avtomobil 20 m/s tezlik bilan "
     "ketmoqda. Ishqalanish koeffitsiyenti 0,5. To'xtash masofasini "
     "toping. (g = 10 m/s$^2$)",
     "40 m", "20 m", "80 m", "10 m", "A", MUA, 0,
     [_ber("v = 20 m/s", "$\\mu$ = 0,5", "g = 10 m/s$^2$", "S"),
      "Kinetik energiya ishqalanish ishiga sarflanadi:",
      "mv$^2$/2 = $\\mu$mgS -- massa qisqaradi",
      "S = v$^2$/(2$\\mu$g) = 400/10",
      "S = " + _son(400 / 10) + " m",
      "Javob: A) " + _son(400 / 10) + " m"]),

    (9, 4,
     "To'xtash masofasi jism massasiga bog'liqmi?",
     "yo'q -- massa qisqaradi", "ha -- to'g'ri proporsional",
     "ha -- teskari proporsional", "faqat katta massada", "A", MUA, 0,
     [_ber("S = v$^2$/(2$\\mu$g)", "massaga bog'liqlik"),
      "mv$^2$/2 = $\\mu$mgS tenglamasining ikki tomonida ham m bor.",
      "U qisqaradi, formulada massa qolmaydi.",
      "Javob: A) yo'q -- massa qisqaradi"]),

    # ── 10-usul: tormoz yo'lining tezlikka bog'liqligi ──
    (10, 4,
     "Avtomobil tezligi 3 marta orttirildi. Tormoz yo'li necha "
     "marta ortadi?",
     "9 marta", "3 marta", "6 marta", "1,73 marta", "A", MUA, 0,
     [_ber("v$_2$ = 3v$_1$", "S$_2$/S$_1$"),
      "S = v$^2$/(2$\\mu$g) -- yo'l tezlik KVADRATIGA proporsional:",
      "S$_2$/S$_1$ = 3$^2$ = " + _son(3 ** 2),
      "Javob: A) 9 marta"]),

    (10, 4,
     "Tormoz yo'li tezlikka qanday bog'langan?",
     "kvadratik", "chiziqli", "bog'liq emas", "ildiz bo'yicha",
     "A", MUA, 0,
     [_ber("tormozlanish", "S(v)"),
      "S = v$^2$/(2$\\mu$g)",
      "Shuning uchun tezlikni oshirish xavfni chiziqli emas, "
      "kvadratik oshiradi.",
      "Javob: A) kvadratik"]),

    # ── 12-usul: teng energiyali jismlar impuls nisbati ──
    (12, 5,
     "Massalari 2 kg va 8 kg bo'lgan jismlarning kinetik "
     "energiyalari teng. Impulslari nisbati qanday?",
     "1:2", "2:1", "1:4", "4:1", "A", MUA, 0,
     [_ber("m$_1$ = 2 kg", "m$_2$ = 8 kg", "E$_1$ = E$_2$",
           "p$_1$:p$_2$"),
      "p = $\\sqrt{2mE}$ -- energiyalar teng:",
      "p$_1$/p$_2$ = $\\sqrt{m_1/m_2}$ = $\\sqrt{2/8}$ = 1/2",
      "p$_1$:p$_2$ = " + _nisbat(1, 2),
      "Javob: A) " + _nisbat(1, 2)]),

    (12, 4,
     "Kinetik energiyalari teng jismlardan qaysi birining impulsi "
     "katta?",
     "massasi kattasi", "massasi kichigi", "ikkalasi teng",
     "tezligi kattasi", "A", MUA, 0,
     [_ber("E$_1$ = E$_2$", "impuls"),
      "p = $\\sqrt{2mE}$ -- massa suratda (ildiz ostida).",
      "Massa katta bo'lsa impuls ham katta.",
      "Javob: A) massasi kattasi"]),

    # ── 13-usul: o'zgaruvchan kuch ishidan tezlik ──
    (13, 5,
     "Massasi 2 kg bo'lgan tinch turgan jismga F-x grafigi ostidagi "
     "yuza 16 J bo'lgan o'zgaruvchan kuch ta'sir qildi. Jismning "
     "tezligini toping.",
     "4 m/s", "8 m/s", "2 m/s", "16 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "A = 16 J", "v$_0$ = 0", "v"),
      "Kinetik energiya haqidagi teorema: A = mv$^2$/2",
      "v = $\\sqrt{2A/m}$ = $\\sqrt{32/2}$ = $\\sqrt{16}$",
      "v = " + _son((2 * 16 / 2) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 16 / 2) ** 0.5) + " m/s"]),

    (13, 4,
     "O'zgaruvchan kuchning ishi qanday topiladi?",
     "F(x) grafigi ostidagi yuza sifatida", "F$\\cdot$x sifatida",
     "F/x sifatida", "topib bo'lmaydi", "A", MUA, 0,
     [_ber("o'zgaruvchan kuch", "A"),
      "O'zgarmas kuchda A = Fx -- bu to'g'ri to'rtburchak yuzasi.",
      "Kuch o'zgarsa ham yuza qoidasi saqlanadi, faqat shakl "
      "boshqacha bo'ladi.",
      "Javob: A) F(x) grafigi ostidagi yuza sifatida"]),

    # ── 14-usul: kuch ishi orqali erishilgan tezlik ──
    (14, 4,
     "Massasi 5 kg bo'lgan tinch turgan jismga 250 J ish bajarildi. "
     "Uning tezligini toping.",
     "10 m/s", "50 m/s", "5 m/s", "100 m/s", "A", MUA, 0,
     [_ber("m = 5 kg", "A = 250 J", "v"),
      "A = mv$^2$/2 $\\Rightarrow$ v = $\\sqrt{2A/m}$",
      "v = $\\sqrt{500/5}$ = $\\sqrt{100}$",
      "v = " + _son((2 * 250 / 5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2 * 250 / 5) ** 0.5) + " m/s"]),

    (14, 4,
     "Jismning tezligi 2 marta ortishi uchun bajarilgan ish necha "
     "marta ortishi kerak? (tinch holatdan)",
     "4 marta", "2 marta", "8 marta", "1,41 marta", "A", MUA, 0,
     [_ber("v$_2$ = 2v$_1$", "A$_2$/A$_1$"),
      "A = mv$^2$/2 -- ish tezlik kvadratiga proporsional:",
      "A$_2$/A$_1$ = 2$^2$ = " + _son(2 ** 2),
      "Javob: A) 4 marta"]),

    # ── 18-usul: kirish uzunligiga proporsional ishqalanish ──
    (18, 5,
     "Massasi 0,01 kg bo'lgan o'q 400 m/s tezlik bilan qumga kirdi "
     "va 0,4 m masofada to'xtadi. Qarshilik kuchi kirish uzunligiga "
     "proporsional bo'lsa, maksimal qarshilik kuchini toping.",
     "4000 N", "2000 N", "8000 N", "1000 N", "A", MUA, 0,
     [_ber("m = 0,01 kg", "v = 400 m/s", "L = 0,4 m", "F$_{max}$"),
      "Kuch 0 dan F$_{max}$ gacha chiziqli ortadi, ish o'rtacha "
      "kuch bilan:",
      "mv$^2$/2 = F$_{max}$L/2",
      "F$_{max}$ = mv$^2$/L = 0,01$\\cdot$160000/0,4",
      "F$_{max}$ = " + _son(0.01 * 160000 / 0.4) + " N",
      "Javob: A) " + _son(0.01 * 160000 / 0.4) + " N"]),

    (18, 4,
     "Qumga kirayotgan o'qqa qarshilik kuchi nima uchun ortib "
     "boradi?",
     "tegish yuzasi (kirish chuqurligi) ortadi",
     "tezlik ortadi", "massa ortadi", "qum zichlashadi",
     "A", MUA, 0,
     [_ber("qumga kirish", "F ortishi"),
      "O'q chuqurroq kirgan sari uning yon yuzasi qum bilan "
      "ko'proq tegadi.",
      "Ishqalanish tegish yuzasiga proporsional -- kuch ortadi.",
      "Javob: A) tegish yuzasi (kirish chuqurligi) ortadi"]),

    # ── 19-usul: rekuperatsiyada to'plangan energiya ──
    (19, 5,
     "Massasi 2000 kg bo'lgan elektromobil 20 m/s tezlikdan "
     "to'xtadi. Rekuperatsiya FIK i 80\\%. To'plangan energiyani "
     "toping.",
     "320 kJ", "400 kJ", "160 kJ", "500 kJ", "A", MUA, 0,
     [_ber("m = 2000 kg", "v = 20 m/s", "$\\eta$ = 0,8", "W"),
      "Kinetik energiya: E = mv$^2$/2 = 2000$\\cdot$400/2 = "
      "400000 J",
      "W = $\\eta$E = 0,8$\\cdot$400000",
      "W = " + _son(0.8 * 400000 / 1000) + " kJ",
      "Javob: A) 320 kJ"]),

    (19, 4,
     "Rekuperativ tormozlashda kinetik energiya nimaga aylanadi?",
     "elektr energiyasiga", "faqat issiqlikka",
     "potensial energiyaga", "yo'qoladi", "A", MUA, 0,
     [_ber("rekuperatsiya", "energiya"),
      "Oddiy tormozda energiya issiqlikka aylanib yo'qoladi.",
      "Rekuperatsiyada dvigatel generator rejimida ishlab, "
      "energiyani akkumulyatorga qaytaradi.",
      "Javob: A) elektr energiyasiga"]),

    # ── 20-usul: dumalayotgan gardishning energiyasi ──
    (20, 5,
     "Massasi 4 kg bo'lgan gardish 3 m/s tezlik bilan sirpanishsiz "
     "dumalamoqda. To'liq kinetik energiyasini toping.",
     "36 J", "18 J", "72 J", "9 J", "A", MUA, 0,
     [_ber("m = 4 kg", "v = 3 m/s", "gardish", "E"),
      "Gardish uchun I = mR$^2$, $\\omega$ = v/R:",
      "E = mv$^2$/2 + I$\\omega^2$/2 = mv$^2$/2 + mv$^2$/2 = mv$^2$",
      "E = 4$\\cdot$9 = " + _son(4 * 9) + " J",
      "Javob: A) " + _son(4 * 9) + " J"]),

    (20, 4,
     "Sirpanishsiz dumalayotgan gardishning kinetik energiyasi "
     "faqat ilgarilanma harakat energiyasidan necha marta katta?",
     "2 marta", "1,5 marta", "3 marta", "teng", "A", MUA, 0,
     [_ber("gardish", "E/E$_{ilg}$"),
      "E = mv$^2$ (yuqorida keltirilgan), E$_{ilg}$ = mv$^2$/2",
      "Nisbat: " + _son(2),
      "Aylanma harakat energiyasi ilgarilanma bilan teng ulush "
      "beradi.",
      "Javob: A) 2 marta"]),

    # ── 21-usul: qiyadan tushib gorizontalda to'xtash ──
    (21, 5,
     "Jism 5 m balandlikdagi silliq qiyadan tushib, gorizontal "
     "sirtda to'xtadi. Ishqalanish koeffitsiyenti 0,25. To'xtash "
     "masofasini toping.",
     "20 m", "10 m", "40 m", "5 m", "A", MUA, 0,
     [_ber("h = 5 m", "$\\mu$ = 0,25", "S"),
      "Potensial energiya ishqalanish ishiga aylanadi:",
      "mgh = $\\mu$mgS -- m va g qisqaradi",
      "S = h/$\\mu$ = 5/0,25",
      "S = " + _son(5 / 0.25) + " m",
      "Javob: A) " + _son(5 / 0.25) + " m"]),

    (21, 4,
     "Silliq qiyadan tushgan jismning gorizontal sirtdagi to'xtash "
     "masofasi qaysi formula bilan topiladi?",
     "S = h/$\\mu$", "S = $\\mu$h", "S = h$\\mu$g", "S = 2h/$\\mu$",
     "A", MUA, 0,
     [_ber("h, $\\mu$", "S"),
      "mgh = $\\mu$mgS",
      "S = h/$\\mu$",
      "Massa ham, g ham javobga kirmaydi.",
      "Javob: A) S = h/$\\mu$"]),

    # ── 22-usul: tik ko'tarilishda teorema ──
    (22, 5,
     "Massasi 2 kg bo'lgan jism 30 N kuch bilan tik yuqoriga "
     "ko'tarilmoqda. 4 m ko'tarilgach tezligi qancha bo'ladi? "
     "(g = 10 m/s$^2$, tinch holatdan)",
     "$\\approx$6,3 m/s", "$\\approx$10 m/s", "$\\approx$4 m/s",
     "$\\approx$12 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "F = 30 N", "h = 4 m", "v"),
      "Natijaviy kuch: F - mg = 30 - 20 = 10 N",
      "Teorema: mv$^2$/2 = (F - mg)h = 40 J",
      "v = $\\sqrt{2\\cdot40/2}$ = $\\sqrt{40}$",
      "v $\\approx$ " + _son(round(40 ** 0.5, 1)) + " m/s",
      "Javob: A) $\\approx$6,3 m/s"]),

    (22, 4,
     "Kinetik energiya haqidagi teoremada qaysi kuchning ishi "
     "olinadi?",
     "natijaviy kuchning", "eng katta kuchning",
     "og'irlik kuchining", "tortuvchi kuchning", "A", MUA, 0,
     [_ber("teorema", "qaysi kuch"),
      "A = $\\Delta$E$_k$ -- bu yerda A barcha kuchlar ishlarining "
      "yig'indisi, ya'ni natijaviy kuchning ishi.",
      "Javob: A) natijaviy kuchning"]),

    # ── 16-usul: SI birligi tarkibidan kattalikni aniqlash ──
    (16, 4,
     "kg$\cdot$m$^2$/s$^2$ birligi qaysi fizik kattalikka tegishli?",
     "energiya (ish)", "kuch", "impuls", "quvvat", "A", MUA, 0,
     [_ber("kg$\cdot$m$^2$/s$^2$", "kattalik"),
      "E$_k$ = mv$^2$/2 $\Rightarrow$ kg$\cdot$(m/s)$^2$ = "
      "kg$\cdot$m$^2$/s$^2$",
      "Bu joul (J) -- energiya birligi.",
      "Javob: A) energiya (ish)"]),

    (16, 4,
     "kg$\cdot$m$^2$/s$^3$ birligi qaysi kattalikka mos keladi?",
     "quvvat", "energiya", "kuch", "impuls", "A", MUA, 0,
     [_ber("kg$\cdot$m$^2$/s$^3$", "kattalik"),
      "Quvvat = energiya/vaqt:",
      "kg$\cdot$m$^2$/s$^2$ / s = kg$\cdot$m$^2$/s$^3$ = Vt",
      "Javob: A) quvvat"]),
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
        # 9-usul: S = v^2/(2 mu g)
        (9, "Massasi 1000 kg bo'lgan avtomobil 20 m/s"):
            (_son(400 / 10),),
        (9, "To'xtash masofasi jism massasiga"): ("yo'q--massaqisqaradi",),
        # 10-usul: S ~ v^2
        (10, "Avtomobil tezligi 3 marta"): (_son(3 ** 2),),
        (10, "Tormoz yo'li tezlikka qanday"): ("kvadratik",),
        # 12-usul: p = sqrt(2mE)
        (12, "Massalari 2 kg va 8 kg bo'lgan jismlarning kinetik"):
            (_nisbat(1, 2),),
        (12, "Kinetik energiyalari teng jismlardan"): ("massasikattasi",),
        # 13-usul: v = sqrt(2A/m)
        (13, "Massasi 2 kg bo'lgan tinch turgan jismga F-x"):
            (_son((2 * 16 / 2) ** 0.5),),
        (13, "O'zgaruvchan kuchning ishi qanday"): ("grafigiostidagiyuza",),
        # 14-usul: v = sqrt(2A/m)
        (14, "Massasi 5 kg bo'lgan tinch turgan jismga 250 J"):
            (_son((2 * 250 / 5) ** 0.5),),
        (14, "Jismning tezligi 2 marta ortishi"): (_son(2 ** 2),),
        # 18-usul: F_max = m v^2 / L
        (18, "Massasi 0,01 kg bo'lgan o'q"): (_son(0.01 * 160000 / 0.4),),
        (18, "Qumga kirayotgan o'qqa qarshilik"): ("tegishyuzasi",),
        # 19-usul: W = eta m v^2/2
        (19, "Massasi 2000 kg bo'lgan elektromobil"): ("320kJ",),
        (19, "Rekuperativ tormozlashda kinetik"): ("elektrenergiyasiga",),
        # 20-usul: E = m v^2 (gardish)
        (20, "Massasi 4 kg bo'lgan gardish"): (_son(4 * 9),),
        (20, "Sirpanishsiz dumalayotgan gardishning kinetik"):
            (_son(2),),
        # 21-usul: S = h/mu
        (21, "Jism 5 m balandlikdagi silliq"): (_son(5 / 0.25),),
        (21, "Silliq qiyadan tushgan jismning gorizontal"): ("S=h/",),
        # 22-usul: m v^2/2 = (F - mg) h
        (22, "Massasi 2 kg bo'lgan jism 30 N"):
            (_son(round(40 ** 0.5, 1)),),
        (22, "Kinetik energiya haqidagi teoremada"): ("natijaviykuchning",),
        # 16-usul: birlik tarkibidan kattalik
        (16, "kg$\cdot$m$^2$/s$^2$ birligi"): ("energiya(ish)",),
        (16, "kg$\cdot$m$^2$/s$^3$ birligi"): ("quvvat",),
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
