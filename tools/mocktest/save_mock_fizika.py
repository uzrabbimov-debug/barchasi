# -*- coding: utf-8 -*-
"""§11.2 — FINAL fizika mockini bazaga saqlaydi va used_count ni oshiradi.
Faqat ekspert sikli 0 ALMASHTIRILSIN bergandan keyin ishga tushiriladi."""
import sqlite3, os, sys, importlib.util

ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
HERE = os.path.dirname(os.path.abspath(__file__))

c = sqlite3.connect(DB)
# jadvallar save_mock.py (matematika) tomonidan yaratilgan; bo'lmasa yaratamiz
c.executescript("""
CREATE TABLE IF NOT EXISTS mock_tests (
    id INTEGER PRIMARY KEY, slug TEXT NOT NULL, name TEXT NOT NULL,
    subject_id INTEGER NOT NULL REFERENCES subjects(id),
    difficulty TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1,
    total_ball REAL NOT NULL, question_count INTEGER NOT NULL,
    time_limit_min INTEGER NOT NULL DEFAULT 150,
    variant_path TEXT, solution_path TEXT,
    qc_rounds INTEGER, qc_fixed INTEGER, qc_replaced INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (slug, version));
CREATE TABLE IF NOT EXISTS mock_test_items (
    mock_id INTEGER NOT NULL REFERENCES mock_tests(id) ON DELETE CASCADE,
    slot_no INTEGER NOT NULL,
    question_id INTEGER REFERENCES question_bank_v2(id),
    test_kind TEXT NOT NULL, ball TEXT NOT NULL DEFAULT '',
    band_count INTEGER NOT NULL DEFAULT 1, section TEXT,
    cognitive_level TEXT, difficulty_level TEXT,
    method_type_id INTEGER REFERENCES method_types(id),
    answer_key TEXT NOT NULL, source_ref TEXT,
    derived INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (mock_id, slot_no));
""")
c.commit()

# Konfiguratsiya yo'li argv dan quruvchiga UZATILADI: shusiz
# har doim standart (sodda) mock saqlanardi.
_cfg_argv = sys.argv[1:2]
sys.argv = [sys.argv[0]] + _cfg_argv
spec = importlib.util.spec_from_file_location(
    "bmf", os.path.join(HERE, "build_fizika.py"))
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)          # fayllarni ham qayta quradi

META = bm.META
tot = sum(1.3 if m[3] == "1,3" else 2.2 if m[3] == "2,2" else 3.2 for m in META)
assert len(META) == 45, f"45 emas: {len(META)}"
assert abs(tot - 100.0) < 1e-9, f"ball 100 emas: {tot}"

ver = c.execute("SELECT COALESCE(MAX(version),0)+1 FROM mock_tests WHERE slug=?",
                (bm.SLUG,)).fetchone()[0]
cur = c.execute(
    """INSERT INTO mock_tests(slug,name,subject_id,difficulty,version,total_ball,
       question_count,variant_path,solution_path,qc_rounds,qc_fixed,qc_replaced)
       VALUES(?,?,4,?,?,?,45,?,?,?,?,?)""",
    (bm.SLUG, bm.NAME, bm.DARAJA, ver, tot,
     f"mocktestlar/fizika/{bm.SLUG}/{bm.SLUG}-variant.md",
     f"mocktestlar/fizika/{bm.SLUG}/{bm.SLUG}-yechim.md", 4, 57, 10))
mock_id = cur.lastrowid

def mtid(qid):
    """Savolning usul turi. Fizikada ham to'ldirilgan —
    ilgari bu ustunga qat'iy NULL yozilardi."""
    r = c.execute("SELECT method_type_id FROM question_bank_v2 "
                  "WHERE id=?", (qid,)).fetchone()
    return r[0] if r else None


try:
    c.execute("ALTER TABLE mock_test_items ADD COLUMN "
              "subtopic_id INTEGER")
except sqlite3.OperationalError:
    pass          # ustun allaqachon bor

for (n, section, kind, ball, cog, dlevel, key, qid, subid, src) in META:
    c.execute(
        """INSERT INTO mock_test_items(mock_id,slot_no,question_id,test_kind,
           ball,section,cognitive_level,difficulty_level,
           method_type_id,subtopic_id,answer_key,source_ref,derived)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (mock_id, n, qid, kind, ball, section, cog, dlevel,
         mtid(qid), subid, str(key), src,
         1 if kind == "Y-2" else 0))
    c.execute("UPDATE question_bank_v2 SET used_count=used_count+1 WHERE id=?",
              (qid,))
c.commit()

print(f"\nsaqlandi: mock_id={mock_id}  slug={bm.SLUG}  versiya={ver}  "
      f"ball={tot:.1f}")
for r in c.execute("""SELECT test_kind,COUNT(*),SUM(derived) FROM mock_test_items
                      WHERE mock_id=? GROUP BY 1""", (mock_id,)):
    print(f"  {r[0]:<4} {r[1]:>3} ta  (yasalgan: {r[2]})")
print("used_count oshirilgan savollar:", len({m[7] for m in META}))
c.close()
