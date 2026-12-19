# -*- coding: utf-8 -*-
"""Chiqish fayllarining sifat darvozasi: LaTeX qoldiqlari va matematik muhit."""
import io, os, re, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
D = r"d:\soxb\testyangiloyiha\mocktestlar\matematika\ms-m-01-poydevor"

MATH = re.compile(r"(\$\$.*?\$\$|\$[^$]*\$)", re.S)
BAD_TEXT = re.compile(r"\\(q?quad|medskip|smallskip|bigskip|begin|end|emph|text"
                      r"|dfrac|frac|sqrt|left|right)\b")

for fn in ("ms-m-01-poydevor-variant.md", "ms-m-01-poydevor-yechim.md"):
    p = os.path.join(D, fn)
    s = io.open(p, encoding="utf-8").read()
    parts = MATH.split(s)
    print(f"\n=== {fn}")
    # 1) matematik muhitdan tashqarida qolgan LaTeX buyruqlari
    bad = []
    for i in range(0, len(parts), 2):
        for m in BAD_TEXT.finditer(parts[i]):
            ctx = parts[i][max(0, m.start() - 45):m.end() + 45].replace("\n", " ")
            bad.append((m.group(0), ctx))
    print(f"  matn ichida qolgan LaTeX buyruqlari: {len(bad)}")
    for b in bad[:8]:
        print(f"    {b[0]:<12} …{b[1]}…")
    # 2) yopilmagan $ (toq son)
    stripped = MATH.sub("", s)
    print(f"  juftlanmagan $ belgisi: {stripped.count('$')}")
    # 3) rasm havolalari mavjudmi
    for m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", s):
        f = os.path.join(D, m.group(1))
        if not os.path.exists(f):
            print(f"  RASM YO'Q: {m.group(1)}")
    # 4) jadval ustunlari
    cols = {len(l.split("|")) for l in s.splitlines()
            if re.match(r"^\| \d+ \|", l)}
    if cols:
        print(f"  metadata ustunlari: {cols}")
