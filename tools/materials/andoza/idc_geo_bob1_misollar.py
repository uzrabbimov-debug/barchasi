# -*- coding: utf-8 -*-
"""IDC "Geometriya" 1-bobining tekshirilgan misollarini bazaga yozadi.

Manba: oquv_materiallari/matematika/IDC_1-mavzu_burchaklar-va-masofalar.md
Bu material asl kitob betma-bet o'qib chiqilib tayyorlangan: masala turlari,
tartibi va uslubi kitobga mos, javob variantlari YO'Q (kitobda ham yo'q),
chizmalar TikZ da qayta chizilgan.

Skript markdown ni o'qiydi, matndagi Unicode belgilarni LaTeX ga o'giradi
va `question_bank_v2` ga yozadi. Yechim qadamlari
`materials/yechimlar/topic-232.json` ga tushadi.

Qayta ishga tushirilsa takror yaratmaydi (`dedup_key` bo'yicha).

Ishlatish:
    python tools/materials/andoza/idc_geo_bob1_misollar.py --tekshir
    python tools/materials/andoza/idc_geo_bob1_misollar.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MANBA = (ILDIZ / "oquv_materiallari" / "matematika" /
         "IDC_1-mavzu_burchaklar-va-masofalar.md")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-232.json"

SUBTOPIC = 153
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 1-bob (tekshirilgan)"

# masala raqami -> usul tartibi (method_types."order")
USUL = {
    1: 13, 2: 13, 6: 13, 7: 13,
    3: 14, 4: 14, 8: 14, 42: 14,
    5: 15,
    9: 16,
    10: 8, 11: 8, 12: 8, 13: 8,
    14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 37: 1, 38: 1,
    19: 3,
    20: 7, 21: 7,
    22: 2, 23: 2,
    24: 4, 25: 4, 27: 4, 41: 4, 44: 4,
    26: 9,
    28: 17, 29: 17, 30: 17, 31: 17,
    32: 5, 33: 5, 34: 5, 46: 5,
    35: 19, 36: 19,
    39: 20, 40: 20,
    43: 18,
    45: 11,
    47: 12,
}

BALL = {  # qiyinlik: manbadagi tartibga mos
    1: 1, 2: 1, 3: 2, 4: 3, 5: 3, 6: 2, 7: 2, 8: 4, 9: 4,
    10: 1, 11: 1, 12: 2, 13: 3, 14: 1, 15: 2, 16: 2, 17: 3, 18: 3,
    19: 2, 20: 4, 21: 2, 22: 2, 23: 4, 24: 1, 25: 2, 26: 3, 27: 3,
    28: 1, 29: 2, 30: 3, 31: 3, 32: 1, 33: 2, 34: 3, 35: 1, 36: 1,
    37: 4, 38: 5, 39: 3, 40: 4, 41: 2, 42: 3, 43: 3, 44: 4, 45: 5,
    46: 5, 47: 5,
}
DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

# Unicode -> LaTeX. XeLaTeX ning asosiy shriftida bu belgilar yo'q va ular
# XATO BERMASDAN tushib qoladi, shuning uchun matematik rejimga o'giriladi.
BELGI = [
    ("∠", r"$\angle$"), ("°", r"$^\circ$"), ("⊥", r"$\perp$"),
    ("∥", r"$\parallel$"), ("·", r"$\cdot$"), ("−", r"$-$"),
    ("≅", r"$\cong$"), ("∼", r"$\sim$"), ("△", r"$\triangle$"),
    ("α", r"$\alpha$"), ("β", r"$\beta$"), ("γ", r"$\gamma$"),
    ("π", r"$\pi$"), ("₁", r"$_1$"), ("₂", r"$_2$"), ("₃", r"$_3$"),
    ("ₙ", r"$_n$"), ("²", r"$^2$"), ("³", r"$^3$"), ("…", r"\ldots"),
    ("—", "--"),
]
ILDIZ_NAQSH = re.compile(r"√\(([^)]*)\)")

# Ildiz ichida `$` bo'lmasligi kerak -- u yer allaqachon matematik rejim.
YALANGOCH = [
    ("∠", r"\angle "), ("°", r"^\circ"), ("⊥", r"\perp "),
    ("∥", r"\parallel "), ("·", r"\cdot "), ("−", "-"),
    ("α", r"\alpha "), ("β", r"\beta "), ("γ", r"\gamma "),
    ("π", r"\pi "), ("₁", "_1"), ("₂", "_2"), ("₃", "_3"),
    ("²", "^2"), ("³", "^3"),
]


def _yalangoch(t: str) -> str:
    """Matematik rejim ichi uchun: `$` qo'shmasdan o'giradi."""
    for a, b in YALANGOCH:
        t = t.replace(a, b)
    return t.strip()


def latexga(t: str) -> str:
    """Toza Unicode matnni LaTeX ga o'giradi."""
    # Ildizlarni avval joy egallovchi belgiga almashtiramiz, aks holda
    # ularning ichiga ham `$` tushib, ifoda buziladi.
    ildizlar = []

    def _tut(m):
        ildizlar.append(_yalangoch(m.group(1)))
        return "\x00%d\x00" % (len(ildizlar) - 1)

    t = ILDIZ_NAQSH.sub(_tut, t)
    for a, b in BELGI:
        t = t.replace(a, b)
    t = t.replace("%", r"\%").replace("&", r"\&")
    t = re.sub(r"\$\$", "", t)          # qo'shni matematik bo'laklarni birlashtirish
    for i, ichi in enumerate(ildizlar):
        t = t.replace("\x00%d\x00" % i, r"$\sqrt{%s}$" % ichi)
    return t


def markdown_oqi():
    """(raqam, savol matni, tikz, qadamlar, javob) ro'yxatini qaytaradi."""
    s = MANBA.read_text(encoding="utf-8")

    mashq, yechim = s.split("## Yechimlar", 1)

    # Mashqlar: **N.** matn + ixtiyoriy ```tikz ... ```
    savollar = {}
    bloklar = re.split(r"^\*\*(\d+)\.\*\*", mashq, flags=re.M)[1:]
    for i in range(0, len(bloklar), 2):
        n = int(bloklar[i])
        tana = bloklar[i + 1]
        chizma = None
        m = re.search(r"```tikz\n(.*?)```", tana, re.S)
        if m:
            chizma = m.group(1).strip()
            tana = tana[:m.start()]
        tana = re.sub(r"^###.*$", "", tana, flags=re.M)
        savollar[n] = (" ".join(tana.split()), chizma)

    # Yechimlar: ### N-masala ... Javob:
    qadamlar = {}
    bloklar = re.split(r"^### (\d+)-masala", yechim, flags=re.M)[1:]
    for i in range(0, len(bloklar), 2):
        n = int(bloklar[i])
        tana = bloklar[i + 1]
        berilgan = re.search(r"\*\*Berilgan:\*\*(.*?)\n", tana, re.S)
        topish = re.search(r"\*\*Topish kerak:\*\*(.*?)\n", tana, re.S)
        yech = re.search(r"\*\*Yechim:\*\*\n(.*?)\n\*\*Javob:\*\*", tana, re.S)
        javob = re.search(r"\*\*Javob:\*\*(.*?)(?:\n\n|$)", tana, re.S)
        qadam = [
            "Berilgan: %s Topish kerak: %s" % (berilgan.group(1).strip(),
                                               topish.group(1).strip()),
        ]
        qadam += [q.strip() for q in yech.group(1).split("\n") if q.strip()]
        qadamlar[n] = (qadam, javob.group(1).strip())

    return [(n, savollar[n][0], savollar[n][1], *qadamlar[n])
            for n in sorted(savollar)]


def _kalit(n: int, savol: str) -> str:
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "idcgeo-b1-m%02d-%s" % (n, xesh)


def yoz(baza=BAZA, yechim_yoli=YECHIM, tekshir=False) -> dict:
    misollar = markdown_oqi()
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT id, "order", topic_id, section_no FROM method_types '
            "WHERE subtopic_id=?", (SUBTOPIC,))}
        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 232, "yechimlar": {}})

        qoshildi = yangilandi = 0
        for n, savol, chizma, qadam, javob in misollar:
            uo = USUL.get(n)
            if uo is None or uo not in usullar:
                raise SystemExit(f"XATO: {n}-masala uchun usul topilmadi ({uo})")
            u = usullar[uo]
            tana = latexga(savol)
            if chizma:
                tana += "\n\\shakl{%s}" % chizma
            kalit = _kalit(n, savol)
            ball = BALL[n]
            maydonlar = (MANBA_NOM, KITOB, "kitob", ball, DARAJA[ball],
                         latexga(javob), latexga(qadam[-1]),
                         savol, tana,
                         "tikz" if chizma else "none",
                         u["section_no"], u["topic_id"], SUBTOPIC, u["id"])
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if tekshir:
                (yangilandi if bor else qoshildi)
                if bor:
                    yangilandi += 1
                else:
                    qoshildi += 1
                continue
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "latex_body=?, figure_kind=?, section_no=?, topic_id=?, "
                    "subtopic_id=?, method_type_id=? WHERE id=?",
                    maydonlar + (bor["id"],))
                yech["yechimlar"][str(bor["id"])] = [latexga(q) for q in qadam]
                yangilandi += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_book, source_kind, difficulty_ball,
                 difficulty_level, answer_key, answer_explanation, stem_text,
                 latex_body, figure_kind, section_no, topic_id, subtopic_id,
                 method_type_id, source_page, options_json, qc_visual,
                 qc_answer, qc_classify, status, created_at, dedup_key,
                 priority, used_count, classify_reason, source_ref)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        0, NULL, 'pass','pass','pass','qc_passed',
                        datetime('now'), ?, 2, 0, ?, ?)""",
                maydonlar + (kalit, "IDC 1-bob, tekshirilgan material",
                             "IDC Geometriya, 1-bob, %d-masala" % n))
            yech["yechimlar"][str(cur.lastrowid)] = [latexga(q) for q in qadam]
            qoshildi += 1

        if not tekshir:
            db.commit()
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1),
                           "utf-8")
        return {"jami": len(misollar), "qoshildi": qoshildi,
                "yangilandi": yangilandi,
                "chizmali": sum(1 for m in misollar if m[2])}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 1-bob misollarini yozadi")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    n = yoz(a.db, tekshir=a.tekshir)
    print(f"Jami misol: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}")


if __name__ == "__main__":
    main()
