# -*- coding: utf-8 -*-
"""Javob taqsimotini muvozanatlaydi — PERM lug'atini hisoblab beradi.

Savol va to'g'ri javob O'ZGARMAYDI: faqat ikki variantning o'rni almashadi,
kalit harfi mos ravishda ko'chadi.

Maqsad:
  * har bir harf 32 tadan ~8 marta (eng ko'pi 10 dan oshmasin);
  * uchta bir xil javob ketma-ket kelmasin.

Ishlatish:  muvozanat.py <manba_json>
"""
import json, io, os, sys, random
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
T = os.path.dirname(os.path.abspath(__file__))
manba = json.load(io.open(os.path.join(T, sys.argv[1]), encoding="utf-8"))

kal = {r[0]: r[2] for r in manba if r[0] <= 32}
HARF = "ABCD"


def baho(k):
    """Jarima: taqsimot nomutanosibligi + ketma-ketliklar."""
    c = Counter(k.values())
    j = sum(abs(c.get(h, 0) - 8) for h in HARF) * 10
    s = [k[n] for n in range(1, 33)]
    for i in range(len(s) - 2):
        if s[i] == s[i + 1] == s[i + 2]:
            j += 100
    for i in range(len(s) - 1):
        if s[i] == s[i + 1]:
            j += 5
    return j


random.seed(11)
joriy = dict(kal)
eng_yaxshi = (baho(joriy), dict(joriy))
for _ in range(60000):
    n = random.randint(1, 32)
    yangi_harf = random.choice(HARF)
    if yangi_harf == joriy[n]:
        continue
    yangi = dict(joriy)
    yangi[n] = yangi_harf
    if baho(yangi) <= baho(joriy):
        joriy = yangi
        if baho(joriy) < eng_yaxshi[0]:
            eng_yaxshi = (baho(joriy), dict(joriy))

j, k = eng_yaxshi
# PERM ni TO'G'RIDAN-TO'G'RI chiqaramiz: (baza kaliti, maqsad kaliti).
# Shu ikki variantni almashtirish javobni kerakli harfga ko'chiradi.
# (Avvalgi versiya almashuvlarni to'plab borardi va bir slot ikki marta
#  boshqa juftlik bilan almashsa, natija buzilardi.)
p = {n: (kal[n], k[n]) for n in sorted(kal) if kal[n] != k[n]}
s = [k[n] for n in range(1, 33)]
print(f"jarima: {j}")
print(f"taqsimot: {dict(sorted(Counter(s).items()))}")
print(f"uchta ketma-ket: "
      f"{[i + 1 for i in range(len(s) - 2) if s[i] == s[i+1] == s[i+2]] or 'yo`q'}")
print(f"kalitlar: {' '.join(s)}")
print(f"\nPERM = {{")
for n in sorted(p):
    print(f"    {n}: {p[n]!r},   # {kal[n]} -> {k[n]}")
print("}")
