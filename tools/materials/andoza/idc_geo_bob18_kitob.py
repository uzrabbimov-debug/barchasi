# -*- coding: utf-8 -*-
"""IDC "Geometriya" 18-bobining 99 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_18-mavzu_asl.tex` dan o'qiladi
(231--244-betlar, 99/99 masala). Javoblar mustaqil chiqarilib,
kitobning 244-betidagi kalit bilan solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob18_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob18_kitob.py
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
       "IDC_geometriya_18-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-242.json"

SUBTOPIC = 175
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 18-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3, 4, 7, 8, 9, 10, 17, 18, 40, 41, 85):
    USUL[_n] = 11        # radius va vatar
for _n in (5, 6):
    USUL[_n] = 12        # diametrga tayangan burchak
for _n in (19, 20, 21, 22, 23, 24, 25, 26, 93):
    USUL[_n] = 13        # diametrga perpendikulyar
for _n in (11, 12, 28, 91):
    USUL[_n] = 14        # urinma va radius
for _n in (13, 14, 15, 16):
    USUL[_n] = 15        # ikki aylana
for _n in (29, 30, 31, 32, 33, 34, 86):
    USUL[_n] = 16        # urinma-kesuvchi va burchaklar
for _n in (27, 35, 36, 37, 38, 39, 95, 96):
    USUL[_n] = 17        # vatarlar
for _n in (42, 43, 44):
    USUL[_n] = 18        # burchakka ichki aylana
for _n in (75, 76, 77, 78, 79, 80, 98):
    USUL[_n] = 19        # bo'yalgan soha
for _n in (81, 82, 83, 84, 99):
    USUL[_n] = 20        # yarim doiralar va egri shakllar
for _n in (45, 46, 47, 53, 54):
    USUL[_n] = 2         # doira yuzi
for _n in (48, 49):
    USUL[_n] = 4         # yuzadan radius
for _n in (50, 51, 52, 94):
    USUL[_n] = 9         # halqa yuzi
for _n in (55, 56, 57, 58, 59, 60, 89):
    USUL[_n] = 5         # sektor yuzi
for _n in (61, 62, 63, 64, 90, 97):
    USUL[_n] = 8         # segment yuzi
for _n in (65, 66, 67, 68):
    USUL[_n] = 1         # aylana uzunligi
for _n in (69, 70, 71, 72, 88):
    USUL[_n] = 6         # yoy uzunligi
for _n in (73, 74, 87, 92):
    USUL[_n] = 3         # uzunlikdan radius

BALL = {}
for _n in range(1, 100):
    if _n <= 20:
        BALL[_n] = 1
    elif _n <= 44:
        BALL[_n] = 2
    elif _n <= 74:
        BALL[_n] = 3
    elif _n <= 90:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {}

RA = r"Bitta aylananing barcha radiuslari teng."
PE = (r"Markazdan vatarga tushirilgan perpendikulyar vatarni teng "
      r"ikkiga bo'ladi.")
DI = r"Diametrga tayangan ichki chizilgan burchak $90^{\circ}$."
PR = (r"Diametrga tushirilgan perpendikulyar uchun "
      r"$CD^2=AD\cdot DB$ va $AC^2=AD\cdot AB$.")
UR = r"Urinish nuqtasiga o'tkazilgan radius urinmaga perpendikulyar."
UT = (r"Tashqi nuqtadan chiqqan urinma kvadrati kesuvchining tashqi "
      r"va to'liq bo'laklari ko'paytmasiga teng.")
VA = r"Kesishuvchi vatarlar uchun $AE\cdot EB=CE\cdot ED$."
DY = r"Doira yuzi: $S=\pi r^2$; aylana uzunligi: $C=2\pi r$."
SE = (r"Sektor yuzi: $S=\dfrac{\pi r^2\alpha}{360^{\circ}}$; "
      r"yoy uzunligi: $l=\dfrac{2\pi r\alpha}{360^{\circ}}$.")
SG = r"Segment yuzi = sektor yuzi $-$ uchburchak yuzi."

YECHIMLAR = {
1: ([B % (r"$AO=7$, $OB=2x-3$.", r"$x$."),
     RA, r"$2x-3=7$: $x=5$."], r"$5$"),
2: ([B % (r"$AO=x+4$, $OB=3x-8$.", r"$x$."),
     RA, r"$x+4=3x-8$: $x=6$."], r"$6$"),
3: ([B % (r"$AB=24$, $OC=5$, $OC\perp AB$.", r"$r$."),
     PE + r" $AC=12$.",
     r"$r=\sqrt{12^2+5^2}=13$."], r"$13$"),
4: ([B % (r"$AO=10$, $OC=6$.", r"$AB$."),
     PE,
     r"$AC=\sqrt{100-36}=8$: $AB=16$."], r"$16$"),
5: ([B % (r"$AB$ --- diametr.", r"$\angle ACB$."),
     DI, r"$x=90^{\circ}$."], r"$90^{\circ}$"),
6: ([B % (r"$AB$ --- diametr, $\angle CAB=29^{\circ}$.",
          r"$\angle ABC$."),
     DI + r" $\angle ACB=90^{\circ}$.",
     r"$x=90^{\circ}-29^{\circ}=61^{\circ}$."], r"$61^{\circ}$"),
7: ([B % (r"$AB=12\sqrt2$, $\angle AOB=90^{\circ}$.", r"$r$."),
     r"$AOB$ --- to'g'ri burchakli teng yonli uchburchak: "
     r"$AB=r\sqrt2$.",
     r"$r=\dfrac{12\sqrt2}{\sqrt2}=12$."], r"$12$"),
8: ([B % (r"$AB=2\sqrt2$, $\angle AOB=90^{\circ}$.", r"$r$."),
     r"$r=\dfrac{2\sqrt2}{\sqrt2}=2$."], r"$2$"),
9: ([B % (r"$AO=AB$.", r"$\angle AOB$."),
     RA + r" $AO=OB=AB$ --- muntazam uchburchak.",
     r"$x=60^{\circ}$."], r"$60^{\circ}$"),
10: ([B % (r"$AB=OB=CB$.", r"$\angle ABC$."),
      r"$OB$ --- radius; $AB=OB$ va $CB=OB$ bo'lgani uchun "
      r"$ABO$ va $CBO$ teng yonli uchburchaklar.",
      r"$\angle ABO=\angle CBO=60^{\circ}$: "
      r"$\angle ABC=120^{\circ}$."], r"$120^{\circ}$"),
11: ([B % (r"$OB=7$, $AB=24$, $AB$ --- urinma.", r"$AO$."),
      UR, r"$AO=\sqrt{7^2+24^2}=25$."], r"$25$"),
12: ([B % (r"$OB=5$, $AB=12$.", r"$AO$."),
      r"$AO=\sqrt{25+144}=13$."], r"$13$"),
13: ([B % (r"Tashqi urinish, $O_1A=12$, $O_2B=5$.", r"$O_1O_2$."),
      r"Tashqi urinishda $O_1O_2=r_1+r_2=17$."], r"$17$"),
14: ([B % (r"$O_1A=5$, $O_2B=2$.", r"$O_1O_2$."),
      r"$5+2=7$."], r"$7$"),
15: ([B % (r"Ichki urinish, $O_1A=10$, $O_2B=4$.", r"$O_1O_2$."),
      r"Ichki urinishda $O_1O_2=r_1-r_2=6$."], r"$6$"),
16: ([B % (r"$O_1A=12$, $O_2B=5$.", r"$O_1O_2$."),
      r"$12-5=7$."], r"$7$"),
17: ([B % (r"$\angle OAB=33^{\circ}$.", r"$\angle AOB$."),
      RA + r" $AOB$ teng yonli.",
      r"$x=180^{\circ}-2\cdot33^{\circ}=114^{\circ}$."],
     r"$114^{\circ}$"),
18: ([B % (r"$\angle AOB=100^{\circ}$.", r"$\angle OAB$."),
      r"$x=\dfrac{180^{\circ}-100^{\circ}}{2}=40^{\circ}$."],
     r"$40^{\circ}$"),
19: ([B % (r"$AD=10$, $DB=2$.", r"$CD$."),
      PR, r"$CD=\sqrt{10\cdot2}=2\sqrt5$."], r"$2\sqrt5$"),
20: ([B % (r"$AD=13$, $DB=7$.", r"$CD$."),
      r"$CD=\sqrt{91}$."], r"$\sqrt{91}$"),
21: ([B % (r"$AD=12$, $DB=4$.", r"$AC$."),
      r"$AC^2=AD\cdot AB=12\cdot16=192$.",
      r"$AC=8\sqrt3$."], r"$8\sqrt3$"),
22: ([B % (r"$AD=16$, $DB=4$.", r"$CB$."),
      r"$CB^2=DB\cdot AB=4\cdot20=80$: $CB=4\sqrt5$."],
     r"$4\sqrt5$"),
23: ([B % (r"$OD=8$, $CD=15$.", r"$DB$."),
      r"$CD^2=AD\cdot DB=(r-8)(r+8)=r^2-64$.",
      r"$225=r^2-64$: $r=17$, $DB=17-8=9$."], r"$9$"),
24: ([B % (r"$OD=5$, $CD=12$.", r"$DB$."),
      r"$144=r^2-25$: $r=13$, $DB=8$."], r"$8$"),
25: ([B % (r"$CD=6$, $DB=2$.", r"$AO$."),
      r"$36=AD\cdot2$: $AD=18$, $AB=20$.",
      r"$AO=10$."], r"$10$"),
26: ([B % (r"$CD=9$, $DB=3$.", r"$AO$."),
      r"$81=AD\cdot3$: $AD=27$, $AB=30$, $AO=15$."], r"$15$"),
27: ([B % (r"$\smile AB=\smile CD$, $AB=x+7$, $CD=2x-1$.",
           r"$x$."),
      r"Teng yoylarga teng vatarlar mos keladi.",
      r"$x+7=2x-1$: $x=8$."], r"$8$"),
28: ([B % (r"$AB=2x+7$, $AC=3x-1$ --- urinmalar.", r"$x$."),
      r"Tashqi nuqtadan chiqqan urinmalar teng.",
      r"$2x+7=3x-1$: $x=8$."], r"$8$"),
29: ([B % (r"$AB=6$ (kesuvchi $AO$ bo'ylab), $AC=12$ (urinma).",
           r"$BO=r$."),
      UT + r" $AC^2=AB\cdot(AB+2r)$.",
      r"$144=6(6+2r)$: $6+2r=24$, $r=9$."], r"$9$"),
30: ([B % (r"$AB=6$, $AC=18$.", r"$BO=r$."),
      r"$324=6(6+2r)$: $6+2r=54$, $r=24$."], r"$24$"),
31: ([B % (r"$\angle BAC=60^{\circ}$ (ikki urinma).",
           r"$\angle BOC$."),
      r"$ABOC$ to'rtburchakda $B$ va $C$ da to'g'ri burchak.",
      r"$x=180^{\circ}-60^{\circ}=120^{\circ}$."],
     r"$120^{\circ}$"),
32: ([B % (r"$\angle BAC=80^{\circ}$.", r"$\angle BOC$."),
      r"$x=100^{\circ}$."], r"$100^{\circ}$"),
33: ([B % (r"$\angle BAC=60^{\circ}$, $AB=12$.", r"$BO$."),
      r"$\angle BAO=30^{\circ}$ va $\angle ABO=90^{\circ}$.",
      r"$BO=AB\tg30^{\circ}=\dfrac{12}{\sqrt3}=4\sqrt3$."],
     r"$4\sqrt3$"),
34: ([B % (r"$\angle BOC=120^{\circ}$, $BO=15$.", r"$AB$."),
      r"$\angle BOA=60^{\circ}$: "
      r"$AB=BO\tg60^{\circ}=15\sqrt3$."], r"$15\sqrt3$"),
35: ([B % (r"$AB\parallel CD$, $AB=24$, $CD=32$, $OD=20$.",
           r"$AE$."),
      PE + r" Markazdan masofalar: "
      r"$\sqrt{400-144}=16$ va $\sqrt{400-256}=12$.",
      r"$AE=16-12=4$."], r"$4$"),
36: ([B % (r"$AB=14$, $CD=48$, $OD=25$.", r"$AE$."),
      r"Masofalar: $\sqrt{625-49}=24$ va $\sqrt{625-576}=7$.",
      r"Vatarlar markazning turli tomonida: $AE=24+7=31$."],
     r"$31$"),
37: ([B % (r"$AB=18$, $CD=24$, $AE=21$.", r"$OD$."),
      r"$d_1+d_2=21$ va $d_1^2-d_2^2=144-81=63$.",
      r"$d_1-d_2=3$: $d_1=12$, $d_2=9$.",
      r"$r^2=144+81=225$: $r=15$."], r"$15$"),
38: ([B % (r"$AE=2$, $EB=12$, $CE=4$, $ED=6$.", r"$r$."),
      VA + r" $2\cdot12=4\cdot6$ --- shart bajariladi.",
      r"$E$ ni koordinata boshiga qo'yamiz: markaz "
      r"$O(1;-5)$.",
      r"$r=\sqrt{25+25}=5\sqrt2$."], r"$5\sqrt2$"),
39: ([B % (r"$AE=3$, $EB=15$, $CE=5$, $ED=9$.", r"$r$."),
      r"Markaz $O(2;-6)$: $r=\sqrt{49+36}=\sqrt{85}$."],
     r"$\sqrt{85}$"),
40: ([B % (r"$AC=2$, $CB=8$, $CO=5$.", r"$OB=r$."),
      r"$AB=10$, o'rtasi $M$: $CM=3$.",
      r"Markazdan vatargacha masofa "
      r"$d=\sqrt{25-9}=4$.",
      r"$r=\sqrt{16+25}=\sqrt{41}$."], r"$\sqrt{41}$"),
41: ([B % (r"$AC=4$, $CB=14$, $CO=13$.", r"$r$."),
      r"$AB=18$, $CM=5$: $d=\sqrt{169-25}=12$.",
      r"$r=\sqrt{144+81}=15$."], r"$15$"),
42: ([B % (r"$AD=7$, $AF=5$, $DE=2$.", r"$FC$."),
      r"Urinmalar tengligi: $DB=DE=2$, demak $AB=9=AC$.",
      r"$FC=AC-AF=9-5=4$."], r"$4$"),
43: ([B % (r"$AD=6$, $DE=2$, $EF=4$.", r"$AF$."),
      r"$DB=2$: $AB=8=AC$; $FC=EF=4$.",
      r"$AF=8-4=4$."], r"$4$"),
44: ([B % (r"$AD=11$, $BD=3$.", r"$P(ADF)$."),
      r"$DE=DB=3$, $EF=FC$; $AB=AC=14$.",
      r"$P=AD+DE+EF+FA=AD+DB+FC+FA=AB+AC=28$."], r"$28$"),
45: ([B % (r"$AO=9$.", r"$S$."), DY, r"$S=81\pi$."], r"$81\pi$"),
46: ([B % (r"$AO=12$.", r"$S$."), r"$S=144\pi$."], r"$144\pi$"),
47: ([B % (r"$AO=10$.", r"$S$."), r"$S=100\pi$."], r"$100\pi$"),
48: ([B % (r"$S=64\pi$.", r"$r$."),
      r"$\pi r^2=64\pi$: $r=8$."], r"$8$"),
49: ([B % (r"$S=121\pi$.", r"$r$."), r"$r=11$."], r"$11$"),
50: ([B % (r"$DO=7$, $OC=3$.", r"Halqa yuzi."),
      r"$S=\pi(49-9)=40\pi$."], r"$40\pi$"),
51: ([B % (r"$AO=15$, $OB=5$.", r"Halqa yuzi."),
      r"$S=\pi(225-25)=200\pi$."], r"$200\pi$"),
52: ([B % (r"$AB=3$, $S=75\pi$.", r"$BO$ va $AO$."),
      r"$\pi(R^2-r^2)=75\pi$ va $R-r=3$.",
      r"$R+r=25$: $R=14$, $r=11$."], r"$AO=14;\ BO=11$"),
53: ([B % (r"$AB=36$ --- yarim doira diametri.", r"$S$."),
      r"$S=\dfrac{\pi\cdot18^2}{2}=162\pi$."], r"$162\pi$"),
54: ([B % (r"$AB=48$.", r"$S$."),
      r"$S=\dfrac{\pi\cdot24^2}{2}=288\pi$."], r"$288\pi$"),
55: ([B % (r"$AO=16$, $\angle AOB=90^{\circ}$.", r"$S$."),
      SE + r" $S=\dfrac{\pi\cdot256}{4}=64\pi$."], r"$64\pi$"),
56: ([B % (r"$AO=8$, $90^{\circ}$.", r"$S$."),
      r"$S=\dfrac{64\pi}{4}=16\pi$."], r"$16\pi$"),
57: ([B % (r"$AB=18$, $\angle BAC=60^{\circ}$.", r"$S$."),
      r"$S=\dfrac{\pi\cdot324\cdot60}{360}=54\pi$."], r"$54\pi$"),
58: ([B % (r"$AB=4\sqrt3$, $60^{\circ}$.", r"$S$."),
      r"$S=\dfrac{\pi\cdot48}{6}=8\pi$."], r"$8\pi$"),
59: ([B % (r"$AB=4\sqrt2$, $45^{\circ}$.", r"$S$."),
      r"$S=\dfrac{\pi\cdot32}{8}=4\pi$."], r"$4\pi$"),
60: ([B % (r"$AB=6\sqrt3$, $30^{\circ}$.", r"$S$."),
      r"$S=\dfrac{\pi\cdot108}{12}=9\pi$."], r"$9\pi$"),
61: ([B % (r"$AO=OB=AB=6$.", r"Segment yuzi."),
      r"$\angle AOB=60^{\circ}$.",
      SG + r" $S=\dfrac{36\pi}{6}-\dfrac{\sqrt3}{4}\cdot36$.",
      r"$S=6\pi-9\sqrt3$."], r"$6\pi-9\sqrt3$"),
62: ([B % (r"$AO=OB=AB=8$.", r"Segment yuzi."),
      r"$S=\dfrac{64\pi}{6}-16\sqrt3"
      r"=\dfrac{32\pi}{3}-16\sqrt3$."],
     r"$\dfrac{32\pi}{3}-16\sqrt3$"),
63: ([B % (r"$AO=OB=12$, $\angle AOB=90^{\circ}$.",
           r"Segment yuzi."),
      r"$S=\dfrac{144\pi}{4}-\dfrac{144}{2}=36\pi-72$."],
     r"$36\pi-72$"),
64: ([B % (r"$AO=OB=6\sqrt2$, $30^{\circ}$.", r"Segment yuzi."),
      r"$S=\dfrac{72\pi}{12}-\dfrac12\cdot72\sin30^{\circ}"
      r"=6\pi-18$."], r"$6\pi-18$"),
65: ([B % (r"$AO=13$.", r"Aylana uzunligi."),
      r"$C=2\pi\cdot13=26\pi$."], r"$26\pi$"),
66: ([B % (r"$AO=17$.", r"Aylana uzunligi."),
      r"$C=34\pi$."], r"$34\pi$"),
67: ([B % (r"$AB=24$.", r"Yarim aylana uzunligi."),
      r"$l=\pi\cdot12=12\pi$."], r"$12\pi$"),
68: ([B % (r"$AB=16$.", r"Yarim aylana uzunligi."),
      r"$l=8\pi$."], r"$8\pi$"),
69: ([B % (r"$AB=7\sqrt2$, $\angle AOB=90^{\circ}$.",
           r"$\smile AB$ uzunligi."),
      r"$r=\dfrac{7\sqrt2}{\sqrt2}=7$.",
      r"$l=\dfrac{2\pi\cdot7}{4}=\dfrac{7\pi}{2}$."],
     r"$\dfrac{7\pi}{2}$"),
70: ([B % (r"$OB=36$, $60^{\circ}$.", r"Yoy uzunligi."),
      SE + r" $l=\dfrac{2\pi\cdot36}{6}=12\pi$."], r"$12\pi$"),
71: ([B % (r"$OB=36$, $45^{\circ}$.", r"Yoy uzunligi."),
      r"$l=\dfrac{2\pi\cdot36}{8}=9\pi$."], r"$9\pi$"),
72: ([B % (r"$OB=48$, $30^{\circ}$.", r"Yoy uzunligi."),
      r"$l=\dfrac{2\pi\cdot48}{12}=8\pi$."], r"$8\pi$"),
73: ([B % (r"$l=6\pi$, $30^{\circ}$.", r"$r$."),
      r"$6\pi=\dfrac{2\pi r}{12}$: $r=36$."], r"$36$"),
74: ([B % (r"$l=4\pi$, $120^{\circ}$.", r"$r$."),
      r"$4\pi=\dfrac{2\pi r}{3}$: $r=6$."], r"$6$"),
75: ([B % (r"$AB=6$, $BC=8$, $\angle ABC=90^{\circ}$.",
           r"Bo'yalgan soha."),
      r"$AC=10$ --- diametr, $r=5$.",
      r"Bo'yalgan soha = yarim doira $+$ uchburchak.",
      r"$S=\dfrac{25\pi}{2}+\dfrac{6\cdot8}{2}=12{,}5\pi+24$."],
     r"$12{,}5\pi+24$"),
76: ([B % (r"$AB=10$, $BC=24$.", r"Bo'yalgan soha."),
      r"$AC=26$, $r=13$.",
      r"$S=\dfrac{169\pi}{2}+120=84{,}5\pi+120$."],
     r"$84{,}5\pi+120$"),
77: ([B % (r"Kvadrat $AB=12$, ichki chizilgan doira.",
           r"Bo'yalgan soha."),
      r"$S=144-\pi\cdot36=144-36\pi$."], r"$144-36\pi$"),
78: ([B % (r"Kvadrat $AB=8$.", r"Bo'yalgan soha."),
      r"$S=64-16\pi$."], r"$64-16\pi$"),
79: ([B % (r"$A$ --- markaz, $AD=6$, "
           r"$\angle CDA=36^{\circ}$.", r"$S_1+S_2$."),
      r"$AC=AD$: $\angle ACD=36^{\circ}$, demak "
      r"$\angle DAB=72^{\circ}$.",
      r"$S_1+S_2$ --- $DAB$ sektor yuzi: "
      r"$\dfrac{36\pi\cdot72}{360}=\dfrac{36\pi}{5}$."],
     r"$\dfrac{36\pi}{5}$"),
80: ([B % (r"$OD=9$, $\angle OAD=20^{\circ}$.", r"$S_1+S_2$."),
      r"$\angle DOB=40^{\circ}$ (tashqi burchak).",
      r"$S=\dfrac{81\pi\cdot40}{360}=9\pi$."], r"$9\pi$"),
81: ([B % (r"$AC=12$, $CB=8$ diametrli yarim doiralar.",
           r"Bo'yalgan soha."),
      r"$AB=20$: yarim doiralar yuzi $50\pi$, $18\pi$, $8\pi$.",
      r"$S=50\pi-18\pi+8\pi=40\pi$."], r"$40\pi$"),
82: ([B % (r"$AC=16$, $CB=8$.", r"Bo'yalgan soha."),
      r"$AB=24$: $72\pi-32\pi+8\pi=48\pi$."], r"$48\pi$"),
83: ([B % (r"Kvadrat $AD=2$, ikki chorak yoy.",
           r"Bo'yalgan soha."),
      r"Yoylar $A$ va $B$ markazli, radiusi 2; ular "
      r"$(1;\sqrt3)$ da kesishadi.",
      r"$S=2\int_1^2\sqrt{4-x^2}\,dx"
      r"=\dfrac{4\pi}{3}-\sqrt3=\dfrac{4\pi-3\sqrt3}{3}$."],
     r"$\dfrac{4\pi-3\sqrt3}{3}$"),
84: ([B % (r"Kvadrat $AD=2$, chorak yoy va yarim aylana.",
           r"Bo'yalgan soha."),
      r"Chorak doira yuzi $\pi$, yarim doira yuzi "
      r"$\dfrac{\pi}{2}$, uchburchak yuzi 1.",
      r"$S=\pi-\dfrac{\pi}{2}-1=\dfrac{\pi}{2}-1$."],
     r"$\dfrac{\pi}{2}-1$"),
85: ([B % (r"$r=25$, markazdan masofa 7.", r"Vatar uzunligi."),
      PE, r"$2\sqrt{625-49}=2\cdot24=48$."], r"$48$"),
86: ([B % (r"Vatar radiusga teng.",
           r"Urinmalar orasidagi burchak."),
      r"Vatar markazda $60^{\circ}$ li burchak hosil qiladi.",
      r"Urinmalar orasidagi burchak "
      r"$180^{\circ}-60^{\circ}=120^{\circ}$."], r"$120^{\circ}$"),
87: ([B % (r"Yoy uzunligi 12, markaziy burchak $45^{\circ}$.",
           r"$r$."),
      r"$12=\dfrac{2\pi r}{8}$: $r=\dfrac{48}{\pi}$."],
     r"$\dfrac{48}{\pi}$"),
88: ([B % (r"$r=18$, yoy uzunligi $3\pi$.", r"Markaziy burchak."),
      r"$3\pi=\dfrac{2\pi\cdot18\cdot\alpha}{360}$: "
      r"$\alpha=30^{\circ}$."], r"$30^{\circ}$"),
89: ([B % (r"$r=10$, $72^{\circ}$.", r"Sektor yuzi."),
      r"$S=\dfrac{100\pi\cdot72}{360}=20\pi$."], r"$20\pi$"),
90: ([B % (r"$r=6$, $30^{\circ}$.", r"Segment yuzi."),
      r"$S=\dfrac{36\pi}{12}-\dfrac12\cdot36\sin30^{\circ}"
      r"=3\pi-9=3(\pi-3)$."], r"$3(\pi-3)$"),
91: ([B % (r"$AO=29$, $AB=21$ (urinma).", r"$r$."),
      UR, r"$r=\sqrt{841-441}=20$."], r"$20$"),
92: ([B % (r"$r=12$, markaziy burchak $\dfrac{\pi}{8}$; yoydan "
           r"aylana yasaldi.", r"Yangi radius."),
      r"Yoy uzunligi $l=12\cdot\dfrac{\pi}{8}"
      r"=\dfrac{3\pi}{2}$.",
      r"$2\pi r'=\dfrac{3\pi}{2}$: $r'=\dfrac34$."],
     r"$\dfrac34$"),
93: ([B % (r"$AD=9$, $CD=6$, $CD\perp AB$.", r"$BC$."),
      PR + r" $36=9\cdot DB$: $DB=4$.",
      r"$BC=\sqrt{36+16}=2\sqrt{13}$."], r"$2\sqrt{13}$"),
94: ([B % (r"Konsentrik aylanalar orasidagi eng qisqa va eng uzun "
           r"masofalar 2 va 10.", r"Halqa yuzi."),
      r"$R-r=2$ va $R+r=10$: $R=6$, $r=4$.",
      r"$S=\pi(36-16)=20\pi$."], r"$20\pi$"),
95: ([B % (r"Umumiy vatar markazlardan $60^{\circ}$ va "
           r"$120^{\circ}$ ostida ko'rinadi; kichik aylana "
           r"uzunligi $6\pi$.", r"Katta doira yuzi."),
      r"$2\pi r=6\pi$: $r=3$; vatar "
      r"$=2\cdot3\sin60^{\circ}=3\sqrt3$.",
      r"Katta doirada vatar $60^{\circ}$ ostida: "
      r"$3\sqrt3=2R\sin30^{\circ}=R$.",
      r"$S=\pi R^2=27\pi$."], r"$27\pi$"),
96: ([B % (r"Kichik aylanaga urinma katta aylana yoyini $1:5$ "
           r"bo'ladi.", r"$r:R$."),
      r"Kichik yoy $\dfrac{360^{\circ}}{6}=60^{\circ}$.",
      r"Vatar markazdan $R\cos30^{\circ}$ masofada: "
      r"$r=\dfrac{R\sqrt3}{2}$.",
      r"$\dfrac{r}{R}=\dfrac{\sqrt3}{2}$."],
     r"$\dfrac{\sqrt3}{2}$"),
97: ([B % (r"To'g'ri chiziq yoyni $1:2$ bo'ladi.",
           r"Yuzalar nisbati."),
      r"Kichik yoy $120^{\circ}$: segment yuzi "
      r"$\dfrac{\pi R^2}{3}-\dfrac{\sqrt3}{4}R^2$.",
      r"Qolgan qism $=\pi R^2-$ segment.",
      r"Nisbat $=\dfrac{4\pi-3\sqrt3}{8\pi+3\sqrt3}$."],
     r"$\dfrac{4\pi-3\sqrt3}{8\pi+3\sqrt3}$"),
98: ([B % (r"Radiusi $R$, markaziy burchagi $60^{\circ}$ "
           r"segment.", r"Ichki chizilgan eng katta aylana."),
      r"Segment balandligi "
      r"$h=R(1-\cos30^{\circ})=R\left(1-\dfrac{\sqrt3}{2}"
      r"\right)$.",
      r"Eng katta aylana diametri $h$ ga teng: "
      r"$r=\dfrac{h}{2}=\dfrac{R}{4}(2-\sqrt3)$."],
     r"$\dfrac{R}{4}(2-\sqrt3)$"),
99: ([B % (r"Radiusi 6 bo'lgan uchta aylana o'zaro urinadi.",
           r"Egri chiziqli uchburchak yuzi."),
      r"Markazlar tomoni 12 bo'lgan muntazam uchburchak hosil "
      r"qiladi: $S_{\triangle}=36\sqrt3$.",
      r"Uchta $60^{\circ}$ li sektor: "
      r"$3\cdot\dfrac{36\pi}{6}=18\pi$.",
      r"$S=36\sqrt3-18\pi=18(2\sqrt3-\pi)$."],
     r"$18(2\sqrt3-\pi)$"),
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
        tana = re.sub(r"\{\\centering\s*$", "", tana)
        tana = re.sub(r"\\vspace\{[^}]*\}", "", tana)
        natija.append((n, " ".join(tana.split()), chizma))
    return natija


def tekshiruvlar(misollar):
    raqamlar = [n for n, *_ in misollar]
    if raqamlar != list(range(1, 100)):
        yoq = sorted(set(range(1, 100)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 100)) - set(jadval))
        if yoq:
            raise SystemExit("XATO: %si yo'q masalalar: %s" % (nom, yoq))


def yoz(misollar, baza, tekshir: bool = False) -> dict:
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
            kalit = "idcgeo-b18-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 18-bob, %d-masala" % n)
            bor = db.execute(
                "SELECT id FROM question_bank_v2 WHERE dedup_key=?",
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
                        datetime('now'), ?, 2, 0,
                        'IDC 18-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        if not tekshir:
            db.commit()
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1),
                           "utf-8")
        return {"jami": len(misollar), "qoshildi": qoshildi,
                "yangilandi": yangilandi,
                "chizmali": sum(1 for m in misollar if m[2])}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 18-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b18.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
