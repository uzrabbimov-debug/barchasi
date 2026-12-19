# -*- coding: utf-8 -*-
"""FIZIKA TAKSONOMIYASI VA 5 DARAJA (8-, 15- va 16-band).

Fizikada IKKI taksonomiya bor va ularni ko'r-ko'rona qo'shib
yuborish MUMKIN EMAS:

  ESKI   `fz01_001` … `fz05_022` — 22 yirik mavzu, 6 bo'lim.
         Arxivda (`section_no = 0`), lekin `test_attempts` va
         `user_topic_progress` bog'lanishi saqlanib qolgan.
  KANONIK `fzi_001` … `fzi_143` — INOVA mundarijasi: 143 mavzu,
         15 bo'lim. Manba: `INOVA_mundarija.xlsx` /
         `PREMIUM_INNOVA/00_INDEX/innova_mundarija.json`.

Ikkovi orasidagi ko'prik TO'QIB CHIQARILMAYDI: u diskda tayyor
turibdi — `PREMIUM_INNOVA/00_INDEX/crosswalk.csv`, 4356 qator,
har qatorda `moslik` (EXACT / STRONG / PARTIAL / EXTRA_*) va
`status` (MAPPED / REVIEW_REQUIRED). Shu ustunlar `human_review_required`
qiymatini BELGILAYDI; AI o'zi «o'xshash nom» bo'yicha moslashtirmaydi.

5 DARAJA. Fizikada 1..5 shkalasi bor, lekin u SAVOLDA emas:
`method_types.difficulty` da «Oson (1/5)» … «Qiyin (5/5)» ko'rinishida
yozilgan va manbasi o'sha crosswalk (`qiyinlik` ustuni). Muhim fakt:
belgilangan 1695 usul turining HAMMASI eski `fz0*` shoxida; kanonik
`fzi_*` shoxidagi 926 usul turida `difficulty = NULL`. Ya'ni
o'quvchiga ko'rinadigan birorta savolning darajasi aniqlanmagan.
Shuning uchun bu yerda ikki ustun ALOHIDA turadi:

  `L1..L5_metodika`  — crosswalk metodikasi kanonik mavzuga nima deydi
  `L1..L5_savol`     — bazadagi SAVOLLARning haqiqiy darajasi

Ikkinchisi birinchisidan KELTIRIB CHIQARILMAYDI. Metodikada daraja
bo'lishi savolning darajasi aniqlangan degani emas.
"""
from __future__ import annotations

import argparse
import csv
import io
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

FIZIKA = 4
DARAJA = re.compile(r"\((\d)/5\)")
INSON_KORIGI = ("PARTIAL", "EXTRA_IN_EXCEL", "EXTRA_IN_INNOVA", "")


def daraja_raqami(matn: str | None) -> int | None:
    m = DARAJA.search(matn or "")
    return int(m.group(1)) if m else None


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--bank", default="data/rebuild/fizika_bank.db")
    p.add_argument("--taksonomiya", default="audit/fizika/TAXONOMY_MAPPING.csv")
    p.add_argument("--daraja", default="audit/fizika/DIFFICULTY_MATRIX.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    indeks = ildiz / "fanlar/fizika/PREMIUM_INNOVA/00_INDEX"
    mundarija = {r["canonical_id"]: r for r in json.load(
        io.open(indeks / "innova_mundarija.json", encoding="utf-8"))}
    cw = list(csv.DictReader(io.open(indeks / "crosswalk.csv",
                                     encoding="utf-8-sig")))

    # Kanonik mavzu -> crosswalk dalillari
    cw_guruh = defaultdict(list)
    for r in cw:
        cw_guruh[r["canonical_id"]].append(r)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no, section from topics"
        " where subject_id=? order by section_no, \"order\", id", (FIZIKA,))]

    savol_soni = {r[0]: r[1] for r in c.execute(
        "select t.topic_id, count(*) from tests t join topics tp"
        " on tp.id=t.topic_id where tp.subject_id=? group by 1", (FIZIKA,))}
    # Savol darajasi: `method_types.difficulty` orqali, mavzu kesimida.
    savol_daraja = defaultdict(Counter)
    for r in c.execute(
            "select t.topic_id, m.difficulty, count(*) from tests t"
            " join topics tp on tp.id=t.topic_id"
            " left join method_types m on m.id=t.method_type_id"
            " where tp.subject_id=? group by 1,2", (FIZIKA,)):
        d = daraja_raqami(r[1])
        savol_daraja[r[0]][d or 0] += r[2]

    # O'quvchiga ochiq savollar — qayta qurilgan bankdan.
    ochiq = {}
    bank = Path(a.bank)
    if bank.exists():
        b = sqlite3.connect(f"file:{bank}?mode=ro", uri=True)
        ochiq = {r[0]: r[1] for r in b.execute(
            "select topic_id, count(*) from savollar where oquvchiga=1"
            " group by 1")}

    taks, drj = [], []
    inson = 0
    for m in mavzular:
        kod = m["code"]
        kanonik = kod.startswith("fzi_")
        cid = "INNOVA_%s" % kod.split("_")[1] if kanonik else ""
        mund = mundarija.get(cid, {})
        # Eski shoxga crosswalk dalili BIRIKTIRILMAYDI: `canonical_id`
        # bo'sh bo'lgan qatorlar (EXTRA_IN_EXCEL) hech bir kanonik
        # mavzuga tegishli emas, ularni 22 ta arxiv mavzuga takror
        # yozib qo'yish soxta raqam beradi.
        qatorlar = cw_guruh.get(cid, []) if kanonik else []
        mosliklar = Counter(r["moslik"] for r in qatorlar)
        holatlar = Counter(r["status"] for r in qatorlar)
        eski = sorted({r["bob"] for r in qatorlar if r["bob"]})
        # Inson ko'rigi SHART bo'ladigan holatlar: crosswalk o'zi shunday
        # deganda yoki mosliklar orasida kuchsizi bo'lganda.
        korik = int(bool(holatlar.get("REVIEW_REQUIRED"))
                    or any(k in INSON_KORIGI for k in mosliklar)
                    or not qatorlar)
        inson += korik and kanonik
        taks.append({
            "topic_id": m["id"],
            "topic_code": kod,
            "topic": m["name_uz_lat"],
            "shox": "KANONIK_INOVA" if kanonik else "ESKI_ARXIV",
            "section_no": m["section_no"],
            "section": m["section"] or "",
            "canonical_id": cid,
            "manba_bet_boshi": mund.get("bet_boshi", ""),
            "manba_bet_oxiri": mund.get("bet_oxiri", ""),
            "manba_bolim": mund.get("innova_bolim", ""),
            "eski_taksonomiya_bob": " | ".join(eski),
            "crosswalk_qator": len(qatorlar),
            "moslik_EXACT": mosliklar.get("EXACT", 0),
            "moslik_STRONG": mosliklar.get("STRONG", 0),
            "moslik_PARTIAL": mosliklar.get("PARTIAL", 0),
            "status_REVIEW_REQUIRED": holatlar.get("REVIEW_REQUIRED", 0),
            "source_evidence": (
                f"innova_mundarija.json #{mund.get('num')} (bet "
                f"{mund.get('bet_boshi')}-{mund.get('bet_oxiri')}) + "
                f"crosswalk.csv {len(qatorlar)} qator" if kanonik
                else "ESKI shox: migratsiya `fizika_inova_taksonomiya.py` "
                     "bilan arxivga olingan (section_no=0)"),
            "human_review_required": korik,
            "savol_jami": savol_soni.get(m["id"], 0),
            "savol_oquvchiga": ochiq.get(m["id"], 0),
        })

        mk = Counter(daraja_raqami(r["qiyinlik"]) for r in qatorlar)
        sk = savol_daraja.get(m["id"], Counter())
        qator = {
            "topic_id": m["id"], "topic_code": kod, "topic": m["name_uz_lat"],
            "shox": "KANONIK_INOVA" if kanonik else "ESKI_ARXIV",
            "savol_jami": savol_soni.get(m["id"], 0),
            "savol_oquvchiga": ochiq.get(m["id"], 0),
        }
        for i in range(1, 6):
            qator[f"L{i}_metodika"] = mk.get(i, 0)
        for i in range(1, 6):
            qator[f"L{i}_savol"] = sk.get(i, 0)
        qator["daraja_aniqlanmagan_savol"] = sk.get(0, 0)
        qator["bayroq"] = " ".join(
            f"NO_L{i}" for i in range(1, 6) if not sk.get(i, 0))
        qator["metodika_manbasi"] = (
            "crosswalk.csv `qiyinlik`" if any(mk.get(i) for i in range(1, 6))
            else "YO'Q — UNCLASSIFIED")
        drj.append(qator)

    for yol, qatorlar in ((a.taksonomiya, taks), (a.daraja, drj)):
        y = Path(yol)
        y.parent.mkdir(parents=True, exist_ok=True)
        with open(y, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qatorlar)

    kanonik = [t for t in taks if t["shox"] == "KANONIK_INOVA"]
    print(f"mavzu jami            : {len(taks)}")
    print(f"  KANONIK (INOVA)     : {len(kanonik)}")
    print(f"  ESKI (arxiv)        : {len(taks) - len(kanonik)}")
    print(f"crosswalk qatori      : {len(cw)}")
    print(f"inson ko'rigi shart   : {inson} kanonik mavzu")
    print("\n-- 5 DARAJA --")
    md = sum(sum(d[f"L{i}_metodika"] for i in range(1, 6)) for d in drj)
    sd = sum(sum(d[f"L{i}_savol"] for i in range(1, 6)) for d in drj)
    print(f"metodikada darajali yozuv : {md}")
    print(f"BAZADA darajali savol     : {sd}")
    print(f"daraja aniqlanmagan savol : {sum(d['daraja_aniqlanmagan_savol'] for d in drj)}")
    toliq = [d for d in drj if all(d[f"L{i}_savol"] for i in range(1, 6))]
    print(f"L1..L5 TO'LIQ mavzu       : {len(toliq)}")
    print(f"\n-> {a.taksonomiya}\n-> {a.daraja}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
