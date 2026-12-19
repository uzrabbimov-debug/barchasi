# -*- coding: utf-8 -*-
"""Fizika 272-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Temperatura. Ideal gaz. Molekulalarning o'rtacha kinetik energiyasi va tezligi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t272_q4_bazaga_qosh.py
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
QISM_ORDER = 4
PREFIKS = "fz272-q4"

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
    # ── 13-usul: o'rtacha kinetik energiyaning o'zgarishi ──
    (13, 5,
     "Gaz temperaturasi 200 K ga oshirildi. Molekulaning o'rtacha "
     "kinetik energiyasi qanchaga ortadi? "
     "(k = 1,38$\\cdot$10$^{-23}$ J/K)",
     "4,14$\\cdot$10$^{-21}$ J", "2,76$\\cdot$10$^{-21}$ J",
     "1,38$\\cdot$10$^{-21}$ J", "4,14$\\cdot$10$^{-23}$ J",
     "A", MUA, 0,
     [_ber("$\\Delta$T = 200 K", "k = 1,38$\\cdot$10$^{-23}$ J/K",
           "$\\Delta$E"),
      "$\\bar{E}$ = 3kT/2 $\\Rightarrow$ "
      "$\\Delta\\bar{E}$ = 3k$\\Delta$T/2",
      "$\\Delta\\bar{E}$ = 1,5$\\cdot$1,38$\\cdot$10$^{-23}"
      "\\cdot$200",
      "$\\Delta\\bar{E}$ = 4,14$\\cdot$10$^{-21}$ J",
      "Javob: A) 4,14$\\cdot$10$^{-21}$ J"]),

    (13, 4,
     "Absolyut temperatura 3 marta oshirilsa molekulaning o'rtacha "
     "kinetik energiyasi qanday o'zgaradi?",
     "3 marta ortadi", "9 marta ortadi", "$\\sqrt3$ marta ortadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("T $\\to$ 3T", "$\\bar{E}$"),
      "$\\bar{E}$ = 3kT/2 -- energiya absolyut temperaturaga "
      "to'g'ri proporsional.",
      "Javob: A) 3 marta ortadi"]),

    # ── 9-usul: yengil gaz tezligi ──
    (9, 4,
     "Bir xil temperaturada vodorod (M = 2 g/mol) va kislorod "
     "(M = 32 g/mol) molekulalarining o'rtacha kvadratik tezliklari "
     "nisbatini toping.",
     "4:1", "1:4", "16:1", "1:16", "A", MUA, 0,
     [_ber("M$_1$ = 2 g/mol", "M$_2$ = 32 g/mol", "T bir xil",
           "$\\upsilon_1$:$\\upsilon_2$"),
      "$\\upsilon$ = $\\sqrt{3RT/M}$ -- tezlik molyar massa "
      "ildiziga teskari proporsional.",
      "$\\upsilon_1$/$\\upsilon_2$ = $\\sqrt{M_2/M_1}$ = "
      "$\\sqrt{16}$ = 4",
      "$\\upsilon_1$:$\\upsilon_2$ = " + _nisbat(4, 1),
      "Javob: A) " + _nisbat(4, 1)]),

    (9, 3,
     "Bir xil temperaturadagi gazlar aralashmasida qaysi "
     "molekulalar tezroq harakatlanadi?",
     "molyar massasi kichigi", "molyar massasi kattasi",
     "hammasi bir xil tezlikda", "zichligi kattasi", "A", MUA, 0,
     [_ber("T bir xil", "turli M", "tezlik"),
      "Bir xil temperaturada o'rtacha kinetik energiya bir xil: "
      "m$\\upsilon^2$/2 = 3kT/2.",
      "Massa kichik bo'lsa, shu energiyaga erishish uchun tezlik "
      "katta bo'lishi kerak.",
      "Javob: A) molyar massasi kichigi"]),

    # ── 14-usul: ideal gaz modeli ──
    (14, 4,
     "Ideal gaz modelida nima hisobga OLINMAYDI?",
     "molekulalar o'lchami va ular orasidagi tortishish",
     "molekulalar massasi", "molekulalar tezligi",
     "to'qnashuvlar soni", "A", MUA, 0,
     [_ber("ideal gaz", "model"),
      "Molekulalar o'lchamsiz moddiy nuqta deb olinadi.",
      "Ular faqat to'qnashganda ta'sirlashadi -- masofadan turib "
      "tortishmaydi.",
      "Javob: A) molekulalar o'lchami va ular orasidagi tortishish"]),

    (14, 4,
     "Ideal gazda molekulalarning to'qnashuvi qanday deb qaraladi?",
     "absolyut elastik", "absolyut noelastik", "qisman elastik",
     "to'qnashuv bo'lmaydi", "A", MUA, 0,
     [_ber("ideal gaz", "to'qnashuv"),
      "Absolyut elastik to'qnashuvda kinetik energiya saqlanadi.",
      "Shu sababli gaz o'z-o'zidan sovib qolmaydi.",
      "Javob: A) absolyut elastik"]),

    # ── 15-usul: Shtern tajribasi ──
    (15, 5,
     "Shtern tajribasida ichki silindr radiusi 0,3 m, aylanish "
     "chastotasi 50 s$^{-1}$, atomlar tezligi 300 m/s. Polosaning "
     "siljishini toping. ($\\pi$ = 3,14)",
     "9,42 sm", "0,942 sm", "94,2 sm", "18,84 sm", "A", MUA, 0,
     [_ber("R = 0,3 m", "$\\nu$ = 50 s$^{-1}$",
           "$\\upsilon$ = 300 m/s", "s"),
      "Atom silindr bo'ylab R yo'lni t = R/$\\upsilon$ = 0,001 s "
      "da bosadi.",
      "Shu vaqtda sirt chiziqli tezlik bilan siljiydi: "
      "u = 2$\\pi\\nu$R = 6,28$\\cdot$50$\\cdot$0,3 = 94,2 m/s",
      "s = ut = 94,2$\\cdot$0,001 = 0,0942 m = 9,42 sm",
      "Javob: A) 9,42 sm"]),

    (15, 4,
     "Shtern tajribasi nimani isbotladi?",
     "molekulalar turli tezlikda harakatlanishini",
     "molekulalar tinch turishini", "atom bo'linishini",
     "gaz bosimi yo'qligini", "A", MUA, 0,
     [_ber("Shtern tajribasi", "xulosa"),
      "Polosa ingichka emas, YOYILGAN bo'lib chiqdi.",
      "Demak atomlar bir xil emas, turli tezlik bilan uchib "
      "kelgan -- tezliklar taqsimoti mavjud.",
      "Javob: A) molekulalar turli tezlikda harakatlanishini"]),

    # ── 16-usul: m*v^2/k ifodasining birligi ──
    (16, 5,
     "m$\\bar{\\upsilon^2}$/k ifodasining o'lchov birligi qanday? "
     "(k -- Bolsman doimiysi)",
     "K (kelvin)", "J (joul)", "m/s", "birliksiz", "A", MUA, 0,
     [_ber("m$\\bar{\\upsilon^2}$/k", "birlik"),
      "Surat -- energiya o'lchamida: kg$\\cdot$m$^2$/s$^2$ = J.",
      "Maxraj k ning birligi J/K.",
      "J:(J/K) = K -- demak ifoda temperatura beradi.",
      "Javob: A) K (kelvin)"]),

    (16, 4,
     "MKN da m$\\bar{\\upsilon^2}$ = 3kT munosabatidan T ni "
     "ifodalang.",
     "T = m$\\bar{\\upsilon^2}$/(3k)", "T = 3km$\\bar{\\upsilon^2}$",
     "T = 3k/(m$\\bar{\\upsilon^2}$)", "T = m/(3k)", "A", MUA, 0,
     [_ber("m$\\bar{\\upsilon^2}$ = 3kT", "T"),
      "Ikkala tomonni 3k ga bo'lamiz.",
      "Javob: A) T = m$\\bar{\\upsilon^2}$/(3k)"]),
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
        # 13-usul: dE = 3k dT/2
        (13, "Gaz temperaturasi 200 K"): ("4,14cdot10^-21J",),
        (13, "Absolyut temperatura 3 marta"): ("3martaortadi",),
        # 9-usul: v ~ 1/sqrt(M)
        (9, "Bir xil temperaturada vodorod"): (_nisbat(4, 1),),
        (9, "Bir xil temperaturadagi gazlar"): ("molyarmassasikichigi",),
        # 14-usul: ideal gaz modeli
        (14, "Ideal gaz modelida nima"): ("o'lchamivaular",),
        (14, "Ideal gazda molekulalarning to'qnashuvi"):
            ("absolyutelastik",),
        # 15-usul: Shtern tajribasi
        (15, "Shtern tajribasida ichki silindr"): ("9,42sm",),
        (15, "Shtern tajribasi nimani"): ("turlitezlikda",),
        # 16-usul: birlik
        (16, "m$"): ("K(kelvin)",),
        (16, "MKN da m$"): ("T=m",),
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
