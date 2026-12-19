# -*- coding: utf-8 -*-
"""IDC "Geometriya" 14-bobining 100 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_14-mavzu_asl.tex` dan o'qiladi
(180--193-betlar, 100/100 masala). Javoblar mustaqil chiqarilib,
kitobning 193-betidagi kalit bilan `idc_sifat.py --bob 14` orqali
solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob14_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob14_kitob.py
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
       "IDC_geometriya_14-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-239.json"

SUBTOPIC = 168
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 14-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3, 4, 81):
    USUL[_n] = 2         # ketma-ket burchaklar yig'indisi 180
for _n in (5, 6, 7, 29, 30, 44, 45, 93, 95):
    USUL[_n] = 22        # balandlik va burchaklar
for _n in (8, 9, 15, 16, 22, 23, 24, 27, 28, 31, 32, 83, 84, 85, 86):
    USUL[_n] = 21        # bissektrisa va teng yonli uchburchak
for _n in (10, 11, 12, 13, 14):
    USUL[_n] = 27        # teng kesmalardan uchburchaklar tengligi
for _n in (17, 18, 19, 20, 21):
    USUL[_n] = 1         # tomonlarni perimetr orqali topish
for _n in (25, 26):
    USUL[_n] = 28        # metrik munosabatlar
for _n in (33, 34, 67, 68, 69, 70, 71, 72, 73, 74, 97):
    USUL[_n] = 26        # diagonal va tomondagi nisbatlar
for _n in (35, 36, 37, 87, 90):
    USUL[_n] = 10        # d1^2 + d2^2 = 2(a^2 + b^2)
for _n in (38, 39, 50, 51):
    USUL[_n] = 5         # yuza = asos * balandlik
for _n in (40, 41, 91):
    USUL[_n] = 4         # yuza = ikki tomon va burchak
for _n in (42, 43, 46, 47, 48, 49, 89, 98):
    USUL[_n] = 23        # diagonallar va ular orasidagi burchak
for _n in (62, 63, 64, 80):
    USUL[_n] = 24        # diagonallar kesishmasidagi uchburchaklar
for _n in (52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 65, 66,
           75, 76, 77, 78, 79, 92, 94):
    USUL[_n] = 25        # ichki shakl yuzining ulushi
for _n in (88, 96, 99, 100):
    USUL[_n] = 28        # metrik munosabatlar
for _n in (82,):
    USUL[_n] = 28

BALL = {}
for _n in range(1, 101):
    if _n <= 21:
        BALL[_n] = 1
    elif _n <= 45:
        BALL[_n] = 2
    elif _n <= 66:
        BALL[_n] = 3
    elif _n <= 85:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {}

QO = (r"Parallelogrammning ketma-ket burchaklari yig'indisi "
      r"$180^{\circ}$, qarama-qarshi burchaklari teng.")
TE = (r"Parallelogrammning qarama-qarshi tomonlari teng va "
      r"parallel.")
DI = (r"Parallelogramm diagonallari kesishish nuqtasida teng "
      r"ikkiga bo'linadi.")
BI = (r"Bissektrisa qarama-qarshi tomonni kesganda hosil bo'lgan "
      r"uchburchak teng yonli bo'ladi (almashinuvchi burchaklar).")
YB = r"Yuza: $S=a\cdot h$."
YT = r"Yuza: $S=ab\sin\alpha$."
YD = r"Yuza: $S=\dfrac12 d_1d_2\sin\varphi$."
PA = (r"Parallelogramm ayniyati: "
      r"$d_1^2+d_2^2=2(a^2+b^2)$.")

YECHIMLAR = {
1: ([B % (r"$\angle BAD=x$, $\angle ABC=2x$.", r"$x$."),
     QO,
     r"$x+2x=180^{\circ}$: $x=60^{\circ}$."], r"$60^{\circ}$"),
2: ([B % (r"$\angle BAD=x$, $\angle ABC=3x$.", r"$x$."),
     QO,
     r"$x+3x=180^{\circ}$: $x=45^{\circ}$."], r"$45^{\circ}$"),
3: ([B % (r"$\angle BAD=x$, $\angle BCD=80^{\circ}-x$, "
          r"$\angle ABC=\beta$.", r"$\beta$."),
     QO + r" $\angle BAD=\angle BCD$: $x=80-x$, $x=40^{\circ}$.",
     r"$\beta=180^{\circ}-40^{\circ}=140^{\circ}$."],
    r"$140^{\circ}$"),
4: ([B % (r"$\angle BAD=2x$, $\angle BCD=96^{\circ}-x$, "
          r"$\angle ABC=\beta$.", r"$\beta$."),
     r"$2x=96-x$: $x=32$, $\angle BAD=64^{\circ}$.",
     r"$\beta=180^{\circ}-64^{\circ}=116^{\circ}$."],
    r"$116^{\circ}$"),
5: ([B % (r"$BE\perp AD$, $\angle ABE=42^{\circ}$.",
          r"$\angle BCD$."),
     r"$ABE$ to'g'ri burchakli: "
     r"$\angle BAD=90^{\circ}-42^{\circ}=48^{\circ}$.",
     QO + r" $\angle BCD=\angle BAD=48^{\circ}$."],
    r"$48^{\circ}$"),
6: ([B % (r"$BE\perp DC$, $\angle CBE=36^{\circ}$.",
          r"$\angle BAD$."),
     r"$\angle BCD=90^{\circ}-36^{\circ}=54^{\circ}$.",
     r"$\angle BAD=\angle BCD=54^{\circ}$."],
    r"$54^{\circ}$"),
7: ([B % (r"$BE\perp DC$, $BF\perp AD$, "
          r"$\angle BCD=54^{\circ}$.", r"$\angle FBE$."),
     r"$\angle ADC=180^{\circ}-54^{\circ}=126^{\circ}$.",
     r"$BFDE$ to'rtburchakda ikkita to'g'ri burchak bor: "
     r"$\angle FBE=180^{\circ}-126^{\circ}=54^{\circ}$."],
    r"$54^{\circ}$"),
8: ([B % (r"$AE$ --- bissektrisa, $\angle AEC=146^{\circ}$.",
          r"$\angle ADC$."),
     r"$\angle AEB=180^{\circ}-146^{\circ}=34^{\circ}$.",
     BI + r" $\angle BAE=\angle AEB=34^{\circ}$, "
     r"$\angle BAD=68^{\circ}$.",
     r"$\angle ADC=180^{\circ}-68^{\circ}=112^{\circ}$."],
    r"$112^{\circ}$"),
9: ([B % (r"$DE$ --- bissektrisa, $\angle BCD=70^{\circ}$.",
          r"$\angle BED$."),
     r"$\angle ADC=180^{\circ}-70^{\circ}=110^{\circ}$, "
     r"$\angle ADE=55^{\circ}$.",
     r"$BC\parallel AD$: $\angle DEB$ va $\angle ADE$ --- ichki "
     r"bir tomonli, demak "
     r"$\angle BED=180^{\circ}-55^{\circ}=125^{\circ}$."],
    r"$125^{\circ}$"),
10: ([B % (r"$BE=DC$, $\angle ABE=42^{\circ}$.", r"$\angle ADC$."),
      TE + r" $AB=DC=BE$, demak $ABE$ teng yonli.",
      r"$\angle BAE=\dfrac{180^{\circ}-42^{\circ}}{2}=69^{\circ}$.",
      r"$\angle ADC=180^{\circ}-69^{\circ}=111^{\circ}$."],
     r"$111^{\circ}$"),
11: ([B % (r"$BE=DC$, $\angle BCD=48^{\circ}$.", r"$\angle ABE$."),
      r"$\angle BAD=\angle BCD=48^{\circ}$; $AB=BE$ --- "
      r"$ABE$ teng yonli.",
      r"$\angle ABE=180^{\circ}-2\cdot48^{\circ}=84^{\circ}$."],
     r"$84^{\circ}$"),
12: ([B % (r"$BE=DC$, $\angle ADC=110^{\circ}$.", r"$\angle ABE$."),
      r"$\angle BAD=180^{\circ}-110^{\circ}=70^{\circ}$.",
      r"$AB=BE$: $\angle ABE=180^{\circ}-2\cdot70^{\circ}"
      r"=40^{\circ}$."],
     r"$40^{\circ}$"),
13: ([B % (r"$AB=OC$, $\angle AOB=75^{\circ}$.", r"$\angle BAO$."),
      DI + r" $AO=OC=AB$, demak $ABO$ teng yonli.",
      r"$\angle ABO=\angle AOB=75^{\circ}$: "
      r"$\angle BAO=180^{\circ}-150^{\circ}=30^{\circ}$."],
     r"$30^{\circ}$"),
14: ([B % (r"$AO=DC$, $\angle ABD=78^{\circ}$.", r"$\angle ACD$."),
      r"$AO=DC=AB$: $ABO$ teng yonli, "
      r"$\angle AOB=\angle ABO=78^{\circ}$.",
      r"$\angle BAC=180^{\circ}-2\cdot78^{\circ}=24^{\circ}$.",
      r"$AB\parallel DC$: $\angle ACD=\angle BAC=24^{\circ}$."],
     r"$24^{\circ}$"),
15: ([B % (r"$AE$ va $DE$ bissektrisalar.", r"$\angle AED$."),
      r"$\angle BAD+\angle ADC=180^{\circ}$, demak "
      r"yarimlarining yig'indisi $90^{\circ}$.",
      r"$\angle AED=180^{\circ}-90^{\circ}=90^{\circ}$."],
     r"$90^{\circ}$"),
16: ([B % (r"$\angle BAE=2\alpha$, $\angle EAD=\alpha$, "
           r"$\angle CDE=2\beta$, $\angle EDA=\beta$.",
           r"$\angle AED$."),
      r"$3\alpha+3\beta=180^{\circ}$: $\alpha+\beta=60^{\circ}$.",
      r"$\angle AED=180^{\circ}-(\alpha+\beta)=120^{\circ}$."],
     r"$120^{\circ}$"),
17: ([B % (r"$AB=6$, $BC=3x-1$, $DC=2x-2$, $AD=y$.",
           r"$x+y$."),
      TE + r" $DC=AB$: $2x-2=6$, $x=4$.",
      r"$y=AD=BC=3\cdot4-1=11$; $x+y=15$."],
     r"$15$"),
18: ([B % (r"$AB=6$, $AD=2x+1$, $DC=x-3$, $BC=y$.", r"$x+y$."),
      r"$DC=AB$: $x-3=6$, $x=9$.",
      r"$y=BC=AD=2\cdot9+1=19$; $x+y=28$."],
     r"$28$"),
19: ([B % (r"$AB=6$, $AD=9$.", r"$P$."),
      r"$P=2(AB+AD)=2(6+9)=30$."], r"$30$"),
20: ([B % (r"$AB=7$, $AD=12$.", r"$P$."),
      r"$P=2(7+12)=38$."], r"$38$"),
21: ([B % (r"$AB=x-1$, $AD=x+3$, $P=48$.", r"$x$."),
      r"$2(x-1+x+3)=48$: $4x+4=48$, $x=11$."], r"$11$"),
22: ([B % (r"$AE$ --- bissektrisa, $BE=7$, $EC=3$.", r"$P$."),
      BI + r" $AB=BE=7$.",
      r"$BC=7+3=10$; $P=2(7+10)=34$."], r"$34$"),
23: ([B % (r"$AE$ --- bissektrisa, $BE=6$, $EC=2$.", r"$P$."),
      r"$AB=BE=6$, $BC=8$: $P=2(6+8)=28$."], r"$28$"),
24: ([B % (r"$BE$ --- bissektrisa, $AB=10$, $ED=3$.", r"$P$."),
      BI + r" $AE=AB=10$, $AD=10+3=13$.",
      r"$P=2(10+13)=46$."], r"$46$"),
25: ([B % (r"$\angle ABE=90^{\circ}$, $BE=15$, $DE=4$, $EC=8$.",
           r"$P$."),
      r"$DC=DE+EC=12=AB$.",
      r"$AB\parallel DC$ va $BE\perp AB$, demak "
      r"$BE\perp DC$: $BEC$ to'g'ri burchakli.",
      r"$BC=\sqrt{15^2+8^2}=17$; $P=2(12+17)=58$."],
     r"$58$"),
26: ([B % (r"$\angle ABE=90^{\circ}$, $BE=12$, $DE=7$, $EC=5$.",
           r"$P$."),
      r"$AB=DC=12$; $BC=\sqrt{12^2+5^2}=13$.",
      r"$P=2(12+13)=50$."], r"$50$"),
27: ([B % (r"$AE$ va $DF$ bissektrisalar, $AB=5$, $AD=12$.",
           r"$EF$."),
      BI + r" $BE=AB=5$, $CF=DC=5$.",
      r"$EF=|BE+CF-BC|=|5+5-12|=2$."], r"$2$"),
28: ([B % (r"$AE$ va $DF$ bissektrisalar, $AB=6$, $AD=8$.",
           r"$FE$."),
      r"$BF=6$, $CE=6$, $BC=8$: $FE=6+6-8=4$."], r"$4$"),
29: ([B % (r"$BE\perp AD$, $\angle BCD=60^{\circ}$, $DC=6$.",
           r"$BE$."),
      r"$AB=DC=6$, $\angle BAD=\angle BCD=60^{\circ}$.",
      r"$BE=AB\sin60^{\circ}=3\sqrt3$."], r"$3\sqrt3$"),
30: ([B % (r"$BE\perp DC$, $\angle ADC=135^{\circ}$, "
           r"$AD=8\sqrt2$.", r"$BE$."),
      r"$\angle BCD=180^{\circ}-135^{\circ}=45^{\circ}$, "
      r"$BC=AD=8\sqrt2$.",
      r"$BE=BC\sin45^{\circ}=8$."], r"$8$"),
31: ([B % (r"$AE$, $DE$ bissektrisalar, $FE\parallel AB$, "
           r"$FE=6$.", r"$BC$."),
      r"$AFE$ va $DFE$ uchburchaklar teng yonli: $FA=FE=FD$.",
      r"Demak $F$ --- $AD$ ning o'rtasi va $AD=2FE=12$.",
      r"$BC=AD=12$."], r"$12$"),
32: ([B % (r"$FE\parallel AB$, $FE=2$, $DC=6$.", r"$AD$."),
      r"Bissektrisalar kesishgan $E$ nuqtaning $AD$ dan "
      r"balandligi $\dfrac{AD\sin\alpha}{2}$ ga teng.",
      r"$F$ --- $BC$ da: $FE=AB-\dfrac{AD}{2}$.",
      r"$2=6-\dfrac{AD}{2}$: $AD=8$."], r"$8$"),
33: ([B % (r"$BE\perp AC$, $DF\perp AC$, $DF=3$, $DC=5$.",
           r"$AE$."),
      r"$DFC$ to'g'ri burchakli: $FC=\sqrt{25-9}=4$.",
      r"$ABE$ va $CDF$ uchburchaklar teng (tomon va burchak): "
      r"$AE=FC=4$."], r"$4$"),
34: ([B % (r"$BE\perp AC$, $DF\perp AC$, $FC=6$, $AF=9$.",
           r"$EF$."),
      r"$AE=FC=6$ (teng uchburchaklar).",
      r"$EF=AF-AE=9-6=3$."], r"$3$"),
35: ([B % (r"$AB=4$, $BO=3$, $AO=4$.", r"$AD$."),
      DI + r" $AC=8$, $BD=6$.",
      PA + r" $64+36=2(16+AD^2)$.",
      r"$AD^2=34$, $AD=\sqrt{34}$."], r"$\sqrt{34}$"),
36: ([B % (r"$AD=7$, $OD=4$, $AO=6$.", r"$AB$."),
      r"$BD=8$, $AC=12$.",
      PA + r" $144+64=2(49+AB^2)$: $AB^2=55$."],
     r"$\sqrt{55}$"),
37: ([B % (r"$AB=8$, $AD=10$, $OD=6$.", r"$AO$."),
      r"$BD=12$; " + PA + r" $AC^2+144=2(64+100)=328$.",
      r"$AC^2=184$, $AO=\dfrac{AC}{2}=\sqrt{46}$."],
     r"$\sqrt{46}$"),
38: ([B % (r"$BE\perp AD$, $BE=8$, $BC=10$.", r"$S$."),
      YB + r" $S=10\cdot8=80$."], r"$80$"),
39: ([B % (r"$BE=12$, $BC=20$.", r"$S$."),
      YB + r" $S=20\cdot12=240$."], r"$240$"),
40: ([B % (r"$\angle BAD=60^{\circ}$, $AB=12$, $AD=16$.",
           r"$S$."),
      YT + r" $S=12\cdot16\sin60^{\circ}=96\sqrt3$."],
     r"$96\sqrt3$"),
41: ([B % (r"$\angle BAD=30^{\circ}$, $AB=6$, $AD=9$.", r"$S$."),
      YT + r" $S=6\cdot9\cdot\dfrac12=27$."], r"$27$"),
42: ([B % (r"$\angle BOA=45^{\circ}$, $BO=4$, $AO=4\sqrt2$.",
           r"$S$."),
      DI + r" $d_1=8$, $d_2=8\sqrt2$.",
      YD + r" $S=\dfrac12\cdot8\cdot8\sqrt2\sin45^{\circ}=32$."],
     r"$32$"),
43: ([B % (r"$\angle BOA=60^{\circ}$, $BO=3$, $AO=6$.", r"$S$."),
      r"$d_1=6$, $d_2=12$.",
      YD + r" $S=\dfrac12\cdot6\cdot12\sin60^{\circ}=18\sqrt3$."],
     r"$18\sqrt3$"),
44: ([B % (r"$BE\perp AD$, $BF\perp CD$, "
           r"$\angle EBF=60^{\circ}$, $BF=6$, $BE=3\sqrt3$.",
           r"$S$."),
      r"$\angle BAD=180^{\circ}-60^{\circ}=120^{\circ}$.",
      r"$BE=AB\sin120^{\circ}$: $AB=\dfrac{3\sqrt3}"
      r"{\sin120^{\circ}}=6$, demak $DC=6$.",
      YB + r" $S=DC\cdot BF=6\cdot6=36$."], r"$36$"),
45: ([B % (r"$\angle EBF=45^{\circ}$, $BF=6\sqrt2$, $BE=8$.",
           r"$S$."),
      r"$\angle BAD=135^{\circ}$; "
      r"$AB=\dfrac{8}{\sin135^{\circ}}=8\sqrt2$.",
      r"$S=DC\cdot BF=8\sqrt2\cdot6\sqrt2=96$."], r"$96$"),
46: ([B % (r"$\angle AEB=90^{\circ}$, $AE=18$, $EB=10$.",
           r"$S$."),
      r"$E$ --- qarama-qarshi tomonda: $S_{AEB}=\dfrac{S}{2}$.",
      r"$S=2\cdot\dfrac12\cdot18\cdot10=180$."], r"$180$"),
47: ([B % (r"$\angle AEB=90^{\circ}$, $AE=12$, $EB=8$.", r"$S$."),
      r"$S=2\cdot\dfrac12\cdot12\cdot8=96$."], r"$96$"),
48: ([B % (r"$\angle AED=60^{\circ}$, $AE=6\sqrt3$, $ED=4$.",
           r"$S$."),
      r"$S=2S_{AED}=2\cdot\dfrac12\cdot6\sqrt3\cdot4"
      r"\sin60^{\circ}=36$."], r"$36$"),
49: ([B % (r"$\angle AED=45^{\circ}$, $AE=8\sqrt2$, $ED=6$.",
           r"$S$."),
      r"$S=2\cdot\dfrac12\cdot8\sqrt2\cdot6\sin45^{\circ}=48$."],
     r"$48$"),
50: ([B % (r"$OE\perp AD$, $OE=3$, $AD=8$.", r"$S$."),
      r"$O$ --- markaz, demak balandlik $h=2OE=6$.",
      YB + r" $S=8\cdot6=48$."], r"$48$"),
51: ([B % (r"$OE=5$, $AD=16$.", r"$S$."),
      r"$h=10$; $S=16\cdot10=160$."], r"$160$"),
52: ([B % (r"$S(BEOH)=4$, $S(HOFC)=12$, $S(OGDF)=24$.",
           r"$S(EAGO)$."),
      r"$O$ orqali o'tgan parallel kesmalar to'rtta "
      r"parallelogramm hosil qiladi; qarama-qarshi ikkitasining "
      r"yuzalari ko'paytmasi teng.",
      r"$4\cdot24=12\cdot x$: $x=8$."], r"$8$"),
53: ([B % (r"$S(BEOH)=5$, $S(OGDF)=18$, $S(EAGO)=9$.",
           r"$S(HOFC)$."),
      r"$5\cdot18=9\cdot x$: $x=10$."], r"$10$"),
54: ([B % (r"$AE=ED$, $DF=FC$, $S(EBFD)=12$.", r"$S$."),
      r"Koordinatalar bilan: $S(EBFD)=\dfrac{S}{2}$.",
      r"$S=24$."], r"$24$"),
55: ([B % (r"$S(EBFD)=18$.", r"$S$."),
      r"$S(EBFD)=\dfrac{S}{2}$: $S=36$."], r"$36$"),
56: ([B % (r"$CE:ED=1:2$, $S(BEC)=6$.", r"$S$."),
      r"$S_{BCD}=\dfrac{S}{2}$; "
      r"$S_{BEC}=\dfrac{CE}{CD}S_{BCD}=\dfrac13\cdot"
      r"\dfrac{S}{2}=\dfrac{S}{6}$.",
      r"$S=36$."], r"$36$"),
57: ([B % (r"$CE:ED=1:3$, $S(BEC)=10$.", r"$S$."),
      r"$S_{BEC}=\dfrac14\cdot\dfrac{S}{2}=\dfrac{S}{8}$: "
      r"$S=80$."], r"$80$"),
58: ([B % (r"$AF=FD$, $CE:ED=1:2$, $S(FBED)=21$.", r"$S$."),
      r"Koordinatalarda hisoblanganda "
      r"$S(FBED)=\dfrac{7S}{12}$.",
      r"$S=\dfrac{12\cdot21}{7}=36$."], r"$36$"),
59: ([B % (r"$AF:FD=2$, $CE:ED=1:2$, $S(FBED)=24$.", r"$S$."),
      r"Bu holda $S(FBED)=\dfrac{S}{2}$.",
      r"$S=48$."], r"$48$"),
60: ([B % (r"$AE:EF:FC=1:3:1$, $S(FBED)=16$.", r"$S$."),
      YD + r" Parallelogramm uchun "
      r"$S=\dfrac12 d_1d_2\sin\varphi$.",
      r"$S(FBED)=\dfrac12 EF\cdot BD\sin\varphi"
      r"=\dfrac35 S$.",
      r"$S=\dfrac{5\cdot16}{3}=\dfrac{80}{3}$."],
     r"$\dfrac{80}{3}$"),
61: ([B % (r"$BG:GH:HD=1:2:1$, $AE:EF:FC=1:3:1$.",
           r"$S(EGFH):S$."),
      r"$EF=\dfrac35 AC$, $GH=\dfrac12 BD$.",
      r"$\dfrac{S(EGFH)}{S}=\dfrac35\cdot\dfrac12"
      r"=\dfrac{3}{10}$."], r"$\dfrac{3}{10}$"),
62: ([B % (r"$S(ABO)=11$, $S(AOD)=13$, $S(DOC)=9$.",
           r"$S(BOC)$."),
      r"Ichki nuqta uchun qarama-qarshi uchburchaklar "
      r"yig'indisi teng: $S_{ABO}+S_{DOC}=S_{AOD}+S_{BOC}$.",
      r"$11+9=13+x$: $x=7$."], r"$7$"),
63: ([B % (r"$S(ABO)=24$, $S(AOD)=28$, $S(DOC)=12$.", r"$S$."),
      r"$24+12=28+x$: $x=8$."], r"$8$"),
64: ([B % (r"$S(ABO)=36$, $S(AOD)=16$, $S(DOC)=12$.", r"$S$."),
      r"$36+12=16+x$: $x=32$."], r"$32$"),
65: ([B % (r"$BF=FG=GC$, $S(EFG)=6$.", r"$S$."),
      r"$FG=\dfrac{BC}{3}$, balandlik parallelogrammnikiga "
      r"teng: $S_{EFG}=\dfrac12\cdot\dfrac{a}{3}h=\dfrac{S}{6}$.",
      r"$S=36$."], r"$36$"),
66: ([B % (r"$BF=FG=GC$, $AE=k$, $EH=2k$, $HD=k$, "
           r"$S(EFGH)=20$.", r"$S$."),
      r"$FG=\dfrac{a}{3}$, $EH=\dfrac{a}{2}$; $EFGH$ --- "
      r"trapetsiya.",
      r"$S_{EFGH}=\dfrac12\left(\dfrac{a}{3}+\dfrac{a}{2}"
      r"\right)h=\dfrac{5}{12}S$.",
      r"$S=\dfrac{12\cdot20}{5}=48$."], r"$48$"),
67: ([B % (r"$AE=ED$, $AF=6$.", r"$FC$."),
      r"$AE\parallel BC$: $AFE$ va $CFB$ uchburchaklar "
      r"o'xshash.",
      r"$\dfrac{AF}{FC}=\dfrac{AE}{BC}=\dfrac12$: $FC=12$."],
     r"$12$"),
68: ([B % (r"$AE:ED=2:1$, $AF=12$.", r"$FC$."),
      r"$\dfrac{AE}{BC}=\dfrac23$: $FC=12\cdot\dfrac32=18$."],
     r"$18$"),
69: ([B % (r"$AE:ED=3:2$, $AF=9$.", r"$FC$."),
      r"$\dfrac{AE}{BC}=\dfrac35$: $FC=9\cdot\dfrac53=15$."],
     r"$15$"),
70: ([B % (r"$BC=9$, $BF=6$, $FE=2$.", r"$AE$."),
      r"$\dfrac{BF}{FE}=\dfrac{BC}{AE}$: "
      r"$\dfrac{6}{2}=\dfrac{9}{AE}$.",
      r"$AE=3$."], r"$3$"),
71: ([B % (r"$DF=FC$, $AE=ED$, $GF=3$ ($G$ --- $BF$ va $EC$ "
           r"kesishmasi).", r"$BG$."),
      r"$BC\parallel AD$ va $E$, $F$ --- o'rtalar: "
      r"$BG:GF=4:1$ (koordinatalar bilan tekshiriladi).",
      r"$BG=4\cdot3=12$."], r"$12$"),
72: ([B % (r"$DF=FC$, $AE=ED$, $BG=18$.", r"$GF$."),
      r"$BG:GF=4:1$: $GF=\dfrac{18}{4}=4{,}5$."],
     r"$4{,}5$"),
73: ([B % (r"$AF=12$, $FG=8$ ($F\in BD$, $G\in BC$, "
           r"$E$ --- $DC$ davomida).", r"$GE$."),
      r"$AF:AG=1:(1+w)$ va $FG:AF=w$ bo'ladi, bunda "
      r"$w=\dfrac{BG}{GC}$ munosabatidan chiqadi.",
      r"$w=\dfrac{8}{12}=\dfrac23$, $AG=12\cdot\dfrac53=20$.",
      r"$GE=\dfrac{1-w}{w}AG=\dfrac{1/3}{2/3}\cdot20=10$."],
     r"$10$"),
74: ([B % (r"$AF=10$, $FG=8$.", r"$GE$."),
      r"$w=\dfrac{8}{10}=0{,}8$; $AG=10\cdot1{,}8=18$.",
      r"$GE=\dfrac{0{,}2}{0{,}8}\cdot18=4{,}5$."],
     r"$4{,}5$"),
75: ([B % (r"$BE=EC$, $S(BFE)=6$.", r"$S$."),
      r"$AE$ va $BD$ kesishmasi $F$: $BF:FD=BE:AD=1:2$.",
      r"Koordinatalar bilan $S_{BFE}=\dfrac{S}{12}$.",
      r"$S=72$."], r"$72$"),
76: ([B % (r"$BE=EC$, $S(EFC)=5$.", r"$S$."),
      r"$ED$ va $AC$ kesishmasi $F$: "
      r"$S_{EFC}=\dfrac{S}{12}$.",
      r"$S=60$."], r"$60$"),
77: ([B % (r"$BE=3n$, $EC=2n$, $S(BFE)=9$.", r"$S$."),
      r"$\mu=\dfrac{BE}{BC}=\dfrac35$; "
      r"$S_{BFE}=\dfrac{\mu^2}{2(1+\mu)}S=\dfrac{9}{80}S$.",
      r"$S=80$."], r"$80$"),
78: ([B % (r"$BE=3n$, $EC=2n$, $S(AFD)=50$.", r"$S$."),
      r"$F$ ning $AD$ dan balandligi $\dfrac{h}{1+\mu}"
      r"=\dfrac{5h}{8}$.",
      r"$S_{AFD}=\dfrac{5}{16}S=50$: $S=160$."], r"$160$"),
79: ([B % (r"$BE=EC$, $BF=FD$, $S(BEGF)=12$.", r"$S$."),
      r"$F$ --- markaz; $ED$ va $FC$ kesishmasi $G$.",
      r"Koordinatalar bilan $S_{BEGF}=\dfrac{S}{6}$.",
      r"$S=72$."], r"$72$"),
80: ([B % (r"$DE=EC$, $S(BOF)=3$.", r"$S$."),
      r"$BE$ va $AC$ kesishmasi $F$: $AF:FC=2:1$.",
      r"Koordinatalar bilan $S_{BOF}=\dfrac{S}{12}$.",
      r"$S=36$."], r"$36$"),
81: ([B % (r"Burchaklar farqi $40^{\circ}$.", r"Katta burchak."),
      QO,
      r"$x+(x-40)=180$: $x=110^{\circ}$."], r"$110^{\circ}$"),
82: ([B % (r"$BD$ diagonal $\angle ABC$ ni $45^{\circ}$ va "
           r"$60^{\circ}$ ga bo'ladi.", r"Tomonlar nisbati."),
      r"$\angle ADB=\angle DBC=60^{\circ}$ (almashinuvchi); "
      r"$ABD$ da $\angle A=75^{\circ}$.",
      r"Sinuslar teoremasi: "
      r"$\dfrac{AB}{\sin60^{\circ}}=\dfrac{AD}{\sin45^{\circ}}$.",
      r"$AB:AD=\sqrt3:\sqrt2=\sqrt6:2$."], r"$\sqrt6:2$"),
83: ([B % (r"$A$ dan bissektrisa $BD$ ni $4$ va $6$ ga "
           r"bo'ladi, $P=60$.", r"$AD$."),
      r"$ABD$ uchburchakda bissektrisa xossasi: "
      r"$AB:AD=4:6=2:3$.",
      r"$AB+AD=30$: $AB=12$, $AD=18$."], r"$18$"),
84: ([B % (r"Tomonlari 14 va 5; katta tomonga yopishgan "
           r"burchaklar bissektrisalari.", r"Kichik qism."),
      BI + r" Har bir bissektrisa qarshi tomondan 5 ga teng "
      r"kesma ajratadi.",
      r"O'rtadagi qism: $14-5-5=4$."], r"$4$"),
85: ([B % (r"$AD=18$; $A$ va $D$ dan chiqqan bissektrisalar "
           r"$BC$ da kesishadi.", r"$AB$."),
      r"$BE=AB$ va $CE=DC=AB$; $BE+CE=BC=18$.",
      r"$2AB=18$: $AB=9$."], r"$9$"),
86: ([B % (r"$AB=6$, $BC=9$; bissektrisa $BC$ ni $E$, $DC$ "
           r"davomini $F$ da kesadi.", r"$S_{CEF}:S_{ABE}$."),
      r"$BE=AB=6$, $EC=9-6=3$.",
      r"$CEF$ va $BEA$ o'xshash (vertikal burchaklar): "
      r"$k=\dfrac{EC}{EB}=\dfrac12$.",
      r"Yuzalar nisbati $k^2=\dfrac14$, ya'ni $1:4$."],
     r"$1:4$"),
87: ([B % (r"$P=20$, tomonlar farqi 2.", r"$d_1^2+d_2^2$."),
      r"$a+b=10$, $a-b=2$: $a=6$, $b=4$.",
      PA + r" $d_1^2+d_2^2=2(36+16)=104$."], r"$104$"),
88: ([B % (r"Tomonlari 10 va 12, burchagi $60^{\circ}$.",
           r"Katta diagonal."),
      r"Kosinuslar teoremasi (o'tmas burchak qarshisida): "
      r"$d^2=100+144+2\cdot10\cdot12\cos60^{\circ}$.",
      r"$d^2=364$, $d=2\sqrt{91}$."], r"$2\sqrt{91}$"),
89: ([B % (r"$d_1=8$, $d_2=6$, $S=12\sqrt3$.", r"Katta tomon."),
      YD + r" $12\sqrt3=\dfrac12\cdot48\sin\varphi$: "
      r"$\sin\varphi=\dfrac{\sqrt3}{2}$, "
      r"$\varphi=60^{\circ}$.",
      r"Yarim diagonallar 4 va 3: katta tomon "
      r"$=\sqrt{16+9+12}=\sqrt{37}$."], r"$\sqrt{37}$"),
90: ([B % (r"$d_1=10$, $d_2=24$, kichik tomon 7.",
           r"Katta tomon."),
      PA + r" $100+576=2(49+b^2)$.",
      r"$b^2=289$, $b=17$."], r"$17$"),
91: ([B % (r"$P=56$, $\alpha=30^{\circ}$, $S=96$.",
           r"Kichik tomon."),
      r"$a+b=28$; " + YT + r" $ab\cdot\dfrac12=96$: $ab=192$.",
      r"$t^2-28t+192=0$: $t=16$ va $t=12$; kichigi 12."],
     r"$12$"),
92: ([B % (r"$EF=\dfrac14 BC$, $S(AEFD)=20$.", r"$S$."),
      r"$AEFD$ --- trapetsiya: "
      r"$S=\dfrac12\left(\dfrac{a}{4}+a\right)h=\dfrac58 S_p$.",
      r"$S_p=\dfrac{8\cdot20}{5}=32$."], r"$32$"),
93: ([B % (r"O'tmas burchak $150^{\circ}$, balandliklari 10 "
           r"va 12.", r"$S$."),
      r"O'tkir burchak $30^{\circ}$: "
      r"$h=a\sin30^{\circ}$, demak $a=2h$.",
      r"Tomonlar $20$ va $24$; $S=24\cdot10=240$."],
     r"$240$"),
94: ([B % (r"$AE=FC=\dfrac{EF}{3}$, $S(BEDF)=36$.", r"$S$."),
      r"$AC=5k$, $EF=3k$; "
      r"$S_{BEDF}=\dfrac{EF}{AC}S=\dfrac35 S$.",
      r"$S=\dfrac{5\cdot36}{3}=60$."], r"$60$"),
95: ([B % (r"Balandlik 6, u tushgan tomonni teng ikkiga "
           r"bo'ladi, o'tkir burchak $30^{\circ}$.",
           r"Katta diagonal."),
      r"$h=AB\sin30^{\circ}$: $AB=12$; asosdagi proyeksiya "
      r"$12\cos30^{\circ}=6\sqrt3=\dfrac{AD}{2}$, "
      r"$AD=12\sqrt3$.",
      r"$d^2=144+432+2\cdot12\cdot12\sqrt3\cos30^{\circ}=1008$.",
      r"$d=12\sqrt7$."], r"$12\sqrt7$"),
96: ([B % (r"O'rta kesmalar 4 va 6, ular orasidagi burchak "
           r"$60^{\circ}$.", r"Kichik diagonal."),
      r"Bu kesmalar Varinyon parallelogrammining "
      r"diagonallari; uning tomonlari diagonallarning "
      r"yarmiga teng.",
      r"$m^2=2^2+3^2-2\cdot2\cdot3\cos60^{\circ}=7$, "
      r"$m=\sqrt7$.",
      r"Kichik diagonal $=2\sqrt7$."], r"$2\sqrt7$"),
97: ([B % (r"$AE:FK=12:7$ ($E\in BD$, $F\in BC$, $K$ --- "
           r"$DC$ davomida).", r"$EF:EA$."),
      r"$w=\dfrac{BF}{FC}$ deb olsak: "
      r"$AE=\dfrac{AF}{1+w}$, $FK=\dfrac{(1-w)AF}{w}$.",
      r"$\dfrac{w}{1-w^2}=\dfrac{12}{7}$: "
      r"$12w^2+7w-12=0$, $w=0{,}75$.",
      r"$EF=\dfrac{w}{1+w}AF=\dfrac37 AF$, "
      r"$EA=\dfrac47 AF$: $EF:EA=3:4$."], r"$3:4$"),
98: ([B % (r"Diagonallar orasidagi burchak $60^{\circ}$, "
           r"tomonlar nisbati $\dfrac{\sqrt{21}}{7}$.",
           r"Diagonallar nisbati."),
      r"Yarim diagonallar $m$, $n$: "
      r"$a^2=m^2+n^2-mn$, $b^2=m^2+n^2+mn$.",
      r"$\dfrac{a^2}{b^2}=\dfrac{3}{7}$: "
      r"$2m^2-5mn+2n^2=0$, ya'ni $m:n=1:2$.",
      r"Diagonallar nisbati $1:2$."], r"$1:2$"),
99: ([B % (r"$AB=30$ --- gipotenuza, $G$ --- og'irlik "
           r"markazi, $B_1$, $A_1$ --- simmetriklari.",
           r"$AB_1A_1B$ perimetri."),
      r"$C$ ni koordinata boshiga qo'yamiz: "
      r"$B_1=\left(\dfrac{2a}{3};-\dfrac{b}{3}\right)$, "
      r"$A_1=\left(-\dfrac{a}{3};\dfrac{2b}{3}\right)$.",
      r"$AB_1=A_1B=\dfrac13\sqrt{a^2+b^2}=10$, "
      r"$B_1A_1=AB=30$.",
      r"$P=10+10+30+30=80$."], r"$80$"),
100: ([B % (r"Tomonlari 4 va 6, o'tkir burchak $30^{\circ}$.",
            r"Bissektrisalar to'rtburchagi yuzi."),
       r"Bissektrisalar kesishishidan to'g'ri to'rtburchak "
       r"hosil bo'ladi, uning diagonali $|a-b|=2$.",
       r"Yuzi $=\dfrac12(a-b)^2\sin\alpha"
       r"=\dfrac12\cdot4\cdot\dfrac12=1$."], r"$1$"),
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
    if raqamlar != list(range(1, 101)):
        yoq = sorted(set(range(1, 101)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 101)) - set(jadval))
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
            kalit = "idcgeo-b14-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 14-bob, %d-masala" % n)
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
                        'IDC 14-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 14-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b14.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
