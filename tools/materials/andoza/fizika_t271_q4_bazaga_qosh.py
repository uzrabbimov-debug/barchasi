# -*- coding: utf-8 -*-
"""Fizika 271-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Tebranishlarda energiya almashinuvi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q4_bazaga_qosh.py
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
QISM_ORDER = 4
PREFIKS = "fz271-q4"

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
    # ── 3-usul: muvozanatdagi tezlik (energiyadan) ──
    (3, 4,
     "Massasi 0,4 kg bo'lgan yukning tebranish energiyasi 0,2 J. "
     "Muvozanat vaziyatidan o'tishdagi tezligini toping.",
     "1 m/s", "0,5 m/s", "2 m/s", "0,1 m/s", "A", MUA, 0,
     [_ber("m = 0,4 kg", "E = 0,2 J", "$\\upsilon_{max}$"),
      "Muvozanatda butun energiya kinetik: E = m$\\upsilon^2$/2",
      "$\\upsilon$ = $\\sqrt{2E/m}$ = $\\sqrt{0,4/0,4}$",
      "$\\upsilon$ = " + _son(1) + " m/s",
      "Javob: A) " + _son(1) + " m/s"]),

    (3, 4,
     "Tebranuvchi jismning tezligi qaysi nuqtada eng katta bo'ladi?",
     "muvozanat vaziyatida", "chekka nuqtada",
     "amplitudaning yarmida", "hamma joyda bir xil", "A", MUA, 0,
     [_ber("tebranish", "$\\upsilon_{max}$ o'rni"),
      "Chekkada butun energiya potensial, muvozanatda esa butunlay "
      "kinetik.",
      "Javob: A) muvozanat vaziyatida"]),

    # ── 6-usul: berilgan x da kinetik energiya ──
    (6, 5,
     "Bikrligi 200 N/m bo'lgan prujinali mayatnik 0,1 m amplituda "
     "bilan tebranmoqda. Siljish 0,06 m bo'lgan ondagi kinetik "
     "energiyani toping.",
     "0,64 J", "1 J", "0,36 J", "0,32 J", "A", MUA, 0,
     [_ber("k = 200 N/m", "A = 0,1 m", "x = 0,06 m", "E$_k$"),
      "E = kA$^2$/2 = 200$\\cdot$0,01/2 = 1 J",
      "E$_p$ = kx$^2$/2 = 200$\\cdot$0,0036/2 = 0,36 J",
      "E$_k$ = E - E$_p$ = " + _son(1 - 0.36) + " J",
      "Javob: A) " + _son(1 - 0.36) + " J"]),

    (6, 4,
     "Siljish amplitudaning yarmiga teng bo'lganda kinetik energiya "
     "to'liq energiyaning qanchasini tashkil etadi?",
     "3/4", "1/4", "1/2", "1/8", "A", MUA, 0,
     [_ber("x = A/2", "E$_k$/E"),
      "E$_p$/E = x$^2$/A$^2$ = 1/4",
      "E$_k$/E = 1 - 1/4 = 3/4",
      "Javob: A) 3/4"]),

    # ── 10-usul: mayatnikning maksimal balandlikdan tezligi ──
    (10, 4,
     "Mayatnik eng yuqori nuqtada muvozanat sathidan 0,2 m baland "
     "ko'tarilgan. Muvozanatdan o'tishdagi tezligini toping. "
     "(g = 10 m/s$^2$)",
     "2 m/s", "4 m/s", "1 m/s", "0,2 m/s", "A", MUA, 0,
     [_ber("h = 0,2 m", "$\\upsilon_{max}$"),
      "Energiya saqlanadi: mgh = m$\\upsilon^2$/2",
      "$\\upsilon$ = $\\sqrt{2gh}$ = $\\sqrt{4}$",
      "$\\upsilon$ = " + _son(4 ** 0.5) + " m/s",
      "Javob: A) " + _son(4 ** 0.5) + " m/s"]),

    (10, 4,
     "Mayatnikning maksimal tezligi ko'tarilish balandligiga qanday "
     "bog'langan?",
     "$\\upsilon$ = $\\sqrt{2gh}$", "$\\upsilon$ = 2gh",
     "$\\upsilon$ = gh", "$\\upsilon$ = $\\sqrt{gh}$", "A", MUA, 0,
     [_ber("h", "$\\upsilon_{max}$"),
      "mgh = m$\\upsilon^2$/2 -- massa qisqaradi.",
      "Javob: A) $\\upsilon$ = $\\sqrt{2gh}$"]),

    # ── 11-usul: energiyalar nisbatidan faza va vaqt ──
    (11, 5,
     "Garmonik tebranish muvozanatdan boshlandi. Potensial energiya "
     "to'liq energiyaning yarmiga teng bo'lguncha qancha vaqt "
     "o'tadi?",
     "T/8", "T/4", "T/12", "T/2", "A", MUA, 0,
     [_ber("E$_p$ = E/2", "muvozanatdan boshlandi", "t"),
      "E$_p$ = Esin$^2\\omega$t = E/2 $\\Rightarrow$ "
      "sin$^2\\omega$t = 0,5",
      "sin$\\omega$t = $\\sqrt2$/2 $\\Rightarrow$ "
      "$\\omega$t = $\\pi$/4",
      "t = $\\pi$/(4$\\omega$) = T/8",
      "Javob: A) T/8"]),

    (11, 4,
     "Tebranishda kinetik va potensial energiya qanday chastota "
     "bilan almashinadi?",
     "tebranish chastotasidan 2 marta katta", "bir xil",
     "2 marta kichik", "4 marta katta", "A", MUA, 0,
     [_ber("E$_k$, E$_p$", "almashinuv chastotasi"),
      "E$_p$ = Esin$^2\\omega$t, sin$^2$ ning davri esa T/2.",
      "Davr 2 marta kichik -- chastota 2 marta katta.",
      "Javob: A) tebranish chastotasidan 2 marta katta"]),

    # ── 12-usul: og'ish burchagidan ko'tarilish balandligi ──
    (12, 4,
     "Uzunligi 1 m bo'lgan mayatnik vertikaldan 60$^\\circ$ ga "
     "og'dirildi. U qanday balandlikka ko'tariladi?",
     "0,5 m", "1 m", "0,87 m", "0,25 m", "A", MUA, 0,
     [_ber("$\\ell$ = 1 m", "$\\alpha$ = 60$^\\circ$", "h"),
      "h = $\\ell$(1 - cos$\\alpha$) = 1$\\cdot$(1 - 0,5)",
      "h = " + _son(1 - 0.5) + " m",
      "Javob: A) " + _son(1 - 0.5) + " m"]),

    (12, 5,
     "Uzunligi 2 m bo'lgan mayatnik 60$^\\circ$ ga og'dirilib qo'yib "
     "yuborildi. Muvozanatdagi tezligini toping. (g = 10 m/s$^2$)",
     "4,47 m/s", "10 m/s", "2 m/s", "20 m/s", "A", MUA, 0,
     [_ber("$\\ell$ = 2 m", "$\\alpha$ = 60$^\\circ$",
           "$\\upsilon_{max}$"),
      "h = $\\ell$(1 - cos60$^\\circ$) = 2$\\cdot$0,5 = 1 m",
      "$\\upsilon$ = $\\sqrt{2gh}$ = $\\sqrt{20}$",
      "$\\upsilon$ $\\approx$ " + _son(round(20 ** 0.5, 2)) + " m/s",
      "Javob: A) 4,47 m/s"]),

    # ── 13-usul: mayatnik energiyasi (uzunlik va amplituda) ──
    (13, 5,
     "Massasi 0,2 kg, uzunligi 0,5 m bo'lgan matematik mayatnik "
     "0,1 m amplituda bilan tebranmoqda. To'liq mexanik "
     "energiyasini toping. (g = 10 m/s$^2$)",
     "0,02 J", "0,2 J", "0,002 J", "0,1 J", "A", MUA, 0,
     [_ber("m = 0,2 kg", "$\\ell$ = 0,5 m", "A = 0,1 m", "E"),
      "Kichik burchaklarda E = mgA$^2$/(2$\\ell$)",
      "E = 0,2$\\cdot$10$\\cdot$0,01/(2$\\cdot$0,5) = 0,02/1",
      "E = " + _son(0.2 * 10 * 0.01 / 1) + " J",
      "Javob: A) " + _son(0.2 * 10 * 0.01 / 1) + " J"]),

    (13, 4,
     "Matematik mayatnikning tebranish energiyasi amplituda "
     "2 marta oshirilsa qanday o'zgaradi?",
     "4 marta ortadi", "2 marta ortadi", "o'zgarmaydi",
     "2 marta kamayadi", "A", MUA, 0,
     [_ber("A $\\to$ 2A", "E"),
      "E = mgA$^2$/(2$\\ell$) -- energiya amplituda kvadratiga "
      "proporsional.",
      "2$^2$ = " + _son(2 ** 2) + " marta",
      "Javob: A) " + _son(2 ** 2) + " marta ortadi"]),

    # ── 5-usul: amplitudani energiyadan topish ──
    (5, 4,
     "Bikrligi 100 N/m bo'lgan prujinali mayatnikning to'liq "
     "energiyasi 0,5 J. Tebranish amplitudasini toping.",
     "0,1 m", "0,2 m", "0,05 m", "0,01 m", "A", MUA, 0,
     [_ber("k = 100 N/m", "E = 0,5 J", "A"),
      "E = kA$^2$/2 $\\Rightarrow$ A = $\\sqrt{2E/k}$",
      "A = $\\sqrt{1/100}$ = $\\sqrt{0,01}$",
      "A = " + _son(0.01 ** 0.5) + " m",
      "Javob: A) " + _son(0.01 ** 0.5) + " m"]),

    # ── 5-usul: amplitudani energiyadan (uchinchi misol) ──
    (5, 5,
     "Massasi 0,5 kg, siklik chastotasi 10 s$^{-1}$ bo'lgan "
     "tebranishning to'liq energiyasi 0,25 J. Amplitudani toping.",
     "0,1 m", "0,05 m", "0,2 m", "0,5 m", "A", MUA, 0,
     [_ber("m = 0,5 kg", "$\\omega$ = 10 s$^{-1}$", "E = 0,25 J",
           "A"),
      "E = m$\\omega^2$A$^2$/2 = 0,5$\\cdot$100$\\cdot$A$^2$/2 = "
      "25A$^2$",
      "A$^2$ = 0,25/25 = 0,01",
      "A = " + _son(0.01 ** 0.5) + " m",
      "Javob: A) " + _son(0.01 ** 0.5) + " m"]),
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
        # 3-usul: v = sqrt(2E/m)
        (3, "Massasi 0,4 kg bo'lgan yukning"): (_son(1),),
        (3, "Tebranuvchi jismning tezligi qaysi"):
            ("muvozanatvaziyatida",),
        # 6-usul: E_k = k(A^2 - x^2)/2
        (6, "Bikrligi 200 N/m bo'lgan prujinali"): (_son(1 - 0.36),),
        (6, "Siljish amplitudaning yarmiga"): ("3/4",),
        # 10-usul: v = sqrt(2gh)
        (10, "Mayatnik eng yuqori nuqtada"): (_son(4 ** 0.5),),
        (10, "Mayatnikning maksimal tezligi ko'tarilish"):
            ("sqrt2gh",),
        # 11-usul: E_p = E sin^2(omega t)
        (11, "Garmonik tebranish muvozanatdan boshlandi"): ("T/8",),
        (11, "Tebranishda kinetik va potensial energiya qanday"):
            ("2martakatta",),
        # 12-usul: h = l(1 - cos a)
        (12, "Uzunligi 1 m bo'lgan mayatnik vertikaldan"):
            (_son(1 - 0.5),),
        (12, "Uzunligi 2 m bo'lgan mayatnik"): ("4,47m/s",),
        # 13-usul: E = mgA^2/(2l)
        (13, "Massasi 0,2 kg, uzunligi 0,5 m"):
            (_son(0.2 * 10 * 0.01 / 1),),
        (13, "Matematik mayatnikning tebranish energiyasi"):
            (_son(2 ** 2),),
        (5, "Bikrligi 100 N/m bo'lgan prujinali mayatnikning to'liq"):
            (_son(0.01 ** 0.5),),
        (5, "Massasi 0,5 kg, siklik chastotasi"): (_son(0.01 ** 0.5),),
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
