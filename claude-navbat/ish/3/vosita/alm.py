#!/usr/bin/env python3
"""Manba matnida almashtirish: python3 alm.py src.txt almash.txt
almash.txt: juft qatorlar — «<< eski» va «>> yangi» (har biri bir marta, birinchi uchragan joyda)."""
import sys
p, r = sys.argv[1], sys.argv[2]
s = open(p, encoding="utf-8").read()
L = [x.rstrip("\n") for x in open(r, encoding="utf-8") if x.startswith(("<< ", ">> "))]
assert all(a.startswith("<< ") and b.startswith(">> ") for a, b in zip(L[::2], L[1::2])) and len(L) % 2 == 0, "juftlar buzilgan"
xato = 0
for a, b in zip(L[::2], L[1::2]):
    a, b = a[3:], b[3:]
    if a not in s:
        print("TOPILMADI:", a); xato += 1; continue
    s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8").write(s)
print("almashtirildi,", xato, "ta topilmadi")
