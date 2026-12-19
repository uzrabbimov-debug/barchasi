# -*- coding: utf-8 -*-
"""IDC "Geometriya" 9-bobining 80 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_9-mavzu_asl.tex` dan o'qiladi
(108--120-betlar, 80/80 masala, 57 chizma). Javoblar kitobning
120-betidagi kalit bilan `idc_sifat.py --bob 9` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob9_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob9_kitob.py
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
       "IDC_geometriya_9-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-237.json"

SUBTOPIC = 164
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 9-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (8, 9, 10, 11, 24, 28, 59, 60):
    USUL[_n] = 1
for _n in (22, 23, 64):
    USUL[_n] = 2
for _n in (38, 39):
    USUL[_n] = 4
for _n in (42, 43, 44, 45, 49, 66):
    USUL[_n] = 5
for _n in (3, 14, 62, 63, 65, 70):
    USUL[_n] = 6
for _n in (29, 50, 51):
    USUL[_n] = 7
for _n in (6, 61):
    USUL[_n] = 8
for _n in (1, 2, 4, 5, 7, 56, 57, 58):
    USUL[_n] = 10
for _n in (25, 26, 27):
    USUL[_n] = 11
for _n in (12, 15, 30, 31, 32, 33, 48, 71, 78):
    USUL[_n] = 12
for _n in (36, 37, 46, 47, 55, 76):
    USUL[_n] = 13
for _n in (34, 35, 52, 53, 54):
    USUL[_n] = 14
for _n in (13, 18, 19, 20, 21):
    USUL[_n] = 15
for _n in (16, 17):
    USUL[_n] = 16
for _n in (40, 41):
    USUL[_n] = 17
USUL[72] = 18
for _n in (68, 73, 74, 80):
    USUL[_n] = 19
USUL[75] = 20
USUL[77] = 21
USUL[79] = 22
for _n in (67, 69):
    USUL[_n] = 23

BALL = {}
for _n in range(1, 81):
    if _n <= 11:
        BALL[_n] = 1
    elif _n <= 35:
        BALL[_n] = 2
    elif _n <= 55:
        BALL[_n] = 3
    elif _n <= 70:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

M = (r"Og'irlik markazi medianani uchdan boshlab $2:1$ nisbatda "
     r"bo'ladi.")
MU = (r"Mediana uzunligi: $m_a^2=\dfrac{2b^2+2c^2-a^2}{4}$.")
V = (r"$G$ ni boshlanish nuqtasi deb olsak "
     r"$\vec{A}+\vec{B}+\vec{C}=\vec{0}$.")
OL = (r"Uchta mediana uchburchakni yuzalari teng oltita uchburchakka "
      r"ajratadi.")

YECHIMLAR = {
1: ([B % (r"$CD$ --- mediana, $AD=5$.", r"$DB$."),
     r"Mediana asosi $AB$ ni teng ikkiga bo'ladi.",
     r"$x=AD=5$."], r"$5$"),
2: ([B % (r"$CD$ --- mediana, $AD=x+2$, $DB=2x-4$.", r"$x$."),
     r"$AD=DB$.",
     r"$x+2=2x-4$, $x=6$."], r"$6$"),
3: ([B % (r"$AD=DB=CD$.", r"$\angle ACB$."),
     r"$C$ nuqta markazi $D$, radiusi $AD$ bo'lgan aylanada yotadi; "
     r"$AB$ --- diametr.",
     r"Diametrga tayangan burchak: "
     r"$\angle ACB=90^{\circ}$."], r"$90^{\circ}$"),
4: ([B % (r"$G$ --- og'irlik markazi, $FA=6$, $CF=x$.", r"$x$."),
     r"$BF$ mediana bo'lgani uchun $F$ --- $CA$ ning o'rtasi.",
     r"$x=CF=FA=6$."], r"$6$"),
5: ([B % (r"$CF=x+2$, $FA=5$, $CE=y+1$, $EB=6$.", r"$x+2y$."),
     r"$F$ va $E$ --- o'rta nuqtalar: $x+2=5$, $y+1=6$.",
     r"$x=3$, $y=5$; $x+2y=13$."], r"$13$"),
6: ([B % (r"Teng tomonli uchburchak, $AF=8$, $EC=3y-4$, $BD=x+2$.",
          r"$x+y$."),
     r"$F$ --- $AB$ o'rtasi: $AB=16$, demak barcha tomon 16.",
     r"$EC=8$: $3y-4=8$, $y=4$; $BD=8$: $x+2=8$, $x=6$.",
     r"$x+y=10$."], r"$10$"),
7: ([B % (r"$CF=2x$, $FA=8$, $CE=y+2$, $EB=5$, $AD=6$, $DB=z+1$.",
          r"$x+y+z$."),
     r"O'rta nuqtalar: $2x=8$, $y+2=5$, $z+1=6$.",
     r"$x=4$, $y=3$, $z=5$; $x+y+z=12$."], r"$12$"),
8: ([B % (r"$G$ --- og'irlik markazi, $GD=6$.", r"$AG$."),
     M,
     r"$AG=2\cdot6=12$."], r"$12$"),
9: ([B % (r"$G$ --- og'irlik markazi, $AG=18$.", r"$GD$."),
     M,
     r"$GD=\dfrac{18}{2}=9$."], r"$9$"),
10: ([B % (r"$CG=3x+2$, $GD=x+3$.", r"$x$."),
      M,
      r"$3x+2=2(x+3)$, $x=4$."], r"$4$"),
11: ([B % (r"$CG=3y-6$, $GD=y$, $AG=4x-7$, $GE=x+1$.", r"$x+y$."),
      M,
      r"$3y-6=2y$: $y=6$; $4x-7=2(x+1)$: $x=4{,}5$.",
      r"$x+y=10{,}5$."], r"$10{,}5$"),
12: ([B % (r"$AG\perp CG$, $GH=5$, $GD=8$.", r"$AC$."),
      M,
      r"$AG=2\cdot5=10$, $CG=2\cdot8=16$.",
      r"$AC=\sqrt{10^2+16^2}=\sqrt{356}=2\sqrt{89}$."],
     r"$2\sqrt{89}$"),
13: ([B % (r"$\angle ACG=\angle GCD$, $AG=15$, $EB=9$.", r"$CG$."),
      r"$CG$ --- $ACD$ dagi bissektrisa: $\dfrac{AG}{GD}=\dfrac{CA}{CD}$; "
      r"$\dfrac{AG}{GD}=2$ bo'lgani uchun $CA=2CD=CB$.",
      r"Uchburchak teng yonli, $CE$ --- balandlik; $AE=9$, "
      r"$EG=\sqrt{15^2-9^2}=12$.",
      r"$CE=3\cdot12=36$, $CG=\dfrac{2}{3}\cdot36=24$."], r"$24$"),
14: ([B % (r"$\angle A=90^{\circ}$, $AG=8$.", r"$BC$."),
      r"To'g'ri burchakdan tushirilgan mediana gipotenuzaning yarmiga "
      r"teng.",
      r"$AM=\dfrac{3}{2}\cdot8=12$, $BC=2\cdot12=24$."], r"$24$"),
15: ([B % (r"$AG\perp CG$, $AG=16$, $CG=12$.", r"$BG$."),
      V,
      r"$|\vec{B}|^2=|\vec{A}|^2+|\vec{C}|^2=256+144=400$.",
      r"$BG=20$."], r"$20$"),
16: ([B % (r"$\angle A=90^{\circ}$, $AG=20$, $GD=6$, $GD\perp CB$.",
           r"$DC$."),
      r"$AM=\dfrac32\cdot20=30=\dfrac{CB}{2}$, demak $CB=60$, $CM=30$.",
      r"$GM=10$, $DM=\sqrt{10^2-6^2}=8$.",
      r"$DC=30-8=22$."], r"$22$"),
17: ([B % (r"$GD\perp BC$, $CD=16$, $BD=20$, $\angle A=90^{\circ}$.",
           r"$GD$."),
      r"$CB=36$, $CM=18$, $DM=18-16=2$.",
      r"$AM=\dfrac{CB}{2}=18$, $GM=6$.",
      r"$GD=\sqrt{6^2-2^2}=4\sqrt2$."], r"$4\sqrt2$"),
18: ([B % (r"$AE$ --- balandlik, $CE=15$, $GE=8$.", r"$GD$."),
      r"$G$ balandlikda yotgani uchun $AE$ ayni vaqtda mediana: "
      r"$AC=AB$, $CB=30$.",
      r"$AE=3\cdot8=24$, $AC=\sqrt{24^2+15^2}=\sqrt{801}$.",
      r"$CD^2=\dfrac{2\cdot30^2+2\cdot801-801}{4}=\dfrac{2601}{4}$, "
      r"$CD=25{,}5$.",
      r"$GD=\dfrac{25{,}5}{3}=8{,}5$."], r"$8{,}5$"),
19: ([B % (r"$\angle ACG=\angle GCB$, $BC=25$, $AB=40$.", r"$CG$."),
      r"$CD$ mediana ham bissektrisa, demak $CA=CB=25$.",
      r"$AD=20$, $CD=\sqrt{625-400}=15$.",
      r"$CG=\dfrac23\cdot15=10$."], r"$10$"),
20: ([B % (r"$AE$ --- balandlik, $CG=15$, $BE=10$.", r"$AG$."),
      r"$AE$ mediana ham: $AC=AB$, $CB=20$.",
      r"$CD=\dfrac32\cdot15=22{,}5$; "
      r"$CD^2=\dfrac{2\cdot400+AC^2}{4}$: $AC=35$.",
      r"$AE=\sqrt{35^2-10^2}=15\sqrt5$, "
      r"$AG=\dfrac23\cdot15\sqrt5=10\sqrt5$."], r"$10\sqrt5$"),
21: ([B % (r"$\angle ACG=\angle GCB$, $BC=30$, $AB=36$.", r"$CG$."),
      r"$CA=CB=30$, $AD=18$.",
      r"$CD=\sqrt{900-324}=24$, $CG=\dfrac23\cdot24=16$."], r"$16$"),
22: ([B % (r"$AD$ --- mediana, $AC=6$, $BC=8$, $AB=10$.", r"$AD$."),
      MU,
      r"$AD^2=\dfrac{2\cdot36+2\cdot100-64}{4}=52$, "
      r"$AD=2\sqrt{13}$."], r"$2\sqrt{13}$"),
23: ([B % (r"$AD$ --- mediana, $AC=8$, $BC=10$, $AB=12$.", r"$AD$."),
      MU,
      r"$AD^2=\dfrac{2\cdot64+2\cdot144-100}{4}=79$, "
      r"$AD=\sqrt{79}$."], r"$\sqrt{79}$"),
24: ([B % (r"$AC=10$, $AB=14$, $GE=3$.", r"$CE$."),
      r"$AE=3\cdot3=9$.",
      r"$81=\dfrac{2\cdot100+2\cdot196-CB^2}{4}$: $CB^2=268$.",
      r"$CE=\dfrac{CB}{2}=\sqrt{67}$."], r"$\sqrt{67}$"),
25: ([B % (r"$GE=4$, $GB=16$, $GD=5$.", r"$CF$."),
      r"$AG=8$, $CG=10$, $BG=16$.",
      V + r" $|\vec{B}|^2=|\vec{A}|^2+|\vec{C}|^2+2\vec{A}\vec{C}$: "
      r"$2\vec{A}\vec{C}=92$.",
      r"$AC^2=64+100-92=72$, $AC=6\sqrt2$.",
      r"$CF=\dfrac{AC}{2}=3\sqrt2$."], r"$3\sqrt2$"),
26: ([B % (r"$AG=16$, $CG=18$, $AC=20$.", r"$BG$."),
      r"$2\vec{A}\vec{C}=256+324-400=180$.",
      r"$BG^2=256+324+180=760$, $BG=2\sqrt{190}$."],
     r"$2\sqrt{190}$"),
27: ([B % (r"$AG=10$, $BG=12$, $AC=14$.", r"$CG$."),
      r"$\vec{C}=-(\vec{A}+\vec{B})$; "
      r"$AC^2=|2\vec{A}+\vec{B}|^2=400+144+4\vec{A}\vec{B}=196$: "
      r"$\vec{A}\vec{B}=-87$.",
      r"$CG^2=100+144-174=70$, $CG=\sqrt{70}$."], r"$\sqrt{70}$"),
28: ([B % (r"$AB=12$, $AC=14$, $CD=8$.", r"$GD$."),
      r"$BC=16$; "
      r"$AD^2=\dfrac{2\cdot144+2\cdot196-256}{4}=106$.",
      r"$GD=\dfrac{AD}{3}=\dfrac{\sqrt{106}}{3}$."],
     r"$\dfrac{\sqrt{106}}{3}$"),
29: ([B % (r"$AB=12$, $AC=16$, $AG=6$.", r"$BD$."),
      r"$AD=\dfrac32\cdot6=9$.",
      r"$81=\dfrac{2\cdot144+2\cdot256-BC^2}{4}$: $BC^2=476$.",
      r"$BD=\dfrac{BC}{2}=\sqrt{119}$."], r"$\sqrt{119}$"),
30: ([B % (r"$\angle A=90^{\circ}$, $GE=3$, $DG=4$.", r"$AG$."),
      r"$BG=8$, $CG=6$.",
      r"To'g'ri burchak sharti: $2|\vec{B}|^2+5\vec{B}\vec{C}"
      r"+2|\vec{C}|^2=0$, $\vec{B}\vec{C}=-40$.",
      r"$AG^2=64+36-80=20$, $AG=2\sqrt5$."], r"$2\sqrt5$"),
31: ([B % (r"$\angle A=90^{\circ}$, $GD=5$, $BC=20$.", r"$EG$."),
      r"$CD=15$: $\dfrac{2\cdot400+2b^2-c^2}{4}=225$ va "
      r"$b^2+c^2=400$.",
      r"$b^2=\dfrac{500}{3}$, $c^2=\dfrac{700}{3}$.",
      r"$BE^2=\dfrac{2\cdot400+2c^2-b^2}{4}=275$, $BE=5\sqrt{11}$.",
      r"$EG=\dfrac{BE}{3}=\dfrac{5\sqrt{11}}{3}$."],
     r"$\dfrac{5\sqrt{11}}{3}$"),
32: ([B % (r"$AG\perp CG$, $AC=10$, $DB=6$.", r"$AE$."),
      r"$|\vec{A}|^2+|\vec{C}|^2=100$; $CB=12$: "
      r"$4|\vec{C}|^2+|\vec{A}|^2=144$.",
      r"$|\vec{C}|^2=\dfrac{44}{3}$, $|\vec{A}|^2=\dfrac{256}{3}$.",
      r"$AB^2=4|\vec{A}|^2+|\vec{C}|^2=356$, $AB=2\sqrt{89}$.",
      r"$AE=\dfrac{AB}{2}=\sqrt{89}$."], r"$\sqrt{89}$"),
33: ([B % (r"$AG\perp CG$, $BD=7$, $EB=6$.", r"$AC$."),
      r"$CB=14$: $4|\vec{C}|^2+|\vec{A}|^2=196$; "
      r"$AB=12$: $4|\vec{A}|^2+|\vec{C}|^2=144$.",
      r"Qo'shsak $5(|\vec{A}|^2+|\vec{C}|^2)=340$.",
      r"$AC^2=|\vec{A}|^2+|\vec{C}|^2=68$, $AC=2\sqrt{17}$."],
     r"$2\sqrt{17}$"),
34: ([B % (r"$CG=12$, $GE=4$, $\angle AGD=60^{\circ}$.", r"$AD$."),
      r"$AG=2\cdot4=8$, $GD=\dfrac{12}{2}=6$.",
      r"$AD^2=64+36-2\cdot8\cdot6\cdot\cos60^{\circ}=52$.",
      r"$AD=2\sqrt{13}$."], r"$2\sqrt{13}$"),
35: ([B % (r"$GD=6$, $GE=4$, $\angle AGC=120^{\circ}$.", r"$BG$."),
      r"$AG=8$, $CG=12$.",
      r"$BG^2=64+144+2\cdot8\cdot12\cdot\dfrac12=112$.",
      r"$BG=4\sqrt7$."], r"$4\sqrt7$"),
36: ([B % (r"$S(ABC)=100$, $AC=20$, $FG\perp AC$.", r"$FG$."),
      r"$G$ uchburchakni teng yuzali uch qismga bo'ladi: "
      r"$S(AGC)=\dfrac{100}{3}$.",
      r"$\dfrac12\cdot20\cdot FG=\dfrac{100}{3}$, "
      r"$FG=\dfrac{10}{3}$."], r"$\dfrac{10}{3}$"),
37: ([B % (r"$AC=12$, $FG=4$, $FG\perp AC$.", r"$S(ABC)$."),
      r"$S(AGC)=\dfrac12\cdot12\cdot4=24$.",
      r"$S(ABC)=3\cdot24=72$."], r"$72$"),
38: ([B % (r"$CD$ --- mediana, $S(ABC)=120$.", r"$S(ACD)$."),
      r"Mediana yuzani teng ikkiga bo'ladi.",
      r"$S(ACD)=60$."], r"$60$"),
39: ([B % (r"$S(ACD)=5x-20$, $S(CDB)=3x+40$.", r"$S(ABC)$."),
      r"Yuzalar teng: $5x-20=3x+40$, $x=30$.",
      r"Har biri $130$, $S(ABC)=260$."], r"$260$"),
40: ([B % (r"$AC=10$, $CD=8$, $\angle ACD=60^{\circ}$.", r"$S(ABC)$."),
      r"$S(ACD)=\dfrac12\cdot10\cdot8\cdot\sin60^{\circ}=20\sqrt3$.",
      r"$S(ABC)=2\cdot20\sqrt3=40\sqrt3$."], r"$40\sqrt3$"),
41: ([B % (r"$BC=8$, $CD=6$, $\angle BCD=30^{\circ}$.", r"$S(ABC)$."),
      r"$S(BCD)=\dfrac12\cdot8\cdot6\cdot\dfrac12=12$.",
      r"$S(ABC)=24$."], r"$24$"),
42: ([B % (r"$S(CGE)=40-x$, $S(AGD)=y+10$.", r"$x+y$."),
      OL,
      r"$40-x=y+10$, $x+y=30$."], r"$30$"),
43: ([B % (r"$S(AFG)=20$.", r"$S(AGB)$."),
      OL + r" Demak $S=6\cdot20=120$.",
      r"$S(AGB)$ ikkita bo'lakdan iborat: $2\cdot20=40$."], r"$40$"),
44: ([B % (r"$S(AFG)=10$.", r"$S(CGB)$."),
      OL,
      r"$S(CGB)=2\cdot10=20$."], r"$20$"),
45: ([B % (r"$S(AFG)=x$, $S(CGE)=y$, $S(BGD)=z$, $x+2y=30$.",
           r"$x+y+z$."),
      OL + r" Demak $x=y=z$.",
      r"$3x=30$, $x=10$; $x+y+z=30$."], r"$30$"),
46: ([B % (r"$\angle A=90^{\circ}$, $AC=20$, $AB=24$.", r"$S(BGC)$."),
      r"$S(ABC)=\dfrac12\cdot20\cdot24=240$.",
      r"$S(BGC)=\dfrac{240}{3}=80$."], r"$80$"),
47: ([B % (r"$\angle A=90^{\circ}$, $AC=25$, $AB=36$.", r"$S(BGC)$."),
      r"$S(ABC)=\dfrac12\cdot25\cdot36=450$.",
      r"$S(BGC)=150$."], r"$150$"),
48: ([B % (r"$AG\perp CG$, $BG=10$, $GC=6$.", r"$S(ABC)$."),
      r"$\vec{A}\vec{C}=0$ va $\vec{A}=-(\vec{B}+\vec{C})$ dan "
      r"$\vec{B}\vec{C}=-36$.",
      r"$S(GBC)=\dfrac12\sqrt{|\vec{B}|^2|\vec{C}|^2"
      r"-(\vec{B}\vec{C})^2}=\dfrac12\cdot48=24$.",
      r"$S(ABC)=3\cdot24=72$."], r"$72$"),
49: ([B % (r"$S(CGE)=x+10$, $S(DGEB)=3x-40$.", r"$S(ABC)$."),
      OL + r" $DGEB$ --- ikkita bo'lak.",
      r"$2(x+10)=3x-40$, $x=60$.",
      r"$\dfrac{S}{6}=70$, $S=420$."], r"$420$"),
50: ([B % (r"$AD$ --- mediana, $AB=10$, $AC=12$, $AD=8$.",
           r"$S(ABC)$."),
      r"Medianani ikki barobar uzaytirsak, tomonlari $10$, $12$, "
      r"$16$ bo'lgan uchburchak hosil bo'ladi; uning yuzi $S(ABC)$ "
      r"ga teng.",
      r"$p=19$: $S=\sqrt{19\cdot9\cdot7\cdot3}=3\sqrt{399}$."],
     r"$3\sqrt{399}$"),
51: ([B % (r"$AD$ --- mediana, $AB=12$, $AC=14$, $AD=8$.",
           r"$S(ABC)$."),
      r"Tomonlari $12$, $14$, $16$ bo'lgan uchburchak yuzi.",
      r"$p=21$: $S=\sqrt{21\cdot9\cdot7\cdot5}=21\sqrt{15}$."],
     r"$21\sqrt{15}$"),
52: ([B % (r"$AG=10$, $GD=8$, $\angle AGD=45^{\circ}$.", r"$S(ABC)$."),
      r"$S(AGD)=\dfrac12\cdot10\cdot8\cdot\dfrac{\sqrt2}{2}"
      r"=20\sqrt2$.",
      OL,
      r"$S=6\cdot20\sqrt2=120\sqrt2$."], r"$120\sqrt2$"),
53: ([B % (r"$GE=6$, $GD=8$, $\angle AGC=120^{\circ}$.", r"$S(ABC)$."),
      r"$AG=12$, $CG=16$.",
      r"$S(AGC)=\dfrac12\cdot12\cdot16\cdot\dfrac{\sqrt3}{2}"
      r"=48\sqrt3$.",
      r"$S=3\cdot48\sqrt3=144\sqrt3$."], r"$144\sqrt3$"),
54: ([B % (r"$GE=5$, $GD=6$, $\angle EGC=60^{\circ}$.", r"$S(ABC)$."),
      r"$CG=12$.",
      r"$S(EGC)=\dfrac12\cdot5\cdot12\cdot\dfrac{\sqrt3}{2}"
      r"=15\sqrt3$.",
      OL,
      r"$S=6\cdot15\sqrt3=90\sqrt3$."], r"$90\sqrt3$"),
55: ([B % (r"$AG=6$, $BC=16$, $\angle BAG=\angle GAC$.", r"$S(GAC)$."),
      r"Mediana ham bissektrisa, demak $AB=AC$ va $AD\perp BC$.",
      r"$AD=\dfrac32\cdot6=9$, $S(ABC)=\dfrac12\cdot16\cdot9=72$.",
      r"$S(GAC)=\dfrac{72}{3}=24$."], r"$24$"),
56: ([B % (r"$BD$ --- mediana, $AC=12$.", r"$CD$."),
      r"$D$ --- $AC$ ning o'rtasi.",
      r"$CD=6$."], r"$6$"),
57: ([B % (r"$AB=12$, $BC=10$, $AD$ va $CE$ --- medianalar.",
           r"$BE-BD$."),
      r"$BE=\dfrac{AB}{2}=6$, $BD=\dfrac{BC}{2}=5$.",
      r"$BE-BD=1$."], r"$1$"),
58: ([B % (r"$AE=4$, $CD=5$, $BF=6$ (medianalar asoslari).",
           r"$P_{ABC}$."),
      r"$AC=2\cdot4=8$, $BC=2\cdot5=10$, $AB=2\cdot6=12$.",
      r"$P=30$."], r"$30$"),
59: ([B % (r"$GD=4$.", r"$AG$."),
      M,
      r"$AG=8$."], r"$8$"),
60: ([B % (r"Teng yonli uchburchak, $AC=24$, $AB=15$.",
           r"$B$ dan og'irlik markazigacha masofa."),
      r"$AC$ ga tushirilgan mediana ayni vaqtda balandlik: "
      r"$m=\sqrt{15^2-12^2}=9$.",
      r"$BG=\dfrac23\cdot9=6$."], r"$6$"),
61: ([B % (r"Muntazam uchburchak, tomoni $6\sqrt3$.", r"mediana."),
      r"$m=\dfrac{a\sqrt3}{2}$.",
      r"$m=\dfrac{6\sqrt3\cdot\sqrt3}{2}=9$."], r"$9$"),
62: ([B % (r"To'g'ri burchakli uchburchak, gipotenuza $24$.",
           r"to'g'ri burchak uchidan $G$ gacha masofa."),
      r"Gipotenuzaga mediana $=\dfrac{24}{2}=12$.",
      r"Masofa $=\dfrac23\cdot12=8$."], r"$8$"),
63: ([B % (r"Katetlari $15$ va $8$.", r"gipotenuzaga mediana."),
      r"Gipotenuza $=\sqrt{225+64}=17$.",
      r"$m=\dfrac{17}{2}=8{,}5$."], r"$8{,}5$"),
64: ([B % (r"Tomonlari $8$; $10$; $12$.", r"eng kichik mediana."),
      r"Eng kichik mediana eng katta tomonga tushiriladi.",
      MU,
      r"$m^2=\dfrac{2\cdot64+2\cdot100-144}{4}=46$, "
      r"$m=\sqrt{46}$."], r"$\sqrt{46}$"),
65: ([B % (r"Gipotenuzaga mediana $25$, balandlik $24$.",
           r"$S(ABC)$."),
      r"Gipotenuza $=2\cdot25=50$.",
      r"$S=\dfrac12\cdot50\cdot24=600$."], r"$600$"),
66: ([B % (r"$AD$ va $CE$ medianalar, to'rtburchak yuzi $12$.",
           r"$S(ABC)$."),
      OL + r" To'rtburchak ikkita bo'lakdan iborat.",
      r"$\dfrac{S}{3}=12$, $S=36$."], r"$36$"),
67: ([B % (r"$AD$ --- balandlik, $BM$ --- mediana, $AC=24$.", r"$MD$."),
      r"$ADC$ to'g'ri burchakli, $M$ --- gipotenuza $AC$ ning "
      r"o'rtasi.",
      r"$MD=\dfrac{AC}{2}=12$."], r"$12$"),
68: ([B % (r"$AB=3$, $BC=5$, $BM=2$ (mediana).", r"$\angle ABM$."),
      MU,
      r"$4=\dfrac{2\cdot9+2\cdot25-AC^2}{4}$: $AC^2=52$, "
      r"$AM=\sqrt{13}$.",
      r"$\cos\angle ABM=\dfrac{9+4-13}{2\cdot3\cdot2}=0$.",
      r"$\angle ABM=90^{\circ}$."], r"$90^{\circ}$"),
69: ([B % (r"$AB=BC$, $CM$ --- mediana, $CD$ --- balandlik, "
           r"$BM=8{,}5$, $MD=6{,}5$.", r"$S(MDC)$."),
      r"$M$ --- $AB$ ning o'rtasi: $AB=BC=17$; $BD=15$.",
      r"$CD=\sqrt{17^2-15^2}=8$.",
      r"$S(MDC)=\dfrac12\cdot6{,}5\cdot8=26$."], r"$26$"),
70: ([B % (r"$CM$ --- gipotenuzaga mediana, $M$ dan katetlargacha "
           r"masofalar $6$ va $8$.", r"$AB$."),
      r"$M$ --- gipotenuza o'rtasi, masofalar katetlarning "
      r"yarmiga teng: katetlar $12$ va $16$.",
      r"$AB=\sqrt{144+256}=20$."], r"$20$"),
71: ([B % (r"$AG\perp CG$, $CG=16$, $BG=20$.", r"$S(GBC)$."),
      r"$\vec{B}\vec{C}=-|\vec{C}|^2=-256$.",
      r"$S(GBC)=\dfrac12\sqrt{400\cdot256-256^2}"
      r"=\dfrac12\cdot192=96$."], r"$96$"),
72: ([B % (r"$G_1$, $G_2$ --- $ACD$ va $BCD$ markazlari, $AD=BD$.",
           r"$\dfrac{S(CG_1G_2)}{S(ACB)}$."),
      r"$A(0;0)$, $B(2;0)$, $D(1;0)$, $C(c_1;c_2)$ deb olamiz.",
      r"$G_1G_2=\dfrac23$, $C$ dan ular chizig'igacha masofa "
      r"$\dfrac{2c_2}{3}$.",
      r"$\dfrac{S(CG_1G_2)}{S(ACB)}"
      r"=\dfrac{2c_2/9}{c_2}=\dfrac{2}{9}$."], r"$\dfrac{2}{9}$"),
73: ([B % (r"$BM$ --- mediana, $\angle ABM=45^{\circ}$, "
           r"$\angle CBM=15^{\circ}$, $BM=\sqrt6$.", r"$BC$."),
      r"$AM=MC$ shartidan "
      r"$\dfrac{\sin45^{\circ}}{\sin A}"
      r"=\dfrac{\sin15^{\circ}}{\sin C}$, $A+C=120^{\circ}$.",
      r"Bundan $\angle A\approx98{,}8^{\circ}$, "
      r"$\angle C\approx21{,}2^{\circ}$.",
      r"$BC=\dfrac{BM\sin(45^{\circ}+A)}{\sin C}=4$."], r"$4$"),
74: ([B % (r"$BE$ --- mediana, $BE$ va $BC$ orasidagi burchak "
           r"$30^{\circ}$, $AD$ --- balandlik, $AC=10$, $BD=AE$.",
           r"$BE$."),
      r"$AE=\dfrac{AC}{2}=5$, demak $BD=5$.",
      r"$B(0;0)$, $D(5;0)$, $A(5;h)$, $C(c;0)$: "
      r"$h=\dfrac{5+c}{\sqrt3}$ va $(c-5)^2+h^2=100$.",
      r"$c=10$, $h=5\sqrt3$; "
      r"$BE=\sqrt{7{,}5^2+(2{,}5\sqrt3)^2}=5\sqrt3$."],
     r"$5\sqrt3$"),
75: ([B % (r"Tomonlari $10$; $10$; $12$.",
           r"$G$ va ichki markaz orasidagi masofa."),
      r"$h=8$, $G$ asosdan $\dfrac{8}{3}$ balandlikda.",
      r"$r=\dfrac{S}{p}=\dfrac{48}{16}=3$.",
      r"Masofa $=\left|3-\dfrac83\right|=\dfrac13$."],
     r"$\dfrac{1}{3}$"),
76: ([B % (r"$AB=17$, $BC=11$, $AC=14$.",
           r"$G$ dan $AC$ gacha masofa."),
      r"$p=21$, $S=\sqrt{21\cdot4\cdot10\cdot7}=14\sqrt{30}$.",
      r"$B$ dan $AC$ gacha masofa $=\dfrac{2S}{AC}=2\sqrt{30}$.",
      r"$G$ uchun bu masofaning uchdan biri: "
      r"$\dfrac{2\sqrt{30}}{3}$."], r"$\dfrac{2\sqrt{30}}{3}$"),
77: ([B % (r"$D$ va $E$ $BC$ ni teng uch qismga bo'ladi, "
           r"$AD^2-AE^2=1$.", r"$\left|AB^2-AC^2\right|$."),
      r"$B(0;0)$, $C(a;0)$, $A(x;y)$: "
      r"$AD^2-AE^2=\dfrac{2ax}{3}-\dfrac{a^2}{3}$.",
      r"$AB^2-AC^2=2ax-a^2=3\left(AD^2-AE^2\right)$.",
      r"$\left|AB^2-AC^2\right|=3$."], r"$3$"),
78: ([B % (r"$\angle C=90^{\circ}$, $AD$ va $CE$ medianalar "
           r"perpendikulyar.", r"$\ctg(\angle CBA)$."),
      r"$C(0;0)$, $B(a;0)$, $A(0;b)$: "
      r"$\vec{AD}=\left(\dfrac{a}{2};-b\right)$, "
      r"$\vec{CE}=\left(\dfrac{a}{2};\dfrac{b}{2}\right)$.",
      r"$\dfrac{a^2}{4}-\dfrac{b^2}{2}=0$: $a=b\sqrt2$.",
      r"$\ctg\angle CBA=\dfrac{a}{b}=\sqrt2$."], r"$\sqrt2$"),
79: ([B % (r"$\dfrac{AP}{PD}=\dfrac12$, $\dfrac{BQ}{QE}=\dfrac23$, "
           r"$S(ABC)=30$.", r"$S(PQG)$."),
      r"$A(0;0)$, $B(1;0)$, $C(0;1)$ deb olamiz: "
      r"$G\left(\dfrac13;\dfrac13\right)$, "
      r"$P\left(\dfrac16;\dfrac16\right)$, "
      r"$Q\left(\dfrac35;\dfrac15\right)$.",
      r"$S(PQG)=\dfrac{1}{30}$, $S(ABC)=\dfrac12$: nisbat "
      r"$\dfrac{1}{15}$.",
      r"$S(PQG)=\dfrac{30}{15}=2$."], r"$2$"),
80: ([B % (r"$AD$ --- mediana, $AK=\dfrac{BC}{2}$, "
           r"$\angle ADC=120^{\circ}$.", r"$\dfrac{AB}{KC}$."),
      r"$D$ ni bosh nuqta olamiz: $BD=DC=m$, $AD=t$, "
      r"$AK=m$ va $DK=t-m$.",
      r"$AB^2=m^2-mt+t^2$ va $KC^2=m^2-mt+t^2$.",
      r"$\dfrac{AB}{KC}=1$."], r"$1$"),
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
            kalit = "idcgeo-b9-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 9-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 9-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 108 AND 120 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b9-%')",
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
                                + "_b9kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
