#!/usr/bin/env python3
"""fzi_061 grafiklari: matndagi @G1..@G4 belgilarini rasm JSON ga almashtiradi (joyida).
python3 vosita/g061.py natija/fizika/manba_matn/fzi_061.txt"""
import json, sys
from pathlib import Path
R = 8.31
def hip(c, xs):
    return [[x, round(c / x, 1)] for x in xs]
G = {
 # 2-daraja: T = 300 K, 1 mol va 3 mol (p kPa, V l)
 "@G1": {"tur": "grafik", "x": "V, l", "y": "p, kPa", "x_min": 0, "x_max": 30, "y_min": 0, "y_max": 800, "qadam_x": 5, "qadam_y": 100,
         "chiziqlar": [{"nuqtalar": hip(R*300, [3.2, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30]), "nom": "1"},
                       {"nuqtalar": hip(3*R*300, [10, 11, 12, 13, 15, 17, 20, 25, 30]), "nom": "2"}]},
 # 3-daraja: n(T), p = 124,2 kPa (n — 10²⁵ m⁻³ da)
 "@G2": {"tur": "grafik", "x": "T, K", "y": "n, 10²⁵ m⁻³", "x_min": 0, "x_max": 600, "y_min": 0, "y_max": 7, "qadam_x": 100, "qadam_y": 1,
         "chiziqlar": [{"nuqtalar": [[t, round(124200/(1.38e-23*t)/1e25, 2)] for t in [130, 150, 175, 200, 250, 300, 350, 400, 450, 500, 600]], "nom": "p = const"}]},
 # 4-daraja: ν = const, 300 K va T₂ (pV = 600 J va 900 J)
 "@G3": {"tur": "grafik", "x": "V, l", "y": "p, kPa", "x_min": 0, "x_max": 12, "y_min": 0, "y_max": 450, "qadam_x": 1, "qadam_y": 50,
         "chiziqlar": [{"nuqtalar": hip(600, [2, 2.5, 3, 4, 5, 6, 8, 10, 12]), "nom": "1"},
                       {"nuqtalar": hip(900, [2, 2.5, 3, 4, 5, 6, 8, 10, 12]), "nom": "2"}]},
 # 4-daraja: kislorod, T = 400 K, ν = 1,5 mol (pV = 4986 J)
 "@G4": {"tur": "grafik", "x": "V, l", "y": "p, kPa", "x_min": 0, "x_max": 25, "y_min": 0, "y_max": 900, "qadam_x": 5, "qadam_y": 100,
         "chiziqlar": [{"nuqtalar": hip(1.5*R*400, [6, 7, 8, 10, 12, 15, 18, 20, 25]), "nom": "T = 400 K"}]},
}
p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
for k, v in G.items():
    s = s.replace(k, json.dumps(v, ensure_ascii=False))
p.write_text(s, encoding="utf-8")   # joyida almashtiradi
print(p)
