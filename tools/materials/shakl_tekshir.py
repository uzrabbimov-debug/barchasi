# topic-*.json dagi \shakl{...} chizmalarini bitta sinov .tex ga yig'adi.
import json
import re
import sys
from pathlib import Path

manba = Path(sys.argv[1])
chiqish = Path(sys.argv[2])
d = json.loads(manba.read_text(encoding="utf-8"))

shakllar = []
for i, m in enumerate(d["misollar"], 1):
    tana = m["latex_body"]
    j = tana.find("\\shakl{")
    if j < 0:
        continue
    # qavs muvozanatini sanab yopuvchi qavsni topamiz
    k, chuqur = j + len("\\shakl{"), 1
    while k < len(tana) and chuqur:
        if tana[k] == "{":
            chuqur += 1
        elif tana[k] == "}":
            chuqur -= 1
        k += 1
    shakllar.append((i, m["method_type_id"], tana[j + len("\\shakl{"):k - 1]))

bosh = r"""\documentclass[11pt]{article}
\usepackage[a4paper,margin=12mm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,positioning,arrows.meta,decorations.pathreplacing}
\definecolor{tzaso}{HTML}{2A2E7A}
\definecolor{tzurg}{HTML}{C2410C}
\definecolor{tzoch}{HTML}{E8EAF6}
\definecolor{tzyash}{HTML}{15803D}
\definecolor{kul}{HTML}{5C6180}
\setlength{\parindent}{0pt}
\begin{document}
"""
tana = []
for nomer, mt, kod in shakllar:
    tana.append(r"\section*{%d-chizma (usul %d)}" % (nomer, mt))
    tana.append(kod.strip())
    tana.append("")
chiqish.write_text(bosh + "\n".join(tana) + "\n\\end{document}\n", encoding="utf-8")
print(f"{len(shakllar)} ta chizma -> {chiqish}")
