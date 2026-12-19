# -*- coding: utf-8 -*-
"""Tarix taksonomiyasi: Excel'da bor, production'da yo'q ikki mavzu tuguni (reja + staging).

    8-005  «Jaloliddin Manguberdi Xorazmshohlar davlatini tiklash yo'lida»  (8-004 bilan birlashtirilmaydi)
    10-1a  «Rossiya imperiyasi bosqini arafasida Buxoro amirligi, Qo'qon va Xiva
            xonliklaridagi ijtimoiy-siyosiy va iqtisodiy ahvol»              (10-2 bilan birlashtirilmaydi)

KOD. Production konvensiyasi `trd_{sinf}_{NNN}`, lekin NNN — production ketma-ketligi,
Excel raqami EMAS: 8-sinfda `trd_8_005` allaqachon «Chig'atoy ulusining tashkil topishi»
(Excel 006). Shuning uchun yangi tugun oldingi mavzu kodiga harf qo'shadi:
    8-005 → trd_8_004a  (445 trd_8_004 dan keyin)
    10-1a → trd_10_001a (563 trd_10_001 «Kirish» dan keyin)
Excel kodi («8-005», «10-1a») bazaga yozilmaydi — quvurning alias jadvalida turadi.
`section_no` INTEGER o'z holicha (81, 101): «1a» ni 1 yoki 2 ga majburlab buzmaymiz.

TARTIB. `topics.order` BUTUN son va qo'shni mavzular orasida bo'sh joy yo'q
(8-004=106, 8-005(Chig'atoy)=107; 10-001=224, 10-002=225). Ko'p joy faqat
`order_by(Topic.order)` bilan saralaydi (tie-break yo'q), shuning uchun teng `order`
tartibni tasodifiy qiladi. Ikki yo'l:
    A) SHIFT  — keyingi hamma tarix mavzulari `order`+1, yangi tugun bo'shagan joyga
               (UPDATE mavjud qatorlarda — production'da alohida MA'QUL kerak)
    B) APPEND — `order` = MAX+1 (hech bir qator o'zgarmaydi), lekin mavzu kitob oxirida
               ko'rinadi → o'quv oqimi buziladi; tavsiya etilmaydi
Staging'da A qo'llanadi; production uchun faqat reja chiqariladi (`plan`) — STOP.

    python migrations/tarix_taxonomy_nodes_20260914.py plan data/ai_ustoz.db
    python migrations/tarix_taxonomy_nodes_20260914.py staging data/tarix_uzzehn_batches/<batch>/staging.db
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
PRODUCTION = (ILDIZ / "data" / "ai_ustoz.db").resolve()
STAGING_BELGISI = "history_uzzehn_staging"
TARIX = 5

TUGUNLAR = [
    {"excel": "8-005", "code": "trd_8_004a", "after_code": "trd_8_004", "section_no": 81,
     "name_uz_lat": "Jaloliddin Manguberdi Xorazmshohlar davlatini tiklash yo‘lida"},
    {"excel": "10-1a", "code": "trd_10_001a", "after_code": "trd_10_001", "section_no": 101,
     "name_uz_lat": "Rossiya imperiyasi bosqini arafasida Buxoro amirligi, Qo‘qon va Xiva xonliklaridagi "
                    "ijtimoiy-siyosiy va iqtisodiy ahvol"},
]

_KIR = [("o‘", "ў"), ("g‘", "ғ"), ("O‘", "Ў"), ("G‘", "Ғ"), ("sh", "ш"), ("Sh", "Ш"), ("ch", "ч"), ("Ch", "Ч"),
        ("yo", "ё"), ("Yo", "Ё"), ("yu", "ю"), ("Yu", "Ю"), ("ya", "я"), ("Ya", "Я"), ("’", "ъ")]
_HARF = dict(zip("abdefghijklmnopqrstuvxyzABDEFGHIJKLMNOPQRSTUVXYZ",
                 "абдефгҳижклмнопқрстувхйзАБДЕФГҲИЖКЛМНОПҚРСТУВХЙЗ"))


def kirill(s: str) -> str:
    """Taxminiy o'girish — ekspert tekshiradi (`cyr_verified: false`)."""
    for a, b in _KIR:
        s = s.replace(a, b)
    return "".join(_HARF.get(c, c) for c in s)


def reja(conn: sqlite3.Connection) -> dict:
    ustunlar = [(c[1], c[2], bool(c[3])) for c in conn.execute("pragma table_info(topics)")]
    rejalar = []
    for t in TUGUNLAR:
        bor = conn.execute("select id from topics where code=?", (t["code"],)).fetchone()
        oldingi = conn.execute('select id, "order", section, icon, target_goal, section_no from topics '
                               'where code=? and subject_id=?', (t["after_code"], TARIX)).fetchone()
        keyingi = conn.execute('select id, code, "order", name_uz_lat from topics where subject_id=? and "order">? '
                               'order by "order", id limit 1', (TARIX, oldingi[1])).fetchone()
        siljiydi = conn.execute('select count(*) from topics where subject_id=? and "order">?',
                                (TARIX, oldingi[1])).fetchone()[0]
        teng = conn.execute('select count(*) from topics where subject_id!=? and "order"=?',
                            (TARIX, oldingi[1] + 1)).fetchone()[0]
        rejalar.append({
            **t, "exists": bool(bor), "name_uz_cyr": kirill(t["name_uz_lat"]), "cyr_verified": False,
            "after": {"id": oldingi[0], "order": oldingi[1]}, "before": {"id": keyingi[0], "code": keyingi[1],
                                                                          "order": keyingi[2], "name": keyingi[3]},
            "insert": {"code": t["code"], "name_uz_lat": t["name_uz_lat"], "icon": oldingi[3],
                       "order": oldingi[1] + 1, "target_goal": oldingi[4], "subject_id": TARIX,
                       "section_no": oldingi[5], "section": oldingi[2]},
            "order_strategy_A_shift_rows": siljiydi,
            "order_collisions_other_subjects": teng,
            "blockers_before_student_visibility": [
                "SUBTOPICS_REQUIRED: har tarix mavzusida qism-mavzu bor (390/390); yangi tugunda 0 — "
                "o'quv yo'li (qism → savol) uchun qism-mavzu va nazariya kerak",
                "QUESTIONS_REQUIRED: tugun savolsiz o'quvchiga ko'rinsa «savol yo'q» ekrani chiqadi",
                "CYRILLIC_NAME_REVIEW",
            ],
        })
    return {"topics_columns": ustunlar, "nodes": rejalar,
            "schema_change_required": False,
            "note": "Yangi ustun kerak emas: code VARCHAR(32), section_no INTEGER o'zgarmaydi. "
                    "Excel kodi quvur alias jadvalida (tools/qbank/tarix_uzzehn_taksonomiya.py)."}


def staging(yol: Path) -> dict:
    if yol.resolve() == PRODUCTION or yol.name.startswith("ai_ustoz.db"):
        raise SystemExit("production rad etildi")
    conn = sqlite3.connect(yol, isolation_level=None)
    if not conn.execute("select 1 from sqlite_master where name=?", (STAGING_BELGISI,)).fetchone():
        raise SystemExit("staging belgisi yo'q — qo'llanmaydi")
    r = reja(conn)
    natija = {}
    conn.execute("BEGIN IMMEDIATE")
    try:
        for n in r["nodes"]:
            if n["exists"]:
                natija[n["excel"]] = conn.execute("select id from topics where code=?", (n["code"],)).fetchone()[0]
                continue
            joy = n["insert"]["order"]
            conn.execute('update topics set "order" = "order" + 1 where subject_id=? and "order" >= ?', (TARIX, joy))
            i = n["insert"]
            cur = conn.execute('insert into topics (code, name_uz_lat, name_uz_cyr, description, icon, "order", '
                               'target_goal, subject_id, section_no, section) values (?,?,?,?,?,?,?,?,?,?)',
                               (i["code"], i["name_uz_lat"], n["name_uz_cyr"], None, i["icon"], joy,
                                i["target_goal"], i["subject_id"], i["section_no"], i["section"]))
            natija[n["excel"]] = cur.lastrowid
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return {"staging": str(yol), "topic_ids": natija, "plan": r}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rejim", choices=["plan", "staging"])
    ap.add_argument("baza")
    a = ap.parse_args()
    if a.rejim == "plan":
        c = sqlite3.connect(f"file:{Path(a.baza).as_posix()}?mode=ro", uri=True)
        print(json.dumps(reja(c), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(staging(Path(a.baza)), ensure_ascii=False, indent=1))
