# -*- coding: utf-8 -*-
"""IDC "1-kitob" 12-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Daraja va uning xossalari, darajali ifodalar (2-qism)",
130--139-bet, 110 masala. Javob kaliti kitobning 139-betidan
AYNAN ko'chirilgan.

Mavzuda chizma yo'q.

KITOBNING KAMCHILIGI: 84-masalada $(0,08)^x$ berilgan, ya'ni
$0,08=2\\cdot 5^{-2}$, demak javob $ab^{-2}$ bo'lishi kerak; kalitda
esa $a^{2}b^{-2}$ (bu $0,16$ ga mos keladi) turadi. Shart ham,
kalit ham AYNAN bosilganidek ko'chirildi.

    python tools/materials/andoza/idc_alg_bob12_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_12-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 12, 130, 139, 110
NOM = "Daraja va uning xossalari, darajali ifodalar (2-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (138-bet).
IQTIDORLI = 106


def _m(s: str) -> str:
    return "$" + s.replace(",", "{,}") + "$"


# --- 1-10. "x^a = ... va y^b = ... bo'lsa, ... toping." ----------
# (asos, qiymat, asos, qiymat, so'ralgan ifoda)
JUFT = [
    ("2^{a}", "16", "3^{b}", "9", "a-b"),
    ("2^{a}", "32", "5^{b}", "125", "a+b"),
    ("3^{a}", "81", "2^{b}", "8", "ab"),
    ("5^{a}", "625", r"3^{b}", r"\tfrac{1}{9}", "a+b"),
    ("7^{a}", "343", r"2^{b}", r"\tfrac{1}{8}", r"\tfrac{a}{b}"),
    ("2^{a}", "0,5", r"3^{b}", r"\tfrac{1}{27}", "a-b"),
    ("4^{a}", "16", r"2^{b}", r"\tfrac{1}{16}", "ab"),
    ("11^{a}", "1331", "7^{b}", "343", "a+b"),
    ("13^{a}", "169", "3^{b}", "729", "a-b"),
    (r"17^{a}", r"\tfrac{1}{289}", r"3^{b}", r"\tfrac{1}{243}", "ab"),
]

# --- 11-15. "p^x = ... va p^y = ... bo'lsa, x+y ni toping." -----
JUFT2 = [
    ("2^{x}", r"\tfrac{64}{9}", "2^{y}", "9"),
    ("2^{x}", r"\tfrac{16}{3}", "2^{y}", "3"),
    ("5^{x}", r"\tfrac{125}{6}", "5^{y}", "750"),
    ("7^{x}", r"\tfrac{343}{4}", "7^{y}", "28"),
    ("11^{x}", r"\tfrac{11}{4}", "11^{y}", "484"),
]

# --- 16-20. "p^x = k bo'lsa, (m^x)/(n^x) ni toping." ------------
NISBAT = [("2^{x}", "7", "12", "3"), ("3^{x}", "8", "18", "2"),
          ("3^{x}", "5", "24", "8"), ("2^{x}", "5", "44", "11"),
          ("5^{x}", "3", "200", "8")]

# --- 21-25. Sonni xona birliklari yig'indisi ko'rinishida. ------
XONA = ["32586", "45215", "10254", "12010", "30040"]

# --- 26-30. Hisoblang. -----------------------------------------
YOYIQ = [
    r"10^{4}+2\cdot 10^{3}+5\cdot 10^{2}+6\cdot 10+2",
    r"3\cdot 10^{4}+4\cdot 10^{3}+7\cdot 10^{2}+5\cdot 10+1",
    r"10^{4}+5\cdot 10^{2}+4\cdot 10+8",
    r"8\cdot 10^{4}+2\cdot 10^{3}+2",
    r"3\cdot 10^{4}+8\cdot 10+4",
]

# --- 31-40. Sonlarni standart shaklga keltiring. ----------------
STANDART = ["125,6", "120000", "2100,5", "0,00087", "0,073",
            "2345,6", "0,00001", r"24\cdot 10^{5}",
            r"0,003\cdot 10^{-5}", r"225\cdot 10^{-7}"]

# --- 41-45. Hisoblang va natijani standart shaklda tasvirlang. --
STANDART_AMAL = [
    r"\left(2,4\cdot 10^{-5}\right)\cdot\left(15\cdot 10^{3}\right)",
    r"\left(0,25\cdot 10^{7}\right)\cdot\left(24\cdot 10^{-4}\right)",
    r"\left(240\cdot 10^{-2}\right)\cdot\left(3\cdot 10^{5}\right)",
    r"\left(0,0004\cdot 10^{7}\right)\cdot\left(2\cdot 10^{-3}\right)",
    r"\left(0,005\cdot 10^{-3}\right)\cdot\left(48\cdot 10^{3}\right)",
]

# --- 46-55. Sonlarning natural bo'luvchilari sonini toping. -----
BOLUVCHI = [
    r"2^{10}\cdot 3^{4}\cdot 4^{5}",
    r"4^{5}\cdot 9^{2}",
    r"6^{4}\cdot 16^{3}",
    r"9^{2}\cdot 125^{3}",
    r"49^{5}\cdot 27^{4}",
    r"343^{2}\cdot 32^{2}",
    r"6^{10}:(2^{5}\cdot 3^{4})",
    r"\left(2^{10}\cdot 3^{12}\right):\left(4^{4}\cdot 27^{3}\right)",
    "18^{4}:6^{3}",
    "48^{5}:18^{2}",
]

# --- 56-65. Necha xonali va raqamlari yig'indisi. ---------------
XONALI = [
    r"2^{19}\cdot 25^{10}",
    r"4^{13}\cdot 125^{8}",
    r"16^{4}\cdot 125^{3}",
    r"32^{5}\cdot 25^{12}",
    r"256^{3}\cdot 5^{26}",
    r"2^{10}\cdot 6^{4}\cdot 25^{7}",
    r"16^{5}\cdot 15^{2}\cdot 125^{6}",
    r"12^{4}\cdot 2^{5}\cdot 25^{7}",
    r"75^{4}\cdot 16^{3}\cdot 625",
    r"64^{6}\cdot 125^{12}\cdot 10^{200}",
]

# --- 66-75. Sonlarni taqqoslang. -------------------------------
TAQQOS = [
    ("2^{49}", "4^{25}"), ("3^{17}", "27^{6}"),
    ("11^{101}", "121^{50}"), ("8^{12}", "16^{8}"),
    ("27^{9}", "9^{27}"), ("5^{34}", "23^{17}"),
    ("4^{48}", "15^{24}"), ("3^{100}", "82^{25}"),
    ("4^{48}", "60^{16}"), ("12^{28}", "4^{56}"),
]

# --- 76-80. Sonlarni o'sish tartibida joylashtiring. ------------
TARTIB = [
    ("2^{24}", "4^{13}", "8^{7}"),
    ("3^{36}", "9^{19}", "27^{11}"),
    ("2^{45}", "16^{11}", "32^{10}"),
    ("5^{24}", "25^{13}", "625^{7}"),
    ("8^{17}", "16^{12}", "32^{10}"),
]

# --- 81-105. Matnli/aralash masalalar. -------------------------
MATN = [
    r"$2^{x}=a$ va $3^{x}=b$ bo'lsa, $24^{x}$ ni $a$ va $b$ orqali "
    r"ifodalang.",
    r"$2^{x}=a$ va $3^{x}=b$ bo'lsa, $36^{x}$ ni $a$ va $b$ orqali "
    r"ifodalang.",
    r"$2^{x}=a$, $3^{x}=b$ va $5^{x}=c$ bo'lsa, $120^{x}$ sonini "
    r"$a$, $b$ va $c$ orqali ifodalang.",
    r"$2^{x}=a$ va $5^{x}=b$ bo'lsa, $(0{,}08)^{x}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"$2^{x}=a$ va $5^{x}=b$ bo'lsa, $0{,}32^{x}$ ni $a$ va $b$ "
    r"orqali ifodalang.",
    r"$2^{x}=7$ bo'lsa, $4^{x-1}$ ni hisoblang.",
    r"$3^{x}=5$ bo'lsa, $9^{x+1}$ ni hisoblang.",
    r"$2^{x}=3$ bo'lsa, $2^{x+1}+4^{x}$ ning qiymatini toping.",
    r"$3^{x}=4$ bo'lsa, $3^{x+2}+9^{x}$ ning qiymatini toping.",
    r"$2^{x}=6$ bo'lsa, $2^{x-1}+2^{x}$ ning qiymatini toping.",
    r"$3^{x}=12$ bo'lsa, $3^{x+1}+3^{x-1}$ ning qiymatini toping.",
    r"$5^{x}=a$ bo'lsa, $25^{x-1}$ ni $a$ orqali ifodalang.",
    r"$3^{x}=b$ bo'lsa, $3^{2x+1}$ ni $b$ orqali ifodalang.",
    r"$2^{x}=a$ bo'lsa, $2^{x+1}+2^{x+2}$ ni $a$ orqali ifodalang.",
    r"$3^{x+1}=2$ bo'lsa, $9^{x+2}$ ning qiymatini toping.",
    r"$2^{x+1}=5$ bo'lsa, $2^{x}+2^{x+1}+2^{x+2}$ ni hisoblang.",
    r"$2^{x+1}=a$ bo'lsa, $4^{x}$ ni $a$ orqali ifodalang.",
    r"$3^{x-1}=a$ bo'lsa, $3^{x}+3^{x+1}+3^{x+2}$ ni $a$ orqali "
    r"ifodalang.",
    r"$2^{300}$, $3^{200}$ va $7^{100}$ sonlarini o'sish tartibida "
    r"joylashtiring.",
    r"$2^{400}$, $3^{300}$ va $5^{200}$ sonlarini o'sish tartibida "
    r"joylashtiring.",
    r"$2^{a}=31$, $3^{b}=244$ va $5^{c}=624$ bo'lsa, $a$, $b$, $c$ "
    r"sonlarini o'sish tartibida joylashtiring.",
    r"$2^{a}=33$, $3^{b}=80$ va $5^{c}=626$ bo'lsa, $a$, $b$, $c$ "
    r"sonlarini o'sish tartibida joylashtiring.",
    r"Hisoblang: $0{,}23\cdot 10^{-3}+0{,}02\cdot 10^{-2}$",
    r"Hisoblang: $1{,}25\cdot 10^{-4}+1{,}1\cdot 10^{-3}$",
    r"Hisoblang: $121200+2{,}121\cdot 10^{4}$",
]

# --- 106-110. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"$12^{x+y}=\tfrac{81}{4}$ va $12^{2x-y}=\tfrac{256}{3}$ "
    r"bo'lsa, $x$ ning qiymatini toping.",
    r"$2^{a}=27$; $3^{b}=4$ bo'lsa, $ab$ ni toping.",
    r"$2^{a}=9$; $3^{b}=25$; $5^{c}=8$ bo'lsa, $abc$ ni toping.",
    r"$\begin{cases}2^{x}\cdot 5^{y}=20\\ 2^{y}\cdot 5^{x}=500"
    r"\end{cases}$ bo'lsa, $x+y$ ni toping.",
    r"$\begin{cases}3^{x}\cdot 5^{y}=45\\ 3^{y}\cdot 5^{x}=75"
    r"\end{cases}$ bo'lsa, $x+y$ ni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for a1, v1, a2, v2, sor in JUFT:                    # 1-10
        qosh(r"$%s=%s$ va $%s=%s$ bo'lsa, $%s$ ning qiymatini "
             r"toping." % (a1, v1, a2, v2, sor))
    for a1, v1, a2, v2 in JUFT2:                        # 11-15
        qosh(r"$%s=%s$ va $%s=%s$ bo'lsa, $x+y$ ning qiymatini "
             r"toping." % (a1, v1, a2, v2))
    for asos, qiy, m1, m2 in NISBAT:                    # 16-20
        qosh(r"$%s=%s$ bo'lsa, $\dfrac{%s^{x}}{%s^{x}}$ ning "
             r"qiymatini toping." % (asos, qiy, m1, m2))
    for x in XONA:                                      # 21-25
        qosh("$%s$" % x)
    for x in YOYIQ:                                     # 26-30
        qosh(_m(x))
    for x in STANDART:                                  # 31-40
        qosh(_m(x))
    for x in STANDART_AMAL:                             # 41-45
        qosh(_m(x))
    for x in BOLUVCHI:                                  # 46-55
        qosh(_m(x))
    for x in XONALI:                                    # 56-65
        qosh(_m(x))
    for a, b in TAQQOS:                                 # 66-75
        qosh(r"$a=%s$ va $b=%s$" % (a, b))
    for a, b, c in TARTIB:                              # 76-80
        qosh(r"$a=%s$; $b=%s$; $c=%s$" % (a, b, c))
    for x in MATN:                                      # 81-105
        qosh(x)
    for x in IQT:                                       # 106-110
        qosh(x)
    return m


# Kitobning 139-betidagi JAVOBLAR bo'limi (1-110).
KALIT = [
    "2", "8", "12", "2", "$-1$", "2", "$-8$", "6", "$-4$", "10",
    "6", "4", "6", "4", "3", "49", "64", "5", "25", "9",
    r"$3\cdot 10^{4}+2\cdot 10^{3}+5\cdot 10^{2}+8\cdot 10+6$",
    r"$4\cdot 10^{4}+5\cdot 10^{3}+2\cdot 10^{2}+1\cdot 10+5$",
    r"$1\cdot 10^{4}+2\cdot 10^{2}+5\cdot 10+4$",
    r"$1\cdot 10^{4}+2\cdot 10^{3}+1\cdot 10$",
    r"$3\cdot 10^{4}+4\cdot 10$",
    "12562", "34751", "10548", "82002", "30084",
    r"$1,256\cdot 10^{2}$", r"$1,2\cdot 10^{5}$",
    r"$2,1005\cdot 10^{3}$", r"$8,7\cdot 10^{-4}$",
    r"$7,3\cdot 10^{-2}$", r"$2,3456\cdot 10^{3}$", "$10^{-5}$",
    r"$2,4\cdot 10^{6}$", r"$3\cdot 10^{-8}$",
    r"$2,25\cdot 10^{-5}$",
    r"$3,6\cdot 10^{-1}$", r"$6\cdot 10^{3}$", r"$7,2\cdot 10^{5}$",
    "8", r"$2,4\cdot 10^{-1}$",
    "105", "55", "85", "50", "143", "77", "42", "12", "12", "38",
    "20 xonali, 5", "25 xonali, 4", "12 xonali, 11", "25 xonali, 2",
    "26 xonali, 7", "16 xonali, 9", "21 xonali, 9", "16 xonali, 9",
    "14 xonali, 9", "237 xonali, 1",
    "$a<b$", "$a<b$", "$a>b$", "$a>b$", "$a<b$", "$a>b$", "$a>b$",
    "$a<b$", "$a>b$", "$a<b$",
    "$c<a<b$", "$c<a<b$", "$b<a<c$", "$a<b<c$", "$b<c<a$",
    "$a^{3}b$", "$a^{2}b^{2}$", "$a^{3}bc$", "$a^{2}b^{-2}$",
    "$a^{3}b^{-2}$",
    r"$\tfrac{49}{4}$", "225", "15", "52", "9", "40",
    r"$\tfrac{a^{2}}{25}$", "$3b^{2}$", "$6a$", "36",
    r"$\tfrac{35}{2}$", r"$\tfrac{a^{2}}{4}$", "$39a$",
    "$7^{100}<2^{300}<3^{200}$", "$2^{400}<5^{200}<3^{300}$",
    "$c<a<b$", "$b<c<a$", r"$4,3\cdot 10^{-4}$",
    r"$1,225\cdot 10^{-3}$", r"$1,4241\cdot 10^{5}$",
    "1", "6", "12", "4", "3",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 12-MAVZU
%%  "Daraja va uning xossalari, darajali ifodalar (2-qism)"
%%  (130-139-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob12_asl.py
%%
%%  106--110-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_12-mavzu_asl.tex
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
              12.\ DARAJA VA UNING XOSSALARI (2-QISM)}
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
