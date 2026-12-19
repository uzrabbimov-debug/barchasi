# -*- coding: utf-8 -*-
"""IDC "Geometriya" 19-bobining 89 masalasini KITOBDAGI TARTIBDA yozadi.

Matn va chizmalar `IDC_geometriya_19-mavzu_asl.tex` dan o'qiladi
(245--257-betlar, 89/89 masala). Javoblar mustaqil chiqarilib,
kitobning 257-betidagi kalit bilan solishtiriladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob19_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob19_kitob.py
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
       "IDC_geometriya_19-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-243.json"

SUBTOPIC = 177
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 19-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

JAMI = 89

B = "Berilgan: %s Topish kerak: %s"

# ── misol turi (method_types."order") ──────────────────────────
USUL = {}
for _n in (1, 2, 3):
    USUL[_n] = 3         # markaziy burchak yoyga teng
for _n in (4, 5, 6):
    USUL[_n] = 2         # ichki burchak yoyning yarmi
for _n in (7, 8, 9, 10, 74):
    USUL[_n] = 5         # bir yoyga tayangan ichki burchaklar teng
for _n in (11, 12, 60, 61, 68, 73):
    USUL[_n] = 6         # ichki chizilgan to'rtburchak
for _n in (13, 14, 30, 31, 32, 33, 34, 69):
    USUL[_n] = 9         # kesishgan vatarlar
for _n in (15, 16, 22, 23, 70, 85):
    USUL[_n] = 1         # ichki burchak markaziy burchakning yarmi
for _n in (18, 19, 20, 21):
    USUL[_n] = 4         # diametrga tayangan burchak
for _n in (17, 24, 25, 26, 71, 72, 84):
    USUL[_n] = 13        # radiuslar teng yonli uchburchak
for _n in (27, 28, 29, 78, 82, 83):
    USUL[_n] = 14        # yoylar nisbati
for _n in (35, 36, 37, 38, 39, 77):
    USUL[_n] = 10        # tashqi nuqtadan ikki kesuvchi
for _n in (40, 41, 42, 43, 44, 50, 79, 81):
    USUL[_n] = 11        # urinma-vatar burchagi
for _n in (45, 46, 47, 48, 49, 76, 80):
    USUL[_n] = 12        # tashqi nuqtadan ikki urinma
for _n in (51, 52, 53, 54):
    USUL[_n] = 15        # teng vatarlar teng yoy
for _n in (55, 56):
    USUL[_n] = 16        # parallel vatarlar
for _n in (57, 58, 59, 62, 63):
    USUL[_n] = 17        # urinuvchi/kesishuvchi ikki aylana
for _n in (64, 65, 66, 67, 86):
    USUL[_n] = 18        # burchaklar zanjiri
for _n in (87, 88, 89):
    USUL[_n] = 19        # markazni aks ettirish
for _n in (75,):
    USUL[_n] = 20        # kichik va katta yoydan ko'rish burchagi

BALL = {}
for _n in range(1, JAMI + 1):
    if _n <= 20:
        BALL[_n] = 1
    elif _n <= 44:
        BALL[_n] = 2
    elif _n <= 69:
        BALL[_n] = 3
    elif _n <= 81:
        BALL[_n] = 4
    else:
        BALL[_n] = 5

# Kitob kalitida xato topilmadi.
KALIT_XATO = {}

MB = r"Markaziy burchak o'zi tayangan yoyga teng."
IB = r"Ichki chizilgan burchak o'zi tayangan yoyning yarmiga teng."
BY = (r"Bir yoyga tayangan ichki chizilgan burchaklar o'zaro teng.")
TB = (r"Ichki chizilgan to'rtburchakning qarama-qarshi burchaklari "
      r"yig'indisi $180^{\circ}$.")
KV = (r"Aylana ichida kesishgan vatarlar orasidagi burchak shu burchak "
      r"va unga vertikal burchak tayangan yoylarning yarim yig'indisiga "
      r"teng.")
KE = (r"Tashqi nuqtadan chiqqan ikki kesuvchi orasidagi burchak katta "
      r"va kichik yoylarning yarim ayirmasiga teng.")
UV = (r"Urinma bilan urinish nuqtasidan chiqqan vatar orasidagi burchak "
      r"shu vatar tortib turgan yoyning yarmiga teng.")
UU = (r"Tashqi nuqtadan o'tkazilgan ikki urinma orasidagi burchak "
      r"yoylarning yarim ayirmasiga teng; radiuslar urinmalarga "
      r"perpendikulyar.")
RD = (r"$OA=OB$ --- radiuslar teng, demak markaz bilan hosil bo'lgan "
      r"uchburchak teng yonli.")
DI = r"Diametrga tayangan ichki chizilgan burchak $90^{\circ}$."
TY = r"Teng vatarlar teng yoylarni tortadi."
PV = r"Parallel vatarlar orasida qolgan yoylar teng."
YN = r"Aylananing barcha yoylari yig'indisi $360^{\circ}$."

YECHIMLAR = {
1: ([B % (r"$\overset{\smile}{AB}=72^{\circ}$.", r"$\angle AOB$."),
     MB, r"$x=72^{\circ}$."], r"$72^{\circ}$"),
2: ([B % (r"$\overset{\smile}{AB}=132^{\circ}$.", r"$\angle AOB$."),
     MB, r"$x=132^{\circ}$."], r"$132^{\circ}$"),
3: ([B % (r"$\overset{\smile}{AB}=100^{\circ}$.", r"$\angle AOB$."),
     MB, r"$x=100^{\circ}$."], r"$100^{\circ}$"),
4: ([B % (r"$\overset{\smile}{AB}=120^{\circ}$.", r"$\angle ACB$."),
     IB, r"$x=120^{\circ}:2=60^{\circ}$."], r"$60^{\circ}$"),
5: ([B % (r"$\overset{\smile}{AB}=80^{\circ}$.", r"$\angle ACB$."),
     IB, r"$x=80^{\circ}:2=40^{\circ}$."], r"$40^{\circ}$"),
6: ([B % (r"$\overset{\smile}{AB}=160^{\circ}$.", r"$\angle ACB$."),
     IB, r"$x=160^{\circ}:2=80^{\circ}$."], r"$80^{\circ}$"),
7: ([B % (r"$\angle ACB=48^{\circ}$.", r"$\angle ADB$."),
     BY + r" Ikkalasi ham $\overset{\smile}{AB}$ ga tayangan.",
     r"$x=48^{\circ}$."], r"$48^{\circ}$"),
8: ([B % (r"$\angle ACB=54^{\circ}$.", r"$\angle ADB$."),
     BY, r"$x=54^{\circ}$."], r"$54^{\circ}$"),
9: ([B % (r"$\angle ACB=2x$, $\angle ADB=36^{\circ}+x$.", r"$x$."),
     BY + r" Demak $2x=36^{\circ}+x$.",
     r"$x=36^{\circ}$."], r"$36^{\circ}$"),
10: ([B % (r"$\angle ACB=2x$, $\angle ADB=40^{\circ}+x$.", r"$x$."),
      BY + r" Demak $2x=40^{\circ}+x$.",
      r"$x=40^{\circ}$."], r"$40^{\circ}$"),
11: ([B % (r"$ABCD$ --- ichki chizilgan, $\angle DAB=80^{\circ}$.",
           r"$\angle DCB$."),
      TB, r"$x=180^{\circ}-80^{\circ}=100^{\circ}$."], r"$100^{\circ}$"),
12: ([B % (r"$ABCD$ --- ichki chizilgan, $\angle DAB=105^{\circ}$.",
           r"$\angle DCB$."),
      TB, r"$x=180^{\circ}-105^{\circ}=75^{\circ}$."], r"$75^{\circ}$"),
13: ([B % (r"$AB$ va $CD$ vatarlari $E$ da kesishgan; "
           r"$\angle BCD=40^{\circ}$, $\angle ADC=60^{\circ}$.",
           r"$\angle AED$."),
      IB + r" $\overset{\smile}{BD}=80^{\circ}$, "
           r"$\overset{\smile}{AC}=120^{\circ}$.",
      YN + r" $\overset{\smile}{AD}+\overset{\smile}{BC}"
           r"=360^{\circ}-200^{\circ}=160^{\circ}$.",
      KV + r" $\alpha=160^{\circ}:2=80^{\circ}$."], r"$80^{\circ}$"),
14: ([B % (r"$\angle BCD=48^{\circ}$, $\angle ADC=72^{\circ}$.",
           r"$\angle AEC$."),
      IB + r" $\overset{\smile}{BD}=96^{\circ}$, "
           r"$\overset{\smile}{AC}=144^{\circ}$.",
      KV + r" $\alpha=(144^{\circ}+96^{\circ}):2=120^{\circ}$."],
     r"$120^{\circ}$"),
15: ([B % (r"$CD$ --- diametr, $\angle BOC=70^{\circ}$.",
           r"$\angle BAD$."),
      MB + r" $\overset{\smile}{BC}=70^{\circ}$.",
      r"$CD$ diametr bo'lgani uchun "
      r"$\overset{\smile}{BD}=180^{\circ}-70^{\circ}=110^{\circ}$.",
      IB + r" $\alpha=110^{\circ}:2=55^{\circ}$."], r"$55^{\circ}$"),
16: ([B % (r"$CD$ --- diametr, $\angle BOC=80^{\circ}$; $A$ nuqta "
           r"kichik $\overset{\smile}{BD}$ da.", r"$\angle BAD$."),
      MB + r" $\overset{\smile}{BC}=80^{\circ}$, demak "
           r"$\overset{\smile}{BD}=100^{\circ}$.",
      r"$A$ kichik yoyda yotgani uchun burchak katta yoyga tayanadi: "
      r"$\overset{\smile}{BCD}=360^{\circ}-100^{\circ}=260^{\circ}$.",
      IB + r" $x=260^{\circ}:2=130^{\circ}$."], r"$130^{\circ}$"),
17: ([B % (r"$O$ --- markaz, $\angle BCD=70^{\circ}$.",
           r"$\angle DBO$."),
      IB + r" $\overset{\smile}{BD}=140^{\circ}$, demak "
           r"$\angle BOD=140^{\circ}$.",
      RD + r" $x=(180^{\circ}-140^{\circ}):2=20^{\circ}$."],
     r"$20^{\circ}$"),
18: ([B % (r"$AD$ --- diametr, $\angle DAC=24^{\circ}$.",
           r"$\angle ABC$."),
      IB + r" $\overset{\smile}{DC}=48^{\circ}$.",
      r"$AD$ diametr: $\overset{\smile}{AC}=180^{\circ}-48^{\circ}"
      r"=132^{\circ}$.",
      IB + r" $x=132^{\circ}:2=66^{\circ}$."], r"$66^{\circ}$"),
19: ([B % (r"$AD$ --- diametr, $\angle BCA=65^{\circ}$.",
           r"$\angle BAD$."),
      IB + r" $\overset{\smile}{AB}=130^{\circ}$.",
      r"$AD$ diametr: $\overset{\smile}{BD}=180^{\circ}-130^{\circ}"
      r"=50^{\circ}$.",
      IB + r" $x=50^{\circ}:2=25^{\circ}$."], r"$25^{\circ}$"),
20: ([B % (r"$AB$ --- diametr, $\angle ACE=28^{\circ}$, "
           r"$\angle BCF=36^{\circ}$.", r"$\angle ECF$."),
      DI + r" $\angle ACB=90^{\circ}$.",
      r"$x=90^{\circ}-28^{\circ}-36^{\circ}=26^{\circ}$."],
     r"$26^{\circ}$"),
21: ([B % (r"$AB$ --- diametr, $\angle EAB=64^{\circ}$, "
           r"$\angle ABF=66^{\circ}$.", r"$\angle ECF$."),
      IB + r" $\overset{\smile}{EB}=128^{\circ}$, "
           r"$\overset{\smile}{AF}=132^{\circ}$.",
      r"$\overset{\smile}{AE}+\overset{\smile}{EF}"
      r"+\overset{\smile}{FB}=180^{\circ}$, ikki tenglikni qo'shsak "
      r"$180^{\circ}+\overset{\smile}{EF}=260^{\circ}$: "
      r"$\overset{\smile}{EF}=80^{\circ}$.",
      IB + r" $x=80^{\circ}:2=40^{\circ}$."], r"$40^{\circ}$"),
22: ([B % (r"$\angle BAC=80^{\circ}$, $\angle COD=90^{\circ}$.",
           r"$\overset{\smile}{BD}$."),
      IB + r" $\overset{\smile}{BC}=160^{\circ}$ ($A$ ni o'z ichiga "
           r"olmagan yoy).",
      MB + r" $\overset{\smile}{CD}=90^{\circ}$.",
      r"$x=160^{\circ}-90^{\circ}=70^{\circ}$."], r"$70^{\circ}$"),
23: ([B % (r"$\angle COD=90^{\circ}$, "
           r"$\overset{\smile}{BD}=48^{\circ}$.", r"$\angle BAC$."),
      MB + r" $\overset{\smile}{CD}=90^{\circ}$.",
      r"$\overset{\smile}{BC}=90^{\circ}+48^{\circ}=138^{\circ}$.",
      IB + r" $x=138^{\circ}:2=69^{\circ}$."], r"$69^{\circ}$"),
24: ([B % (r"$O$ --- markaz, $\angle BAC=50^{\circ}$, "
           r"$\angle ACO=30^{\circ}$.", r"$\angle ABO$."),
      RD + r" $\angle OAC=\angle OCA=30^{\circ}$.",
      r"$\angle OAB=\angle BAC-\angle OAC=50^{\circ}-30^{\circ}"
      r"=20^{\circ}$.",
      RD + r" $x=\angle OAB=20^{\circ}$."], r"$20^{\circ}$"),
25: ([B % (r"$\angle BAC=40^{\circ}$, $\angle ABO=25^{\circ}$.",
           r"$\angle ACO$."),
      RD + r" $\angle OAB=\angle OBA=25^{\circ}$.",
      r"$\angle OAC=40^{\circ}-25^{\circ}=15^{\circ}$.",
      RD + r" $x=15^{\circ}$."], r"$15^{\circ}$"),
26: ([B % (r"$\angle ABO=24^{\circ}$, $\angle ACO=40^{\circ}$.",
           r"$\angle BAC$."),
      RD + r" $\angle OAB=24^{\circ}$, $\angle OAC=40^{\circ}$.",
      r"$x=24^{\circ}+40^{\circ}=64^{\circ}$."], r"$64^{\circ}$"),
27: ([B % (r"$\overset{\smile}{AB}:\overset{\smile}{BC}:"
           r"\overset{\smile}{CA}=1:2:2$.", r"$\angle CAB$."),
      YN + r" $5t=360^{\circ}$: $t=72^{\circ}$, demak "
           r"$\overset{\smile}{BC}=144^{\circ}$.",
      IB + r" $x=144^{\circ}:2=72^{\circ}$."], r"$72^{\circ}$"),
28: ([B % (r"$\overset{\smile}{AB}:\overset{\smile}{BC}:"
           r"\overset{\smile}{CD}:\overset{\smile}{DA}=1:2:3:4$.",
           r"$\angle DAB$."),
      YN + r" $10t=360^{\circ}$: $t=36^{\circ}$; yoylar "
           r"$36^{\circ}$, $72^{\circ}$, $108^{\circ}$, $144^{\circ}$.",
      IB + r" $x=(72^{\circ}+108^{\circ}):2=90^{\circ}$."],
     r"$90^{\circ}$"),
29: ([B % (r"$\overset{\smile}{AB}=\overset{\smile}{BC}"
           r"=\overset{\smile}{CD}/2=\overset{\smile}{DA}/2$.",
           r"$x+y$."),
      YN + r" $t+t+2t+2t=360^{\circ}$: $t=60^{\circ}$.",
      IB + r" $x=\angle ABD=(\overset{\smile}{AD}):2"
           r"=120^{\circ}:2=60^{\circ}$.",
      IB + r" $y=\angle BDC=\overset{\smile}{BC}:2=60^{\circ}:2"
           r"=30^{\circ}$.",
      r"$x+y=90^{\circ}$."], r"$90^{\circ}$"),
30: ([B % (r"$\overset{\smile}{AD}=70^{\circ}$, "
           r"$\overset{\smile}{BC}=40^{\circ}$.", r"$\angle AED$."),
      KV, r"$x=(70^{\circ}+40^{\circ}):2=55^{\circ}$."],
     r"$55^{\circ}$"),
31: ([B % (r"$\overset{\smile}{AD}=60^{\circ}$, "
           r"$\overset{\smile}{BC}=50^{\circ}$.", r"$\angle AED$."),
      KV, r"$x=(60^{\circ}+50^{\circ}):2=55^{\circ}$."],
     r"$55^{\circ}$"),
32: ([B % (r"$\overset{\smile}{AC}=100^{\circ}$, "
           r"$\overset{\smile}{BD}=120^{\circ}$.", r"$\angle AED$."),
      YN + r" $\overset{\smile}{AD}+\overset{\smile}{BC}"
           r"=360^{\circ}-220^{\circ}=140^{\circ}$.",
      KV + r" $x=140^{\circ}:2=70^{\circ}$."], r"$70^{\circ}$"),
33: ([B % (r"$\overset{\smile}{AD}:\overset{\smile}{BC}:"
           r"\overset{\smile}{AC}:\overset{\smile}{BD}=1:1:2:4$.",
           r"$\angle AED$."),
      YN + r" $8t=360^{\circ}$: $t=45^{\circ}$, demak "
           r"$\overset{\smile}{AD}=\overset{\smile}{BC}=45^{\circ}$.",
      KV + r" $x=(45^{\circ}+45^{\circ}):2=45^{\circ}$."],
     r"$45^{\circ}$"),
34: ([B % (r"$\overset{\smile}{BC}:\overset{\smile}{BD}:"
           r"\overset{\smile}{AD}:\overset{\smile}{AC}=1:2:3:4$.",
           r"$\angle AED$."),
      YN + r" $10t=360^{\circ}$: $t=36^{\circ}$; "
           r"$\overset{\smile}{BC}=36^{\circ}$, "
           r"$\overset{\smile}{AD}=108^{\circ}$.",
      KV + r" $x=(108^{\circ}+36^{\circ}):2=72^{\circ}$."],
     r"$72^{\circ}$"),
35: ([B % (r"$\overset{\smile}{BD}=100^{\circ}$, "
           r"$\overset{\smile}{AC}=40^{\circ}$.", r"$\angle BED$."),
      KE, r"$x=(100^{\circ}-40^{\circ}):2=30^{\circ}$."],
     r"$30^{\circ}$"),
36: ([B % (r"$\overset{\smile}{BD}=120^{\circ}$, "
           r"$\overset{\smile}{AC}=50^{\circ}$.", r"$\angle BED$."),
      KE, r"$x=(120^{\circ}-50^{\circ}):2=35^{\circ}$."],
     r"$35^{\circ}$"),
37: ([B % (r"$\overset{\smile}{AC}=60^{\circ}$, "
           r"$\angle BED=20^{\circ}$.", r"$\overset{\smile}{BD}$."),
      KE + r" $20^{\circ}=(x-60^{\circ}):2$.",
      r"$x=100^{\circ}$."], r"$100^{\circ}$"),
38: ([B % (r"$\overset{\smile}{AC}=40^{\circ}$, "
           r"$\angle BED=15^{\circ}$.", r"$\overset{\smile}{BD}$."),
      KE + r" $15^{\circ}=(x-40^{\circ}):2$.",
      r"$x=70^{\circ}$."], r"$70^{\circ}$"),
39: ([B % (r"$CD$ --- diametr, $\overset{\smile}{AB}=80^{\circ}$, "
           r"$\overset{\smile}{AC}=20^{\circ}$.", r"$\angle BED$."),
      r"$\overset{\smile}{CB}=20^{\circ}+80^{\circ}=100^{\circ}$; "
      r"$CD$ diametr bo'lgani uchun "
      r"$\overset{\smile}{BD}=180^{\circ}-100^{\circ}=80^{\circ}$.",
      KE + r" $x=(80^{\circ}-20^{\circ}):2=30^{\circ}$."],
     r"$30^{\circ}$"),
40: ([B % (r"$AC$ --- urinma, $\overset{\smile}{AB}=70^{\circ}$.",
           r"$\angle BAC$."),
      UV, r"$\alpha=70^{\circ}:2=35^{\circ}$."], r"$35^{\circ}$"),
41: ([B % (r"$AC$ --- urinma, $\overset{\smile}{AB}=90^{\circ}$.",
           r"$\angle BAC$."),
      UV, r"$\alpha=90^{\circ}:2=45^{\circ}$."], r"$45^{\circ}$"),
42: ([B % (r"$AD$ --- urinma, $\angle ACB=54^{\circ}$.",
           r"$\angle BAD$."),
      IB + r" $\overset{\smile}{AB}=108^{\circ}$.",
      UV + r" $\alpha=108^{\circ}:2=54^{\circ}$."], r"$54^{\circ}$"),
43: ([B % (r"$AD$ --- urinma, $\angle ACB=48^{\circ}$, "
           r"$\angle BAC=72^{\circ}$.", r"$\angle CAD$."),
      r"Uchburchakda $\angle ABC=180^{\circ}-48^{\circ}-72^{\circ}"
      r"=60^{\circ}$.",
      IB + r" $\overset{\smile}{AC}=120^{\circ}$.",
      UV + r" $\alpha=120^{\circ}:2=60^{\circ}$."], r"$60^{\circ}$"),
44: ([B % (r"$A$ dagi urinma bilan vatarlar $45^{\circ}$ va "
           r"$50^{\circ}$ burchak hosil qiladi.",
           r"$\alpha$, $\beta$, $\gamma$."),
      UV + r" $\overset{\smile}{AB}=100^{\circ}$, "
           r"$\overset{\smile}{AC}=90^{\circ}$.",
      IB + r" $\alpha=\angle ACB=100^{\circ}:2=50^{\circ}$, "
           r"$\gamma=\angle ABC=90^{\circ}:2=45^{\circ}$.",
      r"$\beta=180^{\circ}-45^{\circ}-50^{\circ}=85^{\circ}$."],
     r"$50^{\circ}$; $85^{\circ}$; $45^{\circ}$"),
45: ([B % (r"$AB$ va $AC$ --- urinmalar, yoylar $x$ va $2x$.",
           r"$\angle BAC$."),
      YN + r" $x+2x=360^{\circ}$: $x=120^{\circ}$.",
      UU + r" $\alpha=(240^{\circ}-120^{\circ}):2=60^{\circ}$."],
     r"$60^{\circ}$"),
46: ([B % (r"$AB$ va $AC$ --- urinmalar, yoylar $x$ va $3x$.",
           r"$\angle BAC$."),
      YN + r" $x+3x=360^{\circ}$: $x=90^{\circ}$.",
      UU + r" $\alpha=(270^{\circ}-90^{\circ}):2=90^{\circ}$."],
     r"$90^{\circ}$"),
47: ([B % (r"$AB$, $AC$ --- urinmalar, $\angle BAC=40^{\circ}$; "
           r"$x$ --- katta, $y$ --- kichik yoy.", r"$x/y$."),
      UU + r" $x-y=80^{\circ}$; " + YN + r" $x+y=360^{\circ}$.",
      r"$x=220^{\circ}$, $y=140^{\circ}$: "
      r"$\dfrac{x}{y}=\dfrac{11}{7}$."], r"$\dfrac{11}{7}$"),
48: ([B % (r"$\angle BAC=120^{\circ}$.", r"$x/y$."),
      UU + r" $x-y=240^{\circ}$, $x+y=360^{\circ}$.",
      r"$x=300^{\circ}$, $y=60^{\circ}$: $\dfrac{x}{y}=5$."], r"$5$"),
49: ([B % (r"$AB$, $AC$ --- urinmalar, "
           r"$\overset{\smile}{BC}=230^{\circ}$.", r"$\angle ABC$."),
      YN + r" Ikkinchi yoy $360^{\circ}-230^{\circ}=130^{\circ}$.",
      UV + r" $\beta=130^{\circ}:2=65^{\circ}$."], r"$65^{\circ}$"),
50: ([B % (r"$A$ da urinma o'tkazilgan, $AB=AC$ va urinma bilan $AC$ "
           r"orasidagi burchak $72^{\circ}$.", r"$\angle BAC$."),
      UV + r" $\overset{\smile}{AC}=144^{\circ}$.",
      TY + r" $\overset{\smile}{AB}=144^{\circ}$.",
      YN + r" $\overset{\smile}{BC}=360^{\circ}-288^{\circ}"
           r"=72^{\circ}$.",
      IB + r" $x=72^{\circ}:2=36^{\circ}$."], r"$36^{\circ}$"),
51: ([B % (r"$AB$ --- diametr, $CD=BD$, $\angle ABD=50^{\circ}$.",
           r"$\angle BDC$."),
      IB + r" $\overset{\smile}{AD}=100^{\circ}$, demak "
           r"$\overset{\smile}{DB}=80^{\circ}$.",
      TY + r" $\overset{\smile}{CD}=80^{\circ}$, qolgan "
           r"$\overset{\smile}{AC}=20^{\circ}$.",
      IB + r" $\alpha$ $\overset{\smile}{CAB}=20^{\circ}+180^{\circ}"
           r"=200^{\circ}$ ga tayanadi: $\alpha=100^{\circ}$."],
     r"$100^{\circ}$"),
52: ([B % (r"$AB$ --- diametr, $CD=BD$, "
           r"$\overset{\smile}{AC}=40^{\circ}$.", r"$\angle ABD$."),
      TY + r" $\overset{\smile}{CD}=\overset{\smile}{DB}"
           r"=(180^{\circ}-40^{\circ}):2=70^{\circ}$.",
      r"$\overset{\smile}{AD}=40^{\circ}+70^{\circ}=110^{\circ}$.",
      IB + r" $\alpha=110^{\circ}:2=55^{\circ}$."], r"$55^{\circ}$"),
53: ([B % (r"$AB=BC=CD$, $\overset{\smile}{AD}=120^{\circ}$.",
           r"$\angle BCD$."),
      TY + r" Har biri $(360^{\circ}-120^{\circ}):3=80^{\circ}$.",
      IB + r" $\alpha$ $\overset{\smile}{BAD}=80^{\circ}+120^{\circ}"
           r"=200^{\circ}$ ga tayanadi: $\alpha=100^{\circ}$."],
     r"$100^{\circ}$"),
54: ([B % (r"$AB=BC=CD=DE$, $\overset{\smile}{AE}=80^{\circ}$.",
           r"$\angle ABC$."),
      TY + r" Har biri $(360^{\circ}-80^{\circ}):4=70^{\circ}$.",
      IB + r" $\alpha$ $\overset{\smile}{AEDC}=80^{\circ}+70^{\circ}"
           r"+70^{\circ}=220^{\circ}$ ga tayanadi: $\alpha=110^{\circ}$."],
     r"$110^{\circ}$"),
55: ([B % (r"$AB\parallel CD$, $\angle ADC=20^{\circ}$.",
           r"$\angle BCD$."),
      IB + r" $\overset{\smile}{AC}=40^{\circ}$.",
      PV + r" $\overset{\smile}{BD}=40^{\circ}$.",
      IB + r" $x=40^{\circ}:2=20^{\circ}$."], r"$20^{\circ}$"),
56: ([B % (r"$AB$ --- diametr, $AB\parallel CD$, "
           r"$\angle BAD=40^{\circ}$.", r"$\angle COD$."),
      IB + r" $\overset{\smile}{BD}=80^{\circ}$.",
      PV + r" $\overset{\smile}{AC}=80^{\circ}$.",
      r"Yuqorigi yarim aylanada "
      r"$\overset{\smile}{CD}=180^{\circ}-80^{\circ}-80^{\circ}"
      r"=20^{\circ}$.",
      MB + r" $\alpha=20^{\circ}$."], r"$20^{\circ}$"),
57: ([B % (r"Ikki aylana $B$ da urinadi, umumiy urinma ularni $A$ va "
           r"$C$ da uradi.", r"$\angle ABC$."),
      r"$B$ dagi umumiy urinmani $BT$ deb olamiz. " + UV +
      r" $\angle TBA=\angle BAC$ va $\angle TBC=\angle BCA$.",
      r"$\angle ABC=\angle TBA+\angle TBC=\angle BAC+\angle BCA$; "
      r"uchburchakda ular yig'indisi $180^{\circ}-\angle ABC$.",
      r"$2\angle ABC=180^{\circ}$: $\alpha=90^{\circ}$."],
     r"$90^{\circ}$"),
58: ([B % (r"Aylanalar $B$ da urinadi, urinma $A$ va $C$ da uradi; "
           r"$\angle BAC=40^{\circ}$, $D$ --- kichik aylanada.",
           r"$\angle BDC$."),
      r"57-masaladagidek $\angle ABC=90^{\circ}$, demak "
      r"$\angle BCA=180^{\circ}-90^{\circ}-40^{\circ}=50^{\circ}$.",
      UV + r" Kichik aylanada $\overset{\smile}{BC}=100^{\circ}$.",
      IB + r" $\alpha=100^{\circ}:2=50^{\circ}$."], r"$50^{\circ}$"),
59: ([B % (r"$\angle AEB=32^{\circ}$ ($E$ --- katta aylanada).",
           r"$\angle BDC$."),
      IB + r" Katta aylanada $\overset{\smile}{AB}=64^{\circ}$.",
      UV + r" Urinma bilan $AB$ orasidagi burchak $32^{\circ}$, "
           r"ya'ni $\angle BAC=32^{\circ}$.",
      r"$\angle ABC=90^{\circ}$ (57-masala), demak "
      r"$\angle BCA=58^{\circ}$.",
      UV + r" Kichik aylanada $\overset{\smile}{BC}=116^{\circ}$; "
      + IB + r" $\alpha=58^{\circ}$."], r"$58^{\circ}$"),
60: ([B % (r"$\angle ABD=33^{\circ}$, $\angle DBC=57^{\circ}$, "
           r"$\angle ADB=36^{\circ}$, $\angle BDC=54^{\circ}$.",
           r"$\angle ACD$."),
      r"$\angle ABC=33^{\circ}+57^{\circ}=90^{\circ}$ va "
      r"$\angle ADC=36^{\circ}+54^{\circ}=90^{\circ}$.",
      r"$\angle ABC+\angle ADC=180^{\circ}$, demak $A$, $B$, $C$, $D$ "
      r"bitta aylanada yotadi (" + TB + r" teskarisi).",
      BY + r" $x=\angle ABD=33^{\circ}$ (ikkalasi "
           r"$\overset{\smile}{AD}$ ga tayangan)."], r"$33^{\circ}$"),
61: ([B % (r"$\angle ABD=48^{\circ}$, $\angle DBC=54^{\circ}$, "
           r"$\angle ADB=46^{\circ}$, $\angle BDC=32^{\circ}$.",
           r"$\angle BAC$."),
      r"$\angle ABC=102^{\circ}$, $\angle ADC=78^{\circ}$; "
      r"yig'indisi $180^{\circ}$ --- to'rtburchak ichki chizilgan.",
      BY + r" $\alpha=\angle BDC=32^{\circ}$ (ikkalasi "
           r"$\overset{\smile}{BC}$ ga tayangan)."], r"$32^{\circ}$"),
62: ([B % (r"Ikki aylana $E$ va $F$ da kesishadi; $A,E,B$ va $D,F,C$ "
           r"--- to'g'ri chiziqlar, $\angle DAB=72^{\circ}$.",
           r"$\angle ABC$."),
      TB + r" Birinchi aylanada $\angle AEF=180^{\circ}-\angle DAB$; "
           r"ikkinchisida $\angle FEB=180^{\circ}-\angle ABC$ "
           r"munosabatlari $AD\parallel BC$ ekanini beradi.",
      r"Parallel chiziqlarda ichki bir tomonli burchaklar: "
      r"$x=180^{\circ}-72^{\circ}=108^{\circ}$."], r"$108^{\circ}$"),
63: ([B % (r"Xuddi shu chizma, $\angle BCD=100^{\circ}$.",
           r"$\angle ADC$."),
      r"$AD\parallel BC$ (62-masala).",
      r"$x=180^{\circ}-100^{\circ}=80^{\circ}$."], r"$80^{\circ}$"),
64: ([B % (r"$P$ --- tashqi nuqta, $PBA$ va $PCD$ --- kesuvchilar, "
           r"$O$ --- $AC$ va $BD$ ning kesishmasi; "
           r"$\angle APD=40^{\circ}$, $\angle AOD=70^{\circ}$.",
           r"$\angle BDC$."),
      KV + r" $\overset{\smile}{AD}+\overset{\smile}{BC}"
           r"=140^{\circ}$.",
      KE + r" $\overset{\smile}{AD}-\overset{\smile}{BC}"
           r"=80^{\circ}$.",
      r"Shundan $\overset{\smile}{AD}=110^{\circ}$, "
      r"$\overset{\smile}{BC}=30^{\circ}$.",
      IB + r" $x=30^{\circ}:2=15^{\circ}$."], r"$15^{\circ}$"),
65: ([B % (r"$\angle AED=50^{\circ}$ ($E$ --- vatarlar kesishmasi), "
           r"$\angle BDC=20^{\circ}$.", r"$\angle APD$."),
      IB + r" $\overset{\smile}{BC}=40^{\circ}$.",
      KV + r" $50^{\circ}=(\overset{\smile}{AD}+40^{\circ}):2$: "
           r"$\overset{\smile}{AD}=60^{\circ}$.",
      KE + r" $x=(60^{\circ}-40^{\circ}):2=10^{\circ}$."],
     r"$10^{\circ}$"),
66: ([B % (r"Uchta aylana juft-jufti bilan $D$, $E$, $F$ nuqtalarda "
           r"kesishadi; $\angle DBE=40^{\circ}$, "
           r"$\angle FCE=30^{\circ}$.", r"$\angle DAF$."),
      r"Har bir aylanada ichki chizilgan to'rtburchak hosil bo'ladi; "
      + TB + r" ni uch marta yozib, $DEF$ uchburchak burchaklarini "
      r"$A$, $B$, $C$ orqali ifodalaymiz.",
      r"Natijada $\angle DAF+\angle DBE+\angle FCE=90^{\circ}$.",
      r"$x=90^{\circ}-40^{\circ}-30^{\circ}=20^{\circ}$."],
     r"$20^{\circ}$"),
67: ([B % (r"$\angle DBE=2x$, $\angle FCE=3x$, $\angle DAF=x$.",
           r"$x$."),
      r"66-masaladagi munosabat: yig'indi $90^{\circ}$.",
      r"$x+2x+3x=90^{\circ}$: $x=15^{\circ}$."], r"$15^{\circ}$"),
68: ([B % (r"$\angle CAB=20^{\circ}$, $\angle ABC=120^{\circ}$, "
           r"$\angle DAB=\angle DCB$.", r"$\angle ADB$."),
      r"$\angle DAB=\angle DCB$ --- $DB$ kesmasi $A$ va $C$ dan bir "
      r"xil burchak ostida ko'rinadi, demak $A$, $D$, $C$, $B$ bitta "
      r"aylanada yotadi.",
      r"Uchburchakda $\angle BCA=180^{\circ}-20^{\circ}-120^{\circ}"
      r"=40^{\circ}$.",
      BY + r" $x=\angle ACB=40^{\circ}$."], r"$40^{\circ}$"),
69: ([B % (r"$\angle ABD=30^{\circ}$, $\angle BDC=72^{\circ}$, "
           r"$BE=EC$; $K=BD\cap AE$.", r"$\angle DKE$."),
      IB + r" $\overset{\smile}{AD}=60^{\circ}$, "
           r"$\overset{\smile}{BC}=144^{\circ}$.",
      TY + r" $\overset{\smile}{BE}=\overset{\smile}{EC}"
           r"=72^{\circ}$.",
      YN + r" $\overset{\smile}{DC}+\overset{\smile}{AB}"
           r"=360^{\circ}-60^{\circ}-144^{\circ}=156^{\circ}$.",
      KV + r" $x=(\overset{\smile}{DE}+\overset{\smile}{AB}):2"
           r"=(156^{\circ}+72^{\circ}):2=114^{\circ}$."],
     r"$114^{\circ}$"),
70: ([B % (r"$\angle BAC=60^{\circ}$.", r"$\angle BOC$."),
      IB + r" $\overset{\smile}{BC}=120^{\circ}$.",
      MB + r" $\angle BOC=120^{\circ}$."], r"$120^{\circ}$"),
71: ([B % (r"$\angle BAC=50^{\circ}$, $\angle ABO=30^{\circ}$.",
           r"$\angle ACO$."),
      RD + r" $\angle OAB=\angle OBA=30^{\circ}$.",
      r"$\angle OAC=50^{\circ}-30^{\circ}=20^{\circ}$.",
      RD + r" $\angle ACO=20^{\circ}$."], r"$20^{\circ}$"),
72: ([B % (r"$AB$ --- diametr, $\angle ABC=65^{\circ}$.",
           r"$\angle ACO$."),
      DI + r" $\angle ACB=90^{\circ}$, demak "
           r"$\angle BAC=25^{\circ}$.",
      RD + r" $\angle ACO=\angle OAC=25^{\circ}$."], r"$25^{\circ}$"),
73: ([B % (r"$A$, $B$, $C$, $D$ --- ketma-ket, "
           r"$\angle ABC=50^{\circ}$.", r"$\angle ADC$."),
      TB, r"$\angle ADC=180^{\circ}-50^{\circ}=130^{\circ}$."],
     r"$130^{\circ}$"),
74: ([B % (r"$A$, $B$, $C$, $D$ --- ketma-ket, "
           r"$\angle ACB=40^{\circ}$.", r"$\angle ADB$."),
      BY + r" Ikkalasi ham $\overset{\smile}{AB}$ ga tayangan.",
      r"$\angle ADB=40^{\circ}$."], r"$40^{\circ}$"),
75: ([B % (r"$MN$ vatari $140^{\circ}$ li yoyni tortadi.",
           r"Kichik yoy nuqtasidan ko'rinish burchagi."),
      YN + r" Ikkinchi yoy $360^{\circ}-140^{\circ}=220^{\circ}$.",
      IB + r" Kichik yoy nuqtasidan burchak katta yoyga tayanadi: "
           r"$220^{\circ}:2=110^{\circ}$."], r"$110^{\circ}$"),
76: ([B % (r"Vatar radiusga teng.", r"Urinmalar orasidagi burchak."),
      r"Vatar radiusga teng bo'lsa markaz bilan teng tomonli "
      r"uchburchak hosil bo'ladi: $\overset{\smile}{AB}=60^{\circ}$.",
      UU + r" $180^{\circ}-60^{\circ}=120^{\circ}$."], r"$120^{\circ}$"),
77: ([B % (r"$A$ tashqi nuqta, $ABC$ va $ADE$ kesuvchilar; "
           r"$\overset{\smile}{DE}=\overset{\smile}{EC}"
           r"=\overset{\smile}{CB}=3\overset{\smile}{DB}$.",
           r"Kesuvchilar orasidagi burchak."),
      YN + r" $\overset{\smile}{DB}=t$ desak "
           r"$3t+3t+3t+t=360^{\circ}$: $t=36^{\circ}$.",
      KE + r" Katta yoy $\overset{\smile}{CE}=108^{\circ}$, kichigi "
           r"$\overset{\smile}{BD}=36^{\circ}$.",
      r"$(108^{\circ}-36^{\circ}):2=36^{\circ}$."], r"$36^{\circ}$"),
78: ([B % (r"$\overset{\smile}{AB}:\overset{\smile}{BC}:"
           r"\overset{\smile}{CD}:\overset{\smile}{DA}=4:3:4:7$.",
           r"$\angle BAC$."),
      YN + r" $18t=360^{\circ}$: $t=20^{\circ}$, demak "
           r"$\overset{\smile}{BC}=60^{\circ}$.",
      IB + r" $\angle BAC=60^{\circ}:2=30^{\circ}$."], r"$30^{\circ}$"),
79: ([B % (r"$\overset{\smile}{AB}:\overset{\smile}{BC}:"
           r"\overset{\smile}{CA}=16:15:14$; $CD$ --- $C$ dagi "
           r"urinma, $B$ va $D$ $AC$ ning bir tomonida.",
           r"$\angle DCA$."),
      YN + r" $45t=360^{\circ}$: $t=8^{\circ}$; "
           r"$\overset{\smile}{AB}=128^{\circ}$, "
           r"$\overset{\smile}{BC}=120^{\circ}$, "
           r"$\overset{\smile}{CA}=112^{\circ}$.",
      UV + r" $D$ va $B$ bir tomonda bo'lgani uchun burchak "
           r"$\overset{\smile}{CBA}=120^{\circ}+128^{\circ}"
           r"=248^{\circ}$ yoyiga mos keladi.",
      r"$\angle DCA=248^{\circ}:2=124^{\circ}$."], r"$124^{\circ}$"),
80: ([B % (r"$AB$, $AC$ --- vatarlar; $B$ va $C$ dagi urinmalar $M$ "
           r"da kesishadi; $\angle BAC=35^{\circ}$.", r"$\angle BMC$."),
      IB + r" $\overset{\smile}{BC}=70^{\circ}$ ($A$ ni o'z ichiga "
           r"olmagan yoy).",
      UU + r" $\angle BMC=180^{\circ}-70^{\circ}=110^{\circ}$."],
     r"$110^{\circ}$"),
81: ([B % (r"$AB$ --- urinma, $X$ --- $A$ ga eng yaqin, $Y$ --- eng "
           r"uzoq nuqta; $\angle BAX=50^{\circ}$.",
           r"$BY$ ni kichik yoy nuqtasidan ko'rish burchagi."),
      r"$XY$ --- $A$ dan o'tuvchi diametr; $OB\perp AB$, demak "
      r"$\angle AOB=90^{\circ}-50^{\circ}=40^{\circ}$.",
      MB + r" $\overset{\smile}{BX}=40^{\circ}$, demak "
           r"$\overset{\smile}{BY}=180^{\circ}-40^{\circ}=140^{\circ}$.",
      IB + r" Kichik yoy nuqtasidan burchak katta yoyga tayanadi: "
           r"$(360^{\circ}-140^{\circ}):2=110^{\circ}$."],
     r"$110^{\circ}$"),
82: ([B % (r"To'rt yoy maxraji $3$ bo'lgan geometrik progressiya.",
           r"To'rtburchakning kichik burchagi."),
      YN + r" $t(1+3+9+27)=360^{\circ}$: $t=9^{\circ}$; yoylar "
           r"$9^{\circ}$, $27^{\circ}$, $81^{\circ}$, $243^{\circ}$.",
      IB + r" Har bir burchak qarama-qarshi ikki yoyning yarim "
           r"yig'indisi: $54^{\circ}$, $162^{\circ}$, $126^{\circ}$, "
           r"$18^{\circ}$.",
      r"Eng kichigi $18^{\circ}$."], r"$18^{\circ}$"),
83: ([B % (r"To'rt yoy maxraji $2$ bo'lgan geometrik progressiya.",
           r"Diagonallar orasidagi kichik burchak."),
      YN + r" $t(1+2+4+8)=360^{\circ}$: $t=24^{\circ}$; yoylar "
           r"$24^{\circ}$, $48^{\circ}$, $96^{\circ}$, $192^{\circ}$.",
      KV + r" Burchaklar $(24^{\circ}+96^{\circ}):2=60^{\circ}$ va "
           r"$(48^{\circ}+192^{\circ}):2=120^{\circ}$.",
      r"Kichigi $60^{\circ}$."], r"$60^{\circ}$"),
84: ([B % (r"$A$, $B$, $C$, $D$, $E$ --- ketma-ket; "
           r"$\angle BAC=20^{\circ}$, $\angle CBD=50^{\circ}$, "
           r"$\angle BEA=40^{\circ}$.",
           r"$OAD$ uchburchak burchaklari."),
      IB + r" $\overset{\smile}{BC}=40^{\circ}$, "
           r"$\overset{\smile}{CD}=100^{\circ}$, "
           r"$\overset{\smile}{AB}=80^{\circ}$.",
      r"$\overset{\smile}{ABCD}=80^{\circ}+40^{\circ}+100^{\circ}"
      r"=220^{\circ}$, demak qarshi yoy $140^{\circ}$.",
      MB + r" $\angle AOD=140^{\circ}$.",
      RD + r" Asosdagi burchaklar "
           r"$(180^{\circ}-140^{\circ}):2=20^{\circ}$."],
     r"$140^{\circ}$; $20^{\circ}$; $20^{\circ}$"),
85: ([B % (r"$\angle ACB=100^{\circ}$, $\angle ABC=50^{\circ}$; "
           r"markazi $C$, radiusi $CA$ bo'lgan aylana $AB$ ni $D$, "
           r"$CB$ ni $E$ da kesadi.", r"$AD$ va $DE$ orasidagi "
           r"o'tkir burchak."),
      r"Uchburchakda $\angle BAC=180^{\circ}-100^{\circ}-50^{\circ}"
      r"=30^{\circ}$.",
      r"$A$, $D$, $E$ --- markazi $C$ bo'lgan aylanada; "
      r"$\angle ACE=\angle ACB=100^{\circ}$ --- markaziy burchak.",
      IB + r" $\angle ADE=100^{\circ}:2=50^{\circ}$."], r"$50^{\circ}$"),
86: ([B % (r"$\angle A=50^{\circ}$, $\angle C=75^{\circ}$; $BD$ --- "
           r"balandlik, $BD$ diametrli aylana $AB$ ni $X$, $BC$ ni "
           r"$Y$ da kesadi.", r"$BD$ va $XY$ orasidagi o'tkir "
           r"burchak."),
      DI + r" $\angle BXD=\angle BYD=90^{\circ}$.",
      r"$ABD$ to'g'ri burchakli: $\angle ABD=40^{\circ}$, demak "
      r"$BXD$ da $\angle XDB=50^{\circ}$.",
      BY + r" $\angle XYB=\angle XDB=50^{\circ}$.",
      r"$\angle DBC=90^{\circ}-75^{\circ}=15^{\circ}$; $XY$ va $BD$ "
      r"kesishgan uchburchakda uchinchi burchak "
      r"$180^{\circ}-50^{\circ}-15^{\circ}=115^{\circ}$, o'tkiri "
      r"$65^{\circ}$."], r"$65^{\circ}$"),
87: ([B % (r"$\angle A=40^{\circ}$, $\angle B=65^{\circ}$, "
           r"$\angle C=75^{\circ}$; $D$, $E$, $F$ --- $H$ ning "
           r"$AB$, $BC$, $CA$ ga nisbatan simmetriklari.",
           r"$DEF$ burchaklari."),
      r"Ortomarkazning tomonga nisbatan simmetrigi tashqi chizilgan "
      r"aylanada yotadi, ya'ni $D$, $E$, $F$ shu aylanada.",
      r"Balandlik yoyni bo'ladi: $\overset{\smile}{AD}"
      r"=2(90^{\circ}-\angle A)=100^{\circ}$, "
      r"$\overset{\smile}{DB}=2(90^{\circ}-\angle B)=50^{\circ}$; "
      r"xuddi shunday $\overset{\smile}{BE}=50^{\circ}$, "
      r"$\overset{\smile}{EC}=30^{\circ}$, "
      r"$\overset{\smile}{CF}=30^{\circ}$, "
      r"$\overset{\smile}{FA}=100^{\circ}$.",
      IB + r" $\angle D=(30^{\circ}+30^{\circ}):2=30^{\circ}$, "
           r"$\angle E=(100^{\circ}+100^{\circ}):2=100^{\circ}$, "
           r"$\angle F=(50^{\circ}+50^{\circ}):2=50^{\circ}$."],
     r"$30^{\circ}$; $100^{\circ}$; $50^{\circ}$"),
88: ([B % (r"$\angle A=30^{\circ}$, $\angle B=80^{\circ}$, "
           r"$\angle C=70^{\circ}$; $D$, $E$, $F$ --- ichki chizilgan "
           r"aylana markazi $I$ ning $AB$, $BC$, $CA$ ga nisbatan "
           r"simmetriklari.", r"$DEF$ burchaklari."),
      r"$ID=IE=IF=2r$ --- demak $D$, $E$, $F$ markazi $I$ bo'lgan "
      r"aylanada yotadi va $I$ --- $DEF$ ning tashqi markazi.",
      r"$ID\perp AB$, $IE\perp BC$, $IF\perp CA$, shuning uchun "
      r"$\angle DIE=180^{\circ}-\angle B=100^{\circ}$, "
      r"$\angle EIF=180^{\circ}-\angle C=110^{\circ}$, "
      r"$\angle FID=180^{\circ}-\angle A=150^{\circ}$.",
      IB + r" $\angle D=110^{\circ}:2=55^{\circ}$, "
           r"$\angle E=150^{\circ}:2=75^{\circ}$, "
           r"$\angle F=100^{\circ}:2=50^{\circ}$."],
     r"$55^{\circ}$; $75^{\circ}$; $50^{\circ}$"),
89: ([B % (r"$\angle A=45^{\circ}$, $\angle B=50^{\circ}$, "
           r"$\angle C=85^{\circ}$; $D$, $E$, $F$ --- $H$ ning $AB$, "
           r"$BC$, $CA$ tomonlar o'rtalariga nisbatan simmetriklari.",
           r"$DEF$ burchaklari."),
      r"Ortomarkazning tomon o'rtasiga nisbatan simmetrigi qarshi "
      r"uchning diametral qarshi nuqtasi: $D$ --- $C$ ning, $E$ --- "
      r"$A$ ning, $F$ --- $B$ ning antipodi.",
      r"Diametral almashtirish aylanani o'ziga o'tkazadi va "
      r"uchburchakni teng uchburchakka aylantiradi.",
      r"$\angle D=\angle C=85^{\circ}$, $\angle E=\angle A"
      r"=45^{\circ}$, $\angle F=\angle B=50^{\circ}$."],
     r"$85^{\circ}$; $45^{\circ}$; $50^{\circ}$"),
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
    kutilgan = list(range(1, JAMI + 1))
    if raqamlar != kutilgan:
        yoq = sorted(set(kutilgan) - set(raqamlar))
        raise SystemExit("XATO: masalalar to'liq emas: %s" % yoq)
    for nom, jadval in (("usul", USUL), ("ball", BALL),
                        ("yechim", YECHIMLAR)):
        yoq = sorted(set(kutilgan) - set(jadval))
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
            kalit = "idcgeo-b19-kitob-%03d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 19-bob, %d-masala" % n)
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
                        'IDC 19-bob, kitob tartibi')""",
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
    p = argparse.ArgumentParser(description="IDC 19-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    misollar = asldan_oqi()
    tekshiruvlar(misollar)

    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b19.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)

    n = yoz(misollar, a.db, a.tekshir)
    print("Masalalar: %d (chizmali: %d)" % (n["jami"], n["chizmali"]))
    print("Qo'shildi: %d, yangilandi: %d" % (n["qoshildi"], n["yangilandi"]))


if __name__ == "__main__":
    main()
