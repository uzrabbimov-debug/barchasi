# -*- coding: utf-8 -*-
"""SOURCE_GROUNDED tarix kartalarini botga qo'shadi.

    python tools/qbank/tarix_grounded_import.py <baza> <import.json> [--yoz]

Sukut bo'yicha QURUQ yuguradi — baza o'zgarmaydi. Idempotent: `source='tgr:<item_id>'`.
Savol o'quvchiga tayyor BREND KARTA rasm bo'lib chiqadi (`tests.image_path`),
variant tugmalari `options` dan olinadi (`t5d` partiyasidagi kabi).

Bazadagi bir xil matnli savol topilsa YANGISI qo'shilmaydi (eskisi tegilmaydi) —
o'quvchi bitta savolni ikki marta ko'rmaydi.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import unicodedata
from datetime import datetime


def nz(s) -> str:
    s = unicodedata.normalize("NFKC", str(s)).lower()
    for a in "ʻ‘’`ʼ":
        s = s.replace(a, "'")
    return re.sub(r"[^a-z0-9а-я' ]+", " ", s).strip()


def main() -> int:
    baza, manba = sys.argv[1], sys.argv[2]
    yoz = "--yoz" in sys.argv
    qatorlar = json.load(open(manba, encoding="utf-8"))
    db = sqlite3.connect(baza)
    ustunlar = [r[1] for r in db.execute("pragma table_info(tests)")]
    mavzular = {r[0] for r in db.execute("select id from topics where subject_id=5")}
    bor = {r[0] for r in db.execute("select source from tests where source like 'tgr:%'")}
    eski_matn = {nz(r[0]) for r in db.execute(
        "select t.question_text from tests t join topics p on p.id=t.topic_id"
        " where p.subject_id=5 and t.is_published=1")}

    yangi, otkazildi = [], {"allaqachon bor": 0, "mavzu yo'q": 0, "rasm yo'q": 0, "matni takror": 0}
    for q in qatorlar:
        kalit = "tgr:" + q["item_id"]
        if kalit in bor:
            otkazildi["allaqachon bor"] += 1
        elif q["topic_id"] not in mavzular:
            otkazildi["mavzu yo'q"] += 1
        elif not os.path.exists(q["rasm"]):
            otkazildi["rasm yo'q"] += 1
        elif nz(q["q"]) in eski_matn:
            otkazildi["matni takror"] += 1
        else:
            eski_matn.add(nz(q["q"]))
            yangi.append((q, kalit))

    print(f"qo'shiladi: {len(yangi)} | o'tkazildi: {otkazildi}")
    if not yoz:
        print("QURUQ YUGURISH — baza o'zgarmadi.")
        return 0

    hozir = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    db.execute("BEGIN IMMEDIATE")
    try:
        for q, kalit in yangi:
            maydon = {
                "topic_id": q["topic_id"], "question_text": q["q"], "options": q["options"],
                "correct_option_id": q["key"], "explanation": "",
                "difficulty": min(3, max(1, int(q["daraja"] or 2))),
                "source": kalit, "is_premium_only": 0, "is_published": 1,
                "is_ai_generated": 0, "total_attempts": 0, "correct_attempts": 0,
                "created_at": hozir, "answer_kind": "mcq", "image_path": q["rasm"],
            }
            if "difficulty_level_5" in ustunlar and q.get("daraja5"):
                maydon["difficulty_level_5"] = int(q["daraja5"])
            nom = [k for k in maydon if k in ustunlar]
            db.execute(f"insert into tests ({','.join(nom)}) values ({','.join('?' * len(nom))})",
                       [maydon[k] for k in nom])
        db.commit()
    except Exception:
        db.rollback()
        raise

    print("quick_check:", db.execute("pragma quick_check").fetchone()[0])
    print("foreign_key_check:", db.execute("pragma foreign_key_check").fetchall() or "toza")
    print("tarix nashrdagi savol:", db.execute(
        "select count(*) from tests t join topics p on p.id=t.topic_id"
        " where p.subject_id=5 and t.is_published=1").fetchone()[0])
    print("tgr partiyasi:", db.execute(
        "select count(*) from tests where source like 'tgr:%'").fetchone()[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
