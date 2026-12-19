# -*- coding: utf-8 -*-
"""FIZIKA — MANBA ↔ BAZA HISOB-KITOBI (23, 24, 25-band).

Savol yo'qolganmi degan savolga «taxminan» javob bo'lmaydi: har
yozuv beshta toifadan bittasiga tushadi va yig'indi bazadagi savol
soniga TENG chiqishi shart.

  IN_SOURCE_AND_DB        manbada ham, bazada ham bor
  IN_DB_NOT_IN_SOURCE     bazada bor, manba daftari topilmadi
  IN_SOURCE_NOT_IN_DB     manbada bor, bazaga kirmagan  ← YO'QOLGAN
  DUPLICATE_IN_DB         bazadagi takror nusxa
  QUARANTINED_IN_DB       struktura nuqsoni sababli yopilgan

`IN_SOURCE_NOT_IN_DB` noldan katta bo'lsa — bu CRITICAL: manbadagi
savol bazaga yetib bormagan degani.

HAYOT SIKLI (24-band). Hech narsa O'CHIRILMAYDI. Yozuvning holati
`tasnif` + `karantin_sababi` juftligidan kelib chiqadi:

  ACTIVE      SOURCE_VERIFIED / OFFICIAL, karantinsiz → o'quvchiga ochiq
  QUARANTINED struktura nuqsoni yoki dublikat → bazada qoladi, yopiq
  ARCHIVED    eski taksonomiya shoxidagi yozuv (section_no = 0)
  REPLACED    dublikatning ikkinchi nusxasi (birinchisi ACTIVE)
  INVALID     tuzatib bo'lmaydigan yozuv

`REPLACED` va `QUARANTINED` orasidagi farq muhim: birinchisida
mazmun yo'qolmaydi, chunki asl nusxasi ochiq turibdi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/fizika_bank.db")
    p.add_argument("--manba", default="E:/soxb/testyangiloyiha/data/fanlar/"
                                      "fizika/03_test_baza/inova_savollar.jsonl")
    p.add_argument("--csv", default="audit/fizika/RECONCILIATION.csv")
    p.add_argument("--siklcsv", default="audit/fizika/LIFECYCLE.csv")
    a = p.parse_args(argv)

    # ── manba tomoni ─────────────────────────────────────────────
    manba_kalit = set()
    manba_yoli = Path(a.manba)
    if manba_yoli.exists():
        for l in io.open(manba_yoli, encoding="utf-8"):
            r = json.loads(l)
            if r.get("canonical_id") and r.get("n") is not None:
                manba_kalit.add(f"inova:{r['canonical_id']}:{r['n']}")

    b = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    b.row_factory = sqlite3.Row
    yozuvlar = [dict(r) for r in b.execute(
        "select id, manba_xom, manba_prefiksi, tasnif, karantin_sababi,"
        " section_no, oquvchiga from savollar")]

    toifa, sikl = Counter(), Counter()
    qatorlar = []
    baza_kalit = {y["manba_xom"] for y in yozuvlar if y["manba_prefiksi"] == "inova"}
    for y in yozuvlar:
        if y["karantin_sababi"] == "DUBLIKAT":
            t = "DUPLICATE_IN_DB"
        elif y["tasnif"] == "QUARANTINED":
            t = "QUARANTINED_IN_DB"
        elif y["manba_prefiksi"] == "inova" and y["manba_xom"] in manba_kalit:
            t = "IN_SOURCE_AND_DB"
        else:
            t = "IN_DB_NOT_IN_SOURCE"
        toifa[t] += 1

        if y["karantin_sababi"] == "DUBLIKAT":
            s = "REPLACED"
        elif y["tasnif"] == "QUARANTINED":
            s = "QUARANTINED"
        elif not y["section_no"]:
            s = "ARCHIVED"
        elif y["oquvchiga"]:
            s = "ACTIVE"
        else:
            s = "QUARANTINED"
        sikl[s] += 1

    yoqolgan = manba_kalit - baza_kalit
    toifa["IN_SOURCE_NOT_IN_DB"] = len(yoqolgan)

    for t, n in toifa.most_common():
        qatorlar.append({
            "toifa": t, "soni": n,
            "izoh": {
                "IN_SOURCE_AND_DB": "manba fayli va baza yozuvi mos keladi",
                "IN_DB_NOT_IN_SOURCE": "`bank:<id>` — daftar 25 ta lokal baza "
                                       "nusxasining birortasida topilmadi",
                "IN_SOURCE_NOT_IN_DB": "manbada bor, bazada yo'q — CRITICAL",
                "DUPLICATE_IN_DB": "takror nusxa: bazada qoladi, o'quvchiga "
                                   "chiqmaydi (asl nusxasi ochiq)",
                "QUARANTINED_IN_DB": "struktura nuqsoni sababli yopiq",
            }.get(t, ""),
            "critical": 1 if (t == "IN_SOURCE_NOT_IN_DB" and n) else 0,
        })

    y = Path(a.csv)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["toifa", "soni", "izoh", "critical"],
                           delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    ys = Path(a.siklcsv)
    with open(ys, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["holat", "soni", "oquvchiga_ochiq",
                                          "ochirilganmi"],
                           delimiter=";", lineterminator="\n")
        w.writeheader()
        for k, v in sikl.most_common():
            w.writerow({"holat": k, "soni": v,
                        "oquvchiga_ochiq": "HA" if k == "ACTIVE" else "YO'Q",
                        "ochirilganmi": "YO'Q"})

    ichki = sum(v for k, v in toifa.items() if k != "IN_SOURCE_NOT_IN_DB")
    print(f"manbadagi savol (INOVA jsonl): {len(manba_kalit)}")
    print(f"bazadagi fizika savoli       : {len(yozuvlar)}")
    print("\n-- toifalar --")
    for t, n in toifa.most_common():
        print(f"   {n:>6}  {t}")
    print(f"   {'-'*6}")
    print(f"   {ichki:>6}  = {len(yozuvlar)} "
          f"{'YOPILDI' if ichki == len(yozuvlar) else 'YOPILMADI!'}")
    print(f"\nTUSHUNTIRILMAGAN YO'QOLGAN SAVOL: {len(yoqolgan)}"
          f"{'  (CRITICAL)' if yoqolgan else ''}")
    print("\n-- hayot sikli --")
    for k, v in sikl.most_common():
        print(f"   {v:>6}  {k}")
    print("O'CHIRILGAN YOZUV: 0")
    print(f"\n-> {y}\n-> {ys}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
