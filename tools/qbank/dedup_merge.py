"""Tinish belgilari bilan yashiringan takrorlarni ko'rib chiqadi.

Faqat **variantlar to'plami ham aynan bir xil** bo'lganda takror deb hisoblaydi
— foydalanuvchi qoidasi: «osonlari matni bir xil» bo'lsa kiritilmaydi, farq
qilsa qoladi.

`--apply` berilmasa hech narsa o'zgartirmaydi.
"""
import json
import re
import sqlite3
import sys
from collections import defaultdict

sys.path.insert(0, "tools/qbank")
from dedup import answer_value, norm  # noqa: E402

OPTS = re.compile(
    r"(\\medskip.*|\\begin\{tabular\}.*?\\end\{tabular\}|^\s*[A-D]\)\s.*)",
    re.S | re.M)
PUNCT = re.compile(r"[.,;:!?()\[\]{}«»\"'`]")
APPLY = "--apply" in sys.argv


def body_only(latex: str) -> str:
    return PUNCT.sub("", norm(OPTS.sub(" ", latex or "")))


def opt_set(options_json):
    try:
        return frozenset(norm(v) for v in json.loads(options_json or "{}").values())
    except Exception:
        return frozenset()


conn = sqlite3.connect("data/ai_ustoz.db")
conn.execute("PRAGMA busy_timeout=120000")
conn.row_factory = sqlite3.Row
groups = defaultdict(list)

for row in conn.execute(
        "SELECT id, source_pdf, source_page, source_number, latex_body,"
        " options_json, answer_key, method_type_id, status, figure_kind,"
        " source_ref, source_book, source_page_book, dedup_key, stem_text"
        " FROM question_bank_v2"):
    if (row["figure_kind"] or "none") != "none":
        continue
    stem = body_only(row["latex_body"])
    if len(stem) < 40:
        continue
    groups[stem + "|" + (answer_value(row["options_json"], row["answer_key"]) or "")
           ].append(row)


def ab_family(rows):
    nums = [r["source_number"] for r in rows]
    if not all(re.search(r"[a-z]$", n) for n in nums):
        return False
    return len({re.sub(r"[a-z]$", "", n) for n in nums}) == 1 and len(set(nums)) == len(nums)


def rank(row):
    """Kichikroq — yaxshiroq: QC holati, so'ng oldin saqlangani."""
    return (0 if row["status"] == "qc_passed" else 1, row["id"])


removed = kept_diff = 0
for key, rows in groups.items():
    if len(rows) < 2 or ab_family(rows):
        continue
    sets = {opt_set(r["options_json"]) for r in rows}
    if len(sets) > 1:
        kept_diff += 1
        print("VARIANTLARI FARQLI — ikkalasi qoladi:",
              ", ".join(f"{r['id']}(b{r['source_page']} #{r['source_number']})" for r in rows))
        continue
    methods = {r["method_type_id"] for r in rows}
    if len(methods) > 1:
        # Ikki agent turli usul tanlagan — birontasi aniqroq bo'lishi mumkin,
        # yoki biri bo'shliq deb belgilagan. Avtomatik tanlash ma'lumot
        # yo'qotadi; bularni odam/agent ko'rib chiqsin.
        kept_diff += 1
        print("USULLAR FARQLI — qo'lda ko'rilsin:", sorted(methods), "|",
              ", ".join(f"{r['id']}(m={r['method_type_id']},{r['status']})"
                        for r in sorted(rows, key=rank)))
        continue
    rows = sorted(rows, key=rank)
    keep, drops = rows[0], rows[1:]
    print(f"qoladi {keep['id']} ({keep['status']}) <- "
          f"{', '.join(str(r['id']) for r in drops)}")
    if not APPLY:
        continue
    for d in drops:
        conn.execute(
            """INSERT OR REPLACE INTO qbank_skipped_duplicates
                 (source_pdf, source_book, source_page, source_page_book,
                  source_number, source_ref, duplicate_of_id, duplicate_of_ref,
                  dedup_key, stem_text)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (d["source_pdf"], d["source_book"], d["source_page"],
             d["source_page_book"], d["source_number"], d["source_ref"],
             keep["id"], keep["source_ref"], d["dedup_key"], d["stem_text"]))
        conn.execute("DELETE FROM question_bank_v2 WHERE id = ?", (d["id"],))
        removed += 1

if APPLY:
    conn.commit()
print(f"\no'chirildi: {removed}; variantlari farqli (qoldi): {kept_diff}")
print("jami savol:",
      conn.execute("SELECT count(*) FROM question_bank_v2").fetchone()[0])
