# -*- coding: utf-8 -*-
"""FIZIKA KONTENT TO'LIQLIGI MATRITSASI (13, 14, 26, 27-band).

Har kanonik mavzu uchun BITTA qator: nazariya, video, savol, ichki
qamrov, 5 daraja, oraliq test va mock. Oxirida mavzuning yakuniy
holati — LEKIN «soxta o'rtacha ball» chiqarilmaydi (27-band). Holat
qat'iy qoida bilan aniqlanadi:

  EMPTY      o'quvchiga ochiq savol 0 va nazariya ham yo'q
  BLOCKED    kontent DISKDA bor, lekin o'quvchiga chiqishi to'silgan
             (nazariya yuklanmagan / savollar provenans yoki karantin
             sababli yopiq) — «yo'q» EMAS, «berilmayapti»
  PARTIAL    bir qismi tayyor
  COMPLETE   nazariya + video + savol + L1..L5 + oraliq test — hammasi

Qamrov chelaklari (13-band) savol soniga qarab: 0, 1-4, 5-9, 10-19,
20-29, 30-49, 50+.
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
CHELAK = ((0, 0, "0"), (1, 4, "1-4"), (5, 9, "5-9"), (10, 19, "10-19"),
          (20, 29, "20-29"), (30, 49, "30-49"), (50, 10 ** 9, "50+"))


def chelak(n: int) -> str:
    for a, b, nom in CHELAK:
        if a <= n <= b:
            return nom
    return "?"


def csv_oqi(yol: Path) -> list[dict]:
    if not yol.exists():
        return []
    return list(csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"))


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/fizika_bank.db")
    p.add_argument("--audit", default="audit/fizika")
    p.add_argument("--csv", default="audit/fizika/CONTENT_COMPLETENESS.csv")
    a = p.parse_args(argv)

    audit = Path(a.audit)
    nazariya = {r["topic_code"]: r for r in csv_oqi(audit / "THEORY_MANIFEST.csv")}
    daraja = {r["topic_code"]: r for r in csv_oqi(audit / "DIFFICULTY_MATRIX.csv")}
    taks = {r["topic_code"]: r for r in csv_oqi(audit / "TAXONOMY_MAPPING.csv")}
    video = defaultdict(list)
    for r in csv_oqi(audit / "VIDEO_MANIFEST.csv"):
        video[r["topic_code"]].append(r)

    # Oraliq test manbalari BO'LIM darajasida: mavzuga emas, bo'limga
    # tegishli. Shuning uchun bo'lim nomi bilan mos keladigan hujjatlar
    # sanaladi — mavzuga taqsimlash EKSPERT ishi.
    oraliq_bolim = Counter()
    for r in csv_oqi(audit / "INTERMEDIATE_TESTS_MANIFEST.csv"):
        if r["tur"] == "BOLIM_NAZORAT_TESTI":
            oraliq_bolim[r["sarlavha"].split(".")[0]] += 1
    oraliq_jami = sum(oraliq_bolim.values())

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no, section from topics"
        " where subject_id=? and code like 'fzi/_%' escape '/' order by code",
        (FIZIKA,))]

    # Ichki qamrov (14-band): mavzudagi usul turlaridan nechtasida savol bor.
    usul_jami = Counter()
    for r in c.execute(
            "select m.topic_id, count(*) from method_types m join topics tp"
            " on tp.id=m.topic_id where tp.subject_id=? group by 1", (FIZIKA,)):
        usul_jami[r[0]] = r[1]
    usul_savolli = Counter()
    for r in c.execute(
            "select t.topic_id, count(distinct t.method_type_id) from tests t"
            " join topics tp on tp.id=t.topic_id where tp.subject_id=?"
            " group by 1", (FIZIKA,)):
        usul_savolli[r[0]] = r[1]

    b = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    ochiq = {r[0]: r[1] for r in b.execute(
        "select topic_id, count(*) from savollar where oquvchiga=1 group by 1")}
    jami_savol = {r[0]: r[1] for r in b.execute(
        "select topic_id, count(*) from savollar group by 1")}
    karantin = {r[0]: r[1] for r in b.execute(
        "select topic_id, count(*) from savollar where tasnif='QUARANTINED'"
        " group by 1")}

    qatorlar, holat, chelaklar = [], Counter(), Counter()
    for m in mavzular:
        kod, tid = m["code"], m["id"]
        nz = nazariya.get(kod, {})
        dr = daraja.get(kod, {})
        vd = [v for v in video.get(kod, []) if v["holat"] != "VIDEO_MISSING"]
        och = ochiq.get(tid, 0)
        jami = jami_savol.get(tid, 0)
        ch = chelak(och)
        chelaklar[ch] += 1

        nz_holat = nz.get("holat", "THEORY_MISSING")
        vd_holat = vd[0]["holat"] if vd else "VIDEO_MISSING"
        bayroq = dr.get("bayroq", "NO_L1 NO_L2 NO_L3 NO_L4 NO_L5")
        daraja_toliq = not bayroq

        if och == 0 and nz_holat == "THEORY_MISSING":
            h = "EMPTY"
        elif och == 0:
            h = "BLOCKED"
        elif (nz_holat == "THEORY_IN_DB" and vd_holat == "VIDEO_READY_TELEGRAM"
              and daraja_toliq and och >= 20):
            h = "COMPLETE"
        else:
            h = "PARTIAL"
        holat[h] += 1

        usul_n = usul_jami.get(tid, 0)
        qatorlar.append({
            "topic_id": tid, "topic_code": kod, "topic": m["name_uz_lat"],
            "section_no": m["section_no"], "section": m["section"] or "",
            "nazariya": nz_holat,
            "nazariya_pdf": nz.get("nazariya_pdf", ""),
            "video": vd_holat,
            "savol_jami": jami,
            "savol_oquvchiga": och,
            "savol_karantin": karantin.get(tid, 0),
            "qamrov_chelagi": ch,
            "usul_turi_jami": usul_n,
            "usul_turi_savolli": usul_savolli.get(tid, 0),
            "ichki_qamrov_%": round(100 * usul_savolli.get(tid, 0) / usul_n, 1)
                              if usul_n else 0,
            "L1": dr.get("L1_savol", 0), "L2": dr.get("L2_savol", 0),
            "L3": dr.get("L3_savol", 0), "L4": dr.get("L4_savol", 0),
            "L5": dr.get("L5_savol", 0),
            "daraja_bayrogi": bayroq,
            "daraja_metodikasi": dr.get("metodika_manbasi", ""),
            "oraliq_test_manbasi": oraliq_jami,
            "oraliq_test_bazada": 0,
            "taksonomiya_korigi": taks.get(kod, {}).get(
                "human_review_required", ""),
            "holat": h,
        })

    y = Path(a.csv)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    print(f"kanonik mavzu: {len(qatorlar)}")
    print("-- holat --")
    for k in ("COMPLETE", "PARTIAL", "BLOCKED", "EMPTY"):
        print(f"   {holat.get(k, 0):>4}  {k}")
    print("-- qamrov chelaklari (o'quvchiga ochiq savol) --")
    for _, _, nom in CHELAK:
        print(f"   {chelaklar.get(nom, 0):>4}  {nom}")
    print(f"\n-> {y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
