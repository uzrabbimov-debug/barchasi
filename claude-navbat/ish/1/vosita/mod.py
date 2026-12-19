#!/usr/bin/env python3
"""Matndagi belgilarni nuqtalar ro'yxatiga almashtiradi (joyida). t — tovush davri ulushida (0..n).
"AM:I0,m,k,n,s"   i = I0(1 + m cos 2πt) sin 2πkt   (k — νe/νt, n — tovush davrlari, s — eltuvchi davriga nuqta)
"ORV:I0,m,n,ishora" o'rovchi ±I0(1 + m cos 2πt)
"DET:I0,m,k,n,s"  detektor diodidan keyingi tok: max(0, AM)
"FM:k,d,n,s"      i = sin(2π(kt − d/(2π) cos 2πt))  (oniy chastota k + d sin 2πt, tovush chastotasi birligida)
python3 vosita/mod.py natija/fizika/manba_matn/fzi_122.txt"""
import math, re, sys
from pathlib import Path
p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
def am(I0, m, k, n, sp, det=False):
    N = int(round(k * n * sp)); out = []
    for i in range(N + 1):
        t = n * i / N; y = I0 * (1 + m * math.cos(2 * math.pi * t)) * math.sin(2 * math.pi * k * t)
        out.append([round(t, 4), round(max(y, 0.0) if det else y, 4) + 0.0])
    return out
def orv(I0, m, n, ish):
    N = int(n * 48)
    return [[round(n * i / N, 4), round(ish * I0 * (1 + m * math.cos(2 * math.pi * n * i / N)), 4) + 0.0] for i in range(N + 1)]
def fm(k, d, n, sp):
    N = int(round((k + d) * n * sp)); out = []
    for i in range(N + 1):
        t = n * i / N
        out.append([round(t, 4), round(math.sin(2 * math.pi * (k * t - d / (2 * math.pi) * math.cos(2 * math.pi * t))), 4) + 0.0])
    return out
def alm(m):
    tur, a = m.group(1), [float(x) for x in m.group(2).split(",")]
    r = {"AM": lambda: am(*a), "DET": lambda: am(*a, det=True), "ORV": lambda: orv(*a), "FM": lambda: fm(*a)}[tur]()
    return str(r).replace(" ", "")
s = re.sub(r'"(AM|DET|ORV|FM):([-\d.,]+)"', alm, s)
p.write_text(s, encoding="utf-8")
