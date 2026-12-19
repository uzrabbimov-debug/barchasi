# -*- coding: utf-8 -*-
"""IDC "1-kitob" 22-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Chiziqli tenglamalar sistemasi", 258--269-bet, 102 masala.
Javob kaliti kitobning 268--269-betlaridan ko'chirilgan.

Mavzuda chizma yo'q.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 25.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi,
formula taxmin qilinmaydi. Shubhali joy `SHUBHALI` ro'yxatiga
yoziladi va masala canonicalga kirmaydi.

    python tools/materials/andoza/idc_alg_bob22_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_22-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 22, 258, 269, 102
NOM = "Chiziqli tenglamalar sistemasi"

# Kitobdagi guruh sarlavhalari: {birinchi masala raqami: matn}.
SARLAVHA = {
    1: "1-45. Tenglamalar sistemasini yeching.",
    51: "51-65. Ayniyatlardan noma'lum koeffitsiyentlarni toping.",
}

# Sharti manbada noaniq bo'lgan masalalar (bo'sh -- hammasi aniq).
SHUBHALI: list[int] = []


def sis(*qatorlar: str) -> str:
    r"""Tenglamalar sistemasi -- `cases` bloki."""
    return "$\\begin{cases}" + "\\\\".join(qatorlar) + "\\end{cases}$"


def juftlik(nuqta: str, *qatorlar: str) -> str:
    """«a va b ning qanday qiymatlarida (x;y) ... yechimi bo'ladi?»"""
    return ("$a$ va $b$ ning qanday qiymatlarida $%s$ sonlar juftligi "
            "%s tenglamalar sistemasining yechimi bo'ladi?"
            % (nuqta, sis(*qatorlar)))


# Masalalar KITOB TARTIBIDA. Ro'yxat indeksi + 1 = kitobdagi raqam.
MASALALAR: list[str] = [
    # ── 258-bet, 1--14 ────────────────────────────────────────
    sis(r"y=2x+5", r"y=3x+2"),
    sis(r"y=-2x+4", r"y=x-2"),
    sis(r"y=3x-5", r"y=-x+7"),
    sis(r"y=4x+3", r"y=-2x-3"),
    sis(r"y=5x+2", r"y=6x-8"),
    sis(r"y=6x-9", r"y=2x-1"),
    sis(r"y=3x-1", r"3x+y=5"),
    sis(r"y=2x-5", r"3x-2y=7"),
    sis(r"y=2x-6", r"x+3y=-4"),
    sis(r"y=4x-1", r"6x-y=2"),
    sis(r"x+y=5", r"y-x=3"),
    sis(r"x-y=8", r"3x-4y=3"),
    sis(r"3x-2y=21", r"y+2x=7"),
    sis(r"4x+y=2", r"2y-3x=4"),
    # ── 259-bet, 15--25 ───────────────────────────────────────
    sis(r"2x+11y=-2", r"x-3y=-1"),
    sis(r"3x-y=2", r"2x+3y=5"),
    sis(r"3x+y=-2", r"2x+3y=1"),
    sis(r"5x-y=9", r"2x+3y=7"),
    sis(r"2x+3y=5", r"5x-3y=2"),
    sis(r"4x-5y=7", r"2x+5y=11"),
    sis(r"7x+2y=16", r"3x+2y=8"),
    sis(r"-7x+4y=4", r"10x-8y=-24"),
    sis(r"3x-5y=2", r"6x-8y=8"),
    sis(r"6x-5y=4", r"4x-7y=10"),
    sis(r"8x+12y=-32", r"3x-8y=13"),
    # ── 260-bet, 26--35 ───────────────────────────────────────
    sis(r"x-2y+3(x-y)=3", r"3x-2(x-y)=4"),
    sis(r"2(x+y)-3(x-y)=3", r"3(x+2y)-(x+y)=9"),
    sis(r"x+2=3(x+y)", r"y+2=2(x+y)"),
    sis(r"\dfrac{x+2y}{4}-\dfrac{3y+x}{2}=1",
        r"\dfrac{x+3y}{2}-\dfrac{3x+2}{4}=-2"),
    sis(r"\dfrac{x+4y}{2}+\dfrac{2x+3y}{3}=\dfrac{1}{6}", r"x+2y=-3"),
    sis(r"\dfrac{x-1}{2}+\dfrac{y+1}{3}=2",
        r"\dfrac{2x-3}{6}-\dfrac{3y-4}{4}=0"),
    sis(r"\dfrac{x+y-3}{3}=3", r"\dfrac{x-y+4}{4}=\dfrac{5}{4}"),
    sis(r"\dfrac{2x-1}{5}+\dfrac{y+3}{2}=3",
        r"\dfrac{x+y}{x+2y}=\dfrac{4}{5}"),
    sis(r"\dfrac{2x-y}{6}=\dfrac{4}{3}", r"\dfrac{x+2y}{2x+y}=\dfrac{5}{7}"),
    sis(r"\dfrac{3x+4}{2y+x+1}=\dfrac{4}{3}",
        r"\dfrac{2x+3y+2}{4y+x+2}=\dfrac{5}{6}"),
    # ── 261-bet, 36--44 ───────────────────────────────────────
    sis(r"x^{2}-y^{2}=5", r"x+y=1"),
    sis(r"x^{2}=y^{2}-3", r"x+y=3"),
    sis(r"x^{2}-y^{2}=20", r"x-y=4"),
    sis(r"x^{2}-4y^{2}=24", r"x+2y=6"),
    sis(r"9x^{2}-y^{2}=77", r"3x+y=11"),
    sis(r"x+y+z=6", r"x+y-z=0", r"2x+y+3z=13"),
    sis(r"x-2y+3z=4", r"2x-y+z=-1", r"4x+y+z=1"),
    sis(r"x+2y-3z=2", r"2x+y+z=5", r"4x+y+3z=9"),
    sis(r"3x-y+z=-2", r"4x+3y+z=1", r"4x+5y+z=3"),
    # ── 262-bet, 45--53 ───────────────────────────────────────
    sis(r"2x+4y-z=16", r"x+y-z=2", r"3x-4y+z=-1"),
    juftlik("(1;-1)", r"2ax+3by=5", r"2bx-3ay=1"),
    juftlik("(1;-1)", r"ax+by=5", r"3ax-2by=10"),
    ("$a$ va $b$ sonlari uchun $(3;2)$ sonlar juftligi "
     + sis(r"ax+by=13", r"3ax-2by=19")
     + " tenglamalar sistemasining yechimi bo'lsa, $a+b$ ning "
       "qiymatini toping."),
    juftlik("(1;2)", r"5ax+2by=13", r"ax+2by=9"),
    juftlik("(5;1)", r"2ax-3by=14", r"4ax-5by=30"),
    r"$2x+1=Ax+B$",
    r"$Ax+5=4x+B$",
    r"$A\,(x-2)+4=3x+B$",
]

# ── 263-bet, 54--62 ───────────────────────────────────────────
MASALALAR += [
    r"$5x+4=A\,(x-1)+B\,(x+2)$",
    r"$7x-8=A\,(2x-3)+B\,(x+1)$",
    r"$8x+14=A\,(4x+2)+B\,(3x-2)$",
    r"$5x^{2}-6=A(x+1)(x-1)+B$",
    r"$3x^{2}+5x=Ax(x+1)+Bx(x-1)$",
    r"$\dfrac{3}{x^{2}-4x-5}=\dfrac{A}{x+1}+\dfrac{B}{x-5}$",
    r"$\dfrac{3x+2}{x^{2}-7x+12}=\dfrac{A}{x-4}+\dfrac{B}{x-3}$",
    r"$\dfrac{3x-2}{x^{2}-6x+8}=\dfrac{A}{x-2}+\dfrac{B}{x-4}$",
    r"$\dfrac{a}{x+1}+\dfrac{b}{(x+1)^{2}}+\dfrac{c}{x-1}"
    r"=\dfrac{x^{2}+5x+6}{(x+1)^{2}(x-1)}$",
    # ── 264-bet, 63--71 ───────────────────────────────────────
    r"$\dfrac{2x-3}{x\,(x+2)\,(x-3)}=\dfrac{a}{x}+\dfrac{b}{x+2}"
    r"+\dfrac{c}{x-3}$",
    r"$\dfrac{2x^{2}-5x+5}{(x-2)(x-1)(x+1)}=\dfrac{a}{x-2}"
    r"+\dfrac{b}{x-1}+\dfrac{c}{x+1}$",
    r"$\dfrac{5x+2}{(x^{2}+1)\,(x+1)}=\dfrac{a}{x+1}+\dfrac{bx+c}{x^{2}+1}$",
    sis(r"-5x+6y=-4", r"5x-6y=9"),
    sis(r"3x-4y=7", r"6x-8y=14"),
    sis(r"3x+2y=17", r"6x+4y=8"),
    sis(r"4x+12y=16", r"3x+9y=12"),
    sis(r"8x-4y=15", r"6x-3y=14"),
    sis(r"3x-5y=81", r"ax+6y=100"),
]

SARLAVHA[66] = "66-70. Tenglamalar sistemasi nechta yechimga ega ekanligini aniqlang."
SARLAVHA[71] = ("71-75. $a$ parametrning qanday qiymatlarida tenglamalar "
                "sistemasi yechimga ega bo'lmaydi?")

# ── 265-bet, 72--80 ───────────────────────────────────────────
MASALALAR += [
    sis(r"6x-y=8", r"3ax+(a-3)\,y=9"),
    sis(r"ax+3y=7", r"4x-6y=5"),
    sis(r"(a-1)\,x+4y-6=0", r"2x+(a+1)\,y+3=0"),
    sis(r"(a+3)\,x+2y-1=0", r"(2a-1)\,x-y+2=0"),
    sis(r"ax-4y=9", r"6x+by=18"),
    sis(r"(a+2)\,x-by=6", r"4x+(b-2)\,y=3"),
    sis(r"(a-2)\,x-(b-1)\,y+2=0", r"ax+(b-2)\,y+3=0"),
    sis(r"ax-2y+6=0", r"3x+(b-1)\,y-2=0"),
    sis(r"(a+3)\,x+(b-1)y+4=0", r"(2a-1)\,x+(b-4)y+1=0"),
    # ── 266-bet, 81--88 ───────────────────────────────────────
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{6}{x}+\dfrac{2}{y}=3", r"\dfrac{9}{x}-\dfrac{2}{y}=2"),
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{6}{x}+\dfrac{4}{y}=5", r"\dfrac{8}{x}-\dfrac{2}{y}=3"),
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{7}{x+y}-\dfrac{6}{x-y}=-1",
          r"\dfrac{1}{x+y}+\dfrac{1}{x-y}=\dfrac{10}{21}"),
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{7}{2x+y}+\dfrac{9}{3x-y}=4",
          r"\dfrac{14}{2x+y}-\dfrac{3}{3x-y}=1"),
    "Agar " + sis(r"x+2y=11", r"y+2z=21", r"z+2x=31")
    + " bo'lsa, $x+y+z$ ning qiymatini toping.",
    "Agar " + sis(r"2x+3y=25", r"2y+3z=18", r"2z+3x=6")
    + " bo'lsa, $x+y+z$ ning qiymatini toping.",
    "Agar " + sis(r"a^{2}b=9", r"b^{2}c=3", r"c^{2}a=1")
    + " bo'lsa, $abc$ ning qiymatini toping.",
    "Agar " + sis(r"a^{2}b=6", r"b^{2}c=9", r"c^{2}a=4")
    + " bo'lsa, $abc$ ning qiymatini toping.",
]

SARLAVHA[76] = ("76-80. $a$ va $b$ ning qanday qiymatlarida tenglamalar "
                "sistemasi cheksiz ko'p yechimga ega bo'ladi?")

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (266-bet).
IQTIDORLI = 85

# ── 267-bet, 89--96 ───────────────────────────────────────────
MASALALAR += [
    "Agar $a,b,c$ musbat sonlar uchun "
    + sis(r"\dfrac{ab}{c}=2", r"\dfrac{bc}{a}=18", r"\dfrac{ca}{b}=8")
    + " tengliklar o'rinli bo'lsa, $a+b-c$ ning qiymatini toping.",
    "Agar $a,b,c$ musbat sonlar uchun "
    + sis(r"\dfrac{ab}{c}=3", r"\dfrac{bc}{a}=12", r"\dfrac{ca}{b}=27")
    + " tengliklar o'rinli bo'lsa, $a+b-c$ ning qiymatini toping.",
    sis(r"x-4y=\dfrac{21}{x}", r"9y-2x=\dfrac{15}{y}")
    + " bo'lsa, $|x-3y|$ ning qiymatini toping.",
    sis(r"x-5y=\dfrac{6}{x}", r"16y-3x=\dfrac{19}{y}")
    + " bo'lsa, $|x-4y|$ ning qiymatini toping.",
    r"Agar $m-n=(y-3)^{2}$ va $n-m=(x-2y-1)^{2}$ bo'lsa, "
    r"$x+2y$ ning qiymatini toping.",
    r"Agar $m-n=(x+2y-5)^{2}$ va $n-m=(3y-2x-4)^{2}$ bo'lsa, "
    r"$x-y$ ning qiymatini toping.",
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{ab}{2a+b}=\dfrac{1}{2}", r"\dfrac{bc}{2b+c}=\dfrac{6}{7}",
          r"\dfrac{ca}{2c+a}=\dfrac{3}{7}"),
    "Tenglamalar sistemasini yeching: "
    + sis(r"\dfrac{ab}{2a+b}=\dfrac{6}{7}", r"\dfrac{bc}{2b+c}=\dfrac{6}{5}",
          r"\dfrac{ca}{2c+a}=\dfrac{4}{5}"),
]


# ── 268-bet, 97--102 ──────────────────────────────────────────
MASALALAR += [
    "Tenglamalar sistemasini yeching: "
    + sis(r"x_{1}+x_{2}+x_{3}=6", r"x_{2}+x_{3}+x_{4}=9",
          r"x_{3}+x_{4}+x_{5}=12", r"x_{4}+x_{5}+x_{1}=10",
          r"x_{5}+x_{1}+x_{2}=8"),
    "Tenglamalar sistemasini yeching: "
    + sis(r"x_{1}+x_{2}+x_{3}=9", r"x_{2}+x_{3}+x_{4}=12",
          r"x_{3}+x_{4}+x_{5}=15", r"x_{4}+x_{5}+x_{1}=13",
          r"x_{5}+x_{1}+x_{2}=11"),
    r"Agar $\dfrac{2a}{a+b}=x$ va $\dfrac{b}{a+b}=x-5$ bo'lsa, "
    r"$x$ ning qiymatini toping.",
    r"Agar $\dfrac{3a}{a+b}=x$ va $\dfrac{b}{a+b}=x-7$ bo'lsa, "
    r"$x$ ning qiymatini toping.",
    r"$\dfrac{1}{x}+\dfrac{1}{y}=\dfrac{1}{11}$ tenglamani butun "
    r"sonlarda yeching.",
    r"$\dfrac{1}{x}+\dfrac{1}{y}=\dfrac{1}{7}$ tenglamani butun "
    r"sonlarda yeching.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 268--269-betlaridagi JAVOBLAR bo'limi.
KALIT = [
    r"$(3;11)$", r"$(2;0)$", r"$(3;4)$", r"$(-1;-1)$", r"$(10;52)$",
    r"$(2;3)$", r"$(1;2)$", r"$(3;1)$", r"$(2;-2)$", r"$(0{,}5;1)$",
    r"$(1;4)$", r"$(29;21)$", r"$(5;-3)$", r"$(0;2)$", r"$(-1;0)$",
    r"$(1;1)$", r"$(-1;1)$", r"$(2;1)$", r"$(1;1)$", r"$(3;1)$",
    r"$(2;1)$", r"$(4;8)$", r"$(4;2)$", r"$(-1;-2)$", r"$(-1;-2)$",
    r"$(2;1)$", r"$(2;1)$", r"$(1;0)$", r"$(0;-1)$",
    r"$\left(-14;\dfrac{11}{2}\right)$", r"$(3;2)$",
    r"$\left(\dfrac{13}{2};\dfrac{11}{2}\right)$", r"$(3;1)$",
    r"$\left(\dfrac{24}{5};\dfrac{8}{5}\right)$", r"$(0;1)$",
    r"$(3;-2)$", r"$(1;2)$",
    r"$\left(\dfrac{9}{2};\dfrac{1}{2}\right)$",
    r"$\left(5;\dfrac{1}{2}\right)$", r"$(3;2)$",
    r"$(1;2;3)$", r"$(-1;2;3)$", r"$(1;2;1)$", r"$(-1;1;2)$",
    r"$\left(3;\dfrac{11}{3};\dfrac{14}{3}\right)$",
    r"$a=1;\ b=-1$", r"$a=4;\ b=-1$", r"$5$", r"$a=1;\ b=2$",
    r"$a=2;\ b=2$",
    r"$A=2;\ B=1$", r"$A=4;\ B=5$", r"$A=3;\ B=-2$", r"$A=2;\ B=3$",
    r"$A=3;\ B=1$",
    r"$A=\dfrac{29}{7};\ B=-\dfrac{20}{7}$", r"$A=5;\ B=-1$",
    r"$A=4;\ B=-1$", r"$A=-\dfrac{1}{2};\ B=\dfrac{1}{2}$",
    r"$A=14;\ B=-11$", r"$A=-2;\ B=5$",
    r"$a=-2;\ b=-1;\ c=3$",
    r"$a=\dfrac{1}{2};\ b=-\dfrac{7}{10};\ c=\dfrac{1}{5}$",
    r"$a=1;\ b=-1;\ c=2$",
    r"$a=-\dfrac{3}{2};\ b=\dfrac{3}{2};\ c=\dfrac{7}{2}$",
    r"$\varnothing$", r"Cheksiz ko'p yechim", r"$\varnothing$",
    r"Cheksiz ko'p yechim", r"$\varnothing$",
    r"$a=-\dfrac{18}{5}$", r"$a=2$", r"$a=-2$", r"$a=3$",
    r"$a=-\dfrac{1}{5}$",
    r"$a=3;\ b=-8$", r"$a=6;\ b=\dfrac{4}{3}$",
    r"$a=6;\ b=\dfrac{7}{5}$", r"$a=-9;\ b=\dfrac{5}{3}$",
    r"$a=1;\ b=5$",
    r"$(3;2)$", r"$(2;2)$", r"$(5;2)$", r"$(2;3)$",
    r"$21$", r"$\dfrac{49}{5}$", r"$3$", r"$6$",
    r"$-2$", r"$-3$", r"$6$", r"$5$", r"$13$", r"$-1$",
    r"$a=1;\ b=2;\ c=3$", r"$a=2;\ b=3;\ c=4$",
    r"$(1;2;3;4;5)$", r"$(2;3;4;5;6)$", r"$4$", r"$6$",
    r"$(-110;10),\ (10;-110),\ (12;132),\ (132;12),\ (22;22)$",
    r"$(-42;6),\ (6;-42),\ (8;56),\ (56;8),\ (14;14)$",
]

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 22-MAVZU
%%  "Chiziqli tenglamalar sistemasi"
%%  (258-269-betlar, 102 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob22_asl.py
%%
%%  85--102-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_22-mavzu_asl.tex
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
              22.\ CHIZIQLI TENGLAMALAR SISTEMASI}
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
    62: r"\small", 63: r"\small", 64: r"\small", 65: r"\small",
    83: r"\small", 84: r"\small", 95: r"\small", 96: r"\small",
    97: r"\small", 98: r"\small",
}


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s, ortiq: %s"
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
