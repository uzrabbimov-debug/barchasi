# -*- coding: utf-8 -*-
"""LaTeX ichiga tushib qolgan BOSHQARUV belgilarini tiklaydi.

Nuqson. Savol yozgan skript Python satrida LaTeX buyrug'ini oddiy
qo'shtirnoq bilan yozgan:

    "\begin{tabular}"   ->  \x08 + "egin{tabular}"     (\b = backspace)
    "\approx"           ->  \x07 + "pprox"             (\a = qo'ng'iroq)

Python `\b` va `\a` ni BOSHQARUV belgisi deb talqin qiladi. Natijada
LaTeX buyrug'i yo'qoladi va uning o'rniga bazaga ko'rinmas belgi
yoziladi. `r"..."` (xom satr) ishlatilganda bu bo'lmasdi.

Oqibati ikki xil:
  * render umuman yiqiladi (`Text line contains an invalid character`);
  * yoki jadval tuzilmasi buzilib, variantlar YO'QOLADI.

2026-08-22 da bankda uch qator topildi (id 30472, 32233, 40512),
shundan IKKITASI `qc_passed` — ya'ni «tekshirilgan» deb belgilangan.

    python migrations/nazorat_belgilarini_tuzatish.py         # ko'rsatadi
    python migrations/nazorat_belgilarini_tuzatish.py --yoz   # tuzatadi

Tuzatgandan keyin rasm ham qayta render qilinadi — eski rasm buzuq
LaTeX dan yasalgan yoki umuman yo'q.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import subject  # noqa: E402
from render import render_question  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

NAZORAT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

# Boshqaruv belgisi + undan keyingi matn -> asl LaTeX buyrug'i.
# Ro'yxat ATAYLAB qisqa va aniq: har bir qoida kuzatilgan holatga
# asoslangan. Umumiy «\x08 -> \b» almashtirish xavfli bo'lardi —
# `\b` LaTeX da ham mavjud buyruq va matn ichida boshqacha ma'no beradi.
QOIDALAR = [
    ("\x08egin{", "\\begin{"),
    ("\x08end{", "\\end{"),
    ("\x07pprox", "\\approx"),
    ("\x0cootnote", "\\footnote"),
    ("\x0bspace", "\\vspace"),
]

# `\noindent` dagi `\n` YANGI QATORGA aylangan: matnda `\n` + `oindent`
# qolgan. Uni tiklash uchun aynan shu ketma-ketlik qidiriladi.
NOINDENT = re.compile(r"\noindent(?=\\?begin\{tabular\})")

# `\\[1.6ex]` -> `\[1.6ex]` bo'lib qolgan (bir teskari chiziq yo'qolgan).
# LaTeX da `\[` — matematik rejim boshi, ya'ni jadval qatori uzilmaydi
# va variantlar bir qatorga yopishadi.
QATOR_UZILISHI = re.compile(r"(?<!\\)\\\[1\.6ex\]")


def tuzat(matn: str) -> str:
    for xom, toza in QOIDALAR:
        matn = matn.replace(xom, toza)
    matn = NOINDENT.sub("\\\\noindent", matn)
    matn = QATOR_UZILISHI.sub("\\\\\\\\[1.6ex]", matn)
    return matn


def nomzodlar(db: sqlite3.Connection) -> list[sqlite3.Row]:
    qatorlar = []
    for r in db.execute(
        "SELECT id, subject_id, topic_id, latex_body, stem_text, image_path,"
        " status FROM question_bank_v2"
    ):
        if (r["latex_body"] and NAZORAT.search(r["latex_body"])) or \
           (r["stem_text"] and NAZORAT.search(r["stem_text"])):
            qatorlar.append(r)
    return qatorlar


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = nomzodlar(db)
    print("Boshqaruv belgili qatorlar:", len(qatorlar))
    if not qatorlar:
        return 0

    for r in qatorlar:
        yangi = tuzat(r["latex_body"] or "")
        qoldi = NAZORAT.findall(yangi)
        print("\nid=%s [%s] qoldiq belgi: %d" % (r["id"], r["status"], len(qoldi)))
        if not a.yoz:
            eski = NAZORAT.sub("<?>", (r["latex_body"] or ""))
            print("   eski: %s" % eski[150:260].replace("\n", " "))
            print("   yangi: %s" % yangi[150:260].replace("\n", " "))
            continue
        if qoldi:
            print("   TEGILMADI — noma'lum belgi qoldi, qo'lda ko'rilsin")
            continue

        stem_yangi = NAZORAT.sub("", r["stem_text"] or "")
        db.execute(
            "UPDATE question_bank_v2 SET latex_body=?, stem_text=? WHERE id=?",
            (yangi, stem_yangi, r["id"]))
        db.commit()

        fan = r["subject_id"] or db.execute(
            "SELECT subject_id FROM topics WHERE id=?", (r["topic_id"],)
        ).fetchone()[0]
        yol = r["image_path"]
        if not yol:
            yol = ("data/qbank_v2_images/%s/tuzatilgan_id%d.jpg"
                   % (subject.papka(fan), r["id"]))
        try:
            info = render_question(yangi, ILDIZ / yol,
                                   subject_code=subject.fan(fan).code)
            db.execute(
                "UPDATE question_bank_v2 SET image_path=?, image_width=?,"
                " image_height=? WHERE id=?",
                (yol, info.get("width"), info.get("height"), r["id"]))
            db.commit()
            print("   TUZATILDI + render: %s" % yol)
        except Exception as e:
            print("   matn tuzatildi, RENDER XATO: %s" % e)

    if not a.yoz:
        print("\nQURUQ YURISH — yozish uchun: --yoz")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
