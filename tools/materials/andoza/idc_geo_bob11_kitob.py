# -*- coding: utf-8 -*-
"""IDC "Geometriya" 11-bobining 90 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_11-mavzu_asl.tex` dan o'qiladi
(137--151-betlar, 90/90 masala, 60 chizma). Javoblar kitobning
151-betidagi kalit bilan `idc_sifat.py --bob 11` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob11_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob11_kitob.py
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
       "IDC_geometriya_11-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-238.json"

SUBTOPIC = 167
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 11-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
           56, 57, 58):
    USUL[_n] = 2
for _n in (16, 17, 18, 19, 20, 21, 22, 23, 24, 25):
    USUL[_n] = 26
for _n in (26, 27, 28, 29, 75):
    USUL[_n] = 27
for _n in (30, 31, 32, 33):
    USUL[_n] = 28
for _n in (34, 35):
    USUL[_n] = 29
for _n in (36, 37, 38, 39, 40, 41):
    USUL[_n] = 30
for _n in (42, 43, 44, 45, 46):
    USUL[_n] = 31
for _n in (47, 48, 49, 50, 51, 71):
    USUL[_n] = 32
for _n in (52, 53, 54, 55):
    USUL[_n] = 33
for _n in (59, 60, 68, 69, 70, 82, 90):
    USUL[_n] = 34
for _n in (61, 62, 63, 83, 84, 88):
    USUL[_n] = 35
for _n in (64, 65):
    USUL[_n] = 36
for _n in (66, 67):
    USUL[_n] = 37
for _n in (72, 73, 74):
    USUL[_n] = 38
USUL[76] = 39
for _n in (77, 78, 79, 80, 86):
    USUL[_n] = 40
for _n in (81, 85):
    USUL[_n] = 41
USUL[87] = 42
USUL[89] = 43

BALL = {}
for _n in range(1, 91):
    if _n <= 15:
        BALL[_n] = 1
    elif _n <= 35:
        BALL[_n] = 2
    elif _n <= 58:
        BALL[_n] = 3
    elif _n <= 75:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

K = (r"$DE\parallel BC$ bo'lgani uchun "
     r"$\dfrac{S(ADE)}{S(ABC)}=\left(\dfrac{AD}{AB}\right)^2$.")
Q = (r"Qatlamlar yuzalari uchdan boshlab masofalar kvadratlari "
     r"ayirmasiga proporsional.")
I = (r"Ildizlar qoidasi: $\sqrt{S}=\sqrt{S_1}+\sqrt{S_2}$ "
     r"(mos o'xshash uchburchaklar).")

YECHIMLAR = {
1: ([B % (r"$DE\parallel BC$, $AD:BD=1:2$.",
          r"$\dfrac{S(ADE)}{S(ABC)}$."),
     K,
     r"$\dfrac{AD}{AB}=\dfrac13$: nisbat $\dfrac19$."],
    r"$\dfrac{1}{9}$"),
2: ([B % (r"$AD:BD=3:2$.", r"$\dfrac{S(ADE)}{S(ABC)}$."),
     K,
     r"$\left(\dfrac35\right)^2=\dfrac{9}{25}$."],
    r"$\dfrac{9}{25}$"),
3: ([B % (r"$AD:BD=2:3$.", r"$\dfrac{S(ADE)}{S(BDEC)}$."),
     r"$\dfrac{S(ADE)}{S(ABC)}=\left(\dfrac25\right)^2=\dfrac{4}{25}$.",
     r"$S(BDEC)=\dfrac{21}{25}S$: nisbat $\dfrac{4}{21}$."],
    r"$\dfrac{4}{21}$"),
4: ([B % (r"$AD:BD=3:4$.", r"$\dfrac{S(ADE)}{S(BDEC)}$."),
     r"$\dfrac{S(ADE)}{S}=\dfrac{9}{49}$, $S(BDEC)=\dfrac{40}{49}S$.",
     r"Nisbat $\dfrac{9}{40}$."], r"$\dfrac{9}{40}$"),
5: ([B % (r"$AD:BD=4:5$.", r"$\dfrac{S(BDEC)}{S(ABC)}$."),
     r"$\dfrac{S(ADE)}{S}=\dfrac{16}{81}$.",
     r"$\dfrac{S(BDEC)}{S}=1-\dfrac{16}{81}=\dfrac{65}{81}$."],
    r"$\dfrac{65}{81}$"),
6: ([B % (r"$AD:BD=1:3$, $S(ADE)=5$.", r"$S(ABC)$."),
     r"$\dfrac{S(ADE)}{S}=\left(\dfrac14\right)^2=\dfrac{1}{16}$.",
     r"$S=16\cdot5=80$."], r"$80$"),
7: ([B % (r"$AD:BD=2:3$, $S(ADE)=10$.", r"$S(ABC)$."),
     r"$\dfrac{S(ADE)}{S}=\dfrac{4}{25}$.",
     r"$S=\dfrac{25\cdot10}{4}=62{,}5$."], r"$62{,}5$"),
8: ([B % (r"$AD:BD=3:5$, $S(ADE)=18$.", r"$S(BDEC)$."),
     r"$\dfrac{S(ADE)}{S}=\dfrac{9}{64}$: $S=128$.",
     r"$S(BDEC)=128-18=110$."], r"$110$"),
9: ([B % (r"$AD:BD=2:1$, $S(BDEC)=20$.", r"$S(ABC)$."),
     r"$\dfrac{S(ADE)}{S}=\dfrac49$, $S(BDEC)=\dfrac59S$.",
     r"$S=\dfrac{9\cdot20}{5}=36$."], r"$36$"),
10: ([B % (r"$AD:BD=2:3$, $S(BDEC)=42$.", r"$S(ABC)$."),
      r"$S(BDEC)=\dfrac{21}{25}S=42$.",
      r"$S=50$."], r"$50$"),
11: ([B % (r"$AD:BD=2:3$, $S(BDEC)-S(ADE)=51$.", r"$S(ADE)$."),
      r"$\dfrac{21}{25}S-\dfrac{4}{25}S=\dfrac{17}{25}S=51$: $S=75$.",
      r"$S(ADE)=\dfrac{4}{25}\cdot75=12$."], r"$12$"),
12: ([B % (r"$AD:BD=3:1$, $S(ADE)-S(BDEC)=8$.", r"$S(ABC)$."),
      r"$\dfrac{9}{16}S-\dfrac{7}{16}S=\dfrac{S}{8}=8$.",
      r"$S=64$."], r"$64$"),
13: ([B % (r"$S(ADE):S(BDEC)=9:40$, $BC=14$.", r"$DE$."),
      r"$S(ADE):S(ABC)=9:49$, demak $\dfrac{DE}{BC}=\dfrac37$.",
      r"$DE=\dfrac{3\cdot14}{7}=6$."], r"$6$"),
14: ([B % (r"$S(ADE):S(BDEC)=1:8$, $BC=21$.", r"$DE$."),
      r"$S(ADE):S(ABC)=1:9$: $\dfrac{DE}{BC}=\dfrac13$.",
      r"$DE=7$."], r"$7$"),
15: ([B % (r"$S(ADE)=S(BDEC)$, $BC=12$.", r"$DE$."),
      r"$\dfrac{S(ADE)}{S}=\dfrac12$: "
      r"$\dfrac{DE}{BC}=\dfrac{1}{\sqrt2}$.",
      r"$DE=\dfrac{12}{\sqrt2}=6\sqrt2$."], r"$6\sqrt2$"),
16: ([B % (r"$AD=k$, $DH=2k$, $HB=3k$.",
           r"$S(ADE):S(HDEG):S(BHGC)$."),
      Q,
      r"Masofalar $1:3:6$, kvadratlari $1:9:36$.",
      r"$1:8:27$."], r"$1:8:27$"),
17: ([B % (r"$AD=k$, $DH=3k$, $HB=4k$.",
           r"$S(ADE):S(HDEG):S(BHGC)$."),
      r"Masofalar $1:4:8$, kvadratlari $1:16:64$.",
      r"$1:15:48$."], r"$1:15:48$"),
18: ([B % (r"$AD=2k$, $DH=3k$, $HB=3k$.",
           r"$S(ADE):S(HDEG):S(BHGC)$."),
      r"Masofalar $2:5:8$, kvadratlari $4:25:64$.",
      r"$4:21:39$."], r"$4:21:39$"),
19: ([B % (r"$AD=k$, $DH=2k$, $HB=3k$, $S(ABC)=72$.",
           r"$S(HDEG)$."),
      r"Kvadratlar $1:9:36$; $S(HDEG)=\dfrac{9-1}{36}S$.",
      r"$S(HDEG)=\dfrac{8}{36}\cdot72=16$."], r"$16$"),
20: ([B % (r"$AD=2k$, $DH=3k$, $HB=4k$, $S(ABC)=81$.",
           r"$S(HDEG)$."),
      r"Kvadratlar $4:25:81$; $S(HDEG)=\dfrac{25-4}{81}\cdot81$.",
      r"$S(HDEG)=21$."], r"$21$"),
21: ([B % (r"$AD=DH=HB$, $S(BHGC)=25$.", r"$S(ABC)$."),
      r"Kvadratlar $1:4:9$; $S(BHGC)=\dfrac{9-4}{9}S=\dfrac59S$.",
      r"$S=\dfrac{9\cdot25}{5}=45$."], r"$45$"),
22: ([B % (r"Yon tomon to'rt teng bo'lakka bo'lingan.",
           r"to'rt qatlam yuzalari nisbati."),
      r"Kvadratlar $1:4:9:16$.",
      r"Ayirmalar: $1:3:5:7$."], r"$1:3:5:7$"),
23: ([B % (r"Teng bo'laklar, $S(HDEG)=6$.", r"$S(KHGL)$."),
      r"Qatlamlar $1:3:5:7$ (birlik $u$): $3u=6$, $u=2$.",
      r"$S(KHGL)=5u=10$."], r"$10$"),
24: ([B % (r"$S(ADE)+S(KHGL)=12$.", r"$S(BKLC)$."),
      r"$u+5u=6u=12$: $u=2$.",
      r"$S(BKLC)=7u=14$."], r"$14$"),
25: ([B % (r"$S(ADE)+S(BKLC)=40$.", r"$S(KHGL)-S(HDEG)$."),
      r"$u+7u=8u=40$: $u=5$.",
      r"$5u-3u=2u=10$."], r"$10$"),
26: ([B % (r"$FD\parallel AB$, $DE\parallel BC$, $S(AED)=4$, "
           r"$S(DFC)=9$.", r"$S(ABC)$."),
      I,
      r"$S=(2+3)^2=25$."], r"$25$"),
27: ([B % (r"$S(AED)=1$, $S(DFC)=4$.", r"$S(ABC)$."),
      r"$S=(1+2)^2=9$."], r"$9$"),
28: ([B % (r"$S(AED)=25$, $S(DFC)=100$.", r"$S(DEBF)$."),
      r"$S(ABC)=(5+10)^2=225$.",
      r"$S(DEBF)=225-25-100=100$."], r"$100$"),
29: ([B % (r"$S(AED)=16$, $S(DFC)=x$, $S(DEBF)=x+15$.",
           r"$S(ABC)$."),
      r"$S=(4+\sqrt{x})^2$ va $S=16+x+(x+15)=2x+31$.",
      r"$8\sqrt{x}=x+15$: $\sqrt{x}=3$ yoki $5$.",
      r"$S=2x+31$: $x=9$ da $49$, $x=25$ da $81$."],
    r"$81$ va $49$"),
30: ([B % (r"$S(DFO)=1$, $S(OIE)=4$, $S(HOG)=9$.", r"$S(ABC)$."),
      r"$\sqrt{S}=\sqrt{S_1}+\sqrt{S_2}+\sqrt{S_3}$.",
      r"$\sqrt{S}=1+2+3=6$, $S=36$."], r"$36$"),
31: ([B % (r"$16$, $9$ va $49$.", r"$S(ABC)$."),
      r"$\sqrt{S}=4+3+7=14$.",
      r"$S=196$."], r"$196$"),
32: ([B % (r"$S(DFO):S(OIE)=1:4$, $S(HOG)=25$, $S(ABC)=121$.",
           r"$S(DFO)$."),
      r"$\sqrt{121}=11=\sqrt{S_1}+2\sqrt{S_1}+5$.",
      r"$3\sqrt{S_1}=6$: $S(DFO)=4$."], r"$4$"),
33: ([B % (r"$4$, $9$ va $16$.", r"$S(ABC)$."),
      r"$\sqrt{S}=2+3+4=9$.",
      r"$S=81$."], r"$81$"),
34: ([B % (r"$S(AEDG)=24$, $S(IDHB)=30$, $S(DFCJ)=40$.",
           r"$S(ABC)$."),
      r"Parallelogramm yuzalari $2xyS$ ko'rinishida: "
      r"$x^2S=\dfrac{40\cdot24}{2\cdot30}=16$, "
      r"$y^2S=\dfrac{24\cdot30}{2\cdot40}=9$, "
      r"$z^2S=\dfrac{30\cdot40}{2\cdot24}=25$.",
      r"$S=16+9+25+24+30+40=144$."], r"$144$"),
35: ([B % (r"$12$, $20$ va $30$.", r"$S(ABC)$."),
      r"$x^2S=9$, $y^2S=4$, $z^2S=25$.",
      r"$S=9+4+25+12+20+30=100$."], r"$100$"),
36: ([B % (r"Chevianlar tomonlarni $2:1$ nisbatda bo'ladi, "
           r"$S(EDF)=5$.", r"$S(ABC)$."),
      r"Rout formulasi: ichki uchburchak "
      r"$\dfrac{(\lambda-1)^2}{\lambda^2+\lambda+1}S$; "
      r"$\lambda=2$ da $\dfrac{S}{7}$.",
      r"$S=7\cdot5=35$."], r"$35$"),
37: ([B % (r"$S(ABC)=105$.", r"$S(EDF)$."),
      r"$S(EDF)=\dfrac{105}{7}=15$."], r"$15$"),
38: ([B % (r"Chevianda bo'laklar nisbati $1:2$, $S(EDF)=3$.",
           r"$S(ABC)$."),
      r"Chevian bo'laklari nisbati $1:(\lambda-1)$: $\lambda=3$.",
      r"$\dfrac{(3-1)^2}{9+3+1}=\dfrac{4}{13}$.",
      r"$S=3\cdot\dfrac{13}{4}=\dfrac{39}{4}$."],
    r"$\dfrac{39}{4}$"),
39: ([B % (r"Nisbat $2:1$, $S(EDF)=10$.", r"$S(ABC)$."),
      r"$\lambda-1=\dfrac12$: $\lambda=\dfrac32$.",
      r"$\dfrac{(0{,}5)^2}{2{,}25+1{,}5+1}=\dfrac{1}{19}$.",
      r"$S=190$."], r"$190$"),
40: ([B % (r"Nisbat $3:1$, $S(EDF)=9$.", r"$S(ABC)$."),
      r"$\lambda-1=\dfrac13$: $\lambda=\dfrac43$.",
      r"$\dfrac{(1/3)^2}{16/9+4/3+1}=\dfrac{1}{37}$.",
      r"$S=9\cdot37=333$."], r"$333$"),
41: ([B % (r"Nisbat $3:1$, $S(EDF)=6$.", r"$S(ABC)$."),
      r"$S=6\cdot37=222$."], r"$222$"),
42: ([B % (r"$ABC$ muntazam, $AD=6$, $BD=8$, "
           r"$\angle ADB=90^{\circ}$.", r"$S(ACBD)$."),
      r"$AB=\sqrt{36+64}=10$: $S(ABC)=\dfrac{100\sqrt3}{4}"
      r"=25\sqrt3$.",
      r"$S(ABD)=\dfrac12\cdot6\cdot8=24$.",
      r"$S(ACBD)=25\sqrt3-24$."], r"$25\sqrt3-24$"),
43: ([B % (r"$AD=\sqrt3$, $BD=3$.", r"$S(ACBD)$."),
      r"$AB=\sqrt{3+9}=2\sqrt3$: $S(ABC)=3\sqrt3$.",
      r"$S(ABD)=\dfrac12\cdot\sqrt3\cdot3=\dfrac{3\sqrt3}{2}$.",
      r"$S(ACBD)=3\sqrt3-\dfrac{3\sqrt3}{2}=\dfrac{3\sqrt3}{2}$."],
    r"$\dfrac{3\sqrt3}{2}$"),
44: ([B % (r"$ABD$ muntazam, $AC=20$, $S(ABD)=9\sqrt3$, "
           r"$\angle A=90^{\circ}$.", r"$S(ACBD)$."),
      r"$\dfrac{AB^2\sqrt3}{4}=9\sqrt3$: $AB=6$.",
      r"$S(ACB)=\dfrac12\cdot20\cdot6=60$.",
      r"$S(ACBD)=60-9\sqrt3$."], r"$60-9\sqrt3$"),
45: ([B % (r"$AC=18$, $S(ABD)=4\sqrt3$.", r"$S(ACBD)$."),
      r"$AB=4$; $S(ACB)=\dfrac12\cdot18\cdot4=36$.",
      r"$S(ACBD)=36-4\sqrt3$."], r"$36-4\sqrt3$"),
46: ([B % (r"$AC=4$, $S(ABD)=4{,}5\sqrt3$.", r"$S(ABC)$."),
      r"$AB^2=18$: $AB=3\sqrt2$.",
      r"$S(ABC)=\dfrac12\cdot4\cdot3\sqrt2=6\sqrt2$."],
    r"$6\sqrt2$"),
47: ([B % (r"Muntazam uchburchak, ichki nuqtadan masofalar "
           r"$3\sqrt3$, $\sqrt3$, $2\sqrt3$.", r"$S(ABC)$."),
      r"Masofalar yig'indisi balandlikka teng: "
      r"$h=6\sqrt3$.",
      r"$a=\dfrac{2h}{\sqrt3}=12$.",
      r"$S=\dfrac{144\sqrt3}{4}=36\sqrt3$."], r"$36\sqrt3$"),
48: ([B % (r"Masofalar $6$, $2$, $4$.", r"$S(ABC)$."),
      r"$h=12$, $a=\dfrac{24}{\sqrt3}=8\sqrt3$.",
      r"$S=\dfrac{192\sqrt3}{4}=48\sqrt3$."], r"$48\sqrt3$"),
49: ([B % (r"Tomonlarga parallel kesmalar $3$, $2$, $4$.",
           r"$S(ABC)$."),
      r"Uchta parallel kesma yig'indisi tomonga teng: "
      r"$a=3+2+4=9$.",
      r"$S=\dfrac{81\sqrt3}{4}$."], r"$\dfrac{81\sqrt3}{4}$"),
50: ([B % (r"Kesmalar $5$, $3$, $4$.", r"$S(ABC)$."),
      r"$a=12$.",
      r"$S=\dfrac{144\sqrt3}{4}=36\sqrt3$."], r"$36\sqrt3$"),
51: ([B % (r"$DE\parallel BC=6$, $DF\perp BC=2\sqrt3$, "
           r"$GD\parallel AC=8$.", r"$S(ABC)$."),
      r"Parallel kesma $\dfrac{2d}{\sqrt3}$ ga teng: "
      r"$r=3\sqrt3$, $p=4\sqrt3$; perpendikulyar $q=2\sqrt3$.",
      r"$h=3\sqrt3+4\sqrt3+2\sqrt3=9\sqrt3$: $a=18$.",
      r"$S=\dfrac{324\sqrt3}{4}=81\sqrt3$."], r"$81\sqrt3$"),
52: ([B % (r"$\angle B=60^{\circ}$, $AB=4$, $BC=8$, $BD$ mediana, "
           r"$BE$ bissektrisa.", r"$S(BED)$."),
      r"$S(ABC)=\dfrac12\cdot4\cdot8\sin60^{\circ}=8\sqrt3$; "
      r"$AC=4\sqrt3$.",
      r"$AD=2\sqrt3$, $AE=\dfrac{4\sqrt3}{3}$: "
      r"$DE=\dfrac{2\sqrt3}{3}$.",
      r"$S(BED)=8\sqrt3\cdot\dfrac{DE}{AC}"
      r"=\dfrac{4\sqrt3}{3}$."], r"$\dfrac{4\sqrt3}{3}$"),
53: ([B % (r"$\angle B=120^{\circ}$, $AB=2$, $BC=4$.", r"$S(BED)$."),
      r"$S(ABC)=\dfrac12\cdot2\cdot4\sin120^{\circ}=2\sqrt3$; "
      r"$AC=2\sqrt7$.",
      r"$AD=\sqrt7$, $AE=\dfrac{2\sqrt7}{3}$: "
      r"$DE=\dfrac{\sqrt7}{3}$.",
      r"$S(BED)=2\sqrt3\cdot\dfrac{1}{6}=\dfrac{\sqrt3}{3}$."],
    r"$\dfrac{\sqrt3}{3}$"),
54: ([B % (r"$\angle A=90^{\circ}$, $AC=6$, $AB=8$, $AE$ mediana, "
           r"$AD$ bissektrisa.", r"$S(AED)$."),
      r"$BC=10$, $S=24$; $CE=5$, $CD=\dfrac{10\cdot6}{14}"
      r"=\dfrac{30}{7}$.",
      r"$DE=5-\dfrac{30}{7}=\dfrac57$.",
      r"$S(AED)=24\cdot\dfrac{5/7}{10}=\dfrac{12}{7}$."],
    r"$\dfrac{12}{7}$"),
55: ([B % (r"$AC=10$, $AB=12$.", r"$S(AED)$."),
      r"$BC=2\sqrt{61}$, $S=60$; $CE=\sqrt{61}$, "
      r"$CD=\dfrac{10\sqrt{61}}{11}$.",
      r"$DE=\dfrac{\sqrt{61}}{11}$.",
      r"$S(AED)=60\cdot\dfrac{1}{22}=\dfrac{30}{11}$."],
    r"$\dfrac{30}{11}$"),
56: ([B % (r"Perimetrlar nisbati $2:3$, katta yuza $45$.",
           r"kichik yuza."),
      r"Yuzalar nisbati $4:9$.",
      r"$S=45\cdot\dfrac49=20$."], r"$20$"),
57: ([B % (r"Perimetrlar nisbati $2:3$, kichik yuza $40$.",
           r"katta yuza."),
      r"$S=40\cdot\dfrac94=90$."], r"$90$"),
58: ([B % (r"Tomonlar nisbati $3:4$, yuzalar ayirmasi $70$.",
           r"kichik yuza."),
      r"Yuzalar $9m$ va $16m$: $7m=70$, $m=10$.",
      r"Kichik yuza $=90$."], r"$90$"),
59: ([B % (r"Asosdan hisoblaganda $2:3$, yuzalar ayirmasi $14$.",
           r"$S$."),
      r"Kichik uchburchak koeffitsienti $\dfrac35$: "
      r"$\dfrac{9}{25}S$ va $\dfrac{16}{25}S$.",
      r"$\dfrac{7}{25}S=14$: $S=50$."], r"$50$"),
60: ([B % (r"Uchdan hisoblaganda $2:3$, to'rtburchak yuzi $63$.",
           r"$S$."),
      r"Kichik uchburchak $\dfrac{4}{25}S$, to'rtburchak "
      r"$\dfrac{21}{25}S$.",
      r"$\dfrac{21}{25}S=63$: $S=75$."], r"$75$"),
61: ([B % (r"$AD:AB=1:3$, $AE:AC=1:4$, $S(AED)=6$.", r"$S(ABC)$."),
      r"$\dfrac{S(AED)}{S}=\dfrac13\cdot\dfrac14=\dfrac{1}{12}$.",
      r"$S=72$."], r"$72$"),
62: ([B % (r"$AD:BD=2:3$, $AE:EC=3:2$, $S(AED)=12$.",
           r"$S(ABC)$."),
      r"$\dfrac{AD}{AB}=\dfrac25$, $\dfrac{AE}{AC}=\dfrac35$: "
      r"nisbat $\dfrac{6}{25}$.",
      r"$S=\dfrac{25\cdot12}{6}=50$."], r"$50$"),
63: ([B % (r"$AD:BD=1:3$, $BE:EC=1:2$, $CF:AF=1:2$, $S(AED)=18$.",
           r"$S(CEF)$."),
      r"$\dfrac{S(ADE)}{S}=\dfrac{AD}{AB}\cdot\dfrac{BE}{BC}"
      r"=\dfrac14\cdot\dfrac13=\dfrac{1}{12}$: $S=216$.",
      r"$\dfrac{S(CEF)}{S}=\dfrac{CE}{CB}\cdot\dfrac{CF}{CA}"
      r"=\dfrac23\cdot\dfrac13=\dfrac29$.",
      r"$S(CEF)=48$."], r"$48$"),
64: ([B % (r"$G$ dan gipotenuzagacha $8$, $AG=20$.", r"$S(ABC)$."),
      r"$AD=\dfrac32\cdot20=30$, $BC=2\cdot30=60$.",
      r"Balandlik $=3\cdot8=24$.",
      r"$S=\dfrac12\cdot60\cdot24=720$."], r"$720$"),
65: ([B % (r"$G$ dan gipotenuzagacha $4$, $GD=5$.", r"$S(ABC)$."),
      r"$AD=3\cdot5=15$, $BC=30$; balandlik $=12$.",
      r"$S=\dfrac12\cdot30\cdot12=180$."], r"$180$"),
66: ([B % (r"$AB=3AC$, $AE$ bissektrisa, $BD$ mediana, "
           r"$S(AFD)=20$.", r"$S(ABC)$."),
      r"$BE:EC=3:1$, $D$ --- $AC$ o'rtasi; "
      r"$F=\dfrac{\vec{B}+3\vec{C}}{7}$.",
      r"$S(AFD)=\dfrac{S}{14}$.",
      r"$S=280$."], r"$280$"),
67: ([B % (r"$3AB=2AC$, $S(FEC)=42$.", r"$S(ABC)$."),
      r"$BE:EC=2:3$; $F=\dfrac{3\vec{B}+2\vec{C}}{7}$, "
      r"$E=\dfrac{3\vec{B}+2\vec{C}}{5}$.",
      r"$S(FEC)=\dfrac{6S}{35}$.",
      r"$S=\dfrac{35\cdot42}{6}=245$."], r"$245$"),
68: ([B % (r"Kesmalar asosdan $4:3:2$, o'rtadagi to'rtburchak "
           r"yuzi $42$.", r"$S$."),
      r"Uchdan masofalar $2:5:9$, kvadratlari $4:25:81$.",
      r"$\dfrac{25-4}{81}S=42$: $S=162$."], r"$162$"),
69: ([B % (r"Asos $a$, kesma yuzani teng ikkiga bo'ladi.",
           r"kesma uzunligi."),
      r"$k^2=\dfrac12$: $k=\dfrac{1}{\sqrt2}$.",
      r"Kesma $=\dfrac{a}{\sqrt2}$."], r"$\dfrac{a}{\sqrt2}$"),
70: ([B % (r"Asos $15$, trapetsiya yuzi $S$ ning $75\%$ i.",
           r"kesma uzunligi."),
      r"Kichik uchburchak $\dfrac14S$: $k=\dfrac12$.",
      r"Kesma $=7{,}5$."], r"$7{,}5$"),
71: ([B % (r"Muntazam uchburchak, masofalar yig'indisi $6$.",
           r"$S$."),
      r"$h=6$: $a=\dfrac{12}{\sqrt3}=4\sqrt3$.",
      r"$S=\dfrac{48\sqrt3}{4}=12\sqrt3$."], r"$12\sqrt3$"),
72: ([B % (r"Medianalar $12$ va $15$, orasidagi burchak "
           r"$45^{\circ}$.", r"$S$."),
      r"$S=\dfrac43\cdot\dfrac12\cdot12\cdot15\sin45^{\circ}$.",
      r"$S=\dfrac43\cdot45\sqrt2=60\sqrt2$."], r"$60\sqrt2$"),
73: ([B % (r"Asos $26$, yon tomonlarga medianalar $30$ va $39$.",
           r"$S$."),
      r"$m^2=\dfrac{2a^2+2c^2-b^2}{4}$ tizimidan "
      r"$b^2=3904$, $c^2=3076$.",
      r"Geron formulasi bilan $S=720$."], r"$720$"),
74: ([B % (r"Medianalar $6$, $8$, $10$.", r"$S$."),
      r"Medianalardan tuzilgan uchburchak yuzi "
      r"$\dfrac34S$; $6,8,10$ --- to'g'ri burchakli, yuzi $24$.",
      r"$S=\dfrac43\cdot24=32$."], r"$32$"),
75: ([B % (r"$DF\parallel AB$, $DE\parallel AC$, $S(BED)=12$, "
           r"$S(CDF)=27$.", r"$S(ABC)$."),
      I,
      r"$S=(\sqrt{12}+\sqrt{27})^2=(2\sqrt3+3\sqrt3)^2=75$."],
    r"$75$"),
76: ([B % (r"$\angle A=90^{\circ}$, $AD=8$ (balandlik), "
           r"$AE=10$ (bissektrisa).", r"$S(ABC)$."),
      r"$\cos\angle DAE=\dfrac{8}{10}$ va "
      r"$\angle DAE=\dfrac{|B-C|}{2}$.",
      r"Bundan $\tg C=\dfrac17$: $c=\dfrac b7$, "
      r"$a=\dfrac{5b\sqrt2}{7}$.",
      r"$AD=\dfrac{bc}{a}=\dfrac{b}{5\sqrt2}=8$: $b=40\sqrt2$.",
      r"$S=\dfrac{b^2}{14}=\dfrac{1600}{7}$."],
    r"$\dfrac{1600}{7}$"),
77: ([B % (r"$FE\parallel DC$, $S(FEG)=3$.", r"$S(ABC)$."),
      r"$D$ va $E$ --- o'rta nuqtalar, $G$ --- og'irlik markazi, "
      r"$F$ --- $BD$ ning o'rtasi.",
      r"Koordinatalar: $S(FEG)=\dfrac{S}{24}$.",
      r"$S=72$."], r"$72$"),
78: ([B % (r"$S(FEG)=2$.", r"$S(ABE)$."),
      r"$S=24\cdot2=48$.",
      r"$E$ --- $BC$ o'rtasi: $S(ABE)=\dfrac{S}{2}=24$."],
    r"$24$"),
79: ([B % (r"$S(FEGA)=15$.", r"$S(ABC)$."),
      r"Koordinatalar: $S(FEGA)=\dfrac{S}{8}$.",
      r"$S=120$."], r"$120$"),
80: ([B % (r"$S(FEDA)=45$.", r"$S(ABC)$."),
      r"$S(FEDA)=\dfrac{3S}{8}$.",
      r"$S=120$."], r"$120$"),
81: ([B % (r"$l\parallel AC$ ($B$ dan), bissektrisa $l$ ni $D$ da, "
           r"$BC$ ni $K$ da kesadi; $AB=6$, $AC=10$, "
           r"$S(BKD)=36$.", r"$S(ABC)$."),
      r"$\angle BDA=\angle DAC=\angle BAD$: $BD=AB=6$.",
      r"$\triangle BKD\sim\triangle CKA$, $k=\dfrac{6}{10}$: "
      r"$S(CKA)=36\cdot\dfrac{25}{9}=100$.",
      r"$BK:KC=3:5$, demak $S(ABC)=100\cdot\dfrac85=160$."],
    r"$160$"),
82: ([B % (r"$G$ --- og'irlik markazi, $N$ --- $BM$ o'rtasi, "
           r"$S(ABC)=72$.", r"ikki parallel orasidagi soha."),
      r"$B$ dan masofalar $\dfrac12$ va $\dfrac23$.",
      r"$S=72\left(\dfrac49-\dfrac14\right)=72\cdot\dfrac{7}{36}"
      r"=14$."], r"$14$"),
83: ([B % (r"$AD:BD=1:2$, $BE:EC=2:3$, $AF:FC=1:2$, "
           r"$S(BDE)=36$.", r"$S(FEC)$."),
      r"$\dfrac{S(BDE)}{S}=\dfrac23\cdot\dfrac25=\dfrac{4}{15}$: "
      r"$S=135$.",
      r"$\dfrac{S(FEC)}{S}=\dfrac23\cdot\dfrac35=\dfrac{2}{5}$.",
      r"$S(FEC)=54$."], r"$54$"),
84: ([B % (r"$AD:BD=2$, $BE:EC=3:2$, $AF:FC=1:2$, $S(BDE)=90$.",
           r"$S(ADF)+S(FEC)$."),
      r"$\dfrac{S(BDE)}{S}=\dfrac13\cdot\dfrac35=\dfrac15$: "
      r"$S=450$.",
      r"$S(ADF)=\dfrac23\cdot\dfrac13S=100$, "
      r"$S(FEC)=\dfrac23\cdot\dfrac25S=120$.",
      r"Yig'indi $=220$."], r"$220$"),
85: ([B % (r"$AB=6$, $AC=10$, $S_{BKD}=36$.", r"$S_{ABC}$."),
      r"$BD=AB=6$; $\triangle BKD\sim\triangle CKA$ "
      r"($k=0{,}6$): $S(CKA)=100$.",
      r"$S(ABC)=100\cdot\dfrac85=160$."], r"$160$"),
86: ([B % (r"$AD$, $BE$ medianalar, $GF\parallel AB$, "
           r"$S(GEF)=4$.", r"$S(ABC)$."),
      r"Koordinatalar: $S(GEF)=\dfrac{S}{18}$.",
      r"$S=72$."], r"$72$"),
87: ([B % (r"$CD=2BC$, $EA=3CA$, $AB=BF$.",
           r"$\dfrac{S(DEF)}{S(ABC)}$."),
      r"$A(0;0)$, $B(1;0)$, $C(0;1)$: $D(-2;3)$, $E(0;-3)$, "
      r"$F(2;0)$.",
      r"$S(DEF)=9$, $S(ABC)=\dfrac12$.",
      r"Nisbat $=18$."], r"$18$"),
88: ([B % (r"$AD:DE:EB=1:2:1$, $AF:FK:KC=1:3:1$, $S(ABC)=60$.",
           r"$S(FDEK)$."),
      r"$S(AEK)=\dfrac34\cdot\dfrac45S=\dfrac35S=36$.",
      r"$S(ADF)=\dfrac14\cdot\dfrac15S=3$.",
      r"$S(FDEK)=36-3=33$."], r"$33$"),
89: ([B % (r"Tomonlar uch teng bo'lakka bo'lingan, $S(ABC)=S$.",
           r"to'rtburchak yuzi."),
      r"$A(0;0)$, $B(3;0)$, $C(0;3)$ da to'g'ri chiziqlar: "
      r"$x=1$, $x=2$, $x+3y=3$, $2x+3y=6$.",
      r"Hosil bo'lgan to'rtburchak yuzi $\dfrac12$, "
      r"$S(ABC)=4{,}5$.",
      r"Nisbat $\dfrac19$: yuza $=\dfrac{S}{9}$."],
    r"$\dfrac{S}{9}$"),
90: ([B % (r"$AD=6$ balandlik, $BD=4$, $DC=8$; $MN\parallel AD$ "
           r"yuzani teng ikkiga bo'ladi.", r"$MN$."),
      r"$S=\dfrac12\cdot12\cdot6=36$; $S(ADC)=24$.",
      r"$\triangle MNC\sim\triangle ADC$: "
      r"$24k^2=18$, $k=\dfrac{\sqrt3}{2}$.",
      r"$MN=6\cdot\dfrac{\sqrt3}{2}=3\sqrt3$."], r"$3\sqrt3$"),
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
            kalit = "idcgeo-b11-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 11-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 11-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 137 AND 151 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b11-%')",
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
                                + "_b11kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
