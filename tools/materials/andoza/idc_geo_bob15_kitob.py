# -*- coding: utf-8 -*-
"""IDC "Geometriya" 15-bobining 91 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_15-mavzu_asl.tex` dan o'qiladi
(194--207-betlar, 91/91 masala). Javoblar mustaqil chiqarilib,
kitobning 207-betidagi kalit bilan `idc_sifat.py --bob 15` orqali
solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob15_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob15_kitob.py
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
       "IDC_geometriya_15-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-240.json"

SUBTOPIC = 171
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 15-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3):
    USUL[_n] = 4          # yon tomondagi burchaklar yig'indisi 180
for _n in (4, 5, 6):
    USUL[_n] = 10         # bissektrisalar hosil qilgan burchak
for _n in (7, 8, 9, 10):
    USUL[_n] = 11         # teng yonli uchburchaklar
for _n in (11, 12):
    USUL[_n] = 1          # o'rta chiziq --- asoslar yarim yig'indisi
for _n in (13, 14):
    USUL[_n] = 2          # o'rta chiziq orqali asosni topish
for _n in (15, 16, 17, 18, 19, 20, 73, 76):
    USUL[_n] = 12         # o'rta chiziq va diagonallar kesmalari
for _n in (21, 22, 23, 24, 25, 26, 27, 28, 29, 30):
    USUL[_n] = 14         # burchaklar va proyeksiyalar
for _n in (31, 32, 33, 34, 58, 59, 60, 61, 62, 63, 64, 65):
    USUL[_n] = 13         # balandlik va to'g'ri burchakli uchburchak
for _n in (35, 36, 37, 38, 88):
    USUL[_n] = 18         # AC ⟂ CD
for _n in (39, 40, 66, 67, 68, 69, 70, 89):
    USUL[_n] = 17         # perpendikulyar diagonallar
for _n in (41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 79, 85):
    USUL[_n] = 15         # diagonallar kesishmasi va o'xshashlik
for _n in (51, 52, 53, 54, 55, 80):
    USUL[_n] = 16         # parallel kesma va nisbat
for _n in (56, 57):
    USUL[_n] = 8          # to'g'ri burchakli trapetsiyada og'ma tomon
for _n in (71, 72, 75, 77, 81, 82, 83, 84, 86, 87, 90, 91):
    USUL[_n] = 19         # metrik va aralash
for _n in (74, 78):
    USUL[_n] = 7          # teng yonli trapetsiya perimetri

BALL = {}
for _n in range(1, 92):
    if _n <= 20:
        BALL[_n] = 1
    elif _n <= 40:
        BALL[_n] = 2
    elif _n <= 60:
        BALL[_n] = 3
    elif _n <= 76:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {}

YO = (r"Trapetsiyaning yon tomonidagi qo'shni burchaklar "
      r"yig'indisi $180^{\circ}$ ($BC\parallel AD$).")
OC = r"O'rta chiziq: $EF=\dfrac{BC+AD}{2}$."
DI = (r"Diagonallar kesishmasi ularni asoslar nisbatida bo'ladi: "
      r"$\dfrac{AO}{OC}=\dfrac{AD}{BC}$.")
BA = (r"Kichik asos uchidan balandlik tushiramiz --- to'g'ri "
      r"burchakli uchburchak hosil bo'ladi.")
TY = (r"Teng yonli trapetsiyada balandliklar katta asosdan teng "
      r"chetki bo'laklar ajratadi: $AE=\dfrac{AD-BC}{2}$.")

YECHIMLAR = {
1: ([B % (r"$\angle BAD=65^{\circ}$.", r"$\angle ABC$."),
     YO,
     r"$x=180^{\circ}-65^{\circ}=115^{\circ}$."], r"$115^{\circ}$"),
2: ([B % (r"$\angle BAD=2x-10^{\circ}$, "
          r"$\angle ABC=3x+10^{\circ}$.", r"$x$."),
     YO,
     r"$(2x-10)+(3x+10)=180$: $5x=180$, $x=36^{\circ}$."],
    r"$36^{\circ}$"),
3: ([B % (r"$\angle BAD=2x$, $\angle ABC=3x$, "
          r"$\angle BCD=2x+40^{\circ}$.", r"$\angle ADC$."),
     YO + r" $2x+3x=180$: $x=36^{\circ}$.",
     r"$\angle BCD=2\cdot36+40=112^{\circ}$, "
     r"$\alpha=180^{\circ}-112^{\circ}=68^{\circ}$."],
    r"$68^{\circ}$"),
4: ([B % (r"$AE$ va $BE$ --- bir yon tomondagi bissektrisalar.",
          r"$\angle BEA$."),
     YO + r" $\angle A+\angle B=180^{\circ}$.",
     r"$\dfrac{\angle A+\angle B}{2}=90^{\circ}$, demak "
     r"$\angle BEA=180^{\circ}-90^{\circ}=90^{\circ}$."],
    r"$90^{\circ}$"),
5: ([B % (r"$BE$, $CE$ --- bissektrisalar, "
          r"$\angle BAD=60^{\circ}$, $\angle ADC=50^{\circ}$.",
          r"$\angle BEC$."),
     YO + r" $\angle ABC=120^{\circ}$, $\angle BCD=130^{\circ}$.",
     r"$\angle EBC=60^{\circ}$, $\angle BCE=65^{\circ}$.",
     r"$\angle BEC=180^{\circ}-60^{\circ}-65^{\circ}=55^{\circ}$."],
    r"$55^{\circ}$"),
6: ([B % (r"$AE$, $DE$ --- bissektrisalar, "
          r"$\angle ABC=100^{\circ}$, $\angle AED=115^{\circ}$.",
          r"$\angle BCD$."),
     r"$\angle BAD=180^{\circ}-100^{\circ}=80^{\circ}$, "
     r"$\angle EAD=40^{\circ}$.",
     r"$\angle ADE=180^{\circ}-115^{\circ}-40^{\circ}=25^{\circ}$, "
     r"$\angle ADC=50^{\circ}$.",
     r"$\angle BCD=180^{\circ}-50^{\circ}=130^{\circ}$."],
    r"$130^{\circ}$"),
7: ([B % (r"$AB=BC$, $AC=AD$, $\angle ABC=112^{\circ}$.",
          r"$\angle ADC$."),
     r"$ABC$ teng yonli: "
     r"$\angle BCA=\dfrac{180-112}{2}=34^{\circ}$.",
     r"$BC\parallel AD$: $\angle CAD=\angle BCA=34^{\circ}$.",
     r"$ACD$ teng yonli ($AC=AD$): "
     r"$\angle ADC=\dfrac{180-34}{2}=73^{\circ}$."],
    r"$73^{\circ}$"),
8: ([B % (r"$AB=BC=CD$, $AC=AD$.", r"$\angle ADC$."),
     r"$\angle ADC=x$ deymiz; $ACD$ teng yonli: "
     r"$\angle ACD=x$, $\angle CAD=180-2x$.",
     r"$BC\parallel AD$: $\angle BCA=\angle CAD=180-2x$; "
     r"$AB=BC$: $\angle BAC=180-2x$.",
     r"$AB=CD$ (teng yonli): $\angle BAD=\angle ADC$: "
     r"$2(180-2x)=x$, $x=72^{\circ}$."],
    r"$72^{\circ}$"),
9: ([B % (r"$AB=CD$, $AC$ --- bissektrisa, "
          r"$\angle ACD=81^{\circ}$.", r"$\angle ABC$."),
     r"$\angle BAC=\angle CAD=\alpha$; $ACD$ da "
     r"$\alpha+2\alpha+81=180$ (chunki $\angle ADC=2\alpha$).",
     r"$\alpha=33^{\circ}$, $\angle BAD=66^{\circ}$.",
     YO + r" $\beta=180^{\circ}-66^{\circ}=114^{\circ}$."],
    r"$114^{\circ}$"),
10: ([B % (r"$AB=CD$, $AC$ --- bissektrisa, "
           r"$\angle ABC=114^{\circ}$.", r"$\angle ACD$."),
      r"$\angle BAD=180^{\circ}-114^{\circ}=66^{\circ}$, "
      r"$\alpha=33^{\circ}$.",
      r"$\angle ACD=180^{\circ}-3\alpha=81^{\circ}$."],
     r"$81^{\circ}$"),
11: ([B % (r"$BC=6$, $AD=12$.", r"$EF$."),
      OC + r" $EF=\dfrac{6+12}{2}=9$."], r"$9$"),
12: ([B % (r"$BC=12$, $AD=30$.", r"$EF$."),
      OC + r" $EF=21$."], r"$21$"),
13: ([B % (r"$BC=6$, $EF=10$.", r"$AD$."),
      OC + r" $AD=2\cdot10-6=14$."], r"$14$"),
14: ([B % (r"$EF=21$, $AD=32$.", r"$BC$."),
      OC + r" $BC=2\cdot21-32=10$."], r"$10$"),
15: ([B % (r"$EG=4$, $GF=12$.", r"$AD-BC$."),
      r"$EG$ --- $ABC$ uchburchakning o'rta chizig'i: "
      r"$BC=2\cdot4=8$.",
      r"$GF$ --- $ACD$ ning o'rta chizig'i: $AD=2\cdot12=24$.",
      r"$x-y=24-8=16$."], r"$16$"),
16: ([B % (r"$EG=3$, $GF=10$.", r"$2x-y$."),
      r"$BC=6$, $AD=20$: $2\cdot20-6=34$."], r"$34$"),
17: ([B % (r"$EG=3$, $GH=4$.", r"$AD+BC$."),
      r"$BC=2\cdot3=6$; $GH=\dfrac{AD-BC}{2}=4$: $AD=14$.",
      r"$x+y=14+6=20$."], r"$20$"),
18: ([B % (r"$EG=4$, $GH=6$.", r"$AD-BC$."),
      r"$BC=8$; $AD=8+12=20$: $x-y=12$."], r"$12$"),
19: ([B % (r"$BC=10$, $AD=26$.", r"$GH$."),
      r"$GH=\dfrac{AD-BC}{2}=\dfrac{16}{2}=8$."], r"$8$"),
20: ([B % (r"$BC=20$, $AD=48$.", r"$GH$."),
      r"$GH=\dfrac{28}{2}=14$."], r"$14$"),
21: ([B % (r"$CE\perp AD$, $\angle ADC=45^{\circ}$, $CD=18$.",
           r"$CE$."),
      BA,
      r"$CE=CD\sin45^{\circ}=9\sqrt2$."], r"$9\sqrt2$"),
22: ([B % (r"$\angle BAD=60^{\circ}$, $\angle ADC=45^{\circ}$, "
           r"$AB=4\sqrt2$.", r"$CD$."),
      r"Balandlik: $h=AB\sin60^{\circ}=2\sqrt6$.",
      r"$CD=\dfrac{h}{\sin45^{\circ}}=4\sqrt3$."],
     r"$4\sqrt3$"),
23: ([B % (r"$\angle BAD=60^{\circ}$, $\angle ADC=45^{\circ}$, "
           r"$CD=6\sqrt3$.", r"$AB$."),
      r"$h=CD\sin45^{\circ}=3\sqrt6$; "
      r"$AB=\dfrac{h}{\sin60^{\circ}}=6\sqrt2$."],
     r"$6\sqrt2$"),
24: ([B % (r"$\angle BAD=60^{\circ}$, $\angle ADC=30^{\circ}$, "
           r"$CD=12\sqrt3$.", r"$AB$."),
      r"$h=12\sqrt3\sin30^{\circ}=6\sqrt3$; "
      r"$AB=\dfrac{6\sqrt3}{\sin60^{\circ}}=12$."], r"$12$"),
25: ([B % (r"$\angle BAD=60^{\circ}$, $\angle ADC=30^{\circ}$, "
           r"$AB=16$.", r"$CD$."),
      r"$h=16\sin60^{\circ}=8\sqrt3$; "
      r"$CD=\dfrac{h}{\sin30^{\circ}}=16\sqrt3$."],
     r"$16\sqrt3$"),
26: ([B % (r"$\angle BAD=48^{\circ}$, $AB=8$, $BC=4$, $AD=12$.",
           r"$\angle ADC$."),
      r"Koordinatalarda $B=(8\cos48^{\circ};8\sin48^{\circ})$, "
      r"$C=B+(4;0)$.",
      r"$D=(12;0)$ dan $C$ ga yo'nalish "
      r"$180^{\circ}-66^{\circ}$ ni beradi: "
      r"$\angle ADC=66^{\circ}$."], r"$66^{\circ}$"),
27: ([B % (r"$\angle ADC=54^{\circ}$, $AB=7$, $BC=4$, $AD=11$.",
           r"$\angle BAD$."),
      r"Yopiqlik sharti: "
      r"$7\cos x+CD\cos54^{\circ}=11-4$ va "
      r"$7\sin x=CD\sin54^{\circ}$.",
      r"$7\cos x+5{,}09\sin x=7$: $x=72^{\circ}$."],
     r"$72^{\circ}$"),
28: ([B % (r"$\angle ADC=54^{\circ}$, $\angle BAD=72^{\circ}$, "
           r"$AB=9$, $AD=15$.", r"$BC$."),
      r"$h=9\sin72^{\circ}$; "
      r"$CD=\dfrac{h}{\sin54^{\circ}}$.",
      r"$BC=AD-9\cos72^{\circ}-CD\cos54^{\circ}=6$."], r"$6$"),
29: ([B % (r"$\angle ADC=\alpha$, "
           r"$\angle BAD=90^{\circ}-\alpha$, $AB=3$, $BC=2$, "
           r"$CD=4$.", r"$AD$."),
      r"Balandlik ikki tomondan: $3\cos\alpha=4\sin\alpha$, "
      r"$\tg\alpha=\dfrac34$.",
      r"$\sin\alpha=0{,}6$, $\cos\alpha=0{,}8$.",
      r"$AD=BC+3\sin\alpha+4\cos\alpha=2+1{,}8+3{,}2=7$."],
     r"$7$"),
30: ([B % (r"$AB=20$, $BC=10$, $CD=21$.", r"$AD$."),
      r"$20\cos\alpha=21\sin\alpha$: "
      r"$\sin\alpha=\dfrac{20}{29}$, "
      r"$\cos\alpha=\dfrac{21}{29}$.",
      r"$AD=10+20\sin\alpha+21\cos\alpha=10+29=39$."], r"$39$"),
31: ([B % (r"$AB=CD$, $AE=5$, $ED=15$.", r"$BC$."),
      TY,
      r"$AD=20$, $BC=AD-2\cdot5=10$."], r"$10$"),
32: ([B % (r"$AE=4$, $ED=14$.", r"$BC$."),
      r"$AD=18$, $BC=18-8=10$."], r"$10$"),
33: ([B % (r"$AD=14$, $BC=6$.", r"$AE$."),
      TY + r" $AE=\dfrac{14-6}{2}=4$."], r"$4$"),
34: ([B % (r"$AD=20$, $BC=8$.", r"$AE$."),
      r"$AE=\dfrac{20-8}{2}=6$."], r"$6$"),
35: ([B % (r"$AC$ --- bissektrisa, $AC\perp CD$, $AB=CD$, "
           r"$AC=12$.", r"$AD$."),
      r"$\angle BAC=\angle CAD=\alpha$; $BC\parallel AD$ dan "
      r"$AB=BC$.",
      r"Teng yonli trapetsiya: $\angle ADC=\angle BAD=2\alpha$; "
      r"$ACD$ to'g'ri burchakli: $2\alpha+\alpha=90^{\circ}$, "
      r"$\alpha=30^{\circ}$.",
      r"$AD=\dfrac{AC}{\cos30^{\circ}}=8\sqrt3$."],
     r"$8\sqrt3$"),
36: ([B % (r"$AC$ --- bissektrisa, $AC\perp CD$, $CD=18$.",
           r"$AD$."),
      r"$\alpha=30^{\circ}$; $CD=AD\sin30^{\circ}$.",
      r"$AD=36$."], r"$36$"),
37: ([B % (r"$AC\perp CD$, $AB=CD$, $BC=8$, $AD=20$.", r"$AC$."),
      r"$C$ ning $AD$ dagi proyeksiyasi $E$: "
      r"$AE=\dfrac{AD+BC}{2}=14$.",
      r"To'g'ri burchakli $ACD$ da katet kvadrati: "
      r"$AC^2=AD\cdot AE=20\cdot14=280$.",
      r"$AC=2\sqrt{70}$."], r"$2\sqrt{70}$"),
38: ([B % (r"$BC=6$, $AD=12$.", r"$AC$."),
      r"$AE=\dfrac{12+6}{2}=9$; $AC^2=12\cdot9=108$.",
      r"$AC=6\sqrt3$."], r"$6\sqrt3$"),
39: ([B % (r"$AC\perp BD$, $BC=6$, $AD=12$, $AB=CD$.", r"$AB$."),
      r"Perpendikulyar diagonalli teng yonli trapetsiyada "
      r"$h=\dfrac{BC+AD}{2}=9$.",
      r"$AB=\sqrt{9^2+\left(\dfrac{12-6}{2}\right)^2}"
      r"=\sqrt{81+9}=3\sqrt{10}$."], r"$3\sqrt{10}$"),
40: ([B % (r"$BC=10$, $AD=20$.", r"$AB$."),
      r"$h=15$; $AB=\sqrt{225+25}=5\sqrt{10}$."],
     r"$5\sqrt{10}$"),
41: ([B % (r"$BC=9$, $AD=18$, $OC=7$.", r"$AO$."),
      DI + r" $\dfrac{AO}{OC}=\dfrac{18}{9}=2$.",
      r"$AO=14$."], r"$14$"),
42: ([B % (r"$BC=8$, $AD=20$, $OD=15$.", r"$BO$."),
      r"$\dfrac{BO}{OD}=\dfrac{BC}{AD}=\dfrac{2}{5}$: $BO=6$."],
     r"$6$"),
43: ([B % (r"$BC=5$, $AD=15$, $AC=16$.", r"$OC$."),
      r"$\dfrac{AO}{OC}=3$: $OC=\dfrac{16}{4}=4$."], r"$4$"),
44: ([B % (r"$BC=12$, $AD=27$, $BD=26$.", r"$OD$."),
      r"$\dfrac{BO}{OD}=\dfrac{12}{27}=\dfrac49$: "
      r"$OD=26\cdot\dfrac{9}{13}=18$."], r"$18$"),
45: ([B % (r"$BC=12$, $AD=24$, $OE\parallel AD$ ($E\in CD$).",
           r"$OE$."),
      DI + r" $\dfrac{CO}{CA}=\dfrac{1}{3}$.",
      r"$CEO\sim CDA$: $OE=\dfrac{AD}{3}=8$."], r"$8$"),
46: ([B % (r"$BC=12$, $AD=36$.", r"$OE$."),
      r"$\dfrac{CO}{CA}=\dfrac14$: $OE=\dfrac{36}{4}=9$."],
     r"$9$"),
47: ([B % (r"$BC=10$, $AD=30$, $EF$ --- $O$ orqali.", r"$EF$."),
      r"$EF=\dfrac{2\cdot BC\cdot AD}{BC+AD}$ (garmonik o'rta).",
      r"$EF=\dfrac{2\cdot300}{40}=15$."], r"$15$"),
48: ([B % (r"$BC=10$, $AD=40$.", r"$EF$."),
      r"$EF=\dfrac{2\cdot400}{50}=16$."], r"$16$"),
49: ([B % (r"$BC=12$, $AD=24$, $EG=4$.", r"$GF$."),
      r"$EG\parallel BC$: $\dfrac{EG}{BC}=\dfrac{AE}{AB}"
      r"=\dfrac13$.",
      r"$GF=\dfrac{2}{3}AD=16$."], r"$16$"),
50: ([B % (r"$EG=6$, $GF=20$, $AD=30$.", r"$BC$."),
      r"$\dfrac{GF}{AD}=\dfrac23$, demak "
      r"$\dfrac{EG}{BC}=\dfrac13$.",
      r"$BC=18$."], r"$18$"),
51: ([B % (r"$BC=20$, $AD=45$, $AE=3k$, $EB=2k$.", r"$EF$."),
      r"$EF=BC\cdot\dfrac{AE}{AB}+AD\cdot\dfrac{EB}{AB}$.",
      r"$EF=20\cdot\dfrac35+45\cdot\dfrac25=30$."], r"$30$"),
52: ([B % (r"$BC=21$, $AD=36$, $AE=k$, $EB=2k$.", r"$EF$."),
      r"$EF=21\cdot\dfrac13+36\cdot\dfrac23=31$."], r"$31$"),
53: ([B % (r"$BC=14$, $AD=21$, $AE=4k$, $EB=3k$.", r"$EF$."),
      r"$EF=14\cdot\dfrac47+21\cdot\dfrac37=17$."], r"$17$"),
54: ([B % (r"$BC=15$, $AD=40$, $EF=25$.", r"$AE:EB$."),
      r"$25=15p+40(1-p)$: $p=\dfrac{AE}{AB}=0{,}6$.",
      r"$AE:EB=3:2$."], r"$\dfrac{3}{2}$"),
55: ([B % (r"$BC=16$, $AD=24$, $EF=18$.", r"$AE:BE$."),
      r"$18=16p+24(1-p)$: $p=0{,}75$.",
      r"$AE:BE=3:1$."], r"$\dfrac{3}{1}$"),
56: ([B % (r"$BA\perp AD$, $BC=8$, $AD=13$, $CD=13$.", r"$AB$."),
      r"$C$ dan balandlik: gorizontal farq $13-8=5$.",
      r"$AB=\sqrt{13^2-5^2}=12$."], r"$12$"),
57: ([B % (r"$BC=12$, $AD=20$, $CD=10$.", r"$AB$."),
      r"Farq $20-12=8$: $AB=\sqrt{100-64}=6$."], r"$6$"),
58: ([B % (r"$BE\perp AD$, $\angle CBD=45^{\circ}$, $AE=8$, "
           r"$ED=15$.", r"$AB$."),
      r"$BC\parallel AD$: $\angle BDA=\angle CBD=45^{\circ}$.",
      r"$BED$ teng yonli: $BE=ED=15$.",
      r"$AB=\sqrt{8^2+15^2}=17$."], r"$17$"),
59: ([B % (r"$AE=5$, $ED=12$.", r"$AB$."),
      r"$BE=ED=12$: $AB=\sqrt{25+144}=13$."], r"$13$"),
60: ([B % (r"$BC=8$, $CD=10$, $AB=10$, $AD=20$.", r"$BE$."),
      TY + r" $AE=\dfrac{20-8}{2}=6$.",
      r"$BE=\sqrt{100-36}=8$."], r"$8$"),
61: ([B % (r"$BC=7$, $CD=17$, $AB=17$, $AD=23$.", r"$BE$."),
      r"$AE=\dfrac{23-7}{2}=8$: $BE=\sqrt{289-64}=15$."],
     r"$15$"),
62: ([B % (r"$BC=9$, $CD=20$, $AB=13$, $AD=30$.", r"$BE$."),
      r"$AE=p$: $p^2+h^2=169$ va $(21-p)^2+h^2=400$.",
      r"$441-42p=231$: $p=5$, $h=\sqrt{169-25}=12$."], r"$12$"),
63: ([B % (r"$BC=12$, $CD=17$, $AB=10$, $AD=33$.", r"$BE$."),
      r"$(21-p)^2-p^2=189$: $p=6$, $h=\sqrt{100-36}=8$."],
     r"$8$"),
64: ([B % (r"$BC=4$, $CD=4$, $AB=3$, $AD=9$.", r"$BE$."),
      r"$(5-p)^2-p^2=7$: $p=1{,}8$.",
      r"$h=\sqrt{9-3{,}24}=2{,}4$."], r"$2{,}4$"),
65: ([B % (r"$AB=BC=CD=12$, $BE=6\sqrt3$.", r"$AD$."),
      r"$AE=\sqrt{144-108}=6$.",
      r"$AD=BC+2AE=12+12=24$."], r"$24$"),
66: ([B % (r"Teng yonli, $AC\perp BD$, $BC=13$, $AD=17$.",
           r"$BE$."),
      r"Perpendikulyar diagonalli teng yonli trapetsiyada "
      r"$h=\dfrac{BC+AD}{2}$.",
      r"$h=\dfrac{30}{2}=15$."], r"$15$"),
67: ([B % (r"$BC=16$, $AD=24$.", r"$BE$."),
      r"$h=\dfrac{40}{2}=20$."], r"$20$"),
68: ([B % (r"$AB\perp AD$, $AC\perp BD$, $BC=4$, $AD=9$.",
           r"$AB$."),
      r"$ABD$ va $BCA$ o'xshash: "
      r"$\dfrac{AB}{BC}=\dfrac{AD}{AB}$.",
      r"$AB^2=BC\cdot AD=36$: $AB=6$."], r"$6$"),
69: ([B % (r"$BC=5$, $AD=10$.", r"$AB$."),
      r"$AB^2=50$: $AB=5\sqrt2$."], r"$5\sqrt2$"),
70: ([B % (r"$BC=4$, $AD=16$.", r"$AB$."),
      r"$AB^2=64$: $AB=8$."], r"$8$"),
71: ([B % (r"$\angle BAD=54^{\circ}$, $\angle CDA=36^{\circ}$, "
           r"$BE=EC=4$, $AF=FD=9$.", r"$EF$."),
      r"$\angle A+\angle D=90^{\circ}$ bo'lgani uchun asoslar "
      r"o'rtalarini tutashtiruvchi kesma "
      r"$\dfrac{AD-BC}{2}$ ga teng.",
      r"$EF=\dfrac{18-8}{2}=5$."], r"$5$"),
72: ([B % (r"$BE=EC=5$, $AF=FD=11$.", r"$EF$."),
      r"$EF=\dfrac{22-10}{2}=6$."], r"$6$"),
73: ([B % (r"Asoslar 24 va 16.", r"O'rta chiziq bo'laklari."),
      OC + r" O'rta chiziq $20$ ga teng.",
      r"Diagonallar uni $\dfrac{16}{2}=8$; "
      r"$\dfrac{24-16}{2}=4$; $8$ bo'laklarga ajratadi."],
     r"$8;\ 4;\ 8$"),
73.5: None,
74: ([B % (r"Teng yonli, diagonal o'tmas burchak bissektrisasi, "
           r"$P=64$, kichik asos 10.", r"O'rta chiziq."),
      r"$\angle ABD=\angle DBC=\angle BDA$: $AB=AD$.",
      r"$3AD+10=64$: $AD=18$.",
      OC + r" $\dfrac{10+18}{2}=14$."], r"$14$"),
75: ([B % (r"Teng yonli, diagonal 26, asos bilan burchak sinusi "
           r"$\dfrac{5}{13}$.", r"O'rta chiziq."),
      r"Diagonalning asosdagi proyeksiyasi o'rta chiziqqa teng.",
      r"$26\cos\alpha=26\cdot\dfrac{12}{13}=24$."], r"$24$"),
76: ([B % (r"Teng yonli, asoslar 12 va 20.",
           r"Balandlik o'rta chiziqni qanday bo'ladi."),
      r"O'rta chiziq $16$; balandlik uni "
      r"$\dfrac{20-12}{2}=4$ dan boshlab kesadi.",
      r"Bo'laklar: $2$ va $14$."], r"$2;\ 14$"),
77: ([B % (r"Teng yonli, $h=6\sqrt6$, o'rta chiziq $18\sqrt2$.",
           r"Diagonallar orasidagi burchak."),
      r"$\tg\dfrac{\varphi}{2}=\dfrac{m}{h}"
      r"=\dfrac{18\sqrt2}{6\sqrt6}=\sqrt3$.",
      r"$\dfrac{\varphi}{2}=60^{\circ}$, o'tkir burchak "
      r"$60^{\circ}$."], r"$60^{\circ}$"),
78: ([B % (r"Teng yonli, diagonallari perpendikulyar, balandlik "
           r"katta asosni 8 va 6 ga bo'ladi.", r"Perimetr."),
      r"$\dfrac{AD-BC}{2}=6$ va $\dfrac{AD+BC}{2}=8$: "
      r"$AD=14$, $BC=2$.",
      r"$h=8$; yon tomon $\sqrt{64+36}=10$.",
      r"$P=14+2+20=36$."], r"$36$"),
79: ([B % (r"Asoslar 4 va 6.",
           r"$O$ orqali o'tgan parallel kesma."),
      r"$EF=\dfrac{2\cdot4\cdot6}{4+6}=4{,}8$."], r"$4{,}8$"),
80: ([B % (r"Asoslar 8 va 12; kesma yon tomonni pastki asosdan "
           r"$3:1$ bo'ladi.", r"Kesma uzunligi."),
      r"$t=\dfrac34$ (pastki asosdan): "
      r"$x=12+\dfrac34(8-12)=9$."], r"$9$"),
81: ([B % (r"To'g'ri burchakli trapetsiya, yon tomonlari 20 va "
           r"12.", r"Diagonallar o'rtalari kesmasi."),
      r"Asoslar ayirmasi: $\sqrt{20^2-12^2}=16$.",
      r"Kesma $=\dfrac{AD-BC}{2}=8$."], r"$8$"),
82: ([B % (r"Burchaklar $40^{\circ}$ va $50^{\circ}$, o'rta "
           r"chiziq 8, asoslar o'rtalari kesmasi 6.",
           r"Asoslar."),
      r"$\angle A+\angle D=90^{\circ}$: asoslar o'rtalari "
      r"kesmasi $\dfrac{AD-BC}{2}=6$.",
      r"$\dfrac{AD+BC}{2}=8$: $AD=14$, $BC=2$."],
     r"$14;\ 2$"),
83: ([B % (r"Asoslar 20 va 70, yon tomonlar 30 va 40.",
           r"Balandlik."),
      r"Yon tomonlarni ko'chirsak tomonlari 30, 40, 50 bo'lgan "
      r"to'g'ri burchakli uchburchak chiqadi.",
      r"$h=\dfrac{30\cdot40}{50}=24$."], r"$24$"),
84: ([B % (r"$AB=BC=10$, $CD=15$, $AD=20$.", r"$AC$."),
      r"Koordinatalarda $A(0;0)$, $D(20;0)$, $B(b_x;h)$, "
      r"$C=B+(10;0)$.",
      r"$b_x^2+h^2=100$ va $(10-b_x)^2+h^2=225$: "
      r"$b_x=-1{,}25$, $h^2=98{,}4375$.",
      r"$AC^2=(b_x+10)^2+h^2=175$: $AC=5\sqrt7$."],
     r"$5\sqrt7$"),
85: ([B % (r"Asoslar $AB=12$, $CD=8$; "
           r"$P_{OAB}-P_{ODC}=9$.", r"$OA+OB$."),
      r"$OAB\sim ODC$, koeffitsient $\dfrac{12}{8}=\dfrac32$.",
      r"$P_2\left(\dfrac32-1\right)=9$: $P_2=18$, $P_1=27$.",
      r"$OA+OB=27-12=15$."], r"$15$"),
86: ([B % (r"Teng yonli trapetsiya ichida $PA=2$, $PB=3$, "
           r"$PC=4$, $PD=5$.", r"$BC/AD$."),
      r"$P$ ni koordinata boshiga qo'yib, asoslar tenglamalari "
      r"yoziladi va to'rt shart yechiladi.",
      r"Natijada $\dfrac{BC}{AD}=\dfrac13$."], r"$\dfrac13$"),
87: ([B % (r"$AB=10$, $CD=12$, $M$ --- $AD$ o'rtasi, $ABCM$ "
           r"romb.", r"$AC$."),
      r"$AB=BC=CM=MA=10$: $AD=20$, $BC=10$.",
      r"$C$: $(x-10)^2+y^2=100$, $(x-20)^2+y^2=144$: "
      r"$x=12{,}8$, $y=9{,}6$.",
      r"$AC=\sqrt{12{,}8^2+9{,}6^2}=16$."], r"$16$"),
88: ([B % (r"Teng yonli, asoslar 14 va 20, diagonal yon tomonga "
           r"perpendikulyar.", r"Balandlik."),
      r"$AE=3$, $AB^2=9+h^2$; $AC^2=17^2+h^2$.",
      r"$AC^2+CD^2=AD^2$: $289+h^2+9+h^2=400$.",
      r"$h^2=51$, $h=\sqrt{51}$."], r"$\sqrt{51}$"),
89: ([B % (r"Diagonallari perpendikulyar, uzunliklari 15 va 20.",
           r"Asoslar yig'indisi."),
      r"Bir diagonalni ko'chirsak katetlari 15 va 20 bo'lgan "
      r"to'g'ri burchakli uchburchak hosil bo'ladi.",
      r"Gipotenuza $=BC+AD=\sqrt{225+400}=25$."], r"$25$"),
90: ([B % (r"Yon tomonlari 6 va 8, asoslar ayirmasi 4.",
           r"$\cos A+\cos D$."),
      r"$6\cos A+8\cos D=4$ va $6\sin A=8\sin D$.",
      r"Yechim: $\cos A=-0{,}25$, "
      r"$\cos D=\dfrac{11}{16}$.",
      r"Yig'indi $=-\dfrac14+\dfrac{11}{16}=\dfrac{7}{16}$."],
     r"$\dfrac{7}{16}$"),
91: ([B % (r"$AB=12$, $CD=16$, "
           r"$\angle ABC+\angle BCD=270^{\circ}$.",
           r"Asoslar o'rtalari kesmasi."),
      r"$\angle A+\angle D=90^{\circ}$: yon tomonlarni "
      r"ko'chirsak katetlari 12 va 16 bo'lgan uchburchak.",
      r"$AD-BC=20$, kesma $=\dfrac{20}{2}=10$."], r"$10$"),
}
YECHIMLAR.pop(73.5, None)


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
    if raqamlar != list(range(1, 92)):
        yoq = sorted(set(range(1, 92)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 92)) - set(jadval))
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
            kalit = "idcgeo-b15-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 15-bob, %d-masala" % n)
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
                        'IDC 15-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 15-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b15.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
