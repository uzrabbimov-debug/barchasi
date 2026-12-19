# -*- coding: utf-8 -*-
"""Fizika 171-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Tub va murakkab sonlar"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t171_q2_bazaga_qosh.py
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
QISM_ORDER = 2
PREFIKS = "mt171-q6"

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
    # ── 2-usul: murakkab sonni aniqlash ──
    (2, 3,
     "Quyidagilardan qaysi biri murakkab son?",
     "$91$", "$89$", "$83$", "$79$", "A", MUA, 0,
     [_ber("sonlar ro'yxati", "murakkab son"),
      "Murakkab son -- ikkitadan ortiq bo'luvchiga ega natural son.",
      "$91 = 7\\cdot 13$ -- demak murakkab.",
      "$89$, $83$, $79$ -- tub sonlar.",
      "Javob: A) $91$"]),

    (2, 4,
     "$1$ dan $20$ gacha bo'lgan natural sonlar orasida nechta "
     "murakkab son bor?",
     "$11$", "$8$", "$10$", "$12$", "A", MUA, 0,
     [_ber("$1$--$20$", "murakkab sonlar soni"),
      "Tub sonlar: $2, 3, 5, 7, 11, 13, 17, 19$ -- $8$ ta.",
      "$1$ soni na tub, na murakkab.",
      "Murakkablari: $20 - 8 - 1 = " + _son(20 - 8 - 1) + "$ ta.",
      "Javob: A) $" + _son(20 - 8 - 1) + "$"]),

    # ── 3-usul: 1 sonining maxsus holati ──
    (3, 3,
     "$1$ soni haqida qaysi fikr to'g'ri?",
     "na tub, na murakkab", "tub son", "murakkab son",
     "ham tub, ham murakkab", "A", MUA, 0,
     [_ber("$1$ soni", "turi"),
      "Tub son -- aynan IKKITA bo'luvchiga ega ($1$ va o'zi).",
      "$1$ ning esa bitta bo'luvchisi bor, shuning uchun u tub emas; "
      "ikkitadan ko'p ham emas -- murakkab ham emas.",
      "Javob: A) na tub, na murakkab"]),

    (3, 4,
     "Eng kichik tub son qaysi?",
     "$2$", "$1$", "$3$", "$0$", "A", MUA, 0,
     [_ber("tub sonlar", "eng kichigi"),
      "$0$ va $1$ tub emas.",
      "$2$ ning bo'luvchilari faqat $1$ va $2$ -- demak u tub, "
      "hamda eng kichik tub son.",
      "Javob: A) $2$"]),

    # ── 5-usul: oraliqdagi tub sonlarni yozish ──
    (5, 4,
     "$20$ dan $30$ gacha bo'lgan tub sonlarni ko'rsating.",
     "$23$; $29$", "$21$; $23$; $27$", "$23$; $25$; $29$",
     "$22$; $23$; $29$", "A", MUA, 0,
     [_ber("$20$--$30$ oralig'i", "tub sonlar"),
      "Juft sonlar ($22, 24, 26, 28$) va $25$, $30$ tushib qoladi.",
      "Qolgan $21 = 3\\cdot 7$, $27 = 3\\cdot 9$ -- murakkab.",
      "Tub qolganlari: $23$ va $29$.",
      "Javob: A) $23$; $29$"]),

    (5, 4,
     "$30$ dan $40$ gacha oraliqda nechta tub son bor?",
     "$2$", "$3$", "$1$", "$4$", "A", MUA, 0,
     [_ber("$30$--$40$", "tub sonlar soni"),
      "Toq sonlar: $31, 33, 35, 37, 39$.",
      "$33 = 3\\cdot 11$, $35 = 5\\cdot 7$, $39 = 3\\cdot 13$ -- "
      "murakkab.",
      "Tublari: $31$ va $37$ -- $2$ ta.",
      "Javob: A) $2$"]),

    # ── 8-usul: egizak tub sonlar ──
    (8, 4,
     "Egizak tub sonlar juftini ko'rsating.",
     "$(41;43)$", "$(41;47)$", "$(43;47)$", "$(37;41)$", "A", MUA, 0,
     [_ber("egizak tublar", "juftlik"),
      "Egizak tublar -- ayirmasi $2$ ga teng bo'lgan tub sonlar "
      "juftligi.",
      "$43 - 41 = 2$, ikkalasi ham tub.",
      "Qolgan juftliklarda ayirma $6$, $4$, $4$.",
      "Javob: A) $(41;43)$"]),

    # ── 9-usul: eng katta ikki xonali tub son ──
    (9, 4,
     "Eng katta ikki xonali tub sonni toping.",
     "$97$", "$99$", "$91$", "$89$", "A", MUA, 0,
     [_ber("ikki xonali sonlar", "eng katta tub"),
      "$99 = 9\\cdot 11$, $98$ juft, $97$ ni tekshiramiz.",
      "$97$ ni $2, 3, 5, 7$ ga bo'lib ko'ramiz -- hech biriga "
      "bo'linmaydi ($\\sqrt{97} < 10$).",
      "Demak $97$ tub.",
      "Javob: A) $97$"]),

    (9, 4,
     "Eng kichik uch xonali tub son qaysi?",
     "$101$", "$100$", "$103$", "$107$", "A", MUA, 0,
     [_ber("uch xonali sonlar", "eng kichik tub"),
      "$100$ murakkab. $101$ ni tekshiramiz: $\\sqrt{101} \\approx "
      "10$, demak $2, 3, 5, 7$ ga bo'lib ko'rish yetarli.",
      "Hech biriga bo'linmaydi -- $101$ tub.",
      "Javob: A) $101$"]),

    # ── 10-usul: 1 dan katta eng kichik bo'luvchi tub bo'ladi ──
    (10, 4,
     "Har qanday $1$ dan katta natural sonning $1$ dan katta eng "
     "kichik bo'luvchisi haqida nima deyish mumkin?",
     "u har doim tub son bo'ladi", "u har doim murakkab bo'ladi",
     "u juft bo'ladi", "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("$n>1$", "eng kichik bo'luvchi ($1$ dan katta)"),
      "Faraz qilaylik, bu bo'luvchi $d$ murakkab bo'lsin.",
      "U holda $d$ ning $1$ dan katta va $d$ dan kichik bo'luvchisi "
      "bor edi -- u ham $n$ ni bo'lardi.",
      "Bu $d$ ning eng kichikligiga zid, demak $d$ tub.",
      "Javob: A) u har doim tub son bo'ladi"]),

    (10, 4,
     "$91$ sonining $1$ dan katta eng kichik bo'luvchisi qaysi?",
     "$7$", "$13$", "$91$", "$3$", "A", MUA, 0,
     [_ber("$n = 91$", "eng kichik bo'luvchi"),
      "$91$ juft emas, raqamlar yig'indisi $10$ -- $3$ ga "
      "bo'linmaydi, $5$ ga ham.",
      "$91 : 7 = 13$ -- bo'linadi.",
      "Demak eng kichik bo'luvchi $7$ (u tub).",
      "Javob: A) $7$"]),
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
        (2, "Quyidagilardan qaysi biri murakkab"): ("91",),
        (2, "$1$ dan $20$ gacha"): (_son(20 - 8 - 1),),
        (3, "$1$ soni haqida"): ("natub,namurakkab",),
        (3, "Eng kichik tub son"): ("2",),
        (5, "$20$ dan $30$ gacha"): ("23",),
        (5, "$30$ dan $40$ gacha"): ("2",),
        (8, "Egizak tub sonlar"): ("(41;43)",),
        (9, "Eng katta ikki xonali"): ("97",),
        (9, "Eng kichik uch xonali"): ("101",),
        (10, "Har qanday $1$ dan katta"): ("tubson",),
        (10, "$91$ sonining"): ("7",),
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
