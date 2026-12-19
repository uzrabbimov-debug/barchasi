# -*- coding: utf-8 -*-
"""IDC "2-kitob" 6-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Modulli ifodalar va tenglamalar", 76--89-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 120 masalaning 120 tasi ham skandan o'qildi va
kitobning 87--88-betidagi javob kaliti bilan tekshirildi (120/120).

DIQQAT --- 117/118 va 119/120 juftliklari kitobda BIR XIL matn
bilan tugaydi ("bunda $[x]$ --- $x$ ning butun qismi"), lekin
FORMULALARI har xil:

  117: $\\bigl|[x+1]\\bigr|=3$      (butun qismning moduli)
  118: $\\bigl[|x+1|\\bigr]=3$      (modulning butun qismi)
  119: $\\bigl|\\{x\\}\\bigr|=0{,}3$
  120: $\\bigl\\{|x|\\bigr\\}=0{,}3$

Ikkalasi 500 dpi da qayta o'qib tasdiqlandi va kalit ham shu
farqni tasdiqlaydi (117: $[-4;-3)\\cup[2;3)$,
118: $(-5;-4]\\cup[2;3)$).

    python tools/materials/andoza/idc_alg2_bob6_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_6-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 6, 76, 89, 120
NOM = "Modulli ifodalar va tenglamalar"

IQTIDORLI = 111
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: ("1-20. Ifodani modul ta'rifidan foydalanib "
        "soddalashtiring."),
    21: "21-50. Tenglamani yeching.",
    51: "51-55. Tenglamaning ildizlari yig'indisini toping.",
    56: "56-80. Tenglamani yeching.",
    81: ("81-90. Modul qatnashgan tenglamalar sistemasini "
         "yeching."),
    91: "91-100. Tenglamani yeching.",
    115: "115-120. Tenglamani yeching.",
}


def sodda(shart: str, ifoda: str) -> str:
    return r"$%s$ bo'lsa, $%s$ ni." % (shart, ifoda)


def sis(a: str, b: str) -> str:
    return r"\[\begin{cases}%s\\%s\end{cases}\]" % (a, b)


def parametr(tenglama: str, nechta: str) -> str:
    return (r"$a$ ning qanday qiymatlarida $%s$ tenglama %s ildizga "
            r"ega bo'ladi?" % (tenglama, nechta))


# ── 76--77-bet, 1--20: ifodani soddalashtirish ────────────────
MASALALAR: list[str] = [
    sodda(r"x\ge 1", "|x-1|"),
    sodda(r"x\le -2", "|x+2|"),
    sodda(r"x\ge 2", "|2x-4|"),
    sodda(r"x\ge 3", "|3x-9|"),
    sodda(r"x\le -2", "|4x+6|"),
    sodda(r"x\ge 2", "|x-2|+|x+2|"),
    sodda("x>3", "|x-3|+|x+3|"),
    sodda(r"-4<x\le 1", "|x-1|+|x+4|"),
    sodda("x>0{,}5", "|x+1|+|x+3|"),
    sodda(r"-5\le x\le -2", "|x+2|+|x+5|"),
    sodda("x>1", "|2x-2|+|x+3|"),
    sodda("x<-2", "|3x-3|+|2x+3|"),
    sodda(r"-2<x\le 0", "|4x-2|+|2x+4|"),
    sodda(r"x\ge 1", "|2x+1|+|-3x+3|"),
    sodda(r"-0{,}6<x\le 2", "|-x+2|+|3x+5|"),
    sodda("x>-1", r"x-2-\dfrac{x^{2}-1}{|x+1|}"),
    sodda("x<-4", r"\dfrac{2x+2}{x-|x+2|}+2x"),
    sodda(r"-2<x\le 4", "|x-4|-|x+2|-x"),
    sodda("x<-2{,}5", "x\\,|x+2|-(x+3)\\,|x-1|"),
    sodda(r"0<x\le 3", "|x-3|\\,(|x|+3)-x^{2}"),
]

# ── 77--79-bet, 21--50: tenglamani yeching ────────────────────
MASALALAR += [
    r"$|4x-2|=4x-2$",
    r"$|2x-6|=2x-6$",
    r"$\left|4-x^{2}\right|=4-x^{2}$",
    r"$\left|x^{2}-9\right|=x^{2}-9$",
    r"$\left|x^{2}-2x\right|=x^{2}-2x$",
    r"$|3x-2|=-3x+2$",
    r"$|4x-6|=-4x+6$",
    r"$\left|9-x^{2}\right|=x^{2}-9$",
    r"$\left|x^{2}-16\right|=16-x^{2}$",
    r"$\left|x^{2}-3x\right|=3x-x^{2}$",
    r"$|2x-3|=0$",
    r"$|3x-4|=0$",
    r"$|5x+3|=-8$",
    r"$|3x-1|=5$",
    r"$|6x-11|=7$",
    r"$|8-3x|=2$",
    r"$\left|x^{2}-5x\right|=0$",
    r"$\left|3x-x^{2}\right|=-11$",
    r"$\left|x^{2}-17\right|=19$",
    r"$\left|x^{2}+2x-4\right|=11$",
    r"$|4x+1|=|2x+3|$",
    r"$|5x-2|=|2x+1|$",
    r"$|3x-5|=|3x+1|$",
    r"$|4x-7|=|2x+3|$",
    r"$\left|x^{2}+5x\right|=\left|x^{2}-3x\right|$",
    r"$\left|x^{2}-4x+3\right|+|x-1|=0$",
    r"$\left|x^{2}-3x+2\right|+\left|x^{2}-1\right|=0$",
    r"$\left|x^{2}-1\right|+\left|x^{2}-x-2\right|=0$",
    r"$\left|x^{2}+5x+6\right|+\left|x^{2}-4\right|=0$",
    r"$\left|x^{2}-9\right|+\left|x^{2}+x-6\right|=0$",
]

# ── 79--80-bet, 51--55: ildizlar yig'indisi ───────────────────
MASALALAR += [
    r"$\bigl||x+1|+3\bigr|=5$",
    r"$\bigl||x+3|-5\bigr|=9$",
    r"$\bigl||x-5|+1\bigr|=3$",
    r"$\bigl||2x-7|+3\bigr|=6$",
    r"$\bigl|2-|x-1|\bigr|=2$",
]

# ── 80--82-bet, 56--80: tenglamani yeching ────────────────────
MASALALAR += [
    r"$x^{2}-3x+|x-3|=0$",
    r"$2x^{2}-4x-|x-2|=0$",
    r"$x^{2}+x-|x+5|-11=0$",
    r"$x^{2}-3x-|x-2|+1=0$",
    r"$x^{2}-4x-|x+1|-11=0$",
    r"$x^{2}+4x-|x+5|-19=0$",
    r"$(x-4)\,|x-2|=(x-1)^{2}$",
    r"$(x-2)\,|x+1|=(x+2)^{2}$",
    r"$|x-2|+|x-5|=5$",
    r"$|2x-4|+|x+3|=6$",
    r"$|x+3|-|x-2|=3$",
    r"$|x-2|+|x+4|=3x-1$",
    r"$|x+1|-|x-4|=x$",
    r"$\dfrac{|x-1|}{x-1}\cdot\dfrac{x-4}{|x-4|}=1$",
    r"$\dfrac{x+1}{|x+1|}\cdot\dfrac{|x+3|}{x+3}=-1$",
    r"$(2\,|x+2|+1)^{2}=3(x+2)^{2}+6$",
    r"$(|x+1|+2)^{2}=2(x+1)^{2}+7$",
    r"$2\,|x-4|+8=|x-4|^{2}$",
    r"$\dfrac{|x-3|+1}{|x-3|-1}=\dfrac{3}{2}$",
    r"$\dfrac{(2\,|x|-3)^{2}-|x|-6}{4x+1}=0$",
    r"$\dfrac{4x^{2}-64}{|x|+4}=3\,|x|$",
    r"$\dfrac{3x^{2}-3}{|x|+3}=7-|x|$",
    r"$\dfrac{2x^{2}-6}{|x|-1}=|x|+3$",
    r"$\dfrac{6}{|x+3|-1}=|x+3|-2$",
    r"$\dfrac{12}{|x+5|-2}=|x+5|-3$",
]

# ── 83--84-bet, 81--90: modulli sistemalar ────────────────────
MASALALAR += [
    sis("3x-y=1", "|x-2y|=2"),
    sis("2x+y=7", "|x-y|=2"),
    sis("x+y=2", "|3x-y|=1"),
    sis("x+2y=2", "|2x-3y|=1"),
    sis("x+y=5", "|2x+3y|=14"),
    sis("x+2y=5", "|x+4y|=9"),
    sis("|2x+3y|=7", "|3x-4y|=2"),
    sis("|5x-6y|=11", "|x+3y|=2"),
    sis("|2x+y|=3", "|3x+2y|=6"),
    sis("|4x+6y|=10", "|2x+3y|=5"),
]

# ── 84--85-bet, 91--100 ───────────────────────────────────────
MASALALAR += [
    r"$|2x-4|+|x-3|=|3x-7|$",
    r"$|4x-6|+|2x-3|=|6x-9|$",
    r"$|3x+4|+|x-2|=|4x+2|$",
    r"$\left|x^{2}-4\right|+|2x+1|=\left|x^{2}+2x-3\right|$",
    r"$\left|x^{2}-5x+6\right|+|x-3|=\left|x^{2}-4x+3\right|$",
    r"$\left|x^{2}-3x\right|+\left|x^{2}-x-2\right|"
    r"=\left|2x^{2}-4x-2\right|$",
    r"$|5x+6|-|x+1|=|4x+5|$",
    r"$|7x+8|-|3x+5|=|4x+3|$",
    r"$|8x+7|+|3x+5|=|5x+2|$",
    r"$|6x+5|+|2x+3|=|4x+2|$",
]

# ── 85--86-bet, 101--110: parametrli ──────────────────────────
MASALALAR += [
    parametr(r"\left|x^{2}-4x+3\right|=a", "$2$ ta"),
    parametr(r"\left|x^{2}-8x+12\right|=a+2", "$3$ ta"),
    parametr(r"\left|x^{2}-6x+5\right|=a-1", "$4$ ta"),
    parametr(r"\left|x^{2}-4\right|=2a", "$3$ ta"),
    parametr(r"\left|x^{2}+4x-5\right|=a", "$2$ ta"),
    r"$a$ ning qanday qiymatlarida $\left|x^{2}-2ax\right|=a$ "
    r"tenglama $2$ ta manfiy, $1$ ta musbat ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $\left|x^{2}-4ax\right|=3a$ "
    r"tenglama $1$ ta manfiy, $2$ ta musbat ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $\left|x^{2}-ax\right|=2a$ "
    r"tenglama $2$ ta manfiy, $2$ ta musbat ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatilarda $\left|x^{2}-5ax\right|=a$ "
    r"tenglama $1$ ta manfiy, $3$ ta musbat ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatilarda $\left|x^{2}+2ax\right|=a$ "
    r"tenglama $3$ ta manfiy, $1$ ta musbat ildizga ega bo'ladi?",
]

# ── 86-bet, 111--114: iqtidorli o'quvchilar uchun ─────────────
MASALALAR += [
    parametr(r"\left|x^{2}-3\,|x|+2\right|=a", "$3$ ta"),
    parametr(r"\left|x^{2}-4\,|x|+4\right|=a", "$4$ ta"),
    r"$\left|x^{2}-7\,|x|+6\right|=a$ tenglama eng ko'pi bilan "
    r"nechta ildizga ega bo'ladi?",
    r"$|(x-1)(x-2)(x-3)\ldots(x-100)|"
    r"=-(1-x)(2-x)\ldots(100-x)$ tenglama yechimlar oraliqlari "
    r"uzunliklari yig'indisini toping.",
]

# ── 87-bet, 115--120 ──────────────────────────────────────────
MASALALAR += [
    r"$|x+2|-|x-3|+|x-1|=4$",
    r"$|x-2|+|x+4|-|x-3|=5$",
    r"$\bigl|[x+1]\bigr|=3$, bunda $[x]$ --- $x$ ning butun qismi.",
    r"$\bigl[|x+1|\bigr]=3$, bunda $[x]$ --- $x$ ning butun qismi.",
    r"$\bigl|\{x\}\bigr|=0{,}3$, bunda $x\in[-4;5]$ va $\{x\}$ --- "
    r"$x$ ning kasr qismi.",
    r"$\bigl\{|x|\bigr\}=0{,}3$, bunda $x\in[-4;5]$ va $\{x\}$ --- "
    r"$x$ ning kasr qismi.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 87--88-betidagi javoblar bo'limi (120/120).
KALIT = [
    r"$x-1$", r"$-x-2$", r"$2x-4$", r"$3x-9$", r"$-4x-6$",
    r"$2x$", r"$2x$", r"$5$", r"$2x+4$", r"$3$",
    r"$3x+1$", r"$-5x$", r"$-2x+6$", r"$5x-2$", r"$2x+7$",
    r"$-1$", r"$2x+1$", r"$-3x+2$", r"$-3$", r"$-2x^{2}+9$",
    r"$\left[\tfrac{1}{2};\infty\right)$", r"$[3;\infty)$",
    r"$[-2;2]$", r"$(-\infty;-3]\cup[3;\infty)$",
    r"$(-\infty;0]\cup[2;\infty)$",
    r"$\left(-\infty;\tfrac{2}{3}\right]$",
    r"$\left(-\infty;\tfrac{3}{2}\right]$",
    r"$(-\infty;-3]\cup[3;\infty)$", r"$x\in[-4;4]$",
    r"$x\in[0;3]$",
    r"$x=1{,}5$", r"$x=\tfrac{4}{3}$", r"$\varnothing$",
    r"$x=2$; $x=-\tfrac{4}{3}$", r"$x=3$; $x=\tfrac{2}{3}$",
    r"$x=2$; $x=\tfrac{10}{3}$", r"$x=0$; $x=5$",
    r"$\varnothing$", r"$x=\pm 6$", r"$x=-5$; $x=3$",
    r"$x=-\tfrac{2}{3}$; $x=1$", r"$x=\tfrac{1}{7}$; $x=1$",
    r"$x=\tfrac{2}{3}$", r"$x=\tfrac{2}{3}$; $x=5$",
    r"$x=0$; $x=-1$",
    r"$x=1$", r"$x=1$", r"$x=-1$", r"$x=-2$", r"$x=-3$",
    r"$-2$", r"$-6$", r"$10$", r"$7$", r"$3$",
    r"$x=1$; $x=3$", r"$x=-0{,}5$; $x=2$", r"$x=\pm 4$",
    r"$x=3$; $x=1-\sqrt{2}$",
    r"$x=-2$; $x=\dfrac{5+\sqrt{73}}{2}$",
    r"$x=-7$; $x=\dfrac{-3+\sqrt{105}}{2}$",
    r"$\varnothing$", r"$\varnothing$", r"$1;6$",
    r"$1;\tfrac{7}{3}$", r"$1$", r"$3$", r"$-5;3;5$",
    r"$(-\infty;1)\cup(4;\infty)$", r"$(-3;-1)$",
    r"$x=-3$; $x=-1$", r"$x=0$; $x=\pm 2$; $x=-4$",
    r"$x=8$; $x=0$", r"$x=8$; $x=-2$",
    r"$x=\pm 3$; $x=\tfrac{1}{4}$", r"$x=\pm 16$",
    r"$x=\pm 3$", r"$x=\pm 3$", r"$x=1$; $x=-7$",
    r"$x=1$; $x=-11$",
    r"$(0;-1)$; $\left(\tfrac{4}{5};\tfrac{7}{5}\right)$",
    r"$(3;1)$; $\left(\tfrac{5}{3};\tfrac{11}{3}\right)$",
    r"$\left(\tfrac{3}{4};\tfrac{5}{4}\right)$; "
    r"$\left(\tfrac{1}{4};\tfrac{7}{4}\right)$",
    r"$\left(\tfrac{8}{7};\tfrac{3}{7}\right)$; "
    r"$\left(\tfrac{4}{7};\tfrac{5}{7}\right)$",
    r"$(1;4)$; $(29;-24)$", r"$(1;2)$; $(19;-7)$",
    r"$(-2;-1)$; $(2;1)$; "
    r"$\left(\tfrac{22}{17};\tfrac{25}{17}\right)$; "
    r"$\left(-\tfrac{22}{17};-\tfrac{25}{17}\right)$",
    r"$(1;-1)$; $\left(\tfrac{15}{7};-\tfrac{1}{21}\right)$; "
    r"$\left(-\tfrac{15}{7};\tfrac{1}{21}\right)$; $(-1;1)$",
    r"$(0;3)$; $(0;-3)$; $(12;-21)$; $(-12;21)$",
    r"cheksiz ko'p yechimga ega",
    r"$(-\infty;2]\cup[3;\infty)$", r"$x\in\mathbf{R}$",
    r"$\left(-\infty;-\tfrac{4}{3}\right]\cup[2;\infty)$",
    r"$[-2;-0{,}5]\cup[2;\infty)$", r"$[2;\infty)$",
    r"$(-\infty;-1]\cup[0;2]\cup[3;\infty)$",
    r"$\left(-\infty;-\tfrac{5}{4}\right]\cup[-1;\infty)$",
    r"$\left(-\infty;-\tfrac{5}{3}\right]\cup"
    r"\left[-\tfrac{3}{4};\infty\right)$",
    r"$\left[-\tfrac{5}{3};-\tfrac{7}{8}\right]$",
    r"$\left[-\tfrac{3}{2};-\tfrac{5}{6}\right]$",
    r"$a=0$; $a>1$", r"$a=2$", r"$a\in(1;5)$", r"$2$",
    r"$\{0\}\cup(9;\infty)$", r"$\varnothing$",
    r"$a=\tfrac{3}{4}$", r"$\varnothing$",
    r"$\left(\tfrac{4}{25};\infty\right)$", r"$(1;\infty)$",
    r"$a=2$", r"$a\in(0;4)$", r"$8$ ta", r"$50$",
    r"$x=-8$; $x=2$", r"$x=-10$; $x=2$",
    r"$x\in[-4;-3)\cup[2;3)$", r"$x\in(-5;-4]\cup[2;3)$",
    r"$-3{,}7$; $-2{,}7$; $-1{,}7$; $-0{,}7$; $0{,}3$; "
    r"$1{,}3$; $2{,}3$; $3{,}3$; $4{,}3$",
    r"$\pm 0{,}3$; $\pm 1{,}3$; $\pm 2{,}3$; $\pm 3{,}3$; $4{,}3$",
]

KICHIK: dict[int, str] = {n: r"\small" for n in (
    16, 17, 19, 20, 94, 95, 96,
    106, 107, 108, 109, 110, 111, 112, 113, 114,
    117, 118, 119, 120)}

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 6-MAVZU
%%  "Modulli ifodalar va tenglamalar"
%%  (76-89-betlar, 120 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob6_asl.py
%%
%%  111--114-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_6-mavzu_asl.tex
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
\usepackage{tikz}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}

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
  6.\ MODULLI IFODALAR VA TENGLAMALAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{1.0mm}}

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
    if [x[0] for x in m] != list(range(1, JAMI + 1)):
        raise SystemExit("XATO: masala tartibi uzilgan.")
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
