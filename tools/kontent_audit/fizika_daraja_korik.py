# -*- coding: utf-8 -*-
"""FIZIKA — L1..L5 MOSLIGI KO'RIGI (G-band).

Savol shunday qo'yiladi: 1..5 darajani ESKI (`fz0*`) shoxdan
KANONIK (`fzi_*`) shoxga ko'chirish MUMKINMI, va qaysi mavzuda
buni INSON ko'rmasa bo'lmaydi.

Dalil manbasi — `PREMIUM_INNOVA/00_INDEX/crosswalk.csv`: har qatorda
kanonik mavzu (`canonical_id`), eski bob (`bob`), moslik kuchi
(`moslik`: EXACT / STRONG / PARTIAL / EXTRA_*), holat (`status`:
MAPPED / REVIEW_REQUIRED) va daraja (`qiyinlik`: «Oson (1/5)» …
«Qiyin (5/5)»).

MAVZU SINFI (eng KUCHSIZ dalil bo'yicha, ataylab):

  EXACT_SAFE             darajali qatorlarning HAMMASI EXACT
  STRONG_SOURCE_BACKED   EXACT + STRONG, PARTIAL yo'q
  PARTIAL                orasida PARTIAL bor
  AMBIGUOUS              crosswalk O'ZI REVIEW_REQUIRED deb belgilagan
  NO_MATCH               darajali qator umuman yo'q

«SAFE WITHOUT HUMAN REVIEW» = EXACT_SAFE yoki STRONG_SOURCE_BACKED
bo'lgan VA `REVIEW_REQUIRED` qatori BO'LMAGAN mavzular.

MUHIM: bu vosita hech narsani KO'CHIRMAYDI. IRT (`tests.difficulty`,
FLOAT) va L1..L5 alohida qoladi; taxminiy ko'chirish qilinmaydi.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
DARAJA = re.compile(r"\((\d)/5\)")


def daraja(s: str | None) -> int | None:
    m = DARAJA.search(s or "")
    return int(m.group(1)) if m else None


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--taksonomiya", default="audit/fizika/TAXONOMY_MAPPING.csv")
    p.add_argument("--csv", default="audit/fizika/DIFFICULTY_MAPPING_REVIEW.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    cw = list(csv.DictReader(io.open(
        ildiz / "fanlar/fizika/PREMIUM_INNOVA/00_INDEX/crosswalk.csv",
        encoding="utf-8-sig")))
    taks = {r["topic_code"]: r for r in csv.DictReader(
        io.open(a.taksonomiya, encoding="utf-8-sig"), delimiter=";")}

    qatorlar_cid = defaultdict(list)
    for r in cw:
        qatorlar_cid[r["canonical_id"]].append(r)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat from topics where subject_id=?"
        " and code like 'fzi/_%' escape '/' order by code", (FIZIKA,))]
    # Kanonik shoxdagi savolning darajasi bormi (bo'lmasligi kutiladi).
    savol_daraja = defaultdict(Counter)
    for r in c.execute(
            "select t.topic_id, m.difficulty, count(*) from tests t"
            " join topics tp on tp.id=t.topic_id"
            " left join method_types m on m.id=t.method_type_id"
            " where tp.subject_id=? group by 1,2", (FIZIKA,)):
        savol_daraja[r[0]][daraja(r[1]) or 0] += r[2]

    sinf_sanoq = Counter()
    hamma_sinf = {}
    qatorlar = []
    for m in mavzular:
        kod = m["code"]
        cid = "INNOVA_" + kod.split("_")[1]
        qs = qatorlar_cid.get(cid, [])
        darajali = [r for r in qs if daraja(r["qiyinlik"])]
        mosliklar = Counter(r["moslik"] for r in darajali)
        korik_qatori = sum(1 for r in qs if r["status"] == "REVIEW_REQUIRED")

        if korik_qatori:
            sinf = "AMBIGUOUS"
        elif not darajali:
            sinf = "NO_MATCH"
        elif mosliklar.get("PARTIAL"):
            sinf = "PARTIAL"
        elif set(mosliklar) <= {"EXACT"}:
            sinf = "EXACT_SAFE"
        else:
            sinf = "STRONG_SOURCE_BACKED"
        sinf_sanoq[sinf] += 1
        hamma_sinf[kod] = sinf

        inson = taks.get(kod, {}).get("human_review_required") == "1"
        if not inson:
            continue                       # bu fayl FAQAT ko'rik ro'yxati

        d = Counter(daraja(r["qiyinlik"]) for r in darajali)
        sk = savol_daraja.get(m["id"], Counter())
        qatorlar.append({
            "topic_id": m["id"],
            "topic_code": kod,
            "topic": m["name_uz_lat"],
            "canonical_id": cid,
            "eski_bob": " | ".join(sorted({r["bob"] for r in qs if r["bob"]})),
            "crosswalk_qator": len(qs),
            "darajali_qator": len(darajali),
            "moslik_EXACT": mosliklar.get("EXACT", 0),
            "moslik_STRONG": mosliklar.get("STRONG", 0),
            "moslik_PARTIAL": mosliklar.get("PARTIAL", 0),
            "status_REVIEW_REQUIRED": korik_qatori,
            "metodika_L1": d.get(1, 0), "metodika_L2": d.get(2, 0),
            "metodika_L3": d.get(3, 0), "metodika_L4": d.get(4, 0),
            "metodika_L5": d.get(5, 0),
            "savol_L1": sk.get(1, 0), "savol_L2": sk.get(2, 0),
            "savol_L3": sk.get(3, 0), "savol_L4": sk.get(4, 0),
            "savol_L5": sk.get(5, 0),
            "savol_darajasiz": sk.get(0, 0),
            "sinf": sinf,
            "inson_korigisiz_xavfsizmi": "YO'Q",
            "sabab": {
                "AMBIGUOUS": "crosswalk qatori REVIEW_REQUIRED",
                "PARTIAL": "moslik PARTIAL — qism-mavzu to'liq mos kelmaydi",
                "NO_MATCH": "darajali crosswalk qatori yo'q",
                "EXACT_SAFE": "moslik EXACT, lekin taksonomiya ko'rigi ochiq",
                "STRONG_SOURCE_BACKED": "moslik STRONG, taksonomiya ko'rigi ochiq",
            }[sinf],
            "qaror": "",
            "ekspert_izohi": "",
            "ai_kochirdimi": "YO'Q",
        })

    y = Path(a.csv)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    xavfsiz = [k for k, s in hamma_sinf.items()
               if s in ("EXACT_SAFE", "STRONG_SOURCE_BACKED")
               and taks.get(k, {}).get("human_review_required") != "1"]
    print(f"kanonik mavzu            : {len(mavzular)}")
    print(f"ko'rik faylidagi qator   : {len(qatorlar)}")
    print("\n-- 143 mavzuning sinfi --")
    for k in ("EXACT_SAFE", "STRONG_SOURCE_BACKED", "PARTIAL", "AMBIGUOUS",
              "NO_MATCH"):
        print(f"   {sinf_sanoq.get(k, 0):>4}  {k}")
    print(f"\nSAFE WITHOUT HUMAN REVIEW = {len(xavfsiz)}")
    print(f"BAZADA darajali kanonik savol = "
          f"{sum(sum(v for k, v in savol_daraja[m['id']].items() if k) for m in mavzular)}")
    print(f"-> {y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
