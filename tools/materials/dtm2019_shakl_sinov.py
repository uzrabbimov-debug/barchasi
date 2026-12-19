# -*- coding: utf-8 -*-
"""Yangi bazadagi TikZ chizmalarni kompilyatsiya qilib PNG ga chiqaradi.

Chizma LaTeX xatosi bermasligi YETARLI EMAS: tayanch noto'g'ri joyda
turgan yoki yorliq strelka ustiga tushgan chizma xatosiz teriladi,
lekin masalani buzadi. Shuning uchun natija albatta KO'Z bilan
ko'riladi.

    python tools/materials/dtm2019_shakl_sinov.py "Dinamika. Statika"
"""
from __future__ import annotations

import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fizika_dtm2019.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")

BOSH = r"""\documentclass[11pt]{article}
\usepackage[a4paper,margin=14mm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,positioning,arrows.meta,patterns}
\definecolor{tzaso}{HTML}{2A2E7A}
\definecolor{tzurg}{HTML}{C2410C}
\definecolor{tzoch}{HTML}{E8EAF6}
\definecolor{tzyash}{HTML}{15803D}
\definecolor{kul}{HTML}{5C6180}
\setlength{\parindent}{0pt}
\begin{document}
"""


def main() -> int:
    bolim = sys.argv[1] if len(sys.argv) > 1 else "Dinamika. Statika"
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT s.raqam, s.shakl FROM savollar s JOIN bolimlar b "
        "ON s.bolim_id = b.id WHERE b.nom = ? AND s.shakl IS NOT NULL "
        "ORDER BY s.raqam", (bolim,)).fetchall()
    if not rows:
        print("chizmali savol yo'q")
        return 0

    tana = []
    for r in rows:
        tana.append(r"\section*{%d-savol}" % r["raqam"])
        tana.append(r["shakl"])
        tana.append("")
    tex = ISH / "dtm_shakl.tex"
    tex.write_text(BOSH + "\n".join(tana) + "\n\\end{document}\n",
                   encoding="utf-8")

    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name],
                       cwd=ISH, capture_output=True)
    log = (ISH / "dtm_shakl.log").read_text(encoding="utf-8", errors="replace")
    xatolar = re.findall(r"^! (.+)$", log, re.M)
    print(f"{len(rows)} ta chizma, LaTeX xato: {len(xatolar)}")
    for x in xatolar[:4]:
        print(f"   {x}")
    if not xatolar:
        for p in ISH.glob("dtm_shakl-*.png"):
            p.unlink()
        subprocess.run(["pdftoppm", "-png", "-r", "115",
                        str(ISH / "dtm_shakl.pdf"), str(ISH / "dtm_shakl")],
                       capture_output=True)
        for p in sorted(ISH.glob("dtm_shakl-*.png")):
            print(f"   {p.name}")
    return 1 if xatolar else 0


if __name__ == "__main__":
    raise SystemExit(main())
