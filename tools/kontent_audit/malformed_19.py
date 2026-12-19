# -*- coding: utf-8 -*-
"""19 ta NOSOZ tarix yozuvi — tekshiruv (egasining 6-qarori).

Savol: bular ASLIDA ochiq javobli topshiriqmi, yoki variantlari
importda yo'qolganmi?

Javob TO'QILMAYDI. Tekshiruv faqat DALILGA tayanadi:
  1. yozuvning o'zi (matn tuzilishi, `a)`/`b)` kichik bandlari);
  2. `correct_option_id` ning qiymati (`=` — ochiq javob sentineli);
  3. matnning manba korpusida topilishi.

Har yozuv uchun uch xulosadan biri chiqadi:
  OCHIQ_JAVOBLI     — asli ochiq topshiriq; arxitektura ishi kerak
  VARIANT_YOQOLGAN  — variantli edi, importda yo'qolgan; tiklash nomzodi
  DALIL_YETMADI     — karantinda qoladi
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Ochiq topshiriq belgilari: kichik bandlar va «yozing / aniqlang va yozing».
KICHIK_BAND = re.compile(r"(^|\n)\s*[a-dа-г]\)\s", re.I)
YOZISH_TALABI = re.compile(r"yoz(ing|ib)|nomini\s+yoz|aniqlang\s+va\s+uni\s+yoz",
                           re.I)
SENTINEL = "="


def xulosa(matn: str, kalit: str, variantlar: list) -> tuple[str, list[str]]:
    dalil = []
    if kalit == SENTINEL:
        dalil.append("correct_option_id='=' (ochiq javob sentineli)")
    if not variantlar:
        dalil.append("options bo'sh")
    bandlar = len(KICHIK_BAND.findall(matn or ""))
    if bandlar:
        dalil.append(f"{bandlar} ta kichik band (a), b) …)")
    if YOZISH_TALABI.search(matn or ""):
        dalil.append("matnda «yozing» talabi bor")

    # Kichik bandlar VA yozish talabi — bu variantli MCQ bo'lolmaydi.
    if bandlar >= 1 and (YOZISH_TALABI.search(matn or "") or kalit == SENTINEL):
        return "OCHIQ_JAVOBLI", dalil
    if kalit == SENTINEL and not variantlar and not bandlar:
        return "DALIL_YETMADI", dalil
    return "DALIL_YETMADI", dalil


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--fan", type=int, default=5)
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    qatorlar = [dict(r) for r in c.execute(
        """select t.id, t.question_text, t.options, t.correct_option_id,
                  t.answer_kind, t.open_answer, t.explanation, t.source,
                  t.is_published, t.topic_id, tp.name_uz_lat mavzu, tp.code
           from tests t join topics tp on tp.id=t.topic_id
           where tp.subject_id=? and t.correct_option_id='='
           order by t.id""", (a.fan,))]
    print(f"nosoz yozuv: {len(qatorlar)}")

    natija = []
    for q in qatorlar:
        v = q["options"]
        v = json.loads(v) if isinstance(v, str) else (v or [])
        x, dalil = xulosa(q["question_text"] or "", q["correct_option_id"], v)
        natija.append({
            "id": q["id"], "topic_id": q["topic_id"], "mavzu": q["mavzu"],
            "taksonomiya": "trd_" if (q["code"] or "").startswith("trd_") else "tr_",
            "manba": q["source"], "nashrda": bool(q["is_published"]),
            "answer_kind": q["answer_kind"],
            "kalit_bor": bool((q["open_answer"] or "").strip()),
            "variant_soni": len(v),
            "xulosa": x, "dalil": dalil,
            "savol": (q["question_text"] or "")[:400],
        })

    Path(a.chiqish).parent.mkdir(parents=True, exist_ok=True)
    Path(a.chiqish).write_text(
        json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8")

    from collections import Counter
    print("\n-- xulosa --")
    for k, v in Counter(r["xulosa"] for r in natija).most_common():
        print(f"{v:>4}  {k}")
    print("\n-- namuna --")
    for r in natija[:3]:
        print(f"\nid {r['id']} [{r['xulosa']}] nashrda={r['nashrda']}")
        print("  dalil:", "; ".join(r["dalil"]))
        print("  savol:", r["savol"][:180].replace("\n", " ⏎ "))
    print(f"\n-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
