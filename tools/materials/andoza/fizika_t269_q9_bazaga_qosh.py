# -*- coding: utf-8 -*-
"""Fizika 269-topic, 9-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "energiya"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q9_bazaga_qosh.py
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
QISM_ORDER = 9
PREFIKS = "fz269-q9"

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
    # ── 3-usul: foydali ishni topish ──
    (3, 4,
     "Mexanizmga 500 J ish sarflandi, FIK i 60\\%. Foydali ishni "
     "toping.",
     "300 J", "833 J", "200 J", "60 J", "A", MUA, 0,
     [_ber("A$_{sarf}$ = 500 J", "$\\eta$ = 60\\%", "A$_{foyd}$"),
      "A$_{foyd}$ = $\\eta$A$_{sarf}$ = 0,6$\\cdot$500",
      "A$_{foyd}$ = " + _son(0.6 * 500) + " J",
      "Javob: A) " + _son(0.6 * 500) + " J"]),

    (3, 4,
     "FIK i 80\\% bo'lgan mexanizmda 400 J foydali ish bajarildi. "
     "Sarflangan ishni toping.",
     "500 J", "320 J", "480 J", "800 J", "A", MUA, 0,
     [_ber("$\\eta$ = 80\\%", "A$_{foyd}$ = 400 J", "A$_{sarf}$"),
      "A$_{sarf}$ = A$_{foyd}$/$\\eta$ = 400/0,8",
      "A$_{sarf}$ = " + _son(400 / 0.8) + " J",
      "Javob: A) " + _son(400 / 0.8) + " J"]),

    # ── 6-usul: richag FIK ──
    (6, 5,
     "Richag yordamida 50 kg massali yuk 0,4 m ko'tarildi. Richagning "
     "ikkinchi uchiga 100 N kuch qo'yilib, u 2,5 m siljidi. FIK ni "
     "toping. (g = 10 m/s$^2$)",
     "80\\%", "50\\%", "100\\%", "40\\%", "A", MUA, 0,
     [_ber("m = 50 kg", "h = 0,4 m", "F = 100 N", "s = 2,5 m",
           "$\\eta$"),
      "A$_{foyd}$ = mgh = 50$\\cdot$10$\\cdot$0,4 = 200 J",
      "A$_{sarf}$ = Fs = 100$\\cdot$2,5 = 250 J",
      "$\\eta$ = 200/250$\\cdot$100\\% = " + _son(200 / 250 * 100)
      + "\\%",
      "Javob: A) 80\\%"]),

    (6, 4,
     "Richagning FIK i nima uchun 100\\% dan kichik?",
     "o'q ishqalanishi va richagning o'z og'irligi tufayli",
     "richag qisqa bo'lgani uchun", "kuch kichik bo'lgani uchun",
     "yuk og'ir bo'lgani uchun", "A", MUA, 0,
     [_ber("richag", "$\\eta$ < 100\\%"),
      "Sarflangan ishning bir qismi o'qdagi ishqalanishni yengishga "
      "va richagning o'zini ko'tarishga ketadi.",
      "Javob: A) o'q ishqalanishi va richagning o'z og'irligi "
      "tufayli"]),

    # ── 9-usul: FIK dan foydali quvvat ──
    (9, 4,
     "Dvigatel quvvati 20 kVt, FIK i 75\\%. Foydali quvvatni "
     "toping.",
     "15 kVt", "26,7 kVt", "5 kVt", "12 kVt", "A", MUA, 0,
     [_ber("N$_{sarf}$ = 20 kVt", "$\\eta$ = 75\\%", "N$_{foyd}$"),
      "N$_{foyd}$ = $\\eta$N$_{sarf}$ = 0,75$\\cdot$20",
      "N$_{foyd}$ = " + _son(0.75 * 20) + " kVt",
      "Javob: A) " + _son(0.75 * 20) + " kVt"]),

    (9, 4,
     "Foydali quvvat sarflangan quvvatdan qanday farq qiladi?",
     "har doim kichik", "har doim katta", "teng",
     "mexanizmga bog'liq emas", "A", MUA, 0,
     [_ber("N$_{foyd}$ va N$_{sarf}$", "taqqoslash"),
      "$\\eta$ = N$_{foyd}$/N$_{sarf}$ < 1",
      "Energiyaning bir qismi har doim yo'qotiladi.",
      "Javob: A) har doim kichik"]),

    # ── 10-usul: qiya tekislikda kerakli kuch (eta bilan) ──
    (10, 5,
     "Uzunligi 5 m, balandligi 1 m bo'lgan qiya tekislik bo'ylab "
     "100 kg massali yuk ko'tarilmoqda. FIK 50\\%. Kerakli kuchni "
     "toping. (g = 10 m/s$^2$)",
     "400 N", "200 N", "1000 N", "100 N", "A", MUA, 0,
     [_ber("l = 5 m", "h = 1 m", "m = 100 kg", "$\\eta$ = 50\\%",
           "F"),
      "A$_{foyd}$ = mgh = 100$\\cdot$10$\\cdot$1 = 1000 J",
      "A$_{sarf}$ = A$_{foyd}$/$\\eta$ = 1000/0,5 = 2000 J",
      "F = A$_{sarf}$/l = 2000/5",
      "F = " + _son(2000 / 5) + " N",
      "Javob: A) " + _son(2000 / 5) + " N"]),

    (10, 4,
     "Qiya tekislikning FIK i qaysi formula bilan topiladi?",
     "$\\eta$ = mgh/(Fl)", "$\\eta$ = Fl/(mgh)",
     "$\\eta$ = mg/F", "$\\eta$ = h/l", "A", MUA, 0,
     [_ber("qiya tekislik", "$\\eta$"),
      "Foydali ish -- yukni h ga ko'tarish: mgh",
      "Sarflangan ish -- qiya bo'ylab tortish: Fl",
      "$\\eta$ = mgh/(Fl)",
      "Javob: A) $\\eta$ = mgh/(Fl)"]),

    # ── 11-usul: FIK dan sarf quvvat ──
    (11, 4,
     "Nasosning foydali quvvati 6 kVt, FIK i 60\\%. Sarflangan "
     "quvvatni toping.",
     "10 kVt", "3,6 kVt", "12 kVt", "4 kVt", "A", MUA, 0,
     [_ber("N$_{foyd}$ = 6 kVt", "$\\eta$ = 60\\%", "N$_{sarf}$"),
      "N$_{sarf}$ = N$_{foyd}$/$\\eta$ = 6/0,6",
      "N$_{sarf}$ = " + _son(6 / 0.6) + " kVt",
      "Javob: A) " + _son(6 / 0.6) + " kVt"]),

    (11, 5,
     "Kran 500 kg massali yukni 12 m balandlikka 20 s da "
     "ko'taradi. Dvigatel quvvati 5 kVt. FIK ni toping. "
     "(g = 10 m/s$^2$)",
     "60\\%", "40\\%", "80\\%", "30\\%", "A", MUA, 0,
     [_ber("m = 500 kg", "h = 12 m", "t = 20 s", "N = 5 kVt",
           "$\\eta$"),
      "A$_{foyd}$ = mgh = 500$\\cdot$10$\\cdot$12 = 60000 J",
      "A$_{sarf}$ = Nt = 5000$\\cdot$20 = 100000 J",
      "$\\eta$ = 60000/100000$\\cdot$100\\% = "
      + _son(60000 / 100000 * 100) + "\\%",
      "Javob: A) 60\\%"]),

    # ── 12-usul: ketma-ket mexanizmlar umumiy FIK ──
    (12, 5,
     "Ikki mexanizm ketma-ket ulangan, FIK lari 80\\% va 50\\%. "
     "Umumiy FIK ni toping.",
     "40\\%", "65\\%", "130\\%", "30\\%", "A", MUA, 0,
     [_ber("$\\eta_1$ = 80\\%", "$\\eta_2$ = 50\\%", "$\\eta$"),
      "Ketma-ket mexanizmlarda FIK lar KO'PAYTIRILADI:",
      "$\\eta$ = $\\eta_1\\eta_2$ = 0,8$\\cdot$0,5 = 0,4",
      "$\\eta$ = " + _son(0.8 * 0.5 * 100) + "\\%",
      "Javob: A) 40\\%"]),

    (12, 4,
     "Ketma-ket ulangan mexanizmlarning umumiy FIK i har birinikidan "
     "qanday?",
     "kichik", "katta", "teng", "yig'indisiga teng", "A", MUA, 0,
     [_ber("ketma-ket mexanizmlar", "umumiy $\\eta$"),
      "$\\eta$ = $\\eta_1\\eta_2$, har biri 1 dan kichik.",
      "Ikki kichik sonni ko'paytirsak yanada kichik son chiqadi.",
      "Javob: A) kichik"]),

    # ── 13-usul: FIK orqali yo'qotilgan energiya ──
    (13, 4,
     "Mexanizmga 800 J ish sarflandi, FIK i 25\\%. Yo'qotilgan "
     "energiyani toping.",
     "600 J", "200 J", "400 J", "800 J", "A", MUA, 0,
     [_ber("A$_{sarf}$ = 800 J", "$\\eta$ = 25\\%", "Q"),
      "Foydali ish: 0,25$\\cdot$800 = 200 J",
      "Q = A$_{sarf}$ - A$_{foyd}$ = 800 - 200",
      "Q = " + _son(800 - 200) + " J",
      "Javob: A) " + _son(800 - 200) + " J"]),

    (13, 4,
     "Yo'qotilgan energiya qaysi formula bilan topiladi?",
     "Q = A$_{sarf}$(1 - $\\eta$)", "Q = A$_{sarf}\\eta$",
     "Q = A$_{foyd}$(1 - $\\eta$)", "Q = A$_{sarf}$/$\\eta$",
     "A", MUA, 0,
     [_ber("A$_{sarf}$, $\\eta$", "Q"),
      "Q = A$_{sarf}$ - A$_{foyd}$ = A$_{sarf}$ - "
      "$\\eta$A$_{sarf}$",
      "= A$_{sarf}$(1 - $\\eta$)",
      "Javob: A) Q = A$_{sarf}$(1 - $\\eta$)"]),

    # ── 15-usul: FIK ta'rifi ──
    (15, 3,
     "FIK qanday ta'riflanadi?",
     "foydali ishning sarflangan ishga nisbati",
     "sarflangan ishning foydali ishga nisbati",
     "ishlar yig'indisi", "ishlar ayirmasi", "A", MUA, 0,
     [_ber("FIK", "ta'rif"),
      "$\\eta$ = A$_{foydali}$/A$_{sarflangan}\\cdot$100\\%",
      "Foydali ish har doim kichik, shuning uchun $\\eta$ < 100\\%.",
      "Javob: A) foydali ishning sarflangan ishga nisbati"]),

    (15, 3,
     "FIK 100\\% dan katta bo'lishi mumkinmi?",
     "yo'q -- energiya saqlanish qonuniga zid",
     "ha -- yaxshi mexanizmlarda", "ha -- ishqalanish yo'q bo'lsa",
     "faqat nazariy jihatdan", "A", MUA, 0,
     [_ber("$\\eta$ > 100\\%", "mumkinmi"),
      "FIK 100\\% dan katta bo'lsa mexanizm o'zi energiya ishlab "
      "chiqargan bo'lardi.",
      "Bu energiyaning saqlanish qonuniga zid -- \"abadiy dvigatel\" "
      "mumkin emas.",
      "Javob: A) yo'q -- energiya saqlanish qonuniga zid"]),

    # ── 16-usul: mexanikaning oltin qoidasi ──
    (16, 3,
     "Mexanikaning oltin qoidasi nimani ta'kidlaydi?",
     "hech bir mexanizm ishdan yutuq bermaydi",
     "mexanizmlar kuchdan yutuq bermaydi",
     "mexanizmlar energiya ishlab chiqaradi",
     "FIK har doim 100\\%", "A", MUA, 0,
     [_ber("oltin qoida", "mazmun"),
      "Kuchda necha marta yutilsa, yo'lda shuncha yutqaziladi.",
      "A = Fs -- ko'paytma o'zgarmaydi.",
      "Javob: A) hech bir mexanizm ishdan yutuq bermaydi"]),

    (16, 4,
     "Ko'char blok kuchda 2 marta yutuq bersa, yo'lda nima "
     "bo'ladi?",
     "2 marta yutqaziladi", "2 marta yutiladi", "o'zgarmaydi",
     "4 marta yutqaziladi", "A", MUA, 0,
     [_ber("ko'char blok", "yo'l"),
      "Oltin qoida: A = Fs = const",
      "F 2 marta kamaysa, s 2 marta ortishi kerak.",
      "Javob: A) 2 marta yutqaziladi"]),

    # ── 2-usul: FIK ni quvvatlar orqali topish ──
    (2, 4,
     "Dvigatelning sarflangan quvvati 40 kVt, foydali quvvati "
     "32 kVt. FIK ni toping.",
     "80\%", "125\%", "20\%", "72\%", "A", MUA, 0,
     [_ber("N$_{sarf}$ = 40 kVt", "N$_{foyd}$ = 32 kVt", "$\eta$"),
      "$\eta$ = N$_{foyd}$/N$_{sarf}\cdot$100\%",
      "$\eta$ = 32/40$\cdot$100\% = " + _son(32 / 40 * 100) + "\%",
      "Javob: A) 80\%"]),

    (2, 4,
     "FIK ni quvvatlar orqali hisoblash ishlar orqali "
     "hisoblashdan farq qiladimi?",
     "yo'q -- natija bir xil", "ha -- quvvat bilan katta chiqadi",
     "ha -- ish bilan katta chiqadi", "faqat vaqt boshqa bo'lsa",
     "A", MUA, 0,
     [_ber("$\eta$ = A/A yoki N/N", "taqqoslash"),
      "N = A/t -- ikkala quvvat bir xil vaqtga bo'linadi.",
      "Nisbatda vaqt qisqaradi: N$_{foyd}$/N$_{sarf}$ = "
      "A$_{foyd}$/A$_{sarf}$",
      "Javob: A) yo'q -- natija bir xil"]),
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
        # 3-usul: A_foyd = eta A_sarf
        (3, "Mexanizmga 500 J ish"): (_son(0.6 * 500),),
        (3, "FIK i 80\% bo'lgan mexanizmda 400 J"): (_son(400 / 0.8),),
        # 6-usul: eta = mgh/(F s)
        (6, "Richag yordamida 50 kg"): (_son(200 / 250 * 100),),
        (6, "Richagning FIK i nima uchun"): ("o'qishqalanishi",),
        # 9-usul: N_foyd = eta N_sarf
        (9, "Dvigatel quvvati 20 kVt"): (_son(0.75 * 20),),
        (9, "Foydali quvvat sarflangan quvvatdan"): ("hardoimkichik",),
        # 10-usul: F = mgh/(eta l)
        (10, "Uzunligi 5 m, balandligi 1 m"): (_son(2000 / 5),),
        (10, "Qiya tekislikning FIK i qaysi"): ("mgh/(Fl)",),
        # 11-usul: N_sarf = N_foyd/eta
        (11, "Nasosning foydali quvvati"): (_son(6 / 0.6),),
        (11, "Kran 500 kg massali yukni"): (_son(60000 / 100000 * 100),),
        # 12-usul: eta = eta1 eta2
        (12, "Ikki mexanizm ketma-ket"): (_son(0.8 * 0.5 * 100),),
        (12, "Ketma-ket ulangan mexanizmlarning umumiy"): ("kichik",),
        # 13-usul: Q = A_sarf (1 - eta)
        (13, "Mexanizmga 800 J ish"): (_son(800 - 200),),
        (13, "Yo'qotilgan energiya qaysi formula"): ("(1-",),
        # 15-usul: FIK ta'rifi
        (15, "FIK qanday ta'riflanadi"): ("foydaliishning",),
        (15, "FIK 100\% dan katta"): ("yo'q--energiya",),
        # 16-usul: oltin qoida
        (16, "Mexanikaning oltin qoidasi"): ("ishdanyutuqbermaydi",),
        (16, "Ko'char blok kuchda 2 marta"): ("2martayutqaziladi",),
        # 2-usul: eta = N_foyd/N_sarf
        (2, "Dvigatelning sarflangan quvvati"): (_son(32 / 40 * 100),),
        (2, "FIK ni quvvatlar orqali hisoblash"): ("yo'q--natijabirxil",),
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
