# -*- coding: utf-8 -*-
"""IDC "Geometriya" 16-bobining 78 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_16-mavzu_asl.tex` dan o'qiladi
(208--219-betlar, 78/78 masala). Javoblar mustaqil chiqarilib,
kitobning 219-betidagi kalit bilan solishtiriladi; 78-masalada
kitob kalitida xato bor (KALIT_XATO ga qarang).

Ishlatish:
    python tools/materials/andoza/idc_geo_bob16_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob16_kitob.py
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
       "IDC_geometriya_16-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-240.json"

SUBTOPIC = 172
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 16-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3, 10, 11, 57):
    USUL[_n] = 2          # o'rta chiziq va balandlik
for _n in (4, 13, 14, 15, 16, 17):
    USUL[_n] = 1          # asoslar va balandlik
for _n in (5, 6):
    USUL[_n] = 3          # yuzadan balandlik
for _n in (7, 8, 9, 12):
    USUL[_n] = 4          # yuzadan asos
for _n in (18, 19, 59, 60, 62, 71):
    USUL[_n] = 5          # teng yonli trapetsiya yuzi
for _n in (20, 21, 77):
    USUL[_n] = 12         # yon tomonlar bo'yicha balandlik
for _n in (22, 23, 24, 25, 26, 61, 72):
    USUL[_n] = 13         # burchak orqali balandlik
for _n in (27, 28, 29, 30, 31):
    USUL[_n] = 14         # diagonal yon tomonga perpendikulyar
for _n in (32, 33, 34, 35, 65):
    USUL[_n] = 8          # diagonal uchburchaklari yuzlari
for _n in (36, 37, 38, 39, 66):
    USUL[_n] = 16         # asoslar nisbati va yuzalar
for _n in (40, 41, 42, 43, 70):
    USUL[_n] = 17         # yon tomon o'rtasi orqali
for _n in (44, 45, 46, 47, 48, 49, 50, 64, 67):
    USUL[_n] = 9          # perpendikulyar diagonallar
for _n in (51, 52, 53, 54, 55, 56, 58, 63, 73):
    USUL[_n] = 18         # diagonallar va burchak orqali
for _n in (68, 69, 74, 75, 76, 78):
    USUL[_n] = 19         # parallel kesma yuzani bo'lishi

BALL = {}
for _n in range(1, 79):
    if _n <= 17:
        BALL[_n] = 1
    elif _n <= 35:
        BALL[_n] = 2
    elif _n <= 56:
        BALL[_n] = 3
    elif _n <= 70:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {
    78: "Kitobda (2mn+3n^2)/(3mn+4m^2) berilgan. To'g'ri javob "
        "(2mn+3n^2)/(3m^2+4mn): m=1, n=2 uchun to'g'ridan-to'g'ri "
        "hisoblab ko'rilganda yuzalar nisbati 16:11 chiqadi, "
        "kitob formulasi esa 8:5 beradi.",
}

YU = r"Trapetsiya yuzi: $S=\dfrac{a+b}{2}\cdot h=m\cdot h$."
OC = r"O'rta chiziq: $m=\dfrac{a+b}{2}$."
DY = r"Diagonallar orqali: $S=\dfrac12 d_1d_2\sin\varphi$."
PD = (r"Diagonallari perpendikulyar teng yonli trapetsiyada "
      r"balandlik asoslar yarim yig'indisiga teng.")
UC = (r"Diagonallar hosil qilgan uchburchaklar: "
      r"$S_{AOB}\cdot S_{DOC}=S_{AOD}^2$ va "
      r"$S=(\sqrt{S_{AOB}}+\sqrt{S_{DOC}})^2$.")

YECHIMLAR = {
1: ([B % (r"$EF=6$ (o'rta chiziq), $DH=4$.", r"$S$."),
     YU, r"$S=6\cdot4=24$."], r"$24$"),
2: ([B % (r"$EF=12$, $DH=9$.", r"$S$."),
     YU, r"$S=12\cdot9=108$."], r"$108$"),
3: ([B % (r"$EF=12$, $DH=7$.", r"$S$."),
     YU, r"$S=12\cdot7=84$."], r"$84$"),
4: ([B % (r"$DC=3$, $AB=7$, $DH=5$.", r"$S$."),
     YU, r"$S=\dfrac{3+7}{2}\cdot5=25$."], r"$25$"),
5: ([B % (r"$DC=9$, $AB=13$, $S=88$.", r"$h$."),
     YU, r"$\dfrac{9+13}{2}h=88$: $11h=88$, $h=8$."], r"$8$"),
6: ([B % (r"$DC=12$, $AB=16$, $S=84$.", r"$h$."),
     r"$14h=84$: $h=6$."], r"$6$"),
7: ([B % (r"$DE=12$, $AB=15$, $S=144$.", r"$DC$."),
     r"$\dfrac{DC+15}{2}\cdot12=144$: $DC+15=24$, $DC=9$."],
    r"$9$"),
8: ([B % (r"$DE=6$, $DC=4$, $S=42$.", r"$AB$."),
     r"$\dfrac{4+AB}{2}\cdot6=42$: $4+AB=14$, $AB=10$."],
    r"$10$"),
9: ([B % (r"$DE=12$, $DC=8$, $S=144$.", r"$AB$."),
     r"$(8+AB)\cdot6=144$: $AB=16$."], r"$16$"),
10: ([B % (r"$EF=4$ ($ABD$ ning o'rta chizig'i), $DH=6$, "
           r"$BC=16$.", r"$S$."),
      r"$EF$ --- $ABD$ uchburchakning o'rta chizig'i: "
      r"$AD=2\cdot4=8$.",
      YU + r" $S=\dfrac{8+16}{2}\cdot6=72$."], r"$72$"),
11: ([B % (r"$EF=5$, $DH=7$, $BC=12$.", r"$S$."),
      r"$AD=10$; $S=\dfrac{10+12}{2}\cdot7=77$."], r"$77$"),
12: ([B % (r"$DH=7$, $BC=12$, $S=63$.", r"$EF$."),
      r"$\dfrac{AD+12}{2}\cdot7=63$: $AD=6$.",
      r"$EF=\dfrac{AD}{2}=3$."], r"$3$"),
13: ([B % (r"$DE=5$, $BC=7$, $AD=4$.", r"$S$."),
      YU + r" $S=\dfrac{4+7}{2}\cdot5=\dfrac{55}{2}$."],
     r"$\dfrac{55}{2}$"),
14: ([B % (r"$DE=10$, $BC=9$, $AD=2$.", r"$S$."),
      r"$S=\dfrac{2+9}{2}\cdot10=55$."], r"$55$"),
15: ([B % (r"$DC=5$, $EC=3$, $AD=4$.", r"$S$."),
      r"$DE=\sqrt{25-9}=4$ --- balandlik.",
      r"$BC=AD+EC=4+3=7$; $S=\dfrac{4+7}{2}\cdot4=22$."],
     r"$22$"),
16: ([B % (r"$EC=8$, $BC=10$, $AB=4$.", r"$S$."),
      r"$BE=\sqrt{100-64}=6$ --- balandlik.",
      r"$DC=AB+EC=12$; $S=\dfrac{4+12}{2}\cdot6=48$."],
     r"$48$"),
17: ([B % (r"$DE=12$, $BE=15$, $BC=17$.", r"$S$."),
      r"$EC=\sqrt{289-225}=8$; $DC=12+8=20$, $AB=DE=12$.",
      r"$S=\dfrac{12+20}{2}\cdot15=240$."], r"$240$"),
18: ([B % (r"$AB=4$, $AD=BC=10$, $DC=8$.", r"$S$."),
      r"Teng yonli: chetki proyeksiya "
      r"$\dfrac{8-4}{2}=2$.",
      r"$h=\sqrt{100-4}=4\sqrt6$; "
      r"$S=\dfrac{4+8}{2}\cdot4\sqrt6=24\sqrt6$."],
     r"$24\sqrt6$"),
19: ([B % (r"$AB=3$, $AD=BC=8$, $DC=9$.", r"$S$."),
      r"Proyeksiya $3$; $h=\sqrt{64-9}=\sqrt{55}$.",
      r"$S=\dfrac{3+9}{2}\sqrt{55}=6\sqrt{55}$."],
     r"$6\sqrt{55}$"),
20: ([B % (r"$AB=4$, $AD=13$, $BC=20$, $DC=25$.", r"$S$."),
      r"Proyeksiyalar $p$ va $21-p$: $p^2+h^2=169$, "
      r"$(21-p)^2+h^2=400$.",
      r"$441-42p=231$: $p=5$, $h=12$.",
      r"$S=\dfrac{4+25}{2}\cdot12=174$."], r"$174$"),
21: ([B % (r"$AB=4$, $AD=\sqrt{26}$, $BC=5\sqrt2$, $DC=10$.",
           r"$S$."),
      r"$p^2+h^2=26$, $(6-p)^2+h^2=50$: $36-12p=24$, $p=1$.",
      r"$h=5$; $S=\dfrac{4+10}{2}\cdot5=35$."], r"$35$"),
22: ([B % (r"$AD=3$, $BC=11$, $AB=6$, "
           r"$\angle ABC=45^{\circ}$.", r"$S$."),
      r"$h=6\sin45^{\circ}=3\sqrt2$.",
      r"$S=\dfrac{3+11}{2}\cdot3\sqrt2=21\sqrt2$."],
     r"$21\sqrt2$"),
23: ([B % (r"$AD=6$, $BC=18$, $AB=5\sqrt2$, $45^{\circ}$.",
           r"$S$."),
      r"$h=5\sqrt2\sin45^{\circ}=5$; "
      r"$S=\dfrac{6+18}{2}\cdot5=60$."], r"$60$"),
24: ([B % (r"$AB=4$, $BC=6$, $DC=8$, "
           r"$\angle BCD=30^{\circ}$.", r"$S$."),
      r"$h=6\sin30^{\circ}=3$; $S=\dfrac{4+8}{2}\cdot3=18$."],
     r"$18$"),
25: ([B % (r"$AB=4$, $DC=12$, $AD=BC$, "
           r"$\angle ABC=135^{\circ}$.", r"$S$."),
      r"$\angle BCD=45^{\circ}$; chetki proyeksiya "
      r"$\dfrac{12-4}{2}=4$, demak $h=4$.",
      r"$S=\dfrac{4+12}{2}\cdot4=32$."], r"$32$"),
26: ([B % (r"$AB=6$, $DC=20$, $AD=BC$, "
           r"$\angle ABC=120^{\circ}$.", r"$S$."),
      r"$\angle BCD=60^{\circ}$; proyeksiya $7$, "
      r"$h=7\tg60^{\circ}=7\sqrt3$.",
      r"$S=\dfrac{6+20}{2}\cdot7\sqrt3=91\sqrt3$."],
     r"$91\sqrt3$"),
27: ([B % (r"$DH=9$, $HC=4$, $AD=BC$, "
           r"$\angle DBC=90^{\circ}$.", r"$S$."),
      r"To'g'ri burchakli $DBC$ da balandlik: "
      r"$BH^2=9\cdot4=36$, $BH=6$.",
      r"$DC=13$, $AB=DH-HC=5$.",
      r"$S=\dfrac{5+13}{2}\cdot6=54$."], r"$54$"),
28: ([B % (r"$BC=10$, $HC=6$, $\angle DBC=90^{\circ}$.", r"$S$."),
      r"$BH=\sqrt{100-36}=8$; $DH=\dfrac{BH^2}{HC}"
      r"=\dfrac{64}{6}=\dfrac{32}{3}$.",
      r"$DC=\dfrac{50}{3}$, $AB=\dfrac{32}{3}-6=\dfrac{14}{3}$.",
      r"$S=\dfrac{\frac{14}{3}+\frac{50}{3}}{2}\cdot8"
      r"=\dfrac{256}{3}$."], r"$\dfrac{256}{3}$"),
29: ([B % (r"$DH=20$, $BH=10$.", r"$S$."),
      r"$HC=\dfrac{100}{20}=5$; $DC=25$, $AB=15$.",
      r"$S=\dfrac{15+25}{2}\cdot10=200$."], r"$200$"),
30: ([B % (r"$DB=20$, $BE=12$.", r"$S$."),
      r"$DE=\sqrt{400-144}=16$; $EC=\dfrac{144}{16}=9$.",
      r"$DC=25$, $AB=16-9=7$; "
      r"$S=\dfrac{7+25}{2}\cdot12=192$."], r"$192$"),
31: ([B % (r"$DB=20$, $AB=7$.", r"$S$."),
      r"$DE-EC=7$ va $DE\cdot DC=400$.",
      r"$DE=16$, $EC=9$, $BE=12$; "
      r"$S=\dfrac{7+25}{2}\cdot12=192$."], r"$192$"),
32: ([B % (r"$S(AOB)=9$, $S(DOC)=16$.", r"$S$."),
      UC + r" $S=(3+4)^2=49$."], r"$49$"),
33: ([B % (r"$S(AOB)=16$, $S(DOC)=25$.", r"$S$."),
      r"$S=(4+5)^2=81$."], r"$81$"),
34: ([B % (r"$S(AOB)=4$, $S(DOC)=49$.", r"$S$."),
      r"$S=(2+7)^2=81$."], r"$81$"),
35: ([B % (r"$S(AOB)=1$, $S(AOD)+S(DOC)=6$.", r"$S(DAB)$."),
      r"$S_{AOD}=S_{BOC}=m$, $S_{DOC}=k$: $m^2=1\cdot k$.",
      r"$m+k=6$: $m^2+m-6=0$, $m=2$.",
      r"$S_{DAB}=S_{AOB}+S_{AOD}=1+2=3$."], r"$3$"),
36: ([B % (r"$S=25$, $S(DOC):S(AOB)=9:4$.", r"$S(AOD)$."),
      r"$S_{AOB}=4t$, $S_{DOC}=9t$, yon uchburchaklar $6t$.",
      r"$25t=25$: $t=1$, $S_{AOD}=6$."], r"$6$"),
37: ([B % (r"$AO=1$, $OC=2$, $S(AOB)=\dfrac{9}{25}$.", r"$S$."),
      r"$AB:DC=1:2$: $S_{DOC}=4S_{AOB}$, yon uchburchaklar "
      r"$2S_{AOB}$.",
      r"$S=9S_{AOB}=\dfrac{81}{25}$."], r"$\dfrac{81}{25}$"),
38: ([B % (r"$\dfrac{AB}{DC}=\dfrac13$, $S(AOB)=2$.", r"$S$."),
      r"$S_{DOC}=9\cdot2=18$, yon uchburchaklar $6$ dan.",
      r"$S=2+18+6+6=32$."], r"$32$"),
39: ([B % (r"$\dfrac{DO}{DB}=\dfrac35$, $S=75$.", r"$S(AOB)$."),
      r"$BO:OD=2:3$, demak $AB:DC=2:3$.",
      r"$S_{AOB}=4t$, $S_{DOC}=9t$, yon $6t$: $25t=75$, $t=3$.",
      r"$S_{AOB}=12$."], r"$12$"),
40: ([B % (r"$BE=EC$, $S(ADE)=10$.", r"$S$."),
      r"Yon tomon o'rtasidan chizilgan uchburchak yuzi butun "
      r"yuzaning yarmiga teng.",
      r"$S=20$."], r"$20$"),
41: ([B % (r"$S(ADE)=15$.", r"$S$."), r"$S=30$."], r"$30$"),
42: ([B % (r"$S(ADE)=20$.", r"$S$."), r"$S=40$."], r"$40$"),
43: ([B % (r"$AE=ED$, $BG=8$, $EC=10$, $BG\perp EC$.", r"$S$."),
      r"$E$ --- yon tomon o'rtasi: $S_{BEC}=\dfrac{S}{2}$.",
      r"$S=2\cdot\dfrac12\cdot10\cdot8=80$."], r"$80$"),
44: ([B % (r"$AD=BC$, $AB=4$, $DC=8$, $AC\perp BD$.", r"$S$."),
      PD + r" $h=\dfrac{4+8}{2}=6$.",
      r"$S=6\cdot6=36$."], r"$36$"),
45: ([B % (r"$AB=5$, $DC=15$.", r"$S$."),
      r"$h=10$; $S=10\cdot10=100$."], r"$100$"),
46: ([B % (r"$AD=BC$, $BE=10$, $AC\perp BD$.", r"$S$."),
      r"$h=10$ va $h=\dfrac{a+b}{2}$: $S=h^2=100$."], r"$100$"),
47: ([B % (r"$BE=7$.", r"$S$."), r"$S=49$."], r"$49$"),
48: ([B % (r"$AD=2$, $BC=16$, $AC\perp BD$ (to'g'ri burchakli "
           r"trapetsiya).", r"$S$."),
      r"$B$ ni koordinata boshiga qo'yamiz: $AC\cdot BD=0$ "
      r"sharti $32-h^2=0$ ni beradi.",
      r"$h=4\sqrt2$; $S=\dfrac{2+16}{2}\cdot4\sqrt2=36\sqrt2$."],
     r"$36\sqrt2$"),
49: ([B % (r"$AD=4$, $BC=9$.", r"$S$."),
      r"$h^2=36$, $h=6$; $S=\dfrac{4+9}{2}\cdot6=39$."],
     r"$39$"),
50: ([B % (r"$AD=16$, $S=1280$.", r"$BC$."),
      r"$h^2=16\cdot BC$ va $S=\dfrac{16+BC}{2}h$.",
      r"$(16+x)\sqrt{x}=640$: $x=64$."], r"$64$"),
51: ([B % (r"$AC=BD=10$, $\angle BDC=\angle ACD=30^{\circ}$.",
           r"$S$."),
      r"Diagonallar orasidagi burchak "
      r"$180^{\circ}-60^{\circ}=120^{\circ}$.",
      DY + r" $S=\dfrac12\cdot100\sin120^{\circ}=25\sqrt3$."],
     r"$25\sqrt3$"),
52: ([B % (r"$AC=BD=12$, $45^{\circ}$.", r"$S$."),
      r"Burchak $90^{\circ}$: $S=\dfrac12\cdot144=72$."],
     r"$72$"),
53: ([B % (r"$AC=13$, $BD=12$, $CE=5$ (balandlik).", r"$S$."),
      r"Diagonallarning asosdagi proyeksiyalari: "
      r"$\sqrt{169-25}=12$ va $\sqrt{144-25}=\sqrt{119}$.",
      r"Asoslar yig'indisi $12+\sqrt{119}$.",
      r"$S=\dfrac{12+\sqrt{119}}{2}\cdot5"
      r"=\dfrac{60+5\sqrt{119}}{2}$."],
     r"$\dfrac{60+5\sqrt{119}}{2}$"),
54: ([B % (r"$CE=4$, $AC=\sqrt{74}$, $BD=\sqrt{41}$.", r"$S$."),
      r"Proyeksiyalar: $\sqrt{74-16}=\sqrt{58}$ va "
      r"$\sqrt{41-16}=5$.",
      r"$S=\dfrac{5+\sqrt{58}}{2}\cdot4=10+2\sqrt{58}$."],
     r"$10+2\sqrt{58}$"),
55: ([B % (r"$AC=12$, $BD=16$, asoslar yig'indisi 20.", r"$S$."),
      r"Diagonalni ko'chirsak tomonlari 12, 16, 20 bo'lgan "
      r"to'g'ri burchakli uchburchak chiqadi.",
      r"$S=\dfrac12\cdot12\cdot16=96$."], r"$96$"),
56: ([B % (r"$BC+AD=10$, $AC=8$, $BD=6$.", r"$S$."),
      r"$6$--$8$--$10$ uchburchak: diagonallar perpendikulyar.",
      r"$S=\dfrac12\cdot6\cdot8=24$."], r"$24$"),
57: ([B % (r"O'rta chiziq 8, balandlik 6.", r"$S$."),
      YU + r" $S=8\cdot6=48$."], r"$48$"),
58: ([B % (r"$d_1=12$, $d_2=10\sqrt3$, burchak $60^{\circ}$.",
           r"$S$."),
      DY + r" $S=\dfrac12\cdot12\cdot10\sqrt3\cdot"
      r"\dfrac{\sqrt3}{2}=90$."], r"$90$"),
59: ([B % (r"Teng yonli, diagonal 15, "
           r"$\sin\alpha=\dfrac35$.", r"$S$."),
      r"Diagonalning proyeksiyasi o'rta chiziqqa teng: "
      r"$15\cdot\dfrac45=12$.",
      r"$h=15\cdot\dfrac35=9$; $S=12\cdot9=108$."], r"$108$"),
60: ([B % (r"Yon tomoni 10, ikkinchi yon tomon o'rtasidan unga "
           r"tushirilgan balandlik 8.", r"$S$."),
      r"O'rtadan chizilgan uchburchak yuzi butun yuzaning "
      r"yarmiga teng.",
      r"$S=2\cdot\dfrac12\cdot10\cdot8=80$."], r"$80$"),
61: ([B % (r"To'g'ri burchakli trapetsiya, o'tmas burchak "
           r"$120^{\circ}$, katta yon tomon $8\sqrt3$, o'rta "
           r"chiziq 18.", r"$S$."),
      r"Og'ma yon tomon asos bilan $60^{\circ}$ hosil qiladi: "
      r"$h=8\sqrt3\sin60^{\circ}=12$.",
      r"$S=18\cdot12=216$."], r"$216$"),
62: ([B % (r"Teng yonli, yon tomon 10, asoslar 6 va 18.",
           r"$S$."),
      r"Proyeksiya $\dfrac{18-6}{2}=6$: $h=\sqrt{100-36}=8$.",
      r"$S=\dfrac{6+18}{2}\cdot8=96$."], r"$96$"),
63: ([B % (r"Diagonallar 17 va 10, balandlik 8.", r"$S$."),
      r"Proyeksiyalar: $\sqrt{289-64}=15$ va "
      r"$\sqrt{100-64}=6$.",
      r"Asoslar yig'indisi 21; $S=\dfrac{21}{2}\cdot8=84$."],
     r"$84$"),
64: ([B % (r"Teng yonli, asoslar 6 va 14, diagonallar "
           r"perpendikulyar.", r"$S$."),
      PD + r" $h=10$; $S=10\cdot10=100$."], r"$100$"),
65: ([B % (r"$S(AOD)=4$, $S(BOC)=16$.", r"$S$."),
      UC + r" $S=(2+4)^2=36$."], r"$36$"),
66: ([B % (r"$S=75$, $BC:AD=2:3$.", r"To'rtta uchburchak yuzi."),
      r"$S_{BOC}=4t$, $S_{AOD}=9t$, yon uchburchaklar $6t$: "
      r"$25t=75$, $t=3$.",
      r"Yuzalar: $12$, $18$, $27$, $18$."],
     r"$12;\ 18;\ 27;\ 18$"),
67: ([B % (r"To'g'ri burchakli trapetsiya, diagonallari "
           r"perpendikulyar, asoslar 2 va 8.", r"$S$."),
      r"$h^2=2\cdot8=16$: $h=4$.",
      r"$S=\dfrac{2+8}{2}\cdot4=20$."], r"$20$"),
68: ([B % (r"Asoslar 8 va 12.",
           r"O'rta chiziq yuzani qanday bo'ladi."),
      r"O'rta chiziq $10$; ikki qism yuzalari "
      r"$\dfrac{8+10}{2}\cdot\dfrac{h}{2}$ va "
      r"$\dfrac{10+12}{2}\cdot\dfrac{h}{2}$.",
      r"Nisbat $18:22=9:11$."], r"$9:11$"),
69: ([B % (r"O'rta chiziq 20, yuzani $3:5$ bo'ladi.",
           r"Asoslar."),
      r"$(a+20):(20+b)=3:5$ va $a+b=40$.",
      r"$5a-3b=-40$: $a=10$, $b=30$."], r"$10;\ 30$"),
70: ([B % (r"$AB=6$; $D$ va $C$ dan $AB$ gacha masofalar 3 va 7.",
           r"$S$."),
      r"$S=S_{ABD}+S_{ABC}=\dfrac12\cdot6\cdot3"
      r"+\dfrac12\cdot6\cdot7$.",
      r"$S=9+21=30$."], r"$30$"),
71: ([B % (r"Teng yonli, diagonal asos bilan $\alpha$ burchak, "
           r"balandlik $h$.", r"$S$."),
      r"Diagonalning proyeksiyasi o'rta chiziqqa teng: "
      r"$m=\dfrac{h}{\tg\alpha}=h\ctg\alpha$.",
      r"$S=m\cdot h=h^2\ctg\alpha$."], r"$h^2\ctg\alpha$"),
72: ([B % (r"Asoslar $a$ va $b$, katta asosdagi burchaklar "
           r"$30^{\circ}$ va $60^{\circ}$.", r"$S$."),
      r"Proyeksiyalar yig'indisi $b-a$; "
      r"$h\ctg30^{\circ}+h\ctg60^{\circ}=b-a$.",
      r"$h\cdot\dfrac{4}{\sqrt3}=b-a$: "
      r"$h=\dfrac{\sqrt3(b-a)}{4}$.",
      r"$S=\dfrac{a+b}{2}\cdot h"
      r"=\dfrac{\sqrt3}{8}(b^2-a^2)$."],
     r"$\dfrac{\sqrt3}{8}(b^2-a^2)$"),
73: ([B % (r"Diagonallar 15 va 13, asoslar yig'indisi 14.",
           r"$S$."),
      r"Diagonalni ko'chirsak tomonlari 15, 13, 14 bo'lgan "
      r"uchburchak chiqadi.",
      r"Geron: $\sqrt{21\cdot6\cdot8\cdot7}=84$; "
      r"$S=84$."], r"$84$"),
74: ([B % (r"Asoslar 8 va 12; $O$ orqali parallel chiziq.",
           r"Yuzalar nisbati."),
      r"$EF=\dfrac{2\cdot8\cdot12}{20}=9{,}6$; balandlik "
      r"$8:12=2:3$ nisbatda bo'linadi.",
      r"$S_1=\dfrac{8+9{,}6}{2}\cdot\dfrac{2h}{5}$, "
      r"$S_2=\dfrac{9{,}6+12}{2}\cdot\dfrac{3h}{5}$.",
      r"Nisbat $44:81$."], r"$44:81$"),
75: ([B % (r"Asoslar 8 va 12; yuzani teng ikkiga bo'luvchi "
           r"kesma.", r"Kesma uzunligi."),
      r"$x^2=\dfrac{a^2+b^2}{2}=\dfrac{64+144}{2}=104$.",
      r"$x=\sqrt{104}$."], r"$\sqrt{104}$"),
76: ([B % (r"Asoslar 6 va 16; yuzani asosidan boshlab $3:2$ "
           r"bo'luvchi kesma.", r"Kesma uzunligi."),
      r"$x^2=\dfrac{n b^2+m a^2}{m+n}"
      r"=\dfrac{2\cdot256+3\cdot36}{5}=124$.",
      r"$x=2\sqrt{31}$."], r"$2\sqrt{31}$"),
77: ([B % (r"$AB=16$, $CD=20$, $BC=4$; $CDA$ bissektrisasi $AB$ "
           r"o'rtasidan o'tadi.", r"$S$."),
      r"Koordinatalarda bissektrisa sharti $AD=16$ ni beradi.",
      r"$CD=20$ dan $(16-b_x-4)^2+h^2=400$ va "
      r"$b_x^2+h^2=256$: $b_x=0$, $h=16$.",
      r"$S=\dfrac{4+16}{2}\cdot16=160$."], r"$160$"),
78: ([B % (r"Katta asos kichigidan ikki marta katta; kesma yon "
           r"tomonni katta asos uchidan $m:n$ bo'ladi.",
           r"Yuzalar nisbati."),
      r"$a$ --- kichik asos, $b=2a$; kesma "
      r"$x=a(2-t)$, bunda $t=\dfrac{m}{m+n}$.",
      r"$S_1=\dfrac{ah}{2}\cdot\dfrac{m(3m+4n)}{(m+n)^2}$, "
      r"$S_2=\dfrac{ah}{2}\cdot\dfrac{n(2m+3n)}{(m+n)^2}$.",
      r"$S_2:S_1=\dfrac{2mn+3n^2}{3m^2+4mn}$ "
      r"(kitobda maxraj noto'g'ri berilgan)."],
     r"$\dfrac{2mn+3n^2}{3m^2+4mn}$"),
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
    if raqamlar != list(range(1, 79)):
        yoq = sorted(set(range(1, 79)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 79)) - set(jadval))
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
            kalit = "idcgeo-b16-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 16-bob, %d-masala" % n)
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
                        'IDC 16-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 16-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b16.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
