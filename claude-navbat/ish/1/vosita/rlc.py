#!/usr/bin/env python3
"""Matndagi belgilarni nuqtalar ro'yxatiga almashtiradi (joyida):
"RLC:U,R,L,C,nu_min,nu_max,n" — ketma-ket RLC uchun I(ν) = U/√(R² + (2πνL − 1/(2πνC))²);
"PT:Pm,A,fi,T,tmax"          — oniy quvvat p(t) = Pm − A·cos(4πt/T + fi).
python3 vosita/rlc.py natija/fizika/manba_matn/fzi_119.txt"""
import math, re, sys
from pathlib import Path
p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
def rlc(m):
    U, R, L, C, a, b, n = map(float, m.group(1).split(","))
    pts = []
    for i in range(int(n) + 1):
        nu = a + (b - a) * i / n; w = 2 * math.pi * nu
        pts.append([round(nu, 2), round(U / math.sqrt(R * R + (w * L - 1 / (w * C)) ** 2), 4)])
    return str(pts).replace(" ", "")
def pt(m):
    Pm, A, fi, T, tmax = map(float, m.group(1).split(","))
    n = round(tmax / T * 48)
    return str([[round(tmax * i / n, 4), round(Pm - A * math.cos(4 * math.pi * tmax * i / n / T + fi), 3)] for i in range(n + 1)]).replace(" ", "")
s = re.sub(r'"RLC:([-\d.,e]+)"', rlc, s)
s = re.sub(r'"PT:([-\d.,e]+)"', pt, s)
p.write_text(s, encoding="utf-8")
