# -*- coding: utf-8 -*-
"""IDC "1-kitob" 16-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Qisqa ko'paytirish formulalari (2-qism)", 177--187-bet,
115 masala. Javob kaliti kitobning 186--187-betlaridan AYNAN
ko'chirilgan.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob16_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_16-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 16, 177, 187, 115
NOM = "Qisqa ko'paytirish formulalari (2-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (185-bet).
IQTIDORLI = 106


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-20. Soddalashtiring. -------------------------------------
KUB = [
    "(m+n)^{3}",
    "(a+4)^{3}",
    "(a-6)^{3}",
    "(x+2y)^{3}",
    "(3a+2)^{3}",
    "(2x-3)^{3}",
    r"\left(a^{2}-b^{2}\right)^{3}",
    r"\left(a^{2}+2b\right)^{3}",
    r"\left(3a-2b^{2}\right)^{3}",
    r"\left(a^{3}+3\right)^{3}",
    r"\left(xy-x^{2}\right)^{3}",
    r"\left(2xy^{2}+yx^{2}\right)^{3}",
    "(ab-3bc)^{3}",
    "(2+3ab)^{3}",
    "(0,1+b)^{3}",
    r"\left(\tfrac{a}{2}-4\right)^{3}",
    r"\left(a^{2}+\tfrac{1}{a}\right)^{3}",
    r"\left(x+\tfrac{2}{x}\right)^{3}",
    r"\left(a^{n}+b^{m}\right)^{3}",
    r"\left(x^{n}+y^{2m}\right)^{3}",
]

# --- 21-25. * o'rniga kerakli ifodalarni yozing. ----------------
YULDUZ = [
    r"(a-*)^{3}=*-12a^{2}+48a-64",
    r"(a+*)^{3}=*+3a^{2}b+3a*+b^{3}",
    r"\left(a^{2}+*\right)^{3}=*+*+3a^{2}b^{4}+b^{6}",
    r"(*+m)^{3}=n^{6}+3n^{4}m+*+m^{3}",
    r"(*+*)^{3}=k^{3}+3k^{2}m^{2}+3km^{4}+*",
]

# --- 26-30. Yig'indi yoki ayirmaning kubiga keltiring. ----------
KUBGA = [
    "a^{3}+12a^{2}+48a+64",
    "a^{3}-21a^{2}+147a-343",
    "a^{3}+9a^{2}+27a+27",
    "a^{3}-6a^{2}b+12ab^{2}-8b^{3}",
    "27a^{3}+54a^{2}b+36ab^{2}+8b^{3}",
]

# --- 31-50. Ko'phad ko'rinishida yozing. ------------------------
KOPHAD = [
    r"(u+v)\left(u^{2}-uv+v^{2}\right)",
    r"(a+5)\left(a^{2}-5a+25\right)",
    r"(2a+3b)\left(4a^{2}-6ab+9b^{2}\right)",
    r"\left(\tfrac{1}{4}+a\right)"
    r"\left(\tfrac{1}{16}-\tfrac{1}{4}a+a^{2}\right)",
    r"\left(\tfrac{a}{2}+2b\right)"
    r"\left(\tfrac{a^{2}}{4}-ab+4b^{2}\right)",
    r"\left(a^{3}+a\right)\left(a^{6}-a^{4}+a^{2}\right)",
    r"\left(0,2+b^{2}\right)\left(0,04-0,2b^{2}+b^{4}\right)",
    r"(0,5a+0,2b)\left(0,25a^{2}-0,1ab+0,04b^{2}\right)",
    r"\left(a^{n}+b^{m}\right)"
    r"\left(a^{2n}-a^{n}b^{m}+b^{2m}\right)",
    r"\left(a^{n}+a^{3}\right)"
    r"\left(a^{2n}-a^{n+3}+a^{6}\right)",
    r"(p-q)\left(p^{2}+pq+q^{2}\right)",
    r"(a-3)\left(a^{2}+3a+9\right)",
    r"(b-4)\left(b^{2}+4b+16\right)",
    r"\left(3+a^{2}\right)\left(9+a^{4}-3a^{2}\right)",
    r"(0,1-a)\left(a^{2}+\tfrac{1}{100}+\tfrac{a}{10}\right)",
    "(a-1)^{3}-(a+1)^{3}+6a^{2}",
    r"(x+2)^{3}-(x+2)\left(x^{2}-2x+4\right)-6(x+1)^{2}",
    "(x-2)^{3}+(x+2)^{3}-2x^{3}",
    "(a+2)^{2}+2a(a+1)-(a+1)^{3}-3a",
    r"(a-1)^{3}+3(a+1)^{2}-(a+2)\left(a^{2}-2a+4\right)",
    "(a+2)^{3}+(a-3)^{3}-2a(a-1)^{2}-36a",
    "a(a-3)^{2}-(a-2)^{3}+3(a+5)",
    "(x-3)^{3}-x(x-1)^{2}",
    r"\left(y^{2}-1\right)\left(y^{4}+y^{2}+1\right)"
    r"-\left(y^{3}-1\right)^{2}",
    r"(x-3)^{3}-(x-3)\left(x^{2}+3x+9\right)+9\left(x^{2}-6\right)",
]

# --- 56-105. Shartli qiymat masalalari. -------------------------
MATN = [
    r"Agar $x+2y=9$ va $x-2y=2$ bo'lsa, $x^{2}-4y^{2}$ ni toping.",
    r"Agar $x-3y=7$ va $x+3y=3$ bo'lsa, $x^{2}-9y^{2}$ ni toping.",
    r"Agar $2x+3y=8$ va $2x-3y=12$ bo'lsa, $4x^{2}-9y^{2}$ ni "
    r"toping.",
    r"Agar $x-2y=4$ va $x^{2}-4y^{2}=20$ bo'lsa, $x+2y$ ni toping.",
    r"Agar $3x+y=8$ va $9x^{2}-y^{2}=72$ bo'lsa, $3x-y$ ni toping.",
    r"Agar $\left(x^{2}-y^{n}\right)\left(x^{2}+y^{n}\right)"
    r"=x^{m}-y^{8}$ bo'lsa, $m+n$ ni toping.",
    r"Agar $\left(x^{3}-y^{n}\right)\left(x^{3}+y^{n}\right)"
    r"=x^{m}-y^{8}$ bo'lsa, $mn$ ni toping.",
    r"Agar $\left(2x^{2}+y^{m}\right)\left(2x^{2}-y^{m}\right)"
    r"=4x^{n}-y^{10}$ bo'lsa, $\dfrac{m+n}{m-n}$ ni toping.",
    r"Agar $a^{2}+b^{2}=9$ va $ab=3$ bo'lsa, $(a+b)^{2}$ ning "
    r"qiymatini toping.",
    r"Agar $a^{2}+4b^{2}=20$ va $ab=2$ bo'lsa, $(a+2b)^{2}$ ning "
    r"qiymatini toping.",
    r"Agar $4a^{2}+9b^{2}=15$ va $ab=1$ bo'lsa, $(2a+3b)^{2}$ ning "
    r"qiymatini toping.",
    r"$x-3y=12$ va $xy=6$ bo'lsa, $x^{2}+9y^{2}$ ning qiymatini "
    r"toping.",
    r"$2x+3y=10$ va $xy=5$ bo'lsa, $4x^{2}+9y^{2}$ ning qiymatini "
    r"toping.",
    r"Agar $x^{2}+\dfrac{9}{x^{2}}=10$ bo'lsa, "
    r"$\left(x+\dfrac{3}{x}\right)^{2}$ ning qiymatini toping.",
    r"Agar $a^{2}+\dfrac{4}{a^{2}}=6$ bo'lsa, "
    r"$\left(a+\dfrac{2}{a}\right)^{2}$ ning qiymatini toping.",
    r"Agar $4a^{2}+\dfrac{9}{a^{2}}=9$ bo'lsa, "
    r"$\left(2a+\dfrac{3}{a}\right)^{2}$ ning qiymatini toping.",
    r"Agar $x+y=10$ va $xy=17$ bo'lsa, $x^{2}+y^{2}$ ning qiymatini "
    r"toping.",
    r"Agar $x+y=9$ va $xy=10$ bo'lsa, $x^{2}+y^{2}$ ning qiymatini "
    r"toping.",
    r"Agar $x-y=7$ va $xy=9$ bo'lsa, $x^{2}+y^{2}$ ning qiymatini "
    r"toping.",
    r"Agar $x-y=6$ va $xy=12$ bo'lsa, $x^{2}+y^{2}$ ning qiymatini "
    r"toping.",
    r"Agar $x+\dfrac{1}{x}=3$ bo'lsa, $x^{2}+\dfrac{1}{x^{2}}$ ning "
    r"qiymatini toping.",
    r"Agar $x+\dfrac{3}{x}=7$ bo'lsa, $x^{2}+\dfrac{9}{x^{2}}$ ning "
    r"qiymatini toping.",
    r"Agar $x-\dfrac{2}{x}=5$ bo'lsa, $x^{2}+\dfrac{4}{x^{2}}$ ning "
    r"qiymatini toping.",
    r"Agar $x^{2}+\dfrac{4}{x^{2}}=8$ bo'lsa, "
    r"$x^{4}+\dfrac{16}{x^{4}}$ ning qiymatini toping.",
    r"Agar $x-\dfrac{5}{x}=4$ bo'lsa, $\dfrac{x^{4}+25}{x^{2}}$ "
    r"ning qiymatini toping.",
    r"Agar $x-\dfrac{7}{x}=5$ bo'lsa, $\dfrac{x^{4}+49}{x^{2}}$ "
    r"ning qiymatini toping.",
    r"Agar $x+\dfrac{3}{x}=6$ bo'lsa, $\dfrac{x^{4}+9}{x^{2}}$ "
    r"ning qiymatini toping.",
    r"Agar $x+\dfrac{1}{x}=2$ bo'lsa, $\dfrac{x^{4}+1}{2x^{2}}$ "
    r"ning qiymatini toping.",
    r"Agar $x+\dfrac{1}{x}=3$ bo'lsa, $x^{3}+\dfrac{1}{x^{3}}$ ning "
    r"qiymatini toping.",
    r"Agar $x-\dfrac{2}{x}=4$ bo'lsa, $x^{3}-\dfrac{8}{x^{3}}$ ning "
    r"qiymatini toping.",
    r"Agar $x+\dfrac{4}{x}=-4$ bo'lsa, $\dfrac{x^{6}+64}{x^{3}}$ "
    r"ning qiymatini toping.",
    r"Agar $x+\dfrac{2}{x}=5$ bo'lsa, $x^{4}+\dfrac{16}{x^{4}}$ "
    r"ning qiymatini toping.",
    r"Agar $2x-\dfrac{1}{x}=4$ bo'lsa, $16x^{4}+\dfrac{1}{x^{4}}$ "
    r"ning qiymatini toping.",
    r"$x^{2}+9y^{2}=69$ va $xy=2$ bo'lsa, $x+3y$ ning qiymatini "
    r"toping.",
    r"$25x^{2}+4y^{2}=81$ va $xy=2$ bo'lsa, $5x+2y$ ning qiymatini "
    r"toping.",
    r"$a^{2}+b^{2}+c^{2}=6$ va $ab+bc+ca=5$ bo'lsa, $a+b+c$ ning "
    r"qiymatini toping.",
    r"$a+b-c=3$ va $ab=bc+ca$ bo'lsa, $a^{2}+b^{2}+c^{2}$ ning "
    r"qiymatini toping.",
    r"$x+y=4$ va $xy=3$ bo'lsa, $x^{4}+y^{4}$ ning qiymatini "
    r"toping.",
    r"$x-y=5$ va $xy=2$ bo'lsa, $x^{4}+y^{4}$ ning qiymatini "
    r"toping.",
    r"$x^{3}+y^{3}=28$ va $x^{2}y+y^{2}x=12$ bo'lsa, $x+y$ ning "
    r"qiymatini toping.",
    r"$x^{3}-27y^{3}=35$ va $x^{2}y-3xy^{2}=-10$ bo'lsa, $x-3y$ "
    r"ning qiymatini toping.",
    r"Soddalashtiring:\\ $(x-2)(x+2)\left(x^{2}+2^{2}\right)\ldots"
    r"\left(x^{128}+2^{128}\right)$",
    r"Soddalashtiring:\\ $(1-x)(1+x)\left(1+x^{2}\right)\ldots"
    r"\left(1+x^{256}\right)$",
    r"Hisoblang: $2\cdot(3+1)\cdot\left(3^{2}+1\right)\ldots"
    r"\left(3^{256}+1\right)-3^{512}$",
    r"Hisoblang: $0{,}9\cdot 1{,}1\cdot\left(1+0{,}1^{2}\right)"
    r"\cdot\left(1+0{,}1^{4}\right)\ldots"
    r"\left(1+0{,}1^{128}\right)+\dfrac{1}{10^{256}}$",
    r"Agar $A=\left(3^{2}+1\right)\left(3^{4}+1\right)\ldots"
    r"\left(3^{512}+1\right)$ bo'lsa, $A-\dfrac{3^{1024}}{8}$ ning "
    r"qiymatini toping.",
    r"Agar $x$, $y$ natural son bo'lib, $x^{2}-y^{2}=9$ bo'lsa, "
    r"$x-y$ ning qiymatini toping.",
    r"Agar $x$, $y$ natural son bo'lib, $x^{2}-y^{2}=49$ bo'lsa, "
    r"$x+y$ ning qiymatini toping.",
    r"Agar $x-\dfrac{1}{2x}=3$ bo'lsa, $\dfrac{4x^{4}+1}{4x^{2}}$ "
    r"ning qiymatini toping.",
    r"Agar $3x+\dfrac{1}{2x}=7$ bo'lsa, "
    r"$\dfrac{36x^{4}+1}{4x^{2}}$ ning qiymatini toping.",
]

# --- 106-115. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"Agar $x+y=a$ va $xy=b$ bo'lsa, $x^{2}+y^{2}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"Agar $x+y=a$ va $xy=b$ bo'lsa, $x^{3}+y^{3}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"Agar $x+y=a$ va $xy=b$ bo'lsa, $x^{4}+y^{4}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"Agar $x+y=a$ va $xy=b$ bo'lsa, $x^{6}+y^{6}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"Agar $a+\dfrac{1}{a}=3$ bo'lsa, $a^{5}+\dfrac{1}{a^{5}}$ ning "
    r"qiymatini toping.",
    r"Agar $a-\dfrac{2}{a}=3$ bo'lsa, $a^{5}-\dfrac{32}{a^{5}}$ "
    r"ning qiymatini toping.",
    r"Agar $a$ natural son bo'lib, $a^{2}-1=2^{17}\left(8^{5}+1"
    r"\right)$ bo'lsa, $\dfrac{a-1}{32^{3}}$ ni hisoblang.",
    r"Agar $a$ natural son bo'lib, $a^{2}-1=2^{29}\left(8^{9}+1"
    r"\right)$ bo'lsa, $\dfrac{a-1}{8^{9}}$ ni hisoblang.",
    r"Agar $x^{5}+x^{4}+x^{3}+x^{2}+x+1=10$ bo'lsa, $x^{6}-10x$ "
    r"ning qiymatini toping.",
    r"Agar $x^{4}+x^{3}+x^{2}+x+1=8$ bo'lsa, $x^{5}-8x$ ning "
    r"qiymatini toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in KUB:                                       # 1-20
        qosh(_m(x))
    for x in YULDUZ:                                    # 21-25
        qosh(_m(x))
    for x in KUBGA:                                     # 26-30
        qosh(_m(x))
    for x in KOPHAD:                                    # 31-55
        qosh(_m(x))
    for x in MATN:                                      # 56-105
        qosh(x)
    for x in IQT:                                       # 106-115
        qosh(x)
    return m


# Kitobning 186--187-betlaridagi JAVOBLAR bo'limi (1-115).
KALIT = [
    "$m^{3}+3m^{2}n+3mn^{2}+n^{3}$", "$a^{3}+12a^{2}+48a+64$",
    "$a^{3}-18a^{2}+108a-216$", "$x^{3}+6x^{2}y+12xy^{2}+8y^{3}$",
    "$27a^{3}+54a^{2}+36a+8$", "$8x^{3}-36x^{2}+54x-27$",
    "$a^{6}-3a^{4}b^{2}+3a^{2}b^{4}-b^{6}$",
    "$a^{6}+6a^{4}b+12a^{2}b^{2}+8b^{3}$",
    "$27a^{3}-54a^{2}b^{2}+36ab^{4}-8b^{6}$",
    "$a^{9}+9a^{6}+27a^{3}+27$",
    "$x^{3}y^{3}-3x^{4}y^{2}+3x^{5}y-x^{6}$",
    "$8x^{3}y^{6}+12x^{4}y^{5}+6x^{5}y^{4}+x^{6}y^{3}$",
    "$a^{3}b^{3}-9a^{2}b^{3}c+27ab^{3}c^{2}-27b^{3}c^{3}$",
    "$8+36ab+54a^{2}b^{2}+27a^{3}b^{3}$",
    "$0,001+0,03b+0,3b^{2}+b^{3}$",
    r"$\dfrac{a^{3}}{8}-3a^{2}+24a-64$",
    r"$a^{6}+3a^{3}+3+\dfrac{1}{a^{3}}$",
    r"$x^{3}+6x+\dfrac{12}{x}+\dfrac{8}{x^{3}}$",
    "$a^{3n}+3a^{2n}b^{m}+3a^{n}b^{2m}+b^{3m}$",
    "$x^{3n}+3x^{2n}y^{2m}+3x^{n}y^{4m}+y^{6m}$",
    "4; $a^{3}$", "$b$; $a^{3}$; $b^{2}$",
    "$b^{2}$; $a^{6}$; $3a^{4}b^{2}$", "$n^{2}$; $3n^{2}m^{2}$",
    "$k$; $m^{2}$; $m^{6}$",
    "$(a+4)^{3}$", "$(a-7)^{3}$", "$(a+3)^{3}$", "$(a-2b)^{3}$",
    "$(3a+2b)^{3}$",
    "$u^{3}+v^{3}$", "$a^{3}+125$", "$8a^{3}+27b^{3}$",
    r"$\dfrac{1}{64}+a^{3}$", r"$\dfrac{a^{3}}{8}+8b^{3}$",
    "$a^{9}+a^{3}$", "$0,008+b^{6}$", "$0,125a^{3}+0,008b^{3}$",
    "$a^{3n}+b^{3m}$", "$a^{3n}+a^{9}$",
    "$p^{3}-q^{3}$", "$a^{3}-27$", "$b^{3}-64$", "$27+a^{6}$",
    "$0,001-a^{3}$",
    "$-2$", "$-6$", "$24x$", "$-a^{3}+3$", "$9a-6$",
    "$a^{2}+a-19$", "23", "$-7x^{2}+26x-27$", "$-2+2y^{3}$",
    "$27x-54$",
    "18", "21", "96", "5", "9",
    "8", "24", "9", "15", "28", "27", "180", "40", "16", "10",
    "21", "66", "61", "67", "60", "7", "43", "29", "56", "26",
    "39", "30", "1", "18", "88", "$-16$", "433", "392", r"$\pm 9$",
    r"$\pm 11$", r"$\pm 4$", "9", "82", "833", "4", "5",
    "$x^{256}-2^{256}$", "$1-x^{512}$", "$-1$", "1",
    r"$\dfrac{-1}{8}$", "1", "49", "10", "46",
    "$a^{2}-2b$", "$a^{3}-3ab$", "$a^{4}-4a^{2}b+2b^{2}$",
    "$a^{6}-6a^{4}b+9a^{2}b^{2}-2b^{3}$", "123", "573", "2", "2",
    "$-9$", "$-7$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 16-MAVZU
%%  "Qisqa ko'paytirish formulalari (2-qism)"
%%  (177-187-betlar, 115 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob16_asl.py
%%
%%  106--115-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_16-mavzu_asl.tex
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
              16.\ QISQA KO'PAYTIRISH FORMULALARI (2-QISM)}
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

# Ustun eniga sig'maydigan uzun ifodalar: mazmun o'zgarmaydi,
# faqat shrift bir pog'ona kichrayadi.
KICHIK: dict[int, str] = {}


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
