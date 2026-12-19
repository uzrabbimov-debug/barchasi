# -*- coding: utf-8 -*-
"""docs/mocktest/Mocktest-fizika.md §6/§9 bo'yicha savol tanlash. Daraja: sodda.

Matematikadan farqlar:
  - `method_type_id` fizikada bo'sh -> takrorlanish `subtopic_id` bilan bloklanadi
  - O topshiriqlari BAZADAN olinadi (answer_kind='ochiq'), yasalmaydi
"""
import sqlite3, json, random, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
DB = r"d:\soxb\testyangiloyiha\data\ai_ustoz.db"
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 20260826)
DARAJA = sys.argv[2] if len(sys.argv) > 2 else "sodda"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "candidates_fizika.json" if DARAJA == "sodda"
                   else f"candidates_fizika_{DARAJA}.json")
BANDLAR = {
    "sodda":    ({"1.3": ["oson"], "2.2": ["oson", "orta"]}, ["oson", "orta"]),
    "o'rta":    ({"1.3": ["oson"], "2.2": ["orta"]}, ["orta"]),
    "murakkab": ({"1.3": ["orta"], "2.2": ["qiyin"]}, ["qiyin"]),
}
if DARAJA not in BANDLAR:
    raise SystemExit(f"noma'lum daraja: {DARAJA}")
BAND, BAND_O = BANDLAR[DARAJA]
print(f"daraja: {DARAJA}   Y-1: {BAND}   O: {BAND_O}")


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
slots = c.execute("SELECT * FROM exam_slots WHERE subject_id=4 "
                  "ORDER BY slot_no").fetchall()

pool = c.execute("""
    SELECT q.id,q.section_no,q.topic_id,q.subtopic_id,q.difficulty_level,
           q.figure_kind,q.image_path,q.answer_key,q.options_json,q.stem_text,
           q.latex_body,q.answer_explanation,q.source_pdf,q.source_page,
           q.source_number,q.used_count,q.priority,q.answer_kind,
           t.name_uz_lat AS topic, st.name AS subtopic
    FROM question_bank_v2 q
    LEFT JOIN topics t ON t.id=q.topic_id
    LEFT JOIN subtopics st ON st.id=q.subtopic_id
    WHERE q.subject_id=4 AND q.status='qc_passed' AND q.answer_key IS NOT NULL
""").fetchall()
print("hovuz:", len(pool))


def valid_mcq(r):
    if r["answer_kind"] != "mcq" or not r["options_json"]:
        return False
    try:
        o = json.loads(r["options_json"])
    except Exception:
        return False
    if not all(k in o and str(o[k]).strip() for k in ("A", "B", "C", "D")):
        return False
    if r["answer_key"] not in o:
        return False
    if len({str(o[k]).strip() for k in "ABCD"}) < 4:
        return False
    # Rasmiy format ANIQ to'rtta variant talab qiladi. Bazada beshta
    # variantli (A-E) savollar bor — ular kalit "E" bilan keladi va
    # test tuzilmasini buzadi.
    if len(o) != 4:
        return False
    if not r["latex_body"] or len(r["latex_body"]) < 20:
        return False
    if r["figure_kind"] and r["figure_kind"] != "none" and not r["image_path"]:
        return False
    return True


def valid_ochiq(r):
    """§9 — a) va b) bandlari va ikkala javob bo'lishi shart."""
    if r["answer_kind"] != "ochiq":
        return False
    lb = r["latex_body"] or ""
    if "a)" not in lb or "b)" not in lb:
        return False
    key = (r["answer_key"] or "")
    if ";" not in key or "a)" not in key or "b)" not in key:
        return False
    if r["figure_kind"] and r["figure_kind"] != "none" and not r["image_path"]:
        return False
    return True


by = {}
for r in pool:
    by.setdefault((r["section_no"], r["answer_kind"]), []).append(r)

used_ids, used_sub, used_topic = set(), set(), {}
src_count = {}
result = {}

for s in slots:
    n = s["slot_no"]
    sec = int(s["id_range"])
    kind = s["test_kind"]
    if kind == "O":
        cands = [r for r in by.get((sec, "ochiq"), [])
                 if valid_ochiq(r) and norm(r["difficulty_level"]) in BAND_O
                 and r["id"] not in used_ids]
        bands = BAND_O
        want = 8
    else:
        bands = BAND[s["ball"]]
        cands = [r for r in by.get((sec, "mcq"), [])
                 if valid_mcq(r) and norm(r["difficulty_level"]) in bands
                 and r["id"] not in used_ids]
        want = 10 if kind == "Y-2" else 5

    def key(r):
        d = norm(r["difficulty_level"])
        sc = bands.index(d) * 1000
        if r["subtopic_id"] and r["subtopic_id"] in used_sub:
            sc += 4000                       # subtopik takrori — qattiq jarima
        # bo'lim ichida bitta mavzudan 2 tadan ko'p bo'lmasin (§4)
        sc += used_topic.get(r["topic_id"], 0) * 900
        sc += src_count.get(r["source_pdf"], 0) * 400
        if r["figure_kind"] and r["figure_kind"] != "none":
            sc -= 200
        sc += min(r["used_count"], 10) * 30
        sc += (r["priority"] or 1) * 20
        sc += random.random() * 250
        return sc

    cands.sort(key=key)
    pick = cands[:want]
    if kind in ("Y-1", "O") and pick:
        p = pick[0]
        used_ids.add(p["id"])
        if p["subtopic_id"]:
            used_sub.add(p["subtopic_id"])
        used_topic[p["topic_id"]] = used_topic.get(p["topic_id"], 0) + 1
        src_count[p["source_pdf"]] = src_count.get(p["source_pdf"], 0) + 1

    result[n] = {
        "slot": dict(s), "band": bands, "n_cands": len(cands),
        "cands": [{k: r[k] for k in (
            "id", "section_no", "topic_id", "subtopic_id", "difficulty_level",
            "figure_kind", "image_path", "answer_key", "options_json",
            "stem_text", "latex_body", "answer_explanation", "source_pdf",
            "source_page", "source_number", "used_count", "answer_kind",
            "topic", "subtopic")} for r in pick],
    }
    flag = "" if len(cands) >= want else "  <-- TOR"
    print(f"slot {n:>2} {kind:<4} {s['ball']:<4} sec={sec}  "
          f"nomzod={len(cands):>5}  tanlandi={len(pick)}{flag}")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print("\nmanba xilma-xilligi:")
for k, v in sorted(src_count.items(), key=lambda x: -x[1])[:12]:
    print(f"  {v:>2}  {k[:70]}")
print("\nyozildi:", OUT)
