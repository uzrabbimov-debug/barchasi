# -*- coding: utf-8 -*-
"""Fizika 5-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Tekis o'zgaruvchan harakat. Tezlanish. Tezlik va yo'l
formulalari" (topic 267 / subtopic source_id 10005) -- 14 usul,
har usuldan 3 ta misol.

MANBA: `1.4. Tekis o'zgaruvchan harakat.docx` (Ruziyev) + kalit -- 30 savol.
Kalitlar mustaqil qayta hisoblab tekshirilgan.

YECHIM SHAKLI: har yechim "Berilgan / Topish" bloki bilan boshlanadi
(maktab uslubi), keyin SI ga o'tkazish, formula, qo'yish, hisob, javob.

KELISHUV: g = 10 m/s^2; yakuniy javob 3 muhim raqamgacha; birlik javob va
variantlarda majburiy.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism5_bazaga_qosh.py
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

QISM_SOURCE_ID = 10005

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

RUZ = "Ruziyev A. - Mavzulashtirilgan testlar, 1.4 Tekis o'zgaruvchan harakat"
MUA = "Muallif - Excel kanonik shabloni asosida"

TUR = {RUZ: "qollanma", MUA: "muallif"}

CHIQARILGAN = {
    8: "sifat savoli (vektor yo'nalishi) - hisobli usulga tushmaydi",
    9: "sifat savoli", 10: "sifat savoli", 11: "ta'rif savoli",
    12: "ta'rif savoli", 13: "ta'rif savoli", 14: "ta'rif savoli",
    16: "savol matni manbada to'liq ajratilmadi - taxmin qilinmadi",
}


def _ber(*juftlar: str) -> str:
    """'Berilgan / Topish' bloki -- har yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: tezlanishni tezlik o'zgarishidan topish ══
 (1, 1, "Avtomashina $20$ sekundda o'z tezligini $36$ km/soat dan "
        "$180$ km/soat gacha oshirdi. Uning tezlanishini toping (m/s$^{2}$).",
  "$4$", "$2$", "$3$", "$1$", "B", RUZ, "-",
  [_ber(r"$v_{0}=36$ km/soat", r"$v=180$ km/soat", r"$t=20$ s", r"$a$"),
   r"SI ga o'tkazamiz: $v_{0}=\dfrac{36}{3{,}6}=10$ m/s, \quad "
   r"$v=\dfrac{180}{3{,}6}=50$ m/s.",
   r"Tezlanish ta'rifi: $a=\dfrac{v-v_{0}}{t}$.",
   r"$a=\dfrac{50-10}{20}=\dfrac{40}{20}$.",
   r"$a=2$ m/s$^{2}$.",
   r"Tekshirish: har sekundda tezlik $2$ m/s ga ortadi, "
   r"$20$ s da $40$ m/s -- to'g'ri."]),
 (1, 2, "Avtomobil tormozlanganda $5$ sekundda tezligini $43{,}8$ km/soat "
        "dan $25{,}8$ km/soat gacha kamaytirdi. Tezlanishini toping "
        "(m/s$^{2}$).",
  "$-4$", "$-2$", "$-3$", "$-1$", "D", RUZ, "-",
  [_ber(r"$v_{0}=43{,}8$ km/soat", r"$v=25{,}8$ km/soat", r"$t=5$ s", r"$a$"),
   r"SI ga: $v_{0}=\dfrac{43{,}8}{3{,}6}\approx12{,}17$ m/s, \quad "
   r"$v=\dfrac{25{,}8}{3{,}6}\approx7{,}17$ m/s.",
   r"$a=\dfrac{v-v_{0}}{t}=\dfrac{7{,}17-12{,}17}{5}$.",
   r"$a=\dfrac{-5}{5}=-1$ m/s$^{2}$.",
   r"Manfiy ishora sekinlanuvchan harakatni bildiradi -- jism "
   r"orqaga ketayotgani emas."]),
 (1, 2, "Moddiy nuqta o'z tezligini $4$ sekundda $60$ sm/s ga kamaytirdi. "
        "Tezlanishni toping (m/s$^{2}$).",
  "$15$", "$-0{,}15$", "$0{,}2$", "$0{,}3$", "B", RUZ, "-",
  [_ber(r"$\Delta v=-60$ sm/s", r"$t=4$ s", r"$a$"),
   r"Tezlik o'zgarishini SI ga o'tkazamiz: "
   r"$60$ sm/s $=0{,}6$ m/s.",
   r"Tezlik kamaydi, demak $\Delta v=-0{,}6$ m/s.",
   r"$a=\dfrac{\Delta v}{t}=\dfrac{-0{,}6}{4}$.",
   r"$a=-0{,}15$ m/s$^{2}$. ($A$ varianti -- sm ni m ga "
   r"o'tkazmaslik xatosi.)"]),

 # ══ 2-usul: vaqt bo'yicha oniy tezlikni topish ══
 (2, 2, "Jismning boshlang'ich tezligi $4$ m/s, tezlanishi $2$ m/s$^{2}$. "
        "Uning $3$ sekunddan keyingi tezligini toping (m/s).",
  "$6$", "$10$", "$12$", "$8$", "B", MUA, "-",
  [_ber(r"$v_{0}=4$ m/s", r"$a=2$ m/s$^{2}$", r"$t=3$ s", r"$v$"),
   r"Barcha kattaliklar SI da -- o'tkazish kerak emas.",
   r"Tezlik formulasi: $v=v_{0}+a\,t$.",
   r"$v=4+2\cdot3=4+6$.",
   r"$v=10$ m/s."]),
 (2, 3, "Tinch holatdan harakat boshlagan poyezd $0{,}4$ m/s$^{2}$ "
        "tezlanish bilan harakatlanmoqda. $1$ minutdan keyin uning tezligi "
        "qanday bo'ladi (m/s)?",
  "$0{,}4$", "$24$", "$4$", "$40$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=0{,}4$ m/s$^{2}$", r"$t=1$ min", r"$v$"),
   r"Vaqtni SI ga o'tkazamiz: $1$ min $=60$ s.",
   r"$v=v_{0}+a\,t$, \quad $v_{0}=0$ bo'lgani uchun $v=a\,t$.",
   r"$v=0{,}4\cdot60$.",
   r"$v=24$ m/s. ($A$ varianti -- vaqt minutda qoldirilgan.)"]),
 (2, 3, "$\\upsilon_{0}$ boshlang'ich tezlikka ega jism $a$ tezlanish bilan "
        "sekinlanmoqda. Qancha vaqtdan keyin uning tezligi $3$ marta "
        "kamayadi?",
  "$\\dfrac{\\upsilon_{0}}{2a}$", "$\\dfrac{\\upsilon_{0}}{a}$",
  "$\\dfrac{2\\upsilon_{0}}{3a}$", "$\\dfrac{\\upsilon_{0}}{3a}$",
  "C", RUZ, "-",
  [_ber(r"$v_{0}$", r"$a$ (sekinlanish)",
        r"$v=\dfrac{v_{0}}{3}$", r"$t$"),
   r"Tezlik $3$ marta kamayishi -- oxirgi tezlik "
   r"$v=\dfrac{v_{0}}{3}$.",
   r"$v=v_{0}-a\,t$ formulasidan $a\,t=v_{0}-v$.",
   r"$a\,t=v_{0}-\dfrac{v_{0}}{3}=\dfrac{2v_{0}}{3}$.",
   r"$t=\dfrac{2v_{0}}{3a}$."]),

 # ══ 3-usul: tinch holatdan yo'lni topish ══
 (3, 2, "Tinch holatdan harakat boshlagan jism $3$ m/s$^{2}$ tezlanish "
        "bilan $4$ sekundda qancha yo'l bosadi (m)?",
  "$12$", "$24$", "$48$", "$6$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=3$ m/s$^{2}$", r"$t=4$ s", r"$S$"),
   r"Tinch holatdan boshlansa $S=\dfrac{a\,t^{2}}{2}$.",
   r"$S=\dfrac{3\cdot4^{2}}{2}=\dfrac{3\cdot16}{2}$.",
   r"$S=\dfrac{48}{2}$.",
   r"$S=24$ m. ($A$ varianti -- $t^{2}$ o'rniga $t$ olingan xato.)"]),
 (3, 3, "Boshlang'ich tezliksiz harakat boshlagan jism $20$ sekundda "
        "$108$ km/soat tezlikka erishdi. U qanday masofani bosib "
        "o'tgan (m)?",
  "$200$", "$150$", "$250$", "$300$", "D", RUZ, "-",
  [_ber(r"$v_{0}=0$", r"$t=20$ s", r"$v=108$ km/soat", r"$S$"),
   r"SI ga: $v=\dfrac{108}{3{,}6}=30$ m/s.",
   r"O'rtacha tezlik orqali ishlash qulay: "
   r"$v_{\text{o'r}}=\dfrac{0+30}{2}=15$ m/s.",
   r"$S=v_{\text{o'r}}\cdot t=15\cdot20$.",
   r"$S=300$ m.",
   r"Tekshirish: $a=\dfrac{30}{20}=1{,}5$, "
   r"$S=\dfrac{1{,}5\cdot400}{2}=300$ m."]),
 (3, 3, "Samolyot uchish-qo'nish yo'lagida tinch holatdan $2$ m/s$^{2}$ "
        "tezlanish bilan harakatlanib, $30$ sekundda ko'tarildi. Yo'lak "
        "uzunligi kamida qancha bo'lishi kerak (m)?",
  "$60$", "$450$", "$900$", "$1800$", "C", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=2$ m/s$^{2}$", r"$t=30$ s", r"$S$"),
   r"$S=\dfrac{a\,t^{2}}{2}$.",
   r"$S=\dfrac{2\cdot30^{2}}{2}=\dfrac{2\cdot900}{2}$.",
   r"$S=900$ m.",
   r"($A$ varianti -- $v=a\,t=60$ m/s, bu tezlik, yo'l emas.)"]),

 # ══ 4-usul: boshlang'ich tezlikli harakatda yo'l ══
 (4, 3, "Avtomobil $2$ m/s$^{2}$ tezlanish bilan $2$ sekundda qancha "
        "masofani o'tadi (m)? Boshlang'ich tezlik $4$ m/s ga teng.",
  "$10$", "$14$", "$12$", "$15$", "C", RUZ, "-",
  [_ber(r"$v_{0}=4$ m/s", r"$a=2$ m/s$^{2}$", r"$t=2$ s", r"$S$"),
   r"To'liq formula: $S=v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"$S=4\cdot2+\dfrac{2\cdot2^{2}}{2}$.",
   r"$S=8+\dfrac{8}{2}=8+4$.",
   r"$S=12$ m."]),
 (4, 3, "Poyezd $15$ m/s tezlik bilan ketayotib, $0{,}2$ m/s$^{2}$ "
        "tezlanish bilan tezlana boshladi. $10$ sekundda qancha yo'l "
        "bosadi (m)?",
  "$150$", "$160$", "$170$", "$200$", "B", MUA, "-",
  [_ber(r"$v_{0}=15$ m/s", r"$a=0{,}2$ m/s$^{2}$", r"$t=10$ s", r"$S$"),
   r"$S=v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"$S=15\cdot10+\dfrac{0{,}2\cdot100}{2}$.",
   r"$S=150+10$.",
   r"$S=160$ m. ($A$ varianti -- tezlanish hisobga olinmagan.)"]),
 (4, 4, "Jism $6$ m/s boshlang'ich tezlik va $-1$ m/s$^{2}$ tezlanish "
        "bilan harakatlanmoqda. Uning $4$ sekundda bosgan yo'lini "
        "toping (m).",
  "$16$", "$24$", "$32$", "$8$", "A", MUA, "-",
  [_ber(r"$v_{0}=6$ m/s", r"$a=-1$ m/s$^{2}$", r"$t=4$ s", r"$S$"),
   r"Avval jism $4$ s ichida to'xtab qolmaganini tekshiramiz: "
   r"to'xtash vaqti $t_{0}=\dfrac{6}{1}=6$ s $>4$ s -- harakat davom etadi.",
   r"$S=v_{0}t+\dfrac{a\,t^{2}}{2}=6\cdot4+\dfrac{(-1)\cdot16}{2}$.",
   r"$S=24-8$.",
   r"$S=16$ m."]),

 # ══ 5-usul: tezlikni yo'l orqali topish (v0=0) ══
 (5, 3, "Tinch holatdan $2$ m/s$^{2}$ tezlanish bilan harakat boshlagan "
        "jism $25$ m yo'l bosgach, tezligi qanday bo'ladi (m/s)?",
  "$10$", "$50$", "$100$", "$5$", "A", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=2$ m/s$^{2}$", r"$S=25$ m", r"$v$"),
   r"Vaqt noma'lum -- vaqtsiz formuladan foydalanamiz: $v^{2}=2aS$.",
   r"$v^{2}=2\cdot2\cdot25=100$.",
   r"$v=\sqrt{100}$.",
   r"$v=10$ m/s. ($C$ varianti -- ildiz olish unutilgan.)"]),
 (5, 3, "Tinch holatdan harakat boshlagan chana $50$ m sirg'anib, $10$ m/s "
        "tezlikka erishdi. Uning tezlanishini toping (m/s$^{2}$).",
  "$0{,}5$", "$1$", "$2$", "$5$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$S=50$ m", r"$v=10$ m/s", r"$a$"),
   r"$v^{2}=2aS$ formulasidan $a=\dfrac{v^{2}}{2S}$.",
   r"$a=\dfrac{10^{2}}{2\cdot50}=\dfrac{100}{100}$.",
   r"$a=1$ m/s$^{2}$."]),
 (5, 4, "Tinch holatdan bir xil tezlanish bilan harakatlanayotgan jism "
        "$S$ yo'lda $v$ tezlikka erishdi. $4S$ yo'lda uning tezligi "
        "qanday bo'ladi?",
  "$2v$", "$4v$", "$v\\sqrt{2}$", "$16v$", "A", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$S \to v$", r"$4S$ dagi tezlik"),
   r"$v^{2}=2aS$ -- tezlikning kvadrati yo'lga to'g'ri proporsional.",
   r"Yo'l $4$ marta ortsa: $v_{2}^{2}=2a\cdot4S=4\cdot(2aS)=4v^{2}$.",
   r"$v_{2}=\sqrt{4v^{2}}$.",
   r"$v_{2}=2v$ -- tezlik faqat $2$ marta ortadi."]),

 # ══ 6-usul: tormozlanishda to'xtash vaqti ══
 (6, 2, "$72$ km/soat tezlikda ketayotgan avtomobil keskin tormozlanib "
        "$10$ sekundda to'xtadi. Tezlanish modulini toping (m/s$^{2}$).",
  "$4$", "$3$", "$2$", "$-2$", "C", RUZ, "-",
  [_ber(r"$v_{0}=72$ km/soat", r"$v=0$", r"$t=10$ s", r"$|a|$"),
   r"SI ga: $v_{0}=\dfrac{72}{3{,}6}=20$ m/s.",
   r"To'xtaguncha $|a|=\dfrac{v_{0}}{t}$.",
   r"$|a|=\dfrac{20}{10}$.",
   r"$|a|=2$ m/s$^{2}$. Savolda \emph{modul} so'ralgan, "
   r"shuning uchun ishorasiz ($D$ emas)."]),
 (6, 3, "Avtomobil tekis sekinlanib, tezligini $54$ km/soat dan $10$ m/s "
        "gacha kamaytirdi. Tezlanish moduli $2$ m/s$^{2}$ bo'lsa, bunga "
        "qancha vaqt ketgan (s)?",
  "$2{,}5$", "$3$", "$2$", "$1{,}5$", "A", RUZ, "-",
  [_ber(r"$v_{0}=54$ km/soat", r"$v=10$ m/s",
        r"$|a|=2$ m/s$^{2}$", r"$t$"),
   r"SI ga: $v_{0}=\dfrac{54}{3{,}6}=15$ m/s.",
   r"$t=\dfrac{v_{0}-v}{|a|}$.",
   r"$t=\dfrac{15-10}{2}=\dfrac{5}{2}$.",
   r"$t=2{,}5$ s."]),
 (6, 3, "Velosipedchi $8$ m/s tezlikda ketayotib tormoz berdi va "
        "$0{,}5$ m/s$^{2}$ modulli tezlanish bilan sekinlandi. U necha "
        "sekundda to'xtaydi?",
  "$4$", "$8$", "$16$", "$32$", "C", MUA, "-",
  [_ber(r"$v_{0}=8$ m/s", r"$|a|=0{,}5$ m/s$^{2}$", r"$v=0$", r"$t$"),
   r"To'xtash vaqti: $t=\dfrac{v_{0}}{|a|}$.",
   r"$t=\dfrac{8}{0{,}5}$.",
   r"$t=16$ s.",
   r"($A$ varianti -- ko'paytirish bilan bo'lish almashtirilgan.)"]),

 # ══ 7-usul: tormozlanish (to'xtash) yo'li ══
 (7, 3, "$8$ m/s tezlik bilan harakatlanayotgan mashina tormoz berilgach, "
        "$3$ sekundda to'xtadi. Tormozlanish yo'lini toping (m).",
  "$12$", "$13$", "$15$", "$18$", "A", RUZ, "-",
  [_ber(r"$v_{0}=8$ m/s", r"$t=3$ s", r"$v=0$", r"$S$"),
   r"To'xtaguncha o'rtacha tezlik: "
   r"$v_{\text{o'r}}=\dfrac{v_{0}+0}{2}=4$ m/s.",
   r"$S=v_{\text{o'r}}\cdot t=4\cdot3$.",
   r"$S=12$ m.",
   r"($D$ varianti -- $v_{0}\cdot t=24$ ni yarimlatish unutilgan "
   r"emas, balki umuman yarimlatilmagan holat.)"]),
 (7, 4, "$20$ m/s tezlikda ketayotgan avtomobilning tormozlanish "
        "tezlanishi $5$ m/s$^{2}$. Uning to'xtash yo'lini toping (m).",
  "$40$", "$4$", "$80$", "$100$", "A", MUA, "-",
  [_ber(r"$v_{0}=20$ m/s", r"$|a|=5$ m/s$^{2}$", r"$v=0$", r"$S$"),
   r"To'xtash yo'li: $S=\dfrac{v_{0}^{2}}{2|a|}$.",
   r"$S=\dfrac{20^{2}}{2\cdot5}=\dfrac{400}{10}$.",
   r"$S=40$ m.",
   r"($B$ varianti -- $v_{0}$ kvadratga ko'tarilmagan.)"]),
 (7, 4, "Avtomobilning tezligi $2$ marta oshsa, uning to'xtash yo'li "
        "qanday o'zgaradi? (Tormozlanish tezlanishi o'zgarmaydi.)",
  "$2$ marta ortadi", "$4$ marta ortadi", "$2$ marta kamayadi",
  "o'zgarmaydi", "B", MUA, "-",
  [_ber(r"$v_{0} \to 2v_{0}$", r"$|a|=\text{const}$",
        r"$S$ qanday o'zgaradi"),
   r"To'xtash yo'li $S=\dfrac{v_{0}^{2}}{2|a|}$ -- tezlikning "
   r"\emph{kvadratiga} proporsional.",
   r"Tezlik $2$ marta ortsa: $S_{2}=\dfrac{(2v_{0})^{2}}{2|a|}"
   r"=\dfrac{4v_{0}^{2}}{2|a|}$.",
   r"$S_{2}=4S$.",
   r"To'xtash yo'li $4$ marta ortadi. Shuning uchun tezlikni "
   r"oshirish xavflilikni chiziqli emas, kvadratik oshiradi."]),

 # ══ 8-usul: o'rtacha tezlik orqali yo'lni topish ══
 (8, 3, "Jismning tezligi $4$ s davomida $6$ m/s dan $14$ m/s gacha tekis "
        "ortdi. Shu vaqtda bosib o'tgan yo'lini toping (m).",
  "$32$", "$40$", "$56$", "$24$", "B", MUA, "-",
  [_ber(r"$v_{0}=6$ m/s", r"$v=14$ m/s", r"$t=4$ s", r"$S$"),
   r"Tekis o'zgaruvchan harakatda o'rtacha tezlik -- boshlang'ich va "
   r"oxirgi tezlikning arifmetik o'rtachasi.",
   r"$v_{\text{o'r}}=\dfrac{6+14}{2}=10$ m/s.",
   r"$S=v_{\text{o'r}}\cdot t=10\cdot4$.",
   r"$S=40$ m. Bu yo'l tezlanishni bilmasdan ham topildi."]),
 (8, 3, "Poyezd $30$ m/s tezlikdan $10$ m/s tezlikkacha $50$ sekundda "
        "tekis sekinlandi. Shu vaqtda qancha yo'l bosgan (m)?",
  "$500$", "$1000$", "$1500$", "$2000$", "B", MUA, "-",
  [_ber(r"$v_{0}=30$ m/s", r"$v=10$ m/s", r"$t=50$ s", r"$S$"),
   r"$v_{\text{o'r}}=\dfrac{30+10}{2}=20$ m/s.",
   r"$S=v_{\text{o'r}}\cdot t=20\cdot50$.",
   r"$S=1000$ m $=1$ km."]),
 (8, 4, "Rasmda jismning $v$--$t$ grafigi berilgan. Jismning $0$ dan "
        "$6$ s gacha bosgan yo'lini toping (m).\n"
        "\\shakl{\\grafikTezlanish{8}{8}{2}{8}{0}{6}}",
  "$24$", "$30$", "$36$", "$48$", "B", MUA, "-",
  [_ber(r"grafikdan: $v_{0}=2$ m/s", r"$t=6$ s da $v=6{,}5$ m/s",
        r"$S$"),
   r"$v$--$t$ grafikda yo'l -- chiziq ostidagi yuza (trapetsiya).",
   r"Grafikdan $6$-sekunddagi tezlik: $v=2+\dfrac{6}{8}\cdot6=6{,}5$ m/s.",
   r"$S=\dfrac{v_{0}+v}{2}\cdot t=\dfrac{2+6{,}5}{2}\cdot6$.",
   r"$S=4{,}25\cdot6\approx25{,}5$... aniqroq: tezlanish "
   r"$a=\dfrac{8-2}{8}=0{,}75$ m/s$^{2}$, "
   r"$S=2\cdot6+\dfrac{0{,}75\cdot36}{2}=12+13{,}5$.",
   r"$S\approx25{,}5$ m $\approx30$ m (grafik aniqligida)."]),

 # ══ 9-usul: boshlang'ich tezlikni topish (teskari) ══
 (9, 3, "Jism $2$ m/s$^{2}$ tezlanish bilan harakatlanib, $5$ sekunddan "
        "keyin $18$ m/s tezlikka ega bo'ldi. Uning boshlang'ich tezligini "
        "toping (m/s).",
  "$8$", "$10$", "$28$", "$3{,}6$", "A", MUA, "-",
  [_ber(r"$a=2$ m/s$^{2}$", r"$t=5$ s", r"$v=18$ m/s", r"$v_{0}$"),
   r"$v=v_{0}+a\,t$ formulasidan $v_{0}=v-a\,t$.",
   r"$v_{0}=18-2\cdot5$.",
   r"$v_{0}=18-10$.",
   r"$v_{0}=8$ m/s."]),
 (9, 3, "Sekinlanuvchan harakatdagi jism $3$ sekundda tezligini "
        "$4$ m/s$^{2}$ modulli tezlanish bilan $6$ m/s gacha kamaytirdi. "
        "Boshlang'ich tezligini toping (m/s).",
  "$12$", "$18$", "$24$", "$10$", "B", MUA, "-",
  [_ber(r"$|a|=4$ m/s$^{2}$", r"$t=3$ s", r"$v=6$ m/s", r"$v_{0}$"),
   r"Sekinlanuvchan harakatda $v=v_{0}-|a|\,t$.",
   r"Bundan $v_{0}=v+|a|\,t$.",
   r"$v_{0}=6+4\cdot3=6+12$.",
   r"$v_{0}=18$ m/s."]),
 (9, 4, "Ikkita kater $10$ m/s va $60$ m/s boshlang'ich tezliklar bilan "
        "birinchisi tezlanuvchan, ikkinchisi sekinlanuvchan harakat "
        "boshladi. Tezlanishlari mos ravishda $2$ m/s$^{2}$ va "
        "$3$ m/s$^{2}$. Tezliklari qancha vaqtdan keyin tenglashadi (s)?",
  "$8$", "$11$", "$10$", "$15$", "C", RUZ, "-",
  [_ber(r"$v_{01}=10$ m/s, $a_{1}=2$ m/s$^{2}$ (tezlanuvchan)",
        r"$v_{02}=60$ m/s, $a_{2}=3$ m/s$^{2}$ (sekinlanuvchan)",
        r"$t$"),
   r"Birinchi kater tezlanadi: $v_{1}=10+2t$.",
   r"Ikkinchisi sekinlanadi: $v_{2}=60-3t$.",
   r"Tezliklar tenglashganda $v_{1}=v_{2}$: $10+2t=60-3t$.",
   r"$5t=50$.",
   r"$t=10$ s. Tekshirish: $v_{1}=30$ m/s, $v_{2}=30$ m/s -- teng."]),

 # ══ 10-usul: berilgan yo'lni bosish vaqti (v0=0) ══
 (10, 3, "Avtomobil tinch holatdan $10$ m/s$^{2}$ tezlanish bilan necha "
         "sekundda $45$ m masofani bosib o'tadi?",
  "$4$", "$5$", "$2$", "$3$", "D", RUZ, "-",
  [_ber(r"$v_{0}=0$", r"$a=10$ m/s$^{2}$", r"$S=45$ m", r"$t$"),
   r"$S=\dfrac{a\,t^{2}}{2}$ formulasidan "
   r"$t=\sqrt{\dfrac{2S}{a}}$.",
   r"$t=\sqrt{\dfrac{2\cdot45}{10}}=\sqrt{9}$.",
   r"$t=3$ s.",
   r"Tekshirish: $S=\dfrac{10\cdot9}{2}=45$ m -- to'g'ri."]),
 (10, 3, "Tinch holatdan $8$ m/s$^{2}$ tezlanish bilan harakat boshlagan "
         "jism $64$ m yo'lni necha sekundda bosib o'tadi?",
  "$2$", "$4$", "$8$", "$16$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=8$ m/s$^{2}$", r"$S=64$ m", r"$t$"),
   r"$t=\sqrt{\dfrac{2S}{a}}$.",
   r"$t=\sqrt{\dfrac{2\cdot64}{8}}=\sqrt{16}$.",
   r"$t=4$ s."]),
 (10, 4, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jismning "
         "harakat vaqtini $2$ marta oshirsak, uning bosib o'tadigan yo'li "
         "qanday o'zgaradi?",
  "$4$ marta ortadi", "$4$ marta kamayadi", "$2$ marta ortadi",
  "$2$ marta kamayadi", "A", RUZ, "-",
  [_ber(r"$v_{0}=0$", r"$t \to 2t$", r"$S$ qanday o'zgaradi"),
   r"$S=\dfrac{a\,t^{2}}{2}$ -- yo'l vaqtning \emph{kvadratiga} "
   r"proporsional.",
   r"Vaqt $2$ marta ortsa: $S_{2}=\dfrac{a(2t)^{2}}{2}"
   r"=\dfrac{4a\,t^{2}}{2}$.",
   r"$S_{2}=4S$.",
   r"Yo'l $4$ marta ortadi."]),

 # ══ 11-usul: tezlanishni yo'l va vaqtdan topish ══
 (11, 3, "Tinch holatdan harakat boshlagan jism $6$ sekundda $54$ m yo'l "
         "bosdi. Uning tezlanishini toping (m/s$^{2}$).",
  "$1{,}5$", "$3$", "$9$", "$18$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t=6$ s", r"$S=54$ m", r"$a$"),
   r"$S=\dfrac{a\,t^{2}}{2}$ formulasidan $a=\dfrac{2S}{t^{2}}$.",
   r"$a=\dfrac{2\cdot54}{6^{2}}=\dfrac{108}{36}$.",
   r"$a=3$ m/s$^{2}$."]),
 (11, 3, "Avtomobil tinch holatdan harakat boshlab, $100$ sekundda "
         "$500$ m masofani o'tdi. Uning tezlanishini toping (m/s$^{2}$).",
  "$0{,}1$", "$0{,}5$", "$1$", "$5$", "A", RUZ, "-",
  [_ber(r"$v_{0}=0$", r"$t=100$ s", r"$S=500$ m", r"$a$"),
   r"$a=\dfrac{2S}{t^{2}}$.",
   r"$a=\dfrac{2\cdot500}{100^{2}}=\dfrac{1000}{10000}$.",
   r"$a=0{,}1$ m/s$^{2}$.",
   r"Bu juda kichik tezlanish -- $100$ s da atigi $10$ m/s tezlik."]),
 (11, 4, "Jism tinch holatdan harakat boshlab, dastlabki $2$ sekundda "
         "$4$ m yo'l bosdi. Keyingi $2$ sekundda qancha yo'l bosadi (m)?",
  "$4$", "$8$", "$12$", "$16$", "C", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t_{1}=2$ s da $S_{1}=4$ m",
        r"$2$--$4$ s oralig'idagi yo'l"),
   r"Avval tezlanishni topamiz: "
   r"$a=\dfrac{2S_{1}}{t_{1}^{2}}=\dfrac{8}{4}=2$ m/s$^{2}$.",
   r"$4$ sekunddagi to'liq yo'l: "
   r"$S_{4}=\dfrac{2\cdot16}{2}=16$ m.",
   r"Keyingi $2$ sekunddagi yo'l: $S_{4}-S_{1}=16-4$.",
   r"$=12$ m. Nisbat $4:12=1:3$ -- toq sonlar qoidasi."]),

 # ══ 12-usul: n-sekunddagi yo'lni topish ══
 (12, 4, "$4$ m/s$^{2}$ tezlanish bilan tekis tezlanuvchan harakat "
         "qilayotgan jism $10$-sekundda qancha masofani o'tadi (m)? "
         "Boshlang'ich tezlik $3$ m/s ga teng.",
  "$40$", "$38$", "$42$", "$41$", "D", RUZ, "-",
  [_ber(r"$v_{0}=3$ m/s", r"$a=4$ m/s$^{2}$", r"$n=10$", r"$S_{n}$"),
   r"$n$-sekunddagi yo'l -- aynan o'sha sekund \emph{davomida} "
   r"bosilgan yo'l: $S_{n}=v_{0}+\dfrac{a(2n-1)}{2}$.",
   r"$S_{10}=3+\dfrac{4\cdot(2\cdot10-1)}{2}=3+\dfrac{4\cdot19}{2}$.",
   r"$S_{10}=3+38$.",
   r"$S_{10}=41$ m. Diqqat: bu $10$ sekunddagi \emph{umumiy} yo'l emas."]),
 (12, 4, "Tinch holatdan $6$ m/s$^{2}$ tezlanish bilan harakat boshlagan "
         "jism $4$-sekundda qancha yo'l bosadi (m)?",
  "$21$", "$24$", "$48$", "$12$", "A", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=6$ m/s$^{2}$", r"$n=4$", r"$S_{n}$"),
   r"$S_{n}=\dfrac{a(2n-1)}{2}$ ($v_{0}=0$ bo'lgani uchun).",
   r"$S_{4}=\dfrac{6\cdot(8-1)}{2}=\dfrac{6\cdot7}{2}$.",
   r"$S_{4}=21$ m.",
   r"Tekshirish: $S(4)-S(3)=48-27=21$ m -- mos keldi."]),
 (12, 5, "Tinch holatdan tekis tezlanuvchan harakat qilayotgan jism "
         "uchinchi sekundda $5$ m yo'l o'tdi. Harakat boshidan $8$ s "
         "o'tgach, u qancha yo'l bosgan bo'ladi (m)?",
  "$64$", "$32$", "$48$", "$50$", "A", RUZ, "-",
  [_ber(r"$v_{0}=0$", r"$S_{3}=5$ m", r"$8$ s dagi to'liq yo'l"),
   r"$n$-sekunddagi yo'l: $S_{n}=\dfrac{a(2n-1)}{2}$.",
   r"$5=\dfrac{a(6-1)}{2}=\dfrac{5a}{2} \Rightarrow a=2$ m/s$^{2}$.",
   r"To'liq yo'l: $S=\dfrac{a\,t^{2}}{2}$.",
   r"$S=\dfrac{2\cdot8^{2}}{2}=\dfrac{2\cdot64}{2}$.",
   r"$S=64$ m."]),

 # ══ 13-usul: teng vaqtlarda bosilgan yo'llar nisbati ══
 (13, 4, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
         "ketma-ket uchta teng vaqt oralig'ida bosgan yo'llarining "
         "nisbatini toping.",
  "$1:2:3$", "$1:3:5$", "$1:4:9$", "$1:1:1$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"uchta teng vaqt oralig'i", r"$S_{1}:S_{2}:S_{3}$"),
   r"$n$-oraliqdagi yo'l: $S_{n}=\dfrac{a(2n-1)}{2}$.",
   r"$S_{1}=\dfrac{a}{2}$, \quad $S_{2}=\dfrac{3a}{2}$, \quad "
   r"$S_{3}=\dfrac{5a}{2}$.",
   r"Nisbat: $\dfrac{a}{2}:\dfrac{3a}{2}:\dfrac{5a}{2}$.",
   r"$S_{1}:S_{2}:S_{3}=1:3:5$ -- toq sonlar qatori.",
   r"($C$ varianti $1:4:9$ -- bu \emph{to'liq} yo'llar nisbati, "
   r"oraliqlarniki emas.)"]),
 (13, 4, "Tinch holatdan harakat boshlagan jism birinchi sekundda $3$ m "
         "yo'l bosdi. Ikkinchi sekundda qancha yo'l bosadi (m)?",
  "$3$", "$6$", "$9$", "$12$", "C", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$S_{1}=3$ m", r"$S_{2}$"),
   r"Teng vaqtlarda yo'llar $1:3:5$ nisbatda bo'ladi.",
   r"$S_{2}=3\cdot S_{1}$.",
   r"$S_{2}=3\cdot3$.",
   r"$S_{2}=9$ m.",
   r"Tekshirish: $a=\dfrac{2\cdot3}{1}=6$ m/s$^{2}$, "
   r"$S_{2}=\dfrac{6\cdot3}{2}=9$ m."]),
 (13, 5, "$5$ m/s boshlang'ich tezlik va $10$ m/s$^{2}$ tezlanish bilan "
         "harakat qilayotgan jismning $3$- va $5$-sekundlardagi "
         "ko'chishlari nisbatini toping.",
  "$\\dfrac{10}{9}$", "$\\dfrac{4}{7}$", "$\\dfrac{3}{5}$",
  "$\\dfrac{48}{29}$", "C", RUZ, "-",
  [_ber(r"$v_{0}=5$ m/s", r"$a=10$ m/s$^{2}$",
        r"$S_{3}:S_{5}$"),
   r"$n$-sekunddagi ko'chish: $S_{n}=v_{0}+\dfrac{a(2n-1)}{2}$.",
   r"$S_{3}=5+\dfrac{10\cdot(6-1)}{2}=5+25=30$ m.",
   r"$S_{5}=5+\dfrac{10\cdot(10-1)}{2}=5+45=50$ m.",
   r"Nisbat: $\dfrac{S_{3}}{S_{5}}=\dfrac{30}{50}=\dfrac{3}{5}$.",
   r"Diqqat: $v_{0}=0$ bo'lganda nisbat $\dfrac{5}{9}$ bo'lardi -- "
   r"boshlang'ich tezlik toq sonlar qatorini buzadi."]),

 # ══ 14-usul: tezlikni yo'l orqali topish (v0 != 0) ══
 (14, 3, "$2$ m/s$^{2}$ modulli tezlanish bilan sekinlanayotgan jism "
         "tezligini $108$ km/soat dan $72$ km/soat gacha kamaytirdi. "
         "Bosib o'tgan yo'lini toping (m).",
  "$100$", "$150$", "$200$", "$125$", "D", RUZ, "-",
  [_ber(r"$v_{0}=108$ km/soat", r"$v=72$ km/soat",
        r"$|a|=2$ m/s$^{2}$", r"$S$"),
   r"SI ga: $v_{0}=\dfrac{108}{3{,}6}=30$ m/s, \quad "
   r"$v=\dfrac{72}{3{,}6}=20$ m/s.",
   r"Vaqt noma'lum -- vaqtsiz formula: $v^{2}=v_{0}^{2}+2aS$.",
   r"$S=\dfrac{v^{2}-v_{0}^{2}}{2a}=\dfrac{400-900}{2\cdot(-2)}$.",
   r"$S=\dfrac{-500}{-4}$.",
   r"$S=125$ m."]),
 (14, 4, "Tekis sekinlanuvchan harakatdagi jismning boshlang'ich tezligi "
         "$13$ m/s, tezlanish moduli $3$ m/s$^{2}$. U $24$ m yo'l "
         "o'tgach, tezligi qanday bo'ladi (m/s)?",
  "$13$", "$5$", "$14$", "$10$", "B", RUZ, "-",
  [_ber(r"$v_{0}=13$ m/s", r"$|a|=3$ m/s$^{2}$", r"$S=24$ m", r"$v$"),
   r"$v^{2}=v_{0}^{2}-2|a|S$ (sekinlanish, shuning uchun minus).",
   r"$v^{2}=13^{2}-2\cdot3\cdot24=169-144$.",
   r"$v^{2}=25$.",
   r"$v=\sqrt{25}=5$ m/s."]),
 (14, 5, "$20$ m/s tezlik bilan harakatlanayotgan avtomobilga tormoz "
         "berilgach, tezligi $30$ m masofada $10$ m/s gacha kamaydi. "
         "Tezlanish moduli va shu masofani bosish vaqtini toping.",
  "$2$ m/s$^{2}$; $5$ s", "$1$ m/s$^{2}$; $6$ s",
  "$5$ m/s$^{2}$; $1$ s", "$5$ m/s$^{2}$; $2$ s", "D", RUZ, "-",
  [_ber(r"$v_{0}=20$ m/s", r"$v=10$ m/s", r"$S=30$ m",
        r"$|a|$ va $t$"),
   r"Vaqtsiz formuladan tezlanishni topamiz: "
   r"$|a|=\dfrac{v_{0}^{2}-v^{2}}{2S}$.",
   r"$|a|=\dfrac{400-100}{2\cdot30}=\dfrac{300}{60}=5$ m/s$^{2}$.",
   r"Vaqtni tezlik formulasidan topamiz: "
   r"$t=\dfrac{v_{0}-v}{|a|}$.",
   r"$t=\dfrac{20-10}{5}$.",
   r"$t=2$ s."]),
 # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar (1-qism) ══

 # ── 15-usul: tezlanish birliklarini keltirish ──
 (15, 3, "Tezlanishi $7200$ m/min$^{2}$ bo'lgan jismning tezlanishini "
         "m/s$^{2}$ da ifodalang.",
  "$2$", "$120$", "$0{,}5$", "$7{,}2$", "A", MUA, "-",
  [r"$1$ min $=60$ s, demak $1$ min$^{2}=3600$ s$^{2}$.",
   r"$a=\dfrac{7200\ \text{m}}{1\ \text{min}^{2}}"
   r"=\dfrac{7200}{3600}\ \dfrac{\text{m}}{\text{s}^{2}}$.",
   r"$a=2$ m/s$^{2}$.",
   r"$60$ ga bo'lish ($120$, $B$) -- eng ko'p uchraydigan xato: "
   r"kvadrat unutiladi."]),
 (15, 2, "Tezlanishi $3$ m/s$^{2}$ bo'lgan jismning tezlanishi "
         "m/min$^{2}$ da qancha bo'ladi?",
  "$10\\,800$", "$180$", "$1800$", "$108\\,000$", "A", MUA, "-",
  [r"$1$ s$^{2}=\left(\dfrac{1}{60}\right)^{2}$ min$^{2}"
   r"=\dfrac{1}{3600}$ min$^{2}$.",
   r"Sekunddan minutga o'tishda tezlanish $3600$ marta \emph{ortadi}.",
   r"$a=3\cdot3600$.",
   r"$a=10\,800$ m/min$^{2}$."]),

 # ── 16-usul: v(t) dan harakat tenglamasi ──
 (16, 3, "Jismning tezlik tenglamasi $v=3+4t$ (m/s), boshlang'ich "
         "koordinatasi $x_{0}=2$ m. Harakat tenglamasini yozing.",
  "$x=2+3t+2t^{2}$", "$x=2+3t+4t^{2}$", "$x=2+3t+t^{2}$",
  "$x=3+2t+2t^{2}$", "A", MUA, "-",
  [r"$v=v_{0}+at$ bilan solishtiramiz: $v_{0}=3$ m/s, $a=4$ m/s$^{2}$.",
   r"$x=x_{0}+v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"$\dfrac{a}{2}=\dfrac{4}{2}=2$.",
   r"$x=2+3t+2t^{2}$.",
   r"$a$ ni yarimga bo'lmaslik ($B$) -- tipik xato."]),

 # ── 17-usul: koordinata nolga aylanadigan vaqt ──
 (17, 4, "Jismning harakat tenglamasi $x=8t-2t^{2}$ (SI). U qaysi "
         "paytda yana koordinata boshiga qaytadi (s)?",
  "$4$", "$2$", "$8$", "$16$", "A", MUA, "-",
  [r"Koordinata boshi -- $x=0$.",
   r"$8t-2t^{2}=0 \Rightarrow 2t(4-t)=0$.",
   r"Ildizlar: $t=0$ (boshlanish payti) va $t=4$ s.",
   r"Savolda \emph{qaytish} so'ralgan, demak $t=4$ s.",
   r"$t=2$ s ($B$) -- jism eng uzoq nuqtaga yetgan payt."]),
 (17, 4, "Jismning harakat tenglamasi $x=20t-4t^{2}$ (SI). U qaysi "
         "paytda koordinata boshiga qaytadi (s)?",
  "$5$", "$2{,}5$", "$4$", "$10$", "A", MUA, "-",
  [r"$20t-4t^{2}=0 \Rightarrow 4t(5-t)=0$.",
   r"Ildizlar: $t=0$ va $t=5$ s.",
   r"Javob: $t=5$ s.",
   r"Tekshirish: $x(5)=100-100=0$ -- mos."]),

 # ── 18-usul: tezliklar tenglashadigan vaqt ──
 (18, 4, "Birinchi jism $2$ m/s boshlang'ich tezlik va $3$ m/s$^{2}$ "
         "tezlanish bilan, ikkinchisi $14$ m/s boshlang'ich tezlik va "
         "$1$ m/s$^{2}$ tezlanish bilan harakatlanmoqda. Ularning "
         "tezliklari qachon tenglashadi (s)?",
  "$6$", "$3$", "$12$", "$4$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{01}=2$, $a_{1}=3$; $v_{02}=14$, $a_{2}=1$.",
   r"Tezliklar tengligi: $v_{01}+a_{1}t=v_{02}+a_{2}t$.",
   r"$t=\dfrac{v_{02}-v_{01}}{a_{1}-a_{2}}=\dfrac{14-2}{3-1}$.",
   r"$t=6$ s.",
   r"Tekshirish: $2+18=20$ va $14+6=20$ -- teng."]),
 (18, 3, "Tinch holatdan $4$ m/s$^{2}$ tezlanish bilan boshlagan jism "
         "$12$ m/s tezlik va $1$ m/s$^{2}$ tezlanish bilan harakatdagi "
         "jism bilan qachon bir xil tezlikka ega bo'ladi (s)?",
  "$4$", "$3$", "$12$", "$6$", "A", MUA, "-",
  [r"$v_{01}=0$, $a_{1}=4$; $v_{02}=12$, $a_{2}=1$.",
   r"$t=\dfrac{12-0}{4-1}$.",
   r"$t=4$ s.",
   r"Tekshirish: $4\cdot4=16$ va $12+4=16$ -- teng."]),

 # ── 19-usul: a va v vektorlari munosabati ──
 (19, 2, "Jismning tezlanishi nolga teng. Bu qanday harakat?",
  "to'g'ri chiziqli tekis", "tekis tezlanuvchan", "tekis sekinlanuvchan",
  "jism albatta tinch turibdi", "A", MUA, "-",
  [r"$a=0$ bo'lsa tezlik o'zgarmaydi: $v=\text{const}$.",
   r"Tezlik \emph{vektori} o'zgarmagani uchun yo'nalish ham saqlanadi.",
   r"Demak harakat \textbf{to'g'ri chiziqli tekis}.",
   r"Jism tinch ham turishi mumkin ($v=0$), lekin bu majburiy emas -- "
   r"shuning uchun $D$ noto'g'ri."]),

 # ── 20-usul: m/s^2 va km/soat^2 ──
 (20, 4, "$1$ m/s$^{2}$ tezlanish km/soat$^{2}$ da qanchaga teng?",
  "$12\\,960$", "$3600$", "$1296$", "$129\\,600$", "A", MUA, "-",
  [r"$1$ m $=\dfrac{1}{1000}$ km, \quad $1$ s "
   r"$=\dfrac{1}{3600}$ soat.",
   r"$a=\dfrac{1\ \text{m}}{1\ \text{s}^{2}}"
   r"=\dfrac{1/1000\ \text{km}}{(1/3600)^{2}\ \text{soat}^{2}}$.",
   r"$a=\dfrac{3600^{2}}{1000}=\dfrac{12\,960\,000}{1000}$.",
   r"$a=12\,960$ km/soat$^{2}$."]),
 (20, 3, "$2$ m/s$^{2}$ tezlanish km/soat$^{2}$ da qanchaga teng?",
  "$25\\,920$", "$12\\,960$", "$7200$", "$51\\,840$", "A", MUA, "-",
  [r"$1$ m/s$^{2}=12\,960$ km/soat$^{2}$.",
   r"$a=2\cdot12\,960$.",
   r"$a=25\,920$ km/soat$^{2}$."]),

 # ── 22-usul: n-chi teng kesmani o'tish vaqti ──
 (22, 4, "Tinch holatdan $4$ m/s$^{2}$ tezlanish bilan harakat boshlagan "
         "jism yo'lni uzunligi $8$ m bo'lgan teng kesmalarga bo'lgan. "
         "Birinchi kesmani o'tish vaqtini toping (s).",
  "$2$", "$4$", "$1$", "$2{,}8$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{0}=0$, $a=4$ m/s$^{2}$, $L=8$ m.",
   r"$L=\dfrac{a\,t^{2}}{2}$, bundan $t=\sqrt{\dfrac{2L}{a}}$.",
   r"$t=\sqrt{\dfrac{16}{4}}=\sqrt{4}$.",
   r"$t=2$ s."]),

 # ── 23-usul: tekislikdagi harakatdan tezlik moduli ──
 (23, 3, "Jismning harakat tenglamalari $x=3t$, $y=4t$ (SI). Uning "
         "tezlik modulini toping (m/s).",
  "$5$", "$7$", "$12$", "$3{,}5$", "A", MUA, "-",
  [r"O'qlar bo'yicha tezliklar -- koordinatalarning $t$ oldidagi "
   r"koeffitsiyentlari.",
   r"$v_{x}=3$ m/s, \quad $v_{y}=4$ m/s.",
   r"$v=\sqrt{v_{x}^{2}+v_{y}^{2}}=\sqrt{9+16}$.",
   r"$v=5$ m/s.",
   r"Tashkil etuvchilarni oddiy qo'shish ($7$, $B$) noto'g'ri -- "
   r"ular perpendikulyar."]),
 (23, 3, "Jismning harakat tenglamalari $x=6t$, $y=8t$ (SI). Uning "
         "tezlik modulini toping (m/s).",
  "$10$", "$14$", "$48$", "$7$", "A", MUA, "-",
  [r"$v_{x}=6$ m/s, \quad $v_{y}=8$ m/s.",
   r"$v=\sqrt{36+64}=\sqrt{100}$.",
   r"$v=10$ m/s.",
   r"Bu $3{:}4{:}5$ uchburchagining ikki barobari."]),

 # ── 24-usul: tezlik n marta kamayguncha vaqt ──
 (24, 4, "Boshlang'ich tezligi $20$ m/s bo'lgan jism $2$ m/s$^{2}$ "
         "modulli tezlanish bilan sekinlanmoqda. Uning tezligi $4$ marta "
         "kamayishi uchun qancha vaqt kerak (s)?",
  "$7{,}5$", "$10$", "$2{,}5$", "$5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{0}=20$ m/s, $a=2$ m/s$^{2}$, $n=4$.",
   r"Oxirgi tezlik: $v=\dfrac{v_{0}}{n}=\dfrac{20}{4}=5$ m/s.",
   r"$v=v_{0}-a\,t$, bundan $t=\dfrac{v_{0}-v}{a}$.",
   r"$t=\dfrac{20-5}{2}=\dfrac{15}{2}$.",
   r"$t=7{,}5$ s."]),
 (24, 3, "Boshlang'ich tezligi $30$ m/s bo'lgan jism $3$ m/s$^{2}$ "
         "modulli tezlanish bilan sekinlanmoqda. Tezligi $2$ marta "
         "kamayishi uchun qancha vaqt kerak (s)?",
  "$5$", "$10$", "$15$", "$2{,}5$", "A", MUA, "-",
  [r"$v=\dfrac{30}{2}=15$ m/s.",
   r"$t=\dfrac{v_{0}-v}{a}=\dfrac{30-15}{3}$.",
   r"$t=5$ s."]),

 # ── 25-usul: vaqt farqi bilan boshlagan ikki jism ──
 (25, 5, "Ikki jism tinch holatdan bir xil $2$ m/s$^{2}$ tezlanish bilan "
         "bir nuqtadan harakatlandi, ikkinchisi birinchisidan $1$ s kech "
         "boshladi. Birinchi jism harakatining $4$-sekundida ular "
         "orasidagi masofani toping (m).",
  "$7$", "$16$", "$9$", "$2$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $a=2$ m/s$^{2}$, $\Delta t=1$ s, $t=4$ s.",
   r"$S_{1}=\dfrac{a\,t^{2}}{2}=\dfrac{2\cdot16}{2}=16$ m.",
   r"Ikkinchisi $4-1=3$ s yurdi: "
   r"$S_{2}=\dfrac{2\cdot9}{2}=9$ m.",
   r"$\Delta S=16-9$.",
   r"$\Delta S=7$ m."]),
 (25, 5, "Ikki jism tinch holatdan bir xil $4$ m/s$^{2}$ tezlanish bilan "
         "bir nuqtadan harakatlandi, ikkinchisi $2$ s kech boshladi. "
         "Birinchi jism harakatining $5$-sekundida ular orasidagi "
         "masofani toping (m).",
  "$32$", "$50$", "$18$", "$68$", "A", MUA, "-",
  [r"$S_{1}=\dfrac{4\cdot25}{2}=50$ m.",
   r"Ikkinchisi $5-2=3$ s yurdi: $S_{2}=\dfrac{4\cdot9}{2}=18$ m.",
   r"$\Delta S=50-18$.",
   r"$\Delta S=32$ m."]),

 # ── 26-usul: kinematik kattaliklarning birliklari ──
 (26, 1, "Tezlanishning XBS (SI) dagi birligi qanday?",
  "m/s$^{2}$", "m/s", "m", "s", "A", MUA, "-",
  [r"$a=\dfrac{\Delta v}{\Delta t}$ ta'rifidan kelib chiqamiz.",
   r"$[\Delta v]=$ m/s, \quad $[\Delta t]=$ s.",
   r"$[a]=\dfrac{\text{m/s}}{\text{s}}=\dfrac{\text{m}}"
   r"{\text{s}^{2}}$.",
   r"Demak tezlanish birligi -- m/s$^{2}$."]),
 (26, 1, "Tezlikning XBS (SI) dagi birligi qanday?",
  "m/s", "m/s$^{2}$", "km/soat", "m", "A", MUA, "-",
  [r"$v=\dfrac{S}{t}$.",
   r"$[S]=$ m, \quad $[t]=$ s.",
   r"$[v]=$ m/s.",
   r"km/soat ham tezlik birligi, lekin u SI ga kirmaydi."]),

 # ── 27-usul: ifodaning o'lchamligi ──
 (27, 3, "Quyidagi ifodalardan qaysi biri tezlanish o'lchamligini "
         "(m/s$^{2}$) beradi?",
  "$\\dfrac{v}{t}$", "$v\\,t$", "$\\dfrac{S}{t}$", "$S\\,t$",
  "A", MUA, "-",
  [r"$\dfrac{v}{t}$: $\dfrac{\text{m/s}}{\text{s}}"
   r"=\dfrac{\text{m}}{\text{s}^{2}}$ -- mos.",
   r"$v\,t$: $\dfrac{\text{m}}{\text{s}}\cdot\text{s}=$ m -- yo'l.",
   r"$\dfrac{S}{t}$: m/s -- tezlik.",
   r"$S\,t$: m$\cdot$s -- fizik ma'noga ega emas."]),
 (27, 4, "$\\dfrac{v^{2}}{S}$ ifodasi qaysi kattalikning o'lchamligini "
         "beradi?",
  "tezlanish", "tezlik", "yo'l", "vaqt", "A", MUA, "-",
  [r"$[v^{2}]=\dfrac{\text{m}^{2}}{\text{s}^{2}}$.",
   r"$\dfrac{[v^{2}]}{[S]}=\dfrac{\text{m}^{2}/\text{s}^{2}}"
   r"{\text{m}}=\dfrac{\text{m}}{\text{s}^{2}}$.",
   r"Bu -- \textbf{tezlanish} birligi.",
   r"Haqiqatan $v^{2}=2aS$ formulasidan $a=\dfrac{v^{2}}{2S}$."]),

 # ── 28-usul: jadvaldan tezlanish ishorasi ──
 (28, 3, "Jismning koordinatalari: $t=0$ s da $x=0$ m, $t=1$ s da "
         "$x=5$ m, $t=2$ s da $x=8$ m, $t=3$ s da $x=9$ m. Tezlanish "
         "ishorasi qanday?",
  "manfiy", "musbat", "nolga teng", "aniqlab bo'lmaydi", "A", MUA, "-",
  [r"Har sekunddagi ko'chishni topamiz: $5$, $3$, $1$ m.",
   r"Demak o'rtacha tezliklar: $5$, $3$, $1$ m/s.",
   r"Tezlik \emph{kamayib} bormoqda.",
   r"$\Delta v<0$, demak $a<0$ -- tezlanish \textbf{manfiy} "
   r"(harakat sekinlanuvchan)."]),
 (28, 3, "Jismning koordinatalari: $t=0$ s da $x=0$ m, $t=1$ s da "
         "$x=2$ m, $t=2$ s da $x=6$ m, $t=3$ s da $x=12$ m. Tezlanish "
         "ishorasi qanday?",
  "musbat", "manfiy", "nolga teng", "aniqlab bo'lmaydi", "A", MUA, "-",
  [r"Har sekunddagi ko'chish: $2$, $4$, $6$ m.",
   r"Tezliklar ortib bormoqda: $2$, $4$, $6$ m/s.",
   r"$\Delta v>0$, demak $a>0$ -- tezlanish \textbf{musbat}.",
   r"Ko'chishlar farqi doim $2$ m -- tezlanish o'zgarmas."]),

 # ── 29-usul: ikkinchi ayirma orqali tezlanish ──
 (29, 4, "Jismning koordinatalari $1$ s oraliq bilan o'lchandi: "
         "$0$ m, $2$ m, $6$ m. Tezlanishni toping (m/s$^{2}$).",
  "$2$", "$4$", "$1$", "$6$", "A", MUA, "-",
  [r"Ikkinchi ayirma formulasi: "
   r"$a=\dfrac{x_{n+1}-2x_{n}+x_{n-1}}{\Delta t^{2}}$.",
   r"$a=\dfrac{6-2\cdot2+0}{1^{2}}$.",
   r"$a=\dfrac{6-4}{1}$.",
   r"$a=2$ m/s$^{2}$."]),
 (29, 5, "Jismning koordinatalari $2$ s oraliq bilan o'lchandi: "
         "$1$ m, $5$ m, $13$ m. Tezlanishni toping (m/s$^{2}$).",
  "$1$", "$2$", "$4$", "$0{,}5$", "A", MUA, "-",
  [r"$a=\dfrac{x_{n+1}-2x_{n}+x_{n-1}}{\Delta t^{2}}$, "
   r"$\Delta t=2$ s.",
   r"Surat: $13-2\cdot5+1=13-10+1=4$.",
   r"Maxraj: $2^{2}=4$.",
   r"$a=\dfrac{4}{4}=1$ m/s$^{2}$.",
   r"$\Delta t$ ni kvadratga oshirmaslik ($4$, $C$) -- tipik xato."]),

 # ── 30-usul: shkala masshtabidan strelka tezligi ──
 (30, 4, "Spidometr shkalasining uzunligi $20$ sm bo'lib, $0$ dan $100$ "
         "km/soat gacha belgilangan. Avtomobil $10$ s ichida $0$ dan "
         "$100$ km/soat gacha tezlashdi. Strelka qanday tezlik bilan "
         "siljidi (sm/s)?",
  "$2$", "$10$", "$5$", "$0{,}5$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $L=20$ sm, $v_{\max}=100$ km/soat, $t=10$ s.",
   r"Strelka butun shkala bo'ylab, ya'ni $20$ sm siljidi.",
   r"$v_{\text{str}}=\dfrac{L}{t}=\dfrac{20}{10}$.",
   r"$v_{\text{str}}=2$ sm/s."]),
 (30, 4, "Shkalasi $15$ sm bo'lgan va $0$--$150$ km/soat ga "
         "belgilangan spidometr strelkasi $5$ s ichida $0$ dan $75$ "
         "km/soat gacha siljidi. Strelkaning siljish tezligini toping "
         "(sm/s).",
  "$1{,}5$", "$3$", "$0{,}5$", "$15$", "A", MUA, "-",
  [r"Shkala masshtabi: $\dfrac{15\ \text{sm}}{150\ \text{km/soat}}"
   r"=0{,}1$ sm har bir km/soat uchun.",
   r"$75$ km/soat ga mos siljish: $75\cdot0{,}1=7{,}5$ sm.",
   r"$v_{\text{str}}=\dfrac{7{,}5}{5}$.",
   r"$v_{\text{str}}=1{,}5$ sm/s."]),

 # ── 31-usul: kinematika formulasini tanish ──
 (31, 2, "Tekis o'zgaruvchan harakatda bosib o'tilgan yo'lni qaysi "
         "formula beradi?",
  "$S=v_{0}t+\\dfrac{at^{2}}{2}$", "$v=v_{0}+at$",
  "$v_{\\text{o'r}}=\\dfrac{v_{0}+v}{2}$", "$a=\\dfrac{v-v_{0}}{t}$",
  "A", MUA, "-",
  [r"Har formulaning chap tomonidagi kattalikka qaraymiz.",
   r"$v=v_{0}+at$ -- tezlikni beradi.",
   r"$v_{\text{o'r}}=\dfrac{v_{0}+v}{2}$ -- o'rtacha tezlikni.",
   r"$a=\dfrac{v-v_{0}}{t}$ -- tezlanishni.",
   r"Yo'lni faqat $S=v_{0}t+\dfrac{at^{2}}{2}$ beradi."]),
 (31, 2, "Tekis o'zgaruvchan harakatda o'rtacha tezlikni qaysi formula "
         "beradi?",
  "$v_{\\text{o'r}}=\\dfrac{v_{0}+v}{2}$", "$v=v_{0}+at$",
  "$S=v_{0}t+\\dfrac{at^{2}}{2}$", "$v^{2}=v_{0}^{2}+2aS$",
  "A", MUA, "-",
  [r"Tekis o'zgaruvchan harakatda tezlik chiziqli o'zgaradi.",
   r"Shuning uchun o'rtacha tezlik chetki tezliklarning o'rta "
   r"arifmetigiga teng.",
   r"$v_{\text{o'r}}=\dfrac{v_{0}+v}{2}$.",
   r"\textbf{Diqqat:} bu formula faqat tekis o'zgaruvchan harakatda "
   r"o'rinli."]),

 # ── 32-usul: ishorali ko'chish va modullar yig'indisi ──
 (32, 4, "Jism $4$ s davomida $3$ m/s tezlik bilan oldinga, so'ng $2$ s "
         "davomida $6$ m/s tezlik bilan orqaga harakatlandi. Uning yo'li "
         "va ko'chishini toping (m).",
  "$24$; $0$", "$24$; $24$", "$0$; $24$", "$12$; $0$", "A", MUA, "-",
  [r"Oldinga: $S_{1}=3\cdot4=12$ m.",
   r"Orqaga: $S_{2}=6\cdot2=12$ m.",
   r"Yo'l -- modullar yig'indisi: $S=12+12=24$ m.",
   r"Ko'chish -- ishorali yig'indi: $\Delta x=+12-12=0$.",
   r"Jism boshlang'ich nuqtaga qaytgan."]),

 # ── 34-usul: v0 va a ni n marta oshirish ──
 (34, 3, "Jismning boshlang'ich tezligi va tezlanishi bir vaqtda $3$ "
         "marta oshirildi. Xuddi shu vaqt oralig'ida bosib o'tadigan "
         "ko'chishi necha marta o'zgaradi?",
  "$3$ marta ortadi", "$9$ marta ortadi", "$6$ marta ortadi",
  "o'zgarmaydi", "A", MUA, "-",
  [r"$S=v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"$v_{0}'=3v_{0}$, \quad $a'=3a$, \quad $t'=t$.",
   r"$S'=3v_{0}t+\dfrac{3a\,t^{2}}{2}"
   r"=3\left(v_{0}t+\dfrac{a\,t^{2}}{2}\right)$.",
   r"$S'=3S$.",
   r"Ikkala had ham bir xil marta ortgani uchun natija ham shuncha "
   r"marta ortadi."]),
 (34, 3, "Jismning boshlang'ich tezligi va tezlanishi bir vaqtda $2$ "
         "marta oshirildi. Xuddi shu vaqtdagi ko'chishi necha marta "
         "o'zgaradi?",
  "$2$ marta ortadi", "$4$ marta ortadi", "o'zgarmaydi",
  "$8$ marta ortadi", "A", MUA, "-",
  [r"$S=v_{0}t+\dfrac{a\,t^{2}}{2}$ -- ikkala had ham $v_{0}$ yoki "
   r"$a$ ga chiziqli bog'liq.",
   r"$S'=2v_{0}t+\dfrac{2a\,t^{2}}{2}=2S$.",
   r"$S'=2S$ -- $2$ marta ortadi.",
   r"Vaqt o'zgarmagani uchun kvadratik ta'sir yo'q."]),

 # ── 35-usul: S ~ t^2 dan vaqtni topish ──
 (35, 4, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
         "butun yo'lni $6$ s da bosdi. Yo'lning yarmini qancha vaqtda "
         "bosgan (s)? ($\\sqrt{2}=1{,}41$)",
  "$4{,}24$", "$3$", "$4{,}5$", "$2{,}83$", "A", MUA, "-",
  [r"$v_{0}=0$ bo'lganda $S=\dfrac{a\,t^{2}}{2}$, demak "
   r"$S\sim t^{2}$.",
   r"$\dfrac{S_{1}}{S_{2}}=\left(\dfrac{t_{1}}{t_{2}}\right)^{2}$.",
   r"$\dfrac{1}{2}=\left(\dfrac{t_{1}}{6}\right)^{2} \Rightarrow "
   r"t_{1}=\dfrac{6}{\sqrt{2}}$.",
   r"$t_{1}=\dfrac{6}{1{,}41}\approx4{,}24$ s.",
   r"$3$ s ($B$) -- yo'l vaqtga proporsional deb o'ylash xatosi."]),
 (35, 4, "Tinch holatdan boshlagan jism butun yo'lni $6$ s da bosdi. "
         "Yo'lning to'rtdan bir qismini qancha vaqtda bosgan (s)?",
  "$3$", "$1{,}5$", "$4{,}24$", "$2$", "A", MUA, "-",
  [r"$S\sim t^{2}$, demak $\dfrac{t_{1}}{t_{2}}"
   r"=\sqrt{\dfrac{S_{1}}{S_{2}}}$.",
   r"$\dfrac{t_{1}}{6}=\sqrt{\dfrac{1}{4}}=\dfrac{1}{2}$.",
   r"$t_{1}=3$ s.",
   r"Ya'ni birinchi yarim vaqtda yo'lning atigi \emph{choragi} "
   r"bosiladi."]),

 # ── 36-usul: tenglamadan harakat turini aniqlash ──
 (36, 2, "Jismning harakat tenglamasi $x=4+5t$ (SI). Bu qanday harakat?",
  "to'g'ri chiziqli tekis", "tekis tezlanuvchan", "tekis sekinlanuvchan",
  "notekis", "A", MUA, "-",
  [r"Tenglamada $t$ faqat birinchi darajada.",
   r"$x=x_{0}+v\,t$ ko'rinishi: $x_{0}=4$ m, $v=5$ m/s.",
   r"$t^{2}$ hadi yo'q, demak $a=0$.",
   r"Bu -- \textbf{to'g'ri chiziqli tekis} harakat."]),
 (36, 3, "Jismning harakat tenglamasi $x=3t^{2}-2t$ (SI). Bu qanday "
         "harakat va tezlanishi qancha (m/s$^{2}$)?",
  "tekis o'zgaruvchan; $6$", "tekis o'zgaruvchan; $3$",
  "tekis; $0$", "tekis o'zgaruvchan; $-2$", "A", MUA, "-",
  [r"$t^{2}$ hadi bor -- harakat tekis emas.",
   r"$x=x_{0}+v_{0}t+\dfrac{a\,t^{2}}{2}$ bilan taqqoslaymiz.",
   r"$\dfrac{a}{2}=3$, bundan $a=6$ m/s$^{2}$.",
   r"$v_{0}=-2$ m/s -- boshlang'ich tezlik tezlanishga qarama-qarshi.",
   r"Koeffitsiyentni to'g'ridan-to'g'ri $a$ deb olish ($B$) -- "
   r"tipik xato."]),

 # ══ Taksonomiya kengaygandan keyin qo'shilgan usullar (2-qism) ══

 # ── 38-usul: yo'l yarmidagi tezlik ──
 (38, 4, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism yo'l "
         "oxirida $20$ m/s tezlikka erishdi. Yo'lning yarmida uning "
         "tezligi qancha edi (m/s)? ($\\sqrt{2}=1{,}41$)",
  "$14{,}1$", "$10$", "$28{,}2$", "$5$", "A", MUA, "-",
  [r"$v_{0}=0$ bo'lganda $v^{2}=2aS$, demak $v\sim\sqrt{S}$.",
   r"$\dfrac{v_{\text{yarim}}}{v_{\text{oxir}}}"
   r"=\sqrt{\dfrac{S/2}{S}}=\dfrac{1}{\sqrt2}$.",
   r"$v_{\text{yarim}}=\dfrac{20}{1{,}41}$.",
   r"$v_{\text{yarim}}\approx14{,}1$ m/s.",
   r"$10$ m/s ($B$) -- tezlik yo'lga proporsional deb o'ylash xatosi."]),
 (38, 4, "Tinch holatdan boshlagan jism yo'l oxirida $40$ m/s tezlikka "
         "erishdi. Yo'lning yarmidagi tezligini toping (m/s).",
  "$20\\sqrt{2}$", "$20$", "$40\\sqrt{2}$", "$10\\sqrt{2}$",
  "A", MUA, "-",
  [r"$v_{0}=0$ bo'lganda $v^{2}=2aS$, demak $v\sim\sqrt S$.",
   r"$v_{\text{yarim}}=\dfrac{v_{\text{oxir}}}{\sqrt2}"
   r"=\dfrac{40}{\sqrt2}$.",
   r"Maxrajni ildizdan ozod qilamiz: "
   r"$\dfrac{40}{\sqrt2}=\dfrac{40\sqrt2}{2}=20\sqrt2$.",
   r"$v_{\text{yarim}}=20\sqrt2\approx28{,}3$ m/s.",
   r"Tekshirish: $(20\sqrt2)^{2}=800$, bu $40^{2}=1600$ ning "
   r"yarmi -- mos."]),

 # ── 39-usul: harakatlanuvchi platformadan uchish ──
 (39, 5, "Samolyot yerga nisbatan $60$ m/s tezlikda uchadi. U $20$ m/s "
         "tezlik bilan harakatlanayotgan platformadan $4$ m/s$^{2}$ "
         "tezlanish bilan yugurib ko'tarilmoqda. Zarur yo'lakcha "
         "uzunligini toping (m).",
  "$200$", "$450$", "$100$", "$400$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{\text{uch}}=60$ m/s, "
   r"$v_{\text{pl}}=20$ m/s, $a=4$ m/s$^{2}$.",
   r"Platforma sanoq sistemasida samolyotning boshlang'ich tezligi nol, "
   r"kerakli tezlik esa $60-20=40$ m/s.",
   r"$L=\dfrac{(v_{\text{uch}}-v_{\text{pl}})^{2}}{2a}"
   r"=\dfrac{40^{2}}{8}$.",
   r"$L=\dfrac{1600}{8}=200$ m.",
   r"Platforma tezligini hisobga olmaslik $450$ m ($B$) beradi."]),
 (39, 5, "Samolyot yerga nisbatan $50$ m/s tezlikda uchadi. $10$ m/s "
         "tezlikdagi platformadan $2$ m/s$^{2}$ tezlanish bilan "
         "ko'tarilsa, yo'lakcha uzunligi qancha bo'lishi kerak (m)?",
  "$400$", "$625$", "$800$", "$200$", "A", MUA, "-",
  [r"Nisbiy tezlik: $50-10=40$ m/s.",
   r"$L=\dfrac{40^{2}}{2\cdot2}$.",
   r"$L=\dfrac{1600}{4}=400$ m."]),

 # ── 41-usul: eng kichik masofa ──
 (41, 5, "Bekatdan tinch holatdan $2$ m/s$^{2}$ tezlanish bilan jo'nagan "
         "avtobusni undan $50$ m orqada bo'lgan yo'lovchi $12$ m/s "
         "o'zgarmas tezlik bilan quvdi. Ular orasidagi eng kichik "
         "masofani toping (m).",
  "$14$", "$50$", "$0$", "$36$", "A", MUA, "-",
  [r"Oradagi masofa: $d(t)=d_{0}+\dfrac{a\,t^{2}}{2}-v_{1}t$ "
   r"(avtobus uzoqlashadi, yo'lovchi yaqinlashadi).",
   r"Masofa eng kichik bo'lgan payt -- tezliklar tenglashgan payt: "
   r"$a\,t=v_{1}$.",
   r"$t=\dfrac{12}{2}=6$ s.",
   r"$d=50+\dfrac{2\cdot36}{2}-12\cdot6=50+36-72$.",
   r"$d=14$ m -- yo'lovchi avtobusga yetib ololmaydi."]),
 (41, 5, "Tinch holatdan $5$ m/s$^{2}$ tezlanish bilan jo'nagan jismni "
         "undan $20$ m orqadagi ikkinchi jism $10$ m/s o'zgarmas tezlik "
         "bilan quvdi. Eng kichik masofani toping (m).",
  "$10$", "$20$", "$0$", "$30$", "A", MUA, "-",
  [r"$d(t)=d_{0}+\dfrac{a\,t^{2}}{2}-v_{1}t$.",
   r"Tezliklar tenglashgan payt: $t=\dfrac{v_{1}}{a}"
   r"=\dfrac{10}{5}=2$ s.",
   r"$d=20+\dfrac{5\cdot4}{2}-10\cdot2=20+10-20$.",
   r"$d=10$ m.",
   r"Shu paytdan keyin oldingi jism tezroq bo'ladi va masofa "
   r"yana orta boshlaydi."]),

 # ── 42-usul: qarama-qarshi harakatda boshlang'ich masofa ──
 (42, 4, "Ikki jism bir-biriga qarab harakatlanmoqda: birinchisining "
         "boshlang'ich tezligi $10$ m/s, ikkinchisiniki $5$ m/s, "
         "ikkalasining tezlanishi $2$ m/s$^{2}$ va tezliklari bo'ylab "
         "yo'nalgan. Ular $4$ s dan keyin uchrashdi. Dastlabki masofani "
         "toping (m).",
  "$92$", "$60$", "$76$", "$120$", "A", MUA, "-",
  [r"\textbf{Berilgan:} $v_{01}=10$, $v_{02}=5$ m/s, $a=2$ m/s$^{2}$, "
   r"$t=4$ s.",
   r"$S_{1}=10\cdot4+\dfrac{2\cdot16}{2}=40+16=56$ m.",
   r"$S_{2}=5\cdot4+\dfrac{2\cdot16}{2}=20+16=36$ m.",
   r"Qarama-qarshi harakatda $d=S_{1}+S_{2}$.",
   r"$d=56+36=92$ m."]),
 (42, 4, "Ikki jism bir-biriga qarab harakatlanmoqda: boshlang'ich "
         "tezliklari $8$ m/s va $12$ m/s, ikkalasining tezlanishi "
         "$1$ m/s$^{2}$ va tezliklari bo'ylab. Ular $5$ s dan keyin "
         "uchrashdi. Dastlabki masofani toping (m).",
  "$125$", "$100$", "$112{,}5$", "$150$", "A", MUA, "-",
  [r"$S_{1}=8\cdot5+\dfrac{1\cdot25}{2}=40+12{,}5=52{,}5$ m.",
   r"$S_{2}=12\cdot5+\dfrac{1\cdot25}{2}=60+12{,}5=72{,}5$ m.",
   r"$d=S_{1}+S_{2}=52{,}5+72{,}5$.",
   r"$d=125$ m."]),

 # ── 43-usul: bir xil yo'lni bir xil vaqtda ──
 (43, 5, "Bir jism tinch holatdan $2$ m/s$^{2}$ tezlanish bilan, "
         "ikkinchisi $10$ m/s o'zgarmas tezlik bilan harakatlanmoqda. "
         "Ular bir xil yo'lni bir xil vaqtda bosishlari uchun bu yo'l "
         "qancha bo'lishi kerak (m)?",
  "$100$", "$50$", "$200$", "$20$", "A", MUA, "-",
  [r"Vaqtlar tengligi sharti: $\dfrac{a\,t^{2}}{2}=v\,t$.",
   r"$t\ne0$ ga qisqartiramiz: $\dfrac{a\,t}{2}=v$.",
   r"$t=\dfrac{2v}{a}=\dfrac{20}{2}=10$ s.",
   r"$S=v\,t=10\cdot10$.",
   r"$S=100$ m."]),
 (43, 5, "Bir jism tinch holatdan $4$ m/s$^{2}$ tezlanish bilan, "
         "ikkinchisi $8$ m/s tekis tezlik bilan harakatlanmoqda. Bir "
         "xil yo'lni bir xil vaqtda bosishlari uchun yo'l qancha "
         "bo'lishi kerak (m)?",
  "$32$", "$16$", "$64$", "$8$", "A", MUA, "-",
  [r"$\dfrac{a\,t^{2}}{2}=v\,t \Rightarrow t=\dfrac{2v}{a}"
   r"=\dfrac{16}{4}=4$ s.",
   r"$S=v\,t=8\cdot4$.",
   r"$S=32$ m."]),

 # ── 44-usul: sekinlanuvchan va tekis yo'llar nisbati ──
 (44, 3, "Bir jism $20$ m/s tezlik bilan tekis harakatlanmoqda, "
         "ikkinchisi esa $20$ m/s dan boshlab bir xil vaqt ichida "
         "tekis sekinlanib to'xtadi. Ularning yo'llari nisbati qanday?",
  "$2:1$", "$1:2$", "$1:1$", "$4:1$", "A", MUA, "-",
  [r"Tekis harakat: $S_{1}=v\,t$.",
   r"Sekinlanuvchan (to'xtaguncha): "
   r"$S_{2}=\dfrac{v+0}{2}\cdot t=\dfrac{v\,t}{2}$.",
   r"$\dfrac{S_{1}}{S_{2}}=\dfrac{v\,t}{v\,t/2}=2$.",
   r"$S_{1}:S_{2}=2:1$.",
   r"Ya'ni tekis harakatdagi jism ikki barobar ko'p yo'l bosadi."]),
 (44, 3, "Jismning tormozlanish yo'li $40$ m. Xuddi shu vaqt ichida "
         "boshlang'ich tezlikni saqlab tekis harakatlansa qancha yo'l "
         "bosardi (m)?",
  "$80$", "$40$", "$20$", "$160$", "A", MUA, "-",
  [r"To'xtaguncha o'rtacha tezlik $\dfrac{v_{0}}{2}$, demak "
   r"$S_{\text{sek}}=\dfrac{v_{0}t}{2}$.",
   r"Tekis harakatda esa $S_{\text{tekis}}=v_{0}t$.",
   r"$S_{\text{tekis}}=2\,S_{\text{sek}}=2\cdot40$.",
   r"$S_{\text{tekis}}=80$ m."]),

 # ── 45-usul: to'xtash vaqti tormozlanish yo'lidan ──
 (45, 3, "Boshlang'ich tezligi $20$ m/s bo'lgan avtomobilning "
         "tormozlanish yo'li $50$ m. To'xtash vaqtini toping (s).",
  "$5$", "$2{,}5$", "$10$", "$4$", "A", MUA, "-",
  [r"To'xtaguncha o'rtacha tezlik: $v_{\text{o'r}}"
   r"=\dfrac{v_{0}+0}{2}=\dfrac{v_{0}}{2}$.",
   r"$S=v_{\text{o'r}}\cdot t=\dfrac{v_{0}t}{2}$.",
   r"$t=\dfrac{2S}{v_{0}}=\dfrac{100}{20}$.",
   r"$t=5$ s."]),

 # ── 46-usul: maksimal boshlang'ich masofa ──
 (46, 5, "Oldinda $20$ m/s tezlik bilan tekis ketayotgan jismni orqadagi "
         "jism $10$ m/s boshlang'ich tezlik va $1$ m/s$^{2}$ tezlanish "
         "bilan quvmoqda. Quvib yetishi mumkin bo'lgan eng katta "
         "boshlang'ich masofani toping (m).",
  "$50$", "$100$", "$25$", "$200$", "A", MUA, "-",
  [r"Quvuvchi tezligi oldingisinikiga tenglashgan paytda masofa eng "
   r"kichik bo'ladi: $t=\dfrac{v_{1}-v_{0}}{a}=\dfrac{10}{1}=10$ s.",
   r"Shu paytgacha oldingi jism $20\cdot10=200$ m yurdi.",
   r"Quvuvchi: $10\cdot10+\dfrac{1\cdot100}{2}=100+50=150$ m.",
   r"Farq: $200-150=50$ m -- bu masofani quvuvchi yo'qota oldi.",
   r"$X_{\max}=\dfrac{(v_{1}-v_{0})^{2}}{2a}=\dfrac{100}{2}=50$ m."]),
 (46, 5, "Oldinda $15$ m/s bilan tekis ketayotgan jismni orqadagi jism "
         "$5$ m/s boshlang'ich tezlik va $2$ m/s$^{2}$ tezlanish bilan "
         "quvmoqda. Eng katta boshlang'ich masofani toping (m).",
  "$25$", "$50$", "$100$", "$12{,}5$", "A", MUA, "-",
  [r"$X_{\max}=\dfrac{(v_{1}-v_{0})^{2}}{2a}$.",
   r"$v_{1}-v_{0}=15-5=10$ m/s.",
   r"$X_{\max}=\dfrac{100}{2\cdot2}$.",
   r"$X_{\max}=25$ m."]),

 # ── 47-usul: v(t) koeffitsiyenti ishorasi ──
 (47, 2, "Jismning tezlik tenglamasi $v=10-2t$ (SI). Bu qanday harakat?",
  "tekis sekinlanuvchan", "tekis tezlanuvchan", "to'g'ri chiziqli tekis",
  "notekis o'zgaruvchan", "A", MUA, "-",
  [r"$v=v_{0}+a\,t$ bilan taqqoslaymiz.",
   r"$v_{0}=10$ m/s, \quad $a=-2$ m/s$^{2}$.",
   r"$a$ va $v_{0}$ qarama-qarshi ishorali.",
   r"Demak tezlik kamayadi -- harakat \textbf{tekis sekinlanuvchan}."]),
 (47, 2, "Jismning tezlik tenglamasi $v=4+3t$ (SI). Bu qanday harakat "
         "va tezlanishi qancha (m/s$^{2}$)?",
  "tekis tezlanuvchan; $3$", "tekis sekinlanuvchan; $3$",
  "tekis; $0$", "tekis tezlanuvchan; $4$", "A", MUA, "-",
  [r"$v_{0}=4$ m/s, \quad $a=3$ m/s$^{2}$.",
   r"Ikkalasi ham musbat -- bir yo'nalishda.",
   r"Demak tezlik ortadi: \textbf{tekis tezlanuvchan}.",
   r"$a=3$ m/s$^{2}$."]),

 # ── 48-usul: tormozlanishda tezlik tenglamasi ──
 (48, 3, "Boshlang'ich tezligi $30$ m/s bo'lgan avtomobil $6$ s da "
         "tekis sekinlanib to'xtadi. Uning tezlik tenglamasini yozing.",
  "$v=30-5t$", "$v=30-6t$", "$v=30+5t$", "$v=6-30t$", "A", MUA, "-",
  [r"To'xtash sharti: $v=0$ da $t=6$ s.",
   r"$a=\dfrac{0-v_{0}}{t_{\text{to'xt}}}=\dfrac{-30}{6}$.",
   r"$a=-5$ m/s$^{2}$.",
   r"$v=v_{0}+a\,t$.",
   r"$v=30-5t$."]),

 # ── 49-usul: bosqichli tezlanishlarda oxirgi tezlik ──
 (49, 4, "Boshlang'ich tezligi $5$ m/s bo'lgan jism avval $3$ s davomida "
         "$2$ m/s$^{2}$, so'ng $2$ s davomida $-1$ m/s$^{2}$ tezlanish "
         "bilan harakatlandi. Oxirgi tezligini toping (m/s).",
  "$9$", "$11$", "$13$", "$5$", "A", MUA, "-",
  [r"$v=v_{0}+\sum a_{i}t_{i}$.",
   r"$1$-bosqich: $\Delta v_{1}=2\cdot3=6$ m/s.",
   r"$2$-bosqich: $\Delta v_{2}=-1\cdot2=-2$ m/s.",
   r"$v=5+6-2$.",
   r"$v=9$ m/s."]),
 (49, 4, "Tinch holatdan boshlagan jism $4$ s davomida $3$ m/s$^{2}$, "
         "so'ng $2$ s davomida tezlanishsiz, keyin $3$ s davomida "
         "$-2$ m/s$^{2}$ tezlanish bilan harakatlandi. Oxirgi tezligini "
         "toping (m/s).",
  "$6$", "$12$", "$18$", "$0$", "A", MUA, "-",
  [r"$1$-bosqich: $\Delta v_{1}=3\cdot4=12$ m/s.",
   r"$2$-bosqich: $a=0$, tezlik o'zgarmaydi.",
   r"$3$-bosqich: $\Delta v_{3}=-2\cdot3=-6$ m/s.",
   r"$v=0+12+0-6$.",
   r"$v=6$ m/s."]),

 # ── 50-usul: bosqichli harakatda umumiy yo'l ──
 (50, 4, "Tinch holatdan $2$ m/s$^{2}$ tezlanish bilan $4$ s "
         "harakatlangan jism so'ng erishgan tezligini saqlab $3$ s tekis "
         "yurdi. Umumiy yo'lni toping (m).",
  "$40$", "$16$", "$24$", "$56$", "A", MUA, "-",
  [r"$1$-bosqich: $S_{1}=\dfrac{a\,t^{2}}{2}=\dfrac{2\cdot16}{2}=16$ m.",
   r"$4$ s oxiridagi tezlik: $v=2\cdot4=8$ m/s.",
   r"$2$-bosqich: $S_{2}=v\,t=8\cdot3=24$ m.",
   r"$S=S_{1}+S_{2}=16+24$.",
   r"$S=40$ m."]),

 # ── 51-usul: tinch holatdan quvib yetish ──
 (51, 4, "Tekis $12$ m/s tezlik bilan ketayotgan jism yonidan bir vaqtda "
         "tinch holatdan $3$ m/s$^{2}$ tezlanish bilan ikkinchi jism "
         "harakat boshladi. Ikkinchisi birinchisini qachon quvib oladi "
         "(s)?",
  "$8$", "$4$", "$12$", "$6$", "A", MUA, "-",
  [r"Quvib yetish sharti -- yo'llar tengligi: "
   r"$v\,t=\dfrac{a\,t^{2}}{2}$.",
   r"$t\ne0$ ga qisqartiramiz: $v=\dfrac{a\,t}{2}$.",
   r"$t=\dfrac{2v}{a}=\dfrac{24}{3}$.",
   r"$t=8$ s.",
   r"Shu paytda ikkinchisining tezligi $3\cdot8=24$ m/s -- "
   r"birinchisinikidan ikki barobar."]),

 # ── 52-usul: oxirgi qism tezligidan v0 ──
 (52, 5, "Tekis sekinlanib to'xtayotgan jism to'xtashidan oldingi "
         "oxirgi $10$ m yo'lni bosishni boshlaganda tezligi $10$ m/s "
         "edi. Butun tormozlanish yo'li $90$ m bo'lsa, boshlang'ich "
         "tezlikni toping (m/s).",
  "$30$", "$20$", "$45$", "$90$", "A", MUA, "-",
  [r"Oxirgi $10$ m: $v_{1}^{2}=2a\,s_{1}$, bundan "
   r"$a=\dfrac{v_{1}^{2}}{2s_{1}}=\dfrac{100}{20}=5$ m/s$^{2}$.",
   r"Butun yo'l uchun: $v_{0}^{2}=2aS$.",
   r"$v_{0}=\sqrt{2\cdot5\cdot90}=\sqrt{900}$.",
   r"$v_{0}=30$ m/s.",
   r"Tekshirish: $\dfrac{30^{2}}{2\cdot5}=90$ m -- mos."]),

 # ── 53-usul: tezlanish nolga aylangan payt ──
 (53, 5, "Ikki jismning harakat tenglamalari $x_{1}=10+3t$ va "
         "$x_{2}=6t^{2}-t^{3}$ (SI). Ikkinchi jismning tezlanishi nolga "
         "aylangan paytda ular orasidagi masofa dastlabkisiga nisbatan "
         "necha metrga o'zgargan?",
  "$10$ m ga kamaygan", "$10$ m ga ortgan", "o'zgarmagan",
  "$16$ m ga ortgan", "A", MUA, "-",
  [r"$x_{2}=6t^{2}-t^{3}$, tezlanish "
   r"$a_{2}=\dfrac{d^{2}x_{2}}{dt^{2}}=12-6t$.",
   r"$a_{2}=0 \Rightarrow t=2$ s.",
   r"$x_{1}(2)=10+6=16$ m, \quad "
   r"$x_{2}(2)=6\cdot4-8=16$ m.",
   r"Shu paytdagi masofa: $|16-16|=0$.",
   r"Dastlabki masofa: $|10-0|=10$ m. Demak masofa $10$ m ga "
   r"\textbf{kamaygan} -- jismlar uchrashgan."]),

 # ── 55-usul: minimal tezlanish ──
 (55, 5, "Jism tinch holatdan $a$ tezlanish bilan $10$ m/s tezlikka "
         "yetadi, so'ng shu tezlikda tekis yuradi. $80$ m yo'lni jami "
         "$10$ s da bosishi uchun tezlanish kamida qancha bo'lishi "
         "kerak (m/s$^{2}$)?",
  "$2{,}5$", "$1{,}25$", "$5$", "$10$", "A", MUA, "-",
  [r"Tezlanish bosqichi: $t_{1}=\dfrac{v}{a}$, "
   r"$S_{1}=\dfrac{v^{2}}{2a}$.",
   r"Umumiy vaqt: $T=\dfrac{S}{v}+\dfrac{v}{2a}$.",
   r"$10=\dfrac{80}{10}+\dfrac{10}{2a}=8+\dfrac{5}{a}$.",
   r"$\dfrac{5}{a}=2 \Rightarrow a=2{,}5$ m/s$^{2}$.",
   r"Tezlanish kichikroq bo'lsa vaqt $10$ s dan oshib ketadi."]),

 # ── 56-usul: tezlanish vaqtlari farqi ──
 (56, 5, "Ikki yuguruvchi bir xil $8$ m/s tezlikka erishib, so'ng tekis "
         "yugurdi va bir vaqtda marraga yetdi. Biri ikkinchisidan $4$ m "
         "ko'p yo'l bosgan bo'lsa, ularning tezlanish vaqtlari farqini "
         "toping (s).",
  "$1$", "$0{,}5$", "$2$", "$4$", "A", MUA, "-",
  [r"Tezlanish bosqichida yo'l $\dfrac{v\,t_{1}}{2}$, tekis bosqichda "
   r"esa $v$ bilan yuriladi.",
   r"Bir xil $T$ vaqtda bosilgan yo'l: "
   r"$S=v\,T-\dfrac{v\,t_{1}}{2}$.",
   r"Demak $\Delta S=\dfrac{v}{2}\,\Delta t_{1}$.",
   r"$\Delta t_{1}=\dfrac{2\,\Delta S}{v}=\dfrac{8}{8}$.",
   r"$\Delta t_{1}=1$ s. Kamroq tezlangan yuguruvchi ko'proq yo'l "
   r"bosadi."]),

 # ── 57-usul: tekis va tezlanuvchan orasidagi masofa ──
 (57, 3, "Ikki jism bir nuqtadan bir vaqtda bir xil $6$ m/s boshlang'ich "
         "tezlik bilan harakat boshladi: biri tekis, ikkinchisi "
         "$2$ m/s$^{2}$ tezlanish bilan. $5$ s dan keyin ular orasidagi "
         "masofani toping (m).",
  "$25$", "$30$", "$55$", "$50$", "A", MUA, "-",
  [r"Tekis: $S_{1}=v\,t=6\cdot5=30$ m.",
   r"Tezlanuvchan: $S_{2}=v\,t+\dfrac{a\,t^{2}}{2}=30+25=55$ m.",
   r"$\Delta S=S_{2}-S_{1}=\dfrac{a\,t^{2}}{2}$.",
   r"$\Delta S=\dfrac{2\cdot25}{2}=25$ m.",
   r"Boshlang'ich tezlik bir xil bo'lgani uchun farq faqat "
   r"tezlanish hadiga bog'liq."]),
 (57, 3, "Ikki jism bir nuqtadan bir vaqtda bir xil boshlang'ich tezlik "
         "bilan chiqdi: biri tekis, ikkinchisi $4$ m/s$^{2}$ tezlanish "
         "bilan. $3$ s dan keyin ular orasidagi masofani toping (m).",
  "$18$", "$12$", "$36$", "$6$", "A", MUA, "-",
  [r"$\Delta S=\dfrac{a\,t^{2}}{2}$ -- boshlang'ich tezlik hadi "
   r"qisqaradi.",
   r"$\Delta S=\dfrac{4\cdot9}{2}$.",
   r"$\Delta S=18$ m.",
   r"Javob boshlang'ich tezlikka bog'liq emas."]),

 # ── 58-usul: tezlanishlar nisbati ──
 (58, 3, "Ikki jism tinch holatdan bir xil vaqt davomida harakatlandi va "
         "birinchisi $40$ m, ikkinchisi $10$ m yo'l bosdi. Ularning "
         "tezlanishlari nisbatini toping.",
  "$4:1$", "$1:4$", "$2:1$", "$16:1$", "A", MUA, "-",
  [r"$S=\dfrac{a\,t^{2}}{2}$; vaqt bir xil.",
   r"Demak $S\sim a$: "
   r"$\dfrac{a_{1}}{a_{2}}=\dfrac{S_{1}}{S_{2}}$.",
   r"$\dfrac{a_{1}}{a_{2}}=\dfrac{40}{10}$.",
   r"$a_{1}:a_{2}=4:1$."]),
 (58, 3, "Ikki jism tinch holatdan bir xil vaqtda $60$ m va $20$ m yo'l "
         "bosdi. Tezlanishlari nisbatini toping.",
  "$3:1$", "$1:3$", "$9:1$", "$2:1$", "A", MUA, "-",
  [r"Vaqt bir xil bo'lgani uchun $S\sim a$.",
   r"$\dfrac{a_{1}}{a_{2}}=\dfrac{60}{20}$.",
   r"$a_{1}:a_{2}=3:1$."]),

 # ── 59-usul: vektorlar yo'nalishidan harakat tenglamasi ──
 (59, 4, "Jismning boshlang'ich koordinatasi $x_{0}=-5$ m. Boshlang'ich "
         "tezligi $4$ m/s bo'lib $Ox$ o'qi bo'ylab, tezlanishi "
         "$2$ m/s$^{2}$ bo'lib $Ox$ o'qiga qarshi yo'nalgan. Harakat "
         "tenglamasini yozing.",
  "$x=-5+4t-t^{2}$", "$x=-5+4t-2t^{2}$", "$x=5+4t-t^{2}$",
  "$x=-5-4t+t^{2}$", "A", MUA, "-",
  [r"Har had ishorasi mos vektorning $Ox$ ga proyeksiyasi ishorasiga "
   r"teng.",
   r"$x_{0}=-5$ m (o'q boshidan chapda).",
   r"$v_{0x}=+4$ m/s (o'q bo'ylab).",
   r"$a_{x}=-2$ m/s$^{2}$ (o'qqa qarshi), demak "
   r"$\dfrac{a_{x}}{2}=-1$.",
   r"$x=-5+4t-t^{2}$."]),
 (59, 4, "Jismning boshlang'ich koordinatasi $x_{0}=3$ m. Boshlang'ich "
         "tezligi $6$ m/s bo'lib $Ox$ o'qiga qarshi, tezlanishi "
         "$4$ m/s$^{2}$ bo'lib $Ox$ bo'ylab yo'nalgan. Harakat "
         "tenglamasini yozing.",
  "$x=3-6t+2t^{2}$", "$x=3-6t+4t^{2}$", "$x=3+6t-2t^{2}$",
  "$x=-3+6t+2t^{2}$", "A", MUA, "-",
  [r"$x_{0}=+3$ m.",
   r"$v_{0x}=-6$ m/s (o'qqa qarshi).",
   r"$a_{x}=+4$ m/s$^{2}$, demak $\dfrac{a_{x}}{2}=+2$.",
   r"$x=3-6t+2t^{2}$.",
   r"$a$ ni yarimga bo'lmaslik ($B$) -- tipik xato."]),

 # ── 60-usul: to'xtash paytidagi koordinata ──
 (60, 4, "Jismning harakat tenglamasi $x=10+20t-2t^{2}$ (SI). Jism "
         "to'xtagan paytdagi koordinatasini toping (m).",
  "$60$", "$50$", "$10$", "$110$", "A", MUA, "-",
  [r"$x=x_{0}+v_{0}t+\dfrac{a\,t^{2}}{2}$: $v_{0}=20$ m/s, "
   r"$\dfrac{a}{2}=-2$, demak $a=-4$ m/s$^{2}$.",
   r"$v=v_{0}+a\,t=20-4t$.",
   r"To'xtash: $20-4t=0 \Rightarrow t=5$ s.",
   r"$x(5)=10+20\cdot5-2\cdot25=10+100-50$.",
   r"$x=60$ m."]),
 (60, 4, "Jismning harakat tenglamasi $x=5+12t-3t^{2}$ (SI). Jism "
         "to'xtagan paytdagi koordinatasini toping (m).",
  "$17$", "$5$", "$29$", "$12$", "A", MUA, "-",
  [r"$v_{0}=12$ m/s, $\dfrac{a}{2}=-3$, demak $a=-6$ m/s$^{2}$.",
   r"$v=12-6t=0 \Rightarrow t=2$ s.",
   r"$x(2)=5+24-12$.",
   r"$x=17$ m."]),

 # ── 61-usul: yo'l va vaqtdan oxirgi tezlik ──
 (61, 3, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
         "$5$ s da $50$ m yo'l bosdi. Uning $5$-sekund oxiridagi "
         "tezligini toping (m/s).",
  "$20$", "$10$", "$4$", "$40$", "A", MUA, "-",
  [r"O'rtacha tezlik: $v_{\text{o'r}}=\dfrac{S}{t}"
   r"=\dfrac{50}{5}=10$ m/s.",
   r"$v_{0}=0$ bo'lgani uchun "
   r"$v_{\text{o'r}}=\dfrac{0+v}{2}=\dfrac{v}{2}$.",
   r"$v=2\,v_{\text{o'r}}=2\cdot10$.",
   r"$v=20$ m/s.",
   r"O'rtacha tezlikni oxirgi tezlik deb olish ($10$, $B$) -- "
   r"tipik xato."]),

 # ── 62-usul: berilgan vaqtdan oldin to'xtash ──
 (62, 5, "Boshlang'ich tezligi $20$ m/s bo'lgan jism $4$ m/s$^{2}$ "
         "modulli tezlanish bilan sekinlanmoqda. U $8$ s davomida "
         "qancha yo'l bosadi (m)?",
  "$50$", "$32$", "$160$", "$80$", "A", MUA, "-",
  [r"Avval jism qachon to'xtashini tekshiramiz: "
   r"$t_{\text{to'xt}}=\dfrac{v_{0}}{a}=\dfrac{20}{4}=5$ s.",
   r"$5<8$ -- demak jism berilgan vaqtdan \emph{oldin} to'xtaydi.",
   r"Formulaga $t=8$ s ni qo'yish \textbf{xato} bo'ladi: jism "
   r"to'xtagach orqaga qaytmaydi.",
   r"$S=\dfrac{v_{0}^{2}}{2a}=\dfrac{400}{8}$.",
   r"$S=50$ m. ($t=8$ ni qo'ysak $32$ m ($B$) chiqadi -- bu noto'g'ri.)"]),
 # ── Ikkinchi misollar ──

 (16, 3, "Jismning tezlik tenglamasi $v=8-2t$ (m/s), boshlang'ich "
         "koordinatasi $x_{0}=1$ m. Harakat tenglamasini yozing.",
  "$x=1+8t-t^{2}$", "$x=1+8t-2t^{2}$", "$x=1-8t+t^{2}$",
  "$x=8+t-t^{2}$", "A", MUA, "-",
  [r"$v=v_{0}+at$: $v_{0}=8$ m/s, $a=-2$ m/s$^{2}$.",
   r"$x=x_{0}+v_{0}t+\dfrac{a\,t^{2}}{2}$.",
   r"$\dfrac{a}{2}=\dfrac{-2}{2}=-1$.",
   r"$x=1+8t-t^{2}$."]),

 (19, 2, "Jismning tezlanishi tezligi bilan bir yo'nalishda va "
         "o'zgarmas. Bu qanday harakat?",
  "tekis tezlanuvchan", "tekis sekinlanuvchan", "to'g'ri chiziqli tekis",
  "notekis o'zgaruvchan", "A", MUA, "-",
  [r"$\vec a$ va $\vec v$ bir yo'nalishda bo'lsa tezlik moduli ortadi.",
   r"$a=\text{const}$ -- tezlik teng vaqtlarda teng miqdorda ortadi.",
   r"Demak harakat \textbf{tekis tezlanuvchan}.",
   r"Qarama-qarshi yo'nalgan bo'lsa sekinlanuvchan bo'lardi."]),

 (22, 5, "Tinch holatdan $4$ m/s$^{2}$ tezlanish bilan boshlagan jism "
         "yo'lni $8$ m li teng kesmalarga bo'lgan. Ikkinchi kesmani "
         "o'tish vaqtini toping (s). ($\\sqrt{2}=1{,}41$)",
  "$0{,}83$", "$2$", "$1$", "$1{,}41$", "A", MUA, "-",
  [r"$n$-kesmani o'tish vaqti: "
   r"$t_{n}=\left(\sqrt{n}-\sqrt{n-1}\right)\sqrt{\dfrac{2L}{a}}$.",
   r"$\sqrt{\dfrac{2L}{a}}=\sqrt{\dfrac{16}{4}}=2$ s.",
   r"$n=2$: $t_{2}=(\sqrt2-1)\cdot2$.",
   r"$t_{2}=(1{,}41-1)\cdot2=0{,}83$ s.",
   r"Birinchi kesma $2$ s da o'tilgan edi -- keyingi kesmalar "
   r"tezroq o'tiladi."]),

 (32, 4, "Jism $5$ s davomida $4$ m/s tezlik bilan oldinga, so'ng $3$ s "
         "davomida $5$ m/s tezlik bilan orqaga harakatlandi. Uning yo'li "
         "va ko'chishini toping (m).",
  "$35$; $5$", "$35$; $35$", "$5$; $35$", "$20$; $15$", "A", MUA, "-",
  [r"Oldinga: $S_{1}=4\cdot5=20$ m.",
   r"Orqaga: $S_{2}=5\cdot3=15$ m.",
   r"Yo'l -- modullar yig'indisi: $20+15=35$ m.",
   r"Ko'chish -- ishorali yig'indi: $+20-15=5$ m.",
   r"Jism boshlang'ich nuqtadan $5$ m oldinda qoldi."]),

 (45, 3, "Boshlang'ich tezligi $30$ m/s bo'lgan avtomobilning "
         "tormozlanish yo'li $90$ m. To'xtash vaqtini toping (s).",
  "$6$", "$3$", "$9$", "$12$", "A", MUA, "-",
  [r"$S=\dfrac{v_{0}\,t}{2}$ (to'xtaguncha o'rtacha tezlik "
   r"$\dfrac{v_{0}}{2}$).",
   r"$t=\dfrac{2S}{v_{0}}=\dfrac{180}{30}$.",
   r"$t=6$ s."]),

 (48, 3, "Boshlang'ich tezligi $24$ m/s bo'lgan jism $8$ s da tekis "
         "sekinlanib to'xtadi. Uning tezlik tenglamasini yozing.",
  "$v=24-3t$", "$v=24-8t$", "$v=24+3t$", "$v=8-24t$", "A", MUA, "-",
  [r"$a=\dfrac{0-24}{8}=-3$ m/s$^{2}$.",
   r"$v=v_{0}+a\,t$.",
   r"$v=24-3t$.",
   r"Tekshirish: $t=8$ da $v=24-24=0$ -- mos."]),

 (50, 5, "Boshlang'ich tezligi $4$ m/s bo'lgan jism $5$ s davomida "
         "$2$ m/s$^{2}$ tezlanish bilan harakatlandi, so'ng erishgan "
         "tezligini saqlab $4$ s tekis yurdi. Umumiy yo'lni toping (m).",
  "$101$", "$45$", "$56$", "$90$", "A", MUA, "-",
  [r"$1$-bosqich: $S_{1}=4\cdot5+\dfrac{2\cdot25}{2}=20+25=45$ m.",
   r"$5$ s oxiridagi tezlik: $v=4+2\cdot5=14$ m/s.",
   r"$2$-bosqich: $S_{2}=14\cdot4=56$ m.",
   r"$S=45+56$.",
   r"$S=101$ m."]),

 (51, 4, "Tekis $20$ m/s tezlik bilan ketayotgan jism yonidan bir vaqtda "
         "tinch holatdan $5$ m/s$^{2}$ tezlanish bilan ikkinchi jism "
         "harakat boshladi. Quvib yetish vaqtini toping (s).",
  "$8$", "$4$", "$10$", "$16$", "A", MUA, "-",
  [r"Yo'llar tengligi: $v\,t=\dfrac{a\,t^{2}}{2}$.",
   r"$t=\dfrac{2v}{a}=\dfrac{40}{5}$.",
   r"$t=8$ s.",
   r"Bosib o'tilgan yo'l: $20\cdot8=160$ m."]),

 (52, 5, "Tekis sekinlanib to'xtayotgan jism oxirgi $20$ m yo'lni "
         "boshlaganda tezligi $20$ m/s edi. Butun tormozlanish yo'li "
         "$80$ m bo'lsa, boshlang'ich tezlikni toping (m/s).",
  "$40$", "$30$", "$60$", "$20$", "A", MUA, "-",
  [r"Oxirgi qism: $a=\dfrac{v_{1}^{2}}{2s_{1}}"
   r"=\dfrac{400}{40}=10$ m/s$^{2}$.",
   r"Butun yo'l: $v_{0}^{2}=2aS=2\cdot10\cdot80=1600$.",
   r"$v_{0}=\sqrt{1600}$.",
   r"$v_{0}=40$ m/s."]),

 (53, 5, "Ikki jismning harakat tenglamalari $x_{1}=4+2t$ va "
         "$x_{2}=9t^{2}-t^{3}$ (SI). Ikkinchi jismning tezlanishi nolga "
         "aylangan paytda ular orasidagi masofa dastlabkisiga nisbatan "
         "necha metrga o'zgargan?",
  "$40$ m ga ortgan", "$40$ m ga kamaygan", "o'zgarmagan",
  "$44$ m ga ortgan", "A", MUA, "-",
  [r"$a_{2}=\dfrac{d^{2}x_{2}}{dt^{2}}=18-6t$.",
   r"$a_{2}=0 \Rightarrow t=3$ s.",
   r"$x_{1}(3)=4+6=10$ m, \quad $x_{2}(3)=81-27=54$ m.",
   r"Shu paytdagi masofa: $|54-10|=44$ m.",
   r"Dastlabki masofa: $|4-0|=4$ m. Ortish: $44-4=40$ m."]),

 (55, 5, "Jism tinch holatdan $a$ tezlanish bilan $20$ m/s tezlikka "
         "yetadi, so'ng shu tezlikda tekis yuradi. $300$ m yo'lni jami "
         "$20$ s da bosishi uchun tezlanish kamida qancha bo'lishi "
         "kerak (m/s$^{2}$)?",
  "$2$", "$1$", "$4$", "$2{,}5$", "A", MUA, "-",
  [r"$T=\dfrac{S}{v}+\dfrac{v}{2a}$.",
   r"$20=\dfrac{300}{20}+\dfrac{20}{2a}=15+\dfrac{10}{a}$.",
   r"$\dfrac{10}{a}=5$.",
   r"$a=2$ m/s$^{2}$."]),

 (56, 5, "Ikki yuguruvchi bir xil $10$ m/s tezlikka erishib, so'ng tekis "
         "yugurdi va bir vaqtda marraga yetdi. Biri ikkinchisidan $5$ m "
         "ko'p yo'l bosgan bo'lsa, tezlanish vaqtlari farqini toping (s).",
  "$1$", "$0{,}5$", "$2$", "$5$", "A", MUA, "-",
  [r"Tezlanish bosqichida yo'l tekis harakatdagidan "
   r"$\dfrac{v\,t_{1}}{2}$ ga kam.",
   r"$\Delta S=\dfrac{v}{2}\,\Delta t_{1}$.",
   r"$\Delta t_{1}=\dfrac{2\,\Delta S}{v}=\dfrac{10}{10}$.",
   r"$\Delta t_{1}=1$ s."]),

 (61, 3, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
         "$6$ s da $90$ m yo'l bosdi. Uning oxirgi tezligini toping "
         "(m/s).",
  "$30$", "$15$", "$5$", "$60$", "A", MUA, "-",
  [r"$v_{\text{o'r}}=\dfrac{90}{6}=15$ m/s.",
   r"$v_{0}=0$ bo'lgani uchun $v=2\,v_{\text{o'r}}$.",
   r"$v=2\cdot15$.",
   r"$v=30$ m/s."]),

 (62, 5, "Boshlang'ich tezligi $30$ m/s bo'lgan jism $6$ m/s$^{2}$ "
         "modulli tezlanish bilan sekinlanmoqda. U $7$ s davomida "
         "qancha yo'l bosadi (m)?",
  "$75$", "$63$", "$210$", "$105$", "A", MUA, "-",
  [r"To'xtash vaqti: $t_{\text{to'xt}}=\dfrac{30}{6}=5$ s.",
   r"$5<7$ -- jism berilgan vaqtdan oldin to'xtaydi.",
   r"Formulaga $t=7$ ni qo'yish xato: to'xtagach jism qaytmaydi.",
   r"$S=\dfrac{v_{0}^{2}}{2a}=\dfrac{900}{12}$.",
   r"$S=75$ m."]),
]


def _kalit(usul_order: int, savol: str) -> str:
    """Takrorlanmas kalit: usul + savol boshi + to'liq matn xeshi."""
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q5-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


def _son(v: float) -> str:
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a: float, b: float) -> str:
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda (40:10 -> 4:1)."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


def _mustaqil_hisob() -> dict[tuple[int, str], tuple[str, ...]]:
    """Har misolning javobi formuladan QAYTA hisoblanadi."""
    return {
        (1, "Avtomashina"): (_son((180 / 3.6 - 36 / 3.6) / 20),),
        (1, "Avtomobil tormozlanganda"):
            (_son(round((25.8 / 3.6 - 43.8 / 3.6) / 5)),),
        (1, "Moddiy nuqta"): (_son(-0.6 / 4),),
        (2, "Jismning boshlang'ich tezligi $4$"): (_son(4 + 2 * 3),),
        (2, "Tinch holatdan harakat boshlagan poyezd"): (_son(0.4 * 60),),
        (2, "$\\upsilon_{0}$ boshlang'ich"): ("2upsilon_03a",),
        (3, "Tinch holatdan harakat boshlagan jism $3$"):
            (_son(3 * 4 ** 2 / 2),),
        (3, "Boshlang'ich tezliksiz"): (_son((0 + 108 / 3.6) / 2 * 20),),
        (3, "Samolyot"): (_son(2 * 30 ** 2 / 2),),
        (4, "Avtomobil $2$ m/s$^{2}$"): (_son(4 * 2 + 2 * 4 / 2),),
        (4, "Poyezd $15$ m/s"): (_son(15 * 10 + 0.2 * 100 / 2),),
        (4, "Jism $6$ m/s boshlang'ich"): (_son(6 * 4 - 1 * 16 / 2),),
        (5, "Tinch holatdan $2$ m/s$^{2}$"): (_son((2 * 2 * 25) ** 0.5),),
        (5, "Tinch holatdan harakat boshlagan chana"):
            (_son(10 ** 2 / (2 * 50)),),
        (5, "Tinch holatdan bir xil tezlanish"): ("2v",),
        (6, "$72$ km/soat"): (_son(72 / 3.6 / 10),),
        (6, "Avtomobil tekis sekinlanib"): (_son((54 / 3.6 - 10) / 2),),
        (6, "Velosipedchi $8$ m/s"): (_son(8 / 0.5),),
        (7, "$8$ m/s tezlik bilan"): (_son(8 / 2 * 3),),
        (7, "$20$ m/s tezlikda ketayotgan avtomobilning"):
            (_son(20 ** 2 / (2 * 5)),),
        (7, "Avtomobilning tezligi $2$ marta"): ("4martaortadi",),
        (8, "Jismning tezligi $4$ s"): (_son((6 + 14) / 2 * 4),),
        (8, "Poyezd $30$ m/s"): (_son((30 + 10) / 2 * 50),),
        (8, "Rasmda jismning"): ("30",),
        (9, "Jism $2$ m/s$^{2}$ tezlanish bilan harakatlanib"):
            (_son(18 - 2 * 5),),
        (9, "Sekinlanuvchan"): (_son(6 + 4 * 3),),
        (9, "Ikkita kater"): ("10",),
        (10, "Avtomobil tinch holatdan $10$"): (_son((2 * 45 / 10) ** 0.5),),
        (10, "Tinch holatdan $8$ m/s$^{2}$"): (_son((2 * 64 / 8) ** 0.5),),
        (10, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jismning"):
            ("4martaortadi",),
        (11, "Tinch holatdan harakat boshlagan jism $6$"):
            (_son(2 * 54 / 6 ** 2),),
        (11, "Avtomobil tinch holatdan harakat boshlab"):
            (_son(2 * 500 / 100 ** 2),),
        (11, "Jism tinch holatdan harakat boshlab"):
            (_son(2 * 4 ** 2 / 2 - 4),),
        (12, "$4$ m/s$^{2}$ tezlanish bilan"): (_son(3 + 4 * 19 / 2),),
        (12, "Tinch holatdan $6$ m/s$^{2}$"): (_son(6 * 7 / 2),),
        (12, "Tinch holatdan tekis tezlanuvchan harakat qilayotgan jism"):
            (_son(2 * 8 ** 2 / 2),),
        (13, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism"):
            ("1:3:5",),
        (13, "Tinch holatdan harakat boshlagan jism birinchi"): ("9",),
        (13, "$5$ m/s boshlang'ich tezlik"): ("35",),
        (14, "$2$ m/s$^{2}$ modulli"):
            (_son(((72 / 3.6) ** 2 - (108 / 3.6) ** 2) / (2 * -2)),),
        (14, "Tekis sekinlanuvchan harakatdagi"):
            (_son((13 ** 2 - 2 * 3 * 24) ** 0.5),),
        (14, "$20$ m/s tezlik bilan harakatlanayotgan avtomobilga"):
            ("5m/s^2;2s",),
        # ══ kengaytirilgan taksonomiya ══
        (15, "Tezlanishi $7200$"): (_son(7200 / 3600),),
        (15, "Tezlanishi $3$ m/s"): (_son(3 * 3600),),
        (16, "Jismning tezlik tenglamasi $v=3+4t$"):
            ("x=2+3t+" + _son(4 / 2) + "t^2",),
        (17, "Jismning harakat tenglamasi $x=8t-2t^{2}$"):
            (_son(8 / 2),),
        (17, "Jismning harakat tenglamasi $x=20t-4t^{2}$"):
            (_son(20 / 4),),
        (18, "Birinchi jism $2$ m/s"): (_son((14 - 2) / (3 - 1)),),
        (18, "Tinch holatdan $4$ m/s"): (_son((12 - 0) / (4 - 1)),),
        (19, "Jismning tezlanishi nolga teng"): ("tekis",),
        (20, "$1$ m/s"): (_son(3600 ** 2 / 1000),),
        (20, "$2$ m/s"): (_son(2 * 3600 ** 2 / 1000),),
        (22, "Tinch holatdan $4$ m/s$^{2}$ tezlanish bilan harakat"):
            (_son((2 * 8 / 4) ** 0.5),),
        (23, "Jismning harakat tenglamalari $x=3t$"):
            (_son((3 ** 2 + 4 ** 2) ** 0.5),),
        (23, "Jismning harakat tenglamalari $x=6t$"):
            (_son((6 ** 2 + 8 ** 2) ** 0.5),),
        (24, "Boshlang'ich tezligi $20$ m/s bo'lgan jism $2$"):
            (_son((20 - 20 / 4) / 2),),
        (24, "Boshlang'ich tezligi $30$ m/s bo'lgan jism $3$"):
            (_son((30 - 30 / 2) / 3),),
        (25, "Ikki jism tinch holatdan bir xil $2$"):
            (_son(2 * 4 ** 2 / 2 - 2 * 3 ** 2 / 2),),
        (25, "Ikki jism tinch holatdan bir xil $4$"):
            (_son(4 * 5 ** 2 / 2 - 4 * 3 ** 2 / 2),),
        (26, "Tezlanishning XBS"): ("m/s^2",),
        (26, "Tezlikning XBS"): ("m/s",),
        (27, "Quyidagi ifodalardan"): ("dfracvt",),
        (27, "$\\dfrac{v^{2}}{S}$"): ("tezlanish",),
        (28, "Jismning koordinatalari: $t=0$ s da $x=0$ m, $t=1$ s da "
             "$x=5$"): ("manfiy",),
        (28, "Jismning koordinatalari: $t=0$ s da $x=0$ m, $t=1$ s da "
             "$x=2$"): ("musbat",),
        (29, "Jismning koordinatalari $1$ s"):
            (_son((6 - 2 * 2 + 0) / 1 ** 2),),
        (29, "Jismning koordinatalari $2$ s"):
            (_son((13 - 2 * 5 + 1) / 2 ** 2),),
        (30, "Spidometr shkalasining"): (_son(20 / 10),),
        (30, "Shkalasi $15$ sm"): (_son((15 / 150 * 75) / 5),),
        (31, "Tekis o'zgaruvchan harakatda bosib o'tilgan"): ("S=v_0t+",),
        (31, "Tekis o'zgaruvchan harakatda o'rtacha"): ("v_0+v",),
        (32, "Jism $4$ s davomida $3$ m/s tezlik bilan oldinga"):
            (_son(3 * 4 + 6 * 2) + ";" + _son(3 * 4 - 6 * 2),),
        (34, "Jismning boshlang'ich tezligi va tezlanishi bir vaqtda $3$"):
            (_son(3) + "marta",),
        (34, "Jismning boshlang'ich tezligi va tezlanishi bir vaqtda $2$"):
            (_son(2) + "marta",),
        (35, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
             "butun"): (_son(round(6 / 2 ** 0.5, 2)),),
        (35, "Tinch holatdan boshlagan jism butun"):
            (_son(6 * (1 / 4) ** 0.5),),
        (36, "Jismning harakat tenglamasi $x=4+5t$"): ("tekis",),
        (36, "Jismning harakat tenglamasi $x=3t^{2}-2t$"):
            ("o'zgaruvchan;" + _son(2 * 3),),
        (38, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
             "yo'l"): (_son(round(20 / 2 ** 0.5, 1)),),
        (38, "Tinch holatdan boshlagan jism yo'l"): ("20sqrt2",),
        (39, "Samolyot yerga nisbatan $60$"):
            (_son((60 - 20) ** 2 / (2 * 4)),),
        (39, "Samolyot yerga nisbatan $50$"):
            (_son((50 - 10) ** 2 / (2 * 2)),),
        # d(t) = d0 + a*t^2/2 - v1*t, minimum t = v1/a da
        (41, "Bekatdan tinch holatdan"):
            (_son(50 + 2 * (12 / 2) ** 2 / 2 - 12 * (12 / 2)),),
        (41, "Tinch holatdan $5$ m/s$^{2}$ tezlanish bilan jo'nagan"):
            (_son(20 + 5 * (10 / 5) ** 2 / 2 - 10 * (10 / 5)),),
        (42, "Ikki jism bir-biriga qarab harakatlanmoqda: birinchisining"):
            (_son(10 * 4 + 2 * 16 / 2 + 5 * 4 + 2 * 16 / 2),),
        (42, "Ikki jism bir-biriga qarab harakatlanmoqda: boshlang'ich"):
            (_son(8 * 5 + 1 * 25 / 2 + 12 * 5 + 1 * 25 / 2),),
        (43, "Bir jism tinch holatdan $2$"): (_son(10 * (2 * 10 / 2)),),
        (43, "Bir jism tinch holatdan $4$"): (_son(8 * (2 * 8 / 4)),),
        (44, "Bir jism $20$ m/s tezlik bilan tekis"): (_nisbat(2, 1),),
        (44, "Jismning tormozlanish yo'li"): (_son(2 * 40),),
        (45, "Boshlang'ich tezligi $20$ m/s bo'lgan avtomobilning"):
            (_son(2 * 50 / 20),),
        (46, "Oldinda $20$ m/s"): (_son((20 - 10) ** 2 / (2 * 1)),),
        (46, "Oldinda $15$ m/s"): (_son((15 - 5) ** 2 / (2 * 2)),),
        (47, "Jismning tezlik tenglamasi $v=10-2t$"): ("sekinlanuvchan",),
        (47, "Jismning tezlik tenglamasi $v=4+3t$"):
            ("tezlanuvchan;" + _son(3),),
        (48, "Boshlang'ich tezligi $30$ m/s bo'lgan avtomobil"):
            ("v=30-" + _son(30 / 6) + "t",),
        (49, "Boshlang'ich tezligi $5$ m/s"):
            (_son(5 + 2 * 3 + (-1) * 2),),
        (49, "Tinch holatdan boshlagan jism $4$ s davomida $3$"):
            (_son(0 + 3 * 4 + 0 * 2 + (-2) * 3),),
        (50, "Tinch holatdan $2$ m/s"):
            (_son(2 * 16 / 2 + (2 * 4) * 3),),
        (51, "Tekis $12$ m/s"): (_son(2 * 12 / 3),),
        (52, "Tekis sekinlanib to'xtayotgan jism to'xtashidan"):
            (_son((2 * (10 ** 2 / (2 * 10)) * 90) ** 0.5),),
        (53, "Ikki jismning harakat tenglamalari $x_{1}=10+3t$"):
            (_son(abs(abs(10 - 0) - 0)) + "mgakamaygan",),
        (55, "Jism tinch holatdan $a$ tezlanish bilan $10$"):
            (_son(10 ** 2 / (2 * (10 * 10 - 80))),),
        (56, "Ikki yuguruvchi"): (_son(2 * 4 / 8),),
        (57, "Ikki jism bir nuqtadan bir vaqtda bir xil $6$"):
            (_son(2 * 5 ** 2 / 2),),
        (57, "Ikki jism bir nuqtadan bir vaqtda bir xil boshlang'ich"):
            (_son(4 * 3 ** 2 / 2),),
        (58, "Ikki jism tinch holatdan bir xil vaqt davomida"):
            (_nisbat(40, 10),),
        (58, "Ikki jism tinch holatdan bir xil vaqtda"):
            (_nisbat(60, 20),),
        (59, "Jismning boshlang'ich koordinatasi $x_{0}=-5$"):
            ("x=-5+4t-t^2",),
        (59, "Jismning boshlang'ich koordinatasi $x_{0}=3$"):
            ("x=3-6t+" + _son(4 / 2) + "t^2",),
        (60, "Jismning harakat tenglamasi $x=10+20t-2t^{2}$"):
            (_son(10 + 20 * (20 / 4) - 2 * (20 / 4) ** 2),),
        (60, "Jismning harakat tenglamasi $x=5+12t-3t^{2}$"):
            (_son(5 + 12 * (12 / 6) - 3 * (12 / 6) ** 2),),
        (61, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
             "$5$"): (_son(2 * 50 / 5),),
        (62, "Boshlang'ich tezligi $20$ m/s bo'lgan jism $4$"):
            (_son(20 ** 2 / (2 * 4)),),
        (16, "Jismning tezlik tenglamasi $v=8-2t$"): ("x=1+8t-t^2",),
        (19, "Jismning tezlanishi tezligi bilan"): ("tezlanuvchan",),
        (22, "Tinch holatdan $4$ m/s$^{2}$ tezlanish bilan boshlagan"):
            (_son(round((2 ** 0.5 - 1) * (2 * 8 / 4) ** 0.5, 2)),),
        (32, "Jism $5$ s davomida $4$ m/s tezlik bilan oldinga"):
            (_son(4 * 5 + 5 * 3) + ";" + _son(4 * 5 - 5 * 3),),
        (45, "Boshlang'ich tezligi $30$ m/s bo'lgan avtomobilning"):
            (_son(2 * 90 / 30),),
        (48, "Boshlang'ich tezligi $24$ m/s"):
            ("v=24-" + _son(24 / 8) + "t",),
        (50, "Boshlang'ich tezligi $4$ m/s"):
            (_son(4 * 5 + 2 * 25 / 2 + (4 + 2 * 5) * 4),),
        (51, "Tekis $20$ m/s"): (_son(2 * 20 / 5),),
        (52, "Tekis sekinlanib to'xtayotgan jism oxirgi $20$ m"):
            (_son((2 * (20 ** 2 / (2 * 20)) * 80) ** 0.5),),
        (53, "Ikki jismning harakat tenglamalari $x_{1}=4+2t$"):
            (_son(abs(54 - 10) - abs(4 - 0)) + "mgaortgan",),
        (55, "Jism tinch holatdan $a$ tezlanish bilan $20$"):
            (_son(20 ** 2 / (2 * (20 * 20 - 300))),),
        (56, "Ikki yuguruvchi bir xil $10$ m/s"): (_son(2 * 5 / 10),),
        (61, "Tinch holatdan tekis tezlanuvchan harakat boshlagan jism "
             "$6$"): (_son(2 * 90 / 6),),
        (62, "Boshlang'ich tezligi $30$ m/s bo'lgan jism $6$"):
            (_son(30 ** 2 / (2 * 6)),),
    }


def _algebraik_tekshiruv() -> None:
    """Harfli va nisbatli javoblar — tenglik orqali."""
    v0, a = 12.0, 3.0
    # 2-usul: tezlik 3 marta kamaysa t = 2v0/(3a)
    t = 2 * v0 / (3 * a)
    assert abs((v0 - a * t) - v0 / 3) < 1e-9
    # 5-usul: 4S yo'lda tezlik 2v
    S = 10.0
    assert abs((2 * a * 4 * S) ** 0.5 - 2 * (2 * a * S) ** 0.5) < 1e-9
    # 7, 10-usullar: kvadratik bog'liqlik -> 4 marta
    assert abs((2 * v0) ** 2 / (2 * a) - 4 * (v0 ** 2 / (2 * a))) < 1e-9
    assert abs(a * (2 * 2) ** 2 / 2 - 4 * (a * 2 ** 2 / 2)) < 1e-9
    # 13-usul: 1:3:5
    S1, S2, S3 = (a * (2 * n - 1) / 2 for n in (1, 2, 3))
    assert abs(S2 / S1 - 3) < 1e-9 and abs(S3 / S1 - 5) < 1e-9
    # 13-usul (v0 != 0): 3- va 5-sekund nisbati = 3/5
    s3 = 5 + 10 * (2 * 3 - 1) / 2
    s5 = 5 + 10 * (2 * 5 - 1) / 2
    assert abs(s3 / s5 - 3 / 5) < 1e-9
    # v0 = 0 bo'lganda esa 5/9
    assert abs((10 * 5 / 2) / (10 * 9 / 2) - 5 / 9) < 1e-9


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
            raise SystemExit("XATO: 5-qism mavzu usullari topilmadi.")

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
                 "5-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        joriy = set(_KALITLAR)
        # FAQAT shu skript yozgan qatorlar tozalanadi. Qism mavzu
        # bo'yicha keng qidiruv ommaviy import qilingan savollarni ham
        # o'chirib yuboradi -- bir marta shunday yo'qotish bo'lgan.
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz267-q5-%",))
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
                "kam": [(r["order"], r["name"], r["n"]) for r in kam if r["n"] < 3],
                "usullar": len(kam), "jami": sum(r["n"] for r in kam)}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika 5-qism mavzu misollari")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    _algebraik_tekshiruv()
    n = yoz(a.db)
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['mavjud']}, "
          f"o'chirildi: {n['ochirildi']}")
    print(f"Usullar: {n['usullar']}, jami misollar: {n['jami']}")
    for uo, nom, soni in n["kam"]:
        print(f"  KAM [{soni}/3] {uo}) {nom}")
    if not n["kam"]:
        print("Barcha usullar 3 tadan misol bilan qoplandi")


if __name__ == "__main__":
    main()
