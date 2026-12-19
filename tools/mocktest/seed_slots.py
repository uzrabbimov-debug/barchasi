# -*- coding: utf-8 -*-
"""exam_slots ni matematika (subject_id=1) uchun seed qiladi. docs/mocktest/Mocktest-matematika.md §3."""
import sqlite3

DB = r"d:\soxb\testyangiloyiha\data\ai_ustoz.db"

# (slot_no, spets_bolim, test_kind, ball, cognitive, ichki_section_list)
SLOTS = [
    (1,  "Sonlar va amallar",                  "Y-1", "1.3", "quyi",   "1"),
    (2,  "Sonlar va amallar",                  "Y-1", "2.2", "yuqori", "1"),
    (3,  "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "12"),
    (4,  "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "12"),
    (5,  "Algebraik shakl almashtirishlar",    "Y-1", "1.3", "quyi",   "2"),
    (6,  "Algebraik shakl almashtirishlar",    "Y-1", "1.3", "quyi",   "2"),
    (7,  "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "2"),
    (8,  "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "6"),
    (9,  "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "6"),
    (10, "Algebraik shakl almashtirishlar",    "Y-1", "1.3", "quyi",   "2"),
    (11, "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "2"),
    (12, "Algebraik shakl almashtirishlar",    "Y-1", "1.3", "quyi",   "7"),
    (13, "Algebraik shakl almashtirishlar",    "Y-1", "2.2", "yuqori", "7"),
    (14, "Tenglama va tengsizliklar",          "Y-1", "2.2", "yuqori", "3"),
    (15, "Tenglama va tengsizliklar",          "Y-1", "2.2", "yuqori", "3"),
    (16, "Tenglama va tengsizliklar",          "Y-1", "1.3", "quyi",   "3"),
    (17, "Tenglama va tengsizliklar",          "Y-1", "2.2", "yuqori", "3"),
    (18, "Tenglama va tengsizliklar",          "Y-1", "1.3", "quyi",   "4"),
    (19, "Tenglama va tengsizliklar",          "Y-1", "2.2", "yuqori", "4"),
    (20, "Funksiyalar",                        "Y-1", "1.3", "quyi",   "5"),
    (21, "Funksiyalar",                        "Y-1", "2.2", "yuqori", "5"),
    (22, "Matematik analiz asoslari",          "Y-1", "2.2", "yuqori", "8"),
    (23, "Matematik analiz asoslari",          "Y-1", "2.2", "yuqori", "8"),
    (24, "Geometriya",                         "Y-1", "1.3", "quyi",   "9"),
    (25, "Geometriya",                         "Y-1", "1.3", "quyi",   "9"),
    (26, "Geometriya",                         "Y-1", "2.2", "yuqori", "9"),
    (27, "Geometriya",                         "Y-1", "2.2", "yuqori", "9"),
    (28, "Geometriya",                         "Y-1", "2.2", "yuqori", "9"),
    (29, "Geometriya",                         "Y-1", "2.2", "yuqori", "10"),
    (30, "Geometriya",                         "Y-1", "2.2", "yuqori", "10"),
    (31, "To'plam, kombinatorika, ehtimollar", "Y-1", "2.2", "yuqori", "11"),
    (32, "To'plam, kombinatorika, ehtimollar", "Y-1", "2.2", "yuqori", "11"),
    (33, "Geometriya (moslashtirish)",         "Y-2", "2.2", "yuqori", "10"),
    (34, "Geometriya (moslashtirish)",         "Y-2", "2.2", "yuqori", "10"),
    (35, "Geometriya (moslashtirish)",         "Y-2", "2.2", "yuqori", "10"),
    (36, "Tenglama va tengsizliklar",          "O",   "3.2", "quyi/yuqori", "3"),
    (37, "Tenglama va tengsizliklar",          "O",   "3.2", "quyi/yuqori", "3"),
    (38, "Funksiyalar",                        "O",   "3.2", "quyi/yuqori", "5"),
    (39, "Matematik analiz asoslari",          "O",   "3.2", "quyi/yuqori", "8"),
    (40, "Matematik analiz asoslari",          "O",   "3.2", "quyi/yuqori", "8"),
    (41, "Geometriya",                         "O",   "3.2", "quyi/yuqori", "9"),
    (42, "Geometriya",                         "O",   "3.2", "quyi/yuqori", "9"),
    (43, "Geometriya",                         "O",   "3.2", "quyi/yuqori", "10"),
    (44, "Geometriya",                         "O",   "3.2", "quyi/yuqori", "10"),
    (45, "To'plam, kombinatorika, ehtimollar", "O",   "3.2", "quyi/yuqori", "11"),
]

c = sqlite3.connect(DB)
c.execute("DELETE FROM exam_slots WHERE subject_id=1")
for s in SLOTS:
    c.execute(
        "INSERT INTO exam_slots(subject_id,slot_no,section,test_kind,ball,"
        "cognitive_level,id_range,subtopic_count) VALUES(1,?,?,?,?,?,?,NULL)",
        (s[0], s[1], s[2], s[3], s[4], s[5]),
    )
c.commit()

# Invariant tekshiruvi
rows = c.execute("SELECT test_kind,ball,COUNT(*) FROM exam_slots WHERE subject_id=1 "
                 "GROUP BY 1,2 ORDER BY 1,2").fetchall()
total = 0.0
for tk, ball, n in rows:
    b = 3.2 if tk == "O" else float(ball)
    total += b * n
    print(f"{tk:<4} {ball:<4} x{n:<3} = {b*n:6.1f}")
print(f"JAMI = {total:.1f}")
n13 = c.execute("SELECT COUNT(*) FROM exam_slots WHERE subject_id=1 AND test_kind='Y-1' "
                "AND ball='1.3'").fetchone()[0]
n22 = c.execute("SELECT COUNT(*) FROM exam_slots WHERE subject_id=1 AND test_kind='Y-1' "
                "AND ball='2.2'").fetchone()[0]
print(f"Y-1 1,3-ball: {n13} (kerak 10)   Y-1 2,2-ball: {n22} (kerak 22)")
c.close()
