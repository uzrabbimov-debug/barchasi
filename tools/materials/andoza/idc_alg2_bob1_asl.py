# -*- coding: utf-8 -*-
"""IDC "2-kitob" 1-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ikkinchi va yuqori darajali tenglamalar sistemasi", 4--18-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg2_bob1_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_1-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 1, 4, 18, 110
NOM = "Ikkinchi va yuqori darajali tenglamalar sistemasi"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()


def sis(*qatorlar: str) -> str:
    r"""Sistema: $\begin{cases}...\end{cases}$"""
    return "$\\begin{cases}" + "\\\\".join(qatorlar) + "\\end{cases}$"


def bolsa(sistema: str, savol: str) -> str:
    """«<sistema> bo'lsa, <savol>»"""
    return "%s bo'lsa, %s" % (sistema, savol)


MASALALAR: list[str] = []

# ── 4-bet, 1--9 ───────────────────────────────────────────────
SARLAVHA[1] = "1-20. Tenglamalar sistemasini yeching."
MASALALAR += [
    sis(r"x+y=6", r"xy=8"),
    sis(r"x+y=8", r"xy=15"),
    sis(r"x+y=10", r"xy=21"),
    sis(r"x-y=3", r"xy=10"),
    sis(r"x-y=-2", r"xy=24"),
    sis(r"x-y=8", r"x^{2}-y^{2}=80"),
    sis(r"x-y=-3", r"x^{2}-y^{2}=21"),
    sis(r"x-y=3", r"x^{2}-y^{2}=21"),
    sis(r"x+y=9", r"x^{2}-y^{2}=9"),
]

# ── 5-bet, 10--17 ─────────────────────────────────────────────
MASALALAR += [
    sis(r"x+y=7", r"x^{2}-y^{2}=21"),
    sis(r"x+y=6", r"x^{2}+y^{2}=20"),
    sis(r"x-y=5", r"x^{2}+y^{2}=53"),
    sis(r"x+y=2", r"x^{2}+y^{2}-2xy=16"),
    sis(r"x+y=3", r"x^{2}+y^{2}-2xy=1"),
    sis(r"x-y=6", r"x^{2}+y^{2}+2xy=16"),
    sis(r"x+y=3", r"x^{2}+xy-y^{2}=5"),
    sis(r"x-y=7", r"x^{2}-xy-y^{2}=19"),
]

# ── 6-bet, 18--25 ─────────────────────────────────────────────
MASALALAR += [
    sis(r"y=x+6", r"x^{2}+3=4y"),
    sis(r"y-3x=2", r"x^{2}=2y+3"),
    sis(r"x-2y=1", r"3x+y^{2}=10"),
    sis(r"x^{2}+xy+3=0", r"y-3x-2=0"),
    sis(r"y^{2}-x^{2}=16", r"x+y=8"),
    sis(r"\dfrac{x+3y}{y-1}-\dfrac{y-x}{2x}=2", r"y-x=4"),
    sis(r"x^{2}-xy=-1", r"y+4x=6"),
    sis(r"2x^{2}+xy-14=0", r"3x-y-3=0"),
]
SARLAVHA[21] = ("21-25. Tenglamalar sistemasining butun "
                "yechimlarini toping.")

# ── 7-bet, 26--34 ─────────────────────────────────────────────
SARLAVHA[26] = ("26-35. Tenglamalar sistemasining barcha ildizlari "
                "yig'indisini toping.")
MASALALAR += [
    sis(r"x^{2}+4y^{2}=37", r"x+y=4"),
    sis(r"x^{2}-2y^{2}=2", r"2x+y=-3"),
    sis(r"y^{2}-3x^{2}=-2", r"x+2y=1"),
    sis(r"x^{2}+2xy=-3", r"2x-y=-4"),
    sis(r"2x^{2}+3y^{2}=14", r"x+2y=5"),
    sis(r"(x-5)(y-3)=0", r"(x-8)(y+2)=0"),
    sis(r"(x-7)(y-8)=0", r"(x+3)(y-7)=0"),
    sis(r"(x-2)(x+3)(y-5)=0", r"(y-7)(y+3)(x-5)=0"),
    sis(r"\dfrac{(x-5)^{2}}{y-3}=0", r"\dfrac{(y-3)^{2}}{x-5}=0"),
]

# ── 8-bet, 35--44 ─────────────────────────────────────────────
_QIY = r"%s bo'lsa, $%s$ ning qiymatini toping."
MASALALAR += [
    sis(r"\dfrac{(x-2)(y-3)}{x-8}=0", r"\dfrac{(x-8)(y-5)}{x+7}=0"),
    r"$(x-2)^{2}+(y+5)^{2}=0$",
    r"$(3x-2)^{2}+(y-3)^{2}=0$",
    r"$(x+5)^{2}+(2y-8)^{2}=0$",
    r"$(3x-6)^{4}+(y-5)^{4}=0$",
    r"$(x+1)^{2}+(y+2)^{2}=0$",
    bolsa(sis(r"m^{2}+mn=20", r"n^{2}+mn=16"),
          r"$m+n$ va $m/n$ larning qiymatini toping."),
    bolsa(sis(r"m(m-n)=20", r"n(n-m)=-4"),
          r"$m-n$ va $m/n$ larning qiymatini toping."),
    _QIY % (sis(r"x^{2}+y^{2}=40", r"x+y=8"), r"xy"),
    _QIY % (sis(r"x^{2}+y^{2}=20", r"x-y=4"), r"xy"),
]
SARLAVHA[36] = "36-40. Tenglamani yeching."

# ── 9-bet, 45--52 ─────────────────────────────────────────────
MASALALAR += [
    _QIY % (sis(r"2x+3y=5", r"xy=1"), r"4x^{2}+9y^{2}"),
    _QIY % (sis(r"3x-y=7", r"xy=6"), r"9x^{2}+y^{2}"),
    bolsa(sis(r"25x^{2}+36y^{2}=61", r"xy=1"),
          r"$5x+6y$ va $5x-6y$ larning qiymatini toping."),
    bolsa(sis(r"16x^{2}+9y^{2}=25", r"xy=1"),
          r"$4x+3y$ va $4x-3y$ larning qiymatini toping."),
    _QIY % (sis(r"a^{3}+b^{3}=9", r"a^{2}-ab+b^{2}=3"), r"a+b"),
    _QIY % (sis(r"a^{3}-b^{3}=26", r"a-b=2"), r"a^{2}+ab+b^{2}"),
    _QIY % (sis(r"a+b+c=4", r"ab+bc+ca=2"), r"a^{2}+b^{2}+c^{2}"),
    _QIY % (sis(r"a+b+c=3", r"a^{2}+b^{2}+c^{2}=4"), r"ab+bc+ca"),
]

# ── 10-bet, 53--60 ────────────────────────────────────────────
MASALALAR += [
    _QIY % (sis(r"m^{2}(m+3n)=14", r"n^{2}(3m+n)=13"), r"m+n"),
    _QIY % (sis(r"m^{2}(m-3n)=30", r"n^{2}(n-3m)=3"), r"m-n"),
    _QIY % (sis(r"m^{3}+n^{3}=9", r"m^{2}n+n^{2}m=6"), r"m+n"),
    _QIY % (sis(r"m^{3}-n^{3}=19", r"m^{2}n-n^{2}m=6"), r"m-n"),
    _QIY % (sis(r"mn=20", r"m+n=9"), r"m^{3}+n^{3}"),
    _QIY % (sis(r"mn=30", r"m-n=1"), r"m^{3}-n^{3}"),
    _QIY % (sis(r"x^{3}-27y^{3}=10", r"x^{2}y-3xy^{2}=1"), r"x-3y"),
    _QIY % (sis(r"8x^{3}+27y^{3}=35", r"2x^{2}y+3xy^{2}=5"),
            r"2x+3y"),
]

# ── 11-bet, 61--68 ────────────────────────────────────────────
SARLAVHA[61] = ("61-70. Tenglamalar sistemasining butun "
                "yechimlarini toping.")
MASALALAR += [
    sis(r"x+y=4", r"\dfrac{1}{x}+\dfrac{1}{y}=1"),
    sis(r"xy=6", r"\dfrac{1}{x}-\dfrac{1}{y}=\dfrac{1}{6}"),
    sis(r"x+y=8", r"\dfrac{1}{x}+\dfrac{1}{y}=\dfrac{1}{2}"),
    sis(r"x+y=7", r"\dfrac{1}{x}+\dfrac{1}{y}=\dfrac{7}{12}"),
    sis(r"x-y=1",
        r"\dfrac{1}{x}-\dfrac{1}{y}=-\dfrac{1}{12}"),
    sis(r"x=y^{2}", r"y=x^{2}"),
    sis(r"x=y^{2}", r"8y=x^{2}"),
    sis(r"xy^{2}=4", r"x^{2}y=2"),
]

# ── 12-bet, 69--76 ────────────────────────────────────────────
SARLAVHA[71] = "71-90. Tenglamalar sistemasini yeching."
MASALALAR += [
    sis(r"x^{2}y^{3}=9", r"x^{3}y^{2}=27"),
    sis(r"x^{2}+y=20", r"y^{2}+x=20"),
    sis(r"x^{2}+2y=15", r"y^{2}+2x=15"),
    sis(r"x+y+xy=5", r"x^{2}+y^{2}+xy=7"),
    sis(r"x+y+xy=7", r"x^{2}+y^{2}+xy=13"),
    sis(r"\dfrac{x}{y}+x+y=7", r"\dfrac{x}{y}(x+y)=12"),
    sis(r"\dfrac{x}{y}(x+y)=20", r"\dfrac{x}{y}+x+y=9"),
    sis(r"x^{3}-y^{3}=7", r"x^{2}+xy+y^{2}=7"),
]

# ── 13-bet, 77--84 ────────────────────────────────────────────
MASALALAR += [
    sis(r"x^{3}-y^{3}=19", r"x^{2}+xy+y^{2}=19"),
    sis(r"x^{3}+y^{3}=28", r"x^{2}-xy+y^{2}=7"),
    sis(r"8x^{3}-y^{3}=7", r"4x^{2}+2xy+y^{2}=7"),
    sis(r"x^{4}+x^{2}y^{2}+y^{4}=91", r"x^{2}+xy+y^{2}=13"),
    sis(r"x^{4}+x^{2}y^{2}+y^{4}=133", r"x^{2}-xy+y^{2}=7"),
    sis(r"x-y+\dfrac{6}{x-y}=5", r"\dfrac{x}{x-y-2}=4"),
    sis(r"x-2y+\dfrac{4}{x-2y}=5", r"\dfrac{x}{x-2y-1}=2"),
    sis(r"x^{2}+xy=20", r"y^{2}+xy=5"),
]

# ── 14-bet, 85--91 ────────────────────────────────────────────
MASALALAR += [
    sis(r"x^{2}+xy=24", r"y^{2}+xy=12"),
    sis(r"\dfrac{5x-y}{x+y}+\dfrac{x+y}{5x-y}=2",
        r"x^{2}-y^{2}=-3"),
    sis(r"\dfrac{3x+2y}{x-y}+\dfrac{x-y}{3x+2y}=2{,}5",
        r"x^{2}-y^{2}=15"),
    sis(r"\dfrac{x+3y}{x-3y}+\dfrac{x-3y}{x+3y}=3\dfrac{1}{3}",
        r"x^{2}+7y=43"),
    sis(r"\dfrac{5x}{y}-\dfrac{y}{x}=4", r"xy=1"),
    sis(r"\dfrac{x}{y}+\dfrac{y}{x}=2{,}5", r"x^{2}+y^{2}=5"),
    r"Ikkita sonning yig'indisi $12$ ga, ko'paytmasi $35$ ga "
    r"teng. Bu sonlarni toping.",
]

# ── 15-bet, 92--101 ───────────────────────────────────────────
_KVAD = (r"Ikkita musbat sonning ko'paytmasi $%s$ ga, "
         r"kvadratlarining yig'indisi $%s$ ga teng. Bu sonlarni "
         r"toping.")
_DIAG = (r"Diagonali $%s$ ga, %s $%s$ ga teng bo'lgan to'g'ri "
         r"to'rtburchakning %sni toping.")
MASALALAR += [
    r"Ikkita sonning ayirmasi $5$ ga, ko'paytmasi $24$ ga teng. "
    r"Bu sonlarni toping.",
    r"Ikki sonning ayirmasi $8$ ga, ko'paytmasi $48$ ga teng. "
    r"Bu sonlarni toping.",
    _KVAD % ("21", "58"),
    _KVAD % ("18", "45"),
    _KVAD % ("24", "73"),
    _DIAG % (r"\sqrt{13}", "yuzi", "6", "perimetri"),
    _DIAG % (r"\sqrt{74}", "perimetri", "24", "yuzi"),
    _DIAG % (r"2\sqrt{41}", "yuzi", "80", "perimetri"),
    _DIAG % (r"2\sqrt{13}", "perimetri", "20", "yuzi"),
    r"$x^{2}-2x+y^{2}-6y+10=0$",
]
SARLAVHA[101] = "101-103. Tenglamani yeching."
IQTIDORLI = 101

# ── 16-bet, 102--110 ──────────────────────────────────────────
SARLAVHA[104] = "104-109. Tenglamalar sistemasini yeching."
MASALALAR += [
    r"$2x^{2}+y^{2}-2xy-6x+9=0$",
    r"$2x^{2}+4y^{2}+4xy-12x-16y+20=0$",
    sis(r"x^{2}+4=4y", r"y^{2}+4=4z", r"z^{2}+4=4x"),
    sis(r"x^{2}+9=6y", r"y^{2}+9=6z", r"z^{2}+9=6x"),
    sis(r"x+y=4", r"xy-z^{2}=4"),
    sis(r"x+y=6", r"xy-z^{2}=9"),
    sis(r"x^{3}-y=24", r"y^{3}-z=24", r"z^{3}-x=24"),
    sis(r"x^{3}-2y=4", r"y^{3}-2z=4", r"z^{3}-2x=4"),
    sis(r"x+\dfrac{1}{y}=4", r"y+\dfrac{1}{z}=1",
        r"z+\dfrac{1}{t}=4", r"t+\dfrac{1}{x}=1")
    + r" tenglamalar sistemasini musbat sonlarda yeching.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 17--18-betidagi javoblar bo'limi.
KALIT = [
    r"$(2;4)$, $(4;2)$", r"$(3;5)$, $(5;3)$", r"$(3;7)$, $(7;3)$",
    r"$(5;2)$, $(-2;-5)$", r"$(4;6)$, $(-6;-4)$", r"$(9;1)$",
    r"$(-5;-2)$", r"$(5;2)$", r"$(5;4)$", r"$(5;2)$",
    r"$(2;4)$, $(4;2)$", r"$(7;2)$, $(-2;-7)$",
    r"$(3;-1)$, $(-1;3)$", r"$(2;1)$, $(1;2)$",
    r"$(5;-1)$, $(1;-5)$", r"$(7;-4)$, $(2;1)$",
    r"$(4;-3)$, $(17;10)$", r"$(-3;3)$, $(7;13)$",
    r"$(-1;-1)$, $(7;23)$", r"$(-13;-7)$, $(3;1)$",
    r"$\varnothing$", r"$(3;5)$", r"$(1;5)$", r"$(1;2)$",
    r"$(2;3)$",
    r"$8$", r"$-\tfrac{18}{7}$", r"$\tfrac{10}{11}$",
    r"$\tfrac{16}{5}$", r"$\tfrac{70}{11}$", r"$14$", r"$19$",
    r"$16$", r"$\varnothing$", r"$7$",
    r"$(2;-5)$", r"$\left(\tfrac{2}{3};3\right)$", r"$(-5;4)$",
    r"$(2;5)$", r"$(-1;-2)$",
    r"$\pm6$; $\tfrac{5}{4}$", r"$\pm4$; $5$", r"$12$", r"$2$",
    r"$13$", r"$85$", r"$\pm11$; $\pm1$", r"$\pm7$; $\pm1$",
    r"$3$", r"$13$", r"$12$", r"$2{,}5$",
    r"$3$", r"$3$", r"$3$", r"$1$", r"$189$", r"$91$", r"$1$",
    r"$5$",
    r"$(2;2)$", r"$(-3;-2)$, $(2;3)$", r"$(4;4)$",
    r"$(3;4)$, $(4;3)$", r"$(-3;-4)$, $(4;3)$",
    r"$(0;0)$, $(1;1)$", r"$(0;0)$, $(4;2)$", r"$(1;2)$",
    r"$(3;1)$", r"$(4;4)$, $(-5;-5)$",
    r"$(3;3)$, $(-5;-5)$, $(1-2\sqrt3;\,1+2\sqrt3)$, "
    r"$(1+2\sqrt3;\,1-2\sqrt3)$",
    r"$(2;1)$, $(1;2)$", r"$(1;3)$, $(3;1)$",
    r"$(3;1)$, $\left(\tfrac{12}{5};\tfrac{3}{5}\right)$",
    r"$(4;1)$, $\left(\tfrac{10}{3};\tfrac{2}{3}\right)$",
    r"$(2;1)$, $(-1;-2)$", r"$(-2;-3)$, $(3;2)$",
    r"$(1;3)$, $(3;1)$",
    r"$(1;1)$, $\left(-\tfrac{1}{2};-2\right)$",
    r"$(3;1)$, $(1;3)$, $(-3;-1)$, $(-1;-3)$",
    r"$(2;3)$, $(3;2)$, $(-2;-3)$, $(-3;-2)$",
    r"$(4;1)$", r"$(6;1)$", r"$(-4;-1)$, $(4;1)$",
    r"$(-4;-2)$, $(4;2)$", r"$(1;2)$, $(-1;-2)$",
    r"$(4;1)$, $(-4;-1)$, $(-4;1)$, $(4;-1)$",
    r"$(6;1)$, $(-6;1)$, "
    r"$\left(\tfrac{43}{6};-\tfrac{43}{36}\right)$, "
    r"$\left(-\tfrac{43}{6};-\tfrac{43}{36}\right)$",
    r"$(-1;-1)$, $(1;1)$",
    r"$(1;2)$, $(2;1)$, $(-1;-2)$, $(-2;-1)$",
    r"$(5;7)$, $(7;5)$", r"$(8;3)$, $(-3;-8)$",
    r"$(-4;-12)$, $(12;4)$", r"$(7;3)$, $(3;7)$",
    r"$(3;6)$, $(6;3)$", r"$(3;8)$, $(8;3)$",
    r"$10$", r"$35$", r"$36$", r"$24$",
    r"$(1;3)$", r"$(3;3)$", r"$(2;1)$",
    r"$(2;2;2)$", r"$(3;3;3)$", r"$(2;2;0)$", r"$(3;3;0)$",
    r"$(3;3;3)$", r"$(2;2;2)$",
    r"$\left(2;\tfrac{1}{2};2;\tfrac{1}{2}\right)$",
]

KICHIK: dict[int, str] = {}
KICHIK.update({n: r"\small" for n in (41, 42, 47, 48, 51, 52, 53,
                                      54, 55, 56, 57, 58, 59, 60,
                                      88, 94, 95, 96, 97, 98, 99,
                                      100, 103, 110)})

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 1-MAVZU
%%  "Ikkinchi va yuqori darajali tenglamalar sistemasi"
%%  (4-18-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob1_asl.py
%%
%%  101--110-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_1-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize
              1.\ IKKINCHI VA YUQORI DARAJALI TENGLAMALAR SISTEMASI}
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
