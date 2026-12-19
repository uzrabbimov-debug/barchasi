# -*- coding: utf-8 -*-
"""IDC "Geometriya" 5-bobining 91 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_5-mavzu_asl.tex` dan o'qiladi
(50--63-betlar, 91/91 masala, 70 chizma). Javoblar kitobning
63-betidagi kalit bilan `idc_sifat.py --bob 5` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob5_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob5_kitob.py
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
       "IDC_geometriya_5-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-234.json"

SUBTOPIC = 157
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 5-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (1, 2, 3, 14):
    USUL[_n] = 1
for _n in (4, 5, 8, 9, 10, 11, 22, 23, 69):
    USUL[_n] = 2
for _n in (6, 7, 15, 16, 17, 18, 19, 20, 21):
    USUL[_n] = 16
for _n in (12, 13, 32, 33, 34, 35, 39, 40, 41, 42, 43, 44, 81):
    USUL[_n] = 4
for _n in (24, 25, 26, 27, 45, 46, 47, 48, 49, 54, 55, 72, 73, 79):
    USUL[_n] = 5
for _n in (36, 37, 38, 50, 51, 52):
    USUL[_n] = 6
for _n in (28, 29, 30, 31, 87, 88):
    USUL[_n] = 12
for _n in (53, 56, 57, 58, 59, 60):
    USUL[_n] = 17
for _n in (61, 62, 63, 64, 70, 76):
    USUL[_n] = 13
for _n in (67, 68, 71, 84):
    USUL[_n] = 14
for _n in (65, 66, 77, 86):
    USUL[_n] = 15
for _n in (75, 78):
    USUL[_n] = 18
for _n in (83, 85):
    USUL[_n] = 19
for _n in (89, 90):
    USUL[_n] = 20
for _n in (74, 80, 82):
    USUL[_n] = 21
USUL[91] = 22

BALL = {}
for _n in range(1, 92):
    if _n <= 31:
        BALL[_n] = 1
    elif _n <= 68:
        BALL[_n] = 2
    elif _n <= 80:
        BALL[_n] = 3
    elif _n <= 86:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

YECHIMLAR = {
1: ([B % (r"$CA=3$, $CB=4$, $C$ da to'g'ri burchak.", r"$AB$."),
     P + r" $AB^2=3^2+4^2=25$.", r"$AB=5$."], r"$5$"),
2: ([B % (r"$CA=5$, $CB=12$.", r"$AB$."),
     r"$AB^2=25+144=169$.", r"$AB=13$."], r"$13$"),
3: ([B % (r"$CA=8$, $CB=15$.", r"$AB$."),
     r"$AB^2=64+225=289$.", r"$AB=17$."], r"$17$"),
4: ([B % (r"$AB=25$, $AC=24$.", r"$BC$."),
     r"$BC^2=625-576=49$.", r"$BC=7$."], r"$7$"),
5: ([B % (r"$AB=29$, $CB=21$.", r"$AC$."),
     r"$AC^2=841-441=400$.", r"$AC=20$."], r"$20$"),
6: ([B % (r"$AB\perp BC$, $AD\perp CD$, $AB=3$, $AD=4$, $CD=5$.",
          r"$BC$."),
     r"$AC$ ikki marta hisoblanadi: $AC^2=AB^2+BC^2=AD^2+DC^2$.",
     r"$9+x^2=16+25=41$, $x^2=32$.",
     r"$x=4\sqrt2$."], r"$4\sqrt2$"),
7: ([B % (r"$AB\perp AD$, $DC\perp BC$, $AB=8$, $CD=6$, $AD=x-1$, "
          r"$BC=x+1$.", "$x$."),
     r"$BD$ ikki marta: $8^2+(x-1)^2=6^2+(x+1)^2$.",
     r"$64-2x+1=36+2x+1$, $4x=28$.",
     r"$x=7$."], r"$7$"),
8: ([B % (r"$CD=8$, $DA=4$, $BD=10$.", r"$BA$."),
     r"$BC^2=BD^2-CD^2=100-64=36$, $BC=6$.",
     r"$CA=8+4=12$.",
     r"$BA=\sqrt{36+144}=\sqrt{180}=6\sqrt5$."], r"$6\sqrt5$"),
9: ([B % (r"$BC=12$, $BD=13$, $BA=20$.", r"$DA$."),
     r"$CD=\sqrt{169-144}=5$.",
     r"$CA=\sqrt{400-144}=16$.",
     r"$DA=16-5=11$."], r"$11$"),
10: ([B % (r"$CD=15$, $DA=1$, $BD=17$.", r"$BA$."),
      r"$BC=\sqrt{289-225}=8$.",
      r"$CA=15+1=16$.",
      r"$BA=\sqrt{64+256}=8\sqrt5$."], r"$8\sqrt5$"),
11: ([B % (r"$BC=15$, $BD=17$, $BA=25$.", r"$DA$."),
      r"$CD=\sqrt{289-225}=8$, $CA=\sqrt{625-225}=20$.",
      r"$DA=20-8=12$."], r"$12$"),
12: ([B % (r"$BD\perp AC$, $AB=10$, $BC=17$, $AC=21$.", r"$BD$."),
      r"$AD=\sqrt{100-x^2}$, $DC=\sqrt{289-x^2}$ va yig'indisi $21$.",
      r"$x=8$ da $6+15=21$ bajariladi.",
      r"$BD=8$."], r"$8$"),
13: ([B % (r"$AB=13$, $BC=20$, $AC=21$.", r"$BD$."),
      r"$x=12$ da $\sqrt{169-144}+\sqrt{400-144}=5+16=21$.",
      r"$BD=12$."], r"$12$"),
14: ([B % (r"$BC=4$, $CA=5$, $AD=2\sqrt2$.", r"$BD$."),
      r"$BA^2=16+25=41$.",
      r"$BD^2=BA^2+AD^2=41+8=49$.",
      r"$BD=7$."], r"$7$"),
15: ([B % (r"$CD=2$, $CA=3$, $AB=2\sqrt3$.", r"$BD$."),
      r"$DA^2=4+9=13$.",
      r"$BD^2=13+12=25$.",
      r"$BD=5$."], r"$5$"),
16: ([B % (r"$CA=12$, $AB=8$, $BD=17$.", r"$CD$."),
      r"$DA^2=289-64=225$, $DA=15$.",
      r"$CD=\sqrt{225-144}=9$."], r"$9$"),
17: ([B % (r"$CD=\sqrt{15}$, $AB=6$, $BD=10$.", r"$CA$."),
      r"$DA^2=100-36=64$, $DA=8$.",
      r"$CA=\sqrt{64-15}=7$."], r"$7$"),
18: ([B % (r"$CD=5$, $BC=6$, $BA=3$, ketma-ket perpendikulyar.",
           r"$AD$."),
      r"Gorizontal farq $5+3=8$, vertikal farq $6$.",
      r"$AD=\sqrt{64+36}=10$."], r"$10$"),
19: ([B % (r"$CD=4$, $BC=5$, $BA=8$.", r"$AD$."),
      r"Gorizontal farq $4+8=12$, vertikal farq $5$.",
      r"$AD=\sqrt{144+25}=13$."], r"$13$"),
20: ([B % (r"$BC=3$, $AB=4$, $AD=8$.", r"$CD$."),
      r"Gorizontal farq $8-3=5$, vertikal farq $4$.",
      r"$CD=\sqrt{25+16}=\sqrt{41}$."], r"$\sqrt{41}$"),
21: ([B % (r"$BC=5$, $AB=6$, $AD=13$.", r"$CD$."),
      r"Gorizontal farq $13-5=8$, vertikal farq $6$.",
      r"$CD=\sqrt{64+36}=10$."], r"$10$"),
22: ([B % (r"$AC=x$, $BC=x+7$, $AB=x+9$.", "$x$."),
      r"$x^2+(x+7)^2=(x+9)^2$.",
      r"$x^2-4x-32=0$, ildizlari $8$ va $-4$.",
      r"$x=8$."], r"$8$"),
23: ([B % (r"$AC=x$, $BC=3x+3$, $AB=3x+4$.", "$x$."),
      r"$x^2+(3x+3)^2=(3x+4)^2$.",
      r"$x^2-6x-7=0$, ildizlari $7$ va $-1$.",
      r"$x=7$."], r"$7$"),
24: ([B % (r"$CD\perp AB$, $AC=6$, $BC=8$, $AD=2$.", r"$BD$."),
      r"$CD^2=36-4=32$.",
      r"$BD^2=64-32=32$, $BD=4\sqrt2$."], r"$4\sqrt2$"),
25: ([B % (r"$AC=5$, $BC=4\sqrt2$, $AD=3$.", r"$BD$."),
      r"$CD^2=25-9=16$.",
      r"$BD^2=32-16=16$, $BD=4$."], r"$4$"),
26: ([B % (r"$CD\perp AB$, $AD=3$, $BD=7$.", r"$BC^2-AC^2$."),
      r"$BC^2=CD^2+49$, $AC^2=CD^2+9$.",
      r"$BC^2-AC^2=49-9=40$."], r"$40$"),
27: ([B % (r"$AD=5$, $BD=11$.", r"$BC^2-AC^2$."),
      r"$BC^2-AC^2=121-25=96$."], r"$96$"),
28: ([B % (r"$AC\perp BD$, $AB=3$, $BC=4$, $CD=5$.", r"$AD$."),
      r"Diagonallari perpendikulyar to'rtburchakda "
      r"$AB^2+CD^2=BC^2+AD^2$.",
      r"$9+25=16+x^2$, $x^2=18$.",
      r"$x=3\sqrt2$."], r"$3\sqrt2$"),
29: ([B % (r"$AB=x$, $BC=x+5$, $CD=x+8$, $AD=x+5$.", "$x$."),
      r"$x^2+(x+8)^2=(x+5)^2+(x+5)^2$.",
      r"$16x+64=20x+50$, $4x=14$.",
      r"$x=3{,}5$."], r"$3{,}5$"),
30: ([B % (r"$AB=6$, $CD=8$.", r"$AD^2+BC^2$."),
      r"$AD^2+BC^2=AB^2+CD^2=36+64=100$."], r"$100$"),
31: ([B % (r"$AB=5$, $AD^2+BC^2=61$.", r"$CD$."),
      r"$25+x^2=61$, $x^2=36$.",
      r"$x=6$."], r"$6$"),
32: ([B % (r"$AC=BC=10$, $AB=16$, $CD\perp AB$.", r"$CD$."),
      r"Teng yonli uchburchakda balandlik asosni teng bo'ladi: $AD=8$.",
      r"$CD=\sqrt{100-64}=6$."], r"$6$"),
33: ([B % (r"$AC=CB=10$, $AB=12$, $BD=9$.", r"$CD$."),
      r"Balandlik asosi $AB$ o'rtasida, $A$ dan $6$ uzoqlikda; "
      r"balandlik $h=\sqrt{100-36}=8$.",
      r"$D$ nuqta $A$ dan $12+9=21$ uzoqlikda.",
      r"$CD=\sqrt{64+(21-6)^2}=\sqrt{64+225}=17$."], r"$17$"),
34: ([B % (r"$AC=CB=BD=25$, $AD=5$.", r"$CD$."),
      r"$AB=AD+DB=5+25=30$, balandlik asosi $A$ dan $15$ uzoqlikda.",
      r"$h=\sqrt{625-225}=20$.",
      r"$CD=\sqrt{400+(15-5)^2}=\sqrt{500}=10\sqrt5$."], r"$10\sqrt5$"),
35: ([B % (r"$AC=CB=\sqrt{41}$, $BD=8$, $AD=2$.", r"$CD$."),
      r"$AB=10$, balandlik asosi $A$ dan $5$ uzoqlikda, "
      r"$h=\sqrt{41-25}=4$.",
      r"$CD=\sqrt{16+(5-2)^2}=5$."], r"$5$"),
36: ([B % (r"$CD$ --- gipotenuzaga balandlik, $AD=4$, $BD=9$.",
           r"$CD$."),
      r"$CD^2=AD\cdot BD=36$.",
      r"$CD=6$."], r"$6$"),
37: ([B % (r"$AD=4$, $BD=9$.", r"$BC$."),
      r"$BC^2=BD\cdot AB=9\cdot13=117$.",
      r"$BC=3\sqrt{13}$."], r"$3\sqrt{13}$"),
38: ([B % (r"$AD=4$, $CD=8$.", r"$BD$."),
      r"$CD^2=AD\cdot BD$: $64=4x$.",
      r"$x=16$."], r"$16$"),
39: ([B % (r"$AD\perp BC$, $BD=3$, $AC=3\sqrt6$.", r"$CD$."),
      r"$AC^2=CD\cdot BC$: $54=x(x+3)$.",
      r"$x^2+3x-54=0$, ildizi $x=6$."], r"$6$"),
40: ([B % (r"$BD=1$, $AC=6\sqrt2$.", r"$CD$."),
      r"$72=x(x+1)$, $x^2+x-72=0$.",
      r"$x=8$."], r"$8$"),
41: ([B % (r"$AC=6$, $CD=4$.", r"$BD$."),
      r"$AC^2=CD\cdot BC$: $36=4(4+x)$.",
      r"$4+x=9$, $x=5$."], r"$5$"),
42: ([B % (r"$AB=8$, $BD=4$.", r"$CD$."),
      r"$AB^2=BD\cdot BC$: $64=4(4+x)$.",
      r"$x=12$."], r"$12$"),
43: ([B % (r"$AB=3$, $AC=4$.", r"$AD$."),
      r"$BC=5$.",
      r"$AD=\dfrac{AB\cdot AC}{BC}=\dfrac{12}{5}=2{,}4$."], r"$2{,}4$"),
44: ([B % (r"$AB=15$, $AC=20$.", r"$AD$."),
      r"$BC=25$.",
      r"$AD=\dfrac{15\cdot20}{25}=12$."], r"$12$"),
45: ([B % (r"$AB=5$, $AC=12$.", r"$BD$."),
      r"$BC=13$.",
      r"$BD=\dfrac{AB^2}{BC}=\dfrac{25}{13}$."], r"$\dfrac{25}{13}$"),
46: ([B % (r"$AB=12$, $AC=16$.", r"$CD$."),
      r"$BC=20$.",
      r"$CD=\dfrac{AC^2}{BC}=\dfrac{256}{20}=\dfrac{64}{5}$."],
     r"$\dfrac{64}{5}$"),
47: ([B % (r"$AB:AC=2:5$.", r"$BD:CD$."),
      r"$BD:CD=AB^2:AC^2$.",
      r"$BD:CD=4:25$."], r"$4:25$"),
48: ([B % (r"$BD:CD=1:9$.", r"$AB:AC$."),
      r"$AB:AC=\sqrt{BD}:\sqrt{CD}=1:3$."], r"$1:3$"),
49: ([B % (r"$BC=50$, $AB:AC=3:4$.", r"$BD$."),
      r"$BD:CD=9:16$, jami $25$ ulush.",
      r"$BD=50\cdot\dfrac{9}{25}=18$."], r"$18$"),
50: ([B % (r"$AB:AC=1:3$, $BD=x$, $CD=x+16$.", "$x$."),
      r"$BD:CD=1:9$: $\dfrac{x}{x+16}=\dfrac19$.",
      r"$9x=x+16$, $x=2$."], r"$2$"),
51: ([B % (r"$AB:AC=1:3$, $BD=x$, $CD=x+16$.", r"$AD$."),
      r"$x=2$, demak $BD=2$, $CD=18$.",
      r"$AD=\sqrt{2\cdot18}=6$."], r"$6$"),
52: ([B % (r"$AB:AC=3:4$, $BD=x$, $CD=x+14$.", "$x$."),
      r"$BD:CD=9:16$: $\dfrac{x}{x+14}=\dfrac{9}{16}$.",
      r"$16x=9x+126$, $x=18$."], r"$18$"),
53: ([B % (r"$AE=8$, $FB=12$, ikkita to'g'ri burchakli uchburchak.",
           r"$AC:BD$."),
      r"$AC^2=AE\cdot AB$ va $BD^2=BF\cdot AB$.",
      r"$AC:BD=\sqrt8:\sqrt{12}=\sqrt{\dfrac23}$.",
      r"$AC:BD=\dfrac{\sqrt6}{3}$."], r"$\dfrac{\sqrt6}{3}$"),
54: ([B % (r"$AC\perp CB$, $AD=8$, $BD=12$, $AC=CD$.", r"$AC$."),
      r"$AB=20$; $AC=CD$ bo'lgani uchun balandlik asosi $AD$ ning "
      r"o'rtasida, ya'ni $A$ dan $4$ uzoqlikda.",
      r"$AC^2=4\cdot20=80$.",
      r"$AC=4\sqrt5$."], r"$4\sqrt5$"),
55: ([B % (r"$AD\perp AC$, $BD=9$, $CD=15$, $AB=AC$.", r"$AC$."),
      r"$BC=24$, balandlik asosi $H$ --- $BC$ o'rtasi, $BH=12$, "
      r"$DH=3$, $HC=12$.",
      r"$ADC$ da $AH^2=DH\cdot HC=36$, $AH=6$.",
      r"$AC^2=36+144=180$, $AC=6\sqrt5$."], r"$6\sqrt5$"),
56: ([B % (r"$EA=2$, $AC=4$, ketma-ket perpendikulyarlar.", r"$BD$."),
      r"$EDC$ da $ED^2=EA\cdot EC=2\cdot6=12$.",
      r"$BEC$ da $ED^2=BD\cdot DC$ va $EC^2=DC\cdot BC$.",
      r"$DC^2=36-12=24$, $DC=2\sqrt6$; $BD=\dfrac{12}{2\sqrt6}"
      r"=\sqrt6$."], r"$\sqrt6$"),
57: ([B % (r"$BD=4$, $DC=16$.", r"$EA:AC$."),
      r"$ED^2=4\cdot16=64$, $EC^2=16\cdot20=320$.",
      r"$EA=\dfrac{ED^2}{EC}$, $AC=\dfrac{DC^2}{EC}$.",
      r"$EA:AC=64:256=1:4$."], r"$1:4$"),
58: ([B % (r"$AE=2$, $EC=8$.", r"$DE$."),
      r"$BE^2=AE\cdot EC=16$, $BE=4$.",
      r"$ABD$ to'g'ri burchakli va $AE$ --- balandlik: "
      r"$AE^2=BE\cdot ED$.",
      r"$4=4\cdot DE$, $DE=1$."], r"$1$"),
59: ([B % (r"$AF=4$, $EC=4$, $FD=1$.", r"$FB$."),
      r"$ACD$ da $CF^2=AF\cdot FD=4$, $CF=2$.",
      r"$EF=EC+CF=6$.",
      r"$EF^2=AF\cdot FB$: $36=4\cdot FB$, $FB=9$."], r"$9$"),
60: ([B % (r"$AF=FG=GB=4$.", r"$CD$."),
      r"$AB=12$; $CF^2=4\cdot8=32$, $DG^2=8\cdot4=32$, "
      r"$CF=DG=4\sqrt2$.",
      r"$C$ va $D$ turli tomonda: "
      r"$CD^2=FG^2+(CF+DG)^2=16+128=144$.",
      r"$CD=12$."], r"$12$"),
61: ([B % (r"$AB=6$, $BC=8$, $BD$ --- mediana.", r"$BD$."),
      r"$AC=10$.",
      r"$BD=\dfrac{AC}{2}=5$."], r"$5$"),
62: ([B % (r"$AB=2\sqrt{10}$, $BC=8$.", r"$BD$."),
      r"$AC^2=40+64=104$, $AC=2\sqrt{26}$.",
      r"$BD=\sqrt{26}$."], r"$\sqrt{26}$"),
63: ([B % (r"$AB=2\sqrt{11}$, $BD=6$.", r"$BC$."),
      r"$AC=12$.",
      r"$BC=\sqrt{144-44}=10$."], r"$10$"),
64: ([B % (r"$BC=2\sqrt{30}$, $BD=6{,}5$.", r"$AB$."),
      r"$AC=13$.",
      r"$AB=\sqrt{169-120}=7$."], r"$7$"),
65: ([B % (r"$AB=15$, $BC=20$, $BE$ --- balandlik, $BD$ --- mediana.",
           r"$P(BDE)$."),
      r"$AC=25$, $BD=12{,}5$, $BE=\dfrac{15\cdot20}{25}=12$.",
      r"$AE=\dfrac{225}{25}=9$, $DE=12{,}5-9=3{,}5$.",
      r"$P=12{,}5+3{,}5+12=28$."], r"$28$"),
66: ([B % (r"$AB=7$, $BC=24$.", r"$P(BDE)$."),
      r"$AC=25$, $BD=12{,}5$, $BE=\dfrac{168}{25}$, "
      r"$AE=\dfrac{49}{25}$.",
      r"$DE=\dfrac{625-98}{50}=\dfrac{527}{50}$.",
      r"$P=\dfrac{744}{25}$."], r"$\dfrac{744}{25}$"),
67: ([B % (r"$AD=\sqrt{52}$ va $CE=\sqrt{73}$ --- medianalar.",
           r"$AC$."),
      r"$AB^2+\dfrac{BC^2}{4}=52$ va $BC^2+\dfrac{AB^2}{4}=73$.",
      r"Qo'shsak $\dfrac54(AB^2+BC^2)=125$, "
      r"$AB^2+BC^2=100$.",
      r"$AC=10$."], r"$10$"),
68: ([B % (r"$AD=8$ va $CE=\sqrt{116}$ --- medianalar.", r"$AC$."),
      r"$\dfrac54(AB^2+BC^2)=64+116=180$.",
      r"$AB^2+BC^2=144$, $AC=12$."], r"$12$"),
69: ([B % (r"bir kateti $9$, gipotenuzasi $41$.", "ikkinchi katet."),
      r"$\sqrt{1681-81}=\sqrt{1600}=40$."], r"$40$"),
70: ([B % (r"bir kateti $5$, gipotenuzaga mediana $6{,}5$.",
           "perimetr."),
      r"Gipotenuza $2\cdot6{,}5=13$.",
      r"Ikkinchi katet $\sqrt{169-25}=12$.",
      r"$P=5+12+13=30$."], r"$30$"),
71: ([B % (r"bir kateti $6$, bu katetga mediana $\sqrt{73}$.",
           "perimetr."),
      r"Mediana: $b^2+3^2=73$, $b=8$.",
      r"Gipotenuza $\sqrt{36+64}=10$.",
      r"$P=6+8+10=24$."], r"$24$"),
72: ([B % (r"proyeksiyalar $18$ va $32$.", "perimetr."),
      r"Gipotenuza $18+32=50$.",
      r"Katetlar $\sqrt{18\cdot50}=30$ va $\sqrt{32\cdot50}=40$.",
      r"$P=120$."], r"$120$"),
73: ([B % (r"tomonlari $10$, $12$, $15$.",
           "katta tomonning kichik tomondagi proyeksiyasi."),
      r"$p=\dfrac{15^2+10^2-12^2}{2\cdot10}$.",
      r"$p=\dfrac{181}{20}=9{,}05$."], r"$9{,}05$"),
74: ([B % (r"katetlari $12$ va $5$.", "sinuslar yig'indisi."),
      r"Gipotenuza $13$.",
      r"$\sin90^\circ+\dfrac{12}{13}+\dfrac{5}{13}"
      r"=1+\dfrac{17}{13}$.",
      r"$=2\dfrac{4}{13}$."], r"$2\dfrac{4}{13}$"),
75: ([B % (r"tomonlari geometrik progressiya, maxraji $q$.",
           r"$q^2-q^4$."),
      r"Tomonlar $a$, $aq$, $aq^2$: $a^2+a^2q^2=a^2q^4$.",
      r"$1+q^2=q^4$, ya'ni $q^4-q^2=1$.",
      r"$q^2-q^4=-1$."], r"$-1$"),
76: ([B % (r"gipotenuzaga mediana $5$, balandlik $4{,}8$.",
           "perimetr."),
      r"Gipotenuza $10$, $ab=10\cdot4{,}8=48$.",
      r"$(a+b)^2=100+96=196$, $a+b=14$.",
      r"$P=24$."], r"$24$"),
77: ([B % (r"katetlari $12$ va $16$, $AD$ mediana, $AE$ balandlik.",
           r"$P(ADE)$."),
      r"$BC=20$, $AD=10$, $AE=\dfrac{12\cdot16}{20}=9{,}6$.",
      r"$BE=\dfrac{144}{20}=7{,}2$, $DE=10-7{,}2=2{,}8$.",
      r"$P=10+9{,}6+2{,}8=22{,}4$."], r"$22{,}4$"),
78: ([B % (r"tomonlari arifmetik progressiya.",
           "katta katet : kichik katet."),
      r"Tomonlar $a-d$, $a$, $a+d$: $(a-d)^2+a^2=(a+d)^2$.",
      r"$a=4d$, tomonlar $3d$, $4d$, $5d$.",
      r"$4:3$."], r"$4:3$"),
79: ([B % (r"$AC:BC=5:6$, proyeksiyalar farqi $22$.", "gipotenuza."),
      r"Proyeksiyalar $\dfrac{AC^2}{AB}$ va $\dfrac{BC^2}{AB}$.",
      r"$\dfrac{36k^2-25k^2}{AB}=22$ va $AB=k\sqrt{61}$.",
      r"$\dfrac{11k}{\sqrt{61}}=22$, $k=2\sqrt{61}$.",
      r"$AB=2\cdot61=122$."], r"$122$"),
80: ([B % (r"tangenslar yig'indisi $\dfrac52$.",
           "balandlik ajratgan kesmalar nisbati."),
      r"$t+\dfrac1t=\dfrac52$, demak $t=2$ (yoki $\dfrac12$).",
      r"Kesmalar nisbati $t^2$ ga teng.",
      r"$4:1$."], r"$4:1$"),
81: ([B % (r"o'tkir burchak $\alpha$, gipotenuza $c$.",
           "gipotenuzaga balandlik."),
      r"Katetlar $c\cos\alpha$ va $c\sin\alpha$.",
      r"$h=\dfrac{c\cos\alpha\cdot c\sin\alpha}{c}"
      r"=c\cos\alpha\sin\alpha$."], r"$c\cos\alpha\sin\alpha$"),
82: ([B % (r"burchaklar sinuslari arifmetik progressiya, gipotenuza "
           r"$15$.", "gipotenuzaga balandlik."),
      r"$\sin A+1=2\sin C$ va $\sin^2A+\sin^2C=1$.",
      r"$5\sin^2C=4\sin C$: $\sin C=\dfrac45$, $\sin A=\dfrac35$.",
      r"Katetlar $9$ va $12$, $h=\dfrac{108}{15}=7{,}2$."], r"$7{,}2$"),
83: ([B % (r"mediana ajratgan perimetrlar $32$ va $36$.", "perimetr."),
      r"Mediana $\dfrac{c}{2}$, demak qismlar perimetri $a+c$ va "
      r"$b+c$.",
      r"$a-b=4$ va $a+b=68-2c$; $a^2+b^2=c^2$.",
      r"$c^2-136c+2320=0$: $c=20$.",
      r"$P=68-20=48$."], r"$48$"),
84: ([B % (r"gipotenuza $25$, balandlik $12$.",
           "medianalar nisbati."),
      r"$ab=300$, $a+b=35$: katetlar $20$ va $15$.",
      r"$m_1^2=15^2+10^2=325$, $m_2^2=20^2+7{,}5^2=456{,}25$.",
      r"Nisbat $\sqrt{\dfrac{325}{456{,}25}}=\sqrt{\dfrac{52}{73}}$."],
     r"$\sqrt{\dfrac{52}{73}}$"),
85: ([B % (r"balandlik ajratgan perimetrlar $15$ va $36$.",
           "perimetr."),
      r"Balandlik hosil qilgan uchburchaklar asosiy uchburchakka "
      r"o'xshash, perimetrlar nisbati tomonlar nisbatiga teng.",
      r"$a:b=15:36=5:12$, demak $c=13k$, $a=5k$.",
      r"$\dfrac{5}{13}P=15$, $P=39$."], r"$39$"),
86: ([B % (r"katetlari $60$ va $80$, $CD$ balandlik, $CM$ mediana.",
           r"$CDM$ tomonlari."),
      r"$AB=100$, $CD=48$, $CM=50$.",
      r"$AD=\dfrac{3600}{100}=36$, $AM=50$, $DM=14$.",
      r"Tomonlar: $14$, $48$, $50$."], r"$14$, $48$, $50$"),
87: ([B % (r"$AB\perp DE$, $EC=AC=6$, $CD=BC=8$.", r"$CF$."),
      r"$BCE$ to'g'ri burchakli: katetlari $8$ va $6$, "
      r"$BE=10$.",
      r"$CF$ --- gipotenuzaga balandlik: "
      r"$CF=\dfrac{8\cdot6}{10}=4{,}8$."], r"$4{,}8$"),
88: ([B % (r"$DC=CB=5$, $CE=CA=12$.", r"$CG$."),
      r"$DCA$ to'g'ri burchakli: katetlari $5$ va $12$, $DA=13$.",
      r"$CG$ --- gipotenuzaga mediana: $CG=6{,}5$."], r"$6{,}5$"),
89: ([B % (r"$AK=BL=2$, $KM=ML=x$, $\angle KML=90^\circ$.", "$x$."),
      r"$AKM$ teng yonli bo'lsa $\angle AMK=\angle A$; xuddi shunday "
      r"$\angle BML=\angle B$.",
      r"$\angle KML=180^\circ-\angle A-\angle B=90^\circ$ --- shart "
      r"bajariladi.",
      r"Demak $x=AK=2$."], r"$2$"),
90: ([B % (r"$L$ --- gipotenuza o'rtasi, $\angle MLN=90^\circ$, "
           r"$AM=2$, $BN=3$.", r"$MN$."),
      r"$L$ atrofida burish natijasida $MN^2=AM^2+BN^2$.",
      r"$MN^2=4+9=13$.",
      r"$MN=\sqrt{13}$."], r"$\sqrt{13}$"),
91: ([B % (r"$AB=2\sqrt3$, $AC=4$, $\angle BAC=150^\circ$.",
           r"$BD:DC$."),
      r"$BC^2=12+16+24=52$, $BC=2\sqrt{13}$.",
      r"$D$ o'rta perpendikulyarda: $DA=DC=t$ va "
      r"$\cos C=\dfrac{2}{t}$.",
      r"$\cos C=\dfrac{16+52-12}{2\cdot4\cdot2\sqrt{13}}"
      r"=\dfrac{3{,}5}{\sqrt{13}}$, demak $t=\dfrac{4\sqrt{13}}{7}$.",
      r"$BD=2\sqrt{13}-t=\dfrac{10\sqrt{13}}{7}$, nisbat $5:2$."],
     r"$5:2$"),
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
            kalit = "idcgeo-b5-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 5-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 5-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 50 AND 63 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b5-%')",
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
    p = argparse.ArgumentParser(description="IDC 5-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b5kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
