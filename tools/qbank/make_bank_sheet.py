"""Savol bankasi varaqasi (LaTeX -> PDF): mavzu, qism mavzu va LaTeX'da render qilingan misollar.

`question_bank_v2` dagi QC dan o'tgan savollar o'quv dasturi tartibida (bo'lim -> mavzu ->
qism mavzu -> usul turi) joylanadi. Har bir misol — `data/qbank_v2_images/` dagi tayyor
rasm, qaytadan render qilinmaydi.

    python tools/qbank/make_bank_sheet.py                # barcha mavzular, boshidan
    python tools/qbank/make_bank_sheet.py --topic 182    # bitta mavzu
    python tools/qbank/make_bank_sheet.py --png          # sahifalarni PNG ham qilib
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "ai_ustoz.db"

COLORS = r"""
\definecolor{indigo}{HTML}{5145E5}
\definecolor{teal}{HTML}{06B6D4}
\definecolor{gold}{HTML}{FBBF24}
\definecolor{navy}{HTML}{1E1B4B}
\definecolor{slate}{HTML}{64748B}
\definecolor{hairline}{HTML}{E2E8F0}
"""

PREAMBLE = r"""\documentclass[10pt]{article}
\usepackage[a4paper,top=14mm,bottom=16mm,left=13mm,right=13mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{multicol}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{needspace}
\setmainfont{Latin Modern Roman}
\setlength{\parindent}{0pt}
\setlength{\columnsep}{7mm}
\linespread{1.1}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000
%%COLORS%%
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancyfoot[L]{\footnotesize\color{indigo}Uzzehn~$\cdot$~Savol bankasi}
\fancyfoot[R]{\footnotesize\color{slate}\thepage}
\begin{document}
"""

_ESCAPE = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}
_SYMBOLS = {
    "·": r"$\cdot$", "−": r"$-$", "⇒": r"$\Rightarrow$", "∈": r"$\in$", "→": r"$\to$",
    "²": r"$^{2}$", "³": r"$^{3}$", "≤": r"$\leq$", "≥": r"$\geq$", "≠": r"$\neq$",
    "×": r"$\times$", "…": r"\ldots{}", "—": "---", "–": "--",
}


def tex(s: str) -> str:
    if not s:
        return ""
    return "".join(_ESCAPE.get(ch, _SYMBOLS.get(ch, ch)) for ch in s).strip()


def load(topic_id: int | None):
    """Mavzu -> qism mavzu -> savollar, o'quv dasturi tartibida."""
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    where = "AND q.topic_id = ?" if topic_id else ""
    params = (topic_id,) if topic_id else ()
    rows = con.execute(
        f"""
        SELECT q.id, q.image_path, q.answer_key, q.difficulty_level,
               t.id AS t_id, t.name_uz_lat AS t_name, t.section_no, t."order" AS t_order,
               s.id AS s_id, s.name AS s_name, s."order" AS s_order,
               m.name AS m_name, m."order" AS m_order
          FROM question_bank_v2 q
          JOIN topics t       ON t.id = q.topic_id
          LEFT JOIN subtopics s   ON s.id = q.subtopic_id
          LEFT JOIN method_types m ON m.id = q.method_type_id
         WHERE q.status = 'qc_passed' AND q.image_path IS NOT NULL {where}
         ORDER BY t.section_no, t."order", s."order", m."order", q.id
        """,
        params,
    ).fetchall()
    con.close()

    topics: list[dict] = []
    for r in rows:
        if not topics or topics[-1]["id"] != r["t_id"]:
            topics.append({"id": r["t_id"], "name": r["t_name"],
                           "section_no": r["section_no"], "order": r["t_order"], "subs": []})
        subs = topics[-1]["subs"]
        if not subs or subs[-1]["id"] != r["s_id"]:
            subs.append({"id": r["s_id"], "name": r["s_name"] or "Qism mavzu belgilanmagan",
                         "questions": []})
        subs[-1]["questions"].append(r)
    return topics


def build(topic_id: int | None, out_pdf: Path, make_png: bool) -> Path:
    topics = load(topic_id)
    if not topics:
        raise SystemExit("Bu tanlov bo'yicha QC dan o'tgan rasmli savol yo'q.")

    total = sum(len(s["questions"]) for t in topics for s in t["subs"])
    body = [PREAMBLE.replace("%%COLORS%%", COLORS)]

    body.append(r"\begin{center}")
    body.append(r"{\footnotesize\color{slate}Milliy Sertifikat~$\cdot$~matematika\par}\vspace{2mm}")
    body.append(r"{\LARGE\bfseries\color{indigo}Savol bankasi --- misollar varaqasi\par}\vspace{2.5mm}")
    body.append(r"{\footnotesize\color{slate}%d mavzu~~$\cdot$~~%d misol~~$\cdot$~~QC dan o'tgan\par}"
                % (len(topics), total))
    body.append(r"\end{center}")
    body.append(r"\vspace{2mm}{\color{indigo}\hrule height 1.4pt}\vspace{5mm}")

    images: list[tuple[str, Path]] = []

    for t in topics:
        n_t = sum(len(s["questions"]) for s in t["subs"])
        # Sarlavha sahifa tagida yolg'iz qolmasin — kamida bitta misolga joy bo'lsin.
        body.append(r"\Needspace*{55mm}\vspace{2mm}")
        body.append(
            r"\noindent{\footnotesize\color{slate}%s-bo'lim~~$\cdot$~~%s-mavzu}\par"
            % (t["section_no"], t["order"])
        )
        body.append(r"\noindent{\Large\bfseries\color{indigo}%s}\hfill"
                    r"{\footnotesize\color{slate}%d misol}\par\vspace{1.5mm}"
                    % (tex(t["name"]), n_t))
        body.append(r"{\color{indigo}\hrule height 1pt}\vspace{3mm}")
        body.append(r"\begin{multicols}{2}")

        for sub_no, s in enumerate(t["subs"], start=1):
            # Qism mavzu sarlavhasi birinchi misol bilan BIRGA bo'ladi — aks holda
            # multicol uni ustun tagida yolg'iz qoldirib, misolni keyingi ustunga tashlaydi.
            head = (
                r"\colorbox{gold}{\color{navy}\bfseries\footnotesize~%d~}\hspace{1.5mm}"
                r"{\bfseries\color{navy}%s}\par\vspace{1mm}"
                r"{\color{hairline}\hrule height 0.8pt}\vspace{2.5mm}"
                % (sub_no, tex(s["name"]))
            )

            for q_no, q in enumerate(s["questions"], start=1):
                name = f"img{len(images):03d}.jpg"
                images.append((name, ROOT / q["image_path"]))
                code = f"{t['section_no']}-{t['order']}-{sub_no}-{q_no}"

                meta = [r"\textbf{Javob:}~%s" % tex(q["answer_key"] or "?")]
                if q["difficulty_level"]:
                    meta.append(tex(str(q["difficulty_level"])))

                card = (
                    r"\colorbox{indigo}{\color{white}\scriptsize\bfseries~%s~}"
                    r"\hspace{1.2mm}{\small\bfseries\color{navy}%s}\par\vspace{1.2mm}"
                    r"\includegraphics[width=\linewidth]{%s}\par\vspace{0.8mm}"
                    r"{\footnotesize\color{indigo}%s}"
                    % (code, tex(q["m_name"] or "—"), name, r"~~$\cdot$~~".join(meta))
                )
                # minipage — bo'linmaydigan blok: nom, rasm va javob doim birga qoladi.
                body.append(
                    r"\noindent\begin{minipage}{\linewidth}%s%s\end{minipage}\par\vspace{4.5mm}"
                    % (head if q_no == 1 else "", card)
                )

            body.append(r"\vspace{1mm}")

        body.append(r"\end{multicols}")
        body.append(r"\vspace{4mm}")

    body.append(r"\end{document}")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name, src in images:
            shutil.copy(src, work / name)
        (work / "sheet.tex").write_text("\n".join(body), encoding="utf-8")
        for _ in range(2):
            proc = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "sheet.tex"],
                cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
        pdf = work / "sheet.pdf"
        if not pdf.exists():
            log = work / "sheet.log"
            tail = log.read_text(encoding="utf-8", errors="replace")[-2500:] if log.exists() \
                else proc.stdout[-2500:]
            raise SystemExit(f"xelatex xatosi:\n{tail}")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(pdf, out_pdf)

    if make_png:
        import fitz
        doc = fitz.open(out_pdf)
        for i, page in enumerate(doc, start=1):
            page.get_pixmap(dpi=140).save(out_pdf.with_name(f"{out_pdf.stem}-{i}.png"))
        doc.close()
    return out_pdf


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--topic", type=int, default=None, help="Faqat shu mavzu (bo'sh — hammasi)")
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--png", action="store_true")
    a = p.parse_args()

    stem = f"bank-topic-{a.topic}" if a.topic else "bank-hammasi"
    dest = a.out or ROOT / "data" / "posters" / f"{stem}.pdf"
    pdf = build(a.topic, dest, a.png)
    print(f"OK: {pdf}  ({pdf.stat().st_size // 1024} KB)")
