# -*- coding: utf-8 -*-
"""IDC "Geometriya" 1-bobining 82 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Masala matni va chizmalari `IDC_geometriya_1-mavzu_asl.tex` faylidan
o'qiladi -- u kitob betma-bet ko'chirilgan, 82/82 masala va 38 chizma
tekshirilgan. Bu skript ularga yechim qadamlarini biriktiradi.

`source_number` = kitobdagi tartib raqami (1..82). Hujjat shu raqam
bo'yicha tuzilganda kitob bilan 1 ga 1 mos tushadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob1_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob1_kitob.py
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ASL = (ILDIZ / "oquv_materiallari" / "matematika" /
       "IDC_geometriya_1-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-232.json"

SUBTOPIC = 153
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 1-bob"

# masala -> usul tartibi (method_types."order")
USUL = {
    1: 13, 2: 13, 9: 13, 10: 13, 11: 13,
    3: 14, 4: 14, 5: 14, 6: 14, 12: 14, 13: 14, 74: 14,
    7: 15, 8: 15,
    14: 16, 15: 16,
    16: 8, 17: 8, 18: 8, 19: 8, 20: 8,
    21: 1, 22: 1, 23: 1, 24: 1, 25: 1, 30: 1, 66: 1, 67: 1, 68: 1, 69: 1,
    26: 3,
    27: 7, 28: 7, 29: 7,
    31: 2, 32: 2,
    33: 4, 34: 4, 35: 4, 72: 4, 73: 4, 77: 4, 78: 4,
    36: 9, 37: 9, 38: 9,
    39: 17, 40: 17, 41: 17, 42: 17, 43: 17, 44: 17, 45: 17, 46: 17,
    47: 17, 48: 17, 49: 17, 50: 17, 51: 17,
    52: 5, 53: 5, 54: 5, 55: 5, 56: 5, 57: 5,
    58: 5, 59: 5, 60: 5, 61: 5, 80: 5,
    62: 19, 63: 19, 64: 19, 65: 19,
    70: 20, 71: 20,
    75: 18, 76: 18,
    79: 11,
    81: 12, 82: 12,
}

BALL = {
    1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 3, 9: 2, 10: 2, 11: 3,
    12: 4, 13: 4, 14: 4, 15: 4, 16: 1, 17: 1, 18: 2, 19: 2, 20: 3,
    21: 1, 22: 2, 23: 2, 24: 3, 25: 3, 26: 2, 27: 4, 28: 3, 29: 3, 30: 4,
    31: 2, 32: 4, 33: 1, 34: 2, 35: 3, 36: 3, 37: 4, 38: 5, 39: 1, 40: 2,
    41: 2, 42: 2, 43: 2, 44: 2, 45: 2, 46: 2, 47: 2, 48: 3, 49: 2, 50: 2,
    51: 3, 52: 1, 53: 1, 54: 1, 55: 1, 56: 2, 57: 2, 58: 3, 59: 3, 60: 3,
    61: 3, 62: 1, 63: 1, 64: 1, 65: 1, 66: 4, 67: 4, 68: 5, 69: 5, 70: 3,
    71: 4, 72: 2, 73: 2, 74: 3, 75: 3, 76: 3, 77: 4, 78: 4, 79: 5,
    80: 5, 81: 5, 82: 5,
}
DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

B = "Berilgan: %s Topish kerak: %s"

# masala -> (qadamlar ro'yxati, javob)
YECHIMLAR = {
1: ([B % ("$AB=12$, $BC=8$.", "$AC$."),
     "$B$ nuqta $A$ va $C$ orasida yotadi, shuning uchun $AC=AB+BC$.",
     "$AC=12+8=20$."], "$AC=20$"),
2: ([B % ("$AB=18$, $AC=30$.", "$BC$."),
     "$AC=AB+BC$ dan $BC=AC-AB$.",
     "$BC=30-18=12$."], "$BC=12$"),
3: ([B % ("$AB:BC=4:3$, $AC=42$.", "$BC$."),
     "$AB=4k$, $BC=3k$ deb olamiz; $AC=AB+BC=7k$.",
     "$7k=42$, demak $k=6$.",
     "$BC=3k=18$."], "$BC=18$"),
4: ([B % ("$AB:BC=5:4$, $AC=36$.", "$AB$."),
     "$AB=5k$, $BC=4k$; $AC=9k$.",
     "$9k=36$, demak $k=4$.",
     "$AB=5k=20$."], "$AB=20$"),
5: ([B % ("$AB:BD:DC=2:2:3$.", r"$\dfrac{AB}{BC}$."),
     "$AB=2k$, $BD=2k$, $DC=3k$ deb olamiz.",
     "$D$ nuqta $B$ va $C$ orasida: $BC=BD+DC=5k$.",
     r"$\dfrac{AB}{BC}=\dfrac{2k}{5k}=\dfrac{2}{5}$."], r"$\dfrac{2}{5}$"),
6: ([B % ("$AB:BD:DC=2:2:3$.", r"$\dfrac{AB+CD}{BD}$."),
     "$AB=2k$, $BD=2k$, $CD=DC=3k$.",
     r"$\dfrac{AB+CD}{BD}=\dfrac{2k+3k}{2k}=\dfrac{5}{2}$."], r"$\dfrac{5}{2}$"),
7: ([B % ("$AD=DE$, $EC=CB$, $AB=48$.", "$DC$."),
     "$AB=AD+DE+EC+CB$.",
     "$AD=DE$ va $EC=CB$ bo'lgani uchun $AB=2(DE+EC)=2\\cdot DC$.",
     "$DC=48:2=24$."], "$DC=24$"),
8: ([B % ("$AD=DE$, $EC=CB$, $CD=20$.", "$AB$."),
     "$AB=2\\cdot DC$ (7-masaladagi kabi).",
     "$AB=2\\cdot20=40$."], "$AB=40$"),
9: ([B % ("$AB=2x+1$, $BD=2x+3$, $DC=x$, $AC=34$.", "$x$."),
     "$AC=AB+BD+DC$.",
     "$(2x+1)+(2x+3)+x=34$, ya'ni $5x+4=34$.",
     "$5x=30$, demak $x=6$."], "$x=6$"),
10: ([B % ("$AB=2x+1$, $BD=2x+3$, $DC=x$, $AC=29$.", "$BD$."),
     "$5x+4=29$, demak $x=5$.",
     "$BD=2x+3=13$."], "$BD=13$"),
11: ([B % ("$AB=2x+1$, $BD=2x+3$, $DC=x$, $AD=24$.", "$BC$."),
     "$AD=AB+BD=(2x+1)+(2x+3)=4x+4$.",
     "$4x+4=24$, demak $x=5$.",
     "$BC=BD+DC=(2x+3)+x=3x+3=18$."], "$BC=18$"),
12: ([B % ("$AC:CB=AD:DC=2:1$, $AB=45$.", "$CD$."),
     r"$C$ nuqta $AB$ ni $2:1$ nisbatda bo'ladi: $AC=\dfrac{2}{3}\cdot45=30$.",
     r"$D$ nuqta $AC$ ni $2:1$ nisbatda bo'ladi: $DC=\dfrac{1}{3}\cdot30=10$."],
     "$CD=10$"),
13: ([B % ("$AC:CB=AD:DC=2:1$, $AB=54$.", "$BD$."),
     r"$AC=\dfrac{2}{3}\cdot54=36$, demak $CB=18$.",
     r"$DC=\dfrac{1}{3}\cdot36=12$.",
     "$BD=DC+CB=12+18=30$."], "$BD=30$"),
14: ([B % ("$AB=30$, $AG=15$, $EB=20$.", "$EG$."),
     "$AG$ va $EB$ kesmalar $EG$ bo'lagida ustma-ust tushadi:",
     "$AG+EB=AB+EG$.",
     "$EG=15+20-30=5$."], "$EG=5$"),
15: ([B % ("$AD=5$, $AG=15$, $EB=20$, $AB=30$.", "$DE$."),
     "$AE=AB-EB=30-20=10$.",
     "$DE=AE-AD=10-5=5$."], "$DE=5$"),
16: ([B % (r"$\angle AOB=30^\circ$, $\angle BOC=20^\circ$.", r"$\angle AOC$."),
     r"$OB$ nur $\angle AOC$ ning ichida: $\angle AOC=\angle AOB+\angle BOC$.",
     r"$\angle AOC=30^\circ+20^\circ=50^\circ$."], r"$50^\circ$"),
17: ([B % (r"$\angle AOC=57^\circ$, $\angle BOC=25^\circ$.", r"$\angle AOB$."),
     r"$\angle AOB=\angle AOC-\angle BOC$.",
     r"$\angle AOB=57^\circ-25^\circ=32^\circ$."], r"$32^\circ$"),
18: ([B % (r"$\angle AOB=2x$, $\angle BOC=x$, $\angle AOC=63^\circ$.", "$x$."),
     r"$2x+x=63^\circ$, ya'ni $3x=63^\circ$.",
     r"$x=21^\circ$."], r"$x=21^\circ$"),
19: ([B % (r"$\angle AOB=x$, $\angle BOC=x+20^\circ$, $\angle AOC=110^\circ$.", "$x$."),
     r"$x+(x+20^\circ)=110^\circ$, ya'ni $2x=90^\circ$.",
     r"$x=45^\circ$."], r"$x=45^\circ$"),
20: ([B % (r"$\angle AOB=x-10^\circ$, $\angle BOC=x+20^\circ$, $\angle AOC=120^\circ$.",
           r"$\angle BOC$."),
     r"$(x-10^\circ)+(x+20^\circ)=120^\circ$, ya'ni $2x+10^\circ=120^\circ$.",
     r"$x=55^\circ$.",
     r"$\angle BOC=x+20^\circ=75^\circ$."], r"$\angle BOC=75^\circ$"),
21: ([B % (r"$A$, $O$, $C$ bir to'g'ri chiziqda; $\angle BOC=50^\circ$.",
           r"$\angle AOB$."),
     r"$\angle AOB$ va $\angle BOC$ qo'shni burchaklar: yig'indisi $180^\circ$.",
     r"$\angle AOB=180^\circ-50^\circ=130^\circ$."], r"$130^\circ$"),
22: ([B % (r"$\angle AOB=2x$, $\angle BOC=x$, qo'shni burchaklar.", "$x$."),
     r"$2x+x=180^\circ$, ya'ni $3x=180^\circ$.",
     r"$x=60^\circ$."], r"$x=60^\circ$"),
23: ([B % (r"$\angle AOB=x+20^\circ$, $\angle BOC=x+10^\circ$, qo'shni burchaklar.", "$x$."),
     r"$(x+20^\circ)+(x+10^\circ)=180^\circ$, ya'ni $2x+30^\circ=180^\circ$.",
     r"$x=75^\circ$."], r"$x=75^\circ$"),
24: ([B % (r"Yoyilgan burchak $4x$, $3x$, $2x$ ga bo'lingan.", "$x$."),
     r"$4x+3x+2x=180^\circ$, ya'ni $9x=180^\circ$.",
     r"$x=20^\circ$."], r"$x=20^\circ$"),
25: ([B % (r"$\dfrac{\alpha}{4}=\dfrac{\beta}{5}=\dfrac{\gamma}{3}$, yoyilgan burchak.",
           r"$\alpha$, $\beta$, $\gamma$."),
     r"$\alpha=4k$, $\beta=5k$, $\gamma=3k$ deb olamiz.",
     r"$4k+5k+3k=180^\circ$, ya'ni $12k=180^\circ$, $k=15^\circ$.",
     r"$\alpha=60^\circ$, $\beta=75^\circ$, $\gamma=45^\circ$."],
     r"$\alpha=60^\circ$, $\beta=75^\circ$, $\gamma=45^\circ$"),
26: ([B % (r"$DO\perp OC$, $\angle AOC=110^\circ$.", r"$\angle AOD$."),
     r"$DO\perp OC$ bo'lgani uchun $\angle DOC=90^\circ$.",
     r"$O$ dan uchta nur chiqadi, ular atrofidagi to'liq burchak "
     r"$360^\circ$.",
     r"$\angle AOD=360^\circ-\angle DOC-\angle COA="
     r"360^\circ-90^\circ-110^\circ=160^\circ$."],
     r"$160^\circ$"),
27: ([B % (r"$DO\perp OC$, $\angle DOA=x+40^\circ$, $\angle AOC=x-10^\circ$.", "$x$."),
     r"Uchala burchak $O$ atrofida to'la burchakni tashkil qiladi.",
     r"$90^\circ+(x+40^\circ)+(x-10^\circ)=360^\circ$.",
     r"$2x+120^\circ=360^\circ$, demak $x=120^\circ$."], r"$x=120^\circ$"),
28: ([B % (r"$O$ atrofidagi burchaklar $4x$, $3x$, $2x$, $x$.", "$x$."),
     r"$4x+3x+2x+x=360^\circ$, ya'ni $10x=360^\circ$.",
     r"$x=36^\circ$."], r"$x=36^\circ$"),
29: ([B % (r"$O$ atrofidagi burchaklar $x+15^\circ$, $x+10^\circ$, $x+20^\circ$.", "$x$."),
     r"$3x+45^\circ=360^\circ$.",
     r"$3x=315^\circ$, demak $x=105^\circ$."], r"$x=105^\circ$"),
30: ([B % (r"$D$, $O$, $B$ bir to'g'ri chiziqda; $AO\perp OC$, $\angle AOB=20^\circ$.",
           r"$\angle DOC$."),
     r"$\angle BOC=\angle AOC-\angle AOB=90^\circ-20^\circ=70^\circ$.",
     r"$\angle DOC$ va $\angle BOC$ qo'shni: $\angle DOC=180^\circ-70^\circ=110^\circ$."],
     r"$110^\circ$"),
31: ([B % (r"$2x-40^\circ$ va $x-10^\circ$ vertikal burchaklar.", "$x$."),
     r"Vertikal burchaklar teng: $2x-40^\circ=x-10^\circ$.",
     r"$x=30^\circ$."], r"$x=30^\circ$"),
32: ([B % (r"$\angle AOC+\angle BOD=50^\circ$.", r"$\angle AOD$."),
     r"$\angle AOC$ va $\angle BOD$ vertikal burchaklar, demak teng.",
     r"Har biri $50^\circ:2=25^\circ$.",
     r"$\angle AOD$ ularning qo'shnisi: $180^\circ-25^\circ=155^\circ$."],
     r"$155^\circ$"),
33: ([B % (r"$OC$ -- $\angle AOB$ bissektrisasi, $\angle BOC=25^\circ$.",
           r"$\angle AOB$."),
     r"Bissektrisa burchakni teng ikkiga bo'ladi.",
     r"$\angle AOB=2\cdot25^\circ=50^\circ$."], r"$50^\circ$"),
34: ([B % (r"$A$, $O$, $B$ bir to'g'ri chiziqda; $OD$ -- $\angle COB$ bissektrisasi, "
           r"$\angle BOD=30^\circ$.", r"$\angle AOC$."),
     r"$\angle COB=2\cdot30^\circ=60^\circ$.",
     r"$\angle AOC=180^\circ-60^\circ=120^\circ$."], r"$120^\circ$"),
35: ([B % (r"$\angle COB=32^\circ$, $\angle DOC=86^\circ$, $OE$ -- $\angle AOD$ "
           r"bissektrisasi.", r"$\alpha$."),
     r"$\angle AOD=180^\circ-86^\circ-32^\circ=62^\circ$.",
     r"$\alpha=62^\circ:2=31^\circ$."], r"$\alpha=31^\circ$"),
36: ([B % (r"$A$, $O$, $B$ bir to'g'ri chiziqda; $OE$ -- $\angle AOC$ ning, "
           r"$OD$ -- $\angle COB$ ning bissektrisasi.", r"$\angle EOD$."),
     r"$\angle EOD=\dfrac{\angle AOC}{2}+\dfrac{\angle COB}{2}"
     r"=\dfrac{\angle AOC+\angle COB}{2}$.",
     r"$\angle AOC+\angle COB=180^\circ$, demak $\angle EOD=90^\circ$."],
     r"$90^\circ$"),
37: ([B % (r"$\angle AOB=130^\circ$; $OE$ -- $\angle AOC$ ning, $OD$ -- $\angle COB$ "
           r"ning bissektrisasi.", r"$\angle EOD$."),
     r"$\angle EOD=\dfrac{\angle AOC}{2}+\dfrac{\angle COB}{2}"
     r"=\dfrac{\angle AOB}{2}$.",
     r"$\angle EOD=130^\circ:2=65^\circ$."], r"$65^\circ$"),
38: ([B % (r"$\angle AOB=140^\circ$, $\angle GOC=40^\circ$; $OE$ -- $\angle AOG$ ning, "
           r"$OD$ -- $\angle COB$ ning bissektrisasi.", r"$\angle EOD$."),
     r"$\angle AOG+\angle COB=\angle AOB-\angle GOC=140^\circ-40^\circ=100^\circ$.",
     r"$\angle EOG+\angle COD=\dfrac{100^\circ}{2}=50^\circ$.",
     r"$\angle EOD=50^\circ+\angle GOC=50^\circ+40^\circ=90^\circ$."], r"$90^\circ$"),
39: ([B % ("$A$, $B$, $C$ shu tartibda; $AB=500$ cm, $BC=400$ cm.", "$AC$."),
     "$B$ nuqta $A$ va $C$ orasida: $AC=AB+BC$.",
     "$AC=500+400=900$ (cm)."], "$AC=900$ cm"),
40: ([B % ("$A$, $C$, $B$ shu tartibda; $AB=600$ cm, $BC=200$ cm.", "$AC$."),
     "$C$ nuqta $A$ va $B$ orasida: $AB=AC+CB$.",
     "$AC=600-200=400$ (cm)."], "$AC=400$ cm"),
41: ([B % ("$C$, $A$, $B$ shu tartibda; $AB=500$ cm, $BC=700$ cm.", "$AC$."),
     "$A$ nuqta $C$ va $B$ orasida: $BC=AC+AB$.",
     "$AC=700-500=200$ (cm)."], "$AC=200$ cm"),
42: ([B % ("$A$, $B$, $C$ bir to'g'ri chiziqda; $AB=600$ cm, $BC=400$ cm.", "$AC$."),
     "Nuqtalar tartibi berilmagan, shuning uchun ikki hol bor.",
     "$C$ nuqta $B$ dan tashqarida: $AC=600+400=1000$ (cm).",
     "$C$ nuqta $A$ va $B$ orasida: $AC=600-400=200$ (cm)."],
     "$AC=1000$ cm yoki $AC=200$ cm"),
43: ([B % ("$A$, $B$, $C$ bir to'g'ri chiziqda; $AB=900$ cm, $BC=400$ cm.", "$AC$."),
     "Ikki hol: $AC=900+400=1300$ (cm) yoki $AC=900-400=500$ (cm)."],
     "$AC=1300$ cm yoki $AC=500$ cm"),
44: ([B % ("$A$, $B$, $C$ bir to'g'ri chiziqda; $AB=1200$ cm, $BC=400$ cm.", "$AC$."),
     "Ikki hol: $AC=1200+400=1600$ (cm) yoki $AC=1200-400=800$ (cm)."],
     "$AC=1600$ cm yoki $AC=800$ cm"),
45: ([B % ("$AB=500$, $BC=400$.", "$AC$."),
     "Masalada $A$, $B$, $C$ nuqtalar bir to'g'ri chiziqda "
     "yotishi aytilmagan.",
     "Ular uchburchak uchlari ham bo'lishi mumkin: u holda "
     "$100<AC<900$ oralig'idagi istalgan qiymat bo'ladi.",
     "Shuning uchun $AC$ ning aniq qiymati topilmaydi."],
     "Aniqlab bo'lmaydi"),
46: ([B % ("$AB=700$, $BC=800$.", "$AC$."),
     "Masalada $A$, $B$, $C$ nuqtalar bir to'g'ri chiziqda "
     "yotishi aytilmagan.",
     "Ular uchburchak uchlari ham bo'lishi mumkin: u holda "
     "$100<AC<1500$ oralig'idagi istalgan qiymat bo'ladi.",
     "Shuning uchun $AC$ ning aniq qiymati topilmaydi."],
     "Aniqlab bo'lmaydi"),
47: ([B % ("$AB=300$, $BC=200$.", "$AC$."),
     "Masalada $A$, $B$, $C$ nuqtalar bir to'g'ri chiziqda "
     "yotishi aytilmagan.",
     "Ular uchburchak uchlari ham bo'lishi mumkin: u holda "
     "$100<AC<500$ oralig'idagi istalgan qiymat bo'ladi.",
     "Shuning uchun $AC$ ning aniq qiymati topilmaydi."],
     "Aniqlab bo'lmaydi"),
48: ([B % ("$AB=500$, $BC=200$.", "$AC$ ning mumkin bo'lgan qiymatlari."),
     "Nuqtalar bir to'g'ri chiziqda deyilmagan, shuning uchun "
     "uchburchak tengsizligi ishlatiladi: "
     "$|AB-BC|\\le AC\\le AB+BC$.",
     "$300\\le AC\\le 700$; chegaralar nuqtalar bir to'g'ri "
     "chiziqda yotgan holda hosil bo'ladi."],
     "$[300;700]$"),
49: ([B % ("$AB=8{,}3$ cm, $AC=10{,}6$ cm, $BC=2{,}3$ cm.",
           "qaysi nuqta o'rtada."),
     "Qaysi uzunlik qolgan ikkitasining yig'indisiga tengligini tekshiramiz.",
     "$AB+BC=8{,}3+2{,}3=10{,}6=AC$.",
     "Demak $B$ nuqta $A$ va $C$ orasida yotadi."],
     "$B$"),
50: ([B % ("$AB=20$ cm, $AC=7$ cm, $BC=13$ cm.", "qaysi nuqta o'rtada."),
     "$AC+CB=7+13=20=AB$.",
     "Demak $C$ nuqta $A$ va $B$ orasida yotadi."],
     "$C$"),
51: ([B % ("$AB=15$ cm, $AC=20$ cm, $BC=35$ cm.", "qaysi nuqta o'rtada."),
     "$BA+AC=15+20=35=BC$.",
     "Demak $A$ nuqta $B$ va $C$ orasida yotadi."],
     "$A$"),
52: ([B % ("minut mili, $t=8$ minut.", "burilish burchagi."),
     r"Minut mili $1$ minutda $360^\circ:60=6^\circ$ ga buriladi.",
     r"$8\cdot6^\circ=48^\circ$."], r"$48^\circ$"),
53: ([B % ("minut mili, $t=42$ minut.", "burilish burchagi."),
     r"$42\cdot6^\circ=252^\circ$."], r"$252^\circ$"),
54: ([B % ("minut mili, $t=30$ minut.", "burilish burchagi."),
     r"$30\cdot6^\circ=180^\circ$."], r"$180^\circ$"),
55: ([B % ("soat mili, $t=2$ soat.", "burilish burchagi."),
     r"Soat mili $1$ soatda $360^\circ:12=30^\circ$ ga buriladi.",
     r"$2\cdot30^\circ=60^\circ$."], r"$60^\circ$"),
56: ([B % ("soat mili, $t=40$ minut.", "burilish burchagi."),
     r"Soat mili $1$ minutda $30^\circ:60=0{,}5^\circ$ ga buriladi.",
     r"$40\cdot0{,}5^\circ=20^\circ$."], r"$20^\circ$"),
57: ([B % ("soat mili, $t=72$ minut.", "burilish burchagi."),
     r"$72\cdot0{,}5^\circ=36^\circ$."], r"$36^\circ$"),
58: ([B % ("soat $1{:}20$.", "millar orasidagi burchak."),
     r"Soat mili: $30^\circ\cdot1+0{,}5^\circ\cdot20=40^\circ$.",
     r"Minut mili: $6^\circ\cdot20=120^\circ$.",
     r"Farq: $120^\circ-40^\circ=80^\circ$."], r"$80^\circ$"),
59: ([B % ("soat $2{:}50$.", "millar orasidagi burchak."),
     r"Soat mili: $30^\circ\cdot2+0{,}5^\circ\cdot50=85^\circ$.",
     r"Minut mili: $6^\circ\cdot50=300^\circ$.",
     r"Farq: $300^\circ-85^\circ=215^\circ$; $215^\circ>180^\circ$, "
     r"shuning uchun $360^\circ-215^\circ=145^\circ$."], r"$145^\circ$"),
60: ([B % ("soat $3{:}30$.", "millar orasidagi burchak."),
     r"Soat mili: $30^\circ\cdot3+0{,}5^\circ\cdot30=105^\circ$.",
     r"Minut mili: $6^\circ\cdot30=180^\circ$.",
     r"Farq: $180^\circ-105^\circ=75^\circ$."], r"$75^\circ$"),
61: ([B % ("soat $4{:}40$.", "millar orasidagi burchak."),
     r"Soat mili: $30^\circ\cdot4+0{,}5^\circ\cdot40=140^\circ$.",
     r"Minut mili: $6^\circ\cdot40=240^\circ$.",
     r"Farq: $240^\circ-140^\circ=100^\circ$."], r"$100^\circ$"),
62: ([B % (r"yoyiq burchakning $\dfrac{3}{4}$ qismi.", "burchak."),
     r"Yoyiq burchak $180^\circ$ ga teng.",
     r"$\dfrac{3}{4}\cdot180^\circ=135^\circ$."], r"$135^\circ$"),
63: ([B % (r"yoyiq burchakning $\dfrac{5}{6}$ qismi.", "burchak."),
     r"$\dfrac{5}{6}\cdot180^\circ=150^\circ$."], r"$150^\circ$"),
64: ([B % (r"to'g'ri burchakning $\dfrac{2}{5}$ qismi.", "burchak."),
     r"To'g'ri burchak $90^\circ$ ga teng.",
     r"$\dfrac{2}{5}\cdot90^\circ=36^\circ$."], r"$36^\circ$"),
65: ([B % (r"to'g'ri burchakning $\dfrac{2}{3}$ qismi.", "burchak."),
     r"$\dfrac{2}{3}\cdot90^\circ=60^\circ$."], r"$60^\circ$"),
66: ([B % (r"qo'shni $\alpha$ va $\beta$; $\alpha$ ning $40\%$i $\beta$ ning "
           r"$80\%$iga teng.", r"$\alpha$ va $\beta$."),
     r"$0{,}4\alpha=0{,}8\beta$, demak $\alpha=2\beta$.",
     r"$\alpha+\beta=180^\circ$: $3\beta=180^\circ$, $\beta=60^\circ$.",
     r"$\alpha=120^\circ$."], r"$60^\circ$; $120^\circ$"),
67: ([B % (r"qo'shni $\alpha$ va $\beta$; $\alpha$ ning $\dfrac{2}{5}$ qismi "
           r"$\beta$ ning $10\%$iga teng.", r"$\alpha$ va $\beta$."),
     r"$0{,}4\alpha=0{,}1\beta$, demak $\beta=4\alpha$.",
     r"$\alpha+\beta=180^\circ$: $5\alpha=180^\circ$, $\alpha=36^\circ$.",
     r"$\beta=144^\circ$."], r"$36^\circ$ va $144^\circ$"),
68: ([B % (r"$\alpha$ va $\beta$ qo'shni burchaklar.", "yig'indi."),
     r"$\alpha+\dfrac{\alpha}{2}+\dfrac{\alpha}{4}+\ldots=2\alpha$ "
     r"(cheksiz kamayuvchi geometrik progressiya).",
     r"Xuddi shunday ikkinchi yig'indi $2\beta$ ga teng.",
     r"$2\alpha+2\beta=2(\alpha+\beta)=2\cdot180^\circ=360^\circ$."],
     r"$360^\circ$"),
69: ([B % (r"$\alpha$ va $\beta$ qo'shni burchaklar.", "yig'indi."),
     r"Maxraji $\dfrac{2}{3}$: $\alpha+\dfrac{2\alpha}{3}+\dfrac{4\alpha}{9}"
     r"+\ldots=\dfrac{\alpha}{1-\frac{2}{3}}=3\alpha$.",
     r"Ikkinchisi $3\beta$.",
     r"$3\alpha+3\beta=3\cdot180^\circ=540^\circ$."], r"$540^\circ$"),
70: ([B % (r"$\sin\alpha=\dfrac{3}{5}$.", r"qo'shni burchak sinusi."),
     r"$\beta=180^\circ-\alpha$ va $\sin(180^\circ-\alpha)=\sin\alpha$.",
     r"$\sin\beta=\dfrac{3}{5}$."], r"$\dfrac{3}{5}$"),
71: ([B % (r"$\cos\alpha=\dfrac{5}{13}$.", r"qo'shni burchak tangensi."),
     r"$\sin\alpha=\sqrt{1-\dfrac{25}{169}}=\dfrac{12}{13}$.",
     r"$\mathrm{tg}\,\alpha=\dfrac{12}{13}:\dfrac{5}{13}=\dfrac{12}{5}$.",
     r"$\mathrm{tg}(180^\circ-\alpha)=-\mathrm{tg}\,\alpha=-\dfrac{12}{5}$."],
     r"$-\dfrac{12}{5}$"),
72: ([B % (r"bissektrisa tomon bilan $24^\circ$ li burchak hosil qiladi.", "burchak."),
     r"Bissektrisa burchakni teng ikkiga bo'ladi.",
     r"Burchak $=2\cdot24^\circ=48^\circ$."], r"$48^\circ$"),
73: ([B % (r"bissektrisa tomon bilan $25^\circ$ li burchak hosil qiladi.", "burchak."),
     r"Burchak $=2\cdot25^\circ=50^\circ$."], r"$50^\circ$"),
74: ([B % ("$A$, $B$, $C$ shu tartibda; $AB:AC=3:7$.", "$BC:AB$."),
     "$AB=3k$, $AC=7k$ deb olamiz.",
     "$BC=AC-AB=7k-3k=4k$.",
     "$BC:AB=4k:3k=4:3$."], "$4:3$"),
75: ([B % ("$A$, $B$, $C$, $D$ shu tartibda; $AB=BC=CD=8$.",
           "kesmalar o'rtalari orasidagi masofa."),
     "$AB$ ning o'rtasi $A$ dan $4$ masofada.",
     "$CD$ ning o'rtasi $A$ dan $8+8+4=20$ masofada.",
     "Masofa: $20-4=16$."], "$16$"),
76: ([B % ("$A$, $B$, $C$, $D$ shu tartibda; $AB=BC=CD=12$.",
           "kesmalar o'rtalari orasidagi masofa."),
     "$AB$ ning o'rtasi $A$ dan $6$ masofada.",
     "$CD$ ning o'rtasi $A$ dan $12+12+6=30$ masofada.",
     "Masofa: $30-6=24$."], "$24$"),
77: ([B % (r"$\angle AOD=42^\circ$, $\angle DOB=32^\circ$; $OC$ -- $\angle AOB$ "
           r"bissektrisasi.", r"$\angle DOC$."),
     r"$\angle AOB=42^\circ+32^\circ=74^\circ$.",
     r"$\angle AOC=74^\circ:2=37^\circ$.",
     r"$\angle DOC=\angle AOD-\angle AOC=42^\circ-37^\circ=5^\circ$."],
     r"$5^\circ$"),
78: ([B % (r"$\angle AOD=48^\circ$, $\angle DOB=36^\circ$; $OC$ -- $\angle AOB$ "
           r"bissektrisasi.", r"$\angle DOC$."),
     r"$\angle AOB=48^\circ+36^\circ=84^\circ$.",
     r"$\angle AOC=84^\circ:2=42^\circ$.",
     r"$\angle DOC=48^\circ-42^\circ=6^\circ$."], r"$6^\circ$"),
79: ([B % ("to'g'ri chiziqdagi $A$, $B$, $C$, $D$ nuqtalar; oltita kesma.",
           "$1,2,3,4,5,6$ hosil bo'lishi mumkinmi."),
     "Qo'shni bo'laklarni $g_1$, $g_2$, $g_3$ deb belgilaymiz.",
     "Oltita kesma: $g_1$, $g_2$, $g_3$, $g_1+g_2$, $g_2+g_3$, $g_1+g_2+g_3$.",
     "$g_1=1$, $g_2=3$, $g_3=2$ olsak: $1$, $3$, $2$, $4$, $5$, $6$.",
     "Bu aynan $1,2,3,4,5,6$ to'plami."],
     "Ha"),
80: ([B % (r"soat $03{:}00$; izlangan burchak $24^\circ$.", "vaqt."),
     r"$03{:}00$ da millar orasidagi burchak $90^\circ$.",
     r"Minut mili soat milidan $1$ minutda $6^\circ-0{,}5^\circ=5{,}5^\circ$ "
     r"tez buriladi.",
     r"$90^\circ-5{,}5^\circ t=24^\circ$, demak $5{,}5^\circ t=66^\circ$.",
     r"$t=12$ minut."], "$12$ minutdan keyin"),
81: ([B % (r"$19^\circ$ li burchak.", r"$1^\circ$ hosil qilish mumkinmi."),
     r"Burchakni $k$ marta qo'ysak, natija $19^\circ k$ dan to'la "
     r"aylanalar ayirilgandagi qoldiqqa teng.",
     r"$19\cdot19=361=360+1$.",
     r"Demak $19$ marta qo'yilganda $1^\circ$ qoladi."],
     r"Ha"),
82: ([B % (r"$23^\circ$ li burchak.", r"$8^\circ$ hosil qilish mumkinmi."),
     r"$23\cdot16=368=360+8$.",
     r"Demak $16$ marta qo'yilganda $8^\circ$ qoladi."],
     r"Ha"),
}


def asldan_oqi():
    """Ko'chirmadan (raqam, matn, chizma) larni oladi."""
    s = ASL.read_text(encoding="utf-8")
    s = s.split("QO'SHIMCHA BO'LIMLAR")[0]
    natija = []
    for m in re.finditer(r"\\masala\{(\d+)\}(.*?)(?=\\masala\{|\\end\{multicols\}|\Z)",
                         s, re.S):
        n = int(m.group(1))
        tana = m.group(2)
        chizma = None
        c = re.search(r"\\chizma\{(.*?)\}\s*\n\s*\n", tana, re.S)
        if c is None:
            c = re.search(r"\\chizma\{(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})\}",
                          tana, re.S)
        if c:
            chizma = c.group(1).strip()
            tana = tana[:c.start()]
        # Faqat HAQIQIY izohlar kesiladi: ekranlangan `\%` qolsin.
        tana = re.sub(r"(?<!\\)%.*", "", tana)
        tana = re.sub(r"\{\\color\{brand\}.*", "", tana, flags=re.S)
        # Maket buyruqlari masala matniga kirmasin: 79-masaladan keyin
        # sarlavha oldidagi `\vspace{2mm}` matnga yopishib qolardi.
        tana = re.sub(r"\\vspace\{[^}]*\}", "", tana)
        natija.append((n, " ".join(tana.split()), chizma))
    return natija


def yoz(baza=BAZA, tekshir=False) -> dict:
    misollar = asldan_oqi()
    yoq = [n for n, *_ in misollar if n not in YECHIMLAR]
    if yoq:
        raise SystemExit(f"XATO: yechimi yo'q masalalar: {yoq}")

    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT id, "order", topic_id, section_no FROM method_types '
            "WHERE subtopic_id=?", (SUBTOPIC,))}
        yol = YECHIM
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 232, "yechimlar": {}})

        joriy, qoshildi, yangilandi = [], 0, 0
        for n, matn, chizma in misollar:
            u = usullar[USUL[n]]
            tana = matn + ("\n\\shakl{%s}" % chizma if chizma else "")
            kalit = "idcgeo-b1-kitob-%02d" % n
            joriy.append(kalit)
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 1-bob, %d-masala" % n)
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
                        datetime('now'), ?, 2, 0, 'IDC 1-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        # Eski (kitob tartibiga o'tishdan oldingi) variantlar olib tashlanadi
        eski = [r["id"] for r in db.execute(
            "SELECT id FROM question_bank_v2 WHERE dedup_key LIKE 'idcgeo-b1-%' "
            "AND dedup_key NOT LIKE 'idcgeo-b1-kitob-%'")]
        if not tekshir:
            for i in eski:
                db.execute("DELETE FROM question_bank_v2 WHERE id=?", (i,))
                yech["yechimlar"].pop(str(i), None)
            db.commit()
            yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
        return {"jami": len(misollar), "qoshildi": qoshildi,
                "yangilandi": yangilandi, "ochirildi": len(eski),
                "chizmali": sum(1 for m in misollar if m[2])}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 1-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski variantlar o'chirildi: {n['ochirildi']}")


if __name__ == "__main__":
    main()
