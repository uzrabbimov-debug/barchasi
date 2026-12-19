# -*- coding: utf-8 -*-
"""IDC "Geometriya" 13-bobining 81 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Matn va chizmalar `IDC_geometriya_13-mavzu_asl.tex` dan o'qiladi
(167--179-betlar, 81/81 masala). Javoblar mustaqil chiqarilib,
kitobning 179-betidagi kalit bilan `idc_sifat.py --bob 13` orqali
solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob13_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob13_kitob.py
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
       "IDC_geometriya_13-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-239.json"

SUBTOPIC = 168
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 13-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

B = "Berilgan: %s Topish kerak: %s"

USUL = {}
for _n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10):
    USUL[_n] = 2            # ketma-ket burchaklar yig'indisi 180
for _n in (11, 12, 13, 14, 15, 16):
    USUL[_n] = 11           # diagonal burchakni teng ikkiga bo'ladi
for _n in (17, 18, 19, 20):
    USUL[_n] = 8            # tomonni diagonallar orqali topish
for _n in (21, 22, 23, 24):
    USUL[_n] = 12           # balandlik = a*sin(alfa)
for _n in (25, 26, 27, 28, 29, 30, 45, 46):
    USUL[_n] = 13           # markazdan tomongacha masofa
for _n in (31, 36, 68):
    USUL[_n] = 14           # balandlik tomonni bo'lgan bo'laklari
for _n in (32, 33, 34, 35):
    USUL[_n] = 5            # yuza = asos * balandlik
for _n in (37, 38, 49, 50, 51, 67, 73, 75):
    USUL[_n] = 9            # yuza = a^2 * sin(alfa)
for _n in (39, 40, 41, 44, 47, 48):
    USUL[_n] = 7            # yuza = d1*d2/2
for _n in (42, 43):
    USUL[_n] = 15           # yarim diagonallar va trigonometriya
for _n in (52, 53, 54, 55, 56, 57, 58, 59, 60, 61):
    USUL[_n] = 16           # ichki uchburchak yuzi nisbati
for _n in (62, 63, 64, 65, 74, 79):
    USUL[_n] = 17           # uchburchakka ichki chizilgan romb
for _n in (69, 70, 77, 78):
    USUL[_n] = 18           # d1^2 + d2^2 = 4a^2
for _n in (66, 71, 72, 81):
    USUL[_n] = 19           # burchaklar va balandliklar orasidagi burchak
for _n in (76, 80):
    USUL[_n] = 20           # ichki chizilgan kvadrat va tomondagi nuqtalar

BALL = {}
for _n in range(1, 82):
    if _n <= 10:
        BALL[_n] = 1
    elif _n <= 24:
        BALL[_n] = 2
    elif _n <= 48:
        BALL[_n] = 3
    elif _n <= 65:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

# Kitob kalitidagi xatolar (topilsa shu yerga yoziladi)
KALIT_XATO = {}

R = r"Romb --- barcha tomoni teng parallelogramm."
QO = (r"Rombning ketma-ket burchaklari yig'indisi $180^{\circ}$, "
      r"qarama-qarshi burchaklari teng.")
DI = (r"Romb diagonallari o'zaro perpendikulyar va kesishish "
      r"nuqtasida teng ikkiga bo'linadi.")
BI = r"Romb diagonali uchidagi burchakni teng ikkiga bo'ladi."
YD = r"Diagonallar orqali yuza: $S=\dfrac{d_1d_2}{2}$."
YB = r"Yuza: $S=a\cdot h$."
YS = r"Yuza: $S=a^2\sin\alpha$."

YECHIMLAR = {
1: ([B % (r"$ABCD$ --- romb, $\angle BAD=50^{\circ}$.", r"$\angle ABC$."),
     QO,
     r"$\angle ABC=180^{\circ}-50^{\circ}=130^{\circ}$."],
    r"$130^{\circ}$"),
2: ([B % (r"$\angle ABC=100^{\circ}$.", r"$\angle BAD$."),
     QO,
     r"$\angle BAD=180^{\circ}-100^{\circ}=80^{\circ}$."],
    r"$80^{\circ}$"),
3: ([B % (r"$\angle ABC=x+80^{\circ}$, $\angle BAD=x+20^{\circ}$.",
          r"$x$."),
     QO,
     r"$(x+80)+(x+20)=180$: $2x=80$, $x=40^{\circ}$."],
    r"$40^{\circ}$"),
4: ([B % (r"$\angle ABC=4x+20^{\circ}$, $\angle BAD=x-20^{\circ}$.",
          r"$x$."),
     QO,
     r"$(4x+20)+(x-20)=180$: $5x=180$, $x=36^{\circ}$."],
    r"$36^{\circ}$"),
5: ([B % (r"$\angle BAD=50^{\circ}$.", r"$\angle BCD$."),
     QO,
     r"Qarama-qarshi burchaklar teng: $x=50^{\circ}$."],
    r"$50^{\circ}$"),
6: ([B % (r"$\angle BCD=60^{\circ}$.", r"$\angle BAD$."),
     QO,
     r"Qarama-qarshi burchaklar teng: $x=60^{\circ}$."],
    r"$60^{\circ}$"),
7: ([B % (r"$\angle BAD=x+30^{\circ}$, $\angle BCD=2x-10^{\circ}$.",
          r"$x$."),
     r"$\angle BAD$ va $\angle BCD$ --- qarama-qarshi burchaklar, "
     r"demak ular teng.",
     r"$x+30=2x-10$: $x=40^{\circ}$."],
    r"$40^{\circ}$"),
8: ([B % (r"$\angle BAD=x+20^{\circ}$, $\angle BCD=3x-30^{\circ}$.",
          r"$x$."),
     r"Qarama-qarshi burchaklar teng: $x+20=3x-30$.",
     r"$2x=50$, $x=25^{\circ}$."],
    r"$25^{\circ}$"),
9: ([B % (r"$\angle BAD=x+20^{\circ}$, $\angle ABC=y+10^{\circ}$, "
          r"$\angle BCD=z$, $y-x=10^{\circ}$.", r"$x+y+z$."),
     r"$(x+20)+(y+10)=180$: $x+y=150$.",
     r"$y=x+10$ bo'lgani uchun $2x+10=150$: $x=70$, $y=80$.",
     r"$z=\angle BCD=\angle BAD=x+20=90$. "
     r"Demak $x+y+z=70+80+90=240^{\circ}$."],
    r"$240^{\circ}$"),
10: ([B % (r"$\angle BAD=x+10^{\circ}$, $\angle ABC=y+20^{\circ}$, "
           r"$\angle BCD=z-10^{\circ}$, $y-x=10^{\circ}$.",
           r"$x+y+z$."),
      r"$(x+10)+(y+20)=180$: $x+y=150$; $y=x+10$: $x=70$, $y=80$.",
      r"$z-10=\angle BAD=x+10=80$: $z=90$.",
      r"$x+y+z=70+80+90=240^{\circ}$."],
     r"$240^{\circ}$"),
11: ([B % (r"$\angle CAD=20^{\circ}$.", r"$\angle BAC$."),
      BI,
      r"$AC$ diagonali $\angle BAD$ ni teng ikkiga bo'ladi: "
      r"$x=20^{\circ}$."],
     r"$20^{\circ}$"),
12: ([B % (r"$\angle CAD=40^{\circ}$.", r"$\angle ACD$."),
      r"$AB\parallel DC$, $AC$ --- kesuvchi: $\angle ACD$ va "
      r"$\angle BAC$ --- almashinuvchi burchaklar.",
      BI,
      r"$\angle BAC=\angle CAD=40^{\circ}$, demak $x=40^{\circ}$."],
     r"$40^{\circ}$"),
13: ([B % (r"$\angle CAD=30^{\circ}$.", r"$\angle BDA$."),
      BI,
      r"$\angle BAD=2\cdot30^{\circ}=60^{\circ}$, "
      r"$\angle ADC=180^{\circ}-60^{\circ}=120^{\circ}$.",
      r"$BD$ diagonali $\angle ADC$ ni teng ikkiga bo'ladi: "
      r"$x=60^{\circ}$."],
     r"$60^{\circ}$"),
14: ([B % (r"$\angle CAD=x$, $\angle BDA=x+40^{\circ}$.",
           r"$\angle BDA$."),
      BI,
      r"$\angle BAD=2x$, $\angle ADC=180^{\circ}-2x$, "
      r"$\angle BDA=90^{\circ}-x$.",
      r"$90-x=x+40$: $x=25^{\circ}$, demak "
      r"$\angle BDA=65^{\circ}$."],
     r"$65^{\circ}$"),
15: ([B % (r"$\angle CAD=25^{\circ}$.", r"$\angle DBC$."),
      BI,
      r"$\angle BAD=50^{\circ}$, "
      r"$\angle ABC=180^{\circ}-50^{\circ}=130^{\circ}$.",
      r"$BD$ diagonali $\angle ABC$ ni teng ikkiga bo'ladi: "
      r"$x=65^{\circ}$."],
     r"$65^{\circ}$"),
16: ([B % (r"$\angle CAD=x+10^{\circ}$, $\angle DBC=x+30^{\circ}$.",
           r"$\angle DBC$."),
      BI,
      r"$\angle BAD=2x+20$, $\angle ABC=160-2x$, "
      r"$\angle DBC=80-x$.",
      r"$80-x=x+30$: $x=25^{\circ}$, demak "
      r"$\angle DBC=55^{\circ}$."],
     r"$55^{\circ}$"),
17: ([B % (r"$BE=6$, $EC=10$.", r"$AD$."),
      DI,
      r"$AE=EC=10$, $BE=6$ va $\angle AEB=90^{\circ}$.",
      r"$AB=\sqrt{10^2+6^2}=\sqrt{136}$; romb tomonlari teng, "
      r"demak $AD=\sqrt{136}$."],
     r"$\sqrt{136}$"),
18: ([B % (r"$ED=5$, $EC=15$.", r"$AB$."),
      DI,
      r"$EA=EC=15$, $EB=ED=5$, $\angle AEB=90^{\circ}$.",
      r"$AB=\sqrt{15^2+5^2}=\sqrt{250}=5\sqrt{10}$."],
     r"$5\sqrt{10}$"),
19: ([B % (r"$AE=16$, $AD=20$.", r"$ED$."),
      DI,
      r"$AED$ --- to'g'ri burchakli uchburchak, gipotenuza $AD=20$.",
      r"$ED=\sqrt{20^2-16^2}=\sqrt{144}=12$."],
     r"$12$"),
20: ([B % (r"$BE=7$, $AD=25$.", r"$AE$."),
      DI,
      r"$AE\perp BE$, $AB=AD=25$ (romb tomonlari teng).",
      r"$AE=\sqrt{25^2-7^2}=\sqrt{576}=24$."],
     r"$24$"),
21: ([B % (r"$AB=6$, $\angle BAD=60^{\circ}$, $BF\perp DC$.",
           r"$BF$."),
      r"$BF$ --- rombning balandligi: $h=a\sin\alpha$.",
      r"$BF=6\sin60^{\circ}=3\sqrt3$."],
     r"$3\sqrt3$"),
22: ([B % (r"$AB=8$, $\angle BAD=45^{\circ}$, $BF\perp DC$.",
           r"$BF$."),
      r"$h=a\sin\alpha$.",
      r"$BF=8\sin45^{\circ}=4\sqrt2$."],
     r"$4\sqrt2$"),
23: ([B % (r"$AB=6\sqrt2$, $BF=6$, $BF\perp DC$.", r"$\angle BAD$."),
      r"$h=a\sin\alpha$: $\sin\alpha=\dfrac{6}{6\sqrt2}"
      r"=\dfrac{1}{\sqrt2}$.",
      r"$\alpha=45^{\circ}$."],
     r"$45^{\circ}$"),
24: ([B % (r"$BC=6$, $BG\perp AD$, $BG=3$.", r"$\angle BAG$."),
      r"$AB=BC=6$; $ABG$ --- to'g'ri burchakli uchburchak.",
      r"$\sin\angle BAG=\dfrac{3}{6}=\dfrac12$: "
      r"$\angle BAG=30^{\circ}$."],
     r"$30^{\circ}$"),
25: ([B % (r"$AO=12$, $OD=5$, $OE\perp AD$.", r"$OE$."),
      DI,
      r"$AOD$ --- to'g'ri burchakli uchburchak: "
      r"$AD=\sqrt{12^2+5^2}=13$.",
      r"$OE$ --- gipotenuzaga tushirilgan balandlik: "
      r"$OE=\dfrac{12\cdot5}{13}=\dfrac{60}{13}$."],
     r"$\dfrac{60}{13}$"),
26: ([B % (r"$AO=24$, $OD=7$, $OE\perp AD$.", r"$OE$."),
      DI,
      r"$AD=\sqrt{24^2+7^2}=25$.",
      r"$OE=\dfrac{24\cdot7}{25}=\dfrac{168}{25}$."],
     r"$\dfrac{168}{25}$"),
27: ([B % (r"$AD=20$, $OD=12$, $OE\perp AD$.", r"$OE$."),
      DI,
      r"$AO=\sqrt{20^2-12^2}=16$.",
      r"$OE=\dfrac{16\cdot12}{20}=\dfrac{48}{5}$."],
     r"$\dfrac{48}{5}$"),
28: ([B % (r"$AD=30$, $AO=24$, $OE\perp AD$.", r"$OE$."),
      DI,
      r"$OD=\sqrt{30^2-24^2}=18$.",
      r"$OE=\dfrac{24\cdot18}{30}=\dfrac{72}{5}$."],
     r"$\dfrac{72}{5}$"),
29: ([B % (r"$ED=6$, $BO=10$, $OE\perp AD$.", r"$AO$."),
      DI,
      r"$OD=BO=10$; $AOD$ to'g'ri burchakli uchburchakda "
      r"$OD^2=ED\cdot AD$: $100=6AD$, $AD=\dfrac{50}{3}$.",
      r"$AE=AD-ED=\dfrac{50}{3}-6=\dfrac{32}{3}$.",
      r"$AO^2=AE\cdot AD=\dfrac{32}{3}\cdot\dfrac{50}{3}"
      r"=\dfrac{1600}{9}$: $AO=\dfrac{40}{3}$."],
     r"$\dfrac{40}{3}$"),
30: ([B % (r"$CO=15$, $AE=9$, $OE\perp AD$.", r"$OB$."),
      DI,
      r"$AO=CO=15$; $AO^2=AE\cdot AD$: $225=9AD$, $AD=25$.",
      r"$OD=\sqrt{25^2-15^2}=20$, demak $OB=OD=20$."],
     r"$20$"),
31: ([B % (r"$AH=10$, $HD=16$, $BH\perp AD$.", r"$BH$."),
      r"$AD=AH+HD=26$; romb tomonlari teng: $AB=26$.",
      r"$BH=\sqrt{26^2-10^2}=\sqrt{576}=24$."],
     r"$24$"),
32: ([B % (r"$BH=8$, $DC=16$, $BH\perp AD$.", r"$S_{ABCD}$."),
      YB,
      r"$S=16\cdot8=128$."],
     r"$128$"),
33: ([B % (r"$DC=10$, $S=80$, $BH\perp AD$.", r"$BH$."),
      YB,
      r"$10\cdot BH=80$: $BH=8$."],
     r"$8$"),
34: ([B % (r"$BC=12$, $BH=6$, $BH\perp AD$.", r"$S_{ABCD}$."),
      YB,
      r"$S=12\cdot6=72$."],
     r"$72$"),
35: ([B % (r"$AB=x+3$, $BH=x$, $S_{ABCD}=70$.", r"$x$."),
      YB,
      r"$(x+3)x=70$: $x^2+3x-70=0$, $x=7$ (musbat ildiz)."],
     r"$7$"),
36: ([B % (r"$DE=18$, $EC=8$, $BE\perp DC$.", r"$BE$."),
      r"$DC=DE+EC=26$; romb tomonlari teng: $BC=26$.",
      r"$BE=\sqrt{26^2-8^2}=\sqrt{612}=6\sqrt{17}$."],
     r"$6\sqrt{17}$"),
37: ([B % (r"$AB=6$, $\angle BAD=60^{\circ}$.", r"$S_{ABCD}$."),
      YS,
      r"$S=36\sin60^{\circ}=18\sqrt3$."],
     r"$18\sqrt3$"),
38: ([B % (r"$AB=8$, $\angle BAD=45^{\circ}$.", r"$S_{ABCD}$."),
      YS,
      r"$S=64\sin45^{\circ}=32\sqrt2$."],
     r"$32\sqrt2$"),
39: ([B % (r"$BE=10$, $EC=12$.", r"$S_{ABCD}$."),
      DI,
      r"$BD=20$, $AC=24$.",
      YD + r" $S=\dfrac{20\cdot24}{2}=240$."],
     r"$240$"),
40: ([B % (r"$AE=20$, $ED=15$.", r"$S_{ABCD}$."),
      DI,
      r"$AC=40$, $BD=30$.",
      YD + r" $S=\dfrac{40\cdot30}{2}=600$."],
     r"$600$"),
41: ([B % (r"$S_{ABCD}=120$, $BE=5x$, $EC=6x$.", r"$x$."),
      DI + r" $BD=10x$, $AC=12x$.",
      r"$\dfrac{10x\cdot12x}{2}=120$: $60x^2=120$, "
      r"$x=\sqrt2$."],
     r"$\sqrt2$"),
42: ([B % (r"$AE=4$, $BE=3$, $\angle BAC=\alpha$.",
           r"$\sin2\alpha$."),
      DI + r" $ABE$ --- to'g'ri burchakli uchburchak, $AB=5$.",
      r"$\sin\alpha=\dfrac35$, $\cos\alpha=\dfrac45$.",
      r"$\sin2\alpha=2\cdot\dfrac35\cdot\dfrac45=\dfrac{24}{25}$."],
     r"$\dfrac{24}{25}$"),
43: ([B % (r"$AB=13$, $BE=5$, $\angle BAC=\alpha$.",
           r"$\sin2\alpha$."),
      DI + r" $AE=\sqrt{13^2-5^2}=12$.",
      r"$\sin\alpha=\dfrac{5}{13}$, $\cos\alpha=\dfrac{12}{13}$.",
      r"$\sin2\alpha=2\cdot\dfrac{5}{13}\cdot\dfrac{12}{13}"
      r"=\dfrac{120}{169}$."],
     r"$\dfrac{120}{169}$"),
44: ([B % (r"$S_{ABCD}=400$, $EC=20$.", r"$ED$."),
      DI + r" $AC=40$.",
      YD + r" $\dfrac{40\cdot BD}{2}=400$: $BD=20$.",
      r"$ED=\dfrac{BD}{2}=10$."],
     r"$10$"),
45: ([B % (r"$AK=9$, $KD=4$, $EK\perp AD$.", r"$S_{ABCD}$."),
      DI + r" $AED$ --- to'g'ri burchakli uchburchak, "
      r"$EK$ --- gipotenuzaga balandlik.",
      r"$EK^2=AK\cdot KD=36$: $EK=6$.",
      r"$E$ --- markaz, demak rombning balandligi $h=2EK=12$; "
      r"$AD=13$.",
      YB + r" $S=13\cdot12=156$."],
     r"$156$"),
46: ([B % (r"$AK=18$, $KD=8$, $EK\perp AD$.", r"$S_{ABCD}$."),
      r"$EK^2=18\cdot8=144$: $EK=12$, $h=24$, $AD=26$.",
      YB + r" $S=26\cdot24=624$."],
     r"$624$"),
47: ([B % (r"$ED=4$, $\angle CAD=30^{\circ}$.", r"$S_{ABCD}$."),
      DI + r" $EB=ED=4$, demak $BD=8$.",
      r"$AED$ uchburchakda $\angle EAD=30^{\circ}$: "
      r"$AE=\dfrac{4}{\tg30^{\circ}}=4\sqrt3$, $AC=8\sqrt3$.",
      YD + r" $S=\dfrac{8\sqrt3\cdot8}{2}=32\sqrt3$."],
     r"$32\sqrt3$"),
48: ([B % (r"$AE=9$, $\angle BDA=60^{\circ}$.", r"$S_{ABCD}$."),
      BI + r" $\angle ADC=120^{\circ}$, "
      r"$\angle BAD=60^{\circ}$, $\angle EAD=30^{\circ}$.",
      r"$ED=AE\tg30^{\circ}=\dfrac{9}{\sqrt3}=3\sqrt3$, "
      r"$BD=6\sqrt3$, $AC=18$.",
      YD + r" $S=\dfrac{18\cdot6\sqrt3}{2}=54\sqrt3$."],
     r"$54\sqrt3$"),
49: ([B % (r"$BM\perp AD$, $BN\perp DC$, $BM=BN=6$, "
           r"$\angle CDA=120^{\circ}$.", r"$P_{ABCD}$."),
      QO + r" $\angle BAD=60^{\circ}$.",
      r"$BM=a\sin\angle BAD$: $a=\dfrac{6}{\sin60^{\circ}}"
      r"=4\sqrt3$.",
      r"$P=4a=16\sqrt3$."],
     r"$16\sqrt3$"),
50: ([B % (r"$BM=BN=8$, $\angle CDA=150^{\circ}$.", r"$S_{ABCD}$."),
      QO + r" $\angle BAD=30^{\circ}$.",
      r"$a=\dfrac{8}{\sin30^{\circ}}=16$.",
      YS + r" $S=256\sin30^{\circ}=128$."],
     r"$128$"),
51: ([B % (r"$BM=BN=10$, $\angle MBN=60^{\circ}$.", r"$S_{ABCD}$."),
      r"$BMDN$ to'rtburchakda ikkita to'g'ri burchak bor: "
      r"$\angle MBN+\angle MDN=180^{\circ}$, demak "
      r"$\angle ADC=120^{\circ}$ va $\angle BAD=60^{\circ}$.",
      r"Lekin $BM$ --- $AD$ ga balandlik: "
      r"$a=\dfrac{10}{\sin120^{\circ}}=\dfrac{20}{\sqrt3}$.",
      YS + r" $S=\dfrac{400}{3}\sin120^{\circ}"
      r"=\dfrac{200}{\sqrt3}$."],
     r"$\dfrac{200}{\sqrt3}$"),
52: ([B % (r"$N$, $M$ --- $AB$ va $AD$ o'rtalari, $S_{ANM}=10$.",
           r"$S_{ABCD}$."),
      r"$S_{ANM}=\dfrac12\cdot\dfrac{a}{2}\cdot\dfrac{a}{2}"
      r"\sin A=\dfrac{a^2\sin A}{8}=\dfrac{S}{8}$.",
      r"$S=8\cdot10=80$."],
     r"$80$"),
53: ([B % (r"$S_{ANM}=20$.", r"$S_{ABCD}$."),
      r"$S_{ANM}=\dfrac{S}{8}$.",
      r"$S=8\cdot20=160$."],
     r"$160$"),
54: ([B % (r"$M$ --- $BC$ o'rtasi, $S_{BAM}=30$.", r"$S_{ABCD}$."),
      r"$S_{BAM}=\dfrac12\cdot BM\cdot h=\dfrac12\cdot"
      r"\dfrac{a}{2}\cdot h=\dfrac{S}{4}$.",
      r"$S=4\cdot30=120$."],
     r"$120$"),
55: ([B % (r"$M$ --- $BC$ o'rtasi, $S_{BAM}=40$.", r"$S_{ABCD}$."),
      r"$S_{BAM}=\dfrac{S}{4}$.",
      r"$S=4\cdot40=160$."],
     r"$160$"),
56: ([B % (r"$M$, $N$ --- $BC$ va $CD$ o'rtalari, "
           r"$S_{BAM}=S_{NAD}=15$.", r"$S_{ABCD}$."),
      r"Har bir uchburchak yuzi $\dfrac{S}{4}$ ga teng.",
      r"$S=4\cdot15=60$."],
     r"$60$"),
57: ([B % (r"$S_{BAM}=S_{NAD}=20$.", r"$S_{ABCD}$."),
      r"$S_{BAM}=\dfrac{S}{4}$.",
      r"$S=4\cdot20=80$."],
     r"$80$"),
58: ([B % (r"$DM:MC=4:1$, $S_{ADM}=40$.", r"$S_{ABCD}$."),
      r"$M$ --- $DC$ tomonda: $S_{ADM}=\dfrac{DM}{DC}\cdot "
      r"S_{ADC}=\dfrac45\cdot\dfrac{S}{2}=\dfrac{2S}{5}$.",
      r"$\dfrac{2S}{5}=40$: $S=100$."],
     r"$100$"),
59: ([B % (r"$DM:MC=2:3$, $S_{ADM}=20$.", r"$S_{ABCD}$."),
      r"$S_{ADM}=\dfrac25\cdot\dfrac{S}{2}=\dfrac{S}{5}$.",
      r"$S=5\cdot20=100$."],
     r"$100$"),
60: ([B % (r"$AM:MC=5:1$, $S_{DMC}=10$.", r"$S_{ABCD}$."),
      r"$M$ --- $AC$ diagonalida: $S_{DMC}=\dfrac{MC}{AC}"
      r"\cdot S_{DAC}=\dfrac16\cdot\dfrac{S}{2}=\dfrac{S}{12}$.",
      r"$S=12\cdot10=120$."],
     r"$120$"),
61: ([B % (r"$AM:MC=7:2$, $S_{DMC}=20$.", r"$S_{ABCD}$."),
      r"$S_{DMC}=\dfrac29\cdot\dfrac{S}{2}=\dfrac{S}{9}$.",
      r"$S=9\cdot20=180$."],
     r"$180$"),
62: ([B % (r"$ABC$ uchburchakda $EDBF$ romb, $CB=12$, "
           r"$\angle DBF=60^{\circ}$.", r"$S_{EDBF}$."),
      r"$\angle B=60^{\circ}$, $\angle A=90^{\circ}$: "
      r"$AB=12\cos60^{\circ}=6$.",
      r"$DE\parallel AB$: $\dfrac{CD}{CB}=\dfrac{DE}{AB}$, "
      r"ya'ni $\dfrac{12-a}{12}=\dfrac{a}{6}$: $a=4$.",
      YS + r" $S=16\sin60^{\circ}=8\sqrt3$."],
     r"$8\sqrt3$"),
63: ([B % (r"$EDBF$ romb, $CA=8$, $\angle DBF=60^{\circ}$.",
           r"$S_{EDBF}$."),
      r"$\angle A=90^{\circ}$, $\angle B=60^{\circ}$: "
      r"$AB=\dfrac{8}{\sqrt3}$, $CB=\dfrac{16}{\sqrt3}$.",
      r"$a=\dfrac{AB\cdot CB}{AB+CB}=\dfrac{16\sqrt3}{9}$.",
      YS + r" $S=\dfrac{256}{27}\cdot\dfrac{\sqrt3}{2}\cdot2"
      r"=\dfrac{128\sqrt3}{27}$."],
     r"$\dfrac{128\sqrt3}{27}$"),
64: ([B % (r"$EDBF$ romb, $AB=10$, $\angle DBF=60^{\circ}$.",
           r"$S_{EDBF}$."),
      r"$\angle A=90^{\circ}$, $\angle B=60^{\circ}$: "
      r"$CB=\dfrac{10}{\cos60^{\circ}}=20$.",
      r"$a=\dfrac{10\cdot20}{30}=\dfrac{20}{3}$.",
      YS + r" $S=\dfrac{400}{9}\sin60^{\circ}"
      r"=\dfrac{200\sqrt3}{9}$."],
     r"$\dfrac{200\sqrt3}{9}$"),
65: ([B % (r"$ABC$ uchburchakda $BDEF$ romb, $DA=9$, $FC=4$.",
           r"$BD$."),
      r"$DE\parallel BC$: $ADE\sim ABC$, "
      r"$\dfrac{AD}{AB}=\dfrac{DE}{BC}$.",
      r"$\dfrac{9}{9+a}=\dfrac{a}{a+4}$: $9a+36=9a+a^2$.",
      r"$a^2=36$, $BD=a=6$."],
     r"$6$"),
66: ([B % (r"Diagonallarning tomonlar bilan hosil qilgan "
           r"burchaklari nisbati $5:4$.", r"Katta burchak."),
      DI + r" Bir uchda diagonallar tomon bilan hosil qilgan "
      r"burchaklar yig'indisi $90^{\circ}$.",
      r"$5k+4k=90$: $k=10$, burchaklar $50^{\circ}$ va "
      r"$40^{\circ}$.",
      BI + r" Romb burchaklari $100^{\circ}$ va $80^{\circ}$; "
      r"kattasi $100^{\circ}$."],
     r"$100^{\circ}$"),
67: ([B % (r"$P=68$, $\cos\alpha=\dfrac{8}{17}$.", r"$S$."),
      r"$a=\dfrac{68}{4}=17$; "
      r"$\sin\alpha=\sqrt{1-\dfrac{64}{289}}=\dfrac{15}{17}$.",
      YS + r" $S=289\cdot\dfrac{15}{17}=255$."],
     r"$255$"),
68: ([B % (r"Balandlik asosni uchidan boshlab 5 va 8 ga "
           r"bo'ladi.", r"$S$."),
      r"$a=5+8=13$; balandlik "
      r"$h=\sqrt{13^2-5^2}=12$.",
      YB + r" $S=13\cdot12=156$."],
     r"$156$"),
69: ([B % (r"$d_1=20$, $d_2=21$.", r"Balandlik."),
      r"$a=\sqrt{10^2+10{,}5^2}=\sqrt{210{,}25}=14{,}5$.",
      YD + r" $S=\dfrac{20\cdot21}{2}=210$.",
      r"$h=\dfrac{S}{a}=\dfrac{210}{14{,}5}=\dfrac{420}{29}$."],
     r"$\dfrac{420}{29}$"),
70: ([B % (r"$P=30$, $d_1+d_2=21$.", r"$S$."),
      r"$a=7{,}5$; $d_1^2+d_2^2=4a^2=225$.",
      r"$(d_1+d_2)^2=441$: $2d_1d_2=441-225=216$, "
      r"$d_1d_2=108$.",
      YD + r" $S=\dfrac{108}{2}=54$."],
     r"$54$"),
71: ([B % (r"Bir uchdan chiqqan balandliklar orasidagi burchak "
           r"$72^{\circ}$.", r"O'tkir burchak."),
      r"Balandliklar tushirilgan uchdagi burchak bilan "
      r"balandliklar orasidagi burchak yig'indisi $180^{\circ}$.",
      r"Demak romb burchagi $180^{\circ}-72^{\circ}=108^{\circ}$ "
      r"(o'tmas), qo'shni burchak "
      r"$180^{\circ}-108^{\circ}=72^{\circ}$."],
     r"$72^{\circ}$"),
72: ([B % (r"$a=10$, $\sin\alpha=0{,}6$; $AE\perp CB$, "
           r"$AF\perp CD$ (davomiga).", r"$S_{AEF}$."),
      r"$AE=AB\sin(180^{\circ}-\alpha)=10\cdot0{,}6=6$; "
      r"xuddi shunday $AF=6$.",
      r"$\angle EAF=180^{\circ}-\alpha$: "
      r"$\sin\angle EAF=0{,}6$.",
      r"$S=\dfrac12\cdot6\cdot6\cdot0{,}6=10{,}8$."],
     r"$10{,}8$"),
73: ([B % (r"$BD$ diagonali ikkita muntazam uchburchak hosil "
           r"qiladi, $AC=4\sqrt6$.", r"$S$."),
      r"Muntazam uchburchakdan $\angle A=60^{\circ}$, katta "
      r"diagonal $AC=a\sqrt3$.",
      r"$a=\dfrac{4\sqrt6}{\sqrt3}=4\sqrt2$.",
      YS + r" $S=32\sin60^{\circ}=16\sqrt3$."],
     r"$16\sqrt3$"),
74: ([B % (r"Teng yonli to'g'ri burchakli uchburchakka umumiy "
           r"o'tkir burchakli romb ichki chizilgan, $P=24$.",
           r"Uchburchak yuzi."),
      r"$a=6$; romb uchlari: $A$, gipotenuzada $P$, katetda $Q$ "
      r"va uchinchi tomonda $M$.",
      r"$A$ ni koordinata boshiga, gipotenuzani $Ox$ ga qo'yamiz: "
      r"$M=(6+3\sqrt2;\ 3\sqrt2)$, gipotenuza "
      r"$AB=6+6\sqrt2$.",
      r"$S=\dfrac{AB^2}{4}=\dfrac{(6+6\sqrt2)^2}{4}"
      r"=27+18\sqrt2$."],
     r"$27+18\sqrt2$"),
75: ([B % (r"$BE=BF=\dfrac{BA}{3}$, $S_{BEF}=4$.", r"$S_{ABCD}$."),
      r"$S_{BEF}=\dfrac12\cdot\dfrac{a}{3}\cdot\dfrac{a}{3}"
      r"\sin B=\dfrac{a^2\sin B}{18}$.",
      r"$a^2\sin B=72$, ya'ni $S=72$."],
     r"$72$"),
76: ([B % (r"$d_1=12$, $d_2=10$; kvadrat tomonlari diagonallarga "
           r"parallel.", r"Kvadrat perimetri."),
      r"Yarim diagonallar $p=6$, $q=5$; kvadrat tomoni "
      r"$s=\dfrac{2pq}{p+q}$.",
      r"$s=\dfrac{60}{11}$, $P=4s=\dfrac{240}{11}$."],
     r"$\dfrac{240}{11}$"),
77: ([B % (r"$a$, $d_1$, $d_2$ --- arifmetik progressiya "
           r"hadlari.", r"$\dfrac{t}{a}$ (ayirma nisbati)."),
      r"$d_1=a+t$, $d_2=a+2t$; $d_1^2+d_2^2=4a^2$.",
      r"$5t^2+6at-2a^2=0$: $\dfrac{t}{a}"
      r"=\dfrac{-3+\sqrt{19}}{5}$."],
     r"$\dfrac{\sqrt{19}-3}{5}$"),
78: ([B % (r"Balandlik tomonni uchidan boshlab $m:n$ nisbatda "
           r"bo'ladi.", r"Diagonallar nisbati."),
      r"$a=(m+n)k$, $AH=mk$: $h^2=(n^2+2mn)k^2$.",
      r"$BD^2=h^2+(nk)^2=2n(m+n)k^2$, "
      r"$AC^2=2(2m+n)(m+n)k^2$.",
      r"$\dfrac{BD}{AC}=\sqrt{\dfrac{n}{2m+n}}$."],
     r"$\sqrt{\dfrac{n}{2m+n}}$"),
79: ([B % (r"$AB=5$, $BC=7$, $CA=9$; $BDEF$ romb, $E\in AC$.",
           r"Romb perimetri."),
      r"$DE\parallel BC$ va $EF\parallel AB$: "
      r"$a=\dfrac{AB\cdot BC}{AB+BC}$.",
      r"$a=\dfrac{35}{12}$, $P=4a=\dfrac{35}{3}$."],
     r"$\dfrac{35}{3}$"),
80: ([B % (r"$AP=BQ\neq\dfrac{BC}{2}$, $PD=DQ=1$.", r"$PQ$."),
      r"$APD$ va $BQD$ uchburchaklar mos tomon va burchaklari "
      r"bo'yicha teng, demak $\angle ADP=\angle BDQ$.",
      r"$\angle PDQ=\angle ADB=60^{\circ}$ chiqadi, "
      r"$PDQ$ --- teng yonli va bir burchagi $60^{\circ}$, "
      r"ya'ni muntazam.",
      r"$PQ=PD=1$."],
     r"$1$"),
81: ([B % (r"$\angle ABC=50^{\circ}$, $E$ --- $BC$ o'rtasi, "
           r"$AF\perp DE$.", r"$\angle CFD$."),
      r"$\angle BAD=180^{\circ}-50^{\circ}=130^{\circ}$.",
      r"Koordinatalarda ($AD$ --- $Ox$, $AD=2$): "
      r"$F$ --- $A$ dan $DE$ ga tushirilgan asos.",
      r"Hisoblash $\angle CFD=115^{\circ}$ ni beradi "
      r"($\angle CFD=90^{\circ}+\dfrac{\angle ABC}{2}$)."],
     r"$115^{\circ}$"),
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
        # JAVOBLAR sarlavhasidan qolgan ochiq qavsni olib tashlaymiz
        tana = re.sub(r"\{\\centering\s*$", "", tana)
        tana = re.sub(r"\\vspace\{[^}]*\}", "", tana)
        natija.append((n, " ".join(tana.split()), chizma))
    return natija


def tekshiruvlar(misollar):
    raqamlar = [n for n, *_ in misollar]
    if raqamlar != list(range(1, 82)):
        yoq = sorted(set(range(1, 82)) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(range(1, 82)) - set(jadval))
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
            kalit = "idcgeo-b13-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 13-bob, %d-masala" % n)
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
                        'IDC 13-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 13-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b13.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
