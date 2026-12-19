# -*- coding: utf-8 -*-
"""IDC "1-kitob" 15-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Qisqa ko'paytirish formulalari (1-qism)", 165--175-bet,
134 masala. Javob kaliti kitobning 174--175-betlaridan AYNAN
ko'chirilgan.

Kitobda 124- va 131--134-masalalar ISBOT talab qiladi; kalitda
ularning javobi yo'q, shuning uchun o'sha o'rinlar ochiq qoldirildi.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob15_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_15-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 15, 165, 175, 134
NOM = "Qisqa ko'paytirish formulalari (1-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (173-bet).
IQTIDORLI = 131

YOQ = r"\textit{(kitobda javob berilmagan)}"


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi.

    LaTeX ning ingichka probeli `\\,` buzilmasligi uchun vaqtincha
    yashiriladi.
    """
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-25. Soddalashtiring. -------------------------------------
AYIRMA = [
    r"(c-d)\,(c+d)",
    r"(4-a)\,(4+a)",
    r"(b-10)\,(b+10)",
    "(x+y)(x-y)",
    "(b-2)(b+2)",
    "(c-7)(7+c)",
    "(x-9)(9+x)",
    "(y+3)(3-y)",
    r"\left(x^{2}-y^{2}\right)\left(x^{2}+y^{2}\right)",
    r"\left(a^{2}-b\right)\left(a^{2}+b\right)",
    r"\left(x^{4}-y\right)\left(x^{4}+y\right)",
    r"\left(\tfrac{2}{a}-\tfrac{3}{b}\right)"
    r"\left(\tfrac{2}{a}+\tfrac{3}{b}\right)",
    r"\left(\tfrac{4}{x}-\tfrac{5}{y}\right)"
    r"\left(\tfrac{4}{x}+\tfrac{5}{y}\right)",
    r"\left(2a^{-1}-b^{-2}\right)\left(2a^{-1}+b^{-2}\right)",
    r"\left(1\tfrac{1}{2}-a^{3}\right)"
    r"\left(a^{3}+1\tfrac{1}{2}\right)",
    r"\left(a^{4}-b^{3}\right)\left(a^{4}+b^{3}\right)",
    r"\left(a^{3}-a^{2}\right)\left(a^{3}+a^{2}\right)",
    r"\left(a^{2}-a\right)\left(a+a^{2}\right)",
    r"\left(\tfrac{1}{10}-a^{8}\right)"
    r"\left(\tfrac{1}{10}+a^{8}\right)",
    r"\left(a^{n}-b^{m}\right)\left(a^{n}+b^{m}\right)",
    r"\left(a^{2n}-b\right)\left(a^{2n}+b\right)",
    "(-x-3)(x-3)",
    "(-a-b)(a-b)",
    r"(x-2)(x+2)\left(x^{2}+4\right)",
    r"(c-1)(c+1)\left(c^{2}+1\right)",
]

# --- 26-30. Hisoblang. ------------------------------------------
HISOB1 = [
    "(100-2)(100+2)",
    "(10-0,1)(10+0,1)",
    r"998\cdot 1002",
    r"103\cdot 97",
    r"82\cdot 78",
]

# --- 31-52. Soddalashtiring. ------------------------------------
KVADRAT = [
    "(m+n)^{2}",
    "(x-y)^{2}",
    "(2a+1)^{2}",
    "(3b-2)^{2}",
    "(2x-3y)^{2}",
    r"\left(a^{2}+b\right)^{2}",
    r"\left(b^{3}-3c\right)^{2}",
    r"\left(x^{3}+y^{2}\right)^{2}",
    r"\left(2x-y^{2}\right)^{2}",
    r"\left(3x^{2}+4y^{2}\right)^{2}",
    r"\left(\tfrac{a^{2}}{3}+\tfrac{b^{3}}{2}\right)^{2}",
    r"\left(\tfrac{a}{2}-3\right)^{2}",
    r"\left(\tfrac{a}{4}-\tfrac{b}{3}\right)^{2}",
    r"\left(0,5a^{3}+0,6a\right)^{2}",
    r"\left(\tfrac{a^{4}}{4}+0,2b^{2}\right)^{2}",
    r"\left(10+\tfrac{b^{100}}{2}\right)^{2}",
    r"\left(0,4a-0,2b^{2}\right)^{2}",
    r"\left(0,1-0,2a^{10}\right)^{2}",
    r"\left(y+\tfrac{1}{y}\right)^{2}",
    r"\left(x-\tfrac{2}{x}\right)^{2}",
    r"\left(2x-\tfrac{3}{x}\right)^{2}",
    r"\left(3y+\tfrac{5}{y}\right)^{2}",
]

# --- 53-60. Hisoblang. ------------------------------------------
HISOB2 = [
    "(200+1)^{2}",
    "(20-1)^{2}",
    "101^{2}",
    "99^{2}",
    "1001^{2}",
    "997^{2}",
    "58^{2}",
    "10,2^{2}",
]

# --- 61-70. Soddalashtiring. ------------------------------------
UCHHAD = [
    "(m+n+k)^{2}",
    "(a+b-3)^{2}",
    "(5-a-b)^{2}",
    "(2a-3b-c)^{2}",
    "(2x+2y+z)^{2}",
    "(-q-r+t)^{2}",
    r"\left(a^{3}+a^{2}+a\right)^{2}",
    r"\left(\tfrac{a}{b}+\tfrac{b}{c}+\tfrac{c}{a}\right)^{2}",
    r"\left(x^{2}+y^{2}+xy\right)^{2}",
    r"\left(x^{2}+x-3\right)^{2}",
]

# --- 71-80. Soddalashtiring. ------------------------------------
ARALASH = [
    "(a+3)^{2}+(a-2)(3-a)",
    "(x-4)^{2}-x(x-8)",
    "(2x+3)^{2}-(x+1)(4x-3)",
    "(x+2)(x-2)-(x+1)^{2}",
    r"(x+y)^{2}+(x-y)^{2}-2\left(x^{2}+y^{2}\right)",
    "(2a+3b)^{2}+(2a-3b)^{2}",
    "(a-b)^{2}+(a+b)^{2}",
    "(a-2b)^{2}-(b-2a)^{2}",
    r"\left(x^{2}-x+1\right)^{2}-\left(x^{2}+x-1\right)^{2}",
    "(a+2b-c)^{2}-(a+2b)^{2}+(a+c)^{2}",
]

# --- 81-90. Ayniyatlardan musbat a, b koeffitsiyentlarni toping.
KOEF = [
    "(x-a)^{2}=x^{2}-bx+9",
    "(x-a)^{2}=x^{2}-8x+b",
    "(ax-4)^{2}=bx^{2}-24x+16",
    "(ax-4)^{2}=9x^{2}-bx+16",
    r"(x+a)^{2}=x^{2}+bx+\tfrac{1}{4}",
    "(3x+a)^{2}=9x^{2}+x+b",
    "(5x-b)^{2}=25x^{2}-5x+a",
    "(ax+b)^{2}=4x^{2}+6x+b^{2}",
    "(ax-b)^{2}=a^{2}x^{2}-4x+9",
    "(7x-a)^{2}=49x^{2}-7x+b",
]

# --- 91-99. Yig'indi yoki ayirmaning kvadratiga keltiring. ------
KELTIR = [
    "a^{2}+4a+4",
    "a^{2}+6a+9",
    "a^{2}+12a+36",
    "x^{2}-10x+25",
    r"a^{2}-3a+\tfrac{9}{4}",
    r"4a^{2}-6ax+\tfrac{9}{4}x^{2}",
    r"\tfrac{1}{9}a^{4}-\tfrac{4}{3}\cdot\tfrac{a^{2}}{b}"
    r"+\tfrac{4}{b^{2}}",
    r"9a^{6}+2a^{5}+\tfrac{a^{4}}{9}",
    "16a^{10}-40a^{5}b^{3}+25b^{6}",
]

# --- 100-105. Soddalashtiring. ----------------------------------
DARAJA = [
    "225a^{20}+120a^{21}+16a^{22}",
    r"\left(a^{n}+b^{m}\right)^{2}",
    r"\left(a^{n-1}+a^{n+1}\right)^{2}",
    r"\left(a^{n}-b^{m}\right)^{2}",
    r"\left(a^{n-2}-a^{n-1}\right)^{2}",
    r"\left(a-\tfrac{1}{2}+\tfrac{1}{a}\right)"
    r"\left(a+\tfrac{1}{2}+\tfrac{1}{a}\right)",
]

# --- 106-110. To'la kvadratni ajratib yozing. -------------------
TOLA = [
    "x^{2}+6x+11",
    "x^{2}-8x+21",
    "x^{2}+4x+5",
    "x^{2}-6x+7",
    "a^{2}+12a+3",
]

# --- 111-118. Ifodaning eng kichik qiymatini toping. ------------
ENGKICHIK = [
    "x^{2}-4x+11",
    "x^{2}+6x+1",
    "x^{2}+3x+5",
    "x^{2}+12x+21",
    "x^{2}+0,4x-1",
    "x^{2}+2x+y^{2}+4y+z^{2}+6z+16",
    "x^{2}+2x+y^{2}+4y+7",
    "x^{2}+2xy+6y+2y^{2}+11",
]

# --- 119-130. Aralash masalalar. --------------------------------
MATN = [
    r"$a^{2}+2ab+b^{2}=9$ bo'lsa $a+b$ ning musbat qiymatini "
    r"toping.",
    r"$a^{2}+b^{2}+c^{2}+2ab+2bc+2ac=16$ bo'lsa, $a+b+c$ ning "
    r"manfiy qiymatini toping.",
    r"$x^{2}=10$ bo'lsa, $(x-3)^{2}+(x+3)^{2}$ ning qiymatini "
    r"toping.",
    r"Hisoblang: $29\cdot 31\cdot 901+1$",
    r"Hisoblang: $9{,}8\cdot 10{,}2\cdot 100{,}04+0{,}0016$",
    r"Agar $a+b+c=0$ bo'lsa, $ab+bc+ca\leqslant 0$ bo'lishini "
    r"isbotlang.",
    r"Soddalashtiring: $\bigl(a+(b+c)\bigr)\bigl(a-(b+c)\bigr)$",
    r"Soddalashtiring: $(a-b+c)\,(a+b-c)$",
    r"Soddalashtiring: $\left(a^{2}+a-1\right)^{2}"
    r"-\left(a^{2}+a+1\right)^{2}$",
    r"Soddalashtiring: $\left(x^{3}+x^{2}-4\right)^{2}-{}$"
    r"\\"
    r"$\left(x^{3}+x^{2}+3\right)\left(x^{3}+x^{2}+5\right)$",
    r"$\dfrac{18}{x^{2}+4x+7}$ ifoda nechta butun qiymat qabul "
    r"qiladi?",
    r"$\dfrac{12}{x^{2}+2x+4}$ ifodaning eng katta butun qiymatini "
    r"toping.",
]

# --- 131-134. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"Agar $a+\dfrac{1}{a}$ ifoda natural son bo'lsa, "
    r"$a^{2}+\dfrac{1}{a^{2}}$ ifodaning qiymati ham natural son "
    r"bo'lishini isbotlang.",
    r"Agar $a+\dfrac{1}{a}$ ifoda butun son bo'lsa, "
    r"$a^{3}+\dfrac{1}{a^{3}}$ ifodaning qiymati ham butun son "
    r"bo'lishini isbotlang.",
    r"$p$ soni 3 dan katta tub son bo'lsa, $p^{2}-1$ ifoda 24 ga "
    r"qoldiqsiz bo'linishini isbotlang.",
    r"$p$ va $q$ sonlari 3 dan katta tub sonlar bo'lsa, "
    r"$p^{2}-q^{2}$ ifoda 24 ga qoldiqsiz bo'linishini isbotlang.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in AYIRMA:                                    # 1-25
        qosh(_m(x))
    for x in HISOB1:                                    # 26-30
        qosh(_m(x))
    for x in KVADRAT:                                   # 31-52
        qosh(_m(x))
    for x in HISOB2:                                    # 53-60
        qosh(_m(x))
    for x in UCHHAD:                                    # 61-70
        qosh(_m(x))
    for x in ARALASH:                                   # 71-80
        qosh(_m(x))
    for x in KOEF:                                      # 81-90
        qosh(_m(x))
    for x in KELTIR:                                    # 91-99
        qosh(_m(x))
    for x in DARAJA:                                    # 100-105
        qosh(_m(x))
    for x in TOLA:                                      # 106-110
        qosh(_m(x))
    for x in ENGKICHIK:                                 # 111-118
        qosh(_m(x))
    for x in MATN:                                      # 119-130
        qosh(x)
    for x in IQT:                                       # 131-134
        qosh(x)
    return m


# Kitobning 174--175-betlaridagi JAVOBLAR bo'limi (1-130).
# 124- va 131--134-masalalar isbot talab qiladi — javobi yo'q.
KALIT = [
    "$c^{2}-d^{2}$", "$16-a^{2}$", "$b^{2}-100$", "$x^{2}-y^{2}$",
    "$b^{2}-4$", "$c^{2}-49$", "$x^{2}-81$", "$9-y^{2}$",
    "$x^{4}-y^{4}$", "$a^{4}-b^{2}$", "$x^{8}-y^{2}$",
    r"$\dfrac{4}{a^{2}}-\dfrac{9}{b^{2}}$",
    r"$\dfrac{16}{x^{2}}-\dfrac{25}{y^{2}}$",
    "$4a^{-2}-b^{-4}$", r"$\dfrac{9}{4}-a^{6}$", "$a^{8}-b^{6}$",
    "$a^{6}-a^{4}$", "$a^{4}-a^{2}$",
    r"$\dfrac{1}{100}-a^{16}$", "$a^{2n}-b^{2m}$", "$a^{4n}-b^{2}$",
    "$9-x^{2}$", "$b^{2}-a^{2}$", "$x^{4}-16$", "$c^{4}-1$",
    "9996", "99,99", "999996", "9991", "6396",
    "$m^{2}+2mn+n^{2}$", "$x^{2}-2xy+y^{2}$", "$4a^{2}+4a+1$",
    "$9b^{2}-12b+4$", "$4x^{2}-12xy+9y^{2}$", "$a^{4}+2a^{2}b+b^{2}$",
    "$b^{6}-6b^{3}c+9c^{2}$", "$x^{6}+2x^{3}y^{2}+y^{4}$",
    "$4x^{2}-4xy^{2}+y^{4}$", "$9x^{4}+24x^{2}y^{2}+16y^{4}$",
    r"$\dfrac{a^{4}}{9}+\dfrac{a^{2}b^{3}}{3}+\dfrac{b^{6}}{4}$",
    r"$\dfrac{a^{2}}{4}-3a+9$",
    r"$\dfrac{a^{2}}{16}-\dfrac{ab}{6}+\dfrac{b^{2}}{9}$",
    "$0,25a^{6}+0,6a^{4}+0,36a^{2}$",
    r"$\dfrac{a^{8}}{16}+\dfrac{a^{4}b^{2}}{10}+\dfrac{b^{4}}{25}$",
    r"$100+10b^{100}+\dfrac{b^{200}}{4}$",
    "$0,16a^{2}-0,16ab^{2}+0,04b^{4}$",
    "$0,01-0,04a^{10}+0,04a^{20}$",
    r"$y^{2}+2+\dfrac{1}{y^{2}}$", r"$x^{2}-4+\dfrac{4}{x^{2}}$",
    r"$4x^{2}-12+\dfrac{9}{x^{2}}$",
    r"$9y^{2}+30+\dfrac{25}{y^{2}}$",
    "40401", "361", "10201", "9801", "1002001", "994009", "3364",
    "104,04",
    "$m^{2}+n^{2}+k^{2}+2mn+2nk+2km$",
    "$a^{2}+b^{2}+9-6a-6b+2ab$",
    "$25+a^{2}+b^{2}-10a-10b+2ab$",
    "$4a^{2}+9b^{2}+c^{2}-12ab-4ac+6bc$",
    "$4x^{2}+4y^{2}+z^{2}+8xy+4xz+4yz$",
    "$q^{2}+r^{2}+t^{2}+2qr-2qt-2rt$",
    "$a^{6}+2a^{5}+3a^{4}+2a^{3}+a^{2}$",
    r"$\dfrac{a^{2}}{b^{2}}+\dfrac{b^{2}}{c^{2}}"
    r"+\dfrac{c^{2}}{a^{2}}+\dfrac{2a}{c}+\dfrac{2b}{a}"
    r"+\dfrac{2c}{b}$",
    "$x^{4}+y^{4}+3x^{2}y^{2}+2x^{3}y+2xy^{3}$",
    "$x^{4}+2x^{3}-5x^{2}-6x+9$",
    "$11a+3$", "16", "$11x+12$", "$-5-2x$", "0",
    "$8a^{2}+18b^{2}$", "$2a^{2}+2b^{2}$", "$3b^{2}-3a^{2}$",
    "$-4x^{3}+4x^{2}$", "$2c^{2}-4bc+a^{2}$",
    "$a=3$, $b=6$", "$a=4$, $b=16$", "$a=3$, $b=9$",
    "$a=3$, $b=24$", r"$a=\dfrac{1}{2}$, $b=1$",
    r"$a=\dfrac{1}{6}$, $b=\dfrac{1}{36}$",
    r"$a=\dfrac{1}{4}$, $b=\dfrac{1}{2}$",
    r"$a=2$, $b=\dfrac{3}{2}$", r"$a=\dfrac{2}{3}$, $b=3$",
    r"$a=\dfrac{1}{2}$, $b=\dfrac{1}{4}$",
    "$(a+2)^{2}$", "$(a+3)^{2}$", "$(a+6)^{2}$", "$(x-5)^{2}$",
    r"$\left(a-\dfrac{3}{2}\right)^{2}$",
    r"$\left(2a-\dfrac{3}{2}x\right)^{2}$",
    r"$\left(\dfrac{1}{3}a^{2}-\dfrac{2}{b}\right)^{2}$",
    r"$\left(3a^{3}+\dfrac{a^{2}}{3}\right)^{2}$",
    r"$\left(4a^{5}-5b^{3}\right)^{2}$",
    r"$\left(15a^{10}+4a^{11}\right)^{2}$",
    "$a^{2n}+2a^{n}b^{m}+b^{2m}$",
    "$a^{2n-2}+2a^{2n}+a^{2n+2}$",
    "$a^{2n}-2a^{n}b^{m}+b^{2m}$",
    "$a^{2n-4}-2a^{2n-3}+a^{2n-2}$",
    r"$a^{2}+\dfrac{1}{a^{2}}+\dfrac{7}{4}$",
    "$(x+3)^{2}+2$", "$(x-4)^{2}+5$", "$(x+2)^{2}+1$",
    "$(x-3)^{2}-2$", "$(x+6)^{2}-33$",
    "7", "$-8$", "2,75", "$-15$", "$-1,04$", "2", "2", "2",
    "3", "$-4$", "38", "810000", "10000", YOQ,
    "$a^{2}-b^{2}-2bc-c^{2}$", "$a^{2}-c^{2}+2bc-b^{2}$",
    "$-4a^{2}-4a$", "$-16x^{3}-16x^{2}+1$", "6 ta", "4",
    YOQ, YOQ, YOQ, YOQ,
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 15-MAVZU
%%  "Qisqa ko'paytirish formulalari (1-qism)"
%%  (165-175-betlar, 134 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob15_asl.py
%%
%%  131--134-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_15-mavzu_asl.tex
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
              15.\ QISQA KO'PAYTIRISH FORMULALARI (1-QISM)}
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
KICHIK = {116: r"\small"}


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
