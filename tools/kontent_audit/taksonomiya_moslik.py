# -*- coding: utf-8 -*-
"""TAKSONOMIYA MOSLIK MATRITSASI — tr_* (51) va trd_* (339) (8-qaror).

KO'R-KO'RONA MERGE QILINMAYDI. Matritsa faqat NOMZOD ko'rsatadi va
har qator uchun DALIL ASOSINI yozadi.

MUHIM CHEKLOV, ochiq aytiladi: loyihada tr_* -> trd_* uchun
AVTORITET manba topilmadi.
  · `data/tarix_qayta_moslik.json` — tekshirildi, u BOSHQA xarita:
    kalitlari trd_* mavzu id lari, qiymatlari esa `topics` da umuman
    yo'q (810..1441 oralig'i).
  · `fanlar/tarix/mundarija/Tarix_Mavzu_va_qism_mavzular.xlsx` va
    `PREMIUM_QOLLANMA/00_INDEX/tarix_mavzular_master.xlsx` — darslik
    daraxti uchun, tematik daraxt bilan ko'prik emas.

Shu sababli dalil asosi LEKSIK va DETERMINISTIK:

  EXACT          nomlar normallashgandan keyin AYNAN teng
  SEMANTIC       kalit so'zlar ustma-ust tushadi (Jaccard >= chegara)
  PARENT_CHILD   tr_* nomi trd_* nomining ichida (yoki teskari)
  NO_MATCH       ishonchli nomzod yo'q

`SEMANTIC` va `PARENT_CHILD` HAR DOIM `requires_human_review=YES`:
leksik ustma-ustlik pedagogik moslik degani emas.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

JACCARD_CHEGARA = 0.45

# Ma'no tashimaydigan so'zlar — ular ustma-ustlikni sun'iy oshiradi.
TOXTASH = {"va", "bilan", "uchun", "asrlarda", "asrda", "davrida", "davri",
           "yillarda", "yilda", "ning", "dagi", "da", "ga", "ni", "hamda",
           "hamma", "boshqa", "yangi", "eski", "katta", "kichik", "birinchi",
           "ikkinchi", "sinf", "kirish", "tarixi", "tarix"}


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc'`\u00b4]", "'", s)
    # Boshdagi raqamli tartib («1.2 », «015a ») olib tashlanadi.
    s = re.sub(r"^\s*\d+(\.\d+)*[a-z]?\s*[.)-]?\s*", "", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def kalit_sozlar(s: str) -> set[str]:
    return {w for w in normalize(s).split() if len(w) > 3 and w not in TOXTASH}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--csv", required=True)
    p.add_argument("--json", default=None)
    p.add_argument("--korik-csv", default=None,
                   help="metodist to'ldiradigan ko'rik varag'i")
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    def daraxt(naqsh: str):
        return [dict(r) for r in c.execute(
            "select id, code, name_uz_lat nom, section_no,"
            " (select count(*) from tests t where t.topic_id=topics.id) savol,"
            " (select count(*) from subtopics s where s.topic_id=topics.id) qism"
            " from topics where subject_id=5 and code like ? escape '\\'"
            " order by \"order\"", (naqsh,))]

    tr = daraxt("tr\\_%")
    trd = daraxt("trd\\_%")
    print(f"tr_*: {len(tr)}   trd_*: {len(trd)}")

    trd_kalit = {t["id"]: kalit_sozlar(t["nom"]) for t in trd}
    trd_norm = {t["id"]: normalize(t["nom"]) for t in trd}

    qatorlar = []
    sanoq = {"EXACT": 0, "SEMANTIC": 0, "PARENT_CHILD": 0, "NO_MATCH": 0}
    for t in tr:
        n = normalize(t["nom"])
        k = kalit_sozlar(t["nom"])

        aniq = [x for x in trd if trd_norm[x["id"]] == n]
        if aniq:
            tur, nomzod, asos = "EXACT", aniq[0], "normallashgan nom AYNAN teng"
            ball = 1.0
        else:
            ballar = sorted(
                ((jaccard(k, trd_kalit[x["id"]]), x) for x in trd),
                key=lambda kv: (-kv[0], kv[1]["id"]))
            eng, nomzod = (ballar[0] if ballar else (0.0, None))
            ball = eng
            ichida = [x for x in trd
                      if n and (n in trd_norm[x["id"]] or trd_norm[x["id"]] in n)]
            if ichida:
                tur, nomzod = "PARENT_CHILD", ichida[0]
                asos = "bir nom ikkinchisining ICHIDA"
                ball = max(ball, 0.0)
            elif ball >= JACCARD_CHEGARA:
                tur = "SEMANTIC"
                asos = (f"kalit so'z ustma-ustligi (Jaccard {ball:.2f}): "
                        + ", ".join(sorted(k & trd_kalit[nomzod["id"]])[:6]))
            else:
                tur, nomzod = "NO_MATCH", None
                asos = (f"eng yaqin nomzod ham chegaradan past "
                        f"(Jaccard {ball:.2f} < {JACCARD_CHEGARA})")
        sanoq[tur] += 1

        qatorlar.append({
            "old_topic_id": t["id"],
            "taxonomy_family": "tr_ (tematik MS xaritasi)",
            "topic_name": t["nom"],
            "old_question_count": t["savol"],
            "old_subtopic_count": t["qism"],
            "canonical_candidate_id": nomzod["id"] if nomzod else "",
            "canonical_candidate": nomzod["nom"] if nomzod else "",
            "candidate_family": "trd_ (darslik daraxti)" if nomzod else "",
            "candidate_section_no": nomzod["section_no"] if nomzod else "",
            "candidate_question_count": nomzod["savol"] if nomzod else "",
            "mapping_type": tur,
            "confidence_basis": asos,
            # Avtoritet manba YO'Q — buni yashirmaymiz.
            "source_evidence": "AVTORITET MANBA TOPILMADI (moduldagi izohga qarang)",
            "requires_human_review": "NO" if tur == "EXACT" else "YES",
        })

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    # ── INSON KO'RIGI VARAG'I (15-band) ──────────────────────────
    # Matritsa mashina uchun, bu varaq ODAM uchun: ortiqcha ustunlar
    # olib tashlanadi, qaror ustunlari BO'SH qo'shiladi.
    if a.korik_csv:
        korik = []
        for q in qatorlar:
            korik.append({
                "old_topic_id": q["old_topic_id"],
                "old_topic_name": q["topic_name"],
                "old_question_count": q["old_question_count"],
                "candidate_topic_id": q["canonical_candidate_id"],
                "candidate_topic_name": q["canonical_candidate"],
                "candidate_section_no": q["candidate_section_no"],
                "mapping_type": q["mapping_type"],
                "source_evidence": q["source_evidence"],
                "confidence_basis": q["confidence_basis"],
                # Quyidagi ikkitasi METODIST uchun — bo'sh qoladi.
                "REVIEWER_DECISION": "",
                "COMMENT": "",
            })
        ky = Path(a.korik_csv)
        ky.parent.mkdir(parents=True, exist_ok=True)
        with open(ky, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(korik[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(korik)
        print(f"-> {ky}  ({len(korik)} qator, qaror ustunlari BO'SH)")

    print("\n-- moslik turi --")
    for k, v in sanoq.items():
        print(f"{v:>4}  {k}")
    inson = sum(1 for q in qatorlar if q["requires_human_review"] == "YES")
    print(f"\ninson ko'rigi shart: {inson} / {len(qatorlar)}")
    print(f"tr_* dagi savol: {sum(t['savol'] for t in tr)}")
    print(f"-> {yol}")

    if a.json:
        Path(a.json).write_text(json.dumps({
            "chegara": JACCARD_CHEGARA,
            "avtoritet_manba": None,
            "tekshirilgan_nomzod_manbalar": [
                "data/tarix_qayta_moslik.json — BOSHQA xarita (kalit trd_*, "
                "qiymat topics da yo'q)",
                "fanlar/tarix/mundarija/Tarix_Mavzu_va_qism_mavzular.xlsx",
                "fanlar/tarix/PREMIUM_QOLLANMA/00_INDEX/tarix_mavzular_master.xlsx",
            ],
            "sanoq": sanoq, "qatorlar": qatorlar,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"-> {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
