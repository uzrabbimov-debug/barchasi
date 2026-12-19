# -*- coding: utf-8 -*-
"""QAMROV va TAKSONOMIYA auditi (9-, 21-, 23-, 26-, 27-, 61-, 62-band).

Bazani O'QIYDI. Chiqadi: taksonomiya tuzilishi, mavzu kesimida savol
qamrovi, nazariya holati va manba↔baza hisob-kitobi.
"""
from __future__ import annotations

import argparse
import io
import json
import sqlite3
import sys
from collections import Counter, defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--fan", type=int, required=True)
    p.add_argument("--nuqsonlar", default=None)
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    # ── Taksonomiya ────────────────────────────────────────────────
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat, \"order\", section_no, section "
        "from topics where subject_id=? order by section_no, \"order\"", (a.fan,))]
    print(f"mavzu: {len(mavzular)}")

    bolim = Counter(m["section_no"] for m in mavzular)
    print("\n-- section_no (sinf kodi) bo'yicha mavzu --")
    for k in sorted(bolim):
        print(f"{bolim[k]:>5}  section_no={k}")

    qism = {r[0]: r[1] for r in c.execute(
        """select st.topic_id, count(*) from subtopics st
           join topics tp on tp.id=st.topic_id where tp.subject_id=?
           group by st.topic_id""", (a.fan,))}
    print(f"\nqism-mavzusi bor mavzu: {len(qism)} / {len(mavzular)}")
    print(f"jami qism-mavzu: {sum(qism.values())}")

    # Kod takrorlanmasligi — taksonomiya butunligi.
    kodlar = Counter(m["code"] for m in mavzular)
    takror_kod = {k: v for k, v in kodlar.items() if v > 1}
    print(f"takrorlangan mavzu kodi: {len(takror_kod)}")
    if takror_kod:
        print("  ", list(takror_kod.items())[:5])

    # ── Savol qamrovi ──────────────────────────────────────────────
    savol = {r[0]: r[1] for r in c.execute(
        """select t.topic_id, count(*) from tests t
           join topics tp on tp.id=t.topic_id where tp.subject_id=?
           group by t.topic_id""", (a.fan,))}
    nashr = {r[0]: r[1] for r in c.execute(
        """select t.topic_id, count(*) from tests t
           join topics tp on tp.id=t.topic_id
           where tp.subject_id=? and t.is_published=1 group by t.topic_id""",
        (a.fan,))}

    # Nuqsonlarni mavzu kesimiga qo'shamiz: «toza» savol nechta.
    toza_mavzu = defaultdict(int)
    krit_mavzu = defaultdict(int)
    if a.nuqsonlar:
        for l in io.open(a.nuqsonlar, encoding="utf-8"):
            r = json.loads(l)
            if r["jiddiylik"] in ("CRITICAL", "HIGH"):
                krit_mavzu[r["topic_id"]] += 1
            else:
                toza_mavzu[r["topic_id"]] += 1

    guruh = Counter()
    for m in mavzular:
        n = savol.get(m["id"], 0)
        guruh["0" if n == 0 else "1-4" if n < 5 else "5-9" if n < 10
              else "10-19" if n < 20 else "20+"] += 1
    print("\n-- mavzuda savol soni (62-band) --")
    for k in ("0", "1-4", "5-9", "10-19", "20+"):
        print(f"{guruh.get(k, 0):>5}  {k} savol")

    # ── Nazariya ───────────────────────────────────────────────────
    dars = {r[0]: r[1] for r in c.execute(
        """select l.topic_id, count(*) from lessons l
           join topics tp on tp.id=l.topic_id where tp.subject_id=?
           group by l.topic_id""", (a.fan,))}
    print(f"\nnazariya/dars yozilgan mavzu: {len(dars)} / {len(mavzular)}")

    # ── Manba ↔ baza hisobi (64-band) ──────────────────────────────
    manba = Counter()
    for r in c.execute("""select t.source from tests t
                          join topics tp on tp.id=t.topic_id
                          where tp.subject_id=?""", (a.fan,)):
        s = (r[0] or "(bosh)")
        manba[s.split(":")[0]] += 1
    print("\n-- manba prefiksi bo'yicha savol --")
    for k, v in manba.most_common():
        print(f"{v:>6}  {k}")

    hisobot = {
        "mavzu_soni": len(mavzular),
        "section_no": {str(k): bolim[k] for k in sorted(bolim)},
        "qism_mavzusi_bor_mavzu": len(qism),
        "qism_mavzu_jami": sum(qism.values()),
        "takrorlangan_kod": takror_kod,
        "savol_bor_mavzu": len(savol),
        "savol_yoq_mavzu": len(mavzular) - len(savol),
        "qamrov_guruhlari": dict(guruh),
        "nazariya_bor_mavzu": len(dars),
        "manba_prefikslari": dict(manba),
        "mavzu_kesimi": [
            {"topic_id": m["id"], "kod": m["code"], "nom": m["name_uz_lat"],
             "section_no": m["section_no"], "qism": qism.get(m["id"], 0),
             "savol": savol.get(m["id"], 0), "nashr": nashr.get(m["id"], 0),
             "nuqsonsiz": toza_mavzu.get(m["id"], 0),
             "critical_high": krit_mavzu.get(m["id"], 0),
             "nazariya": dars.get(m["id"], 0)}
            for m in mavzular],
    }
    with io.open(a.chiqish, "w", encoding="utf-8") as f:
        json.dump(hisobot, f, ensure_ascii=False, indent=1)
    print(f"\n-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
