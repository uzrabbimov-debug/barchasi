# -*- coding: utf-8 -*-
"""IDC "1-kitob" 8-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ratsional sonlar va ular ustida amallar", 80--87-bet,
105 masala. Javob kaliti kitobning 87-betidan AYNAN ko'chirilgan.

MAVZUDA CHIZMA BOR (oldingi mavzularda yo'q edi):
  * 46--50 -- son o'qi, unda A nuqta belgilangan;
  * 56--60 -- son o'qi, unda a, b, 0, c teng oraliqda;
  * 61--65 -- kunlik havo haroratining grafigi.
Chizmalar TikZ bilan qayta chizilgan; qiymatlari 400 dpi da
o'lchangan (A: 46--(-2), 47--3, 48--0, 49--(-1,5), 50--4; grafik
nuqtalari: (0;-6), (2;-6), (4;-4), (6;-2), (8;2), (10;4), (12;4),
(14;6), (16;8), (18;4), (20;2), (22;-2), (24;-4)).

KITOBNING KAMCHILIGI: 96-masalada uchinchi o'zgarish "-7,9$" deb
bosilgan, javob kaliti (2277$) esa "+7,9$" ni talab qiladi
(2300-13,7-17,2+7,9=2277). Shart AYNAN bosilganidek ko'chirildi.

    python tools/materials/andoza/idc_alg_bob8_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_8-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 8, 80, 87, 105
NOM = "Ratsional sonlar va ular ustida amallar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (86-bet).
IQTIDORLI = 103


def _m(s: str) -> str:
    """Matematika rejimi; o'nli kasr verguli `{,}` ga aylanadi."""
    return "$" + s.replace(",", "{,}") + "$"


def _oq(a: float) -> str:
    """46-50 dagi son o'qi: -5..5, A nuqta `a` da."""
    return (r"\begin{tikzpicture}[scale=0.40,baseline=-3pt]"
            r"\draw[->,semithick] (-5.5,0)--(5.7,0);"
            r"\foreach \x in {-5,...,5}{"
            r"\draw[semithick] (\x,0.10)--(\x,-0.10);"
            r"\node[below,font=\tiny,inner sep=1.4pt] at (\x,-0.10) {\x};}"
            r"\fill (%s,0) circle (2.4pt);"
            r"\node[above,font=\tiny,inner sep=1.6pt] at (%s,0.10) {A};"
            r"\end{tikzpicture}" % (a, a))


def _abc() -> str:
    """56-60 dagi son o'qi: a, b, 0, c teng oraliqda."""
    return (r"\begin{tikzpicture}[scale=0.62,baseline=-3pt]"
            r"\draw[->,semithick] (-2.7,0)--(3.3,0);"
            r"\foreach \p/\l in {-2/a,-1/b,0/0,1/c}{"
            r"\fill (\p,0) circle (1.7pt);"
            r"\node[below,font=\tiny,inner sep=1.6pt] at (\p,-0.06) {$\l$};}"
            r"\end{tikzpicture}")


# 61-65 grafigi: (soat; harorat)
GRAFIK_NUQTA = [(0, -6), (2, -6), (4, -4), (6, -2), (8, 2), (10, 4),
                (12, 4), (14, 6), (16, 8), (18, 4), (20, 2), (22, -2),
                (24, -4)]


def _grafik() -> str:
    yol = "--".join("(%d,%d)" % p for p in GRAFIK_NUQTA)
    nuq = "".join(r"\fill (%d,%d) circle (2.2pt);" % p
                  for p in GRAFIK_NUQTA)
    return (r"\begin{tikzpicture}[x=0.205cm,y=0.13cm,baseline=0pt]"
            r"\draw[->,semithick] (-1.5,0)--(27,0)"
            r" node[right,font=\tiny] {vaqt (soat)};"
            r"\draw[->,semithick] (0,-8)--(0,10.5)"
            r" node[above,font=\tiny] {harorat ($^\circ$C)};"
            r"\foreach \x in {2,4,6,8,10,12,14,16,18,20,22,24}{"
            r"\node[below,font=\tiny,inner sep=1.6pt] at (\x,0) {\x};}"
            r"\foreach \y in {-6,-4,-2,2,4,6,8}{"
            r"\node[left,font=\tiny,inner sep=1.6pt] at (0,\y) {\y};}"
            r"\draw[semithick] " + yol + ";" + nuq +
            r"\end{tikzpicture}")


# --- 1-45. Hisoblang. --------------------------------------------
HISOB = [
    "-18-5+1+2",
    "5-13-4-2",
    "4-8+1-7",
    "-23+10-207+103",
    "-(-5)+(-7)-(-9)",
    "-(-8)+(-2)+(-9)",
    "7-(-3)+(-4)+(-2)",
    r"(-6)\cdot(-4)\cdot(-3)",
    r"(-2)\cdot(-7)\cdot 3\cdot(-1)",
    r"(-18):(-6)\cdot(-2)",
    r"(-24):4\cdot(-3)",
    r"-135\cdot 2:(-5)",
    r"(-400)\cdot(-2):(-20)",
    r"(-250):(-5)\cdot 10",
    r"(-4)\cdot(-12\cdot 3+(-19):19)",
    r"((-35):7+(-9)\cdot 2):23",
    r"(-63:(-7)+(-400):100):(-5)",
    r"-\left(-\dfrac{18}{3}\cdot\dfrac{25}{5}-"
    r"\dfrac{-8}{4}\cdot\dfrac{6}{3}\right)",
    r"-\left(\dfrac{40}{-20}\cdot\dfrac{15}{-5}+"
    r"\dfrac{46}{-23}\cdot\dfrac{19}{19}\right)",
    r"\dfrac{130}{-13}\cdot\dfrac{600}{-60}-"
    r"\dfrac{450}{-50}\cdot\dfrac{128}{64}",
    r"\left(\tfrac{2}{7}-\left(-\tfrac{3}{6}\right)-"
    r"\left(-\tfrac{1}{2}\right)\right)\cdot(-7)",
    r"\left(\tfrac{13}{8}-\left(-\tfrac{1}{2}\right)+"
    r"\left(-\tfrac{1}{4}\right)\right)\cdot\tfrac{4}{15}",
    r"\left(\tfrac{7}{4}-\left(-1\tfrac{2}{3}\right)-"
    r"\left(3\tfrac{1}{2}\right)\right)\cdot(-12)",
    r"\left(1\tfrac{1}{2}\cdot\left(-\tfrac{2}{3}\right)-"
    r"\tfrac{1}{2}\right):\tfrac{3}{2}",
    r"\left(-\tfrac{6}{11}\right):\left(-\tfrac{3}{4}\right)+"
    r"\left(-\tfrac{2}{11}\right)",
    r"\tfrac{7}{4}:\left(-\tfrac{3}{4}\right)-"
    r"\left(-\tfrac{7}{3}\right)",
    r"6-(-9)\cdot\left(-3\tfrac{1}{2}\right)",
    r"\left(-\tfrac{1}{2}\right)\cdot\left(-\tfrac{3}{2}\right)"
    r"\cdot\left(-\tfrac{5}{6}\right)+1",
    r"\left(-\tfrac{7}{8}\right):\left(-\tfrac{1}{4}\right)-"
    r"\left(-\tfrac{3}{2}\right)",
    r"\left(-\tfrac{5}{4}\right):\left(-\tfrac{11}{8}\right)",
    r"28\tfrac{4}{5}:\left(-13\tfrac{5}{7}\right)",
    r"-\left(\tfrac{5}{4}-\tfrac{11}{36}\right)\cdot\tfrac{3}{17}",
    r"\left(-\tfrac{8}{9}\right)+\left(-\tfrac{2}{3}\right):"
    r"\left(-\tfrac{1}{6}\right)",
    r"-\left(-\tfrac{1}{2}\right):\left(-\tfrac{1}{2}\right)\cdot"
    r"\left(-\tfrac{1}{2}\right)-\tfrac{1}{2}",
    r"\left(-\tfrac{1}{3}\right)+\tfrac{1}{3}\cdot"
    r"\left(-\tfrac{1}{3}\right):\left(-\tfrac{1}{3}\right)",
    r"(-0,3+1,4)\cdot(2,3-4,3)",
    r"(1,2\cdot(-4,5)-4,8:(-6))\cdot(-0,5)",
    r"0,72:(-1,6)+0,12\cdot(-0,3+0,6:(-3))",
    r"(0,6:(-5)+0,6\cdot(-1,2)):(-0,08+0,24)",
    r"1,25\cdot(-0,4)+0,4:(-0,8)",
    r"-1,2:(-0,8)+2,7\cdot\tfrac{1}{9}",
    r"-2\tfrac{1}{3}+1\tfrac{5}{6}:\left(1,8-0,8\cdot"
    r"\left(-\tfrac{1}{2}\right)\right)",
    r"-5,3\cdot 2\tfrac{1}{3}+2,3\cdot 2\tfrac{1}{3}",
    r"-1,2\cdot 3\tfrac{1}{2}-2,8\cdot 3\tfrac{1}{2}",
    r"2,2\cdot\left(-1\tfrac{1}{6}\right)-2,2\cdot 3\tfrac{1}{3}"
    r"+0,8\cdot(-4,5)",
]

# --- 46-50. Son o'qi bo'yicha matnli masalalar. ------------------
OQ = [
    (r"$A$ nuqtadan 3 birlik o'ngda $B$ nuqta olindi. $B$ nuqtadan "
     r"2 birlik chapda $C$ nuqta olindi. $C$ nuqta qaysi songa "
     r"to'g'ri keladi?", -2),
    (r"$A$ nuqtadan 7 birlik chapda $B$ nuqta olindi. $B$ nuqtadan "
     r"2 birlik o'ngda $C$ nuqta olindi. $C$ nuqta qaysi songa "
     r"to'g'ri keladi?", 3),
    (r"$A$ nuqtadan 5 birlik o'ngda $B$ nuqta olindi. $B$ nuqtadan "
     r"8 birlik chapda $C$ nuqta olindi. $C$ nuqta qaysi songa "
     r"to'g'ri keladi?", 0),
    (r"$A$ nuqtadan 6 birlik o'ngda $B$ nuqta olindi. $B$ nuqta "
     r"qaysi butun sonlar orasida joylashgan?", -1.5),
    (r"$A$ nuqtadan 6,5 birlik chapda $B$ nuqta olindi. $B$ nuqta "
     r"qaysi sonlar orasida joylashgan?", 4),
]

# --- 51-55. Son o'qi va butun sonlar. ---------------------------
OQ_MATN = [
    r"$-3,7$ soniga qanday eng kichik butun son qo'shilsa, natija "
    r"musbat bo'ladi?",
    r"Son o'qida $A(4,8)$ va $B(-7,2)$ nuqtalar berilgan. $AB$ "
    r"kesma o'rtasining koordinatasini toping.",
    r"$-6\tfrac{3}{4}$ soni qaysi butun sonlar orasida joylashgan?",
    r"Son o'qida $A(4,6)$ va $B(9,4)$ nuqtlarning o'rtasida $C$ "
    r"nuqta olingan. $AC$ kesma o'rtasining koordinatasini toping.",
    r"Son o'qida $A(3,2)$ nuqtadan 5 birlik uzoqlikda qaysi nuqtalar "
    r"joylashgan?",
]

# --- 56-60. Chizmaga ko'ra ifodaning ishorasini toping. ---------
ISHORA = [r"a\cdot b", "a+b", r"b\cdot c", r"a\cdot c+b", "a-b"]

# --- 61-65. Grafik bo'yicha savollar. ---------------------------
GRAFIK_SAVOL = [
    "Sutkalik eng past harorat qanday bo'lgan?",
    "Soat 14:00 da qanday harorat bo'lgan?",
    r"Kunning qaysi vaqtlarida havo harorati $2^\circ C$ bo'lgan?",
    "Sutkadagi eng baland va eng past harorat necha gradusga farq "
    "qiladi?",
    "4:00 dan 14:00 gacha harorat qanday o'zgargan?",
]

# --- 66-75. Hisoblang (modul). ----------------------------------
MODUL = [
    r"|-12|-|3|",
    r"|123-128|-|-11|",
    r"|54+12|-|13-15|",
    r"|-12|\cdot|24|-28",
    r"|24|:|-2|+2-|-12|",
    r"|23-47|-|23|-|47|",
    r"|0,2-0,8|+|0,2+0,8|",
    r"|||1-2|-3|-4|",
    r"||12-23|+|23+12||",
    r"|12-|13-|14-15|||",
]

# --- 76-80. Tengsizlik va butun yechimlar. ----------------------
TENGSIZ = [
    r"$-1,8<x<3,2$ tengsizlikni nechta butun son qanoatlantiradi?",
    r"$-12,7\leqslant x\leqslant 4$ tengsizlikni nechta butun son "
    r"qanotalantiradi?",
    r"$-3,5<x<4,5$ tengsizlikning butun yechimlari yig'indisini "
    r"toping.",
    r"$-6,7<x<1,3$ tengsizlikning butun yechimlari yig'indisini "
    r"toping.",
    r"$-8,5<x<6,8$ tengsizlikning butun yechimlari yig'indisini "
    r"toping.",
]

# --- 81-85. Qarama-qarshi va teskari son. -----------------------
QARAMA = [
    r"$2,3+2,7$ yig'indiga qarama-qarshi sonni toping.",
    r"$-2,8+5,3$ yig'indiga teskari sonni toping.",
    r"$4,3-9,3$ ayirmaga qarama-qarshi songa teskari sonni toping.",
    r"$(-1,2)\cdot 25+24$ ifodaningning qiymatiga teskari sonning "
    r"qarama-qarshisini toping.",
    r"$-2,4\cdot 5+2$ ifodaning qiymatiga teskari va qarama-qarshi "
    r"sonlar yig'indisini toping.",
]

# --- 86-90. Butun va kasr qism. ---------------------------------
BUTUN_KASR = [
    r"[2,4]+\{0,2\}",
    r"[-1,2]+\{3,4\}",
    r"[-3,4]\cdot\{1,25\}+\{-0,8\}",
    r"[-1,2]:\{-0,6\}+[-2,3]",
    r"[1,2]\cdot\{1,2\}+[-0,1]\cdot\{-0,1\}",
]

# --- 91-97. Matnli masalalar. -----------------------------------
MATNLI = [
    r"Akmalning ikki do'stidan mos ravishda 40ming va 35 ming so'm "
    r"qarzi bor. Agar u birinchi do'stiga 10 ming, ikkinchi do'stiga "
    r"25 ming bersa, jami qancha qarzi qoladi?",
    r"12 va $-8$ sonlari yig'indisidan 18 va $-13$ sonlari "
    r"yig'indisini ayiring.",
    r"$-3,6$ sonini shunday ikkita qo'shiluvchilar yig'indisi "
    r"shaklida yozingki, bunda qo'shiluvchilardan biri bu songa "
    r"qarama-qarshi son bo'lsin.",
    r"Hafta davomida kunlik o'rtacha harorat o'zgarishi quyidagicha "
    r"bo'ldi: $+2,4$; $-1,2$; $-1,8$; $-2$; $+1,3$; $+3,6$; "
    r"$-2,8$. Agar hafta oxirida harorat $3^\circ$ bo'lsa, hafta "
    r"boshida harorat necha gradus bo'lgan?",
    r"Suv osti kemasi dengiz sathidan 100 metr chuqurlikda edi. "
    r"Keyingi 4 soat davomida kema chuqurlligining o'zgarishi "
    r"$-100$; $-150$; $+200$; $+100$ bo'ldi. Endi kema suv sathidan "
    r"qanday chuqurlikda turibdi?",
    r"Birjada 1 unsiya oltin narxi 2300\$ ga teng edi. Keyingi "
    r"3 kun davomida oltin narxining o'zgarishi $-13,7$\$; "
    r"$-17,2$\$ va $-7,9$\$ kabi bo'lgan bo'lsa, 1 unsiya oltinning "
    r"narxi necha \$ ni tashkil etmoqda?",
    r"Son o'qida 2,3 sonidan 23,4 birlik uzoqlikdagi nuqtalar "
    r"yig'indisini toping.",
]

# --- 98-102. Hisoblang (ishorasi almashinuvchi qatorlar). -------
QATOR = [
    r"1-2+3-4+5-6\ldots+19-20",
    r"1-2+3-4+5-6+\ldots+99-100",
    r"2-4+6-8+\ldots+98-100",
    r"1-3+5-7+\ldots+97-99",
    r"5-10+15-20+\ldots+95-100",
]

# --- 103-105. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"Hisoblang: $1+2-3-4+5+6-7-8+\ldots+97+98-99-100$",
    r"$1*2*3*\ldots*n$ ifodada $*$ lar o'rniga \textquotedbl$+$"
    r"\textquotedbl\ va \textquotedbl$-$\textquotedbl\ amallarini "
    r"qo'yib 0 hosil qilish mumkin bo'ladigan 100 dan kichik natural "
    r"$n$ sonlari nechta?",
    r"100 ta butun son ko'paytmasi 2 ga teng. Bu sonlar "
    r"yig'indisining qabul qilishi mumkin bo'lgan eng kichik "
    r"qiymatini toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in HISOB:                      # 1-45
        qosh(_m(x))
    for matn, a in OQ:                   # 46-50
        qosh(matn + r"\par\vspace{1mm}" + _oq(a))
    for x in OQ_MATN:                    # 51-55
        qosh(x)
    for x in ISHORA:                     # 56-60
        qosh(_abc() + r"\par\vspace{0.6mm}" + _m(x))
    for x in GRAFIK_SAVOL:               # 61-65
        qosh(_grafik() + r"\par\vspace{0.6mm}" + x)
    for x in MODUL:                      # 66-75
        qosh(_m(x))
    for x in TENGSIZ:                    # 76-80
        qosh(x)
    for x in QARAMA:                     # 81-85
        qosh(x)
    for x in BUTUN_KASR:                 # 86-90
        qosh(_m(x))
    for x in MATNLI:                     # 91-97
        qosh(x)
    for x in QATOR:                      # 98-102
        qosh(_m(x))
    for x in IQT:                        # 103-105
        qosh(x)
    return m


# Kitobning 87-betidagi JAVOBLAR bo'limi (1-105).
KALIT = [
    "$-20$", "$-14$", "$-10$", "$-117$", "7", "$-3$", "4", "$-72$",
    "$-42$", "$-6$", "18", "54", "$-40$", "500", "148", "$-1$",
    "$-1$", "26", "$-4$", "118", "$-9$", r"$\tfrac{1}{2}$", "1",
    "$-1$", r"$\tfrac{6}{11}$", "0", r"$-\tfrac{51}{2}$",
    r"$\tfrac{3}{8}$", "5", r"$\tfrac{10}{11}$", r"$-\tfrac{21}{10}$",
    r"$-\tfrac{1}{6}$", r"$\tfrac{28}{9}$", "0", "0", "$-2,2$",
    "2,3", "$-0,51$", "$-5,25$", "$-1$", r"$\tfrac{9}{5}$",
    r"$-\tfrac{3}{2}$", "$-7$", "$-14$", r"$-\tfrac{27}{2}$",
    "$-1$", "$-2$", "$-3$", "4 va 5", "$-3$ va $-2$", "4", "$-1,2$",
    "$-7$ va $-6$", "5,8", "$-1,8$ va 8,2", "$+$", "$-$", "$-$",
    "$-$", "$-$", r"$-6^\circ C$", r"$6^\circ C$", "8:00 va 20:00",
    r"$14^\circ C$", r"$+10^\circ C$", "9", "$-6$", "64", "260", "2",
    "$-46$", "1,6", "2", "46", "0", "5", "17", "4", "$-20$", "$-15$",
    "$-5$", "0,4", "0,2", r"$\tfrac{1}{6}$", "9,9", "2,2", "$-1,6$",
    "$-0,8$", "$-8$", "$-0,7$", "40ming", "$-1$", "$-7,2+3,6$",
    r"$3,5^\circ$", "50", "2277\\$", "4,6", "$-10$", "$-50$", "$-50$",
    "$-50$", "$-50$", "$-100$", "50", "$-101$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 8-MAVZU
%%  "Ratsional sonlar va ular ustida amallar" (80-87-betlar,
%%   105 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob8_asl.py
%%
%%  103--105-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi.
%%  Chizmalar: 46-50 va 56-60 (son o'qi), 61-65 (harorat grafigi).
%%
%%  Kompilyatsiya:  xelatex IDC_alg_8-mavzu_asl.tex
%% ===============================================================
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize
              8.\ RATSIONAL SONLAR VA ULAR USTIDA AMALLAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}

\begin{document}
\raggedcolumns
\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s · ortiq: %s"
                         % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
