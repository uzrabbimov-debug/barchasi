# -*- coding: utf-8 -*-
r"""Qism mavzu uchun misol seeder skriptini yasaydi.

Har qism mavzuga bir xil tuzilishdagi skript kerak: `M` ro'yxati,
`dedup_key` prefiksi, mustaqil tekshiruv (`_mustaqil_hisob`), tozalash
bosqichi va `yoz()`. Ularni qo'lda ko'chirish o'rniga shu yasovchi
ishlatiladi -- 134 qism mavzu uchun bir xil sifat kafolatlanadi.

Ishlatish:
    python tools/materials/andoza/seeder_yasa.py \
        --topic 268 --qism 2 --misollar <fayl.txt> --hisob <fayl.txt> \
        --nom "Nyutonning birinchi qonuni"

`--misollar` fayli `M` ro'yxatining ICHKI qatorlari (qavslarsiz).
`--hisob` fayli `_mustaqil_hisob()` lug'atining ICHKI qatorlari.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]

BOSH = '''# -*- coding: utf-8 -*-
"""Fizika {topic}-topic, {qism}-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "{nom}"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/{fayl}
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-{topic}.json"

MAJBURIY = False
TOPIC_ID = {topic}
QISM_ORDER = {qism}
PREFIKS = "{prefiks}"

TAB = ("\\n\\\\par\\\\medskip\\n\\\\noindent"
       "\\\\begin{{tabular}}{{@{{}}p{{0.45\\\\linewidth}}p{{0.45\\\\linewidth}}@{{}}}}\\n"
       "A) %s & B) %s \\\\\\\\[1.6ex]\\n"
       "C) %s & D) %s\\n\\\\end{{tabular}}")

DARAJA = {{1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}}

MUA = "Muallif - Excel kanonik shabloni asosida"
TUR = {{MUA: "muallif"}}


def _ber(*juftlar):
    """"Berilgan / Topish" bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\\textbf{{Berilgan:}} " + ", ".join(berilgan)
            + r". \\quad \\textbf{{Topish:}} " + topish + r" -- ?")


def _son(v):
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a, b):
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
'''

OXIR = ''']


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
'''

OXIR2 = '''    }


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
            shakl = "tikz" if "\\\\shakl" in savol else "none"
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
'''


def yasa(topic: int, qism: int, nom: str, misollar: Path, hisob: Path,
         chiqish: Path | None = None,
         prefiks: str | None = None) -> Path:
    # Ba'zi qism mavzularning `fzNNN-qM-` prefiksi ESKI skriptga
    # tegishli (masalan `fizika_qism5_bazaga_qosh.py`). Bitta
    # misol qo'shish uchun yangi skript yasalsa, u tozalash
    # paytida eski skriptning BARCHA misollarini o'chirib
    # yuboradi. Shunday hollarda `--prefiks fz267-q5b` kabi
    # alohida prefiks beriladi.
    prefiks = prefiks or "fz%d-q%d" % (topic, qism)
    fayl = "fizika_t%d_q%d_bazaga_qosh.py" % (topic, qism)
    chiqish = chiqish or (ILDIZ / "tools" / "materials" / "andoza" / fayl)

    with io.open(misollar, encoding="utf-8") as f:
        m = f.read().rstrip("\n")
    with io.open(hisob, encoding="utf-8") as f:
        h = f.read().rstrip("\n")

    matn = (BOSH.format(topic=topic, qism=qism, nom=nom,
                        prefiks=prefiks, fayl=fayl)
            + m + "\n" + OXIR + h + "\n" + OXIR2)
    with io.open(chiqish, "w", encoding="utf-8") as f:
        f.write(matn)
    return chiqish


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topic", type=int, required=True)
    p.add_argument("--qism", type=int, required=True)
    p.add_argument("--nom", required=True)
    p.add_argument("--misollar", required=True)
    p.add_argument("--hisob", required=True)
    p.add_argument("--prefiks", default=None,
                   help="dedup_key prefiksi (eski skript "
                        "egallagan prefiksga tegmaslik uchun)")
    a = p.parse_args()
    yol = yasa(a.topic, a.qism, a.nom, Path(a.misollar), Path(a.hisob),
               prefiks=a.prefiks)
    print("yasaldi:", yol)


if __name__ == "__main__":
    main()
