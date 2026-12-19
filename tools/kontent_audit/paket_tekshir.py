# -*- coding: utf-8 -*-
"""EKSPERT PAKETINING MEXANIK TEKSHIRUVI.

BU TEKSHIRUV MAZMUNGA TEGMAYDI. U tarixiy faktni, javobning
to'g'riligini yoki qiyinlik darajasini BAHOLAMAYDI — bular ekspert
ishi va bu skript ularga hech qanday taxmin qo'ymaydi.

Skript faqat DETERMINISTIK tekshirishi mumkin bo'lgan narsani
ko'radi: kalit variantlar orasidami, ikkita variant bir xil emasmi,
manba beti yozilganmi, paket ichida ayni savol takrorlanmayaptimi.

Maqsad — ekspertning vaqtini tejash: shubhali qatorlar oldindan
ajratiladi, lekin ularning HAM qarori ekspertda qoladi. Belgilar
`DECISION` ga aylanmaydi va paket faylining o'ziga yozilmaydi —
alohida faylga chiqadi, chunki paketdagi belgi ekspert qarorini
tortib yuborishi mumkin.

Belgilar:

    KALIT_VARIANTDA_YOQ    kalit harfi A..E orasida topilmadi
    KALIT_MATNI_MOS_EMAS   kalit harfi ko'rsatgan variant matni
                           `correct_answer_text` bilan mos emas
    VARIANT_TAKRORI        ikki variant matni bir xil
    VARIANT_BOSH           variant ustuni bo'sh
    VARIANT_KAM            ikkitadan kam variant
    MANBA_BETI_YOQ         oraliq savolda bet yozilmagan
    DARAJA_YOQ             oraliq savolda 1..5 daraja yo'q
    PAKETDA_TAKROR         paket ichida ayni mazmun ikki marta
    SAVOL_QISQA            savol matni 15 belgidan qisqa
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

VARIANT_USTUNLARI = ("A", "B", "C", "D", "E")


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[‘’ʻʼ'`´]", "'", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def mazmun_izi(q: dict) -> str:
    v = sorted(normalize(q.get(u, "")) for u in VARIANT_USTUNLARI
               if (q.get(u) or "").strip())
    xom = "|".join([normalize(q.get("question", ""))] + v)
    return hashlib.sha256(xom.encode("utf-8")).hexdigest()[:20]


def tekshir(q: dict) -> list[str]:
    belgi = []
    variantlar = {u: (q.get(u) or "").strip() for u in VARIANT_USTUNLARI}
    bor = {u: v for u, v in variantlar.items() if v}

    if len(normalize(q.get("question", ""))) < 15:
        belgi.append("SAVOL_QISQA")

    # Moslashtirish savollarida variant o'rniga bandlar bo'lishi mumkin.
    bandlari_bor = bool((q.get("matching_items") or "").strip())
    if len(bor) < 2 and not bandlari_bor:
        belgi.append("VARIANT_KAM")

    # Bo'sh oraliq: A va C to'ldirilgan, B bo'sh — bu import nuqsoni.
    if bor:
        oxirgi = max(VARIANT_USTUNLARI.index(u) for u in bor)
        for i in range(oxirgi + 1):
            if not variantlar[VARIANT_USTUNLARI[i]]:
                belgi.append("VARIANT_BOSH")
                break

    matnlar = [normalize(v) for v in bor.values()]
    if len(matnlar) != len(set(matnlar)):
        belgi.append("VARIANT_TAKRORI")

    kalit = (q.get("correct_answer") or "").strip().upper()
    if bor:
        if kalit not in bor:
            belgi.append("KALIT_VARIANTDA_YOQ")
        else:
            kutilgan = normalize(q.get("correct_answer_text", ""))
            if kutilgan and normalize(bor[kalit]) != kutilgan:
                belgi.append("KALIT_MATNI_MOS_EMAS")

    if q.get("REVIEW_SET") == "INTERMEDIATE_TEST":
        if not (q.get("source_page") or "").strip():
            belgi.append("MANBA_BETI_YOQ")
        daraja = (q.get("difficulty_level_5") or "").strip()
        if daraja not in {"1", "2", "3", "4", "5"}:
            belgi.append("DARAJA_YOQ")
    return belgi


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--paket", default="audit/tarix/EXPERT_REVIEW_PACKAGE.csv")
    p.add_argument("--csv", default="audit/tarix/PAKET_MEXANIK_TEKSHIRUV.csv")
    a = p.parse_args(argv)

    qatorlar = list(csv.DictReader(
        io.open(a.paket, encoding="utf-8-sig"), delimiter=";"))

    iz_guruh = defaultdict(list)
    for q in qatorlar:
        iz_guruh[mazmun_izi(q)].append(q["question_id"])

    natija, sanoq = [], Counter()
    for q in qatorlar:
        belgi = tekshir(q)
        guruh = iz_guruh[mazmun_izi(q)]
        if len(guruh) > 1:
            belgi.append("PAKETDA_TAKROR")
        for b in belgi:
            sanoq[b] += 1
        if not belgi:
            continue
        natija.append({
            "row_no": q.get("row_no", ""),
            "REVIEW_SET": q["REVIEW_SET"],
            "question_id": q["question_id"],
            "class": q.get("class", ""),
            "topic_name": q.get("topic_name", ""),
            "intermediate_test_id": q.get("intermediate_test_id", ""),
            "question": (q.get("question") or "")[:120],
            "correct_answer": q.get("correct_answer", ""),
            "FLAGS": "|".join(belgi),
            "takror_bilan": ",".join(x for x in guruh
                                     if x != q["question_id"]),
            "IZOH": "Bu MEXANIK belgi — mazmun bahosi emas. Qaror ekspertda.",
        })

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if natija:
        with open(yol, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(natija[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(natija)

    print(f"tekshirilgan qator : {len(qatorlar)}")
    print(f"belgi olgan qator  : {len(natija)}")
    print(f"TOZA qator         : {len(qatorlar) - len(natija)}")
    if sanoq:
        print("\n-- belgilar --")
        for k, v in sanoq.most_common():
            print(f"  {v:>4}  {k}")
    else:
        print("\nMexanik nuqson TOPILMADI.")
    print("\nMazmun bahosi berilmadi — DECISION ustuni bo'sh qoladi.")
    if natija:
        print(f"-> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
