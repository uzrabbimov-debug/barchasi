# -*- coding: utf-8 -*-
"""FIZIKA — NOSOZ YOZUVLARNI ANIQ TASNIFLASH (6- va 7-band).

Egasining talabi: «721 malformed» degan raqamni takrorlash yetarli
emas, har bir yozuv NEGA nosozligi aytilishi kerak. Shuning uchun bu
yerda taxmin emas, DALIL bo'yicha besh guruh:

  A  OCHIQ_JAVOB        savolning o'zi hisob-kitob topshirig'i:
                        «a) ... b) ...» bandlari bor, variant kutilmaydi
  B  VARIANT_YOQOLGAN   MCQ ko'rinishida, lekin `options` bo'sh/kam
  C  KALIT_YOQOLGAN     variantlar bor, `correct_option_id` ulardan
                        birortasiga mos kelmaydi
  D  PARSE_XATOSI       `options` JSON sifatida o'qilmaydi yoki
                        variantlar savol matni ichida qolib ketgan
  E  BOSHQA             yuqoridagilarga tushmadi — inson ko'rigi

MUHIM: bu vosita HECH QANDAY javob TO'QIMAYDI va hech narsani
tuzatmaydi. U faqat tasniflaydi, `recoverable` ustuniga esa matnga
emas, MANBA DALILI bor-yo'qligiga qarab javob beradi.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# «a) ... b) ...» — ochiq javobli ko'p bandli topshiriq belgisi.
BANDLAR = re.compile(r"(?<![\w])[a-eA-E]\s*\)\s*\S")
# Import qoldig'i: javob varianti savol matni ichida qolib ketgan.
QOLDIQ = re.compile(r"(?m)^\s*[A-D]\s*[).]\s+\S")

A, B, C, D, E = ("A_OCHIQ_JAVOB", "B_VARIANT_YOQOLGAN", "C_KALIT_YOQOLGAN",
                 "D_PARSE_XATOSI", "E_BOSHQA")


def tasnifla(matn: str, xom_options: str, kalit: str,
             ochiq_javob: str) -> tuple[str, str, int, str]:
    """-> (guruh, dalil, variant_soni, kalit_holati)"""
    try:
        opts = json.loads(xom_options or "[]")
        if not isinstance(opts, list):
            raise ValueError("ro'yxat emas")
        parse_xato = False
    except Exception:                                  # noqa: BLE001
        opts, parse_xato = [], True

    idlar = [str(o.get("id", "")) for o in opts if isinstance(o, dict)]
    n = len(opts)

    if parse_xato:
        return D, "`options` ustuni JSON sifatida o'qilmadi", -1, "?"
    # Variantlar joyida, lekin kalit yo'q YOKI variantlarning birortasiga
    # ham mos kelmaydi — ikkisi ham «kalit yo'qolgan» hodisasi.
    if n >= 2 and kalit not in idlar:
        sabab = (f"kalit «{kalit}» variant id lari {idlar} ichida yo'q"
                 if kalit else "`correct_option_id` bo'sh, variantlar joyida")
        return C, sabab, n, "YOQ"
    if n == 0 and QOLDIQ.search(matn or ""):
        return D, "variantlar savol MATNI ichida qolgan (import qoldig'i)", 0, \
            ("BOR" if kalit else "YOQ")
    bandlar = len(BANDLAR.findall(matn or ""))
    if n == 0 and bandlar >= 2:
        return A, (f"savolda {bandlar} ta «a) b) …» bandi bor, "
                   "variant kutilmaydi"), 0, \
            ("BOR" if (kalit or ochiq_javob) else "YOQ")
    if n < 2:
        return B, f"MCQ, lekin variant soni {n}", n, ("BOR" if kalit else "YOQ")
    return E, "yuqoridagi naqshlarning birortasiga tushmadi", n, \
        ("BOR" if kalit else "YOQ")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--fan", type=int, default=4)
    p.add_argument("--nuqsonlar", default="audit/fizika/nuqsonlar.jsonl")
    p.add_argument("--csv", default="audit/fizika/MALFORMED_CLASSIFICATION.csv")
    a = p.parse_args(argv)

    belgili = set()
    for l in open(a.nuqsonlar, encoding="utf-8"):
        r = json.loads(l)
        k = set(r.get("nuqson") or [])
        if {"TOO_FEW_OPTIONS", "INVALID_CORRECT_KEY"} & k:
            belgili.add(r["id"])

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzu = {r["id"]: (r["code"], r["title"], r["section_no"])
             for r in c.execute("select id, code, name_uz_lat as title, section_no from topics")}

    qatorlar, guruh, nashrda = [], Counter(), Counter()
    for r in c.execute(
            "select t.id, t.topic_id, t.source, t.question_text, t.options,"
            " t.correct_option_id, t.open_answer, t.answer_kind, t.is_published"
            " from tests t join topics tp on tp.id=t.topic_id"
            " where tp.subject_id=? order by t.id", (a.fan,)):
        if r["id"] not in belgili:
            continue
        g, dalil, n, kalit_holati = tasnifla(
            r["question_text"], r["options"], r["correct_option_id"] or "",
            r["open_answer"] or "")
        guruh[g] += 1
        if r["is_published"]:
            nashrda[g] += 1
        kod, sarlavha, bolim = mavzu.get(r["topic_id"], ("?", "?", None))
        pref = (r["source"] or "(bosh)").split(":")[0]
        # Tiklanish imkoni MANBA DALILIGA bog'liq, matnga emas.
        tiklanadimi = "HA_MANBADAN" if pref == "inova" else "YOQ_MANBA_TOPILMADI"
        qatorlar.append({
            "question_id": r["id"],
            "guruh": g,
            "topic_id": r["topic_id"],
            "topic_code": kod,
            "topic": sarlavha,
            "section_no": bolim,
            "source": r["source"] or "",
            "source_prefiks": pref,
            "source_page": (r["source"] or "").split(":")[-1]
                           if pref == "inova" else "",
            "answer_kind": r["answer_kind"] or "",
            "options_count": n,
            "correct_key": r["correct_option_id"] or "",
            "kalit_holati": kalit_holati,
            "open_answer_bormi": 1 if (r["open_answer"] or "").strip() else 0,
            "is_published": r["is_published"],
            "student_facing": 0,
            "issue": dalil,
            "recoverable": tiklanadimi,
            "authoritative_evidence":
                "INOVA PDF + savol darajasidagi provenans" if pref == "inova"
                else "YO'Q — `bank:<id>` daftari topilmadi",
            "question": (r["question_text"] or "")[:200].replace("\n", " "),
        })

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    print(f"belgilangan yozuv: {len(qatorlar)}")
    for g in (A, B, C, D, E):
        print(f"  {guruh.get(g, 0):>6}  {g:<20} nashrda: {nashrda.get(g, 0)}")
    print(f"\nSTUDENT-FACING nosoz yozuv: {sum(nashrda.values())}")
    print("Hech bir javob TO'QILMADI, hech bir yozuv o'zgartirilmadi.")
    print(f"-> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
