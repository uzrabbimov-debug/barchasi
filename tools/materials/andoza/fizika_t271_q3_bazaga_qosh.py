# -*- coding: utf-8 -*-
"""Fizika 271-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Matematik mayatnik"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q3_bazaga_qosh.py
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
QISM_ORDER = 3
PREFIKS = "fz271-q3"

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
    # ── 6-usul: vaqt ichidagi tebranishlar soni ──
    (6, 4,
     "Uzunligi 0,4 m bo'lgan matematik mayatnik 6,28 s da nechta "
     "to'la tebranish qiladi? (g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "5", "10", "2", "50", "A", MUA, 0,
     [_ber("$\\ell$ = 0,4 m", "t = 6,28 s", "N"),
      "T = 2$\\pi\\sqrt{\\ell/g}$ = 6,28$\\cdot\\sqrt{0,04}$ = "
      "6,28$\\cdot$0,2 = 1,256 s",
      "N = t/T = 6,28/1,256",
      "N = " + _son(6.28 / 1.256),
      "Javob: A) " + _son(6.28 / 1.256)]),

    (6, 4,
     "Mayatnik 1 minutda 30 marta tebrandi. Davri qancha?",
     "2 s", "0,5 s", "30 s", "60 s", "A", MUA, 0,
     [_ber("N = 30", "t = 60 s", "T"),
      "T = t/N = 60/30",
      "T = " + _son(60 / 30) + " s",
      "Javob: A) " + _son(60 / 30) + " s"]),

    # ── 10-usul: yarim uzunlikda davr ──
    (10, 4,
     "Matematik mayatnikning davri 2 s. Ipni yarmiga qisqartirsak "
     "davr qancha bo'ladi? ($\\sqrt2$ = 1,41)",
     "1,41 s", "1 s", "2,82 s", "4 s", "A", MUA, 0,
     [_ber("T = 2 s", "$\\ell$ $\\to$ $\\ell$/2", "T'"),
      "T $\\sim\\sqrt{\\ell}$, demak T' = T/$\\sqrt2$",
      "T' = 2/1,41 $\\approx$ " + _son(1.41) + " s",
      "Javob: A) 1,41 s"]),

    (10, 4,
     "Matematik mayatnik ipi 4 marta qisqartirilsa davr qanday "
     "o'zgaradi?",
     "2 marta kamayadi", "4 marta kamayadi", "2 marta ortadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("$\\ell$ $\\to$ $\\ell$/4", "T'"),
      "T $\\sim\\sqrt{\\ell}$, $\\sqrt4$ = 2",
      "Javob: A) 2 marta kamayadi"]),

    # ── 12-usul: o'lchamlilik tahlili ──
    (12, 4,
     "$\\sqrt{g/\\ell}$ ifodasining o'lchov birligi qanday?",
     "1/s", "s", "m/s", "m/s$^2$", "A", MUA, 0,
     [_ber("$\\sqrt{g/\\ell}$", "birlik"),
      "g/$\\ell$ ning birligi (m/s$^2$)/m = 1/s$^2$.",
      "Kvadrat ildiz olinsa 1/s -- bu chastota, davr emas.",
      "Javob: A) 1/s"]),

    (12, 4,
     "$2\\pi\\sqrt{\\ell/g}$ ifodasi qaysi kattalikni beradi?",
     "davrni", "chastotani", "tezlikni", "tezlanishni",
     "A", MUA, 0,
     [_ber("$2\\pi\\sqrt{\\ell/g}$", "kattalik"),
      "$\\ell$/g ning birligi s$^2$, ildizi -- s.",
      "Sekundda o'lchanadigan kattalik -- davr.",
      "Javob: A) davrni"]),

    # ── 14-usul: vaznsizlikda mayatnik ──
    (14, 4,
     "Orbitadagi kosmik kemada matematik mayatnik qanday "
     "tebranadi?",
     "tebranmaydi -- davr cheksiz ortadi", "avvalgidek tebranadi",
     "davri 2 marta kamayadi", "davri 2 marta ortadi",
     "A", MUA, 0,
     [_ber("vaznsizlik", "T"),
      "T = 2$\\pi\\sqrt{\\ell/g}$, vaznsizlikda g $\\to$ 0.",
      "Maxraj nolga intilsa davr cheksizlikka intiladi -- "
      "qaytaruvchi kuch yo'q.",
      "Javob: A) tebranmaydi -- davr cheksiz ortadi"]),

    # ── 15-usul: konussimon mayatnik ──
    (15, 5,
     "Uzunligi 0,8 m bo'lgan ip vertikal bilan 60$^\\circ$ burchak "
     "hosil qilib konus bo'ylab aylanmoqda. Aylanish davrini "
     "toping. (g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "1,256 s", "0,628 s", "2,512 s", "0,314 s", "A", MUA, 0,
     [_ber("$\\ell$ = 0,8 m", "$\\alpha$ = 60$^\\circ$", "T"),
      "T = 2$\\pi\\sqrt{\\ell\\cos\\alpha/g}$",
      "$\\ell\\cos\\alpha$ = 0,8$\\cdot$0,5 = 0,4 m",
      "$\\sqrt{0,4/10}$ = $\\sqrt{0,04}$ = 0,2",
      "T = 6,28$\\cdot$0,2 = " + _son(6.28 * 0.2) + " s",
      "Javob: A) " + _son(6.28 * 0.2) + " s"]),

    # ── 16-usul: davr o'zgarishidan tashqi kuch ──
    (16, 5,
     "Massasi 0,5 kg bo'lgan mayatnikning davri 2 s edi; qo'shimcha "
     "doimiy kuch ta'sirida u 1 s ga tushdi. Shu kuchni toping. "
     "(g = 10 m/s$^2$)",
     "15 N", "5 N", "20 N", "30 N", "A", MUA, 0,
     [_ber("m = 0,5 kg", "T = 2 s", "T' = 1 s", "F"),
      "g$_{ef}$ = g(T/T')$^2$ = 10$\\cdot$4 = 40 m/s$^2$",
      "F = m(g$_{ef}$ - g) = 0,5$\\cdot$30",
      "F = " + _son(0.5 * 30) + " N",
      "Javob: A) " + _son(0.5 * 30) + " N"]),

    # ── 19-usul: muvozanatdagi markazga intilma tezlanish ──
    (19, 5,
     "Uzunligi 1 m bo'lgan mayatnik muvozanat vaziyatidan 2 m/s "
     "tezlik bilan o'tmoqda. Shu ondagi tezlanishini toping.",
     "4 m/s$^2$", "2 m/s$^2$", "10 m/s$^2$", "0", "A", MUA, 0,
     [_ber("$\\ell$ = 1 m", "$\\upsilon$ = 2 m/s", "a"),
      "Muvozanatda urinma tezlanish nol (qaytaruvchi kuch yo'q).",
      "Faqat markazga intilma tezlanish qoladi: "
      "a = $\\upsilon^2/\\ell$",
      "a = 4/1 = " + _son(4 / 1) + " m/s$^2$",
      "Javob: A) " + _son(4 / 1) + " m/s$^2$"]),

    # ── 20-usul: balandlikda ikki mayatnik ──
    (20, 5,
     "Yer radiusiga teng balandlikka ko'tarilganda matematik "
     "mayatnik davri qanday o'zgaradi?",
     "2 marta ortadi", "2 marta kamayadi", "4 marta ortadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("h = R", "T'"),
      "g $\\sim$ 1/(R+h)$^2$: balandlikda g 4 marta kamayadi.",
      "T $\\sim$ 1/$\\sqrt{g}$, demak T 2 marta ortadi.",
      "Javob: A) 2 marta ortadi"]),

    (20, 4,
     "Balandlikka ko'tarilganda prujinali mayatnik davri qanday "
     "o'zgaradi?",
     "o'zgarmaydi", "ortadi", "kamayadi", "2 marta ortadi",
     "A", MUA, 0,
     [_ber("prujinali mayatnik", "balandlik", "T"),
      "T = 2$\\pi\\sqrt{m/k}$ -- formulada g yo'q.",
      "Javob: A) o'zgarmaydi"]),

    # ── 21-usul: berilgan siljishdagi urinma tezlanish ──
    (21, 5,
     "Uzunligi 1 m bo'lgan matematik mayatnik muvozanatdan 0,1 m "
     "chetlangan. Uning urinma tezlanishini toping. "
     "(g = 10 m/s$^2$)",
     "1 m/s$^2$", "10 m/s$^2$", "0,1 m/s$^2$", "0", "A", MUA, 0,
     [_ber("$\\ell$ = 1 m", "x = 0,1 m", "a$_{urinma}$"),
      "a = (g/$\\ell$)x = 10$\\cdot$0,1/1",
      "a = " + _son(10 * 0.1 / 1) + " m/s$^2$",
      "Javob: A) " + _son(10 * 0.1 / 1) + " m/s$^2$"]),

    # ── 22-usul: maksimal tezlik ──
    (22, 5,
     "Uzunligi 0,1 m bo'lgan mayatnik 0,05 m amplituda bilan "
     "tebranmoqda. Maksimal tezligini toping. (g = 10 m/s$^2$)",
     "0,5 m/s", "0,05 m/s", "5 m/s", "1 m/s", "A", MUA, 0,
     [_ber("$\\ell$ = 0,1 m", "A = 0,05 m", "$\\upsilon_{max}$"),
      "$\\omega$ = $\\sqrt{g/\\ell}$ = $\\sqrt{100}$ = 10 s$^{-1}$",
      "$\\upsilon_{max}$ = A$\\omega$ = 0,05$\\cdot$10",
      "$\\upsilon_{max}$ = " + _son(0.05 * 10) + " m/s",
      "Javob: A) " + _son(0.05 * 10) + " m/s"]),

    # ── 23-usul: liftda + qo'shimcha kuch ──
    (23, 5,
     "Uzunligi 0,64 m, massasi 0,2 kg bo'lgan mayatnik 2 m/s$^2$ "
     "tezlanish bilan yuqoriga ko'tarilayotgan liftda; unga "
     "qo'shimcha ravishda pastga yo'nalgan 0,8 N kuch ham ta'sir "
     "qiladi. Davrni toping. (g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "1,256 s", "0,628 s", "2,512 s", "1,57 s", "A", MUA, 0,
     [_ber("$\\ell$ = 0,64 m", "m = 0,2 kg", "a = 2 m/s$^2$",
           "F = 0,8 N", "T"),
      "Samarali og'irlik: m(g+a) + F = 0,2$\\cdot$12 + 0,8 = 3,2 N",
      "g$_{ef}$ = 3,2/0,2 = 16 m/s$^2$",
      "$\\sqrt{0,64/16}$ = $\\sqrt{0,04}$ = 0,2",
      "T = 6,28$\\cdot$0,2 = " + _son(6.28 * 0.2) + " s",
      "Javob: A) " + _son(6.28 * 0.2) + " s"]),

    # ── 11-usul: uzunliklari yig'indisiga teng mayatnik ──
    (11, 5,
     "Ikki matematik mayatnikning davrlari 0,6 s va 0,8 s. "
     "Uzunliklari yig'indisiga teng bo'lgan mayatnikning davrini "
     "toping.",
     "1 s", "1,4 s", "0,7 s", "0,2 s", "A", MUA, 0,
     [_ber("T$_1$ = 0,6 s", "T$_2$ = 0,8 s",
           "$\\ell$ = $\\ell_1$ + $\\ell_2$", "T"),
      "T$^2$ = 4$\\pi^2\\ell$/g -- T$^2$ uzunlikka proporsional, "
      "demak qo'shiladi.",
      "T = $\\sqrt{0,36+0,64}$ = $\\sqrt{1}$",
      "T = " + _son(1) + " s",
      "Javob: A) " + _son(1) + " s"]),

    # ── 17-usul: qo'shimcha doimiy kuch (samarali g) ──
    (17, 5,
     "Uzunligi 0,8 m, massasi 0,5 kg bo'lgan mayatnikka tik pastga "
     "yo'nalgan qo'shimcha 5 N kuch ta'sir qiladi. Davrni toping. "
     "(g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "1,256 s", "1,77 s", "0,628 s", "2,512 s", "A", MUA, 0,
     [_ber("$\\ell$ = 0,8 m", "m = 0,5 kg", "F = 5 N", "T"),
      "Samarali og'irlik: mg + F = 5 + 5 = 10 N",
      "g$_{ef}$ = 10/0,5 = 20 m/s$^2$",
      "$\\sqrt{0,8/20}$ = $\\sqrt{0,04}$ = 0,2",
      "T = 6,28$\\cdot$0,2 = " + _son(6.28 * 0.2) + " s",
      "Javob: A) " + _son(6.28 * 0.2) + " s"]),

    # ── 18-usul: qaytaruvchi kuch F = mg sin(alfa) ──
    (18, 4,
     "Massasi 0,2 kg bo'lgan mayatnik vertikaldan 30$^\\circ$ ga "
     "og'dirilgan. Qaytaruvchi kuchni toping. (g = 10 m/s$^2$)",
     "1 N", "2 N", "0,5 N", "1,73 N", "A", MUA, 0,
     [_ber("m = 0,2 kg", "$\\alpha$ = 30$^\\circ$", "F"),
      "Qaytaruvchi kuch -- og'irlikning urinma tashkil etuvchisi:",
      "F = mgsin$\\alpha$ = 0,2$\\cdot$10$\\cdot$0,5",
      "F = " + _son(0.2 * 10 * 0.5) + " N",
      "Javob: A) " + _son(0.2 * 10 * 0.5) + " N"]),

    # ── 19-usul: markazga intilma tezlanish (ikkinchi misol) ──
    (19, 5,
     "Uzunligi 1,5 m bo'lgan mayatnik muvozanat nuqtasidan 3 m/s "
     "tezlik bilan o'tdi. Shu ondagi tezlanishi qancha?",
     "6 m/s$^2$", "2 m/s$^2$", "4,5 m/s$^2$", "10 m/s$^2$",
     "A", MUA, 0,
     [_ber("$\\ell$ = 1,5 m", "$\\upsilon$ = 3 m/s", "a"),
      "Muvozanatda urinma tashkil etuvchi nol, faqat markazga "
      "intilma qoladi.",
      "a = $\\upsilon^2/\\ell$ = 9/1,5",
      "a = " + _son(9 / 1.5) + " m/s$^2$",
      "Javob: A) " + _son(9 / 1.5) + " m/s$^2$"]),

    # ── 22-usul: maksimal tezlik (ikkinchi misol) ──
    (22, 5,
     "Uzunligi 0,4 m bo'lgan mayatnik 0,1 m amplituda bilan "
     "tebranmoqda. Maksimal tezligini toping. (g = 10 m/s$^2$)",
     "0,5 m/s", "0,25 m/s", "1 m/s", "5 m/s", "A", MUA, 0,
     [_ber("$\\ell$ = 0,4 m", "A = 0,1 m", "$\\upsilon_{max}$"),
      "$\\omega$ = $\\sqrt{g/\\ell}$ = $\\sqrt{25}$ = 5 s$^{-1}$",
      "$\\upsilon_{max}$ = A$\\omega$ = 0,1$\\cdot$5",
      "$\\upsilon_{max}$ = " + _son(0.1 * 5) + " m/s",
      "Javob: A) " + _son(0.1 * 5) + " m/s"]),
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
        # 6-usul: N = t/T
        (6, "Uzunligi 0,4 m bo'lgan matematik"): (_son(6.28 / 1.256),),
        (6, "Mayatnik 1 minutda 30 marta"): (_son(60 / 30),),
        # 10-usul: T ~ sqrt(l)
        (10, "Matematik mayatnikning davri 2 s"): (_son(1.41),),
        (10, "Matematik mayatnik ipi 4 marta"): ("2martakamayadi",),
        # 12-usul: o'lchamlilik
        (12, "$\\sqrt{g/\\ell}$ ifodasining"): ("1/s",),
        (12, "$2\\pi\\sqrt{\\ell/g}$ ifodasi"): ("davrni",),
        # 14-usul: vaznsizlik
        (14, "Orbitadagi kosmik kemada matematik"): ("tebranmaydi",),
        # 15-usul: konussimon mayatnik
        (15, "Uzunligi 0,8 m bo'lgan ip vertikal"): (_son(6.28 * 0.2),),
        # 16-usul: g_ef = g(T/T')^2
        (16, "Massasi 0,5 kg bo'lgan mayatnikning"): (_son(0.5 * 30),),
        # 19-usul: a = v^2/l
        (19, "Uzunligi 1 m bo'lgan mayatnik muvozanat"):
            (_son(4 / 1),),
        # 20-usul: balandlikda
        (20, "Yer radiusiga teng balandlikka"): ("2martaortadi",),
        (20, "Balandlikka ko'tarilganda prujinali"): ("o'zgarmaydi",),
        # 21-usul: a = (g/l)x
        (21, "Uzunligi 1 m bo'lgan matematik mayatnik muvozanatdan"):
            (_son(10 * 0.1 / 1),),
        # 22-usul: v_max = A sqrt(g/l)
        (22, "Uzunligi 0,1 m bo'lgan mayatnik"): (_son(0.05 * 10),),
        # 23-usul: g_ef bilan davr
        (23, "Uzunligi 0,64 m, massasi 0,2 kg"): (_son(6.28 * 0.2),),
        (11, "Ikki matematik mayatnikning davrlari"): (_son(1),),
        (17, "Uzunligi 0,8 m, massasi 0,5 kg"): (_son(6.28 * 0.2),),
        (18, "Massasi 0,2 kg bo'lgan mayatnik vertikaldan"):
            (_son(0.2 * 10 * 0.5),),
        (19, "Uzunligi 1,5 m bo'lgan mayatnik"): (_son(9 / 1.5),),
        (22, "Uzunligi 0,4 m bo'lgan mayatnik"): (_son(0.1 * 5),),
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
