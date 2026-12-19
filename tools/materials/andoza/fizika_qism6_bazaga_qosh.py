# -*- coding: utf-8 -*-
"""Fizika 6-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Tekis o'zgaruvchan harakat grafiklari" (subtopic source_id 10006).
Taksonomiyada 36 usul; ommaviy importdan 9 tasi qoplangan, qolgan 29 tasi
shu skript bilan to'ldiriladi.

Barcha misollar GRAFIKLI: har biriga `materials/tikz/fizika.tex` dagi
makros orqali chizma qo'yiladi. Grafik konfiguratsiyalari `G` lug'atida --
bir grafik bir necha misolda qayta ishlatiladi, shunda o'quvchi bitta
chizmani turli savol nuqtai nazaridan o'qishni o'rganadi.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin grafikdan o'qish,
formula, hisob, javob.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_qism6_bazaga_qosh.py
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

QISM_SOURCE_ID = 10006

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

MUA = "Muallif - Excel kanonik shabloni asosida"
TUR = {MUA: "muallif"}

# ── Grafik konfiguratsiyalari ────────────────────────────────────
# Bir chizma bir necha misolda qayta ishlatiladi: o'quvchi bitta
# grafikdan turli kattaliklarni o'qishni mashq qiladi.
G = {
    # v(t): 0 dan 8 m/s gacha 8 s da  =>  a = 1, S = 32 m
    "v_uch":   r"\grafikTezlanish{8}{8}{0}{8}{0}{8}",
    # v(t): 0 dan 6 m/s gacha 6 s da, yuza 0..4 s  =>  a = 1, S(4) = 8 m
    "v_uch2":  r"\grafikTezlanish{6}{6}{0}{6}{0}{4}",
    # v(t): 6 m/s dan 0 gacha 6 s da  =>  a = -1, S = 18 m
    "v_torm":  r"\grafikTezlanish{6}{6}{6}{0}{0}{6}",
    # v(t): 2 dan 8 m/s gacha 8 s da  =>  a = 0,75
    "v_trap":  r"\grafikTezlanish{8}{8}{2}{8}{0}{8}",
    # v(t) pog'onali: 3 s da 4 m/s, 2 s da 6 m/s, 3 s da 2 m/s => S = 30
    "v_pog":   r"\grafikPogona{8}{6}{3/4, 2/6, 3/2}",
    # v(t) ikki bosqich: 4 s da 3 m/s, 4 s da 6 m/s  =>  S = 36
    "v_ikki":  r"\grafikPogona{8}{6}{4/3, 4/6}",
    # v(t) ishora o'zgaradi: 6 -> 0 (4 s) -> -4 (8 s)
    "v_ishora": r"\grafikV{8}{6}{-4}{(0,6) (4,0) (8,-4)}",
    # v(t) uch bo'lak: 0->4 (2 s), tekis (3 s), 4->8 (3 s)
    "v_uch3":  r"\grafikV{8}{8}{0}{(0,0) (2,4) (5,4) (8,8)}",
    # a(t): 3 s da 2, 2 s da 0, 3 s da -2  =>  jami Dv = 0
    "a_uch":   r"\grafikA{8}{4}{-2}{3/2, 2/0, 3/-2}",
    # a(t): 3 s da 2, 3 s da 0  =>  Dv = 6
    "a_ikki":  r"\grafikA{6}{4}{0}{3/2, 3/0}",
    # a(t): 2 s da 3, 2 s da 0, 2 s da -2  =>  Dv = 6 - 4 = 2
    "a_uchb":  r"\grafikA{6}{4}{-2}{2/3, 2/0, 2/-2}",
    # x(t): 1 -> 3 (2 s), tekis (2 s), 3 -> 6 (2 s)
    "x_siniq": r"\grafikXT{6}{6}{(0,1) (2,3) (4,3) (6,6)}{s}{m}",
    # x(t): 4 -> 0 (2 s), tekis (2 s), 0 -> 6 (2 s)  =>  S = 10, Dx = 2
    "x_qaytish": r"\grafikXT{6}{6}{(0,4) (2,0) (4,0) (6,6)}{s}{m}",
    # x(t) parabola: x = 0,25 t^2  (v0 = 0, a = 0,5)
    "x_par":   r"\grafikParabola{6}{9}{0}{0}{0.5}",
    # ikki jism v(t): 1) 0 -> 8;  2) 6 -> 2
    "v_2jism": r"\grafikVIkki{8}{8}{(0,0) (8,8)}{(0,6) (8,2)}",
    # ikki jism v(t): 1) tekis 6 m/s;  2) 0 dan a = 3 bilan
    "v_quvish": r"\grafikVIkki{6}{12}{(0,6) (6,6)}{(0,0) (4,12)}",
    # v(t): 8 m/s dan 0 gacha 4 s da  =>  a = -2, S = 16 m
    "v_torm2": r"\grafikTezlanish{4}{8}{8}{0}{0}{4}",
    # v(t) pog'onali: 2 s da 8 m/s, 4 s da 3 m/s  =>  S = 16 + 12 = 28
    "v_pog2":  r"\grafikPogona{6}{8}{2/8, 4/3}",
    # v(t) ishora o'zgaradi: 4 -> 0 (2 s) -> -4 (6 s); S = 12, Dx = -4
    "v_ishora2": r"\grafikV{6}{4}{-4}{(0,4) (2,0) (6,-4)}",
    # x(t) zigzag: 2 -> 6 -> 1 -> 3;  S = 4+5+2 = 11, Dx = 1
    "x_zigzag": r"\grafikXT{6}{6}{(0,2) (2,6) (4,1) (6,3)}{s}{m}",
    # v(t) uch bo'lak, turli qiyalik: a = 1, 2, 0
    "v_uch4":  r"\grafikV{9}{9}{0}{(0,0) (3,3) (6,9) (9,9)}",
    # a(t): 3 s da +2, 3 s da -1  =>  Dv = 6 - 3 = 3
    "a_ikki2": r"\grafikA{6}{4}{-2}{3/2, 3/-1}",
}


def sh(nom: str) -> str:
    """Grafikni savol matniga qo'shadi."""
    return "\n\\shakl{%s}" % G[nom]


def _ber(*juftlar: str) -> str:
    """'Berilgan / Topish' bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 2-usul: v(t) uchburchak yuzasidan yo'l (v0 = 0) ══
 (2, 3, "Rasmda jismning $v(t)$ grafigi berilgan. Jismning $8$ sekundda "
        "bosgan yo'lini toping (m)." + sh("v_uch"),
  "$16$", "$32$", "$64$", "$8$", "B", MUA, "-",
  [_ber(r"grafikdan: $v_{0}=0$", r"$v=8$ m/s", r"$t=8$ s", r"$S$"),
   r"$v(t)$ grafikda yo'l -- chiziq ostidagi yuza.",
   r"Shakl -- to'g'ri burchakli uchburchak: $S=\dfrac{1}{2}\,t\,v$.",
   r"$S=\dfrac{1}{2}\cdot8\cdot8$.",
   r"$S=32$ m. ($C$ varianti -- yarimga bo'lish unutilgan.)"]),
 (2, 3, "Rasmdagi $v(t)$ grafikka ko'ra jism dastlabki $4$ sekundda qancha "
        "yo'l bosadi (m)?" + sh("v_uch2"),
  "$8$", "$12$", "$16$", "$24$", "A", MUA, "-",
  [_ber(r"$v_{0}=0$", r"grafikdan $4$ s da $v=4$ m/s", r"$S$"),
   r"$0$--$4$ s oralig'idagi yuza -- uchburchak.",
   r"$S=\dfrac{1}{2}\cdot t\cdot v=\dfrac{1}{2}\cdot4\cdot4$.",
   r"$S=8$ m.",
   r"Tekshirish: $a=1$ m/s$^{2}$, $S=\dfrac{1\cdot16}{2}=8$ m."]),

 # ══ 4-usul: v(t) grafikda tormozlanish va to'xtash vaqti ══
 (4, 3, "Rasmda tormozlanayotgan jismning $v(t)$ grafigi berilgan. Jism "
        "qachon to'xtaydi va tormozlanish yo'li qancha bo'ladi?"
        + sh("v_torm"),
  "$6$ s; $18$ m", "$6$ s; $36$ m", "$3$ s; $18$ m", "$6$ s; $9$ m",
  "A", MUA, "-",
  [_ber(r"grafikdan: $v_{0}=6$ m/s", r"chiziq $t$ o'qini kesadi",
        r"to'xtash vaqti va yo'l"),
   r"Jism to'xtagan payt -- grafik $t$ o'qini kesgan nuqta: $t=6$ s.",
   r"Yo'l -- chiziq ostidagi uchburchak yuzasi.",
   r"$S=\dfrac{1}{2}\cdot6\cdot6$.",
   r"$S=18$ m."]),

 # ══ 6-usul: x(t) chiziqli grafik qiyaligidan tezlik ══
 (6, 2, "Rasmda jismning $x(t)$ grafigi berilgan. Jismning $0$ dan $2$ s "
        "gacha bo'lgan tezligini toping (m/s)." + sh("x_siniq"),
  "$1$", "$2$", "$3$", "$0{,}5$", "A", MUA, "-",
  [_ber(r"grafikdan: $t=0$ da $x=1$ m", r"$t=2$ s da $x=3$ m", r"$v$"),
   r"$x(t)$ grafikning qiyaligi tezlikni beradi.",
   r"$v=\dfrac{\Delta x}{\Delta t}=\dfrac{3-1}{2-0}$.",
   r"$v=\dfrac{2}{2}=1$ m/s."]),
 (6, 2, "Rasmdagi $x(t)$ grafikka ko'ra jismning $4$ dan $6$ s gacha "
        "bo'lgan tezligi qanday (m/s)?" + sh("x_siniq"),
  "$1$", "$1{,}5$", "$3$", "$0$", "B", MUA, "-",
  [_ber(r"$t=4$ s da $x=3$ m", r"$t=6$ s da $x=6$ m", r"$v$"),
   r"Qiyalik: $v=\dfrac{\Delta x}{\Delta t}$.",
   r"$v=\dfrac{6-3}{6-4}=\dfrac{3}{2}$.",
   r"$v=1{,}5$ m/s. Bu chiziq birinchi bo'lakdan tikroq -- "
   r"tezlik ham katta."]),

 # ══ 9-usul: v(t) grafik yuzasidan o'rtacha tezlik ══
 (9, 3, "Rasmdagi $v(t)$ grafikka ko'ra jismning $8$ sekunddagi o'rtacha "
        "tezligini toping (m/s)." + sh("v_uch"),
  "$8$", "$4$", "$32$", "$2$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$v=8$ m/s", r"$t=8$ s", r"$v_{\text{o'r}}$"),
   r"Avval yo'lni topamiz -- grafik ostidagi uchburchak yuzasi.",
   r"$S=\dfrac{1}{2}\cdot8\cdot8=32$ m.",
   r"$v_{\text{o'r}}=\dfrac{S}{t}=\dfrac{32}{8}$.",
   r"$v_{\text{o'r}}=4$ m/s. Tekis o'zgaruvchan harakatda bu "
   r"$\dfrac{v_{0}+v}{2}=\dfrac{0+8}{2}$ bilan ham chiqadi."]),
 (9, 3, "Rasmdagi pog'onali $v(t)$ grafikka ko'ra jismning butun harakat "
        "davomidagi o'rtacha tezligini toping (m/s)." + sh("v_pog"),
  "$4$", "$3{,}75$", "$3$", "$6$", "B", MUA, "-",
  [_ber(r"grafikdan: $3$ s da $4$ m/s", r"$2$ s da $6$ m/s",
        r"$3$ s da $2$ m/s", r"$v_{\text{o'r}}$"),
   r"Umumiy yo'l -- pog'onalar ostidagi yuzalar yig'indisi.",
   r"$S=4\cdot3+6\cdot2+2\cdot3=12+12+6=30$ m.",
   r"Umumiy vaqt: $t=3+2+3=8$ s.",
   r"$v_{\text{o'r}}=\dfrac{30}{8}=3{,}75$ m/s."]),

 # ══ 10-usul: sekinlanuvchan harakat grafigidan yo'l ══
 (10, 3, "Rasmda sekinlanuvchan harakatning $v(t)$ grafigi berilgan. "
         "Jism to'xtaguncha qancha yo'l bosadi (m)?" + sh("v_torm"),
  "$36$", "$18$", "$9$", "$12$", "B", MUA, "-",
  [_ber(r"$v_{0}=6$ m/s", r"$v=0$", r"$t=6$ s", r"$S$"),
   r"Sekinlanuvchan harakatda ham yo'l -- grafik ostidagi yuza.",
   r"Shakl uchburchak: $S=\dfrac{1}{2}\,t\,v_{0}$.",
   r"$S=\dfrac{1}{2}\cdot6\cdot6$.",
   r"$S=18$ m."]),

 # ══ 11-usul: x(t) parabola bo'yicha harakat turini aniqlash ══
 (11, 3, "Rasmda jismning $x(t)$ grafigi berilgan. Jism qanday harakat "
         "qilmoqda?" + sh("x_par"),
  "tekis harakat", "tekis tezlanuvchan", "tekis sekinlanuvchan",
  "tinch turibdi", "B", MUA, "-",
  [_ber(r"$x(t)$ grafigi parabola", r"harakat turi"),
   r"$x(t)$ to'g'ri chiziq bo'lsa -- tekis harakat, parabola bo'lsa -- "
   r"tekis o'zgaruvchan.",
   r"Grafik parabola va yuqoriga ochilgan.",
   r"Qiyalik (ya'ni tezlik) vaqt o'tishi bilan ortib bormoqda.",
   r"Demak harakat \textbf{tekis tezlanuvchan}."]),
 (11, 3, "Rasmdagi $x(t)$ parabolaga ko'ra jismning boshlang'ich tezligi "
         "qanday (m/s)?" + sh("x_par"),
  "$0$", "$1$", "$2$", "$0{,}5$", "A", MUA, "-",
  [_ber(r"$x(t)$ parabolasi", r"$t=0$ da qiyalik", r"$v_{0}$"),
   r"Boshlang'ich tezlik -- $t=0$ dagi urinmaning qiyaligi.",
   r"Grafik boshida gorizontal -- urinma $t$ o'qiga parallel.",
   r"Qiyalik nolga teng.",
   r"$v_{0}=0$. Jism tinch holatdan harakat boshlagan."]),

 # ══ 12-usul: v(t) ikki bosqichli grafikdan umumiy yo'l ══
 (12, 4, "Rasmda jismning ikki bosqichli $v(t)$ grafigi berilgan. Jismning "
         "umumiy bosib o'tgan yo'lini toping (m)." + sh("v_ikki"),
  "$24$", "$36$", "$12$", "$48$", "B", MUA, "-",
  [_ber(r"1-bosqich: $4$ s da $3$ m/s", r"2-bosqich: $4$ s da $6$ m/s",
        r"$S$"),
   r"Har bosqichning yo'li -- o'z to'g'ri to'rtburchagining yuzasi.",
   r"$S_{1}=3\cdot4=12$ m.",
   r"$S_{2}=6\cdot4=24$ m.",
   r"$S=S_{1}+S_{2}=12+24=36$ m."]),

 # ══ 14-usul: v(t) grafikda harakat yo'nalishi o'zgarishi ══
 (14, 4, "Rasmda jismning $v(t)$ grafigi berilgan. Jismning $8$ sekundda "
         "bosgan yo'li va ko'chishini toping (m)." + sh("v_ishora"),
  "$20$; $4$", "$4$; $20$", "$20$; $20$", "$12$; $8$", "A", MUA, "-",
  [_ber(r"$0$--$4$ s: $v$ $6$ dan $0$ gacha",
        r"$4$--$8$ s: $v$ $0$ dan $-4$ gacha", r"$S$ va $\Delta x$"),
   r"Grafik $t$ o'qini $4$-sekundda kesadi -- jism to'xtab, orqaga qaytdi.",
   r"Birinchi yuza: $S_{1}=\dfrac{1}{2}\cdot4\cdot6=12$ m (oldinga).",
   r"Ikkinchi yuza: $S_{2}=\dfrac{1}{2}\cdot4\cdot4=8$ m (orqaga).",
   r"Yo'l -- modullar yig'indisi: $S=12+8=20$ m.",
   r"Ko'chish -- ishorali yig'indi: $\Delta x=12-8=4$ m."]),

 # ══ 15-usul: x(t) dan bosib o'tilgan yo'l ══
 (15, 3, "Rasmda jismning $x(t)$ grafigi berilgan. Jismning $6$ sekundda "
         "bosgan yo'lini toping (m)." + sh("x_qaytish"),
  "$2$", "$6$", "$10$", "$4$", "C", MUA, "-",
  [_ber(r"$x$: $4 \to 0$ ($0$--$2$ s)", r"$x=0$ ($2$--$4$ s)",
        r"$x$: $0 \to 6$ ($4$--$6$ s)", r"$S$"),
   r"Yo'l -- har bo'lakdagi koordinata o'zgarishi \emph{modullarining} "
   r"yig'indisi.",
   r"$|{-4}|+0+|{+6}|$.",
   r"$S=4+0+6$.",
   r"$S=10$ m. (Ko'chish esa $\Delta x=6-4=2$ m -- $A$ varianti.)"]),

 # ══ 16-usul: x(t) dan harakatlangan vaqt ══
 (16, 3, "Rasmdagi $x(t)$ grafikka ko'ra jism necha sekund davomida "
         "harakatlangan (tinch turmagan)?" + sh("x_siniq"),
  "$6$", "$4$", "$2$", "$3$", "B", MUA, "-",
  [_ber(r"$x(t)$ grafigi", r"harakatlangan vaqt"),
   r"Grafik \emph{gorizontal} bo'lgan oraliqda koordinata o'zgarmaydi -- "
   r"jism tinch turadi.",
   r"$2$--$4$ s oralig'ida grafik gorizontal: $2$ s tinch turgan.",
   r"Qolgan oraliqlarda qiya -- harakatlangan.",
   r"$t_{\text{harakat}}=6-2=4$ s."]),
 (16, 3, "Rasmdagi $x(t)$ grafikka ko'ra jism qaysi oraliqda tinch turgan?"
         + sh("x_qaytish"),
  "$0$--$2$ s", "$2$--$4$ s", "$4$--$6$ s", "tinch turmagan",
  "B", MUA, "-",
  [_ber(r"$x(t)$ grafigi", r"tinch turgan oraliq"),
   r"Tinch turish -- koordinata o'zgarmasligi, ya'ni gorizontal bo'lak.",
   r"$0$--$2$ s da $x$ $4$ dan $0$ gacha kamaydi -- harakat bor.",
   r"$2$--$4$ s da $x=0$ o'zgarmadi -- \textbf{tinch turibdi}.",
   r"$4$--$6$ s da $x$ $0$ dan $6$ gacha ortdi -- harakat bor."]),

 # ══ 17-usul: v(t) ga mos x(t) grafigini tanlash ══
 (17, 3, "Jismning $v(t)$ grafigi rasmda ko'rsatilgan. Unga mos $x(t)$ "
         "grafigi qanday ko'rinishda bo'ladi?" + sh("v_uch"),
  "gorizontal to'g'ri chiziq", "qiya to'g'ri chiziq",
  "yuqoriga ochilgan parabola", "pastga ochilgan parabola", "C", MUA, "-",
  [_ber(r"$v(t)$ -- $0$ dan ortib boruvchi to'g'ri chiziq",
        r"mos $x(t)$"),
   r"$v(t)$ qiya to'g'ri chiziq $\Rightarrow$ $a=\text{const}>0$ -- "
   r"tekis tezlanuvchan harakat.",
   r"Tekis tezlanuvchan harakatda "
   r"$x=x_{0}+v_{0}t+\dfrac{at^{2}}{2}$ -- $t^{2}$ bor.",
   r"$t^{2}$ li bog'lanish grafigi -- parabola.",
   r"$a>0$ bo'lgani uchun parabola \textbf{yuqoriga} ochiladi."]),
 (17, 3, "Jismning $v(t)$ grafigi gorizontal to'g'ri chiziq. Unga mos "
         "$a(t)$ va $x(t)$ grafiklari qanday bo'ladi?",
  "$a$ -- nol chiziq; $x$ -- qiya to'g'ri",
  "$a$ -- qiya to'g'ri; $x$ -- parabola",
  "$a$ -- nol chiziq; $x$ -- parabola",
  "$a$ -- gorizontal; $x$ -- gorizontal", "A", MUA, "-",
  [_ber(r"$v(t)$ -- gorizontal", r"mos $a(t)$ va $x(t)$"),
   r"$v$ o'zgarmasa, tezlanish nolga teng: $a=0$.",
   r"$a(t)$ grafigi -- $t$ o'qi ustidagi nol chiziq.",
   r"Tekis harakatda $x=x_{0}+vt$ -- $t$ ga chiziqli bog'liq.",
   r"Demak $x(t)$ -- qiya to'g'ri chiziq."]),

 # ══ 18-usul: v(t) bo'laklaridagi tezlanishlarni taqqoslash ══
 (18, 4, "Rasmda jismning uch bo'lakli $v(t)$ grafigi berilgan. Qaysi "
         "bo'lakda tezlanish eng katta?" + sh("v_uch3"),
  "$0$--$2$ s", "$2$--$5$ s", "$5$--$8$ s", "hamma joyda bir xil",
  "A", MUA, "-",
  [_ber(r"$0$--$2$ s: $v$ $0 \to 4$", r"$2$--$5$ s: $v=4$",
        r"$5$--$8$ s: $v$ $4 \to 8$", r"eng katta $a$"),
   r"Tezlanish -- $v(t)$ grafigining qiyaligi.",
   r"$a_{1}=\dfrac{4-0}{2-0}=2$ m/s$^{2}$.",
   r"$a_{2}=\dfrac{4-4}{3}=0$ (gorizontal).",
   r"$a_{3}=\dfrac{8-4}{8-5}=\dfrac{4}{3}\approx1{,}33$ m/s$^{2}$.",
   r"Eng katta -- birinchi bo'lakda ($2>1{,}33>0$)."]),

 # ══ 19-usul: yo'l-vaqt grafigining fizik to'g'riligi ══
 (19, 3, "Quyidagi mulohazalardan qaysi biri \\emph{noto'g'ri}? Yo'l-vaqt "
         "($S$--$t$) grafigi haqida.",
  "$S$ hech qachon manfiy bo'lmaydi",
  "$S$ vaqt o'tishi bilan kamayishi mumkin",
  "gorizontal bo'lak jism tinch turganini bildiradi",
  "qiyalik tezlikni beradi", "B", MUA, "-",
  [_ber(r"$S$--$t$ grafigi haqidagi mulohazalar",
        r"noto'g'risini topish"),
   r"Yo'l -- bosib o'tilgan masofa, u \emph{to'planib boradi}.",
   r"Jism orqaga qaytsa ham yo'l ortadi (masofa qo'shiladi).",
   r"Demak $S$ hech qachon kamaymaydi -- $B$ mulohaza noto'g'ri.",
   r"Diqqat: \emph{koordinata} $x$ esa kamayishi mumkin -- "
   r"$x$--$t$ va $S$--$t$ grafiklarini chalkashtirmang."]),
 (19, 3, "Jism $10$ sekundda $40$ m yo'l bosdi. Uning $S$--$t$ grafigi "
         "haqida qaysi mulohaza to'g'ri?",
  "grafik $t$ o'qidan pastga tushishi mumkin",
  "grafik faqat o'suvchi yoki gorizontal bo'ladi",
  "grafik doim to'g'ri chiziq bo'ladi",
  "grafik nolga qaytishi kerak", "B", MUA, "-",
  [_ber(r"$S=40$ m", r"$t=10$ s", r"grafik xossasi"),
   r"Yo'l manfiy bo'lmaydi va kamaymaydi.",
   r"Jism harakatlansa grafik ko'tariladi, to'xtasa gorizontal bo'ladi.",
   r"Uchinchi variant noto'g'ri: harakat notekis bo'lsa grafik "
   r"egri chiziq bo'ladi.",
   r"To'g'ri javob: grafik faqat o'suvchi yoki gorizontal."]),

 # ══ 20-usul: a(t) dan v(t) qurish ══
 (20, 3, "Rasmda jismning $a(t)$ grafigi berilgan. Tinch holatdan boshlagan "
         "jismning $6$-sekunddagi tezligini toping (m/s)." + sh("a_ikki"),
  "$2$", "$6$", "$12$", "$0$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$0$--$3$ s: $a=2$ m/s$^{2}$",
        r"$3$--$6$ s: $a=0$", r"$v(6)$"),
   r"$a(t)$ grafik ostidagi yuza tezlik o'zgarishini beradi.",
   r"Birinchi bo'lak: $\Delta v_{1}=2\cdot3=6$ m/s.",
   r"Ikkinchi bo'lak: $\Delta v_{2}=0\cdot3=0$ -- tezlik o'zgarmaydi.",
   r"$v=v_{0}+\Delta v=0+6$.",
   r"$v=6$ m/s."]),
 (20, 3, "Rasmdagi $a(t)$ grafikka ko'ra jismning $8$ sekunddagi tezlik "
         "o'zgarishini toping (m/s)." + sh("a_uch"),
  "$6$", "$0$", "$12$", "$-6$", "B", MUA, "-",
  [_ber(r"$0$--$3$ s: $a=2$", r"$3$--$5$ s: $a=0$",
        r"$5$--$8$ s: $a=-2$", r"$\Delta v$"),
   r"Yuzalarni \emph{ishorasi bilan} qo'shamiz.",
   r"$\Delta v_{1}=2\cdot3=+6$ m/s.",
   r"$\Delta v_{2}=0\cdot2=0$.",
   r"$\Delta v_{3}=(-2)\cdot3=-6$ m/s.",
   r"$\Delta v=6+0-6=0$ -- oxirgi tezlik boshlang'ichiga teng."]),

 # ══ 21-usul: tashkil etuvchidan to'liq tezlanish ══
 (21, 4, "Jism to'g'ri chiziq bo'ylab harakatlanmoqda. Uning tezlanishining "
         "vertikal tashkil etuvchisi $3$ m/s$^{2}$, traektoriya gorizontga "
         "$30^{\\circ}$ burchak ostida. To'liq tezlanishni toping "
         "(m/s$^{2}$). ($\\sin30^{\\circ}=0{,}5$)",
  "$1{,}5$", "$6$", "$3$", "$4{,}5$", "B", MUA, "-",
  [_ber(r"$a_{y}=3$ m/s$^{2}$", r"$\alpha=30^{\circ}$", r"$a$"),
   r"Vertikal tashkil etuvchi -- to'liq tezlanishning $\sin$ ga "
   r"ko'paytmasi: $a_{y}=a\sin\alpha$.",
   r"Bundan $a=\dfrac{a_{y}}{\sin\alpha}$.",
   r"$a=\dfrac{3}{0{,}5}$.",
   r"$a=6$ m/s$^{2}$. ($A$ varianti -- ko'paytirish bilan bo'lish "
   r"almashtirilgan.)"]),
 (21, 4, "Tezlanishning gorizontal tashkil etuvchisi $8$ m/s$^{2}$, "
         "traektoriya gorizontga $60^{\\circ}$ burchak ostida. To'liq "
         "tezlanishni toping (m/s$^{2}$). ($\\cos60^{\\circ}=0{,}5$)",
  "$4$", "$16$", "$8$", "$12$", "B", MUA, "-",
  [_ber(r"$a_{x}=8$ m/s$^{2}$", r"$\alpha=60^{\circ}$", r"$a$"),
   r"Gorizontal tashkil etuvchi: $a_{x}=a\cos\alpha$.",
   r"$a=\dfrac{a_{x}}{\cos\alpha}$.",
   r"$a=\dfrac{8}{0{,}5}$.",
   r"$a=16$ m/s$^{2}$."]),

 # ══ 22-usul: sekinlanish oralig'ini aniqlash ══
 (22, 3, "Rasmda jismning $v(t)$ grafigi berilgan. Qaysi oraliqda tezlik "
         "va tezlanish qarama-qarshi yo'nalgan (jism sekinlanadi)?"
         + sh("v_ishora"),
  "$0$--$4$ s", "$4$--$8$ s", "butun harakat davomida", "hech qaysi",
  "A", MUA, "-",
  [_ber(r"$v$: $6 \to 0 \to -4$", r"sekinlanish oralig'i"),
   r"Grafik pastga qarab ketmoqda, demak tezlanish manfiy: $a<0$ "
   r"(butun davomida).",
   r"$0$--$4$ s da tezlik musbat ($v>0$), tezlanish manfiy -- "
   r"ular \textbf{qarama-qarshi}, jism sekinlanadi.",
   r"$4$--$8$ s da tezlik ham manfiy ($v<0$), tezlanish ham manfiy -- "
   r"ular \emph{bir xil} yo'nalgan, jism tezlanadi (orqaga).",
   r"Javob: $0$--$4$ s."]),
 (22, 3, "Jismning tezligi musbat, tezlanishi manfiy. Jism qanday harakat "
         "qilmoqda?",
  "tezlanuvchan", "sekinlanuvchan", "tekis", "tinch turibdi",
  "B", MUA, "-",
  [_ber(r"$v>0$", r"$a<0$", r"harakat turi"),
   r"Tezlik va tezlanish yo'nalishlarini solishtiramiz.",
   r"$v>0$ -- jism musbat yo'nalishda ketmoqda.",
   r"$a<0$ -- tezlanish teskari yo'nalgan.",
   r"Ular qarama-qarshi $\Rightarrow$ tezlik moduli kamayadi.",
   r"Harakat \textbf{sekinlanuvchan}."]),

 # ══ 23-usul: v(t) dan a(t) grafigini tanlash ══
 (23, 3, "Rasmdagi $v(t)$ grafikka mos $a(t)$ grafigi qanday bo'ladi?"
         + sh("v_uch"),
  "$a=0$ gorizontal chiziq", "$a=1$ m/s$^{2}$ gorizontal chiziq",
  "qiya ko'tariluvchi chiziq", "parabola", "B", MUA, "-",
  [_ber(r"$v$: $0 \to 8$ m/s, $t=8$ s", r"mos $a(t)$"),
   r"$v(t)$ to'g'ri chiziq -- qiyaligi o'zgarmas, demak $a=\text{const}$.",
   r"$a=\dfrac{\Delta v}{\Delta t}=\dfrac{8-0}{8-0}$.",
   r"$a=1$ m/s$^{2}$.",
   r"$a$ o'zgarmas bo'lgani uchun $a(t)$ grafigi -- $1$ balandlikdagi "
   r"gorizontal chiziq."]),
 (23, 4, "Rasmdagi uch bo'lakli $v(t)$ grafikka mos $a(t)$ grafigi necha "
         "xil qiymatdan iborat bo'ladi?" + sh("v_uch3"),
  "$1$", "$2$", "$3$", "$4$", "C", MUA, "-",
  [_ber(r"$v(t)$ uch bo'lakli", r"$a(t)$ dagi qiymatlar soni"),
   r"Har bo'lakda qiyalik alohida hisoblanadi.",
   r"$a_{1}=\dfrac{4}{2}=2$ m/s$^{2}$.",
   r"$a_{2}=0$ (gorizontal bo'lak).",
   r"$a_{3}=\dfrac{4}{3}\approx1{,}33$ m/s$^{2}$.",
   r"Uchala qiymat ham har xil -- $a(t)$ grafigi $3$ pog'onadan iborat."]),

 # ══ 24-usul: a(t) yuzasidan berilgan paytdagi tezlik ══
 (24, 4, "Rasmda $a(t)$ grafigi berilgan. Jismning boshlang'ich tezligi "
         "$5$ m/s bo'lsa, $6$-sekunddagi tezligini toping (m/s)."
         + sh("a_uchb"),
  "$5$", "$7$", "$11$", "$2$", "B", MUA, "-",
  [_ber(r"$v_{0}=5$ m/s", r"$0$--$2$ s: $a=3$", r"$2$--$4$ s: $a=0$",
        r"$4$--$6$ s: $a=-2$", r"$v(6)$"),
   r"$a(t)$ ostidagi \emph{algebraik} yuza tezlik o'zgarishini beradi.",
   r"$\Delta v=3\cdot2+0\cdot2+(-2)\cdot2$.",
   r"$\Delta v=6+0-4=2$ m/s.",
   r"$v=v_{0}+\Delta v=5+2$.",
   r"$v=7$ m/s."]),

 # ══ 25-usul: a(t) dan bosqichma-bosqich yo'l ══
 (25, 4, "Rasmdagi $a(t)$ grafikka ko'ra tinch holatdan boshlagan jism "
         "dastlabki $3$ sekundda qancha yo'l bosadi (m)?" + sh("a_ikki"),
  "$6$", "$9$", "$18$", "$3$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$0$--$3$ s: $a=2$ m/s$^{2}$", r"$S$"),
   r"Birinchi bosqichda tezlanish o'zgarmas: $a=2$ m/s$^{2}$.",
   r"Tinch holatdan: $S=\dfrac{a\,t^{2}}{2}$.",
   r"$S=\dfrac{2\cdot3^{2}}{2}=\dfrac{18}{2}$.",
   r"$S=9$ m."]),
 (25, 5, "Rasmdagi $a(t)$ grafikka ko'ra tinch holatdan boshlagan jism "
         "$6$ sekundda jami qancha yo'l bosadi (m)?" + sh("a_ikki"),
  "$9$", "$18$", "$27$", "$36$", "C", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$0$--$3$ s: $a=2$", r"$3$--$6$ s: $a=0$", r"$S$"),
   r"Birinchi bosqich: $S_{1}=\dfrac{2\cdot9}{2}=9$ m, "
   r"oxirida $v=2\cdot3=6$ m/s.",
   r"Ikkinchi bosqichda $a=0$ -- jism $6$ m/s tekis harakatlanadi.",
   r"$S_{2}=v\cdot t=6\cdot3=18$ m.",
   r"$S=S_{1}+S_{2}=9+18$.",
   r"$S=27$ m."]),

 # ══ 27-usul: tezlik tenglamasidan harakat tenglamasi ══
 (27, 3, "Jismning tezlik tenglamasi $v=4+2t$ (m/s). Boshlang'ich "
         "koordinatasi $x_{0}=5$ m bo'lsa, harakat tenglamasini yozing.",
  "$x=5+4t+t^{2}$", "$x=5+4t+2t^{2}$", "$x=4+2t$", "$x=5+2t+4t^{2}$",
  "A", MUA, "-",
  [_ber(r"$v=4+2t$", r"$x_{0}=5$ m", r"$x(t)$"),
   r"$v=v_{0}+at$ bilan solishtiramiz: $v_{0}=4$ m/s, $a=2$ m/s$^{2}$.",
   r"Harakat tenglamasi: $x=x_{0}+v_{0}t+\dfrac{at^{2}}{2}$.",
   r"$x=5+4t+\dfrac{2t^{2}}{2}$.",
   r"$x=5+4t+t^{2}$. ($B$ varianti -- $a$ ni $2$ ga bo'lish unutilgan.)"]),

 # ══ 28-usul: v(t) qiyaligidan harakat turini aniqlash ══
 (28, 2, "Jismning $v(t)$ grafigi gorizontal to'g'ri chiziq. Jism qanday "
         "harakat qilmoqda?",
  "tekis tezlanuvchan", "tekis sekinlanuvchan",
  "to'g'ri chiziqli tekis", "tinch turibdi", "C", MUA, "-",
  [_ber(r"$v(t)$ -- gorizontal chiziq", r"harakat turi"),
   r"Gorizontal chiziqning qiyaligi nolga teng.",
   r"$v(t)$ qiyaligi tezlanishni beradi: $a=0$.",
   r"Tezlik o'zgarmas va noldan katta.",
   r"Demak harakat \textbf{to'g'ri chiziqli tekis}."]),
 (28, 3, "Rasmda jismning $v(t)$ grafigi berilgan. Grafik qiyaligi "
         "o'zgarmas. Bu qanday harakat?" + sh("v_trap"),
  "tekis harakat", "tekis tezlanuvchan", "notekis o'zgaruvchan",
  "tinch holat", "B", MUA, "-",
  [_ber(r"$v(t)$ -- qiyaligi o'zgarmas to'g'ri chiziq", r"harakat turi"),
   r"Qiyalik o'zgarmas $\Rightarrow$ tezlanish o'zgarmas: "
   r"$a=\text{const}$.",
   r"Grafik ko'tarilyapti $\Rightarrow$ $a>0$, tezlik ortadi.",
   r"Bu -- \textbf{tekis tezlanuvchan} harakat.",
   r"$a=\dfrac{8-2}{8}=0{,}75$ m/s$^{2}$."]),

 # ══ 29-usul: yuzalar tengligidan quvib yetish vaqti ══
 (29, 4, "Rasmda ikki jismning $v(t)$ grafiklari berilgan: $1$-jism "
         "$6$ m/s tekis, $2$-jism tinch holatdan $3$ m/s$^{2}$ tezlanish "
         "bilan. Ikkinchi jism birinchisini necha sekundda quvib yetadi?"
         + sh("v_quvish"),
  "$2$", "$4$", "$6$", "$3$", "B", MUA, "-",
  [_ber(r"$1$-jism: $v_{1}=6$ m/s tekis",
        r"$2$-jism: $v_{0}=0$, $a=3$ m/s$^{2}$", r"$t$"),
   r"Quvib yetish -- bosib o'tilgan yo'llar tenglashishi, ya'ni "
   r"$v(t)$ grafiklari ostidagi \textbf{yuzalar tengligi}.",
   r"$S_{1}=v_{1}t=6t$ (to'g'ri to'rtburchak).",
   r"$S_{2}=\dfrac{a\,t^{2}}{2}=1{,}5t^{2}$ (uchburchak).",
   r"$6t=1{,}5t^{2} \Rightarrow t=\dfrac{6}{1{,}5}$.",
   r"$t=4$ s."]),
 (29, 5, "Oldingi masaladagi sharoitda ikkinchi jism birinchisini quvib "
         "yetgan paytda uning tezligi qanday bo'ladi (m/s)?"
         + sh("v_quvish"),
  "$6$", "$9$", "$12$", "$3$", "C", MUA, "-",
  [_ber(r"$a=3$ m/s$^{2}$", r"quvib yetish vaqti $t=4$ s", r"$v_{2}$"),
   r"Avvalgi masaladan $t=4$ s.",
   r"$v_{2}=v_{0}+a\,t=0+3\cdot4$.",
   r"$v_{2}=12$ m/s.",
   r"Diqqat: quvib yetgan paytda tezliklar teng emas -- "
   r"ikkinchi jism $2$ marta tezroq ($12>6$). Teng bo'lgani -- "
   r"bosib o'tilgan \emph{yo'llar}."]),

 # ══ 30-usul: yuzalar ayirmasidan masofa ══
 (30, 4, "Rasmda ikki jismning $v(t)$ grafiklari berilgan. $8$ sekunddan "
         "keyin ular orasidagi masofani toping (m)." + sh("v_2jism"),
  "$0$", "$32$", "$64$", "$16$", "A", MUA, "-",
  [_ber(r"$1$-jism: $v$ $0 \to 8$ m/s", r"$2$-jism: $v$ $6 \to 2$ m/s",
        r"$t=8$ s", r"$d$"),
   r"Har jismning yo'li -- o'z grafigi ostidagi yuza.",
   r"$S_{1}=\dfrac{0+8}{2}\cdot8=32$ m (uchburchak).",
   r"$S_{2}=\dfrac{6+2}{2}\cdot8=32$ m (trapetsiya).",
   r"$d=|S_{1}-S_{2}|=|32-32|$.",
   r"$d=0$ -- ular bir xil yo'l bosgan, ya'ni yonma-yon."]),
 (30, 4, "Rasmdagi grafiklarga ko'ra $4$ sekundda ikki jism bosgan yo'llar "
         "ayirmasini toping (m)." + sh("v_2jism"),
  "$0$", "$8$", "$12$", "$16$", "C", MUA, "-",
  [_ber(r"$1$-jism: $v=t$ (qiyalik $1$)", r"$2$-jism: $v=6-0{,}5t$",
        r"$t=4$ s", r"$|S_{1}-S_{2}|$"),
   r"$4$-sekunddagi tezliklar: $v_{1}=4$ m/s, "
   r"$v_{2}=6-0{,}5\cdot4=4$ m/s.",
   r"$S_{1}=\dfrac{0+4}{2}\cdot4=8$ m (uchburchak).",
   r"$S_{2}=\dfrac{6+4}{2}\cdot4=20$ m (trapetsiya).",
   r"$|S_{1}-S_{2}|=|8-20|$.",
   r"$=12$ m. ($8$ sekundda esa bu ayirma nolga aylanadi -- "
   r"grafiklar yuzasi tenglashadi.)"]),

 # ══ 31-usul: yuzani berilgan yo'lga tenglashtirib vaqt topish ══
 (31, 4, "Jism tinch holatdan $2$ m/s$^{2}$ tezlanish bilan harakatlanmoqda. "
         "Uning $v(t)$ grafigi ostidagi yuza $25$ m ga teng bo'lishi uchun "
         "necha sekund kerak?",
  "$5$", "$25$", "$12{,}5$", "$10$", "A", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$a=2$ m/s$^{2}$", r"$S=25$ m", r"$t$"),
   r"$v(t)$ ostidagi yuza -- bosib o'tilgan yo'l.",
   r"Tinch holatdan: $S=\dfrac{a\,t^{2}}{2}$.",
   r"$25=\dfrac{2t^{2}}{2}=t^{2}$.",
   r"$t=\sqrt{25}$.",
   r"$t=5$ s."]),
 (31, 4, "Jism $4$ m/s o'zgarmas tezlik bilan harakatlanmoqda. $v(t)$ "
         "grafigi ostidagi yuza $36$ m bo'lishi uchun necha sekund "
         "kerak bo'ladi?",
  "$6$", "$9$", "$12$", "$18$", "B", MUA, "-",
  [_ber(r"$v=4$ m/s (o'zgarmas)", r"$S=36$ m", r"$t$"),
   r"Tekis harakatda $v(t)$ grafigi gorizontal, yuza -- "
   r"to'g'ri to'rtburchak.",
   r"$S=v\cdot t$.",
   r"$36=4t$.",
   r"$t=9$ s."]),

 # ══ 32-usul: parabolada urinma qiyaliklarini taqqoslash ══
 (32, 4, "Rasmda $x(t)$ parabolasi berilgan (jism tinch holatdan boshlagan). "
         "Qaysi paytda oniy tezlik eng katta?" + sh("x_par"),
  "$t=1$ s", "$t=3$ s", "$t=6$ s", "hamma joyda bir xil", "C", MUA, "-",
  [_ber(r"$x(t)$ parabola", r"$v_{0}=0$", r"eng katta $v$"),
   r"Oniy tezlik -- $x(t)$ grafigiga o'tkazilgan urinmaning qiyaligi.",
   r"Parabola yuqoriga ochilgan: vaqt o'tgan sari egrilik tikroq bo'ladi.",
   r"Demak urinma qiyaligi ham ortib boradi.",
   r"Eng katta tezlik -- eng oxirgi paytda: $t=6$ s."]),
 (32, 4, "Tinch holatdan boshlangan tekis tezlanuvchan harakatda $t=2$ s "
         "va $t=6$ s dagi oniy tezliklar nisbati qanday?",
  "$1:2$", "$1:3$", "$1:9$", "$2:3$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t_{1}=2$ s", r"$t_{2}=6$ s",
        r"$v_{1}:v_{2}$"),
   r"$v_{0}=0$ bo'lgani uchun $v=a\,t$ -- tezlik vaqtga "
   r"to'g'ri proporsional.",
   r"$\dfrac{v_{1}}{v_{2}}=\dfrac{a\,t_{1}}{a\,t_{2}}"
   r"=\dfrac{t_{1}}{t_{2}}$.",
   r"$=\dfrac{2}{6}=\dfrac{1}{3}$.",
   r"Nisbat $1:3$. ($C$ varianti -- bu \emph{yo'llar} nisbati "
   r"($t^{2}$ ga proporsional).)"]),

 # ══ 33-usul: parabolasidan tezlanishni topish (v0 = 0) ══
 (33, 4, "Rasmdagi $x(t)$ parabolasiga ko'ra jismning tezlanishini toping "
         "(m/s$^{2}$). Jism koordinata boshidan tinch holatda "
         "harakatlangan." + sh("x_par"),
  "$0{,}25$", "$0{,}5$", "$1$", "$2$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$x_{0}=0$", r"grafikdan $t=6$ s da $x=9$ m",
        r"$a$"),
   r"Tinch holatdan: $x=\dfrac{a\,t^{2}}{2}$.",
   r"Bundan $a=\dfrac{2x}{t^{2}}$.",
   r"$a=\dfrac{2\cdot9}{6^{2}}=\dfrac{18}{36}$.",
   r"$a=0{,}5$ m/s$^{2}$."]),
 (33, 5, "Tinch holatdan harakat boshlagan jismning koordinatasi $t_{1}=2$ s "
         "da $4$ m, $t_{2}=4$ s da $16$ m. Tezlanishni toping (m/s$^{2}$).",
  "$1$", "$2$", "$4$", "$8$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t_{1}=2$ s, $x_{1}=4$ m",
        r"$t_{2}=4$ s, $x_{2}=16$ m", r"$a$"),
   r"$a=\dfrac{2\,\Delta x}{t_{2}^{2}-t_{1}^{2}}$ formulasidan "
   r"foydalanamiz.",
   r"$\Delta x=16-4=12$ m.",
   r"$t_{2}^{2}-t_{1}^{2}=16-4=12$.",
   r"$a=\dfrac{2\cdot12}{12}$.",
   r"$a=2$ m/s$^{2}$."]),

 # ══ 34-usul: parabolasidan oniy tezlikni topish ══
 (34, 4, "Rasmdagi $x(t)$ parabolasiga ko'ra jismning $6$-sekunddagi oniy "
         "tezligini toping (m/s)." + sh("x_par"),
  "$1{,}5$", "$3$", "$6$", "$9$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t=6$ s da $x=9$ m", r"$v(6)$"),
   r"Avval tezlanishni tiklaymiz: $a=\dfrac{2x}{t^{2}}"
   r"=\dfrac{18}{36}=0{,}5$ m/s$^{2}$.",
   r"Tezlik formulasi: $v=a\,t$ ($v_{0}=0$).",
   r"$v=0{,}5\cdot6$.",
   r"$v=3$ m/s.",
   r"Tekshirish: $v_{\text{o'r}}=\dfrac{9}{6}=1{,}5$ m/s, "
   r"oxirgi tezlik uning $2$ baravari -- to'g'ri."]),
 (34, 4, "Tinch holatdan boshlagan jism $4$ sekundda $8$ m yo'l bosdi. "
         "Uning $4$-sekunddagi oniy tezligini toping (m/s).",
  "$2$", "$4$", "$8$", "$16$", "B", MUA, "-",
  [_ber(r"$v_{0}=0$", r"$t=4$ s", r"$S=8$ m", r"$v$"),
   r"Tezlanish: $a=\dfrac{2S}{t^{2}}=\dfrac{16}{16}=1$ m/s$^{2}$.",
   r"$v=a\,t=1\cdot4$.",
   r"$v=4$ m/s.",
   r"Boshqa yo'l: $v_{\text{o'r}}=\dfrac{8}{4}=2$ m/s, "
   r"$v_{0}=0$ bo'lgani uchun $v=2v_{\text{o'r}}=4$ m/s."]),

 # ══ 35-usul: ikki x(t) grafigining kesishishi ══
 (35, 4, "Ikki jismning harakat tenglamalari $x_{1}=2t$ va $x_{2}=12-t$ (m). "
         "Ularning $x(t)$ grafiklari qaysi paytda kesishadi (s)?",
  "$3$", "$4$", "$6$", "$12$", "B", MUA, "-",
  [_ber(r"$x_{1}=2t$", r"$x_{2}=12-t$", r"kesishish vaqti"),
   r"$x(t)$ grafiklarining kesishishi -- koordinatalar tenglashgan payt, "
   r"ya'ni \textbf{uchrashuv}.",
   r"$2t=12-t$.",
   r"$3t=12$.",
   r"$t=4$ s. Uchrashuv joyi: $x=2\cdot4=8$ m."]),
 (35, 4, "Ikki jismning $x(t)$ grafiklari kesishdi. Bu nimani bildiradi?",
  "tezliklari tenglashdi", "bir joyda bo'lishdi (uchrashishdi)",
  "tezlanishlari teng", "ikkalasi to'xtadi", "B", MUA, "-",
  [_ber(r"$x(t)$ grafiklari kesishdi", r"fizik ma'nosi"),
   r"$x(t)$ grafigi jismning \emph{koordinatasini} ko'rsatadi.",
   r"Kesishish nuqtasida ikkala jismning koordinatasi bir xil.",
   r"Bir vaqtda bir joyda bo'lish -- bu \textbf{uchrashuv}.",
   r"Diqqat: \emph{tezliklar} tenglashishi $v(t)$ grafiklarining "
   r"kesishishi bilan ko'rinadi -- ularni chalkashtirmang."]),

 # ══ 36-usul: x(t) dan S - |Dx| ayirmasini topish ══
 (36, 4, "Rasmdagi $x(t)$ grafikka ko'ra bosib o'tilgan yo'l bilan ko'chish "
         "moduli ayirmasini toping (m)." + sh("x_qaytish"),
  "$4$", "$8$", "$10$", "$2$", "B", MUA, "-",
  [_ber(r"$x$: $4 \to 0 \to 0 \to 6$", r"$S-|\Delta x|$"),
   r"Yo'l -- modullar yig'indisi: $S=|{-4}|+0+|{+6}|=10$ m.",
   r"Ko'chish -- boshlang'ich va oxirgi koordinata ayirmasi: "
   r"$\Delta x=6-4=2$ m.",
   r"$S-|\Delta x|=10-2$.",
   r"$=8$ m.",
   r"Bu ayirma jism \emph{orqaga qaytgan} yo'lning ikki baravariga teng "
   r"($2\cdot4=8$ m)."]),
 (36, 3, "Jism to'g'ri chiziq bo'ylab bir tomonga harakatlanib, ortga "
         "qaytmadi. Uning yo'li bilan ko'chish moduli ayirmasi qanday?",
  "$0$", "yo'lga teng", "ko'chishga teng", "aniqlab bo'lmaydi",
  "A", MUA, "-",
  [_ber(r"bir tomonlama to'g'ri harakat", r"$S-|\Delta x|$"),
   r"Jism yo'nalishini o'zgartirmasa, traektoriya -- to'g'ri kesma.",
   r"Bunda yo'l va ko'chish moduli \emph{teng}: $S=|\Delta x|$.",
   r"$S-|\Delta x|=0$.",
   r"Bu ayirma faqat jism orqaga qaytganda noldan katta bo'ladi."]),

 # ══ Har usulga ikkinchi misol (talab: bir tipdan 2 ta) ══

 (4, 2, "Rasmdagi $v(t)$ grafikka ko'ra jism necha sekundda to'xtaydi va "
        "to'xtash yo'li qancha bo'ladi?" + sh("v_torm2"),
  "$4$ s; $16$ m", "$4$ s; $32$ m", "$2$ s; $16$ m", "$4$ s; $8$ m",
  "A", MUA, "-",
  [_ber(r"grafikdan: $v_{0}=8$ m/s", r"chiziq $t$ o'qini kesadi",
        r"to'xtash vaqti va yo'l"),
   r"Chiziq $t$ o'qini kesgan payt -- to'xtash payti: $t=4$ s.",
   r"Yo'l -- chiziq ostidagi uchburchak yuzasi.",
   r"$S=\dfrac{1}{2}\cdot4\cdot8$.",
   r"$S=16$ m. ($B$ varianti -- yarimga bo'lish unutilgan.)"]),

 (10, 3, "Rasmdagi sekinlanuvchan harakat grafigiga ko'ra jism dastlabki "
         "$2$ sekundda qancha yo'l bosadi (m)?" + sh("v_torm2"),
  "$12$", "$16$", "$8$", "$14$", "A", MUA, "-",
  [_ber(r"$v_{0}=8$ m/s", r"grafikdan $4$ s da to'xtaydi", r"$S(2)$"),
   r"Avval tezlanish: $a=\dfrac{0-8}{4}=-2$ m/s$^{2}$.",
   r"$S=v_{0}t+\dfrac{at^{2}}{2}=8\cdot2-\dfrac{2\cdot4}{2}$.",
   r"$S=16-4=12$ m.",
   r"Tekshirish: $2$ s da $v=8-2\cdot2=4$ m/s, "
   r"$S=\dfrac{8+4}{2}\cdot2=12$ m -- mos."]),

 (12, 3, "Rasmda jismning ikki bosqichli $v(t)$ grafigi berilgan. Umumiy "
         "bosib o'tilgan yo'lni toping (m)." + sh("v_pog2"),
  "$28$", "$24$", "$32$", "$22$", "A", MUA, "-",
  [_ber(r"1-bosqich: $2$ s da $8$ m/s", r"2-bosqich: $4$ s da $3$ m/s",
        r"$S$"),
   r"Har bosqichda tezlik o'zgarmas -- yuza to'g'ri to'rtburchak.",
   r"$S_{1}=8\cdot2=16$ m, \quad $S_{2}=3\cdot4=12$ m.",
   r"$S=S_{1}+S_{2}=16+12$.",
   r"$S=28$ m."]),

 (14, 4, "Rasmdagi $v(t)$ grafikka ko'ra jismning $6$ sekunddagi yo'li va "
         "ko'chishini toping." + sh("v_ishora2"),
  "$12$ m; $-4$ m", "$12$ m; $12$ m", "$4$ m; $-8$ m", "$8$ m; $4$ m",
  "A", MUA, "-",
  [_ber(r"$0$--$2$ s: $v>0$", r"$2$--$6$ s: $v<0$", r"$S$ va $\Delta x$"),
   r"Grafik $t=2$ s da $t$ o'qini kesadi -- jism shu paytda qaytadi.",
   r"Oldinga: $S_{1}=\dfrac{1}{2}\cdot2\cdot4=4$ m.",
   r"Orqaga: $S_{2}=\dfrac{1}{2}\cdot4\cdot4=8$ m.",
   r"Yo'l -- modullar yig'indisi: $S=4+8=12$ m.",
   r"Ko'chish -- ishorali yig'indi: $\Delta x=4-8=-4$ m."]),

 (15, 3, "Rasmda jismning $x(t)$ grafigi berilgan. $6$ sekundda bosgan "
         "yo'lini toping (m)." + sh("x_zigzag"),
  "$11$", "$1$", "$9$", "$7$", "A", MUA, "-",
  [_ber(r"grafikdan: $2\to6\to1\to3$ m", r"$S$"),
   r"$x(t)$ da yo'l -- har bo'lakdagi o'zgarish \emph{modullari} yig'indisi.",
   r"$|6-2|=4$, \quad $|1-6|=5$, \quad $|3-1|=2$.",
   r"$S=4+5+2=11$ m.",
   r"Ko'chish esa $\Delta x=3-2=1$ m ($B$ varianti) -- chalkashtirmang."]),

 (18, 3, "Rasmdagi uch bo'lakli $v(t)$ grafikda qaysi bo'lakda tezlanish "
         "eng katta?" + sh("v_uch4"),
  "1-bo'lakda", "2-bo'lakda", "3-bo'lakda", "hammasida teng",
  "B", MUA, "-",
  [_ber(r"$0$--$3$ s: $0\to3$ m/s", r"$3$--$6$ s: $3\to9$ m/s",
        r"$6$--$9$ s: $9\to9$ m/s", r"eng katta $a$"),
   r"$v(t)$ da tezlanish -- chiziqning qiyaligi.",
   r"$a_{1}=\dfrac{3-0}{3}=1$ m/s$^{2}$.",
   r"$a_{2}=\dfrac{9-3}{3}=2$ m/s$^{2}$.",
   r"$a_{3}=\dfrac{9-9}{3}=0$ -- gorizontal, tezlik o'zgarmaydi.",
   r"Eng tik bo'lak -- 2-bo'lak."]),

 (24, 4, "Rasmda $a(t)$ grafigi berilgan. Jismning boshlang'ich tezligi "
         "$4$ m/s bo'lsa, $6$-sekunddagi tezligini toping (m/s)."
         + sh("a_ikki2"),
  "$7$", "$10$", "$4$", "$3$", "A", MUA, "-",
  [_ber(r"$v_{0}=4$ m/s", r"$0$--$3$ s: $a=2$", r"$3$--$6$ s: $a=-1$",
        r"$v(6)$"),
   r"$a(t)$ ostidagi yuza tezlik o'zgarishini beradi: $\Delta v=a\cdot t$.",
   r"$\Delta v_{1}=2\cdot3=6$ m/s (o'q ustida -- musbat).",
   r"$\Delta v_{2}=-1\cdot3=-3$ m/s (o'q ostida -- manfiy).",
   r"$v=v_{0}+\Delta v_{1}+\Delta v_{2}=4+6-3$.",
   r"$v=7$ m/s."]),

 (27, 3, "Jismning tezlik tenglamasi $v=6-2t$ (m/s). Boshlang'ich "
         "koordinatasi $x_{0}=3$ m bo'lsa, harakat tenglamasini yozing.",
  "$x=3+6t-t^{2}$", "$x=3+6t-2t^{2}$", "$x=3-6t+t^{2}$", "$x=6t-t^{2}$",
  "A", MUA, "-",
  [_ber(r"$v=6-2t$", r"$x_{0}=3$ m", r"$x(t)$"),
   r"$v=v_{0}+at$ bilan solishtiramiz: $v_{0}=6$ m/s, $a=-2$ m/s$^{2}$.",
   r"$x=x_{0}+v_{0}t+\dfrac{at^{2}}{2}$.",
   r"$x=3+6t+\dfrac{-2\,t^{2}}{2}$.",
   r"$x=3+6t-t^{2}$. \emph{Diqqat:} $a$ ni $2$ ga bo'lish unutilsa "
   r"$B$ varianti chiqadi."]),

 # Eng oson bosqich (1/5) -- grafikni faqat "o'qish" talab qilinadi.
 (6, 1, "Rasmdagi $x(t)$ grafikka ko'ra jism $2$ dan $4$ s gacha bo'lgan "
        "oraliqda qanday harakatlanadi?" + sh("x_siniq"),
  "tinch turadi", "tezlanadi", "orqaga qaytadi", "tekis oldinga boradi",
  "A", MUA, "-",
  [_ber(r"$2$--$4$ s da grafik gorizontal", r"harakat turi"),
   r"$x(t)$ ning qiyaligi tezlikni beradi.",
   r"Gorizontal chiziqda $\Delta x=0$, demak $v=\dfrac{0}{2}=0$.",
   r"Tezlik nol -- jism \textbf{tinch turadi}.",
   r"Koordinata kamaysagina jism orqaga qaytgan bo'lardi."]),
]


def _kalit(usul_order: int, savol: str) -> str:
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "fz267-q6-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")


# ── Mustaqil tekshiruv ───────────────────────────────────────────
#  Kutilgan javob misol matnidan KO'CHIRILMAYDI -- grafik
#  konfiguratsiyasidan va fizika formulasidan qayta hisoblanadi.
#  Shu sababli variantga noto'g'ri harf biriktirilgan yoki arifmetikasi
#  xato misol aynan shu yerda tutiladi.

def _son(v: float) -> str:
    return ("%g" % round(v, 6)).replace(".", ",")


def _uchburchak(t: float, v: float) -> float:
    """v(t) grafigi ostidagi uchburchak yuzasi -- bosib o'tilgan yo'l."""
    return t * v / 2


def _pogona(*juftlar) -> float:
    """Pog'onali grafik ostidagi yuza: (davomiylik, qiymat) juftlari."""
    return sum(dt * v for dt, v in juftlar)


def _qiyalik(t1: float, y1: float, t2: float, y2: float) -> float:
    return (y2 - y1) / (t2 - t1)


def _nisbat(a: float, b: float) -> str:
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda (2:6 -> 1:3)."""
    kasr = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (kasr.numerator, kasr.denominator)


def _koef(c: float) -> str:
    """Tenglamadagi koeffitsiyent: 1 bo'lsa yozilmaydi (t^2, 1t^2 emas)."""
    return '' if abs(c) == 1 else _son(abs(c))


def _mustaqil_hisob() -> dict:
    """Har misolning javobi grafik ma'lumotidan QAYTA hisoblanadi."""
    return {
        # ── v(t) yuzasidan yo'l ──
        (2, "Rasmda jismning $v(t)$ grafigi berilgan. Jismning $8$"):
            (_son(_uchburchak(8, 8)),),
        (2, "Rasmdagi $v(t)$ grafikka ko'ra jism dastlabki $4$"):
            (_son(_uchburchak(4, 6 / 6 * 4)),),
        # ── tormozlanish ──
        (4, "Rasmda tormozlanayotgan"):
            (_son(6) + "s;" + _son(_uchburchak(6, 6)) + "m",),
        (4, "Rasmdagi $v(t)$ grafikka ko'ra jism necha sekundda"):
            (_son(4) + "s;" + _son(_uchburchak(4, 8)) + "m",),
        # ── x(t) qiyaligi ──
        (6, "Rasmda jismning $x(t)$ grafigi berilgan. Jismning $0$"):
            (_son(_qiyalik(0, 1, 2, 3)),),
        (6, "Rasmdagi $x(t)$ grafikka ko'ra jismning $4$"):
            (_son(_qiyalik(4, 3, 6, 6)),),
        (6, "Rasmdagi $x(t)$ grafikka ko'ra jism $2$ dan $4$"):
            ("tinchturadi",),          # qiyalik nol -> v = 0
        # ── o'rtacha tezlik ──
        (9, "Rasmdagi $v(t)$ grafikka ko'ra jismning $8$"):
            (_son(_uchburchak(8, 8) / 8),),
        (9, "Rasmdagi pog'onali"):
            (_son(_pogona((3, 4), (2, 6), (3, 2)) / 8),),
        # ── sekinlanuvchan yo'l ──
        (10, "Rasmda sekinlanuvchan"): (_son(_uchburchak(6, 6)),),
        (10, "Rasmdagi sekinlanuvchan"):
            (_son(8 * 2 + (-8 / 4) * 2 ** 2 / 2),),
        # ── parabola o'qish ──
        (11, "Rasmda jismning $x(t)$ grafigi berilgan. Jism qanday"):
            ("tekistezlanuvchan",),
        (11, "Rasmdagi $x(t)$ parabolaga"): (_son(0),),
        # ── ikki bosqichli yo'l ──
        (12, "Rasmda jismning ikki bosqichli $v(t)$ grafigi berilgan. Jismning"):
            (_son(_pogona((4, 3), (4, 6))),),
        (12, "Rasmda jismning ikki bosqichli $v(t)$ grafigi berilgan. Umumiy"):
            (_son(_pogona((2, 8), (4, 3))),),
        # ── yo'nalish o'zgarishi: yo'l = |yuza|lar, ko'chish = ishorali ──
        (14, "Rasmda jismning $v(t)$ grafigi berilgan. Jismning $8$"):
            (_son(_uchburchak(4, 6) + _uchburchak(4, 4)) + ";"
             + _son(_uchburchak(4, 6) - _uchburchak(4, 4)),),
        (14, "Rasmdagi $v(t)$ grafikka ko'ra jismning $6$"):
            (_son(_uchburchak(2, 4) + _uchburchak(4, 4)) + "m;"
             + _son(_uchburchak(2, 4) - _uchburchak(4, 4)) + "m",),
        # ── x(t) dan yo'l: S = sum|dx| ──
        (15, "Rasmda jismning $x(t)$ grafigi berilgan. Jismning $6$"):
            (_son(abs(0 - 4) + abs(0 - 0) + abs(6 - 0)),),
        (15, "Rasmda jismning $x(t)$ grafigi berilgan. $6$"):
            (_son(abs(6 - 2) + abs(1 - 6) + abs(3 - 1)),),
        # ── tinch turgan / harakatdagi oraliqlar ──
        (16, "Rasmdagi $x(t)$ grafikka ko'ra jism necha sekund"):
            (_son(6 - 2),),
        (16, "Rasmdagi $x(t)$ grafikka ko'ra jism qaysi oraliqda"):
            ("2--4s",),
        # ── grafiklar mosligi ──
        (17, "Jismning $v(t)$ grafigi rasmda"): ("parabola",),
        (17, "Jismning $v(t)$ grafigi gorizontal"): ("nolchiziq",),
        # ── tezlanishlarni taqqoslash ──
        (18, "Rasmda jismning uch bo'lakli"): ("0--2s",),
        (18, "Rasmdagi uch bo'lakli $v(t)$ grafikda"): ("2-bo'lakda",),
        # ── S-t grafigi xossalari ──
        (19, "Quyidagi mulohazalardan"): ("kamayishimumkin",),
        (19, "Jism $10$ sekundda"): ("o'suvchi",),
        # ── a(t) ostidagi yuza = dv ──
        (20, "Rasmda jismning $a(t)$ grafigi berilgan. Tinch"):
            (_son(_pogona((3, 2), (3, 0))),),
        (20, "Rasmdagi $a(t)$ grafikka ko'ra jismning $8$"):
            (_son(_pogona((3, 2), (2, 0), (3, -2))),),
        # ── tezlanishning tashkil etuvchilari ──
        (21, "Jism to'g'ri chiziq bo'ylab harakatlanmoqda"): (_son(3 / 0.5),),
        (21, "Tezlanishning gorizontal"): (_son(8 / 0.5),),
        # ── tezlik ishorasi ──
        (22, "Rasmda jismning $v(t)$ grafigi berilgan. Qaysi"): ("0--4s",),
        (22, "Jismning tezligi musbat"): ("sekinlanuvchan",),
        # ── v(t) -> a(t) ──
        (23, "Rasmdagi $v(t)$ grafikka mos"):
            (_son(_qiyalik(0, 0, 8, 8)),),
        (23, "Rasmdagi uch bo'lakli"): (_son(3),),
        # ── a(t) algebraik yuzasidan tezlik ──
        (24, "Rasmda $a(t)$ grafigi berilgan. Jismning boshlang'ich tezligi $5$"):
            (_son(5 + _pogona((2, 3), (2, 0), (2, -2))),),
        (24, "Rasmda $a(t)$ grafigi berilgan. Jismning boshlang'ich tezligi $4$"):
            (_son(4 + _pogona((3, 2), (3, -1))),),
        # ── a(t) -> yo'l ──
        (25, "Rasmdagi $a(t)$ grafikka ko'ra tinch holatdan boshlagan jism d"):
            (_son(2 * 3 ** 2 / 2),),
        (25, "Rasmdagi $a(t)$ grafikka ko'ra tinch holatdan boshlagan jism $"):
            (_son(2 * 3 ** 2 / 2 + (2 * 3) * 3),),
        # ── v(t) -> x(t) tenglamasi ──
        (27, "Jismning tezlik tenglamasi $v=4+2t$"):
            ("x=5+4t+" + _koef(2 / 2) + "t^2",),
        (27, "Jismning tezlik tenglamasi $v=6-2t$"):
            ("x=3+6t-" + _koef(-2 / 2) + "t^2",),
        # ── harakat turini aniqlash ──
        (28, "Jismning $v(t)$ grafigi gorizontal"): ("tekis",),
        (28, "Rasmda jismning $v(t)$ grafigi berilgan. Grafik"):
            ("tekistezlanuvchan",),
        # ── quvib yetish: yuzalar tenglashishi ──
        (29, "Rasmda ikki jismning"): (_son(2 * 6 / 3),),
        (29, "Oldingi masaladagi"): (_son(3 * (2 * 6 / 3)),),
        # ── ikki jism yo'llari ──
        (30, "Rasmda ikki jismning"):
            (_son(_uchburchak(8, 8) - (6 + 2) / 2 * 8),),
        (30, "Rasmdagi grafiklarga"):
            (_son((6 + 4) / 2 * 4 - _uchburchak(4, 4)),),
        # ── yuzadan vaqt ──
        (31, "Jism tinch holatdan $2$"): (_son((2 * 25 / 2) ** 0.5),),
        (31, "Jism $4$ m/s"): (_son(36 / 4),),
        # ── parabola: oniy tezlik ──
        (32, "Rasmda $x(t)$ parabolasi"): ("t=" + _son(6) + "s",),
        (32, "Tinch holatdan boshlangan"): (_nisbat(0.5 * 2, 0.5 * 6),),
        # ── parabola: tezlanish ──
        (33, "Rasmdagi $x(t)$ parabolasiga ko'ra jismning tezlanishini"):
            (_son(2 * 0.25 * 6 ** 2 / 6 ** 2),),
        (33, "Tinch holatdan harakat boshlagan jismning koordinatasi"):
            (_son(2 * 4 / 2 ** 2),),
        # ── oniy tezlik / tezlanish ──
        (34, "Rasmdagi $x(t)$ parabolasiga ko'ra jismning $6$"):
            (_son(0.5 * 6),),
        (34, "Tinch holatdan boshlagan jism $4$"):
            # v0 = 0 -> v = 2*v_o'rtacha = 2S/t
            (_son(2 * 8 / 4),),
        # ── uchrashuv ──
        (35, "Ikki jismning harakat tenglamalari"): (_son(12 / 3),),
        (35, "Ikki jismning $x(t)$ grafiklari"): ("birjoyda",),
        # ── yo'l va ko'chish farqi ──
        (36, "Rasmdagi $x(t)$ grafikka ko'ra bosib"):
            (_son((4 + 6) - abs(6 - 4)),),
        (36, "Jism to'g'ri chiziq bo'ylab bir tomonga"): (_son(0),),
    }


def _algebraik_tekshiruv() -> None:
    """Sifat javoblari -- formulaning o'zidan kelib chiqishi tekshiriladi."""
    # 6-usul: x(t) gorizontal bo'lakda tezlik nol (jism tinch turadi)
    assert _qiyalik(2, 3, 4, 3) == 0
    # 11, 17-usullar: v(t) chiziqli o'ssa x(t) -- parabola (t^2 hadi bor)
    a = 1.0
    x = [a * t ** 2 / 2 for t in (0, 1, 2, 3)]
    ikkinchi = [x[i + 2] - 2 * x[i + 1] + x[i] for i in range(2)]
    assert all(abs(d - a) < 1e-9 for d in ikkinchi), "x(t) parabola emas"
    # 17, 28-usullar: v = const bo'lsa a = 0, x -- qiya to'g'ri chiziq
    assert _qiyalik(0, 5, 4, 5) == 0
    # 19-usul: yo'l kamaymaydi -- S(t) faqat o'sadi yoki turadi
    S = [0.0]
    for dt, v in ((2, 3), (2, 0), (2, 4)):
        S.append(S[-1] + dt * v)
    assert all(S[i + 1] >= S[i] for i in range(len(S) - 1))
    # 22-usul: v > 0, a < 0 -> tezlik kamayadi (sekinlanuvchan)
    assert 10 + (-2) * 1 < 10
    # 29-usul: quvib yetish -- yuzalar tengligi, v0*t = a*t^2/2
    t = 2 * 6 / 3
    assert abs(6 * t - 3 * t ** 2 / 2) < 1e-9
    # 32-usul: tinch holatdan v ~ t, demak nisbat vaqtlar nisbatiga teng
    assert abs((0.5 * 2) / (0.5 * 6) - 2 / 6) < 1e-9
    # 35-usul: x(t) lar kesishgan payt -- koordinatalar tengligi
    tk = 12 / 3
    assert abs(2 * tk - (12 - tk)) < 1e-9
    # 36-usul: bir tomonlama harakatda S = |dx|, ayirma nol
    assert (0 + 6) - abs(6 - 0) == 0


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


def yoz(baza: Path | str = BAZA, yechim_yoli: Path | str = YECHIM) -> dict:
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            "WHERE s.source_id=?", (QISM_SOURCE_ID,))}
        if not usullar:
            raise SystemExit("XATO: 6-qism mavzu usullari topilmadi.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 267, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar.get(uo)
            if u is None:
                raise SystemExit(f"XATO: {uo}-usul topilmadi (taksonomiya "
                                 f"o'zgargan bo'lishi mumkin)")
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
                 json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "6-qism mavzu, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # Ro'yxatdan chiqarilgan (yoki matni o'zgargani uchun yangi kalit
        # olgan) misollarning eskisi bazada qolib ketmasin. Faqat SHU
        # skript yozgan qatorlar tozalanadi -- import qilinganlarga tegilmaydi.
        joriy = set(_KALITLAR)
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE 'fz267-q6-%'")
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


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika 6-qism mavzu misollari")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    n = yoz(a.db)
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"o'chirildi: {n['ochirildi']}, ro'yxatda: {n['jami']}")


if __name__ == "__main__":
    main()
