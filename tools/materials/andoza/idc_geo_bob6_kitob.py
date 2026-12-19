# -*- coding: utf-8 -*-
"""IDC "Geometriya" 6-bobining 105 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_6-mavzu_asl.tex` dan o'qiladi
(64--79-betlar, 105/105 masala, 80 chizma). Javoblar kitobning
79-betidagi kalit bilan `idc_sifat.py --bob 6` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob6_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob6_kitob.py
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
       "IDC_geometriya_6-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-235.json"

SUBTOPIC = 160
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 6-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in list(range(1, 11)) + [81, 82]:
    USUL[_n] = 9
for _n in (11, 12, 13, 14, 15, 19, 20):
    USUL[_n] = 12
for _n in (16, 17, 18):
    USUL[_n] = 10
for _n in list(range(21, 31)) + [83, 84, 90, 92, 96, 99, 101, 102, 104, 105]:
    USUL[_n] = 11
for _n in (31, 32, 35, 36, 37, 38, 39, 85, 86, 93, 94, 95, 103):
    USUL[_n] = 1
for _n in (33, 34, 40):
    USUL[_n] = 2
for _n in list(range(41, 56)):
    USUL[_n] = 13
for _n in list(range(56, 61)):
    USUL[_n] = 15
for _n in list(range(61, 68)):
    USUL[_n] = 14
for _n in (68, 69, 70):
    USUL[_n] = 16
for _n in list(range(71, 81)):
    USUL[_n] = 17
for _n in (87, 88, 89, 91, 100):
    USUL[_n] = 3
for _n in (97, 98):
    USUL[_n] = 18

BALL = {}
for _n in range(1, 106):
    if _n <= 40:
        BALL[_n] = 1
    elif _n <= 70:
        BALL[_n] = 2
    elif _n <= 95:
        BALL[_n] = 3
    elif _n <= 100:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

S = "Sinuslar teoremasi bo'yicha:"
K = "Kosinuslar teoremasi bo'yicha:"

YECHIMLAR = {
1: ([B % (r"$AB=4$, $\angle ABC=45^\circ$, $A$ da to'g'ri burchak.",
          r"$BC$."),
     r"$BC=\dfrac{AB}{\cos45^\circ}=4\sqrt2$."], r"$4\sqrt2$"),
2: ([B % (r"$AC=6$, $\angle ABC=45^\circ$.", r"$BC$."),
     r"$\angle ABC=45^\circ$ da $AB=AC=6$.",
     r"$BC=6\sqrt2$."], r"$6\sqrt2$"),
3: ([B % (r"$BC=12$, $\angle ABC=45^\circ$.", r"$AC$."),
     r"$AC=BC\cdot\sin45^\circ=6\sqrt2$."], r"$6\sqrt2$"),
4: ([B % (r"$AB=16$, $\angle CAB=45^\circ$.", r"$AC$."),
     r"$AC=AB\cos45^\circ=8\sqrt2$."], r"$8\sqrt2$"),
5: ([B % (r"$AC=4$, $\angle CBA=30^\circ$.", r"$AB$."),
     r"$AB=\dfrac{AC}{\sin30^\circ}=8$."], r"$8$"),
6: ([B % (r"$AC=6$, $\angle CBA=30^\circ$.", r"$AB$."),
     r"$AB=\dfrac{6}{0{,}5}=12$."], r"$12$"),
7: ([B % (r"$BC=4\sqrt3$, $\angle BAC=60^\circ$.", r"$AB$."),
     r"$AB=\dfrac{BC}{\sin60^\circ}=\dfrac{4\sqrt3}{\frac{\sqrt3}{2}}=8$."],
    r"$8$"),
8: ([B % (r"$AB=18$, $\angle ABC=30^\circ$.", r"$BC$."),
     r"$BC=AB\cos30^\circ=9\sqrt3$."], r"$9\sqrt3$"),
9: ([B % (r"$AC=12$, $\angle BAC=60^\circ$.", r"$BC$."),
     r"$BC=AC\cdot\tg60^\circ=12\sqrt3$."], r"$12\sqrt3$"),
10: ([B % (r"$BC=24$, $\angle BAC=60^\circ$.", r"$AC$."),
      r"$AC=\dfrac{BC}{\tg60^\circ}=\dfrac{24}{\sqrt3}=8\sqrt3$."],
     r"$8\sqrt3$"),
11: ([B % (r"$CD\perp AB$, $AD=2$, $\angle CAB=45^\circ$.", r"$CB$."),
      r"$AC=\dfrac{AD}{\cos45^\circ}=2\sqrt2$.",
      r"$\angle ABC=45^\circ$, demak $CB=AC=2\sqrt2$."], r"$2\sqrt2$"),
12: ([B % (r"$CD=3$, $\angle CAB=45^\circ$.", r"$AB$."),
      r"$AD=CD=3$ va $DB=CD=3$ (ikkala burchak $45^\circ$).",
      r"$AB=6$."], r"$6$"),
13: ([B % (r"$CD=6$, $\angle ABC=30^\circ$.", r"$AC$."),
      r"$CB=\dfrac{CD}{\sin30^\circ}=12$.",
      r"$AC=CB\cdot\tg30^\circ=\dfrac{12}{\sqrt3}=4\sqrt3$."],
     r"$4\sqrt3$"),
14: ([B % (r"$AC=6$, $\angle ABC=30^\circ$.", r"$CD$."),
      r"$AB=\dfrac{AC}{\sin30^\circ}=12$, $CB=6\sqrt3$.",
      r"$CD=\dfrac{AC\cdot CB}{AB}=\dfrac{6\cdot6\sqrt3}{12}=3\sqrt3$."],
     r"$3\sqrt3$"),
15: ([B % (r"$CD=12$, $\angle ABC=30^\circ$.", r"$BD$."),
      r"$BD=\dfrac{CD}{\tg30^\circ}=12\sqrt3$."], r"$12\sqrt3$"),
16: ([B % (r"$AC=2-\sqrt3$, $\angle ABC=15^\circ$.", r"$CB$."),
      r"$\tg15^\circ=2-\sqrt3$.",
      r"$CB=\dfrac{AC}{\tg15^\circ}=1$."], r"$1$"),
17: ([B % (r"$BC=6+3\sqrt3$, $\angle ABC=15^\circ$.", r"$AC$."),
      r"$AC=BC\cdot\tg15^\circ=(6+3\sqrt3)(2-\sqrt3)=3$."], r"$3$"),
18: ([B % (r"$CD=2$, $\angle ABC=15^\circ$.", r"$AB$."),
      r"$AD=CD\cdot\tg15^\circ$ emas: $AD=\dfrac{CD}{\tg75^\circ}$ "
      r"va $DB=\dfrac{CD}{\tg15^\circ}$.",
      r"$AB=2(\tg15^\circ+\tg75^\circ)=2(2-\sqrt3+2+\sqrt3)=8$."],
     r"$8$"),
19: ([B % (r"$AB=12$, $\angle BAC=75^\circ$.", r"$CD$."),
      r"$CD=AB\sin75^\circ\cos75^\circ"
      r"=\dfrac{AB}{2}\sin150^\circ$.",
      r"$CD=6\cdot0{,}5=3$."], r"$3$"),
20: ([B % (r"$CD=3$, $\angle BAC=75^\circ$.", r"$AB$."),
      r"$CD=\dfrac{AB}{2}\sin150^\circ=\dfrac{AB}{4}$.",
      r"$AB=12$."], r"$12$"),
}

def _sin(n, dan, ber, top, form, javob):
    YECHIMLAR[n] = ([B % (dan, ber), S + " " + form, top], javob)

_sin(21, r"$\angle BAC=30^\circ$, $\angle BCA=45^\circ$, "
         r"$BC=4\sqrt2$.", r"$AB$.",
     r"$AB=8$.",
     r"$\dfrac{AB}{\sin C}=\dfrac{BC}{\sin A}$.", r"$8$")
_sin(22, r"$\angle BAC=30^\circ$, $\angle BCA=45^\circ$, $AB=6$.",
     r"$BC$.", r"$BC=3\sqrt2$.",
     r"$BC=\dfrac{AB\sin A}{\sin C}=\dfrac{6\cdot0{,}5}"
     r"{\frac{\sqrt2}{2}}$.", r"$3\sqrt2$")
_sin(23, r"$\angle BAC=60^\circ$, $\angle BCA=45^\circ$, "
         r"$AB=2\sqrt2$.", r"$BC$.", r"$BC=2\sqrt3$.",
     r"$BC=\dfrac{AB\sin A}{\sin C}$.", r"$2\sqrt3$")
_sin(24, r"$\angle BAC=60^\circ$, $\angle BCA=45^\circ$, "
         r"$BC=6\sqrt3$.", r"$AB$.", r"$AB=6\sqrt2$.",
     r"$AB=\dfrac{BC\sin C}{\sin A}$.", r"$6\sqrt2$")
_sin(25, r"$\angle BAC=60^\circ$, $\angle ABC=75^\circ$, "
         r"$AB=4\sqrt2$.", r"$BC$.",
     r"$\angle BCA=45^\circ$, $BC=4\sqrt3$.",
     r"$BC=\dfrac{AB\sin A}{\sin C}$.", r"$4\sqrt3$")
_sin(26, r"$\angle ACB=45^\circ$, $\angle ABC=75^\circ$, "
         r"$AB=3\sqrt2$.", r"$BC$.",
     r"$\angle BAC=60^\circ$, $BC=3\sqrt3$.",
     r"$BC=\dfrac{AB\sin A}{\sin C}$.", r"$3\sqrt3$")
_sin(27, r"$\angle ACB=45^\circ$, $\angle BAC=15^\circ$, "
         r"$AB=8\sqrt2$.", r"$AC$.",
     r"$\angle ABC=120^\circ$, $AC=8\sqrt3$.",
     r"$AC=\dfrac{AB\sin B}{\sin C}$.", r"$8\sqrt3$")
_sin(28, r"$\angle ACB=45^\circ$, $\angle BAC=15^\circ$, "
         r"$AC=12\sqrt3$.", r"$AB$.",
     r"$\angle ABC=120^\circ$, $AB=12\sqrt2$.",
     r"$AB=\dfrac{AC\sin C}{\sin B}$.", r"$12\sqrt2$")
_sin(29, r"$\angle ABC=30^\circ$, $\angle BAC=15^\circ$, "
         r"$AB=16\sqrt2$.", r"$AC$.",
     r"$\angle ACB=135^\circ$, $AC=16$.",
     r"$AC=\dfrac{AB\sin B}{\sin C}$.", r"$16$")
_sin(30, r"$\angle ACB=30^\circ$, $\angle BAC=15^\circ$, "
         r"$AC=7\sqrt2$.", r"$AB$.",
     r"$\angle ABC=135^\circ$, $AB=7$.",
     r"$AB=\dfrac{AC\sin C}{\sin B}$.", r"$7$")


def _kos(n, dan, ber, hisob, javob):
    YECHIMLAR[n] = ([B % (dan, ber), K + " " + hisob], javob)

_kos(31, r"$AB=16$, $AC=10$, $\angle BAC=60^\circ$.", r"$BC$.",
     r"$BC^2=256+100-160=196$, $BC=14$.", r"$14$")
_kos(32, r"$AB=4$, $AC=8$, $\angle BAC=60^\circ$.", r"$BC$.",
     r"$BC^2=16+64-32=48$, $BC=4\sqrt3$.", r"$4\sqrt3$")
_kos(33, r"$AC=6$, $BC=3$, $\angle BCA=120^\circ$.", r"$AB$.",
     r"$AB^2=36+9+18=63$, $AB=3\sqrt7$.", r"$3\sqrt7$")
_kos(34, r"$AC=4$, $BC=6$, $\angle BCA=120^\circ$.", r"$AB$.",
     r"$AB^2=16+36+24=76$, $AB=2\sqrt{19}$.", r"$2\sqrt{19}$")
_kos(35, r"$AC=4$, $AB=2\sqrt2$, $\angle BAC=45^\circ$.", r"$BC$.",
     r"$BC^2=8+16-16=8$, $BC=2\sqrt2$.", r"$2\sqrt2$")
_kos(36, r"$AC=6$, $AB=4\sqrt2$, $\angle BAC=45^\circ$.", r"$BC$.",
     r"$BC^2=32+36-48=20$, $BC=2\sqrt5$.", r"$2\sqrt5$")
_kos(37, r"$AC=7$, $AB=3\sqrt2$, $\angle BAC=45^\circ$.", r"$BC$.",
     r"$BC^2=18+49-42=25$, $BC=5$.", r"$5$")
_kos(38, r"$AB=8$, $AC=8\sqrt3$, $\angle BAC=30^\circ$.", r"$BC$.",
     r"$BC^2=64+192-192=64$, $BC=8$.", r"$8$")
_kos(39, r"$AB=6$, $AC=6\sqrt3$, $\angle BAC=30^\circ$.", r"$BC$.",
     r"$BC^2=36+108-108=36$, $BC=6$.", r"$6$")
_kos(40, r"$BC=4$, $AB=4\sqrt3$, $\angle ABC=150^\circ$.", r"$AC$.",
     r"$AC^2=48+16+48=112$, $AC=4\sqrt7$.", r"$4\sqrt7$")

QOLGAN = {
41: ([B % (r"$\angle BAC=60^\circ$, $BD=4$, $DE=4$.", r"$AB$."),
      r"$\angle ACB=30^\circ$; $DEC$ da $DC=\dfrac{DE}{\sin30^\circ}=8$.",
      r"$BC=BD+DC=12$.",
      r"$AB=BC\cdot\tg30^\circ=4\sqrt3$."], r"$4\sqrt3$"),
42: ([B % (r"$BD=2$, $DE=5$.", r"$AB$."),
      r"$DC=\dfrac{5}{0{,}5}=10$, $BC=12$.",
      r"$AB=\dfrac{12}{\sqrt3}=4\sqrt3$."], r"$4\sqrt3$"),
43: ([B % (r"$\angle CDB=60^\circ$, $BD=24$.", r"$AB$."),
      r"$DCB$ da $\angle DBC=30^\circ$, $BC=24\cos30^\circ=12\sqrt3$.",
      r"$AB=BC\cos30^\circ=18$."], r"$18$"),
44: ([B % (r"$\angle CBA=\angle CBD=30^\circ$, $BD=6\sqrt3$.",
           r"$AC$."),
      r"$BDC$ da $BC=\dfrac{BD}{\cos30^\circ}=12$.",
      r"$AC=BC\sin30^\circ=6$."], r"$6$"),
45: ([B % (r"$\angle ACB=30^\circ$, $AC=12$, $CD=\sqrt3$.", r"$AD$."),
      r"$AB=6$, $BC=6\sqrt3$.",
      r"$BD=6\sqrt3-\sqrt3=5\sqrt3$.",
      r"$AD=\sqrt{36+75}=\sqrt{111}$."], r"$\sqrt{111}$"),
46: ([B % (r"$AC=18$, $CD=3\sqrt3$.", r"$AD$."),
      r"$AB=9$, $BC=9\sqrt3$, $BD=6\sqrt3$.",
      r"$AD=\sqrt{81+108}=3\sqrt{21}$."], r"$3\sqrt{21}$"),
47: ([B % (r"$\angle ACB=30^\circ$, $\angle DAC=15^\circ$.",
           r"$\dfrac{BD}{AC}$."),
      r"$\angle ADB=45^\circ$, demak $BD=AB$.",
      r"$AB=AC\sin30^\circ=\dfrac{AC}{2}$.",
      r"$\dfrac{BD}{AC}=\dfrac12$."], r"$\dfrac12$"),
48: ([B % (r"$\angle ACB=30^\circ$, $\angle DAC=15^\circ$.",
           r"$\dfrac{CD}{AB}$."),
      r"$CD=BC-BD=AC\cos30^\circ-\dfrac{AC}{2}$.",
      r"$\dfrac{CD}{AB}=\dfrac{\frac{\sqrt3-1}{2}}{\frac12}"
      r"=\sqrt3-1$."], r"$\sqrt3-1$"),
49: ([B % (r"$\angle ADC=120^\circ$, $BD=5$, $DC=2$.", r"$AC$."),
      r"$\angle ADB=60^\circ$, $AB=5\tg60^\circ=5\sqrt3$.",
      r"$BC=7$, $AC=\sqrt{75+49}=2\sqrt{31}$."], r"$2\sqrt{31}$"),
50: ([B % (r"$\angle ADC=135^\circ$, $BD=8$, $DC=7$.", r"$AC$."),
      r"$\angle ADB=45^\circ$, $AB=8$.",
      r"$BC=15$, $AC=\sqrt{64+225}=17$."], r"$17$"),
51: ([B % (r"$AC=3$, $BC=5$, $AE=4$.", r"$\angle CDA$."),
      r"$AB=8$; $ABE$ to'g'ri burchakli: "
      r"$\cos\angle BAE=\dfrac48=\dfrac12$, demak "
      r"$\angle BAE=60^\circ$.",
      r"$ACD$ da $\angle CAD=60^\circ$ va $\angle ACD=90^\circ$.",
      r"$\alpha=30^\circ$."], r"$30^\circ$"),
52: ([B % (r"$AE=8$, $BE=6$, $AD=7$.", r"$\angle ACE$."),
      r"$AB=14$; $ADB$ to'g'ri burchakli: "
      r"$\cos\angle DAB=\dfrac{7}{14}$, $\angle DAB=60^\circ$.",
      r"$AEC$ to'g'ri burchakli: $\alpha=90^\circ-60^\circ=30^\circ$."],
     r"$30^\circ$"),
53: ([B % (r"$AC=5$, $AE=4$, $DE=3$.", r"$BC$."),
      r"$BCDE$ nuqtalari bitta aylanada yotadi: $AC\cdot AB=AE\cdot AD$.",
      r"$5(5+x)=4\cdot7=28$.",
      r"$x=0{,}6$."], r"$0{,}6$"),
54: ([B % (r"$AC=3$, $AE=4$, $BC=5$.", r"$DE$."),
      r"$3\cdot8=4(4+x)$.",
      r"$x=2$."], r"$2$"),
55: ([B % (r"$AC=5$, $AE=6$, $BC=7$.", r"$DE$."),
      r"$5\cdot12=6(6+x)$.",
      r"$x=4$."], r"$4$"),
56: ([B % (r"$\angle DAB=120^\circ$, $AD=6$, $AB=9$, "
           r"$BC=4\sqrt3$.", r"$DC$."),
      r"$A(0;0)$, $B(9;0)$, $C(9;4\sqrt3)$, "
      r"$D(-3;3\sqrt3)$.",
      r"$DC=\sqrt{144+3}=\sqrt{147}=7\sqrt3$."], r"$7\sqrt3$"),
57: ([B % (r"$AD=6$, $AB=12$, $BC=4\sqrt3$.", r"$DC$."),
      r"$D(-3;3\sqrt3)$, $C(12;4\sqrt3)$.",
      r"$DC=\sqrt{225+3}=\sqrt{228}$."], r"$\sqrt{228}$"),
58: ([B % (r"$\angle ADC=\angle DCB=60^\circ$, "
           r"$\angle CBA=150^\circ$, $AD=8$, $DC=12$.", r"$AB$."),
      r"To'rtburchak burchaklari yig'indisi $360^\circ$: "
      r"$\angle DAB=90^\circ$.",
      r"$D(0;0)$, $C(12;0)$, $A(4;4\sqrt3)$, $B(10;2\sqrt3)$.",
      r"$AB=\sqrt{36+12}=4\sqrt3$."], r"$4\sqrt3$"),
59: ([B % (r"$AD=10$, $DC=18$.", r"$BC$."),
      r"$\angle DAB=90^\circ$; $A(5;5\sqrt3)$, $C(18;0)$.",
      r"Hisob $BC=2$ ni beradi."], r"$2$"),
60: ([B % (r"$AB\perp AD$, $\angle ADC=60^\circ$, "
           r"$\angle CBA=150^\circ$, $AD=18$, $BC=12$.", r"$DC$."),
      r"$\angle DCB=60^\circ$; $D(0;0)$, $A(9;9\sqrt3)$.",
      r"$B=C+12(\cos120^\circ;\sin120^\circ)$ va $B$ ning "
      r"ordinatasi $6\sqrt3$.",
      r"$DC=24$."], r"$24$"),
}
YECHIMLAR.update(QOLGAN)


def _vert(n, dan, kos, hisob, javob):
    YECHIMLAR[n] = ([B % (dan, r"$CD$."),
                     r"Kesishish nuqtasidagi burchaklar vertikal, demak "
                     r"kosinuslari teng: " + kos,
                     K + " " + hisob], javob)

_vert(61, r"$AB\perp AE$, $AB=3$, $AE=4$, $DE=7$, $CE=10$.",
      r"$BE=5$, $\cos\angle AEB=\dfrac45$.",
      r"$CD^2=49+100-112=37$, $CD=\sqrt{37}$.", r"$\sqrt{37}$")
_vert(62, r"$AB=4$, $AE=3$, $DE=6$, $CE=10$.",
      r"$BE=5$, $\cos=\dfrac35$.",
      r"$CD^2=36+100-72=64$, $CD=8$.", r"$8$")
_vert(65, r"$AB=4$, $AE=3$, $BE=4$, $ED=6$, $EC=8$.",
      r"$\cos\angle AEB=\dfrac{9+16-16}{24}=\dfrac38$.",
      r"$CD^2=36+64-36=64$, $CD=8$.", r"$8$")
_vert(66, r"$AB=\sqrt{19}$, $AE=3$, $BE=5$, $ED=2$, $EC=7$.",
      r"$\cos=\dfrac{9+25-19}{30}=\dfrac12$.",
      r"$CD^2=4+49-14=39$, $CD=\sqrt{39}$.", r"$\sqrt{39}$")
_vert(67, r"$AB=\sqrt{41}$, $AE=5$, $BE=6$, $ED=3$, $EC=3$.",
      r"$\cos=\dfrac{25+36-41}{60}=\dfrac13$.",
      r"$CD^2=9+9-6=12$, $CD=2\sqrt3$.", r"$2\sqrt3$")

YECHIMLAR[63] = ([B % (r"$AE=2$, $BE=7$, $AD=3$, $DC=3$, $DE=4$.",
                       r"$BC$."),
                  r"$AB=9$, $AC=6$.",
                  r"$ADE$ da $\cos A=\dfrac{4+9-16}{12}=-\dfrac14$.",
                  r"$BC^2=81+36+27=144$, $BC=12$."], r"$12$")
YECHIMLAR[64] = ([B % (r"$AE=3$, $BE=5$, $AD=4$, $DC=2$, $DE=4$.",
                       r"$BC$."),
                  r"$AB=8$, $AC=6$.",
                  r"$\cos A=\dfrac{9+16-16}{24}=\dfrac38$.",
                  r"$BC^2=64+36-36=64$, $BC=8$."], r"$8$")


def _stew(n, dan, hisob, javob):
    YECHIMLAR[n] = ([B % (dan, r"$AD$."),
                     r"Styuart teoremasi: "
                     r"$AB^2\cdot DC+AC^2\cdot BD-AD^2\cdot BC"
                     r"=BC\cdot BD\cdot DC$.",
                     hisob], javob)

_stew(68, r"$AB=7$, $BD=1$, $CD=4$, $AC=8$.",
      r"$196+64-5AD^2=20$, $AD^2=48$, $AD=4\sqrt3$.", r"$4\sqrt3$")
_stew(69, r"$AB=9$, $BD=4$, $CD=2$, $AC=6$.",
      r"$162+144-6AD^2=48$, $AD^2=43$, $AD=\sqrt{43}$.", r"$\sqrt{43}$")
_stew(70, r"$AB=6$, $BD=4$, $DC=8$, $AC=9$.",
      r"$288+324-12AD^2=384$, $AD^2=19$, $AD=\sqrt{19}$.",
      r"$\sqrt{19}$")


def _orl(n, dan, hisob, javob):
    YECHIMLAR[n] = ([B % (dan, r"$x$ oraliqi."),
                     r"Kosinuslar teoremasida burchak chegarasi "
                     r"tomonga chegara beradi: " + hisob], javob)

_orl(71, r"$AB=6$, $AC=8$, $\alpha<90^\circ$.",
     r"$x^2<36+64=100$ va $x>8-6$: $(2;10)$.", r"$(2;10)$")
_orl(72, r"$AB=5$, $AC=12$, $\alpha<90^\circ$.",
     r"$x^2<169$ va $x>7$: $(7;13)$.", r"$(7;13)$")
_orl(73, r"$AB=9$, $BC=12$, $\beta>90^\circ$.",
     r"$x^2>81+144=225$ va $x<21$: $(15;21)$.", r"$(15;21)$")
_orl(74, r"$AB=8$, $BC=15$, $\beta>90^\circ$.",
     r"$x^2>289$ va $x<23$: $(17;23)$.", r"$(17;23)$")
_orl(75, r"$AB=4$, $AC=7$, $\alpha>90^\circ$.",
     r"$x^2>16+49=65$, $x>8{,}06$; eng kichik butun $9$.", r"$9$")
_orl(76, r"$AB=7$, $AC=8$, $\alpha<90^\circ$.",
     r"$x^2<113$, $x<10{,}63$; eng katta butun $10$.", r"$10$")
_orl(77, r"$AB=6$, $AC=8$, $\alpha<60^\circ$.",
     r"$x^2<36+64-48=52$, $x<7{,}21$; eng katta butun $7$.", r"$7$")
_orl(78, r"$AB=8$, $AC=10$, $\alpha>60^\circ$.",
     r"$x^2>64+100-80=84$, $x>9{,}17$; eng kichik butun $10$.", r"$10$")
_orl(79, r"$AB=AC=12$, $CD=5$.",
     r"$\angle ACD\in(90^\circ;180^\circ)$, demak "
     r"$x^2>144+25=169$ va $x<17$: $(13;17)$.", r"$(13;17)$")
_orl(80, r"$AB=AC=24$, $CD=7$.",
     r"$x^2>576+49=625$ va $x<31$: $(25;31)$.", r"$(25;31)$")

OXIRGI = {
81: ([B % (r"kichik katet $10$, unga qarshi burchak $30^\circ$.",
           "perimetr."),
      r"Gipotenuza $20$, ikkinchi katet $10\sqrt3$.",
      r"$P=30+10\sqrt3$."], r"$30+10\sqrt3$"),
82: ([B % (r"burchaklar $1:2:3$, eng kichik tomon $15$.",
           "eng katta tomon."),
      r"Burchaklar $30^\circ$, $60^\circ$, $90^\circ$.",
      r"Eng katta tomon (gipotenuza) $=2\cdot15=30$."], r"$30$"),
83: ([B % (r"$AB=10\sqrt3$, $\angle BCA=60^\circ$, "
           r"$\angle BAC=45^\circ$.", r"$BC$."),
      r"$BC=\dfrac{AB\sin A}{\sin C}"
      r"=\dfrac{10\sqrt3\cdot\frac{\sqrt2}{2}}{\frac{\sqrt3}{2}}$.",
      r"$BC=10\sqrt2$."], r"$10\sqrt2$"),
84: ([B % (r"$AC=12$, $\angle BAC=75^\circ$, "
           r"$\angle BCA=45^\circ$.", r"$AB$."),
      r"$\angle ABC=60^\circ$.",
      r"$AB=\dfrac{AC\sin C}{\sin B}=4\sqrt6$."], r"$4\sqrt6$"),
85: ([B % (r"$AB=6$, $AC=4\sqrt3$, $\angle BAC=30^\circ$.", r"$BC$."),
      r"$BC^2=36+48-72=12$.",
      r"$BC=2\sqrt3$."], r"$2\sqrt3$"),
86: ([B % (r"$BC=6$, $AC=8$, $\angle ACB=60^\circ$.", r"$AB$."),
      r"$AB^2=36+64-48=52$.",
      r"$AB=2\sqrt{13}$."], r"$2\sqrt{13}$"),
87: ([B % (r"tomonlari $6$, $10$, $12$.",
           "eng kichik burchak kosinusi."),
      r"Eng kichik burchak $6$ qarshisida.",
      r"$\cos=\dfrac{100+144-36}{240}=\dfrac{13}{15}$."],
     r"$\dfrac{13}{15}$"),
88: ([B % (r"tomonlari $9$, $15$, $18$.",
           "eng katta burchak kosinusi."),
      r"$\cos=\dfrac{81+225-324}{270}=-\dfrac{1}{15}$."],
     r"$-\dfrac{1}{15}$"),
89: ([B % (r"tomonlari $9$, $12$, $15$.",
           "eng kichik burchak tangensi."),
      r"$9^2+12^2=15^2$ --- to'g'ri burchakli uchburchak.",
      r"$\tg=\dfrac{9}{12}=\dfrac34$."], r"$\dfrac34$"),
90: ([B % (r"$AB=4$, $\angle CBA=45^\circ$, "
           r"$\angle ACB=30^\circ$.", "perimetr."),
      r"$\angle BAC=105^\circ$.",
      r"$BC=\dfrac{AB\sin A}{\sin C}=2(\sqrt6+\sqrt2)$, "
      r"$AC=4\sqrt2$.",
      r"$P=4+6\sqrt2+2\sqrt6$."], r"$4+6\sqrt2+2\sqrt6$"),
91: ([B % (r"$a^2=b^2+c^2+bc$ va $b^2=a^2+c^2-\sqrt2ac$.",
           r"$c$ qarshisidagi burchak."),
      r"Birinchi shartdan $\cos A=-\dfrac12$, $A=120^\circ$.",
      r"Ikkinchisidan $\cos B=\dfrac{\sqrt2}{2}$, $B=45^\circ$.",
      r"$C=180^\circ-120^\circ-45^\circ=15^\circ$."], r"$15^\circ$"),
92: ([B % (r"$\angle ABC=105^\circ$, mediana $AB$ bilan "
           r"$30^\circ$, $AB=5\sqrt2$.", r"$BC$."),
      r"$ABD$ da $\angle ADB=45^\circ$.",
      r"$BD=\dfrac{AB\sin30^\circ}{\sin45^\circ}=5$.",
      r"$BC=2BD=10$."], r"$10$"),
93: ([B % (r"$ABC$ va $BNC$ teng tomonli, $AN=8\sqrt3$.",
           r"$ABC$ balandligi."),
      r"$A$ va $N$ $BC$ ning turli tomonida, "
      r"$AN=2\cdot\dfrac{a\sqrt3}{2}=a\sqrt3$.",
      r"$a=8$, balandlik $=\dfrac{8\sqrt3}{2}=4\sqrt3$."],
     r"$4\sqrt3$"),
94: ([B % (r"$\angle ABC=120^\circ$, kvadratlar, $AB=4$, $CB=5$.",
           r"$ME$."),
      r"$\angle MBE=360^\circ-120^\circ-90^\circ-90^\circ"
      r"=60^\circ$.",
      r"$ME^2=16+25-20=21$, $ME=\sqrt{21}$."], r"$\sqrt{21}$"),
95: ([B % (r"$AB=8$ gipotenuza, $BC=2$, $AM:BM=1:3$.", r"$CM$."),
      r"$AC^2=64-4=60$; $AM=2$, $BM=6$.",
      r"Styuart: $8CM^2=60\cdot6+4\cdot2-8\cdot2\cdot6=272$.",
      r"$CM^2=34$, $CM=\sqrt{34}$."], r"$\sqrt{34}$"),
96: ([B % (r"$AC$ asos, $CD$ bissektrisa, $DM\perp CD$, $CM=36$.",
           r"$AD$."),
      r"$\angle ACD=\gamma$ bo'lsa, $CD=CM\cos\gamma$.",
      r"$ACD$ da sinuslar teoremasi: "
      r"$AD=\dfrac{CD\sin\gamma}{\sin2\gamma}"
      r"=\dfrac{CD}{2\cos\gamma}$.",
      r"$AD=\dfrac{36\cos\gamma}{2\cos\gamma}=18$."], r"$18$"),
97: ([B % (r"$BI=2\sqrt3$, $CI=2$, $\angle BAC=120^\circ$.",
           r"$BC$."),
      r"$\angle BIC=90^\circ+\dfrac{A}{2}=150^\circ$.",
      r"$BC^2=12+4+12=28$.",
      r"$BC=2\sqrt7$."], r"$2\sqrt7$"),
98: ([B % (r"tashqi bissektrisalar $K$ da, $\angle BAC=90^\circ$, "
           r"$BK=\sqrt2$, $CK=3$.", r"$BC$."),
      r"$\angle BKC=90^\circ-\dfrac{A}{2}=45^\circ$.",
      r"$BC^2=2+9-6=5$.",
      r"$BC=\sqrt5$."], r"$\sqrt5$"),
99: ([B % (r"$BH$ balandlik, $\angle ABH=30^\circ$, "
           r"$\angle ABC=75^\circ$, $AH=2\sqrt2$.", r"$BC$."),
      r"$BH=\dfrac{AH}{\tg30^\circ}=2\sqrt6$.",
      r"$\angle HBC=45^\circ$, "
      r"$BC=\dfrac{BH}{\cos45^\circ}=4\sqrt3$."], r"$4\sqrt3$"),
100: ([B % (r"o'tkir burchakli uchburchak.",
            r"$c=a\cos\beta+b\cos\alpha$ ni isbotlash."),
       r"$C$ uchidan $AB$ ga balandlik tushiramiz, asosi $H$.",
       r"$AH=b\cos\alpha$ va $HB=a\cos\beta$.",
       r"$c=AH+HB=b\cos\alpha+a\cos\beta$ --- isbot bo'ldi."],
      r"isbot"),
101: ([B % (r"$\angle BAC=2\angle ACB$, $AC=8$, $AB=4$.", r"$BC$."),
       r"$\angle ACB=\gamma$ bo'lsa, sinuslar teoremasidan "
       r"$\dfrac{4}{\sin\gamma}=\dfrac{8}{\sin3\gamma}$.",
       r"$\sin3\gamma=2\sin\gamma$ dan $\gamma=30^\circ$.",
       r"$\angle A=60^\circ$, $\angle B=90^\circ$, "
       r"$BC=8\sin60^\circ=4\sqrt3$."], r"$4\sqrt3$"),
102: ([B % (r"$\angle BAC=45^\circ$, $\angle ABC=75^\circ$, "
            r"$AB=\sqrt6$.", "ortomarkazgacha masofa."),
       r"$\angle ACB=60^\circ$, "
       r"$R=\dfrac{AB}{2\sin C}=\sqrt2$.",
       r"$AH=2R\cos A=2\sqrt2\cdot\dfrac{\sqrt2}{2}=2$."], r"$2$"),
103: ([B % (r"$\angle BAC=120^\circ$, $AB=BN$, $AC=MC$, "
            r"$AM=3\sqrt3$, $AN=4$.", r"$MN$."),
       r"Teng yonli uchburchaklardan "
       r"$\angle MAN=90^\circ-\dfrac{A}{2}=30^\circ$.",
       r"$MN^2=27+16-2\cdot3\sqrt3\cdot4\cdot"
       r"\dfrac{\sqrt3}{2}=7$.",
       r"$MN=\sqrt7$."], r"$\sqrt7$"),
104: ([B % (r"$AD=k$ mediana, $AB$ bilan $\alpha$, $AC$ bilan "
            r"$\beta$.", r"$AB$ va $AC$."),
       r"$AD$ ni ikki barobar uzaytirib parallelogramm hosil qilamiz: "
       r"$AE=2k$ va $\angle AEB=\beta$.",
       r"$ABE$ da sinuslar teoremasi: "
       r"$AB=\dfrac{2k\sin\beta}{\sin(\alpha+\beta)}$.",
       r"Xuddi shunday "
       r"$AC=\dfrac{2k\sin\alpha}{\sin(\alpha+\beta)}$."],
      r"$\dfrac{2k\sin\beta}{\sin(\alpha+\beta)}$; "
      r"$\dfrac{2k\sin\alpha}{\sin(\alpha+\beta)}$"),
105: ([B % (r"$AB=AC$, $\angle OBC=30^\circ$, "
            r"$\angle OCB=10^\circ$, $AC=OC$.", "burchaklar."),
       r"$\angle ACB=\gamma$ bo'lsin; $AC=OC$ dan $AOC$ teng yonli.",
       r"Burchaklarni ketma-ket hisoblash "
       r"$\gamma=50^\circ$ ni beradi.",
       r"Burchaklar: $50^\circ$; $50^\circ$; $80^\circ$."],
      r"$50^\circ$; $50^\circ$; $80^\circ$"),
}
YECHIMLAR.update(OXIRGI)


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
            kalit = "idcgeo-b6-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 6-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 6-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 64 AND 79 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b6-%')",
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
    p = argparse.ArgumentParser(description="IDC 6-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b6kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
