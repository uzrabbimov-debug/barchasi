# -*- coding: utf-8 -*-
"""Matematika nomzodlarini ko'rish.  show_mat.py <lo> <hi> [n] [fayl]"""
import json, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
D = os.path.dirname(os.path.abspath(__file__))
fayl = sys.argv[4] if len(sys.argv) > 4 else "candidates.json"
data = json.load(open(os.path.join(D, fayl), encoding="utf-8"))

lo, hi = int(sys.argv[1]), int(sys.argv[2])
ncand = int(sys.argv[3]) if len(sys.argv) > 3 else 1

for n in range(lo, hi + 1):
    e = data[str(n)]
    s = e["slot"]
    print(f"\n{'='*76}\nSLOT {n} | {s['test_kind']} | {s['ball']} | {s['section']}")
    for i, r in enumerate(e["cands"][:ncand]):
        o = json.loads(r["options_json"])
        print(f"--- #{i} id={r['id']} sec={r['section_no']} "
              f"diff={r['difficulty_level']} fig={r['figure_kind']} "
              f"used={r['used_count']}")
        print(f"    usul: {r['mname']}")
        print(f"    mavzu: {r['topic']} / {r['subtopic']}")
        print(f"    manba: {os.path.basename(r['source_pdf'] or '')} "
              f"p{r['source_page']} #{r['source_number']}")
        body = " ".join((r["latex_body"] or "").split())
        i2 = body.find("\\begin{tabular}")
        print(f"    Q: {(body[:i2] if i2 > 0 else body)[:300]}")
        for k in "ABCD":
            print(f"      {k}) {str(o.get(k))[:70]}"
                  + (" <<<" if k == r["answer_key"] else ""))
        if r.get("answer_explanation"):
            print(f"    izoh: {' '.join(str(r['answer_explanation']).split())[:250]}")
