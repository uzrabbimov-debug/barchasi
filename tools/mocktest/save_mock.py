# -*- coding: utf-8 -*-
"""§11.2 — FINAL mock versiyasini bazaga saqlaydi va used_count ni oshiradi.
Faqat ekspert sikli TUGAGANDAN keyin ishga tushiriladi."""
import sqlite3, json, os, io, sys, re, importlib.util

# stdout ni o'ramaymiz — build_mock import qilinganda uni o'zi o'raydi
ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
HERE = os.path.dirname(os.path.abspath(__file__))

c = sqlite3.connect(DB)

# --- Mock jadvallari (birinchi ishga tushirishda yaratiladi) ---
c.executescript("""
CREATE TABLE IF NOT EXISTS mock_tests (
    id              INTEGER PRIMARY KEY,
    slug            TEXT NOT NULL,
    name            TEXT NOT NULL,
    subject_id      INTEGER NOT NULL REFERENCES subjects(id),
    difficulty      TEXT NOT NULL,          -- sodda | o'rta | murakkab
    version         INTEGER NOT NULL DEFAULT 1,
    total_ball      REAL NOT NULL,
    question_count  INTEGER NOT NULL,
    time_limit_min  INTEGER NOT NULL DEFAULT 150,
    variant_path    TEXT,
    solution_path   TEXT,
    qc_rounds       INTEGER,                -- ekspert sikli necha aylanish
    qc_fixed        INTEGER,
    qc_replaced     INTEGER,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (slug, version)
);
CREATE TABLE IF NOT EXISTS mock_test_items (
    mock_id         INTEGER NOT NULL REFERENCES mock_tests(id) ON DELETE CASCADE,
    slot_no         INTEGER NOT NULL,
    question_id     INTEGER REFERENCES question_bank_v2(id),
    test_kind       TEXT NOT NULL,          -- Y-1 | Y-2 | O
    ball            TEXT NOT NULL DEFAULT '',
    band_count      INTEGER NOT NULL DEFAULT 1,
    section         TEXT,
    cognitive_level TEXT,
    difficulty_level TEXT,
    method_type_id  INTEGER REFERENCES method_types(id),
    answer_key      TEXT NOT NULL,
    source_ref      TEXT,
    derived         INTEGER NOT NULL DEFAULT 0,  -- 1 = MCQ dan Y-2/O ga yasalgan
    PRIMARY KEY (mock_id, slot_no)
);
""")
c.commit()

# --- build_mock.py dan tarkibni qayta o'qiymiz (yagona haqiqat manbai) ---
# Konfiguratsiya yo'li argv dan quruvchiga UZATILADI: shusiz
# har doim standart (sodda) mock saqlanardi.
_cfg_argv = sys.argv[1:2]
sys.argv = [sys.argv[0]] + _cfg_argv
spec = importlib.util.spec_from_file_location(
    "bm", os.path.join(HERE, "build_mock.py"))
# build_mock ishga tushganda fayllarni qayta yozadi — bu maqsadga muvofiq,
# saqlanadigan versiya diskdagi versiya bilan aynan bir xil bo'ladi.
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)

META = bm.META
SLUG, NAME, DARAJA = bm.SLUG, bm.NAME, bm.DARAJA
total = sum(1.3 if m[3] == "1,3" else 2.2 if m[3] == "2,2" else 3.2 for m in META)

assert len(META) == 45, f"45 emas: {len(META)}"
assert abs(total - 100.0) < 1e-9, f"ball 100 emas: {total}"

ver = (c.execute("SELECT COALESCE(MAX(version),0)+1 FROM mock_tests WHERE slug=?",
                 (SLUG,)).fetchone()[0])
cur = c.execute(
    """INSERT INTO mock_tests(slug,name,subject_id,difficulty,version,total_ball,
       question_count,variant_path,solution_path,qc_rounds,qc_fixed,qc_replaced)
       VALUES(?,?,1,?,?,?,45,?,?,?,?,?)""",
    (SLUG, NAME, DARAJA, ver, total,
     f"mocktestlar/matematika/{SLUG}/{SLUG}-variant.md",
     f"mocktestlar/matematika/{SLUG}/{SLUG}-yechim.md", 2, 13, 4))
mock_id = cur.lastrowid

def subid(qid):
    """Savolning subtopigi. Fizika mockida bu ustun to'ldiriladi,
    matematikada esa tushib qolgan edi."""
    r = c.execute("SELECT subtopic_id FROM question_bank_v2 "
                  "WHERE id=?", (qid,)).fetchone()
    return r[0] if r else None


try:
    c.execute("ALTER TABLE mock_test_items ADD COLUMN subtopic_id INTEGER")
except sqlite3.OperationalError:
    pass

for (n, section, kind, ball, cog, dlevel, key, qid, mtid, src) in META:
    c.execute(
        """INSERT INTO mock_test_items(mock_id,slot_no,question_id,test_kind,ball,
           section,cognitive_level,difficulty_level,method_type_id,subtopic_id,
           answer_key,source_ref,derived) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (mock_id, n, qid, kind, ball, section, cog, dlevel, mtid, subid(qid),
         str(key), src, 1 if kind in ("Y-2", "O") else 0))
    c.execute("UPDATE question_bank_v2 SET used_count=used_count+1 WHERE id=?",
              (qid,))

c.commit()
print(f"saqlandi: mock_id={mock_id}  slug={SLUG}  versiya={ver}  ball={total:.1f}")
print("pozitsiyalar:", c.execute(
    "SELECT COUNT(*) FROM mock_test_items WHERE mock_id=?", (mock_id,)).fetchone()[0])
print("used_count oshirilgan savollar:", len({m[7] for m in META}))
for r in c.execute("""SELECT test_kind,COUNT(*),SUM(derived) FROM mock_test_items
                      WHERE mock_id=? GROUP BY 1""", (mock_id,)):
    print(f"  {r[0]:<4} {r[1]:>3} ta  (yasalgan: {r[2]})")
c.close()
