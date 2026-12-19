# -*- coding: utf-8 -*-
"""Fizika 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Harakatning nisbiyligi. Tezliklarni klassik qo'shish"
(topic 267 / subtopic source_id 10003) -- 14 usul.

MANBA USTUVORLIGI:
  1. `1.3. Harakatning nisbiyligi.docx` (Ruziyev) + kalit -- 25 savol,
     24 tasining kaliti mustaqil hisob bilan tasdiqlandi (14-savolniki xato)
  2. Innova to'plam 2023 -- vertolyot/shamol masalasi
  3. Muallif -- manbada topilmagan turlar (eskalator, qarshi shamol,
     yomg'ir tomchisi, burchak ostida suzish)

Barcha manba javoblari MUSTAQIL qayta hisoblab tekshirilgan.

KELISHUV: g = 10 m/s^2. O'lchov birligi yakuniy javob va variantlarda.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism3_bazaga_qosh.py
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

QISM_SOURCE_ID = 10003

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

RUZ = "Ruziyev A. - Mavzulashtirilgan testlar, 1.3 Harakatning nisbiyligi"
INN = "Innova to'plam 2023 - Harakatning nisbiyligi. Natijaviy tezlik"
MUA = "Muallif - Excel kanonik shabloni asosida"

TUR = {RUZ: "qollanma", INN: "kitob", MUA: "muallif"}

CHIQARILGAN = {
    14: "manba kalitida xato: 2L = 40·0,2 = 8 m => L = 4 m (D), kalitda B",
    4: "kosinuslar teoremasi (120 gradus) - qism mavzu doirasidan tashqarida",
    5: "kosinuslar teoremasi (60 gradus)",
    8: "rasmli + kosinuslar teoremasi", 9: "rasmli + kosinuslar teoremasi",
    10: "rasmli (aravachalar sxemasi)", 11: "rasmli (aravachalar sxemasi)",
    12: "2-qism mavzu materiali (poyezd ko'prikdan o'tishi)",
    17: "2-qism mavzu materiali (poyezd ko'prikdan o'tishi)",
}


def _ber(*juftlar):
    """"Berilgan / Topish" bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"	extbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad 	extbf{Topish:} " + topish + r" -- ?")
# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: oqim bo'yicha suzishda tezlikni topish ══
 (1, 2, "Qayiq suvga nisbatan $15$ m/s tezlik bilan harakat qilmoqda. Agar "
        "daryoning oqim tezligi $9$ km/soat ga teng bo'lsa, qayiqning oqim "
        "bo'yicha va oqimga qarshi tezliklarini toping (m/s).",
  "$17{,}5$; $15$", "$17{,}5$; $12{,}5$", "$15$; $12{,}5$",
  "$17{,}5$; $13{,}5$", "B", RUZ, "-",
  [r"Oqim tezligini SI ga keltiramiz: $\dfrac{9}{3{,}6}=2{,}5$ m/s.",
   r"Oqim bo'yicha tezliklar qo'shiladi: $v_{1}=15+2{,}5=17{,}5$ m/s.",
   r"Oqimga qarshi ayiriladi: $v_{2}=15-2{,}5=12{,}5$ m/s.",
   r"Javob: $17{,}5$ m/s va $12{,}5$ m/s.",
   r"Tekshirish: ikkalasining o'rtachasi $15$ m/s -- qayiqning "
   r"suvga nisbatan tezligi."]),
 (1, 3, "Teploxodning daryo oqimi bo'yicha tezligi $21$ km/soat, oqimga "
        "qarshi tezligi $17$ km/soat. Teploxodning suvga nisbatan tezligi "
        "va daryo oqimining tezligini toping (km/soat).",
  "$19$; $2$", "$15{,}5$; $18$", "$20$; $5$", "$15$; $2{,}5$", "A", RUZ, "-",
  [r"Belgilaymiz: $v$ -- suvga nisbatan tezlik, $u$ -- oqim tezligi.",
   r"$v+u=21$ \quad va \quad $v-u=17$.",
   r"Qo'shsak: $2v=38 \Rightarrow v=19$ km/soat.",
   r"Ayirsak: $2u=4 \Rightarrow u=2$ km/soat.",
   r"Tekshirish: $19+2=21$, \ $19-2=17$ -- to'g'ri."]),

 # ══ 2-usul: oqimga qarshi suzishda tezlikni topish ══
 (2, 2, "Katerning tinch suvdagi tezligi $8$ m/s, daryo oqimining tezligi "
        "$3$ m/s. Kater oqimga qarshi $50$ m masofani qancha vaqtda "
        "bosib o'tadi (s)?",
  "$5$", "$10$", "$6{,}25$", "$25$", "B", MUA, "-",
  [r"Oqimga qarshi harakatda oqim tezligi ayiriladi.",
   r"$v_{2}=8-3=5$ m/s.",
   r"$t=\dfrac{S}{v_{2}}=\dfrac{50}{5}$.",
   r"$t=10$ s.",
   r"Solishtirish: oqim bo'yicha $\dfrac{50}{11}\approx4{,}5$ s bo'lardi."]),
 (2, 4, "Qayiq daryo bo'yidagi ikki punkt orasini oqim bo'yicha $3$ soatda, "
        "sol esa $12$ soatda bosib o'tadi. Qayiq shu masofani oqimga qarshi "
        "qancha vaqtda o'tadi (soat)?",
  "$4{,}4$", "$7$", "$5$", "$6$", "D", RUZ, "-",
  [r"Sol o'z dvigatelisiz -- u faqat oqim tezligida suzadi: "
   r"$u=\dfrac{S}{12}$.",
   r"Oqim bo'yicha: $v+u=\dfrac{S}{3}$.",
   r"Bundan $v=\dfrac{S}{3}-\dfrac{S}{12}=\dfrac{4S-S}{12}=\dfrac{S}{4}$.",
   r"Oqimga qarshi: $v-u=\dfrac{S}{4}-\dfrac{S}{12}=\dfrac{3S-S}{12}"
   r"=\dfrac{S}{6}$.",
   r"$t=\dfrac{S}{S/6}=6$ soat."]),

 # ══ 3-usul: bir tomonga ketayotgan jismlarning nisbiy tezligi ══
 (3, 1, "Ikkita moddiy nuqta $5$ m/s va $6$ m/s tezlik bilan "
        "harakatlanmoqda. Ularning tezlik vektorlari orasidagi burchak "
        "$0^{\\circ}$ ni tashkil etadi. Nuqtalarning nisbiy tezligini "
        "toping (m/s).",
  "$10$", "$11$", "$3$", "$1$", "D", RUZ, "-",
  [r"$0^{\circ}$ burchak -- ikkala nuqta bir tomonga harakatlanmoqda.",
   r"Bir tomonga harakatda nisbiy tezlik ayirmaga teng.",
   r"$v_{\text{nisb}}=|6-5|$.",
   r"$v_{\text{nisb}}=1$ m/s.",
   r"Ya'ni tezroq nuqta sekinroqdan sekundiga $1$ m uzoqlashadi."]),
 (3, 4, "Uzunligi $630$ m, tezligi $48{,}6$ km/soat bo'lgan yuk poyezdi va "
        "uzunligi $120$ m, tezligi $102{,}6$ km/soat bo'lgan elektropoyezd "
        "parallel yo'llarda bir yo'nalishda harakatlanmoqda. Elektropoyezd "
        "yuk poyezdini necha sekundda quvib o'tadi?",
  "$25$", "$50$", "$60$", "$40$", "B", RUZ, "-",
  [r"Tezliklarni SI ga keltiramiz: $\dfrac{48{,}6}{3{,}6}=13{,}5$ m/s, "
   r"\ $\dfrac{102{,}6}{3{,}6}=28{,}5$ m/s.",
   r"Bir yo'nalishda nisbiy tezlik -- ayirma: "
   r"$v_{\text{nisb}}=28{,}5-13{,}5=15$ m/s.",
   r"To'liq quvib o'tish uchun ikkala uzunlik yig'indisicha nisbiy "
   r"ko'chish kerak: $630+120=750$ m.",
   r"$t=\dfrac{750}{15}$.",
   r"$t=50$ s."]),
 (3, 4, "$200$ m uzunlikdagi poyezd parallel yo'lda $9$ km/soat tezlikda "
        "ketayotgan velosipedchini $10$ sekundda quvib o'tdi. Poyezdning "
        "tezligini toping (m/s).",
  "$15$", "$17{,}5$", "$22{,}5$", "$30$", "C", RUZ, "-",
  [r"Velosipedchi tezligi: $\dfrac{9}{3{,}6}=2{,}5$ m/s.",
   r"Velosipedchi -- nuqta, shuning uchun nisbiy ko'chish faqat poyezd "
   r"uzunligiga teng.",
   r"$v_{\text{nisb}}=\dfrac{200}{10}=20$ m/s.",
   r"Bir yo'nalishda: $v_{\text{nisb}}=v_{p}-v_{v}$.",
   r"$v_{p}=20+2{,}5=22{,}5$ m/s."]),

 # ══ 4-usul: qarama-qarshi jismlarning yaqinlashish tezligi ══
 (4, 2, "Ikkita moddiy nuqta $5$ m/s va $6$ m/s tezlik bilan "
        "harakatlanmoqda. Ularning tezlik vektorlari orasidagi burchak "
        "$180^{\\circ}$ ni tashkil etadi. Nuqtalarning nisbiy tezligini "
        "toping (m/s).",
  "$10$", "$11$", "$3$", "$1$", "B", RUZ, "-",
  [r"$180^{\circ}$ burchak -- nuqtalar qarama-qarshi harakatlanmoqda.",
   r"Qarama-qarshi harakatda nisbiy tezlik yig'indiga teng.",
   r"$v_{\text{nisb}}=5+6$.",
   r"$v_{\text{nisb}}=11$ m/s.",
   r"Solishtiring: bir tomonga bo'lganda atigi $1$ m/s edi."]),
 (4, 4, "Ikki poyezd bir-biriga tomon $72$ km/soat va $54$ km/soat tezlik "
        "bilan harakatlanmoqda. Birinchi poyezddagi kishi ikkinchi poyezd "
        "uning yonidan $14$ s davomida o'tganini aniqladi. Ikkinchi "
        "poyezdning uzunligini toping (m).",
  "$710$", "$750$", "$630$", "$490$", "D", RUZ, "-",
  [r"Tezliklar: $\dfrac{72}{3{,}6}=20$ m/s, \ $\dfrac{54}{3{,}6}=15$ m/s.",
   r"Qarama-qarshi harakat: $v_{\text{nisb}}=20+15=35$ m/s.",
   r"Kishi -- nuqta, shuning uchun nisbiy ko'chish ikkinchi poyezd "
   r"uzunligiga teng.",
   r"$L=v_{\text{nisb}}\cdot t=35\cdot14$.",
   r"$L=490$ m."]),
 (4, 4, "Poyezdning uzunligi $450$ m. U parallel yo'lda $9$ km/soat tezlik "
        "bilan qarama-qarshi kelayotgan velosipedchi yonidan $50$ s da "
        "o'tib bo'ladi. Poyezdning tezligini toping (m/s).",
  "$7{,}5$", "$5{,}5$", "$4{,}5$", "$6{,}5$", "D", RUZ, "-",
  [r"Velosipedchi tezligi: $\dfrac{9}{3{,}6}=2{,}5$ m/s.",
   r"Nisbiy tezlik: $v_{\text{nisb}}=\dfrac{450}{50}=9$ m/s.",
   r"Qarama-qarshi harakatda $v_{\text{nisb}}=v_{p}+v_{v}$.",
   r"$9=v_{p}+2{,}5$.",
   r"$v_{p}=6{,}5$ m/s."]),

 # ══ 5-usul: daryoni ko'ndalang kesishda natijaviy tezlik ══
 (5, 3, "Tokarlik dastgohi keskichining bo'ylama tezligi $12$ sm/min, "
        "ko'ndalang tezligi $5$ sm/min. Dastgoh korpusiga bog'langan sanoq "
        "sistemasida keskichning tezligini toping (sm/min).",
  "$1$", "$5$", "$6$", "$13$", "D", RUZ, "-",
  [r"Bo'ylama va ko'ndalang yo'nalishlar o'zaro perpendikulyar.",
   r"Natijaviy tezlik -- vektorlar yig'indisi, Pifagor teoremasi bilan.",
   r"$v=\sqrt{12^{2}+5^{2}}=\sqrt{144+25}$.",
   r"$v=\sqrt{169}=13$ sm/min.",
   r"$5$, $12$, $13$ -- Pifagor uchligi."]),
 (5, 4, "Ikkita jism bir nuqtadan o'zaro tik yo'nalishlarda $6$ m/s va "
        "$8$ m/s tezliklar bilan harakat boshladi. Necha sekunddan keyin "
        "ular orasidagi masofa $1$ km ni tashkil etadi?",
  "$200$", "$150$", "$100$", "$10$", "C", RUZ, "-",
  [r"Tezliklar perpendikulyar, shuning uchun ular bir-biridan "
   r"uzoqlashish tezligi Pifagor bilan topiladi.",
   r"$v_{\text{nisb}}=\sqrt{6^{2}+8^{2}}=\sqrt{100}=10$ m/s.",
   r"Masofa: $1$ km $=1000$ m.",
   r"$t=\dfrac{1000}{10}$.",
   r"$t=100$ s."]),

 # ══ 6-usul: daryoni eng qisqa vaqtda kesib o'tish ══
 (6, 3, "Qayiq kengligi $250$ m bo'lgan daryoni oqimga tik yo'nalishda "
        "$10$ m/s tezlikda suzib o'tmoqda. Oqim tezligi $9$ km/soat. "
        "Qayiq daryoni qancha vaqtda kesib o'tadi va oqim uni necha metrga "
        "surib ketadi?\n"
        "\\shakl{\\daryo{6}{5}{4}}",
  "$25$ s; $62{,}5$ m", "$25$ s; $60$ m", "$30$ s; $50$ m",
  "$20$ s; $10$ m", "A", RUZ, "-",
  [r"Qayiq burni qirg'oqqa tik qaratilgan -- oqim uning ko'ndalang "
   r"tezligiga ta'sir qilmaydi.",
   r"$t=\dfrac{d}{v_{q}}=\dfrac{250}{10}=25$ s.",
   r"Oqim tezligi: $\dfrac{9}{3{,}6}=2{,}5$ m/s.",
   r"Shu vaqt ichida oqim qayiqni oqim bo'ylab suradi: "
   r"$y=u\cdot t=2{,}5\cdot25$.",
   r"$y=62{,}5$ m."]),
 (6, 3, "Daryoning kengligi $180$ m, qayiqning suvga nisbatan tezligi "
        "$6$ m/s. Qayiq burnini qirg'oqqa tik qaratib suzsa, daryoni "
        "necha sekundda kesib o'tadi?",
  "$30$", "$36$", "$25$", "$18$", "A", MUA, "-",
  [r"Qayiq tik suzganda oqim ko'ndalang tezlikka ta'sir qilmaydi.",
   r"Shuning uchun kesib o'tish vaqti oqimga umuman bog'liq emas.",
   r"$t=\dfrac{d}{v_{q}}=\dfrac{180}{6}$.",
   r"$t=30$ s.",
   r"Bu -- daryoni kesib o'tishning \emph{eng qisqa} vaqti."]),

 # ══ 7-usul: eskalatorda odamning harakati ══
 (7, 3, "Eskalator qimirlamay turganda odam undan $60$ s da ko'tariladi. "
        "Odam qimirlamay tursa, eskalator uni $30$ s da ko'taradi. Odam "
        "yurayotgan eskalatorda ketsa, necha sekundda ko'tariladi?",
  "$90$", "$45$", "$20$", "$15$", "C", MUA, "-",
  [r"Tezliklar qo'shiladi, shuning uchun ish unumlari ham qo'shiladi.",
   r"$\dfrac{1}{t}=\dfrac{1}{t_{1}}+\dfrac{1}{t_{2}}"
   r"=\dfrac{1}{60}+\dfrac{1}{30}$.",
   r"$\dfrac{1}{t}=\dfrac{1}{60}+\dfrac{2}{60}=\dfrac{3}{60}"
   r"=\dfrac{1}{20}$.",
   r"$t=20$ s.",
   r"Tekshirish: natija ikkala vaqtdan ham kichik bo'lishi kerak -- "
   r"$20<30$ va $20<60$."]),
 (7, 4, "Transportyor lentasi $2$ m/s tezlik bilan harakatlanmoqda. "
        "Uning ustida odam lentaga nisbatan $1{,}5$ m/s tezlik bilan "
        "lenta harakatiga qarshi yurmoqda. Odamning yerga nisbatan "
        "tezligi qanday (m/s)?",
  "$3{,}5$", "$0{,}5$", "$2$", "$1{,}5$", "B", MUA, "-",
  [r"Yerga nisbatan tezlik -- lenta tezligi va odam tezligining "
   r"vektor yig'indisi.",
   r"Yo'nalishlar qarama-qarshi, shuning uchun ayiriladi.",
   r"$v=2-1{,}5$.",
   r"$v=0{,}5$ m/s.",
   r"Odam baribir lenta yo'nalishida siljiydi, lekin sekin."]),

 # ══ 8-usul: shamol bo'yicha uchishda yerga nisbatan tezlik ══
 (8, 2, "Samolyotning havoga nisbatan tezligi $200$ m/s. Orqadan $25$ m/s "
        "tezlik bilan shamol esmoqda. Samolyotning yerga nisbatan "
        "tezligini toping (m/s).",
  "$175$", "$225$", "$200$", "$25$", "B", MUA, "-",
  [r"Shamol samolyot bilan bir yo'nalishda esmoqda.",
   r"Yerga nisbatan tezlik -- ikkalasining yig'indisi.",
   r"$v=v_{s}+v_{sh}=200+25$.",
   r"$v=225$ m/s.",
   r"Shuning uchun shamol bo'yicha uchish tezroq bo'ladi."]),
 (8, 3, "Vertolyot $24$ m/s tezlik bilan shimol tomon uchmoqda. G'arb "
        "tomondan $10$ m/s tezlik bilan shamol essa, vertolyot yerga "
        "nisbatan qanday tezlik bilan uchadi (m/s)?",
  "$14$", "$26$", "$24$", "$34$", "B", INN, "12",
  [r"Shimol va g'arb yo'nalishlari o'zaro perpendikulyar.",
   r"Natijaviy tezlik Pifagor teoremasi bilan topiladi.",
   r"$v=\sqrt{24^{2}+10^{2}}=\sqrt{576+100}$.",
   r"$v=\sqrt{676}=26$ m/s.",
   r"($A$ va $D$ variantlari -- tezliklarni oddiy ayirish/qo'shish "
   r"xatosi; ular faqat bir chiziqda bo'lganda to'g'ri bo'lardi.)"]),

 # ══ 9-usul: qarshi shamolda yerga nisbatan tezlik ══
 (9, 2, "Samolyotning havoga nisbatan tezligi $180$ m/s. Unga qarshi "
        "$20$ m/s tezlik bilan shamol esmoqda. Samolyotning yerga "
        "nisbatan tezligini toping (m/s).",
  "$200$", "$160$", "$180$", "$20$", "B", MUA, "-",
  [r"Shamol samolyotga qarshi esmoqda -- yo'nalishlar qarama-qarshi.",
   r"Yerga nisbatan tezlik uchun ayiriladi.",
   r"$v=v_{s}-v_{sh}=180-20$.",
   r"$v=160$ m/s.",
   r"Qarshi shamolda uchish sekinroq va ko'proq yoqilg'i talab qiladi."]),
 (9, 4, "Samolyot $A$ va $B$ shaharlar orasidagi $1800$ km masofani "
        "qarshi shamolda $2$ soatda uchib o'tdi. Samolyotning havoga "
        "nisbatan tezligi $260$ m/s bo'lsa, shamol tezligini toping (m/s).",
  "$10$", "$20$", "$30$", "$40$", "A", MUA, "-",
  [r"Yerga nisbatan tezlikni topamiz: $1800$ km $=1\,800\,000$ m, "
   r"$2$ soat $=7200$ s.",
   r"$v_{\text{yer}}=\dfrac{1800000}{7200}=250$ m/s.",
   r"Qarshi shamolda $v_{\text{yer}}=v_{s}-v_{sh}$.",
   r"$250=260-v_{sh}$.",
   r"$v_{sh}=10$ m/s."]),

 # ══ 10-usul: qarama-qarshi yaqinlashishda uchrashish vaqti ══
 (10, 4, "Daryo bo'yida $A$ va $B$ shaharlar joylashgan, orasidagi masofa "
         "$1$ km. Bir vaqtda $A$ dan sol, $B$ dan kater jo'nadi. Oqim "
         "tezligi $5$ m/s, katerning suvga nisbatan tezligi $20$ m/s "
         "bo'lsa, ular qancha vaqtdan keyin uchrashadi (s)?",
  "$80$", "$40$", "$50$", "$100$", "C", RUZ, "-",
  [r"Sol oqim tezligida suzadi: $v_{\text{sol}}=5$ m/s ($A$ dan $B$ tomon).",
   r"Kater $B$ dan $A$ tomon, ya'ni oqimga qarshi: "
   r"$v_{\text{kat}}=20-5=15$ m/s.",
   r"Ular bir-biriga tomon harakatlanmoqda: "
   r"$v_{\text{yaq}}=5+15=20$ m/s.",
   r"$t=\dfrac{1000}{20}$.",
   r"$t=50$ s."]),
 (10, 5, "$P$ va $Q$ qishloqlar bir-biridan $4000$ m masofada. $P$ dan "
         "$Q$ tomon $8$ m/s tezlik bilan avtomobil jo'nadi. Shundan $25$ s "
         "o'tgach $Q$ dan $P$ tomon $12$ m/s tezlik bilan boshqa avtomobil "
         "yo'lga chiqdi. Ular $P$ dan qanday masofada uchrashadi (m)?",
  "$1800$", "$2000$", "$1520$", "$1720$", "D", RUZ, "-",
  [r"Birinchi avtomobil $25$ s da $8\cdot25=200$ m yurib ulguradi.",
   r"Qolgan masofa: $4000-200=3800$ m.",
   r"Shundan keyin ular bir-biriga tomon: $v_{\text{yaq}}=8+12=20$ m/s.",
   r"$t=\dfrac{3800}{20}=190$ s.",
   r"Birinchi avtomobilning $P$ dan masofasi: "
   r"$200+8\cdot190=200+1520=1720$ m."]),

 # ══ 11-usul: yomg'ir tomchisining vagonga nisbiy tezligi ══
 (11, 3, "Yomg'ir tomchilari vertikal ravishda $8$ m/s tezlik bilan "
         "tushmoqda. Vagon gorizontal yo'nalishda $6$ m/s tezlik bilan "
         "ketmoqda. Tomchining vagonga nisbatan tezligini toping (m/s).",
  "$2$", "$10$", "$14$", "$48$", "B", MUA, "-",
  [r"Vagondagi kuzatuvchi uchun tomchi ikkita harakatda qatnashadi: "
   r"vertikal tushish va vagonga teskari gorizontal siljish.",
   r"Bu ikki yo'nalish o'zaro perpendikulyar.",
   r"$v_{\text{nisb}}=\sqrt{v_{y}^{2}+v_{v}^{2}}=\sqrt{8^{2}+6^{2}}$.",
   r"$v_{\text{nisb}}=\sqrt{64+36}=\sqrt{100}$.",
   r"$v_{\text{nisb}}=10$ m/s."]),
 (11, 4, "Vagon oynasida yomg'ir izlari vertikalga nisbatan og'gan "
         "ko'rinadi. Tomchining vertikal tezligi $12$ m/s, uning vagonga "
         "nisbatan tezligi $13$ m/s bo'lsa, vagonning tezligi qanday (m/s)?",
  "$1$", "$5$", "$25$", "$17{,}7$", "B", MUA, "-",
  [r"Nisbiy tezlik -- gipotenuza, tomchining vertikal tezligi -- katet.",
   r"$v_{\text{nisb}}^{2}=v_{y}^{2}+v_{v}^{2}$.",
   r"$13^{2}=12^{2}+v_{v}^{2}$.",
   r"$v_{v}^{2}=169-144=25$.",
   r"$v_{v}=5$ m/s. ($5$, $12$, $13$ -- Pifagor uchligi.)"]),

 # ══ 12-usul: oqim bo'yicha borib-kelish vaqtini topish ══
 (12, 4, "Katerning tinch suvdagi tezligi $10$ m/s, oqim tezligi $5$ m/s. "
         "Kater $300$ m masofani oqim bo'yicha borib, qaytib kelishi uchun "
         "qancha vaqt kerak (s)?",
  "$60$", "$80$", "$40$", "$100$", "B", MUA, "-",
  [r"Oqim bo'yicha: $v_{1}=10+5=15$ m/s, "
   r"$t_{1}=\dfrac{300}{15}=20$ s.",
   r"Oqimga qarshi: $v_{2}=10-5=5$ m/s, "
   r"$t_{2}=\dfrac{300}{5}=60$ s.",
   r"Jami: $t=20+60$.",
   r"$t=80$ s.",
   r"Diqqat: tinch suvda $\dfrac{600}{10}=60$ s bo'lardi -- oqim "
   r"borib-kelish vaqtini \emph{oshiradi}."]),
 (12, 5, "Katerning tinch suvdagi tezligi $10$ m/s, oqim tezligi $6$ m/s. "
         "Kater $480$ m masofani oqim bo'yicha borib qaytishga qancha vaqt "
         "sarflaydi va bu tinch suvdagidan necha sekund ko'p (s)?",
  "$96$; $0$", "$150$; $54$", "$120$; $24$", "$150$; $96$", "B", MUA, "-",
  [r"Oqim bo'yicha: $v_{1}=10+6=16$ m/s, "
   r"$t_{1}=\dfrac{480}{16}=30$ s.",
   r"Oqimga qarshi: $v_{2}=10-6=4$ m/s, "
   r"$t_{2}=\dfrac{480}{4}=120$ s.",
   r"Jami: $t=30+120=150$ s.",
   r"Tinch suvda: $t_{0}=\dfrac{2\cdot480}{10}=96$ s.",
   r"Farq: $150-96=54$ s. Oqimga qarshi yo'qotilgan vaqt oqim "
   r"bo'yicha yutilganidan ko'proq."]),

 # ══ 13-usul: ko'ndalang oqimda qirg'oqdagi siljish (drift) ══
 (13, 4, "Daryoning kengligi $120$ m, oqim tezligi $3$ m/s. Qayiq burnini "
         "qirg'oqqa tik qaratib $4$ m/s tezlik bilan suzsa, u qarshi "
         "qirg'oqqa necha metr quyida chiqadi?",
  "$60$", "$90$", "$120$", "$160$", "B", MUA, "-",
  [r"Avval kesib o'tish vaqtini topamiz: "
   r"$t=\dfrac{d}{v_{q}}=\dfrac{120}{4}=30$ s.",
   r"Shu vaqt davomida oqim qayiqni oqim bo'ylab suradi.",
   r"$y=u\cdot t=3\cdot30$.",
   r"$y=90$ m.",
   r"Qayiqning to'liq bosib o'tgan yo'li: "
   r"$\sqrt{120^{2}+90^{2}}=150$ m."]),
 (13, 4, "Qayiq daryoni tik kesib o'tmoqda. Daryo kengligi $80$ m, "
         "qayiqning tezligi $5$ m/s, oqim tezligi $3$ m/s. Qayiqning "
         "yerga nisbatan bosib o'tgan yo'lini toping (m).",
  "$80$", "$48$", "$128$", "$93{,}3$", "D", MUA, "-",
  [r"Kesib o'tish vaqti: $t=\dfrac{80}{5}=16$ s.",
   r"Oqim bo'ylab siljish: $y=3\cdot16=48$ m.",
   r"Haqiqiy traektoriya -- to'g'ri burchakli uchburchakning gipotenuzasi.",
   r"$S=\sqrt{80^{2}+48^{2}}=\sqrt{6400+2304}=\sqrt{8704}$.",
   r"$S\approx93{,}3$ m."]),

 # ══ 14-usul: qirg'oqqa tik yetish uchun burchak ostida suzish ══
 (14, 5, "Daryoning kengligi $120$ m, oqim tezligi $5$ m/s. Qayiqning "
         "suvga nisbatan tezligi $13$ m/s. Qayiq qarshi qirg'oqqa "
         "\\emph{tik} yetib borishi uchun necha sekund kerak bo'ladi?",
  "$9{,}2$", "$10$", "$24$", "$12$", "B", MUA, "-",
  [r"Oqim surib ketmasligi uchun qayiq burni oqimga qarshi burchak "
   r"ostida qaratiladi.",
   r"Shunda tezlikning bir qismi oqimni muvozanatlashga ketadi, "
   r"ko'ndalang yo'nalishga qolgani sarflanadi.",
   r"$v_{\text{ko'nd}}=\sqrt{v_{q}^{2}-u^{2}}=\sqrt{13^{2}-5^{2}}"
   r"=\sqrt{169-25}$.",
   r"$v_{\text{ko'nd}}=\sqrt{144}=12$ m/s.",
   r"$t=\dfrac{120}{12}=10$ s. (Tik kesganda $\dfrac{120}{13}=9{,}2$ s "
   r"bo'lardi, lekin quyiga surilib ketardi.)"]),
 (14, 5, "Daryo oqimining tezligi $6$ m/s. Qayiq qarshi qirg'oqqa tik "
         "yetib borishi uchun uning suvga nisbatan tezligi kamida qanday "
         "bo'lishi kerak?",
  "$6$ m/s dan katta", "$6$ m/s ga teng", "$3$ m/s dan katta",
  "istalgan tezlikda mumkin", "A", MUA, "-",
  [r"Tik yetish uchun oqimni to'liq muvozanatlash zarur.",
   r"$v_{\text{ko'nd}}=\sqrt{v_{q}^{2}-u^{2}}$ ifodasi ma'noga ega "
   r"bo'lishi kerak.",
   r"Ildiz ostidagi son musbat bo'lsin: $v_{q}^{2}-u^{2}>0$.",
   r"$v_{q}>u$, ya'ni $v_{q}>6$ m/s.",
   r"$v_{q}=u$ bo'lsa qayiq faqat oqim bo'ylab siljiydi, "
   r"$v_{q}<u$ bo'lsa umuman qarshi tomonga yeta olmaydi."]),
 # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar ══

 # ── 17-usul: ko'pburchak uchlaridagi ta'qibchilar ──
 (17, 4, "Kvadratning to'rt uchida to'rtta chumoli turibdi. Har biri "
         "soat mili yo'nalishidagi qo'shnisiga qarab $2$ m/s tezlik "
         "bilan yugura boshladi. Kvadrat tomoni $20$ m bo'lsa, ular "
         "qancha vaqtdan keyin uchrashadi (s)?",
  "$10$", "$20$", "$5$", "$14$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $a=20$ m, $v=2$ m/s. \quad "
   r"\textbf{Topish:} $t$ -- ?",
   r"Har bir chumoli o'z qo'shnisiga \emph{tik} yo'nalishda yugurmaydi -- "
   r"qo'shnisi ham qochadi.",
   r"Kvadratda qo'shnining tezligi ta'qibchining yo'nalishiga "
   r"\textbf{perpendikulyar}, demak masofani qisqartirmaydi.",
   r"Shuning uchun yaqinlashish tezligi $v$ ning o'ziga teng.",
   r"$t=\dfrac{a}{v}=\dfrac{20}{2}=10$ s."]),
 (17, 4, "Tomoni $60$ m bo'lgan kvadratning uchlaridagi to'rt chumoli "
         "qo'shnisiga qarab $4$ m/s tezlik bilan yugurdi. Uchrashgunga "
         "qadar har biri qancha yo'l bosadi (m)?",
  "$60$", "$30$", "$120$", "$15$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $a=60$ m, $v=4$ m/s. \quad "
   r"\textbf{Topish:} $S$ -- ?",
   r"Yaqinlashish tezligi $v$ ga teng (qo'shnining tezligi tik).",
   r"$t=\dfrac{a}{v}=\dfrac{60}{4}=15$ s.",
   r"$S=v\,t=4\cdot15$.",
   r"$S=60$ m -- ya'ni kvadrat tomoniga teng. Traektoriya egri "
   r"(spiral) bo'lsa ham yo'l aynan $a$ ga teng chiqadi."]),

 # ── 18-usul: zanjirli sanoq sistemalari ──
 (18, 2, "Poyezd yerga nisbatan $20$ m/s tezlik bilan ketmoqda. Vagon "
         "ichida yo'lovchi poyezdga nisbatan $2$ m/s tezlik bilan "
         "harakat yo'nalishi bo'ylab yurmoqda. Yo'lovchining yerga "
         "nisbatan tezligi qancha (m/s)?",
  "$22$", "$18$", "$20$", "$2$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{\text{p/yer}}=20$ m/s, "
   r"$v_{\text{y/p}}=2$ m/s. \quad \textbf{Topish:} "
   r"$v_{\text{y/yer}}$ -- ?",
   r"Zanjirli qoida: $v_{(A/C)}=v_{(A/B)}+v_{(B/C)}$.",
   r"$v_{\text{y/yer}}=v_{\text{y/p}}+v_{\text{p/yer}}=2+20$.",
   r"$v_{\text{y/yer}}=22$ m/s.",
   r"Yo'lovchi orqaga yursa $20-2=18$ m/s ($B$) bo'lardi."]),
 (18, 3, "Eskalator yerga nisbatan $0{,}5$ m/s tezlik bilan yuqoriga "
         "ko'tarilmoqda. Odam eskalatorga nisbatan $1$ m/s tezlik bilan "
         "pastga tushmoqda. Odamning yerga nisbatan tezligi qancha "
         "(m/s) va qaysi tomonga?",
  "$0{,}5$; pastga", "$1{,}5$; pastga", "$0{,}5$; yuqoriga",
  "$1{,}5$; yuqoriga", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{\text{e/yer}}=0{,}5$ m/s (yuqoriga), "
   r"$v_{\text{o/e}}=1$ m/s (pastga).",
   r"Yuqoriga musbat deb olamiz: $v_{\text{e/yer}}=+0{,}5$, "
   r"$v_{\text{o/e}}=-1$.",
   r"$v_{\text{o/yer}}=v_{\text{o/e}}+v_{\text{e/yer}}=-1+0{,}5$.",
   r"$v_{\text{o/yer}}=-0{,}5$ m/s.",
   r"Ishora manfiy -- demak odam yerga nisbatan $0{,}5$ m/s tezlik "
   r"bilan \textbf{pastga} tushadi."]),

 # ── 19-usul: ip bilan tortishda kinematik bog'lam ──
 (19, 4, "Qayiq sohildagi baland ustunga bog'langan ip bilan tortilmoqda. "
         "Ip gorizont bilan $60^{\\circ}$ burchak hosil qilgan paytda uni "
         "$2$ m/s tezlik bilan tortishmoqda. Qayiqning tezligi qancha "
         "(m/s)? ($\\cos60^{\\circ}=0{,}5$)",
  "$4$", "$1$", "$2$", "$0{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{\text{ip}}=2$ m/s, $\alpha=60^{\circ}$. "
   r"\quad \textbf{Topish:} $v$ -- ?",
   r"Ip cho'zilmaydi: ipning qisqarish tezligi qayiq tezligining "
   r"\emph{ip bo'ylab proyeksiyasiga} teng.",
   r"$v_{\text{ip}}=v\cos\alpha$.",
   r"$v=\dfrac{v_{\text{ip}}}{\cos\alpha}=\dfrac{2}{0{,}5}$.",
   r"$v=4$ m/s. Qayiq ipdan \emph{tezroq} harakatlanadi -- "
   r"$B$ varianti ($v\cos\alpha$) teskari xato."]),
 (19, 3, "Qayiq $5$ m/s tezlik bilan sohilga yaqinlashmoqda. Uni "
         "tortayotgan ip gorizont bilan $37^{\\circ}$ burchak hosil "
         "qilgan paytda ip qanday tezlik bilan tortiladi (m/s)? "
         "($\\cos37^{\\circ}=0{,}8$)",
  "$4$", "$5$", "$6{,}25$", "$3$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=5$ m/s, $\alpha=37^{\circ}$. \quad "
   r"\textbf{Topish:} $v_{\text{ip}}$ -- ?",
   r"$v_{\text{ip}}=v\cos\alpha$ -- qayiq tezligining ip bo'ylab "
   r"proyeksiyasi.",
   r"$v_{\text{ip}}=5\cdot0{,}8$.",
   r"$v_{\text{ip}}=4$ m/s.",
   r"Burchak kattalashgani sari ip sekinroq tortiladi: "
   r"$\alpha\to90^{\circ}$ da $v_{\text{ip}}\to0$."]),

 # ── 20-usul: ta'qibda har bir jismning yo'li ──
 (20, 3, "Ikki jism orasidagi masofa $100$ m. Ta'qibchi $12$ m/s, "
         "qochuvchi $8$ m/s tezlik bilan bir yo'nalishda harakatlanmoqda. "
         "Ta'qibchi yetib olguncha qancha yo'l bosadi (m)?",
  "$300$", "$100$", "$200$", "$400$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $L=100$ m, $v_{1}=12$ m/s, $v_{2}=8$ m/s. "
   r"\quad \textbf{Topish:} $S_{1}$ -- ?",
   r"Yaqinlashish tezligi: $v_{1}-v_{2}=12-8=4$ m/s.",
   r"Yetib olish vaqti: $t=\dfrac{L}{4}=\dfrac{100}{4}=25$ s.",
   r"$S_{1}=v_{1}t=12\cdot25$.",
   r"$S_{1}=300$ m."]),
 (20, 3, "Oldingi masaladagi sharoitda qochuvchi jism yetib olingunga "
         "qadar qancha yo'l bosadi (m)?",
  "$200$", "$300$", "$100$", "$250$", "A", MUA, "-",
  [r"Yetib olish vaqti oldingi masalada topilgan: $t=25$ s.",
   r"$S_{2}=v_{2}t=8\cdot25$.",
   r"$S_{2}=200$ m.",
   r"Tekshirish: $S_{1}-S_{2}=300-200=100$ m -- aynan dastlabki "
   r"masofa. Demak hisob to'g'ri."]),

 # ── 21-usul: traektoriya sanoq sistemasiga bog'liq ──
 (21, 2, "Gorizontal yo'nalishda tekis uchayotgan samolyotdan yuk "
         "tashlandi. Samolyotdagi uchuvchi uchun yuk qanday traektoriya "
         "bo'ylab tushadi?",
  "parabola", "vertikal to'g'ri chiziq", "aylana", "qiya to'g'ri chiziq",
  "B", MUA, "-",
  [r"Uchuvchi bilan yuk gorizontal bo'yicha \emph{bir xil} tezlikka ega.",
   r"Uchuvchining sanoq sistemasida yukning gorizontal tezligi nolga teng.",
   r"Qoladigan yagona harakat -- erkin tushish, ya'ni vertikal.",
   r"Demak uchuvchi yukni to'g'ri o'z ostiga tushayotgandek ko'radi."]),
 (21, 3, "Oldingi masaladagi yuk yerdagi kuzatuvchi uchun qanday "
         "traektoriya bo'ylab tushadi?",
  "parabola", "vertikal to'g'ri chiziq", "aylana", "gorizontal chiziq",
  "A", MUA, "-",
  [r"Yerdagi kuzatuvchi uchun yukning ikkita harakati bor.",
   r"Gorizontal bo'yicha -- samolyot tezligi bilan tekis harakat.",
   r"Vertikal bo'yicha -- erkin tushish (tezlanuvchan).",
   r"Ikkalasi qo'shilib \textbf{parabola} beradi.",
   r"Bir xil harakat ikki sanoq sistemasida ikki xil traektoriya "
   r"beradi -- traektoriya \emph{nisbiy} tushuncha."]),

 # ── 22-usul: devorga suyalgan tayoqcha ──
 (22, 5, "Uzunligi $5$ m bo'lgan tayoq devorga suyab qo'yilgan. Uning "
         "pastki uchi devordan $3$ m uzoqlikda va $4$ m/s tezlik bilan "
         "uzoqlashmoqda. Shu paytda yuqori uchining tezligi qancha (m/s)?",
  "$3$", "$4$", "$5$", "$2{,}25$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $L=5$ m, $x=3$ m, $v_{x}=4$ m/s. \quad "
   r"\textbf{Topish:} $v_{y}$ -- ?",
   r"Tayoq uzunligi o'zgarmaydi: $x^{2}+y^{2}=L^{2}$.",
   r"Bundan uchlar tezliklari bog'lanadi: $x\,v_{x}=y\,v_{y}$.",
   r"$y=\sqrt{25-9}=4$ m.",
   r"$3\cdot4=4\cdot v_{y} \Rightarrow v_{y}=3$ m/s."]),
 (22, 5, "Uzunligi $5$ m bo'lgan tayoqning pastki uchi devordan $4$ m "
         "uzoqlikda va $3$ m/s tezlik bilan uzoqlashmoqda. Yuqori "
         "uchining tezligi qancha (m/s)?",
  "$4$", "$3$", "$2{,}25$", "$5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $L=5$ m, $x=4$ m, $v_{x}=3$ m/s.",
   r"$y=\sqrt{25-16}=3$ m.",
   r"$x\,v_{x}=y\,v_{y}$.",
   r"$4\cdot3=3\cdot v_{y}$.",
   r"$v_{y}=4$ m/s. Pastki uch devordan uzoqlashgan sari yuqori "
   r"uchning tezligi ortib boradi."]),

 # ── 24-usul: tezlanishlarni klassik qo'shish ──
 (24, 3, "Lift $2$ m/s$^{2}$ tezlanish bilan yuqoriga ko'tarilmoqda. "
         "Lift ichidagi shar liftga nisbatan $3$ m/s$^{2}$ tezlanish "
         "bilan pastga tushmoqda. Sharning yerga nisbatan tezlanishi "
         "qancha (m/s$^{2}$) va qaysi tomonga?",
  "$1$; pastga", "$5$; pastga", "$1$; yuqoriga", "$5$; yuqoriga",
  "A", MUA, "-",
  [r"\textbf{Berilgan:} $a_{\text{lift}}=2$ m/s$^{2}$ (yuqoriga), "
   r"$a_{\text{nisbiy}}=3$ m/s$^{2}$ (pastga).",
   r"Yuqoriga musbat: $a_{\text{lift}}=+2$, $a_{\text{nisbiy}}=-3$.",
   r"$a_{\text{yer}}=a_{\text{nisbiy}}+a_{\text{sanoq}}=-3+2$.",
   r"$a_{\text{yer}}=-1$ m/s$^{2}$.",
   r"Demak shar yerga nisbatan $1$ m/s$^{2}$ bilan \textbf{pastga} "
   r"tezlanadi."]),
 (24, 3, "Vagon $1$ m/s$^{2}$ tezlanish bilan harakatlanmoqda. Vagon "
         "ichidagi jism vagonga nisbatan shu yo'nalishda $4$ m/s$^{2}$ "
         "tezlanish oldi. Jismning yerga nisbatan tezlanishi qancha "
         "(m/s$^{2}$)?",
  "$5$", "$3$", "$4$", "$1$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $a_{\text{sanoq}}=1$ m/s$^{2}$, "
   r"$a_{\text{nisbiy}}=4$ m/s$^{2}$ (bir yo'nalishda).",
   r"$a_{\text{yer}}=a_{\text{nisbiy}}+a_{\text{sanoq}}$.",
   r"$a_{\text{yer}}=4+1$.",
   r"$a_{\text{yer}}=5$ m/s$^{2}$.",
   r"Tezlanishlar ham tezliklar kabi vektor sifatida qo'shiladi."]),

 # ── 26-usul: sol vaqtidan oqim tezligi ──
 (26, 4, "Sol $60$ km masofani $12$ soatda oqib o'tdi. Qayiq shu "
         "masofani oqim bo'ylab $4$ soatda bosdi. Qayiq shu masofani "
         "oqimga qarshi qancha vaqtda bosadi (soat)?",
  "$12$", "$6$", "$8$", "$20$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $S=60$ km, $t_{\text{sol}}=12$ s, "
   r"$t_{\text{oqim}}=4$ s. \quad \textbf{Topish:} "
   r"$t_{\text{qarshi}}$ -- ?",
   r"Sol suv bilan birga oqadi, demak oqim tezligi: "
   r"$u=\dfrac{60}{12}=5$ km/soat.",
   r"Oqim bo'ylab: $v+u=\dfrac{60}{4}=15$, bundan $v=10$ km/soat.",
   r"Oqimga qarshi: $v-u=10-5=5$ km/soat.",
   r"$t_{\text{qarshi}}=\dfrac{60}{5}=12$ soat."]),
 (26, 4, "Sol $40$ km masofani $10$ soatda oqib o'tdi. Qayiq shu "
         "masofani oqim bo'ylab $4$ soatda bosdi. Oqimga qarshi qancha "
         "vaqt ketadi (soat)?",
  "$20$", "$10$", "$14$", "$6$", "A", MUA, "-",
  [r"Oqim tezligi: $u=\dfrac{40}{10}=4$ km/soat.",
   r"Oqim bo'ylab: $v+u=\dfrac{40}{4}=10$, bundan $v=6$ km/soat.",
   r"Oqimga qarshi: $v-u=6-4=2$ km/soat.",
   r"$t=\dfrac{40}{2}=20$ soat.",
   r"Qayiqning o'z tezligi oqimga yaqin bo'lsa, qarshi yurish vaqti "
   r"keskin ortadi."]),

 # ── 27-usul: suv sanoq sistemasida sol va qayiq ──
 (27, 4, "Qayiq soldan oqim bo'ylab $10$ minut uzoqlashdi, so'ng "
         "orqaga qaytdi. Qayiqning suvga nisbatan tezligi o'zgarmagan "
         "bo'lsa, u solga qancha vaqtdan keyin yetib oladi (minut)?",
  "$10$", "$20$", "$5$", "aniqlab bo'lmaydi", "A", MUA, "-",
  [r"\textbf{Suv sanoq sistemasiga} o'tamiz -- eng qulay usul.",
   r"Bu sistemada sol \emph{tinch turadi} (u oqim bilan birga oqadi).",
   r"Qayiq esa ikkala tomonga bir xil $v$ tezlik bilan harakatlanadi.",
   r"Uzoqlashishga $10$ minut ketgan bo'lsa, qaytishga ham $10$ minut.",
   r"Javob oqim tezligiga \emph{umuman bog'liq emas}."]),
 (27, 5, "Qayiq soldan uzoqlashib, $600$ m (suvga nisbatan) masofaga "
         "yetdi va qaytdi. Qayiqning suvga nisbatan tezligi $3$ m/s. "
         "Uzoqlashish boshidan solga yetib olguncha qancha vaqt "
         "o'tadi (s)?",
  "$400$", "$200$", "$600$", "$300$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $S=600$ m (suvga nisbatan), $v=3$ m/s.",
   r"Suv sistemasida sol tinch, qayiq $3$ m/s bilan boradi va qaytadi.",
   r"Borish vaqti: $\dfrac{600}{3}=200$ s.",
   r"Qaytish vaqti ham $200$ s -- tezlik o'zgarmagan.",
   r"$t=\dfrac{2S}{v}=\dfrac{1200}{3}=400$ s."]),

 # ── 28-usul: ko'ndalang oqim/shamol ──
 (28, 4, "Samolyot havoga nisbatan $100$ m/s tezlik bilan uchmoqda. "
         "Unga ko'ndalang (tik) yo'nalishda $60$ m/s tezlikdagi shamol "
         "esmoqda. Samolyotning yerga nisbatan tezligi qancha (m/s)?",
  "$80$", "$160$", "$40$", "$116$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=100$ m/s, $u=60$ m/s (ko'ndalang). "
   r"\quad \textbf{Topish:} $v_{\text{yer}}$ -- ?",
   r"Belgilangan yo'nalishda qolish uchun samolyot burnini shamolga "
   r"qarshi biroz burishi kerak.",
   r"Shunda $v$ vektori gipotenuza, $u$ va $v_{\text{yer}}$ katetlar "
   r"bo'ladi.",
   r"$v_{\text{yer}}=\sqrt{v^{2}-u^{2}}=\sqrt{10\,000-3600}$.",
   r"$v_{\text{yer}}=\sqrt{6400}=80$ m/s."]),
 (28, 5, "Samolyot havoga nisbatan $50$ m/s tezlik bilan $1200$ m "
         "masofaga ko'ndalang shamolda borib qaytdi va bunga jami "
         "$60$ s ketdi. Shamol tezligini toping (m/s).",
  "$30$", "$40$", "$20$", "$10$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v=50$ m/s, $S=1200$ m, $t=60$ s "
   r"(borib-kelish).",
   r"Ko'ndalang shamolda yerga nisbatan tezlik ikki tomonga ham bir xil.",
   r"$v_{\text{yer}}=\dfrac{2S}{t}=\dfrac{2400}{60}=40$ m/s.",
   r"$v_{\text{yer}}=\sqrt{v^{2}-u^{2}}$, bundan "
   r"$u=\sqrt{v^{2}-v_{\text{yer}}^{2}}$.",
   r"$u=\sqrt{2500-1600}=\sqrt{900}=30$ m/s."]),

 # ── 29-usul: yomg'ir izining burchagi ──
 (29, 3, "Tinch havoda yomg'ir vertikal tushmoqda. Poyezd $15$ m/s "
         "tezlik bilan ketayotganda deraza oynasidagi yomg'ir izi "
         "vertikal bilan $45^{\\circ}$ burchak hosil qildi. Tomchining "
         "tushish tezligi qancha (m/s)? ($\\tan45^{\\circ}=1$)",
  "$15$", "$30$", "$7{,}5$", "$21{,}2$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $u=15$ m/s (poyezd), $\alpha=45^{\circ}$. "
   r"\quad \textbf{Topish:} $v$ -- ?",
   r"Poyezd sanoq sistemasida tomchi ikki tezlikka ega: vertikal $v$ "
   r"va gorizontal $u$ (poyezdga qarshi).",
   r"Iz vertikal bilan hosil qilgan burchak: "
   r"$\tan\alpha=\dfrac{u}{v}$.",
   r"$v=\dfrac{u}{\tan\alpha}=\dfrac{15}{1}$.",
   r"$v=15$ m/s."]),
 (29, 4, "Poyezd $15$ m/s tezlik bilan ketmoqda. Deraza oynasidagi "
         "yomg'ir izi vertikal bilan $37^{\\circ}$ burchak hosil qilgan "
         "bo'lsa, tomchining tushish tezligi qancha (m/s)? "
         "($\\tan37^{\\circ}=0{,}75$)",
  "$20$", "$11{,}25$", "$15$", "$25$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $u=15$ m/s, $\alpha=37^{\circ}$.",
   r"$\tan\alpha=\dfrac{u}{v}$ -- gorizontal tashkil etuvchining "
   r"vertikalga nisbati.",
   r"$v=\dfrac{u}{\tan\alpha}=\dfrac{15}{0{,}75}$.",
   r"$v=20$ m/s.",
   r"Burchak kichik bo'lsa tomchi tez tushayotgan bo'ladi."]),

 # ── 31-usul: shamol bilan birga suzayotgan shar ──
 (31, 2, "Havo shari shamol bilan birga suzib bormoqda. Sharga "
         "o'rnatilgan bayroqcha qanday holatda bo'ladi?",
  "shamol yo'nalishini ko'rsatadi", "osilib qoladi",
  "shamolga qarshi yo'nalishni ko'rsatadi", "aylanib turadi",
  "B", MUA, "-",
  [r"Bayroqchani havoning \emph{unga nisbatan} tezligi burab qo'yadi.",
   r"Shar shamol bilan bir xil tezlikda harakatlanmoqda.",
   r"Demak $v_{\text{nisbiy}}=v_{\text{shamol}}-v_{\text{shar}}=0$.",
   r"Havo oqimi bo'lmagach bayroqcha \textbf{osilib qoladi}.",
   r"Shu sababli havo sharida shamolni \emph{sezib} bo'lmaydi."]),
 (31, 3, "Shamol tezligi $10$ m/s. Havo shari shamol bilan birga "
         "suzmoqda. Sharga nisbatan havoning tezligi qancha (m/s)?",
  "$0$", "$10$", "$20$", "$5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{\text{shamol}}=10$ m/s, shar shamol "
   r"bilan birga suzadi, demak $v_{\text{shar}}=10$ m/s.",
   r"Nisbiy tezlik: "
   r"$v_{\text{nisbiy}}=v_{\text{shamol}}-v_{\text{shar}}$.",
   r"$v_{\text{nisbiy}}=10-10$.",
   r"$v_{\text{nisbiy}}=0$.",
   r"Shar ichidagi kuzatuvchi uchun havo tinch turgandek."]),
 # ── 23-usul: gorizontal otilgan ikki jism orasidagi masofa ──
 (23, 4, "Bir nuqtadan bir vaqtda gorizontal yo'nalishda qarama-qarshi "
         "tomonga $6$ m/s va $9$ m/s tezliklar bilan ikki jism otildi. "
         "$4$ s dan keyin ular orasidagi masofani toping (m).",
  "$60$", "$12$", "$36$", "$24$", "A", MUA, "-",
  [_ber(r"$v_{1}=6$ m/s", r"$v_{2}=9$ m/s (qarama-qarshi)",
        r"$t=4$ s", r"$d$"),
   r"Ikkala jismning tezlanishi bir xil ($\vec g$), demak ularning "
   r"\emph{nisbiy} tezlanishi nolga teng.",
   r"Shu sababli bir-biriga nisbatan ular \textbf{tekis} harakatlanadi -- "
   r"vertikal tushish masofaga ta'sir qilmaydi.",
   r"Nisbiy tezlik: $|v_{1}+v_{2}|=6+9=15$ m/s.",
   r"$d=15\cdot4=60$ m."]),
 (23, 4, "Bir nuqtadan bir vaqtda gorizontal yo'nalishda bir tomonga "
         "$12$ m/s va $5$ m/s tezliklar bilan ikki jism otildi. $6$ s "
         "dan keyin ular orasidagi masofani toping (m).",
  "$42$", "$102$", "$7$", "$72$", "A", MUA, "-",
  [_ber(r"$v_{1}=12$ m/s", r"$v_{2}=5$ m/s (bir tomonga)",
        r"$t=6$ s", r"$d$"),
   r"Tezlanishlar bir xil, demak nisbiy harakat tekis.",
   r"Bir tomonga otilgan bo'lsa nisbiy tezlik -- ayirma: "
   r"$|v_{1}-v_{2}|=12-5=7$ m/s.",
   r"$d=7\cdot6$.",
   r"$d=42$ m."]),

 # ── 25-usul: borib-kelish vaqtlari nisbatidan qayiq tezligi ──
 (25, 5, "Qayiq daryoda oqimga qarshi borish vaqti oqim bo'ylab qaytish "
         "vaqtidan $3$ marta katta. Oqim tezligi $2$ m/s bo'lsa, "
         "qayiqning suvga nisbatan tezligini toping (m/s).",
  "$4$", "$6$", "$3$", "$8$", "A", MUA, "-",
  [_ber(r"$\dfrac{t_{\text{qarshi}}}{t_{\text{bo'ylab}}}=3$",
        r"$u=2$ m/s", r"$v$"),
   r"Masofa bir xil, demak vaqtlar nisbati tezliklarning "
   r"\emph{teskari} nisbatiga teng.",
   r"$\dfrac{t_{\text{qarshi}}}{t_{\text{bo'ylab}}}"
   r"=\dfrac{v+u}{v-u}=3$.",
   r"$v+u=3(v-u) \Rightarrow v+2=3v-6$.",
   r"$2v=8$, demak $v=4$ m/s."]),
 (25, 5, "Qayiqning oqim bo'ylab borish vaqti oqimga qarshi qaytish "
         "vaqtidan $2$ marta kichik. Qayiqning suvga nisbatan tezligi "
         "$9$ m/s bo'lsa, oqim tezligini toping (m/s).",
  "$3$", "$4{,}5$", "$2$", "$6$", "A", MUA, "-",
  [_ber(r"$\dfrac{t_{\text{qarshi}}}{t_{\text{bo'ylab}}}=2$",
        r"$v=9$ m/s", r"$u$"),
   r"$\dfrac{v+u}{v-u}=2$.",
   r"$v+u=2(v-u) \Rightarrow 9+u=18-2u$.",
   r"$3u=9$.",
   r"$u=3$ m/s."]),
]


def _kalit(usul_order: int, savol: str) -> str:
    """Takrorlanmas kalit.

    Savol boshining 36 belgisi YETARLI EMAS: bir usulning ikki misoli
    bir xil boshlanishi mumkin va ular bitta kalitga tushib, biri
    ikkinchisini o'chirib yuboradi. Shuning uchun to'liq matn xeshi
    qo'shiladi.
    """
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q3-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


def _son(v: float) -> str:
    return ("%g" % round(v, 6)).replace(".", ",")


def _mustaqil_hisob() -> dict[tuple[int, str], tuple[str, ...]]:
    """Har misolning javobi formuladan QAYTA hisoblanadi."""
    return {
        (1, "Qayiq suvga nisbatan"): (_son(15 + 9 / 3.6), _son(15 - 9 / 3.6)),
        (1, "Teploxodning"): (_son((21 + 17) / 2), _son((21 - 17) / 2)),
        (2, "Katerning tinch suvdagi tezligi $8$"): (_son(50 / (8 - 3)),),
        (2, "Qayiq daryo bo'yidagi"): ("6",),
        (3, "Ikkita moddiy nuqta $5$ m/s va $6$ m/s tezlik bilan "
            "harakatlanmoqda. Ularning tezlik vektorlari orasidagi burchak "
            "$0"): (_son(6 - 5),),
        (3, "Uzunligi $630$ m"): (_son((630 + 120) / (102.6 / 3.6 - 48.6 / 3.6)),),
        (3, "$200$ m uzunlikdagi poyezd"): (_son(200 / 10 + 9 / 3.6),),
        (4, "Ikkita moddiy nuqta $5$ m/s va $6$ m/s tezlik bilan "
            "harakatlanmoqda. Ularning tezlik vektorlari orasidagi burchak "
            "$180"): (_son(5 + 6),),
        (4, "Ikki poyezd bir-biriga tomon"): (_son((72 / 3.6 + 54 / 3.6) * 14),),
        (4, "Poyezdning uzunligi $450$"): (_son(450 / 50 - 9 / 3.6),),
        (5, "Tokarlik"): (_son((12 ** 2 + 5 ** 2) ** 0.5),),
        (5, "Ikkita jism bir nuqtadan"): (_son(1000 / (6 ** 2 + 8 ** 2) ** 0.5),),
        (6, "Qayiq kengligi $250$"): (_son(250 / 10), _son(9 / 3.6 * 25)),
        (6, "Daryoning kengligi $180$"): (_son(180 / 6),),
        (7, "Eskalator qimirlamay"): (_son(1 / (1 / 60 + 1 / 30)),),
        (7, "Transportyor"): (_son(2 - 1.5),),
        (8, "Samolyotning havoga nisbatan tezligi $200$"): (_son(200 + 25),),
        (8, "Vertolyot"): (_son((24 ** 2 + 10 ** 2) ** 0.5),),
        (9, "Samolyotning havoga nisbatan tezligi $180$"): (_son(180 - 20),),
        (9, "Samolyot $A$ va $B$"): (_son(260 - 1800000 / 7200),),
        (10, "Daryo bo'yida"): (_son(1000 / (5 + (20 - 5))),),
        (10, "$P$ va $Q$"): (_son(8 * 25 + 8 * ((4000 - 8 * 25) / 20)),),
        (11, "Yomg'ir tomchilari"): (_son((8 ** 2 + 6 ** 2) ** 0.5),),
        (11, "Vagon oynasida"): (_son((13 ** 2 - 12 ** 2) ** 0.5),),
        (12, "Katerning tinch suvdagi tezligi $10$ m/s, oqim tezligi $6$"):
            (_son(480 / 16 + 480 / 4), _son(480 / 16 + 480 / 4 - 2 * 480 / 10)),
        (13, "Daryoning kengligi $120$ m, oqim tezligi $3$"):
            (_son(3 * (120 / 4)),),
        (13, "Qayiq daryoni tik"): ("93,3",),
        (14, "Daryoning kengligi $120$ m, oqim tezligi $5$"):
            (_son(120 / (13 ** 2 - 5 ** 2) ** 0.5),),
        # ══ kengaytirilgan taksonomiya ══
        # 17-usul: kvadratda yaqinlashish tezligi = v, t = a/v
        (17, "Kvadratning to'rt uchida"): (_son(20 / 2),),
        (17, "Tomoni $60$ m"): (_son(4 * (60 / 4)),),
        # 18-usul: v(A/C) = v(A/B) + v(B/C)
        (18, "Poyezd yerga nisbatan $20$"): (_son(2 + 20),),
        (18, "Eskalator yerga nisbatan"): (_son(abs(-1 + 0.5)) + ";pastga",),
        # 19-usul: v_ip = v * cos(alfa)
        (19, "Qayiq sohildagi baland ustunga"): (_son(2 / 0.5),),
        (19, "Qayiq $5$ m/s tezlik bilan sohilga"): (_son(5 * 0.8),),
        # 20-usul: t = L/(v1-v2), S = v*t
        (20, "Ikki jism orasidagi masofa"): (_son(12 * (100 / (12 - 8))),),
        (20, "Oldingi masaladagi sharoitda qochuvchi"):
            (_son(8 * (100 / (12 - 8))),),
        # 21-usul: traektoriya sanoq sistemasiga bog'liq
        (21, "Gorizontal yo'nalishda tekis uchayotgan"): ("vertikal",),
        (21, "Oldingi masaladagi yuk yerdagi"): ("parabola",),
        # 22-usul: x*vx = y*vy,  y = sqrt(L^2 - x^2)
        (22, "Uzunligi $5$ m bo'lgan tayoq devorga"):
            (_son(3 * 4 / (5 ** 2 - 3 ** 2) ** 0.5),),
        (22, "Uzunligi $5$ m bo'lgan tayoqning pastki"):
            (_son(4 * 3 / (5 ** 2 - 4 ** 2) ** 0.5),),
        # 24-usul: a_yer = a_nisbiy + a_sanoq (ishorali)
        (24, "Lift $2$ m/s"): (_son(abs(-3 + 2)) + ";pastga",),
        (24, "Vagon $1$ m/s"): (_son(4 + 1),),
        # 26-usul: u = S/t_sol, v = S/t_oqim - u, t = S/(v-u)
        (26, "Sol $60$ km"):
            (_son(60 / (60 / 4 - 60 / 12 - 60 / 12)),),
        (26, "Sol $40$ km"):
            (_son(40 / (40 / 4 - 40 / 10 - 40 / 10)),),
        # 27-usul: suv sistemasida sol tinch -> qaytish vaqti teng
        (27, "Qayiq soldan oqim bo'ylab $10$ minut"): (_son(10),),
        (27, "Qayiq soldan uzoqlashib"): (_son(2 * 600 / 3),),
        # 28-usul: v_yer = sqrt(v^2 - u^2)
        (28, "Samolyot havoga nisbatan $100$"):
            (_son((100 ** 2 - 60 ** 2) ** 0.5),),
        (28, "Samolyot havoga nisbatan $50$"):
            (_son((50 ** 2 - (2 * 1200 / 60) ** 2) ** 0.5),),
        # 29-usul: tan(alfa) = u/v  =>  v = u/tan(alfa)
        (29, "Tinch havoda yomg'ir"): (_son(15 / 1),),
        (29, "Poyezd $15$ m/s tezlik bilan ketmoqda"): (_son(15 / 0.75),),
        # 31-usul: v_nisbiy = v_shamol - v_shar = 0
        (31, "Havo shari shamol bilan birga"): ("osilib",),
        (31, "Shamol tezligi $10$ m/s"): (_son(10 - 10),),
        # 23-usul: tezlanishlar bir xil -> nisbiy harakat tekis
        (23, "Bir nuqtadan bir vaqtda gorizontal yo'nalishda qarama"):
            (_son((6 + 9) * 4),),
        (23, "Bir nuqtadan bir vaqtda gorizontal yo'nalishda bir tomonga"):
            (_son((12 - 5) * 6),),
        # 25-usul: (v+u)/(v-u) = k
        (25, "Qayiq daryoda oqimga qarshi"): (_son(2 * (3 + 1) / (3 - 1)),),
        (25, "Qayiqning oqim bo'ylab"): (_son(9 * (2 - 1) / (2 + 1)),),
    }


def _algebraik_tekshiruv() -> None:
    """Sonli bo'lmagan javoblar."""
    # 2-usul: sol 12 soat, oqim bo'yicha 3 soat => qarshi 6 soat
    S = 12.0
    u = S / 12
    v = S / 3 - u
    assert abs(S / (v - u) - 6) < 1e-9
    # 13-usul: sqrt(80^2+48^2) ~ 93,3
    assert abs((80 ** 2 + 48 ** 2) ** 0.5 - 93.295) < 0.01
    # 14-usul: tik yetish sharti v_q > u
    assert (13 ** 2 - 5 ** 2) > 0 and (5 ** 2 - 6 ** 2) < 0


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
            raise SystemExit("XATO: 3-qism mavzu usullari topilmadi.")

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
                 "3-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        joriy = {_kalit(uo, savol) for (uo, _b, savol, *_) in M}
        # FAQAT shu skript yozgan qatorlar tozalanadi. Qism mavzu
        # bo'yicha keng qidiruv ommaviy import qilingan savollarni ham
        # o'chirib yuboradi -- bir marta shunday yo'qotish bo'lgan.
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz267-q3-%",))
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
    p = argparse.ArgumentParser(description="Fizika 3-qism mavzu misollari")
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
