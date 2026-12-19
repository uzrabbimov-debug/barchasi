# -*- coding: utf-8 -*-
"""IDC "Geometriya" 8-bobining 85 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_8-mavzu_asl.tex` dan o'qiladi
(94--107-betlar, 85/85 masala, 58 chizma). Javoblar kitobning
107-betidagi kalit bilan `idc_sifat.py --bob 8` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob8_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob8_kitob.py
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ASL = (ILDIZ / "oquv_materiallari" / "matematika" /
       "IDC_geometriya_8-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-237.json"

SUBTOPIC = 163
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 8-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (1, 2, 3, 4, 5, 6, 7, 10, 11, 13, 14, 59, 60, 61):
    USUL[_n] = 1
for _n in (8, 9, 12, 62, 66):
    USUL[_n] = 2
for _n in (21, 22, 23, 24, 25, 26, 27, 67, 68, 75):
    USUL[_n] = 4
for _n in (36, 37, 38, 39, 40, 69):
    USUL[_n] = 5
USUL[74] = 6
for _n in (64, 81):
    USUL[_n] = 7
for _n in (41, 42, 43, 44, 45):
    USUL[_n] = 8
for _n in (15, 16, 17, 18, 19, 20, 63):
    USUL[_n] = 9
for _n in (28, 29, 30, 31, 32, 65):
    USUL[_n] = 10
for _n in (33, 34, 35):
    USUL[_n] = 11
for _n in (49, 50, 51, 52, 70):
    USUL[_n] = 12
for _n in (46, 47, 80):
    USUL[_n] = 13
USUL[48] = 14
for _n in (53, 54, 55, 56):
    USUL[_n] = 15
for _n in (57, 58, 84, 85):
    USUL[_n] = 16
USUL[72] = 17
for _n in (71, 77):
    USUL[_n] = 18
USUL[76] = 19
for _n in (78, 79):
    USUL[_n] = 20
for _n in (82, 83):
    USUL[_n] = 21
USUL[73] = 22

BALL = {}
for _n in range(1, 86):
    if _n <= 20:
        BALL[_n] = 1
    elif _n <= 45:
        BALL[_n] = 2
    elif _n <= 62:
        BALL[_n] = 3
    elif _n <= 75:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

# Kitob kalitida xato bo'lgan masalalar: sabab yozilishi SHART,
# aks holda sifat darvozasi 4-tekshiruvda yiqiladi.
KALIT_XATO = {
    42: "Kitobda 3/2 berilgan -- nisbat teskari. Tashqi bissektrisa "
        "xossasi BE/AE = CB/CA = 6/9 = 2/3 beradi; kitobning o'zi "
        "41-masalada aynan shu tartibda javob yozgan.",
}

X = r"Bissektrisa xossasi: $\dfrac{AD}{DC}=\dfrac{AB}{BC}$."
L = r"Bissektrisa uzunligi: $AD^2=AB\cdot AC-BD\cdot DC$."
G = r"Geron formulasi: $S=\sqrt{p(p-a)(p-b)(p-c)}$."

YECHIMLAR = {
1: ([B % (r"$BD$ --- bissektrisa, $AB=4$, $BC=7$.", r"$\dfrac{AD}{DC}$."),
     X,
     r"$\dfrac{AD}{DC}=\dfrac{4}{7}$."], r"$\dfrac{4}{7}$"),
2: ([B % (r"$BD$ --- bissektrisa, $AB=4$, $BC=7$.", r"$\dfrac{DC}{AC}$."),
     r"$AD:DC=4:7$, demak $AC$ 11 ta bo'lakdan iborat.",
     r"$\dfrac{DC}{AC}=\dfrac{7}{11}$."], r"$\dfrac{7}{11}$"),
3: ([B % (r"$BD$ --- bissektrisa, $AB=9$, $AD=6$, $BC=12$.", r"$DC$."),
     X,
     r"$\dfrac{6}{x}=\dfrac{9}{12}$, $x=8$."], r"$8$"),
4: ([B % (r"$BD$ --- bissektrisa, $AB=6$, $BC=9$, $AD=3$.", r"$DC$."),
     X,
     r"$\dfrac{3}{x}=\dfrac{6}{9}$, $x=4{,}5$."], r"$4{,}5$"),
5: ([B % (r"$BD$ --- bissektrisa, $AB=3$, $BC=4$, $AD=x$, $DC=x+0.5$.",
          r"$x$."),
     X,
     r"$\dfrac{x}{x+0.5}=\dfrac{3}{4}$: $4x=3x+1{,}5$, $x=1{,}5$."],
    r"$1{,}5$"),
6: ([B % (r"$BD$ --- bissektrisa, $AB=6$, $BC=7$, $AD=2x$, "
          r"$DC=2x+\frac12$.", r"$x$."),
     X,
     r"$\dfrac{2x}{2x+0.5}=\dfrac{6}{7}$: $14x=12x+3$, $x=1{,}5$."],
    r"$1{,}5$"),
7: ([B % (r"$BD$ --- bissektrisa, $CD=12$, $BC:AB=2$.", r"$AD$."),
     X,
     r"$\dfrac{x}{12}=\dfrac{AB}{BC}=\dfrac12$, $x=6$."], r"$6$"),
8: ([B % (r"$BD$ --- bissektrisa, $AB=12$, $BC=16$, $AC=14$.",
          r"$AD$ va $DC$."),
     r"$AD:DC=12:16=3:4$, jami 7 ta bo'lak.",
     r"$AD=\dfrac{14\cdot3}{7}=6$, $DC=8$."], r"$6;8$"),
9: ([B % (r"$BD$ --- bissektrisa, $P_{ABC}=39$, $AB=10$, $BC=16$.",
          r"$DC$."),
     r"$AC=39-10-16=13$.",
     r"$DC=\dfrac{13\cdot16}{10+16}=8$."], r"$8$"),
10: ([B % (r"$BD$ --- bissektrisa, $\angle B=90^{\circ}$, $BC=3$, "
           r"$BA=6$.", r"$DA$."),
      r"$CA=\sqrt{3^2+6^2}=3\sqrt5$.",
      r"$DA=\dfrac{CA\cdot BA}{BC+BA}=\dfrac{3\sqrt5\cdot6}{9}=2\sqrt5$."],
     r"$2\sqrt5$"),
11: ([B % (r"$BD$ --- bissektrisa, $AD=6$, $CB=12$.", r"$DC\cdot AB$."),
      r"$\dfrac{AD}{DC}=\dfrac{AB}{CB}$, demak $AD\cdot CB=DC\cdot AB$.",
      r"$DC\cdot AB=6\cdot12=72$."], r"$72$"),
12: ([B % (r"$BD$ --- bissektrisa, $AD=4$, $BC=8$, $AB=DC=x$.", r"$x$."),
      X,
      r"$\dfrac{4}{x}=\dfrac{x}{8}$: $x^2=32$, $x=4\sqrt2$."],
     r"$4\sqrt2$"),
13: ([B % (r"$BD$ --- bissektrisa, $\dfrac{AD}{DC}=\dfrac13$, "
           r"$AB+BC=48$.", r"$BC$."),
      r"$AB:BC=AD:DC=1:3$.",
      r"$BC=\dfrac{48\cdot3}{4}=36$."], r"$36$"),
14: ([B % (r"$BL$ --- bissektrisa, $\dfrac{AL}{LC}=\dfrac13$, "
           r"$AB+BC=60$.", r"$BC$."),
      r"$AB:BC=1:3$.",
      r"$BC=\dfrac{60\cdot3}{4}=45$."], r"$45$"),
15: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, $BD=3$, "
           r"$DC=5$.", r"$AC$."),
      r"$\dfrac{BD}{DC}=\dfrac{AB}{AC}$: $AB=\dfrac{3AC}{5}$.",
      r"$AB^2+8^2=AC^2$: $\dfrac{9AC^2}{25}+64=AC^2$, $AC^2=100$.",
      r"$AC=10$."], r"$10$"),
16: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, $BD=5$, "
           r"$DC=13$.", r"$AC$."),
      r"$AB=\dfrac{5AC}{13}$, $BC=18$.",
      r"$\dfrac{25AC^2}{169}+324=AC^2$: $AC^2=380{,}25$.",
      r"$AC=19{,}5$."], r"$19{,}5$"),
17: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, $BD=8$, "
           r"$DC=17$.", r"$AC$."),
      r"$AB=\dfrac{8AC}{17}$, $BC=25$.",
      r"$\dfrac{64AC^2}{289}+625=AC^2$: $AC^2=\dfrac{7225}{9}$.",
      r"$AC=\dfrac{85}{3}$."], r"$\dfrac{85}{3}$"),
18: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, $BD=6$, "
           r"$AB=BC$.", r"$DC$."),
      r"$AB=BC$ bo'lgani uchun $AC=AB\sqrt2$.",
      r"$\dfrac{BD}{DC}=\dfrac{AB}{AC}=\dfrac{1}{\sqrt2}$: "
      r"$DC=6\sqrt2$."], r"$6\sqrt2$"),
19: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, $BD=8$, "
           r"$AB=BC$.", r"$DC$."),
      r"$\dfrac{BD}{DC}=\dfrac{1}{\sqrt2}$.",
      r"$DC=8\sqrt2$."], r"$8\sqrt2$"),
20: ([B % (r"$\angle ABC=90^{\circ}$, $AD$ --- bissektrisa, "
           r"$AB=BC=12$.", r"$BD$."),
      r"$AC=12\sqrt2$, $\dfrac{BD}{DC}=\dfrac{1}{\sqrt2}$, $BD+DC=12$.",
      r"$BD=\dfrac{12}{1+\sqrt2}=12(\sqrt2-1)=12\sqrt2-12$."],
     r"$12\sqrt2-12$"),
21: ([B % (r"$AD$ --- bissektrisa, $BA=8$, $BD=6$, $AC=12$.", r"$AD$."),
      r"$DC=\dfrac{6\cdot12}{8}=9$.",
      L,
      r"$AD^2=8\cdot12-6\cdot9=42$, $AD=\sqrt{42}$."], r"$\sqrt{42}$"),
22: ([B % (r"$AD$ --- bissektrisa, $AB=8$, $AC=12$, $DC=8$.", r"$AD$."),
      r"$BD=\dfrac{8\cdot8}{12}=\dfrac{16}{3}$.",
      L,
      r"$AD^2=96-\dfrac{128}{3}=\dfrac{160}{3}$, "
      r"$AD=\dfrac{4\sqrt{30}}{3}$."], r"$\dfrac{4\sqrt{30}}{3}$"),
23: ([B % (r"$AD$ --- bissektrisa, $BA=12$, $BD=9$, $AC=16$.", r"$AD$."),
      r"$DC=\dfrac{9\cdot16}{12}=12$.",
      L,
      r"$AD^2=12\cdot16-9\cdot12=84$, $AD=2\sqrt{21}$."],
     r"$2\sqrt{21}$"),
24: ([B % (r"$AD$ --- bissektrisa, $BA=6$, $AC=8$, $BC=7$.", r"$AD$."),
      r"$BD=\dfrac{7\cdot6}{14}=3$, $DC=4$.",
      L,
      r"$AD^2=48-12=36$, $AD=6$."], r"$6$"),
25: ([B % (r"$AD$ --- bissektrisa, $BA=8$, $AC=12$, $BC=15$.", r"$AD$."),
      r"$BD=\dfrac{15\cdot8}{20}=6$, $DC=9$.",
      L,
      r"$AD^2=96-54=42$, $AD=\sqrt{42}$."], r"$\sqrt{42}$"),
26: ([B % (r"$AD$ --- bissektrisa, $BA=9$, $AC=12$, $BC=14$.", r"$AD$."),
      r"$BD=\dfrac{14\cdot9}{21}=6$, $DC=8$.",
      L,
      r"$AD^2=108-48=60$, $AD=2\sqrt{15}$."], r"$2\sqrt{15}$"),
27: ([B % (r"$AL$ --- bissektrisa, $BA=10$, $AC=8$, $BC=12$.", r"$AL$."),
      r"$BL=\dfrac{12\cdot10}{18}=\dfrac{20}{3}$, $LC=\dfrac{16}{3}$.",
      r"$AL^2=80-\dfrac{320}{9}=\dfrac{400}{9}$, $AL=\dfrac{20}{3}$."],
     r"$\dfrac{20}{3}$"),
28: ([B % (r"$CL$ --- bissektrisa, $\angle ACL=45^{\circ}$, $AC=6$, "
           r"$BC=8$.", r"$CL$."),
      r"$\angle C=90^{\circ}$; "
      r"$l=\dfrac{2ab\cos\frac{\gamma}{2}}{a+b}$.",
      r"$CL=\dfrac{2\cdot6\cdot8\cdot\frac{\sqrt2}{2}}{14}"
      r"=\dfrac{24\sqrt2}{7}$."], r"$\dfrac{24\sqrt2}{7}$"),
29: ([B % (r"$AL$ --- bissektrisa, $\angle BAL=60^{\circ}$, $AB=4$, "
           r"$AC=8$.", r"$AL$."),
      r"$\angle A=120^{\circ}$, $\cos60^{\circ}=\dfrac12$.",
      r"$AL=\dfrac{2\cdot4\cdot8\cdot\frac12}{12}=\dfrac{8}{3}$."],
     r"$\dfrac{8}{3}$"),
30: ([B % (r"$AL$ --- bissektrisa, $\angle CAL=60^{\circ}$, $AB=6$, "
           r"$AC=12$.", r"$AL$."),
      r"$\angle A=120^{\circ}$.",
      r"$AL=\dfrac{2\cdot6\cdot12\cdot\frac12}{18}=4$."], r"$4$"),
31: ([B % (r"$AD$ --- bissektrisa, $\angle CAD=30^{\circ}$, $AB=8$, "
           r"$AC=12$.", r"$AD$."),
      r"$\angle A=60^{\circ}$, $\cos30^{\circ}=\dfrac{\sqrt3}{2}$.",
      r"$AD=\dfrac{2\cdot8\cdot12\cdot\frac{\sqrt3}{2}}{20}"
      r"=\dfrac{24\sqrt3}{5}=4{,}8\sqrt3$."], r"$4{,}8\sqrt3$"),
32: ([B % (r"$AD$ --- bissektrisa, $\angle BAD=30^{\circ}$, $AB=6$, "
           r"$AC=9$.", r"$AD$."),
      r"$\angle A=60^{\circ}$.",
      r"$AD=\dfrac{2\cdot6\cdot9\cdot\frac{\sqrt3}{2}}{15}"
      r"=\dfrac{18\sqrt3}{5}$."], r"$\dfrac{18\sqrt3}{5}$"),
33: ([B % (r"$AL$ --- bissektrisa, $AB=6$, $AC=12$, $AL=BL$.", r"$AL$."),
      r"$BL:LC=6:12=1:2$; $BL=t$, $LC=2t$, $AL=t$.",
      r"$t^2=6\cdot12-2t^2$: $3t^2=72$, $t=2\sqrt6$."], r"$2\sqrt6$"),
34: ([B % (r"$AL$ --- bissektrisa, $LC=AL$, $AB=10$, $AC=15$.", r"$AL$."),
      r"$BL:LC=2:3$; $BL=2s$, $LC=3s$, $AL=3s$.",
      r"$9s^2=150-6s^2$: $s^2=10$, $AL=3\sqrt{10}$."], r"$3\sqrt{10}$"),
35: ([B % (r"$AL$ --- bissektrisa, $AB=AL$, $BL=4$, $LC=6$.", r"$AL$."),
      r"$\dfrac{AB}{AC}=\dfrac{4}{6}$, demak $AC=\dfrac{3AB}{2}$.",
      r"$AB=AL=x$: $x^2=x\cdot\dfrac{3x}{2}-24$, $x^2=48$.",
      r"$AL=4\sqrt3$."], r"$4\sqrt3$"),
36: ([B % (r"$E$ --- bissektrisalar kesishish nuqtasi, $ED=4$, $DC=6$, "
           r"$BC=15$.", r"$BE$."),
      r"$BDC$ uchburchakda $CE$ --- $C$ burchak bissektrisasi.",
      r"$\dfrac{BE}{ED}=\dfrac{CB}{CD}=\dfrac{15}{6}$: "
      r"$BE=4\cdot\dfrac{15}{6}=10$."], r"$10$"),
37: ([B % (r"$E$ --- bissektrisalar kesishish nuqtasi, $BE=9$, $DC=4$, "
           r"$BC=12$.", r"$ED$."),
      r"$\dfrac{BE}{ED}=\dfrac{CB}{CD}=\dfrac{12}{4}=3$.",
      r"$ED=\dfrac{9}{3}=3$."], r"$3$"),
38: ([B % (r"$O$ --- bissektrisalar kesishish nuqtasi, $AB=8$, $AC=12$, "
           r"$BC=10$.", r"$\dfrac{AO}{OL}$."),
      r"$\dfrac{AO}{OL}=\dfrac{AB+AC}{BC}$.",
      r"$\dfrac{8+12}{10}=2$."], r"$2$"),
39: ([B % (r"$O$ --- bissektrisalar kesishish nuqtasi, $AB=9$, $AC=11$, "
           r"$BC=15$.", r"$\dfrac{AO}{OL}$."),
      r"$\dfrac{AO}{OL}=\dfrac{9+11}{15}=\dfrac{4}{3}$."],
     r"$\dfrac{4}{3}$"),
40: ([B % (r"$O$ --- bissektrisalar kesishish nuqtasi, $AB=18$, "
           r"$AC=30$, $BC=24$.", r"$\dfrac{AO}{OL}$."),
      r"$\dfrac{AO}{OL}=\dfrac{18+30}{24}=2$."], r"$2$"),
41: ([B % (r"$CE$ --- tashqi bissektrisa, $AC=10$, $CB=6$.",
           r"$\dfrac{BE}{AE}$."),
      r"Tashqi bissektrisa xossasi: "
      r"$\dfrac{BE}{AE}=\dfrac{CB}{CA}$.",
      r"$\dfrac{BE}{AE}=\dfrac{6}{10}=\dfrac{3}{5}$."],
     r"$\dfrac{3}{5}$"),
42: ([B % (r"$CE$ --- tashqi bissektrisa, $AC=9$, $CB=6$.",
           r"$\dfrac{BE}{AE}$."),
      r"$\dfrac{BE}{AE}=\dfrac{CB}{CA}$ (41-masaladagi kabi).",
      r"$\dfrac{BE}{AE}=\dfrac{6}{9}=\dfrac{2}{3}$."],
     r"$\dfrac{2}{3}$"),
43: ([B % (r"$CE$ --- tashqi bissektrisa, $AB=6$, $BE=9$.",
           r"$\dfrac{AC}{BC}$."),
      r"$AE=6+9=15$.",
      r"$\dfrac{AC}{BC}=\dfrac{AE}{BE}=\dfrac{15}{9}=\dfrac{5}{3}$."],
     r"$\dfrac{5}{3}$"),
44: ([B % (r"$CE$ --- tashqi bissektrisa, $AB=4$, $BE=8$.",
           r"$\dfrac{AC}{BC}$."),
      r"$AE=12$.",
      r"$\dfrac{AC}{BC}=\dfrac{12}{8}=\dfrac{3}{2}$."],
     r"$\dfrac{3}{2}$"),
45: ([B % (r"$CE$ --- tashqi bissektrisa, $AC=10$, $BC=8$, $BE=8$.",
           r"$AB$."),
      r"$\dfrac{AE}{BE}=\dfrac{CA}{CB}=\dfrac{10}{8}$: $AE=10$.",
      r"$AB=AE-BE=10-8=2$."], r"$2$"),
46: ([B % (r"$\angle DAB=\angle DCB=90^{\circ}$, $DB$ --- $\angle ADC$ "
           r"bissektrisasi, $AD=8$, $CB=6$.", r"$AB\cdot DC$."),
      r"$ADB$ va $CDB$ uchburchaklar teng ($DB$ umumiy, burchaklar "
      r"teng).",
      r"$DC=AD=8$, $AB=CB=6$.",
      r"$AB\cdot DC=6\cdot8=48$."], r"$48$"),
47: ([B % (r"$\angle ABC=90^{\circ}$, $AC$ --- $\angle BAD$ "
           r"bissektrisasi, $AB=5$, $BC=4$, $AD=8$.", r"$CD$."),
      r"$AC=\sqrt{25+16}=\sqrt{41}$, "
      r"$\cos\angle BAC=\dfrac{5}{\sqrt{41}}$.",
      r"$CD^2=41+64-2\sqrt{41}\cdot8\cdot\dfrac{5}{\sqrt{41}}=25$.",
      r"$CD=5$."], r"$5$"),
48: ([B % (r"$DC$ --- bissektrisa, $DE\perp AC$, $DE=5$, $EC=8$, "
           r"$BC=17$.", r"$BD$."),
      r"$D$ bissektrisada, demak $D$ dan $CB$ gacha masofa ham 5; "
      r"asos $F$ uchun $CF=CE=8$.",
      r"$BF=17-8=9$.",
      r"$BD=\sqrt{9^2+5^2}=\sqrt{106}$."], r"$\sqrt{106}$"),
49: ([B % (r"$AD$ --- bissektrisa, $AB=12$, $AC=15$.",
           r"$\dfrac{S_{ABD}}{S_{ADC}}$."),
      r"Balandlik umumiy: $\dfrac{S_{ABD}}{S_{ADC}}=\dfrac{BD}{DC}"
      r"=\dfrac{AB}{AC}$.",
      r"$\dfrac{12}{15}=\dfrac{4}{5}$."], r"$\dfrac{4}{5}$"),
50: ([B % (r"$AD$ --- bissektrisa, $AB=6$, $AC=8$.",
           r"$\dfrac{S_{ABD}}{S_{ADC}}$."),
      r"$\dfrac{6}{8}=\dfrac{3}{4}$."], r"$\dfrac{3}{4}$"),
51: ([B % (r"$AD$ --- bissektrisa, $AB=12$, $AC=16$, $S_{ABD}=36$.",
           r"$S_{ADC}$."),
      r"$\dfrac{S_{ABD}}{S_{ADC}}=\dfrac{12}{16}=\dfrac34$.",
      r"$S_{ADC}=\dfrac{36\cdot4}{3}=48$."], r"$48$"),
52: ([B % (r"$AD$ --- bissektrisa, $AB=10$, $AC=18$, "
           r"$S_{ADC}-S_{ADB}=20$.", r"$S_{ADB}$."),
      r"$S_{ADB}:S_{ADC}=10:18=5:9$; $S_{ADB}=5k$, $S_{ADC}=9k$.",
      r"$4k=20$, $k=5$, $S_{ADB}=25$."], r"$25$"),
53: ([B % (r"$\angle CAD=\angle DAB=45^{\circ}$, $CA=10$, $AB=15$.",
           r"$S_{CAD}$."),
      r"$\angle A=90^{\circ}$, $S_{ABC}=\dfrac12\cdot10\cdot15=75$.",
      r"$\dfrac{S_{CAD}}{S_{DAB}}=\dfrac{CA}{AB}=\dfrac{10}{15}$: "
      r"$S_{CAD}=75\cdot\dfrac{2}{5}=30$."], r"$30$"),
54: ([B % (r"$\angle CAD=\angle DAB=45^{\circ}$, $CA=15$, $AB=30$.",
           r"$S_{CAD}$."),
      r"$S_{ABC}=\dfrac12\cdot15\cdot30=225$.",
      r"$S_{CAD}=225\cdot\dfrac{15}{45}=75$."], r"$75$"),
55: ([B % (r"$AD$ --- bissektrisa, $\angle ABD=90^{\circ}$, $AC=15$, "
           r"$BD=4$.", r"$S_{ADC}$."),
      r"$\tg\angle BAD=\dfrac{4}{AB}$, "
      r"$\cos\angle BAC=\dfrac{AB}{15}$ va "
      r"$\angle BAC=2\angle BAD$.",
      r"$\dfrac{AB^2-16}{AB^2+16}=\dfrac{AB}{15}$: $AB=12$.",
      r"$BC=\sqrt{225-144}=9$, $DC=5$, "
      r"$S_{ADC}=\dfrac12\cdot5\cdot12=30$."], r"$30$"),
56: ([B % (r"$AD$ --- bissektrisa, $\angle ABD=90^{\circ}$, "
           r"$\angle BAD=30^{\circ}$, $AB=4\sqrt3$.", r"$S_{ADC}$."),
      r"$BD=4\sqrt3\cdot\tg30^{\circ}=4$; "
      r"$\angle BAC=60^{\circ}$, $BC=4\sqrt3\cdot\tg60^{\circ}=12$.",
      r"$DC=12-4=8$.",
      r"$S_{ADC}=\dfrac12\cdot8\cdot4\sqrt3=16\sqrt3$."],
     r"$16\sqrt3$"),
57: ([B % (r"$AB=AC=10$, $BC=12$, $O$ --- ichki markaz.", r"$S_{AOC}$."),
      r"$h=\sqrt{100-36}=8$, $S_{ABC}=\dfrac12\cdot12\cdot8=48$.",
      r"$S_{BOC}:S_{AOC}:S_{AOB}=BC:AC:AB=12:10:10$.",
      r"$S_{AOC}=48\cdot\dfrac{10}{32}=15$."], r"$15$"),
58: ([B % (r"$AB=AC=13$, $BC=10$, $O$ --- ichki markaz.", r"$S_{AOC}$."),
      r"$h=\sqrt{169-25}=12$, $S_{ABC}=60$.",
      r"$S_{AOC}=60\cdot\dfrac{13}{36}=\dfrac{65}{3}$."],
     r"$\dfrac{65}{3}$"),
59: ([B % (r"$BD$ --- bissektrisa, $AB=6$, $BC=9$.", r"$AD:DC$."),
      X,
      r"$AD:DC=6:9=2:3$."], r"$2:3$"),
60: ([B % (r"$BD$ --- bissektrisa, $AB=8$, $AD=6$, $BC=16$.", r"$CD$."),
      r"$\dfrac{6}{CD}=\dfrac{8}{16}$.",
      r"$CD=12$."], r"$12$"),
61: ([B % (r"$AB=2BC$, $AC=15$, $BD$ --- bissektrisa.", r"$AD$."),
      r"$\dfrac{AD}{DC}=\dfrac{AB}{BC}=2$, ya'ni $AC$ 3 ta bo'lak.",
      r"$AD=\dfrac{15\cdot2}{3}=10$."], r"$10$"),
62: ([B % (r"$AB=BC+4$, $BD$ --- bissektrisa, $AD=8$, $CD=6$.",
           r"$P_{ABC}$."),
      r"$\dfrac{AB}{BC}=\dfrac{8}{6}=\dfrac43$: $AB=4k$, $BC=3k$, "
      r"$k=4$.",
      r"$AB=16$, $BC=12$, $AC=14$, $P=42$."], r"$42$"),
63: ([B % (r"To'g'ri burchakli uchburchak, o'tkir burchak "
           r"bissektrisasi katetni 5 va 13 ga bo'ladi.", r"$P$."),
      r"$\dfrac{AB}{AC}=\dfrac{5}{13}$, $BC=18$.",
      r"$\dfrac{25AC^2}{169}+324=AC^2$: $AC=19{,}5$, $AB=7{,}5$.",
      r"$P=7{,}5+18+19{,}5=45$."], r"$45$"),
64: ([B % (r"Teng yonli uchburchak, asosi 16, yon tomoni 10.",
           r"asosga tushirilgan bissektrisa."),
      r"Teng yonli uchburchakda asosga tushirilgan bissektrisa ---"
      r" balandlik va mediana.",
      r"$l=\sqrt{10^2-8^2}=6$."], r"$6$"),
65: ([B % (r"$AB=6$, $BC=4$, $\angle ABC=120^{\circ}$.",
           r"$B$ dan chiqqan bissektrisa."),
      r"$l=\dfrac{2ab\cos\frac{\beta}{2}}{a+b}$, "
      r"$\cos60^{\circ}=\dfrac12$.",
      r"$l=\dfrac{2\cdot6\cdot4\cdot\frac12}{10}=2{,}4$."],
     r"$2{,}4$"),
66: ([B % (r"$AB=15$, $BC=12$, $BD$ --- bissektrisa, $CD=8$.", r"$BD$."),
      r"$\dfrac{AD}{8}=\dfrac{15}{12}$: $AD=10$, $AC=18$.",
      r"$BD^2=15\cdot12-10\cdot8=100$, $BD=10$."], r"$10$"),
67: ([B % (r"Tomonlari 12, 14, 16.", r"14 tomonga bissektrisa."),
      r"Bo'laklar $12:16=3:4$: $6$ va $8$.",
      r"$l^2=12\cdot16-6\cdot8=144$, $l=12$."], r"$12$"),
68: ([B % (r"$AB=18$, $AC=24$, $BC=21$.", r"$A$ dan bissektrisa."),
      r"$BD=\dfrac{21\cdot18}{42}=9$, $DC=12$.",
      r"$l^2=18\cdot24-9\cdot12=324$, $l=18$."], r"$18$"),
69: ([B % (r"$AB=12$, $AC=10$, $BC=18$, $I$ --- ichki markaz.",
           r"$BI:ID$."),
      r"$\dfrac{BI}{ID}=\dfrac{AB+BC}{AC}$.",
      r"$\dfrac{12+18}{10}=3$."], r"$3$"),
70: ([B % (r"$AC=16$, $BC=12$, $CD$ --- bissektrisa.",
           r"$S_{ACD}:S_{BCD}$."),
      r"$\dfrac{S_{ACD}}{S_{BCD}}=\dfrac{AD}{DB}=\dfrac{AC}{BC}$.",
      r"$\dfrac{16}{12}=4:3$."], r"$4:3$"),
71: ([B % (r"$P=40$, $CD$ --- bissektrisa, $AD=4$, $DB=6$.",
           r"$S_{ABC}$."),
      r"$\dfrac{CA}{CB}=\dfrac46=\dfrac23$: $CA=2t$, $CB=3t$, "
      r"$AB=10$.",
      r"$10+5t=40$: $t=6$, tomonlar $10,\ 12,\ 18$.",
      G,
      r"$S=\sqrt{20\cdot10\cdot8\cdot2}=40\sqrt2$."], r"$40\sqrt2$"),
72: ([B % (r"$AD$ --- bissektrisa, $BD=5$, $DC=8$.",
           r"$P$ ning eng katta va eng kichik butun qiymati."),
      r"$AB=5k$, $AC=8k$, $BC=13$; uchburchak tengsizligi: "
      r"$3k<13$ va $13k>13$, ya'ni $1<k<\dfrac{13}{3}$.",
      r"$P=13+13k$, demak $26<P<69\tfrac13$.",
      r"$P_{max}=69$, $P_{min}=27$."],
     r"$P_{max}=69;\ P_{min}=27$"),
73: ([B % (r"To'g'ri burchakli uchburchak, bissektrisa katetni 8 va "
           r"10 ga bo'ladi.", r"ikkinchi bissektrisa uzunligi."),
      r"$\dfrac{8}{10}=\dfrac{AC}{AB}$, $BC=18$: "
      r"$AC=24$, $AB=30$.",
      r"Ikkinchi bissektrisa $AC$ ni $30:18=5:3$ bo'ladi: "
      r"$AE=15$, $EC=9$.",
      r"$l^2=30\cdot18-15\cdot9=405$, $l=9\sqrt5$."], r"$9\sqrt5$"),
74: ([B % (r"To'g'ri burchakli uchburchak, $I$ --- ichki markaz, "
           r"$BI=\sqrt6$, $CI=\sqrt{12}$.", r"$BC$."),
      r"$\angle BIC=90^{\circ}+\dfrac{\angle A}{2}=135^{\circ}$.",
      r"$BC^2=6+12-2\sqrt6\sqrt{12}\cos135^{\circ}=18+12=30$.",
      r"$BC=\sqrt{30}$."], r"$\sqrt{30}$"),
75: ([B % (r"$AD$ --- bissektrisa, $AD=8$, $AB=15$, $AC=12$.", r"$BC$."),
      r"$BD:DC=15:12=5:4$: $BD=5m$, $DC=4m$, $BC=9m$.",
      r"$64=180-20m^2$: $m^2=\dfrac{29}{5}$.",
      r"$BC=9\sqrt{\dfrac{29}{5}}=\dfrac{9\sqrt{145}}{5}$."],
     r"$\dfrac{9\sqrt{145}}{5}$"),
76: ([B % (r"$AB=6$, $AC=8$, $BC=7$.", r"$A$ dan ichki markazgacha "
           r"masofa."),
      r"$p=10{,}5$, $S=\dfrac{21\sqrt{15}}{4}$, "
      r"$r=\dfrac{S}{p}=\dfrac{\sqrt{15}}{2}$.",
      r"$\cos A=\dfrac{36+64-49}{96}=\dfrac{17}{32}$, "
      r"$\sin\dfrac{A}{2}=\dfrac{\sqrt{15}}{8}$.",
      r"$AI=\dfrac{r}{\sin\frac{A}{2}}=4$."], r"$4$"),
77: ([B % (r"$CE$ --- bissektrisa, $AE=10$, $EB=15$, $CE=24$.",
           r"$S_{ABC}$."),
      r"$\dfrac{CA}{CB}=\dfrac{10}{15}$: $CA=2t$, $CB=3t$.",
      r"$CE^2=CA\cdot CB-AE\cdot EB$: $576=6t^2-150$, $t=11$.",
      r"Tomonlar $22,\ 33,\ 25$; $p=40$.",
      r"$S=\sqrt{40\cdot18\cdot7\cdot15}=60\sqrt{21}$."],
     r"$60\sqrt{21}$"),
78: ([B % (r"$\angle C=90^{\circ}$, $CD$ --- bissektrisa, "
           r"$\angle DBC=30^{\circ}$, $BC=\sqrt3$.", r"$AD$."),
      r"$\angle BCD=45^{\circ}$, $\angle BDC=105^{\circ}$, "
      r"$\angle A=60^{\circ}$, $\angle ADC=75^{\circ}$.",
      r"$CD=\dfrac{\sqrt3\sin30^{\circ}}{\sin105^{\circ}}"
      r"=\dfrac{3\sqrt2-\sqrt6}{2}$.",
      r"$AD=CD\cdot\dfrac{\sin45^{\circ}}{\sin60^{\circ}}"
      r"=\sqrt3-1$."], r"$\sqrt3-1$"),
79: ([B % (r"To'g'ri burchakdan chiqqan bissektrisa gipotenuzani "
           r"$3:5$ bo'ladi.", r"balandlik bo'lgan nisbat."),
      r"Bissektrisa nisbati katetlar nisbatiga teng: $b:a=3:5$.",
      r"Balandlik gipotenuzani katetlar kvadratlari nisbatida "
      r"bo'ladi.",
      r"$b^2:a^2=9:25$."], r"$9:25$"),
80: ([B % (r"$AB=12$, $AC=9$, $C$ dan bissektrisaga perpendikulyar "
           r"$AB$ ni $D$ da kesadi.", r"$BD$."),
      r"Bissektrisa $AC$ va $AD$ ni tenglaydi (perpendikulyar unga "
      r"nisbatan simmetriya beradi): $AD=AC=9$.",
      r"$BD=12-9=3$."], r"$3$"),
81: ([B % (r"$AB=AC$, $\angle BAC=36^{\circ}$, $BD$ --- bissektrisa, "
           r"$AD=1$.", r"$BC$."),
      r"$\angle B=\angle C=72^{\circ}$, $\angle ABD=36^{\circ}$, "
      r"demak $BD=AD=1$.",
      r"$\angle BDC=180^{\circ}-36^{\circ}-72^{\circ}=72^{\circ}$, "
      r"demak $BC=BD$.",
      r"$BC=1$."], r"$1$"),
82: ([B % (r"$P_{ABCD}=35$, $AY=XY=XC-1=2$.", r"$3AB+2CD$."),
      r"$AY=2$, $XY=2$, $XC=3$, demak $AC=7$, $AX=4$.",
      r"$\dfrac{DA}{DC}=\dfrac{AX}{XC}=\dfrac43$, "
      r"$\dfrac{BA}{BC}=\dfrac{AY}{YC}=\dfrac25$.",
      r"$DA=4m$, $DC=3m$, $AB=2n$, $BC=5n$: $7m+7n=35$, $m+n=5$.",
      r"$3AB+2CD=6n+6m=30$."], r"$30$"),
83: ([B % (r"$P_{ABC}=63$, $AE$ --- bissektrisa, $P_{ABE}=45$, "
           r"$P_{AEC}=54$.", r"tomonlar."),
      r"Yig'indi: $63+2AE=99$, $AE=18$.",
      r"$AB+BE=27$, $AC+CE=36$, demak $AB:AC=3:4$: $AB=3k$, $AC=4k$.",
      r"$AE^2=AB\cdot AC-BE\cdot EC$: $k^2-(9-k)^2=27$, $k=6$.",
      r"$AB=18$, $AC=24$, $BC=21$."], r"$18;21;24$"),
84: ([B % (r"$I$ --- ichki markaz, $S_{BIC}=10$, $S_{ABIC}=16$, "
           r"$P=39$.", r"$BC$."),
      r"$S_{ABC}=16+10=26$ va $S_{ABC}=\dfrac{P\cdot r}{2}$: "
      r"$r=\dfrac{4}{3}$.",
      r"$S_{BIC}=\dfrac12\cdot BC\cdot r=10$.",
      r"$BC=15$."], r"$15$"),
85: ([B % (r"$AB=20$, $AC=13$, $BC=21$, $M$ --- mediana asosi, "
           r"$D$ --- bissektrisa asosi, $I$ --- ichki markaz.",
           r"$S_{IDM}$."),
      r"$BD=\dfrac{21\cdot20}{33}=\dfrac{140}{11}$, $BM=10{,}5$: "
      r"$DM=\dfrac{49}{22}$.",
      r"$p=27$, $S=126$, $r=\dfrac{126}{27}=\dfrac{14}{3}$.",
      r"$S_{IDM}=\dfrac12\cdot\dfrac{49}{22}\cdot\dfrac{14}{3}"
      r"=\dfrac{343}{66}$."], r"$\dfrac{343}{66}$"),
}


class _Moslik:
    """re.Match ga o'xshash sodda natija."""

    def __init__(self, matn, bosh, oxir):
        self._matn, self._bosh, self._oxir = matn, bosh, oxir

    def group(self, n=0):
        return self._matn

    def start(self):
        return self._bosh


def _makros_chizma(tana):
    """`\\chizma{\\makros{...}{...}}` ni qavslarni sanab ajratadi."""
    belgi = "\\chizma{"
    i = tana.find(belgi)
    if i < 0:
        return None
    j = i + len(belgi)
    if j >= len(tana) or tana[j] != "\\":
        return None
    daraja, k = 1, j
    while k < len(tana) and daraja:
        if tana[k] == "{":
            daraja += 1
        elif tana[k] == "}":
            daraja -= 1
            if daraja == 0:
                break
        k += 1
    return _Moslik(tana[j:k], i, k + 1)


def asldan_oqi():
    s = ASL.read_text(encoding="utf-8")
    s = s.split("JAVOBLAR")[0]
    natija = []
    for m in re.finditer(
            r"\\masala\{(\d+)\}(.*?)(?=\\masala\{|\\end\{multicols\}|\Z)",
            s, re.S):
        n = int(m.group(1))
        tana = m.group(2)
        chizma = None
        c = re.search(
            r"\\chizma\{(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})\}",
            tana, re.S)
        if c is None:
            c = _makros_chizma(tana)
        if c:
            chizma = c.group(1).strip()
            tana = tana[:c.start()]
        tana = re.sub(r"(?<!\\)%.*", "", tana)
        tana = re.sub(r"\{\\color\{brand\}.*", "", tana, flags=re.S)
        tana = re.sub(r"\\vspace\{[^}]*\}", "", tana)
        natija.append((n, " ".join(tana.split()), chizma))
    return natija


def yoz(baza=BAZA, tekshir=False) -> dict:
    misollar = asldan_oqi()
    for nom, jadval in (("yechim", YECHIMLAR), ("usul", USUL)):
        yoq = [n for n, *_ in misollar if n not in jadval]
        if yoq:
            raise SystemExit("XATO: %si yo'q masalalar: %s" % (nom, yoq))

    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT id, "order", topic_id, section_no FROM method_types '
            "WHERE subtopic_id=?", (SUBTOPIC,))}
        yoq = sorted({USUL[n] for n, *_ in misollar} - set(usullar))
        if yoq:
            raise SystemExit("XATO: bazada yo'q usul tartiblari: %s" % yoq)

        yol = YECHIM
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": usullar[1]["topic_id"], "yechimlar": {}})

        qoshildi = yangilandi = 0
        for n, matn, chizma in misollar:
            u = usullar[USUL[n]]
            tana = matn + ("\n\\shakl{%s}" % chizma if chizma else "")
            kalit = "idcgeo-b8-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 8-bob, %d-masala" % n)
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if tekshir:
                yangilandi += 1 if bor else 0
                qoshildi += 0 if bor else 1
                continue
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, source_number=?, difficulty_ball=?, "
                    "difficulty_level=?, answer_key=?, answer_explanation=?, "
                    "stem_text=?, latex_body=?, figure_kind=?, section_no=?, "
                    "topic_id=?, subtopic_id=?, method_type_id=?, source_ref=? "
                    "WHERE id=?", maydon + (bor["id"],))
                yech["yechimlar"][str(bor["id"])] = qadam
                yangilandi += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_book, source_kind, source_number,
                 difficulty_ball, difficulty_level, answer_key,
                 answer_explanation, stem_text, latex_body, figure_kind,
                 section_no, topic_id, subtopic_id, method_type_id, source_ref,
                 source_page, options_json, qc_visual, qc_answer, qc_classify,
                 status, created_at, dedup_key, priority, used_count,
                 classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        0, NULL, 'pass','pass','pass','qc_passed',
                        datetime('now'), ?, 2, 0, 'IDC 8-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 94 AND 107 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b8-%')",
            (SUBTOPIC, KITOB))]
        if not tekshir:
            for i in eski:
                db.execute("UPDATE question_bank_v2 SET status=? WHERE id=?",
                           ("superseded_kitob", i))
            db.commit()
            yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1),
                           "utf-8")
        return {"jami": len(misollar), "qoshildi": qoshildi,
                "yangilandi": yangilandi, "eskisi": len(eski),
                "chizmali": sum(1 for m in misollar if m[2])}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 7-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b8kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
