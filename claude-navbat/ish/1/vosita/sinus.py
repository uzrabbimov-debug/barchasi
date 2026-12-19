#!/usr/bin/env python3
"""Matndagi "SIN:A,T,f0,tmax" belgisini x = A sin(2πt/T + f0) nuqtalari ro'yxatiga almashtiradi (joyida).
python3 vosita/sinus.py natija/fizika/manba_matn/fzi_049.txt"""
import math, re, sys
from pathlib import Path
p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
def nuqtalar(m):
    A, T, f0, tmax = map(float, m.group(1).split(","))
    n = round(tmax / T * 24)
    pts = []
    for i in range(n + 1):
        t = tmax * i / n
        y = A * math.sin(2 * math.pi * t / T + f0)
        pts.append([round(t, 4), round(y + 0.0, 4)])
    return str(pts).replace(" ", "")
s = re.sub(r'"SIN:([-\d.,]+)"', nuqtalar, s)
p.write_text(s, encoding="utf-8")
