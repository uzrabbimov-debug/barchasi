# -*- coding: utf-8 -*-
"""FIZIKA — NOSOZ YOZUVLARNI TIKLASH MANIFESTLARI (B, C, D bandlari).

Uchta fayl yasaladi va uchalasining YIG'INDISI aniq:

  OPEN_RESPONSE_RECOVERY.csv   393  (A guruh — haqiqiy ochiq javob)
  MCQ_OPTION_RECOVERY.csv      328  (B guruh — variantlar yo'qolgan)
  MALFORMED_13_REVIEW.csv       13  (C guruh — kalit yo'qolgan)

AVTORITET MANBA QAYERDA. `bank:<id>` ko'rsatkichi `question_bank`
daftariga ishora qiladi. Daftar bazada BOR, lekin:

  · unda 7 140 yozuv va id oralig'i 1..7 140;
  · fizikadagi `bank:` id lari 22 661..43 825;
  · kesishma NOL;
  · daftardagi `answer` ustuni 7 140 yozuvning HAMMASIDA bo'sh.

Ya'ni variantlarni va kalitni qaytaradigan avtoritet manba
TOPILMADI. Shu sababli `RECOVERABLE_EXACT` — variantlar to'plami
va kaliti manbadan AYNAN qaytadigan holat — noldan boshlanadi va
faqat haqiqiy dalil topilganda oshadi.

YOZUVNING ICHIDAGI DALIL. `explanation` ustunida to'liq yechim
saqlangan va ko'p yozuvda javob ochiq aytilgan («Javob: 100 J»,
«(E varianti)»). Bu AI tahmini emas — yozuvning o'z maydoni.
Lekin u faqat JAVOBni beradi, DISTRAKTORlarni bermaydi: shu
sababli bunday yozuv `SOURCE_FOUND_BUT_AMBIGUOUS` bo'ladi —
MCQ ni qayta tiklash uchun yetarli emas, chunki qolgan
variantlarni yozish = SAVOL TO'QISH.

HECH QAYERDA: variant yaratilmaydi, javob taxmin qilinmaydi,
yozuv o'zgartirilmaydi. Bu vosita faqat MANIFEST yozadi.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# «Javob: 80 J», «Javob 100 J», «javobi 25 m»
JAVOB_SOZI = re.compile(r"javob(?:i|:|\s)", re.I)
# «(E varianti)», «kalit E», «E variant»
VARIANT_HARFI = re.compile(r"\(([A-E])\s*variant|kalit\s*([A-E])\b"
                           r"|\b([A-E])\s*variant", re.I)
# Ochiq javobli topshiriqning bandlari: «a)», «b)», «c)»
BAND = re.compile(r"(?<![\w])([a-e])\s*\)")
SON = re.compile(r"-?\d+(?:[.,]\d+)?")
TEG = re.compile(r"<[^>]+>")


def tozala(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s or "")).strip()


def sonlar(s: str) -> set[str]:
    return {m.group(0).replace(",", ".").rstrip("0").rstrip(".")
            for m in SON.finditer(s or "")}


def javob_dalili(izoh: str) -> tuple[str, str]:
    """(dalil_kodi, topilgan harf) — yozuvning O'Z izohidan."""
    m = VARIANT_HARFI.search(izoh or "")
    harf = next((g for g in (m.groups() if m else ()) if g), "") if m else ""
    if harf:
        return "KEY_LETTER_IN_EXPLANATION", harf.upper()
    if JAVOB_SOZI.search(izoh or ""):
        return "ANSWER_VALUE_IN_EXPLANATION", ""
    if izoh:
        return "SOLUTION_ONLY_NO_STATED_ANSWER", ""
    return "NO_EVIDENCE", ""


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--tasnif", default="audit/fizika/MALFORMED_CLASSIFICATION.csv")
    p.add_argument("--ochiq", default="audit/fizika/OPEN_RESPONSE_RECOVERY.csv")
    p.add_argument("--mcq", default="audit/fizika/MCQ_OPTION_RECOVERY.csv")
    p.add_argument("--c13", default="audit/fizika/MALFORMED_13_REVIEW.csv")
    a = p.parse_args(argv)

    guruh = {int(r["question_id"]): r for r in csv.DictReader(
        io.open(a.tasnif, encoding="utf-8-sig"), delimiter=";")}

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    # Avtoritet daftar holati — dalil sifatida o'lchanadi, aytilmaydi.
    daftar = {r[0] for r in c.execute("select id from question_bank")}
    daftar_kalit = c.execute(
        "select count(*) from question_bank where answer is not null"
        " and trim(answer)<>''").fetchone()[0]

    ochiq, mcq, c13 = [], [], []
    sanoq = Counter()
    for r in c.execute(
            "select t.id, t.topic_id, t.source, t.question_text, t.options,"
            " t.correct_option_id, t.open_answer, t.explanation, t.image_path,"
            " t.is_published, tp.code, tp.name_uz_lat from tests t"
            " join topics tp on tp.id=t.topic_id order by t.id"):
        g = guruh.get(r["id"])
        if not g:
            continue
        izoh = tozala(TEG.sub(" ", r["explanation"] or ""))
        dalil, harf = javob_dalili(izoh)
        bank_id = (r["source"] or "").split(":")[1] if (r["source"] or "").startswith(
            "bank:") else ""
        daftarda = int(bank_id) in daftar if bank_id.isdigit() else False
        umumiy = {
            "question_id": r["id"],
            "topic_id": r["topic_id"],
            "topic_code": r["code"],
            "topic": r["name_uz_lat"],
            "source": r["source"] or "",
            "is_published": r["is_published"],
            "student_facing": 0,
            "izoh_uzunligi": len(izoh),
            "izoh_dalili": dalil,
        }

        if g["guruh"] == "A_OCHIQ_JAVOB":
            savol = tozala(r["question_text"])
            bandlar = sorted({m.group(1).lower() for m in BAND.finditer(savol)})
            izoh_bandlari = sorted({m.group(1).lower()
                                    for m in BAND.finditer(izoh)})
            qoplangan = [b for b in bandlar if b in izoh_bandlari]
            # Tiklash yo'li: savol MCQ ga aylantirilmaydi, ochiq javob
            # bo'lib qoladi. Javob izohda bor-yo'qligi dalil bilan.
            holat = ("ANSWER_EVIDENCE_IN_RECORD"
                     if len(qoplangan) == len(bandlar) and bandlar
                     else "PARTIAL_ANSWER_EVIDENCE" if qoplangan
                     else "NO_PART_LEVEL_EVIDENCE")
            sanoq["A:" + holat] += 1
            ochiq.append(umumiy | {
                "band_soni": len(bandlar),
                "bandlar": ",".join(bandlar),
                "izohda_qoplangan_band": ",".join(qoplangan),
                "open_answer_hozir": (r["open_answer"] or "").strip(),
                "correct_option_id_hozir": r["correct_option_id"] or "",
                "answer_kind_taklifi": "open" if len(bandlar) <= 1 else "multi_open",
                "tiklash_holati": holat,
                "tiklash_yoli": "izohdagi yechimni ekspert tekshiradi va "
                                "`open_answer` ga band-band yoziladi",
                "avtoritet_manba": "YO'Q — question_bank daftarida bu id yo'q",
                "ai_javob_yaratdimi": "YO'Q",
                "savol": tozala(r["question_text"])[:300],
            })
        elif g["guruh"] == "B_VARIANT_YOQOLGAN":
            # Variantlar to'plami hech qaerda yo'q: daftar topilmadi,
            # matn ichida ham variant qolmagan (D guruh 0 chiqqani shundan).
            if daftarda:
                holat = "RECOVERABLE_EXACT"
            elif dalil in ("KEY_LETTER_IN_EXPLANATION",
                           "ANSWER_VALUE_IN_EXPLANATION"):
                holat = "SOURCE_FOUND_BUT_AMBIGUOUS"
            else:
                holat = "SOURCE_NOT_FOUND"
            sanoq["B:" + holat] += 1
            mcq.append(umumiy | {
                "bank_id": bank_id,
                "daftarda_bormi": "HA" if daftarda else "YO'Q",
                "options_hozir": r["options"] or "",
                "correct_option_id_hozir": r["correct_option_id"] or "",
                "izohdagi_harf": harf,
                "tiklash_holati": holat,
                "nega": {
                    "RECOVERABLE_EXACT": "daftarda yozuv topildi",
                    "SOURCE_FOUND_BUT_AMBIGUOUS":
                        "javob izohda bor, lekin DISTRAKTORLAR yo'q — "
                        "MCQ ni tiklash uchun yetarli emas",
                    "SOURCE_NOT_FOUND":
                        "na daftar, na izohda javob dalili",
                }[holat],
                "ai_variant_yaratdimi": "YO'Q",
                "savol": tozala(r["question_text"])[:300],
            })
        elif g["guruh"] == "C_KALIT_YOQOLGAN":
            try:
                import json
                opts = json.loads(r["options"] or "[]")
            except Exception:                               # noqa: BLE001
                opts = []
            matnlar = [tozala(o.get("text") or "") for o in opts]
            idlar = [str(o.get("id") or "") for o in opts]
            # Kalit izohdan MEXANIK aniqlanadimi: izohdagi sonlar
            # variantlardan FAQAT BITTASIGA to'liq mos kelsa.
            izoh_sonlari = sonlar(izoh)
            moslar = [i for i, t in enumerate(matnlar)
                      if t and sonlar(t) and sonlar(t) <= izoh_sonlari]
            if harf and harf in idlar:
                holat = "KEY_STATED_IN_EXPLANATION"
            elif len(moslar) == 1:
                holat = "KEY_DERIVABLE_UNIQUE_MATCH"
            elif len(moslar) > 1:
                holat = "KEY_AMBIGUOUS_MULTIPLE_MATCH"
            else:
                holat = "EXPERT_REQUIRED_NO_MECHANICAL_MATCH"
            sanoq["C:" + holat] += 1
            c13.append(umumiy | {
                "source_page": (r["source"] or "").split(":")[-1],
                "image_path": r["image_path"] or "",
                "rasm_diskda": "HA" if r["image_path"] else "-",
                "variant_soni": len(opts),
                "variant_idlari": "|".join(idlar),
                "variantlar": " | ".join(matnlar),
                "izohdagi_harf": harf,
                "mexanik_mos_variant": ",".join(idlar[i] for i in moslar),
                "tiklash_holati": holat,
                "qaror": "",
                "ekspert_izohi": "",
                "ai_kalit_qoydimi": "YO'Q",
                "savol": tozala(r["question_text"])[:300],
                "izoh": izoh[:400],
            })

    for yol, qatorlar in ((a.ochiq, ochiq), (a.mcq, mcq), (a.c13, c13)):
        y = Path(yol)
        y.parent.mkdir(parents=True, exist_ok=True)
        with open(y, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qatorlar)

    print(f"question_bank daftari: {len(daftar)} yozuv, "
          f"kaliti bor: {daftar_kalit}")
    print(f"\nOPEN_RESPONSE_RECOVERY : {len(ochiq)}")
    print(f"MCQ_OPTION_RECOVERY    : {len(mcq)}")
    print(f"MALFORMED_13_REVIEW    : {len(c13)}")
    print(f"JAMI                   : {len(ochiq) + len(mcq) + len(c13)}")
    print("\n-- holatlar --")
    for k in sorted(sanoq):
        print(f"   {sanoq[k]:>5}  {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
