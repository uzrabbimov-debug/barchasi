# -*- coding: utf-8 -*-
"""IDC "1-kitob" 7-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "O'nli kasrlar, davriy o'nli kasrlar. Haqiqiy sonlar ustida
amallar", 70--78-bet, 128 masala. Javob kaliti kitobning 77--78-bet-
laridan AYNAN ko'chirilgan.

Mavzuda chizma yo'q. Kitobning O'Z sarlavhalari saqlangan
("1-15. O'nli kasrlarni oddiy kasr ko'rinishida tasvirlang." kabi) --
ular `idc_alg_bob7_qollanma.py` da misol turiga aylanadi.

O'nli kasr verguli matematika rejimida `{,}` bilan yoziladi (aks
holda LaTeX vergul ortidan bo'sh joy qo'yadi), shuning uchun `_m()`
yordamchisi barcha vergullarni almashtiradi.

    python tools/materials/andoza/idc_alg_bob7_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_7-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 7, 70, 78, 128
NOM = "O'nli kasrlar, davriy o'nli kasrlar. Haqiqiy sonlar ustida amallar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (76-bet).
IQTIDORLI = 121


def _m(s: str) -> str:
    """Matematika rejimi; o'nli kasr verguli `{,}` ga aylanadi."""
    return "$" + s.replace(",", "{,}") + "$"


def _kasr(s: int, m: int) -> str:
    return r"\tfrac{%d}{%d}" % (s, m)


def _aralash(b: int, s: int, m: int) -> str:
    return r"%d\tfrac{%d}{%d}" % (b, s, m)


# --- 1-15. O'nli kasrlarni oddiy kasr ko'rinishida tasvirlang. ---
ONLI = ["0,5", "0,25", "0,75", "0,125", "0,375", "0,625", "0,875",
        "2,44", "2,15", "23,45", "12,092", "1,0005", "0,48", "1,72",
        "12,88"]

# --- 16-25. Berilgan oddiy kasrlarni o'nli kasrga aylantiring. ---
# (butun qismi yo'q bo'lsa -- None)
ODDIY = [(1, 1, 5), (1, 3, 20), (2, 12, 25), (1, 3, 40), (25, 17, 20),
         (4, 3, 20), (7, 7, 8), (4, 4, 125), (None, 77, 200),
         (8, 41, 250)]

# --- 26-90. Amallarni bajaring. ----------------------------------
AMAL = [
    "2,1+3,7",
    "3,2+1,52",
    "2,14+12,4",
    "2,8+13,68+4,12",
    "1,23+2,145+11,2",
    "3,21-2,02",
    "2,84-1,2",
    "8,7-1,96",
    "3,2-1,54+1,2",
    "3-1,124+3,14",
    r"1,2\cdot 15",
    r"3,2\cdot 17",
    r"1,7\cdot 21",
    r"3,08\cdot 12+2,1\cdot 2",
    r"1,21\cdot 11+3,2\cdot 4",
    "7,2:3",
    "124,74:9",
    "15,6:8",
    "12,6:4+3,24:8",
    "3,9:12-2,1:14",
    r"1,2\cdot 3,4",
    r"2,15\cdot 1,24",
    r"1,24\cdot 2,1+3,14\cdot 2,5",
    r"1,32\cdot 3,1-1,2\cdot 2,1",
    r"2,3\cdot 1,51+2,7\cdot 1,2-1,3\cdot 2,11",
    "2,24:0,04",
    "19,2:0,08",
    "16,8:0,12",
    "27,15:0,6",
    "41:0,8",
    r"0,047\cdot 100",
    r"0,0053\cdot 1000",
    r"0,51\cdot 0,1",
    r"21,5\cdot 0,0001",
    "0,48:0,1",
    "0,057:0,01",
    "0,072:0,001",
    "248,13:10",
    "16,24:100",
    "0,473:100",
    r"\dfrac{0,002}{0,0008}+\dfrac{0,003}{0,00006}-\dfrac{1}{0,001}",
    r"\dfrac{0,017}{0,00034}+\dfrac{0,0021}{0,000042}+\dfrac{50}{0,008}",
    r"3,005\cdot 100-29,05:0,1+420\cdot 0,01",
    r"0,403\cdot 100-303:10+2,4:0,1-3,4:0,1",
    "(1,37+1,87):1,2+3,51:2,7",
    r"(7,2:2,4+0,4)\cdot(1,2-20\cdot 0,045)",
    r"(2,5\cdot 2,6+1,2):0,77-2,8125\cdot 3,2",
    "(2,772:1,32+4,05:4,5):(0,14+21:42)",
    r"(2,41\cdot 1,07+0,6213):(0,6+0,125\cdot 8)",
    r"(1,4\cdot 2,7+0,35\cdot 5,2):(0,23+0,03\cdot 4)",
    r"\left(\tfrac{2}{3}+0,5\right):1\tfrac{1}{6}-2,35:0,5",
    r"(0,03\cdot 0,3+0,891):2\tfrac{1}{4}+\tfrac{3}{8}\cdot 1,6",
    r"(0,1\cdot 0,001-0,0005):0,4\cdot 100+\tfrac{44}{7}\cdot 0,175",
    r"\left(2,7+\tfrac{1}{2}\cdot 0,6\right):"
    r"\left(1,7\cdot\tfrac{2}{3}-0,4\cdot\tfrac{4}{3}\right)",
    r"\left(\tfrac{2}{7}+0,2:\tfrac{4}{5}\right)\cdot"
    r"\left(\tfrac{4}{9}\cdot 2,1-\tfrac{7}{3}:4,5\right)",
    r"\dfrac{0,021\cdot 1,3\cdot 0,32}{2,1\cdot 0,26\cdot 4,8}",
    r"\dfrac{4,9\cdot 64\cdot 0,015}{21\cdot 0,4\cdot 0,028}",
    r"\dfrac{2,7\cdot 3,6\cdot 0,84}{1,8\cdot 6,3\cdot 1,08}",
    r"\dfrac{0,44\cdot 2,7\cdot 3,24}{6,6\cdot 2,43\cdot 0,08}",
    r"\dfrac{1,1\cdot 2,2\cdot 3,3}{4,4\cdot 5,5\cdot 6,6}",
    r"\dfrac{0,04\cdot 0,13+0,04\cdot 0,17}"
    r"{0,12\cdot 0,11+0,12\cdot 0,19}",
    r"\dfrac{0,48\cdot 1,92-0,48\cdot 0,48}"
    r"{0,48\cdot 0,96+0,48\cdot 1,44}",
    r"\dfrac{3,2\cdot 5,7+3,2\cdot 4,3}{2,4\cdot 76+2,4\cdot 24}",
    r"\dfrac{2,7\cdot 2,7+2,7\cdot 7,2}{1,8\cdot 1,8+1,8\cdot 8,1}",
    r"\dfrac{2,3\cdot 4,3+2,3\cdot 6,3+2,3\cdot 8,3}"
    r"{4,6\cdot 3,3+4,6\cdot 7,3+4,6\cdot 8,3}",
]

# --- 91-100. Davriy kasrlarni oddiy kasr ko'rinishida tasvirlang. -
DAVRIY = ["0,(7)", "1,(15)", "0,(45)", "2,(75)", "2,3(1)", "2,4(6)",
          "6,8(3)", "3,22(6)", "1,5(09)", "2,8(09)"]

# --- 101-105. Oddiy kasrlarni davriy kasr ko'rinishiga keltiring. -
KELTIR = [(4, 2, 3), (3, 8, 11), (5, 23, 33), (2, 11, 15), (6, 17, 75)]

# --- 106-110. Sonlarni taqqoslang. -------------------------------
TAQQOS = [
    r"a=0,7(27);\quad b=0,(72);\quad c=0,(7272)",
    r"a=0,72(2);\quad b=0,7(2);\quad c=0,(72)",
    r"a=0,54(44);\quad b=0,5(444);\quad c=0,(54)",
    r"a=1,3(23);\quad b=1,(323);\quad c=1,32(23)",
    r"a=7,7(78);\quad b=7,(778);\quad c=7,77(8)",
]

# --- 111-115. Hisoblang. -----------------------------------------
HISOB = [
    r"\dfrac{1,(6):\tfrac{5}{6}+2\tfrac{3}{4}\cdot 0,(72)}{0,76+1,24}",
    r"\dfrac{9,44\cdot 0,2(3)+8,56\cdot 0,2(3)}"
    r"{20,41\cdot\tfrac{49}{60}-2,41:1\tfrac{11}{49}}+\dfrac{5}{7}",
    r"\dfrac{0,(9)+1,(9)+2,(9)+\ldots+9,(9)}"
    r"{4\cdot 0,(09):\tfrac{8}{11}}\cdot 0,1",
    r"\dfrac{\left(1\tfrac{1}{7}+2\tfrac{2}{7}+\ldots+"
    r"7\tfrac{7}{7}\right)\cdot 0,(4)}"
    r"{(0,4\cdot 0,17+0,4\cdot 0,15):0,09}",
    r"\dfrac{\dfrac{0,75}{0,25}+\dfrac{0,48}{0,16}}"
    r"{\dfrac{3}{22}\left(\dfrac{0,(77)}{0,(21)}+"
    r"\dfrac{0,2(3)}{0,(63)}:0,1\right)}",
]

# --- 116-128. Matnli masalalar (vergul qo'lda `{,}`). ------------
MATNLI = [
    r"$a-\dfrac{4}{25}$ ifodaning qiymati natural son bo'lsa, "
    r"$a$ ning kasr qismini toping.",
    r"$a+\dfrac{5}{8}$ ifodaning qiymati natural son bo'lsa, "
    r"$a$ ning kasr qismini toping.",
    r"$30-29{,}9+29{,}8-29{,}7+\ldots+0{,}2-0{,}1$ ning qiymatini "
    r"hisoblang.",
    r"$40-39{,}8+39{,}6-39{,}4+\ldots+30{,}4-30{,}2$ ning qiymatini "
    r"hisoblang.",
    r"$90{,}0-89{,}5+89{,}0-88{,}5+\ldots+41{,}0-40{,}5$ ni "
    r"hisoblang.",
    r"$\tfrac{1}{6}$ soni o'nli kasr ko'rinishida yozilganda "
    r"verguldan keyingi 1201-o'rinda turgan raqamini aniqlang.",
    r"$\tfrac{1}{7}$ son o'nli kasr ko'rinishida yozilganda "
    r"verguldan keyingi 900-o'rinda turgan raqamini aniqlang.",
    r"$\tfrac{1}{7}=0{,}(142857)$ tenglikdan foydalanib, "
    r"$\tfrac{6}{7}$ kasrni davriy kasrga aylantiring.",
    r"$\tfrac{2}{13}=0{,}(153846)$ tenglikdan foydalanib, "
    r"$\tfrac{11}{13}$ kasrni davriy kasrga aylantiring.",
    r"Bo'lishni bajarmasdan $\tfrac{25}{198}$ soni davri uzunligini "
    r"toping.",
    r"$\sqrt{0{,}(a)}=0{,}(b)$ tenglik to'g'ri bo'ladigan $a,b$ "
    r"raqamlarni toping.",
    r"$2a+\tfrac{1}{2}$ natural son bo'lsa, $a$ ning kasr qismini "
    r"toping.",
    r"$2a+\tfrac{1}{4}$ natural son bo'lsa, $a$ ning kasr qismini "
    r"toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        a((n, matn))

    for x in ONLI:                       # 1-15
        qosh(_m(x))
    for b, s, mx in ODDIY:               # 16-25
        qosh(_m(_kasr(s, mx) if b is None else _aralash(b, s, mx)))
    for x in AMAL:                       # 26-90
        qosh(_m(x))
    for x in DAVRIY:                     # 91-100
        qosh(_m(x))
    for b, s, mx in KELTIR:              # 101-105
        qosh(_m(_aralash(b, s, mx)))
    for x in TAQQOS:                     # 106-110
        qosh(_m(x))
    for x in HISOB:                      # 111-115
        qosh(_m(x))
    for x in MATNLI:                     # 116-128
        qosh(x)
    return m


# Kitobning 77--78-betlaridagi JAVOBLAR bo'limi (1-128).
KALIT = [
    r"$\tfrac{1}{2}$", r"$\tfrac{1}{4}$", r"$\tfrac{3}{4}$",
    r"$\tfrac{1}{8}$", r"$\tfrac{3}{8}$", r"$\tfrac{5}{8}$",
    r"$\tfrac{7}{8}$", r"$2\tfrac{11}{25}$", r"$2\tfrac{3}{20}$",
    r"$23\tfrac{9}{20}$", r"$12\tfrac{23}{250}$",
    r"$1\tfrac{1}{2000}$", r"$\tfrac{12}{25}$", r"$1\tfrac{18}{25}$",
    r"$12\tfrac{22}{25}$",
    "1,2", "1,15", "2,48", "1,075", "25,85", "4,15", "7,875", "4,032",
    "0,385", "8,164",
    "5,8", "4,72", "14,54", "20,6", "14,575", "1,19", "1,64", "6,74",
    "2,86", "5,016", "18", "54,4", "35,7", "41,16", "26,11", "2,4",
    "13,86", "1,95", "3,555", "0,175", "4,08", "2,666", "10,454",
    "1,572", "3,97", "56", "240", "140", "45,25", "51,25", "4,7",
    "5,3", "0,051", "0,00215", "4,8", "5,7", "72", "24,813", "0,1624",
    "0,00473", "-947,5", "6350", "14,2", "0", "4", "1,02", "1",
    "4,6875", "2", "16", "-3,7", "1", "1", "5",
    r"$\tfrac{2}{9}$", r"$\tfrac{1}{300}$", "20", r"$\tfrac{2}{3}$",
    "3", "0,05", r"$\tfrac{1}{3}$", "0,6", r"$\tfrac{2}{15}$",
    r"$\tfrac{3}{2}$", "0,5",
    r"$\tfrac{7}{9}$", r"$1\tfrac{5}{33}$", r"$\tfrac{5}{11}$",
    r"$2\tfrac{25}{33}$", r"$2\tfrac{14}{45}$", r"$2\tfrac{7}{15}$",
    r"$6\tfrac{5}{6}$", r"$3\tfrac{17}{75}$", r"$1\tfrac{28}{55}$",
    r"$2\tfrac{89}{110}$",
    "4,(6)", "3,(72)", "5,(69)", "2,7(3)", "6,22(6)",
    "$a=b=c$", "$a=b<c$", "$a=b<c$", "$c<a<b$", "$b<a<c$",
    "2", "1", "11", "10", "6",
    "0,16", "0,375", "15", "5", "25",
    "6", "7", "0,(857142)", "0,(846153)", "2",
    "$(1;3)$, $(4;6)$, $(9;9)$",
    "0,25 yoki 0,75", "0,375 yoki 0,875",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 7-MAVZU
%%  "O'nli kasrlar, davriy o'nli kasrlar. Haqiqiy sonlar ustida
%%   amallar" (70-78-betlar, 128 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob7_asl.py
%%
%%  121--128-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_7-mavzu_asl.tex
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
              7.\ O'NLI KASRLAR. HAQIQIY SONLAR USTIDA AMALLAR}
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
