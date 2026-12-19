# -*- coding: utf-8 -*-
"""IDC "1-kitob" 14-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ko'phadlar va ular ustida amallar", 151--163-bet,
125 masala. Javob kaliti kitobning 162--163-betlaridan AYNAN
ko'chirilgan.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob14_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_14-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 14, 151, 163, 125
NOM = "Ko'phadlar va ular ustida amallar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (161-bet).
IQTIDORLI = 116


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi.

    LaTeX ning ingichka probeli `\,` ni buzmasligi uchun u vaqtincha
    yashiriladi.
    """
    belgi = '\x00'
    s = s.replace('\\,', belgi)
    s = s.replace(',', '{,}')
    return '$' + s.replace(belgi, '\\,') + '$'

# --- 1-60. Soddalashtiring. -------------------------------------
SODDA = [
    "x^{2}+3x+2+(2x^{2}-3x+2)",
    "2x^{2}-4x+3-(2x^{2}+3x-2)",
    "x^{3}+2x+1-(3x^{3}-2x^{2}+2x)",
    "2a+4b-(-2a+3b)",
    "3a-5b+(2a-3b)",
    "4a+5b-(3a-8b)",
    "x^{2}+2x-(x^{2}+3x-1)+(x^{2}-2x+1)",
    "x^{4}+4x-(x^{3}+x+2)-(x^{4}+3x+x^{2})",
    "5a-4b+c-(4a+3b)-(b+c)",
    "3a-(2b+3c)-(4a+2b-c)",
    "x^{2}+2xy-(3y^{2}+xy+x^{2})",
    "xy+3x^{2}+(-2x-xy+y^{2})-(x+2x^{2})",
    "x^{2}+y^{2}-(2x^{2}+xy)-(3y^{2}-xy+3x^{2})",
    "x^{3}+xy^{2}-(y^{3}+4xy^{2})+(2x^{3}+3xy^{2})",
    "-(x^{2}+2xy)+(xy+y^{2})+3x^{2}+xy",
    "2(x^{2}+2)+3(2x+3)",
    "3(x^{2}-2x)-2(5x+2)",
    "2(x^{2}+2xy)-5(3xy+2y^{2})",
    "5(x^{3}+3x^{2}+x)+4(x^{2}-3x-1)",
    "-2(x^{2}+3xy-y^{2})+3(x^{2}+y^{2})",
    "4(2a+b)-(7a+3b)-b+2a",
    "5(2a+3b)-2(5a+7b)+3(c-b)",
    "4ab+5ac-2(3ab+2ac)+2ab",
    "5(3a^{2}+4b^{2})-3(5a^{2}+6b^{2})+a^{2}-b^{2}",
    r"2,5\,(2,4a-5)-3\,(3a+2)+1,5\,(4a-2)",
    r"3\,(4a-2)-1,2\,(5a-10)-3,5\,(4a-2)",
    r"1,2\,(a+3b)-2,1\,(a-b)+2,4\,(a-2b)",
    r"0,8\,(2a-3b)-1,2\,(a-b)+2,5\,(2a+b)",
    r"1\tfrac{3}{7}\,(2,8a-2,1)-1\tfrac{1}{9}\,(2,7a-3,6)",
    r"1\tfrac{2}{3}\,(1,5a-4,5)-1\tfrac{3}{17}\,(3,4a+5,1)",
    r"1,5\,(4a-6b)-2\,(3a-2,5\,(a-4b))",
    r"1,8\,(3a-(5b-2a))+2,5\,(2a-4b)",
    r"2x\left(x^{2}-3x+5\right)-3\,(-2x+3)-2x^{3}",
    r"x\left(x^{2}-4x-6\right)-4x\,(-x-2)+\left(-x^{3}\right)",
    "x^{2}(x^{2}+3x+1)-x(x^{3}-2x+3)",
    "3x(x+2y)-4y(y+2x)",
    "a(b-c)+b(c-a)+c(a-b)",
    r"\tfrac{4}{3}x(3x^{2}+5x-4)-\tfrac{2}{3}(x^{2}-2x+6)",
    r"(2a-3)\,(3a-1)",
    r"(a-2)\left(2a^{2}-3a+4\right)",
    r"(3a-1)\left(2a^{2}-4a+3\right)",
    r"(a-2)\left(a^{3}+2a^{2}+4a+8\right)",
    r"(a-5)\left(a^{3}+5a^{2}+25a+125\right)",
    r"(2a+3b)\left(4a^{2}-3ab+2b^{2}\right)",
    r"(a-4b)\left(a^{3}+2a^{2}b+ab^{2}-b^{3}\right)",
    r"(1+x+y)\,(1-x-y)",
    r"(2a+3b-1)\,(2a-3b+1)",
    r"(x-y+xy)\,(xy+x+y)",
    "(x-2)(x+5)-(x-3)(x+6)",
    "(2x+3)(x-4)-(2x+5)(x-2)",
    "(2x+3)(3x-2)-(5x+1)(x+3)",
    "(3x-2)(x-1)-(2x-1)(3x-1)",
    "(x+1)(2x-1)-(-x-2)(x-3)",
    "(6a-2b):2+(9a-3b):3",
    "(8a-4b):(-2)+(3a-6b):3",
    "(12a-4b+8):(-4)-(15a+20b-10):5",
    r"\left(6x^{3}-3x^{2}-12x\right):3x-"
    r"\left(2x^{4}-4x^{3}+6x^{2}\right):2x^{2}",
    r"\left(4x^{4}-8x^{3}-10x^{2}\right):(-2x)+"
    r"\left(5x^{3}-10x^{2}+15x\right):(5x)",
    r"\left(2x^{4}+4x^{3}\right):(-2x)+6x^{3}:\left(-3x^{2}\right)-"
    r"\left(x^{4}-x^{3}\right):\left(x^{2}\right)",
    r"\left(x^{4}+x^{3}+x^{2}\right):(-x)-"
    r"\left(2x^{3}-x^{2}+2x\right):(x)+x^{3}",
]

# --- 61-70. Asosi 2 bo'lgan daraja shaklida yozing. -------------
ASOS2 = [
    r"2^{n+2}\cdot 2^{2n+3}",
    "2^{3n+4}:2^{n+1}",
    "2^{n^{2}-n-2}:2^{n^{2}-3n-7}",
    r"2^{n-2}\cdot 4^{n+5}",
    "4^{2n-1}:8^{n-2}",
    r"32^{n^{2}-2n-1}:8^{n^{2}+n}",
    r"2^{n}:4^{n+3}\cdot 8^{n+2}",
    r"2^{n-2}\cdot 2^{2n+3}:2^{2n-5}",
    "64^{2n+3}:32^{n+4}",
    "1024^{n}:64^{n+4}",
]

# --- 71-80. Ko'phadni ko'phadga bo'ling. ------------------------
BOLISH = [
    ("x^{2}+5x+6", "x+3"),
    ("x^{2}-x-20", "x-5"),
    ("x^{3}-4x^{2}-8x+8", "x+2"),
    ("x^{3}-3x^{2}+9x-27", "x-3"),
    ("2x^{3}-5x^{2}+x+3", "2x-3"),
    ("6x^{3}-11x^{2}-5x+12", "3x-4"),
    ("-3x^{2}+2x^{3}-x+2", "x-1"),
    ("-3x^{2}-4x^{3}+5x+4", "x+1"),
    ("x^{2}-x^{3}-3x-45", "x+3"),
    ("x^{2}-14x+3x^{3}+8", "3x-2"),
]

# --- 81-90. Ayniyat bo'lsa, koeffitsiyentlarni toping. ----------
AYNIYAT = [
    "x^{2}+5xy+3y^{2}=ax^{2}-bxy+cy^{d}",
    "2x^{2}+3xy+y^{2}=ax^{b}-cxy+dy^{2}",
    "x^{3}+3x^{2}y+5y^{3}=ax^{b}-cx^{2}y+5y^{d}",
    "x^{4}-2x^{3}y^{2}+2y^{5}=-ax^{4}-2x^{c}y^{b}+dy^{5}",
    r"(x-2y)\,(x+3y)=ax^{b}-cxy+dy^{2}",
    r"(2x-y)\,(x+3y)=ax^{2}-bxy^{c}+dy^{2}",
    r"(x-y)\left(x^{2}-xy+y^{2}\right)=ax^{3}+bx^{2}y+cxy^{2}+dy^{3}",
    "x^{4}-2x^{3}y+xy^{2}+ax^{c}y+bxy^{d}+y^{3}=x^{4}+y^{3}",
    "x^{4}+ax^{3}y+bxy^{c}+2x^{d}y+7xy^{2}+y^{5}=x^{4}+y^{5}",
    "x^{5}-9x^{3}y^{2}+6xy^{5}+ax^{b}y^{2}+cx^{d}y^{5}+y^{6}"
    "=x^{5}+y^{6}",
]

# --- 91-105. Xona birliklari va shartli masalalar. --------------
MATN = [
    r"$a+b=8$ bo'lsa, $\overline{ab}+\overline{ba}$ ning qiymatini "
    r"toping.",
    r"$a+b+c=12$ bo'lsa, $\overline{abc}+\overline{bca}+"
    r"\overline{cab}$ ning qiymatini toping.",
    r"$\overline{ab}+\overline{ba}=121$ bo'lsa, $a+b$ ning "
    r"qiymatini toping.",
    r"$\overline{abc}+\overline{bca}+\overline{cab}=2220$ bo'lsa, "
    r"$a+b+c$ ning qiymatini toping.",
    r"$\overline{ab}+\overline{bc}+\overline{ca}=132$ bo'lsa, "
    r"$a+b+c$ ni toping.",
    r"$\overline{ab}+\overline{bc}+\overline{ca}=132$ bo'lsa, "
    r"$\overline{abc}+\overline{bca}+\overline{cab}$ ni toping.",
    r"$\overline{abc}+\overline{bca}+\overline{cab}=999$ bo'lsa, "
    r"$\overline{ab}+\overline{bc}+\overline{ca}$ ni toping.",
    r"$\overline{aa}+\overline{bb}+\overline{cc}=132$ bo'lsa, "
    r"$\overline{aab}+\overline{bbc}+\overline{cca}$ ni toping.",
    r"$\overline{ab}-\overline{ba}=36$ bo'lsa, $a-b$ ni toping.",
    r"$\overline{abc}-\overline{cba}=198$ bo'lsa, $a-c$ ni toping.",
    r"$P=x-y+(x-3y)$ va $Q=x+y-(2y-x)$ bo'lsa, $P-Q$ ni toping.",
    r"$P=x-4y+(x-3y)$ va $Q=2x+4y+(2y-x)$ bo'lsa, $P+Q$ ni toping.",
    r"Agar $a+b=5$ va $(a+1)(b+1)=9$ bo'lsa, $ab$ ning qiymatini "
    r"toping.",
    r"Agar $a-b=12$ va $(a-2)(b+2)=25$ bo'lsa, $ab$ ning qiymatini "
    r"toping.",
    r"Agar $a+2b=5$ va $(a+6)(b+3)=36$ bo'lsa, $ab$ ning qiymatini "
    r"toping.",
]

# --- 106-115. Soddalashtirish va shartli qiymat. ----------------
MATN2 = [
    r"Soddalashtiring: $\left(a^{2}-5a+2\right)\left(a^{2}-5a+3"
    r"\right)-\left(a^{2}-5a+1\right)\left(a^{2}-5a+4\right)$",
    r"Soddalashtiring: $\left(a^{2}-9a-3\right)\left(a^{2}-9a-1"
    r"\right)-\left(a^{2}-9a-1\right)\left(a^{2}-9a-7\right)$",
    r"Soddalashtiring: $(x+y+1)(x+y+3)-(x+y)(x+y+4)$",
    r"Soddalashtiring: $(a-b-1)(a-b-5)-(a-b-2)(a-b-3)$",
    r"Soddalashtiring: $\left(x^{2}+x+1\right)\left(x^{2}+x-1"
    r"\right)-\left(x^{2}+x-2\right)\left(x^{2}+x+2\right)$",
    r"$2\,(a+3)\,(b+3)=(a+b)\,(a+b+6)$ bo'lsa, $a^{2}+b^{2}$ ning "
    r"qiymatini toping.",
    r"$2\,(a+4)\,(b+4)=(a+b)\,(a+b+8)$ bo'lsa, $a^{2}+b^{2}$ ning "
    r"qiymatini toping.",
    r"$2\,(a-2)\,(b-2)=(a+b)\,(a+b-4)$ bo'lsa, $a^{2}+b^{2}$ ning "
    r"qiymatini toping.",
    r"Agar $a^{2}=a+1$ bo'lsa, $a^{3}-2a$ ning qiymatini toping.",
    r"Agar $a^{2}-a-1=0$ bo'lsa, $a^{5}-5a$ ning qiymatini toping.",
]

# --- 116-125. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"Soddalashtiring: $(a+b+c)\left(a^{2}+b^{2}+c^{2}-ab-bc-ca"
    r"\right)$",
    r"Agar $a^{2}+b^{2}+c^{2}=ab+bc+ca$ bo'lsa, "
    r"$(a-b)\,(a-c)+(b-c)\,(b-a)+(c-a)\,(c-b)$ ning qiymatini "
    r"toping.",
    r"Agar $a^{2}+b^{2}+c^{2}=ab+bc+ca$ bo'lsa, "
    r"$a^{2}+ab+b^{2}-bc-c^{2}-ac$ ning qiymatini toping.",
    r"$a$; $b$; $c$ noldan farqli sonlar uchun "
    r"$a+\dfrac{b}{c}=b+\dfrac{c}{a}=c+\dfrac{a}{b}=1$ bo'lsa, "
    r"$ab+bc+ca$ ni toping.",
    r"$a$; $b$; $c$ sonlari uchun $a^{2}+b=b^{2}+c=c^{2}+a$ "
    r"bo'lsa, $a\left(a^{2}-b^{2}\right)+b\left(b^{2}-c^{2}\right)"
    r"+c\left(c^{2}-a^{2}\right)$ ifodaning qiymatini toping.",
    r"Agar $a^{2}-3a-2=0$ bo'lsa, $a^{4}-39a$ ning qiymatini "
    r"toping.",
    r"Agar $t^{2}+t+1=0$ bo'lsa, $t^{1000}-t$ ning qiymatini "
    r"toping.",
    r"Agar $t^{2}-t+1=0$ bo'lsa, $t^{1000}+t$ ning qiymatini "
    r"toping.",
    r"$a$, $b$ haqiqiy sonlar uchun $a+b=ab=10$ tenglik o'rinli "
    r"bo'lsa, $\left(a^{2}-10a\right)\cdot\left(b+\dfrac{10}{b}"
    r"\right)$ ifodaning qiymatini toping.",
    r"Ikkita javonda jami $x$ ta kitob bor. Birinchi javondan $b$ "
    r"ta kitob olinib, ikkinchi javonga solindi. Natijada birinchi "
    r"javondagi kitoblar soni ikkinchi javondagi kitoblar sonidan "
    r"$a$ marta kam bo'lib qoldi. Dastlab birinchi javonda nechta "
    r"kitob bor edi?",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in SODDA:                                     # 1-60
        qosh(_m(x))
    for x in ASOS2:                                     # 61-70
        qosh(_m(x))
    for kop, bol in BOLISH:                             # 71-80
        qosh(r"$%s$ ni $(%s)$ ga;" % (kop, bol))
    for x in AYNIYAT:                                   # 81-90
        qosh(_m(x))
    for x in MATN:                                      # 91-105
        qosh(x)
    for x in MATN2:                                     # 106-115
        qosh(x)
    for x in IQT:                                       # 116-125
        qosh(x)
    return m


# Kitobning 162--163-betlaridagi JAVOBLAR bo'limi (1-125).
KALIT = [
    "$3x^{2}+4$", "$-7x+5$", "$-2x^{3}+2x^{2}+1$", "$4a+b$",
    "$5a-8b$", "$a+13b$", "$x^{2}-3x+2$", "$-x^{3}-x^{2}-2$",
    "$a-8b$", "$-a-4b-2c$", "$xy-3y^{2}$", "$x^{2}-3x+y^{2}$",
    "$-4x^{2}-2y^{2}$", "$3x^{3}-y^{3}$", "$2x^{2}+y^{2}$",
    "$2x^{2}+6x+13$", "$3x^{2}-16x-4$", "$2x^{2}-11xy-10y^{2}$",
    "$5x^{3}+19x^{2}-7x-4$", "$x^{2}-6xy+5y^{2}$", "$3a$",
    "$-2b+3c$", "$ac$", "$a^{2}+b^{2}$", "$3a-21,5$", "$-8a+13$",
    "$1,5a+0,9b$", "$5,4a+1,3b$", "$a+1$", "$-1,5a-13,5$",
    "$5a-29b$", "$14a-19b$", "$-6x^{2}+16x-9$", "$2x$",
    "$3x^{3}+3x^{2}-3x$", "$3x^{2}-2xy-4y^{2}$", "0",
    "$4x^{3}+6x^{2}-4x-4$", "$6a^{2}-11a+3$",
    "$2a^{3}-7a^{2}+10a-8$", "$6a^{3}-14a^{2}+13a-3$", "$a^{4}-16$",
    "$a^{4}-625$", "$8a^{3}+6a^{2}b-5ab^{2}+6b^{3}$",
    "$a^{4}-2a^{3}b-7a^{2}b^{2}-5ab^{3}+4b^{4}$",
    "$1-x^{2}-2xy-y^{2}$", "$4a^{2}-9b^{2}+6b-1$",
    "$x^{2}+2x^{2}y+x^{2}y^{2}-y^{2}$", "8", "$-6x-2$",
    "$x^{2}-11x-9$", "$-3x^{2}+1$", "$3x^{2}-7$", "$6a-2b$",
    "$-3a$", "$-6a-3b$", "$x^{2}+x-7$", "$-2x^{3}+5x^{2}+3x+3$",
    "$-x^{3}-3x^{2}-x$", "$-3x^{2}-2$",
    "$2^{3n+5}$", "$2^{2n+3}$", "$2^{2n+5}$", "$2^{3n+8}$",
    "$2^{n+4}$", "$2^{2n^{2}-13n-5}$", "$2^{2n}$", "$2^{n+6}$",
    "$2^{7n-2}$", "$2^{4n-24}$",
    "$x+2$", "$x+4$", "$x^{2}-6x+4$", "$x^{2}+9$", "$x^{2}-x-1$",
    "$2x^{2}-x-3$", "$2x^{2}-x-2$", "$-4x^{2}+x+4$",
    "$-x^{2}+4x-15$", "$x^{2}+x-4$",
    "$a=1$, $b=-5$, $c=3$, $d=2$", "$a=2$, $b=2$, $c=-3$, $d=1$",
    "$a=1$, $b=3$, $c=-3$, $d=3$", "$a=-1$, $b=2$, $c=3$, $d=2$",
    "$a=1$, $b=2$, $c=-1$, $d=-6$", "$a=2$, $b=-5$, $c=1$, $d=-3$",
    "$a=1$, $b=-2$, $c=2$, $d=-1$", "$a=2$, $b=-1$, $c=3$, $d=2$",
    "$a=-2$, $b=-7$, $c=2$, $d=3$", "$a=9$, $b=3$, $c=-6$, $d=1$",
    "88", "1332", "11", "20", "12", "1332", "99", "1332", "4", "2",
    "$-3y$", "$3x-y$", "3", "5", "3",
    "2", "$4a^{2}-36a-4$", "3", "$b-a-1$", "3", "18", "32", "8",
    "1", "3",
    "$a^{3}+b^{3}+c^{3}-3abc$", "0", "0", "0", "0", "22", "0", "0",
    "$-100$", r"$\dfrac{x+ab+b}{a+1}$",
]


# Ustun eniga sig'maydigan ikki uzun ifoda: mazmun o'zgarmaydi,
# faqat shrift bir pog'ona kichrayadi.
KICHIK = {58: r"\small", 116: r"\footnotesize"}


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 14-MAVZU
%%  "Ko'phadlar va ular ustida amallar" (151-163-betlar, 125 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob14_asl.py
%%
%%  116--125-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_14-mavzu_asl.tex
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
              14.\ KO'PHADLAR VA ULAR USTIDA AMALLAR}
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
