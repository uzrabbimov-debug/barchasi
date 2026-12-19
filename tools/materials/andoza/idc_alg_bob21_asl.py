# -*- coding: utf-8 -*-
"""IDC "1-kitob" 21-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Chiziqli tenglamalar", 245--256-bet, 120 masala.
Javob kaliti kitobning 255--256-betlaridan ko'chirilgan.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob21_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_21-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 21, 245, 256, 120
NOM = "Chiziqli tenglamalar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (253-bet).
IQTIDORLI = 106

# Kitobdagi guruh sarlavhalari: {birinchi masala raqami: matn}.
SARLAVHA = {
    1: "1-65. Chiziqli tenglamalarni yeching.",
    71: "71-75. $x$ ni $y$ orqali ifodalang.",
    97: "97-102. Tenglamani yeching.",
}


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-65. Chiziqli tenglamalarni yeching. ----------------------
TENG = [
    r"19x=57",
    r"-48x=96",
    r"-23x=69",
    r"-105:x=-35",
    r"10:(-x)=2",
    r"50:(-x)=5",
    r"12+x=-9",
    r"-8+x=10",
    r"12x+14=38",
    r"24-3x=15",
    r"6x-12=24",
    r"8x+4=40",
    r"\dfrac{-4x+4}{4}=-4",
    r"\dfrac{-x-5}{2}=-3",
    r"4(-7x+2)=-20",
    r"6(-x-5)=-42",
    r"-(x+4)-4(3x+1)=-21",
    r"5(-3x+3)-2(-3x-2)=19",
    r"3x+2\,(x-4)=12",
    r"5\,(1-2x)-12=35-9x",
    r"3\,(2x-1)-2\,(1-2x)=9\,(x-2)",
    r"2(3x+1)+4(2x-3)=3(x-1)",
    r"7(3x+2)-3(4x-2)=5(2x-1)",
    r"3(2-4x)+1=-19-2(1-x)",
    r"-3(4x+4)-(3x+2)=(4x-3)+(-5x+1)+16",
    r"-4(5x-3)-5(2x+2)=3(-5x+4)-(5x+1)-9",
    r"4\,(x-2)+3x=6\left(\dfrac{3}{2}x-4\right)+12",
    r"2,5\,(3-x)-1,5=4\,(x+1)-11",
    r"\dfrac{x}{2}-3=\dfrac{1}{2}",
    r"\dfrac{x+2}{3}-2=\dfrac{1}{3}",
    r"\dfrac{2x+1}{3}-3=\dfrac{3}{4}",
    r"\dfrac{2x+5}{6}-\dfrac{3}{4}=\dfrac{1}{2}",
    r"\dfrac{x-1}{2}+\dfrac{3x-5}{3}=\dfrac{5}{6}",
    r"\dfrac{-3x-7}{6}+\dfrac{4x+7}{6}=5",
    r"\dfrac{3x+4}{-2}-\dfrac{-x+6}{2}=-1",
    r"\dfrac{2x+1}{3}+\dfrac{5x+1}{6}=\dfrac{7x-3}{4}+1",
    r"\dfrac{x+4}{9}+\dfrac{4-x}{6}=\dfrac{1}{2}+\dfrac{2x-2}{9}",
    r"\dfrac{x-3}{6}-\dfrac{x-2}{3}=\dfrac{5}{12}-\dfrac{x-1}{4}",
    r"\dfrac{2\,(x-4)}{3}-\dfrac{x-2}{2}=\dfrac{5}{3}-\dfrac{x}{2}",
    r"\dfrac{7x+4}{-2}-\dfrac{-6x+4}{4}=5",
    r"\dfrac{2x+3}{3x+2}=1",
    r"\dfrac{-4x-6}{-x-3}=10",
    r"\dfrac{-2}{-3x+6}=\dfrac{8}{-5x-7}",
    r"\dfrac{1}{-5x-6}=\dfrac{2}{3x-3}",
    r"4x+(5x-(6x-(7x-(8x-9))))=10",
    r"5x-(3x+(2x-(4x+(6x-12))))=18",
    r"(x+2)^{2}-(x-1)^{2}=21",
    r"(2x-1)^{2}-(2x-3)\,(2x+3)=10",
    r"(x-1)\,(x+1)-(x+2)^{2}=-9",
    r"(x+1)^{2}=(111-(1-x))\,x-80",
    r"\dfrac{2x-3}{4x+5}=\dfrac{3x-1}{6x-1}",
    r"\dfrac{x-1}{3x-2}=\dfrac{5x-3}{15x-1}",
    r"\dfrac{3x-1}{6x-5}=\dfrac{x+1}{2x+3}",
    r"\dfrac{5x^{2}+x+5}{x-4}=5x+3",
    r"\dfrac{x+2\frac{2}{9}}{3\frac{1}{4}}=4",
    r"\dfrac{5\frac{4}{5}+x}{5\frac{1}{3}}=3",
    r"\dfrac{1+\dfrac{1}{0,2}}{1+\dfrac{1}{x}}=36",
    r"5-\dfrac{\dfrac{5}{x}+1}{3-\dfrac{1}{x}}=2",
    r"\dfrac{100}{25-\dfrac{25}{x}}=5",
    r"\dfrac{300}{7-\dfrac{75}{x}}=75",
    r"2x-3=2(x+1)-5",
    r"3x+2(x-3)=6x-(x+4)",
    r"\dfrac{x+2}{3}+\dfrac{x-5}{6}=\dfrac{2x-3}{4}+15",
    r"\dfrac{2x-1}{3}-\dfrac{4-x}{2}-x=1+\dfrac{x-3}{6}",
    r"2(x-3)-3(2-x)+8=5x-4",
]

# --- 66-70. Ildizi berilgan parametrli tenglamalar. --------------
PARAM = [
    r"$a$ ning qanday qiymatida $3xa-7=7a+5x$ tenglamaning "
    r"ildizi 1 ga teng bo'ladi?",
    r"$a$ ning qanday qiymatida $2x+5a=4x-3+ax$ tenglamaning "
    r"ildizi 12 ga teng bo'ladi?",
    r"$a$ ning qanday qiymatida $a(x+1)-8=x(a-2)+3a$ "
    r"tenglamaning ildizi 5 ga teng bo'ladi?",
    r"$a$ ning qanday qiymatida $5x(a-x)+3x=8a+4+2x$ "
    r"tenglamaning ildizi 2 ga teng bo'ladi?",
    r"$a$ ning qanday qiymatida $2x(x+a)-ax=a+3x$ tenglamaning "
    r"ildizi 2 ga teng bo'ladi?",
]

# --- 71-75. x ni y orqali ifodalang. ----------------------------
IFODA = [
    r"y+2x=6+3y",
    r"yx+3=5x+y",
    r"y=\dfrac{3x+1}{2x-1}",
    r"y=\dfrac{2x+3}{x+1}",
    r"y=\dfrac{5x+1}{x+2}",
]

# --- 76-90. Yechimlar soni bo'yicha parametr topish. -------------
SONI = [
    r"$a$ va $b$ ning qanday qiymatlarida $ax+5=4x-b$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatida $5x+2=ax-4$ tenglama yechimga "
    r"ega bo'lmaydi?",
    r"$a$ ning qanday qiymatida $a\,(x+5)=3\,(x+1)$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatida $a=\dfrac{3x-1}{x-2}$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatida $a=\dfrac{2x-3}{x+10}$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$a$ va $b$ ning qanday qiymatlarida $ax+5=4x-b$ tenglama "
    r"cheksiz ko'p yechimga ega bo'ladi?",
    r"$a$ va $b$ ning qanday qiymatlarida $ax-3=7x-b$ tenglama "
    r"cheksiz ko'p yechimga ega bo'ladi?",
    r"$a$ va $b$ ning qanday qiymatlarida $(3a-6)\,x+2b=6x+8$ "
    r"tenglama cheksiz ko'p yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatida $a^{2}x+2=4x+a$ tenglama "
    r"cheksiz ko'p yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatida $a^{2}x-a=9x+3$ tenglama "
    r"cheksiz ko'p yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $ax+x=3(x-4)$ tenglama "
    r"1 ta yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $3a(x-4)=9x-2$ tenglama "
    r"1 ta yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $a=\dfrac{x-2}{2x-1}$ "
    r"tenglama 1 ta yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $a=\dfrac{2x-1}{x-2}$ "
    r"tenglama 1 ta yechimga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $a(x+2)-2=2x$ tenglama "
    r"1 ta yechimga ega bo'ladi?",
]

# --- 91-96. Harfiy koeffitsientli tenglamalar. ------------------
HARFIY = [
    r"$a\neq-b$ bo'lganda $a-b^{2}x=abx-b$ tenglamani yeching.",
    r"$a\neq b$ bo'lganda $a+b^{2}x=abx+b$ tenglamani yeching.",
    r"Tenglamani yeching: $\dfrac{x}{a}+\dfrac{b}{a}="
    r"\dfrac{b^{2}-9a^{2}}{ab+3a^{2}}$",
    r"Tenglamani yeching: $\dfrac{x}{a}+\dfrac{b}{a}="
    r"\dfrac{b^{2}-9a^{2}}{ab-3a^{2}}$",
    r"Tenglamani yeching: $a(x-a)+b(x-b)+c(x-c)=2(ab+bc+ac)$",
    r"Tenglamani yeching: $a(2x-a)+b(2x-b)+c(2x-c)=2(ab+bc+ac)$",
]

# --- 97-102. Tenglamani yeching. --------------------------------
QAVAT = [
    r"\dfrac{12}{5-\dfrac{2}{3-\dfrac{1}{x-3}}}=4",
    r"\dfrac{18}{2+\dfrac{8}{3-\dfrac{4}{x-5}}}=3",
    r"2+\dfrac{9}{4-\dfrac{5}{3+\dfrac{2}{x+1}}}=5",
    r"3-\dfrac{6}{1+\dfrac{4}{4-\dfrac{1}{x-2}}}=1",
    r"\dfrac{9}{4-\dfrac{3}{2-\dfrac{1}{x-3}}}=3",
    r"\dfrac{1}{2-\dfrac{1}{1-\dfrac{x-1}{x+1}}}=1",
]

# --- 103-105. Tenglamani yeching. -------------------------------
GURUH = [
    r"Tenglamani yeching:\\[1mm]$\dfrac{2x+3}{2x^{2}+3}+"
    r"\dfrac{3x-2}{4}=\dfrac{5x-6}{4}-\dfrac{2x^{2}-2x}{2x^{2}+3}$",
    r"Tenglamani yeching:\\[1mm]$\dfrac{x+1}{3x+2}+"
    r"\dfrac{5x-3}{7}=\dfrac{2x-1}{7}-\dfrac{2x+1}{3x+2}$",
    r"Tenglamani yeching:\\[1mm]$\dfrac{x+1}{2x+3}+"
    r"\dfrac{5x-3}{4}=\dfrac{2x-1}{4}-\dfrac{x+2}{2x+3}$",
]

# --- 106-120. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"Tenglamani yeching:\\[1mm]$\dfrac{1}{x}+\dfrac{2}{x}+"
    r"\dfrac{3}{x}+\ldots+\dfrac{x-1}{x}=7$ (bu yerda $x$ "
    r"natural son)",
    r"Tenglamani yeching:\\[1mm]$\dfrac{1}{x}+\dfrac{2}{x}+"
    r"\dfrac{3}{x}+\ldots+\dfrac{x-1}{x}=12$ (bu yerda $x$ "
    r"natural son)",
    r"Tenglamani yeching:\\[1mm]$\dfrac{1}{x}+\dfrac{2}{x}+"
    r"\dfrac{3}{x}+\ldots+\dfrac{2x-1}{x}=15$ (bu yerda $x$ "
    r"natural son)",
    r"$\dfrac{1}{2-\dfrac{2}{3-\dfrac{6}{a-1}}}$ ifoda ma'noga "
    r"ega bo'lmaydigan $a$ ning barcha qiymatlari yig'indisini "
    r"aniqlang.",
    r"$\dfrac{1}{3-\dfrac{6}{3-\dfrac{1}{a-3}}}$ ifoda ma'noga "
    r"ega bo'lmaydigan $a$ ning barcha qiymatlari yig'indisini "
    r"aniqlang.",
    r"$\dfrac{1}{4-\dfrac{8}{4-\dfrac{9}{a-1}}}$ ifoda ma'noga "
    r"ega bo'lmaydigan $a$ ning barcha qiymatlari yig'indisini "
    r"aniqlang.",
    r"Tenglamani yeching: $x^{3}-7x^{2}-x+7=0$",
    r"Tenglamani yeching: $x+\dfrac{12}{x+\dfrac{12}"
    r"{x+\dfrac{12}{\ldots}}}=6$",
    r"Tenglamani yeching: $x+\dfrac{18}{x+\dfrac{18}"
    r"{x+\dfrac{18}{\ldots}}}=9$",
    r"Tenglamani yeching ($x$-natural son):\\[1mm]"
    r"$\left(1-\dfrac{1}{9}\right)\cdot"
    r"\left(1-\dfrac{1}{16}\right)\cdot"
    r"\left(1-\dfrac{1}{25}\right)\cdot\ldots\cdot"
    r"\left(1-\dfrac{1}{x^{2}}\right)=\dfrac{31}{45}$",
    r"Tenglamani yeching ($x$-natural son):\\[1mm]"
    r"$\left(1-\dfrac{1}{4}\right)\cdot"
    r"\left(1-\dfrac{1}{9}\right)\cdot"
    r"\left(1-\dfrac{1}{16}\right)\cdot\ldots\cdot"
    r"\left(1-\dfrac{1}{x^{2}}\right)=\dfrac{11}{20}$",
    r"Tenglamani yeching:\\[1mm]$\dfrac{x}{1\cdot2}+"
    r"\dfrac{x}{2\cdot3}+\ldots+\dfrac{x}{12\cdot13}="
    r"\dfrac{24}{13}$",
    r"Tenglamani yeching:\\[1mm]$\dfrac{x}{1\cdot3}+"
    r"\dfrac{x}{3\cdot5}+\ldots+\dfrac{x}{17\cdot19}="
    r"\dfrac{20}{19}$",
    r"$x=\dfrac{a}{a+2b}$ va $y=\dfrac{b}{2a+b}$ bo'lsa, $x$ ni "
    r"$y$ orqali ifodalang",
    r"$x=\dfrac{a}{a+3b}$ va $y=\dfrac{b}{3a+b}$ bo'lsa, $x$ ni "
    r"$y$ orqali ifodalang",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in TENG:                                      # 1-65
        qosh(_m(x))
    for x in PARAM:                                     # 66-70
        qosh(x)
    for x in IFODA:                                     # 71-75
        qosh(_m(x))
    for x in SONI:                                      # 76-90
        qosh(x)
    for x in HARFIY:                                    # 91-96
        qosh(x)
    for x in QAVAT:                                     # 97-102
        qosh(_m(x))
    for x in GURUH:                                     # 103-105
        qosh(x)
    for x in IQT:                                       # 106-120
        qosh(x)
    return m


# Kitobning 255--256-betlaridagi JAVOBLAR bo'limi.
KALIT = [
    "$3$", "$-2$", "$-3$", "$3$", "$-5$", "$-10$", "$-21$", "$18$",
    "$2$", "$3$", "$6$", "$4{,}5$", "$5$", "$1$", "$1$", "$2$",
    "$1$", "$0$", "$4$", "$-42$", "$-13$", r"$\dfrac{7}{11}$",
    "$25$", "$2$", "$-2$", "$0$", "$2$", "$2$", "$7$", "$5$",
    r"$\dfrac{41}{8}$", r"$\dfrac{5}{4}$", "$2$", "$30$", "$-4$",
    "$1$", "$3$", "$6$", "$5$", "$-4$", "$1$", "$-4$", "$1$",
    r"$-\dfrac{9}{13}$", "$0{,}5$", "$3$", "$3$", "$0$",
    "$1$", r"$\dfrac{3}{4}$", r"$\dfrac{8}{31}$",
    r"$\dfrac{5}{3}$", r"$-\dfrac{1}{3}$", r"$-\dfrac{17}{18}$",
    r"$\dfrac{97}{9}$", r"$\dfrac{51}{5}$", r"$-\dfrac{6}{5}$",
    "$1$", "$5$", "$25$", r"$x\in\mathbf{R}$", r"$\varnothing$",
    r"$\varnothing$", r"$\varnothing$", r"$x\in\mathbf{R}$",
    "$-3$", "$-3$", "$1$", "$11$", "$-2$", "$x=3+y$",
    r"$x=\dfrac{y-3}{y-5}$", r"$x=\dfrac{y+1}{2y-3}$",
    r"$x=\dfrac{3-y}{y-2}$", r"$x=\dfrac{1-2y}{y-5}$",
    r"$a=4;\ b\neq-5$", "$a=5$", "$a=3$", "$a=3$", "$a=2$",
    r"$a=4;\ b=-5$", r"$a=7;\ b=3$", r"$a=4;\ b=4$", "$a=2$",
    "$a=-3$", r"$a\neq2$", r"$a\neq3$", r"$a\neq\dfrac{1}{2}$",
    r"$a\neq2$", r"$a\neq2$", r"$x=\dfrac{1}{b}$",
    r"$x=\dfrac{1}{b}$", "$x=-3a$", "$x=3a$", "$x=a+b+c$",
    r"$x=\dfrac{a+b+c}{2}$", "$3{,}5$", "$9$", "$0$",
    r"$\dfrac{5}{2}$", "$2$", "$1$", "$x=4$", r"$x=-\dfrac{5}{3}$",
    r"$x=-\dfrac{2}{3}$", "$x=15$", "$x=25$", "$x=8$", "$8$",
    r"$10\dfrac{1}{3}$", r"$\dfrac{39}{4}$", r"$-1;\ 1;\ 7$",
    "$x=4$", "$x=7$", "$x=30$", "$x=10$", "$x=2$",
    r"$x=\dfrac{20}{9}$", r"$x=\dfrac{1-y}{3y+1}$",
    r"$x=\dfrac{1-y}{1+8y}$",
]

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 21-MAVZU
%%  "Chiziqli tenglamalar"
%%  (245-256-betlar, 120 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob21_asl.py
%%
%%  106--120-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_21-mavzu_asl.tex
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
              21.\ CHIZIQLI TENGLAMALAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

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

# Ustun eniga sig'maydigan uzun ifodalar: mazmun o'zgarmaydi,
# faqat shrift bir pog'ona kichrayadi.
KICHIK: dict[int, str] = {
    25: r"\small", 26: r"\small", 45: r"\small", 46: r"\small",
    103: r"\small", 104: r"\small", 105: r"\small",
    115: r"\small", 116: r"\small",
}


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
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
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
