# -*- coding: utf-8 -*-
"""QAMROV MATRITSASI (egasining 9- va 11-qarori).

Har kanonik mavzu uchun tasnif kesimida savol soni, nazariya va manba
mavjudligi. IKKI METRIKA ALOHIDA beriladi (11-qaror):

  TOTAL USABLE CAPACITY  — o'quvchiga berilishi mumkin bo'lgan savol
  TOPIC COVERAGE         — nechta mavzu haqiqatan qamralgan

2 295 savol borligi 390 mavzu qamralgan degani EMAS.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit import provenans as P  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

GURUHLAR = ("0", "1-4", "5-9", "10-19", "20+")


def guruh(n: int) -> str:
    return ("0" if n == 0 else "1-4" if n < 5 else "5-9" if n < 10
            else "10-19" if n < 20 else "20+")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bank", required=True)
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--nazariya", default="audit/tarix/THEORY_INVENTORY.csv")
    p.add_argument("--csv", required=True)
    p.add_argument("--json", default=None)
    a = p.parse_args(argv)

    b = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    b.row_factory = sqlite3.Row
    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row

    mavzular = [dict(r) for r in ish.execute(
        "select id, code, name_uz_lat nom, section_no, \"order\" tartib"
        " from topics where subject_id=5 order by section_no, \"order\"")]

    # Tasnif kesimi.
    tasnif = defaultdict(Counter)
    for r in b.execute("select topic_id, tasnif, oquvchiga, count(*) n"
                       " from savollar group by 1,2,3"):
        tasnif[r["topic_id"]][r["tasnif"]] += r["n"]
        if r["oquvchiga"]:
            tasnif[r["topic_id"]]["_OCHIQ"] += r["n"]

    # EXPERIMENTAL 5D — mavzu id si yo'q (bazaga kirmagan), shuning uchun
    # sinf+tartib bo'yicha sanaladi va mavzuga TAXMIN bilan bog'lanmaydi.
    eksp_sinf = Counter()
    try:
        for r in b.execute("select sinf, count(*) from eksperimental group by 1"):
            eksp_sinf[r[0]] += r[1]
    except sqlite3.OperationalError:
        pass

    nazariya_bor = set()
    yol = Path(a.nazariya)
    if yol.exists():
        for q in csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"):
            if q["existing_topic_id"]:
                nazariya_bor.add(int(q["existing_topic_id"]))

    dars_bor = {r[0] for r in ish.execute(
        """select distinct l.topic_id from lessons l join topics tp
           on tp.id=l.topic_id where tp.subject_id=5""")}

    qatorlar = []
    for m in mavzular:
        t = tasnif.get(m["id"], Counter())
        ochiq = t.get("_OCHIQ", 0)
        qatorlar.append({
            "topic_id": m["id"],
            "topic_code": m["code"],
            "taxonomy_family": ("trd_" if (m["code"] or "").startswith("trd_")
                                else "tr_"),
            "class_section_no": m["section_no"] or "",
            "topic_order": m["tartib"],
            "topic_name": m["nom"],
            "OFFICIAL": t.get(P.OFFICIAL, 0),
            "SOURCE_VERIFIED": t.get(P.SOURCE_VERIFIED, 0),
            "UZZEHN_PRACTICE": t.get(P.UZZEHN_PRACTICE, 0),
            "SOURCE_UNRESOLVED": t.get(P.SOURCE_UNRESOLVED, 0),
            "EXPERIMENTAL": 0,          # mavzuga bog'lanmagan — pastda sinf kesimi
            "QUARANTINED": t.get(P.QUARANTINED, 0),
            "USABLE_NOW": ochiq,
            "usable_bucket": guruh(ochiq),
            "THEORY_available": "HA" if m["id"] in nazariya_bor else "YO'Q",
            "THEORY_in_db": "HA" if m["id"] in dars_bor else "YO'Q",
            "SOURCE_available": "HA" if (t.get(P.UZZEHN_PRACTICE, 0)
                                         or t.get(P.SOURCE_UNRESOLVED, 0)) else "YO'Q",
        })

    yol_csv = Path(a.csv)
    yol_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(yol_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    # ── IKKI METRIKA ─────────────────────────────────────────────
    usable = sum(q["USABLE_NOW"] for q in qatorlar)
    practice = sum(q["UZZEHN_PRACTICE"] for q in qatorlar)
    unres = sum(q["SOURCE_UNRESOLVED"] for q in qatorlar)
    kar = sum(q["QUARANTINED"] for q in qatorlar)
    kovalar = Counter(q["usable_bucket"] for q in qatorlar)

    print("=== TOTAL USABLE CAPACITY ===")
    print(f"  hozir o'quvchiga ochiq         : {usable}")
    print(f"  tasdiq kutayotgan PRACTICE     : {practice}")
    print(f"  provenansi aniqlanmagan        : {unres}")
    print(f"  karantin                       : {kar}")
    print(f"  EXPERIMENTAL (bazada emas)     : {sum(eksp_sinf.values())}")

    print("\n=== TOPIC COVERAGE (usable savol bo'yicha) ===")
    for g in GURUHLAR:
        print(f"  {kovalar.get(g, 0):>4} mavzu  {g} usable savol")

    print("\n-- agar PRACTICE tasdiqlansa (ehtimoliy manzara) --")
    kovalar2 = Counter(guruh(q["USABLE_NOW"] + q["UZZEHN_PRACTICE"])
                       for q in qatorlar)
    for g in GURUHLAR:
        print(f"  {kovalar2.get(g, 0):>4} mavzu  {g} savol")

    print("\n-- nazariya --")
    print(f"  manifestda mavzuga bog'lanadigan nazariya: "
          f"{sum(1 for q in qatorlar if q['THEORY_available'] == 'HA')} mavzu")
    print(f"  BAZADA nazariya bor: "
          f"{sum(1 for q in qatorlar if q['THEORY_in_db'] == 'HA')} mavzu")
    print(f"\n-> {yol_csv}")

    if a.json:
        Path(a.json).write_text(json.dumps({
            "total_usable_capacity": {
                "usable_now": usable, "practice_pending": practice,
                "source_unresolved": unres, "quarantined": kar,
                "experimental_not_in_db": sum(eksp_sinf.values()),
            },
            "topic_coverage_usable": dict(kovalar),
            "topic_coverage_if_practice_approved": dict(kovalar2),
            "mavzu_soni": len(qatorlar),
            "nazariya_manifestda": sum(1 for q in qatorlar
                                       if q["THEORY_available"] == "HA"),
            "nazariya_bazada": sum(1 for q in qatorlar
                                   if q["THEORY_in_db"] == "HA"),
            "experimental_sinf_kesimi": {str(k): v for k, v in eksp_sinf.items()},
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"-> {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
