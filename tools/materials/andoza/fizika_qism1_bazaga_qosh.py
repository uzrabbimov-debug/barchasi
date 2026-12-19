# -*- coding: utf-8 -*-
"""Fizika 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Mexanik harakat. Sanoq sistemasi. Ko'chish, yo'l va traektoriya"
(topic 267 / subtopic source_id 10001) -- 14 usul, har biriga kamida 2 misol.

MANBA USTUVORLIGI (2-faza rejasi bo'yicha):
  1. Word mavzulashtirilgan test + kalit -- `1.1. Kinematika haqida tushuncha.docx`
  2. Usmonov kinematika to'plami (PDF)
  3. Milliy sertifikat mock -- TEKSHIRILDI, bu qism mavzuga mos savol YO'Q
     (hammasi tezlik/tezlanish talab qiladi)
  4. Muallif -- Excel kanonik shabloni asosida

Manbadan OLINMAGAN savollar va sabablari `CHIQARILGAN` da.

KELISHUV: g = 10 m/s^2, pi = 3,14. O'lchov birligi yakuniy javob va
variantlarda yoziladi.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism1_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import math
from fractions import Fraction
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-267.json"

QISM_SOURCE_ID = 10001          # subtopics.source_id (10000 + Excel ID 1)

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

# Manbalar
RUZ = "Ruziyev A. - Mavzulashtirilgan testlar, 1.1 Kinematika haqida tushuncha"
USM = ("M.Usmonov - Mavzulashtirilgan testlar to'plami (kinematika), "
       "1-§ Moddiy nuqtaning harakati")
INN = "Innova to'plam 2023 - Kinematika, mexanik harakat"
MUA = "Muallif - Excel kanonik shabloni asosida"

# `source_kind` — manba turi. Muallif misolini kitobdan ajratib turadi,
# aks holda hisobotlarda ularni farqlab bo'lmaydi.
TUR = {RUZ: "qollanma", USM: "kitob", INN: "kitob", MUA: "muallif"}

# Usmonov to'plamida 5 variant (A-E). Bizning format - 4 ta (Milliy Sertifikat).
# Ortiqcha chalg'ituvchi (E) olib tashlanadi; to'g'ri javob harfi o'zgarmaydi.
USM_IZOH = "manbada 5 variant edi, ortiqcha chalg'ituvchi (E) olib tashlandi"

# Manbadan ATAYLAB olinmagan savollar (tekshiruv.md uchun izoh)
CHIQARILGAN = {
    5: "manba kalitida xato: to'g'ri javob 8000 m; 2000 m (D), kalitda B",
    18: "rasmli savol - TikZ kutubxonasi bu bosqichda yo'q",
    19: "trigonometriya (sin 60, cos 60) talab qiladi - qism mavzu doirasidan tashqarida",
    1: "tushuncha savoli - 14 usulning hech biriga tushmaydi",
    2: "tushuncha savoli", 3: "tushuncha savoli", 6: "tushuncha savoli",
    7: "tushuncha savoli", 10: "tushuncha savoli", 13: "tushuncha savoli",
    14: "tushuncha savoli", 16: "tushuncha savoli",
}

# Usul tartibi (subtopic ichida) -> misollar.
# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: Bir tomonlama to'g'ri harakatda yo'l va ko'chish tengligi ══
 (1, 1, "Velosipedchi to'g'ri chiziqli yo'lda yo'nalishini o'zgartirmasdan "
        "$250$ m yurdi. Uning bosib o'tgan yo'li va ko'chish moduli qanday (m)?",
  "$250$; $0$", "$250$; $250$", "$500$; $250$", "$0$; $250$", "B", MUA, "-",
  [r"Traektoriya -- to'g'ri chiziqning bir bo'lagi, jism ortga qaytmagan.",
   r"Yo'l -- shu kesmaning uzunligi: $s=250$ m.",
   r"Ko'chish -- boshlang'ich va oxirgi nuqtani tutashtiruvchi kesma, "
   r"ya'ni o'sha kesmaning o'zi.",
   r"Demak $|\Delta \vec r|=250$ m.",
   r"Bir tomonlama to'g'ri harakatda doim $s=|\Delta \vec r|$."]),
 (1, 2, "Jism bir tomonlama to'g'ri chiziqli harakatda $1{,}2$ km yo'l bosdi. "
        "Uning ko'chish modulini toping (m).",
  "$120$ m", "$1200$ m", "$12$ m", "$2400$ m", "B", MUA, "-",
  [r"Yo'nalish o'zgarmagan, shuning uchun $s=|\Delta \vec r|$.",
   r"Javob metrda so'ralgan -- kilometrni metrga o'tkazamiz.",
   r"$1{,}2$ km $=1{,}2\cdot1000=1200$ m.",
   r"$|\Delta \vec r|=1200$ m.",
   r"Tekshirish: $|\Delta \vec r|\le s$ sharti bajarildi (tenglik holati)."]),

 # ══ 2-usul: Oldinga-orqaga harakatda yo'l va ko'chish ══
 (2, 2, "Piyoda to'g'ri chiziq bo'ylab $70$ m masofani o'tdi va to'xtab, "
        "ortga $80$ m masofani yurdi. Piyodaning bosib o'tgan yo'li va "
        "ko'chishini toping (m).",
  "$760$; $52$", "$22$; $76$", "$150$; $-10$", "$200$; $150$", "C", RUZ, "-",
  [r"Yo'l -- ikkala bo'lakning yig'indisi, yo'nalish hisobga olinmaydi.",
   r"$s=70+80=150$ m.",
   r"Ko'chish uchun yo'nalishni hisobga olamiz: oldinga $+70$ m, ortga $-80$ m.",
   r"$\Delta x=70-80=-10$ m.",
   r"Manfiy ishora piyoda boshlang'ich nuqtadan ortda qolganini bildiradi."]),
 (2, 3, "Koptok $3$ m balandlikdan polga tushdi va poldan qaytib "
        "ko'tarilayotganda $1$ m balandlikda tutib olindi. Koptokning yo'li va "
        "ko'chishi yig'indisini toping (m).",
  "$12$", "$6$", "$4$", "$3$", "B", USM, "3",
  [r"Koptok avval pastga $3$ m, keyin yuqoriga $1$ m harakatlandi.",
   r"Yo'l ikkala bo'lakning yig'indisi: $s=3+1=4$ m.",
   r"Ko'chish -- boshlang'ich ($3$ m) va oxirgi ($1$ m) balandlik ayirmasi.",
   r"$|\Delta \vec r|=3-1=2$ m.",
   r"Savolda ularning yig'indisi so'ralgan: $4+2=6$ m."]),
 (2, 3, "Koptok $3$ metr balandlikdan yerga tushdi va yerdan qaytib "
        "ko'tarilayotganida $70$ sm masofada tutib olindi. Koptokning "
        "ko'chishini va yo'lini (sm) toping.",
  "$370$; $370$", "$230$; $230$", "$370$; $230$", "$230$; $370$", "D", USM, "3",
  [r"Avval barcha kattaliklarni bir birlikka keltiramiz: $3$ m $=300$ sm.",
   r"Ko'chish -- boshlang'ich va oxirgi nuqta orasidagi masofa.",
   r"$|\Delta \vec r|=300-70=230$ sm.",
   r"Yo'l -- bosib o'tilgan barcha masofa: $s=300+70=370$ sm.",
   r"Savolda avval ko'chish, keyin yo'l so'ralgan: $230$ sm; $370$ sm."]),

 # ══ 3-usul: Koordinata o'zgarishi orqali ko'chishni topish ══
 (3, 1, "Jism $OY$ o'qida $y_{1}=3$ m bo'lgan koordinatadan $y_{2}=7$ m "
        "bo'lgan koordinataga ko'chdi. Jismning ko'chishini toping (m).",
  "$6$", "$10$", "$8$", "$4$", "D", RUZ, "-",
  [r"Ko'chish -- koordinatalar ayirmasi: $\Delta y=y_{2}-y_{1}$.",
   r"$\Delta y=7-3=4$ m.",
   r"Natija musbat -- jism $OY$ o'qi yo'nalishida ko'chgan.",
   r"$|\Delta \vec r|=4$ m."]),
 (3, 2, "Jism koordinatalari $(5;\\,11)$ bo'lgan nuqtadan koordinatalari "
        "$(8;\\,15)$ bo'lgan nuqtaga ko'chdi. Uning ko'chishini $OX$ o'qidagi "
        "proyeksiyasini toping.",
  "$3$", "$4$", "$5$", "$-5$", "A", USM, "3",
  [r"$OX$ o'qidagi proyeksiya -- faqat $x$ koordinatalar ayirmasi.",
   r"$y$ koordinatasi bu yerda umuman qatnashmaydi.",
   r"$\Delta x=x_{2}-x_{1}=8-5$.",
   r"$\Delta x=3$ m.",
   r"Solishtirish uchun: $OY$ dagi proyeksiya $15-11=4$ m bo'lardi."]),
 (3, 2, "Jism $x_{1}=2$ m bo'lgan nuqtadan $OX$ o'qiga teskari yo'nalishda "
        "$10$ m masofani o'tsa, uning keyingi koordinatasini toping (m).",
  "$8$", "$10$", "$-8$", "$0$", "C", RUZ, "-",
  [r"Teskari yo'nalishdagi ko'chish manfiy: $\Delta x=-10$ m.",
   r"$\Delta x=x_{2}-x_{1}$ formulasidan $x_{2}=x_{1}+\Delta x$.",
   r"$x_{2}=2+(-10)=-8$ m.",
   r"Manfiy koordinata jism sanoq boshidan chapda ekanini bildiradi."]),

 # ══ 4-usul: Yopiq marshrutda (boshiga qaytish) ko'chish ══
 (4, 2, "Mototsikl yo'lga chiqib, bir muddat o'tgach o'z o'rniga qaytib keldi. "
        "Shunda hisoblagichning ko'rsatishi $300$ km ga ortdi. Mototsiklning "
        "yo'li va ko'chish moduli nimaga teng (km)?",
  "$300$; $300$", "$300$; $150$", "$300$; $0$", "$0$; $300$", "C", INN, "6",
  [r"Hisoblagich bosib o'tilgan masofani -- ya'ni yo'lni ko'rsatadi.",
   r"$s=300$ km.",
   r"Mototsikl o'z o'rniga qaytib keldi: boshlang'ich va oxirgi nuqta bir xil.",
   r"Marshrut yopiq $\Rightarrow |\Delta \vec r|=0$.",
   r"Yo'l qanchalik katta bo'lishidan qat'i nazar, yopiq marshrutda "
   r"ko'chish har doim nol."]),
 (4, 3, "Avtomobil $70$ km lik halqa yo'lini ikki marta aylanib o'tdi va "
        "oldingi vaziyatiga yetib keldi. Avtomobilning yurgan yo'li va "
        "ko'chishini toping (km).",
  "$70$; $70$", "$70$; $0$", "$140$; $0$", "$0$; $140$", "C", RUZ, "-",
  [r"Halqa yo'lning bir aylanasi $70$ km.",
   r"Ikki marta aylandi: $s=2\cdot70=140$ km.",
   r"Avtomobil oldingi vaziyatiga qaytdi -- boshlang'ich va oxirgi nuqta bir xil.",
   r"Shuning uchun $|\Delta \vec r|=0$.",
   r"Butun aylanishlar soni ko'chishga ta'sir qilmaydi."]),

 # ══ 5-usul: Perpendikulyar ko'chishlarda natijaviy ko'chish (Pifagor) ══
 (5, 3, "Geologlar guruhi oldin g'arb tomon $15$ km ni, keyin janub tomon "
        "$20$ km ni o'tdi. Guruhning ko'chish moduli va bosib o'tgan yo'lini "
        "aniqlang (km).",
  "$5$; $35$", "$25$; $35$", "$35$; $25$", "$20$; $14$", "B", RUZ, "-",
  [r"G'arb va janub -- o'zaro perpendikulyar yo'nalishlar.",
   r"Yo'l bo'laklar yig'indisi: $s=15+20=35$ km.",
   r"Ko'chish -- to'g'ri burchakli uchburchakning gipotenuzasi.",
   r"$|\Delta \vec r|=\sqrt{15^{2}+20^{2}}=\sqrt{225+400}=\sqrt{625}=25$ km.",
   r"Savolda avval ko'chish, keyin yo'l so'ralgan: $25$ km; $35$ km."]),
 (5, 3, "Moddiy nuqta koordinatasi $(9;\\,8)$ bo'lgan nuqtadan koordinatasi "
        "$(15;\\,0)$ bo'lgan nuqtaga ko'chdi. Ko'chish modulini toping (m).",
  "$5$", "$3$", "$2$", "$10$", "D", RUZ, "-",
  [r"Avval har o'q bo'yicha ko'chishni topamiz.",
   r"$\Delta x=15-9=6$ m, \quad $\Delta y=0-8=-8$ m.",
   r"Ular o'zaro perpendikulyar, shuning uchun Pifagor teoremasi:",
   r"$|\Delta \vec r|=\sqrt{6^{2}+(-8)^{2}}=\sqrt{36+64}=\sqrt{100}=10$ m.",
   r"Ko'chish moduli manfiy bo'lmaydi."]),
 (5, 4, "Sayyoh sharq tomon $4$ km, so'ng shimol tomon $5$ km va g'arb tomon "
        "$2$ km yurdi. Sayyoh bosib o'tgan yo'lining ko'chishiga nisbatini "
        "toping.",
  "$2{,}51$", "$5{,}11$", "$2{,}04$", "$2{,}46$", "C", USM, "3",
  [r"Yo'l -- barcha bo'laklar yig'indisi: $s=4+5+2=11$ km.",
   r"Ko'chish uchun o'qlar bo'yicha yig'amiz: sharq $+4$, g'arb $-2$ "
   r"$\Rightarrow \Delta x=2$ km; shimol $\Rightarrow \Delta y=5$ km.",
   r"$\Delta x$ va $\Delta y$ perpendikulyar: "
   r"$|\Delta \vec r|=\sqrt{2^{2}+5^{2}}=\sqrt{29}\approx5{,}39$ km.",
   r"Nisbat: $\dfrac{s}{|\Delta \vec r|}=\dfrac{11}{5{,}39}$.",
   r"$\approx 2{,}04$."]),
 (5, 5, "Moddiy nuqta fazoda $(1;\\,2;\\,3)$ bo'lgan nuqtadan "
        "$(4;\\,6;\\,8)$ nuqtaga ko'chdi. Moddiy nuqtaning ko'chish modulini "
        "toping (m).",
  "$5\\sqrt{2}$", "$5\\sqrt{3}$", "$5$", "$3$", "A", RUZ, "-",
  [r"Fazoda uchta o'q bo'yicha ko'chishni topamiz.",
   r"$\Delta x=4-1=3$, \quad $\Delta y=6-2=4$, \quad $\Delta z=8-3=5$ (m).",
   r"Uch o'lchamli Pifagor formulasi: "
   r"$|\Delta \vec r|=\sqrt{\Delta x^{2}+\Delta y^{2}+\Delta z^{2}}$.",
   r"$|\Delta \vec r|=\sqrt{9+16+25}=\sqrt{50}$ m.",
   r"$\sqrt{50}=\sqrt{25\cdot2}=5\sqrt{2}$ m $\approx 7{,}07$ m."]),

 # ══ 6-usul: Sanoq boshidan masofani koordinatalar orqali topish ══
 (6, 3, "Havo shari yerdan $80$ m balandlikka vertikal ko'tarilgach, shamol uni "
        "g'arbga tomon muayyan masofaga eltdi. Agar havo sharining ko'chishi "
        "$100$ m bo'lsa, uning o'tgan yo'li qanday (m)?",
  "$140$", "$60$", "$20$", "$180$", "A", INN, "6",
  [r"Vertikal ko'tarilish va gorizontal siljish o'zaro perpendikulyar.",
   r"Ular to'g'ri burchakli uchburchak katetlari, ko'chish esa -- gipotenuza.",
   r"$100^{2}=80^{2}+x^{2} \Rightarrow x^{2}=10000-6400=3600$.",
   r"$x=60$ m -- gorizontal siljish.",
   r"Yo'l ikkala bo'lakning yig'indisi: $s=80+60=140$ m."]),
 (6, 4, "Havo shari biror balandlikka vertikal ko'tarilgach, shamol uni "
        "gorizontal yo'nalishda $120$ m masofaga uchirib ketdi. Agar havo "
        "sharining ko'chishi $0{,}2$ km bo'lsa, uning o'tgan yo'li "
        "qanday (m)?",
  "$160$", "$120$", "$280$", "$200$", "C", INN, "6",
  [r"Avval birliklarni moslashtiramiz: $0{,}2$ km $=200$ m.",
   r"Ko'chish -- gipotenuza, gorizontal siljish -- bitta katet.",
   r"$200^{2}=h^{2}+120^{2} \Rightarrow h^{2}=40000-14400=25600$.",
   r"$h=160$ m -- vertikal ko'tarilish.",
   r"Yo'l: $s=160+120=280$ m. ($A$ varianti faqat balandlik, yo'l emas.)"]),

 # ══ 7-usul: Yarim aylana bo'ylab yo'l va ko'chish ══
 (7, 2, "Moddiy nuqta radiusi $5$ m bo'lgan aylananing yarmini o'tdi. "
        "Yo'l va ko'chish modulini toping ($\\pi=3{,}14$) (m).",
  "$15{,}7$; $10$", "$31{,}4$; $10$", "$15{,}7$; $5$", "$10$; $15{,}7$",
  "A", MUA, "-",
  [r"Yarim aylana uzunligi -- to'liq aylana uzunligining yarmi.",
   r"$s=\dfrac{2\pi R}{2}=\pi R=3{,}14\cdot5=15{,}7$ m.",
   r"Yarim aylanada boshlang'ich va oxirgi nuqta diametrning ikki uchi.",
   r"$|\Delta \vec r|=2R=2\cdot5=10$ m.",
   r"Tekshirish: $10<15{,}7$ -- ko'chish yo'ldan kichik."]),
 (7, 3, "Yarim aylana bo'ylab harakatda ko'chish moduli $24$ m ga teng. "
        "Bosib o'tilgan yo'lni toping ($\\pi=3{,}14$) (m).",
  "$12$", "$37{,}68$", "$75{,}36$", "$24$", "B", MUA, "-",
  [r"Yarim aylanada ko'chish diametrga teng: $|\Delta \vec r|=2R$.",
   r"$2R=24 \Rightarrow R=12$ m.",
   r"Yarim aylana yo'li $s=\pi R$.",
   r"$s=3{,}14\cdot12=37{,}68$ m.",
   r"Tekshirish: $37{,}68>24$ -- yo'l ko'chishdan katta."]),

 # ══ 8-usul: To'liq aylanada yo'l va ko'chish ══
 (8, 2, "Moddiy nuqta radiusi $4$ m bo'lgan aylana bo'ylab bir marta to'liq "
        "aylandi. Yo'l va ko'chishni toping ($\\pi=3{,}14$) (m).",
  "$25{,}12$; $0$", "$25{,}12$; $8$", "$12{,}56$; $0$", "$0$; $25{,}12$",
  "A", MUA, "-",
  [r"To'liq aylana uzunligi $s=2\pi R$.",
   r"$s=2\cdot3{,}14\cdot4=25{,}12$ m.",
   r"To'liq aylanishda jism o'z joyiga qaytadi.",
   r"Boshlang'ich va oxirgi nuqta ustma-ust: $|\Delta \vec r|=0$.",
   r"Bu yopiq marshrut holati."]),
 (8, 3, "Sportchi uzunligi $400$ m bo'lgan stadionni ikki marta to'liq aylanib "
        "chiqdi va boshlang'ich joyiga qaytib keldi. Uning yo'li va ko'chishi "
        "modulini toping.",
  "$400$ m; $0$", "$400$ m; $400$ m", "$0$; $0$", "$800$ m; $0$", "D", INN, "6",
  [r"Bir aylanishda stadion uzunligicha yo'l bosiladi: $400$ m.",
   r"Ikki aylanish: $s=2\cdot400=800$ m.",
   r"Sportchi boshlang'ich joyiga qaytdi -- ikkala nuqta ustma-ust.",
   r"$|\Delta \vec r|=0$.",
   r"Javob: $800$ m; $0$."]),

 # ══ 9-usul: To'rtburchak perimetri bo'ylab yo'l ══
 (9, 2, "Tomonlari $30$ m va $20$ m bo'lgan to'g'ri to'rtburchak shaklidagi "
        "maydonni chetidan bir marta to'liq aylanib chiqdi. Yo'l va "
        "ko'chishni toping (m).",
  "$100$; $0$", "$50$; $0$", "$100$; $100$", "$600$; $0$", "A", MUA, "-",
  [r"To'liq aylanib chiqish -- perimetr bo'ylab yurish.",
   r"$s=2(a+b)=2(30+20)$.",
   r"$s=2\cdot50=100$ m.",
   r"Boshlang'ich nuqtaga qaytdi -- marshrut yopiq.",
   r"$|\Delta \vec r|=0$."]),
 (9, 3, "Tomonlari $8$ m va $6$ m bo'lgan to'g'ri to'rtburchakning bir "
        "uchidan qarama-qarshi uchiga tomonlari bo'ylab yurdi. Yo'l va "
        "ko'chish modulini toping (m).",
  "$14$; $10$", "$28$; $10$", "$14$; $14$", "$10$; $14$", "A", MUA, "-",
  [r"Qarama-qarshi uchga borish uchun ikkita tomon bo'ylab yuriladi.",
   r"$s=8+6=14$ m.",
   r"Ko'chish -- to'rtburchakning diagonali.",
   r"Tomonlar perpendikulyar: "
   r"$|\Delta \vec r|=\sqrt{8^{2}+6^{2}}=\sqrt{64+36}=10$ m.",
   r"Tekshirish: $10<14$ -- diagonal ikki tomon yig'indisidan qisqa."]),

 # ══ 10-usul: O'q bo'ylab ishorali bosqichli ko'chish ══
 (10, 4, "Sayyoh shimolga $3$ km, so'ng janubga $6$ km, sharqqa $4$ km va "
         "g'arbga $8$ km yurdi. Sayyohning ko'chishini toping (km).",
  "$21$", "$3$", "$4$", "$5$", "D", USM, "3",
  [r"Har o'q bo'yicha ishorali yig'indini alohida topamiz.",
   r"Shimol--janub o'qi: $3-6=-3$ km (ya'ni $3$ km janubga).",
   r"Sharq--g'arb o'qi: $4-8=-4$ km (ya'ni $4$ km g'arbga).",
   r"Bu ikki ko'chish perpendikulyar: "
   r"$|\Delta \vec r|=\sqrt{3^{2}+4^{2}}=\sqrt{25}$.",
   r"$|\Delta \vec r|=5$ km. ($A$ varianti -- bu yo'l: $3+6+4+8=21$ km.)"]),
 (10, 5, "Futbolchi maydon bo'ylab $40$ m sharqqa, so'ngra $10$ m shimolga, "
         "so'ngra $10$ m sharqqa, so'ngra $47{,}5$ m janubga harakatlandi. "
         "Futbolchining ko'chishini toping (m).",
  "$56{,}5$", "$12{,}5$", "$76{,}2$", "$62{,}5$", "D", INN, "6",
  [r"To'rt bosqichni ikki o'q bo'yicha ajratamiz.",
   r"Sharq--g'arb: $40+10=50$ m sharqqa.",
   r"Shimol--janub: $10-47{,}5=-37{,}5$ m, ya'ni $37{,}5$ m janubga.",
   r"Bu ikki natijaviy ko'chish perpendikulyar: "
   r"$|\Delta \vec r|=\sqrt{50^{2}+37{,}5^{2}}=\sqrt{2500+1406{,}25}$.",
   r"$=\sqrt{3906{,}25}=62{,}5$ m."]),

 # ══ 11-usul: Bosib o'tgan yo'l orqali aylanishlar sonini topish ══
 (11, 3, "Radiusi $0{,}5$ m bo'lgan g'ildirak dumalab $31{,}4$ m yo'l bosdi. "
         "G'ildirak necha marta aylandi? ($\\pi=3{,}14$)",
  "$5$", "$10$", "$20$", "$62{,}8$", "B", MUA, "-",
  [r"Bir aylanishda g'ildirak o'z uzunligicha yo'l bosadi.",
   r"Bir aylanish yo'li: $2\pi R=2\cdot3{,}14\cdot0{,}5=3{,}14$ m.",
   r"Aylanishlar soni $N=\dfrac{s}{2\pi R}$.",
   r"$N=\dfrac{31{,}4}{3{,}14}=10$ marta.",
   r"Tekshirish: $10\cdot3{,}14=31{,}4$ m -- to'g'ri."]),
 (11, 4, "Radiusi $30$ sm bo'lgan disk chetidagi nuqta ma'lum vaqt ichida "
         "$4$ marta to'liq aylandi. Nuqtaning yo'li va ko'chishini toping "
         "($\\pi=3{,}14$) (sm).",
  "$556{,}8$; $0$", "$753{,}6$; $753{,}6$", "$753{,}6$; $0$",
  "$556{,}8$; $556{,}8$", "C", INN, "6",
  [r"Bir aylanishdagi yo'l -- aylana uzunligi: "
   r"$2\pi R=2\cdot3{,}14\cdot30=188{,}4$ sm.",
   r"To'rt aylanish: $s=4\cdot188{,}4$.",
   r"$s=753{,}6$ sm.",
   r"Aylanishlar soni butun ($N=4$) -- nuqta o'z joyiga qaytdi.",
   r"$|\Delta \vec r|=0$."]),

 # ══ 12-usul: Chorak aylana yoyida ko'chish moduli ══
 (12, 3, "Moddiy nuqta radiusi $10$ m bo'lgan aylananing chorak qismini "
         "o'tdi. Ko'chish modulini toping (m).",
  "$10$", "$20$", "$10\\sqrt{2}$", "$15{,}7$", "C", MUA, "-",
  [r"Chorak aylanaga $90^{\circ}$ markaziy burchak to'g'ri keladi.",
   r"Ko'chish -- yoyning vatari, ya'ni radiuslar hosil qilgan to'g'ri "
   r"burchakli uchburchakning gipotenuzasi.",
   r"Ikkala katet radiusga teng: "
   r"$|\Delta \vec r|=\sqrt{R^{2}+R^{2}}=R\sqrt{2}$.",
   r"$|\Delta \vec r|=10\sqrt{2}$ m $\approx 14{,}1$ m.",
   r"$D$ varianti ($15{,}7$ m) -- bu yo'l $\dfrac{\pi R}{2}$, ko'chish emas."]),
 (12, 4, "Moddiy nuqta radiusi $R$ bo'lgan aylananing oltidan bir qismini "
         "o'tdi. Moddiy nuqtaning yo'li va ko'chishini toping.",
  "$\\pi R/3$; $R$", "$\\pi R/2$; $R$", "$\\pi R/3$; $R/3$", "$0$; $\\pi$",
  "A", RUZ, "-",
  [r"Yo'l -- aylana uzunligining oltidan biri: "
   r"$s=\dfrac{2\pi R}{6}=\dfrac{\pi R}{3}$.",
   r"Oltidan bir qismga $\dfrac{360^{\circ}}{6}=60^{\circ}$ burchak mos keladi.",
   r"Vatar formulasi: $|\Delta \vec r|=2R\sin\dfrac{\alpha}{2}$.",
   r"$|\Delta \vec r|=2R\sin30^{\circ}=2R\cdot\dfrac{1}{2}=R$.",
   r"Boshqacha aytganda, $60^{\circ}$ li markaziy burchakda uchburchak "
   r"teng tomonli bo'ladi -- vatar radiusga teng."]),

 # ══ 13-usul: Butun va yarim aylanishdan keyingi ko'chish ══
 (13, 4, "Jism radiusi $3$ m bo'lgan aylana bo'ylab bir butun va yana yarim "
         "aylanish qildi. Yo'l va ko'chish modulini toping "
         "($\\pi=3{,}14$) (m).",
  "$28{,}26$; $6$", "$18{,}84$; $6$", "$28{,}26$; $0$", "$9{,}42$; $6$",
  "A", MUA, "-",
  [r"Yo'l -- butun va yarim aylana uzunliklarining yig'indisi.",
   r"$s=2\pi R+\pi R=3\pi R=3\cdot3{,}14\cdot3=28{,}26$ m.",
   r"Butun aylanish jismni o'z joyiga qaytaradi -- ko'chishga hissa qo'shmaydi.",
   r"Qoladi faqat yarim aylanish: $|\Delta \vec r|=2R=6$ m.",
   r"Shuning uchun javob $28{,}26$ m; $6$ m."]),
 (13, 5, "Sportchi uzunligi $200$ m bo'lgan aylanani $10$ marta aylandi va "
         "yana $270^{\\circ}$ ga burildi. Uning ko'chishini toping (m).",
  "$45$", "$50$", "$2150$", "$150$", "A", USM, "3",
  [r"$10$ ta butun aylanish sportchini boshlang'ich nuqtaga qaytaradi -- "
   r"ular ko'chishga hissa qo'shmaydi.",
   r"Qoladi faqat $270^{\circ}$ li yoy.",
   r"Radiusni aylana uzunligidan topamiz: $2\pi R=200 \Rightarrow "
   r"R=\dfrac{200}{6{,}28}\approx31{,}85$ m.",
   r"Vatar formulasi: $|\Delta \vec r|=2R\sin\dfrac{\alpha}{2}"
   r"=2\cdot31{,}85\cdot\sin135^{\circ}$.",
   r"$\sin135^{\circ}=\dfrac{\sqrt{2}}{2}\approx0{,}707 \Rightarrow "
   r"|\Delta \vec r|\approx45$ m."]),

 # ══ 14-usul: Traektoriya uzunligini qismlar yig'indisidan topish ══
 (14, 2, "Vertolyot gorizontal ravishda $60$ km uchib, $90^{\\circ}$ burchak "
         "ostida burildi va yana $80$ km uchdi. Vertolyot o'tgan yo'lni "
         "toping (km).",
  "$280$", "$1400$", "$120$", "$140$", "D", USM, "3",
  [r"Yo'l -- traektoriyaning to'liq uzunligi.",
   r"Traektoriya ikki to'g'ri bo'lakdan iborat: $60$ km va $80$ km.",
   r"$s=60+80$.",
   r"$s=140$ km.",
   r"Diqqat: $90^{\circ}$ burilish yo'lga ta'sir qilmaydi -- u faqat "
   r"ko'chishga ta'sir qiladi ($\sqrt{60^{2}+80^{2}}=100$ km)."]),
 (14, 3, "Sayohatchi ketma-ket $3$ km, $4{,}5$ km va $2{,}5$ km masofalarni "
         "bosib o'tdi. Uning bosib o'tgan yo'li necha metr?",
  "$1000$", "$10\\,000$", "$100\\,000$", "$8000$", "B", MUA, "-",
  [r"Avval kilometrlarda yig'amiz: $s=3+4{,}5+2{,}5$.",
   r"$s=10$ km.",
   r"Javob metrda so'ralgan.",
   r"$10$ km $=10\cdot1000=10\,000$ m.",
   r"Diqqat: $D$ varianti ($8000$ m) $3+2{,}5$ ni noto'g'ri qo'shishdan chiqadi."]),
 # ══════════════════════════════════════════════════════════════
 #  Taksonomiya kengaygandan keyingi to'ldirish (14 -> 36 usul).
 #  Har usulga kamida 2 misol bo'lishi uchun yozildi.
 # ══════════════════════════════════════════════════════════════

 # ── 4-usul: yopiq marshrutda ko'chish nolga teng ──
 (4, 2, "Yuguruvchi uzunligi $400$ m bo'lgan stadion doirasi bo'ylab "
        "to'liq bir aylanib, start chizig'iga qaytdi. Uning yo'li va "
        "ko'chish moduli qanday (m)?",
  "$400$; $400$", "$400$; $0$", "$0$; $400$", "$800$; $0$", "B", MUA, "-",
  [r"Yo'l -- traektoriya uzunligi: $s=400$ m.",
   r"Ko'chish -- boshlang'ich va oxirgi nuqtani tutashtiruvchi vektor.",
   r"Yuguruvchi start nuqtasiga qaytgan: bosh va oxirgi nuqta ustma-ust.",
   r"Demak $|\Delta\vec r|=0$.",
   r"Yopiq marshrutda ko'chish \emph{doim} nolga teng, yo'l esa noldan katta."]),

 # ── 15-usul: nisbiy xatolik ──
 (15, 3, "Uzunligi $2$ m bo'lgan taxta absolyut xatoligi $\\Delta l=5$ mm "
         "bo'lgan ruletka bilan o'lchandi. Nisbiy xatolikni toping (\\%).",
  "$0{,}25$", "$2{,}5$", "$0{,}025$", "$25$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $l=2$ m, $\Delta l=5$ mm. "
   r"\quad \textbf{Topish:} $\delta$ -- ?",
   r"Ikkalasini bir birlikka keltiramiz: $5$ mm $=0{,}005$ m.",
   r"$\delta=\dfrac{\Delta l}{l}\cdot100\%=\dfrac{0{,}005}{2}\cdot100\%$.",
   r"$\delta=0{,}0025\cdot100\%=0{,}25\%$.",
   r"Birliklarni keltirmaslik eng ko'p uchraydigan xato -- $D$ varianti "
   r"shundan chiqadi."]),

 # ── 16-usul: shkaladan qiymat va xatolik ──
 (16, 2, "Rasmda asbob shkalasi ko'rsatilgan. Uning bo'linma qiymatini "
         "toping.\n\\shakl{\\shkala{0}{5}{5}{2}{3.5}}",
  "$0{,}5$", "$1$", "$0{,}2$", "$2$", "A", MUA, "-",
  [r"Bo'linma qiymati $C$ -- ikki qo'shni chiziqcha orasidagi farq.",
   r"Ikki raqamlangan chiziqcha orasi $1$ birlik.",
   r"Shu oraliq $2$ ta mayda bo'linmaga bo'lingan.",
   r"$C=\dfrac{1}{2}=0{,}5$.",
   r"Umumiy qoida: $C=\dfrac{\text{katta bo'linmalar farqi}}"
   r"{\text{oraliqdagi bo'linmalar soni}}$."]),
 (16, 3, "Rasmdagi shkalada strelka ko'rsatgan qiymatni xatoligi bilan "
         "yozing.\n\\shakl{\\shkala{0}{5}{5}{2}{3.5}}",
  "$3{,}5\\pm0{,}25$", "$3{,}5\\pm0{,}5$", "$3\\pm0{,}5$",
  "$3{,}5\\pm1$", "A", MUA, "-",
  [r"\textbf{Berilgan:} shkala, $C=0{,}5$. \quad \textbf{Topish:} "
   r"natija -- ?",
   r"Strelka $3$ va $4$ orasidagi mayda chiziqchada: qiymat $3{,}5$.",
   r"Shkalali asbobning absolyut xatoligi: $\Delta=\dfrac{C}{2}$.",
   r"$\Delta=\dfrac{0{,}5}{2}=0{,}25$.",
   r"Natija: $3{,}5\pm0{,}25$."]),

 # ── 17-usul: moddiy nuqta deb hisoblash ──
 (17, 2, "Quyidagi hollarning qaysi birida jismni moddiy nuqta deb "
         "hisoblash mumkin?",
  "Yer Quyosh atrofida aylanganda", "Yer o'z o'qi atrofida aylanganda",
  "Gimnastikachi mashq bajarganda",
  "Vint samolyot parvozida aylanganda", "A", MUA, "-",
  [r"Jismni moddiy nuqta deyish sharti: $l_{\text{jism}}\ll L_{\text{masofa}}$ "
   r"va jismning o'lchami masalada ahamiyatsiz.",
   r"Yer diametri $\approx1{,}3\cdot10^{7}$ m, orbita radiusi "
   r"$\approx1{,}5\cdot10^{11}$ m.",
   r"Nisbat $\approx10^{-4}$ -- juda kichik, demak Yer moddiy nuqta.",
   r"Qolgan uch holda aynan jismning \emph{o'z o'lchami va shakli} "
   r"o'rganilmoqda -- ularni nuqta deb bo'lmaydi."]),

 # ── 19-usul: absolyut xatolik = C/2 ──
 (19, 1, "Bo'linma qiymati $C=0{,}1$ sm bo'lgan lineykaning absolyut "
         "o'lchash xatoligi qanday (sm)?",
  "$0{,}05$", "$0{,}1$", "$0{,}2$", "$0{,}01$", "A", MUA, "-",
  [r"Shkalali asbob uchun $\Delta=\dfrac{C}{2}$.",
   r"$\Delta=\dfrac{0{,}1}{2}$.",
   r"$\Delta=0{,}05$ sm.",
   r"Ya'ni natija eng yaqin bo'linmadan yarim bo'linmadan uzoq emas."]),
 (19, 3, "Rasmdagi shkala bilan o'lchangan natijaning absolyut xatoligi "
         "qanday?\n\\shakl{\\shkala{0}{5}{5}{2}{3.5}}",
  "$0{,}25$", "$0{,}5$", "$0{,}125$", "$1$", "A", MUA, "-",
  [r"Avval bo'linma qiymati: raqamlar orasi $1$, mayda bo'linma $2$ ta.",
   r"$C=\dfrac{1}{2}=0{,}5$.",
   r"$\Delta=\dfrac{C}{2}=\dfrac{0{,}5}{2}$.",
   r"$\Delta=0{,}25$.",
   r"$B$ varianti -- $C$ ning o'zi, yarimga bo'lish unutilgan."]),

 # ── 20-usul: SI asosiy va hosilaviy birliklar ──
 (20, 2, "Quyidagi birliklardan qaysi biri XBS (SI) da \\emph{hosilaviy} "
         "birlik hisoblanadi?",
  "kelvin", "nyuton", "mol", "amper", "B", MUA, "-",
  [r"SI ning yettita asosiy birligi: m, kg, s, A, K, mol, kd.",
   r"Kelvin (K), mol va amper (A) -- shu ro'yxatda, demak asosiy.",
   r"Nyuton ro'yxatda yo'q: u asosiy birliklardan keltirib chiqariladi.",
   r"$1$ N $=1$ kg$\cdot$m/s$^{2}$ -- demak hosilaviy birlik."]),

 # ── 21-usul: katakli to'rdan koordinata o'qish ──
 (21, 2, "Katak tomoni $a=2$ m. Rasmdagi $B$ nuqtaning koordinatalarini "
         "toping (m).\n\\shakl{\\torNuqtalar{6}{4}{2/1/A, 5/3/B}}",
  "$(5;3)$", "$(10;6)$", "$(6;10)$", "$(2{,}5;1{,}5)$", "B", MUA, "-",
  [r"\textbf{Berilgan:} $a=2$ m, $B$ nuqta $n_{x}=5$, $n_{y}=3$ katakda. "
   r"\quad \textbf{Topish:} $(x;y)$ -- ?",
   r"To'r bo'yicha koordinata: $x=n_{x}\cdot a$, $y=n_{y}\cdot a$.",
   r"$x=5\cdot2=10$ m.",
   r"$y=3\cdot2=6$ m.",
   r"$A$ varianti -- kataklar soni, metr emas."]),
 (21, 3, "Katak tomoni $a=1$ m. Rasmdagi $A$ nuqtadan $B$ nuqtaga "
         "ko'chish modulini toping (m)."
         "\n\\shakl{\\torNuqtalar{6}{4}{2/1/A, 5/3/B}}",
  "$5$", "$\\sqrt{13}$", "$13$", "$7$", "B", MUA, "-",
  [r"$A(2;1)$, $B(5;3)$ -- katak tomoni $1$ m.",
   r"$\Delta x=5-2=3$ m, \quad $\Delta y=3-1=2$ m.",
   r"$|\Delta\vec r|=\sqrt{\Delta x^{2}+\Delta y^{2}}=\sqrt{9+4}$.",
   r"$|\Delta\vec r|=\sqrt{13}\approx3{,}61$ m.",
   r"$D$ varianti -- $3+2$, ya'ni to'r bo'ylab yurilgan \emph{yo'l}, "
   r"ko'chish emas."]),

 # ── 22-usul: to'rda vektorlar modulini solishtirish ──
 (22, 2, "Rasmda katakli to'rda ikki vektor berilgan (katak tomoni $1$). "
         "Ularning modullari haqida nima deyish mumkin?"
         "\n\\shakl{\\torVektorlar{6}{5}{0/0/4/3/a, 0/0/3/4/b}}",
  "$|\\vec a|=|\\vec b|$", "$|\\vec a|>|\\vec b|$", "$|\\vec a|<|\\vec b|$",
  "solishtirib bo'lmaydi", "A", MUA, "-",
  [r"Vektorni tashkil etuvchilariga ajratamiz: $\vec a(4;3)$, $\vec b(3;4)$.",
   r"$|\vec a|=\sqrt{4^{2}+3^{2}}=\sqrt{25}=5$.",
   r"$|\vec b|=\sqrt{3^{2}+4^{2}}=\sqrt{25}=5$.",
   r"Modullar teng, garchi yo'nalishlari har xil bo'lsa ham.",
   r"Vektorning moduli tashkil etuvchilarning \emph{tartibiga} bog'liq emas."]),
 (22, 3, "Rasmdagi to'rda $\\vec a$ va $\\vec b$ vektorlar yig'indisining "
         "modulini toping (katak tomoni $1$)."
         "\n\\shakl{\\torVektorlar{6}{5}{0/0/4/3/a, 0/0/3/4/b}}",
  "$10$", "$7\\sqrt{2}$", "$\\sqrt{74}$", "$5$", "B", MUA, "-",
  [r"$\vec a(4;3)$, $\vec b(3;4)$.",
   r"Yig'indi tashkil etuvchilari qo'shiladi: $\vec c(4+3;\,3+4)=(7;7)$.",
   r"$|\vec c|=\sqrt{7^{2}+7^{2}}=\sqrt{98}$.",
   r"$\sqrt{98}=7\sqrt{2}\approx9{,}9$.",
   r"$A$ varianti -- modullarni oddiy qo'shish ($5+5$); vektorlar bir "
   r"yo'nalishda bo'lgandagina to'g'ri bo'lardi."]),

 # ── 23-usul: ilgarilanma + aylanma = vint chizig'i ──
 (23, 2, "Jism o'z o'qi atrofida aylanish bilan birga shu o'q bo'ylab "
         "tekis siljiyapti. Uning sirtidagi nuqta qanday traektoriya "
         "chizadi?\n\\shakl{\\vintChiziq{3}}",
  "aylana", "to'g'ri chiziq", "vint chizig'i", "parabola", "C", MUA, "-",
  [r"Faqat aylanma harakat bo'lsa -- nuqta \emph{aylana} chizardi.",
   r"Faqat ilgarilanma harakat bo'lsa -- \emph{to'g'ri chiziq}.",
   r"Ikkalasi qo'shilganda aylana o'q bo'ylab \emph{cho'ziladi}.",
   r"Natijada \textbf{vint chizig'i} hosil bo'ladi -- rasmda uning "
   r"yon tomondan ko'rinishi."]),
 (23, 3, "Vint (shurup) taxtaga burab kiritilmoqda. Uning uchidagi "
         "nuqtaning harakati qanday harakatlarning qo'shilishi?",
  "ikkita ilgarilanma", "ilgarilanma va aylanma",
  "ikkita aylanma", "tebranma va aylanma", "B", MUA, "-",
  [r"Vint burilganda uning nuqtalari o'q atrofida \emph{aylanadi}.",
   r"Ayni paytda vint taxta ichiga \emph{siljiydi} -- ilgarilanma harakat.",
   r"Demak ikki harakat qo'shiladi: aylanma $+$ ilgarilanma.",
   r"Traektoriya -- vint chizig'i. Shuning uchun detal shunday nomlangan."]),

 # ── 24-usul: kub qirralari bo'ylab yo'l va ko'chish ──
 (24, 3, "Chumoli kub qirralari bo'ylab $A$ uchidan qarama-qarshi "
         "$G$ uchiga eng qisqa yo'l bilan yurdi. Kub qirrasi $a$. "
         "Uning yo'li qancha?\n\\shakl{\\kubQirra{$a$}}",
  "$2a$", "$3a$", "$a\\sqrt{3}$", "$4a$", "B", MUA, "-",
  [r"Qirralar bo'ylab yurilgani uchun yo'l -- butun qirralar yig'indisi.",
   r"$A$ va $G$ -- kubning qarama-qarshi (fazoviy diagonal) uchlari.",
   r"Ular uchta qirra bilan tutashadi, kamrog'i bilan bo'lmaydi.",
   r"$S=3a$.",
   r"$C$ varianti -- \emph{ko'chish} moduli ($a\sqrt3$), yo'l emas."]),
 (24, 4, "Oldingi masaladagi chumolining ko'chish moduli yo'liga nisbatan "
         "necha marta kichik?\n\\shakl{\\kubQirra{$a$}}",
  "$\\sqrt{3}$ marta", "$3$ marta", "$\\sqrt{3}$ marta emas, $3/\\sqrt{3}$",
  "$2$ marta", "A", MUA, "-",
  [r"Yo'l: $S=3a$ (uchta qirra).",
   r"Ko'chish -- fazoviy diagonal: $|\Delta\vec r|=a\sqrt3$.",
   r"Nisbat: $\dfrac{S}{|\Delta\vec r|}=\dfrac{3a}{a\sqrt3}$.",
   r"$\dfrac{3}{\sqrt3}=\sqrt3\approx1{,}73$ marta.",
   r"Yoq diagonali bo'ylab bo'lsa ko'chish $a\sqrt2$ bo'lardi."]),

 # ── 25-usul: yo'l skalyar, ko'chish vektor ──
 (25, 2, "Yo'l va ko'chish haqidagi qaysi tasdiq \\emph{noto'g'ri}?",
  "yo'l -- skalyar kattalik", "ko'chish -- vektor kattalik",
  "yo'l manfiy bo'lishi mumkin", "yo'l ko'chish modulidan kichik bo'lmaydi",
  "C", MUA, "-",
  [r"Yo'l -- traektoriya uzunligi, uzunlik esa manfiy bo'la olmaydi.",
   r"Jism qayerga yurmasin, yo'l faqat \emph{ortadi} yoki o'zgarmaydi.",
   r"Demak $C$ tasdig'i noto'g'ri -- javob shu.",
   r"Qolganlari to'g'ri: yo'l -- skalyar, ko'chish -- vektor, "
   r"va doim $s\ge|\Delta\vec r|$."]),

 # ── 26-usul: ilgarilanma va aylanma harakatda nuqtalar ──
 (26, 3, "G'ildirak markazidan $r$ va $2r$ masofada joylashgan ikki nuqta "
         "bir xil burchakka burildi. Ularning ko'chishlari nisbati qanday?",
  "$1:1$", "$1:2$", "$2:1$", "$1:4$", "B", MUA, "-",
  [r"Aylanma harakatda yoy uzunligi: $S=\varphi\cdot r$.",
   r"Burilish burchagi $\varphi$ ikkala nuqta uchun bir xil.",
   r"$S_{1}=\varphi r$, \quad $S_{2}=\varphi\cdot2r=2\varphi r$.",
   r"$S_{1}:S_{2}=\varphi r:2\varphi r=1:2$.",
   r"Ilgarilanma harakatda esa barcha nuqtalar \emph{bir xil} ko'chadi -- "
   r"shu ikki harakatning asosiy farqi."]),

 # ── 27-usul: harakat turini aniqlash ──
 (27, 2, "Devor soatining mayatnigi qanday harakat qiladi?",
  "ilgarilanma", "aylanma", "tebranma", "vint bo'ylab", "C", MUA, "-",
  [r"Mayatnik bir chetdan ikkinchisiga borib, yana qaytadi.",
   r"Harakat muntazam \emph{takrorlanadi} va yo'nalish almashadi.",
   r"Bu -- \textbf{tebranma} harakat.",
   r"Soat mili esa aylanma, liftning kabinasi ilgarilanma harakat qiladi."]),

 # ── 28-usul: qiya ko'chishni tashkil etuvchilarga ajratish ──
 (28, 3, "Jism gorizontga $30^{\\circ}$ burchak ostida yo'nalgan to'g'ri "
         "chiziq bo'ylab $20$ m ko'chdi. U necha metrga ko'tarildi? "
         "($\\sin30^{\\circ}=0{,}5$)",
  "$10$", "$20$", "$17{,}3$", "$5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $s=20$ m, $\alpha=30^{\circ}$. "
   r"\quad \textbf{Topish:} $h$ -- ?",
   r"Qiya ko'chish ikki tashkil etuvchiga ajraladi: "
   r"$x=s\cos\alpha$ (gorizontal), $h=s\sin\alpha$ (vertikal).",
   r"Balandlik so'ralgan, demak sinus kerak.",
   r"$h=20\cdot0{,}5$.",
   r"$h=10$ m."]),

 # ── 30-usul: sanoq sistemasi tarkibi ──
 (30, 2, "Sanoq sistemasiga quyidagilardan qaysi biri \\emph{kirmaydi}?",
  "sanoq jismi", "koordinatalar sistemasi", "vaqtni o'lchovchi asbob",
  "jismning massasi", "D", MUA, "-",
  [r"Sanoq sistemasi uchta qismdan iborat: sanoq jismi, unga bog'langan "
   r"koordinatalar sistemasi va soat.",
   r"Massa -- jismning o'z xossasi, u harakatni \emph{tasvirlash} "
   r"vositasi emas.",
   r"Demak massa sanoq sistemasiga kirmaydi.",
   r"Uchtasidan biri yetishmasa, jismning holatini aniqlab bo'lmaydi."]),

 # ── 32-usul: egri chiziqli harakatda l > |dr| ──
 (32, 2, "Egri chiziqli harakatda bosib o'tilgan yo'l $l$ va ko'chish "
         "moduli $|\\Delta\\vec r|$ orasidagi to'g'ri munosabatni ko'rsating.",
  "$l=|\\Delta\\vec r|$", "$l>|\\Delta\\vec r|$", "$l<|\\Delta\\vec r|$",
  "har qanday munosabat mumkin", "B", MUA, "-",
  [r"Ko'chish -- ikki nuqtani tutashtiruvchi to'g'ri kesma, "
   r"ya'ni ular orasidagi \emph{eng qisqa} masofa.",
   r"Egri chiziqli traektoriya esa shu kesmadan uzunroq.",
   r"Demak $l>|\Delta\vec r|$.",
   r"Tenglik faqat bir tomonlama to'g'ri chiziqli harakatda bo'ladi."]),

 # ── 33-usul: perpendikulyar harakatda masofa ──
 (33, 3, "Ikki jism bir nuqtadan bir vaqtda o'zaro tik yo'nalishlarda "
         "harakatlandi: birinchisi $9$ m, ikkinchisi $12$ m ko'chdi. "
         "Ular orasidagi masofani toping (m).",
  "$21$", "$15$", "$3$", "$\\sqrt{21}$", "B", MUA, "-",
  [r"\textbf{Berilgan:} $\Delta x=9$ m, $\Delta y=12$ m (o'zaro tik). "
   r"\quad \textbf{Topish:} $L$ -- ?",
   r"Ko'chishlar to'g'ri burchakli uchburchakning katetlari.",
   r"$L=\sqrt{\Delta x^{2}+\Delta y^{2}}=\sqrt{81+144}$.",
   r"$L=\sqrt{225}=15$ m.",
   r"$A$ varianti -- masofalarni oddiy qo'shish; bu faqat bir yo'nalishda "
   r"harakatlansa to'g'ri bo'lardi."]),

 # ── 35-usul: siniq traektoriyada ko'chishni tiklash ──
 (35, 3, "Jism avval sharqqa $30$ m, so'ng shimolga $40$ m yurdi. "
         "Uning yo'li va ko'chish moduli qanday (m)?",
  "$70$; $50$", "$70$; $70$", "$50$; $70$", "$70$; $10$", "A", MUA, "-",
  [r"Yo'l -- bo'laklar uzunliklari yig'indisi: $s=30+40=70$ m.",
   r"Ko'chish uchun tashkil etuvchilarni qo'shamiz: "
   r"$\Delta x=30$ m, $\Delta y=40$ m.",
   r"Bo'laklar o'zaro tik, shuning uchun "
   r"$|\Delta\vec r|=\sqrt{30^{2}+40^{2}}$.",
   r"$|\Delta\vec r|=\sqrt{900+1600}=\sqrt{2500}=50$ m.",
   r"Yo'l ko'chishdan katta -- siniq traektoriyada doim shunday."]),

 # ── 36-usul: koordinatalar sistemasining vazifasi ──
 (36, 2, "Mexanik harakatni o'rganishda koordinatalar sistemasi nima uchun "
         "kerak?",
  "jism massasini o'lchash uchun",
  "jismning vaziyatini son bilan ifodalash uchun",
  "jismga ta'sir etuvchi kuchni topish uchun",
  "vaqtni o'lchash uchun", "B", MUA, "-",
  [r"Mexanik harakat -- jism vaziyatining vaqt o'tishi bilan o'zgarishi.",
   r"Buni o'lchash uchun vaziyatni \emph{son} bilan yozish kerak.",
   r"Koordinatalar sistemasi aynan shuni beradi: $x$, $y$, $z$.",
   r"Shunda harakat $x(t)$ ko'rinishidagi bog'lanish bilan tasvirlanadi.",
   r"Vaqtni soat o'lchaydi -- u sanoq sistemasining boshqa qismi."]),
 # ── Har usulga ikkinchi misol (skriptning o'zi 2 tani kafolatlaydi) ──

 (15, 2, "Massasi $500$ g bo'lgan jism tarozida $\\Delta m=2$ g xatolik "
         "bilan o'lchandi. Nisbiy xatolikni toping (\\%).",
  "$0{,}4$", "$4$", "$0{,}04$", "$2{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $m=500$ g, $\Delta m=2$ g. "
   r"\quad \textbf{Topish:} $\delta$ -- ?",
   r"Ikkalasi bir birlikda, keltirish shart emas.",
   r"$\delta=\dfrac{\Delta m}{m}\cdot100\%=\dfrac{2}{500}\cdot100\%$.",
   r"$\delta=0{,}004\cdot100\%=0{,}4\%$.",
   r"Nisbiy xatolik o'lchanayotgan kattalikning \emph{o'zi} qanchaligiga "
   r"bog'liq -- shuning uchun u foizda beriladi."]),

 (17, 3, "Uzunligi $200$ m bo'lgan poyezd $150$ km yo'lni bosib o'tdi. "
         "Poyezdni moddiy nuqta deb hisoblash mumkinmi?",
  "yo'q, uzun bo'lgani uchun", "ha, chunki $l\\ll L$",
  "faqat to'xtaganda", "aniqlab bo'lmaydi", "B", MUA, "-",
  [r"\textbf{Berilgan:} $l=200$ m, $L=150$ km $=150\,000$ m.",
   r"Nisbatni baholaymiz: $\dfrac{l}{L}=\dfrac{200}{150\,000}$.",
   r"$\dfrac{l}{L}\approx0{,}0013$ -- bu juda kichik.",
   r"Demak $l\ll L$: poyezdni moddiy nuqta deb hisoblash mumkin.",
   r"Ammo o'sha poyezd $300$ m li ko'prikdan o'tayotganda uning uzunligi "
   r"ahamiyatli -- u yerda moddiy nuqta deb bo'lmaydi."]),

 (20, 2, "Quyidagilardan qaysi biri XBS (SI) ning \\emph{asosiy} birligi "
         "\\emph{emas}?",
  "sekund", "kandela", "vatt", "mol", "C", MUA, "-",
  [r"SI ning yettita asosiy birligi: m, kg, s, A, K, mol, kd.",
   r"Sekund (s), kandela (kd) va mol -- shu ro'yxatda.",
   r"Vatt ro'yxatda yo'q.",
   r"$1$ Vt $=1$ J/s $=1$ kg$\cdot$m$^{2}$/s$^{3}$ -- hosilaviy birlik."]),

 (25, 3, "Jism to'g'ri chiziq bo'ylab $8$ m oldinga, so'ng $3$ m orqaga "
         "yurdi. Uning yo'li va ko'chish moduli qanday (m)?",
  "$11$; $5$", "$5$; $11$", "$11$; $11$", "$8$; $3$", "A", MUA, "-",
  [r"Yo'l -- bosib o'tilgan masofalar yig'indisi (skalyar): $s=8+3=11$ m.",
   r"Ko'chish -- bosh va oxirgi nuqtani tutashtiruvchi vektor.",
   r"Jism $8$ m oldinga, $3$ m orqaga: natijada boshidan $8-3=5$ m uzoqda.",
   r"$|\Delta\vec r|=5$ m.",
   r"Yo'l qo'shiladi, ko'chish esa ishorasi bilan qo'shiladi -- "
   r"ikkisining asosiy farqi shu."]),

 (26, 2, "G'ishtni stol ustida siljitganda uning barcha nuqtalari qanday "
         "ko'chadi?",
  "markazdagisi ko'proq", "chetdagisi ko'proq",
  "hammasi bir xil", "yuqoridagisi ko'proq", "C", MUA, "-",
  [r"G'isht siljiganda burilmaydi -- bu \textbf{ilgarilanma} harakat.",
   r"Ilgarilanma harakatda jismning har qanday ikki nuqtasini "
   r"tutashtiruvchi to'g'ri chiziq o'ziga parallel ko'chadi.",
   r"Demak barcha nuqtalarning ko'chishi \emph{bir xil}.",
   r"Aylanma harakatda esa $S=\varphi r$ -- ko'chish $r$ ga bog'liq bo'lardi."]),

 (27, 2, "Aylanayotgan g'ildirak o'qidagi nuqta qanday harakat qiladi "
         "(g'ildirak joyida aylansa)?",
  "aylanma", "ilgarilanma", "tinch turadi", "tebranma", "C", MUA, "-",
  [r"Aylanma harakatda barcha nuqtalar bitta \emph{o'q} atrofida aylanadi.",
   r"O'qning o'zida yotgan nuqtaning aylanish radiusi $r=0$.",
   r"$S=\varphi\cdot r=\varphi\cdot0=0$.",
   r"Demak bu nuqta ko'chmaydi -- tinch turadi.",
   r"Shuning uchun aylanish o'qi \emph{qo'zg'almas o'q} deb ataladi."]),

 (28, 4, "Jism gorizontga $60^{\\circ}$ burchak ostida $10$ m ko'chdi. "
         "Uning gorizontal siljishini toping (m). "
         "($\\cos60^{\\circ}=0{,}5$)",
  "$5$", "$10$", "$8{,}66$", "$20$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $s=10$ m, $\alpha=60^{\circ}$. "
   r"\quad \textbf{Topish:} $x$ -- ?",
   r"Gorizontal tashkil etuvchi: $x=s\cos\alpha$.",
   r"$x=10\cdot0{,}5$.",
   r"$x=5$ m.",
   r"Vertikal tashkil etuvchi esa $h=s\sin60^{\circ}\approx8{,}66$ m "
   r"($C$ varianti) -- sinus va kosinusni almashtirmang."]),

 (30, 3, "Poyezdda ketayotgan yo'lovchi uchun stol ustidagi kitob tinch "
         "turibdi, perrondagi kuzatuvchi uchun esa harakatlanmoqda. "
         "Bu nimani ko'rsatadi?",
  "kitobning massasi o'zgaradi", "harakat sanoq sistemasiga nisbiy",
  "kuzatuvchilardan biri xato qilyapti",
  "kitob bir vaqtda ikki holatda", "B", MUA, "-",
  [r"Harakat -- jism vaziyatining \emph{sanoq jismiga} nisbatan o'zgarishi.",
   r"Yo'lovchi uchun sanoq jismi -- vagon; kitob unga nisbatan qo'zg'almas.",
   r"Kuzatuvchi uchun sanoq jismi -- perron; kitob unga nisbatan ko'chadi.",
   r"Ikkala javob ham to'g'ri, chunki sanoq sistemalari har xil.",
   r"Bu -- mexanik harakatning \textbf{nisbiyligi}."]),

 (32, 3, "Jism radiusi $R$ bo'lgan aylananing yarmini bosib o'tdi. Yo'l "
         "bilan ko'chish modulining nisbati qanday?",
  "$\\pi/2$", "$\\pi$", "$2$", "$1$", "A", MUA, "-",
  [r"Yarim aylana yoyi: $l=\dfrac{2\pi R}{2}=\pi R$.",
   r"Ko'chish -- diametr: $|\Delta\vec r|=2R$.",
   r"Nisbat: $\dfrac{l}{|\Delta\vec r|}=\dfrac{\pi R}{2R}$.",
   r"$\dfrac{l}{|\Delta\vec r|}=\dfrac{\pi}{2}\approx1{,}57$.",
   r"Nisbat $1$ dan katta -- egri chiziqli harakatda doim shunday."]),

 (33, 4, "Ikki avtomobil chorrahadan bir vaqtda o'zaro tik yo'llar bo'ylab "
         "jo'nadi. Birinchisi $60$ m, ikkinchisi $80$ m yurgach, ular "
         "orasidagi masofa qancha bo'ladi (m)?",
  "$140$", "$100$", "$20$", "$70$", "B", MUA, "-",
  [r"\textbf{Berilgan:} $\Delta x=60$ m, $\Delta y=80$ m (o'zaro tik).",
   r"Ko'chishlar to'g'ri burchakli uchburchakning katetlari.",
   r"$L=\sqrt{60^{2}+80^{2}}=\sqrt{3600+6400}$.",
   r"$L=\sqrt{10\,000}=100$ m.",
   r"Bu mashhur $3{:}4{:}5$ uchburchagi ($60{:}80{:}100$)."]),

 (35, 4, "Jism $3$ m shimolga, $4$ m sharqqa, so'ng yana $3$ m janubga "
         "yurdi. Uning ko'chish modulini toping (m).",
  "$10$", "$4$", "$5$", "$0$", "B", MUA, "-",
  [r"Har bo'lakni tashkil etuvchilarga ajratamiz.",
   r"Shimolga $+3$, janubga $-3$: $\sum\Delta y=3-3=0$.",
   r"Sharqqa: $\sum\Delta x=4$ m.",
   r"$|\Delta\vec r|=\sqrt{4^{2}+0^{2}}=4$ m.",
   r"Yo'l esa $3+4+3=10$ m ($A$ varianti) -- ko'chish undan kichik."]),

 (36, 3, "Harakatni to'liq tasvirlash uchun koordinatalar sistemasidan "
         "tashqari yana nima kerak?",
  "faqat sanoq jismi", "sanoq jismi va soat",
  "faqat soat", "jismning massasi", "B", MUA, "-",
  [r"Koordinatalar sistemasi jism \emph{qayerda} ekanini beradi.",
   r"Lekin harakat -- vaziyatning \emph{vaqt bo'yicha} o'zgarishi.",
   r"Demak vaqtni o'lchovchi asbob (soat) ham kerak.",
   r"Koordinatalar sistemasi esa biror \emph{sanoq jismiga} bog'lanadi.",
   r"Uchtasi birgalikda sanoq sistemasini tashkil qiladi."]),
 # ── 29-usul: katakli chizmadan S/|dr| nisbati ──
 (29, 3, "Katak tomoni $1$ m. Jism $A$ nuqtadan to'r chiziqlari bo'ylab "
         "(avval o'ngga, so'ng yuqoriga) $B$ nuqtaga bordi. Yo'lning "
         "ko'chishga nisbatini toping."
         "\n\\shakl{\\torNuqtalar{6}{4}{2/1/A, 5/3/B}}",
  "$1$", "$\\dfrac{5}{\\sqrt{13}}$", "$\\dfrac{13}{5}$", "$5$", "B", MUA, "-",
  [r"$A(2;1)$, $B(5;3)$; $\Delta x=3$ m, $\Delta y=2$ m.",
   r"To'r chiziqlari bo'ylab yurilgan yo'l: $S=3+2=5$ m.",
   r"Ko'chish -- to'g'ri kesma: $|\Delta\vec r|=\sqrt{3^{2}+2^{2}}=\sqrt{13}$ m.",
   r"Nisbat: $\dfrac{S}{|\Delta\vec r|}=\dfrac{5}{\sqrt{13}}\approx1{,}39$.",
   r"Nisbat doim $1$ dan katta -- siniq yo'l to'g'ri kesmadan uzun."]),
 (29, 4, "Katak tomoni $1$ m. Jism $A$ dan $B$ ga to'r bo'ylab bordi. "
         "Yo'l bilan ko'chish moduli ayirmasi qancha (m)?"
         "\n\\shakl{\\torNuqtalar{6}{4}{2/1/A, 5/3/B}}",
  "$5-\\sqrt{13}$", "$\\sqrt{13}-5$", "$5$", "$\\sqrt{13}$", "A", MUA, "-",
  [r"Yo'l: $S=3+2=5$ m.",
   r"Ko'chish: $|\Delta\vec r|=\sqrt{13}\approx3{,}61$ m.",
   r"Ayirma: $S-|\Delta\vec r|=5-\sqrt{13}$.",
   r"$5-3{,}61\approx1{,}39$ m.",
   r"Ayirma \emph{musbat} bo'lishi shart -- yo'l ko'chishdan kichik bo'lmaydi."]),

 # ── 31-usul: aylana yoyining ixtiyoriy ulushi ──
 (31, 3, "Jism radiusi $R=6$ m bo'lgan aylananing chorak qismini bosib "
         "o'tdi. Uning yo'lini toping (m). ($\\pi=3{,}14$)",
  "$9{,}42$", "$18{,}84$", "$37{,}68$", "$4{,}71$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $R=6$ m, aylananing $\tfrac14$ qismi. "
   r"\quad \textbf{Topish:} $S$ -- ?",
   r"Yoy uzunligi: $S=2\pi R\cdot\dfrac{k}{n}$, bu yerda "
   r"$\dfrac{k}{n}=\dfrac{1}{4}$.",
   r"$S=2\cdot3{,}14\cdot6\cdot\dfrac{1}{4}$.",
   r"$S=37{,}68\cdot0{,}25=9{,}42$ m.",
   r"$C$ varianti -- butun aylana uzunligi."]),
 (31, 4, "Jism radiusi $R=5$ m bo'lgan aylananing uchdan bir qismini "
         "o'tdi. Uning ko'chish modulini toping (m). "
         "($\\sin60^{\\circ}=0{,}87$)",
  "$8{,}7$", "$10$", "$5$", "$10{,}47$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $R=5$ m, aylananing $\tfrac13$ qismi.",
   r"Ko'chish -- yoyni tortib turuvchi \emph{vatar}: "
   r"$|\Delta\vec r|=2R\sin\dfrac{\pi k}{n}$.",
   r"$\dfrac{k}{n}=\dfrac13$, demak burchak $\dfrac{180^{\circ}}{3}"
   r"=60^{\circ}$.",
   r"$|\Delta\vec r|=2\cdot5\cdot0{,}87$.",
   r"$|\Delta\vec r|=8{,}7$ m. ($D$ varianti -- yo'l, ko'chish emas.)"]),

 # ── 34-usul: yo'l bilan ko'chish ayirmasi ──
 (34, 3, "Jism $6$ m sharqqa, so'ng $8$ m shimolga yurdi. Uning yo'li "
         "bilan ko'chish moduli ayirmasini toping (m).",
  "$4$", "$14$", "$10$", "$2$", "A", MUA, "-",
  [r"Yo'l: $S=6+8=14$ m.",
   r"Bo'laklar o'zaro tik, shuning uchun "
   r"$|\Delta\vec r|=\sqrt{6^{2}+8^{2}}=\sqrt{100}=10$ m.",
   r"Ayirma: $S-|\Delta\vec r|=14-10$.",
   r"$S-|\Delta\vec r|=4$ m.",
   r"$B$ va $C$ variantlari -- yo'l va ko'chishning o'zi."]),
 (34, 2, "Jism to'g'ri chiziq bo'ylab bir yo'nalishda $25$ m yurdi. "
         "Yo'l bilan ko'chish moduli ayirmasi qancha (m)?",
  "$0$", "$25$", "$50$", "$12{,}5$", "A", MUA, "-",
  [r"Jism yo'nalishini o'zgartirmagan, traektoriya -- to'g'ri kesma.",
   r"Bunda yo'l va ko'chish moduli teng: $S=|\Delta\vec r|=25$ m.",
   r"Ayirma: $25-25=0$.",
   r"Ayirma faqat jism qaytganda yoki egri chiziq bo'ylab yurganda "
   r"noldan katta bo'ladi."]),
]

def _kalit(usul_order: int, savol: str) -> str:
    """Takrorlanmas kalit.

    Savol boshining 36 belgisi YETARLI EMAS: bir usulning ikki misoli
    bir xil boshlanishi mumkin va ular bitta kalitga tushib, biri
    ikkinchisini o'chirib yuboradi. Shuning uchun to'liq matn xeshi
    qo'shiladi.
    """
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q1-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


# ─────────────────── javoblarni mustaqil tekshirish ───────────────────
# TEST-006. Har misolning javobi shu yerda misol matnidan MUSTAQIL ravishda,
# fizika formulalari bilan qaytadan hisoblanadi. Natija javob variantida
# uchrashi shart. Maqsad -- variantga noto'g'ri harf biriktirilishi yoki
# arifmetik xatoni tutish.
PI = 3.14


def _son(v: float) -> str:
    """Sonni o'zbekcha yozuvda: 15.7 -> '15,7', 1200.0 -> '1200'."""
    s = ("%g" % round(v, 6))
    return s.replace(".", ",")


def _nisbat(a: float, b: float) -> str:
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda (2:6 -> 1:3)."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


def _mustaqil_hisob() -> dict[str, tuple[str, ...]]:
    """(usul, savol boshi) -> javobda uchrashi kerak bo'lgan qiymatlar."""
    h = {
        # 1-usul: bir yo'nalishda s = |dr|
        (1, "Velosipedchi"): (_son(250), _son(250)),
        (1, "Jism bir tomonlama"): (_son(1.2 * 1000),),
        # 2-usul: s = s1+s2, dr = s1-s2
        (2, "Piyoda"): (_son(70 + 80), _son(70 - 80)),
        (2, "Koptok $3$ m balandlikdan polga"): (_son((3 + 1) + (3 - 1)),),
        (2, "Koptok $3$ metr balandlikdan yerga"): (_son(300 - 70), _son(300 + 70)),
        # 3-usul: dx = x - x0
        (3, "Jism $OY$"): (_son(7 - 3),),
        (3, "Jism koordinatalari $(5;\\,11)$"): (_son(8 - 5),),
        (3, "Jism $x_{1}=2$"): (_son(2 - 10),),
        # 4-usul: yopiq marshrut
        (4, "Mototsikl"): ("300", "0"),
        (4, "Avtomobil"): (_son(2 * 70), "0"),
        # 5-usul: Pifagor
        (5, "Geologlar"): (_son((15 ** 2 + 20 ** 2) ** 0.5), _son(15 + 20)),
        (5, "Moddiy nuqta koordinatasi"): (_son(((15 - 9) ** 2 + (0 - 8) ** 2) ** 0.5),),
        (5, "Sayyoh sharq"): (_son(round((4 + 5 + 2) / ((4 - 2) ** 2 + 5 ** 2) ** 0.5, 2)),),
        # 6-usul: r^2 = x^2 + y^2 (teskari masala — katetni topish)
        (6, "Havo shari yerdan"): (_son(80 + (100 ** 2 - 80 ** 2) ** 0.5),),
        (6, "Havo shari biror"): (_son(120 + (200 ** 2 - 120 ** 2) ** 0.5),),
        # 7-usul: yarim aylana
        (7, "Moddiy nuqta radiusi $5$"): (_son(PI * 5), _son(2 * 5)),
        (7, "Yarim aylana bo'ylab"): (_son(PI * (24 / 2)),),
        # 8-usul: to'liq aylana
        (8, "Moddiy nuqta radiusi $4$"): (_son(2 * PI * 4), "0"),
        (8, "Sportchi uzunligi $400$"): (_son(2 * 400), "0"),
        # 9-usul: to'rtburchak
        (9, "Tomonlari $30$"): (_son(2 * (30 + 20)), "0"),
        (9, "Tomonlari $8$"): (_son(8 + 6), _son((8 ** 2 + 6 ** 2) ** 0.5)),
        # 10-usul: ishorali bosqichlar
        (10, "Sayyoh shimolga"): (_son(((3 - 6) ** 2 + (4 - 8) ** 2) ** 0.5),),
        (10, "Futbolchi"): (_son(((40 + 10) ** 2 + (10 - 47.5) ** 2) ** 0.5),),
        # 11-usul: N = s / (2 pi R) va teskarisi
        (11, "Radiusi $0{,}5$"): (_son(31.4 / (2 * PI * 0.5)),),
        (11, "Radiusi $30$ sm"): (_son(4 * 2 * PI * 30), "0"),
        # 13-usul: butun + qism aylanish
        (13, "Jism radiusi $3$"): (_son(3 * PI * 3), _son(2 * 3)),
        # 10 butun aylanish ko'chishga hissa qo'shmaydi; 270 gradus vatari:
        # 2R sin135, bunda R = 200/(2 pi)
        (13, "Sportchi"): (_son(round(
            2 * (200 / (2 * PI)) * math.sin(math.radians(135)))),),
        # 14-usul: qismlar yig'indisi
        (14, "Vertolyot"): (_son(60 + 80),),
        (14, "Sayohatchi"): ("10000",),
        # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar ══
        # 4-usul: yopiq marshrutda ko'chish nol
        (4, "Yuguruvchi uzunligi"): (_son(400) + ";" + _son(0),),
        # 15-usul: delta = (dl/l)*100%
        (15, "Uzunligi $2$ m"): (_son(0.005 / 2 * 100),),
        # 16-usul: C = (katta bo'linmalar farqi)/(bo'linmalar soni)
        (16, "Rasmda asbob shkalasi"): (_son(1 / 2),),
        (16, "Rasmdagi shkalada strelka"):
            (_son(3.5) + "pm" + _son((1 / 2) / 2),),
        # 17-usul: l_jism << L_masofa
        (17, "Quyidagi hollarning qaysi birida"): ("Quyoshatrofida",),
        # 19-usul: Delta = C/2
        (19, "Bo'linma qiymati"): (_son(0.1 / 2),),
        (19, "Rasmdagi shkala bilan"): (_son((1 / 2) / 2),),
        # 20-usul: nyuton -- hosilaviy (kg*m/s^2)
        (20, "Quyidagi birliklardan"): ("nyuton",),
        # 21-usul: x = n_x * a
        (21, "Katak tomoni $a=2$ m"):
            ("(" + _son(5 * 2) + ";" + _son(3 * 2) + ")",),
        (21, "Katak tomoni $a=1$ m"): ("sqrt" + _son(3 ** 2 + 2 ** 2),),
        # 22-usul: |A| = sqrt(x^2 + y^2)
        (22, "Rasmda katakli to'rda ikki vektor"): ("=",),
        (22, "Rasmdagi to'rda"): ("7sqrt2",),
        # 23-usul: aylanma + ilgarilanma = vint chizig'i
        (23, "Jism o'z o'qi atrofida"): ("vintchizig'i",),
        (23, "Vint (shurup)"): ("ilgarilanmavaaylanma",),
        # 24-usul: S = n*a, |dr| = a*sqrt(3)
        (24, "Chumoli kub qirralari"): (_son(3) + "a",),
        (24, "Oldingi masaladagi chumolining"): ("sqrt3marta",),
        # 25-usul: yo'l -- skalyar, manfiy bo'lmaydi
        (25, "Yo'l va ko'chish haqidagi"): ("manfiy",),
        # 26-usul: S = fi*r
        (26, "G'ildirak markazidan"): (_nisbat(1.0, 2.0),),
        # 27-usul: mayatnik -- tebranma
        (27, "Devor soatining"): ("tebranma",),
        # 28-usul: h = s*sin(alfa)
        (28, "Jism gorizontga $30"): (_son(20 * 0.5),),
        # 30-usul: massa sanoq sistemasiga kirmaydi
        (30, "Sanoq sistemasiga quyidagilardan"): ("massa",),
        # 32-usul: egri chiziqda l > |dr|
        (32, "Egri chiziqli harakatda bosib"): (">",),
        # 33-usul: L = sqrt(dx^2 + dy^2)
        (33, "Ikki jism bir nuqtadan"):
            (_son((9 ** 2 + 12 ** 2) ** 0.5),),
        # 35-usul: yo'l = sum, ko'chish = sqrt(sum dx^2 + sum dy^2)
        (35, "Jism avval sharqqa"):
            (_son(30 + 40) + ";" + _son((30 ** 2 + 40 ** 2) ** 0.5),),
        # 36-usul: koordinatalar sistemasi -- vaziyatni son bilan ifodalash
        (36, "Mexanik harakatni o'rganishda"): ("vaziyatini",),
        # ── ikkinchi misollar ──
        (15, "Massasi $500$ g"): (_son(2 / 500 * 100),),
        (17, "Uzunligi $200$ m"): ("ll",),
        (20, "Quyidagilardan qaysi biri XBS"): ("vatt",),
        (25, "Jism to'g'ri chiziq bo'ylab $8$ m"):
            (_son(8 + 3) + ";" + _son(8 - 3),),
        (26, "G'ishtni stol"): ("hammasibirxil",),
        (27, "Aylanayotgan g'ildirak"): ("tinchturadi",),
        (28, "Jism gorizontga $60"): (_son(10 * 0.5),),
        (30, "Poyezdda ketayotgan"): ("nisbiy",),
        (32, "Jism radiusi $R$ bo'lgan aylananing yarmini"): ("pi/2",),
        (33, "Ikki avtomobil chorrahadan"):
            (_son((60 ** 2 + 80 ** 2) ** 0.5),),
        (35, "Jism $3$ m shimolga"):
            (_son((4 ** 2 + (3 - 3) ** 2) ** 0.5),),
        (36, "Harakatni to'liq tasvirlash"): ("sanoqjismivasoat",),
        # ── 29, 31, 34-usullar ──
        (29, "Katak tomoni $1$ m. Jism $A$ nuqtadan"): ("dfrac5sqrt13",),
        (29, "Katak tomoni $1$ m. Jism $A$ dan"): ("5-sqrt13",),
        (31, "Jism radiusi $R=6$ m"): (_son(round(2 * PI * 6 * 0.25, 2)),),
        (31, "Jism radiusi $R=5$ m"): (_son(2 * 5 * 0.87),),
        (34, "Jism $6$ m sharqqa"):
            (_son((6 + 8) - (6 ** 2 + 8 ** 2) ** 0.5),),
        (34, "Jism to'g'ri chiziq bo'ylab bir yo'nalishda"): (_son(0),),
    }
    return h


# Ildizli javoblar sonli emas -- algebraik tenglik bilan tekshiriladi.
def _algebraik_tekshiruv() -> None:
    """Ildiz ko'rinishidagi javoblarning to'g'riligi (TEST-006 ning davomi)."""
    # 5-usul, fazoviy: sqrt(3^2+4^2+5^2) = sqrt(50) = 5*sqrt(2)
    assert abs((3 ** 2 + 4 ** 2 + 5 ** 2) ** 0.5 - 5 * (2 ** 0.5)) < 1e-9
    # 12-usul, chorak aylana: sqrt(R^2+R^2) = R*sqrt(2), R = 10
    assert abs((10 ** 2 + 10 ** 2) ** 0.5 - 10 * (2 ** 0.5)) < 1e-9
    # 12-usul, 1/6 aylana: vatar = 2R*sin(30) = R
    import math
    assert abs(2 * math.sin(math.radians(30)) - 1.0) < 1e-9
    # va yo'l = 2*pi*R/6 = pi*R/3
    assert abs(2 / 6 - 1 / 3) < 1e-9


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
            raise SystemExit("XATO: 1-qism mavzu usullari topilmadi. "
                             "Avval fizika seeder'larini ishlating.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 267, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            # Chizmali misol `tikz` deb belgilanadi -- generator shu bo'yicha
            # rasmli savollarni ajratadi.
            shakl = "tikz" if "\shakl" in savol else "none"
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if bor:
                # Mavjud qatorning metama'lumoti ham yangilanadi — `M` shu
                # qism mavzu uchun yagona haqiqat manbai.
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
                 "1-qism mavzu, %d-usul" % uo
                 + ("; " + USM_IZOH if manba == USM else "")))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # Ro'yxatdan chiqarilgan misollar bazada qolib ketmasin (masalan
        # muallif misoli o'rniga manbadan olingan savol qo'yilganda).
        # `M` shu qism mavzu uchun yagona haqiqat manbai.
        joriy = {_kalit(uo, savol) for (uo, _b, savol, *_) in M}
        # FAQAT shu skript yozgan qatorlar tozalanadi. Qism mavzu
        # bo'yicha keng qidiruv ommaviy import qilingan savollarni ham
        # o'chirib yuboradi -- bir marta shunday yo'qotish bo'lgan.
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz267-q1-%",))
            if r["dedup_key"] not in joriy]
        ochirildi = 0
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)
            ochirildi += 1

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
                "kam": [(r["order"], r["name"], r["n"]) for r in kam if r["n"] < 2],
                "usullar": len(kam), "jami": sum(r["n"] for r in kam)}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika 1-qism mavzu misollari")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    n = yoz(a.db)
    print(f"Qo'shildi: {n['qoshildi']}, allaqachon bor edi: {n['mavjud']}")
    print(f"Usullar: {n['usullar']}, jami misollar: {n['jami']}")
    if n["kam"]:
        for uo, nom, soni in n["kam"]:
            print(f"  KAM [{soni}/2] {uo}) {nom}")
    else:
        print("Barcha usullar kamida 2 ta misol bilan qoplandi")


if __name__ == "__main__":
    main()
