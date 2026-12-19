"""Mavzu varaqasi (LaTeX -> PDF + PNG): mavzu, so'ng har bir qism mavzu va uning misollari.

Tuzilma yuqoridan pastga:

    MAVZU
      1-qism mavzu
        misol, misol, misol ...
      2-qism mavzu
        misol, misol ...
      ... mavzudagi BARCHA qism mavzular

Ishlatish:
    python tools/qbank/make_topic_sheet.py --topic 170
    python tools/qbank/make_topic_sheet.py --topic 183 --png
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "ai_ustoz.db"

# brand/BRAND.md palitrasi
COLORS = r"""
\definecolor{indigo}{HTML}{5145E5}
\definecolor{teal}{HTML}{06B6D4}
\definecolor{gold}{HTML}{FBBF24}
\definecolor{navy}{HTML}{1E1B4B}
\definecolor{slate}{HTML}{64748B}
\definecolor{ink}{HTML}{334155}
\definecolor{hairline}{HTML}{E2E8F0}
"""

PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[a4paper,top=16mm,bottom=18mm,left=16mm,right=16mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{fancyhdr}
\setmainfont{Latin Modern Roman}
\setlength{\parindent}{0pt}
\linespread{1.12}
% O'zbekchada bo'g'in ko'chirish qoidalari yo'q — uzun so'zlar chekkadan chiqmasin.
\emergencystretch=3em
\tolerance=9999
\hbadness=10000
%%COLORS%%
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancyfoot[L]{\footnotesize\color{indigo}Uzzehn~$\cdot$~Milliy Sertifikat matematika}
\fancyfoot[R]{\footnotesize\color{slate}\thepage}
\begin{document}
"""

# Matn ichidagi maxsus belgilar -> xavfsiz LaTeX
_ESCAPE = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}
# Bazadagi Unicode matematik belgilar -> LaTeX matematikasi
_SYMBOLS = {
    "·": r"$\cdot$", "−": r"$-$", "⇒": r"$\Rightarrow$",
    "∈": r"$\in$", "→": r"$\to$", "²": r"$^{2}$", "³": r"$^{3}$",
    "≤": r"$\leq$", "≥": r"$\geq$", "≠": r"$\neq$", "×": r"$\times$",
    "…": r"\ldots{}", "—": "---", "–": "--",
}


def tex(s: str) -> str:
    if not s:
        return ""
    out = []
    for ch in s:
        if ch in _ESCAPE:
            out.append(_ESCAPE[ch])
        elif ch in _SYMBOLS:
            out.append(_SYMBOLS[ch])
        else:
            out.append(ch)
    return "".join(out).strip()


def split_sample(sample: str) -> tuple[str, str, str]:
    """`sample_solved` -> (savol, yechim, javob)."""
    if not sample:
        return "", "", ""
    def grab(pattern: str) -> str:
        m = re.search(pattern, sample, re.S)
        return m.group(1).strip() if m else ""
    return (
        grab(r"Savol:\s*(.*?)(?=\s*Yechim:|\s*Javob:|$)"),
        grab(r"Yechim:\s*(.*?)(?=\s*Javob:|$)"),
        grab(r"Javob:\s*(.*)$"),
    )


def load(topic_id: int):
    con = sqlite3.connect(DB_PATH)
    topic = con.execute(
        'SELECT name_uz_lat, section_no, "order" FROM topics WHERE id = ?', (topic_id,)
    ).fetchone()
    if not topic:
        raise SystemExit(f"Mavzu topilmadi: {topic_id}")
    groups = []
    for sub_id, sub_name in con.execute(
        'SELECT id, name FROM subtopics WHERE topic_id = ? ORDER BY "order", id', (topic_id,)
    ):
        methods = con.execute(
            'SELECT name, canonical_template, sample_solved, difficulty FROM method_types '
            'WHERE subtopic_id = ? ORDER BY "order", id',
            (sub_id,),
        ).fetchall()
        if methods:
            groups.append((sub_name, methods))
    con.close()
    return topic, groups


def build_tex(topic_id: int, with_solution: bool) -> str:
    (name, section_no, order), groups = load(topic_id)
    total = sum(len(m) for _, m in groups)

    body = [PREAMBLE.replace("%%COLORS%%", COLORS)]

    # ── MAVZU sarlavhasi ──
    body.append(r"\begin{center}")
    body.append(r"{\footnotesize\color{slate}%s-bo'lim~~$\cdot$~~%s-mavzu\par}\vspace{2mm}"
                % (section_no, order))
    body.append(r"{\LARGE\bfseries\color{indigo}%s\par}\vspace{2.5mm}" % tex(name))
    body.append(r"{\footnotesize\color{slate}%d qism mavzu~~$\cdot$~~%d usul turi (misol)\par}"
                % (len(groups), total))
    body.append(r"\end{center}")
    body.append(r"\vspace{2mm}{\color{indigo}\hrule height 1.4pt}\vspace{6mm}")

    for sub_no, (sub_name, methods) in enumerate(groups, start=1):
        # ── QISM MAVZU ──
        body.append(r"\vspace{3mm}")
        body.append(
            r"\noindent\colorbox{gold}{\color{navy}\bfseries~%d~}\hspace{2mm}"
            r"{\large\bfseries\color{navy}%s}\par\vspace{1mm}" % (sub_no, tex(sub_name))
        )
        body.append(r"{\footnotesize\color{slate}%d ta usul}\par\vspace{1.5mm}" % len(methods))
        body.append(r"{\color{hairline}\hrule height 1pt}\vspace{3.5mm}")

        # ── MISOLLAR ──
        for m_no, (m_name, template, sample, _diff) in enumerate(methods, start=1):
            code = f"{section_no}-{order}-{sub_no}-{m_no}"
            q, sol, ans = split_sample(sample)

            body.append(
                r"\noindent\colorbox{indigo}{\color{white}\footnotesize\bfseries~%s~}"
                r"\hspace{1.5mm}\textbf{\color{navy}%s}\par" % (code, tex(m_name))
            )
            if template:
                body.append(r"{\small\color{teal}%s}\par\vspace{0.8mm}" % tex(template))
            if q:
                body.append(r"{\small\color{ink}\textbf{Misol.} %s}\par" % tex(q))
            if with_solution and sol:
                body.append(r"{\small\color{slate}\textit{Yechim.} %s}\par" % tex(sol))
            if ans:
                body.append(r"{\small\color{indigo}\textbf{Javob:} %s}\par" % tex(ans))
            body.append(r"\vspace{3.2mm}")

    body.append(r"\end{document}")
    return "\n".join(body)


def compile_pdf(source: str, out_pdf: Path) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "sheet.tex").write_text(source, encoding="utf-8")
        for _ in range(2):  # 2 marta — fancyhdr sahifa raqamlari uchun
            proc = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "sheet.tex"],
                cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
        pdf = work / "sheet.pdf"
        if not pdf.exists():
            log = (work / "sheet.log")
            tail = log.read_text(encoding="utf-8", errors="replace")[-2500:] if log.exists() else proc.stdout[-2500:]
            raise SystemExit(f"xelatex xatosi:\n{tail}")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(pdf, out_pdf)
    return out_pdf


def to_png(pdf: Path, dpi: int = 160) -> list[Path]:
    import fitz

    doc = fitz.open(pdf)
    made = []
    for i, page in enumerate(doc, start=1):
        dest = pdf.with_name(f"{pdf.stem}-{i}.png")
        page.get_pixmap(dpi=dpi).save(dest)
        made.append(dest)
    doc.close()
    return made


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--topic", type=int, default=170, help="Mavzu ID (default 170 — 1-mavzu)")
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--png", action="store_true", help="PDF dan tashqari PNG sahifalar ham")
    p.add_argument("--solution", action="store_true", help="Yechimni ham chiqarish")
    a = p.parse_args()

    dest = a.out or ROOT / "data" / "posters" / f"topic-{a.topic}-sheet.pdf"
    pdf = compile_pdf(build_tex(a.topic, a.solution), dest)
    print(f"OK: {pdf}  ({pdf.stat().st_size // 1024} KB)")
    if a.png:
        for f in to_png(pdf):
            print(f"     {f.name}")
