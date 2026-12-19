# -*- coding: utf-8 -*-
"""Innova savolining ESKI, buzuq nusxasini chetlatadi.

Bankda Innova to'plami ikki yo'ldan kelgan:

  1. eski ommaviy import -- PDF bo'laklaridan (`Mock Innova to'plam
     2023 (2) (tNN)`). U `pdftotext` orqali o'qilgan, shuning uchun
     formulalar va sonlar joyida bo'lmasligi mumkin;
  2. yangi ko'chirma (`source_kind = 'innova'`) -- betlar RASM sifatida
     o'qilib, har savol mustaqil yechilib, kitobning kalit jadvali
     bilan solishtirilgan.

Bir savol ikkalasida ham bo'lsa, hujjatda IKKI MARTA chiqadi va biri
buzuq bo'ladi. Yangi nusxa har doim ustun: u tekshirilgan.

Eski nusxa O'CHIRILMAYDI -- `status` `takror` ga o'tadi, sababi
`qc_notes` ga yoziladi.

    python migrations/innova_takror_chetlash.py --quruq
    python migrations/innova_takror_chetlash.py
"""
from __future__ import annotations

import difflib
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Yangi ko'chirma qaysi qism-mavzularni TO'LIQ qamragan. Faqat shularda
# eski nusxani chetlatish xavfsiz: bo'lim boshdan-oxir ko'chirilgan,
# demak eski nusxadagi savol yangisida ham bor.
QAMRALGAN = {239, 247}

# Chegara YUQORI olingan. Qisqa savollarda 0,82 xavfli: «Yer uchun
# IKKINCHI kosmik tezlik necha km/s?» va «... UCHINCHI kosmik tezlik
# ...» o'xshashligi 0,96 chiqadi, holbuki bular ikki xil savol.
# Haqiqiy takrorlar amalda 0,98--1,00 beradi.
OXSHASHLIK = 0.95


def sodda(s: str) -> str:
    """Solishtirish uchun: LaTeX, variantlar va bo'shliqlar tashlanadi."""
    s = re.sub(r"\\begin\{tabular\}.*", "", s or "", flags=re.S)
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"[${}\\^_]", " ", s)
    s = s.replace("{,}", ",")
    return " ".join(s.lower().split())


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    yozuv, topilmagan = [], []
    for qism in sorted(QAMRALGAN):
        yangi = db.execute(
            "SELECT q.id AS qid, q.latex_body AS matn, q.dedup_key AS kalit "
            "FROM question_bank_v2 q WHERE q.subtopic_id = ? "
            "AND q.source_kind = 'innova'", (qism,)).fetchall()
        eski = db.execute(
            "SELECT q.id AS qid, q.latex_body AS matn, q.source_book AS kitob "
            "FROM question_bank_v2 q "
            "LEFT JOIN method_types m ON m.id = q.method_type_id "
            "WHERE COALESCE(m.subtopic_id, q.subtopic_id) = ? "
            "  AND q.status = 'qc_passed' "
            "  AND COALESCE(q.source_kind, '') <> 'innova' "
            "  AND LOWER(COALESCE(q.source_book, '')) LIKE '%innova%'",
            (qism,)).fetchall()
        if not yangi or not eski:
            continue
        yangi_s = [(r["qid"], sodda(r["matn"])) for r in yangi]
        n = 0
        for e in eski:
            es = sodda(e["matn"])
            eng, ball = None, 0.0
            for yid, ys in yangi_s:
                o = difflib.SequenceMatcher(None, es, ys).ratio()
                if o > ball:
                    eng, ball = yid, o
            if ball >= OXSHASHLIK:
                n += 1
                yozuv.append((f"Innova ko'chirmasi bilan takror "
                              f"(yangi id {eng}, o'xshashlik "
                              f"{ball:.2f})", e["qid"]))
            else:
                topilmagan.append((qism, e["qid"], ball, es[:70]))
        print(f"qism {qism}: yangi {len(yangi)}, eski {len(eski)}, "
              f"takror topildi {n}")

    print(f"\nchetlatiladi: {len(yozuv)}")
    if topilmagan:
        print(f"yangi ko'chirmada mos topilmagan eski savol: "
              f"{len(topilmagan)} -- ular TEGILMAYDI")
        for q, i, b, m in topilmagan[:8]:
            print(f"   qism {q} id {i} (eng yaqin {b:.2f}): {m}")
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        return 0

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany(
        "UPDATE question_bank_v2 SET status = 'takror', "
        "qc_notes = COALESCE(qc_notes || ' | ', '') || ? WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} eski nusxa chetlatildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
