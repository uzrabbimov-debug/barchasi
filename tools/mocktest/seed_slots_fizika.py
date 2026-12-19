# -*- coding: utf-8 -*-
"""exam_slots ni fizika (subject_id=4) uchun to'ldiradi. docs/mocktest/Mocktest-fizika.md §3."""
import sqlite3

DB = r"d:\soxb\testyangiloyiha\data\ai_ustoz.db"

MEX = "Mexanika"
MOL = "Molekulyar fizika va termodinamika"
ELE = "Elektr va magnetizm"
OPT = "Optika"
KVA = "Kvant, atom va yadro fizikasi"

# 1,3-ballik pozitsiyalar QAT'IY (11 ta mockda ham aynan shu) — §2.4
BALL13 = {1, 2, 3, 11, 12, 16, 17, 18, 26, 29}

# slot -> (bo'lim, section_no)
Y1 = {}
for n in range(1, 11):
    Y1[n] = (MEX, 1)
for n in range(11, 16):
    Y1[n] = (MOL, 2)
for n in range(16, 26):
    Y1[n] = (ELE, 3)
for n in range(26, 29):
    Y1[n] = (OPT, 4)
for n in range(29, 33):
    Y1[n] = (KVA, 5)

O_MAP = {36: (MEX, 1), 37: (MEX, 1), 38: (MEX, 1),
         39: (MOL, 2), 40: (MOL, 2),
         41: (ELE, 3), 42: (ELE, 3),
         43: (OPT, 4),
         44: (KVA, 5), 45: (KVA, 5)}

rows = []
for n in range(1, 33):
    sec_name, sec = Y1[n]
    ball = "1.3" if n in BALL13 else "2.2"
    cog = "quyi" if n in BALL13 else "yuqori"
    rows.append((n, sec_name, "Y-1", ball, cog, str(sec)))
for n in (33, 34, 35):
    rows.append((n, "Mexanik tebranish va to'lqinlar (moslashtirish)",
                 "Y-2", "2.2", "yuqori", "1"))
for n in range(36, 46):
    sec_name, sec = O_MAP[n]
    rows.append((n, sec_name, "O", "3.2", "quyi/yuqori", str(sec)))

c = sqlite3.connect(DB)
c.execute("DELETE FROM exam_slots WHERE subject_id=4")
for r in rows:
    c.execute("INSERT INTO exam_slots(subject_id,slot_no,section,test_kind,ball,"
              "cognitive_level,id_range,subtopic_count) VALUES(4,?,?,?,?,?,?,NULL)",
              r)
c.commit()

# Invariant
tot = 0.0
for n, _, tk, ball, _, _ in rows:
    tot += 3.2 if tk == "O" else float(ball)
n13 = sum(1 for r in rows if r[3] == "1.3")
n22 = sum(1 for r in rows if r[3] == "2.2" and r[2] == "Y-1")
print(f"pozitsiyalar : {len(rows)}   (kerak 45)")
print(f"jami ball    : {tot:.1f}   (kerak 100.0)")
print(f"1,3-ballik   : {n13}   (kerak 10)   pozitsiyalar: {sorted(BALL13)}")
print(f"Y-1 2,2-ball : {n22}   (kerak 22)")
print("\nbo'limlar bo'yicha:")
from collections import Counter
for sec, k in sorted(Counter((r[5], r[2]) for r in rows).items()):
    print(f"  sec {sec[0]}  {sec[1]:<4} {k} ta")
c.close()
