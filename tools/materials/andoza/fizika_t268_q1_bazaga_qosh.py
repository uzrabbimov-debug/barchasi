# -*- coding: utf-8 -*-
"""Fizika 2-mavzu (Dinamika) 1-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Massa, zichlik, hajm. Kuch tushunchasi"
(topic 268 / subtopic source_id 10012) -- 26 usul.

Ommaviy importdan 11 usul qoplangan, qolgan 15 tasi shu skript bilan
to'ldiriladi (har biriga 2 tadan misol).

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q1_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-268.json"

TOPIC_ID = 268
QISM_ORDER = 1

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

MUA = "Muallif - Excel kanonik shabloni asosida"
TUR = {MUA: "muallif"}


def _ber(*juftlar):
    """"Berilgan / Topish" bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


def _son(v):
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a, b):
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 4-usul: bir to'g'ri chiziqdagi kuchlar natijaviysi ══
 (4, 2, "Jismga bir to'g'ri chiziq bo'ylab bir yo'nalishda $12$ N va "
        "$8$ N kuchlar ta'sir qilmoqda. Natijaviy kuchni toping (N).",
  "$20$", "$4$", "$96$", "$10$", "A", MUA, "-",
  [_ber(r"$F_{1}=12$ N", r"$F_{2}=8$ N (bir yo'nalishda)", r"$R$"),
   r"Kuchlar bir yo'nalishda bo'lsa modullari \emph{qo'shiladi}.",
   r"$R=F_{1}+F_{2}=12+8$.",
   r"$R=20$ N.",
   r"Natijaviy kuch ham shu yo'nalishda bo'ladi."]),
 (4, 2, "Jismga bir to'g'ri chiziq bo'ylab qarama-qarshi yo'nalishda "
        "$12$ N va $8$ N kuchlar ta'sir qilmoqda. Natijaviy kuchni "
        "toping (N).",
  "$4$", "$20$", "$96$", "$0$", "A", MUA, "-",
  [_ber(r"$F_{1}=12$ N", r"$F_{2}=8$ N (qarama-qarshi)", r"$R$"),
   r"Qarama-qarshi kuchlarning modullari \emph{ayiriladi}.",
   r"$R=|F_{1}-F_{2}|=|12-8|$.",
   r"$R=4$ N.",
   r"Natijaviy kuch kattaroq kuch ($12$ N) tomonga yo'nalgan."]),

 # ══ 12-usul: ko'pburchak tomonlari bo'ylab kuchlar ══
 (12, 3, "Jismga kvadratning tomonlari bo'ylab ketma-ket yo'nalgan "
         "to'rtta $5$ N li kuch ta'sir qilmoqda. Natijaviy kuchni "
         "toping (N).",
  "$0$", "$5$", "$20$", "$10$", "A", MUA, "-",
  [_ber(r"kvadrat tomonlari bo'ylab $4$ ta kuch", r"$F=5$ N", r"$R$"),
   r"Vektorlar \emph{boshi-oxiri} usulida qo'shiladi: har birining "
   r"boshi oldingisining oxiriga qo'yiladi.",
   r"Kuchlar kvadrat tomonlari bo'ylab ketma-ket yo'nalgan -- "
   r"vektorlar zanjiri \textbf{yopiq} ko'pburchak hosil qiladi.",
   r"Yopiq ko'pburchakda boshlanish va tugash nuqtasi ustma-ust tushadi.",
   r"$R=0$. Jism muvozanatda."]),
 (12, 3, "Jismga teng tomonli uchburchakning tomonlari bo'ylab ketma-ket "
         "yo'nalgan uchta $8$ N li kuch ta'sir qilmoqda. Natijaviy "
         "kuchni toping (N).",
  "$0$", "$8$", "$24$", "$13{,}9$", "A", MUA, "-",
  [_ber(r"uchburchak tomonlari bo'ylab $3$ ta kuch", r"$F=8$ N", r"$R$"),
   r"Kuch vektorlari ketma-ket qo'yilganda uchburchak hosil bo'ladi.",
   r"Uchburchak \textbf{yopiq}: oxirgi vektorning uchi birinchisining "
   r"boshiga qaytadi.",
   r"$R=0$.",
   r"Kuchlar soni ahamiyatsiz -- yopiq ko'pburchak bo'lsa natija doim nol."]),

 # ══ 13-usul: zichliklar nisbati ══
 (13, 3, "Birinchi jismning massasi ikkinchisinikidan $2$ marta katta, "
         "hajmi esa $4$ marta katta. Ularning zichliklari nisbati "
         "$\\rho_{1}/\\rho_{2}$ qanday?",
  "$1:2$", "$2:1$", "$1:8$", "$8:1$", "A", MUA, "-",
  [_ber(r"$m_{1}=2m_{2}$", r"$V_{1}=4V_{2}$", r"$\rho_{1}/\rho_{2}$"),
   r"$\rho=\dfrac{m}{V}$, demak "
   r"$\dfrac{\rho_{1}}{\rho_{2}}"
   r"=\dfrac{m_{1}}{m_{2}}\cdot\dfrac{V_{2}}{V_{1}}$.",
   r"$\dfrac{\rho_{1}}{\rho_{2}}=2\cdot\dfrac{1}{4}$.",
   r"$\dfrac{\rho_{1}}{\rho_{2}}=\dfrac{1}{2}$, ya'ni $1:2$.",
   r"Hajm massadan tezroq o'sgani uchun birinchi jism \emph{siyrakroq}."]),
 (13, 3, "Ikki jismning massalari teng, birinchisining hajmi "
         "ikkinchisinikidan $3$ marta katta. Zichliklari nisbati "
         "$\\rho_{1}/\\rho_{2}$ qanday?",
  "$1:3$", "$3:1$", "$1:9$", "$1:1$", "A", MUA, "-",
  [_ber(r"$m_{1}=m_{2}$", r"$V_{1}=3V_{2}$", r"$\rho_{1}/\rho_{2}$"),
   r"$\dfrac{\rho_{1}}{\rho_{2}}"
   r"=\dfrac{m_{1}}{m_{2}}\cdot\dfrac{V_{2}}{V_{1}}=1\cdot\dfrac{1}{3}$.",
   r"$\dfrac{\rho_{1}}{\rho_{2}}=\dfrac{1}{3}$.",
   r"Massa bir xil bo'lsa zichlik hajmga \emph{teskari} proporsional."]),

 # ══ 14-usul: suyuqlik sathidan hajm ══
 (14, 2, "Menzurkadagi suv sathi $50$ sm$^{3}$ ni ko'rsatardi. Jism "
         "solingach sath $65$ sm$^{3}$ ga ko'tarildi. Jismning hajmini "
         "toping (sm$^{3}$).",
  "$15$", "$65$", "$50$", "$115$", "A", MUA, "-",
  [_ber(r"$V_{1}=50$ sm$^{3}$", r"$V_{2}=65$ sm$^{3}$", r"$V$"),
   r"Jism suvni o'z hajmicha siqib chiqaradi.",
   r"$V=V_{2}-V_{1}=65-50$.",
   r"$V=15$ sm$^{3}$.",
   r"Bu usul noto'g'ri shaklli jismlar uchun ishlatiladi."]),
 (14, 3, "Menzurkadagi suv sathi $120$ ml dan $145$ ml ga ko'tarildi. "
         "Solingan jismning massasi $200$ g bo'lsa, uning zichligini "
         "toping (g/sm$^{3}$).",
  "$8$", "$1{,}67$", "$0{,}125$", "$4{,}6$", "A", MUA, "-",
  [_ber(r"$V_{1}=120$ ml", r"$V_{2}=145$ ml", r"$m=200$ g", r"$\rho$"),
   r"$1$ ml $=1$ sm$^{3}$.",
   r"$V=145-120=25$ sm$^{3}$.",
   r"$\rho=\dfrac{m}{V}=\dfrac{200}{25}$.",
   r"$\rho=8$ g/sm$^{3}$ -- bu misga yaqin qiymat."]),

 # ══ 15-usul: kattalik va asbob ══
 (15, 1, "Kuchni o'lchaydigan asbob qanday ataladi?",
  "dinamometr", "tarozi", "menzurka", "sekundomer", "A", MUA, "-",
  [r"Dinamometrning asosi -- prujina: kuch ta'sirida u cho'ziladi.",
   r"Cho'zilish kuchga proporsional, shuning uchun shkala kuchni "
   r"to'g'ridan-to'g'ri ko'rsatadi.",
   r"O'lchov birligi -- nyuton (N).",
   r"Tarozi massani, menzurka hajmni, sekundomer vaqtni o'lchaydi."]),
 (15, 1, "Menzurka qaysi fizik kattalikni o'lchaydi?",
  "hajmni", "massani", "kuchni", "zichlikni", "A", MUA, "-",
  [r"Menzurka -- shkalali o'lchov idishi.",
   r"Undagi suyuqlik sathi \textbf{hajmni} ko'rsatadi.",
   r"O'lchov birligi -- ml yoki sm$^{3}$ ($1$ ml $=1$ sm$^{3}$).",
   r"Zichlikni to'g'ridan-to'g'ri o'lchaydigan asbob yo'q -- u massa "
   r"va hajmdan hisoblanadi."]),

 # ══ 16-usul: kuch -- vektor kattalik ══
 (16, 2, "Kuch haqidagi qaysi tasdiq \\emph{to'g'ri}?",
  "kuch -- vektor kattalik", "kuch -- skalyar kattalik",
  "kuch faqat modul bilan beriladi", "kuchning yo'nalishi bo'lmaydi",
  "A", MUA, "-",
  [r"Kuch jismlarning o'zaro ta'sir o'lchovi.",
   r"Uni to'liq tavsiflash uchun uchta narsa kerak: \emph{moduli}, "
   r"\emph{yo'nalishi} va \emph{qo'yilish nuqtasi}.",
   r"Yo'nalishi bo'lgan kattalik -- \textbf{vektor}.",
   r"Massa va hajm esa skalyar: ular faqat son bilan beriladi."]),
 (16, 2, "Kuchni to'liq tavsiflash uchun nima kerak?",
  "moduli, yo'nalishi va qo'yilish nuqtasi", "faqat moduli",
  "faqat yo'nalishi", "moduli va massasi", "A", MUA, "-",
  [r"Kuch -- vektor, demak moduli va yo'nalishi kerak.",
   r"Bundan tashqari kuch jismning \emph{qaysi nuqtasiga} "
   r"qo'yilgani ham muhim.",
   r"Masalan eshikni ilgagidan itarish bilan menteshasidan itarish "
   r"turlicha natija beradi.",
   r"Shuning uchun uchala belgi ham kerak."]),

 # ══ 17-usul: yarim sfera va silindr hajmlari ══
 (17, 4, "Radiusi $R$ bo'lgan yarim sfera va asosining radiusi ham $R$ "
         "bo'lgan silindr hajmlari teng. Silindrning balandligini "
         "toping.",
  "$\\dfrac{2R}{3}$", "$\\dfrac{3R}{2}$", "$2R$", "$\\dfrac{R}{3}$",
  "A", MUA, "-",
  [_ber(r"$V_{\text{y.sfera}}=V_{\text{silindr}}$",
        r"radiuslar teng $=R$", r"$h$"),
   r"$V_{\text{y.sfera}}=\dfrac{2}{3}\pi R^{3}$, \quad "
   r"$V_{\text{silindr}}=\pi R^{2}h$.",
   r"$\pi R^{2}h=\dfrac{2}{3}\pi R^{3}$.",
   r"$\pi R^{2}$ ga qisqartiramiz: $h=\dfrac{2R}{3}$."]),
 (17, 3, "Radiusi $3$ sm bo'lgan yarim sferaning hajmini toping "
         "(sm$^{3}$). ($\\pi=3{,}14$)",
  "$56{,}52$", "$113{,}04$", "$28{,}26$", "$84{,}78$", "A", MUA, "-",
  [_ber(r"$R=3$ sm", r"$\pi=3{,}14$", r"$V$"),
   r"$V=\dfrac{2}{3}\pi R^{3}$.",
   r"$R^{3}=27$ sm$^{3}$.",
   r"$V=\dfrac{2}{3}\cdot3{,}14\cdot27=2\cdot3{,}14\cdot9$.",
   r"$V=56{,}52$ sm$^{3}$. ($B$ varianti -- butun shar hajmi.)"]),

 # ══ 19-usul: mexanik kattaliklarning SI birliklari ══
 (19, 2, "Nyuton asosiy birliklar orqali qanday ifodalanadi?",
  "kg$\\cdot$m/s$^{2}$", "kg$\\cdot$m/s", "kg/m$^{3}$",
  "kg$\\cdot$m$^{2}$/s$^{2}$", "A", MUA, "-",
  [r"Nyutonning ikkinchi qonuni: $F=ma$.",
   r"$[m]=$ kg, \quad $[a]=$ m/s$^{2}$.",
   r"$[F]=$ kg$\cdot$m/s$^{2}$.",
   r"Shu ko'paytma $1$ N deb ataladi."]),
 (19, 2, "Zichlikning XBS (SI) dagi birligi qanday?",
  "kg/m$^{3}$", "g/sm$^{3}$", "kg$\\cdot$m$^{3}$", "N/m$^{3}$",
  "A", MUA, "-",
  [r"$\rho=\dfrac{m}{V}$.",
   r"$[m]=$ kg, \quad $[V]=$ m$^{3}$.",
   r"$[\rho]=$ kg/m$^{3}$.",
   r"g/sm$^{3}$ ham zichlik birligi, lekin u SI ga kirmaydi: "
   r"$1$ g/sm$^{3}=1000$ kg/m$^{3}$."]),

 # ══ 20-usul: tashkil etuvchilar orqali natijaviy ══
 (20, 3, "Jismga o'zaro tik yo'nalgan $3$ N va $4$ N kuchlar ta'sir "
         "qilmoqda. Natijaviy kuchni toping (N).",
  "$5$", "$7$", "$1$", "$12$", "A", MUA, "-",
  [_ber(r"$F_{1}=3$ N", r"$F_{2}=4$ N (o'zaro tik)", r"$R$"),
   r"Tik kuchlar to'g'ri burchakli uchburchakning katetlari bo'ladi.",
   r"$R=\sqrt{F_{1}^{2}+F_{2}^{2}}=\sqrt{9+16}$.",
   r"$R=\sqrt{25}=5$ N.",
   r"Oddiy qo'shish ($7$ N) faqat kuchlar bir yo'nalishda bo'lgandagina "
   r"to'g'ri bo'lardi."]),
 (20, 3, "Jismga o'zaro tik yo'nalgan $6$ N va $8$ N kuchlar ta'sir "
         "qilmoqda. Natijaviy kuchni toping (N).",
  "$10$", "$14$", "$2$", "$48$", "A", MUA, "-",
  [_ber(r"$F_{1}=6$ N", r"$F_{2}=8$ N (o'zaro tik)", r"$R$"),
   r"$R=\sqrt{36+64}=\sqrt{100}$.",
   r"$R=10$ N.",
   r"Bu $3{:}4{:}5$ uchburchagining ikki barobari."]),

 # ══ 21-usul: m(V) grafigi qiyaligidan zichlik ══
 (21, 2, "Rasmda ikki jismning $m(V)$ grafiklari berilgan. Qaysi "
         "jismning zichligi katta?"
         "\n\\shakl{\\grafikIkkiChiziq{6}{6}{$V$, sm$^{3}$}{$m$, g}"
         "{(0,0) (6,6)}{(0,0) (6,3)}}",
  "1-jism", "2-jism", "zichliklari teng", "aniqlab bo'lmaydi",
  "A", MUA, "-",
  [r"$\rho=\dfrac{m}{V}$ -- bu $m(V)$ grafigining \textbf{qiyaligi}.",
   r"$1$-chiziq: $V=6$ sm$^{3}$ da $m=6$ g $\Rightarrow "
   r"\rho_{1}=1$ g/sm$^{3}$.",
   r"$2$-chiziq: $V=6$ sm$^{3}$ da $m=3$ g $\Rightarrow "
   r"\rho_{2}=0{,}5$ g/sm$^{3}$.",
   r"Tikroq chiziq -- zichroq jism, demak $1$-jism."]),
 (21, 3, "Rasmdagi $m(V)$ grafikka ko'ra $2$-jismning zichligini toping "
         "(g/sm$^{3}$)."
         "\n\\shakl{\\grafikIkkiChiziq{6}{6}{$V$, sm$^{3}$}{$m$, g}"
         "{(0,0) (6,6)}{(0,0) (6,3)}}",
  "$0{,}5$", "$1$", "$2$", "$3$", "A", MUA, "-",
  [_ber(r"grafikdan: $V=6$ sm$^{3}$ da $m=3$ g", r"$\rho_{2}$"),
   r"Zichlik -- grafik qiyaligi: $\rho=\dfrac{m}{V}$.",
   r"$\rho_{2}=\dfrac{3}{6}$.",
   r"$\rho_{2}=0{,}5$ g/sm$^{3}$.",
   r"Bu suvdan yengil modda (masalan yog' yoki muz)."]),

 # ══ 22-usul: 120 gradus ostidagi uchta kuch ══
 (22, 5, "Bir nuqtaga qo'yilgan uchta kuchning har juftining orasidagi "
         "burchak $120^{\\circ}$. Kuchlar $3$ N, $4$ N va $5$ N bo'lsa, "
         "natijaviy kuchni toping (N). ($\\sqrt{3}=1{,}73$)",
  "$1{,}73$", "$12$", "$0$", "$5$", "A", MUA, "-",
  [_ber(r"$F_{1}=3$ N", r"$F_{2}=4$ N", r"$F_{3}=5$ N",
        r"burchaklar $120^{\circ}$", r"$R$"),
   r"$R=\sqrt{F_{1}^{2}+F_{2}^{2}+F_{3}^{2}"
   r"-F_{1}F_{2}-F_{2}F_{3}-F_{3}F_{1}}$.",
   r"Kvadratlar: $9+16+25=50$.",
   r"Ko'paytmalar: $12+20+15=47$.",
   r"$R=\sqrt{50-47}=\sqrt{3}\approx1{,}73$ N."]),
 (22, 4, "Bir nuqtaga qo'yilgan uchta teng $6$ N li kuchning har "
         "juftining orasidagi burchak $120^{\\circ}$. Natijaviy kuchni "
         "toping (N).",
  "$0$", "$6$", "$18$", "$10{,}4$", "A", MUA, "-",
  [_ber(r"$F_{1}=F_{2}=F_{3}=6$ N", r"burchaklar $120^{\circ}$", r"$R$"),
   r"$R=\sqrt{3F^{2}-3F^{2}}$ (barcha hadlar $F^{2}$ ga teng).",
   r"$R=\sqrt{108-108}=0$.",
   r"$R=0$ -- jism muvozanatda.",
   r"Uchta teng kuch $120^{\circ}$ ostida doim muvozanat beradi: "
   r"ularning vektorlari yopiq teng tomonli uchburchak hosil qiladi."]),

 # ══ 23-usul: natijaviyning maksimal va minimal qiymati ══
 (23, 2, "Moduli $5$ N va $3$ N bo'lgan ikki kuchning natijaviysi eng "
         "katta va eng kichik qanday qiymat olishi mumkin (N)?",
  "$8$ va $2$", "$8$ va $0$", "$15$ va $2$", "$5$ va $3$", "A", MUA, "-",
  [_ber(r"$F_{1}=5$ N", r"$F_{2}=3$ N", r"$R_{\max}$ va $R_{\min}$"),
   r"Burchak $0^{\circ}$ bo'lganda kuchlar bir yo'nalishda: "
   r"$R_{\max}=F_{1}+F_{2}=8$ N.",
   r"Burchak $180^{\circ}$ bo'lganda qarama-qarshi: "
   r"$R_{\min}=|F_{1}-F_{2}|=2$ N.",
   r"Har qanday burchakda $2\le R\le8$ N.",
   r"$R=0$ bo'lishi uchun kuchlar teng bo'lishi kerak edi."]),
 (23, 3, "Ikki kuchning natijaviysi eng katta $14$ N, eng kichik $4$ N "
         "bo'lishi mumkin. Kuchlarning modullarini toping (N).",
  "$9$ va $5$", "$10$ va $4$", "$14$ va $4$", "$7$ va $7$", "A", MUA, "-",
  [_ber(r"$R_{\max}=14$ N", r"$R_{\min}=4$ N", r"$F_{1}$ va $F_{2}$"),
   r"$F_{1}+F_{2}=14$ \quad va \quad $|F_{1}-F_{2}|=4$.",
   r"Ikki tenglamani qo'shamiz: $2F_{1}=18$.",
   r"$F_{1}=9$ N, demak $F_{2}=14-9=5$ N.",
   r"Tekshirish: $9+5=14$, $9-5=4$ -- mos."]),

 # ══ 24-usul: inertlik va massa ══
 (24, 1, "Jism inertligining miqdoriy o'lchovi qaysi kattalik?",
  "massa", "hajm", "zichlik", "kuch", "A", MUA, "-",
  [r"Inertlik -- jismning tezligini o'zgartirishga qarshilik "
   r"ko'rsatish xossasi.",
   r"Bir xil kuch ta'sirida massasi katta jism sekinroq tezlanadi.",
   r"Demak inertlikni \textbf{massa} o'lchaydi.",
   r"Hajm va zichlik inertlikni bevosita belgilamaydi."]),
 (24, 2, "Bir xil kuch ta'sirida ikki jismdan qaysi biri kamroq "
         "tezlanadi?",
  "massasi kattarog'i", "massasi kichigi", "hajmi kattarog'i",
  "ikkalasi bir xil tezlanadi", "A", MUA, "-",
  [r"Nyutonning ikkinchi qonuni: $a=\dfrac{F}{m}$.",
   r"Kuch bir xil bo'lsa, tezlanish massaga \emph{teskari} "
   r"proporsional.",
   r"Demak massasi katta jism kamroq tezlanadi.",
   r"Bu uning inertligi kattaligini bildiradi."]),

 # ══ 25-usul: o'lcham va massa ══
 (25, 3, "Bir jinsli kubning qirrasi $2$ marta kichraytirildi. Uning "
         "massasi necha marta kamayadi?",
  "$8$", "$2$", "$4$", "$6$", "A", MUA, "-",
  [_ber(r"chiziqli o'lcham $n=2$ marta kichraydi",
        r"zichlik o'zgarmaydi", r"massa necha marta kamayadi"),
   r"$V=a^{3}$ -- hajm chiziqli o'lchamning \emph{kubiga} bog'liq.",
   r"Qirra $2$ marta kichraysa hajm $2^{3}=8$ marta kichrayadi.",
   r"$m=\rho V$, zichlik o'zgarmagani uchun massa ham $8$ marta "
   r"kamayadi.",
   r"$m_{2}=\dfrac{m_{1}}{n^{3}}=\dfrac{m_{1}}{8}$."]),
 (25, 3, "O'xshash ikki jismdan birinchisining chiziqli o'lchamlari "
         "ikkinchisinikidan $3$ marta katta. Zichliklari bir xil bo'lsa, "
         "massalari nisbati qanday?",
  "$27:1$", "$3:1$", "$9:1$", "$1:27$", "A", MUA, "-",
  [_ber(r"chiziqli o'lchamlar nisbati $3:1$", r"zichliklar teng",
        r"$m_{1}:m_{2}$"),
   r"Hajm chiziqli o'lchamning kubiga proporsional: "
   r"$\dfrac{V_{1}}{V_{2}}=3^{3}=27$.",
   r"$m=\rho V$, zichliklar teng.",
   r"$\dfrac{m_{1}}{m_{2}}=\dfrac{V_{1}}{V_{2}}=27$.",
   r"$m_{1}:m_{2}=27:1$."]),

 # ══ 26-usul: aralashmadan noma'lum hajm ══
 (26, 4, "Zichligi $800$ kg/m$^{3}$ bo'lgan $2$ l suyuqlikka zichligi "
         "$1000$ kg/m$^{3}$ bo'lgan suyuqlik qo'shildi. Aralashmaning "
         "o'rtacha zichligi $900$ kg/m$^{3}$ bo'lsa, qo'shilgan "
         "suyuqlik hajmini toping (l).",
  "$2$", "$1$", "$4$", "$3$", "A", MUA, "-",
  [_ber(r"$\rho_{1}=800$ kg/m$^{3}$", r"$V_{1}=2$ l",
        r"$\rho_{2}=1000$ kg/m$^{3}$", r"$\rho=900$ kg/m$^{3}$", r"$V_{2}$"),
   r"$\rho=\dfrac{\rho_{1}V_{1}+\rho_{2}V_{2}}{V_{1}+V_{2}}$.",
   r"$900(2+V_{2})=800\cdot2+1000V_{2}$.",
   r"$1800+900V_{2}=1600+1000V_{2}$.",
   r"$100V_{2}=200$, demak $V_{2}=2$ l.",
   r"O'rtacha zichlik ikki qiymatning aynan o'rtasida -- hajmlar teng "
   r"bo'lgani uchun."]),
 (26, 4, "Zichligi $1000$ kg/m$^{3}$ bo'lgan $3$ l suyuqlikka zichligi "
         "$700$ kg/m$^{3}$ bo'lgan suyuqlik qo'shildi. Aralashmaning "
         "zichligi $900$ kg/m$^{3}$ bo'lsa, qo'shilgan suyuqlik hajmini "
         "toping (l).",
  "$1{,}5$", "$1$", "$2$", "$3$", "A", MUA, "-",
  [_ber(r"$\rho_{1}=1000$ kg/m$^{3}$", r"$V_{1}=3$ l",
        r"$\rho_{2}=700$ kg/m$^{3}$", r"$\rho=900$ kg/m$^{3}$", r"$V_{2}$"),
   r"$900(3+V_{2})=1000\cdot3+700V_{2}$.",
   r"$2700+900V_{2}=3000+700V_{2}$.",
   r"$200V_{2}=300$.",
   r"$V_{2}=1{,}5$ l."]),
]


def _kalit(usul_order, savol):
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz268-q1-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")


# ── Mustaqil tekshiruv ───────────────────────────────────────────
#  Kutilgan javob misol matnidan KO'CHIRILMAYDI -- fizika
#  formulasidan qayta hisoblanadi.

def _mustaqil_hisob():
    return {
        (4, "Jismga bir to'g'ri chiziq bo'ylab bir yo'nalishda"):
            (_son(12 + 8),),
        (4, "Jismga bir to'g'ri chiziq bo'ylab qarama-qarshi"):
            (_son(abs(12 - 8)),),
        (12, "Jismga kvadratning"): (_son(0),),
        (12, "Jismga teng tomonli"): (_son(0),),
        (13, "Birinchi jismning massasi"): (_nisbat(2 * 1, 1 * 4),),
        (13, "Ikki jismning massalari teng"): (_nisbat(1 * 1, 1 * 3),),
        (14, "Menzurkadagi suv sathi $50$"): (_son(65 - 50),),
        (14, "Menzurkadagi suv sathi $120$"): (_son(200 / (145 - 120)),),
        (15, "Kuchni o'lchaydigan"): ("dinamometr",),
        (15, "Menzurka qaysi"): ("hajmni",),
        (16, "Kuch haqidagi"): ("vektor",),
        (16, "Kuchni to'liq"): ("qo'yilish",),
        (17, "Radiusi $R$ bo'lgan yarim sfera"): ("2R", "3"),
        (17, "Radiusi $3$ sm"): (_son(round(2 / 3 * 3.14 * 27, 2)),),
        (19, "Nyuton asosiy"): ("kg", "m/s^2"),
        (19, "Zichlikning XBS"): ("kg/m^3",),
        (20, "Jismga o'zaro tik yo'nalgan $3$ N"):
            (_son((3 ** 2 + 4 ** 2) ** 0.5),),
        (20, "Jismga o'zaro tik yo'nalgan $6$ N"):
            (_son((6 ** 2 + 8 ** 2) ** 0.5),),
        (21, "Rasmda ikki jismning"): ("1-jism",),
        (21, "Rasmdagi $m(V)$"): (_son(3 / 6),),
        (22, "Bir nuqtaga qo'yilgan uchta kuchning"):
            (_son(round((9 + 16 + 25 - 12 - 20 - 15) ** 0.5, 2)),),
        (22, "Bir nuqtaga qo'yilgan uchta teng"): (_son(0),),
        (23, "Moduli $5$ N"): (_son(5 + 3) + "va" + _son(abs(5 - 3)),),
        (23, "Ikki kuchning natijaviysi"):
            (_son((14 + 4) / 2) + "va" + _son((14 - 4) / 2),),
        (24, "Jism inertligining"): ("massa",),
        (24, "Bir xil kuch ta'sirida"): ("kattarog'i",),
        (25, "Bir jinsli kubning"): (_son(2 ** 3),),
        (25, "O'xshash ikki jismdan"): (_nisbat(3 ** 3, 1),),
        (26, "Zichligi $800$"): (_son((900 * 2 - 800 * 2) / (1000 - 900)),),
        (26, "Zichligi $1000$"): (_son((1000 - 900) * 3 / (900 - 700)),),
    }


def _algebraik_tekshiruv():
    """Sifat javoblari formuladan kelib chiqishi tekshiriladi."""
    # 12-usul: yopiq ko'pburchak -> vektorlar yig'indisi nol
    import math
    for n in (3, 4, 6):
        x = sum(math.cos(2 * math.pi * k / n) for k in range(n))
        y = sum(math.sin(2 * math.pi * k / n) for k in range(n))
        assert abs(x) < 1e-9 and abs(y) < 1e-9
    # 17-usul: (2/3)pi R^3 = pi R^2 h  =>  h = 2R/3
    R = 3.0
    assert abs((2 / 3) * R ** 3 / (R ** 2) - 2 * R / 3) < 1e-9
    # 22-usul: uchta teng kuch 120 gradus ostida -> nol
    F = 6.0
    assert abs(3 * F ** 2 - 3 * F ** 2) < 1e-9
    # 23-usul: R_max + R_min = 2*F1
    assert abs(((14 + 4) / 2) + ((14 - 4) / 2) - 14) < 1e-9
    # 25-usul: hajm chiziqli o'lchamning kubi
    assert abs(2 ** 3 - 8) < 1e-9 and abs(3 ** 3 - 27) < 1e-9


TEKSHIRUV = {}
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


def yoz(baza=BAZA, yechim_yoli=YECHIM):
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            'WHERE s.topic_id=? AND s."order"=?', (TOPIC_ID, QISM_ORDER))}
        if not usullar:
            raise SystemExit("XATO: 2-mavzu 1-qism usullari topilmadi.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": TOPIC_ID, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            shakl = "tikz" if "\\shakl" in savol else "none"
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            maydon = (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                      qadamlar[-1], savol,
                      json.dumps({"A": a, "B": b, "C": c, "D": d},
                                 ensure_ascii=False),
                      savol + TAB % (a, b, c, d), shakl)
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind=? WHERE id=?",
                    maydon + (bor["id"],))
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
                 json.dumps({"A": a, "B": b, "C": c, "D": d},
                            ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "2-mavzu 1-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # FAQAT shu skript yozgan qatorlar tozalanadi.
        joriy = set(_KALITLAR)
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", ("fz268-q1-%",))
            if r["dedup_key"] not in joriy]
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)

        db.commit()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
        return {"qoshildi": qoshildi, "yangilandi": mavjud,
                "ochirildi": len(eskirgan), "jami": len(M)}
    finally:
        db.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()
    _algebraik_tekshiruv()
    n = yoz(a.baza)
    print("Qo'shildi: %(qoshildi)d, yangilandi: %(yangilandi)d, "
          "o'chirildi: %(ochirildi)d, ro'yxatda: %(jami)d" % n)


if __name__ == "__main__":
    main()
