"""Ko'rik sahifasi: har savolning rasmi yonida biriktirilgan taksonomiya.

  python tools/qbank/review_page.py

Natija: qbank_review.html (brauzerda ochiladi). Rasmlar nisbiy yo'l bilan ulanadi.
"""
from __future__ import annotations

import html
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "ai_ustoz.db"
OUT_PATH = ROOT / "qbank_review.html"

QUERY = """
SELECT q.id, q.source_pdf, q.source_page, q.source_number, q.status,
       q.answer_key, q.answer_explanation, q.difficulty_ball, q.difficulty_level,
       q.classify_reason, q.qc_notes, q.needs_human_reason,
       q.image_path, q.latex_body,
       t.section_no, t.name_uz_lat AS topic, s.name AS sub,
       m.id AS mid, m.name AS method, m.difficulty AS mdiff, q.classify_level
  FROM question_bank_v2 q
  LEFT JOIN method_types m ON m.id = q.method_type_id
  JOIN topics      t ON t.id = q.topic_id
  LEFT JOIN subtopics s ON s.id = q.subtopic_id
 ORDER BY t.section_no, q.source_page, CAST(q.source_number AS INTEGER)
"""

CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { margin:0; padding:2rem 1.25rem; font:15px/1.55 -apple-system,Segoe UI,Roboto,sans-serif;
       background:#f6f7f9; color:#16181d; }
@media (prefers-color-scheme: dark){ body{background:#14161a;color:#e7e9ee} }
.wrap { max-width: 1120px; margin: 0 auto; }
h1 { font-size:1.5rem; margin:0 0 .35rem; }
.lead { opacity:.7; margin:0 0 1.75rem; }
.sec { margin:2.5rem 0 1rem; padding-bottom:.4rem; border-bottom:2px solid currentColor;
       opacity:.85; font-size:1.05rem; font-weight:700; letter-spacing:.02em; }
.card { display:grid; grid-template-columns: minmax(0,1.15fr) minmax(0,1fr); gap:1.25rem;
        background:#fff; border:1px solid #dfe3e8; border-radius:12px; padding:1rem;
        margin-bottom:1.1rem; }
@media (prefers-color-scheme: dark){ .card{background:#1c1f25;border-color:#2e333c} }
@media (max-width: 800px){ .card{grid-template-columns:1fr} }
.card.flag { border-color:#d98324; border-width:2px; }
img { width:100%; height:auto; border:1px solid #e6e9ee; border-radius:8px; background:#fff; }
.meta { min-width:0; }
.row { margin:.5rem 0; }
.k { font-size:.7rem; text-transform:uppercase; letter-spacing:.08em; opacity:.55;
     display:block; margin-bottom:.1rem; }
.v { font-weight:600; }
.v small { font-weight:400; opacity:.75; }
.badge { display:inline-block; font-size:.72rem; padding:.15rem .5rem; border-radius:999px;
         background:#e8f3ec; color:#1c6b3c; font-weight:700; }
.badge.h { background:#fdf0e0; color:#9a5610; }
.why { font-size:.86rem; opacity:.8; margin-top:.6rem; padding-top:.6rem;
       border-top:1px dashed #d8dce2; }
code { font-size:.85em; background:#eef1f4; padding:.05rem .3rem; border-radius:4px; }
@media (prefers-color-scheme: dark){ code{background:#262b33} .why{border-color:#333} }
"""


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(QUERY).fetchall()
    conn.close()

    parts = [
        "<!doctype html><meta charset='utf-8'>",
        "<title>Savol bankasi v2 — ko'rik</title>",
        f"<style>{CSS}</style>",
        "<div class='wrap'>",
        "<h1>Savol bankasi v2 — biriktirish ko'rigi</h1>",
        f"<p class='lead'>{len(rows)} ta savol. Chapda — o'quvchi ko'radigan rasm, "
        "o'ngda — biriktirilgan bo'lim / mavzu / qism-mavzu / usul. "
        "Sariq ramka = <code>needs_human</code>.</p>",
    ]

    section = None
    for r in rows:
        if r["section_no"] != section:
            section = r["section_no"]
            parts.append(f"<div class='sec'>{section}-BO'LIM &nbsp;·&nbsp; {html.escape(r['topic'])}</div>"
                         if False else f"<div class='sec'>{section}-BO'LIM</div>")

        img_rel = Path(r["image_path"]).as_posix()
        ok = r["status"] == "qc_passed"
        badge = ("<span class='badge'>qc_passed</span>" if ok
                 else f"<span class='badge h'>needs_human</span>")

        why = html.escape(r["classify_reason"] or "")
        notes = html.escape(r["qc_notes"] or "")
        flag = "" if ok else " flag"

        parts.append(f"""
<div class='card{flag}'>
  <div><img loading='lazy' src='{html.escape(img_rel)}' alt='savol rasmi'></div>
  <div class='meta'>
    <div class='row'>{badge}
      <small>&nbsp;{html.escape(Path(r['source_pdf']).stem[:28])} · bet {r['source_page']} · #{html.escape(str(r['source_number']))}</small>
    </div>
    <div class='row'><span class='k'>Mavzu</span><span class='v'>{html.escape(r['topic'])}</span></div>
    <div class='row'><span class='k'>Qism-mavzu</span><span class='v'>{html.escape(r['sub'] or '— (mavzu darajasida)')}</span></div>
    <div class='row'><span class='k'>Usul</span><span class='v'>{(f"[{r['mid']}] " + html.escape(r['method'])) if r['mid'] else "— usul topilmadi, ekspert ko'rigi kutilmoqda"}
      <small>{html.escape(r['mdiff'] or '')}</small></span></div>
    <div class='row'><span class='k'>Javob / qiyinlik</span><span class='v'>{html.escape(r['answer_key'] or '')}
      <small>&nbsp;·&nbsp;{html.escape(r['difficulty_ball'] or '')} · {html.escape(r['difficulty_level'] or '')}</small></span></div>
    <div class='why'><b>Nega shu usul:</b> {why}</div>
    <div class='why'><b>QC izohi:</b> {notes}</div>
  </div>
</div>""")

    parts.append("</div>")
    OUT_PATH.write_text("\n".join(parts), encoding="utf-8")
    print(f"{OUT_PATH}  ({len(rows)} savol)")


if __name__ == "__main__":
    main()
