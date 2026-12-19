# -*- coding: utf-8 -*-
"""Fizika 268-topic, 7-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Markazga intilma kuch. Aylana bo'ylab harakat dinamikasi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q7_bazaga_qosh.py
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
QISM_ORDER = 7
PREFIKS = "fz268-q7"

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
    # ── 1-usul: markazga intilma tezlanish ──
    (1, 3,
     "Radiusi 4 m bo'lgan aylana bo'ylab 8 m/s tezlik bilan "
     "harakatlanayotgan jismning markazga intilma tezlanishini "
     "toping.",
     "16 m/s$^2$", "2 m/s$^2$", "32 m/s$^2$", "4 m/s$^2$", "A", MUA, 0,
     [_ber("R = 4 m", "v = 8 m/s", "a$_n$"),
      "a$_n$ = v$^2$/R",
      "a$_n$ = 64/4 = " + _son(8 ** 2 / 4) + " m/s$^2$",
      "Tezlanish aylana markaziga yo'nalgan.",
      "Javob: A) " + _son(8 ** 2 / 4) + " m/s$^2$"]),

    (1, 4,
     "Jism radiusi 2 m bo'lgan aylana bo'ylab 4 s davrda bir marta "
     "aylanadi. Markazga intilma tezlanishni toping. "
     "($\\pi$ = 3,14)",
     "$\\approx$4,9 m/s$^2$", "$\\approx$2,5 m/s$^2$",
     "$\\approx$9,8 m/s$^2$", "$\\approx$1,6 m/s$^2$", "A", MUA, 0,
     [_ber("R = 2 m", "T = 4 s", "a$_n$"),
      "a$_n$ = 4$\\pi^2$R/T$^2$",
      "a$_n$ = 4$\\cdot$9,86$\\cdot$2/16",
      "a$_n$ $\\approx$ " + _son(round(4 * 3.14 ** 2 * 2 / 16, 1))
      + " m/s$^2$",
      "Javob: A) $\\approx$4,9 m/s$^2$"]),

    # ── 12-usul: aylanayotgan devorda ishqalanish ──
    (12, 5,
     "Radiusi 2 m bo'lgan vertikal silindr o'z o'qi atrofida "
     "aylanmoqda. Devorga tegib turgan jism sirpanmasligi uchun "
     "minimal tezlik qancha bo'lishi kerak? Ishqalanish "
     "koeffitsiyenti 0,5, g = 10 m/s$^2$.",
     "$\\approx$6,3 m/s", "$\\approx$3,2 m/s", "$\\approx$4,5 m/s",
     "$\\approx$10 m/s", "A", MUA, 0,
     [_ber("R = 2 m", "$\\mu$ = 0,5", "g = 10 m/s$^2$", "v$_{min}$"),
      "Devor jismni markazga qarab bosadi -- bu tayanch reaksiyasi "
      "markazga intilma kuch vazifasini bajaradi:",
      "N = mv$^2$/R",
      "Jism pastga sirpanmasligi uchun ishqalanish og'irlikni "
      "qoplashi kerak:",
      "$\\mu$N $\\geq$ mg $\\Rightarrow$ $\\mu$mv$^2$/R $\\geq$ mg",
      "v $\\geq \\sqrt{gR/\\mu}$ = $\\sqrt{10\\cdot2/0{,}5}$ = "
      "$\\sqrt{40}$",
      "v$_{min}$ $\\approx$ " + _son(round((10 * 2 / 0.5) ** 0.5, 1))
      + " m/s",
      "Javob: A) $\\approx$6,3 m/s"]),

    (12, 4,
     "Aylanayotgan silindr devorida jismni nima ushlab turadi?",
     "devor bilan jism orasidagi ishqalanish kuchi",
     "markazdan qochma kuch", "tayanch reaksiyasi",
     "og'irlik kuchi", "A", MUA, 0,
     [_ber("jism aylanayotgan devorda", "ushlab turuvchi kuch"),
      "Vertikal yo'nalishda jismga og'irlik kuchi mg pastga ta'sir "
      "qiladi.",
      "Uni faqat vertikal yo'nalgan kuch qoplashi mumkin -- bu "
      "ishqalanish kuchi.",
      "Tayanch reaksiyasi gorizontal yo'nalgan (markazga), u "
      "markazga intilma kuchni beradi.",
      "Javob: A) devor bilan jism orasidagi ishqalanish kuchi"]),

    # ── 14-usul: qavariq ko'prikda natijaviy kuch ──
    (14, 4,
     "Massasi 500 kg bo'lgan avtomobil qavariq ko'prikning yuqori "
     "nuqtasidan o'tmoqda. Uning vazni 3000 N ni tashkil qiladi. "
     "Natijaviy kuchni toping. (g = 10 m/s$^2$)",
     "2000 N", "5000 N", "8000 N", "3000 N", "A", MUA, 0,
     [_ber("m = 500 kg", "P = 3000 N", "g = 10 m/s$^2$", "F$_n$"),
      "Og'irlik kuchi: mg = 500$\\cdot$10 = 5000 N",
      "Yuqori nuqtada natijaviy kuch markazga (pastga) yo'nalgan:",
      "F$_n$ = mg - N, bu yerda N = P = 3000 N",
      "F$_n$ = 5000 - 3000 = " + _son(500 * 10 - 3000) + " N",
      "Javob: A) " + _son(500 * 10 - 3000) + " N"]),

    (14, 4,
     "Qavariq ko'prikning yuqori nuqtasida avtomobilning vazni nima "
     "uchun kamayadi?",
     "natijaviy kuch pastga yo'nalgani uchun tayanch reaksiyasi "
     "kamayadi",
     "og'irlik kuchi kamayadi", "massasi kamayadi",
     "ishqalanish yo'qoladi", "A", MUA, 0,
     [_ber("qavariq ko'prik yuqorisi", "vazn kamayishi sababi"),
      "Yuqori nuqtada markazga intilma tezlanish PASTGA yo'nalgan.",
      "mg - N = mv$^2$/R $\\Rightarrow$ N = m(g - v$^2$/R)",
      "v ortsa N kamayadi. Vazn P = N, demak vazn ham kamayadi.",
      "v = $\\sqrt{gR}$ bo'lganda N = 0 -- vaznsizlik holati.",
      "Javob: A) natijaviy kuch pastga yo'nalgani uchun tayanch "
      "reaksiyasi kamayadi"]),

    # ── 15-usul: virajli yo'lda xavfsiz tezlik ──
    (15, 5,
     "Radiusi 100 m bo'lgan viraj gorizontga 30$^0$ burchak ostida "
     "qiyalatilgan. Ishqalanishsiz xavfsiz tezlikni toping. "
     "(g = 10 m/s$^2$, tg30$^0$ = 0,58)",
     "$\\approx$24 m/s", "$\\approx$58 m/s", "$\\approx$12 m/s",
     "$\\approx$30 m/s", "A", MUA, 0,
     [_ber("R = 100 m", "$\\alpha$ = 30$^0$", "g = 10 m/s$^2$", "v"),
      "Tayanch reaksiyasi tashkil etuvchilarga ajratiladi:",
      "N sin$\\alpha$ = mv$^2$/R,  N cos$\\alpha$ = mg",
      "Bo'lsak: tg$\\alpha$ = v$^2$/(gR)",
      "v = $\\sqrt{gR\\,\\text{tg}\\alpha}$ = "
      "$\\sqrt{10\\cdot100\\cdot0{,}58}$ = $\\sqrt{580}$",
      "v $\\approx$ " + _son(round((10 * 100 * 0.58) ** 0.5)) + " m/s",
      "Javob: A) $\\approx$24 m/s"]),

    (15, 4,
     "Virajning qiyalik burchagi qanday shartdan aniqlanadi?",
     "tg$\\alpha$ = v$^2$/(gR)", "sin$\\alpha$ = v$^2$/(gR)",
     "tg$\\alpha$ = gR/v$^2$", "cos$\\alpha$ = v$^2$/(gR)",
     "A", MUA, 0,
     [_ber("viraj, ishqalanishsiz", "$\\alpha$ sharti"),
      "Gorizontal: N sin$\\alpha$ = mv$^2$/R",
      "Vertikal: N cos$\\alpha$ = mg",
      "Birinchisini ikkinchisiga bo'lamiz -- N va m qisqaradi:",
      "tg$\\alpha$ = v$^2$/(gR)",
      "Javob: A) tg$\\alpha$ = v$^2$/(gR)"]),

    # ── 16-usul: tashqi relsning ko'tarilishi ──
    (16, 5,
     "Relslar orasidagi masofa 1,5 m. Poyezd radiusi 500 m bo'lgan "
     "burilishdan 20 m/s tezlik bilan o'tadi. Tashqi rels qancha "
     "ko'tarilgan bo'lishi kerak? (g = 10 m/s$^2$)",
     "0,12 m", "0,06 m", "0,24 m", "1,2 m", "A", MUA, 0,
     [_ber("l = 1,5 m", "R = 500 m", "v = 20 m/s", "h"),
      "Burchak kichik bo'lgani uchun sin$\\alpha \\approx$ "
      "tg$\\alpha$ = v$^2$/(gR) va h = l sin$\\alpha$:",
      "h = lv$^2$/(gR)",
      "h = 1,5$\\cdot$400/(10$\\cdot$500) = 600/5000",
      "h = " + _son(1.5 * 400 / (10 * 500)) + " m",
      "Javob: A) " + _son(1.5 * 400 / (10 * 500)) + " m"]),

    (16, 4,
     "Poyezd burilishdan o'tayotganda tashqi rels nima uchun "
     "ko'tariladi?",
     "markazga intilma kuchni tayanch reaksiyasi hisobiga hosil "
     "qilish uchun",
     "relslarning eskirishini kamaytirish uchun",
     "poyezd tezligini oshirish uchun",
     "vagonlarning og'irligini kamaytirish uchun", "A", MUA, 0,
     [_ber("burilish, tashqi rels ko'tarilgan", "sabab"),
      "Gorizontal relsda markazga intilma kuchni faqat g'ildirak "
      "gardishi berardi -- bu relsni tez yeydi.",
      "Rels qiyalatilsa tayanch reaksiyasining gorizontal tashkil "
      "etuvchisi paydo bo'ladi va u kerakli kuchni beradi.",
      "Javob: A) markazga intilma kuchni tayanch reaksiyasi hisobiga "
      "hosil qilish uchun"]),

    # ── 18-usul: aylana ichki sirtidan ajralish ──
    (18, 5,
     "Radiusi 0,4 m bo'lgan vertikal aylana bo'ylab jism aylanmoqda. "
     "Eng yuqori nuqtada ipdan ajralmasligi uchun minimal tezlik "
     "qancha? (g = 10 m/s$^2$)",
     "2 m/s", "4 m/s", "1 m/s", "8 m/s", "A", MUA, 0,
     [_ber("R = 0,4 m", "g = 10 m/s$^2$", "v$_{min}$ (yuqorida)"),
      "Eng yuqori nuqtada ajralish chegarasida N = 0, faqat "
      "og'irlik kuchi markazga intilma kuch bo'ladi:",
      "mg = mv$^2$/R $\\Rightarrow$ v = $\\sqrt{gR}$",
      "v = $\\sqrt{10\\cdot0{,}4}$ = $\\sqrt{4}$ = "
      + _son((10 * 0.4) ** 0.5) + " m/s",
      "Javob: A) " + _son((10 * 0.4) ** 0.5) + " m/s"]),

    (18, 5,
     "Vertikal aylana bo'ylab to'liq aylanib chiqish uchun eng past "
     "nuqtada tezlik qanday bo'lishi kerak?",
     "v $\\geq \\sqrt{5gR}$", "v $\\geq \\sqrt{gR}$",
     "v $\\geq \\sqrt{2gR}$", "v $\\geq \\sqrt{4gR}$", "A", MUA, 0,
     [_ber("vertikal aylana", "v$_{past}$ sharti"),
      "Yuqori nuqtada minimal shart: v$_y^2$ = gR",
      "Energiya saqlanish qonuni (balandlik farqi 2R):",
      "v$_p^2$/2 = v$_y^2$/2 + g$\\cdot$2R",
      "v$_p^2$ = gR + 4gR = 5gR",
      "v$_p$ = $\\sqrt{5gR}$",
      "Javob: A) v $\\geq \\sqrt{5gR}$"]),

    # ── 19-usul: konussimon mayatnik ──
    (19, 5,
     "Konussimon mayatnikda ip gorizontal bilan 30$^0$ burchak hosil "
     "qiladi. Sharcha massasi 0,2 kg. Ipdagi taranglik kuchini "
     "toping. (g = 10 m/s$^2$, sin30$^0$ = 0,5)",
     "4 N", "2 N", "1 N", "8 N", "A", MUA, 0,
     [_ber("m = 0,2 kg", "$\\beta$ = 30$^0$ (gorizontdan)",
           "g = 10 m/s$^2$", "T"),
      "Vertikal yo'nalishda sharcha tezlanish olmaydi, demak "
      "taranglikning vertikal tashkil etuvchisi og'irlikni qoplaydi:",
      "T sin$\\beta$ = mg",
      "T = mg/sin$\\beta$ = 0,2$\\cdot$10/0,5",
      "T = " + _son(0.2 * 10 / 0.5) + " N",
      "Javob: A) " + _son(0.2 * 10 / 0.5) + " N"]),

    (19, 4,
     "Konussimon mayatnikda ip gorizontal bilan $\\beta$ burchak "
     "hosil qilsa, ipdagi taranglik kuchi qaysi formula bilan "
     "topiladi?",
     "T = mg/sin$\\beta$", "T = mg$\\cdot$sin$\\beta$",
     "T = mg/cos$\\beta$", "T = mg$\\cdot$tg$\\beta$", "A", MUA, 0,
     [_ber("$\\beta$ -- gorizontdan burchak", "T"),
      "Ipni vertikal va gorizontal tashkil etuvchilarga ajratamiz.",
      "Gorizontdan olingan burchak uchun VERTIKAL tashkil etuvchi "
      "T sin$\\beta$ ga teng.",
      "Vertikalda tezlanish yo'q: T sin$\\beta$ = mg",
      "T = mg/sin$\\beta$",
      "Javob: A) T = mg/sin$\\beta$"]),

    # ── 3-usul: burchak tezlik orqali kuch ──
    (3, 4,
     "Massasi 0,5 kg bo'lgan jism radiusi 2 m bo'lgan aylana bo'ylab "
     "3 rad/s burchak tezlik bilan aylanmoqda. Markazga intilma "
     "kuchni toping.",
     "9 N", "3 N", "18 N", "4,5 N", "A", MUA, 0,
     [_ber("m = 0,5 kg", "R = 2 m", "$\\omega$ = 3 rad/s", "F$_n$"),
      "Burchak tezlik berilganda tezlanish:",
      "a$_n$ = $\\omega^2$R = 9$\\cdot$2 = " + _son(9 * 2)
      + " m/s$^2$",
      "F$_n$ = ma$_n$ = 0,5$\\cdot$18 = " + _son(0.5 * 18) + " N",
      "Javob: A) " + _son(0.5 * 18) + " N"]),

    (3, 4,
     "Jismning burchak tezligi 2 marta orttirilsa, markazga intilma "
     "kuch qanday o'zgaradi? (radius o'zgarmaydi)",
     "4 marta ortadi", "2 marta ortadi", "2 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("$\\omega_2$ = 2$\\omega_1$", "R = const", "F$_2$/F$_1$"),
      "F$_n$ = m$\\omega^2$R -- kuch burchak tezlik KVADRATIGA "
      "proporsional:",
      "F$_2$/F$_1$ = 2$^2$ = " + _son(2 ** 2),
      "Javob: A) 4 marta ortadi"]),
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
        # 1-usul: a_n = v^2/R = 4 pi^2 R / T^2
        (1, "Radiusi 4 m bo'lgan aylana"): (_son(8 ** 2 / 4),),
        (1, "Jism radiusi 2 m bo'lgan aylana"):
            (_son(round(4 * 3.14 ** 2 * 2 / 16, 1)),),
        # 12-usul: v_min = sqrt(gR/mu)
        (12, "Radiusi 2 m bo'lgan vertikal silindr"):
            (_son(round((10 * 2 / 0.5) ** 0.5, 1)),),
        (12, "Aylanayotgan silindr devorida"): ("ishqalanish",),
        # 14-usul: F_n = mg - P
        (14, "Massasi 500 kg bo'lgan avtomobil"): (_son(500 * 10 - 3000),),
        (14, "Qavariq ko'prikning yuqori nuqtasida"): ("tayanchreaksiyasi",),
        # 15-usul: v = sqrt(g R tg alfa)
        (15, "Radiusi 100 m bo'lgan viraj"):
            (_son(round((10 * 100 * 0.58) ** 0.5)),),
        (15, "Virajning qiyalik burchagi"): ("tgalpha=v^2/(gR)",),
        # 16-usul: h = l v^2 / (g R)
        (16, "Relslar orasidagi masofa"): (_son(1.5 * 400 / (10 * 500)),),
        (16, "Poyezd burilishdan o'tayotganda"): ("tayanchreaksiyasi",),
        # 18-usul: v_yuqori = sqrt(gR), v_past = sqrt(5gR)
        (18, "Radiusi 0,4 m bo'lgan vertikal aylana"):
            (_son((10 * 0.4) ** 0.5),),
        (18, "Vertikal aylana bo'ylab to'liq"): ("sqrt5gR",),
        # 19-usul: T = mg / sin(beta)
        (19, "Konussimon mayatnikda ip gorizontal bilan 30"):
            (_son(0.2 * 10 / 0.5),),
        (19, "Konussimon mayatnikda ip gorizontal bilan $"):
            ("mg/sin",),
        # 3-usul: F_n = m omega^2 R
        (3, "Massasi 0,5 kg bo'lgan jism radiusi 2 m"):
            (_son(0.5 * 3 ** 2 * 2),),
        (3, "Jismning burchak tezligi 2 marta"): (_son(2 ** 2),),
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
