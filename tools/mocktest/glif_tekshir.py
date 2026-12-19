# -*- coding: utf-8 -*-
"""XAVFSIZLIK DARVOZASI: xelatex YO'Q glifni JIMGINA tashlab ketadi.

Manba matndagi har bir ASCII bo'lmagan belgini olib, u PDF ga chiqqanmi
yoki `newunicodechar` xaritasida bormi — tekshiradi. Xaritada ham yo'q,
PDF da ham yo'q bo'lsa — belgi YO'QOLGAN.

Ishlatish:  glif_tekshir.py <tex fayl> <pdf fayl>
"""
import io, os, re, sys, unicodedata

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if len(sys.argv) < 3:
    raise SystemExit("glif_tekshir.py <tex> <pdf>")
TEX, PDF = sys.argv[1], sys.argv[2]

tex = io.open(TEX, encoding="utf-8").read()

# preambuladagi xarita
xarita = set(re.findall(r"\\newunicodechar\{(.)\}", tex))

# hujjat tanasi (preambulasiz) — faqat shu yerdagi belgilar muhim
i = tex.find("\\begin{document}")
tana = tex[i:] if i > 0 else tex
# izohlarni chiqaramiz
tana = re.sub(r"(?m)^%.*$", "", tana)

import fitz
doc = fitz.open(PDF)
pdf_matn = "\n".join(p.get_text() for p in doc)

TINCH = set(" \t\n\r")
yoq, bor_xarita = [], []
for ch in sorted(set(tana)):
    if ord(ch) < 128 or ch in TINCH:
        continue
    nom = unicodedata.name(ch, "?")
    if ch in xarita:
        bor_xarita.append((ch, nom))
    elif ch in pdf_matn:
        pass                       # shriftda bor, muammo yo'q
    else:
        yoq.append((ch, hex(ord(ch)), nom))

print(f"xaritadagi belgilar     : {len(bor_xarita)}")
print(f"shriftda bor (xaritasiz): "
      f"{len(set(c for c in tana if ord(c) > 127 and c not in xarita and c in pdf_matn))}")
print(f"\nYO'QOLGAN belgilar      : {len(yoq)}")
for ch, kod, nom in yoq:
    n = tana.count(ch)
    m = re.search(r".{0,40}" + re.escape(ch) + r".{0,40}", tana)
    print(f"  {ch!r} {kod}  {nom}  ({n} marta)")
    if m:
        print(f"      …{' '.join(m.group(0).split())}…")

sys.exit(1 if yoq else 0)
