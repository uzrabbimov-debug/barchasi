#!/usr/bin/env python3
"""fzi_054 matnidagi @R_... belgilarini grafik JSON bilan almashtiradi (joyida)."""
import json, math, sys
from pathlib import Path

def rez(u, b):  # nisbiy amplituda x0·k/F0
    return 1 / math.sqrt((1 - u * u) ** 2 + (b * u) ** 2)

def egri(xmax, w0, b, k=1.0, n=40):
    return [[round(xmax * i / n, 4), round(k * rez(xmax * i / n / w0, b), 3)] for i in range(n + 1)]

def sond(A0, T, q, tmax, n_dav=24):  # har davrda amplituda q marta
    n = round(tmax / T * n_dav); pts = []
    for i in range(n + 1):
        t = tmax * i / n
        pts.append([round(t, 4), round(A0 * q ** (t / T) * math.cos(2 * math.pi * t / T), 3)])
    return pts

def g(x, y, xmax, ymax, qx, qy, ch, xmin=0, ymin=0):
    return json.dumps({"tur": "grafik", "x": x, "y": y, "x_min": xmin, "x_max": xmax, "y_min": ymin, "y_max": ymax,
                       "qadam_x": qx, "qadam_y": qy, "chiziqlar": ch}, ensure_ascii=False)

R = {
 "@R_IKKI": g("ω/ω₀", "x₀k/F₀", 2, 6, 0.25, 1, [{"nuqtalar": egri(2, 1, 0.2), "nom": "1"}, {"nuqtalar": egri(2, 1, 0.6), "nom": "2"}]),
 "@R_SOND4": g("t, s", "x, sm", 6, 4, 0.5, 1, [{"nuqtalar": sond(4, 1.5, 0.5 ** 0.5, 6), "nom": "x(t)"}], ymin=-4),
 "@R_W20": g("ω, rad/s", "x₀, sm", 40, 6, 5, 1, [{"nuqtalar": egri(40, 20, 0.2, 1.0), "nom": "x₀(ω)"}]),
 "@R_NU25": g("ν, Hz", "x₀, sm", 5, 6, 0.5, 1, [{"nuqtalar": egri(5, 2.5, 0.2, 1.0), "nom": "x₀(ν)"}]),
 "@R_NU025": g("ν, Hz", "x₀, sm", 0.5, 9, 0.05, 1, [{"nuqtalar": egri(0.5, 0.25, 0.15, 1.2), "nom": "x₀(ν)"}]),
 "@R_SOND08": g("t, s", "x, sm", 4, 5, 0.5, 1, [{"nuqtalar": sond(5, 1, 0.8, 4), "nom": "x(t)"}], ymin=-5),
 "@R_SOND12": g("t, s", "x, sm", 4.8, 3, 0.4, 1, [{"nuqtalar": sond(3, 1.2, 0.85, 4.8), "nom": "x(t)"}], ymin=-3),
 "@R_BESH": g("ω/ω₀", "x₀k/F₀", 2, 6, 0.25, 1, [{"nuqtalar": egri(2, 1, 0.2), "nom": "1"}, {"nuqtalar": egri(2, 1, 0.6), "nom": "2"}]),
}
p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
for k, v in R.items():
    s = s.replace(k, v)
p.write_text(s, encoding="utf-8")
