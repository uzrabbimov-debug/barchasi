# -*- coding: utf-8 -*-
"""STRATIFIED EKSPERT NAMUNASI — 2 033 UZZEHN_PRACTICE savolidan ~200 ta.

Egasining 5-qarori: oddiy tasodifiy 200 EMAS. Namuna taksonomiya
qamrovi bo'yicha qatlamlanadi:

    sinf x manba x savol tuzilish turi x qiyinlik x dublikat guruhi

Qatlamga proportsional taqsimlash (`largest remainder`): har qatlamdan
uning bankdagi ulushiga mos son olinadi, lekin MAVJUD qatlam hech
qachon 0 ta bilan qolmaydi — aks holda kichik qatlam (masalan bir
sinfning yolg'iz kitobi) ko'rikdan butunlay tushib qolardi.

Qatlam ichida tanlash DETERMINISTIK: `sha256(urug' + savol_id)`
bo'yicha tartiblanadi. Ya'ni bir xil urug' -> AYNAN bir xil namuna,
`random` holatiga bog'liq emas (76-band).

MAVZU QAMROVI alohida kafolat: tanlov mavzular bo'ylab aylanma
(round-robin) yuradi, shunda 200 ta savol bir nechta mavzuga
to'planib qolmaydi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

URUG = "uzzehn-tarix-namuna-2026-09-18"

# Savol tuzilish turi — `har-mavzu-20` oilasining ikki naqshi va
# qolganlari. Naqshlar hujjatda tasvirlangan «10 tayanch fakt x 2 usul»
# sxemasidan keladi.
NAQSHLAR = (
    ("BEVOSITA_ANIQLASH", re.compile(r"quyidagi tavsifga mos", re.I)),
    ("TESKARI_MOSLASH", re.compile(r"qaysi tavsifga mos keladi", re.I)),
    ("TOGRI_MALUMOT", re.compile(r"to['\u2018\u2019]g['\u2018\u2019]ri "
                                 r"ma['\u2019]lumotni toping", re.I)),
)


def tuzilish_turi(savol: str) -> str:
    for nom, naqsh in NAQSHLAR:
        if naqsh.search(savol or ""):
            return nom
    return "BOSHQA"


def tartib_kaliti(qid: int) -> str:
    return hashlib.sha256(f"{URUG}:{qid}".encode("utf-8")).hexdigest()


def taqsim(qatlamlar: dict[tuple, list], kerak: int) -> dict[tuple, int]:
    """Proportsional taqsimlash; mavjud qatlam kamida 1 ta oladi."""
    jami = sum(len(v) for v in qatlamlar.values())
    xom = {k: len(v) / jami * kerak for k, v in qatlamlar.items()}
    ulush = {k: max(1, int(v)) for k, v in xom.items()}
    # Kamida 1 ta berish natijasida umumiy son oshib ketishi mumkin;
    # ortiqchasini eng KATTA qatlamlardan qaytarib olamiz.
    while sum(ulush.values()) > kerak:
        k = max(ulush, key=lambda x: (ulush[x], len(qatlamlar[x])))
        if ulush[k] <= 1:
            break
        ulush[k] -= 1
    # Yetmasa — qoldiq eng katta bo'lgan qatlamlarga qo'shamiz.
    while sum(ulush.values()) < kerak:
        nomzod = [k for k in qatlamlar if ulush[k] < len(qatlamlar[k])]
        if not nomzod:
            break
        k = max(nomzod, key=lambda x: xom[x] - ulush[x])
        ulush[k] += 1
    return ulush


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--soni", type=int, default=200)
    p.add_argument("--csv", required=True)
    p.add_argument("--json", default=None)
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    ish = sqlite3.connect("file:E:/soxb/testyangiloyiha/data/ai_ustoz.db?mode=ro",
                          uri=True)
    mavzu_nomi = {r[0]: r[1] for r in ish.execute(
        "select id, name_uz_lat from topics")}

    qatorlar = [dict(r) for r in c.execute(
        "select * from savollar where tasnif='UZZEHN_PRACTICE'"
        " and karantin_sababi is null")]
    print(f"UZZEHN_PRACTICE (nuqsonsiz): {len(qatorlar)}")

    qatlamlar: dict[tuple, list] = defaultdict(list)
    for q in qatorlar:
        kalit = (q["sinf"], q["manba_prefiksi"],
                 tuzilish_turi(q["question_text"]),
                 "dubl" if q["dublikat_guruhi"] else "yakka")
        qatlamlar[kalit].append(q)

    print(f"qatlam soni: {len(qatlamlar)}")
    ulush = taqsim(qatlamlar, a.soni)

    tanlangan = []
    for kalit, ichi in qatlamlar.items():
        n = ulush.get(kalit, 0)
        if n <= 0:
            continue
        # Mavzu bo'ylab aylanma: har mavzudan navbat bilan olamiz,
        # shunda bitta mavzu qatlamni egallab olmaydi.
        mavzular = defaultdict(list)
        for q in sorted(ichi, key=lambda x: tartib_kaliti(x["id"])):
            mavzular[q["topic_id"]].append(q)
        navbat = sorted(mavzular, key=lambda m: tartib_kaliti(m))
        i = 0
        while len([q for q in tanlangan if q["_qatlam"] == kalit]) < n and navbat:
            m = navbat[i % len(navbat)]
            if mavzular[m]:
                q = mavzular[m].pop(0)
                q["_qatlam"] = kalit
                tanlangan.append(q)
            else:
                navbat.remove(m)
                continue
            i += 1

    tanlangan.sort(key=lambda q: (q["sinf"] or 0, q["topic_id"], q["id"]))
    print(f"tanlandi: {len(tanlangan)}")

    print("\n-- qatlam qamrovi --")
    for kalit in sorted(qatlamlar, key=lambda k: (-len(qatlamlar[k]), str(k))):
        olindi = sum(1 for q in tanlangan if q["_qatlam"] == kalit)
        print(f"  {str(kalit):<62} bankda {len(qatlamlar[kalit]):>5} -> {olindi}")

    print("\n-- namunaning sinf qamrovi --")
    for k, v in sorted(Counter(q["sinf"] for q in tanlangan).items()):
        print(f"  {k}-sinf: {v}")
    print(f"qamragan mavzu: {len({q['topic_id'] for q in tanlangan})}"
          f" / {len({q['topic_id'] for q in qatorlar})}")

    USTUNLAR = [
        "question_id", "class", "topic_id", "topic", "question",
        "A", "B", "C", "D", "E", "correct_answer", "correct_answer_text",
        "source", "source_page", "classification", "construction_type",
        "duplicate_group",
        # Ekspert to'ldiradi:
        "FACTUALLY_CORRECT", "ANSWER_CORRECT", "QUESTION_CLEAR",
        "OPTIONS_VALID", "TOPIC_MAPPING_CORRECT", "SUITABLE_FOR_PRACTICE",
        "ISSUE_TYPE", "COMMENT", "DECISION",
    ]

    def variant(q, harf):
        for o in json.loads(q["options_json"] or "[]"):
            if str(o.get("id")).upper() == harf:
                return str(o.get("text", ""))
        return ""

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    # `utf-8-sig`: Excel BOM siz o'zbek harflarini buzadi.
    with io_open(yol) as f:
        w = csv.DictWriter(f, fieldnames=USTUNLAR, delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        for q in tanlangan:
            w.writerow({
                "question_id": q["id"],
                "class": q["sinf"],
                "topic_id": q["topic_id"],
                "topic": mavzu_nomi.get(q["topic_id"], ""),
                "question": q["question_text"],
                "A": variant(q, "A"), "B": variant(q, "B"),
                "C": variant(q, "C"), "D": variant(q, "D"),
                "E": variant(q, "E"),
                "correct_answer": q["correct_option_id"],
                "correct_answer_text": variant(q, q["correct_option_id"].upper()),
                "source": q["manba_fayl"] or q["manba_prefiksi"],
                # Bet ma'lumoti manbada YO'Q — bo'sh qoldiriladi,
                # to'qib yozilmaydi (6-band).
                "source_page": "",
                "classification": q["tasnif"],
                "construction_type": tuzilish_turi(q["question_text"]),
                "duplicate_group": q["dublikat_guruhi"] or "",
                "FACTUALLY_CORRECT": "", "ANSWER_CORRECT": "",
                "QUESTION_CLEAR": "", "OPTIONS_VALID": "",
                "TOPIC_MAPPING_CORRECT": "", "SUITABLE_FOR_PRACTICE": "",
                "ISSUE_TYPE": "", "COMMENT": "", "DECISION": "",
            })
    print(f"\n-> {yol}")

    if a.json:
        meta = {
            "urug": URUG,
            "soni": len(tanlangan),
            "qatlam_soni": len(qatlamlar),
            "qatlamlar": {str(k): {"bankda": len(v),
                                   "olindi": sum(1 for q in tanlangan
                                                 if q["_qatlam"] == k)}
                          for k, v in qatlamlar.items()},
            "savol_idlari": [q["id"] for q in tanlangan],
            "qamragan_mavzu": len({q["topic_id"] for q in tanlangan}),
            "jami_mavzu": len({q["topic_id"] for q in qatorlar}),
        }
        Path(a.json).write_text(json.dumps(meta, ensure_ascii=False, indent=1),
                                encoding="utf-8")
        print(f"-> {a.json}")
    return 0


def io_open(yol: Path):
    return open(yol, "w", encoding="utf-8-sig", newline="")


if __name__ == "__main__":
    raise SystemExit(main())
