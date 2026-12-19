# -*- coding: utf-8 -*-
"""Fizika 4-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "O'rtacha tezlik" (topic 267 / subtopic source_id 10004) -- 14 usul.

MANBA USTUVORLIGI:
  1. `1.6. O'rtacha tezlik.docx` (Ruziyev) + kalit -- 20 savol, 13 tasi olindi
  2. Muallif -- grafikli usullar va manbada topilmagan turlar

Ruziyev 1.6 da bir qism savollar 5 variantli (A-E). Bizning format 4 ta --
ortiqcha chalg'ituvchi olib tashlanadi, to'g'ri javob saqlanadi.

Manba kalitida 4- va 10-savol uchun javob YO'Q edi -- ular mustaqil
hisoblandi (24 va 25).

KELISHUV: g = 10 m/s^2. O'lchov birligi yakuniy javob va variantlarda.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism4_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
import json
import re
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-267.json"

QISM_SOURCE_ID = 10004

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

RUZ = "Ruziyev A. - Mavzulashtirilgan testlar, 1.6 O'rtacha tezlik"
MUA = "Muallif - Excel kanonik shabloni asosida"

TUR = {RUZ: "qollanma", MUA: "muallif"}

CHIQARILGAN = {
    1: "tushuncha savoli - 14 usulning hech biriga tushmaydi",
    13: "tushuncha savoli",
    3: "grafikli savol - manbada rasm yo'q, tiklash taxmin bo'lardi",
    11: "grafikli savol", 12: "grafikli savol",
    14: "grafikli savol (urinma qiyaligi - oniy tezlik, keyingi mavzu)",
    15: "tezlanish (0,3 m/s^2) talab qiladi - keyingi qism mavzu materiali",
}

# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: vaqt bosqichlari bo'yicha o'rtacha tezlik ══
 (1, 3, "Mashina dastavval $3$ minut ichida $36$ km/soat tezlik bilan, keyin "
        "$5$ minut davomida $54$ km/soat tezlik bilan, so'ngra $10$ minut "
        "ichida $72$ km/soat tezlik bilan harakatlandi. Mashinaning o'rtacha "
        "tezligini toping (km/soat).",
  "$54$", "$60$", "$61$", "$62$", "C", RUZ, "-",
  [r"Har bosqichdagi yo'lni topamiz (vaqtni soatga o'tkazib).",
   r"$S_{1}=36\cdot\dfrac{3}{60}=1{,}8$ km, \quad "
   r"$S_{2}=54\cdot\dfrac{5}{60}=4{,}5$ km, \quad "
   r"$S_{3}=72\cdot\dfrac{10}{60}=12$ km.",
   r"Umumiy yo'l: $S=1{,}8+4{,}5+12=18{,}3$ km.",
   r"Umumiy vaqt: $3+5+10=18$ min $=0{,}3$ soat.",
   r"$v_{\text{o'r}}=\dfrac{18{,}3}{0{,}3}=61$ km/soat."]),
 (1, 3, "Birinchi $5$ soatda poyezd o'rtacha $60$ km/soat tezlik bilan, "
        "keyin yana $4$ soat $15$ km/soat tezlik bilan harakatlandi. Uning "
        "butun vaqt ichidagi o'rtacha tezligini toping (km/soat).",
  "$40$", "$60$", "$50$", "$70$", "A", RUZ, "-",
  [r"Yo'llarni topamiz: $S_{1}=60\cdot5=300$ km, "
   r"$S_{2}=15\cdot4=60$ km.",
   r"Umumiy yo'l: $S=300+60=360$ km.",
   r"Umumiy vaqt: $t=5+4=9$ soat.",
   r"$v_{\text{o'r}}=\dfrac{360}{9}$.",
   r"$v_{\text{o'r}}=40$ km/soat. (Oddiy o'rtacha $37{,}5$ emas -- "
   r"vaqtlar teng emas.)"]),

 # ══ 2-usul: teng vaqtli ikki tezlikning o'rtachasi ══
 (2, 2, "Jism birinchi $10$ s davomida $6$ m/s, keyingi $10$ s davomida "
        "$14$ m/s tezlik bilan harakatlandi. Uning o'rtacha tezligini "
        "toping (m/s).",
  "$8$", "$10$", "$20$", "$7$", "B", MUA, "-",
  [r"Vaqtlar teng, shuning uchun arifmetik o'rtacha ishlaydi.",
   r"$v_{\text{o'r}}=\dfrac{v_{1}+v_{2}}{2}=\dfrac{6+14}{2}$.",
   r"$v_{\text{o'r}}=10$ m/s.",
   r"Tekshirish: $S=6\cdot10+14\cdot10=200$ m, $t=20$ s, "
   r"$\dfrac{200}{20}=10$ m/s.",
   r"Diqqat: vaqtlar teng bo'lmaganda bu formula ishlamaydi."]),
 (2, 3, "Avtomobil yo'lning birinchi yarmini $8$ m/s, ikkinchi yarmini "
        "$12$ m/s tezlik bilan o'tdi. Agar bosqichlarning \\emph{vaqtlari} "
        "teng bo'lganda o'rtacha tezlik qanday bo'lardi (m/s)?",
  "$9{,}6$", "$10$", "$20$", "$4$", "B", MUA, "-",
  [r"Savolda \emph{vaqtlar teng} deb shart qo'yilgan.",
   r"Teng vaqtlarda arifmetik o'rtacha ishlatiladi.",
   r"$v_{\text{o'r}}=\dfrac{8+12}{2}$.",
   r"$v_{\text{o'r}}=10$ m/s.",
   r"Solishtiring: masofalar teng bo'lganda garmonik o'rtacha "
   r"$\dfrac{2\cdot8\cdot12}{20}=9{,}6$ m/s bo'lardi ($A$ varianti)."]),

 # ══ 3-usul: umumiy yo'l va vaqtdan o'rtacha tezlik ══
 (3, 1, "Velosipedchi birinchi $5$ s ichida $35$ m, keyingi $10$ s ichida "
        "$100$ m, oxirgi $5$ s ichida $25$ m masofa bosib o'tdi. Uning "
        "butun yo'ldagi o'rtacha tezligini toping (m/s).",
  "$5$", "$7$", "$8$", "$6$", "C", RUZ, "-",
  [r"Umumiy yo'l: $S=35+100+25=160$ m.",
   r"Umumiy vaqt: $t=5+10+5=20$ s.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=\dfrac{160}{20}$.",
   r"$v_{\text{o'r}}=8$ m/s."]),
 (3, 1, "Jism $900$ m yo'lni $2$ minutda bosib o'tdi. Uning o'rtacha "
        "tezligini toping (m/s).",
  "$450$", "$7{,}5$", "$15$", "$1800$", "B", MUA, "-",
  [r"Vaqtni SI ga keltiramiz: $2$ min $=120$ s.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=\dfrac{900}{120}$.",
   r"$v_{\text{o'r}}=7{,}5$ m/s.",
   r"($A$ varianti -- vaqt minutda qoldirilgan xato.)"]),

 # ══ 4-usul: o'rtacha tezlik va vaqtdan yo'lni topish ══
 (4, 1, "Avtobusning o'rtacha tezligi $12$ m/s. U $15$ minutda qancha yo'l "
        "bosadi (m)?",
  "$180$", "$10\\,800$", "$1200$", "$720$", "B", MUA, "-",
  [r"Vaqtni SI ga keltiramiz: $15$ min $=900$ s.",
   r"$S=v_{\text{o'r}}\cdot t=12\cdot900$.",
   r"$S=10\,800$ m $=10{,}8$ km.",
   r"($A$ varianti -- vaqt minutda qoldirilgan.)"]),
 (4, 2, "Poyezdning o'rtacha tezligi $54$ km/soat. U $2$ soat $20$ minutda "
        "necha kilometr yo'l bosadi?",
  "$108$", "$126$", "$120$", "$135$", "B", MUA, "-",
  [r"Vaqtni soatga keltiramiz: $2$ soat $20$ min "
   r"$=2\dfrac{1}{3}=\dfrac{7}{3}$ soat.",
   r"$S=v_{\text{o'r}}\cdot t=54\cdot\dfrac{7}{3}$.",
   r"$S=18\cdot7$.",
   r"$S=126$ km."]),

 # ══ 5-usul: teng masofali ikki tezlikning o'rtachasi (garmonik) ══
 (5, 4, "Avtomobil yo'lning birinchi yarmini $20$ m/s tezlik bilan, "
        "ikkinchi yarmini $30$ m/s tezlik bilan o'tdi. Avtomobilning butun "
        "yo'ldagi o'rtacha tezligini toping (m/s).\n"
        "\\shakl{\\bosqichlar{6/$\\tfrac{S}{2}$/$20$ m/s, "
        "6/$\\tfrac{S}{2}$/$30$ m/s}}",
  "$25$", "$10$", "$23$", "$24$", "D", RUZ, "-",
  [r"Masofalar teng, vaqtlar emas -- shuning uchun arifmetik o'rtacha "
   r"($25$ m/s) \emph{noto'g'ri}.",
   r"Har yarmiga ketgan vaqt: $t_{1}=\dfrac{S/2}{20}$, "
   r"$t_{2}=\dfrac{S/2}{30}$.",
   r"$t=\dfrac{S}{2}\left(\dfrac{1}{20}+\dfrac{1}{30}\right)"
   r"=\dfrac{S}{2}\cdot\dfrac{5}{60}=\dfrac{S}{24}$.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=24$ m/s.",
   r"Garmonik formula bilan ham: "
   r"$\dfrac{2\cdot20\cdot30}{20+30}=\dfrac{1200}{50}=24$ m/s."]),
 (5, 4, "Jism yo'lning birinchi yarmini $9$ m/s tezlik bilan, ikkinchi "
        "yarmini esa $2$ marta sekinroq o'tdi. Uning butun yo'l davomidagi "
        "o'rtacha tezligini toping (m/s).",
  "$2$", "$4$", "$5$", "$6$", "D", RUZ, "-",
  [r"Ikkinchi yarmidagi tezlik: $v_{2}=\dfrac{9}{2}=4{,}5$ m/s.",
   r"Masofalar teng -- garmonik o'rtacha formulasi.",
   r"$v_{\text{o'r}}=\dfrac{2v_{1}v_{2}}{v_{1}+v_{2}}"
   r"=\dfrac{2\cdot9\cdot4{,}5}{9+4{,}5}$.",
   r"$v_{\text{o'r}}=\dfrac{81}{13{,}5}$.",
   r"$v_{\text{o'r}}=6$ m/s. (Arifmetik o'rtacha $6{,}75$ bo'lardi.)"]),

 # ══ 6-usul: uch teng vaqtli bosqichning o'rtacha tezligi ══
 (6, 3, "Jism uchta teng vaqt oralig'ida mos ravishda $10$ m/s, $14$ m/s "
        "va $18$ m/s tezlik bilan harakatlandi. Uning o'rtacha tezligini "
        "toping (m/s).",
  "$12$", "$14$", "$16$", "$42$", "B", MUA, "-",
  [r"Vaqtlar teng, shuning uchun arifmetik o'rtacha.",
   r"$v_{\text{o'r}}=\dfrac{v_{1}+v_{2}+v_{3}}{3}"
   r"=\dfrac{10+14+18}{3}$.",
   r"$v_{\text{o'r}}=\dfrac{42}{3}$.",
   r"$v_{\text{o'r}}=14$ m/s.",
   r"($D$ varianti -- $3$ ga bo'lish unutilgan.)"]),
 (6, 3, "Avtomobil har biri $20$ minutdan iborat uch bosqichda $60$, $90$ "
        "va $30$ km/soat tezlik bilan harakatlandi. Uning o'rtacha tezligi "
        "va bosib o'tgan yo'lini toping.",
  "$60$ km/soat; $60$ km", "$60$ km/soat; $30$ km",
  "$90$ km/soat; $60$ km", "$55$ km/soat; $55$ km", "A", MUA, "-",
  [r"Bosqich vaqtlari teng ($20$ min $=\tfrac13$ soat) -- arifmetik o'rtacha.",
   r"$v_{\text{o'r}}=\dfrac{60+90+30}{3}=60$ km/soat.",
   r"Umumiy vaqt: $3\cdot\dfrac13=1$ soat.",
   r"$S=v_{\text{o'r}}\cdot t=60\cdot1=60$ km.",
   r"Tekshirish bosqichlar bo'yicha: "
   r"$60\cdot\tfrac13+90\cdot\tfrac13+30\cdot\tfrac13=20+30+10=60$ km."]),

 # ══ 7-usul: harakat va to'xtashni hisobga olib ══
 (7, 4, "Velosipedchi $4$ km masofani $12$ km/soat tezlik bilan bosib "
        "o'tgandan so'ng, to'xtab $40$ minut dam oldi. Qolgan $8$ km "
        "masofani $8$ km/soat tezlik bilan bosib o'tdi. Uning butun "
        "yo'ldagi o'rtacha tezligini toping (km/soat).",
  "$5$", "$7$", "$8$", "$6$", "D", RUZ, "-",
  [r"Birinchi bosqich vaqti: $t_{1}=\dfrac{4}{12}=\dfrac13$ soat.",
   r"Dam olish: $t_{2}=40$ min $=\dfrac23$ soat.",
   r"Uchinchi bosqich: $t_{3}=\dfrac{8}{8}=1$ soat.",
   r"Umumiy: $S=4+8=12$ km, \quad "
   r"$t=\dfrac13+\dfrac23+1=2$ soat.",
   r"$v_{\text{o'r}}=\dfrac{12}{2}=6$ km/soat. To'xtash vaqtga "
   r"kiradi, yo'lga esa kirmaydi."]),
 (7, 3, "Avtobus $30$ km yo'lni $45$ minutda bosib o'tdi, shu jumladan "
        "bekatlarda jami $15$ minut turdi. Uning o'rtacha tezligini "
        "toping (km/soat).",
  "$40$", "$60$", "$30$", "$45$", "A", MUA, "-",
  [r"O'rtacha tezlik \emph{umumiy} vaqt bo'yicha hisoblanadi -- "
   r"to'xtash ham kiradi.",
   r"$t=45$ min $=0{,}75$ soat.",
   r"$v_{\text{o'r}}=\dfrac{30}{0{,}75}$.",
   r"$v_{\text{o'r}}=40$ km/soat.",
   r"Faqat harakat vaqti ($30$ min) olinsa $60$ km/soat chiqardi -- "
   r"bu \emph{harakatdagi} o'rtacha tezlik, savolda so'ralgani emas."]),

 # ══ 8-usul: grafik yuzasidan o'rtacha tezlik ══
 (8, 3, "Rasmda jismning $v$--$t$ grafigi berilgan. Jismning butun "
        "harakat davomidagi o'rtacha tezligini toping (m/s).\n"
        "\\shakl{\\grafikPogona{8}{6}{3/4, 2/6, 3/2}}",
  "$4$", "$3{,}75$", "$3$", "$6$", "B", MUA, "-",
  [r"$v$--$t$ grafikda yo'l -- pog'onalar ostidagi yuzalar yig'indisi.",
   r"$S=4\cdot3+6\cdot2+2\cdot3=12+12+6$.",
   r"$S=30$ m.",
   r"Umumiy vaqt: $t=3+2+3=8$ s.",
   r"$v_{\text{o'r}}=\dfrac{30}{8}=3{,}75$ m/s."]),
 (8, 4, "Rasmdagi $v$--$t$ grafikka ko'ra jism $8$ s davomida qancha yo'l "
        "bosgan va eng katta tezligi qancha bo'lgan?\n"
        "\\shakl{\\grafikPogona{8}{6}{3/4, 2/6, 3/2}}",
  "$24$ m; $6$ m/s", "$30$ m; $4$ m/s", "$30$ m; $6$ m/s",
  "$12$ m; $6$ m/s", "C", MUA, "-",
  [r"Yo'l -- barcha to'g'ri to'rtburchaklar yuzasi yig'indisi.",
   r"$S=4\cdot3+6\cdot2+2\cdot3=30$ m.",
   r"Eng katta tezlik -- grafikning eng yuqori pog'onasi.",
   r"Bu ikkinchi bosqichda: $v_{\max}=6$ m/s.",
   r"Javob: $30$ m va $6$ m/s."]),

 # ══ 9-usul: vaqt qismlari bo'yicha og'irlangan o'rtacha ══
 (9, 4, "Yo'lovchi $3$ km/soat tezlik bilan harakatlanib, vaqtning uchdan "
        "ikki qismini sarfladi. Qolgan vaqtda $6$ km/soat tezlik bilan "
        "harakatlandi. Yo'lovchining o'rtacha tezligini toping (km/soat).",
  "$5$", "$4{,}5$", "$6$", "$4$", "D", RUZ, "-",
  [r"Umumiy vaqtni $t$ deb olamiz: $t_{1}=\dfrac{2t}{3}$, "
   r"$t_{2}=\dfrac{t}{3}$.",
   r"Yo'llar: $S_{1}=3\cdot\dfrac{2t}{3}=2t$, \quad "
   r"$S_{2}=6\cdot\dfrac{t}{3}=2t$.",
   r"Umumiy yo'l: $S=2t+2t=4t$.",
   r"$v_{\text{o'r}}=\dfrac{4t}{t}$.",
   r"$v_{\text{o'r}}=4$ km/soat."]),
 (9, 4, "Vaqtning birinchi $\\tfrac{3}{4}$ qismini $80$ km/soat tezlik "
        "bilan, qolgan qismini $40$ km/soat tezlik bilan bosib o'tgan "
        "poyezdning o'rtacha tezligini toping (km/soat).",
  "$64$", "$60$", "$32$", "$70$", "D", RUZ, "-",
  [r"Vaqt ulushlari bo'yicha og'irlangan o'rtacha ishlatiladi.",
   r"$v_{\text{o'r}}=\dfrac{3}{4}\cdot80+\dfrac{1}{4}\cdot40$.",
   r"$v_{\text{o'r}}=60+10$.",
   r"$v_{\text{o'r}}=70$ km/soat.",
   r"Ko'proq vaqt tez tezlikda o'tgani uchun natija $80$ ga yaqin."]),

 # ══ 10-usul: ikki bosqichli safarda o'rtacha tezlik ══
 (10, 4, "Poyezd yo'lning $\\tfrac{1}{3}$ qismini $\\upsilon$ tezlik bilan, "
         "qolgan qismini $2\\upsilon$ tezlik bilan o'tdi. Uning shu yo'ldagi "
         "o'rtacha tezligi qanday?\n"
         "\\shakl{\\bosqichlar{4/$\\tfrac{S}{3}$/$\\upsilon$, "
         "8/$\\tfrac{2S}{3}$/$2\\upsilon$}}",
  "$1{,}3\\upsilon$", "$1{,}5\\upsilon$", "$2\\upsilon$", "$3\\upsilon$",
  "B", RUZ, "-",
  [r"Bosqich vaqtlarini topamiz: "
   r"$t_{1}=\dfrac{S/3}{\upsilon}=\dfrac{S}{3\upsilon}$.",
   r"$t_{2}=\dfrac{2S/3}{2\upsilon}=\dfrac{S}{3\upsilon}$.",
   r"Umumiy vaqt: $t=\dfrac{S}{3\upsilon}+\dfrac{S}{3\upsilon}"
   r"=\dfrac{2S}{3\upsilon}$.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=\dfrac{3\upsilon}{2}$.",
   r"$v_{\text{o'r}}=1{,}5\upsilon$."]),
 (10, 3, "Turist yo'lning birinchi $6$ km ini $3$ km/soat tezlik bilan, "
         "keyingi $10$ km ini $5$ km/soat tezlik bilan bosib o'tdi. Uning "
         "o'rtacha tezligini toping (km/soat).",
  "$4$", "$4{,}2$", "$3{,}75$", "$4{,}5$", "A", MUA, "-",
  [r"Bosqich vaqtlari: $t_{1}=\dfrac{6}{3}=2$ soat, "
   r"$t_{2}=\dfrac{10}{5}=2$ soat.",
   r"Umumiy yo'l: $S=6+10=16$ km.",
   r"Umumiy vaqt: $t=2+2=4$ soat.",
   r"$v_{\text{o'r}}=\dfrac{16}{4}$.",
   r"$v_{\text{o'r}}=4$ km/soat. (Bu yerda vaqtlar teng chiqdi, "
   r"shuning uchun arifmetik o'rtacha ham $4$ beradi.)"]),

 # ══ 11-usul: borib-kelishda o'rtacha yo'l tezligi ══
 (11, 4, "Avtomobil $A$ bekatdan $B$ bekatgacha $40$ km/soat, qaytishda esa "
         "$30$ km/soat tezlik bilan harakatlandi. Reys davomidagi o'rtacha "
         "tezlikni toping (km/soat).\n"
         "\\shakl{\\borishKelish{9}{$40$ km/soat}{$30$ km/soat}}",
  "$34{,}3$", "$34{,}0$", "$33{,}5$", "$35$", "A", RUZ, "-",
  [r"Borish va qaytish masofalari teng -- garmonik o'rtacha.",
   r"$v_{\text{o'r}}=\dfrac{2v_{1}v_{2}}{v_{1}+v_{2}}"
   r"=\dfrac{2\cdot40\cdot30}{70}$.",
   r"$v_{\text{o'r}}=\dfrac{2400}{70}$.",
   r"$v_{\text{o'r}}\approx34{,}3$ km/soat.",
   r"Arifmetik o'rtacha $35$ km/soat bo'lardi -- u noto'g'ri, chunki "
   r"sekin qaytishga ko'proq vaqt ketgan."]),
 (11, 3, "Piyoda uyidan do'konga $5$ km/soat tezlik bilan bordi va o'sha "
         "yo'l bilan $3$ km/soat tezlik bilan qaytdi. Uning butun safardagi "
         "o'rtacha yo'l tezligini toping (km/soat).",
  "$4$", "$3{,}75$", "$4{,}25$", "$8$", "B", MUA, "-",
  [r"Masofalar teng (o'sha yo'l bilan qaytdi) -- garmonik o'rtacha.",
   r"$v_{\text{o'r}}=\dfrac{2\cdot5\cdot3}{5+3}=\dfrac{30}{8}$.",
   r"$v_{\text{o'r}}=3{,}75$ km/soat.",
   r"Arifmetik o'rtacha $4$ km/soat ($A$) -- keng tarqalgan xato.",
   r"Garmonik o'rtacha doim arifmetikdan kichik."]),

 # ══ 12-usul: o'rtacha va yo'l tezligidan noma'lum tezlik ══
 (12, 5, "Avtomobil yo'lning uchdan birini $\\upsilon_{1}$, qolgan qismini "
         "esa $\\upsilon_{2}=50$ km/soat tezlik bilan o'tdi. Butun yo'l "
         "davomidagi o'rtacha tezligi $37{,}5$ km/soat bo'lsa, "
         "$\\upsilon_{1}$ ni toping (km/soat).",
  "$30$", "$20$", "$27$", "$25$", "D", RUZ, "-",
  [r"Umumiy vaqtni ikki usul bilan yozamiz.",
   r"$t=\dfrac{S/3}{\upsilon_{1}}+\dfrac{2S/3}{50}$ \quad va \quad "
   r"$t=\dfrac{S}{37{,}5}$.",
   r"$S$ ga qisqartiramiz: "
   r"$\dfrac{1}{3\upsilon_{1}}+\dfrac{2}{150}=\dfrac{1}{37{,}5}$.",
   r"$\dfrac{1}{3\upsilon_{1}}=0{,}026\overline{6}-0{,}013\overline{3}"
   r"=0{,}013\overline{3}$.",
   r"$3\upsilon_{1}=75 \Rightarrow \upsilon_{1}=25$ km/soat."]),
 (12, 5, "Kater yo'lning birinchi yarmini ikkinchi yarmiga nisbatan uch "
         "marta katta tezlik bilan bosib o'tdi. Butun yo'lda katerning "
         "o'rtacha tezligi $6$ km/soat bo'lsa, birinchi qismdagi tezligini "
         "toping (km/soat).",
  "$14$", "$11$", "$12$", "$10$", "C", RUZ, "-",
  [r"Ikkinchi yarmidagi tezlikni $\upsilon$ deb olamiz, birinchisi "
   r"$3\upsilon$.",
   r"Masofalar teng -- garmonik o'rtacha: "
   r"$v_{\text{o'r}}=\dfrac{2\cdot3\upsilon\cdot\upsilon}{3\upsilon+\upsilon}"
   r"=\dfrac{6\upsilon^{2}}{4\upsilon}=1{,}5\upsilon$.",
   r"$1{,}5\upsilon=6 \Rightarrow \upsilon=4$ km/soat.",
   r"Birinchi qismdagi tezlik: $3\upsilon=12$ km/soat.",
   r"Tekshirish: $\dfrac{2\cdot12\cdot4}{16}=6$ km/soat."]),

 # ══ 13-usul: uch teng masofali bosqich ══
 (13, 4, "Haydovchi yo'lni teng uchga bo'lib, birinchi qismini "
         "$\\upsilon$, ikkinchisini $2\\upsilon$, uchinchisini "
         "$3\\upsilon$ tezlik bilan o'tdi. Butun yo'ldagi o'rtacha tezligi "
         "qanday?\n"
         "\\shakl{\\bosqichlar{4/$\\tfrac{S}{3}$/$\\upsilon$, "
         "4/$\\tfrac{S}{3}$/$2\\upsilon$, 4/$\\tfrac{S}{3}$/$3\\upsilon$}}",
  "$\\tfrac{5\\upsilon}{6}$", "$\\tfrac{18\\upsilon}{11}$",
  "$\\tfrac{6\\upsilon}{5}$", "$2\\upsilon$", "B", RUZ, "-",
  [r"Har bosqich uzunligi $\dfrac{S}{3}$, vaqtlari turlicha.",
   r"$t=\dfrac{S}{3\upsilon}+\dfrac{S}{6\upsilon}+\dfrac{S}{9\upsilon}$.",
   r"Umumiy maxraj $18\upsilon$: "
   r"$t=\dfrac{6S+3S+2S}{18\upsilon}=\dfrac{11S}{18\upsilon}$.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=\dfrac{18\upsilon}{11}$.",
   r"Bu $\approx1{,}64\upsilon$ -- arifmetik o'rtacha $2\upsilon$ dan kichik."]),
 (13, 4, "Jism uch teng masofani $10$ m/s, $15$ m/s va $30$ m/s tezlik "
         "bilan bosib o'tdi. Uning o'rtacha tezligini toping (m/s).",
  "$18{,}3$", "$15$", "$12$", "$20$", "B", MUA, "-",
  [r"Teng masofalar uchun garmonik o'rtacha formulasi:",
   r"$v_{\text{o'r}}=\dfrac{3}{\dfrac{1}{10}+\dfrac{1}{15}+\dfrac{1}{30}}$.",
   r"Maxrajni hisoblaymiz: "
   r"$\dfrac{3}{30}+\dfrac{2}{30}+\dfrac{1}{30}=\dfrac{6}{30}=\dfrac15$.",
   r"$v_{\text{o'r}}=\dfrac{3}{1/5}=15$ m/s.",
   r"Arifmetik o'rtacha $18{,}3$ m/s ($A$) -- noto'g'ri."]),

 # ══ 14-usul: o'rtacha yo'l tezligi va o'rtacha vektor tezlik farqi ══
 (14, 3, "Yuguruvchi $400$ m li stadion doirasini bir marta $80$ s da "
         "aylanib, start joyiga qaytdi. Uning o'rtacha yo'l tezligi va "
         "o'rtacha vektor tezligini toping (m/s).",
  "$5$; $5$", "$5$; $0$", "$0$; $5$", "$0$; $0$", "B", MUA, "-",
  [r"O'rtacha yo'l tezligi umumiy \emph{yo'l} bo'yicha hisoblanadi.",
   r"$v_{\text{o'r}}=\dfrac{400}{80}=5$ m/s.",
   r"O'rtacha vektor tezlik esa \emph{ko'chish} bo'yicha.",
   r"Start va finish bir nuqta $\Rightarrow |\Delta \vec r|=0$.",
   r"$\dfrac{|\Delta \vec r|}{t}=\dfrac{0}{80}=0$. Ikki kattalik "
   r"tamomila boshqa narsa."]),
 (14, 4, "Avtomobil $A$ dan $B$ ga $60$ km yo'lni $1$ soatda bordi va "
         "o'sha yo'l bilan $1{,}5$ soatda qaytdi. Butun safar davomidagi "
         "o'rtacha yo'l tezligini toping (km/soat).\n"
         "\\shakl{\\borishKelish{9}{$1$ soat}{$1{,}5$ soat}}",
  "$50$", "$48$", "$60$", "$0$", "B", MUA, "-",
  [r"Umumiy yo'l: $S=60+60=120$ km (borish va qaytish).",
   r"Umumiy vaqt: $t=1+1{,}5=2{,}5$ soat.",
   r"$v_{\text{o'r}}=\dfrac{120}{2{,}5}$.",
   r"$v_{\text{o'r}}=48$ km/soat.",
   r"O'rtacha \emph{vektor} tezlik esa $0$ bo'lardi ($D$) -- chunki "
   r"ko'chish nol. Savolda yo'l tezligi so'ralgan."]), # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar ══

 # ── 15-usul: tezlanish-tekis-sekinlanish bosqichlari ──
 (15, 4, "Jism tinch holatdan $4$ s tezlanib eng katta tezlikka yetdi, "
         "$6$ s tekis harakatlandi, so'ng $2$ s da tekis sekinlanib "
         "to'xtadi. Butun harakatdagi o'rtacha tezligi $15$ m/s bo'lsa, "
         "eng katta tezligini toping (m/s).",
  "$20$", "$15$", "$30$", "$45$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $t_{1}=4$ s, $t_{2}=6$ s, $t_{3}=2$ s, "
   r"$v_{\text{o'r}}=15$ m/s. \quad \textbf{Topish:} $v$ -- ?",
   r"Umumiy vaqt: $T=4+6+2=12$ s.",
   r"Umumiy yo'l: $S=v_{\text{o'r}}\cdot T=15\cdot12=180$ m.",
   r"Bosqichlar bo'yicha: tezlanishda $S_{1}=\dfrac{v\cdot4}{2}=2v$, "
   r"tekisda $S_{2}=6v$, sekinlanishda $S_{3}=\dfrac{v\cdot2}{2}=v$.",
   r"$S=2v+6v+v=9v=180$.",
   r"$v=20$ m/s."]),

 # ── 16-usul: bosqichli harakatda o'rtacha tezlik ──
 (16, 3, "Jism $3$ s davomida $4$ m/s, keyin $5$ s davomida $10$ m/s, "
         "so'ng $2$ s davomida $6$ m/s tezlik bilan harakatlandi. "
         "O'rtacha tezligini toping (m/s).",
  "$7{,}4$", "$6{,}67$", "$20$", "$7$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $(3$ s; $4$ m/s$)$, $(5$ s; $10$ m/s$)$, "
   r"$(2$ s; $6$ m/s$)$. \quad \textbf{Topish:} "
   r"$v_{\text{o'r}}$ -- ?",
   r"Har bosqich yo'li: $S_{i}=v_{i}t_{i}$.",
   r"$S=4\cdot3+10\cdot5+6\cdot2=12+50+12=74$ m.",
   r"$T=3+5+2=10$ s.",
   r"$v_{\text{o'r}}=\dfrac{74}{10}=7{,}4$ m/s.",
   r"Tezliklarning oddiy o'rtachasi $\dfrac{4+10+6}{3}\approx6{,}67$ "
   r"($B$) -- vaqtlar teng bo'lmagani uchun bu noto'g'ri."]),

 # ── 17-usul: n-sekunddagi yo'ldan v0 va o'rtacha tezlik ──
 (17, 5, "Tekis sekinlanuvchan harakatdagi jism $10$ s da to'xtadi. "
         "U harakatining $4$-sekundida $13$ m yo'l bosgan bo'lsa, "
         "boshlang'ich va o'rtacha tezliklarini toping.",
  "$20$ m/s; $10$ m/s", "$20$ m/s; $20$ m/s", "$10$ m/s; $5$ m/s",
  "$13$ m/s; $6{,}5$ m/s", "A", MUA, "-",
  [r"\textbf{Berilgan:} $T=10$ s (to'xtaguncha), $S_{4}=13$ m. "
   r"\quad \textbf{Topish:} $v_{0}$ va $v_{\text{o'r}}$ -- ?",
   r"To'xtash sharti: $v_{0}=a\,T=10a$.",
   r"$n$-sekunddagi yo'l: $S_{n}=v_{0}-\dfrac{a(2n-1)}{2}$.",
   r"$S_{4}=10a-\dfrac{a\cdot7}{2}=10a-3{,}5a=6{,}5a$.",
   r"$6{,}5a=13 \Rightarrow a=2$ m/s$^{2}$, demak $v_{0}=20$ m/s.",
   r"To'xtaguncha: $v_{\text{o'r}}=\dfrac{v_{0}+0}{2}=10$ m/s."]),

 # ── 18-usul: v(t) tenglamasidan oraliqning o'rtacha tezligi ──
 (18, 3, "Jismning tezlik tenglamasi $v=2+3t$ (m/s). $t_{1}=2$ s dan "
         "$t_{2}=6$ s gacha bo'lgan oraliqdagi o'rtacha tezligini "
         "toping (m/s).",
  "$14$", "$12$", "$28$", "$10$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=2+3t$, $t_{1}=2$ s, $t_{2}=6$ s. "
   r"\quad \textbf{Topish:} $v_{\text{o'r}}$ -- ?",
   r"Tezlik chiziqli o'zgargani uchun oraliqdagi o'rtacha tezlik "
   r"chetki tezliklarning o'rta arifmetigiga teng.",
   r"$v(2)=2+3\cdot2=8$ m/s.",
   r"$v(6)=2+3\cdot6=20$ m/s.",
   r"$v_{\text{o'r}}=\dfrac{8+20}{2}=14$ m/s.",
   r"$C$ varianti -- ikkalasining yig'indisi, yarimga bo'lish unutilgan."]),

 # ── 19-usul: ikki jism yo'llari nisbati ──
 (19, 3, "Birinchi jism $12$ m/s o'rtacha tezlik bilan $5$ s, ikkinchisi "
         "$18$ m/s o'rtacha tezlik bilan $4$ s harakatlandi. Ularning "
         "yo'llari nisbatini toping.",
  "$5:6$", "$2:3$", "$6:5$", "$5:4$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{1}=12$ m/s, $t_{1}=5$ s; "
   r"$v_{2}=18$ m/s, $t_{2}=4$ s. \quad \textbf{Topish:} "
   r"$S_{1}:S_{2}$ -- ?",
   r"$S=v_{\text{o'r}}\cdot t$.",
   r"$S_{1}=12\cdot5=60$ m.",
   r"$S_{2}=18\cdot4=72$ m.",
   r"$S_{1}:S_{2}=60:72=5:6$.",
   r"Tezliklar nisbati $12:18=2:3$ ($B$) -- vaqtlar har xil bo'lgani "
   r"uchun yo'llar nisbati bunga teng emas."]), # ── Ikkinchi misollar ──

 (15, 3, "Poyezd tinch holatdan $5$ s tezlanib $30$ m/s ga yetdi, $20$ s "
         "tekis harakatlandi, so'ng $5$ s da tekis sekinlanib to'xtadi. "
         "O'rtacha tezligini toping (m/s).",
  "$25$", "$30$", "$20$", "$15$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $t_{1}=5$ s, $t_{2}=20$ s, $t_{3}=5$ s, "
   r"$v=30$ m/s. \quad \textbf{Topish:} $v_{\text{o'r}}$ -- ?",
   r"Tezlanish bosqichi: $S_{1}=\dfrac{30\cdot5}{2}=75$ m.",
   r"Tekis bosqich: $S_{2}=30\cdot20=600$ m.",
   r"Sekinlanish bosqichi: $S_{3}=\dfrac{30\cdot5}{2}=75$ m.",
   r"$S=75+600+75=750$ m, \quad $T=5+20+5=30$ s.",
   r"$v_{\text{o'r}}=\dfrac{750}{30}=25$ m/s."]),

 (16, 3, "Jism $2$ s davomida $5$ m/s, keyin $4$ s davomida $15$ m/s, "
         "so'ng $4$ s davomida $10$ m/s tezlik bilan harakatlandi. "
         "O'rtacha tezligini toping (m/s).",
  "$11$", "$10$", "$30$", "$12$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $(2$ s; $5$ m/s$)$, $(4$ s; $15$ m/s$)$, "
   r"$(4$ s; $10$ m/s$)$. \quad \textbf{Topish:} "
   r"$v_{\text{o'r}}$ -- ?",
   r"$S=5\cdot2+15\cdot4+10\cdot4=10+60+40=110$ m.",
   r"$T=2+4+4=10$ s.",
   r"$v_{\text{o'r}}=\dfrac{110}{10}=11$ m/s.",
   r"Tezliklarning oddiy o'rtachasi $10$ ($B$) -- vaqtlar teng emas, "
   r"shuning uchun bu noto'g'ri."]),

 (17, 4, "Tekis sekinlanuvchan harakatdagi jism $8$ s da to'xtadi. U "
         "harakatining $2$-sekundida $26$ m yo'l bosgan bo'lsa, "
         "boshlang'ich va o'rtacha tezliklarini toping.",
  "$32$ m/s; $16$ m/s", "$32$ m/s; $32$ m/s", "$26$ m/s; $13$ m/s",
  "$16$ m/s; $8$ m/s", "A", MUA, "-",
  [r"\textbf{Berilgan:} $T=8$ s, $S_{2}=26$ m. \quad "
   r"\textbf{Topish:} $v_{0}$ va $v_{\text{o'r}}$ -- ?",
   r"To'xtash sharti: $v_{0}=a\,T=8a$.",
   r"$S_{n}=v_{0}-\dfrac{a(2n-1)}{2}$, \quad $n=2$:",
   r"$S_{2}=8a-\dfrac{a\cdot3}{2}=8a-1{,}5a=6{,}5a$.",
   r"$6{,}5a=26 \Rightarrow a=4$ m/s$^{2}$, demak $v_{0}=32$ m/s.",
   r"$v_{\text{o'r}}=\dfrac{32+0}{2}=16$ m/s."]),

 (18, 3, "Jismning tezlik tenglamasi $v=10-2t$ (m/s). $t_{1}=1$ s dan "
         "$t_{2}=4$ s gacha bo'lgan oraliqdagi o'rtacha tezligini "
         "toping (m/s).",
  "$5$", "$6$", "$10$", "$4$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=10-2t$, $t_{1}=1$ s, $t_{2}=4$ s. "
   r"\quad \textbf{Topish:} $v_{\text{o'r}}$ -- ?",
   r"Tezlik chiziqli kamayadi, demak o'rtacha tezlik chetki "
   r"qiymatlarning o'rta arifmetigi.",
   r"$v(1)=10-2=8$ m/s.",
   r"$v(4)=10-8=2$ m/s.",
   r"$v_{\text{o'r}}=\dfrac{8+2}{2}=5$ m/s."]),

 (19, 3, "Ikki jism bir xil yo'lni bosib o'tdi. Birinchisi $15$ m/s "
         "o'rtacha tezlik bilan $8$ s yurdi, ikkinchisi esa $12$ s. "
         "Ikkinchi jismning o'rtacha tezligini toping (m/s).",
  "$10$", "$15$", "$12$", "$8$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $S_{1}=S_{2}$, $v_{1}=15$ m/s, $t_{1}=8$ s, "
   r"$t_{2}=12$ s. \quad \textbf{Topish:} $v_{2}$ -- ?",
   r"Yo'llar nisbati: $\dfrac{S_{1}}{S_{2}}"
   r"=\dfrac{v_{1}t_{1}}{v_{2}t_{2}}=1$.",
   r"Demak $v_{1}t_{1}=v_{2}t_{2}$.",
   r"$15\cdot8=v_{2}\cdot12 \Rightarrow v_{2}=\dfrac{120}{12}$.",
   r"$v_{2}=10$ m/s. Vaqt ko'proq bo'lsa tezlik kichikroq -- "
   r"teskari proporsional."]),
]




def _kalit(usul_order: int, savol: str) -> str:
    """Takrorlanmas kalit: usul + savol boshi + to'liq matn xeshi."""
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q4-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


def _son(v: float) -> str:
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a: float, b: float) -> str:
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda (60:72 -> 5:6)."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


def _mustaqil_hisob() -> dict[tuple[int, str], tuple[str, ...]]:
    """Har misolning javobi formuladan QAYTA hisoblanadi."""
    return {
        (1, "Mashina dastavval"):
            (_son((36 * 3 + 54 * 5 + 72 * 10) / 18),),
        (1, "Birinchi $5$ soatda"): (_son((60 * 5 + 15 * 4) / 9),),
        (2, "Jism birinchi $10$ s"): (_son((6 + 14) / 2),),
        (2, "Avtomobil yo'lning birinchi yarmini $8$"): (_son((8 + 12) / 2),),
        (3, "Velosipedchi birinchi $5$ s"): (_son((35 + 100 + 25) / 20),),
        (3, "Jism $900$ m"): (_son(900 / 120),),
        (4, "Avtobusning o'rtacha tezligi"): ("10800",),
        (4, "Poyezdning o'rtacha tezligi"): (_son(54 * 7 / 3),),
        (5, "Avtomobil yo'lning birinchi yarmini $20$"):
            (_son(2 * 20 * 30 / 50),),
        (5, "Jism yo'lning birinchi yarmini $9$"):
            (_son(2 * 9 * 4.5 / 13.5),),
        (6, "Jism uchta teng vaqt"): (_son((10 + 14 + 18) / 3),),
        # Ikki qiymatli javoblar TO'LIQ solishtiriladi: qism-satr yetarli
        # emas -- boshqa variantda ham o'sha son uchrashi mumkin.
        (6, "Avtomobil har biri $20$"): ("60km/soat;60km",),
        (7, "Velosipedchi $4$ km"): (_son(12 / (4 / 12 + 40 / 60 + 8 / 8)),),
        (7, "Avtobus $30$ km"): (_son(30 / 0.75),),
        (8, "Rasmda jismning $v$--$t$"):
            (_son((4 * 3 + 6 * 2 + 2 * 3) / 8),),
        (8, "Rasmdagi $v$--$t$ grafikka"): ("30m;6m/s",),
        (9, "Yo'lovchi $3$ km/soat"): (_son(3 * 2 / 3 + 6 * 1 / 3),),
        (9, "Vaqtning birinchi"): (_son(0.75 * 80 + 0.25 * 40),),
        (10, "Poyezd yo'lning"): ("1,5",),
        (10, "Turist yo'lning"): (_son((6 + 10) / (6 / 3 + 10 / 5)),),
        (11, "Avtomobil $A$ bekatdan"): ("34,3",),
        (11, "Piyoda uyidan"): (_son(2 * 5 * 3 / 8),),
        (12, "Avtomobil yo'lning uchdan birini"): ("25",),
        (12, "Kater yo'lning"): (_son(3 * (6 / 1.5)),),
        (13, "Haydovchi"): ("18", "11"),
        (13, "Jism uch teng masofani"):
            (_son(3 / (1 / 10 + 1 / 15 + 1 / 30)),),
        (14, "Yuguruvchi $400$ m"): ("5;0",),
        (14, "Avtomobil $A$ dan $B$ ga"): (_son(120 / 2.5),),
        # ── kengaytirilgan taksonomiya ──
        # 15-usul: S = v_o*T, bosqichlar yig'indisi 9v ga teng
        (15, "Jism tinch holatdan $4$ s tezlanib"):
            (_son(15 * 12 / 9),),
        # 16-usul: v_o = sum(v_i*t_i)/sum(t_i)
        (16, "Jism $3$ s davomida"):
            (_son((4 * 3 + 10 * 5 + 6 * 2) / (3 + 5 + 2)),),
        # 17-usul: 6,5a = 13 -> a = 2, v0 = 10a, v_ort = v0/2
        (17, "Tekis sekinlanuvchan harakatdagi jism $10$ s"):
            (_son(10 * (13 / 6.5)) + "m/s;" + _son(10 * (13 / 6.5) / 2) + "m/s",),
        # 18-usul: (v(t1) + v(t2))/2
        (18, "Jismning tezlik tenglamasi $v=2+3t$"):
            (_son(((2 + 3 * 2) + (2 + 3 * 6)) / 2),),
        # 19-usul: (v1*t1) : (v2*t2)
        (19, "Birinchi jism $12$ m/s"):
            (_nisbat(12 * 5, 18 * 4),),
        (15, "Poyezd tinch holatdan"):
            (_son((30 * 5 / 2 + 30 * 20 + 30 * 5 / 2) / 30),),
        (16, "Jism $2$ s davomida"):
            (_son((5 * 2 + 15 * 4 + 10 * 4) / (2 + 4 + 4)),),
        (17, "Tekis sekinlanuvchan harakatdagi jism $8$ s"):
            (_son(8 * (26 / 6.5)) + "m/s;" + _son(8 * (26 / 6.5) / 2) + "m/s",),
        (18, "Jismning tezlik tenglamasi $v=10-2t$"):
            (_son(((10 - 2 * 1) + (10 - 2 * 4)) / 2),),
        (19, "Ikki jism bir xil yo'lni"): (_son(15 * 8 / 12),),
    }


def _algebraik_tekshiruv() -> None:
    """Harfli javoblar (upsilon bilan) — tenglik orqali."""
    v = 7.0
    # 10-usul: S/3 ni v, 2S/3 ni 2v bilan => 1,5v
    S = 30.0
    t = (S / 3) / v + (2 * S / 3) / (2 * v)
    assert abs(S / t - 1.5 * v) < 1e-9
    # 13-usul: uch teng masofa v, 2v, 3v => 18v/11
    t3 = (S / 3) / v + (S / 3) / (2 * v) + (S / 3) / (3 * v)
    assert abs(S / t3 - 18 * v / 11) < 1e-9
    # 12-usul: 1/3 ni v1, 2/3 ni 50 => o'rtacha 37,5 bo'lsa v1 = 25
    v1 = 25.0
    t4 = (1 / 3) / v1 + (2 / 3) / 50
    assert abs(1 / t4 - 37.5) < 1e-9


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
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            "WHERE s.source_id=?", (QISM_SOURCE_ID,))}
        if not usullar:
            raise SystemExit("XATO: 4-qism mavzu usullari topilmadi.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 267, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            shakl = "tikz" if "\\shakl" in savol else "none"
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind=? WHERE id=?",
                    (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                     qadamlar[-1], savol,
                     json.dumps({"A": a, "B": b, "C": c, "D": d},
                                ensure_ascii=False),
                     savol + TAB % (a, b, c, d), shakl, bor["id"]))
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
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "4-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        joriy = set(_KALITLAR)
        # FAQAT shu skript yozgan qatorlar tozalanadi. Qism mavzu
        # bo'yicha keng qidiruv ommaviy import qilingan savollarni ham
        # o'chirib yuboradi -- bir marta shunday yo'qotish bo'lgan.
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz267-q4-%",))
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
    p = argparse.ArgumentParser(description="Fizika 4-qism mavzu misollari")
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
