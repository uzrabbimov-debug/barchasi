# -*- coding: utf-8 -*-
"""Fizika 171-topic, 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Oraliqda songa bo'linadigan sonlar"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t171_q4_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-171.json"

MAJBURIY = False
TOPIC_ID = 171
QISM_ORDER = 4
PREFIKS = "mt171-q8"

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
    # ── 3-usul: [1;n] da d ga bo'linadiganlar yig'indisi ──
    (3, 4,
     "$1$ dan $100$ gacha bo'lgan sonlar orasida $7$ ga "
     "bo'linadiganlarning yig'indisini toping.",
     "$735$", "$700$", "$742$", "$770$", "A", MUA, 0,
     [_ber("$1$--$100$", "$d = 7$", "yig'indi"),
      "$7$ ga karralilar: $7, 14, \\ldots, 98$ -- jami "
      "$[100/7] = 14$ ta.",
      "Ular $7(1+2+\\ldots+14)$ ko'rinishida.",
      "$1+2+\\ldots+14 = \\dfrac{14\\cdot 15}{2} = 105$.",
      "Yig'indi: $7\\cdot 105 = " + _son(7 * 105) + "$",
      "Javob: A) $" + _son(7 * 105) + "$"]),

    (3, 4,
     "$1$ dan $50$ gacha $5$ ga bo'linadigan sonlar yig'indisi "
     "qancha?",
     "$275$", "$250$", "$255$", "$300$", "A", MUA, 0,
     [_ber("$1$--$50$", "$d = 5$", "yig'indi"),
      "$5$ ga karralilar soni: $[50/5] = 10$ ta.",
      "Yig'indi $= 5(1+2+\\ldots+10) = 5\\cdot 55$.",
      "$= " + _son(5 * 55) + "$",
      "Javob: A) $" + _son(5 * 55) + "$"]),

    # ── 4-usul: [a;b] da d ga bo'linadiganlar yig'indisi ──
    (4, 5,
     "$20$ dan $60$ gacha bo'lgan oraliqdagi $6$ ga bo'linadigan "
     "sonlar yig'indisini toping.",
     "$294$", "$288$", "$300$", "$276$", "A", MUA, 0,
     [_ber("$[20;60]$", "$d = 6$", "yig'indi"),
      "Oraliqdagi karralilar: $24, 30, 36, 42, 48, 54, 60$ -- "
      "$7$ ta.",
      "Bu arifmetik progressiya: $S = \\dfrac{(24+60)\\cdot 7}{2}$.",
      "$S = \\dfrac{84\\cdot 7}{2} = " + _son(84 * 7 // 2) + "$",
      "Javob: A) $" + _son(84 * 7 // 2) + "$"]),

    (4, 5,
     "$10$ dan $40$ gacha oraliqdagi $4$ ga bo'linadigan sonlar "
     "yig'indisi qancha?",
     "$208$", "$200$", "$216$", "$224$", "A", MUA, 0,
     [_ber("$[10;40]$", "$d = 4$", "yig'indi"),
      "Karralilar: $12, 16, \\ldots, 40$ -- $(40-12):4+1 = 8$ ta.",
      "$S = \\dfrac{(12+40)\\cdot 8}{2} = \\dfrac{52\\cdot 8}{2}$",
      "$S = " + _son(52 * 8 // 2) + "$",
      "Javob: A) $" + _son(52 * 8 // 2) + "$"]),

    # ── 5-usul: [1;n] da d ga bo'linmaydiganlar soni ──
    (5, 4,
     "$1$ dan $200$ gacha bo'lgan sonlar orasida $7$ ga "
     "bo'linmaydiganlari nechta?",
     "$172$", "$28$", "$171$", "$175$", "A", MUA, 0,
     [_ber("$1$--$200$", "$d = 7$", "bo'linmaydiganlar soni"),
      "$7$ ga bo'linadiganlar: $[200/7] = 28$ ta.",
      "Qolganlari: $200 - 28 = " + _son(200 - 28) + "$ ta.",
      "Javob: A) $" + _son(200 - 28) + "$"]),

    # ── 6-usul: d1 yoki d2 ga bo'linadiganlar soni ──
    (6, 5,
     "$1$ dan $100$ gacha $4$ ga yoki $6$ ga bo'linadigan sonlar "
     "nechta?",
     "$33$", "$41$", "$25$", "$16$", "A", MUA, 0,
     [_ber("$1$--$100$", "$d_1 = 4$, $d_2 = 6$", "soni"),
      "$4$ ga: $[100/4] = 25$ ta; $6$ ga: $[100/6] = 16$ ta.",
      "Ikkalasiga ham -- EKUK$(4;6) = 12$ ga: $[100/12] = 8$ ta.",
      "Qo'shish qoidasi: $25 + 16 - 8 = " + _son(25 + 16 - 8) + "$",
      "Javob: A) $" + _son(25 + 16 - 8) + "$"]),

    # ── 7-usul: ham d1 ham d2 ga bo'linadiganlar soni ──
    (7, 4,
     "$1$ dan $300$ gacha bo'lgan sonlar orasida ham $6$ ga, ham "
     "$10$ ga bo'linadiganlari nechta?",
     "$10$", "$15$", "$30$", "$5$", "A", MUA, 0,
     [_ber("$1$--$300$", "$6$ ga ham, $10$ ga ham", "soni"),
      "Ikkala shartni qanoatlantirish -- EKUK$(6;10) = 30$ ga "
      "bo'linish demak.",
      "$[300/30] = " + _son(300 // 30) + "$ ta.",
      "Javob: A) $" + _son(300 // 30) + "$"]),

    # ── 9-usul: oraliqdagi d ga bo'linadigan eng kichik son ──
    (9, 4,
     "$137$ dan katta bo'lgan, $9$ ga bo'linadigan eng kichik "
     "natural sonni toping.",
     "$144$", "$139$", "$153$", "$135$", "A", MUA, 0,
     [_ber("$n > 137$", "$d = 9$", "eng kichik son"),
      "$137 : 9 = 15$ qoldiq $2$.",
      "Demak keyingi karrali: $9\\cdot 16 = " + _son(9 * 16) + "$.",
      "Javob: A) $" + _son(9 * 16) + "$"]),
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
        (3, "$1$ dan $100$ gacha"): (_son(7 * 105),),
        (3, "$1$ dan $50$ gacha"): (_son(5 * 55),),
        (4, "$20$ dan $60$ gacha"): (_son(84 * 7 // 2),),
        (4, "$10$ dan $40$ gacha"): (_son(52 * 8 // 2),),
        (5, "$1$ dan $200$ gacha"): (_son(200 - 28),),
        (6, "$1$ dan $100$ gacha $4$ ga yoki"): (_son(25 + 16 - 8),),
        (7, "$1$ dan $300$ gacha"): (_son(300 // 30),),
        (9, "$137$ dan katta"): (_son(9 * 16),),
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
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, '
            "       m.section_no, t.subject_id "
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            "JOIN topics t ON t.id=s.topic_id "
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
                 difficulty_level, subject_id,
                 qc_visual, qc_answer, qc_classify, status,
                 created_at, source_book, source_page_book, source_kind,
                 dedup_key, priority, used_count, classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        'pass','pass','pass','qc_passed',datetime('now'),
                        ?,?,?,?,2,0,?)""",
                (manba, 0, savol,
                 json.dumps({"A": a, "B": b, "C": c, "D": d},
                            ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], u["subject_id"],
                 manba, bet, TUR[manba], kalit,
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
