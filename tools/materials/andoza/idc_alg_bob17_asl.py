# -*- coding: utf-8 -*-
"""IDC "1-kitob" 17-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ko'paytuvchilarga ajratish (1-qism)", 189--200-bet,
115 masala. Javob kaliti kitobning 199--200-betlaridan AYNAN
ko'chirilgan.

Kitobda 101--105-masalalar ISBOT talab qiladi; kalitda ularning
javobi yo'q, shuning uchun o'sha o'rinlar ochiq qoldirildi.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob17_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_17-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 17, 189, 200, 115
NOM = "Ko'paytuvchilarga ajratish (1-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (198-bet).
IQTIDORLI = 108

YOQ = r"\textit{(kitobda javob berilmagan)}"


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-40. Umumiy ko'paytuvchini qavsdan tashqariga chiqaring. --
UMUMIY = [
    "6+3a",
    "12a+15b",
    "14a-35b",
    "6a-12b+18c",
    "8a+12b-16c",
    "a+2ab",
    "ab+3ax",
    "xy+xy^{2}",
    "a^{2}b-b^{2}a",
    "6a^{3}b^{2}-8ab^{4}",
    "3x-x^{4}+2x^{2}",
    "12a^{4}b^{5}-21a^{2}b^{3}",
    "12a^{3}b^{2}-18ab+24ab^{2}",
    "2a^{2}b^{5}+6a^{3}b^{4}+4a^{5}b^{3}",
    r"5^{3}a^{4}+5^{4}a^{7}-5^{2}a^{3}",
    r"(a-b)\,(a+2b)+(a-b)\,(a+b)",
    r"(a+2b)+5a\,(a+2b)+3b(a+2b)",
    r"(2a-b)\,(a+4b)+(2a-b)\,(a-b)",
    r"(x+y)\,(5x-4y)-(x+y)\,(x+3y)",
    "(2x-y)(x-3y)-(2x-y)(2x+5y)",
    "(4y+3)(5y-4)-(4y+3)(2-3y)",
    "(6a-b)(a+3b)-(6a-b)(3a-4b)",
    r"3x\,(x-2y)-(x-2y)\,(x+y)",
    r"(a-3b)\,(a+2b)-(a-3b)\,(2a-b)",
    r"3x\,(x-3y)+(x-3y)\,(x+y)",
    r"(a-b)\left(x^{2}+2y^{2}\right)"
    r"+(b-a)\left(2x^{2}-y^{2}\right)",
    r"a^{2}\,(3x-4y)-b^{2}\,(4y-3x)",
    "(a-2b)(3a+b)+(2b-a)(4b-a)",
    "(3x-5y)(4x-3y)-(5y-3x)(2x+6y)",
    "(4x+y)(3x-2y)+(2y-3x)(5x+3y)",
    r"(a-b)^{2}+3\,(a-b)\,(a+b)",
    r"(4x-5y)^{2}-(4x-5y)\,(2x-y)",
    r"(a+b)\,(a-b)^{2}-(b-a)^{3}",
    "(a-b)^{4}(2a+b)^{5}-(b-a)^{5}(2a+b)^{4}",
    r"a\,(t-2)-(2b-bt)+\left(t^{2}-2t\right)",
    r"a\,(x-y)-(3x-3y)+\left(xy-x^{2}\right)",
    r"a\,(2x-5)-b\,(10-4x)+c\,(6x-15)",
    r"(x-2)\,(6a+9b)-(y-1)\,(18b+12a)",
    r"\left(a^{2}+2ab+b^{2}\right)-3\left(a^{2}+ab\right)",
    "x^{3}+x^{2}+x+1",
]

# --- 41-45. Hisoblang. ------------------------------------------
HISOB1 = [
    r"2156\cdot 68-2156\cdot 98+2156\cdot 30",
    r"1\tfrac{3}{5}\cdot 2\tfrac{1}{7}+1\tfrac{3}{5}\cdot"
    r"4\tfrac{2}{7}+1\tfrac{3}{5}\cdot 3\tfrac{4}{7}",
    r"1\tfrac{3}{7}\cdot 40+1\tfrac{3}{7}\cdot 16\tfrac{1}{7}"
    r"+1\tfrac{3}{7}\cdot 13\tfrac{6}{7}",
    r"2\cdot 6^{3}\cdot 11-6^{2}\cdot 11^{2}",
    r"25^{2}\cdot 8-3\cdot 25\cdot 8^{2}",
]

# --- 46-70. Guruhlash usuli yordamida ko'paytuvchilarga ajrating.
GURUH = [
    "ax+bx+ay+by",
    "ac+bd+ad+bc",
    "ac-2bd+2bc-ad",
    "ab-9-3b+3a",
    "x^{3}+4x^{2}+2x+8",
    "a^{3}+3a^{2}+a+3",
    "a^{4}-3a^{3}+2a-6",
    "7a^{2}-7ax+5x-5a",
    "a^{2}+ab^{2}-3ab-3b^{3}",
    "a^{3}-ab+2a^{2}b-2b^{2}",
    "40by-5ay+2ax-16bx",
    "4p^{4}-p^{2}q-4p^{2}q^{2}+q^{3}",
    "20bq^{2}+3ap-4bp-15aq^{2}",
    "5ab^{2}-10ab+25ab^{3}-50ab^{2}",
    "a^{2}c^{2}-a^{2}d+bd-bc^{2}",
    "a^{2}c+b^{2}d-a^{2}d-b^{2}c",
    "m^{2}+2mn+n^{2}-xm-xn",
    "m^{2}-2mn+n^{2}+bn-bm",
    "ax^{2}+bx^{2}+ay^{2}+by^{2}+az^{2}+bz^{2}",
    "a^{2}x-a^{2}y+b^{2}x-b^{2}y+c^{2}x-c^{2}y",
    "a^{2}-ab-ca+cb-3a+3b",
    "x^{2}-2xy-ax+2ay+4x-8y",
    "4x^{2}-2ay-4y+3by+2ax^{2}-3bx^{2}",
    "ax^{2}-bx^{2}+ay-by-cx^{2}-cy",
    "xy^{2}-x^{3}+16+4x-4x^{2}+4y^{2}",
]

# --- 71-80. Shartli qiymat va hisoblash. ------------------------
MATN1 = [
    r"Agar $a+b=7$ va $c+d=9$ bo'lsa, $ac+ad+bc+bd$ ning "
    r"qiymatini toping.",
    r"Agar $a-b=11$ va $c-d=4$ bo'lsa, $ac-ad-bc+bd$ ning "
    r"qiymatini toping.",
    r"Agar $a-b=7$ va $c+d=6$ bo'lsa, $bc-ac+bd-ad$ ning "
    r"qiymatini toping.",
    r"Agar $x^{2}-y=12$ va $y^{2}-x=6$ bo'lsa, "
    r"$x^{2}y^{2}-y^{3}-x^{3}+xy$ ning qiymatini toping.",
    r"Agar $a+b=10$ va $ab=8$ bo'lsa, "
    r"$a\left(b^{2}-1\right)+b\left(a^{2}-1\right)$ ning "
    r"qiymatini toping.",
    r"Hisoblang: $12\cdot 35+12\cdot 47+28\cdot 35+28\cdot 47$",
    r"Hisoblang: $23\cdot 34+23\cdot 35+17\cdot 33+17\cdot 36$",
    r"Hisoblang: $\tfrac{5}{6}\cdot 0{,}7+\tfrac{5}{6}\cdot"
    r"1{,}3+\tfrac{2}{3}\cdot 1{,}4+\tfrac{2}{3}\cdot 0{,}6$",
    r"Hisoblang: $60\cdot 73{,}2-35\cdot 73{,}2+26{,}8\cdot 40"
    r"-26{,}8\cdot 15$",
    r"Hisoblang: $111^{2}\cdot 9-9-9^{2}\cdot 111+111$",
]

# --- 81-100. Ko'paytuvchilarga ajrating. ------------------------
UCHHAD = [
    "x^{2}+3x+2",
    "x^{2}+5x+4",
    "x^{2}+6x+8",
    "x^{2}+7x+12",
    "x^{2}-3x-4",
    "x^{2}-6x+5",
    "x^{2}-9x+20",
    "x^{2}-3x-10",
    "x^{2}-4x-32",
    "x^{2}-12x-28",
    "a^{2}+3ab+2b^{2}",
    "a^{2}+7ab+12b^{2}",
    "a^{2}-15ab+50b^{2}",
    "a^{2}-8ab+15b^{2}",
    "a^{2}-13ab+42b^{2}",
    "2x^{2}+5x+3",
    "4x^{2}+9x+2",
    "3x^{2}+8x+4",
    "4a^{2}+7ab+3b^{2}",
    "5a^{2}+12ab+4b^{2}",
]

# --- 101-107. Isbot va natural sonli masalalar. -----------------
MATN2 = [
    r"$3^{k+1}+3^{k}$ soni 12 ga bo'linishini isbotlang.",
    r"$5^{2k+1}+25^{k}$ soni 150 ga bo'linishini isbotlang.",
    r"$k^{2}+k$ soni juft son bo'lishini isbotlang.",
    r"$36^{36}-36^{35}$ soni 180 ga bo'linishini isbotlang.",
    r"$15^{15}+15^{16}$ soni 120 ga bo'linishini isbotlang.",
    r"$a$, $b\in\mathbf{N}$ va $ab+a+b=76$ bo'lsa, $a+b$ ni "
    r"toping.",
    r"$a$, $b\in\mathbf{N}$ va $ab+a+b=186$ bo'lsa, $a+b$ ni "
    r"toping.",
]

# --- 108-115. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"$a$, $b\in\mathbf{N}$ va $ab+2a+2b=139$ bo'lsa, $a+b$ ni "
    r"toping.",
    r"Ko'paytuvchilarga ajrating:\\ $a^{2}b+a^{2}c+b^{2}a+b^{2}c"
    r"+c^{2}a+c^{2}b+2abc$",
    r"Ko'paytuvchilarga ajrating:\\ $x(y+z)^{2}+y(z+x)^{2}"
    r"+z(x+y)^{2}-4xyz$",
    r"Ko'paytuvchilarga ajrating:\\ $a^{2}b+a^{2}c+b^{2}c+b^{2}a"
    r"+c^{2}b+c^{2}a+3abc$",
    r"Ko'paytuvchilarga ajrating:\\ $\left(x^{2}+5x+3\right)^{2}"
    r"+4\left(x^{2}+5x+3\right)+3$",
    r"Ko'paytuvchilarga ajrating:\\ $\left(x^{2}+6x+4\right)^{2}"
    r"+5\left(x^{2}+6x+4\right)+4$",
    r"$x^{2}-xy-6y^{2}-11=0$ o'rinli bo'ladigan $x$ va $y$ "
    r"natural sonlarni toping.",
    r"$x^{2}-y^{2}+2x-2y-15=0$ o'rinli bo'ladigan $(x;y)$ natural "
    r"sonlarni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in UMUMIY:                                    # 1-40
        qosh(_m(x))
    for x in HISOB1:                                    # 41-45
        qosh(_m(x))
    for x in GURUH:                                     # 46-70
        qosh(_m(x))
    for x in MATN1:                                     # 71-80
        qosh(x)
    for x in UCHHAD:                                    # 81-100
        qosh(_m(x))
    for x in MATN2:                                     # 101-107
        qosh(x)
    for x in IQT:                                       # 108-115
        qosh(x)
    return m


# Kitobning 199--200-betlaridagi JAVOBLAR bo'limi.
# 101--105-masalalar isbot talab qiladi — javobi yo'q.
KALIT = [
    "$3(2+a)$", "$3(4a+5b)$", "$7(2a-5b)$", "$6(a-2b+3c)$",
    "$4(2a+3b-4c)$", "$a(1+2b)$", "$a(b+3x)$", "$xy(1+y)$",
    "$ab(a-b)$", r"$2ab^{2}\left(3a^{2}-4b^{2}\right)$",
    r"$x\left(3-x^{3}+2x\right)$",
    r"$3a^{2}b^{3}\left(4a^{2}b^{2}-7\right)$",
    r"$6ab\left(2a^{2}b-3+4b\right)$",
    r"$2a^{2}b^{3}\left(b^{2}+3ab+2a^{3}\right)$",
    r"$25a^{3}\left(5a+25a^{4}-1\right)$",
    "$(a-b)(2a+3b)$", "$(a+2b)(1+5a+3b)$", "$(2a-b)(2a+3b)$",
    "$(x+y)(4x-7y)$", "$(y-2x)(x+8y)$", "$2(4y+3)(4y-3)$",
    "$(6a-b)(-2a+7b)$", "$(x-2y)(2x-y)$", "$-(a-3b)^{2}$",
    "$(x-3y)(4x+y)$", r"$(a-b)\left(-x^{2}+3y^{2}\right)$",
    r"$(3x-4y)\left(a^{2}+b^{2}\right)$", "$(a-2b)(4a-3b)$",
    "$3(3x-5y)(2x+y)$", "$(2y-3x)(x+2y)$", "$2(a-b)(2a+b)$",
    "$2(4x-5y)(x-2y)$", "$2a(a-b)^{2}$", "$3a(a-b)^{4}(2a+b)^{4}$",
    "$(t-2)(a+b+t)$", "$(x-y)(a-3-x)$", "$(2x-5)(a+2b+3c)$",
    "$3(2a+3b)(x-2y)$", "$(a+b)(b-2a)$",
    r"$\left(x^{2}+1\right)(x+1)$",
    "0", "16", "100", "396", "200",
    "$(a+b)(x+y)$", "$(a+b)(c+d)$", "$(c-d)(a+2b)$",
    "$(a-3)(b+3)$", r"$\left(x^{2}+2\right)(x+4)$",
    r"$\left(a^{2}+1\right)(a+3)$",
    r"$\left(a^{3}+2\right)(a-3)$", "$(7a-5)(a-x)$",
    r"$(a-3b)\left(a+b^{2}\right)$",
    r"$\left(a^{2}-b\right)(a+2b)$", "$(5y-2x)(8b-a)$",
    r"$\left(4p^{2}-q\right)\left(p^{2}-q^{2}\right)$",
    r"$(4b-3a)\left(5q^{2}-p\right)$", "$5ab(1+5b)(b-2)$",
    r"$\left(a^{2}-b\right)\left(c^{2}-d\right)$",
    r"$\left(a^{2}-b^{2}\right)(c-d)$", "$(m+n-x)(m+n)$",
    "$(m-n)(m-n-b)$",
    r"$(a+b)\left(x^{2}+y^{2}+z^{2}\right)$",
    r"$(x-y)\left(a^{2}+b^{2}+c^{2}\right)$",
    "$(a-c-3)(a-b)$", "$(x-2y)(x-a+4)$",
    r"$\left(x^{2}-y\right)(4+2a-3b)$",
    r"$\left(x^{2}+y\right)(a-b-c)$",
    r"$(x+4)\left(y^{2}-x^{2}+4\right)$",
    "63", "44", "$-42$", "72", "70", "3280", "2760", "3", "2500",
    "102000",
    "$(x+1)(x+2)$", "$(x+4)(x+1)$", "$(x+2)(x+4)$",
    "$(x+3)(x+4)$", "$(x-4)(x+1)$", "$(x-5)(x-1)$",
    "$(x-5)(x-4)$", "$(x-5)(x+2)$", "$(x-8)(x+4)$",
    "$(x-14)(x+2)$", "$(a+2b)(a+b)$", "$(a+3b)(a+4b)$",
    "$(a-5b)(a-10b)$", "$(a-3b)(a-5b)$", "$(a-6b)(a-7b)$",
    "$(2x+3)(x+1)$", "$(x+2)(4x+1)$", "$(x+2)(3x+2)$",
    "$(a+b)(4a+3b)$", "$(a+2b)(5a+2b)$",
    YOQ, YOQ, YOQ, YOQ, YOQ,
    "16", "26", "20",
    "$(a+b)(b+c)(c+a)$", "$(x+y)(y+z)(z+x)$",
    "$(ab+bc+ac)(a+b+c)$",
    "$(x+1)(x+2)(x+3)(x+4)$", "$(x+1)(x+2)(x+4)(x+5)$",
    "$(7;2)$", "$(7;6)$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 17-MAVZU
%%  "Ko'paytuvchilarga ajratish (1-qism)"
%%  (189-200-betlar, 115 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob17_asl.py
%%
%%  108--115-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_17-mavzu_asl.tex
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
              17.\ KO'PAYTUVCHILARGA AJRATISH (1-QISM)}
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
