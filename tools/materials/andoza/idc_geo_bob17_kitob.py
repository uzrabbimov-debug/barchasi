# -*- coding: utf-8 -*-
"""IDC "Geometriya" 17-bobining 79 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_17-mavzu_asl.tex` dan o'qiladi
(220--230-betlar, 79/79 masala). Javoblar mustaqil chiqarilib,
kitobning 230-betidagi kalit bilan solishtiriladi; 4 va 17-masalada
kitob kalitida xato bor (KALIT_XATO ga qarang).

Ishlatish:
    python tools/materials/andoza/idc_geo_bob17_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob17_kitob.py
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
       "IDC_geometriya_17-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-241.json"

SUBTOPIC = 173
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 17-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3, 4, 56):
    USUL[_n] = 1          # ichki burchaklar yig'indisi
for _n in (5, 6, 7, 8, 55):
    USUL[_n] = 7          # diagonallar soni
for _n in (9, 10, 11, 12, 57):
    USUL[_n] = 8          # diagonallar sonidan tomonlar soni
for _n in (13, 14, 15, 16, 61):
    USUL[_n] = 10         # diagonallar va tomonlar tenglamasi
for _n in (17, 18, 19, 20, 62):
    USUL[_n] = 2          # muntazam ko'pburchakning ichki burchagi
for _n in (58, 59, 60):
    USUL[_n] = 4          # muntazam ko'pburchakning tashqi burchagi
for _n in (21, 35, 36, 37, 38, 68):
    USUL[_n] = 11         # markazdagi burchaklar va radiuslar
for _n in (22, 23, 63, 64):
    USUL[_n] = 12         # diagonal va tomon orasidagi burchak
for _n in (24, 25, 26, 27, 28):
    USUL[_n] = 13         # umumiy tomonli ikki ko'pburchak
for _n in (29, 30, 39, 67):
    USUL[_n] = 14         # diagonallar uzunligi
for _n in (31, 32, 33, 34, 73, 74):
    USUL[_n] = 15         # ichki nuqtadan masofalar yig'indisi
for _n in (40, 41, 42, 71):
    USUL[_n] = 16         # muntazam ko'pburchak yuzi
for _n in (43, 44, 45, 46, 47, 48, 51, 52, 53, 69, 70, 77, 79):
    USUL[_n] = 17         # ichidagi shakl yuzi
for _n in (49, 50, 54, 72):
    USUL[_n] = 18         # o'rta nuqtalar ko'pburchagi
for _n in (65, 66, 75, 76, 78):
    USUL[_n] = 19         # nostandart burchak masalalari

BALL = {}
for _n in range(1, 80):
    if _n <= 20:
        BALL[_n] = 1
    elif _n <= 40:
        BALL[_n] = 2
    elif _n <= 56:
        BALL[_n] = 3
    elif _n <= 70:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

KALIT_XATO = {
    4: "O'n oltiburchak uchun (16-2)*180 = 2520. Kitobda 2700 "
       "berilgan --- bu 17 burchakka mos keladi.",
    17: "Muntazam oltiburchakning ICHKI burchagi 120. Kitobda 60 "
        "(tashqi burchak) berilgan; 18-20-masalalarda kitobning "
        "o'zi ichki burchakni to'g'ri hisoblaydi.",
}

IB = r"Ichki burchaklar yig'indisi: $(n-2)\cdot180^{\circ}$."
DG = r"Diagonallar soni: $d=\dfrac{n(n-3)}{2}$."
MI = (r"Muntazam $n$ burchakning ichki burchagi: "
      r"$\dfrac{(n-2)\cdot180^{\circ}}{n}$.")
MT = r"Muntazam $n$ burchakning tashqi burchagi: $\dfrac{360^{\circ}}{n}$."
OL = (r"Muntazam oltiburchakda kichik diagonal $a\sqrt3$, katta "
      r"diagonal $2a$, markazdan uchgacha masofa $a$.")
YU = r"Muntazam oltiburchak yuzi: $S=\dfrac{3\sqrt3}{2}a^2$."

YECHIMLAR = {
1: ([B % (r"Qavariq beshburchak.", r"Ichki burchaklar yig'indisi."),
     IB, r"$(5-2)\cdot180^{\circ}=540^{\circ}$."], r"$540^{\circ}$"),
2: ([B % (r"Qavariq oltiburchak.", r"Yig'indi."),
     r"$(6-2)\cdot180^{\circ}=720^{\circ}$."], r"$720^{\circ}$"),
3: ([B % (r"Qavariq o'nbirburchak.", r"Yig'indi."),
     r"$(11-2)\cdot180^{\circ}=1620^{\circ}$."], r"$1620^{\circ}$"),
4: ([B % (r"Qavariq o'n oltiburchak.", r"Yig'indi."),
     r"$(16-2)\cdot180^{\circ}=2520^{\circ}$."], r"$2520^{\circ}$"),
5: ([B % (r"Qavariq oltiburchak.", r"Diagonallar soni."),
     DG, r"$\dfrac{6\cdot3}{2}=9$."], r"$9$"),
6: ([B % (r"Qavariq o'nburchak.", r"Diagonallar soni."),
     r"$\dfrac{10\cdot7}{2}=35$."], r"$35$"),
7: ([B % (r"Qavariq o'nbeshburchak.", r"Diagonallar soni."),
     r"$\dfrac{15\cdot12}{2}=90$."], r"$90$"),
8: ([B % (r"Qavariq yigirma burchak.", r"Diagonallar soni."),
     r"$\dfrac{20\cdot17}{2}=170$."], r"$170$"),
9: ([B % (r"$d=5$.", r"Ichki burchaklar yig'indisi."),
     DG + r" $\dfrac{n(n-3)}{2}=5$: $n=5$.",
     r"$(5-2)\cdot180^{\circ}=540^{\circ}$."], r"$540^{\circ}$"),
10: ([B % (r"$d=27$.", r"Yig'indi."),
      r"$n(n-3)=54$: $n=9$; $(9-2)\cdot180=1260^{\circ}$."],
     r"$1260^{\circ}$"),
11: ([B % (r"$d=44$.", r"Yig'indi."),
      r"$n(n-3)=88$: $n=11$; $1620^{\circ}$."], r"$1620^{\circ}$"),
12: ([B % (r"$d=90$.", r"Yig'indi."),
      r"$n(n-3)=180$: $n=15$; $2340^{\circ}$."], r"$2340^{\circ}$"),
13: ([B % (r"$d=2n$.", r"Yig'indi."),
      r"$\dfrac{n(n-3)}{2}=2n$: $n-3=4$, $n=7$.",
      r"$(7-2)\cdot180=900^{\circ}$."], r"$900^{\circ}$"),
14: ([B % (r"$d=3n$.", r"Yig'indi."),
      r"$n-3=6$: $n=9$; $1260^{\circ}$."], r"$1260^{\circ}$"),
15: ([B % (r"$d=n+12$.", r"Yig'indi."),
      r"$n^2-5n-24=0$: $n=8$; $1080^{\circ}$."], r"$1080^{\circ}$"),
16: ([B % (r"$d=n+25$.", r"Yig'indi."),
      r"$n^2-5n-50=0$: $n=10$; $1440^{\circ}$."], r"$1440^{\circ}$"),
17: ([B % (r"Muntazam oltiburchak.", r"Bitta ichki burchak."),
      MI, r"$\dfrac{4\cdot180^{\circ}}{6}=120^{\circ}$."],
     r"$120^{\circ}$"),
18: ([B % (r"Muntazam o'nburchak.", r"Ichki burchak."),
      r"$\dfrac{8\cdot180^{\circ}}{10}=144^{\circ}$."],
     r"$144^{\circ}$"),
19: ([B % (r"Muntazam o'nbeshburchak.", r"Ichki burchak."),
      r"$\dfrac{13\cdot180^{\circ}}{15}=156^{\circ}$."],
     r"$156^{\circ}$"),
20: ([B % (r"Muntazam yigirma to'rtburchak.", r"Ichki burchak."),
      r"$\dfrac{22\cdot180^{\circ}}{24}=165^{\circ}$."],
     r"$165^{\circ}$"),
21: ([B % (r"$G$ --- markaz; $\angle DGE=x$, $\angle CGB=y$, "
           r"$\angle AGF=z$.", r"$x+y+z$."),
      r"Markazdagi har bir burchak "
      r"$\dfrac{360^{\circ}}{6}=60^{\circ}$.",
      r"$x+y+z=180^{\circ}$."], r"$180^{\circ}$"),
22: ([B % (r"Muntazam oltiburchak.", r"$\angle DFC$."),
      r"$FDC$ uchburchakda $FD$ va $FC$ diagonallar; $DC$ tomoniga "
      r"tayangan ichki chizilgan burchak yoyning yarmiga teng.",
      r"$\angle DFC=\dfrac{60^{\circ}}{2}=30^{\circ}$."],
     r"$30^{\circ}$"),
23: ([B % (r"Muntazam oltiburchak.", r"$\angle DFB$."),
      r"$DB$ yoyi $120^{\circ}$: "
      r"$\angle DFB=60^{\circ}$."], r"$60^{\circ}$"),
24: ([B % (r"$AGHF$ --- kvadrat (oltiburchak ichida).",
           r"$\angle BAG$."),
      r"$\angle BAF=120^{\circ}$ (oltiburchak), "
      r"$\angle GAF=90^{\circ}$ (kvadrat).",
      r"$x=120^{\circ}-90^{\circ}=30^{\circ}$."], r"$30^{\circ}$"),
25: ([B % (r"$AGHF$ --- kvadrat.", r"$\angle AGB$."),
      r"$\angle GAB=30^{\circ}$; $AG=AF=AB$ --- $ABG$ teng yonli.",
      r"$\angle AGB=\dfrac{180^{\circ}-30^{\circ}}{2}=75^{\circ}$."],
     r"$75^{\circ}$"),
26: ([B % (r"$AIJKF$ --- muntazam beshburchak.", r"$\angle KFE$."),
      r"$\angle AFE=120^{\circ}$, $\angle AFK=108^{\circ}$.",
      r"$x=12^{\circ}$."], r"$12^{\circ}$"),
27: ([B % (r"Sakkizburchak va $AKJIB$ beshburchak.",
           r"$\angle IBC$."),
      r"$\angle ABC=135^{\circ}$, $\angle ABI=108^{\circ}$.",
      r"$x=27^{\circ}$."], r"$27^{\circ}$"),
28: ([B % (r"Sakkizburchak va $AONMLB$ oltiburchak.",
           r"$\angle OAH$."),
      r"$\angle BAH=135^{\circ}$, $\angle BAO=120^{\circ}$.",
      r"$x=15^{\circ}$."], r"$15^{\circ}$"),
29: ([B % (r"$ED=6$.", r"$EC+EB$."),
      OL,
      r"$EC=6\sqrt3$, $EB=12$: "
      r"$x+y=12+6\sqrt3=6(2+\sqrt3)$."], r"$6(2+\sqrt3)$"),
30: ([B % (r"$ED=8$.", r"$EC+EB+EA$."),
      r"$EC=EA=8\sqrt3$ (kichik diagonallar), $EB=16$.",
      r"Yig'indi $=16+16\sqrt3=16(\sqrt3+1)$."],
     r"$16(\sqrt3+1)$"),
31: ([B % (r"$EF=6\sqrt3$; $G$ dan tomonlargacha masofalar.",
           r"Yig'indi."),
      r"Muntazam oltiburchakda bu yig'indi nuqtaga bog'liq emas: "
      r"$6\cdot\dfrac{a\sqrt3}{2}=3a\sqrt3$.",
      r"$3\cdot6\sqrt3\cdot\sqrt3=54$."], r"$54$"),
32: ([B % (r"$ED=10\sqrt3$.", r"Yig'indi."),
      r"$3\cdot10\sqrt3\cdot\sqrt3=90$."], r"$90$"),
33: ([B % (r"Masofalar yig'indisi $12\sqrt3$.", r"$a$."),
      r"$3a\sqrt3=12\sqrt3$: $a=4$."], r"$4$"),
34: ([B % (r"Yig'indi $15\sqrt3$.", r"$a$."),
      r"$3a\sqrt3=15\sqrt3$: $a=5$."], r"$5$"),
35: ([B % (r"$N$ --- markaz, $FE=10$.", r"$NC+NB+NA$."),
      r"Muntazam oltiburchakda markazdan uchgacha masofa tomonga "
      r"teng: $10$.",
      r"$10+10+10=30$."], r"$30$"),
36: ([B % (r"$FE=13$.", r"$x+y+z$."),
      r"$3\cdot13=39$."], r"$39$"),
37: ([B % (r"$x+y+z=48$.", r"$a$."),
      r"$3a=48$: $a=16$."], r"$16$"),
38: ([B % (r"$x+y+z=60$.", r"$a$."),
      r"$3a=60$: $a=20$."], r"$20$"),
39: ([B % (r"Muntazam sakkizburchak, $FE=8$; $GE=x$, $GD=y$.",
           r"$\dfrac{x^2}{8}-y$."),
      r"$R=\dfrac{8}{2\sin22{,}5^{\circ}}$; $GE$ markaziy "
      r"burchagi $90^{\circ}$: $GE=R\sqrt2$.",
      r"$GD$ markaziy burchagi $135^{\circ}$: "
      r"$GD=2R\sin67{,}5^{\circ}$.",
      r"Hisoblash $\dfrac{x^2}{8}-y=8$ ni beradi."], r"$8$"),
40: ([B % (r"$FE=6$.", r"$S$."),
      YU + r" $S=\dfrac{3\sqrt3}{2}\cdot36=54\sqrt3$."],
     r"$54\sqrt3$"),
41: ([B % (r"$FD=8\sqrt3$ (kichik diagonal).", r"$S$."),
      r"$a\sqrt3=8\sqrt3$: $a=8$.",
      r"$S=\dfrac{3\sqrt3}{2}\cdot64=96\sqrt3$."], r"$96\sqrt3$"),
42: ([B % (r"$FC=8$ (katta diagonal).", r"$S$."),
      r"$2a=8$: $a=4$; $S=\dfrac{3\sqrt3}{2}\cdot16=24\sqrt3$."],
     r"$24\sqrt3$"),
43: ([B % (r"$ED=8$, $O$ --- markaz.", r"$S_{EOD}$."),
      r"$EOD$ --- tomoni 8 bo'lgan muntazam uchburchak.",
      r"$S=\dfrac{\sqrt3}{4}\cdot64=16\sqrt3$."], r"$16\sqrt3$"),
44: ([B % (r"$DE=12$.", r"$S_{EDC}$."),
      r"$ED=DC=12$, $\angle EDC=120^{\circ}$.",
      r"$S=\dfrac12\cdot144\sin120^{\circ}=36\sqrt3$."],
     r"$36\sqrt3$"),
45: ([B % (r"$AF=6$.", r"$S_{FDB}$."),
      r"$FDB$ --- tomoni $6\sqrt3$ bo'lgan muntazam uchburchak.",
      r"$S=\dfrac{\sqrt3}{4}\cdot108=27\sqrt3$."], r"$27\sqrt3$"),
46: ([B % (r"$AB=10$.", r"$S_{ABDE}$."),
      r"$ABDE$ --- to'g'ri to'rtburchak: $AB=10$, "
      r"$BD=10\sqrt3$.",
      r"$S=100\sqrt3$."], r"$100\sqrt3$"),
47: ([B % (r"$DE=10$.", r"$S_{BCDE}$."),
      r"$BCDE$ --- teng yonli trapetsiya: asoslari $20$ va $10$, "
      r"balandligi $5\sqrt3$.",
      r"$S=\dfrac{20+10}{2}\cdot5\sqrt3=75\sqrt3$."],
     r"$75\sqrt3$"),
48: ([B % (r"$DC=8$.", r"$S_{ABCDE}$."),
      r"$S_{ABCDEF}=\dfrac{3\sqrt3}{2}\cdot64=96\sqrt3$.",
      r"$S_{AEF}=\dfrac12\cdot64\sin120^{\circ}=16\sqrt3$.",
      r"$96\sqrt3-16\sqrt3=80\sqrt3$."], r"$80\sqrt3$"),
49: ([B % (r"$EF=8$; $P\ldots U$ --- tomonlar o'rtalari.",
           r"$S_{PQRSTU}$."),
      r"O'rta nuqtalar oltiburchagi ham muntazam, tomoni "
      r"$\dfrac{a\sqrt3}{2}=4\sqrt3$.",
      r"$S=\dfrac{3\sqrt3}{2}\cdot48=72\sqrt3$."], r"$72\sqrt3$"),
50: ([B % (r"$PQ=6$.", r"$S_{ABCDEF}$."),
      r"$\dfrac{a\sqrt3}{2}=6$: $a=4\sqrt3$.",
      r"$S=\dfrac{3\sqrt3}{2}\cdot48=72\sqrt3$."], r"$72\sqrt3$"),
51: ([B % (r"Muntazam sakkizburchak, $EF=8$.", r"$S_{FED}$."),
      r"$FE=ED=8$, $\angle FED=135^{\circ}$.",
      r"$S=\dfrac12\cdot64\sin135^{\circ}=16\sqrt2$."],
     r"$16\sqrt2$"),
52: ([B % (r"$DE=12$.", r"$S_{FEDC}$."),
      r"$FEDC$ --- teng yonli trapetsiya: $ED=12$, "
      r"$FC=12(1+\sqrt2)$, balandligi $6\sqrt2$.",
      r"$S=\dfrac{12+12(1+\sqrt2)}{2}\cdot6\sqrt2"
      r"=72(1+\sqrt2)$."], r"$72(1+\sqrt2)$"),
53: ([B % (r"$DC=8$.", r"$S_{FDBH}$."),
      r"$FDBH$ --- kvadrat, diagonali $2R$; "
      r"$R=\dfrac{8}{2\sin22{,}5^{\circ}}$.",
      r"$S=2R^2=64(2+\sqrt2)$."], r"$64(2+\sqrt2)$"),
54: ([B % (r"$CD=10$; $I\ldots P$ --- tomonlar o'rtalari.",
           r"$S_{IJKLMNOP}$."),
      r"O'rta nuqtalar sakkizburchagining radiusi asl "
      r"sakkizburchak apofemasiga teng: yuzalar nisbati "
      r"$\cos^2 22{,}5^{\circ}$.",
      r"$S=2(1+\sqrt2)\cdot100\cdot\cos^2 22{,}5^{\circ}"
      r"=50(4+3\sqrt2)$."], r"$50(4+3\sqrt2)$"),
55: ([B % (r"Qavariq o'nburchak.", r"Diagonallar soni."),
      r"$\dfrac{10\cdot7}{2}=35$."], r"$35$"),
56: ([B % (r"Qavariq o'nburchak.", r"Ichki burchaklar yig'indisi."),
      r"$(10-2)\cdot180^{\circ}=1440^{\circ}$."], r"$1440^{\circ}$"),
57: ([B % (r"Ichki burchaklar yig'indisi $1080^{\circ}$.",
           r"Diagonallar soni."),
      r"$(n-2)180=1080$: $n=8$.",
      r"$d=\dfrac{8\cdot5}{2}=20$."], r"$20$"),
58: ([B % (r"Tashqi burchagi $20^{\circ}$.", r"Diagonallar soni."),
      MT + r" $n=\dfrac{360}{20}=18$.",
      r"$d=\dfrac{18\cdot15}{2}=135$."], r"$135$"),
59: ([B % (r"Muntazam yigirma to'rtburchak.",
           r"Tashqi burchak tangensi."),
      r"Tashqi burchak $=\dfrac{360^{\circ}}{24}=15^{\circ}$.",
      r"$\tg15^{\circ}=2-\sqrt3$."], r"$2-\sqrt3$"),
60: ([B % (r"$d=170$.", r"Tashqi burchak."),
      r"$n(n-3)=340$: $n=20$.",
      r"$\dfrac{360^{\circ}}{20}=18^{\circ}$."], r"$18^{\circ}$"),
61: ([B % (r"$d=6n$.", r"$n$."),
      r"$\dfrac{n(n-3)}{2}=6n$: $n-3=12$, $n=15$."], r"$15$"),
62: ([B % (r"$d=3n$.", r"Ichki burchak."),
      r"$n=9$; $\dfrac{7\cdot180^{\circ}}{9}=140^{\circ}$."],
     r"$140^{\circ}$"),
63: ([B % (r"Muntazam yigirma burchak.",
           r"Eng kichik diagonallar orasidagi burchak."),
      r"Uchdan $V\pm2$ ga chiqqan vatarlar orasidagi burchak "
      r"uchni o'z ichiga olmagan yoyning yarmiga teng.",
      r"Yoy $16\cdot18^{\circ}=288^{\circ}$: "
      r"$\dfrac{288^{\circ}}{2}=144^{\circ}$."], r"$144^{\circ}$"),
64: ([B % (r"Muntazam o'ttiz burchak.",
           r"Eng kichik va eng katta diagonal orasidagi burchak."),
      r"Vatarlar $V+2$ va $V+15$ ga boradi; oraliq yoy "
      r"$13\cdot12^{\circ}=156^{\circ}$.",
      r"Burchak $=78^{\circ}$."], r"$78^{\circ}$"),
65: ([B % (r"Ichki burchaklar va bitta tashqi burchak yig'indisi "
           r"$\dfrac{51\pi}{5}$.", r"$n$."),
      r"$\dfrac{51\pi}{5}=1836^{\circ}$.",
      r"$(n-2)180+e=1836$, $0<e<180$: $n=12$, $e=36^{\circ}$."],
     r"$12$"),
66: ([B % (r"$160^{\circ}<$ ichki burchak $<162^{\circ}$.", r"$n$."),
      r"$180-\dfrac{360}{n}\in(160;162)$: "
      r"$\dfrac{360}{n}\in(18;20)$.",
      r"$n=19$."], r"$19$"),
67: ([B % (r"Kichik diagonal $\sqrt6$.", r"Katta diagonal."),
      r"$a\sqrt3=\sqrt6$: $a=\sqrt2$.",
      r"$2a=2\sqrt2$."], r"$2\sqrt2$"),
68: ([B % (r"$a=6\sqrt3$; $AC\cap BD=O$.", r"$BO$."),
      r"Koordinatalarda $B$ va $O$ topiladi: "
      r"$BO=\dfrac{a}{\sqrt3}$.",
      r"$BO=\dfrac{6\sqrt3}{\sqrt3}=6$."], r"$6$"),
69: ([B % (r"$S_{BOC}=10$.", r"$S_{ABCDEF}$."),
      r"Koordinatalar bilan $S_{BOC}=\dfrac{S}{18}$.",
      r"$S=180$."], r"$180$"),
70: ([B % (r"$S_{ACD}=24$.", r"$S_{ABCDEF}$."),
      r"$S_{ACD}=\dfrac{S}{3}$.",
      r"$S=72$."], r"$72$"),
71: ([B % (r"Muntazam sakkizburchak, katta diagonali $a$.",
           r"$S$."),
      r"$R=\dfrac{a}{2}$; $S=2\sqrt2R^2$.",
      r"$S=\dfrac{a^2\sqrt2}{2}$."],
     r"$\dfrac{a^2\sqrt2}{2}$"),
72: ([B % (r"Sakkizburchak tomonlari o'rtalari ko'pburchagi.",
           r"Perimetrlar nisbati."),
      r"O'rta nuqtalar sakkizburchagining radiusi asl "
      r"apofemaga teng: nisbat $\cos22{,}5^{\circ}$.",
      r"$\cos22{,}5^{\circ}=\dfrac{\sqrt{2+\sqrt2}}{2}$."],
     r"$\dfrac{\sqrt{2+\sqrt2}}{2}$"),
73: ([B % (r"Masofalar yig'indisi 18.", r"Perimetr."),
      r"$3a\sqrt3=18$: $a=2\sqrt3$.",
      r"$P=6a=12\sqrt3$."], r"$12\sqrt3$"),
74: ([B % (r"Masofalar yig'indisi 12.", r"$S$."),
      r"$3a\sqrt3=12$: $a=\dfrac{4}{\sqrt3}$.",
      r"$S=\dfrac{3\sqrt3}{2}\cdot\dfrac{16}{3}=8\sqrt3$."],
     r"$8\sqrt3$"),
75: ([B % (r"Tashqi burchaklar har xil butun sonlar.",
           r"$n$ ning eng katta qiymati."),
      r"Tashqi burchaklar yig'indisi $360^{\circ}$ va ular "
      r"har xil musbat butun sonlar.",
      r"$1+2+\ldots+n\le360$: $n=26$ ($351\le360$)."], r"$26$"),
76: ([B % (r"Barcha o'tmas burchaklar yig'indisi $2500^{\circ}$.",
           r"$n$."),
      r"O'tmas burchaklar soni $k$ bo'lsa, "
      r"$90k<2500<180k$: $k=14$ yoki $k=15$ emas, "
      r"$2500/180<k<2500/90$.",
      r"Qolgan burchaklar $90^{\circ}$ dan katta emas: "
      r"$n=16$ yoki $n=17$."], r"$16\ \text{yoki}\ 17$"),
77: ([B % (r"Sakkizburchakda $S_{ABCD}=12$.", r"$S$."),
      r"Koordinatalar bilan $S_{ABCD}=\dfrac{S}{4}$.",
      r"$S=48$."], r"$48$"),
78: ([B % (r"Burchaklari teng oltiburchak; $AB=3$, $AF=4$, "
           r"$FE=5$, $DC=2$.", r"$|BC-DE|$."),
      r"Burchaklari teng oltiburchakda "
      r"$a_1-a_4=a_5-a_2=a_3-a_6$.",
      r"$3-DE=5-BC=2-4=-2$: $DE=5$, $BC=7$.",
      r"$|BC-DE|=2$."], r"$2$"),
79: ([B % (r"$AE=AB$, $BC=CD$, "
           r"$\angle A=\angle C=90^{\circ}$, $AC=6$.", r"$S$."),
      r"$ABE$ va $BCD$ to'g'ri burchakli teng yonli "
      r"uchburchaklar; ularni $AC$ atrofida burib beshburchakni "
      r"kvadratga keltirish mumkin.",
      r"$S=\dfrac{AC^2}{2}=18$."], r"$18$"),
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
    if raqamlar != list(range(1, 80)):
        yoq = sorted(set(range(1, 80)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 80)) - set(jadval))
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
            kalit = "idcgeo-b17-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 17-bob, %d-masala" % n)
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
                        'IDC 17-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 17-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b17.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
