# -*- coding: utf-8 -*-
"""IDC "Geometriya" 12-bobining 92 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_12-mavzu_asl.tex` dan o'qiladi
(152--166-betlar, 92/92 masala, 70 chizma). Javoblar kitobning
166-betidagi kalit bilan `idc_sifat.py --bob 12` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob12_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob12_kitob.py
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
       "IDC_geometriya_12-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-239.json"

SUBTOPIC = 169
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 12-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (1, 2, 3, 4, 7, 8):
    USUL[_n] = 12
for _n in (5, 6, 9, 10):
    USUL[_n] = 13
for _n in (11, 12, 13, 14, 15, 16, 17):
    USUL[_n] = 14
for _n in (18, 19, 20, 21, 22, 23, 24, 25):
    USUL[_n] = 15
for _n in (26, 27, 28, 29, 30, 31):
    USUL[_n] = 16
for _n in (35, 36):
    USUL[_n] = 17
for _n in (32, 33, 34, 47, 71, 74, 75, 83):
    USUL[_n] = 18
for _n in (37, 38, 52, 53, 54, 55):
    USUL[_n] = 19
for _n in (39, 82):
    USUL[_n] = 20
for _n in (40, 41, 78):
    USUL[_n] = 21
for _n in (42, 43, 72):
    USUL[_n] = 22
for _n in (44, 45, 46, 48, 49, 50, 51):
    USUL[_n] = 23
for _n in (56, 73):
    USUL[_n] = 24
for _n in (57, 58, 59, 60, 61, 66):
    USUL[_n] = 25
for _n in (62, 63):
    USUL[_n] = 26
for _n in (64, 65, 67, 68):
    USUL[_n] = 27
for _n in (69, 70):
    USUL[_n] = 28
for _n in (76, 77, 79):
    USUL[_n] = 29
for _n in (80, 81, 84):
    USUL[_n] = 30
for _n in (85, 91):
    USUL[_n] = 31
USUL[86] = 32
for _n in (87, 90):
    USUL[_n] = 33
USUL[88] = 34
USUL[89] = 35
USUL[92] = 36

BALL = {}
for _n in range(1, 93):
    if _n <= 10:
        BALL[_n] = 1
    elif _n <= 34:
        BALL[_n] = 2
    elif _n <= 56:
        BALL[_n] = 3
    elif _n <= 75:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {
    19: "Kitobda 96+50ildiz(3) berilgan -- bu 23-masalaning javobi. "
        "Bu yerda BD = 20 va DC = CB = 15, demak BCD uchburchak "
        "yuzi 50ildiz(5). To'g'ri javob: 96+50ildiz(5).",
    66: "O'rta nuqtalar to'rtburchagi yuzi qarama-qarshi ikki "
        "burchak uchburchagi yig'indisining IKKI BAROBARIGA teng: "
        "2*(20+10) = 60. Kitobda 30 berilgan; 57 va 59-masalalarda "
        "kitobning o'zi to'g'ri qo'llaydi.",
}

Y = r"To'rtburchak burchaklari yig'indisi $360^{\circ}$."
D = (r"Diagonallar orqali yuza: "
     r"$S=\dfrac12 d_1 d_2\sin\alpha$.")
V = (r"O'rta nuqtalar to'rtburchagi yuzi asosiy yuzaning yarmiga "
     r"teng.")

YECHIMLAR = {
1: ([B % (r"$\angle BAD=x+20^{\circ}$, $\angle ADC=80^{\circ}$, "
          r"$\angle DCB=100^{\circ}$, $\angle CBA=3x$.", r"$x$."),
     Y,
     r"$x+20+80+100+3x=360$: $4x=160$, $x=40^{\circ}$."],
    r"$40^{\circ}$"),
2: ([B % (r"$x+40^{\circ}$, $70^{\circ}$, $x+20^{\circ}$, "
          r"$3x+20^{\circ}$.", r"$x$."),
     Y,
     r"$5x+150=360$: $x=42^{\circ}$."], r"$42^{\circ}$"),
3: ([B % (r"$\angle FAB=120^{\circ}$, $\angle BCE=70^{\circ}$, "
          r"$\angle ABC=4x$, $\angle CDA=x+20^{\circ}$.", r"$x$."),
     r"Tashqi burchaklardan: $\angle DAB=60^{\circ}$, "
     r"$\angle BCD=110^{\circ}$.",
     r"$60+4x+110+x+20=360$: $x=34^{\circ}$."], r"$34^{\circ}$"),
4: ([B % (r"$\angle FAB=4x+20^{\circ}$, $\angle ABC=100^{\circ}$, "
          r"$\angle BCE=2x+10^{\circ}$, $\angle CDA=80^{\circ}$.",
          r"$x$."),
     r"$\angle DAB=160^{\circ}-4x$, "
     r"$\angle BCD=170^{\circ}-2x$.",
     r"$(160-4x)+100+(170-2x)+80=360$: $x=25^{\circ}$."],
    r"$25^{\circ}$"),
5: ([B % (r"$AG$, $BG$ --- bissektrisa, $\angle AGB=80^{\circ}$, "
          r"$\angle BCD=120^{\circ}$.", r"$\angle ADC$."),
     r"$\dfrac{\angle A+\angle B}{2}=180^{\circ}-80^{\circ}"
     r"=100^{\circ}$: $\angle A+\angle B=200^{\circ}$.",
     r"$x=360-200-120=40^{\circ}$."], r"$40^{\circ}$"),
6: ([B % (r"$\angle AGB=100^{\circ}$, $\angle BCD=2x+30^{\circ}$, "
          r"$\angle CDA=x+20^{\circ}$.", r"$x$."),
     r"$\angle A+\angle B=2(180-100)=160^{\circ}$.",
     r"$160+2x+30+x+20=360$: $x=50^{\circ}$."], r"$50^{\circ}$"),
7: ([B % (r"$\angle BAD=80^{\circ}$, $\angle BCD=60^{\circ}$, "
          r"$BC=CD=DA$.", r"$\angle CDA$."),
     r"$BCD$ teng yonli va uchidagi burchak $60^{\circ}$ --- "
     r"demak muntazam: $BD=BC=CD$, $\angle BDC=60^{\circ}$.",
     r"$DA=DB$: $\angle ADB=180-2\cdot80=20^{\circ}$.",
     r"$\angle CDA=20+60=80^{\circ}$."], r"$80^{\circ}$"),
8: ([B % (r"$\angle BCD=60^{\circ}$, $\angle CDA=100^{\circ}$, "
          r"$BC=CD=DA$.", r"$\angle BAD$."),
     r"$BCD$ muntazam: $\angle BDC=60^{\circ}$, $BD=DA$.",
     r"$\angle BDA=100-60=40^{\circ}$: "
     r"$\angle BAD=\dfrac{180-40}{2}=70^{\circ}$."],
    r"$70^{\circ}$"),
9: ([B % (r"$CE$, $BE$ --- bissektrisa, $AD\perp AB$, "
          r"$\angle ADC=60^{\circ}$.", r"$\angle CEB$."),
     r"$\angle B+\angle C=360-90-60=210^{\circ}$.",
     r"$\angle CEB=180-\dfrac{210}{2}=75^{\circ}$."],
    r"$75^{\circ}$"),
10: ([B % (r"$\angle CEB=80^{\circ}$, $\angle A=90^{\circ}$.",
           r"$\angle ADC$."),
      r"$\angle B+\angle C=2(180-80)=200^{\circ}$.",
      r"$x=360-90-200=70^{\circ}$."], r"$70^{\circ}$"),
11: ([B % (r"$AE=4$, $EB=7$, $ED=3$, $EC=6$, "
           r"$\angle BEC=60^{\circ}$.", r"$S(ABC)$."),
      r"$S(ABE)=\dfrac12\cdot4\cdot7\sin120^{\circ}$, "
      r"$S(BEC)=\dfrac12\cdot6\cdot7\sin60^{\circ}$.",
      r"$S=\dfrac{\sqrt3}{4}(28+42)=\dfrac{35\sqrt3}{2}$."],
    r"$\dfrac{35\sqrt3}{2}$"),
12: ([B % (r"$AE=4$, $EB=6$, $ED=3$, $EC=7$, "
           r"$\angle BEC=60^{\circ}$.", r"$S(ABCD)$."),
      D + r" $d_1=11$, $d_2=9$.",
      r"$S=\dfrac12\cdot11\cdot9\cdot\dfrac{\sqrt3}{2}"
      r"=\dfrac{99\sqrt3}{4}$."], r"$\dfrac{99\sqrt3}{4}$"),
13: ([B % (r"$AE=4$, $EB=6$, $ED=4$, $EC=8$, "
           r"$\angle BEC=45^{\circ}$.", r"$S(ABCD)$."),
      r"$d_1=12$, $d_2=10$.",
      r"$S=\dfrac12\cdot12\cdot10\cdot\dfrac{\sqrt2}{2}=30\sqrt2$."],
    r"$30\sqrt2$"),
14: ([B % (r"$AB=12$, $CD=10$, $AB\perp CD$.", r"$S(ACBD)$."),
      r"$S=\dfrac12\cdot12\cdot10$.",
      r"$S=60$."], r"$60$"),
15: ([B % (r"$AB=12$, $AB\perp CD$, $S(ACBD)=90$.", r"$CD$."),
      r"$\dfrac12\cdot12\cdot CD=90$.",
      r"$CD=15$."], r"$15$"),
16: ([B % (r"$AE=4$, $EB=8$, $ED=5$, $EC=6$, $BC=10$.",
           r"$S(ABCD)$."),
      r"$BE^2+EC^2=64+36=100=BC^2$ --- $E$ da to'g'ri burchak.",
      r"$d_1=10$, $d_2=13$: $S=\dfrac12\cdot10\cdot13=65$."],
    r"$65$"),
17: ([B % (r"$AE=4$, $EB=8$, $ED=6$, $EC=6$, $DC=6$.",
           r"$S(ABCD)$."),
      r"$DEC$ muntazam uchburchak: $\angle DEC=60^{\circ}$.",
      r"$d_1=10$, $d_2=14$: "
      r"$S=\dfrac12\cdot10\cdot14\cdot\dfrac{\sqrt3}{2}=35\sqrt3$."],
    r"$35\sqrt3$"),
18: ([B % (r"$AD=6$, $DC=13$, $CB=13$, $AB=8$, $AB\perp AD$.",
           r"$S(ABCD)$."),
      r"$BD=\sqrt{36+64}=10$; $S(ABD)=24$.",
      r"$BCD$: $13,13,10$ --- balandlik $12$, $S=60$.",
      r"$S=84$."], r"$84$"),
19: ([B % (r"$AD=12$, $DC=15$, $CB=15$, $AB=16$, $AB\perp AD$.",
           r"$S(ABCD)$."),
      r"$BD=\sqrt{144+256}=20$; $S(ABD)=96$.",
      r"$BCD$: $15,15,20$ --- balandlik $\sqrt{225-100}=5\sqrt5$, "
      r"$S=50\sqrt5$.",
      r"$S=96+50\sqrt5$."], r"$96+50\sqrt5$"),
20: ([B % (r"$AD=8$, $DC=4\sqrt2$, $AB=8$, "
           r"$\angle ADC=135^{\circ}$.", r"$S(ABCD)$."),
      r"$C(4;12)$ (koordinatalar bilan).",
      r"Shoelace: $S=64$."], r"$64$"),
21: ([B % (r"$AD=10$, $DC=6\sqrt2$, $AB=10$, "
           r"$\angle ADC=135^{\circ}$.", r"$S(ABCD)$."),
      r"$C(6;16)$.",
      r"$S=110$."], r"$110$"),
22: ([B % (r"$AD=6$, $DC=4$, $AB=8$, $AB\perp AD$, "
           r"$DC\perp CB$.", r"$S(ABCD)$."),
      r"$BD=10$; $\angle DCB=90^{\circ}$ da "
      r"$CB=\sqrt{100-16}=2\sqrt{21}$.",
      r"$S=24+\dfrac12\cdot4\cdot2\sqrt{21}=24+4\sqrt{21}$."],
    r"$24+4\sqrt{21}$"),
23: ([B % (r"$AD=12$, $DC=10$, $AB=16$, $AB\perp AD$, "
           r"$DC\perp CB$.", r"$S(ABCD)$."),
      r"$BD=20$; $CB=\sqrt{400-100}=10\sqrt3$.",
      r"$S=96+\dfrac12\cdot10\cdot10\sqrt3=96+50\sqrt3$."],
    r"$96+50\sqrt3$"),
24: ([B % (r"$AD=6$, $DC=10$, $\angle ADC=\angle DCB=60^{\circ}$, "
           r"$AD\perp AB$.", r"$S(ABCD)$."),
      r"$A(0;0)$, $D(0;6)$, $C(5\sqrt3;1)$, $B(4\sqrt3;0)$.",
      r"$S=17\sqrt3$."], r"$17\sqrt3$"),
25: ([B % (r"$AD=8$, $DC=12$, $\angle ADC=\angle DCB=60^{\circ}$.",
           r"$S(ABCD)$."),
      r"$C(6\sqrt3;2)$, $B(4\sqrt3;0)$.",
      r"$S=28\sqrt3$."], r"$28\sqrt3$"),
26: ([B % (r"To'g'ri to'rtburchak, $DE=2x+3$, $EC=3x-2$.", r"$x$."),
      r"Diagonallar teng va kesishishda teng ikkiga bo'linadi: "
      r"$DE=EC$.",
      r"$2x+3=3x-2$: $x=5$."], r"$5$"),
27: ([B % (r"$DE=3x+4$, $EC=4x-5$.", r"$x$."),
      r"$3x+4=4x-5$: $x=9$."], r"$9$"),
28: ([B % (r"$\angle EDC=35^{\circ}$.", r"$\angle CEB$."),
      r"$ED=EC$: $\angle ECD=35^{\circ}$, "
      r"$\angle DEC=110^{\circ}$.",
      r"$\angle CEB=180-110=70^{\circ}$."], r"$70^{\circ}$"),
29: ([B % (r"$\angle CEB=60^{\circ}$.", r"$\angle EDC$."),
      r"$\angle DEC=120^{\circ}$; $ED=EC$.",
      r"$\angle EDC=\dfrac{180-120}{2}=30^{\circ}$."],
    r"$30^{\circ}$"),
30: ([B % (r"$\angle CEB=45^{\circ}$, $EC=6$.", r"$S(ABCD)$."),
      r"Diagonallar $12$ ga teng.",
      r"$S=\dfrac12\cdot12\cdot12\cdot\dfrac{\sqrt2}{2}=36\sqrt2$."],
    r"$36\sqrt2$"),
31: ([B % (r"$\angle CEB=60^{\circ}$, $EC=8$.", r"$S(ABCD)$."),
      r"Diagonallar $16$.",
      r"$S=\dfrac12\cdot16\cdot16\cdot\dfrac{\sqrt3}{2}"
      r"=64\sqrt3$."], r"$64\sqrt3$"),
32: ([B % (r"$DC=4x-6$, $CB=3x$, $BA=2x+4$.", r"$P$."),
      r"$DC=BA$: $4x-6=2x+4$, $x=5$.",
      r"$DC=BA=14$, $CB=15$: $P=58$."], r"$58$"),
33: ([B % (r"$DC=x+4$, $CB=2x$, $BA=20-x$.", r"$P$."),
      r"$x+4=20-x$: $x=8$.",
      r"$12$ va $16$: $P=56$."], r"$56$"),
34: ([B % (r"$DC=x+4$, $CB=x+2$, $S=48$.", r"$x$."),
      r"$(x+4)(x+2)=48$: $x^2+6x-40=0$.",
      r"$x=4$."], r"$4$"),
35: ([B % (r"$ED=3$, $EC=5$, $EA=4$.", r"$EB$."),
      r"Britaniya bayrog'i teoremasi: "
      r"$EA^2+EC^2=EB^2+ED^2$.",
      r"$16+25=x^2+9$: $x=4\sqrt2$."], r"$4\sqrt2$"),
36: ([B % (r"$ED=5$, $EC=6$, $EA=6$.", r"$EB$."),
      r"$36+36=x^2+25$: $x=\sqrt{47}$."], r"$\sqrt{47}$"),
37: ([B % (r"$AE=17$, $EC=10$, $CD=15$.", r"$S(ABCD)$."),
      r"$AB=CD=15$: $BE=\sqrt{289-225}=8$.",
      r"$BC=8+10=18$: $S=15\cdot18=270$."], r"$270$"),
38: ([B % (r"$AE=25$, $EC=8$, $CD=15$.", r"$S(ABCD)$."),
      r"$BE=\sqrt{625-225}=20$, $BC=28$.",
      r"$S=15\cdot28=420$."], r"$420$"),
39: ([B % (r"$AE\perp BD$, $BE=8$, $ED=18$.", r"$S(ABCD)$."),
      r"$BD=26$; $AE=\sqrt{8\cdot18}=12$.",
      r"$S=2\cdot\dfrac12\cdot26\cdot12=312$."], r"$312$"),
40: ([B % (r"$AD=15$, $EB=8$, $\angle ADE=\angle EDC$.",
           r"$S(ABCD)$."),
      r"$\angle EDC=\angle DEA$ (almashinuvchi), demak "
      r"$AE=AD=15$.",
      r"$AB=15+8=23$: $S=15\cdot23=345$."], r"$345$"),
41: ([B % (r"$AD=16$, $EB=9$.", r"$S(ABCD)$."),
      r"$AE=AD=16$, $AB=25$.",
      r"$S=16\cdot25=400$."], r"$400$"),
42: ([B % (r"Kvadrat, $\angle AFD=60^{\circ}$.", r"$\angle FDC$."),
      r"$\angle DAF=45^{\circ}$ (diagonal), "
      r"$\angle ADF=180-60-45=75^{\circ}$.",
      r"$\angle FDC=90-75=15^{\circ}$."], r"$15^{\circ}$"),
43: ([B % (r"$\angle FDC=10^{\circ}$.", r"$\angle AFD$."),
      r"$\angle ADF=80^{\circ}$.",
      r"$\angle AFD=180-45-80=55^{\circ}$."], r"$55^{\circ}$"),
44: ([B % (r"Kvadrat, $AC=10\sqrt2$.", r"$P$."),
      r"$a=\dfrac{10\sqrt2}{\sqrt2}=10$.",
      r"$P=40$."], r"$40$"),
45: ([B % (r"$OC=4\sqrt2$.", r"$P$."),
      r"$AC=8\sqrt2$, $a=8$.",
      r"$P=32$."], r"$32$"),
46: ([B % (r"$AB=6$.", r"$S$."),
      r"$S=36$."], r"$36$"),
47: ([B % (r"$AB=2x+4$, $BC=3x-5$.", r"$S$."),
      r"$2x+4=3x-5$: $x=9$, $a=22$.",
      r"$S=484$."], r"$484$"),
48: ([B % (r"$BD=12$.", r"$S$."),
      r"$S=\dfrac{d^2}{2}=\dfrac{144}{2}=72$."], r"$72$"),
49: ([B % (r"$CO=4$, $AO=12$.", r"$DO$."),
      r"$AC=16$, markazgacha $8$, $MO=4$; $DM=8$.",
      r"$DO=\sqrt{64+16}=\sqrt{80}$."], r"$\sqrt{80}$"),
50: ([B % (r"$AO=4$, $OC=6$.", r"$DO$."),
      r"$AC=10$, $MO=1$, $DM=5$.",
      r"$DO=\sqrt{25+1}=\sqrt{26}$."], r"$\sqrt{26}$"),
51: ([B % (r"$S=128$.", r"$BD$."),
      r"$\dfrac{d^2}{2}=128$: $d^2=256$.",
      r"$BD=16$."], r"$16$"),
52: ([B % (r"$DE=4$, $CF=8$, $BF=3$.", r"$EF$."),
      r"Tomon $=3+8=11$; $E$ va $F$ balandliklari farqi "
      r"$|7-3|=4$.",
      r"$EF=\sqrt{121+16}=\sqrt{137}$."], r"$\sqrt{137}$"),
53: ([B % (r"$DE=9$, $AE=1$, $CF=3$.", r"$EF$."),
      r"Tomon $=10$; balandliklar farqi $7-1=6$.",
      r"$EF=\sqrt{100+36}=\sqrt{136}$."], r"$\sqrt{136}$"),
54: ([B % (r"$AE=BE$, $DE=8\sqrt5$.", r"$S$."),
      r"$DE^2=a^2+\dfrac{a^2}{4}=\dfrac{5a^2}{4}=320$.",
      r"$a^2=256$: $S=256$."], r"$256$"),
55: ([B % (r"$DE=10\sqrt5$.", r"$S$."),
      r"$\dfrac{5a^2}{4}=500$: $a^2=400$.",
      r"$S=400$."], r"$400$"),
56: ([B % (r"$EF=10$, $BC=12$.", r"$S(BEFC)$."),
      r"Diagonal $45^{\circ}$ hosil qiladi: $DF=EF=10$, "
      r"$FC=2$.",
      r"$S=\dfrac{10+12}{2}\cdot2=22$."], r"$22$"),
57: ([B % (r"$S(FGHI)=20$.", r"$S(ABCD)$."),
      V,
      r"$S=40$."], r"$40$"),
58: ([B % (r"$S(ABCD)=60$.", r"$S(FGHI)$."),
      V,
      r"$S=30$."], r"$30$"),
59: ([B % (r"$S(FBG)=10$, $S(HDI)=20$.", r"$S(ABCD)$."),
      r"Qarama-qarshi burchak uchburchaklari yig'indisi "
      r"$\dfrac{S}{4}$ ga teng.",
      r"$\dfrac{S}{4}=30$: $S=120$."], r"$120$"),
60: ([B % (r"$S(FBG)=15$, $S(HDI)=20$.", r"$S(ABCD)$."),
      r"$\dfrac{S}{4}=35$: $S=140$."], r"$140$"),
61: ([B % (r"$S(AIF)=12$, $S(GCH)=10$, $S(HDI)=15$.",
           r"$S(GBF)$."),
      r"$S(AIF)+S(GCH)=S(FBG)+S(HDI)=\dfrac{S}{4}=22$.",
      r"$S(GBF)=22-15=7$."], r"$7$"),
62: ([B % (r"$AD=6$, $DC=8$, $CB=BA=13$, $AD\perp DC$; "
           r"$K,L,H,I$ --- o'rta nuqtalar.", r"$S(AKLCHI)$."),
      r"$AC=10$; $S(ACD)=24$, $S(ABC)=60$: $S=84$.",
      r"$S(DKL)=\dfrac{24}{4}=6$, $S(BHI)=\dfrac{60}{4}=15$.",
      r"$S=84-6-15=63$."], r"$63$"),
63: ([B % (r"$AD=8$, $CD=15$, $BA=13$, $CB=10$, $AD\perp DC$.",
           r"$S(AKLCHI)$."),
      r"$AC=17$; $S(ACD)=60$, $S(ABC)=10\sqrt{42}$.",
      r"$S(DKL)=15$, $S(BHI)=\dfrac{10\sqrt{42}}{4}$.",
      r"$S=45+\dfrac{15\sqrt{42}}{2}$."],
    r"$45+\dfrac{15\sqrt{42}}{2}$"),
64: ([B % (r"$S(AEC)=6$, $S(CEB)=9$, $S(BED)=12$.", r"$S(AED)$."),
      r"$S(AEC)\cdot S(BED)=S(CEB)\cdot S(AED)$.",
      r"$6\cdot12=9x$: $x=8$."], r"$8$"),
65: ([B % (r"$S(AEC)=8$, $S(CEB)=9$, $S(BED)=x+4$, "
           r"$S(AED)=x+2$.", r"$x$."),
      r"$8(x+4)=9(x+2)$.",
      r"$x=14$."], r"$14$"),
66: ([B % (r"$S(FBG)=20$, $S(IHD)=10$.", r"$S(IFGH)$."),
      r"$S(FBG)+S(IHD)=\dfrac{S}{4}=30$: $S=120$.",
      r"$S(IFGH)=\dfrac{S}{2}=60$."], r"$60$"),
67: ([B % (r"$S(AED)=20$, $S(EDB)=40$, $AC=6$, $CE=5$, "
           r"$\angle ACE=30^{\circ}$.", r"$S(CEB)$."),
      r"$S(AEC)=\dfrac12\cdot6\cdot5\cdot\dfrac12=7{,}5$.",
      r"$7{,}5\cdot40=x\cdot20$: $x=15$."], r"$15$"),
68: ([B % (r"$S(AED)=10$, $S(EDB)=30$, $CE=6$, $CB=10$, "
           r"$\angle ECB=60^{\circ}$.", r"$S(CEA)$."),
      r"$S(CEB)=\dfrac12\cdot6\cdot10\cdot\dfrac{\sqrt3}{2}"
      r"=15\sqrt3$.",
      r"$x\cdot30=15\sqrt3\cdot10$: $x=5\sqrt3$."],
    r"$5\sqrt3$"),
69: ([B % (r"Teng ikki kvadrat, burchak $45^{\circ}$, $a=6$.",
           r"kesishma yuzi."),
      r"Kesishma --- muntazam sakkizburchak: "
      r"$S=2a^2(\sqrt2-1)$.",
      r"$S=72(\sqrt2-1)$."], r"$72\left(\sqrt2-1\right)$"),
70: ([B % (r"$a=8$.", r"kesishma yuzi."),
      r"$S=2\cdot64(\sqrt2-1)=128(\sqrt2-1)$."],
    r"$128\left(\sqrt2-1\right)$"),
71: ([B % (r"Kvadrat: $P=\dfrac{S}{3}$.", r"$P$."),
      r"$4a=\dfrac{a^2}{3}$: $a=12$.",
      r"$P=48$."], r"$48$"),
72: ([B % (r"Kvadrat tomoni $12$, $AE:EC=2:1$.", r"$BE$."),
      r"$AC=12\sqrt2$, $AE=8\sqrt2$; markazdan $ME=2\sqrt2$, "
      r"$BM=6\sqrt2$.",
      r"$BE=\sqrt{72+8}=4\sqrt5$."], r"$4\sqrt5$"),
73: ([B % (r"Kvadrat tomoni $18$, $BE=EC$, $CF=2FD$.",
           r"$S(ABEF)$."),
      r"Koordinatalar: $A(0;18)$, $B(18;18)$, $E(18;9)$, "
      r"$F(6;0)$.",
      r"Shoelace: $S=216$."], r"$216$"),
74: ([B % (r"Katetlari $6$ va $10$, umumiy to'g'ri burchakli "
           r"kvadrat.", r"$P$."),
      r"$a=\dfrac{6\cdot10}{16}=3{,}75$.",
      r"$P=15$."], r"$15$"),
75: ([B % (r"Eni $10\%$ kamayadi, bo'yi $20\%$ ortadi.",
           r"yuza o'zgarishi."),
      r"$0{,}9\cdot1{,}2=1{,}08$.",
      r"Yuza $8\%$ ga ortadi."], r"$8\%$ ga ortadi"),
76: ([B % (r"Tomonlari $20$ va $21$.",
           r"diagonallar burchagi sinusi."),
      r"$d=\sqrt{400+441}=29$; "
      r"$S=\dfrac12 d^2\sin\alpha=420$.",
      r"$\sin\alpha=\dfrac{840}{841}$."], r"$\dfrac{840}{841}$"),
77: ([B % (r"$A$ va $D$ bissektrisalari $BC$ da kesishadi.",
           r"diagonallar burchagi kosinusi."),
      r"Bissektrisalar $45^{\circ}$ da ketadi va $BC$ da "
      r"kesishishi tomonlar nisbatini $1:2$ qiladi.",
      r"$\cos\alpha=\dfrac{-0{,}25+1}{1{,}25}=\dfrac35$."],
    r"$\dfrac{3}{5}$"),
78: ([B % (r"$CAD$ bissektrisasi $CD$ ni $E$ da kesadi, "
           r"$ED:EC=4:5$, $AC=25$.", r"$P$."),
      r"$\dfrac{ED}{EC}=\dfrac{AD}{AC}$: $AD=20$.",
      r"$DC=\sqrt{625-400}=15$: $P=2(20+15)=70$."], r"$70$"),
79: ([B % (r"$P=42$, uchburchaklar perimetrlari farqi $3$.",
           r"diagonal."),
      r"$a+b=21$ va $a-b=3$: $a=12$, $b=9$.",
      r"$d=\sqrt{144+81}=15$."], r"$15$"),
80: ([B % (r"Muntazam uchburchak tomoni $18+12\sqrt3$.",
           r"ichki kvadrat diagonali."),
      r"$a_{\text{kv}}=\dfrac{a\sqrt3}{2+\sqrt3}=18$.",
      r"Diagonal $=18\sqrt2$."], r"$18\sqrt2$"),
81: ([B % (r"Kvadrat ichidagi nuqtadan tomonlargacha masofalar "
           r"yig'indisi $6\sqrt2$.", r"muntazam uchburchak yuzi."),
      r"Yig'indi $2a$ ga teng: $a=3\sqrt2$.",
      r"$S=\dfrac{18\sqrt3}{4}=\dfrac{9\sqrt3}{2}$."],
    r"$\dfrac{9\sqrt3}{2}$"),
82: ([B % (r"$AE:EF:FC=1:3:1$, $P=18\sqrt5$.", r"$S$."),
      r"$AE=k$, $AC=5k$; $BE^2=k\cdot4k$: $BE=2k$.",
      r"$AB=k\sqrt5$, $BC=2k\sqrt5$: $P=6k\sqrt5=18\sqrt5$, "
      r"$k=3$.",
      r"$S=10k^2=90$."], r"$90$"),
83: ([B % (r"Balandligi $4$, asosi $6$.", r"kvadrat tomoni."),
      r"$a=\dfrac{6\cdot4}{6+4}=2{,}4$."], r"$2{,}4$"),
84: ([B % (r"$30^{\circ}$, gipotenuza $6\sqrt3+7{,}5$, "
           r"tomonlar nisbati $5:3$.", r"$P$."),
      r"$\dfrac{5t}{c}+\dfrac{3t}{h}=1$, $h=\dfrac{c\sqrt3}{4}$: "
      r"$t(5+4\sqrt3)=c$.",
      r"$t=1{,}5$: tomonlar $7{,}5$ va $4{,}5$.",
      r"$P=24$."], r"$24$"),
85: ([B % (r"$AECF$ romb, $BC=16$, $AB=20$.", r"$AE$."),
      r"$AE=EC=m$: $(20-m)^2+256=m^2$.",
      r"$40m=656$: $m=16{,}4$."], r"$16{,}4$"),
86: ([B % (r"Katetlari $4$ va $6$, tomonlarga kvadratlar "
           r"yasalgan.", r"markazlar uchburchagi yuzi."),
      r"$C(0;0)$, $A(0;4)$, $B(6;0)$: markazlar "
      r"$(-2;2)$, $(3;-3)$, $(5;5)$.",
      r"$S=25$."], r"$25$"),
87: ([B % (r"$BE:EC=3:1$, $S(ECF)=12$.", r"$S(ABCD)$."),
      r"$F$ --- $AE$ va $DC$ davomlari kesishmasi: "
      r"$S(ECF)=\dfrac{bh}{24}$.",
      r"$bh=288$."], r"$288$"),
88: ([B % (r"$E$ --- $BC$ o'rtasi, $\angle EAD=\alpha$, $BA=a$.",
           r"$S(ABCD)$."),
      r"$\tg\alpha=\dfrac{a}{w/2}$: $w=2a\ctg\alpha$.",
      r"$S=a\cdot w=2a^2\ctg\alpha$."], r"$2a^2\ctg\alpha$"),
89: ([B % (r"Perimetrlar yig'indisi $32+16\sqrt2$.",
           r"yuzalar yig'indisi."),
      r"Tomonlar $\dfrac{1}{\sqrt2}$ marta kamayadi: "
      r"$4a(2+\sqrt2)=32+16\sqrt2$, $a=4$.",
      r"Yuzalar: $a^2\cdot\dfrac{1}{1-\frac12}=2a^2=32$."],
    r"$32$"),
90: ([B % (r"$BE:EC=2:1$, $S(OECD)=22$.", r"$S(ABCD)$."),
      r"$O\left(\dfrac{3b}{5};\dfrac{2h}{5}\right)$.",
      r"$S(OECD)=\dfrac{11bh}{30}=22$.",
      r"$bh=60$."], r"$60$"),
91: ([B % (r"$CD=40$, $AD=20$, $AECF$ romb.", r"$EF$."),
      r"$AE=m$: $(40-m)^2+400=m^2$, $m=25$.",
      r"$E(25;0)$, $F(15;20)$: $EF=\sqrt{100+400}=10\sqrt5$."],
    r"$10\sqrt5$"),
92: ([B % (r"$BC=CP$, $PQ=QC$, $BQ=a$, $QC=b$.", r"$AP$."),
      r"$BC=a+b=CP$; $PQC$ teng yonli: "
      r"$\cos\angle PCQ=\dfrac{a+b}{2b}$.",
      r"$\cos\angle PCQ=\dfrac{BC}{AC}$: $AC=2b$.",
      r"$AP=AC-CP=2b-(a+b)=b-a$."], r"$b-a$"),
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
            kalit = "idcgeo-b12-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 12-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 12-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 152 AND 166 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b12-%')",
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
                                + "_b12kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
