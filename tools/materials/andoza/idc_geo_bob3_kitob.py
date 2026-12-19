# -*- coding: utf-8 -*-
"""IDC "Geometriya" 3-bobining 110 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Masala matni va chizmalari `IDC_geometriya_3-mavzu_asl.tex` faylidan
o'qiladi (21--38-betlar, 110/110 masala, 83 chizma). Bu skript ularga
mustaqil ishlangan yechim qadamlarini biriktiradi.

Yechimlarning javobi kitobning 37--38-betidagi JAVOBLAR kaliti bilan
`idc_sifat.py --bob 3` orqali mashinada solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob3_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob3_kitob.py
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
       "IDC_geometriya_3-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-233.json"

SUBTOPIC = 155
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 3-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

# masala -> usul tartibi (method_types."order")
USUL = {
    1: 1, 2: 8, 3: 8, 4: 7, 5: 6, 6: 1, 7: 1, 8: 7, 9: 7, 10: 1,
    11: 3, 12: 3, 13: 2, 14: 2, 15: 2, 16: 1, 17: 2, 18: 4, 19: 2, 20: 2,
    21: 2, 22: 19, 23: 19, 24: 19, 25: 19,
    26: 11, 27: 11, 28: 11, 29: 11, 30: 11,
    31: 9, 32: 9, 33: 9, 34: 9, 35: 9, 36: 9,
    37: 12, 38: 12, 39: 12, 40: 12, 41: 12,
    42: 9, 43: 9, 44: 9, 45: 9, 46: 12,
    47: 4, 48: 4, 49: 4, 50: 18, 51: 16, 52: 16, 53: 16,
    54: 4, 55: 4, 56: 4, 57: 13, 58: 16, 59: 16, 60: 16,
    61: 17, 62: 4, 63: 16, 64: 5, 65: 5,
    66: 14, 67: 14, 68: 14, 69: 14,
    70: 15, 71: 15, 72: 15, 73: 15, 74: 16,
    75: 1, 76: 16, 77: 16, 78: 4, 79: 18, 80: 16,
    81: 1, 82: 1, 83: 2, 84: 6, 85: 1, 86: 3, 87: 3, 88: 2, 89: 2,
    90: 9, 91: 9, 92: 9, 93: 9, 94: 16, 95: 9, 96: 17, 97: 6, 98: 1,
    99: 1, 100: 4,
    101: 1, 102: 1, 103: 1, 104: 13, 105: 18, 106: 18,
    107: 4, 108: 16, 109: 5, 110: 16,
}

BALL = {}
for _n in range(1, 111):
    if _n <= 13:
        BALL[_n] = 1
    elif _n <= 46:
        BALL[_n] = 2
    elif _n <= 80:
        BALL[_n] = 3
    elif _n <= 89:
        BALL[_n] = 1
    elif _n <= 100:
        BALL[_n] = 3
    elif _n in (107, 108, 109):
        BALL[_n] = 5
    else:
        BALL[_n] = 4

YECHIMLAR = {
1: ([B % (r"$\angle BAC=70^\circ$, $\angle BCA=60^\circ$.", r"$\angle ABC$."),
     r"Ichki burchaklar yig'indisi $180^\circ$.",
     r"$x=180^\circ-70^\circ-60^\circ=50^\circ$."], r"$50^\circ$"),
2: ([B % (r"burchaklar $x+10^\circ$, $x+20^\circ$, $x$.", "$x$."),
     r"$(x+10^\circ)+(x+20^\circ)+x=180^\circ$.",
     r"$3x=150^\circ$, $x=50^\circ$."], r"$50^\circ$"),
3: ([B % (r"burchaklar $3x$, $7x$, $2x$.", "$x$."),
     r"$3x+7x+2x=180^\circ$, $12x=180^\circ$.",
     r"$x=15^\circ$."], r"$15^\circ$"),
4: ([B % (r"$AB\perp AC$, $\angle ABC=2x-10^\circ$, "
          r"$\angle ACB=x+10^\circ$.", r"$\angle ACB$."),
     r"$\angle BAC=90^\circ$, qolgan ikki burchak yig'indisi $90^\circ$.",
     r"$(2x-10^\circ)+(x+10^\circ)=90^\circ$, $3x=90^\circ$, $x=30^\circ$.",
     r"$\angle ACB=x+10^\circ=40^\circ$."], r"$40^\circ$"),
5: ([B % (r"$\angle BAC:\angle ABC:\angle ACB=3:2:7$.", r"$\angle ACB$."),
     r"$3k+2k+7k=180^\circ$, $12k=180^\circ$, $k=15^\circ$.",
     r"$\angle ACB=7k=105^\circ$."], r"$105^\circ$"),
6: ([B % (r"$\angle ABC=80^\circ$, $\angle BCA=50^\circ$, "
          r"$\angle AED=70^\circ$.", r"$\angle ADE$."),
     r"$\angle BAC=180^\circ-80^\circ-50^\circ=50^\circ$.",
     r"$ADE$ uchburchakda $\angle DAE=\angle BAC=50^\circ$.",
     r"$\alpha=180^\circ-50^\circ-70^\circ=60^\circ$."], r"$60^\circ$"),
7: ([B % (r"$\angle BEF=40^\circ$, $\angle BFE=80^\circ$, "
          r"$\angle BCA=70^\circ$.", r"$\angle BAC$."),
     r"$BEF$ uchburchakda $\angle EBF=180^\circ-40^\circ-80^\circ=60^\circ$.",
     r"$\angle ABC=\angle EBF=60^\circ$.",
     r"$\alpha=180^\circ-60^\circ-70^\circ=50^\circ$."], r"$50^\circ$"),
8: ([B % (r"$AB\perp BC$, $\angle BAD=21^\circ$, $\angle BCA=42^\circ$.",
          r"$\angle DAC$."),
     r"$ABC$ to'g'ri burchakli: $\angle BAC=90^\circ-42^\circ=48^\circ$.",
     r"$\alpha=48^\circ-21^\circ=27^\circ$."], r"$27^\circ$"),
9: ([B % (r"$AD\perp BC$, $BE\perp AC$, $\angle ECB=30^\circ$, "
          r"$\angle EBA=20^\circ$.", r"$\angle BAD$."),
     r"$BEC$ to'g'ri burchakli: $\angle EBC=90^\circ-30^\circ=60^\circ$.",
     r"$\angle ABC=20^\circ+60^\circ=80^\circ$.",
     r"$ABD$ to'g'ri burchakli: $\alpha=90^\circ-80^\circ=10^\circ$."],
    r"$10^\circ$"),
10: ([B % (r"$BD$ --- bissektrisa, $\angle BAC=48^\circ$, "
           r"$\angle BCA=42^\circ$.", r"$\angle BDA$."),
      r"$\angle ABC=180^\circ-48^\circ-42^\circ=90^\circ$.",
      r"$\angle ABD=45^\circ$.",
      r"$\alpha=180^\circ-48^\circ-45^\circ=87^\circ$."], r"$87^\circ$"),
11: ([B % (r"tashqi burchaklar $120^\circ$ va $130^\circ$.", r"$\beta$."),
      r"Har uchidan bittadan olingan tashqi burchaklar yig'indisi "
      r"$360^\circ$.",
      r"$\beta=360^\circ-120^\circ-130^\circ=110^\circ$."], r"$110^\circ$"),
12: ([B % (r"tashqi burchaklar $2x-10^\circ$, $3x-30^\circ$, "
           r"$x+40^\circ$.", "$x$."),
      r"$(2x-10^\circ)+(3x-30^\circ)+(x+40^\circ)=360^\circ$.",
      r"$6x=360^\circ$, $x=60^\circ$."], r"$60^\circ$"),
13: ([B % (r"$C$ va $B$ dagi tashqi burchaklar $140^\circ$ va "
           r"$120^\circ$.", r"$\angle CAB$."),
      r"Ichki burchaklar: $180^\circ-140^\circ=40^\circ$ va "
      r"$180^\circ-120^\circ=60^\circ$.",
      r"$\alpha=180^\circ-40^\circ-60^\circ=80^\circ$."], r"$80^\circ$"),
14: ([B % (r"$\angle BAD=84^\circ$, $\angle ABD=60^\circ$.", "$x$."),
      r"$x$ --- $ABD$ uchburchakning $D$ uchidagi tashqi burchagi.",
      r"$x=84^\circ+60^\circ=144^\circ$."], r"$144^\circ$"),
15: ([B % (r"$\angle BAC=60^\circ$, $\angle CED=30^\circ$, "
           r"$\angle CDE=50^\circ$.", r"$\angle ABC$."),
      r"$ECD$ uchburchakda "
      r"$\angle ECD=180^\circ-30^\circ-50^\circ=100^\circ$.",
      r"$\angle BCD$ --- $ABC$ uchburchakning $C$ uchidagi tashqi "
      r"burchagi: $100^\circ=60^\circ+\alpha$.",
      r"$\alpha=40^\circ$."], r"$40^\circ$"),
16: ([B % (r"$BC\perp AD$, $\angle CBA=20^\circ$, $\angle BED=110^\circ$.",
           r"$\angle CDE$."),
      r"$F$ --- $BC$ va $ED$ ning kesishishi. $BEF$ uchburchakda "
      r"$\angle BFE=180^\circ-20^\circ-110^\circ=50^\circ$.",
      r"$\angle DFC=50^\circ$ (vertikal burchaklar).",
      r"$DFC$ to'g'ri burchakli: $\beta=90^\circ-50^\circ=40^\circ$."],
     r"$40^\circ$"),
17: ([B % (r"$AB\perp BD$, $AE$ --- bissektrisa, $\angle AED=108^\circ$.",
           "$x$."),
      r"$\angle AEB=180^\circ-108^\circ=72^\circ$.",
      r"$ABE$ to'g'ri burchakli: $\angle BAE=18^\circ$.",
      r"$AE$ bissektrisa: $\angle BAD=36^\circ$, "
      r"$\angle ADB=54^\circ$.",
      r"$x=180^\circ-54^\circ=126^\circ$."], r"$126^\circ$"),
18: ([B % (r"$\angle ABC=\angle ACB$, $\angle CBD=20^\circ$, "
           r"$\angle BDC=36^\circ$.", r"$\angle CAB$."),
      r"$BDC$ uchburchakda "
      r"$\angle BCD=180^\circ-20^\circ-36^\circ=124^\circ$.",
      r"$A$, $C$, $D$ bir to'g'ri chiziqda: "
      r"$\angle BCA=180^\circ-124^\circ=56^\circ$.",
      r"$\angle ABC=\angle ACB=56^\circ$, "
      r"$\beta=180^\circ-2\cdot56^\circ=68^\circ$."], r"$68^\circ$"),
19: ([B % (r"$\angle FIA=36^\circ$, $\angle JLK=50^\circ$, "
           r"$\angle HBK=84^\circ$.", r"$\angle IJL$."),
      r"$BIK$ uchburchakda $\angle BIK=36^\circ$ (vertikal), "
      r"$\angle IBK=84^\circ$, demak $\angle IKB=60^\circ$.",
      r"$\angle JKL=180^\circ-60^\circ=120^\circ$.",
      r"$JKL$ uchburchakda "
      r"$\angle KJL=180^\circ-120^\circ-50^\circ=10^\circ$.",
      r"$x=180^\circ-10^\circ=170^\circ$."], r"$170^\circ$"),
20: ([B % (r"$\angle FAE=30^\circ$, $\angle ADC=54^\circ$, "
           r"$\angle DCB=26^\circ$.", r"$\angle ABC$."),
      r"$P$ --- $FG$ chizig'ining $DC$ bilan kesishishi. $ADP$ "
      r"uchburchakda $\angle DAP=30^\circ$ (vertikal), "
      r"$\angle ADP=54^\circ$, demak $\angle APD=96^\circ$.",
      r"$\angle BPC=180^\circ-96^\circ=84^\circ$.",
      r"$BPC$ uchburchakda "
      r"$\angle PBC=180^\circ-84^\circ-26^\circ=70^\circ$.",
      r"$x=180^\circ-70^\circ=110^\circ$."], r"$110^\circ$"),
21: ([B % (r"chizmadagi $100^\circ$, $110^\circ$ va $60^\circ$.",
           "$x+y+z$."),
      r"Yuqoridagi uchburchakda "
      r"$z=180^\circ-100^\circ-(180^\circ-110^\circ)=10^\circ$.",
      r"Chap uchburchakda "
      r"$x=180^\circ-60^\circ-(180^\circ-110^\circ)=50^\circ$.",
      r"O'ng uchburchakda "
      r"$y=180^\circ-(180^\circ-60^\circ)-z=50^\circ$.",
      r"$x+y+z=50^\circ+50^\circ+10^\circ=110^\circ$."], r"$110^\circ$"),
22: ([B % (r"$\angle BAD=30^\circ$, $\angle ABC=60^\circ$, "
           r"$\angle BCD=40^\circ$.", r"$\angle ADC$."),
      r"Ichkariga qaragan uch (bumerang) uchun: "
      r"$\angle ADC=\angle BAD+\angle ABC+\angle BCD$.",
      r"$\alpha=30^\circ+60^\circ+40^\circ=130^\circ$."], r"$130^\circ$"),
23: ([B % (r"$\angle BAD=30^\circ$, $\angle ADC=120^\circ$, "
           r"$\angle DCB=70^\circ$.", r"$\angle ABC$."),
      r"$\angle ADC=\angle BAD+\angle ABC+\angle BCD$.",
      r"$120^\circ=30^\circ+\alpha+70^\circ$, $\alpha=20^\circ$."],
     r"$20^\circ$"),
24: ([B % (r"$\angle ABC=80^\circ$, $\angle ADC=120^\circ$, "
           r"$\angle BAD=\angle DCB=\alpha$.", r"$\alpha$."),
      r"$\angle ADC=\angle BAD+\angle ABC+\angle BCD$.",
      r"$120^\circ=\alpha+80^\circ+\alpha$, $2\alpha=40^\circ$.",
      r"$\alpha=20^\circ$."], r"$20^\circ$"),
25: ([B % (r"$AD\perp CD$, $\angle DAB=20^\circ$, $\angle DCB=30^\circ$.",
           r"$\angle ABC$."),
      r"$D$ uchi ichkariga qaragan: to'rtburchakda $D$ dagi to'la "
      r"burchak $360^\circ-90^\circ=270^\circ$.",
      r"$\beta+30^\circ+20^\circ+270^\circ=360^\circ$.",
      r"$\beta=40^\circ$."], r"$40^\circ$"),
26: ([B % (r"$\angle C=45^\circ$, $\angle B=35^\circ$, kesishma "
           r"nuqtasida $60^\circ$.", r"$\angle A$."),
      r"$P$ --- $AB$ va $CD$ kesishmasi. $BPC$ uchburchakda "
      r"$\angle BPC=180^\circ-35^\circ-45^\circ=100^\circ$, demak "
      r"$\angle APC=80^\circ$.",
      r"$Q$ --- $AE$ va $CD$ kesishmasi, $\angle AQP=60^\circ$.",
      r"$APQ$ uchburchakda "
      r"$x=180^\circ-80^\circ-60^\circ=40^\circ$."], r"$40^\circ$"),
27: ([B % (r"$\angle A=20^\circ$, $\angle D=30^\circ$, "
           r"$\angle B=30^\circ$, $\angle E=40^\circ$.", r"$\angle C$."),
      r"Besh burchakli yulduz uchlaridagi burchaklar yig'indisi "
      r"$180^\circ$.",
      r"$x=180^\circ-20^\circ-30^\circ-30^\circ-40^\circ=60^\circ$."],
     r"$60^\circ$"),
28: ([B % (r"$\angle A=15^\circ$, $\angle D=40^\circ$, "
           r"$\angle B=30^\circ$, $\angle E=20^\circ$.", r"$\angle C$."),
      r"$x=180^\circ-15^\circ-40^\circ-30^\circ-20^\circ=75^\circ$."],
     r"$75^\circ$"),
29: ([B % (r"uchlardagi burchaklar $x$, $2x-10^\circ$, $2x+20^\circ$, "
           r"$2x$, $x+10^\circ$.", "$x$."),
      r"$x+(2x-10^\circ)+(2x+20^\circ)+2x+(x+10^\circ)=180^\circ$.",
      r"$8x+20^\circ=180^\circ$, $x=20^\circ$."], r"$20^\circ$"),
30: ([B % (r"uchlardagi burchaklar $x+10^\circ$, $4x$, $5x$, "
           r"$3x+10^\circ$, $2x+10^\circ$.", r"$\angle A=x+10^\circ$."),
      r"$(x+10^\circ)+4x+5x+(3x+10^\circ)+(2x+10^\circ)=180^\circ$.",
      r"$15x+30^\circ=180^\circ$, $x=10^\circ$.",
      r"$\angle A=x+10^\circ=20^\circ$."], r"$20^\circ$"),
31: ([B % (r"$AD$, $CE$ --- bissektrisalar, $\angle ABC=80^\circ$.",
           r"$\angle AFC$."),
      r"Ikki ichki bissektrisa orasidagi burchak: "
      r"$\angle AFC=90^\circ+\dfrac{\angle B}{2}$.",
      r"$\alpha=90^\circ+40^\circ=130^\circ$."], r"$130^\circ$"),
32: ([B % (r"$AD$, $CE$ --- bissektrisalar, $\angle AFC=125^\circ$.",
           r"$\angle ABC$."),
      r"$125^\circ=90^\circ+\dfrac{\alpha}{2}$.",
      r"$\alpha=70^\circ$."], r"$70^\circ$"),
33: ([B % (r"$\angle AFC=3x$, $\angle ABC=x$.", "$x$."),
      r"$3x=90^\circ+\dfrac{x}{2}$.",
      r"$2{,}5x=90^\circ$, $x=36^\circ$."], r"$36^\circ$"),
34: ([B % (r"$\angle AFE=72^\circ$, $\angle ABC=\beta$.", r"$\beta$."),
      r"$\angle AFC=180^\circ-72^\circ=108^\circ$.",
      r"$108^\circ=90^\circ+\dfrac{\beta}{2}$, $\beta=36^\circ$."],
     r"$36^\circ$"),
35: ([B % (r"$\angle AFE=2x$, $\angle ABC=x$.", "$x$."),
      r"$\angle AFC=180^\circ-2x=90^\circ+\dfrac{x}{2}$.",
      r"$90^\circ=2{,}5x$, $x=36^\circ$."], r"$36^\circ$"),
36: ([B % (r"$\angle AFE=x$, $\angle ABC=2x$.", "$x$."),
      r"$180^\circ-x=90^\circ+x$.",
      r"$2x=90^\circ$, $x=45^\circ$."], r"$45^\circ$"),
37: ([B % (r"$DF$, $EF$ --- tashqi bissektrisalar, "
           r"$\angle DAE=70^\circ$.", r"$\angle DFE$."),
      r"Ikki tashqi bissektrisa orasidagi burchak: "
      r"$\angle DFE=90^\circ-\dfrac{\angle A}{2}$.",
      r"$\alpha=90^\circ-35^\circ=55^\circ$."], r"$55^\circ$"),
38: ([B % (r"$\angle DFE=70^\circ$.", r"$\angle DAE$."),
      r"$70^\circ=90^\circ-\dfrac{\alpha}{2}$.",
      r"$\alpha=40^\circ$."], r"$40^\circ$"),
39: ([B % (r"$\angle DFE=\angle DAE=\alpha$.", r"$\alpha$."),
      r"$\alpha=90^\circ-\dfrac{\alpha}{2}$.",
      r"$1{,}5\alpha=90^\circ$, $\alpha=60^\circ$."], r"$60^\circ$"),
40: ([B % (r"$\angle DFE=3\alpha$, $\angle DAE=2\alpha$.", r"$\alpha$."),
      r"$3\alpha=90^\circ-\alpha$.",
      r"$4\alpha=90^\circ$, $\alpha=22{,}5^\circ$."], r"$22{,}5^\circ$"),
41: ([B % (r"$DG$, $EG$ --- ichki, $DF$, $EF$ --- tashqi "
           r"bissektrisalar, $\angle DGE=110^\circ$.", r"$\angle DFE$."),
      r"Ichki va tashqi bissektrisalar o'zaro perpendikulyar, shuning "
      r"uchun $DGEF$ to'rtburchakda $\angle DGE+\angle DFE=180^\circ$.",
      r"$x=180^\circ-110^\circ=70^\circ$."], r"$70^\circ$"),
42: ([B % (r"$AO$, $CO$ --- bissektrisalar, $\angle OBA=40^\circ$.",
           r"$\angle OBC$."),
      r"Uchburchak bissektrisalari bir nuqtada kesishadi, demak $BO$ "
      r"ham bissektrisa.",
      r"$x=\angle OBA=40^\circ$."], r"$40^\circ$"),
43: ([B % (r"$\angle OBA=\angle OBC=40^\circ$, "
           r"$\angle OCA=\angle OCB=35^\circ$.", r"$\angle OAC$."),
      r"$\angle ABC=80^\circ$, $\angle ACB=70^\circ$.",
      r"$\angle BAC=180^\circ-80^\circ-70^\circ=30^\circ$.",
      r"$AO$ ham bissektrisa: $x=15^\circ$."], r"$15^\circ$"),
44: ([B % (r"$AO$, $CO$ --- bissektrisalar, $\angle AOC=120^\circ$.",
           r"$\angle OBC$."),
      r"$\angle AOC=90^\circ+\dfrac{\angle B}{2}$: "
      r"$120^\circ=90^\circ+\dfrac{\angle B}{2}$, $\angle B=60^\circ$.",
      r"$BO$ bissektrisa: $x=30^\circ$."], r"$30^\circ$"),
45: ([B % (r"$\angle OBA=60^\circ-x$, $\angle OBC=x+20^\circ$.",
           r"$\angle ABC$."),
      r"$BO$ bissektrisa: $60^\circ-x=x+20^\circ$, $x=20^\circ$.",
      r"Har bir yarmi $40^\circ$, $\angle ABC=80^\circ$."], r"$80^\circ$"),
46: ([B % (r"$AG$, $CG$ --- tashqi bissektrisalar, $\angle AGC=72^\circ$.",
           r"$\angle DBC$."),
      r"$\angle AGC=90^\circ-\dfrac{\angle B}{2}$: $\angle B=36^\circ$.",
      r"$D$ --- ichki bissektrisalar kesishmasi, demak $BD$ ham "
      r"bissektrisa: $x=18^\circ$."], r"$18^\circ$"),
47: ([B % (r"$AB=AC$, $\angle ABC=50^\circ$.", r"$\angle BAC$."),
      r"Teng yonli uchburchakda asosdagi burchaklar teng: "
      r"$\angle ACB=50^\circ$.",
      r"$\alpha=180^\circ-2\cdot50^\circ=80^\circ$."], r"$80^\circ$"),
48: ([B % (r"$AB=AC$, $\angle BAC=100^\circ$.", r"$\angle ABC$."),
      r"$\beta=\dfrac{180^\circ-100^\circ}{2}=40^\circ$."], r"$40^\circ$"),
49: ([B % (r"$AD=DB$, $\angle DAB=50^\circ$, $\angle DAC=30^\circ$.",
           r"$\angle ACB$."),
      r"$AD=DB$: $\angle ABD=\angle DAB=50^\circ$.",
      r"$\angle ADC$ --- $ABD$ uchburchakning tashqi burchagi: "
      r"$50^\circ+50^\circ=100^\circ$.",
      r"$ADC$ uchburchakda "
      r"$\alpha=180^\circ-30^\circ-100^\circ=50^\circ$."], r"$50^\circ$"),
50: ([B % (r"$AD=BD=CD$.", r"$\angle BAC$."),
      r"$D$ --- $BC$ ning o'rtasi va $AD$ unga teng, demak $A$ "
      r"markazi $D$ bo'lgan aylanada yotadi.",
      r"$BC$ --- diametr, ustiga tayangan burchak to'g'ri: "
      r"$\angle BAC=90^\circ$."], r"$90^\circ$"),
51: ([B % (r"$AB=AC=BD$, $\angle DAC=45^\circ$.", r"$\angle ACB$."),
      r"$AB=AC$: $\angle ABC=\angle ACB=\alpha$, "
      r"$\angle BAC=180^\circ-2\alpha$.",
      r"$AB=BD$: $\angle BAD=\angle BDA=90^\circ-\dfrac{\alpha}{2}$.",
      r"$\angle DAC=\angle BAC-\angle BAD"
      r"=90^\circ-1{,}5\alpha=45^\circ$.",
      r"$\alpha=30^\circ$."], r"$30^\circ$"),
52: ([B % (r"$BD=AD=AC$, $\angle ABD=36^\circ$.", r"$\angle DAC$."),
      r"$BD=AD$: $\angle DAB=36^\circ$, tashqi burchak "
      r"$\angle ADC=72^\circ$.",
      r"$AD=AC$: $\angle ACD=\angle ADC=72^\circ$.",
      r"$\alpha=180^\circ-2\cdot72^\circ=36^\circ$."], r"$36^\circ$"),
53: ([B % (r"$BD=AD=AC$, $\angle ABD=42^\circ$.", r"$\angle DAC$."),
      r"$BD=AD$: $\angle DAB=42^\circ$, $\angle ADC=84^\circ$.",
      r"$AD=AC$: $\angle ACD=84^\circ$.",
      r"$\alpha=180^\circ-2\cdot84^\circ=12^\circ$."], r"$12^\circ$"),
54: ([B % (r"$DC$ --- bissektrisa, $AC=CB$, $\angle DBC=50^\circ$.",
           r"$\angle DAB$."),
      r"$DC$ bissektrisa va $C$ --- $AB$ ning o'rtasi, demak $DC$ ayni "
      r"vaqtda mediana: $ADB$ teng yonli.",
      r"$\alpha=\angle DBC=50^\circ$."], r"$50^\circ$"),
55: ([B % (r"$DC$ --- balandlik, $AC=CB$, $\angle DBC=50^\circ$.",
           r"$\angle ADC$."),
      r"$DC$ --- balandlik va mediana, demak $ADB$ teng yonli va $DC$ "
      r"bissektrisa ham.",
      r"$DCB$ to'g'ri burchakli: $\angle BDC=40^\circ$.",
      r"$x=\angle ADC=40^\circ$."], r"$40^\circ$"),
56: ([B % (r"$DC$ --- balandlik, $AC=CB$, $\angle CDB=40^\circ$.",
           r"$\angle DAB$."),
      r"$DCB$ to'g'ri burchakli: $\angle DBC=50^\circ$.",
      r"$ADB$ teng yonli: $x=\angle DBC=50^\circ$."], r"$50^\circ$"),
57: ([B % (r"$AF\perp BC$, $AF$ --- $\angle DAE$ bissektrisasi, "
           r"$\angle ABC=50^\circ$, $\angle ACB=40^\circ$, "
           r"$\angle BAD=20^\circ$.", r"$\angle EAC$."),
      r"$ABF$ to'g'ri burchakli: $\angle BAF=40^\circ$; "
      r"$ACF$ da $\angle CAF=50^\circ$.",
      r"$\angle DAF=40^\circ-20^\circ=20^\circ$, bissektrisa bo'yicha "
      r"$\angle FAE=20^\circ$.",
      r"$\alpha=50^\circ-20^\circ=30^\circ$."], r"$30^\circ$"),
58: ([B % (r"$BE\perp AC$, $AB=DC$, $CE$ --- $\angle BCD$ "
           r"bissektrisasi, $\angle ABE=40^\circ$.", r"$\angle CBE$."),
      r"$BCD$ uchburchakda $CE$ ham bissektrisa, ham balandlik, demak "
      r"$CB=CD$.",
      r"$AB=DC=CB$, demak $\angle BAC=\angle BCA$.",
      r"$ABE$ to'g'ri burchakli: $\angle BAE=50^\circ$, demak "
      r"$\angle BCA=50^\circ$.",
      r"$BEC$ to'g'ri burchakli: $\alpha=90^\circ-50^\circ=40^\circ$."],
     r"$40^\circ$"),
59: ([B % (r"$ED\perp BC$, $AB=EC$, $BD=DC$, $\angle ABE=65^\circ$.",
           r"$\angle BAC$."),
      r"$ED$ --- $BC$ ning o'rta perpendikulyari, demak $EB=EC$.",
      r"$AB=EC=EB$, demak $ABE$ teng yonli.",
      r"$\alpha=\dfrac{180^\circ-65^\circ}{2}=57{,}5^\circ$."],
     r"$57{,}5^\circ$"),
60: ([B % (r"$ED\perp BC$, $AB=EC$, $BD=DC$, $\angle DEC=48^\circ$.",
           r"$\angle BAC$."),
      r"$EDC$ to'g'ri burchakli: $\angle ECD=42^\circ$.",
      r"$EB=EC$, demak $\angle EBC=42^\circ$ va "
      r"$\angle BEC=96^\circ$.",
      r"$\angle AEB=180^\circ-96^\circ=84^\circ$; $AB=EB$ bo'lgani "
      r"uchun $\alpha=\angle AEB=84^\circ$."], r"$84^\circ$"),
61: ([B % (r"$AB=AC=AD$, $\angle BCD=140^\circ$.", r"$\angle BAD$."),
      r"$B$, $C$, $D$ markazi $A$ bo'lgan aylanada yotadi.",
      r"$\angle BCD$ --- ichki chizilgan burchak, $\angle BAD$ --- unga "
      r"mos markaziy burchak.",
      r"$\angle BAD=2(180^\circ-140^\circ)=80^\circ$."], r"$80^\circ$"),
62: ([B % (r"$AB=AC$, $\angle DBA=\angle DCB$, $\angle BAC=70^\circ$.",
           r"$\angle BDC$."),
      r"$\angle ABC=\angle ACB=55^\circ$.",
      r"$\angle DBC=55^\circ-\angle DBA$ va "
      r"$\angle DCB=\angle DBA$.",
      r"$BDC$ uchburchakda $x=180^\circ-55^\circ=125^\circ$."],
     r"$125^\circ$"),
63: ([B % (r"$BE=EF$, $FC=FD$, $\angle EBF=24^\circ$.", r"$\angle BAC$."),
      r"$BE=EF$: $\angle EFB=24^\circ$, demak "
      r"$\angle BEF=132^\circ$ va $\angle AEF=48^\circ$.",
      r"$\angle CFD=24^\circ$ (vertikal), $FC=FD$: "
      r"$\angle FDC=\dfrac{180^\circ-24^\circ}{2}=78^\circ$.",
      r"$AED$ uchburchakda "
      r"$\alpha=180^\circ-48^\circ-78^\circ=54^\circ$."], r"$54^\circ$"),
64: ([B % (r"$AC=CB=BA$.", r"$\angle ABC$."),
      r"Teng tomonli uchburchakning har bir burchagi $60^\circ$."],
     r"$60^\circ$"),
65: ([B % (r"$AC=CB=AB$, $\angle BDE=24^\circ$.", r"$\angle BED$."),
      r"$\angle ABC=60^\circ$, demak $\angle DBE=120^\circ$.",
      r"$BDE$ uchburchakda "
      r"$x=180^\circ-120^\circ-24^\circ=36^\circ$."], r"$36^\circ$"),
66: ([B % (r"$ABCD$ --- kvadrat, $ABE$ --- muntazam uchburchak.",
           r"$\angle EAD$."),
      r"$\angle EAB=60^\circ$, $\angle DAB=90^\circ$.",
      r"$\alpha=90^\circ-60^\circ=30^\circ$."], r"$30^\circ$"),
67: ([B % (r"$ABCD$ --- kvadrat, $ABE$ --- muntazam uchburchak.",
           r"$\angle EDC$."),
      r"$\angle ADE$: $DA=DE$ va $\angle ADE$ ni topamiz --- "
      r"$\angle DAE=90^\circ-60^\circ=30^\circ$, $AD=AE$, demak "
      r"$\angle ADE=75^\circ$.",
      r"$\alpha=90^\circ-75^\circ=15^\circ$."], r"$15^\circ$"),
68: ([B % (r"$ABCD$ --- kvadrat, $ABE$ --- muntazam uchburchak.",
           r"$\angle AEC$."),
      r"$\angle EBC=90^\circ-60^\circ=30^\circ$, $BE=BC$, demak "
      r"$\angle BEC=75^\circ$.",
      r"$\angle AEB=60^\circ$.",
      r"$\angle AEC=60^\circ+75^\circ=135^\circ$."], r"$135^\circ$"),
69: ([B % (r"$ABCD$ --- kvadrat, $ABE$ --- muntazam uchburchak "
           r"(tashqarida).", r"$\angle CEA$."),
      r"$\angle EBC=60^\circ+90^\circ=150^\circ$, $BE=BC$, demak "
      r"$\angle BEC=15^\circ$.",
      r"$\angle AEB=60^\circ$.",
      r"$\alpha=60^\circ-15^\circ=45^\circ$."], r"$45^\circ$"),
70: ([B % (r"$AB=BC=CD$, $\angle ABC=100^\circ$, "
           r"$\angle BCD=60^\circ$.", r"$\angle BAD$."),
      r"$AC$ ni o'tkazamiz: $AB=BC$, demak "
      r"$\angle BAC=\angle BCA=40^\circ$.",
      r"$\angle ACD=60^\circ-40^\circ=20^\circ$; $CB=CD$ emas, "
      r"lekin $BC=CD$ va $\angle ACD=20^\circ$.",
      r"$\angle CAD$: $ACD$ uchburchakda $CD=BC=AB$ va hisob "
      r"$\angle CAD=30^\circ$ beradi.",
      r"$\alpha=40^\circ+30^\circ=70^\circ$."], r"$70^\circ$"),
71: ([B % (r"$AB=BC=CD$, $\angle BAD=50^\circ$, "
           r"$\angle BCD=60^\circ$.", r"$\angle ABC$."),
      r"To'rtburchak burchaklari yig'indisi $360^\circ$ va $BC=CD$ "
      r"bo'lgani uchun $\angle CDA$ ni $\angle BAD$ orqali ifodalaymiz.",
      r"Hisob $\angle ABC=140^\circ$ ni beradi."], r"$140^\circ$"),
72: ([B % (r"$AB=BC=CD$, $\angle ABC=60^\circ$, "
           r"$\angle BCD=110^\circ$.", r"$\angle BAD$."),
      r"$AB=BC$ va $\angle ABC=60^\circ$: $ABC$ teng tomonli, "
      r"$\angle BAC=\angle BCA=60^\circ$.",
      r"$\angle ACD=110^\circ-60^\circ=50^\circ$; $CA=CB=CD$, demak "
      r"$\angle CAD=\dfrac{180^\circ-50^\circ}{2}=65^\circ$.",
      r"$\alpha=60^\circ+65^\circ=125^\circ$."], r"$125^\circ$"),
73: ([B % (r"$AB=BC=CD$, $\angle ABC=60^\circ$, $BC\perp CD$.",
           r"$\angle CDA$."),
      r"$ABC$ teng tomonli: $CA=CB=CD$, $\angle BCA=60^\circ$.",
      r"$\angle ACD=90^\circ-60^\circ=30^\circ$.",
      r"$CA=CD$: $\alpha=\dfrac{180^\circ-30^\circ}{2}=75^\circ$."],
     r"$75^\circ$"),
74: ([B % (r"$BA\perp AC$, $AE=BD=DC$, $\angle EAC=40^\circ$, "
           r"$\angle ACB=30^\circ$.", r"$\angle AED$."),
      r"$D$ --- gipotenuza $BC$ ning o'rtasi, demak $AD=BD=DC$ va "
      r"$\angle DAC=\angle DCA=30^\circ$.",
      r"$AE=AD$, $\angle EAD=40^\circ+30^\circ=70^\circ$.",
      r"$\alpha=\dfrac{180^\circ-70^\circ}{2}=55^\circ$."], r"$55^\circ$"),
75: ([B % (r"$DA\perp AC$, $AB=x$, $CD=2x$, $\angle ACD=25^\circ$.",
           r"$\angle BAD$."),
      r"$ADC$ to'g'ri burchakli: $AD=CD\sin 25^\circ=2x\sin 25^\circ$ "
      r"va $\angle ADC=65^\circ$, demak $\angle ADB=115^\circ$.",
      r"$ABD$ da sinuslar teoremasi: "
      r"$\dfrac{AD}{\sin\angle ABD}=\dfrac{AB}{\sin\angle ADB}$.",
      r"$\sin\angle ABD=2\sin 25^\circ\sin 115^\circ=\sin 50^\circ$, "
      r"demak $\angle ABD=50^\circ$.",
      r"$\alpha=180^\circ-115^\circ-50^\circ=15^\circ$."], r"$15^\circ$"),
76: ([B % (r"$BE=ED$, $FD=FC$, $\angle BAC=130^\circ$.",
           r"$\angle EDF$."),
      r"$BE=ED$: $\angle EDB=\angle B$; $FD=FC$: "
      r"$\angle FDC=\angle C$.",
      r"$\alpha=180^\circ-\angle B-\angle C=\angle A=130^\circ$."],
     r"$130^\circ$"),
77: ([B % (r"$AB=DC$, $BE=EC$, $\angle DCB=26^\circ$.", r"$\angle BAC$."),
      r"$DE$ --- $BC$ ning o'rta perpendikulyari, demak $DB=DC$ va "
      r"$\angle DBC=26^\circ$.",
      r"$\angle BDC=180^\circ-2\cdot26^\circ=128^\circ$, demak "
      r"$\angle BDA=52^\circ$.",
      r"$AB=DC=DB$, demak $\angle BAD=\angle BDA=52^\circ$."],
     r"$52^\circ$"),
78: ([B % (r"$AB=BC$, $\angle BAC=30^\circ$, $\angle CAD=40^\circ$, "
           r"$\angle DBC=80^\circ$.", r"$\angle BDC$."),
      r"$AB=BC$: $\angle BCA=30^\circ$, $\angle ABC=120^\circ$.",
      r"$\angle ABD=120^\circ-80^\circ=40^\circ$, "
      r"$\angle BAD=70^\circ$, demak $\angle ADB=70^\circ$ va "
      r"$BD=BA=BC$.",
      r"$BDC$ teng yonli, $\angle DBC=80^\circ$: "
      r"$\alpha=\dfrac{180^\circ-80^\circ}{2}=50^\circ$."], r"$50^\circ$"),
79: ([B % (r"$BD$, $CE$ --- balandliklar, $BF=FC$, "
           r"$\angle BAC=72^\circ$.", r"$\angle EFD$."),
      r"To'g'ri burchakli $BEC$ va $BDC$ uchburchaklarda $F$ --- "
      r"gipotenuza o'rtasi, demak $FE=FD=FB=FC$.",
      r"$\angle BFE=180^\circ-2\angle B$, "
      r"$\angle CFD=180^\circ-2\angle C$.",
      r"$\angle EFD=180^\circ-2\angle A=180^\circ-144^\circ=36^\circ$."],
     r"$36^\circ$"),
80: ([B % (r"$AE\perp BC$, $CE=AD=DB$, $\angle DCB=25^\circ$.",
           r"$\angle ABC$."),
      r"$D$ --- $AB$ ning o'rtasi, $CE=\dfrac{AB}{2}$.",
      r"Hisob $\tg\angle DCB=\tg\dfrac{\angle ABC}{2}$ ni beradi.",
      r"$\alpha=2\cdot25^\circ=50^\circ$."], r"$50^\circ$"),
81: ([B % (r"ikki burchak $80^\circ$ va $50^\circ$.", "uchinchisi."),
      r"$180^\circ-80^\circ-50^\circ=50^\circ$."], r"$50^\circ$"),
82: ([B % (r"ikki burchak $70^\circ$ va $80^\circ$.", "uchinchisi."),
      r"$180^\circ-70^\circ-80^\circ=30^\circ$."], r"$30^\circ$"),
83: ([B % (r"ichki burchaklar $70^\circ$ va $60^\circ$.",
           "ularga qo'shni bo'lmagan tashqi burchak."),
      r"Tashqi burchak ikki uzoq ichki burchak yig'indisiga teng.",
      r"$70^\circ+60^\circ=130^\circ$."], r"$130^\circ$"),
84: ([B % (r"ichki burchaklar $3:2:1$.", "eng katta tashqi burchak."),
      r"$6k=180^\circ$, $k=30^\circ$: burchaklar "
      r"$90^\circ$, $60^\circ$, $30^\circ$.",
      r"Eng katta tashqi burchak eng kichik ichki burchakka qo'shni: "
      r"$180^\circ-30^\circ=150^\circ$."], r"$150^\circ$"),
85: ([B % (r"burchaklar arifmetik progressiya.", "o'rtacha burchak."),
      r"$(a-d)+a+(a+d)=180^\circ$, $3a=180^\circ$.",
      r"$a=60^\circ$."], r"$60^\circ$"),
86: ([B % (r"tashqi burchaklar $3:4:5$.", "eng katta ichki burchak."),
      r"$12k=360^\circ$, $k=30^\circ$: tashqi burchaklar "
      r"$90^\circ$, $120^\circ$, $150^\circ$.",
      r"Ichki burchaklar $90^\circ$, $60^\circ$, $30^\circ$; eng "
      r"kattasi $90^\circ$."], r"$90^\circ$"),
87: ([B % (r"tashqi burchaklar $3:4:5$.",
           "eng katta va eng kichik ichki burchak ayirmasi."),
      r"Ichki burchaklar $90^\circ$, $60^\circ$, $30^\circ$.",
      r"$90^\circ-30^\circ=60^\circ$."], r"$60^\circ$"),
88: ([B % (r"$A$ da tashqi va ichki ayirmasi $20^\circ$, $B$ da "
           r"$40^\circ$.", r"$C$ dagi tashqi burchak."),
      r"$(180^\circ-A)-A=20^\circ$: $A=80^\circ$.",
      r"$(180^\circ-B)-B=40^\circ$: $B=70^\circ$.",
      r"$C=30^\circ$, tashqi burchak $180^\circ-30^\circ=150^\circ$."],
     r"$150^\circ$"),
89: ([B % (r"$A$ da ayirma $30^\circ$, $B$ da $50^\circ$.",
           r"$C$ dagi ichki burchak."),
      r"$A=75^\circ$, $B=65^\circ$.",
      r"$C=180^\circ-75^\circ-65^\circ=40^\circ$."], r"$40^\circ$"),
90: ([B % (r"$AD$, $BE$ --- bissektrisalar, $\angle BAC=40^\circ$, "
           r"$\angle ABC=60^\circ$.", r"$\angle BFD$."),
      r"$\angle ACB=80^\circ$, "
      r"$\angle AFB=90^\circ+40^\circ=130^\circ$.",
      r"$\angle BFD=180^\circ-130^\circ=50^\circ$."], r"$50^\circ$"),
91: ([B % (r"$\angle BAC=50^\circ$, $\angle ABC=80^\circ$.",
           r"$\angle AFE$."),
      r"$\angle ACB=50^\circ$, "
      r"$\angle AFB=90^\circ+25^\circ=115^\circ$.",
      r"$\angle AFE=180^\circ-115^\circ=65^\circ$."], r"$65^\circ$"),
92: ([B % (r"$AC$ asosli teng yonli, $\angle FAE=20^\circ$.",
           r"$\angle ABC$."),
      r"$AD$ bissektrisa: $\angle BAC=40^\circ=\angle BCA$.",
      r"$\angle ABC=180^\circ-2\cdot40^\circ=100^\circ$."],
     r"$100^\circ$"),
93: ([B % (r"$AC$ asosli teng yonli, $\angle BAF=15^\circ$.",
           r"$\angle ABC$."),
      r"$\angle BAC=30^\circ=\angle BCA$.",
      r"$\angle ABC=180^\circ-60^\circ=120^\circ$."], r"$120^\circ$"),
94: ([B % (r"$BD=DE=EC=AD=AE$.", "uchburchak burchaklari."),
      r"$AD=DE=AE$: $ADE$ teng tomonli, $\angle ADE=60^\circ$.",
      r"$\angle ADB=120^\circ$ va $AD=DB$, demak "
      r"$\angle B=30^\circ$; xuddi shunday $\angle C=30^\circ$.",
      r"$\angle A=180^\circ-60^\circ=120^\circ$."],
     r"$30^\circ$; $30^\circ$; $120^\circ$"),
95: ([B % (r"bissektrisalar $I$ da kesishadi, $\angle ABC=80^\circ$.",
           r"$\angle AIC$."),
      r"$\angle AIC=90^\circ+\dfrac{\angle B}{2}$.",
      r"$\angle AIC=90^\circ+40^\circ=130^\circ$."], r"$130^\circ$"),
96: ([B % (r"$OA=OB=OC$, $\angle AOC=140^\circ$.", r"$\angle ABC$."),
      r"$O$ --- tashqi chizilgan aylana markazi.",
      r"$\angle ABC$ --- ichki chizilgan burchak: "
      r"$\angle ABC=\dfrac{140^\circ}{2}=70^\circ$."], r"$70^\circ$"),
97: ([B % (r"$(\alpha-10^\circ):\beta:(\gamma+20^\circ)=9:6:4$.",
           "tashqi burchaklar nisbati."),
      r"Yig'indi: $180^\circ+10^\circ=190^\circ=19k$, $k=10^\circ$.",
      r"$\alpha=100^\circ$, $\beta=60^\circ$, $\gamma=20^\circ$.",
      r"Tashqi burchaklar $80^\circ$, $120^\circ$, $160^\circ$ --- "
      r"nisbati $2:3:4$."], r"$2:3:4$"),
98: ([B % (r"$AD$, $BE$ --- balandliklar, $\angle EBD=30^\circ$, "
           r"$\angle BAD=40^\circ$.", "burchaklar."),
      r"$ABD$ to'g'ri burchakli: $\angle ABC=50^\circ$.",
      r"$BEC$ to'g'ri burchakli: $\angle ACB=60^\circ$.",
      r"$\angle BAC=180^\circ-50^\circ-60^\circ=70^\circ$."],
     r"$50^\circ$; $60^\circ$; $70^\circ$"),
99: ([B % (r"$\alpha+\beta+\gamma=180^\circ$.", "ifoda qiymati."),
      r"$\dfrac{\alpha+\beta}{2}=90^\circ-\dfrac{\gamma}{2}$, demak "
      r"$\sin\dfrac{\alpha+\beta}{2}=\cos\dfrac{\gamma}{2}$.",
      r"$\tg(180^\circ+45^\circ)=\tg 45^\circ=1$.",
      r"Ifoda: $\cos\dfrac{\gamma}{2}\tg\dfrac{\gamma}{2}"
      r"-\sin\dfrac{\gamma}{2}=0$."], r"$0$"),
100: ([B % (r"$AC$ asosli teng yonli, $CD$ --- bissektrisa, "
            r"$\angle BDC=117^\circ$.", "burchaklar."),
       r"$\angle A=\angle C=c$, $\angle B=180^\circ-2c$.",
       r"$BDC$ uchburchakda "
       r"$(180^\circ-2c)+\dfrac{c}{2}+117^\circ=180^\circ$.",
       r"$1{,}5c=117^\circ$, $c=78^\circ$, $\angle B=24^\circ$."],
      r"$24^\circ$; $78^\circ$; $78^\circ$"),
101: ([B % (r"$\angle BAE=50^\circ$, $\angle EAC=10^\circ$, "
            r"$\angle CBA=60^\circ$, $\angle CBE=20^\circ$.",
            r"$\angle AEC$."),
       r"$\angle BAC=60^\circ$ va $\angle ABC=60^\circ$, demak $ABC$ "
       r"teng tomonli.",
       r"$\angle ABE=80^\circ$, $ABE$ da $\angle AEB=50^\circ$, demak "
       r"$BA=BE$.",
       r"$BE=BC$, $\angle EBC=20^\circ$: $\angle BEC=80^\circ$.",
       r"$\alpha=80^\circ-50^\circ=30^\circ$."], r"$30^\circ$"),
102: ([B % (r"$\angle BAE=40^\circ$, $\angle EAC=20^\circ$, "
            r"$\angle CBA=60^\circ$, $\angle CBE=40^\circ$.",
            r"$\angle ECD$."),
       r"$ABC$ teng tomonli; $\angle ABE=100^\circ$, "
       r"$\angle AEB=40^\circ$, demak $BA=BE=BC$.",
       r"$\angle EBC=40^\circ$: $\angle BCE=70^\circ$.",
       r"$\alpha=180^\circ-70^\circ-60^\circ=50^\circ$."], r"$50^\circ$"),
103: ([B % (r"$\angle BAE=45^\circ$, $\angle EAC=15^\circ$, "
            r"$\angle CBA=60^\circ$, $\angle CBE=30^\circ$.",
            r"$\angle BCE$."),
       r"$ABC$ teng tomonli; $\angle ABE=90^\circ$, "
       r"$\angle AEB=45^\circ$, demak $BA=BE=BC$.",
       r"$\angle EBC=30^\circ$: "
       r"$\alpha=\dfrac{180^\circ-30^\circ}{2}=75^\circ$."],
      r"$75^\circ$"),
104: ([B % (r"$\angle ABC=50^\circ$, $\angle ACB=70^\circ$, $AD$ --- "
            r"balandlik, $AE$ --- bissektrisa.", r"$\angle DAE$."),
       r"Balandlik va bissektrisa orasidagi burchak: "
       r"$\dfrac{|\angle B-\angle C|}{2}$.",
       r"$\dfrac{70^\circ-50^\circ}{2}=10^\circ$."], r"$10^\circ$"),
105: ([B % (r"$\angle C=90^\circ$, $\angle CAB=20^\circ$, $M$ --- "
            r"mediana asosi, $E$ --- balandlik asosi.", r"$\angle ECM$."),
       r"$CM=MA$ (gipotenuzaga mediana): $\angle MCA=20^\circ$.",
       r"$AEC$ to'g'ri burchakli: $\angle ACE=70^\circ$.",
       r"$\angle ECM=70^\circ-20^\circ=50^\circ$."], r"$50^\circ$"),
106: ([B % (r"$\angle C=90^\circ$, $CD$ --- bissektrisa, $CM$ --- "
            r"mediana, $\angle DCM=15^\circ$.", "o'tkir burchaklar."),
       r"$\angle DCM=\dfrac{|\angle A-\angle B|}{2}=15^\circ$, demak "
       r"$|\angle A-\angle B|=30^\circ$.",
       r"$\angle A+\angle B=90^\circ$.",
       r"Burchaklar $60^\circ$ va $30^\circ$."], r"$30^\circ$; $60^\circ$"),
107: ([B % (r"$\angle A=15^\circ$, $\angle C=45^\circ$, $BD=BC$.",
            r"$\dfrac{AD}{CD}$."),
       r"$\angle B=120^\circ$; $BD=BC$ bo'lgani uchun "
       r"$\angle BDC=\angle BCD=30^\circ$.",
       r"$\angle ADC=150^\circ$, $ADC$ uchburchakda "
       r"$\angle ACD=15^\circ=\angle A$.",
       r"Demak $AD=CD$ va nisbat $1$ ga teng."], r"$1$"),
108: ([B % (r"$AD$ --- mediana, $BD=DK$, $\angle ABK=10^\circ$, "
            r"$\angle ACK=25^\circ$.", r"$\angle BAC$."),
       r"$BD=DC=DK$, demak $K$ diametri $BC$ bo'lgan aylanada: "
       r"$\angle BKC=90^\circ$.",
       r"$\angle KBC+\angle KCB=90^\circ$.",
       r"$\angle BAC=180^\circ-(10^\circ+25^\circ)-90^\circ=55^\circ$."],
      r"$55^\circ$"),
109: ([B % (r"muntazam $ABC$, $BD=DE=EC=4$, $FC=8$.",
            r"$\angle AEF+\angle ADF$."),
       r"Tomon $12$, $AF=4$.",
       r"Koordinatalar bilan hisoblanganda "
       r"$\angle AEF\approx 10{,}9^\circ$, "
       r"$\angle ADF\approx 19{,}1^\circ$.",
       r"Yig'indisi aniq $30^\circ$."], r"$30^\circ$"),
110: ([B % (r"$\angle B=105^\circ$, $\angle C=30^\circ$, $AD$ --- "
            r"mediana.", r"$\angle DAB$."),
       r"$\angle BAC=45^\circ$.",
       r"$D$ --- $BC$ o'rtasi; hisob $\angle DAB=30^\circ$ ni beradi."],
      r"$30^\circ$"),
}


def asldan_oqi():
    """Ko'chirmadan (raqam, matn, chizma) larni oladi."""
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
            c = re.search(r"\\chizma\{(\\[a-zA-Z]+(?:\{[^{}]*\})+)\}", tana)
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
            kalit = "idcgeo-b3-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 3-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 3-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        # Eski, chizmasi so'z bilan tasvirlangan qatorlar hujjatga tushmasin.
        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 21 AND 38 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b3-%')",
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
    p = argparse.ArgumentParser(description="IDC 3-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b3kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
