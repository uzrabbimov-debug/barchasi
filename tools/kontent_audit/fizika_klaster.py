# -*- coding: utf-8 -*-
"""FIZIKA — YOPIQ SAVOLLARNI KLASTERLASH (E va F bandlari).

Ikki fayl, ikkisining ham yig'indisi ANIQ:

  SOURCE_UNRESOLVED_GROUPS.csv   12 133
  QUARANTINE_GROUPS.csv           3 804

NEGA KLASTER. «12 133 savolning manbasi yo'q» degan raqam bilan
qaror qabul qilinmaydi. Qaror uchun kerak: qaysi guruh MEXANIK
hal bo'ladi, qaysi biri MANBA topilishini kutadi, qaysi biri
EKSPERT qaroriga bog'liq. Shuning uchun har yozuv uchta o'lchov
bo'yicha guruhlanadi:

  import partiyasi   `bank:<id>` ning mingliklar bloki — bitta
                     import to'lqini bitta blokda turadi;
  struktura holati   variant soni va kalit bor-yo'qligi;
  javob dalili       yozuvning o'z `explanation` maydonida javob
                     aytilganmi.

Va uchta HAL BO'LISH darajasi beriladi:

  SOURCE_LEVEL_DETERMINISTICALLY_RESOLVABLE
      avtoritet daftar (`question_bank`) shu id ni qaytaradi —
      inson qarorisiz tiklanadi;
  EXPERT_OR_SOURCE_DECISION_REQUIRED
      struktura butun va javob dalili bor, lekin provenans
      tasdiqlanmagan — ekspert namunasi yoki manba qarori kerak;
  UNRESOLVED
      na provenans, na struktura, na javob dalili.

Hech bir yozuv o'chirilmaydi va hech bir yozuv ochilmaydi.
"""
from __future__ import annotations

import argparse
import csv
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
JAVOB_DALILI = re.compile(r"javob(?:i|:|\s)|\(([A-E])\s*variant|kalit\s*[A-E]\b",
                          re.I)
BLOK = 1000


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/fizika_bank.db")
    p.add_argument("--manba", default="audit/fizika/SOURCE_UNRESOLVED_GROUPS.csv")
    p.add_argument("--karantin", default="audit/fizika/QUARANTINE_GROUPS.csv")
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    daftar = {r[0] for r in c.execute("select id from question_bank")}
    izoh = {}
    variant = {}
    for r in c.execute("select t.id, t.explanation, t.options from tests t"
                       " join topics tp on tp.id=t.topic_id"
                       " where tp.subject_id=?", (FIZIKA,)):
        izoh[r[0]] = bool(JAVOB_DALILI.search(r[1] or ""))
        try:
            variant[r[0]] = len(json.loads(r[2] or "[]"))
        except Exception:                                   # noqa: BLE001
            variant[r[0]] = -1

    b = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    b.row_factory = sqlite3.Row

    # ── SOURCE_UNRESOLVED ────────────────────────────────────────
    guruhlar: dict[tuple, dict] = defaultdict(
        lambda: {"soni": 0, "id_min": None, "id_max": None, "mavzular": set()})
    daraja_sanoq = Counter()
    for r in b.execute(
            "select id, manba_xom, manba_prefiksi, topic_id, taksonomiya,"
            " section_no, nuqson_json, jiddiylik from savollar"
            " where tasnif='SOURCE_UNRESOLVED'"):
        xom = r["manba_xom"] or ""
        bank_id = int(xom.split(":")[1]) if xom.startswith("bank:") \
            and xom.split(":")[1].isdigit() else None
        daftarda = bank_id in daftar if bank_id else False
        n = variant.get(r["id"], 0)
        struktura = ("STRUCTURE_OK" if n >= 2 else
                     "NO_OPTIONS" if n == 0 else "TOO_FEW_OPTIONS")
        dalil = izoh.get(r["id"], False)

        if daftarda:
            daraja = "SOURCE_LEVEL_DETERMINISTICALLY_RESOLVABLE"
        elif struktura == "STRUCTURE_OK" and dalil:
            daraja = "EXPERT_OR_SOURCE_DECISION_REQUIRED"
        else:
            daraja = "UNRESOLVED"
        daraja_sanoq[daraja] += 1

        blok = f"bank:{(bank_id // BLOK) * BLOK}-{(bank_id // BLOK) * BLOK + BLOK - 1}" \
            if bank_id else "bank:(id o'qilmadi)"
        kalit = (blok, struktura, "JAVOB_DALILI_BOR" if dalil else "JAVOB_DALILI_YOQ",
                 daraja)
        g = guruhlar[kalit]
        g["soni"] += 1
        g["mavzular"].add(r["topic_id"])
        if bank_id:
            g["id_min"] = bank_id if g["id_min"] is None else min(g["id_min"], bank_id)
            g["id_max"] = bank_id if g["id_max"] is None else max(g["id_max"], bank_id)

    qatorlar = []
    for (blok, struktura, dalil, daraja), g in sorted(
            guruhlar.items(), key=lambda kv: -kv[1]["soni"]):
        qatorlar.append({
            "klaster": f"{blok} | {struktura} | {dalil}",
            "import_bloki": blok,
            "bank_id_min": g["id_min"] or "",
            "bank_id_max": g["id_max"] or "",
            "struktura": struktura,
            "javob_dalili": dalil,
            "taksonomiya": "ESKI_ARXIV (section_no=0)",
            "provenans": "bank:<id> — question_bank daftarida topilmadi "
                         "(daftar id oralig'i 1..7140)",
            "hal_bolish_darajasi": daraja,
            "savol": g["soni"],
            "mavzu_soni": len(g["mavzular"]),
            "oquvchiga_ochiq": 0,
        })
    y = Path(a.manba)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    # ── KARANTIN ─────────────────────────────────────────────────
    kguruh: dict[tuple, dict] = defaultdict(
        lambda: {"soni": 0, "mavzular": set(), "namuna": None})
    ksanoq = Counter()
    for r in b.execute(
            "select id, manba_prefiksi, manba_xom, karantin_sababi, jiddiylik,"
            " nuqson_json, topic_id, dublikat_guruhi from savollar"
            " where tasnif='QUARANTINED'"):
        kodlar = tuple(sorted(json.loads(r["nuqson_json"] or "[]")))
        sabab = r["karantin_sababi"] or "?"
        pref = r["manba_prefiksi"]
        dalil = izoh.get(r["id"], False)

        if sabab == "DUBLIKAT":
            # Mazmun YO'QOLMAYDI: asl nusxa bankda turibdi.
            tiklash = "TECHNICALLY_RECOVERABLE"
        elif pref == "inova":
            # Manba beti aniq: INOVA PDF dan tiklanadi.
            tiklash = "SOURCE_RECOVERABLE"
        elif dalil:
            tiklash = "EXPERT_REQUIRED"
        else:
            tiklash = "UNRECOVERABLE_OR_UNKNOWN"
        ksanoq[tiklash] += 1

        kalit = (sabab, pref, kodlar, tiklash)
        g = kguruh[kalit]
        g["soni"] += 1
        g["mavzular"].add(r["topic_id"])
        g["namuna"] = g["namuna"] or r["manba_xom"]

    kqatorlar = []
    for (sabab, pref, kodlar, tiklash), g in sorted(
            kguruh.items(), key=lambda kv: -kv[1]["soni"]):
        kqatorlar.append({
            "klaster": f"{sabab} | {pref} | {'+'.join(kodlar) or '(nuqsonsiz)'}",
            "karantin_sababi": sabab,
            "manba_prefiksi": pref,
            "nuqson_kodlari": "+".join(kodlar),
            "tiklash_darajasi": tiklash,
            "savol": g["soni"],
            "mavzu_soni": len(g["mavzular"]),
            "namuna_source": g["namuna"] or "",
            "manba_dalili": ("INOVA PDF + savol darajasidagi provenans"
                             if pref == "inova"
                             else "question_bank daftari topilmadi"),
            "oquvchiga_ochiq": 0,
            "ochirilganmi": "YO'Q",
        })
    yk = Path(a.karantin)
    with open(yk, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kqatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(kqatorlar)

    print(f"SOURCE_UNRESOLVED klasteri : {len(qatorlar)} qator")
    print(f"   yig'indi: {sum(q['savol'] for q in qatorlar)}")
    for k, v in daraja_sanoq.most_common():
        print(f"   {v:>6}  {k}")
    print(f"\nKARANTIN klasteri          : {len(kqatorlar)} qator")
    print(f"   yig'indi: {sum(q['savol'] for q in kqatorlar)}")
    for k, v in ksanoq.most_common():
        print(f"   {v:>6}  {k}")
    print(f"\n-> {y}\n-> {yk}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
