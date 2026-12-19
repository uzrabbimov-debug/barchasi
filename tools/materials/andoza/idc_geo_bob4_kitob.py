# -*- coding: utf-8 -*-
"""IDC "Geometriya" 4-bobining 76 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_4-mavzu_asl.tex` dan o'qiladi
(39--49-betlar, 76/76 masala, 51 chizma). Yechimlarning javobi kitobning
49-betidagi JAVOBLAR kaliti bilan `idc_sifat.py --bob 4` orqali
mashinada solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob4_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob4_kitob.py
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
       "IDC_geometriya_4-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-233.json"

SUBTOPIC = 156
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 4-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in range(1, 11):
    USUL[_n] = 4
USUL[11] = USUL[12] = 6
for _n in (13, 14, 15, 16, 58, 59):
    USUL[_n] = 2
for _n in (17, 18, 19, 20, 21, 22, 23):
    USUL[_n] = 9
for _n in (24, 25, 26):
    USUL[_n] = 15
for _n in (27, 28, 29, 30, 31):
    USUL[_n] = 13
for _n in (32, 33, 34):
    USUL[_n] = 14
for _n in (35, 36, 37, 38):
    USUL[_n] = 16
for _n in (39, 40):
    USUL[_n] = 10
for _n in (41, 42, 43, 44, 45, 46):
    USUL[_n] = 17
for _n in (47, 48, 49, 50, 51):
    USUL[_n] = 11
for _n in (52, 53):
    USUL[_n] = 3
for _n in (54, 55):
    USUL[_n] = 1
for _n in (56, 57, 72, 73):
    USUL[_n] = 18
for _n in (60, 61, 70, 71):
    USUL[_n] = 5
for _n in (62, 63):
    USUL[_n] = 19
for _n in (64, 74):
    USUL[_n] = 20
for _n in (65, 66):
    USUL[_n] = 21
for _n in (67, 68, 69):
    USUL[_n] = 12
for _n in (75, 76):
    USUL[_n] = 22

BALL = {}
for _n in range(1, 77):
    if _n <= 12:
        BALL[_n] = 2
    elif _n <= 31:
        BALL[_n] = 1
    elif _n <= 51:
        BALL[_n] = 2
    elif _n <= 66:
        BALL[_n] = 3
    elif _n <= 71:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

T = "Katta burchak qarshisida katta tomon yotadi."

YECHIMLAR = {
1: ([B % (r"$70^\circ$ va $80^\circ$ burchaklar.", "tomonlar tartibi."),
     r"Uchinchi burchak $180^\circ-70^\circ-80^\circ=30^\circ$.",
     T + r" $a$ --- $30^\circ$, $c$ --- $70^\circ$, $b$ --- $80^\circ$ "
     r"qarshisida.",
     r"$a<c<b$."], r"$a<c<b$"),
2: ([B % (r"$75^\circ$ va $40^\circ$ burchaklar.", "tomonlar tartibi."),
     r"Uchinchi burchak $65^\circ$.",
     r"$a$ --- $40^\circ$, $b$ --- $65^\circ$, $c$ --- $75^\circ$ "
     r"qarshisida.",
     r"$a<b<c$."], r"$a<b<c$"),
3: ([B % (r"chap uchburchakda $85^\circ$ va $40^\circ$, o'ngida "
          r"$70^\circ$ va $44^\circ$.", "tomonlar tartibi."),
     r"Chap uchburchakda burchaklar $85^\circ$, $55^\circ$, $40^\circ$: "
     r"$b<a<c$.",
     r"O'ng uchburchakda burchaklar $70^\circ$, $66^\circ$, $44^\circ$: "
     r"$c<e<d$.",
     r"Umumiy $c$ tomoni orqali: $b<a<c<e<d$."], r"$b<a<c<e<d$"),
4: ([B % (r"$70^\circ$, $60^\circ$, $65^\circ$, $45^\circ$.",
          "tomonlar tartibi."),
     r"Yuqori uchburchakda burchaklar $70^\circ$, $60^\circ$, "
     r"$50^\circ$: $b<a<c$.",
     r"Quyi uchburchakda burchaklar $70^\circ$, $65^\circ$, $45^\circ$: "
     r"$c<d<e$.",
     r"$b<a<c<d<e$."], r"$b<a<c<d<e$"),
5: ([B % (r"chap uchda $30^\circ+30^\circ$, o'ngida $40^\circ+40^\circ$.",
          "tomonlar tartibi."),
     r"Ichki uchburchakda burchaklar $110^\circ$, $40^\circ$, "
     r"$30^\circ$: $e<d<c$.",
     r"Tashqi uchburchakda burchaklar $80^\circ$, $60^\circ$, "
     r"$40^\circ$: $c<b<a$.",
     r"$e<d<c<b<a$."], r"$e<d<c<b<a$"),
6: ([B % (r"chap uchda $30^\circ$ va $40^\circ$, o'ngida $20^\circ$ va "
          r"$60^\circ$.", "tomonlar tartibi."),
     r"Ichki uchburchakda burchaklar $80^\circ$, $60^\circ$, "
     r"$40^\circ$: $e<d<c$.",
     r"Tashqi uchburchakda burchaklar $80^\circ$, $70^\circ$, "
     r"$30^\circ$: $c<b<a$.",
     r"$e<d<c<b<a$."], r"$e<d<c<b<a$"),
7: ([B % (r"$30^\circ$, $35^\circ$, $40^\circ$, $50^\circ$, $95^\circ$.",
          r"$\max\{a,b,c,d,k,e,f\}$."),
     r"Quyi chap uchburchakda burchaklar $105^\circ$, $40^\circ$, "
     r"$35^\circ$: $b<a<c$.",
     r"O'rta uchburchakda burchaklar $100^\circ$, $50^\circ$, "
     r"$30^\circ$: $c<d<e$.",
     r"O'ng uchburchakda $95^\circ$ eng katta burchak, uning "
     r"qarshisidagi $k$ eng katta tomon.",
     r"$b<a<c<d<e<k$, demak eng kattasi $k$."], r"$k$"),
8: ([B % (r"$80^\circ$, $40^\circ$, $86^\circ$, $48^\circ$, $91^\circ$.",
          r"$\max\{a,b,c,d,k,e,m\}$."),
     r"Chap uchburchakda burchaklar $80^\circ$, $60^\circ$, $40^\circ$: "
     r"$b<a<c$.",
     r"O'rta uchburchakda $86^\circ$ eng katta: $c<k$ va $d<k$.",
     r"O'ng uchburchakda burchaklar $91^\circ$, $48^\circ$, $41^\circ$: "
     r"$k<e<f$.",
     r"Demak eng kattasi $f$."], r"$f$"),
9: ([B % (r"$\angle BAC=30^\circ$, $\angle CDE=30^\circ$, "
          r"$\angle DEC=40^\circ$.", "eng qisqa kesma."),
     r"$CDE$ uchburchakda $\angle DCE=110^\circ$, eng kichik burchak "
     r"$30^\circ$, uning qarshisida $EC$ yotadi.",
     r"$E$ nuqta $BC$ da yotgani uchun $EC<BC$.",
     r"$ABC$ da $30^\circ$ eng kichik burchak, $BC$ eng qisqa tomon; "
     r"$EC<BC$, demak eng qisqasi $EC$."], r"$EC$"),
10: ([B % (r"$\angle ABC=60^\circ$, $\angle CED=50^\circ$, "
           r"$\angle CDE=30^\circ$.", "eng qisqa kesma."),
      r"$CDE$ uchburchakda eng kichik burchak $30^\circ$, uning "
      r"qarshisida $EC$.",
      r"$EC<BC$, chunki $E$ nuqta $BC$ da yotadi.",
      r"Demak eng qisqasi $EC$."], r"$EC$"),
11: ([B % (r"tomonlar $8$, $9$, $10$.", "burchaklar tartibi."),
      r"Katta tomon qarshisida katta burchak yotadi.",
      r"$\alpha$ --- $10$, $\beta$ --- $9$, $\gamma$ --- $8$ "
      r"qarshisida.",
      r"$\gamma<\beta<\alpha$."], r"$\gamma<\beta<\alpha$"),
12: ([B % (r"tomonlar $10$, $12$, $14$.", "burchaklar tartibi."),
      r"$\gamma$ --- $14$, $\beta$ --- $12$, $\alpha$ --- $10$ "
      r"qarshisida.",
      r"$\alpha<\beta<\gamma$."], r"$\alpha<\beta<\gamma$"),
13: ([B % (r"tomonlar $6$, $10$, $x$.", "$x$ oralig'i."),
      r"$|10-6|<x<10+6$.",
      r"$4<x<16$."], r"$4<x<16$"),
14: ([B % (r"tomonlar $8$, $15$, $x$.", "$x$ oralig'i."),
      r"$|15-8|<x<15+8$.",
      r"$7<x<23$."], r"$7<x<23$"),
15: ([B % (r"tomonlar $6$, $8$, $2x+2$.", "$x$ oralig'i."),
      r"$2<2x+2<14$.",
      r"$0<x<6$."], r"$0<x<6$"),
16: ([B % (r"tomonlar $6x$, $4x$, $14$.", "$x$ oralig'i."),
      r"$|6x-4x|<14<6x+4x$: $2x<14$ va $10x>14$.",
      r"$x<7$ va $x>1{,}4$.",
      r"$1{,}4<x<7$."], r"$1{,}4<x<7$"),
17: ([B % (r"yuqori uchburchakda $6$, $8$; quyisida $10$, $14$; "
           r"diagonal $x$.", "$x$ oralig'i."),
      r"Yuqori uchburchak: $2<x<14$.",
      r"Quyi uchburchak: $4<x<24$.",
      r"Kesishmasi: $4<x<14$."], r"$4<x<14$"),
18: ([B % (r"$7$, $10$ va $9$, $13$; diagonal $2x-1$.", "$x$ oralig'i."),
      r"Yuqori: $3<2x-1<17$, ya'ni $2<x<9$.",
      r"Quyi: $4<2x-1<22$, ya'ni $2{,}5<x<11{,}5$.",
      r"Kesishmasi: $2{,}5<x<9$."], r"$2{,}5<x<9$"),
19: ([B % (r"$5$, $x+4$ va $6$, $2x+2$; diagonal $8$.", "$x$ oralig'i."),
      r"Yuqori uchburchak: $|x+4-5|<8$ va $x+4+5>8$, ya'ni $x<9$ va "
      r"$x>-1$.",
      r"Quyi uchburchak: $|2x+2-6|<8$ va $2x+2+6>8$, ya'ni $x<6$ va "
      r"$x>0$.",
      r"$0<x<6$."], r"$0<x<6$"),
20: ([B % (r"$AC=8$, $CB=9$, $AD=3$, $DB=5$, $AB=x$.", "$x$ oralig'i."),
      r"$ABD$ uchburchak: $2<x<8$.",
      r"$ABC$ uchburchak: $1<x<17$.",
      r"Kesishmasi: $2<x<8$."], r"$2<x<8$"),
21: ([B % (r"$AC=5$, $CB=7$, $AD=2$, $DB=3$, $AB=x$.", "$x$ oralig'i."),
      r"$ABD$: $1<x<5$; $ABC$: $2<x<12$.",
      r"Kesishmasi: $2<x<5$."], r"$2<x<5$"),
22: ([B % (r"to'rtburchak tomonlari $9$, $8$, $10$, $x$.",
           "$x$ oralig'i."),
      r"To'rtburchakda har bir tomon qolgan uchtasining yig'indisidan "
      r"kichik: $x<9+8+10=27$.",
      r"Uzunlik musbat, demak $0<x<27$."], r"$0<x<27$"),
23: ([B % (r"tomonlar $x$, $5$, $8$, $10$.", "$x$ oralig'i."),
      r"$x<5+8+10=23$ va $10<x+5+8$.",
      r"$0<x<23$."], r"$0<x<23$"),
24: ([B % (r"$BD$ --- mediana, $AD=6$, $DC=x$.", "$x$."),
      r"Mediana asosi tomonni teng ikkiga bo'ladi.",
      r"$x=6$."], r"$6$"),
25: ([B % (r"$BD$ --- mediana, $AD=18$, $DC=x+2$.", "$x$."),
      r"$x+2=18$.",
      r"$x=16$."], r"$16$"),
26: ([B % (r"$BD$ --- mediana, $AD=3x-9$, $DC=x+3$.", "$x$."),
      r"$3x-9=x+3$, $2x=12$.",
      r"$x=6$."], r"$6$"),
27: ([B % (r"$EF$ --- o'rta chiziq, $EF=6$, $AC=x$.", "$x$."),
      r"O'rta chiziq uchinchi tomonning yarmiga teng.",
      r"$x=2\cdot6=12$."], r"$12$"),
28: ([B % (r"$EF=8$, $AC=x+5$.", "$x$."),
      r"$x+5=2\cdot8=16$.",
      r"$x=11$."], r"$11$"),
29: ([B % (r"$EF=x+1$, $AC=3x-4$.", "$x$."),
      r"$3x-4=2(x+1)$.",
      r"$3x-4=2x+2$, $x=6$."], r"$6$"),
30: ([B % (r"$E$, $F$, $G$ --- tomonlar o'rtalari, $EF=5$, $FG=6$.",
           "$x+y$."),
      r"$EF$ --- $AC$ ga o'rta chiziq: $y=AC=2\cdot5=10$.",
      r"$FG$ --- $AB$ ga o'rta chiziq: $x=AB=2\cdot6=12$.",
      r"$x+y=22$."], r"$22$"),
31: ([B % (r"$EF=6$, $EG=9$, $FG=8$.", "$x+y+z$."),
      r"$x=AB=2\cdot FG=16$, $y=BC=2\cdot EG=18$, "
      r"$z=AC=2\cdot EF=12$.",
      r"$x+y+z=46$."], r"$46$"),
32: ([B % (r"$P(EFD)=25$.", r"$P(ABC)$."),
      r"O'rta chiziqlar uchburchagi perimetri asosiy perimetrning "
      r"yarmiga teng.",
      r"$P(ABC)=2\cdot25=50$."], r"$50$"),
33: ([B % (r"$P(ABC)=64$.", r"$P(EFD)$."),
      r"$P(EFD)=\dfrac{64}{2}=32$."], r"$32$"),
34: ([B % (r"$P(EFD)=2x+10$, $P(ABC)=6x-20$.", "$x$."),
      r"$6x-20=2(2x+10)$.",
      r"$6x-20=4x+20$, $2x=40$, $x=20$."], r"$20$"),
35: ([B % (r"$AB=BC$, $BE$ --- bissektrisa, $AE=5$, $EC=x$.", "$x$."),
      r"Teng yonli uchburchakda asosga tushirilgan bissektrisa "
      r"mediana ham bo'ladi.",
      r"$x=5$."], r"$5$"),
36: ([B % (r"$AB=BC$, $AE=x+3$, $EC=2x-1$.", "$x$."),
      r"$x+3=2x-1$.",
      r"$x=4$."], r"$4$"),
37: ([B % (r"asosdagi burchaklar teng, $BD$ --- balandlik, "
           r"$AD=2x-2$, $DC=8$.", "$x$."),
      r"Teng yonli uchburchakda balandlik asosni teng ikkiga bo'ladi.",
      r"$2x-2=8$, $x=5$."], r"$5$"),
38: ([B % (r"$AD=4x-8$, $DC=3x+6$.", "$x$."),
      r"$4x-8=3x+6$.",
      r"$x=14$."], r"$14$"),
39: ([B % (r"$BD=DC$, $AB=x$, $AD=10$, $AC=12$.", "$x$ oralig'i."),
      r"Mediana uchun: $|AB-AC|<2\cdot AD<AB+AC$.",
      r"$20<x+12$ va $|x-12|<20$.",
      r"$x>8$ va $x<32$: $8<x<32$."], r"$8<x<32$"),
40: ([B % (r"$AE=EB$, $CA=8$, $CE=x$, $CB=10$.", "$x$ oralig'i."),
      r"$|CB-CA|<2x<CA+CB$.",
      r"$2<2x<18$.",
      r"$1<x<9$."], r"$1<x<9$"),
41: ([B % (r"$DF\perp AB$, $AF=FB$, $DC=5$, $CB=9$, $AC=x$.",
           "$x$ oralig'i."),
      r"$DF$ --- $AB$ ning o'rta perpendikulyari, demak $DA=DB=9$.",
      r"$ADC$ uchburchakda $AD=9$, $DC=5$.",
      r"$4<x<14$."], r"$4<x<14$"),
42: ([B % (r"$ED\perp AB$, $AD=DB$, $CA=8$, $CE=4$, $EB=x$.",
           "$x$ oralig'i."),
      r"$ED$ --- $AB$ ning o'rta perpendikulyari, demak $EA=EB=x$.",
      r"$ACE$ uchburchakda $CA=8$, $CE=4$.",
      r"$4<x<12$."], r"$4<x<12$"),
43: ([B % (r"$CF\perp AB$, $CA=6$, $CG=x+2$, $CB=10$.", "$x$ oralig'i."),
      r"Og'ma asosdan uzoqlashgan sari uzayadi: $CA<CG<CB$.",
      r"$6<x+2<10$.",
      r"$4<x<8$."], r"$4<x<8$"),
44: ([B % (r"$CA=8$, $CG=2x+2$, $CB=12$.", "$x$ oralig'i."),
      r"$8<2x+2<12$.",
      r"$3<x<5$."], r"$3<x<5$"),
45: ([B % (r"$CA=x$, $CG=2x-3$, $CB=9$.", "$x$ oralig'i."),
      r"$x<2x-3<9$.",
      r"$x>3$ va $x<6$: $3<x<6$."], r"$3<x<6$"),
46: ([B % (r"$CA=x+2$, $CG=3x-4$, $CB=11$.", "$x$ oralig'i."),
      r"$x+2<3x-4<11$.",
      r"$2x>6$ va $3x<15$: $3<x<5$."], r"$3<x<5$"),
47: ([B % (r"$P(ABD)=10$, $P(BDC)=18$, $P(ABC)=24$.", r"$BD$."),
      r"$P(ABD)+P(BDC)=P(ABC)+2\cdot BD$.",
      r"$10+18=24+2BD$, $2BD=4$.",
      r"$BD=2$."], r"$2$"),
48: ([B % (r"$P(ABD)=20$, $P(BDC)=24$, $BD=6$.", r"$P(ABC)$."),
      r"$P(ABC)=20+24-2\cdot6=32$."], r"$32$"),
49: ([B % (r"$AB=BC$, $P(ABD)=30$, $P(BDC)=24$.", r"$AC$."),
      r"$P(ABD)-P(BDC)=(AB+AD)-(BC+CD)$.",
      r"$AB=BC$ bo'lgani uchun ayirma $AD-CD=AC$ ga teng.",
      r"$AC=30-24=6$."], r"$6$"),
50: ([B % (r"$AB=BC$, $P(ABD)=40$, $P(BDC)=30$, $AC=2x$.", "$x$."),
      r"$AC=40-30=10$.",
      r"$2x=10$, $x=5$."], r"$5$"),
51: ([B % (r"$AB=BC$, $P(BDC)=25$, $AC=5$.", r"$P(ABD)$."),
      r"$P(ABD)=P(BDC)+AC$.",
      r"$P(ABD)=25+5=30$."], r"$30$"),
52: ([B % (r"tomonlar $8$, $12$, $x$ (natural).", "$x$ lar soni."),
      r"$4<x<20$.",
      r"$x\in\{5,6,\ldots,19\}$ --- $15$ ta."], r"$15$ ta"),
53: ([B % (r"tomonlar $8{,}2$; $12{,}5$; $x$ (natural).",
           "$x$ lar soni."),
      r"$4{,}3<x<20{,}7$.",
      r"$x\in\{5,6,\ldots,20\}$ --- $16$ ta."], r"$16$ ta"),
54: ([B % (r"kesmalar $5$; $9$; $13$; $17$; $21$.",
           "turli tomonli uchburchaklar soni."),
      r"Har uchtalikni tekshiramiz: uchtasining eng kattasi qolgan "
      r"ikkisining yig'indisidan kichik bo'lishi kerak.",
      r"Mos keladiganlari: $(5,9,13)$, $(5,13,17)$, $(5,17,21)$, "
      r"$(9,13,17)$, $(9,13,21)$, $(9,17,21)$, $(13,17,21)$.",
      r"Jami $7$ ta."], r"$7$ ta"),
55: ([B % (r"kesmalar $6$; $10$; $15$; $18$; $22$.", "uchburchaklar soni."),
      r"Mos keladiganlari: $(6,10,15)$, $(6,15,18)$, $(6,18,22)$, "
      r"$(10,15,18)$, $(10,15,22)$, $(10,18,22)$, $(15,18,22)$.",
      r"Jami $7$ ta."], r"$7$ ta"),
56: ([B % (r"tomonlar $10+a$, $20-2a$, $3a+1$.", r"$a$ oralig'i."),
      r"$(10+a)+(20-2a)>3a+1$: $a<\dfrac{29}{4}$.",
      r"$(10+a)+(3a+1)>20-2a$: $a>\dfrac{3}{2}$.",
      r"Uchinchi tengsizlik doim o'rinli.",
      r"$a\in\left(\dfrac{3}{2};\dfrac{29}{4}\right)$."],
     r"$a\in\left(\dfrac{3}{2};\dfrac{29}{4}\right)$"),
57: ([B % (r"tomonlar $7-2a$, $3+a$, $15-5a$.", r"$a$ oralig'i."),
      r"$(7-2a)+(3+a)>15-5a$: $a>\dfrac{5}{4}$.",
      r"$(7-2a)+(15-5a)>3+a$: $a<\dfrac{19}{8}$.",
      r"$a\in\left(\dfrac{5}{4};\dfrac{19}{8}\right)$."],
     r"$a\in\left(\dfrac{5}{4};\dfrac{19}{8}\right)$"),
58: ([B % (r"eng katta tomon qolganlaridan $6$ va $3$ ga katta.",
           "eng kichik tomonning eng kichik butun qiymati."),
      r"Tomonlar $x$, $x+3$, $x+6$.",
      r"$x+(x+3)>x+6$: $x>3$.",
      r"Eng kichik butun qiymat $4$."], r"$4$"),
59: ([B % (r"eng kichik tomon qolganlaridan $18$ va $6$ ga kichik.",
           "eng kichik butun qiymat."),
      r"Tomonlar $x$, $x+6$, $x+18$.",
      r"$x+(x+6)>x+18$: $x>12$.",
      r"Eng kichik butun qiymat $13$."], r"$13$"),
60: ([B % (r"perimetr $72$.", "eng katta tomon oralig'i."),
      r"Eng katta tomon perimetrning yarmidan kichik: $a<36$.",
      r"Eng katta tomon perimetrning uchdan biridan kichik "
      r"bo'lolmaydi: $a>24$.",
      r"$(24;36)$."], r"$(24;36)$"),
61: ([B % (r"perimetr $60$.", "eng katta tomon oralig'i."),
      r"$20<a<30$.",
      r"$(20;30)$."], r"$(20;30)$"),
62: ([B % (r"tomonlar arifmetik progressiya, eng kichigi $10$.",
           "perimetrning eng katta butun qiymati."),
      r"Tomonlar $10$, $10+d$, $10+2d$.",
      r"$10+(10+d)>10+2d$: $d<10$.",
      r"$P=30+3d<60$, eng katta butun qiymat $59$."], r"$59$"),
63: ([B % (r"tomonlar arifmetik progressiya, eng kattasi $20$.",
           "perimetr oralig'i."),
      r"Tomonlar $20-2d$, $20-d$, $20$.",
      r"$(20-2d)+(20-d)>20$: $d<\dfrac{20}{3}$.",
      r"$P=60-3d\in(40;60)$."], r"$(40;60)$"),
64: ([B % (r"$P(ABC)=40$, ikki marta o'rta chiziq uchburchagi.",
           "perimetrlar yig'indisi."),
      r"Har qadamda perimetr ikki baravar kichrayadi: $40$, $20$, $10$.",
      r"Yig'indi $70$."], r"$70$"),
65: ([B % (r"$AC+BD=32$, $M$, $N$, $K$, $L$ --- tomonlar o'rtalari.",
           r"$P(MNKL)$."),
      r"$MN$ va $KL$ --- $AC$ ga o'rta chiziqlar, $NK$ va $LM$ --- "
      r"$BD$ ga.",
      r"$P(MNKL)=AC+BD=32$."], r"$32$"),
66: ([B % (r"$P(MNKL)=48$.", r"$AC+BD$."),
      r"$P(MNKL)=AC+BD$.",
      r"$AC+BD=48$."], r"$48$"),
67: ([B % (r"perimetr $20$, tomonlari natural, turli tomonli.",
           "uchburchaklar soni."),
      r"$a<b<c$, $a+b+c=20$, $c<10$.",
      r"$c=9$: $(3,8),(4,7),(5,6)$; $c=8$: $(5,7)$.",
      r"Jami $4$ ta."], r"$4$"),
68: ([B % (r"perimetr $30$, natural, turli tomonli.",
           "uchburchaklar soni."),
      r"$a<b<c$, $c<15$.",
      r"$c=14$: $5$ ta, $c=13$: $4$ ta, $c=12$: $2$ ta, $c=11$: $1$ ta.",
      r"Jami $12$ ta."], r"$12$"),
69: ([B % (r"perimetr $40$, natural, teng yonli.",
           "uchburchaklar soni."),
      r"Tomonlar $a$, $a$, $40-2a$; asos musbat: $a<20$.",
      r"Uchburchak sharti $40-2a<2a$: $a>10$.",
      r"$a\in\{11,\ldots,19\}$ --- $9$ ta."], r"$9$"),
70: ([B % (r"$P=50$, $\angle A<\angle B<\angle C$, $AC=15$.",
           r"$AB$ va $BC$."),
      r"Burchaklar tartibidan $BC<AC<AB$, ya'ni $BC<15<AB$.",
      r"$AB+BC=35$ va $AB<BC+15$.",
      r"$BC>10$, demak $BC\in(10;15)$ va $AB\in(20;25)$."],
     r"$AB\in(20;25)$, $BC\in(10;15)$"),
71: ([B % (r"$P=86$, $AC=27$.", r"$AB$ va $BC$."),
      r"$AB+BC=59$, $BC<27<AB$ va $AB<BC+27$.",
      r"$BC>16$: $BC\in(16;27)$, $AB\in(32;43)$."],
     r"$AB\in(32;43)$, $BC\in(16;27)$"),
72: ([B % (r"tomonlar $\log_2(a+1)$, $\log_2(a+2)$, $\log_2(2a+2)$.",
           r"$a$ oralig'i."),
      r"$a>0$ da eng kattasi $\log_2(2a+2)$.",
      r"$\log_2(a+1)+\log_2(a+2)>\log_2(2a+2)$: "
      r"$(a+1)(a+2)>2(a+1)$, ya'ni $a>0$.",
      r"$(0;\infty)$."], r"$(0;\infty)$"),
73: ([B % (r"tomonlar $\log_2(2+3a)$, $\log_2(3+a)$, $2\log_2(a+1)$.",
           r"$a$ oralig'i."),
      r"Uzunliklar musbat bo'lishi kerak: $(a+1)^2>1$ dan $a>0$.",
      r"$a>0$ da barcha uchburchak tengsizliklari bajariladi.",
      r"$(0;\infty)$."], r"$(0;\infty)$"),
74: ([B % (r"$P(ABC)=2$, cheksiz ketma-ketlik.",
           "perimetrlar yig'indisi."),
      r"Perimetrlar $2$, $1$, $\dfrac{1}{2},\ldots$ --- maxraji "
      r"$\dfrac{1}{2}$ bo'lgan geometrik progressiya.",
      r"$S=\dfrac{2}{1-\frac{1}{2}}=4$."], r"$4$"),
75: ([B % (r"kvadrat va $P$ nuqta; masofalar $3$, $4$, $9$, $11$.",
           "mumkinmi."),
      r"Kvadrat uchun qarama-qarshi uchlargacha masofalar kvadratlari "
      r"yig'indisi teng bo'lishi kerak.",
      r"$3^2+11^2=130$, $4^2+9^2=97$; boshqa juftliklar ham teng "
      r"emas.",
      r"Demak bunday joylashuv mumkin emas."], r"yo'q"),
76: ([B % (r"muntazam uchburchak ichidagi nuqtadan masofalar $2$, $5$, "
           r"$10$.", "mumkinmi."),
      r"Muntazam uchburchak ichidagi nuqtadan uchlargacha masofalardan "
      r"uchburchak yasash mumkin bo'lishi kerak.",
      r"$2+5=7<10$, demak yasash mumkin emas.",
      r"Bunday nuqta yo'q."], r"yo'q"),
}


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
            c = re.search(r"\\chizma\{(\\[a-zA-Z]+(?:\{[^{}]*\})*)\}", tana)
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
            kalit = "idcgeo-b4-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 4-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 4-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 39 AND 49 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b4-%')",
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
    p = argparse.ArgumentParser(description="IDC 4-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b4kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
