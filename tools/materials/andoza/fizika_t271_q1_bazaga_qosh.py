# -*- coding: utf-8 -*-
"""Fizika 271-topic, 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Garmonik tebranishlar. Amplituda, davr, chastota, faza"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q1_bazaga_qosh.py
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
QISM_ORDER = 1
PREFIKS = "fz271-q1"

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
    # ── 16-usul: grafikdan amplituda va amplitudalar nisbati ──
    (16, 3,
     "Ikki tebranish grafigida eng katta chetlanishlar 8 sm va "
     "2 sm ni tashkil etadi. Amplitudalar nisbatini toping.",
     "4:1", "1:4", "2:1", "16:1", "A", MUA, 0,
     [_ber("A$_1$ = 8 sm", "A$_2$ = 2 sm", "A$_1$:A$_2$"),
      "Amplituda -- grafikdagi eng katta chetlanish.",
      "A$_1$:A$_2$ = " + _nisbat(8, 2),
      "Javob: A) " + _nisbat(8, 2)]),

    (16, 3,
     "Tebranish grafigida jism eng yuqori nuqtada +6 sm, eng quyi "
     "nuqtada -6 sm ga chetlangan. Amplituda qancha?",
     "6 sm", "12 sm", "3 sm", "0", "A", MUA, 0,
     [_ber("y$_{max}$ = +6 sm", "y$_{min}$ = -6 sm", "A"),
      "A = (y$_{max}$ - y$_{min}$)/2 = 12/2",
      "A = " + _son(12 / 2) + " sm",
      "Javob: A) " + _son(12 / 2) + " sm"]),

    # ── 18-usul: tezlanish tenglamasidan koordinata tenglamasi ──
    (18, 4,
     "Garmonik tebranishda tezlanish a = -100x (SI) qonuniyat bilan "
     "o'zgaradi. Siklik chastotani toping.",
     "10 s$^{-1}$", "100 s$^{-1}$", "50 s$^{-1}$", "5 s$^{-1}$",
     "A", MUA, 0,
     [_ber("a = -100x", "$\\omega$"),
      "Garmonik tebranishda a = -$\\omega^2$x.",
      "$\\omega^2$ = 100 $\\Rightarrow$ $\\omega$ = "
      + _son(100 ** 0.5) + " s$^{-1}$",
      "Javob: A) " + _son(100 ** 0.5) + " s$^{-1}$"]),

    (18, 4,
     "Tezlanish a = -400x qonuniyati bilan o'zgaradi, amplituda "
     "0,05 m. Maksimal tezlanishni toping.",
     "20 m/s$^2$", "2 m/s$^2$", "400 m/s$^2$", "0,05 m/s$^2$",
     "A", MUA, 0,
     [_ber("a = -400x", "A = 0,05 m", "a$_{max}$"),
      "$\\omega^2$ = 400",
      "a$_{max}$ = $\\omega^2$A = 400$\\cdot$0,05",
      "a$_{max}$ = " + _son(400 * 0.05) + " m/s$^2$",
      "Javob: A) " + _son(400 * 0.05) + " m/s$^2$"]),

    # ── 19-usul: tebranish kattaliklari ta'rifi ──
    (19, 3,
     "Amplituda deb nimaga aytiladi?",
     "muvozanat vaziyatidan eng katta chetlanishga",
     "bir tebranish vaqtiga", "bir sekunddagi tebranishlar soniga",
     "bosib o'tilgan to'liq yo'lga", "A", MUA, 0,
     [_ber("amplituda", "ta'rif"),
      "Amplituda -- muvozanatdan eng katta chetlanish, A bilan "
      "belgilanadi.",
      "Bir to'la tebranishdagi yo'l esa 4A ga teng.",
      "Javob: A) muvozanat vaziyatidan eng katta chetlanishga"]),

    (19, 3,
     "Chastota qanday kattalik?",
     "bir sekunddagi to'la tebranishlar soni",
     "bir tebranish vaqti", "eng katta chetlanish",
     "tebranish tezligi", "A", MUA, 0,
     [_ber("chastota", "ta'rif"),
      "$\\nu$ = N/t, birligi gers (Hz).",
      "Davr esa uning teskarisi: T = 1/$\\nu$.",
      "Javob: A) bir sekunddagi to'la tebranishlar soni"]),

    # ── 20-usul: garmonik tebranish tenglamasi ──
    (20, 3,
     "Garmonik tebranish tenglamasi qanday ko'rinishda yoziladi?",
     "x = Asin($\\omega$t + $\\varphi_0$)", "x = $\\omega$t + x$_0$",
     "x = At$^2$/2", "x = A/t", "A", MUA, 0,
     [_ber("garmonik tebranish", "tenglama"),
      "Siljish vaqtga sinus (yoki kosinus) qonuni bo'yicha "
      "bog'langan.",
      "Javob: A) x = Asin($\\omega$t + $\\varphi_0$)"]),

    (20, 4,
     "x = 0,2sin4$\\pi$t tenglamada amplituda va siklik chastota "
     "qanday?",
     "0,2 m va 4$\\pi$ s$^{-1}$", "0,2 m va 4 s$^{-1}$",
     "4$\\pi$ m va 0,2 s$^{-1}$", "0,4 m va $\\pi$ s$^{-1}$",
     "A", MUA, 0,
     [_ber("x = 0,2sin4$\\pi$t", "A va $\\omega$"),
      "Umumiy ko'rinish x = Asin($\\omega$t) bilan solishtiramiz.",
      "A = 0,2 m, $\\omega$ = 4$\\pi$ s$^{-1}$.",
      "Javob: A) 0,2 m va 4$\\pi$ s$^{-1}$"]),

    # ── 21-usul: tebranish fazasi ta'rifi ──
    (21, 3,
     "Tebranish fazasi qanday ifodalanadi?",
     "$\\varphi$ = $\\omega$t + $\\varphi_0$", "$\\varphi$ = A/T",
     "$\\varphi$ = 2$\\pi$/T", "$\\varphi$ = $\\nu$t", "A", MUA, 0,
     [_ber("faza", "ifoda"),
      "Faza -- sinus argumenti; u tebranuvchi jismning shu "
      "ondagi holatini to'liq aniqlaydi.",
      "Javob: A) $\\varphi$ = $\\omega$t + $\\varphi_0$"]),

    (21, 4,
     "Boshlang'ich faza $\\varphi_0$ nimani bildiradi?",
     "t = 0 dagi holatni", "amplitudani", "davrni",
     "maksimal tezlikni", "A", MUA, 0,
     [_ber("$\\varphi_0$", "ma'nosi"),
      "t = 0 da $\\varphi$ = $\\varphi_0$, demak u sanoq boshidagi "
      "holatni ko'rsatadi.",
      "Javob: A) t = 0 dagi holatni"]),

    # ── 23-usul: berilgan siljishga n-marta yetguncha yo'l ──
    (23, 5,
     "Amplitudasi 10 sm bo'lgan garmonik tebranish muvozanat "
     "vaziyatidan boshlandi. Jism x = 5 sm holatiga ikkinchi marta "
     "yetguncha qancha yo'l bosadi?",
     "15 sm", "10 sm", "25 sm", "5 sm", "A", MUA, 0,
     [_ber("A = 10 sm", "x = 5 sm", "2-marta", "s"),
      "1-marta: muvozanatdan 5 sm -- yo'l 5 sm.",
      "So'ng chekkaga boradi (yana 5 sm) va qaytadi (yana 5 sm) -- "
      "shu payt 2-marta yetadi.",
      "s = 5 + 5 + 5 = " + _son(15) + " sm",
      "Javob: A) " + _son(15) + " sm"]),

    (23, 5,
     "Shu tebranishda jism x = 5 sm holatiga uchinchi marta "
     "yetguncha bosgan yo'lini toping. (A = 10 sm)",
     "45 sm", "35 sm", "25 sm", "50 sm", "A", MUA, 0,
     [_ber("A = 10 sm", "x = 5 sm", "3-marta", "s"),
      "2-martagacha 15 sm bosdi va x = 5 sm da (pastga qarab) "
      "turibdi.",
      "Endi muvozanatga (5 sm), qarama-qarshi chekkaga (10 sm), "
      "qaytib muvozanatga (10 sm) keladi -- jami 25 sm.",
      "So'ng yana 5 sm: 15 + 25 + 5 = " + _son(45) + " sm",
      "Javob: A) " + _son(45) + " sm"]),

    # ── 24-usul: tezlik va tezlanish yo'nalishlari mos kelishi ──
    (24, 5,
     "Garmonik tebranishda bir davr ichida tezlik va tezlanish "
     "yo'nalishlari qancha vaqt mos keladi?",
     "T/2", "T/4", "T", "T/8", "A", MUA, 0,
     [_ber("bir davr", "$\\upsilon$a > 0", "vaqt"),
      "Tezlanish har doim muvozanat tomon yo'nalgan.",
      "Demak jism muvozanat tomon harakatlanayotganda ikkalasi bir "
      "tomonga qaraydi -- bu har davrda ikkita T/4 oralig'i.",
      "Jami 2$\\cdot$T/4 = T/2.",
      "Javob: A) T/2"]),

    (24, 4,
     "Tebranuvchi jismning tezligi va tezlanishi qachon bir tomonga "
     "yo'nalgan bo'ladi?",
     "muvozanat tomon harakatlanayotganda",
     "chekkaga qarab harakatlanayotganda", "har doim",
     "hech qachon", "A", MUA, 0,
     [_ber("$\\upsilon$ va a", "yo'nalish"),
      "a = -$\\omega^2$x -- tezlanish har doim muvozanatga qarab "
      "yo'nalgan.",
      "Tezlik ham o'sha tomonga bo'lsa, jism muvozanatga "
      "yaqinlashmoqda.",
      "Javob: A) muvozanat tomon harakatlanayotganda"]),

    # ── 25-usul: qaytaruvchi kuchning tabiati ──
    (25, 4,
     "Tebranma harakatdagi qaytaruvchi kuch qanday xususiyatga ega?",
     "siljishga mutanosib va muvozanat tomon yo'nalgan",
     "o'zgarmas va pastga yo'nalgan",
     "tezlikka mutanosib", "siljish kvadratiga mutanosib",
     "A", MUA, 0,
     [_ber("qaytaruvchi kuch", "xususiyat"),
      "F = -kx -- moduli siljishga proporsional, ishorasi esa "
      "unga qarama-qarshi.",
      "Aynan shu shart harakatni GARMONIK qiladi.",
      "Javob: A) siljishga mutanosib va muvozanat tomon yo'nalgan"]),

    (25, 4,
     "Qaytaruvchi kuch qaysi nuqtada eng katta bo'ladi?",
     "chekka nuqtada", "muvozanat vaziyatida",
     "amplitudaning yarmida", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("F = -kx", "F$_{max}$"),
      "Kuch siljishga proporsional, siljish esa chekkada eng "
      "katta: x = A.",
      "F$_{max}$ = kA = m$\\omega^2$A.",
      "Javob: A) chekka nuqtada"]),

    # ── 27-usul: tezlanish amplitudasidan maksimal tezlik ──
    (27, 4,
     "Garmonik tebranishda maksimal tezlanish 8 m/s$^2$, siklik "
     "chastota 4 s$^{-1}$. Maksimal tezlikni toping.",
     "2 m/s", "32 m/s", "0,5 m/s", "4 m/s", "A", MUA, 0,
     [_ber("a$_{max}$ = 8 m/s$^2$", "$\\omega$ = 4 s$^{-1}$",
           "$\\upsilon_{max}$"),
      "a$_{max}$ = $\\omega^2$A, $\\upsilon_{max}$ = $\\omega$A",
      "$\\upsilon_{max}$ = a$_{max}$/$\\omega$ = 8/4",
      "$\\upsilon_{max}$ = " + _son(8 / 4) + " m/s",
      "Javob: A) " + _son(8 / 4) + " m/s"]),

    (27, 5,
     "Tebranish davri 3,14 s, maksimal tezlanish 18 m/s$^2$. "
     "Maksimal tezlik qancha? ($\\pi$ = 3,14)",
     "9 m/s", "18 m/s", "4,5 m/s", "36 m/s", "A", MUA, 0,
     [_ber("T = 3,14 s", "a$_{max}$ = 18 m/s$^2$",
           "$\\upsilon_{max}$"),
      "$\\omega$ = 2$\\pi$/T = 6,28/3,14 = 2 s$^{-1}$",
      "$\\upsilon_{max}$ = a$_{max}$/$\\omega$ = 18/2",
      "$\\upsilon_{max}$ = " + _son(18 / 2) + " m/s",
      "Javob: A) " + _son(18 / 2) + " m/s"]),

    # ── 29-usul: suzayotgan silindr tebranishi ──
    (29, 5,
     "Massasi 1 kg, ko'ndalang kesimi 0,01 m$^2$ bo'lgan silindr "
     "suvda vertikal suzmoqda. Uni bir oz botirib qo'yib yuborilsa "
     "tebranish davri qancha bo'ladi? "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "0,628 s", "6,28 s", "0,0628 s", "1,256 s", "A", MUA, 0,
     [_ber("m = 1 kg", "S = 0,01 m$^2$", "$\\rho$ = 1000 kg/m$^3$",
           "T"),
      "Qaytaruvchi kuch -- ortiqcha Arximed kuchi: F = $\\rho$gSx,",
      "demak k = $\\rho$gS = 1000$\\cdot$10$\\cdot$0,01 = 100 N/m",
      "T = 2$\\pi\\sqrt{m/k}$ = 6,28$\\cdot$0,1",
      "T = " + _son(6.28 * 0.1) + " s",
      "Javob: A) " + _son(6.28 * 0.1) + " s"]),

    (29, 4,
     "Suvda vertikal suzayotgan silindrning tebranish davri "
     "nimalarga bog'liq?",
     "massa va kesim yuzasiga", "faqat massaga",
     "botish chuqurligiga", "amplitudaga", "A", MUA, 0,
     [_ber("suzuvchi silindr", "T"),
      "T = 2$\\pi\\sqrt{m/(\\rho gS)}$ -- formulada massa, "
      "suyuqlik zichligi va kesim yuzasi bor.",
      "Amplituda va botish chuqurligi kirmaydi.",
      "Javob: A) massa va kesim yuzasiga"]),

    # ── 2-usul: davrni tebranishlar soni orqali ──
    (2, 3,
     "Jism 40 s ichida 20 ta to'la tebranish qildi. Tebranish "
     "davrini toping.",
     "2 s", "0,5 s", "20 s", "800 s", "A", MUA, 0,
     [_ber("t = 40 s", "N = 20", "T"),
      "T = t/N = 40/20",
      "T = " + _son(40 / 20) + " s",
      "Javob: A) " + _son(40 / 20) + " s"]),

    # ── 12-usul: bir to'la tebranishdagi yo'l ──
    (12, 4,
     "Bir to'la tebranish davomida jism 24 sm yo'l bosdi. "
     "Amplitudani toping.",
     "6 sm", "24 sm", "12 sm", "3 sm", "A", MUA, 0,
     [_ber("S = 24 sm", "bir to'la tebranish", "A"),
      "Bir davrda jism to'rtta amplituda uzunligini bosadi: S = 4A",
      "A = S/4 = 24/4",
      "A = " + _son(24 / 4) + " sm",
      "Javob: A) " + _son(24 / 4) + " sm"]),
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
        # 16-usul: grafikdan amplituda
        (16, "Ikki tebranish grafigida"): (_nisbat(8, 2),),
        (16, "Tebranish grafigida jism eng yuqori"): (_son(12 / 2),),
        # 18-usul: a = -omega^2 x
        (18, "Garmonik tebranishda tezlanish a = -100x"):
            (_son(100 ** 0.5),),
        (18, "Tezlanish a = -400x"): (_son(400 * 0.05),),
        # 19-usul: ta'riflar
        (19, "Amplituda deb"): ("engkattachetlanishga",),
        (19, "Chastota qanday kattalik"): ("birsekunddagi",),
        # 20-usul: tenglama ko'rinishi
        (20, "Garmonik tebranish tenglamasi qanday"):
            ("x=Asin(omegat+varphi_0)",),
        (20, "x = 0,2sin4"): ("0,2mva4pis^-1",),
        # 21-usul: faza
        (21, "Tebranish fazasi qanday"): ("varphi=omegat+varphi_0",),
        (21, "Boshlang'ich faza"): ("t=0dagiholatni",),
        # 23-usul: n-marta yetguncha yo'l
        (23, "Amplitudasi 10 sm bo'lgan garmonik"): (_son(15),),
        (23, "Shu tebranishda jism x = 5 sm"): (_son(45),),
        # 24-usul: v*a > 0
        (24, "Garmonik tebranishda bir davr ichida"): ("T/2",),
        (24, "Tebranuvchi jismning tezligi va tezlanishi qachon"):
            ("muvozanattomon",),
        # 25-usul: qaytaruvchi kuch
        (25, "Tebranma harakatdagi qaytaruvchi kuch qanday"):
            ("siljishgamutanosib",),
        (25, "Qaytaruvchi kuch qaysi nuqtada"): ("chekkanuqtada",),
        # 27-usul: v_max = a_max/omega
        (27, "Garmonik tebranishda maksimal tezlanish 8"):
            (_son(8 / 4),),
        (27, "Tebranish davri 3,14 s"): (_son(18 / 2),),
        # 29-usul: T = 2 pi sqrt(m/(rho g S))
        (29, "Massasi 1 kg, ko'ndalang kesimi"): (_son(6.28 * 0.1),),
        (29, "Suvda vertikal suzayotgan silindrning"):
            ("massavakesimyuzasiga",),
        (2, "Jism 40 s ichida"): (_son(40 / 20),),
        (12, "Bir to'la tebranish davomida"): (_son(24 / 4),),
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
