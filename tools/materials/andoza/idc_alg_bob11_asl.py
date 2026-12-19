# -*- coding: utf-8 -*-
"""IDC "1-kitob" 11-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Daraja va uning xossalari, darajali ifodalar (1-qism)",
120--128-bet, 115 masala. Javob kaliti kitobning 127--128-bet-
laridan AYNAN ko'chirilgan.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob11_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_11-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 11, 120, 128, 115
NOM = "Daraja va uning xossalari, darajali ifodalar (1-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (127-bet).
IQTIDORLI = 111


def _m(s: str) -> str:
    """Matematika rejimi; o'nli kasr verguli `{,}` ga aylanadi."""
    return "$" + s.replace(",", "{,}") + "$"


# --- 1-10. Ifodani daraja ko'rinishida tasvirlang. ---------------
DARAJA = [
    r"2\cdot 2\cdot 2\cdot 2\cdot 2",
    r"11\cdot 11\cdot 11\cdot 11",
    r"a\cdot a\cdot a\cdot a\cdot a",
    r"5\cdot 5\cdot 5\cdot 7\cdot 7\cdot 7\cdot 7",
    r"a\cdot a\cdot a\cdot a\cdot 3\cdot 3\cdot 3",
    r"a\cdot a\cdot a\cdot b\cdot b\cdot c\cdot c",
    r"\underbrace{a\cdot a\cdot\ldots\cdot a}_{12\ \text{ta}}",
    r"a\cdot a\cdot a+b\cdot b",
    r"a\cdot a\cdot b\cdot b\cdot b+a\cdot a\cdot a\cdot b\cdot b",
    r"\underbrace{a\cdot a\cdot a\cdot\ldots\cdot a}_{10\ \text{ta}}"
    r"+\underbrace{b\cdot b\cdot b\cdot\ldots\cdot b}_{15\ \text{ta}}",
]

# --- 11-30. Hisoblang. ------------------------------------------
HISOB1 = [
    "2^3+3^4",
    "4^3-2^5-3^2",
    "5^3+4^3-2^5",
    "1^{100}-2^3+4^2",
    "3^4+2^7-6^3",
    "-4^2-(-4)^2+(-2)^4",
    "(-2)^3-(-4)^0+2^4",
    "-5^3+(-6)^2-(-25)^0",
    "(-1)^5+(-1)^4+1000^0",
    "(-1)^{105}-(-1)^{106}+(-2)^6",
    r"(3^{-2}+2^{-1})\cdot\tfrac{18}{11}",
    "(7^{-1}-2):13",
    r"(4^{-2}+5^{-1})\cdot 80",
    r"(2^{-3}+3^{-2}):\tfrac{17}{24}",
    "(3^{-1}+5^{-2})(2^{-2}+7^{-1})",
    r"\left(\tfrac{3}{2}\right)^{-1}+\left(\tfrac{2}{3}\right)^{-2}",
    r"\left(\tfrac{5}{2}\right)^{3}\cdot 16",
    r"\left(\tfrac{2}{3}\right)^{3}\cdot 9",
    r"\left(\tfrac{5}{6}\right)^{-2}\cdot 25",
    r"\left(\tfrac{2}{3}\right)^{-2}\cdot 8",
]

# --- 31-50. Soddalashtiring. ------------------------------------
SODDA = [
    r"a^{12}\cdot a^{8}",
    r"a^{20}\cdot a^{4}",
    "a^{12}:a^{9}",
    "a^{21}:a^{20}",
    r"\left(a^{4}\right)^{3}",
    r"\left(a^{10}\right)^{3}",
    "(ab)^{3}",
    "(a^{2}b^{3})^{2}",
    r"\left(\tfrac{a}{b}\right)^{3}",
    r"\left(\tfrac{a^{2}}{b^{3}}\right)^{4}",
    r"a^{2}\cdot\left(\tfrac{a^{3}}{a}\right)^{2}",
    r"a^{3}\cdot(a^{2}\cdot a^{5})^{2}",
    r"a^{2}\cdot(a^{3})^{2}:a^{3}",
    r"(a^{4}b^{2}c^{3})^{2}\cdot(a^{2}b)^{3}",
    r"(a^{3})^{2}\cdot(a^{2})^{4}:(a^{5})^{2}",
    "(a^{2}b^{7})^{2}:(ab^{4})^{3}",
    r"\dfrac{(a^{3}b^{7})^{2}}{a^{2}b^{5}}",
    r"(ab^{2})^{3}\cdot\left(\tfrac{a^{2}}{b^{3}}\right)^{2}",
    r"\left(\dfrac{a^{2}b^{3}c}{ab^{2}c^{3}}\right)^{3}\cdot"
    r"\dfrac{a^{2}c^{7}}{b}",
    r"a^{3}b^{7}:\dfrac{(a^{2}b^{3})^{2}}{ab^{2}}",
]

# --- 51-65. Hisoblang. ------------------------------------------
HISOB2 = [
    r"\left(\tfrac{5}{2}\right)^{3}:\tfrac{25}{2}",
    r"\left(\tfrac{4}{3}\right)^{-3}:\tfrac{9}{8}",
    r"\left(\tfrac{3}{2}\right)^{-3}:\tfrac{8}{9}",
    r"\left(\tfrac{5}{4}\right)^{-3}\cdot\left(\tfrac{5}{8}\right)^{2}",
    r"\left(\tfrac{4}{3}\right)^{2}\cdot\left(\tfrac{1}{6}\right)^{3}",
    r"\left(7-5\cdot\left(\tfrac{4}{17}\right)^{0}\right)^{-2}",
    r"\left(\left(\tfrac{27}{19}\right)^{-1}-"
    r"\left(\tfrac{27}{4}\right)^{-1}\right)^{-1}\cdot 5",
    r"\left(3\cdot\left(\tfrac{3}{4}\right)^{-1}-"
    r"\left(\tfrac{1}{2}\right)^{-2}\right)\cdot 7+5",
    r"\left(\left(\tfrac{1}{6}\right)^{-2}-"
    r"30\cdot\left(\tfrac{7}{4}\right)^{0}\right)-1:6^{-3}",
    r"\left(\left(3^{-\frac{1}{4}}\right)^{-8}+"
    r"\left(\tfrac{5}{2}\right)^{0}\right)^{-2}",
    r"\left(\left(\tfrac{1}{3}\right)^{-2}-5\cdot 2^{-2}\cdot"
    r"\left(\tfrac{1}{0,5}\right)^{2}\right)^{-1}+\tfrac{1}{8}",
    r"\left(\left(\tfrac{6}{7}\right)^{-2}-"
    r"\left(\tfrac{4}{5}\right)^{0}\right):"
    r"\left(\left(\tfrac{1}{13}\right)^{-1}\right)",
    r"\left(\left(3^{-\frac{1}{2}}\right)^{4}+3\cdot"
    r"\left(\tfrac{3}{2}\right)^{-3}\right)^{-21}+"
    r"\left(7^{-\frac{1}{2}}\right)^{0}",
    r"\left(-(-1)^{4}\right)^{3}+\left(-(-1)^{3}\right)^{3}+"
    r"\left((-1)^{3}\right)^{3}",
    r"(-1)^{4}+\left(-(-1)^{2}\right)^{3}+\left(-(-1)^{5}\right)^{4}",
]

# --- 66-75. Asosi 2 bo'lgan daraja shaklida tasvirlang. ---------
ASOS2 = [
    r"2^{4}\cdot 4^{5}:8^{3}",
    "16^{12}:32^{8}",
    "1024^{5}:512^{5}",
    "(4^{3}:8)^{4}",
    r"\left(16^{7}:8^{8}\right)^{10}",
    r"\dfrac{4^{4}\cdot 256^{3}}{16^{2}\cdot 32^{3}}",
    "2^{9}+2^{9}",
    "2^{8}+2^{8}+2^{8}+2^{8}",
    r"\dfrac{1024^{5}}{32\cdot 256^{4}}",
    r"(2\cdot 4\cdot 8\cdot 16\cdot 32)^{5}",
]

# --- 76-85. Ko'rsatkichi 3 bo'lgan daraja shaklida tasvirlang. --
KORS3 = [
    "a^{9}",
    "a^{12}b^{6}",
    "64a^{3}",
    "27b^{9}",
    "125a^{3}b^{9}",
    "a^{12}b^{9}c^{30}",
    "216a^{21}b^{24}c^{27}",
    r"0,008\cdot a^{12}b^{9}",
    r"0,125\cdot a^{45}b^{60}",
    r"-\tfrac{27}{8}\cdot c^{45}\cdot n^{12}",
]

# --- 86-110. Hisoblang. -----------------------------------------
HISOB3 = [
    r"\dfrac{21^{4}}{3^{4}\cdot 7^{2}}",
    r"\dfrac{18^{5}}{2^{5}\cdot 3^{9}}",
    r"\dfrac{33^{12}}{3^{12}\cdot 11^{11}}",
    r"\dfrac{36^{4}}{2^{7}\cdot 3^{9}}",
    r"\dfrac{100^{5}}{2^{11}\cdot 5^{8}}",
    r"\dfrac{3^{2222}+3^{2222}+3^{2222}+3^{2222}}{3^{2223}}",
    r"\dfrac{2^{100}+2^{100}+2^{101}+2^{102}}{2^{99}+2^{99}+2^{99}}",
    r"\left(\tfrac{4}{5}\right)^{4}\cdot\left(\tfrac{15}{4}\right)^{3}",
    r"\left(1\tfrac{1}{3}\right)^{4}\cdot\left(2\tfrac{1}{4}\right)^{2}",
    r"(1,2)^{-3}:1,25^{4}",
    r"\left(1\tfrac{1}{4}\right)^{3}:(0,(5))^{2}\cdot(1,(7))^{2}",
    r"(-0,75)^{5}:\left(-1\tfrac{1}{5}\right)^{3}\cdot"
    r"\left(1\tfrac{7}{9}\right)^{2}",
    r"\tfrac{1}{625}\cdot\left(-3\tfrac{3}{4}\right)^{4}\cdot"
    r"\left(1\tfrac{3}{5}\right)^{2}\cdot\left(1\tfrac{2}{3}\right)^{3}",
    r"2^{10}\cdot\dfrac{2^{3}\cdot 3^{4}\cdot 5^{4}}"
    r"{6^{2}\cdot 8^{4}\cdot 10^{3}}",
    r"\dfrac{336^{3}\cdot 165^{4}}{88^{4}\cdot 210^{3}}",
    r"\dfrac{27^{3}\cdot 9^{5}}{81^{3}\cdot 3^{6}}+"
    r"\dfrac{6^{10}\cdot 9^{5}}{32^{2}\cdot 243^{4}}+"
    r"\dfrac{20^{4}}{8^{2}\cdot 25^{2}}",
    r"\dfrac{72^{6}\cdot 18^{3}}{96^{4}\cdot 9^{7}}+"
    r"\dfrac{77^{2}\cdot 99^{3}}{11^{5}\cdot 63^{2}}+1500^{0}",
    r"\dfrac{2^{-2}\cdot 5^{5}\cdot 10^{-3}}"
    r"{2^{-3}\cdot 5^{4}\cdot 10^{-2}}",
    r"\dfrac{2^{-5}\cdot 5^{-4}\cdot 10^{4}}"
    r"{2^{-3}\cdot 5^{-2}\cdot 10^{3}}",
    r"\left((-18)^{4}\right)^{5}:\left((-18)^{11}\right)^{2}-"
    r"\left(-\tfrac{1}{18}\right)^{2}",
    r"\left((-8)^{3}\right)^{10}:\left((-8)^{4}\right)^{8}+"
    r"\left(-\tfrac{1}{8}\right)^{2}",
    r"\dfrac{2\cdot 3^{21}-9^{10}}{27^{7}+3\cdot 9^{9}}",
    r"\dfrac{5\cdot 4^{10}+2\cdot 8^{7}}{2^{19}+4^{11}}",
    r"\dfrac{6^{10}-4^{6}\cdot(-3)^{9}}{12^{5}\cdot 3^{6}+"
    r"8^{4}\cdot 243^{2}}",
    r"\dfrac{4^{11}\cdot 3^{21}+8^{7}\cdot 81^{5}}"
    r"{4\cdot 32^{4}\cdot 243^{4}+27^{7}\cdot 2^{23}}",
]

# --- 111-115. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"$2^{x-2}=3^{y-5}$ tenglamada $x,y$ butun sonlar bo'lsa, "
    r"$x+y$ ning qiymatini toping.",
    r"$\left(\tfrac{a}{b}\right)^{n}=\tfrac{9}{16}$ ifodada "
    r"$a,b,n$ butun sonlar bo'lsa, $a+b+n$ ning eng katta manfiy "
    r"qiymatini toping.",
    r"$\left(\tfrac{a}{b}\right)^{-n}=\tfrac{9}{4}$ ifodada "
    r"$a,b,n$ butun sonlar bo'lsa, $a+b+n$ ning eng kichik natural "
    r"qiymatini toping.",
    r"$2^{100}$ soni 31 xonali bo'lsa, $5^{100}$ necha xonali son "
    r"bo'ladi?",
    r"Hisoblang: $(-1)^{1}+(-1)^{1+2}+(-1)^{1+2+3}+\ldots+"
    r"(-1)^{1+2+3+\ldots+9999}$",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for guruh in (DARAJA, HISOB1, SODDA, HISOB2, ASOS2, KORS3, HISOB3):
        for x in guruh:
            qosh(_m(x))
    for x in IQT:
        qosh(x)
    return m


# Kitobning 127--128-betlaridagi JAVOBLAR bo'limi (1-115).
KALIT = [
    "$2^{5}$", "$11^{4}$", "$a^{5}$", r"$5^{3}\cdot 7^{4}$",
    r"$a^{4}\cdot 3^{3}$", "$a^{3}b^{2}c^{2}$", "$a^{12}$",
    "$a^{3}+b^{2}$", "$a^{2}b^{3}+a^{3}b^{2}$", "$a^{10}+b^{15}$",
    "89", "23", "157", "9", "$-7$", "$-16$", "7", "$-90$", "1", "62",
    "1", r"$-\tfrac{1}{7}$", "21", r"$\tfrac{1}{3}$",
    r"$\tfrac{11}{75}$", r"$\tfrac{35}{12}$", "250",
    r"$\tfrac{8}{3}$", "36", "18",
    "$a^{20}$", "$a^{24}$", "$a^{3}$", "$a$", "$a^{12}$", "$a^{30}$",
    "$a^{3}b^{3}$", "$a^{4}b^{6}$", r"$\tfrac{a^{3}}{b^{3}}$",
    r"$\tfrac{a^{8}}{b^{12}}$", "$a^{6}$", "$a^{17}$", "$a^{5}$",
    "$a^{14}b^{7}c^{6}$", "$a^{4}$", "$ab^{2}$", "$a^{4}b^{9}$",
    "$a^{7}$", "$a^{5}b^{2}c$", "$b^{3}$",
    r"$\tfrac{5}{4}$", r"$\tfrac{3}{8}$", r"$\tfrac{1}{3}$",
    r"$\tfrac{1}{5}$", r"$\tfrac{2}{243}$", r"$\tfrac{1}{4}$", "9",
    "5", "$-210$", r"$\tfrac{1}{100}$", r"$\tfrac{3}{8}$",
    r"$\tfrac{1}{36}$", "2", "$-1$", "1",
    "$2^{5}$", "$2^{8}$", "$2^{5}$", "$2^{12}$", "$2^{40}$",
    "$2^{9}$", "$2^{10}$", "$2^{10}$", "$2^{13}$", "$2^{75}$",
    r"$\left(a^{3}\right)^{3}$", r"$\left(a^{4}b^{2}\right)^{3}$",
    "$(4a)^{3}$", "$(3b^{3})^{3}$", "$(5ab^{3})^{3}$",
    "$(a^{4}b^{3}c^{10})^{3}$", "$(6a^{7}b^{8}c^{9})^{3}$",
    "$(0,2a^{4}b^{3})^{3}$", "$(0,5a^{15}b^{20})^{3}$",
    r"$\left(-\tfrac{3}{2}c^{15}n^{4}\right)^{3}$",
    "49", "3", "11", r"$\tfrac{2}{3}$", r"$\tfrac{25}{2}$",
    r"$\tfrac{4}{3}$", r"$\tfrac{16}{3}$", r"$\tfrac{108}{5}$", "16",
    r"$\tfrac{32}{135}$", "20", r"$\tfrac{125}{288}$",
    r"$\tfrac{15}{4}$", r"$\tfrac{45}{16}$", r"$\tfrac{405}{8}$",
    "8", "12", "1", r"$\tfrac{1}{10}$", "0", r"$\tfrac{1}{32}$",
    r"$\tfrac{3}{2}$", "2", r"$\tfrac{1}{3}$", r"$\tfrac{1}{2}$",
    "7", "$-1$", "1", "70 xonali", "$-1$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 11-MAVZU
%%  "Daraja va uning xossalari, darajali ifodalar (1-qism)"
%%  (120-128-betlar, 115 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob11_asl.py
%%
%%  111--115-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_11-mavzu_asl.tex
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
              11.\ DARAJA VA UNING XOSSALARI (1-QISM)}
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
