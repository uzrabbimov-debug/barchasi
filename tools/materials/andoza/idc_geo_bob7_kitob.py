# -*- coding: utf-8 -*-
"""IDC "Geometriya" 7-bobining 90 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_7-mavzu_asl.tex` dan o'qiladi
(80--93-betlar, 90/90 masala, 66 chizma). Javoblar kitobning
93-betidagi kalit bilan `idc_sifat.py --bob 7` orqali solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob7_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob7_kitob.py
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
       "IDC_geometriya_7-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-236.json"

SUBTOPIC = 161
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 7-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"
P = "Pifagor teoremasi bo'yicha:"

USUL = {}
for _n in (11, 12, 13, 14, 15, 16, 17, 18, 51, 54, 65, 67):
    USUL[_n] = 1
for _n in (31, 32, 33, 34, 71):
    USUL[_n] = 2
for _n in (41, 42, 43, 44, 72, 73, 77, 78):
    USUL[_n] = 3
for _n in (1, 2, 3, 4, 9, 10, 66):
    USUL[_n] = 4
for _n in (26, 27, 28, 29, 30, 69, 70, 76):
    USUL[_n] = 5
for _n in (21, 22, 23, 24, 25, 68, 75):
    USUL[_n] = 6
for _n in (19, 20, 52, 53):
    USUL[_n] = 7
for _n in (56, 57, 58, 59):
    USUL[_n] = 10
for _n in (45, 46, 49, 50, 84, 87):
    USUL[_n] = 11
for _n in (47, 48):
    USUL[_n] = 12
for _n in (60, 61, 62, 63, 64):
    USUL[_n] = 13
for _n in (5, 6, 7, 8, 37, 38, 39, 40, 81, 82):
    USUL[_n] = 14
USUL[83] = 15
for _n in (85, 88):
    USUL[_n] = 16
for _n in (89, 90):
    USUL[_n] = 17
for _n in (35, 36, 55, 74, 79):
    USUL[_n] = 18
USUL[86] = 19
USUL[80] = 20

BALL = {}
for _n in range(1, 91):
    if _n <= 30:
        BALL[_n] = 1
    elif _n <= 64:
        BALL[_n] = 2
    elif _n <= 80:
        BALL[_n] = 3
    elif _n <= 86:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

# Kitob kalitida xato bo'lgan masalalar: sifat darvozasi ularni
# jimgina o'tkazib yubormasligi uchun sabab bilan qayd etiladi.
KALIT_XATO = {
    40: "Kitobda 16/3 berilgan -- bu BE kesma uzunligi, yuza emas. "
        "Xuddi shu tuzilishdagi 39-masalada kitob yuzani hisoblaydi. "
        "To'g'ri javob: S(BDE) = (1/2)*BE*DE = 32/3.",
}

Y = "Yuza formulasi:"

YECHIMLAR = {
1: ([B % (r"$CD=8$, $DE=20$, $D$ da to'g'ri burchak.", r"$S(CDE)$."),
     Y + r" $S=\tfrac12\cdot CD\cdot DE$.",
     r"$S=\tfrac12\cdot8\cdot20=80$."], r"$80$"),
2: ([B % (r"$CE=41$, $DE=9$.", r"$S(CDE)$."),
     r"$CD=\sqrt{41^2-9^2}=\sqrt{1600}=40$.",
     r"$S=\tfrac12\cdot40\cdot9=180$."], r"$180$"),
3: ([B % (r"$CD=8$, $CE=16$.", r"$S(CDE)$."),
     r"$DE=\sqrt{256-64}=8\sqrt3$.",
     r"$S=\tfrac12\cdot8\cdot8\sqrt3=32\sqrt3$."], r"$32\sqrt3$"),
4: ([B % (r"$AC=2x-8$, $AB=16$, $BC=2x$, $A$ da to'g'ri burchak.",
          r"$S(ABC)$."),
     r"$(2x-8)^2+16^2=(2x)^2$: $-32x+64+256=0$, $x=10$.",
     r"$AC=12$, $S=\tfrac12\cdot12\cdot16=96$."], r"$96$"),
5: ([B % (r"$BC=13$, $AD=6$ ($AD$ --- gipotenuzaga balandlik).",
          r"$S(ABC)$."),
     r"$S=\tfrac12\cdot BC\cdot AD$.",
     r"$S=\tfrac12\cdot13\cdot6=39$."], r"$39$"),
6: ([B % (r"$CD=8$, $DB=18$.", r"$S(ABC)$."),
     r"$AD^2=CD\cdot DB=144$, $AD=12$.",
     r"$CB=8+18=26$.",
     r"$S=\tfrac12\cdot26\cdot12=156$."], r"$156$"),
7: ([B % (r"$AD=8$, $BD=16$.", r"$S(ABC)$."),
     r"$AD^2=CD\cdot DB$: $64=16\,CD$, $CD=4$.",
     r"$CB=20$, $S=\tfrac12\cdot20\cdot8=80$."], r"$80$"),
8: ([B % (r"$AD=2x+2$, $CD=16$, $BD=3x+3$.", r"$S(ABC)$."),
     r"$AD^2=CD\cdot DB$: $4(x+1)^2=48(x+1)$, $x+1=12$, $x=11$.",
     r"$AD=24$, $CB=16+36=52$.",
     r"$S=\tfrac12\cdot52\cdot24=624$."], r"$624$"),
9: ([B % (r"$CD=x$, $DE=x+4$, $CE=10$.", r"$S(CDE)$."),
     r"$x^2+(x+4)^2=100$: $x^2+4x-42=0$, demak $x(x+4)=42$.",
     r"$S=\tfrac12\cdot42=21$."], r"$21$"),
10: ([B % (r"$CE=8$, $P(CDE)=18$.", r"$S(CDE)$."),
      r"$CD+DE=18-8=10$ va $CD^2+DE^2=64$.",
      r"$(CD+DE)^2=100=64+2\,CD\cdot DE$, demak $CD\cdot DE=18$.",
      r"$S=\tfrac12\cdot18=9$."], r"$9$"),
11: ([B % (r"$CD=10$, $AB=22$.", r"$S(ABC)$."),
      r"$S=\tfrac12\cdot22\cdot10=110$."], r"$110$"),
12: ([B % (r"$CD=18$, $AB=30$.", r"$S(ABC)$."),
      r"$S=\tfrac12\cdot30\cdot18=270$."], r"$270$"),
13: ([B % (r"$AC=17$, $CD=15$, $BC=25$.", r"$S(ABC)$."),
      r"$AD=\sqrt{289-225}=8$, $DB=\sqrt{625-225}=20$.",
      r"$AB=28$, $S=\tfrac12\cdot28\cdot15=210$."], r"$210$"),
14: ([B % (r"$AB=13$, $BD=12$, $BC=20$.", r"$S(ABC)$."),
      r"$AD=5$, $DC=16$, $AC=21$.",
      r"$S=\tfrac12\cdot21\cdot12=126$."], r"$126$"),
15: ([B % (r"$AD=2$, $CD=5$, $BC=13$.", r"$S(ABC)$."),
      r"$DB=\sqrt{169-25}=12$, $AB=14$.",
      r"$S=\tfrac12\cdot14\cdot5=35$."], r"$35$"),
16: ([B % (r"$AD=9$, $CD=18$, $BC=30$.", r"$S(ABC)$."),
      r"$DB=\sqrt{900-324}=24$, $AB=33$.",
      r"$S=\tfrac12\cdot33\cdot18=297$."], r"$297$"),
17: ([B % (r"$AC=20$, $S(ABC)=100$.", r"$BD$."),
      r"$100=\tfrac12\cdot20\cdot x$.",
      r"$x=10$."], r"$10$"),
18: ([B % (r"$BD=10$, $S(ABC)=120$.", r"$AC$."),
      r"$120=\tfrac12\cdot x\cdot10$.",
      r"$x=24$."], r"$24$"),
19: ([B % (r"$AD=15$, $BD=10$, $CD=25$, $A$ da to'g'ri burchak.",
           r"$S(ABC)$."),
      r"$AC=\sqrt{625-225}=20$, $AB=15+10=25$.",
      r"$S=\tfrac12\cdot25\cdot20=250$."], r"$250$"),
20: ([B % (r"$BC=25$, $CD=17$, $BD=12$.", r"$S(ABC)$."),
      r"$AB^2-AD^2=625-289=336$ va $AB-AD=12$.",
      r"$AB+AD=28$, demak $AB=20$, $AD=8$.",
      r"$AC=\sqrt{289-64}=15$, $S=\tfrac12\cdot20\cdot15=150$."],
     r"$150$"),
21: ([B % (r"$AC=BC$, $CD=8$, $BD=6$.", r"$S(ABC)$."),
      r"$CD$ --- balandlik va mediana: $AB=2\cdot6=12$.",
      r"$S=\tfrac12\cdot12\cdot8=48$."], r"$48$"),
22: ([B % (r"$AC=BC$, $CD=10$, $AD=2x-8$, $BD=x+3$.", r"$S(ABC)$."),
      r"$2x-8=x+3$, $x=11$, $AD=BD=14$.",
      r"$AB=28$, $S=\tfrac12\cdot28\cdot10=140$."], r"$140$"),
23: ([B % (r"$CD=9$, $AD=2x-9$, $BD=x+3$.", r"$S(ABC)$."),
      r"$2x-9=x+3$, $x=12$, $AD=BD=15$.",
      r"$AB=30$, $S=\tfrac12\cdot30\cdot9=135$."], r"$135$"),
24: ([B % (r"$AC=BC=x+18$, $CD=24$, $BD=x$.", r"$S(ABC)$."),
      r"$x^2+576=(x+18)^2$: $36x=252$, $x=7$.",
      r"$AB=14$, $S=\tfrac12\cdot14\cdot24=168$."], r"$168$"),
25: ([B % (r"$AC=BC=15$, $AB=18$.", r"$S(ABC)$."),
      r"$h=\sqrt{225-81}=12$.",
      r"$S=\tfrac12\cdot18\cdot12=108$."], r"$108$"),
26: ([B % (r"muntazam uchburchak, tomoni $6$.", r"$S(ABC)$."),
      r"$S=\dfrac{a^2\sqrt3}{4}=\dfrac{36\sqrt3}{4}=9\sqrt3$."],
     r"$9\sqrt3$"),
27: ([B % (r"muntazam uchburchak, balandligi $12$.", r"$S(ABC)$."),
      r"$h=\dfrac{a\sqrt3}{2}$: $a=\dfrac{24}{\sqrt3}=8\sqrt3$.",
      r"$S=\dfrac{(8\sqrt3)^2\sqrt3}{4}=48\sqrt3$."], r"$48\sqrt3$"),
28: ([B % (r"muntazam uchburchak, $BC=5x-6$, $AB=3x+4$.",
           r"$S(ABC)$."),
      r"$5x-6=3x+4$, $x=5$, tomoni $19$.",
      r"$S=\dfrac{361\sqrt3}{4}$."], r"$\dfrac{361\sqrt3}{4}$"),
29: ([B % (r"muntazam uchburchak, $S=16\sqrt3$.", r"$AB$."),
      r"$\dfrac{a^2\sqrt3}{4}=16\sqrt3$: $a^2=64$.",
      r"$a=8$."], r"$8$"),
30: ([B % (r"teng tomonli uchburchak, $S=25\sqrt3$.", r"$P(ABC)$."),
      r"$a^2=100$, $a=10$.",
      r"$P=30$."], r"$30$"),
31: ([B % (r"$AC=5$, $BC=8$, $\angle ACB=60^\circ$.", r"$S(ABC)$."),
      r"$S=\tfrac12\cdot5\cdot8\cdot\sin60^\circ$.",
      r"$S=10\sqrt3$."], r"$10\sqrt3$"),
32: ([B % (r"$AC=6$, $\angle ACB=45^\circ$, $S=12\sqrt2$.", r"$BC$."),
      r"$12\sqrt2=\tfrac12\cdot6\cdot x\cdot\dfrac{\sqrt2}{2}$.",
      r"$x=8$."], r"$8$"),
33: ([B % (r"$AC=12\sqrt2$, $AB=4$, $\angle BAC=45^\circ$.",
           r"$S(ABC)$."),
      r"$S=\tfrac12\cdot12\sqrt2\cdot4\cdot\dfrac{\sqrt2}{2}=24$."],
     r"$24$"),
34: ([B % (r"$AB=6$, $BC=8$, $\angle CBD=60^\circ$.", r"$S(ABC)$."),
      r"$\angle ABC=180^\circ-60^\circ=120^\circ$.",
      r"$S=\tfrac12\cdot6\cdot8\cdot\sin120^\circ=12\sqrt3$."],
     r"$12\sqrt3$"),
35: ([B % (r"$CE$ mediana, $CE=8$, $BC=10$, "
           r"$\angle ECB=30^\circ$.", r"$S(ABC)$."),
      r"$S(EBC)=\tfrac12\cdot8\cdot10\cdot\sin30^\circ=20$.",
      r"Mediana yuzani teng bo'ladi: $S(ABC)=40$."], r"$40$"),
36: ([B % (r"$CE=4$, $BC=6\sqrt3$, $\angle ECB=60^\circ$.",
           r"$S(ABC)$."),
      r"$S(EBC)=\tfrac12\cdot4\cdot6\sqrt3\cdot\dfrac{\sqrt3}{2}=18$.",
      r"$S(ABC)=36$."], r"$36$"),
37: ([B % (r"$AB=6$, $AC=8$, $BE=5$, $BD=12$.", r"$S(BED)$."),
      r"$BC=10$, $\sin\angle ABC=\dfrac{8}{10}$.",
      r"$\angle EBD$ va $\angle ABC$ vertikal, sinuslari teng.",
      r"$S=\tfrac12\cdot5\cdot12\cdot0{,}8=24$."], r"$24$"),
38: ([B % (r"$AB=5$, $BC=13$, $BE=4$, $BD=26$.", r"$S(BED)$."),
      r"$AC=12$, $\sin\angle ABC=\dfrac{12}{13}$.",
      r"$S=\tfrac12\cdot4\cdot26\cdot\dfrac{12}{13}=48$."], r"$48$"),
39: ([B % (r"$BC=24$, $BD=9$, $DE=3$.", r"$S(ABC)$."),
      r"$\angle ABC+\angle DBE=90^\circ$, demak $ABC$ va $EDB$ "
      r"o'xshash.",
      r"$DE:AB=BD:BC$: $AB=\dfrac{3\cdot24}{9}=8$.",
      r"$AC=\sqrt{576-64}=16\sqrt2$, "
      r"$S=\tfrac12\cdot8\cdot16\sqrt2=64\sqrt2$."], r"$64\sqrt2$"),
40: ([B % (r"$BC=25$, $AB=15$, $DE=4$.", r"$S(BDE)$."),
      r"$AC=20$; $ABC$ va $EDB$ o'xshash, koeffitsiyent "
      r"$k=\dfrac{DE}{AB}=\dfrac{4}{15}$.",
      r"$BE=AC\cdot k=\dfrac{16}{3}$.",
      r"$S=\tfrac12\cdot\dfrac{16}{3}\cdot4=\dfrac{32}{3}$."],
     r"$\dfrac{32}{3}$"),
41: ([B % (r"$AB=8$, $BC=10$, $AC=12$.", r"$S(ABC)$."),
      r"Geron: $p=15$.",
      r"$S=\sqrt{15\cdot7\cdot5\cdot3}=15\sqrt7$."], r"$15\sqrt7$"),
42: ([B % (r"$AB=9$, $BC=11$, $AC=12$.", r"$S(ABC)$."),
      r"$p=16$, $S=\sqrt{16\cdot7\cdot5\cdot4}=8\sqrt{35}$."],
     r"$8\sqrt{35}$"),
43: ([B % (r"$AB=5$, $AC=7$, $BC=3\sqrt2$.", r"$S(ABC)$."),
      r"$\cos A=\dfrac{25+49-18}{70}=0{,}8$, $\sin A=0{,}6$.",
      r"$S=\tfrac12\cdot5\cdot7\cdot0{,}6=\dfrac{21}{2}$."],
     r"$\dfrac{21}{2}$"),
44: ([B % (r"$AB=5$, $AC=8$, $BC=\sqrt{41}$.", r"$S(ABC)$."),
      r"$\cos A=\dfrac{25+64-41}{80}=0{,}6$, $\sin A=0{,}8$.",
      r"$S=\tfrac12\cdot5\cdot8\cdot0{,}8=16$."], r"$16$"),
45: ([B % (r"$AB=10$, $AC=14$, $BD=9$ mediana.", r"$S(ABD)$."),
      r"$AD=7$; $ABD$ tomonlari $10$, $7$, $9$.",
      r"$p=13$, $S=\sqrt{13\cdot3\cdot6\cdot4}=6\sqrt{26}$."],
     r"$6\sqrt{26}$"),
46: ([B % (r"$BD=7$ mediana, $AC=18$, $BC=8$.", r"$S(BDC)$."),
      r"$DC=9$; tomonlari $7$, $9$, $8$.",
      r"$p=12$, $S=\sqrt{12\cdot5\cdot3\cdot4}=12\sqrt5$."],
     r"$12\sqrt5$"),
47: ([B % (r"$DE$ o'rta chiziq, $BD=2$, $DE=3$, $BE=4$.",
           r"$S(ABC)$."),
      r"$S(BDE)$: $p=4{,}5$, "
      r"$S=\sqrt{4{,}5\cdot2{,}5\cdot1{,}5\cdot0{,}5}"
      r"=\dfrac{3\sqrt{15}}{4}$.",
      r"$S(ABC)=4\,S(BDE)=3\sqrt{15}$."], r"$3\sqrt{15}$"),
48: ([B % (r"$DE$ o'rta chiziq, $AD=6$, $DE=7$, $CE=8$.",
           r"$S(ABC)$."),
      r"$BD=6$, $BE=8$; $S(BDE)$: $p=10{,}5$, "
      r"$S=\dfrac{21\sqrt{15}}{4}$.",
      r"$S(ABC)=4\,S(BDE)=21\sqrt{15}$."], r"$21\sqrt{15}$"),
49: ([B % (r"$AB=10$, $BD=4$ mediana, $BC=6$.", r"$S(ABC)$."),
      r"$AC^2=2AB^2+2BC^2-4BD^2=200+72-64=208$.",
      r"$AC=4\sqrt{13}$; Geron bo'yicha $S=24$."], r"$24$"),
50: ([B % (r"$AB=13$, $BD=7$ mediana, $BC=15$.", r"$S(ABC)$."),
      r"$AC^2=338+450-196=592$.",
      r"Geron bo'yicha $S=84$."], r"$84$"),
51: ([B % (r"$CD=8$, $AB=10$, $D$ da to'g'ri burchak.", r"$S(ABC)$."),
      r"$CD$ --- $AB$ ga tushirilgan balandlik (davomida).",
      r"$S=\tfrac12\cdot10\cdot8=40$."], r"$40$"),
52: ([B % (r"$AC=18$, $BD=12$, $\angle BAC=30^\circ$.", r"$S(BCD)$."),
      r"$C$ dan $AB$ gacha masofa: $h=18\sin30^\circ=9$.",
      r"$S=\tfrac12\cdot12\cdot9=54$."], r"$54$"),
53: ([B % (r"$AC=20$, $BD=10$, $\angle BAC=45^\circ$.", r"$S(BCD)$."),
      r"$h=20\sin45^\circ=10\sqrt2$.",
      r"$S=\tfrac12\cdot10\cdot10\sqrt2=50\sqrt2$."], r"$50\sqrt2$"),
54: ([B % (r"$CD=x$, $AB=x+2$, $S(ABC)=60$.", "$x$."),
      r"$\tfrac12(x+2)x=60$: $x^2+2x-120=0$.",
      r"$x=10$."], r"$10$"),
55: ([B % (r"$AB=BD=15$, $AD=24$, $CD=6$.", r"$S(ABC)$."),
      r"$ABD$ teng yonli: $h=\sqrt{225-144}=9$.",
      r"$AC=24+6=30$, $S=\tfrac12\cdot30\cdot9=135$."], r"$135$"),
56: ([B % (r"$AD=3$, $BD=12$, $S(ACD)=30$.", r"$S(BCD)$."),
      r"Balandligi umumiy: yuzalar asoslarga proporsional.",
      r"$S(BCD)=30\cdot\dfrac{12}{3}=120$."], r"$120$"),
57: ([B % (r"$BD=18$, $S(ACD)=12$, $S(BCD)=27$.", r"$AD$."),
      r"$\dfrac{x}{18}=\dfrac{12}{27}$.",
      r"$x=8$."], r"$8$"),
58: ([B % (r"$AD=x+2$, $BD=3x+4$, $S(ACD)=6$, $S(BCD)=15$.", "$x$."),
      r"$\dfrac{x+2}{3x+4}=\dfrac{6}{15}=\dfrac25$.",
      r"$5x+10=6x+8$, $x=2$."], r"$2$"),
59: ([B % (r"$AD=3$, $DE=6$, $EB=3$, $S(ADC)=6$.", "$2x+3y$."),
      r"Yuzalar asoslarga proporsional: "
      r"$\dfrac{6}{3}=\dfrac{x}{6}=\dfrac{y}{3}$.",
      r"$x=12$, $y=6$.",
      r"$2x+3y=24+18=42$."], r"$42$"),
60: ([B % (r"$AE=6$, $DE=5$, $BE=4$, $CE=3$, $S(ADE)=10$.",
           r"$S(BEC)$."),
      r"Vertikal burchaklar teng: "
      r"$\dfrac{S(BEC)}{S(ADE)}=\dfrac{BE\cdot CE}{AE\cdot DE}$.",
      r"$S=10\cdot\dfrac{12}{30}=4$."], r"$4$"),
61: ([B % (r"$AE=8$, $DE=6$, $BE=5$, $EC=4$, $S(BEC)=10$.",
           r"$S(ADE)$."),
      r"$S(ADE)=10\cdot\dfrac{8\cdot6}{5\cdot4}=24$."], r"$24$"),
62: ([B % (r"$AE=9$, $DE=6$, $CE=4$, $S(ADE)=2S(BEC)$.", r"$BE$."),
      r"$\dfrac{9\cdot6}{x\cdot4}=2$: $54=8x$.",
      r"$x=\dfrac{27}{4}$."], r"$\dfrac{27}{4}$"),
63: ([B % (r"$BD=6$, $BE=4$, $AD=4$, $EC=8$.",
           r"$S(BDE):S(ABC)$."),
      r"Umumiy $B$ burchagi: "
      r"$\dfrac{S(BDE)}{S(ABC)}=\dfrac{BD\cdot BE}{BA\cdot BC}$.",
      r"$=\dfrac{24}{10\cdot12}=\dfrac15$."], r"$1:5$"),
64: ([B % (r"$BD=7$, $BE=4$, $AD=4$, $EC=10$, $S(BDE)=8$.",
           r"$S(ADEC)$."),
      r"$\dfrac{S(ABC)}{S(BDE)}=\dfrac{11\cdot14}{7\cdot4}=5{,}5$.",
      r"$S(ABC)=44$, $S(ADEC)=44-8=36$."], r"$36$"),
65: ([B % (r"katetlari $6$ va $4$.", "yuza."),
      r"$S=\tfrac12\cdot6\cdot4=12$."], r"$12$"),
66: ([B % (r"gipotenuza $15$, unga balandlik $8$.", "yuza."),
      r"$S=\tfrac12\cdot15\cdot8=60$."], r"$60$"),
67: ([B % (r"$AC=10$, balandligi $8$.", "yuza."),
      r"$S=\tfrac12\cdot10\cdot8=40$."], r"$40$"),
68: ([B % (r"teng yonli, yon tomoni $10$, asosga balandlik $6$.",
           "yuza."),
      r"Asosning yarmi $\sqrt{100-36}=8$, asos $16$.",
      r"$S=\tfrac12\cdot16\cdot6=48$."], r"$48$"),
69: ([B % (r"muntazam uchburchak, tomoni $6$.", "yuza."),
      r"$S=\dfrac{36\sqrt3}{4}=9\sqrt3$."], r"$9\sqrt3$"),
70: ([B % (r"muntazam uchburchak, balandligi $8$.", "yuza."),
      r"$a=\dfrac{16}{\sqrt3}$.",
      r"$S=\tfrac12\cdot a\cdot8=\dfrac{64}{\sqrt3}$."],
     r"$\dfrac{64}{\sqrt3}$"),
71: ([B % (r"$AB=6$, $BC=8$, $\angle ABC=30^\circ$.", "yuza."),
      r"$S=\tfrac12\cdot6\cdot8\cdot0{,}5=12$."], r"$12$"),
72: ([B % (r"tomonlari $10$, $17$, $21$.", "yuza."),
      r"$p=24$, $S=\sqrt{24\cdot14\cdot7\cdot3}=84$."], r"$84$"),
73: ([B % (r"tomonlari $13$, $20$, $21$.", "yuza."),
      r"$p=27$, $S=\sqrt{27\cdot14\cdot7\cdot6}=126$."], r"$126$"),
74: ([B % (r"$AD$ mediana $AB$ ga perpendikulyar, $AD=6$, $BC=20$.",
           "yuza."),
      r"$BD=10$, $AB=\sqrt{100-36}=8$.",
      r"$S(ABD)=\tfrac12\cdot8\cdot6=24$, $S(ABC)=48$."], r"$48$"),
75: ([B % (r"teng yonli; yon tomonga balandlik uni $6$ va $9$ ga "
           r"ajratadi.", "yuza."),
      r"Yon tomon $15$; balandlik $\sqrt{225-81}=12$.",
      r"$S=\tfrac12\cdot15\cdot12=90$."], r"$90$"),
76: ([B % (r"katetlari $3\sqrt3$ va $12$.",
           "tengdosh muntazam uchburchak balandligi."),
      r"$S=\tfrac12\cdot3\sqrt3\cdot12=18\sqrt3$.",
      r"$\dfrac{a^2\sqrt3}{4}=18\sqrt3$: $a=6\sqrt2$.",
      r"$h=\dfrac{a\sqrt3}{2}=3\sqrt6$."], r"$3\sqrt6$"),
77: ([B % (r"o'tkir burchakli, $S=32$, $AB=10$, $AC=8$.", r"$BC$."),
      r"$\sin A=\dfrac{2S}{AB\cdot AC}=0{,}8$, $\cos A=0{,}6$.",
      r"$BC^2=100+64-96=68$, $BC=2\sqrt{17}$."], r"$2\sqrt{17}$"),
78: ([B % (r"tomonlari $10$, $17$, $21$.", "eng katta balandlik."),
      r"$S=84$; eng katta balandlik eng kichik tomonga tushadi.",
      r"$h=\dfrac{2\cdot84}{10}=16{,}8$."], r"$16{,}8$"),
79: ([B % (r"$BM$ mediana $AB$ bilan $45^\circ$, $BC$ bilan "
           r"$30^\circ$, $BC=12\sqrt2$.", r"$BA$."),
      r"$AM=MC$, demak $S(ABM)=S(MBC)$.",
      r"$\tfrac12 BA\cdot BM\sin45^\circ=\tfrac12 BC\cdot BM"
      r"\sin30^\circ$.",
      r"$BA=\dfrac{12\sqrt2\cdot0{,}5}{\frac{\sqrt2}{2}}=12$."],
     r"$12$"),
80: ([B % (r"to'g'ri burchakli, $P=48$, $S=96$.", "tomonlar."),
      r"$ab=192$ va $a+b+c=48$.",
      r"$(48-c)^2=c^2+384$: $c=20$.",
      r"$a+b=28$, $ab=192$: $a=12$, $b=16$."], r"$12;16;20$"),
81: ([B % (r"$AC=13$, $AD=12$, $BC=26$, $AC\perp BC$, "
           r"$AD\perp DC$.", r"$S(ADB)$."),
      r"$CD=\sqrt{169-144}=5$.",
      r"$C(0;0)$, $A(0;13)$, $B(26;0)$ deb olsak $D$ ning "
      r"koordinatalari $\left(\dfrac{60}{13};\dfrac{25}{13}\right)$.",
      r"$S(ADB)=\tfrac12\left|13\cdot26-\dfrac{60}{13}\cdot13\right|"
      r"=114$."], r"$114$"),
82: ([B % (r"$AC=15$, $CD=9$, $BC=20$, $AC\perp BC$, "
           r"$AD\perp DC$.", r"$S(ADB)$."),
      r"$AD=\sqrt{225-81}=12$.",
      r"$D$ ning koordinatalari $(7{,}2;\,9{,}6)$ "
      r"($C$ boshda, $A(0;15)$, $B(20;0)$).",
      r"$S(ADB)=42$."], r"$42$"),
83: ([B % (r"$AB=25$, $BC=17$, $AC=28$; $M$ dan $AB$ va $AC$ gacha "
           r"$4$ va $5$.", r"$M$ dan $BC$ gacha masofa."),
      r"$p=35$, $S=\sqrt{35\cdot10\cdot18\cdot7}=210$.",
      r"$\tfrac12\cdot25\cdot4+\tfrac12\cdot28\cdot5"
      r"+\tfrac12\cdot17\cdot d=210$.",
      r"$50+70+8{,}5d=210$, $d=\dfrac{180}{17}$."],
     r"$\dfrac{180}{17}$"),
84: ([B % (r"$AD=DE=EB$, $M$ --- $AC$ o'rtasi, $S(ABC)=48$.",
           r"$S(MDE)$."),
      r"$DE=\dfrac{AB}{3}$, $M$ dan $AB$ gacha masofa balandlikning "
      r"yarmi.",
      r"$S(MDE)=\dfrac16\,S(ABC)=8$."], r"$8$"),
85: ([B % (r"$AD=DE=EB$, $AP:PQ:QC=2:2:1$, $S(ABC)=S$.",
           r"$S(DEQP)$."),
      r"$S(AEQ)=\dfrac23\cdot\dfrac45\,S=\dfrac{8}{15}S$.",
      r"$S(ADP)=\dfrac13\cdot\dfrac25\,S=\dfrac{2}{15}S$.",
      r"$S(DEQP)=\dfrac{8}{15}S-\dfrac{2}{15}S=\dfrac{2S}{5}$."],
     r"$\dfrac{2S}{5}$"),
86: ([B % (r"$AB=26$, $BC=17$, $AC=25$; $BC$ ga kvadrat yasalgan.",
           r"$S(ADE)$."),
      r"$p=34$, $S(ABC)=\sqrt{34\cdot8\cdot17\cdot9}=204$.",
      r"$A$ dan $BC$ gacha masofa $\dfrac{2\cdot204}{17}=24$.",
      r"$DE\parallel BC$ va undan $17$ uzoqlikda: "
      r"$A$ dan $DE$ gacha $24-17=7$.",
      r"$S(ADE)=\tfrac12\cdot17\cdot7=\dfrac{119}{2}$."],
     r"$\dfrac{119}{2}$"),
87: ([B % (r"$S(ABC)=12$; $BM\perp$ ($C$ dan chiqqan bissektrisa).",
           r"$S(AMC)$."),
      r"$BM$ ni davom ettirsak $CB$ tomon $CB'$ ga aks etadi va "
      r"$M$ --- $BB'$ ning o'rtasi.",
      r"$S(AMC)=\tfrac12\,S(ABC)=6$."], r"$6$"),
88: ([B % (r"$AB:AC=4:3$, $BD=DE=EC$, $\angle BAC=60^\circ$.",
           r"$S(ADE):S(ABC)$."),
      r"$AB=4t$, $AC=3t$, $BD=DE=EC=m$; "
      r"$AD=4t-m$, $AE=3t-m$.",
      r"$DE^2=AD^2+AE^2-AD\cdot AE$ dan $AE=\dfrac{8t}{7}$, "
      r"$AD=\dfrac{15t}{7}$.",
      r"Nisbat $=\dfrac{AD\cdot AE}{4t\cdot3t}=\dfrac{10}{49}$."],
     r"$\dfrac{10}{49}$"),
89: ([B % (r"balandliklari $2$, $4$, $5$.", "mavjudmi."),
      r"Tomonlar balandliklarga teskari proporsional: "
      r"$a:b:c=\dfrac12:\dfrac14:\dfrac15=10:5:4$.",
      r"$5+4=9<10$ --- uchburchak tengsizligi buziladi.",
      r"Bunday uchburchak yo'q."], r"yo'q"),
90: ([B % (r"$P>1000$, $S<\dfrac{1}{1000}$.", "mavjudmi."),
      r"Juda \"yassi\" uchburchak olamiz: tomonlari $500$, $500$ va "
      r"$1000-\varepsilon$.",
      r"Balandlikni yetarlicha kichik qilib, yuzani xohlagancha "
      r"kichraytirish mumkin.",
      r"Demak bunday uchburchak mavjud."], r"ha"),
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
            kalit = "idcgeo-b7-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 7-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 7-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 80 AND 93 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b7-%')",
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
                                + "_b7kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
