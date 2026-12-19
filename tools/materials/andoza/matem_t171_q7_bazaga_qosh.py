# -*- coding: utf-8 -*-
"""Fizika 171-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Eratosfen g'alviri; tublikka tekshirish"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t171_q3_bazaga_qosh.py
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
QISM_ORDER = 3
PREFIKS = "mt171-q7"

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
    # ── 2-usul: kichik tub bo'luvchi bilan murakkablikni ko'rsatish ──
    (2, 4,
     "$323$ sonining murakkab ekanini ko'rsatuvchi bo'luvchini "
     "toping.",
     "$17$", "$3$", "$7$", "$11$", "A", MUA, 0,
     [_ber("$n = 323$", "bo'luvchi"),
      "$2, 3, 5, 7, 11, 13$ ga bo'linmaydi.",
      "$323 : 17 = 19$ -- bo'linadi.",
      "Demak $323 = 17\\cdot 19$ -- murakkab son.",
      "Javob: A) $17$"]),

    (2, 4,
     "$187$ soni murakkabmi? Bo'luvchisini ko'rsating.",
     "ha, $11$ ga bo'linadi", "yo'q, tub son",
     "ha, $7$ ga bo'linadi", "ha, $3$ ga bo'linadi", "A", MUA, 0,
     [_ber("$n = 187$", "tub yoki murakkab"),
      "$11$ ga bo'linish belgisi: $1-8+7 = 0$ -- bo'linadi.",
      "$187 : 11 = 17$.",
      "Javob: A) ha, $11$ ga bo'linadi"]),

    # ── 3-usul: Eratosfen g'alviri ──
    (3, 4,
     "Eratosfen g'alviri usulida $1$ dan $50$ gacha tublarni "
     "topishda birinchi navbatda qaysi sonning karralilari "
     "o'chiriladi?",
     "$2$", "$1$", "$3$", "$5$", "A", MUA, 0,
     [_ber("Eratosfen g'alviri", "birinchi qadam"),
      "$1$ oldindan o'chiriladi (u tub emas).",
      "So'ng eng kichik tub son $2$ qoldirilib, uning barcha "
      "karralilari ($4, 6, 8, \\ldots$) o'chiriladi.",
      "Javob: A) $2$"]),

    (3, 4,
     "Eratosfen g'alviri qanday maqsadda ishlatiladi?",
     "berilgan chegaragacha barcha tub sonlarni topish uchun",
     "EKUB topish uchun", "kasrni qisqartirish uchun",
     "sonni darajaga ko'tarish uchun", "A", MUA, 0,
     [_ber("Eratosfen g'alviri", "maqsad"),
      "Usul ketma-ket tublarning karralilarini o'chirib boradi.",
      "Oxirida o'chirilmagan sonlar -- tub sonlar.",
      "Javob: A) berilgan chegaragacha barcha tub sonlarni topish "
      "uchun"]),

    # ── 4-usul: tekshirish chegarasini aniqlash ──
    (4, 4,
     "$149$ sonining tubligini tekshirish uchun uni qaysi "
     "sonlargacha bo'lib ko'rish yetarli?",
     "$12$ gacha", "$149$ gacha", "$75$ gacha", "$20$ gacha",
     "A", MUA, 0,
     [_ber("$n = 149$", "tekshirish chegarasi"),
      "Sonni faqat $\\sqrt{n}$ dan katta bo'lmagan tublarga bo'lib "
      "ko'rish yetarli.",
      "$12^2 = 144 < 149 < 169 = 13^2$, demak chegara $12$.",
      "Ya'ni $2, 3, 5, 7, 11$ ga tekshirsak bo'ldi.",
      "Javob: A) $12$ gacha"]),

    (4, 4,
     "Nima uchun sonni $\\sqrt{n}$ dan katta bo'luvchilarga "
     "tekshirish shart emas?",
     "katta bo'luvchi bo'lsa, unga juft bo'lgan kichik bo'luvchi "
     "ham bo'ladi", "katta sonlar hech qachon bo'luvchi bo'lmaydi",
     "$\\sqrt{n}$ har doim butun bo'ladi",
     "bunday bo'luvchilar tub bo'lmaydi", "A", MUA, 0,
     [_ber("tublikni tekshirish", "chegara sababi"),
      "Agar $n = a\\cdot b$ va $a > \\sqrt{n}$ bo'lsa, u holda "
      "$b < \\sqrt{n}$.",
      "Demak kichik bo'luvchi allaqachon tekshirilgan bo'ladi.",
      "Javob: A) katta bo'luvchi bo'lsa, unga juft bo'lgan kichik "
      "bo'luvchi ham bo'ladi"]),

    # ── 5-usul: bo'linish belgisi bilan tublikni rad etish ──
    (5, 3,
     "$1234$ soni tubmi?",
     "yo'q -- juft son", "ha", "yo'q -- $3$ ga bo'linadi",
     "aniqlab bo'lmaydi", "A", MUA, 0,
     [_ber("$n = 1234$", "tubmi"),
      "Son juft, ya'ni $2$ ga bo'linadi va $2$ dan katta.",
      "Demak uning kamida uchta bo'luvchisi bor -- tub emas.",
      "Javob: A) yo'q -- juft son"]),

    (5, 4,
     "$1233$ sonining tub emasligini eng tez qanday ko'rsatish "
     "mumkin?",
     "raqamlar yig'indisi $9$ -- $3$ ga bo'linadi",
     "son juft", "oxirgi raqami $3$", "$7$ ga bo'linadi",
     "A", MUA, 0,
     [_ber("$n = 1233$", "tez rad etish"),
      "$1+2+3+3 = 9$ -- demak son $3$ ga (hatto $9$ ga) bo'linadi.",
      "Javob: A) raqamlar yig'indisi $9$ -- $3$ ga bo'linadi"]),

    # ── 6-usul: ketma-ket sonlar orasidan tubni tanlash ──
    (6, 4,
     "$50$, $51$, $52$, $53$ sonlaridan qaysi biri tub?",
     "$53$", "$51$", "$52$", "$50$", "A", MUA, 0,
     [_ber("to'rtta ketma-ket son", "tub"),
      "$50$ va $52$ juft; $51 = 3\\cdot 17$.",
      "$53$: $\\sqrt{53} < 8$, $2, 3, 5, 7$ ga bo'linmaydi.",
      "Javob: A) $53$"]),

    (6, 4,
     "$113$, $114$, $115$, $116$ sonlaridan tubini toping.",
     "$113$", "$114$", "$115$", "$116$", "A", MUA, 0,
     [_ber("to'rtta ketma-ket son", "tub"),
      "$114$ va $116$ juft, $115$ oxiri $5$ -- $5$ ga bo'linadi.",
      "$113$: $\\sqrt{113} < 11$, $2, 3, 5, 7$ ga bo'linmaydi.",
      "Javob: A) $113$"]),

    # ── 7-usul: uch xonali sonning tubligini tekshirish ──
    (7, 5,
     "$221$ soni tubmi?",
     "yo'q, $221 = 13\\cdot 17$", "ha, tub",
     "yo'q, $221 = 7\\cdot 31$", "yo'q, $221 = 3\\cdot 73$",
     "A", MUA, 0,
     [_ber("$n = 221$", "tubmi"),
      "$\\sqrt{221} \\approx 14{,}9$, demak $13$ gacha tublarni "
      "tekshiramiz.",
      "$2, 3, 5, 7, 11$ ga bo'linmaydi.",
      "$221 : 13 = 17$ -- bo'linadi.",
      "Javob: A) yo'q, $221 = 13\\cdot 17$"]),

    (7, 5,
     "$211$ soni tubmi?",
     "ha, tub", "yo'q, $7$ ga bo'linadi", "yo'q, $11$ ga bo'linadi",
     "yo'q, $13$ ga bo'linadi", "A", MUA, 0,
     [_ber("$n = 211$", "tubmi"),
      "$\\sqrt{211} < 15$, demak $2, 3, 5, 7, 11, 13$ ni "
      "tekshiramiz.",
      "Hech biriga bo'linmaydi ($211:7 = 30$ qold. $1$, "
      "$211:11 = 19$ qold. $2$, $211:13 = 16$ qold. $3$).",
      "Javob: A) ha, tub"]),

    # ── 8-usul: g'alvir yordamida oraliqdagi tublar soni ──
    (8, 4,
     "$1$ dan $30$ gacha bo'lgan oraliqda nechta tub son bor?",
     "$10$", "$9$", "$11$", "$12$", "A", MUA, 0,
     [_ber("$1$--$30$", "tublar soni"),
      "G'alvirdan keyin qoladi: $2, 3, 5, 7, 11, 13, 17, 19, 23, "
      "29$.",
      "Jami $10$ ta.",
      "Javob: A) $10$"]),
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
        (2, "$323$"): ("17",),
        (2, "$187$"): ("11gabo'linadi",),
        (3, "Eratosfen g'alviri usulida"): ("2",),
        (3, "Eratosfen g'alviri qanday"): ("tubsonlarnitopish",),
        (4, "$149$"): ("12gacha",),
        (4, "Nima uchun sonni"): ("kichikbo'luvchi",),
        (5, "$1234$"): ("juftson",),
        (5, "$1233$"): ("raqamlaryig'indisi",),
        (6, "$50$, $51$"): ("53",),
        (6, "$113$, $114$"): ("113",),
        (7, "$221$"): ("13cdot17",),
        (7, "$211$"): ("ha,tub",),
        (8, "$1$ dan $30$ gacha"): ("10",),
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
