# -*- coding: utf-8 -*-
"""docs/mocktest/Mocktest-matematika.md §6 bo'yicha savol tanlash. Daraja: sodda."""
import sqlite3, json, random, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
DB = r"d:\soxb\testyangiloyiha\data\ai_ustoz.db"
D = os.path.dirname(os.path.abspath(__file__))
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
DARAJA = sys.argv[2] if len(sys.argv) > 2 else "sodda"
OUT = os.path.join(D, "candidates.json" if DARAJA == "sodda"
                   else f"candidates_{DARAJA}.json")

# §5 bandlari — tartib muhim: birinchisi afzal
BANDLAR = {
    "sodda":    {"1.3": ["oson"], "2.2": ["oson", "orta"],
                 "O": ["oson", "orta"]},
    "o'rta":    {"1.3": ["oson"], "2.2": ["orta"], "O": ["orta"]},
    "murakkab": {"1.3": ["orta"], "2.2": ["qiyin"], "O": ["qiyin"]},
}
if DARAJA not in BANDLAR:
    raise SystemExit(f"noma'lum daraja: {DARAJA}. "
                     f"Mavjud: {list(BANDLAR)}")
BAND = BANDLAR[DARAJA]
print(f"daraja: {DARAJA}   bandlar: {BAND}")


def norm(d):
    if not d:
        return "?"
    d = d.lower().replace("\u2018", "'").replace("\u2019", "'")
    if "oson" in d:
        return "oson"
    if "o'rta" in d or "orta" in d:
        return "orta"
    if "qiyin" in d:
        return "qiyin"
    return "?"


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

slots = c.execute(
    "SELECT slot_no,section,test_kind,ball,cognitive_level,id_range "
    "FROM exam_slots WHERE subject_id=1 ORDER BY slot_no"
).fetchall()

pool = c.execute(
    """SELECT q.id,q.section_no,q.topic_id,q.subtopic_id,q.method_type_id,
              q.difficulty_level,q.figure_kind,q.image_path,q.answer_key,
              q.options_json,q.stem_text,q.latex_body,q.answer_explanation,
              q.source_pdf,q.source_page,q.source_number,q.used_count,q.priority,
              m.cognitive_level AS mcog, m.name AS mname, m.test_kind AS mkind,
              t.name_uz_lat AS topic, st.name AS subtopic
       FROM question_bank_v2 q
       LEFT JOIN method_types m ON m.id=q.method_type_id
       LEFT JOIN topics t ON t.id=q.topic_id
       LEFT JOIN subtopics st ON st.id=q.subtopic_id
       WHERE q.subject_id=1 AND q.status='qc_passed'
         AND q.answer_key IS NOT NULL AND q.method_type_id IS NOT NULL"""
).fetchall()
print("hovuz:", len(pool))


def valid(r):
    if not r["options_json"]:
        return False
    try:
        o = json.loads(r["options_json"])
    except Exception:
        return False
    if not all(k in o and str(o[k]).strip() for k in ("A", "B", "C", "D")):
        return False
    if r["answer_key"] not in o:
        return False
    lb = r["latex_body"] or ""
    if len(lb) < 20:
        return False
    # variantlari bir xil bo'lgan buzuq savollar
    if len({str(o[k]).strip() for k in "ABCD"}) < 4:
        return False
    # Rasmiy format ANIQ to'rtta variant talab qiladi. Bazada beshta
    # variantli (A-E) savollar bor — ular kalit "E" bilan keladi va
    # test tuzilmasini buzadi.
    if len(o) != 4:
        return False
    if r["figure_kind"] and r["figure_kind"] != "none" and not r["image_path"]:
        return False
    return True


by_sec = {}
for r in pool:
    if valid(r):
        by_sec.setdefault(r["section_no"], []).append(r)
print("yaroqli:", sum(len(v) for v in by_sec.values()))

FIG_SLOTS = {27, 33, 34, 35, 38, 39, 41, 42, 43, 44, 45}
used_ids, used_methods, used_subtopics = set(), set(), set()
src_count = {}
result = {}

for s in slots:
    n = s["slot_no"]
    secs = [int(x) for x in s["id_range"].split(",")]
    kind = s["test_kind"]
    bands = BAND["O"] if kind == "O" else BAND[s["ball"]]
    want = 10 if kind in ("Y-2", "O") else 5

    cands = []
    for sec in secs:
        for r in by_sec.get(sec, []):
            if r["id"] in used_ids:
                continue
            d = norm(r["difficulty_level"])
            if d not in bands:
                continue
            cands.append((d, r))

    def key(item):
        d, r = item
        sc = 0
        sc += bands.index(d) * 1000                       # oson > o'rta
        if r["method_type_id"] in used_methods:
            sc += 5000                                    # usul takrori — qattiq jarima
        if r["subtopic_id"] and r["subtopic_id"] in used_subtopics:
            sc += 600                                     # subtopik takrori
        sc += src_count.get(r["source_pdf"], 0) * 400      # manba xilma-xilligi
        if n in FIG_SLOTS and r["figure_kind"] and r["figure_kind"] != "none":
            sc -= 300
        sc += min(r["used_count"], 10) * 30
        sc += (r["priority"] or 1) * 20
        sc += random.random() * 250                        # variantlilik
        return sc

    cands.sort(key=key)
    pick = [r for _, r in cands[:want]]
    # XATO TUZATILDI: avval faqat Y-1 tanlovi `used_ids` ga qo'shilardi,
    # shuning uchun ikki O sloti BIR XIL savolni olishi mumkin edi
    # (murakkab darajada 43 va 44 aynan shunday bo'ldi).
    if kind in ("Y-1", "O") and pick:
        p = pick[0]
        used_ids.add(p["id"])
        if p["method_type_id"]:
            used_methods.add(p["method_type_id"])
        if p["subtopic_id"]:
            used_subtopics.add(p["subtopic_id"])
        src_count[p["source_pdf"]] = src_count.get(p["source_pdf"], 0) + 1

    result[n] = {
        "slot": dict(s),
        "band": bands,
        "n_cands": len(cands),
        "cands": [
            {k: r[k] for k in (
                "id", "section_no", "subtopic_id", "method_type_id",
                "difficulty_level", "figure_kind", "image_path", "answer_key",
                "options_json", "stem_text", "latex_body", "answer_explanation",
                "source_pdf", "source_page", "source_number", "used_count",
                "mcog", "mname", "topic", "subtopic")}
            for r in pick
        ],
    }

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print("\nmanba xilma-xilligi:")
for k, v in sorted(src_count.items(), key=lambda x: -x[1]):
    print(f"  {v:>2}  {k[:78]}")
print("\nyozildi:", OUT)
