# -*- coding: utf-8 -*-
"""Fizika 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "To'g'ri chiziqli tekis harakat. Tezlik. Harakat tenglamasi va
grafigi" (topic 267 / subtopic source_id 10002) -- 14 usul.

MANBA USTUVORLIGI:
  1. `1.2. To'g'ri chiziqli tekis harakat.docx` (Ruziyev) + kalit -- 30 savol
  2. Innova to'plam 2023 -- poyezd/ko'prik masalalari
  3. Muallif -- grafikli usullar (9, 10, 14) uchun: manbadagi grafik
     savollarning RASMI yo'q, ularni tiklash taxminga aylanardi.

Barcha manba javoblari MUSTAQIL qayta hisoblab tekshirilgan (`_mustaqil_hisob`).

KELISHUV: g = 10 m/s^2. O'lchov birligi yakuniy javob va variantlarda.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism2_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-267.json"

QISM_SOURCE_ID = 10002

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

RUZ = "Ruziyev A. - Mavzulashtirilgan testlar, 1.2 To'g'ri chiziqli tekis harakat"
INN = "Innova to'plam 2023 - Kinematika, tekis harakat"
MUA = "Muallif - Excel kanonik shabloni asosida"

TUR = {RUZ: "qollanma", INN: "kitob", MUA: "muallif"}

# Manbadagi grafik savollari (18-25) olinmadi: rasm fayli yo'q, grafikni
# javobdan tiklash taxmin bo'lardi. Grafikli usullar muallif misollari
# bilan qoplandi -- grafik TikZ orqali o'zimiz chizamiz.
CHIQARILGAN = {
    18: "grafikli savol - manbada rasm yo'q", 19: "grafikli savol",
    20: "grafikli savol", 21: "grafikli savol", 22: "grafikli savol",
    23: "grafikli savol", 24: "grafikli savol", 25: "grafikli savol",
    2: "qadamning uzunligi berilmagan - masala to'liq aniqlanmagan",
}

# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: Tekis harakatda bosib o'tilgan yo'lni topish (S = v·t) ══
 (1, 1, "Jism $15$ m/s o'zgarmas tezlik bilan to'g'ri chiziq bo'ylab "
        "$4$ s harakatlandi. Uning bosib o'tgan yo'lini toping (m).",
  "$45$", "$60$", "$19$", "$3{,}75$", "B", MUA, "-",
  [r"Tekis harakatda yo'l $S=v\cdot t$ formulasi bilan topiladi.",
   r"$v=15$ m/s, \quad $t=4$ s.",
   r"$S=15\cdot4$.",
   r"$S=60$ m.",
   r"Tekshirish: har sekundda $15$ m, to'rt sekundda $60$ m."]),
 (1, 4, "Avtomobil tezligi $10\\%$ kamayib, harakat vaqti $20\\%$ oshsa, "
        "uning bosib o'tadigan yo'li qanday o'zgaradi?",
  "$1{,}08\\%$ oshadi", "$1{,}08\\%$ kamayadi", "$8\\%$ oshadi",
  "$8\\%$ kamayadi", "C", RUZ, "-",
  [r"$S=v\cdot t$ -- yo'l ikkala kattalikka to'g'ri proporsional.",
   r"Tezlik $10\%$ kamaydi: $v'=0{,}9v$.",
   r"Vaqt $20\%$ oshdi: $t'=1{,}2t$.",
   r"$S'=0{,}9v\cdot1{,}2t=1{,}08\,vt=1{,}08\,S$.",
   r"Demak yo'l $1{,}08$ marta, ya'ni $8\%$ ga ortadi."]),

 # ══ 2-usul: Tezlikni yo'l va vaqtdan topish (v = S/t) ══
 (2, 2, "Velosipedchi $5$ soat-u $30$ minutda $99$ km masofani o'tdi. "
        "Velosipedchining tezligini toping (m/s).",
  "$18$", "$36$", "$10$", "$5$", "D", RUZ, "-",
  [r"Avval vaqtni bir birlikka keltiramiz: "
   r"$5$ soat $30$ min $=5{,}5$ soat.",
   r"$v=\dfrac{S}{t}=\dfrac{99}{5{,}5}=18$ km/soat.",
   r"Javob m/s da so'ralgan -- $3{,}6$ ga bo'lamiz.",
   r"$v=\dfrac{18}{3{,}6}=5$ m/s.",
   r"($A$ varianti -- km/soat dagi javob, birlik almashtirilmagan.)"]),
 (2, 4, "Jismning bosib o'tadigan yo'li $50\\%$ oshirilib, harakat vaqti "
        "$2$ marta kamaytirilsa, uning tezligi qanday o'zgaradi?",
  "$3$ marta kamayadi", "$2$ marta ortadi", "$2$ marta kamayadi",
  "$3$ marta ortadi", "D", RUZ, "-",
  [r"$v=\dfrac{S}{t}$ -- yo'lga to'g'ri, vaqtga teskari proporsional.",
   r"Yo'l $50\%$ oshdi: $S'=1{,}5S$.",
   r"Vaqt $2$ marta kamaydi: $t'=0{,}5t$.",
   r"$v'=\dfrac{1{,}5S}{0{,}5t}=3\cdot\dfrac{S}{t}=3v$.",
   r"Tezlik $3$ marta ortadi."]),
 (2, 5, "Birinchi avtomobil $4S$ masofani $2t$ vaqtda $2\\upsilon$ tezlik "
        "bilan bosib o'tdi. Ikkinchi avtomobil $3S$ yo'lni $2t$ vaqtda "
        "bosib o'tsa, uning tezligini toping.",
  "$2{,}25\\upsilon$", "$2{,}5\\upsilon$", "$1{,}5\\upsilon$",
  "$0{,}5\\upsilon$", "C", RUZ, "-",
  [r"Birinchi avtomobil uchun: $2\upsilon=\dfrac{4S}{2t}=\dfrac{2S}{t}$.",
   r"Bundan $\upsilon=\dfrac{S}{t}$.",
   r"Ikkinchi avtomobil: $\upsilon_{2}=\dfrac{3S}{2t}=1{,}5\cdot\dfrac{S}{t}$.",
   r"$\dfrac{S}{t}=\upsilon$ ni o'rniga qo'yamiz.",
   r"$\upsilon_{2}=1{,}5\upsilon$."]),

 # ══ 3-usul: Harakat vaqtini topish (t = S/v) ══
 (3, 2, "Oqimining tezligi $0{,}5$ m/s bo'lgan daryoda suzayotgan sol "
        "$15$ km yo'lni qancha vaqtda o'tadi?",
  "$8$ soat $20$ min", "$8{,}5$ soat", "$8{,}33$ min", "$8$ min",
  "A", RUZ, "-",
  [r"Sol oqim tezligida harakatlanadi: $v=0{,}5$ m/s.",
   r"Yo'lni metrga o'tkazamiz: $15$ km $=15000$ m.",
   r"$t=\dfrac{S}{v}=\dfrac{15000}{0{,}5}=30000$ s.",
   r"Soatga o'tkazamiz: $\dfrac{30000}{3600}=8\dfrac{1}{3}$ soat.",
   r"$\dfrac{1}{3}$ soat $=20$ min, demak $8$ soat $20$ min."]),
 (3, 3, "Harakat tezligi $18$ sm/s bo'lgan lentali transportyordagi yuk "
        "lentada $54$ m surilguncha qancha vaqt o'tadi (min)?",
  "$8$", "$7$", "$9$", "$5$", "D", RUZ, "-",
  [r"Tezlikni SI ga keltiramiz: $18$ sm/s $=0{,}18$ m/s.",
   r"$t=\dfrac{S}{v}=\dfrac{54}{0{,}18}$.",
   r"$t=300$ s.",
   r"Javob minutda: $\dfrac{300}{60}=5$ min.",
   r"Birlik almashtirilmasa $54/18=3$ chiqib, xato bo'lardi."]),
 (3, 3, "Avtomobil belgilangan yo'lni $2{,}4$ soatda bosib o'tdi. Agar "
        "avtomobil $20\\%$ katta tezlikda harakatlansa, belgilangan yo'lni "
        "necha soatda o'tadi?",
  "$1$", "$3$", "$2$", "$4$", "C", RUZ, "-",
  [r"Yo'l o'zgarmaydi, shuning uchun $v\cdot t$ ko'paytma ham o'zgarmaydi.",
   r"Yangi tezlik: $v'=1{,}2v$.",
   r"$v\cdot2{,}4=1{,}2v\cdot t'$.",
   r"$t'=\dfrac{2{,}4}{1{,}2}$.",
   r"$t'=2$ soat."]),

 # ══ 4-usul: birlik almashtirish ══
 (4, 2, "$600$ m/min tezlik necha m/s ga teng?",
  "$0{,}001$", "$0{,}01$", "$1$", "$10$", "D", RUZ, "-",
  [r"$1$ minut $=60$ sekund.",
   r"Demak m/min ni m/s ga o'tkazish uchun $60$ ga bo'linadi.",
   r"$v=\dfrac{600}{60}$.",
   r"$v=10$ m/s.",
   r"Tekshirish: $10$ m/s $\cdot\,60$ s $=600$ m -- to'g'ri."]),
 (4, 2, "$2$ km/s necha m/s ga teng?",
  "$2000$", "$1000$", "$20$", "$200$", "A", RUZ, "-",
  [r"$1$ km $=1000$ m.",
   r"Vaqt birligi o'zgarmaydi -- ikkalasida ham sekund.",
   r"$v=2\cdot1000$.",
   r"$v=2000$ m/s.",
   r"Bu tovush tezligidan ($340$ m/s) ancha katta -- raketa tezligi."]),
 (4, 3, "$72$ km/soat tezlik bilan harakatlanayotgan avtomobil $5$ sekundda "
        "qancha yo'l bosadi (m)?",
  "$100$", "$360$", "$20$", "$14{,}4$", "A", MUA, "-",
  [r"Avval tezlikni SI ga keltiramiz.",
   r"$v=\dfrac{72}{3{,}6}=20$ m/s.",
   r"$S=v\cdot t=20\cdot5$.",
   r"$S=100$ m.",
   r"Birlik almashtirilmasa $72\cdot5=360$ chiqib, xato bo'lardi "
   r"($B$ varianti aynan shu tuzoq)."]),

 # ══ 5-usul: harakat tenglamasidan koordinatani hisoblash ══
 (5, 2, "Jism $x=6+3t$ (m) tenglama bo'yicha harakatlanmoqda. Uning "
        "$t=4$ s dagi koordinatasini toping (m).",
  "$12$", "$18$", "$24$", "$9$", "B", MUA, "-",
  [r"Tenglamaga $t=4$ ni qo'yamiz.",
   r"$x=6+3\cdot4$.",
   r"$x=6+12$.",
   r"$x=18$ m.",
   r"Ma'nosi: jism $6$ m dan boshlab $3$ m/s tezlik bilan ketdi."]),
 (5, 3, "Jism $x=20-4t$ (m) tenglama bo'yicha harakatlanmoqda. U qaysi "
        "vaqtda koordinata boshidan o'tadi (s)?",
  "$4$", "$5$", "$16$", "$80$", "B", MUA, "-",
  [r"Koordinata boshidan o'tish -- $x=0$ bo'lgan payt.",
   r"$0=20-4t$.",
   r"$4t=20$.",
   r"$t=5$ s.",
   r"Tekshirish: $x=20-4\cdot5=0$ -- to'g'ri."]),

 # ══ 6-usul: tenglamadan x₀ va v ni o'qish ══
 (6, 3, "$OX$ o'qida jism $x=-8t$ (m) tenglamaga muvofiq harakatlanmoqda. "
        "Jismning boshlang'ich koordinatasi (m) va harakat tezligini "
        "(m/s) toping.",
  "$x_{0}=2$; $\\upsilon_{x}=3$", "$x_{0}=3$; $\\upsilon_{x}=2$",
  "$x_{0}=0$; $\\upsilon_{x}=-8$", "$x_{0}=2$; $\\upsilon_{x}=0$",
  "C", RUZ, "-",
  [r"Umumiy ko'rinish: $x=x_{0}+\upsilon_{x}t$.",
   r"Berilgan tenglamada ozod had yo'q, demak $x_{0}=0$.",
   r"$t$ oldidagi koeffitsiyent tezlik: $\upsilon_{x}=-8$ m/s.",
   r"Manfiy ishora -- jism $OX$ o'qiga teskari harakatlanadi.",
   r"Jism koordinata boshidan chapga qarab ketmoqda."]),
 (6, 3, "Jism $x=15-3t$ (m) tenglama bo'yicha harakatlanmoqda. Uning "
        "boshlang'ich koordinatasi va tezlik moduli qanday?",
  "$15$ m; $3$ m/s", "$3$ m; $15$ m/s", "$15$ m; $-3$ m/s",
  "$0$; $3$ m/s", "A", MUA, "-",
  [r"$x=x_{0}+\upsilon_{x}t$ bilan solishtiramiz.",
   r"Ozod had $x_{0}=15$ m.",
   r"$t$ oldidagi koeffitsiyent $\upsilon_{x}=-3$ m/s.",
   r"Tezlik \emph{moduli} so'ralgan -- ishora olinmaydi: $|\upsilon|=3$ m/s.",
   r"Manfiy ishora faqat yo'nalishni bildiradi."]),

 # ══ 7-usul: qarama-qarshi harakatda uchrashish vaqti ══
 (7, 3, "Ikki shahar orasidagi masofa $600$ m. Ulardan bir vaqtda "
        "bir-biriga tomon ikki piyoda chiqdi: tezliklari $8$ m/s va "
        "$12$ m/s. Ular necha sekunddan keyin uchrashadi?",
  "$30$", "$50$", "$75$", "$20$", "A", MUA, "-",
  [r"Bir-biriga tomon harakatda masofa ikkala tezlik yig'indisi bilan "
   r"qisqaradi.",
   r"$\upsilon_{\text{yaq}}=8+12=20$ m/s.",
   r"$t=\dfrac{S}{\upsilon_{1}+\upsilon_{2}}=\dfrac{600}{20}$.",
   r"$t=30$ s.",
   r"Tekshirish: $8\cdot30=240$ m va $12\cdot30=360$ m, "
   r"yig'indisi $600$ m."]),
 (7, 4, "Ikki poyezd bir-biriga tomon $54$ km/soat va $72$ km/soat tezlik "
        "bilan harakatlanmoqda. Ular orasidagi masofa $2{,}1$ km bo'lsa, "
        "necha sekunddan keyin uchrashadi?",
  "$60$", "$45$", "$50$", "$70$", "A", MUA, "-",
  [r"Tezliklarni SI ga keltiramiz: "
   r"$\dfrac{54}{3{,}6}=15$ m/s, \quad $\dfrac{72}{3{,}6}=20$ m/s.",
   r"Masofa: $2{,}1$ km $=2100$ m.",
   r"Yaqinlashish tezligi: $15+20=35$ m/s.",
   r"$t=\dfrac{2100}{35}$.",
   r"$t=60$ s."]),

 # ══ 8-usul: bir tomonga quvishda tenglashish vaqti ══
 (8, 3, "Velosipedchi $5$ m/s tezlik bilan ketmoqda. Undan $200$ m orqada "
        "turgan mototsiklchi $15$ m/s tezlik bilan uni quvib ketdi. "
        "Mototsiklchi velosipedchini necha sekundda quvib yetadi?",
  "$10$", "$20$", "$40$", "$13{,}3$", "B", MUA, "-",
  [r"Bir tomonga harakatda oradagi masofa tezliklar \emph{ayirmasi} "
   r"bilan qisqaradi.",
   r"$\upsilon_{\text{nisbiy}}=15-5=10$ m/s.",
   r"$t=\dfrac{d}{\upsilon_{2}-\upsilon_{1}}=\dfrac{200}{10}$.",
   r"$t=20$ s.",
   r"Tekshirish: mototsiklchi $300$ m, velosipedchi $100$ m yurdi -- "
   r"farqi aynan $200$ m."]),
 (8, 4, "Tezligi $90$ km/soat bo'lgan $A$ avtobus $B$ avtobusni quvib "
        "ketmoqda. Agar $A$ avtobus haydovchisi $B$ avtobus o'ziga "
        "$5$ m/s tezlik bilan yaqinlashayotganini ko'rsa, $B$ avtobusning "
        "haqiqiy tezligi qanday (m/s)?",
  "$30$", "$25$", "$20$", "$15$", "C", INN, "12",
  [r"$A$ ning tezligini SI ga keltiramiz: $\dfrac{90}{3{,}6}=25$ m/s.",
   r"Haydovchi o'zini tinch deb hisoblaydi -- u nisbiy tezlikni ko'radi.",
   r"Quvishda nisbiy tezlik: "
   r"$\upsilon_{\text{nisbiy}}=\upsilon_{A}-\upsilon_{B}$.",
   r"$5=25-\upsilon_{B}$.",
   r"$\upsilon_{B}=20$ m/s."]),

 # ══ 9-usul: x-t grafik qiyaligidan tezlikni topish ══
 (9, 3, "Rasmda jismning $x$--$t$ grafigi berilgan. Jismning $0$ dan "
        "$2$ s gacha bo'lgan tezligini toping (m/s).\n"
        "\\shakl{\\grafikXT{6}{6}{(0,1) (2,3) (4,3) (6,6)}{s}{m}}",
  "$1$", "$1{,}5$", "$2$", "$3$", "A", MUA, "-",
  [r"Grafik qiyaligi tezlikni beradi: "
   r"$\upsilon=\dfrac{\Delta x}{\Delta t}$.",
   r"$0$ s da $x=1$ m, \quad $2$ s da $x=3$ m.",
   r"$\Delta x=3-1=2$ m, \quad $\Delta t=2$ s.",
   r"$\upsilon=\dfrac{2}{2}=1$ m/s.",
   r"Chiziq qanchalik tik bo'lsa, tezlik shuncha katta."]),
 (9, 4, "Rasmdagi $x$--$t$ grafikda jism qaysi oraliqda tinch turgan va "
        "$4$--$6$ s oraliqdagi tezligi qanday (m/s)?\n"
        "\\shakl{\\grafikXT{6}{6}{(0,1) (2,3) (4,3) (6,6)}{s}{m}}",
  "$0$--$2$ s; $1$", "$2$--$4$ s; $1{,}5$", "$2$--$4$ s; $3$",
  "$4$--$6$ s; $0$", "B", MUA, "-",
  [r"Grafik gorizontal bo'lgan joyda koordinata o'zgarmaydi.",
   r"$2$--$4$ s oralig'ida $x=3$ m o'zgarmagan -- jism tinch turibdi.",
   r"$4$--$6$ s da $x$ $3$ m dan $6$ m gacha ortdi.",
   r"$\Delta x=3$ m, \quad $\Delta t=2$ s.",
   r"$\upsilon=\dfrac{3}{2}=1{,}5$ m/s."]),

 # ══ 10-usul: v-t grafik yuzasidan yo'lni topish ══
 (10, 3, "Rasmda jismning $v$--$t$ grafigi berilgan. Jismning $1$ s dan "
         "$5$ s gacha bosib o'tgan yo'lini toping (m).\n"
         "\\shakl{\\grafikTekis{6}{4}{1}{5}}",
  "$4$", "$16$", "$20$", "$24$", "B", MUA, "-",
  [r"$v$--$t$ grafikda bosib o'tilgan yo'l -- grafik ostidagi yuza.",
   r"Tezlik o'zgarmas: $\upsilon=4$ m/s.",
   r"Vaqt oralig'i: $t=5-1=4$ s.",
   r"Yuza to'g'ri to'rtburchak: $S=\upsilon\cdot t=4\cdot4$.",
   r"$S=16$ m."]),
 (10, 4, "$v$--$t$ grafikda tezlik $4$ m/s ga teng. Jism $20$ m yo'l "
         "bosishi uchun necha sekund kerak bo'ladi?\n"
         "\\shakl{\\grafikTekis{6}{4}{0}{5}}",
  "$4$", "$5$", "$16$", "$80$", "B", MUA, "-",
  [r"Yuza (yo'l) formulasi: $S=\upsilon\cdot t$.",
   r"Bundan $t=\dfrac{S}{\upsilon}$.",
   r"$t=\dfrac{20}{4}$.",
   r"$t=5$ s.",
   r"Grafikda bu $0$ dan $5$ s gacha bo'lgan to'rtburchak yuzasi."]),

 # ══ 11-usul: poyezdning ustundan o'tish vaqti ══
 (11, 3, "Uzunligi $150$ m bo'lgan poyezd $15$ m/s tezlik bilan tekis "
         "harakatlanmoqda. U yo'l chetidagi ustundan necha sekundda "
         "butunlay o'tib ketadi?",
  "$10$", "$15$", "$2250$", "$1$", "A", MUA, "-",
  [r"Ustun -- nuqta, uning uzunligi hisobga olinmaydi.",
   r"Poyezd butunlay o'tishi uchun o'z uzunligicha yo'l bosishi kerak.",
   r"$t=\dfrac{L}{\upsilon}=\dfrac{150}{15}$.",
   r"$t=10$ s.",
   r"Ya'ni lokomotiv ustundan o'tgandan so'ng oxirgi vagon ham "
   r"$10$ s da yetib keladi."]),
 (11, 4, "Poyezd $72$ km/soat tezlik bilan harakatlanib, platformada "
         "turgan odam yonidan $9$ s da to'liq o'tib ketdi. Poyezdning "
         "uzunligini toping (m).",
  "$180$", "$648$", "$81$", "$200$", "A", MUA, "-",
  [r"Tezlikni SI ga keltiramiz: $\dfrac{72}{3{,}6}=20$ m/s.",
   r"Odam yonidan o'tishda poyezd o'z uzunligicha yo'l bosadi.",
   r"$L=\upsilon\cdot t=20\cdot9$.",
   r"$L=180$ m.",
   r"($B$ varianti -- birlik almashtirilmagan holat: $72\cdot9$.)"]),

 # ══ 12-usul: poyezdning ko'prikdan o'tish vaqti ══
 (12, 4, "Uzunligi $480$ m bo'lgan poyezd tekis harakatlanib, $720$ m "
         "uzunlikdagi ko'prikdan $2$ minutda o'tdi. Poyezdning tezligi "
         "qanday?",
  "$36$ km/soat", "$6$ m/s", "$4$ m/s", "$10$ km/soat", "A", INN, "5",
  [r"Ko'prikdan butunlay o'tish uchun poyezd o'z uzunligi va ko'prik "
   r"uzunligi yig'indisicha yo'l bosadi.",
   r"$S=L_{1}+L_{2}=480+720=1200$ m.",
   r"Vaqt: $2$ min $=120$ s.",
   r"$\upsilon=\dfrac{1200}{120}=10$ m/s.",
   r"Variantlar km/soat da ham berilgan: "
   r"$10\cdot3{,}6=36$ km/soat."]),
 (12, 4, "Uzunligi $200$ m bo'lgan poyezd $10$ m/s tezlik bilan tekis "
         "harakatlanib, uzunligi $300$ m bo'lgan tunnelga kirib bormoqda. "
         "Necha sekunddan keyin poyezd tunneldan butunlay chiqib ketadi?",
  "$50$", "$30$", "$25$", "$20$", "A", INN, "5",
  [r"Poyezd butunlay chiqishi uchun oxirgi vagon ham tunneldan "
   r"o'tishi kerak.",
   r"Demak bosiladigan yo'l: $S=L_{1}+L_{2}=200+300=500$ m.",
   r"$t=\dfrac{S}{\upsilon}=\dfrac{500}{10}$.",
   r"$t=50$ s.",
   r"($B$ varianti -- faqat tunnel uzunligi olingan xato yechim.)"]),

 # ══ 13-usul: uchrashish koordinatasini topish ══
 (13, 4, "Ikkita moddiy nuqta $x_{1}=-1+4t$ (m) va $x_{2}=3+2t$ (m) "
         "qonuniyatlarga ko'ra harakatlanmoqda. Ularning uchrashuv "
         "koordinatasi (m) va vaqtini (s) toping.",
  "$x=7$; $t=2$", "$x=2$; $t=7$", "$x=0$; $t=2$", "$x=7$; $t=4$",
  "A", RUZ, "-",
  [r"Uchrashganda koordinatalar tenglashadi: $x_{1}=x_{2}$.",
   r"$-1+4t=3+2t$.",
   r"$4t-2t=3+1 \Rightarrow 2t=4 \Rightarrow t=2$ s.",
   r"Koordinatani topamiz: $x=-1+4\cdot2=7$ m.",
   r"Tekshirish: $x_{2}=3+2\cdot2=7$ m -- mos keldi."]),
 (13, 5, "Ikkita moddiy nuqta $x_{1}=-1-3t$ (m) va $x_{2}=3+2t$ (m) "
         "qonuniyatlarga ko'ra harakatlanmoqda. Ularning uchrashuv "
         "koordinatasi va vaqtini toping.",
  "$x=7$; $t=2$", "$x=2$; $t=7$", "$x=0$; $t=2$", "ular uchrashmaydi",
  "D", RUZ, "-",
  [r"Tenglashtiramiz: $-1-3t=3+2t$.",
   r"$-3t-2t=3+1 \Rightarrow -5t=4$.",
   r"$t=-0{,}8$ s -- manfiy chiqdi.",
   r"Manfiy vaqt \emph{o'tmishni} bildiradi: ular kuzatuv boshlanishidan "
   r"oldin bir nuqtada bo'lgan.",
   r"Kuzatuv davomida ($t>0$) jismlar bir-biridan uzoqlashadi -- "
   r"ular uchrashmaydi."]),

 # ══ 14-usul: ikki jism tezligini grafik orqali solishtirish ══
 (14, 3, "Rasmda ikki jismning $x$--$t$ grafiklari berilgan. Qaysi jism "
         "tezroq harakatlanmoqda va uning tezligi qanday (m/s)?\n"
         "\\shakl{\\grafikIkki{6}{6}{(0,0) (6,6)}{(0,5) (6,2)}{(3.33,3.33)}}",
  "$1$-jism; $1$ m/s", "$2$-jism; $0{,}5$ m/s", "$1$-jism; $6$ m/s",
  "ikkalasi bir xil", "A", MUA, "-",
  [r"Grafik qanchalik tik bo'lsa, tezlik shuncha katta.",
   r"$1$-jism: $0$ dan $6$ m gacha $6$ s da $\Rightarrow$ "
   r"$\upsilon_{1}=\dfrac{6}{6}=1$ m/s.",
   r"$2$-jism: $5$ m dan $2$ m gacha $\Rightarrow$ "
   r"$\upsilon_{2}=\dfrac{-3}{6}=-0{,}5$ m/s.",
   r"Modullarni solishtiramiz: $1>0{,}5$.",
   r"Demak $1$-jism tezroq, tezligi $1$ m/s."]),
 (14, 4, "Rasmdagi grafiklarga ko'ra jismlar qaysi vaqtda uchrashadi (s)?\n"
         "\\shakl{\\grafikIkki{6}{6}{(0,0) (6,6)}{(0,5) (6,2)}{(3.33,3.33)}}",
  "$2$", "$3{,}3$", "$5$", "ular uchrashmaydi", "B", MUA, "-",
  [r"Uchrashuv -- grafiklarning kesishgan nuqtasi.",
   r"Tenglamalarni yozamiz: $x_{1}=t$, \quad $x_{2}=5-0{,}5t$.",
   r"Tenglashtiramiz: $t=5-0{,}5t$.",
   r"$1{,}5t=5 \Rightarrow t=\dfrac{10}{3}\approx3{,}3$ s.",
   r"Grafikda ham kesishish taxminan $3{,}3$ s da ko'rinadi."]),
 # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar ══

 # ── 15-usul: ikki tezlik birligining nisbati ──
 (15, 3, "$1$ km/s tezlik $1$ m/soat tezlikdan necha marta katta?",
  "$3{,}6\\cdot10^{6}$", "$3600$", "$1000$", "$3{,}6\\cdot10^{3}$",
  "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{1}=1$ km/s, $v_{2}=1$ m/soat. \quad "
   r"\textbf{Topish:} $v_{1}/v_{2}$ -- ?",
   r"Ikkalasini SI ga keltiramiz.",
   r"$v_{1}=1$ km/s $=1000$ m/s.",
   r"$v_{2}=1$ m/soat $=\dfrac{1}{3600}$ m/s.",
   r"$\dfrac{v_{1}}{v_{2}}=1000\cdot3600=3\,600\,000=3{,}6\cdot10^{6}$."]),
 (15, 2, "$72$ km/soat tezlik $5$ m/s tezlikdan necha marta katta?",
  "$4$", "$14{,}4$", "$0{,}25$", "$20$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{1}=72$ km/soat, $v_{2}=5$ m/s.",
   r"km/soat dan m/s ga: $3{,}6$ ga bo'linadi.",
   r"$v_{1}=\dfrac{72}{3{,}6}=20$ m/s.",
   r"$\dfrac{v_{1}}{v_{2}}=\dfrac{20}{5}=4$.",
   r"Birliklarni keltirmasdan $72:5=14{,}4$ ($B$) chiqadi -- xato."]),

 # ── 17-usul: kechikib chiqib bir vaqtda yetib borish ──
 (17, 4, "Ikki avtomobil bir joydan bir manzilga bordi. Birinchisi "
         "$60$ km/soat tezlik bilan yo'lga chiqdi, ikkinchisi $1$ soat "
         "kech chiqib $90$ km/soat bilan yurdi va ular bir vaqtda yetib "
         "bordi. Masofani toping (km).",
  "$180$", "$90$", "$150$", "$120$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{1}=60$, $v_{2}=90$ km/soat, "
   r"$\Delta t=1$ soat. \quad \textbf{Topish:} $S$ -- ?",
   r"Ikkinchisi kech chiqqani uchun uning yo'l vaqti $\Delta t$ ga kam:",
   r"$\dfrac{S}{v_{1}}=\dfrac{S}{v_{2}}+\Delta t$.",
   r"$\dfrac{S}{60}-\dfrac{S}{90}=1 \Rightarrow "
   r"S\cdot\dfrac{3-2}{180}=1$.",
   r"$S=180$ km."]),
 (17, 4, "Ikki jism bir nuqtadan bir manzilga bordi. Birinchisi $40$ "
         "km/soat, ikkinchisi $2$ soat kech chiqib $60$ km/soat tezlik "
         "bilan yurdi va bir vaqtda yetib bordi. Masofani toping (km).",
  "$240$", "$120$", "$200$", "$100$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{1}=40$, $v_{2}=60$ km/soat, "
   r"$\Delta t=2$ soat.",
   r"$\dfrac{S}{40}-\dfrac{S}{60}=2$.",
   r"$S\cdot\dfrac{3-2}{120}=2$.",
   r"$S=240$ km.",
   r"Tekshirish: $\dfrac{240}{40}=6$ soat, $\dfrac{240}{60}=4$ soat -- "
   r"farq aynan $2$ soat."]),

 # ── 18-usul: tezlik kamayishidan kechikish ──
 (18, 4, "Avtomobil rejadagi tezligining $0{,}8$ qismi bilan yurgani "
         "uchun manzilga $30$ minut kech yetib bordi. Rejadagi vaqtni "
         "toping (soat).",
  "$2$", "$2{,}5$", "$1{,}5$", "$4$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{2}=0{,}8\,v_{1}$, $\Delta t=0{,}5$ soat. "
   r"\quad \textbf{Topish:} $t$ -- ?",
   r"Yo'l bir xil: $S=v_{1}t=v_{2}t_{2}$, bundan "
   r"$t_{2}=\dfrac{t}{0{,}8}=1{,}25\,t$.",
   r"Kechikish: $t_{2}-t=0{,}25\,t$.",
   r"$0{,}25\,t=0{,}5$.",
   r"$t=2$ soat."]),
 (18, 4, "Poyezd rejadagi tezligining $0{,}75$ qismi bilan yurgani "
         "uchun $20$ minut kech yetib keldi. Rejadagi vaqtni toping "
         "(soat).",
  "$1$", "$0{,}75$", "$1{,}5$", "$2$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{2}=0{,}75\,v_{1}$, "
   r"$\Delta t=\dfrac{1}{3}$ soat.",
   r"$t_{2}=\dfrac{t}{0{,}75}=\dfrac{4t}{3}$.",
   r"Kechikish: $t_{2}-t=\dfrac{t}{3}$.",
   r"$\dfrac{t}{3}=\dfrac{1}{3}$.",
   r"$t=1$ soat."]),

 # ── 19-usul: stroboskopik rasm ──
 (19, 2, "Rasmda jismning teng vaqt oraliqlaridagi holatlari "
         "ko'rsatilgan. Jism qanday harakat qilmoqda?"
         "\n\\shakl{\\strob{8}{0, 2, 4, 6, 8}}",
  "tekis", "tezlanuvchan", "sekinlanuvchan", "tinch turibdi",
  "A", MUA, "-",
  [r"Stroboskopik tasvirda nuqtalar \emph{teng vaqt} oraliqlarida "
   r"olinadi.",
   r"Qo'shni nuqtalar orasidagi masofa -- shu oraliqda bosilgan yo'l.",
   r"Rasmda oraliqlar bir xil: $2$, $2$, $2$, $2$.",
   r"Teng vaqtda teng yo'l -- bu \textbf{tekis harakat}."]),
 (19, 3, "Rasmda jismning teng vaqt oraliqlaridagi holatlari "
         "ko'rsatilgan. Jism qanday harakat qilmoqda?"
         "\n\\shakl{\\strob{8}{0, 1, 3, 6}}",
  "tekis", "tezlanuvchan", "sekinlanuvchan", "tinch turibdi",
  "B", MUA, "-",
  [r"Oraliqlarni o'lchaymiz: $1$, $2$, $3$.",
   r"Teng vaqtda bosilgan yo'l \emph{ortib} bormoqda.",
   r"Demak tezlik ortmoqda -- harakat \textbf{tezlanuvchan}.",
   r"Oraliqlar kamayib borsa sekinlanuvchan bo'lardi."]),

 # ── 21-usul: S = v*t proporsiya ──
 (21, 3, "Jismning tezligi $2$ marta ortib, harakat vaqti $3$ marta "
         "kamaysa, bosib o'tgan yo'li qanday o'zgaradi?",
  "$1{,}5$ marta kamayadi", "$6$ marta ortadi", "$1{,}5$ marta ortadi",
  "o'zgarmaydi", "A", MUA, "-",
  [r"Tekis harakatda $S=v\,t$.",
   r"Yangi qiymatlar: $v'=2v$, \quad $t'=\dfrac{t}{3}$.",
   r"$S'=v't'=2v\cdot\dfrac{t}{3}=\dfrac{2}{3}\,S$.",
   r"$\dfrac{S}{S'}=\dfrac{3}{2}=1{,}5$.",
   r"Demak yo'l $1{,}5$ marta \textbf{kamayadi}."]),
 (21, 4, "Jismning tezligi $20\\%$ ortib, harakat vaqti $20\\%$ "
         "kamaysa, bosib o'tgan yo'li qanday o'zgaradi?",
  "$4\\%$ kamayadi", "o'zgarmaydi", "$4\\%$ ortadi", "$40\\%$ ortadi",
  "A", MUA, "-",
  [r"$S=v\,t$; $v'=1{,}2\,v$, \quad $t'=0{,}8\,t$.",
   r"$S'=1{,}2\cdot0{,}8\cdot S$.",
   r"$S'=0{,}96\,S$.",
   r"$S$ ning $96\%$ i, ya'ni $4\%$ ga \textbf{kamaygan}.",
   r"Foizlar bir-birini yo'qotmaydi -- ular \emph{ko'paytiriladi}."]),

 # ── 22-usul: x(t) grafigidan yo'l ──
 (22, 2, "Rasmda jismning $x(t)$ grafigi berilgan. $0$ dan $2$ s gacha "
         "bosgan yo'lini toping (m)."
         "\n\\shakl{\\grafikXT{6}{6}{(0,1) (2,3) (4,3) (6,6)}{s}{m}}",
  "$2$", "$3$", "$1$", "$4$", "A", MUA, "-",
  [r"$x(t)$ grafigida bir yo'nalishli bo'lakda yo'l -- koordinata "
   r"o'zgarishining moduli: $S=|x_{2}-x_{1}|$.",
   r"Grafikdan: $t=0$ da $x=1$ m, $t=2$ s da $x=3$ m.",
   r"$S=|3-1|$.",
   r"$S=2$ m."]),
 (22, 3, "Rasmdagi $x(t)$ grafikka ko'ra jismning $2$ dan $6$ s gacha "
         "bosgan yo'lini toping (m)."
         "\n\\shakl{\\grafikXT{6}{6}{(0,1) (2,3) (4,3) (6,6)}{s}{m}}",
  "$3$", "$5$", "$6$", "$2$", "A", MUA, "-",
  [r"Oraliqni bo'laklarga ajratamiz.",
   r"$2$--$4$ s: grafik gorizontal, $x$ o'zgarmaydi -- yo'l $0$.",
   r"$4$--$6$ s: $x$ $3$ dan $6$ ga o'sdi, yo'l $|6-3|=3$ m.",
   r"$S=0+3=3$ m.",
   r"Jism bir yo'nalishda harakatlangani uchun ko'chish ham $3$ m."]),

 # ── 23-usul: koordinatalardan ko'chish va vaqt ──
 (23, 3, "Jism $(2;3)$ nuqtadan $(8;11)$ nuqtaga to'g'ri chiziq bo'ylab "
         "$5$ m/s tekis tezlik bilan bordi. Koordinatalar metrda. "
         "Harakat vaqtini toping (s).",
  "$2$", "$10$", "$5$", "$3$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $(2;3)\to(8;11)$, $v=5$ m/s. \quad "
   r"\textbf{Topish:} $t$ -- ?",
   r"$\Delta x=8-2=6$ m, \quad $\Delta y=11-3=8$ m.",
   r"$|\Delta\vec r|=\sqrt{\Delta x^{2}+\Delta y^{2}}"
   r"=\sqrt{36+64}=10$ m.",
   r"$t=\dfrac{|\Delta\vec r|}{v}=\dfrac{10}{5}$.",
   r"$t=2$ s."]),
 (23, 3, "Jism koordinatalar boshidan $(9;12)$ nuqtaga to'g'ri chiziq "
         "bo'ylab $3$ m/s tezlik bilan bordi. Koordinatalar metrda. "
         "Harakat vaqtini toping (s).",
  "$5$", "$7$", "$15$", "$4$", "A", MUA, "-",
  [r"$\Delta x=9$ m, \quad $\Delta y=12$ m.",
   r"$|\Delta\vec r|=\sqrt{81+144}=\sqrt{225}=15$ m.",
   r"$t=\dfrac{15}{3}$.",
   r"$t=5$ s.",
   r"Bu $3{:}4{:}5$ uchburchagi ($9{:}12{:}15$)."]),

 # ── 24-usul: asbob va kattalik ──
 (24, 1, "Avtomobil spidometri qaysi fizik kattalikni o'lchaydi?",
  "tezlikni", "bosib o'tilgan yo'lni", "tezlanishni", "vaqtni",
  "A", MUA, "-",
  [r"Spidometr strelkasi harakat davomida uzluksiz o'zgarib turadi.",
   r"U shu paytdagi \textbf{oniy tezlikni} ko'rsatadi.",
   r"O'lchov birligi -- km/soat yoki m/s.",
   r"Bosib o'tilgan yo'lni esa odometr o'lchaydi."]),
 (24, 2, "Avtomobil odometri qaysi fizik kattalikni o'lchaydi?",
  "bosib o'tilgan yo'lni", "tezlikni", "ko'chishni", "tezlanishni",
  "A", MUA, "-",
  [r"Odometr raqamlari faqat \emph{ortib} boradi, hech qachon kamaymaydi.",
   r"U g'ildirak aylanishlarini sanaydi va yo'l uzunligini beradi.",
   r"O'lchov birligi -- km.",
   r"Ko'chish emas: avtomobil boshlang'ich nuqtaga qaytsa ham "
   r"odometr nolga qaytmaydi."]),

 # ── 25-usul: o'lchamlik tahlili ──
 (25, 3, "$[\\text{m/s}^{2}]\\cdot[\\text{s}]$ ifodasi qaysi fizik "
         "kattalikning o'lchamligini beradi?",
  "tezlik", "yo'l", "tezlanish", "vaqt", "A", MUA, "-",
  [r"Birliklarni yozamiz: $\dfrac{\text{m}}{\text{s}^{2}}"
   r"\cdot\text{s}$.",
   r"$\text{s}$ qisqaradi: $\dfrac{\text{m}}{\text{s}}$.",
   r"m/s -- bu \textbf{tezlik} birligi.",
   r"Haqiqatan $v=a\,t$ formulasi shunga mos keladi."]),
 (25, 3, "$[\\text{m/s}]\\cdot[\\text{s}]$ ifodasi qaysi fizik "
         "kattalikning o'lchamligini beradi?",
  "yo'l", "tezlik", "tezlanish", "vaqt", "A", MUA, "-",
  [r"$\dfrac{\text{m}}{\text{s}}\cdot\text{s}$.",
   r"$\text{s}$ qisqaradi, qoladi: $\text{m}$.",
   r"Metr -- \textbf{uzunlik} (yo'l, masofa) birligi.",
   r"$S=v\,t$ formulasi shuni tasdiqlaydi."]),

 # ── 26-usul: davriy borib-kelishda uchrashishlar ──
 (26, 5, "$A$ va $B$ nuqtalar orasi $30$ m. Ikki jism bir vaqtda $A$ "
         "va $B$ dan bir-biriga qarab chiqdi: tezliklari $3$ m/s va "
         "$2$ m/s. Ular chetlarga yetib qaytadi. $60$ s ichida ular "
         "necha marta qarama-qarshi uchrashadi?",
  "$5$", "$3$", "$6$", "$10$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $L=30$ m, $v_{1}=3$, $v_{2}=2$ m/s, $t=60$ s.",
   r"Qarama-qarshi uchrashuv paytida ikkalasi bosgan yo'llar "
   r"yig'indisi $L$, $3L$, $5L$, \dots bo'ladi (toq karrali).",
   r"$60$ s da jami yo'l: $(3+2)\cdot60=300$ m.",
   r"Toq karralar: $30$, $90$, $150$, $210$, $270$ -- hammasi $300$ dan "
   r"kichik.",
   r"Demak $5$ marta uchrashadi."]),
 (26, 5, "Oldingi masaladagi sharoitda ($L=30$ m, $3$ va $2$ m/s) "
         "dastlabki $40$ sekundda ular necha marta qarama-qarshi "
         "uchrashadi?",
  "$3$", "$2$", "$4$", "$5$", "A", MUA, "-",
  [r"$40$ s da jami yo'l: $(3+2)\cdot40=200$ m.",
   r"Uchrashuv shartlari: yig'indi $30$, $90$, $150$, $210$, \dots",
   r"$200$ dan kichiklari: $30$, $90$, $150$ -- uchta.",
   r"Demak $3$ marta uchrashadi.",
   r"$210>200$, shuning uchun to'rtinchi uchrashuv $40$ s ga ulgurmaydi."]),

 # ── 27-usul: tekis harakat ta'rifi ──
 (27, 2, "To'g'ri chiziqli tekis harakat uchun qaysi shart "
         "\\emph{shart emas}?",
  "tezlanish nolga teng", "tezlik moduli o'zgarmas",
  "traektoriya to'g'ri chiziq", "boshlang'ich koordinata nolga teng",
  "D", MUA, "-",
  [r"To'g'ri chiziqli tekis harakat ta'rifi: tezlik \emph{vektori} "
   r"o'zgarmas.",
   r"Bundan kelib chiqadi: tezlik moduli o'zgarmas va traektoriya "
   r"to'g'ri chiziq.",
   r"$v=\text{const}$ bo'lgani uchun $a=0$.",
   r"Boshlang'ich koordinata esa ixtiyoriy bo'lishi mumkin -- u sanoq "
   r"boshini qayerga qo'yganimizga bog'liq."]),
 (27, 2, "Quyidagi harakatlardan qaysi biri to'g'ri chiziqli tekis "
         "harakatga misol bo'ladi?",
  "Yer atrofida aylanayotgan sun'iy yo'ldosh",
  "tekis yo'lda o'zgarmas tezlik bilan ketayotgan avtomobil",
  "erkin tushayotgan tosh", "tebranayotgan mayatnik",
  "B", MUA, "-",
  [r"Ikki shart bir vaqtda bajarilishi kerak: traektoriya to'g'ri "
   r"chiziq va tezlik moduli o'zgarmas.",
   r"Sun'iy yo'ldosh -- traektoriyasi aylana, shart buzilgan.",
   r"Erkin tushayotgan tosh -- to'g'ri chiziq, lekin tezligi ortadi.",
   r"Mayatnik -- yo'nalishi ham, tezligi ham o'zgaradi.",
   r"Faqat avtomobil ikkala shartni qanoatlantiradi."]),

 # ── 28-usul: o'ralgan tasma qalinligi ──
 (28, 5, "G'altakka o'ralgan tasmaning tashqi radiusi $0{,}5$ m, ichki "
         "radiusi $0{,}3$ m. Tasma $4$ m/s tezlik bilan $100$ s davomida "
         "yozildi. Tasma qalinligini toping (mm). ($\\pi=3{,}14$)",
  "$1{,}26$", "$12{,}6$", "$0{,}126$", "$2{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $R=0{,}5$ m, $r=0{,}3$ m, $v=4$ m/s, "
   r"$t=100$ s. \quad \textbf{Topish:} $d$ -- ?",
   r"Tasma uzunligi: $L=v\,t=4\cdot100=400$ m.",
   r"Halqa yuzasi tasmaning yon yuzasiga teng: "
   r"$\pi(R^{2}-r^{2})=L\,d$.",
   r"$d=\dfrac{\pi(R^{2}-r^{2})}{L}"
   r"=\dfrac{3{,}14\cdot(0{,}25-0{,}09)}{400}$.",
   r"$d=\dfrac{3{,}14\cdot0{,}16}{400}=1{,}256\cdot10^{-3}$ m "
   r"$\approx1{,}26$ mm."]),
 (28, 5, "O'ralgan tasmaning tashqi radiusi $0{,}4$ m, ichki radiusi "
         "$0{,}2$ m. Yozilgan tasma uzunligi $600$ m bo'lsa, uning "
         "qalinligini toping (mm). ($\\pi=3{,}14$)",
  "$0{,}628$", "$1{,}26$", "$6{,}28$", "$0{,}314$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $R=0{,}4$ m, $r=0{,}2$ m, $L=600$ m.",
   r"$d=\dfrac{\pi(R^{2}-r^{2})}{L}$.",
   r"$R^{2}-r^{2}=0{,}16-0{,}04=0{,}12$ m$^{2}$.",
   r"$d=\dfrac{3{,}14\cdot0{,}12}{600}=\dfrac{0{,}3768}{600}$.",
   r"$d=6{,}28\cdot10^{-4}$ m $=0{,}628$ mm."]),

 # ── 29-usul: qiya tezlikni ajratish ──
 (29, 3, "Jism gorizont bilan $30^{\\circ}$ burchak ostida $20$ m/s "
         "tezlik bilan harakatlanmoqda. Tezlikning gorizontal tashkil "
         "etuvchisini toping (m/s). ($\\cos30^{\\circ}=0{,}87$)",
  "$17{,}4$", "$10$", "$20$", "$11{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=20$ m/s, $\alpha=30^{\circ}$. \quad "
   r"\textbf{Topish:} $v_{x}$ -- ?",
   r"$v_{x}=v\cos\alpha$ -- gorizontal tashkil etuvchi.",
   r"$v_{x}=20\cdot0{,}87$.",
   r"$v_{x}=17{,}4$ m/s.",
   r"Vertikal tashkil etuvchi $v_{y}=20\sin30^{\circ}=10$ m/s ($B$)."]),
 (29, 3, "Jism gorizont bilan $53^{\\circ}$ burchak ostida $10$ m/s "
         "tezlik bilan harakatlanmoqda. Tezlikning vertikal tashkil "
         "etuvchisini toping (m/s). ($\\sin53^{\\circ}=0{,}8$)",
  "$8$", "$6$", "$10$", "$5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=10$ m/s, $\alpha=53^{\circ}$.",
   r"$v_{y}=v\sin\alpha$ -- vertikal tashkil etuvchi.",
   r"$v_{y}=10\cdot0{,}8$.",
   r"$v_{y}=8$ m/s.",
   r"Gorizontal esa $v_{x}=10\cos53^{\circ}=6$ m/s ($B$) -- "
   r"$6^{2}+8^{2}=10^{2}$, tekshirish mos."]),

 # ── 30-usul: ikki marta uchrashish ──
 (30, 5, "Ikki jism $A$ va $B$ punktlardan bir-biriga qarab bir vaqtda "
         "chiqdi va birinchi marta $B$ dan $30$ km uzoqlikda uchrashdi. "
         "Chetlarga yetib darhol qaytgach, ikkinchi marta $A$ dan $20$ "
         "km uzoqlikda uchrashdi. $AB$ masofani toping (km).",
  "$70$", "$50$", "$90$", "$60$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $1$-uchrashuv $B$ dan $30$ km, "
   r"$2$-uchrashuv $A$ dan $20$ km.",
   r"Birinchi uchrashuvgacha ikkalasi birgalikda $S$ yo'l bosadi; "
   r"ikkinchisigacha esa $3S$.",
   r"Demak ikkinchi uchrashuvga qadar har biri o'z yo'lidan "
   r"\emph{uch barobar} ko'p bosadi.",
   r"$B$ dan chiqqan jism: birinchi marta $30$ km, ikkinchi martagacha "
   r"$3\cdot30=90$ km.",
   r"Bu $S+20$ ga teng: $S+20=90 \Rightarrow S=70$ km."]),
 (30, 5, "Ikki jism $A$ va $B$ dan bir-biriga qarab chiqdi va birinchi "
         "marta $B$ dan $40$ km uzoqlikda uchrashdi. Ikkinchi marta esa "
         "$A$ dan $30$ km uzoqlikda uchrashdi. $AB$ masofani toping (km).",
  "$90$", "$70$", "$120$", "$110$", "A", MUA, "-",
  [r"$B$ dan chiqqan jism birinchi uchrashuvgacha $40$ km bosdi.",
   r"Ikkinchi uchrashuvgacha jami yo'l $3$ barobar: $3\cdot40=120$ km.",
   r"Bu masofa $S$ (to'liq yo'l) va yana $30$ km dan iborat.",
   r"$S+30=120$.",
   r"$S=90$ km."]),

 # ── 31-usul: koordinata va vaqtdan harakat tenglamasi ──
 (31, 3, "Jism to'g'ri chiziqli tekis harakat qilmoqda. $t_{1}=2$ s da "
         "uning koordinatasi $5$ m, $t_{2}=6$ s da $17$ m. Harakat "
         "tenglamasini yozing.",
  "$x=-1+3t$", "$x=5+3t$", "$x=1+3t$", "$x=-1+2t$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $(2$ s; $5$ m$)$, $(6$ s; $17$ m$)$.",
   r"$v=\dfrac{x_{2}-x_{1}}{t_{2}-t_{1}}=\dfrac{17-5}{6-2}=3$ m/s.",
   r"$x=x_{0}+v\,t$, bundan $x_{0}=x_{1}-v\,t_{1}$.",
   r"$x_{0}=5-3\cdot2=-1$ m.",
   r"$x=-1+3t$."]),
 (31, 3, "Jism to'g'ri chiziqli tekis harakat qilmoqda. $t_{1}=1$ s da "
         "koordinatasi $8$ m, $t_{2}=5$ s da $0$ m. Harakat tenglamasini "
         "yozing.",
  "$x=10-2t$", "$x=8-2t$", "$x=10+2t$", "$x=8-t$", "A", MUA, "-",
  [r"$v=\dfrac{0-8}{5-1}=-2$ m/s (koordinata kamaymoqda).",
   r"$x_{0}=x_{1}-v\,t_{1}=8-(-2)\cdot1$.",
   r"$x_{0}=10$ m.",
   r"$x=10-2t$.",
   r"Tekshirish: $t=5$ da $x=10-10=0$ -- mos."]),

 # ── 32-usul: birgalikda ishlash ──
 (32, 4, "Ikki quvur hovuzni alohida-alohida $6$ soat va $3$ soatda "
         "to'ldiradi. Ikkalasi birga ochilsa hovuz qancha vaqtda "
         "to'ladi (soat)?",
  "$2$", "$4{,}5$", "$9$", "$1{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $t_{1}=6$ soat, $t_{2}=3$ soat. \quad "
   r"\textbf{Topish:} $t$ -- ?",
   r"Tezliklar qo'shiladi: $\dfrac{1}{t}=\dfrac{1}{t_{1}}"
   r"+\dfrac{1}{t_{2}}$.",
   r"$\dfrac{1}{t}=\dfrac{1}{6}+\dfrac{1}{3}=\dfrac{1+2}{6}"
   r"=\dfrac{1}{2}$.",
   r"$t=2$ soat.",
   r"Javob eng tez quvurnikidan ham kichik bo'lishi shart."]),
 (32, 4, "Ikki ishchi bir ishni alohida $4$ soat va $12$ soatda "
         "bajaradi. Birgalikda qancha vaqtda bajarishadi (soat)?",
  "$3$", "$8$", "$6$", "$16$", "A", MUA, "-",
  [r"$\dfrac{1}{t}=\dfrac{1}{4}+\dfrac{1}{12}=\dfrac{3+1}{12}"
   r"=\dfrac{4}{12}=\dfrac{1}{3}$.",
   r"$t=3$ soat.",
   r"Yoki formula bilan: $t=\dfrac{t_{1}t_{2}}{t_{1}+t_{2}}"
   r"=\dfrac{48}{16}=3$ soat.",
   r"O'rtacha arifmetik $8$ soat ($B$) -- bu noto'g'ri yondashuv."]),

 # ── 33-usul: tenglamadan harakat turini aniqlash ──
 (33, 2, "Jismning harakat tenglamasi $x=5+3t$ (SI). Bu qanday harakat?",
  "to'g'ri chiziqli tekis", "tekis tezlanuvchan", "tekis sekinlanuvchan",
  "jism tinch turibdi", "A", MUA, "-",
  [r"Tenglamada $t$ faqat \emph{birinchi} darajada qatnashgan.",
   r"Umumiy ko'rinish: $x=x_{0}+v\,t$, bunda $x_{0}=5$ m, $v=3$ m/s.",
   r"$v$ o'zgarmas, $t^{2}$ hadi yo'q -- demak $a=0$.",
   r"Bu \textbf{to'g'ri chiziqli tekis} harakat."]),
 (33, 3, "Jismning harakat tenglamasi $x=2+4t+t^{2}$ (SI). Bu qanday "
         "harakat va tezlanishi qancha (m/s$^{2}$)?",
  "tekis tezlanuvchan; $2$", "tekis tezlanuvchan; $1$",
  "tekis; $0$", "tekis sekinlanuvchan; $2$", "A", MUA, "-",
  [r"Tenglamada $t^{2}$ hadi bor -- demak harakat tekis emas.",
   r"Umumiy ko'rinish: $x=x_{0}+v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"Taqqoslaymiz: $\dfrac{a}{2}=1$, bundan $a=2$ m/s$^{2}$.",
   r"$a>0$ va $v_{0}=4>0$ -- bir yo'nalishda, demak "
   r"\textbf{tezlanuvchan}.",
   r"Koeffitsiyentni to'g'ridan-to'g'ri $a$ deb olish ($B$) -- "
   r"eng ko'p uchraydigan xato."]),

 # ── 34-usul: ko'rish burchagidan tezlik ──
 (34, 5, "Balandligi $40$ m bo'lgan minora tepasidan yo'ldagi "
         "avtomobil kuzatilmoqda. Ko'rish yo'nalishi vertikal bilan "
         "hosil qilgan burchagi tangensi $0{,}75$ dan $2$ gacha "
         "o'zgarishiga $10$ s ketdi. Avtomobil tezligini toping (m/s).",
  "$5$", "$8$", "$3$", "$11$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $h=40$ m, $\tan\alpha_{1}=0{,}75$, "
   r"$\tan\alpha_{2}=2$, $\Delta t=10$ s.",
   r"Minora tagidan avtomobilgacha masofa: $x=h\tan\alpha$.",
   r"$x_{1}=40\cdot0{,}75=30$ m.",
   r"$x_{2}=40\cdot2=80$ m.",
   r"$v=\dfrac{x_{2}-x_{1}}{\Delta t}=\dfrac{50}{10}=5$ m/s."]),
 (34, 5, "Balandligi $20$ m bo'lgan ustun tepasidan jism kuzatilmoqda. "
         "Ko'rish yo'nalishining vertikal bilan hosil qilgan burchagi "
         "tangensi $1$ dan $3$ gacha $5$ s da o'zgardi. Jism tezligini "
         "toping (m/s).",
  "$8$", "$5$", "$12$", "$4$", "A", MUA, "-",
  [r"$x=h\tan\alpha$.",
   r"$x_{1}=20\cdot1=20$ m.",
   r"$x_{2}=20\cdot3=60$ m.",
   r"$\Delta x=60-20=40$ m.",
   r"$v=\dfrac{40}{5}=8$ m/s."]),

 # ── 35-usul: yetib kelish vaqtlari farqi ──
 (35, 3, "Ikki avtomobil bir vaqtda $120$ km masofani bosib o'tdi. "
         "Birinchisi $60$ km/soat tezlik bilan yurdi, ikkinchisi undan "
         "$1$ soat kech yetib keldi. Ikkinchisining tezligini toping "
         "(km/soat).",
  "$40$", "$30$", "$60$", "$45$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $S=120$ km, $v_{1}=60$ km/soat, "
   r"$\Delta t=1$ soat.",
   r"$t_{1}=\dfrac{S}{v_{1}}=\dfrac{120}{60}=2$ soat.",
   r"$t_{2}=t_{1}+\Delta t=2+1=3$ soat.",
   r"$v_{2}=\dfrac{S}{t_{2}}=\dfrac{120}{3}$.",
   r"$v_{2}=40$ km/soat."]),
 (35, 3, "Ikki jism $180$ km masofani bosib o'tdi. Birinchisining "
         "tezligi $90$ km/soat, ikkinchisi $1$ soat kech yetib keldi. "
         "Ikkinchisining tezligini toping (km/soat).",
  "$60$", "$45$", "$90$", "$30$", "A", MUA, "-",
  [r"$t_{1}=\dfrac{180}{90}=2$ soat.",
   r"$t_{2}=2+1=3$ soat.",
   r"$v_{2}=\dfrac{180}{3}$.",
   r"$v_{2}=60$ km/soat.",
   r"Tezliklar farqi $30$ km/soat, lekin vaqt farqi $1$ soat -- "
   r"bular teng proporsiyada emas."]),

 # ── 36-usul: traektoriya va harakat tenglamasi ──
 (36, 2, "Quyidagilardan qaysi biri \\emph{traektoriya} tenglamasi?",
  "$y=2x+1$", "$x=3+4t$", "$v=5+2t$", "$S=6t$", "A", MUA, "-",
  [r"Traektoriya -- jism o'tgan nuqtalarning \emph{geometrik o'rni}.",
   r"Uning tenglamasida vaqt qatnashmaydi: $y=f(x)$.",
   r"$y=2x+1$ -- aynan shunday ko'rinish, demak traektoriya tenglamasi.",
   r"Qolgan uchtasida $t$ bor -- ular harakat tenglamalari."]),
 (36, 2, "$x=3+4t$ tenglamasi nimani ifodalaydi?",
  "harakat tenglamasini", "traektoriya tenglamasini",
  "tezlik grafigini", "yo'l tenglamasini", "A", MUA, "-",
  [r"Tenglamada koordinata \emph{vaqtga} bog'langan: $x=f(t)$.",
   r"Bu -- \textbf{harakat tenglamasi}: jismning har paytdagi "
   r"vaziyatini beradi.",
   r"Traektoriya tenglamasi esa $y=f(x)$ ko'rinishida bo'lardi.",
   r"$x_{0}=3$ m, $v=4$ m/s -- to'g'ri chiziqli tekis harakat."]),
]


def _kalit(usul_order: int, savol: str) -> str:
    """Takrorlanmas kalit.

    Savol boshining 36 belgisi YETARLI EMAS: bir usulning ikki misoli
    bir xil boshlanishi mumkin va ular bitta kalitga tushib, biri
    ikkinchisini o'chirib yuboradi. Shuning uchun to'liq matn xeshi
    qo'shiladi.
    """
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q2-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


# ─────────────────── javoblarni mustaqil tekshirish ───────────────────
def _son(v: float) -> str:
    return ("%g" % round(v, 6)).replace(".", ",")


def _mustaqil_hisob() -> dict[tuple[int, str], tuple[str, ...]]:
    """Har misolning javobi formuladan QAYTA hisoblanadi (TEST-006)."""
    return {
        (1, "Jism $15$ m/s"): (_son(15 * 4),),
        (1, "Avtomobil tezligi"): ("8",),                 # 0,9*1,2 = 1,08
        (2, "Velosipedchi"): (_son(99 / 5.5 / 3.6),),
        (2, "Jismning bosib o'tadigan"): ("3",),          # 1,5/0,5 = 3
        (2, "Birinchi avtomobil"): ("1,5",),              # (3S/2t)/(S/t)
        (3, "Oqimining tezligi"): ("8", "20"),            # 8 soat 20 min
        (3, "Harakat tezligi $18$ sm/s"): (_son(54 / 0.18 / 60),),
        (3, "Avtomobil belgilangan"): (_son(2.4 / 1.2),),
        (4, "$600$ m/min"): (_son(600 / 60),),
        (4, "$2$ km/s"): (_son(2 * 1000),),
        (4, "$72$ km/soat tezlik bilan"): (_son(72 / 3.6 * 5),),
        (5, "Jism $x=6+3t$"): (_son(6 + 3 * 4),),
        (5, "Jism $x=20-4t$"): (_son(20 / 4),),
        (6, "$OX$ o'qida jism"): ("0", "-8"),
        (6, "Jism $x=15-3t$"): ("15", "3"),
        (7, "Ikki shahar"): (_son(600 / (8 + 12)),),
        (7, "Ikki poyezd"): (_son(2100 / (54 / 3.6 + 72 / 3.6)),),
        (8, "Velosipedchi $5$ m/s"): (_son(200 / (15 - 5)),),
        (8, "Tezligi $90$ km/soat"): (_son(90 / 3.6 - 5),),
        (9, "Rasmda jismning"): (_son((3 - 1) / 2),),
        (9, "Rasmdagi $x$--$t$"): ("2", "4", _son((6 - 3) / 2)),
        (10, "Rasmda jismning $v$--$t$"): (_son(4 * (5 - 1)),),
        (10, "$v$--$t$ grafikda"): (_son(20 / 4),),
        (11, "Uzunligi $150$ m"): (_son(150 / 15),),
        (11, "Poyezd $72$ km/soat"): (_son(72 / 3.6 * 9),),
        (12, "Uzunligi $480$ m"): (_son((480 + 720) / 120 * 3.6),),
        (12, "Uzunligi $200$ m"): (_son((200 + 300) / 10),),
        (13, "Ikkita moddiy nuqta $x_{1}=-1+4t$"): ("7", "2"),
        (14, "Rasmda ikki jismning"): ("1",),
        (14, "Rasmdagi grafiklarga"): ("3,3",),
        # ══ kengaytirilgan taksonomiya ══
        # 15-usul: ikkalasini m/s ga keltirib nisbat
        (15, "$1$ km/s tezlik"): ("3,6cdot10^6",),
        (15, "$72$ km/soat tezlik"): (_son((72 / 3.6) / 5),),
        # 17-usul: S/v1 - S/v2 = dt
        (17, "Ikki avtomobil bir joydan"): (_son(1 / (1 / 60 - 1 / 90)),),
        (17, "Ikki jism bir nuqtadan bir manzilga"):
            (_son(2 / (1 / 40 - 1 / 60)),),
        # 18-usul: t*(1/k - 1) = dt
        (18, "Avtomobil rejadagi tezligining"): (_son(0.5 / (1 / 0.8 - 1)),),
        (18, "Poyezd rejadagi tezligining"):
            (_son((1 / 3) / (1 / 0.75 - 1)),),
        # 19-usul: teng oraliq -> tekis, ortuvchi -> tezlanuvchan
        (19, "Rasmda jismning teng vaqt oraliqlaridagi holatlari "
             "ko'rsatilgan. Jism qanday harakat qilmoqda?"
             "\n\\shakl{\\strob{8}{0, 2, 4, 6, 8}}"): ("tekis",),
        (19, "Rasmda jismning teng vaqt oraliqlaridagi holatlari "
             "ko'rsatilgan. Jism qanday harakat qilmoqda?"
             "\n\\shakl{\\strob{8}{0, 1, 3, 6}}"): ("tezlanuvchan",),
        # 21-usul: S' = k1*k2*S
        (21, "Jismning tezligi $2$ marta"): (_son(1 / (2 * (1 / 3))),),
        (21, "Jismning tezligi $20"):
            (_son(round((1 - 1.2 * 0.8) * 100)),),
        # 22-usul: S = |x2 - x1|
        (22, "Rasmda jismning $x(t)$ grafigi berilgan. $0$ dan $2$"):
            (_son(abs(3 - 1)),),
        (22, "Rasmdagi $x(t)$ grafikka ko'ra jismning $2$ dan $6$"):
            (_son(abs(3 - 3) + abs(6 - 3)),),
        # 23-usul: t = sqrt(dx^2+dy^2)/v
        (23, "Jism $(2;3)$ nuqtadan"):
            (_son(((8 - 2) ** 2 + (11 - 3) ** 2) ** 0.5 / 5),),
        (23, "Jism koordinatalar boshidan"):
            (_son((9 ** 2 + 12 ** 2) ** 0.5 / 3),),
        # 24-usul: spidometr -> tezlik, odometr -> yo'l
        (24, "Avtomobil spidometri"): ("tezlik",),
        (24, "Avtomobil odometri"): ("yo'l",),
        # 25-usul: o'lchamlik tahlili
        (25, "$[\\text{m/s}^{2}]"): ("tezlik",),
        (25, "$[\\text{m/s}]"): ("yo'l",),
        # 26-usul: yig'indi = L, 3L, 5L ...
        (26, "$A$ va $B$ nuqtalar orasi"):
            (_son(len([k for k in range(1, 99, 2)
                       if k * 30 < (3 + 2) * 60])),),
        (26, "Oldingi masaladagi sharoitda"):
            (_son(len([k for k in range(1, 99, 2)
                       if k * 30 < (3 + 2) * 40])),),
        # 27-usul: x0 ixtiyoriy
        (27, "To'g'ri chiziqli tekis harakat uchun"): ("boshlang'ich",),
        (27, "Quyidagi harakatlardan"): ("avtomobil",),
        # 28-usul: d = pi(R^2-r^2)/L
        (28, "G'altakka o'ralgan"):
            (_son(round(3.14 * (0.5 ** 2 - 0.3 ** 2) / 400 * 1000, 2)),),
        (28, "O'ralgan tasmaning tashqi radiusi $0{,}4$"):
            (_son(round(3.14 * (0.4 ** 2 - 0.2 ** 2) / 600 * 1000, 3)),),
        # 29-usul: vx = v cos, vy = v sin
        (29, "Jism gorizont bilan $30"): (_son(20 * 0.87),),
        (29, "Jism gorizont bilan $53"): (_son(10 * 0.8),),
        # 30-usul: S = 3*a - b
        (30, "Ikki jism $A$ va $B$ punktlardan"): (_son(3 * 30 - 20),),
        (30, "Ikki jism $A$ va $B$ dan bir-biriga"): (_son(3 * 40 - 30),),
        # 31-usul: v = dx/dt, x0 = x1 - v*t1
        (31, "Jism to'g'ri chiziqli tekis harakat qilmoqda. $t_{1}=2$"):
            ("x=-1+3t",),
        (31, "Jism to'g'ri chiziqli tekis harakat qilmoqda. $t_{1}=1$"):
            ("x=10-2t",),
        # 32-usul: t = t1*t2/(t1+t2)
        (32, "Ikki quvur hovuzni"): (_son(6 * 3 / (6 + 3)),),
        (32, "Ikki ishchi bir ishni"): (_son(4 * 12 / (4 + 12)),),
        # 33-usul: x ~ t -> tekis;  x ~ t^2 -> a = 2*koef
        (33, "Jismning harakat tenglamasi $x=5+3t$"): ("tekis",),
        (33, "Jismning harakat tenglamasi $x=2+4t+t^{2}$"):
            ("tezlanuvchan;" + _son(2 * 1),),
        # 34-usul: x = h*tg(alfa), v = dx/dt
        (34, "Balandligi $40$ m"): (_son((40 * 2 - 40 * 0.75) / 10),),
        (34, "Balandligi $20$ m"): (_son((20 * 3 - 20 * 1) / 5),),
        # 35-usul: t2 = S/v1 + dt, v2 = S/t2
        (35, "Ikki avtomobil bir vaqtda $120$ km"):
            (_son(120 / (120 / 60 + 1)),),
        (35, "Ikki jism $180$ km"): (_son(180 / (180 / 90 + 1)),),
        # 36-usul: traektoriya y=f(x), harakat x=f(t)
        (36, "Quyidagilardan qaysi biri"): ("y=2x+1",),
        (36, "$x=3+4t$ tenglamasi"): ("harakat",),
    }


def _algebraik_tekshiruv() -> None:
    """Sonli bo'lmagan javoblar (nisbat, uchrashmaslik) uchun."""
    # 2-usul, 5-misol: (3S/2t) / (4S/2t / 2) = 1,5
    S, t = 12.0, 4.0
    v = (4 * S) / (2 * t) / 2          # birinchi avtomobildan uzeta
    assert abs((3 * S) / (2 * t) - 1.5 * v) < 1e-9
    # 13-usul, 2-misol: -1-3t = 3+2t  =>  t < 0  => uchrashmaydi
    t_uchr = (3 + 1) / (-3 - 2)
    assert t_uchr < 0


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")

TEKSHIRUV: dict[str, tuple[str, ...]] = {}
for _uo, _ball, _savol, *_qolgan in M:
    for (_u, _bosh), _kutilgan in _mustaqil_hisob().items():
        if _u == _uo and _savol.startswith(_bosh):
            TEKSHIRUV[_kalit(_uo, _savol)] = _kutilgan
            break


HARFLAR = "ABCD"


def _aralash(kalit, variantlar, javob, qadamlar):
    """To'g'ri javobni A) da qotib qolishdan saqlaydi.

    Misollar yozilganda to'g'ri variant odatda birinchi bo'lib
    yoziladi -- natijada butun hujjatda javob doim A) bo'lib qoladi va
    o'quvchi taxmin bilan yechadi. Bu yerda to'g'ri variant `dedup_key`
    xeshi bo'yicha tanlangan o'ringa ko'chiriladi: tanlov tasodifiy
    emas, shuning uchun skript qayta ishga tushirilganda javob
    o'zgarmaydi.
    """
    yangi = HARFLAR[int(hashlib.md5(kalit.encode("utf-8")).hexdigest(),
                        16) % 4]
    if yangi == javob:
        return variantlar, javob, qadamlar
    v = dict(zip(HARFLAR, variantlar))
    v[javob], v[yangi] = v[yangi], v[javob]
    almash = {javob: yangi, yangi: javob}
    qadamlar = [re.sub(r"Javob:\s*([ABCD])\)",
                       lambda m: "Javob: %s)" % almash.get(m.group(1),
                                                           m.group(1)), q)
                for q in qadamlar]
    return [v[h] for h in HARFLAR], yangi, qadamlar


def yoz(baza: Path | str = BAZA, yechim_yoli: Path | str = YECHIM) -> dict:
    """Misollarni bazaga yozadi. Idempotent (`dedup_key` bo'yicha)."""
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            "WHERE s.source_id=?", (QISM_SOURCE_ID,))}
        if not usullar:
            raise SystemExit("XATO: 2-qism mavzu usullari topilmadi.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 267, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if bor:
                # Matn ham yangilanadi — aks holda savol yoki chizmadagi
                # tuzatish bazaga yetib bormaydi (`dedup_key` faqat savol
                # boshiga qaraydi).
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind=? WHERE id=?",
                    (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                     qadamlar[-1], savol,
                     json.dumps({"A": a, "B": b, "C": c, "D": d},
                                ensure_ascii=False),
                     savol + TAB % (a, b, c, d),
                     "tikz" if "\\shakl" in savol else "none", bor["id"]))
                yech["yechimlar"][str(bor["id"])] = qadamlar
                mavjud += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_page, stem_text, options_json, latex_body,
                 answer_key, answer_explanation, figure_kind, section_no,
                 topic_id, subtopic_id, method_type_id, difficulty_ball,
                 difficulty_level, qc_visual, qc_answer, qc_classify, status,
                 created_at, source_book, source_page_book, source_kind,
                 dedup_key, priority, used_count, classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        'pass','pass','pass','qc_passed',datetime('now'),
                        ?,?,?,?,2,0,?)""",
                (manba, 0, savol,
                 json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1],
                 "tikz" if "\\shakl" in savol else "none",
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "2-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        joriy = {_kalit(uo, savol) for (uo, _b, savol, *_) in M}
        # FAQAT shu skript yozgan qatorlar tozalanadi. Qism mavzu
        # bo'yicha keng qidiruv ommaviy import qilingan savollarni ham
        # o'chirib yuboradi -- bir marta shunday yo'qotish bo'lgan.
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz267-q2-%",))
            if r["dedup_key"] not in joriy]
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)

        db.commit()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")

        kam = db.execute(
            'SELECT m."order", m.name, '
            "(SELECT COUNT(*) FROM question_bank_v2 q WHERE q.method_type_id=m.id "
            "AND q.status='qc_passed') n "
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            'WHERE s.source_id=? ORDER BY m."order"', (QISM_SOURCE_ID,)).fetchall()
        return {"qoshildi": qoshildi, "mavjud": mavjud,
                "ochirildi": len(eskirgan),
                "kam": [(r["order"], r["name"], r["n"]) for r in kam if r["n"] < 2],
                "usullar": len(kam), "jami": sum(r["n"] for r in kam)}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika 2-qism mavzu misollari")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    _algebraik_tekshiruv()
    n = yoz(a.db)
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['mavjud']}, "
          f"o'chirildi: {n['ochirildi']}")
    print(f"Usullar: {n['usullar']}, jami misollar: {n['jami']}")
    for uo, nom, soni in n["kam"]:
        print(f"  KAM [{soni}/2] {uo}) {nom}")
    if not n["kam"]:
        print("Barcha usullar kamida 2 ta misol bilan qoplandi")


if __name__ == "__main__":
    main()
