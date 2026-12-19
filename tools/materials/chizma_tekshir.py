# Markdown ichidagi ```latex bloklarini ajratib, bitta PDF ga kompilyatsiya qiladi.
# Ishlatish: python chizma_tekshir.py <manba.md> <chiqish.tex>
import re
import sys
from pathlib import Path

manba = Path(sys.argv[1])
chiqish = Path(sys.argv[2])

matn = manba.read_text(encoding="utf-8")
bloklar = re.findall(r"```latex\n(.*?)```", matn, re.S)
if not bloklar:
    sys.exit("latex blok topilmadi")

bosh = [
    r"\documentclass[11pt]{article}",
    r"\usepackage[a4paper,margin=15mm]{geometry}",
    r"\usepackage{amsmath,amssymb}",
    r"\usepackage{tikz}",
    r"\usetikzlibrary{arrows.meta}",
    r"\setlength{\parindent}{0pt}",
    r"\begin{document}",
]
tana = []
for i, b in enumerate(bloklar, 1):
    tana.append(r"\section*{" + str(i) + r"-chizma}")
    tana.append(b.strip())
    tana.append("")
oxir = [r"\end{document}", ""]

chiqish.write_text("\n".join(bosh + tana + oxir), encoding="utf-8")
print(f"{len(bloklar)} ta chizma -> {chiqish}")
