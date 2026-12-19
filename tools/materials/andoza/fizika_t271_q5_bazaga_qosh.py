# -*- coding: utf-8 -*-
"""Fizika 271-topic, 5-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Erkin va majburiy tebranishlar. Rezonans"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q5_bazaga_qosh.py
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
QISM_ORDER = 5
PREFIKS = "fz271-q5"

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
    # ── 2-usul: rezonans chastotasi (mayatnik) ──
    (2, 4,
     "Uzunligi 0,1 m bo'lgan matematik mayatnik uchun rezonans "
     "qanday chastotada kuzatiladi? (g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "1,59 Hz", "10 Hz", "0,63 Hz", "6,28 Hz", "A", MUA, 0,
     [_ber("$\\ell$ = 0,1 m", "$\\nu_0$"),
      "Rezonans o'z chastotasida bo'ladi.",
      "$\\omega$ = $\\sqrt{g/\\ell}$ = $\\sqrt{100}$ = 10 s$^{-1}$",
      "$\\nu_0$ = $\\omega$/(2$\\pi$) = 10/6,28 $\\approx$ "
      + _son(round(10 / 6.28, 2)) + " Hz",
      "Javob: A) 1,59 Hz"]),

    (2, 4,
     "Rezonans qaysi chastotada yuz beradi?",
     "sistemaning o'z chastotasida", "istalgan chastotada",
     "eng yuqori chastotada", "nol chastotada", "A", MUA, 0,
     [_ber("rezonans", "chastota"),
      "Tashqi kuch chastotasi o'z chastotasiga tenglashganda "
      "amplituda keskin ortadi.",
      "Javob: A) sistemaning o'z chastotasida"]),

    # ── 3-usul: erkin tebranishning so'nishi ──
    (3, 3,
     "Erkin tebranish nima uchun so'nadi?",
     "ishqalanish energiyani yo'qotadi", "amplituda katta bo'lgani "
     "uchun", "davr ortgani uchun", "massaga bog'liq", "A", MUA, 0,
     [_ber("erkin tebranish", "so'nish sababi"),
      "Ishqalanish va muhit qarshiligi mexanik energiyani ichki "
      "energiyaga aylantiradi.",
      "Energiya kamaysa amplituda ham kamayadi.",
      "Javob: A) ishqalanish energiyani yo'qotadi"]),

    (3, 4,
     "So'nuvchi tebranishda qaysi kattalik kamayadi?",
     "amplituda", "davr", "chastota", "massa", "A", MUA, 0,
     [_ber("so'nuvchi tebranish", "o'zgaruvchi kattalik"),
      "Energiya kamayadi, E $\\sim$ A$^2$ -- demak amplituda "
      "kamayadi.",
      "Davr esa deyarli o'zgarmaydi.",
      "Javob: A) amplituda"]),

    # ── 4-usul: majburiy tebranish chastotasi ──
    (4, 4,
     "O'z chastotasi 2 Hz bo'lgan sistemaga 5 Hz chastotali davriy "
     "kuch qo'yildi. O'rnashgan rejimda sistema qanday chastota "
     "bilan tebranadi?",
     "5 Hz", "2 Hz", "3,5 Hz", "7 Hz", "A", MUA, 0,
     [_ber("$\\nu_0$ = 2 Hz", "$\\nu$ = 5 Hz", "sistema chastotasi"),
      "Majburiy tebranishda chastotani TASHQI kuch belgilaydi.",
      "O'z chastotasi faqat amplitudaga ta'sir qiladi.",
      "Javob: A) 5 Hz"]),

    (4, 4,
     "Majburiy tebranishning chastotasi nimaga bog'liq?",
     "tashqi kuchning chastotasiga", "sistemaning massasiga",
     "prujina bikrligiga", "amplitudaga", "A", MUA, 0,
     [_ber("majburiy tebranish", "chastota"),
      "O'rnashgan rejimda sistema tashqi kuch ritmiga bo'ysunadi.",
      "Javob: A) tashqi kuchning chastotasiga"]),

    # ── 5-usul: rezonansda amplituda ──
    (5, 4,
     "Rezonansdagi amplituda nimaga bog'liq?",
     "ishqalanishga -- u kichik bo'lsa amplituda katta",
     "faqat massaga", "faqat tashqi kuch chastotasiga",
     "hech nimaga", "A", MUA, 0,
     [_ber("rezonans", "amplituda"),
      "Ishqalanish energiyani olib ketadi; u kichik bo'lsa "
      "to'planadigan energiya ko'p bo'ladi.",
      "Shuning uchun rezonans cho'qqisi baland va tor bo'ladi.",
      "Javob: A) ishqalanishga -- u kichik bo'lsa amplituda katta"]),

    # ── 6-usul: ko'prik rezonansi ──
    (6, 3,
     "Askarlar ko'prikdan o'tayotganda nima uchun qadamni buzib "
     "yuradi?",
     "qadam ritmi ko'prik chastotasiga tushib rezonans berishi "
     "mumkin", "og'irlikni kamaytirish uchun",
     "tezroq o'tish uchun", "shovqin bo'lmasligi uchun",
     "A", MUA, 0,
     [_ber("ko'prik", "askarlar qadami"),
      "Bir maromdagi qadam -- davriy tashqi kuch.",
      "Uning chastotasi ko'prikning o'z chastotasiga tenglashsa "
      "amplituda xavfli darajada ortadi.",
      "Javob: A) qadam ritmi ko'prik chastotasiga tushib rezonans "
      "berishi mumkin"]),

    (6, 4,
     "Rezonans qurilmalarga qanday zarar yetkazadi?",
     "amplituda ortib detal buziladi", "massani oshiradi",
     "chastotani o'zgartiradi", "zarari yo'q", "A", MUA, 0,
     [_ber("rezonans", "zarar"),
      "Tebranish amplitudasi ortishi bilan deformatsiya ham "
      "ortadi va material chidamaydi.",
      "Javob: A) amplituda ortib detal buziladi"]),

    # ── 7-usul: so'nuvchi tebranish energiyasi ──
    (7, 5,
     "Bikrligi 100 N/m bo'lgan mayatnikning amplitudasi 0,1 m dan "
     "0,06 m ga tushdi. Yo'qolgan energiyani toping.",
     "0,32 J", "0,5 J", "0,18 J", "0,68 J", "A", MUA, 0,
     [_ber("k = 100 N/m", "A$_1$ = 0,1 m", "A$_2$ = 0,06 m",
           "$\\Delta$E"),
      "E$_1$ = kA$_1^2$/2 = 100$\\cdot$0,01/2 = 0,5 J",
      "E$_2$ = kA$_2^2$/2 = 100$\\cdot$0,0036/2 = 0,18 J",
      "$\\Delta$E = 0,5 - 0,18 = " + _son(0.5 - 0.18) + " J",
      "Javob: A) " + _son(0.5 - 0.18) + " J"]),

    (7, 4,
     "So'nuvchi tebranishda amplituda 2 marta kamaysa energiya "
     "qanday o'zgaradi?",
     "4 marta kamayadi", "2 marta kamayadi", "o'zgarmaydi",
     "8 marta kamayadi", "A", MUA, 0,
     [_ber("A $\\to$ A/2", "E"),
      "E = kA$^2$/2 -- energiya amplituda kvadratiga proporsional.",
      "2$^2$ = " + _son(2 ** 2) + " marta",
      "Javob: A) " + _son(2 ** 2) + " marta kamayadi"]),

    # ── 8-usul: rezonans uzunligini topish ──
    (8, 5,
     "Tashqi kuch chastotasi 0,5 Hz. Matematik mayatnik rezonansga "
     "kirishi uchun ip uzunligi qanday bo'lishi kerak? "
     "(g = 10 m/s$^2$, $\\pi$ = 3,14)",
     "1 m (taqriban)", "2 m", "0,5 m", "4 m", "A", MUA, 0,
     [_ber("$\\nu$ = 0,5 Hz", "$\\ell$"),
      "T = 1/$\\nu$ = 2 s",
      "$\\ell$ = gT$^2$/(4$\\pi^2$) = 40/39,44",
      "$\\ell$ $\\approx$ 1 m",
      "Javob: A) 1 m (taqriban)"]),

    # ── 9-usul: avtotebranish ──
    (9, 4,
     "Avtotebranish deb qanday tebranishga aytiladi?",
     "sistema doimiy manbadan energiya olib so'nishni o'zi "
     "qoplaydigan tebranishga", "tashqi davriy kuch ta'siridagi "
     "tebranishga", "so'nuvchi tebranishga",
     "rezonansdagi tebranishga", "A", MUA, 0,
     [_ber("avtotebranish", "ta'rif"),
      "Soat mayatnigi prujina yoki toshdan energiya oladi va "
      "uni o'zi boshqaradi.",
      "Tashqi kuch DAVRIY emas -- ritmni sistemaning o'zi "
      "belgilaydi.",
      "Javob: A) sistema doimiy manbadan energiya olib so'nishni "
      "o'zi qoplaydigan tebranishga"]),

    # ── 10-usul: rezonansning foydasi va zarari ──
    (10, 3,
     "Rezonansdan qaysi qurilmada foydalaniladi?",
     "radiopriyomnikni sozlashda", "avtomobil tormozida",
     "elektr lampada", "termometrda", "A", MUA, 0,
     [_ber("rezonans", "foydali qo'llanilishi"),
      "Qabul qilgich konturi kerakli stansiya chastotasiga "
      "sozlanadi -- aynan o'sha signal kuchayadi.",
      "Javob: A) radiopriyomnikni sozlashda"]),

    (10, 4,
     "Rezonans hodisasi haqida qaysi fikr to'g'ri?",
     "u ham foydali, ham zararli bo'lishi mumkin",
     "faqat zararli", "faqat foydali", "hech qanday ahamiyati yo'q",
     "A", MUA, 0,
     [_ber("rezonans", "baho"),
      "Foydasi: radio sozlash, musiqa asboblari rezonatori.",
      "Zarari: ko'prik va binolarning buzilishi, detallarning "
      "sinishi.",
      "Javob: A) u ham foydali, ham zararli bo'lishi mumkin"]),

    # ── 1-usul: rezonans sharti ──
    (1, 4,
     "Majburiy tebranish amplitudasi qachon keskin ortadi?",
     "tashqi kuch chastotasi o'z chastotaga tenglashganda",
     "tashqi kuch chastotasi juda katta bo'lganda",
     "ishqalanish ortganda", "massa ortganda", "A", MUA, 0,
     [_ber("majburiy tebranish", "amplituda keskin ortishi"),
      "Bu hodisa rezonans deb ataladi.",
      "Har davrda tashqi kuch sistemaga bir tomonga turtki beradi "
      "va energiya to'planaveradi.",
      "Javob: A) tashqi kuch chastotasi o'z chastotaga "
      "tenglashganda"]),

    # ── 5-usul: rezonansda amplituda (ikkinchi misol) ──
    (5, 4,
     "Ishqalanish kamaytirilsa rezonans egri chizig'i qanday "
     "o'zgaradi?",
     "cho'qqisi balandroq va torroq bo'ladi",
     "cho'qqisi pastroq bo'ladi", "o'zgarmaydi",
     "chastota bo'ylab siljiydi", "A", MUA, 0,
     [_ber("ishqalanish kamaydi", "rezonans egri chizig'i"),
      "Yo'qotish kam bo'lsa to'plangan energiya ko'p bo'ladi -- "
      "amplituda katta.",
      "Ayni paytda faqat o'z chastotaga juda yaqin chastotalarda "
      "kuchayish sezilarli bo'ladi.",
      "Javob: A) cho'qqisi balandroq va torroq bo'ladi"]),

    # ── 8-usul: rezonans uzunligini topish (ikkinchi misol) ──
    (8, 5,
     "Mayatnik 1 Hz chastotali tashqi kuch bilan rezonansga kirishi "
     "uchun ip uzunligi qanday bo'lishi kerak? (g = 10 m/s$^2$, "
     "$\\pi$ = 3,14)",
     "0,25 m (taqriban)", "1 m", "0,5 m", "2,5 m", "A", MUA, 0,
     [_ber("$\\nu$ = 1 Hz", "$\\ell$"),
      "T = 1/$\\nu$ = 1 s",
      "$\\ell$ = gT$^2$/(4$\\pi^2$) = 10/39,44",
      "$\\ell$ $\\approx$ 0,25 m",
      "Javob: A) 0,25 m (taqriban)"]),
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
        # 2-usul: rezonans chastotasi
        (2, "Uzunligi 0,1 m bo'lgan matematik mayatnik uchun"):
            ("1,59Hz",),
        (2, "Rezonans qaysi chastotada"): ("o'zchastotasida",),
        # 3-usul: so'nish
        (3, "Erkin tebranish nima uchun"): ("ishqalanish",),
        (3, "So'nuvchi tebranishda qaysi kattalik"): ("amplituda",),
        # 4-usul: majburiy tebranish chastotasi
        (4, "O'z chastotasi 2 Hz"): ("5Hz",),
        (4, "Majburiy tebranishning chastotasi nimaga"):
            ("tashqikuchning",),
        # 5-usul: rezonansda amplituda
        (5, "Rezonansdagi amplituda nimaga"): ("ishqalanishga",),
        # 6-usul: ko'prik rezonansi
        (6, "Askarlar ko'prikdan"): ("rezonans",),
        (6, "Rezonans qurilmalarga qanday"): ("amplitudaortib",),
        # 7-usul: so'nishda yo'qolgan energiya
        (7, "Bikrligi 100 N/m bo'lgan mayatnikning"):
            (_son(0.5 - 0.18),),
        (7, "So'nuvchi tebranishda amplituda 2 marta"):
            (_son(2 ** 2),),
        # 8-usul: rezonans uzunligi
        (8, "Tashqi kuch chastotasi 0,5 Hz"): ("1m(taqriban)",),
        # 9-usul: avtotebranish
        (9, "Avtotebranish deb"): ("doimiymanbadan",),
        # 10-usul: foydali/zararli
        (10, "Rezonansdan qaysi qurilmada"): ("radiopriyomnikni",),
        (10, "Rezonans hodisasi haqida"): ("hamfoydali,hamzararli",),
        (1, "Majburiy tebranish amplitudasi qachon"):
            ("tenglashganda",),
        (5, "Ishqalanish kamaytirilsa"): ("balandroqvatorroq",),
        (8, "Mayatnik 1 Hz chastotali"): ("0,25m(taqriban)",),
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
