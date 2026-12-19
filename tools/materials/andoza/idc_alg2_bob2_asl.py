# -*- coding: utf-8 -*-
"""IDC "2-kitob" 2-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ko'phadlar", 20--32-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg2_bob2_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_2-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 2, 20, 32, 110
NOM = "Ko'phadlar"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()


def P(ifoda: str) -> str:
    return r"$P(x)=%s$" % ifoda


def a_qiy(savol: str) -> str:
    return r"$a$ ning qanday qiymatida %s" % savol


MASALALAR: list[str] = []

# ── 20-bet, 1--13 ─────────────────────────────────────────────
SARLAVHA[1] = ("1-6. $n$ ning qanday natural qiymatlarida $P(x)$ "
               "ko'phad bo'ladi?")
SARLAVHA[7] = "7-10. $P(x)$ ko'phadning darajasini toping."
SARLAVHA[11] = "11-20. $P(x)$ ko'phadning ozod hadini toping."
MASALALAR += [
    P(r"x^{n-2}+2x^{4-n}"),
    P(r"3x^{n-2}+5x^{3-n}+4"),
    P(r"x^{3-n}+4^{n-2}x+2^{2-n}"),
    P(r"x^{4-n}+3x^{n-2}+3008"),
    P(r"x^{126-n}-x^{n-125}+7^{n-126}"),
    P(r"x^{\frac{12}{n}}+x^{n-3}+1"),
    P(r"x^{6}-4x^{3}+3x^{2}-21x+5"),
    r"$P(x;y)=x^{7}+3x^{5}y^{2}-2x^{4}y^{4}+xy$",
    P(r"(x+2)^{2}\cdot\left(x^{2}-3\right)^{3}"),
    P(r"\left(x^{4}-x^{3}+x^{2}+1\right)(x+1)^{5}"),
    P(r"\left(x^{4}+3x^{2}-12\right)\cdot\left(x^{2}+5x-1\right)"),
    P(r"\left(x^{4}-2x^{2}-4\right)\cdot\left(x^{7}-2x+5\right)"),
    P(r"\left(x^{2}-5x-2\right)\cdot\left(5x^{3}-7\right)"),
]

# ── 21-bet, 14--25 ────────────────────────────────────────────
SARLAVHA[21] = ("21-28. $P(x)$ ko'phadning barcha koeffitsiyentlari "
                "yig'indisini toping.")
MASALALAR += [
    P(r"(x+1)^{3}\cdot(3-x)^{4}"),
    P(r"(x-2)^{3}\cdot(x+2)^{3}"),
    P(r"(x-3)^{3}\cdot(x-2)^{4}"),
    P(r"(x-2)^{100}\cdot\left(x-\dfrac{1}{2}\right)^{99}"),
    P(r"(x+3)^{125}\cdot\left(x-\dfrac{1}{3}\right)^{126}"),
    P(r"(x-2)^{100}\cdot(x-3)^{101}"),
    P(r"(x+3)^{250}\cdot(x-2)^{249}"),
    P(r"\left(x^{3}-3x^{2}+5\right)\cdot\left(x^{5}-7x+1\right)"),
    P(r"\left(x^{4}-3x^{2}+1\right)\cdot\left(x^{2}-6x+9\right)"),
    P(r"(3x-2)^{4}\cdot(x-3)^{4}"),
    P(r"(2x-1)^{5}\cdot(x-3)^{5}"),
    P(r"\left(x^{2}+1\right)^{4}\cdot(x-5)^{2}"),
]

# ── 22-bet, 26--36 ────────────────────────────────────────────
SARLAVHA[29] = ("29-32. $P(x)$ ko'phadda $x$ ning juft darajalari "
                "oldidagi koeffitsiyentlar yig'indisini toping.")
SARLAVHA[33] = ("33-36. $P(x)$ ko'phadda $x$ ning toq darajalari "
                "oldidagi koeffitsiyentlar yig'indisini toping.")
MASALALAR += [
    P(r"(3x-2)^{25}+x^{2}+5x+5"),
    P(r"(x-2)^{50}-x^{4}-9x^{2}+11"),
    P(r"\left(x^{3}-2x^{2}+1\right)^{20}+3x-2"),
    P(r"\left(x^{3}-3x^{2}+7\right)\cdot\left(x^{2}-5x+1\right)"),
    P(r"\left(x^{3}+6x+1\right)\cdot\left(x^{2}-4x+4\right)"),
    P(r"(3x-2)^{4}+x^{4}-5x+12"),
    P(r"\left(x^{2}+x-1\right)^{49}+3x-2"),
    P(r"\left(x^{4}+4\right)\left(x^{3}-3x+2\right)"),
    P(r"\left(x^{2}-5x+2\right)\left(x^{5}-3x+1\right)"),
    P(r"(2x-1)^{4}+x^{3}-3x^{2}+11"),
    P(r"\left(x^{2}+x-1\right)^{35}+5x-4"),
]

# ── 23-bet, 37--46 ────────────────────────────────────────────
SARLAVHA[37] = ("37-46. $P(x)$ ko'phadni ikkihadga bo'lgandagi "
                "qoldiqlarni toping.")
_QOL = r"$P(x)=%s$ ni $%s$ ga;"
MASALALAR += [
    _QOL % (r"x^{4}+4x^{3}+5x^{2}+x-2", r"(x-1)"),
    _QOL % (r"x^{4}-x^{3}-x^{2}+4x+3", r"x+2"),
    _QOL % (r"x^{4}+4x^{2}+4x+4", r"(x-3)"),
    _QOL % (r"x^{5}-4x^{3}+6x^{2}+3x+2", r"x+1"),
    _QOL % (r"x^{100}+x^{90}+x^{80}+x^{70}+x+12", r"x-1"),
    _QOL % (r"x^{10}+x^{8}+x^{6}+x^{4}+x^{2}+1", r"x+1"),
    _QOL % (r"(3x-3)^{6}+9x^{2}+12x-5", r"3x-2"),
    _QOL % (r"(2x-3)^{7}+8x^{3}+4x^{2}+6x-2", r"2x-1"),
    _QOL % (r"(x-2)^{160}+(x-4)^{156}+3x^{2}+5x-1", r"x-3"),
    r"$P(x)=(x+2)^{111}+(x+4)^{115}+5x^{2}+4x-2$ ni $x+3$ ga.",
]

# ── 24-bet, 47--57 ────────────────────────────────────────────
SARLAVHA[47] = ("47-56. $a$ ning qanday qiymatlarida $P(x)$ ko'phad "
                "berilgan ikkihadga qoldiqsiz bo'linadi?")
_BOL = r"$P(x)=%s$ ko'phad $%s$ ga;"
MASALALAR += [
    _BOL % (r"x^{2}+ax+6", r"x-1"),
    _BOL % (r"ax^{2}+4x+8", r"x-2"),
    _BOL % (r"x^{4}+x^{3}+5x^{2}+25x+a", r"x+1"),
    _BOL % (r"(x-2)^{3}+x^{2}+ax+5", r"x-3"),
    _BOL % (r"x^{4}+x^{3}-3x^{2}+ax+8", r"x-2"),
    _BOL % (r"x^{4}-3x^{2}+6x+a", r"x+3"),
    _BOL % (r"(x-2)^{10}+x^{3}+x^{2}+ax+6", r"x-2"),
    _BOL % (r"\left(x^{2}-3x+1\right)^{1012}+x^{3}-x^{2}+ax+8",
            r"x-3"),
    _BOL % (r"(3x-2)^{5}+27x^{3}-9x^{2}+ax+3", r"3x-1"),
    r"$P(x)=(2x-3)^{6}+4x^{2}+8x+a$ ko'phad $2x-1$ ga.",
    a_qiy(r"$P(x)=(x-2)^{3}+x^{2}-3x+a$ ko'phadning ozod hadi "
          r"$4$ ga teng bo'ladi?"),
]

# ── 25-bet, 58--65 ────────────────────────────────────────────
MASALALAR += [
    a_qiy(r"$P(x)=(x+4)^{3}+4x^{2}-x+a$ ko'phadning ozod hadi "
          r"$5$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x+1)^{3}-2x^{2}+3x+a$ ko'phadning ozod hadi "
          r"$-3$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x-1)^{5}+3x^{3}-ax+2$ ko'phadning barcha "
          r"koeffitsiyentlari yig'indisi $10$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x-2)^{5}+x^{3}+ax-1$ ko'phadning barcha "
          r"koeffitsiyentlari yig'indisi $5$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x+1)^{5}+4x^{2}-2ax+20$ ko'phadning barcha "
          r"koeffitsiyentlari yig'indisi $-2$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x-2)^{2}+ax^{3}+x^{2}+ax-5$ ko'phadning barcha "
          r"koeffitsiyentlari yig'indisi $3$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=(x-a)^{215}+x-2$ ko'phadning barcha "
          r"koeffitsiyentlari yig'indisi nolga teng bo'ladi?"),
    a_qiy(r"$P(x)=x^{3}+x^{2}+ax+6$ ni $x-2$ ga bo'lgandagi "
          r"qoldiq $4$ ga teng bo'ladi?"),
]

# ── 26-bet, 66--73 ────────────────────────────────────────────
SARLAVHA[71] = ("71-75. $a$; $b$ ning qanday qiymatlarida $P(x)$ "
                "ko'phad $Q(x)$ ko'phadga qoldiqsiz bo'linadi?")
_AB = (r"$a$ va $b$ ning qanday qiymatlarida $P(x)=%s$ ko'phadda "
       r"$x$ ning juft darajalari oldidagi koeffitsiyentlar "
       r"yig'indisi $%s$ ga, $x$ ning toq darajalari oldidagi "
       r"koeffitsiyentlar yig'indisi esa $%s$ ga teng bo'ladi?")
_PQ = r"$P(x)=%s$, $Q(x)=%s$;"
MASALALAR += [
    a_qiy(r"$P(x)=x^{3}-x^{2}+ax+9$ ni $x-3$ ga bo'lgandagi "
          r"qoldiq $6$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=x^{3}+5x^{2}+ax+25$ ni $x-5$ ga bo'lgandagi "
          r"qoldiq $-5$ ga teng bo'ladi?"),
    a_qiy(r"$P(x)=x^{3}+3x^{2}+ax+27$ ni $x+3$ ga bo'lgandagi "
          r"qoldiq $-9$ ga teng bo'ladi?"),
    _AB % (r"(x-1)^{4}+ax^{2}+bx+5", "14", "-6"),
    _AB % (r"(x+1)^{6}+ax^{2}+bx+11", "30", "20"),
    _PQ % (r"x^{3}+ax^{2}+bx+6", r"x^{2}-4x+3"),
    _PQ % (r"x^{3}+ax^{2}+bx-4", r"x^{2}-4"),
    _PQ % (r"x^{3}+ax^{2}+bx+2", r"x^{2}-1"),
]

# ── 27-bet, 74--82 ────────────────────────────────────────────
SARLAVHA[76] = "76-84. Tenglikdan $P(x)$ ko'phadni toping."
MASALALAR += [
    _PQ % (r"x^{3}+ax^{2}+bx-6", r"x^{2}-x-6"),
    r"$P(x)=x^{3}+ax^{2}+bx+84$, $Q(x)=x^{2}-x-12$.",
    r"$P(x-1)=x^{2}-2x+1$",
    r"$P(x+1)=3x^{2}-x$;",
    r"$P(x-4)=4x^{2}+x-1$",
    r"$P(2x-1)=2x^{2}-x+1$",
    r"$P(x-1)+P(x+1)=2x^{2}+2$",
    r"$P(x-1)+P(x)=2x^{2}$",
    r"$P(2x-1)+P(x)=5x^{2}-7x+2$",
]

# ── 28-bet, 83--90 ────────────────────────────────────────────
SARLAVHA[85] = ("85-95. Tenglamani ko'paytuvchilarga ajratish "
                "usuli orqali yeching.")
MASALALAR += [
    r"$P(x-1)+P(x+2)=4x^{2}+4x+22$",
    r"$P(x-1)+P(x+4)=2x^{2}+2x+15$.",
    r"$x^{3}-6x^{2}+11x-6=0$",
    r"$x^{3}-4x^{2}-7x+10=0$",
    r"$x^{3}-10x^{2}+23x-14=0$",
    r"$x^{3}-8x^{2}-11x+18=0$",
    r"$x^{3}-7x^{2}+7x+15=0$",
    r"$x^{3}+8x^{2}+17x+10=0$",
]

# ── 29-bet, 91--99 ────────────────────────────────────────────
_QOLD = (r"$P(x)$ ko'phadni $%s$ ga bo'lgandagi qoldiq $%s$ ga "
         r"teng bo'lsa, $P(x)$ ni $%s$ ga bo'lgandagi qoldiqni "
         r"toping.")
MASALALAR += [
    r"$x^{3}-9x^{2}+26x-24=0$",
    r"$x^{3}-6x^{2}-x+30=0$",
    r"$x^{3}-3x^{2}-2x+8=0$",
    r"$x^{3}-x^{2}-11x+3=0$",
    r"$2x^{3}-3x^{2}-7x+4=0$",
    _QOLD % (r"x^{2}-5x+6", r"5x-1", r"x-2"),
    _QOLD % (r"x^{2}-9", r"2x+21", r"x-3"),
    _QOLD % (r"x^{2}-x-12", r"3x-1", r"x-4"),
    r"$P(x)$ ni $x-4$ ga bo'lganda $1$; $x-2$ ga bo'lganda $-3$ "
    r"qoldiq qoladi. U holda $P(x)$ ni $x^{2}-6x+8$ ga "
    r"bo'lgandagi qoldiqni toping.",
]
IQTIDORLI = 96

# ── 30-bet, 100--106 ──────────────────────────────────────────
_IKKI = (r"$P(x)$ ni $%s$ ga bo'lganda $%s$; $%s$ ga bo'lganda "
         r"$%s$ qoldiq qoladi. U holda $P(x)$ ni $%s$ ga "
         r"bo'lgandagi qoldiqni toping.")
_OZOD = (r"$P(x)$ ko'phadning ozod hadi $%s$ ga, barcha "
         r"koeffitsiyentlari yig'indisi $%s$ ga teng bo'lsa, "
         r"$P(x)$ ni $x^{2}-x$ ga bo'lgandagi qoldiqni toping.")
MASALALAR += [
    _IKKI % (r"x-3", "4", r"x-1", "2", r"x^{2}-4x+3"),
    _IKKI % (r"x+1", "-4", r"x-2", "5", r"x^{2}-x-2"),
    _IKKI % (r"x-4", "1", r"x-5", "3", r"x^{2}-9x+20"),
    _OZOD % ("3", "5"),
    _OZOD % ("1", "-4"),
    _OZOD % ("-2", "3"),
    r"$P(x)=x^{6}+x^{5}-3x^{4}-7x^{3}+x^{2}-x+1$ ni $x^{2}-x$ "
    r"ga bo'lgandagi qoldiqni toping.",
]

# ── 31-bet, 107--110 ──────────────────────────────────────────
_QQ = (r"$%s\,P(x)=%s\,Q(x-1)$ va $Q(x)$ ning ozod hadi $%s$ ga "
       r"teng bo'lsa, $P(x)$ ning koeffitsiyentlari yig'indisini "
       r"toping.")
MASALALAR += [
    r"$P(x)=x^{7}-2x^{3}-4x^{2}+3x-2$ ko'phadni $x^{2}+x$ ga "
    r"bo'lgandagi qoldiqni toping.",
    _QQ % (r"(x+2)", r"\left(x^{2}+5\right)", "6"),
    _QQ % (r"\left(x^{2}+2\right)", r"(x+1)", "12"),
    r"$(x-5)\,Q(x-3)=(x+2)\,P(x+2)$ va $P(x)$ ni $x-2$ ga "
    r"bo'lgandagi qoldiq $-15$ ga teng bo'lsa, $Q(x)$ ni $x+3$ "
    r"ga bo'lgandagi qoldiqni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 31--32-betidagi javoblar bo'limi.
KALIT = [
    r"$n=2;\,3;\,4$", r"$n=2;\,3$", r"$n=1;\,2;\,3$",
    r"$n=2;\,3;\,4$", r"$n=125;\,126$", r"$n=3;\,4;\,6;\,12$",
    r"$6$", r"$8$", r"$8$", r"$9$",
    r"$12$", r"$-20$", r"$14$", r"$81$", r"$-64$", r"$-432$",
    r"$-2$", r"$\tfrac{1}{3}$", r"$-3\cdot6^{100}$",
    r"$-3\cdot6^{249}$",
    r"$-15$", r"$-4$", r"$16$", r"$-32$", r"$256$", r"$12$",
    r"$2$", r"$1$",
    r"$3$", r"$-23$", r"$326$", r"$-2$",
    r"$-10$", r"$-11$", r"$-39$", r"$6$",
    r"$9$", r"$15$", r"$133$", r"$8$", r"$17$", r"$6$", r"$8$",
    r"$-125$", r"$43$", r"$31$",
    r"$-7$", r"$-4$", r"$20$", r"$-5$", r"$-10$", r"$-36$",
    r"$-9$", r"$-9$", r"$-6$", r"$-69$",
    r"$12$", r"$-59$", r"$-4$", r"$-5$", r"$6$", r"$29$",
    r"$3$", r"$0$", r"$-7$", r"$-7$", r"$-56$", r"$12$",
    r"$a=1$; $b=2$", r"$a=-13$; $b=-12$",
    r"$a=-2$; $b=-5$", r"$a=1$; $b=-4$", r"$a=-2$; $b=-1$",
    r"$a=0$; $b=-7$", r"$a=-8$; $b=-5$",
    r"$x^{2}$", r"$3x^{2}-7x+4$", r"$4x^{2}+33x+67$",
    r"$\tfrac{x^{2}+x+2}{2}$", r"$x^{2}$", r"$x^{2}+x$",
    r"$x^{2}-x$", r"$2x^{2}+6$", r"$x^{2}-2x+2$",
    r"$1;\,2;\,3$", r"$5;\,1;\,-2$", r"$1;\,2;\,7$",
    r"$-2;\,1;\,9$", r"$-1;\,3;\,5$", r"$-5;\,-2;\,-1$",
    r"$4;\,2;\,3$", r"$-2;\,3;\,5$",
    r"$2$; $\tfrac{1+\sqrt{17}}{2}$; $\tfrac{1-\sqrt{17}}{2}$",
    r"$-3$; $2+\sqrt3$; $2-\sqrt3$",
    r"$\tfrac{1}{2}$; $\tfrac{1-\sqrt{17}}{2}$; "
    r"$\tfrac{1+\sqrt{17}}{2}$",
    r"$9$", r"$27$", r"$11$", r"$2x-7$",
    r"$x+1$", r"$3x-1$", r"$2x-7$", r"$2x+3$", r"$-5x+1$",
    r"$5x-2$", r"$-8x+1$", r"$6x-2$", r"$12$", r"$8$", r"$6$",
]

KICHIK: dict[int, str] = {}
KICHIK.update({n: r"\small" for n in (
    43, 44, 45, 46, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63,
    64, 65, 66, 67, 68, 69, 70, 96, 97, 98, 99, 100, 101, 102,
    103, 104, 105, 106, 107, 108, 109, 110)})

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 2-MAVZU
%%  "Ko'phadlar"
%%  (20-32-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob2_asl.py
%%
%%  96--110-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_2-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 2.\ KO'PHADLAR}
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
