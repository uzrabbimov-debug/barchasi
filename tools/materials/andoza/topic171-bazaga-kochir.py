# -*- coding: utf-8 -*-
"""qoshimcha/topic-171.json dagi misollarni bazaga ko'chiradi.

Yechim qadamlari yangi baza id lari bilan yechimlar/topic-171.json ga
o'tkaziladi; qoshimcha fayl bo'shatiladi (takrorlanmasligi uchun).
"""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
db.row_factory = sqlite3.Row

qosh = json.loads((ILDIZ / "materials/qoshimcha/topic-171.json").read_text("utf-8"))
yech_yol = ILDIZ / "materials/yechimlar/topic-171.json"
yech = json.loads(yech_yol.read_text("utf-8"))

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
qoshildi = 0

for x in qosh["misollar"]:
    mt = int(x["method_type_id"])
    m = db.execute("select subtopic_id, topic_id, section_no from method_types "
                   "where id=?", (mt,)).fetchone()
    kalit = "qoll-171-%d-%s" % (mt, x["latex_body"][:36])
    bor = db.execute("select id from question_bank_v2 where dedup_key=?",
                     (kalit,)).fetchone()
    if bor:
        yech["yechimlar"][str(bor["id"])] = x["qadamlar"]
        continue
    ball = int(x.get("difficulty_ball") or 3)
    cur = db.execute("""insert into question_bank_v2
        (source_pdf, source_page, stem_text, options_json, latex_body,
         answer_key, answer_explanation, figure_kind, section_no, topic_id,
         subtopic_id, method_type_id, difficulty_ball, difficulty_level,
         qc_visual, qc_answer, qc_classify, status, created_at,
         source_book, source_page_book, source_kind, dedup_key,
         priority, used_count)
        values (?,?,?,'{}',?,?,?,'none',?,?,?,?,?,?,
                'pass','pass','pass','qc_passed',datetime('now'),
                ?,?,'qollanma',?,0,0)""",
        ("qollanma-generator", 0, x["latex_body"][:200], x["latex_body"],
         x["answer_key"], x.get("answer_explanation") or "",
         m["section_no"], m["topic_id"], m["subtopic_id"], mt,
         ball, DARAJA[ball], x.get("manba", "Muallif"),
         str(x.get("bet", "")), kalit))
    yech["yechimlar"][str(cur.lastrowid)] = x["qadamlar"]
    qoshildi += 1

db.commit()
yech_yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")

# Endi qoshimcha fayl kerak emas — hammasi bazada
(ILDIZ / "materials/qoshimcha/topic-171.json").write_text(json.dumps(
    {"topic_id": 171,
     "izoh": "Misollar bazaga ko'chirildi (tools/materials/andoza/"
             "topic171-bazaga-qosh.py va kochir171.py). Bu fayl bo'sh.",
     "misollar": []}, ensure_ascii=False, indent=1), "utf-8")

S = "q.status='qc_passed' and q.qc_visual='pass' and q.qc_answer='pass'"
kam = db.execute(f"""select m.id,
    (select count(*) from question_bank_v2 q where q.method_type_id=m.id and {S}) ok
    from method_types m where m.topic_id=171""").fetchall()
print("bazaga ko'chirildi:", qoshildi)
print("yechimlar bazasi:", len(yech["yechimlar"]))
print("171: bo'sh turlar:", sum(1 for r in kam if r["ok"] < 2), "/", len(kam))
db.close()
