# -*- coding: utf-8 -*-
"""FIZIKA RASM/DIAGRAMMA SIFATI (11-band).

To'rt kod, egasining talabi bo'yicha:

  MISSING_REQUIRED_IMAGE    savol «rasmda», «grafikda» deydi, lekin
                            `image_path` yo'q
  BROKEN_IMAGE_REFERENCE    `image_path` bor, fayl diskda yo'q
  ORPHAN_IMAGE              rasm papkasida yotibdi, lekin hech bir
                            savolga bog'lanmagan
  WRONG_IMAGE_MAPPING       fayl nomidagi to'plam raqami savolning
                            provenansidagi to'plam raqamiga mos emas
                            (`inova:INNOVA_017:5` ↔ `INNOVA_017_005.jpg`)

Oxirgi kod aynan fizika uchun muhim: rasm almashib ketsa savol
matni to'g'ri qolgani holda javob NOTO'G'RI bo'lib qoladi va buni
matnni o'qib aniqlab bo'lmaydi. Shuning uchun tekshiruv fayl nomi
bilan provenans o'rtasida MEXANIK moslikni qidiradi, mazmunni
«tushunishga» urinmaydi va hech bir bog'lanishni O'ZGARTIRMAYDI.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
RASMGA_ISHORA = re.compile(
    r"rasmda|rasmga|rasmdagi|chizmada|grafikda|grafigi|jadvalda|sxemada|"
    r"diagramma|tasvirlangan", re.I)
# `inova:INNOVA_017:5`
PROVENANS = re.compile(r"^inova:(INNOVA_\d{3}):(\d+)$")
# `INNOVA_017_005.jpg`
FAYL = re.compile(r"^(INNOVA_\d{3})_(\d+)\.\w+$")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--csv", default="audit/fizika/IMAGE_QA.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    qatorlar, kod = [], Counter()
    band: set[Path] = set()
    papkalar: set[Path] = set()
    jami = 0
    for r in c.execute(
            "select t.id, t.topic_id, t.source, t.question_text, t.image_path,"
            " t.is_published from tests t join topics tp on tp.id=t.topic_id"
            " where tp.subject_id=?", (FIZIKA,)):
        jami += 1
        yol = r["image_path"]
        nuqson = []
        if yol:
            f = (ildiz / yol)
            papkalar.add(f.parent)
            if f.exists():
                band.add(f.resolve())
            else:
                nuqson.append("BROKEN_IMAGE_REFERENCE")
            pm = PROVENANS.match(r["source"] or "")
            fm = FAYL.match(Path(yol).name)
            if pm and fm and pm.group(1) != fm.group(1):
                nuqson.append("WRONG_IMAGE_MAPPING")
        elif RASMGA_ISHORA.search(r["question_text"] or ""):
            nuqson.append("MISSING_REQUIRED_IMAGE")

        for k in nuqson:
            kod[k] += 1
        if nuqson:
            qatorlar.append({
                "question_id": r["id"], "topic_id": r["topic_id"],
                "source": r["source"] or "", "image_path": yol or "",
                "is_published": r["is_published"],
                "kod": "|".join(nuqson),
                "question": (r["question_text"] or "")[:150].replace("\n", " "),
            })

    for d in papkalar:
        for f in d.glob("*"):
            if f.is_file() and f.resolve() not in band:
                kod["ORPHAN_IMAGE"] += 1
                qatorlar.append({
                    "question_id": "", "topic_id": "", "source": "",
                    "image_path": str(f.relative_to(ildiz)), "is_published": "",
                    "kod": "ORPHAN_IMAGE", "question": ""})

    y = Path(a.csv)
    y.parent.mkdir(parents=True, exist_ok=True)
    ustunlar = ["question_id", "topic_id", "source", "image_path",
                "is_published", "kod", "question"]
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar, delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    nashrda = sum(1 for q in qatorlar if q["is_published"] == 1)
    print(f"tekshirilgan savol : {jami}")
    print(f"rasmli savol       : {len(band)}")
    print(f"rasm papkasi       : {len(papkalar)}")
    for k in ("MISSING_REQUIRED_IMAGE", "BROKEN_IMAGE_REFERENCE",
              "ORPHAN_IMAGE", "WRONG_IMAGE_MAPPING"):
        print(f"  {kod.get(k, 0):>6}  {k}")
    print(f"  {nashrda:>6}  NASHRDAGI savolda rasm nuqsoni")
    print(f"\n-> {y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
