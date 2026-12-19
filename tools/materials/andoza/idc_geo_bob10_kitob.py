# -*- coding: utf-8 -*-
"""IDC "Geometriya" 10-bobining 94 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_10-mavzu_asl.tex` dan o'qiladi
(121--136-betlar, 94/94 masala, 74 chizma). Javoblar kitobning
136-betidagi kalit bilan `idc_sifat.py --bob 10` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob10_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob10_kitob.py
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
       "IDC_geometriya_10-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-238.json"

SUBTOPIC = 167
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 10-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (5, 6, 7, 71, 74):
    USUL[_n] = 1
for _n in (72, 73, 78):
    USUL[_n] = 3
for _n in (1, 2, 3, 4):
    USUL[_n] = 4
for _n in (33, 34, 35, 36, 44, 45, 46):
    USUL[_n] = 5
for _n in (8, 9, 10, 11, 25, 26, 27, 28):
    USUL[_n] = 7
for _n in (12, 19, 20, 21, 22, 23, 24, 75, 76, 77):
    USUL[_n] = 8
for _n in (13, 14, 15, 16, 17, 18, 49, 50, 79):
    USUL[_n] = 12
for _n in (29, 30, 31, 32):
    USUL[_n] = 13
for _n in (37, 38, 39, 40, 47, 48):
    USUL[_n] = 14
for _n in (41, 42, 43, 88):
    USUL[_n] = 15
for _n in (51, 52, 53, 54, 55):
    USUL[_n] = 16
for _n in (56, 57, 58, 59, 60, 61):
    USUL[_n] = 17
for _n in (62, 63, 64):
    USUL[_n] = 18
for _n in (65, 66, 80, 81):
    USUL[_n] = 19
for _n in (67, 68, 69, 70, 82, 83):
    USUL[_n] = 20
for _n in (84, 85):
    USUL[_n] = 21
for _n in (86, 87):
    USUL[_n] = 22
for _n in (89, 93, 94):
    USUL[_n] = 23
USUL[90] = 24
for _n in (91, 92):
    USUL[_n] = 25

BALL = {}
for _n in range(1, 95):
    if _n <= 12:
        BALL[_n] = 1
    elif _n <= 32:
        BALL[_n] = 2
    elif _n <= 60:
        BALL[_n] = 3
    elif _n <= 83:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

O = (r"O'xshash uchburchaklarda mos tomonlar proporsional.")
T = (r"Tales teoremasi: $\dfrac{AD}{DB}=\dfrac{AE}{EC}$.")
K = (r"$DE\parallel BC$ bo'lgani uchun "
     r"$\dfrac{DE}{BC}=\dfrac{AD}{AB}$.")

YECHIMLAR = {
1: ([B % (r"$\triangle ABC\sim\triangle MNK$, $\angle BAC=72^{\circ}$, "
          r"$\angle ABC=64^{\circ}$.", r"$\angle MKN$."),
     r"$\angle ACB=180^{\circ}-72^{\circ}-64^{\circ}=44^{\circ}$.",
     r"$\angle MKN=\angle ACB=44^{\circ}$."], r"$44^{\circ}$"),
2: ([B % (r"$\angle NMK=84^{\circ}$, $\angle NKM=48^{\circ}$.",
          r"$\angle ABC$."),
     r"$\angle MNK=180^{\circ}-84^{\circ}-48^{\circ}=48^{\circ}$.",
     r"$\angle ABC=\angle MNK=48^{\circ}$."], r"$48^{\circ}$"),
3: ([B % (r"Chizmadagi teng burchak va teng tomon belgilari.",
          r"o'xshashlikni yozish."),
     r"Belgilarga ko'ra $\angle A=\angle N$, $\angle B=\angle M$, "
     r"$\angle C=\angle K$.",
     r"$ABC\sim NMK$."], r"$ABC\sim NMK$"),
4: ([B % (r"$\angle B=64^{\circ}$, $\angle C=32^{\circ}$; "
          r"$\angle N=64^{\circ}$, $\angle M=84^{\circ}$.",
          r"o'xshashlikni yozish."),
     r"$\angle A=180^{\circ}-64^{\circ}-32^{\circ}=84^{\circ}=\angle M$; "
     r"$\angle B=\angle N$.",
     r"$ABC\sim MNK$."], r"$ABC\sim MNK$"),
5: ([B % (r"$AB=10$, $BC=15$, $AC=20$, $MN=4$.", r"$x+y$."),
     r"$k=\dfrac{AB}{MN}=\dfrac{10}{4}=2{,}5$.",
     r"$y=NK=\dfrac{15}{2{,}5}=6$, $x=MK=\dfrac{20}{2{,}5}=8$.",
     r"$x+y=14$."], r"$14$"),
6: ([B % (r"$AB=15$, $BC=20$, $AC=30$, $MN=9$.", r"$x-y$."),
     r"$k=\dfrac{15}{9}=\dfrac53$.",
     r"$y=12$, $x=18$; $x-y=6$."], r"$6$"),
7: ([B % (r"$AB=12$, $AC=18$, $MN=4$, $NK=5$.", r"$y+2x$."),
     r"$k=\dfrac{12}{4}=3$.",
     r"$y=BC=3\cdot5=15$, $x=MK=\dfrac{18}{3}=6$.",
     r"$y+2x=15+12=27$."], r"$27$"),
8: ([B % (r"$DE\parallel BC$, $AD=6$, $AE=5$, $BD=9$.", r"$EC$."),
     T,
     r"$\dfrac{6}{9}=\dfrac{5}{x}$, $x=7{,}5$."], r"$7{,}5$"),
9: ([B % (r"$DE\parallel BC$, $AE=4$, $BD=6$, $EC=8$.", r"$AD$."),
     T,
     r"$\dfrac{x}{6}=\dfrac48$, $x=3$."], r"$3$"),
10: ([B % (r"$DE\parallel BC$, $AD=18$, $BD=9$, $CE=7$.", r"$AE$."),
      T,
      r"$\dfrac{18}{9}=\dfrac{x}{7}$, $x=14$."], r"$14$"),
11: ([B % (r"$DE\parallel BC$, $AB:AD=3:2$, $CE=x-2$, $AE=x+3$.",
           r"$x$."),
      r"$\dfrac{AE}{AC}=\dfrac{AD}{AB}=\dfrac23$.",
      r"$\dfrac{x+3}{2x+1}=\dfrac23$: $3x+9=4x+2$, $x=7$."], r"$7$"),
12: ([B % (r"$DE\parallel BC$, $AD:BD=2:1$, $DE=12$.", r"$BC$."),
      K,
      r"$\dfrac{12}{x}=\dfrac23$, $x=18$."], r"$18$"),
13: ([B % (r"$CD\parallel AB$, $AB=18$, $EB=6$, $CE=3$.", r"$CD$."),
      r"$\triangle CDE\sim\triangle BAE$ (vertikal va almashinuvchi "
      r"burchaklar).",
      r"$\dfrac{x}{18}=\dfrac36$, $x=9$."], r"$9$"),
14: ([B % (r"$CD\parallel AB$, $CD=8$, $AB=20$, $OB=10$.", r"$CO$."),
      r"$\dfrac{CO}{OB}=\dfrac{CD}{AB}=\dfrac{8}{20}$.",
      r"$x=10\cdot0{,}4=4$."], r"$4$"),
15: ([B % (r"$CD\parallel AB$, $CD=6$, $AB=12$, $AD=18$.", r"$DO$."),
      r"$\dfrac{DO}{OA}=\dfrac{CD}{AB}=\dfrac12$, ya'ni $AD$ uch "
      r"bo'lakdan iborat.",
      r"$x=\dfrac{18}{3}=6$."], r"$6$"),
16: ([B % (r"$CD\parallel AB$, $CD=12$, $AB=18$, $BC=25$.", r"$BO$."),
      r"$\dfrac{BO}{OC}=\dfrac{AB}{CD}=\dfrac{18}{12}=\dfrac32$.",
      r"$x=25\cdot\dfrac35=15$."], r"$15$"),
17: ([B % (r"$CD\parallel AB$, $2AO=5DO$, $AB+DC=35$.", r"$DC$."),
      r"$\dfrac{AO}{DO}=\dfrac52=\dfrac{AB}{DC}$.",
      r"$AB=25$, $DC=10$."], r"$10$"),
18: ([B % (r"$CD\parallel AB$, $3OD=OA$, $AB+DC=32$.", r"$DC$."),
      r"$\dfrac{OA}{OD}=3=\dfrac{AB}{DC}$.",
      r"$DC=\dfrac{32}{4}=8$."], r"$8$"),
19: ([B % (r"$DE\parallel BC$, $AD=6$, $BD=8$, $DE=9$.", r"$BC$."),
      K,
      r"$\dfrac{9}{x}=\dfrac{6}{14}$, $x=21$."], r"$21$"),
20: ([B % (r"$DE\parallel BC$, $AD=15$, $BD=6$, $BC=28$.", r"$DE$."),
      K,
      r"$\dfrac{x}{28}=\dfrac{15}{21}$, $x=20$."], r"$20$"),
21: ([B % (r"$DE\parallel BC$, $\dfrac{AD}{AB}=\dfrac35$, "
           r"$DE+BC=40$.", r"$BC$."),
      r"$\dfrac{DE}{BC}=\dfrac35$: $DE=3t$, $BC=5t$.",
      r"$8t=40$, $t=5$; $BC=25$."], r"$25$"),
22: ([B % (r"$DE\parallel BC$, $BC=20$, $AD=3BD$.", r"$DE$."),
      r"$\dfrac{AD}{AB}=\dfrac34$.",
      r"$x=20\cdot\dfrac34=15$."], r"$15$"),
23: ([B % (r"$DE\parallel BC$, $DE=16$, $BC=20$.", r"$AD:DB$."),
      r"$\dfrac{AD}{AB}=\dfrac{16}{20}=\dfrac45$.",
      r"$AD:DB=4:1$."], r"$4:1$"),
24: ([B % (r"$DE\parallel BC$, $AE=8$, $BD=9$, $AD=y$, $CE=x$.",
           r"$\dfrac{xy}{4}$."),
      T + r" Demak $\dfrac{y}{9}=\dfrac{8}{x}$.",
      r"$xy=72$, $\dfrac{xy}{4}=18$."], r"$18$"),
25: ([B % (r"$AB\parallel CD\parallel EF$, $AC=4$, $BD=5$, $EC=6$.",
           r"$DF$."),
      r"Tales teoremasi: "
      r"$\dfrac{AC}{CE}=\dfrac{BD}{DF}$.",
      r"$\dfrac46=\dfrac5x$, $x=7{,}5$."], r"$7{,}5$"),
26: ([B % (r"$AB\parallel CD\parallel EF$, $AC=4$, $DF=9$, "
           r"$BD=CE=x$.", r"$x$."),
      r"$\dfrac{4}{x}=\dfrac{x}{9}$.",
      r"$x^2=36$, $x=6$."], r"$6$"),
27: ([B % (r"$AC=6$, $CE=14$, $BD=x-1$, $DF=2x+2$.", r"$x$."),
      r"$\dfrac{6}{14}=\dfrac{x-1}{2x+2}$.",
      r"$12x+12=14x-14$, $x=13$."], r"$13$"),
28: ([B % (r"$AC=4$, $BD=6$, $DF=9$, $GE=2$, $CE=x$, $FH=y$.",
           r"$x+y$."),
      r"$\dfrac{4}{x}=\dfrac69$: $x=6$.",
      r"$\dfrac{x}{2}=\dfrac9y$: $y=3$.",
      r"$x+y=9$."], r"$9$"),
29: ([B % (r"$DE\parallel FG\parallel BC$, $AD=2k$, $DF=k$, "
           r"$FB=3k$, $EG=2$, $AE=x$, $GC=y$.", r"$y-x$."),
      r"$\dfrac{AD}{DF}=\dfrac{AE}{EG}$: $\dfrac{2k}{k}=\dfrac{x}{2}$, "
      r"$x=4$.",
      r"$\dfrac{DF}{FB}=\dfrac{EG}{GC}$: $\dfrac13=\dfrac2y$, $y=6$.",
      r"$y-x=2$."], r"$2$"),
30: ([B % (r"$DE\parallel FG\parallel BC$, $AE=8$, $EG=6$, $GC=12$.",
           r"$DE:FG:BC$."),
      r"Uchburchaklar $A$ uchidan o'xshash: nisbat $AE:AG:AC$.",
      r"$8:14:26=4:7:13$."], r"$4:7:13$"),
31: ([B % (r"$BC\parallel DE$, $EG\parallel AF$, $AD=9$, $BD=6$, "
           r"$EG=4$.", r"$AF$."),
      r"$\dfrac{AE}{AC}=\dfrac{AD}{AB}=\dfrac{9}{15}=0{,}6$.",
      r"$\dfrac{EG}{AF}=\dfrac{CE}{CA}=0{,}4$.",
      r"$x=\dfrac{4}{0{,}4}=10$."], r"$10$"),
32: ([B % (r"$BC\parallel DE$, $EG\parallel AF$, $AD=3$, $BD=12$, "
           r"$EG=6$.", r"$AF$."),
      r"$\dfrac{AE}{AC}=\dfrac{3}{15}=0{,}2$, "
      r"$\dfrac{CE}{CA}=0{,}8$.",
      r"$x=\dfrac{6}{0{,}8}=7{,}5$."], r"$7{,}5$"),
33: ([B % (r"$\angle ACD=\angle ABC$, $DC=15$, $AC=6$, $BC=2$, "
           r"$AB=5$.", r"$AD$."),
      r"$\dfrac{DC}{AB}=\dfrac{15}{5}=3$ va "
      r"$\dfrac{CA}{BC}=\dfrac62=3$, teng burchak orasida.",
      r"$\triangle DCA\sim\triangle ABC$, koeffitsient $3$.",
      r"$AD=3\cdot AC=18$."], r"$18$"),
34: ([B % (r"$\angle ACD=\angle ABC$, $DC=4$, $AC=6$, $BC=8$, "
           r"$AB=12$.", r"$AD$."),
      r"$\dfrac{CD}{BC}=\dfrac48=\dfrac12$ va "
      r"$\dfrac{CA}{BA}=\dfrac{6}{12}=\dfrac12$.",
      r"$\triangle DCA\sim\triangle ACB$, koeffitsient $\dfrac12$.",
      r"$AD=\dfrac{AC}{2}=3$."], r"$3$"),
35: ([B % (r"$\angle AED=\angle ABC$, $AE=8$, $AD=12$, $EC=16$.",
           r"$BD$."),
      r"$\angle A$ umumiy, demak "
      r"$\triangle AED\sim\triangle ABC$.",
      r"$\dfrac{AE}{AB}=\dfrac{AD}{AC}$: "
      r"$\dfrac{8}{12+x}=\dfrac{12}{24}$.",
      r"$12+x=16$, $x=4$."], r"$4$"),
36: ([B % (r"$\angle AED=\angle ABC$, $AE=8$, $AD=12$, $BD=4$.",
           r"$EC$."),
      r"$\dfrac{8}{16}=\dfrac{12}{8+x}$.",
      r"$8+x=24$, $x=16$."], r"$16$"),
37: ([B % (r"$\angle BAD=\angle BCD$, $BE=8$, $DE=6$, $DC=9$.",
           r"$AB$."),
      r"$\angle AEB=\angle CED$ (vertikal), demak "
      r"$\triangle ABE\sim\triangle CDE$.",
      r"$\dfrac{x}{9}=\dfrac86$, $x=12$."], r"$12$"),
38: ([B % (r"$\angle BAD=\angle BCD$, $AB=12$, $EB=6$, $ED=10$.",
           r"$CD$."),
      r"$\triangle CDE\sim\triangle ABE$.",
      r"$\dfrac{x}{12}=\dfrac{10}{6}$, $x=20$."], r"$20$"),
39: ([B % (r"$\angle BAD=\angle BCD$.", r"o'xshashlikni yozish."),
      r"$\angle A=\angle C$ va $\angle AEB=\angle CED$ (vertikal).",
      r"$AEB\sim CED$."], r"$AEB\sim CED$"),
40: ([B % (r"$\angle BAD=\angle BCD$, $BE=9$, $EC=21$, $AE=14$.",
           r"$ED$."),
      r"$\triangle AEB\sim\triangle CED$.",
      r"$\dfrac{AE}{CE}=\dfrac{BE}{DE}$: "
      r"$\dfrac{14}{21}=\dfrac{9}{x}$.",
      r"$x=\dfrac{27}{2}$."], r"$\dfrac{27}{2}$"),
41: ([B % (r"$\angle ABC=\angle CDE=90^{\circ}$, $AD=7$, $DC=8$, "
           r"$DE=6$.", r"$BE$."),
      r"$EC=\sqrt{6^2+8^2}=10$, $AC=15$.",
      r"$\triangle ABC\sim\triangle EDC$: "
      r"$\dfrac{BC}{DC}=\dfrac{AC}{EC}=1{,}5$, $BC=12$.",
      r"$BE=12-10=2$."], r"$2$"),
42: ([B % (r"$\angle ABC=\angle CDE=90^{\circ}$, $AD=19$, $DC=15$, "
           r"$DE=8$.", r"$BE$."),
      r"$EC=\sqrt{64+225}=17$, $AC=34$.",
      r"$\dfrac{BC}{15}=\dfrac{34}{17}=2$, $BC=30$.",
      r"$BE=30-17=13$."], r"$13$"),
43: ([B % (r"$\angle EAD=\angle CBD=\angle CDE=90^{\circ}$, "
           r"$ED=12$, $CD=3$, $AD=8$.", r"$BC$."),
      r"$\angle ADE+\angle BDC=90^{\circ}$ va "
      r"$\angle BDC+\angle BCD=90^{\circ}$, demak "
      r"$\angle ADE=\angle BCD$.",
      r"$\triangle ADE\sim\triangle BCD$: "
      r"$\dfrac{AD}{BC}=\dfrac{ED}{CD}=4$.",
      r"$BC=\dfrac84=2$."], r"$2$"),
44: ([B % (r"$AD=6$, $AE=4$, $DE=5$, $BD=6$, $EC=14$.", r"$BC$."),
      r"$\dfrac{AD}{AC}=\dfrac{6}{18}=\dfrac13$, "
      r"$\dfrac{AE}{AB}=\dfrac{4}{12}=\dfrac13$; $\angle A$ umumiy.",
      r"$\triangle ADE\sim\triangle ACB$, koeffitsient $3$.",
      r"$BC=3\cdot5=15$."], r"$15$"),
45: ([B % (r"$AD=6$, $AE=4$, $DE=6$, $BD=2$, $EC=8$.", r"$BC$."),
      r"$\dfrac{6}{12}=\dfrac{4}{8}=\dfrac12$.",
      r"$BC=2\cdot6=12$."], r"$12$"),
46: ([B % (r"$AD=5$, $AE=3$, $DE=3$, $BD=1$, $EC=7$.", r"$BC$."),
      r"$\dfrac{5}{10}=\dfrac36=\dfrac12$.",
      r"$BC=2\cdot3=6$."], r"$6$"),
47: ([B % (r"$AC=4$, $CO=2$, $AO=3$, $OB=6$, $OD=9$.", r"$BD$."),
      r"$\dfrac{AO}{DO}=\dfrac39=\dfrac13$ va "
      r"$\dfrac{CO}{BO}=\dfrac26=\dfrac13$; vertikal burchaklar teng.",
      r"$\triangle AOC\sim\triangle DOB$, koeffitsient $3$.",
      r"$BD=3\cdot4=12$."], r"$12$"),
48: ([B % (r"$AC=6$, $CO=5$, $AO=8$, $OB=10$, $OD=16$.", r"$BD$."),
      r"$\dfrac{8}{16}=\dfrac{5}{10}=\dfrac12$.",
      r"$BD=2\cdot6=12$."], r"$12$"),
49: ([B % (r"$AB\parallel CD$, $AB=4$, $CD=12$, $ED=9$.", r"$AE$."),
      r"$\triangle ABE\sim\triangle DCE$.",
      r"$\dfrac{x}{9}=\dfrac{4}{12}$, $x=3$."], r"$3$"),
50: ([B % (r"$AB\parallel CD$, $AB=8$, $CD=20$, $BC=21$.", r"$CO$."),
      r"$\dfrac{BO}{CO}=\dfrac{AB}{DC}=\dfrac{8}{20}=\dfrac25$.",
      r"$CO=21\cdot\dfrac57=15$."], r"$15$"),
51: ([B % (r"$AB\parallel EF\parallel CD$, $AB=10$, $CD=25$, "
           r"$AE=k$, $EC=2k$.", r"$EF$."),
      r"$EF=\dfrac{AB\cdot EC+CD\cdot AE}{AE+EC}$.",
      r"$EF=\dfrac{10\cdot2+25\cdot1}{3}=15$."], r"$15$"),
52: ([B % (r"$AB=12$, $CD=32$, $AE=2k$, $EC=3k$.", r"$EF$."),
      r"$EF=\dfrac{12\cdot3+32\cdot2}{5}=20$."], r"$20$"),
53: ([B % (r"$AB=14$, $CD=35$, $AE=4k$, $EC=3k$.", r"$EF$."),
      r"$EF=\dfrac{14\cdot3+35\cdot4}{7}=26$."], r"$26$"),
54: ([B % (r"$AB=10$, $EF=16$, $CD=28$.", r"$AE:EC$."),
      r"$16(p+q)=10q+28p$ ($p=AE$, $q=EC$).",
      r"$6q=12p$, $AE:EC=1:2$."], r"$1:2$"),
55: ([B % (r"$AB=7$, $EF=10$, $CD=16$.", r"$FD:BF$."),
      r"$10(BF+FD)=7FD+16BF$.",
      r"$3FD=6BF$, $FD:BF=2:1$."], r"$2:1$"),
56: ([B % (r"$BC\parallel EF\parallel AD$, $BC=2$, $AD=6$; $E$ --- "
           r"diagonallar kesishish nuqtasi.", r"$EF$."),
      r"Kesishish nuqtasidan yon tomongacha bo'lgan kesma "
      r"$\dfrac{BC\cdot AD}{BC+AD}$ ga teng.",
      r"$EF=\dfrac{2\cdot6}{8}=\dfrac32$."], r"$\dfrac{3}{2}$"),
57: ([B % (r"$BC=5$, $AD=20$.", r"$FE$."),
      r"$FE=\dfrac{5\cdot20}{25}=4$."], r"$4$"),
58: ([B % (r"$BC=12$, $AD=18$.", r"$FE$."),
      r"$FE=\dfrac{12\cdot18}{30}=7{,}2$."], r"$7{,}2$"),
59: ([B % (r"$BC=12$, $AD=18$; $FE$ --- kesishish nuqtasidan "
           r"o'tuvchi to'liq kesma.", r"$FE$."),
      r"To'liq kesma ikkita bir xil bo'lakdan iborat: "
      r"$FE=\dfrac{2\cdot BC\cdot AD}{BC+AD}$.",
      r"$FE=\dfrac{2\cdot12\cdot18}{30}=14{,}4$."], r"$14{,}4$"),
60: ([B % (r"$BC=12$, $AD=18$, $BF=2k$, $FA=k$.", r"$PQ$."),
      r"$FE=\dfrac{12\cdot1+18\cdot2}{3}=16$.",
      r"$FP=BC\cdot\dfrac{AF}{AB}=12\cdot\dfrac13=4$ va "
      r"$QE=4$.",
      r"$PQ=16-4-4=8$."], r"$8$"),
61: ([B % (r"$BC=16$, $AD=40$, $BF=3k$, $FA=k$.", r"$PQ$."),
      r"$FE=\dfrac{16\cdot1+40\cdot3}{4}=34$.",
      r"$FP=QE=16\cdot\dfrac14=4$.",
      r"$PQ=34-8=26$."], r"$26$"),
62: ([B % (r"$BC\parallel DE$, $CD$ --- bissektrisa, $AE=10$, "
           r"$EC=6$.", r"$BC$."),
      r"$\angle EDC=\angle DCB=\angle DCE$, demak $ED=EC=6$.",
      r"$\dfrac{DE}{BC}=\dfrac{AE}{AC}=\dfrac{10}{16}$.",
      r"$BC=\dfrac{6\cdot16}{10}=9{,}6$."], r"$9{,}6$"),
63: ([B % (r"$AD$ --- bissektrisa, $DE\parallel AC$, $BE=4$, "
           r"$AE=6$.", r"$AC$."),
      r"$\angle EDA=\angle DAC=\angle DAE$, demak $ED=EA=6$.",
      r"$\dfrac{BE}{BA}=\dfrac{ED}{AC}$: "
      r"$\dfrac{4}{10}=\dfrac{6}{x}$.",
      r"$x=15$."], r"$15$"),
64: ([B % (r"$AD$ --- bissektrisa, $DE\parallel AC$, $BE=9$, "
           r"$AE=6$.", r"$AC$."),
      r"$ED=EA=6$; $\dfrac{9}{15}=\dfrac{6}{x}$.",
      r"$x=10$."], r"$10$"),
65: ([B % (r"$\angle A=90^{\circ}$, $ADEF$ --- kvadrat, $AC=4$, "
           r"$AB=12$.", r"$DE$."),
      r"Kvadrat tomoni $\dfrac{ab}{a+b}$.",
      r"$x=\dfrac{4\cdot12}{16}=3$."], r"$3$"),
66: ([B % (r"$\angle A=90^{\circ}$, $ADEF$ --- kvadrat, $AC=30$, "
           r"$AB=40$.", r"$P(ADEF)$."),
      r"$a=\dfrac{30\cdot40}{70}=\dfrac{120}{7}$.",
      r"$P=4a=\dfrac{480}{7}$."], r"$\dfrac{480}{7}$"),
67: ([B % (r"$EFDG$ --- to'g'ri to'rtburchak, $BE=2$, $GC=8$.",
           r"$EF$."),
      r"$EF=BE\cdot\tg B$ va $GD=GC\cdot\tg C$, "
      r"$\tg B=\dfrac{1}{\tg C}$.",
      r"$\dfrac{2}{\tg C}=8\tg C$: $\tg C=\dfrac12$.",
      r"$x=8\cdot\dfrac12=4$."], r"$4$"),
68: ([B % (r"$EFDG$ --- to'g'ri to'rtburchak, $BE=4$, $GC=5$.",
           r"$EF$."),
      r"$\dfrac{4}{\tg C}=5\tg C$: $\tg C=\dfrac{2}{\sqrt5}$.",
      r"$x=5\cdot\dfrac{2}{\sqrt5}=2\sqrt5$."], r"$2\sqrt5$"),
69: ([B % (r"$DEFG$ --- kvadrat, $AC=12$, $BH=6$.", r"$FG$."),
      r"Asosga o'tirgan kvadrat tomoni "
      r"$\dfrac{AC\cdot BH}{AC+BH}$.",
      r"$x=\dfrac{72}{18}=4$."], r"$4$"),
70: ([B % (r"$DEFG$ --- kvadrat, $AC=60$, $BH=40$.", r"$P(DEFG)$."),
      r"$a=\dfrac{60\cdot40}{100}=24$.",
      r"$P=96$."], r"$96$"),
71: ([B % (r"Mos tomonlar nisbati $2$, kichik perimetr $10$.",
           r"katta perimetr."),
      r"Perimetrlar nisbati koeffitsientga teng.",
      r"$P=2\cdot10=20$."], r"$20$"),
72: ([B % (r"Mos tomonlar nisbati $3$, perimetrlar ayirmasi $30$.",
           r"kichik perimetr."),
      r"$3p-p=30$.",
      r"$p=15$."], r"$15$"),
73: ([B % (r"Perimetrlar nisbati $3:4$, mos tomonlar ayirmasi $9$.",
           r"kichik tomon."),
      r"Tomonlar $3k$ va $4k$: $k=9$.",
      r"Kichik tomon $=27$."], r"$27$"),
74: ([B % (r"Perimetrlar nisbati $1:2$, kichik uchburchak tomoni "
           r"$12$.", r"mos tomon."),
      r"Koeffitsient $2$.",
      r"$12\cdot2=24$."], r"$24$"),
75: ([B % (r"$DE\parallel BC$, $AD=2$, $BD=4$, $DE=3$.", r"$BC$."),
      K,
      r"$\dfrac{3}{BC}=\dfrac26$, $BC=9$."], r"$9$"),
76: ([B % (r"$DE\parallel BC$, $AD=4$, $BD=6$, $AE=8$.", r"$AC$."),
      r"$\dfrac{AD}{AB}=\dfrac{AE}{AC}$: "
      r"$\dfrac{4}{10}=\dfrac{8}{x}$.",
      r"$x=20$."], r"$20$"),
77: ([B % (r"$DE\parallel BC$, $AD=5$, $DE=4$, $BC=12$.", r"$AB$."),
      r"$\dfrac{4}{12}=\dfrac{5}{AB}$.",
      r"$AB=15$."], r"$15$"),
78: ([B % (r"Asosga parallel chiziq yon tomonni asos uchidan "
           r"$3:5$ bo'ladi, kichik uchburchak perimetri $15$.",
           r"katta perimetr."),
      r"Uchdan hisoblanganda koeffitsient $\dfrac58$.",
      r"$P=15\cdot\dfrac85=24$."], r"$24$"),
79: ([B % (r"$AC\parallel BD$, $AO=3$, $BO=4$, $CO=6$.", r"$CD$."),
      r"$\triangle AOC\sim\triangle BOD$: "
      r"$\dfrac{OD}{OC}=\dfrac{BO}{AO}=\dfrac43$.",
      r"$OD=8$, $CD=6+8=14$."], r"$14$"),
80: ([B % (r"Katetlari $6$ va $12$, to'g'ri burchakka kvadrat ichki "
           r"chizilgan.", r"kvadrat tomoni."),
      r"$a=\dfrac{6\cdot12}{18}=4$."], r"$4$"),
81: ([B % (r"Katetlari $3$ va $6$.", r"kvadrat perimetri."),
      r"$a=\dfrac{18}{9}=2$, $P=8$."], r"$8$"),
82: ([B % (r"Teng yonli to'g'ri burchakli uchburchak, katetlari $9$.",
           r"to'rtburchak perimetri."),
      r"To'rtburchak uchi gipotenuzada: "
      r"$\dfrac{p}{9}+\dfrac{q}{9}=1$.",
      r"$p+q=9$, $P=18$."], r"$18$"),
83: ([B % (r"Katetlari $6$ va $9$, to'rtburchak perimetri $16$.",
           r"tomonlari."),
      r"$\dfrac{p}{6}+\dfrac{q}{9}=1$ va $p+q=8$.",
      r"$3p+2q=18$: $p=2$, $q=6$."], r"$2$ va $6$"),
84: ([B % (r"$BA=5$, $BC=7$, $MN\parallel AC$, $BM=CN$.", r"$BN$."),
      r"$\dfrac{BM}{BA}=\dfrac{BN}{BC}$; $BM=CN=t$, $BN=7-t$.",
      r"$\dfrac{t}{5}=\dfrac{7-t}{7}$: $12t=35$, "
      r"$t=\dfrac{35}{12}$.",
      r"$BN=7-\dfrac{35}{12}=\dfrac{49}{12}$."],
    r"$\dfrac{49}{12}$"),
85: ([B % (r"$AB=10$, $BC=12$, $CA=15$, $DE\parallel BC$, $AD=CE$.",
           r"$DE$."),
      r"$\dfrac{AD}{AB}=\dfrac{AE}{AC}$; $AD=CE=t$, $AE=15-t$.",
      r"$\dfrac{t}{10}=\dfrac{15-t}{15}$: $t=6$.",
      r"$DE=\dfrac{6}{10}\cdot12=7{,}2$."], r"$7{,}2$"),
86: ([B % (r"Kvadrat tomoni $10$, $CK:KD=1:3$.",
           r"$C$ dan $AK$ gacha masofa."),
      r"$A(0;0)$, $B(10;0)$, $C(10;10)$, $D(0;10)$, "
      r"$K(7{,}5;10)$.",
      r"$AK=12{,}5$; masofa $=\dfrac{|7{,}5\cdot10-10\cdot10|}"
      r"{12{,}5}$.",
      r"Masofa $=2$."], r"$2$"),
87: ([B % (r"$ABCD$ to'g'ri to'rtburchak, $DOC$ dagi $D$ medianasi "
           r"$BC$ ni $E$ da kesadi.", r"$\dfrac{BE}{AD}$."),
      r"$A(0;0)$, $B(a;0)$, $C(a;b)$, $D(0;b)$, "
      r"$O\left(\dfrac a2;\dfrac b2\right)$.",
      r"$OC$ ning o'rtasi "
      r"$\left(\dfrac{3a}{4};\dfrac{3b}{4}\right)$; $D$ dan "
      r"o'tuvchi to'g'ri chiziq $x=a$ da "
      r"$y=\dfrac{2b}{3}$.",
      r"$\dfrac{BE}{AD}=\dfrac{2b/3}{b}=\dfrac23$."],
    r"$\dfrac{2}{3}$"),
88: ([B % (r"$\angle A=90^{\circ}$, $AH$ balandlik, $HD=4$, "
           r"$HE=3$.", r"$S(ABC)$."),
      r"$ADHE$ --- to'g'ri to'rtburchak: $AD=3$, $AE=4$, $AH=5$.",
      r"$AH^2=AD\cdot AB$: $AB=\dfrac{25}{3}$; "
      r"$AH^2=AE\cdot AC$: $AC=\dfrac{25}{4}$.",
      r"$S=\dfrac12\cdot\dfrac{25}{3}\cdot\dfrac{25}{4}"
      r"=\dfrac{625}{24}$."], r"$\dfrac{625}{24}$"),
89: ([B % (r"$AB=AC$, $BC=12$, $BN$ va $CM$ bissektrisalar, "
           r"$MN=8$.", r"$P(ABC)$."),
      r"$\dfrac{AM}{MB}=\dfrac{CA}{CB}$: "
      r"$AM=\dfrac{b^2}{b+12}$.",
      r"$MN\parallel BC$: $\dfrac{8}{12}=\dfrac{b}{b+12}$.",
      r"$b=24$, $P=24+24+12=60$."], r"$60$"),
90: ([B % (r"Asos $1$, yon tomonlar $100$ ta teng bo'lakka "
           r"bo'lingan.", r"kesmalar yig'indisi."),
      r"$k$-kesma uzunligi $\dfrac{k}{100}$ ($k=1,\dots,99$).",
      r"$S=\dfrac{1+2+\dots+99}{100}=\dfrac{4950}{100}=49{,}5$."],
    r"$49{,}5$"),
91: ([B % (r"$BC\parallel ED$, $BC=5$, $EF=6$, $FO=3$, $OC=3$.",
           r"$AD$."),
      r"$\triangle OBC\sim\triangle ODE$: "
      r"$\dfrac{OC}{OE}=\dfrac{BC}{DE}$, $OE=9$: $DE=15$.",
      r"$\triangle FBC\sim\triangle FAE$: "
      r"$\dfrac{FC}{FE}=\dfrac{BC}{AE}$, $FC=6$: $AE=5$.",
      r"$AD=15-5=10$."], r"$10$"),
92: ([B % (r"$BC=12$, $EF=32$, $FO=8$, $OC=8$.", r"$AD$."),
      r"$OE=40$: $DE=\dfrac{12\cdot40}{8}=60$.",
      r"$FC=16$: $AE=\dfrac{12\cdot32}{16}=24$.",
      r"$AD=60-24=36$."], r"$36$"),
93: ([B % (r"$I$ --- ichki markaz, $G$ --- og'irlik markazi, "
           r"$IG\parallel AC$, $AC=12$.", r"$P(ABC)$."),
      r"Ikkalasi ham $AC$ dan bir xil balandlikda: "
      r"$r=\dfrac{h}{3}$.",
      r"$r=\dfrac{S}{p}=\dfrac{AC\cdot h}{2p}$: $3AC=2p$.",
      r"$P=2p=3\cdot12=36$."], r"$36$"),
94: ([B % (r"$IG\parallel AC$, $AC=18$.", r"$P(ABC)$."),
      r"$P=3\cdot AC=54$."], r"$54$"),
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
            kalit = "idcgeo-b10-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 10-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 10-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 121 AND 136 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b10-%')",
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
                                + "_b10kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
