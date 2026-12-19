# -*- coding: utf-8 -*-
"""IDC "1-kitob" 19-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Algebraik kasrlar (1-qism)", 216--227-bet, 110 masala.
Javob kaliti kitobning 226--227-betlaridan ko'chirilgan.

SKAN SIFATI: 219-bet (42--47-masalalar) va 227-bet (85--110-javoblar)
juda xira chiqqan. Ular betning o'z tasviridan (pdfimages, 273 ppi)
qayta o'qildi va HAR BIRI kitobning o'z javob kaliti bilan qayta
hisoblab tekshirildi — masalan 42-masala uchun kalitdagi
$6x/(5y^{3})$ faqat bitta o'qish variantiga to'g'ri keladi. Shart
to'qilmagan; o'qib bo'lmagan joy qolmadi.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob19_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_19-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 19, 216, 227, 110
NOM = "Algebraik kasrlar (1-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (225-bet).
IQTIDORLI = 103


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-85. Soddalashtiring. -------------------------------------
SODDA = [
    r"\dfrac{ax}{bx}",
    r"\dfrac{ac^{2}}{a^{2}c}",
    r"\dfrac{4x^{3}}{6x^{2}y}",
    r"\dfrac{12a^{3}b^{2}}{15a^{2}b^{3}}",
    r"\dfrac{14m^{2}n^{2}}{7mn}",
    r"\dfrac{a\,(x-2)}{b\,(x-2)}",
    r"\dfrac{m^{2}n-mn^{2}}{5m-5n}",
    r"\dfrac{3a+3b}{a^{2}b+ab^{2}}",
    r"\dfrac{ax-bx}{a^{2}-ab}",
    r"\dfrac{x^{2}+xy}{y^{2}+xy}",
    r"\dfrac{x^{2}-y^{2}}{x+y}",
    r"\dfrac{a^{2}-25}{a+5}",
    r"\dfrac{b^{2}-4a^{2}}{b-2a}",
    r"\dfrac{49x^{2}-25y^{2}}{7x-5y}",
    r"\dfrac{4c+8}{c^{2}-4}",
    r"\dfrac{xy-7y^{2}}{x^{2}-49y^{2}}",
    r"\dfrac{c-2}{c^{2}-4}",
    r"\dfrac{x^{2}-y^{2}}{3x-3y}",
    r"\dfrac{a^{2}-ab}{a^{2}-b^{2}}",
    r"\dfrac{5xy-y^{2}}{y^{2}-25x^{2}}",
    r"\dfrac{m^{2}n+mn^{2}}{mn^{3}-m^{3}n}",
    r"\dfrac{x^{2}-y^{2}}{x^{2}+2xy+y^{2}}",
    r"\dfrac{x^{2}+2x+1}{x^{2}-1}",
    r"\dfrac{x^{2}+4x+4}{x^{2}-4}",
    r"\dfrac{a^{2}+2ab+b^{2}}{a^{3}+3a^{2}b+3ab^{2}+b^{3}}",
    r"\dfrac{ax^{2}-14ax+49a}{x^{2}-49}",
    r"\dfrac{5a^{2}-5b^{2}}{25a^{2}-50ab+25b^{2}}",
    r"\dfrac{4x^{2}+4xy+y^{2}}{y^{2}-4x^{2}}",
    r"\dfrac{x-10}{x^{2}-20x+100}",
    r"\dfrac{\left(x^{2}+y^{2}\right)(x+y)}{x^{4}-y^{4}}",
    r"\dfrac{x^{3}y-xy^{3}}{x^{4}-y^{4}}",
    r"\dfrac{x^{4}-16}{x^{4}+8x^{2}+16}",
    r"\dfrac{(x+y)^{2}-z^{2}}{(x+z)^{2}-y^{2}}",
    r"\dfrac{(x-y)^{2}-z^{2}}{x^{2}-xy-xz}",
    r"\dfrac{a^{2}+3a+9}{a^{3}-27}",
    r"\dfrac{x^{2}-3x+9}{x^{3}+27}",
    r"\dfrac{m^{2}-10m+100}{m^{3}+1000}",
    r"\dfrac{x^{4}-x}{x^{3}+x^{2}+x}",
    r"\dfrac{6a-24a^{3}}{a-2a^{2}}",
    r"\dfrac{a^{2}-1}{a^{3}+3a^{2}+3a+1}",
    r"\dfrac{5a^{3}b}{14xy^{2}}\cdot\dfrac{21xy}{20a^{2}b^{2}}",
    r"\dfrac{12x^{2}y}{16xy^{3}}:\dfrac{15x^{5}y^{2}}{24x^{5}y}",
    r"\dfrac{6a^{4}b}{9x^{2}y^{3}}:\dfrac{32a^{3}b^{2}}{60xy^{4}}",
    r"\dfrac{a^{2}-ab}{a+2b}\cdot\dfrac{a^{2}-4b^{2}}{a^{2}-b^{2}}",
    r"\dfrac{x^{2}-y^{2}}{x^{3}y^{2}}\cdot\dfrac{xy}{xy+x^{2}}",
    r"\dfrac{a^{2}+6ab+9b^{2}}{a^{2}-9b^{2}}\cdot\dfrac{a^{2}-3ab}{a^{2}+ab}",
    r"\dfrac{a^{3}-4a}{a^{2}-4a+4}\cdot\dfrac{a^{2}-2a}{a+2}",
    r"\dfrac{x^{2}+3xy}{x^{2}-3xy+9y^{2}}\cdot"
    r"\dfrac{x^{3}+27y^{3}}{x^{2}+6xy+9y^{2}}",
    r"\dfrac{a^{2}+ab}{a^{2}+2ab+b^{2}}:"
    r"\dfrac{a^{3}-a^{2}b+ab^{2}}{a^{3}+b^{3}}",
    r"\dfrac{8a^{3}-27b^{3}}{4a^{2}-9b^{2}}:"
    r"\dfrac{4a^{2}+6ab+9b^{2}}{(2a+3b)^{2}}",
    r"\dfrac{8x^{3}-1}{4x^{2}+2x+1}-\dfrac{9x^{2}-1}{3x-1}",
    r"\dfrac{x^{4}-16y^{4}}{x^{2}+4y^{2}}+"
    r"\dfrac{x^{6}+64y^{6}}{x^{4}-4x^{2}y^{2}+16y^{4}}",
    r"\dfrac{x^{3}+y^{3}}{x^{2}-xy+y^{2}}-\dfrac{x^{2}-y^{2}}{x+y}",
    r"\dfrac{1}{x+2}+\dfrac{1}{x-2}",
    r"\dfrac{1}{a-3}-\dfrac{1}{a+3}",
    r"\dfrac{1}{a+b}+\dfrac{1}{a-b}",
    r"\dfrac{1}{m-5}-\dfrac{1}{m+6}",
    r"\dfrac{1}{x+y}-\dfrac{1}{x-y}",
    r"\dfrac{1}{a^{2}}+\dfrac{1}{a^{3}}",
    r"\dfrac{1}{ab^{2}}+\dfrac{1}{a^{2}b}",
    r"\dfrac{2}{3x-6}+\dfrac{4}{5x-10}",
    r"\dfrac{2a}{3(a+b)}+\dfrac{5a}{a-b}",
    r"\dfrac{y}{x^{2}-y^{2}}+\dfrac{1}{x+y}",
    r"\dfrac{a+2b}{a^{2}-b^{2}}+\dfrac{2}{a+b}",
    r"\dfrac{2}{x-1}-\dfrac{3x}{x^{2}-1}+\dfrac{1}{x+1}",
    r"\dfrac{13n-4}{n^{2}-49}-\dfrac{5}{n+7}-\dfrac{8}{n-7}",
    r"\dfrac{a}{a+3b}+\dfrac{3b}{a-3b}-\dfrac{9b^{2}}{a^{2}-9b^{2}}",
    r"\dfrac{x^{2}+xy+y^{2}}{x^{3}-y^{3}}+"
    r"\dfrac{x^{2}-xy+y^{2}}{x^{3}+y^{3}}",
    r"\dfrac{4x+6y}{4x^{2}-9y^{2}}+"
    r"\dfrac{4x^{2}+6xy+9y^{2}}{8x^{3}-27y^{3}}",
    r"\dfrac{ac-bc}{ac-bd+ad-bc}",
    r"\dfrac{1+x^{2}-y^{2}+2x}{1-x^{2}-2xy-y^{2}}",
    r"\dfrac{a^{2}+2ab+b^{2}-c^{2}}{a^{2}-2bc-b^{2}-c^{2}}",
    r"\dfrac{ab-a+2b-2}{ab+2a+2b+4}",
    r"\dfrac{ab+a+3b+3}{ab-2a+3b-6}",
    r"\dfrac{2a^{5}-16a^{2}}"
    r"{\left(a^{2}+2a+4\right)\left(a^{3}-2a^{2}\right)}",
    r"\dfrac{3a^{4}-81a}"
    r"{\left((a+3)^{2}-3a\right)\left(a^{2}-3a\right)}",
    r"\dfrac{x^{3}-8}{x^{4}+4x^{2}+16}",
    r"\dfrac{x^{4}+x^{2}+1}{x^{3}+1}",
    r"\dfrac{x^{21}-1}{\left(x^{7}+1\right)^{2}-x^{7}}",
    r"\dfrac{x^{30}+1}{\left(x^{10}-1\right)^{2}+x^{10}}",
    r"\dfrac{a^{2}-b^{2}+10a+25}{a^{2}+2ab+b^{2}-25}:"
    r"\dfrac{a-b+5}{a+b-5}",
    r"\dfrac{a^{2}-2ab+b^{2}-c^{2}}{a^{2}-ab+ac}:"
    r"\dfrac{a-b-c}{a^{2}}",
    r"\dfrac{100-4c^{2}-4cd-d^{2}}{20c+10d-4c^{2}-4cd-d^{2}}",
    r"\dfrac{x^{3}-x^{2}+2ax-ax^{2}-a^{2}}{x^{4}-x^{2}-a^{2}+2ax}",
    r"\dfrac{x^{3}+x^{2}-2ax-ax^{2}+a^{2}}{x^{4}-x^{2}-a^{2}+2ax}",
]

# --- 86-94. Hisoblang. ------------------------------------------
HISOB = [
    r"\dfrac{\left(55^{2}-45^{2}\right)\cdot"
    r"\left(55^{2}+55\cdot 45+45^{2}\right)}{55^{3}-45^{3}}",
    r"\dfrac{\left(67^{2}-33^{2}\right)\cdot"
    r"\left(67^{2}-67\cdot 33+33^{2}\right)}{67^{3}+33^{3}}",
    r"\dfrac{0,5^{2}-0,5}{0,4^{2}+2\cdot 0,04+0,1^{2}}",
    r"\dfrac{0,2^{2}+2\cdot 0,2\cdot 0,3+0,3^{2}}"
    r"{0,5\cdot 0,4-0,5\cdot 0,6}",
    r"\dfrac{1,9^{2}-1,2\cdot 1,9+0,6^{2}}{1,9^{2}-0,6^{2}}",
    r"\dfrac{(2,1+1,9)^{2}-2,1\cdot 1,9}{2,1^{3}-1,9^{3}}",
    r"\dfrac{(4,2-0,8)^{2}+4,2\cdot 0,8}{4,2^{3}+0,8^{3}}",
    r"\dfrac{7,5^{4}-2,5^{4}}{(7,5-2,5)^{2}+5\cdot 7,5}",
    r"\dfrac{6,8^{4}-3,2^{4}}{(6,8+3,2)^{2}-6,4\cdot 6,8}",
]

# --- 95-102. Matnli masalalar. ----------------------------------
MATN = [
    r"Shunday butun $n$ sonlarni topingki, bunda "
    r"$\dfrac{n^{2}-12}{n}$ ifodaning qiymati ham butun son "
    r"bo'lsin.",
    r"Shunday butun $n$ sonlarni topingki, bunda "
    r"$\dfrac{n^{3}-3n^{2}-24}{n}$ ifodaning qiymati natural son "
    r"bo'lsin.",
    r"Shunday natural $n$ sonlarni topingki, bunda "
    r"$\dfrac{n^{2}+n-12}{n}$ ifodaning qiymati butun son bo'lsin.",
    r"Shunday natural $n$ sonlarni topingki, bunda "
    r"$\dfrac{n^{2}-3n-18}{n}$ ifodaning qiymati ham natural son "
    r"bo'lsin.",
    r"$\dfrac{n^{2}-3n+10}{n}$ ifodaning qiymati butun son "
    r"bo'ladigan barcha $n$ natural sonlar yig'indisini toping.",
    r"Agar $n$ butun son bo'lsa, $\dfrac{n^{2}+4n+6}{n}$ ning "
    r"butun qiymatlari yig'indisini toping.",
    r"Agar $x=3$ bo'lsa, $\dfrac{49^{x}-25^{x}}{49^{x}+35^{x}}$ "
    r"ning qiymatini toping.",
    r"Agar $x=3$ bo'lsa, $\dfrac{81^{x}-16^{x}}{36^{x}-16^{x}}$ "
    r"ning qiymatini toping.",
]

# --- 103-110. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"$\dfrac{3n+1}{n-2}$ ifodaning qiymati natural son bo'ladigan "
    r"barcha $n$ natural sonlarni toping.",
    r"$\dfrac{5n+3}{n-3}$ ifodaning qiymati natural son bo'ladigan "
    r"barcha $n$ butun sonlarni toping.",
    r"$\dfrac{a^{3}-8}{a^{2}-2a}$ ifodaning qiymati butun son "
    r"bo'ladigan nechta natural $a$ soni mavjud?",
    r"$\dfrac{a^{3}-27}{a^{2}-3a}$ ifodaning qiymati natural "
    r"bo'ladigan nechta $a$ butun son mavjud?",
    r"Agar $(x+y)^{2}=18+xy$ bo'lsa,\\ "
    r"$\dfrac{(x+y)^{5}-x^{5}-y^{5}}{(x+y)^{3}-x^{3}-y^{3}}$ "
    r"ifodaning qiymatini toping. (Bu yerda $xy(x+y)\ne 0$.)",
    r"Agar $(x+y)^{2}=27+xy$ bo'lsa,\\ "
    r"$\dfrac{(x+y)^{5}-x^{5}-y^{5}}{(x+y)^{3}-x^{3}-y^{3}}$ "
    r"ifodaning qiymatini toping. (Bu yerda $xy(x+y)\ne 0$.)",
    r"Soddalashtiring:\\ "
    r"$\dfrac{(a-b)^{3}+(b-c)^{3}+(c-a)^{3}}"
    r"{(a-c)^{2}-(a-2b+c)^{2}}$",
    r"Soddalashtiring:\\ "
    r"$\dfrac{\left(a^{2}-b^{2}\right)^{3}+"
    r"\left(b^{2}-c^{2}\right)^{3}+\left(c^{2}-a^{2}\right)^{3}}"
    r"{(a-b)^{3}+(b-c)^{3}+(c-a)^{3}}$",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in SODDA:                                     # 1-85
        qosh(_m(x))
    for x in HISOB:                                     # 86-94
        qosh(_m(x))
    for x in MATN:                                      # 95-102
        qosh(x)
    for x in IQT:                                       # 103-110
        qosh(x)
    return m


# Kitobning 226--227-betlaridagi JAVOBLAR bo'limi.
KALIT = [
    r"$\dfrac{a}{b}$", r"$\dfrac{c}{a}$", r"$\dfrac{2x}{3y}$",
    r"$\dfrac{4a}{5b}$", "$2mn$", r"$\dfrac{a}{b}$",
    r"$\dfrac{mn}{5}$", r"$\dfrac{3}{ab}$", r"$\dfrac{x}{a}$",
    r"$\dfrac{x}{y}$", "$x-y$", "$a-5$", "$b+2a$", "$7x+5y$",
    r"$\dfrac{4}{c-2}$", r"$\dfrac{y}{x+7y}$",
    r"$\dfrac{1}{c+2}$", r"$\dfrac{x+y}{3}$",
    r"$\dfrac{a}{a+b}$", r"$\dfrac{-y}{y+5x}$",
    r"$\dfrac{1}{n-m}$", r"$\dfrac{x-y}{x+y}$",
    r"$\dfrac{x+1}{x-1}$", r"$\dfrac{x+2}{x-2}$",
    r"$\dfrac{1}{a+b}$", r"$\dfrac{a(x-7)}{x+7}$",
    r"$\dfrac{a+b}{5(a-b)}$", r"$\dfrac{y+2x}{y-2x}$",
    r"$\dfrac{1}{x-10}$", r"$\dfrac{1}{x-y}$",
    r"$\dfrac{xy}{x^{2}+y^{2}}$", r"$\dfrac{x^{2}-4}{x^{2}+4}$",
    r"$\dfrac{x+y-z}{x-y+z}$", r"$\dfrac{x-y+z}{x}$",
    r"$\dfrac{1}{a-3}$", r"$\dfrac{1}{x+3}$",
    r"$\dfrac{1}{m+10}$", "$x-1$", "$6+12a$",
    r"$\dfrac{a-1}{(a+1)^{2}}$", r"$\dfrac{3a}{8by}$",
    r"$\dfrac{6x}{5y^{3}}$", r"$\dfrac{5ay}{4bx}$",
    r"$\dfrac{a(a-2b)}{a+b}$", r"$\dfrac{x-y}{x^{3}y}$",
    r"$\dfrac{a+3b}{a+b}$", "$a^{2}$", "$x$", "$1$", "$2a+3b$",
    "$-x-2$", "$2x^{2}$", "$2y$", r"$\dfrac{2x}{x^{2}-4}$",
    r"$\dfrac{6}{a^{2}-9}$", r"$\dfrac{2a}{a^{2}-b^{2}}$",
    r"$\dfrac{11}{m^{2}+m-30}$",
    r"$\dfrac{-2y}{(x+y)(x-y)}$", r"$\dfrac{a+1}{a^{3}}$",
    r"$\dfrac{a+b}{a^{2}b^{2}}$", r"$\dfrac{22}{15(x-2)}$",
    r"$\dfrac{17a^{2}+13ab}{3(a+b)(a-b)}$",
    r"$\dfrac{x}{x^{2}-y^{2}}$", r"$\dfrac{3a}{a^{2}-b^{2}}$",
    r"$\dfrac{1}{x^{2}-1}$", r"$\dfrac{-25}{n^{2}-49}$",
    r"$\dfrac{a^{2}}{a^{2}-9b^{2}}$",
    r"$\dfrac{2x}{x^{2}-y^{2}}$", r"$\dfrac{3}{2x-3y}$",
    r"$\dfrac{c}{c+d}$", r"$\dfrac{x-y+1}{1-x-y}$",
    r"$\dfrac{a+b-c}{a-b-c}$", r"$\dfrac{b-1}{b+2}$",
    r"$\dfrac{b+1}{b-2}$", "$2$", "$3$",
    r"$\dfrac{x-2}{x^{2}-2x+4}$",
    r"$\dfrac{x^{2}+x+1}{x+1}$", "$x^{7}-1$", "$x^{10}+1$",
    "$1$", "$a$", r"$\dfrac{10+2c+d}{2c+d}$",
    r"$\dfrac{x-a}{x^{2}+x-a}$", r"$\dfrac{x-a}{x^{2}-x+a}$",
    "$100$", "$34$", "$-1$", "$-2{,}5$", r"$\dfrac{13}{25}$",
    "$5$", r"$\dfrac{1}{5}$", "$50$", "$36$",
    r"$\pm1;\ \pm2;\ \pm3;\ \pm4;\ \pm6;\ \pm12$",
    r"$6;\ 8;\ 12;\ 24$", r"$1;\ 2;\ 3;\ 4;\ 6;\ 12$",
    r"$9;\ 18$", "$18$", "$32$", r"$\dfrac{218}{343}$",
    r"$\dfrac{793}{64}$", r"$3;\ 9$",
    r"$4;\ 5;\ 6;\ 9;\ 12;\ 21;\ -3;\ -6;\ -15$",
    "2 ta", "2 ta", "$30$", "$45$", r"$\dfrac{3(c-a)}{4}$",
    "$(a+b)(b+c)(c+a)$",
]

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 19-MAVZU
%%  "Algebraik kasrlar (1-qism)"
%%  (216-227-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob19_asl.py
%%
%%  103--110-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_19-mavzu_asl.tex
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
              19.\ ALGEBRAIK KASRLAR (1-QISM)}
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
\begin{multicols}{3}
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
