# -*- coding: utf-8 -*-
"""IDC "1-kitob" 24-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Chiziqli tengsizlik va tengsizliklar sistemasi", 284--296-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 27.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob24_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_24-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 24, 284, 296, 106
NOM = "Chiziqli tengsizlik va tengsizliklar sistemasi"

SARLAVHA: dict[int, str] = {
    1: "1-30. Tengsizlikni yeching.",
}
SHUBHALI: list[int] = []


def sis(*qatorlar: str) -> str:
    r"""Tengsizliklar sistemasi -- `cases` bloki."""
    return "$\\begin{cases}" + "\\\\".join(qatorlar) + "\\end{cases}$"


# Masalalar KITOB TARTIBIDA. Ro'yxat indeksi + 1 = kitobdagi raqam.
MASALALAR: list[str] = [
    # ── 284-bet, 1--15 ────────────────────────────────────────
    r"$x-7>0$",
    r"$x+5<0$",
    r"$3+x\le 0$",
    r"$2-x\ge 5$",
    r"$3+2x<7$",
    r"$5x-8>2$",
    r"$3x+4\le 2x+5$",
    r"$2x-2>3x-4$",
    r"$3x+4>5x-6$",
    r"$6x+7\le 3x+1$",
    r"$4x+3\ge 2x+7$",
    r"$5x+1>2x-8$",
    r"$3(x+2)<4x-5$",
    r"$7(x+3)<2x+11$",
    r"$3(x+2)\ge 4(x+2)+5$",
]

# ── 285-bet, 16--26 ───────────────────────────────────────────
# Har bir tengsizlik kitobning javob kaliti bilan tekshirilgan
# (masalan 16: $x\le 14$, kalitda $(-\infty;14]$).
MASALALAR += [
    r"$2(x+3)+4(x-2)\le 3(4-x)+8x$",
    r"$4x+3(2x+2)<5(3x-4)+2(x-1)$",
    r"$x(x+2)-3(x+3)>x^{2}+3x-9$",
    r"$x^{2}-2x+9<(x+1)(x+3)$",
    r"$(x+4)(x-2)\le (x-5)(x+4)$",
    r"$\dfrac{2x+3}{5}>\dfrac{4x+3}{9}$",
    r"$\dfrac{3x+5}{2}\ge \dfrac{11x+1}{3}$",
    r"$\dfrac{2x-3}{4}\le \dfrac{5x-2}{8}$",
    r"$\dfrac{2x+3}{2}+\dfrac{3x+1}{4}>2x+1$",
    r"$\dfrac{3x+5}{2}\ge \dfrac{x+3}{4}+\dfrac{5x+1}{2}$",
    r"$\dfrac{x^{2}+x+7}{3}+\dfrac{x^{2}+11}{6}>\dfrac{x^{2}+5x+4}{2}$",
]

# ── 286-bet, 27--36 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{x^{2}+x+7}{3}+\dfrac{x^{2}+2}{6}>\dfrac{x^{2}-x+12}{2}$",
    r"$\dfrac{x^{2}+3x+2}{3}-\dfrac{x^{2}+5x-3}{4}"
    r"\ge \dfrac{x^{2}+6x-4}{12}$",
    r"$(x+3)^{3}-(x+2)^{3}-3(x+1)^{2}-25<0$",
    r"$(x+1)^{3}+(2-x)^{3}-(3x+1)^{2}>-7$",
    sis(r"3x+4>7", r"2x-3<9"),
    sis(r"2x-1<13", r"3x+7>16"),
    sis(r"x+7>2", r"2x-4\ge 0"),
    sis(r"2x+7\le 9", r"3x+7>1"),
    sis(r"3x+1>10", r"2x-2\ge 4"),
    sis(r"-2x+5>1", r"6x+7<1"),
]

SARLAVHA[31] = "31-45. Tengsizliklar sistemasini yeching."

# ── 287-bet, 37--44 ───────────────────────────────────────────
MASALALAR += [
    sis(r"5x+6\le x", r"3x+12\le x+17"),
    sis(r"5(x-2)-x>2", r"1-3(x-1)<-2"),
    sis(r"\dfrac{x}{2}<\dfrac{x+1}{3}", r"\dfrac{x}{3}>\dfrac{x+1}{4}"),
    sis(r"\dfrac{x+2}{2}\le \dfrac{2x+1}{3}",
        r"3(x+1)+5(2x-3)>4(2x-1)+2"),
    sis(r"2(x+3)-\dfrac{3x+2}{4}>\dfrac{10x+4}{3}",
        r"4(2-x)\le \dfrac{3x+5}{2}"),
    sis(r"\dfrac{3x-1}{5}-\dfrac{x+4}{2}<0",
        r"(6x-3)^{2}+24>(9x+2)(4x-1)"),
    sis(r"3\,(x-1)-2\,(2-3x)>5x-3", r"8x-3(2x+5)<2\,(x-7)"),
    sis(r"5\,(x+2)-9\,(x+1)-3<1-4(x+3)", r"7\,(3+5x)<3x-5(x-2)"),
]

# ── 288-bet, 45--53 ───────────────────────────────────────────
MASALALAR += [
    sis(r"\dfrac{3}{5}+\dfrac{3x-1}{10}\ge \dfrac{2-x}{5}-\dfrac{3}{10}",
        r"1\ge \dfrac{x-1}{3}+\dfrac{x+3}{2}"),
    r"$3<2x+7\le 11$",
    r"$-3<5+4x<21$",
    r"$-7\le 1-4x\le 13$",
    r"$-8\le 7-3x<16$",
    r"$3<2(x+7)-(4-x)\le 12$",
    r"$3x+7<5x-1<7x-9$",
    r"$2x+3\le 4x+7\le x+19$",
    r"$7x-6(x+2)<3x+8\le 6x-2(6-x)$",
]

SARLAVHA[46] = "46-55. Qo'shtengsizlikni yeching."

# ── 289-bet, 54--63 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{2x+1}{3}+\dfrac{3x+1}{6}>\dfrac{3x+7}{4}>\dfrac{3x-7}{2}$",
    r"$(x+2)(x+3)\le x^{2}+4x+6\le (x+4)(x+5)$",
    r"$2x+3(x-2)<-1$ tengsizlikning eng katta butun yechimini toping.",
    r"$2x-3(4-x)>5$ tengsizlikning eng kichik butun yechimini toping.",
    r"$3(x-1)+2(x-9)>0$ tengsizlikning eng kichik natural "
    r"yechimini toping.",
    r"$2(x-5)+3(x-7)>0$ tengsizlikning eng kichik natural "
    r"yechimini toping.",
    r"$2x+3(x-5)<8$ tengsizlikning natural yechimlari "
    r"yig'indisini toping.",
    r"$\dfrac{3x+1}{2}-4<2x-\dfrac{x-3}{4}$ tengsizlikning eng kichik "
    r"butun yechimini toping.",
    r"$\dfrac{5}{4}(x+1)+\dfrac{3}{4}(x-2)\ge 3(x-1)$ tengsizlikning "
    r"natural yechimlari yig'indisini toping.",
    r"$\dfrac{3x-2}{4}-\dfrac{2x+1}{3}\le 1$ tengsizlikning eng katta "
    r"natural yechimini toping.",
]

# ── 290-bet, 64--73 ───────────────────────────────────────────
MASALALAR += [
    r"$(2x-3)^{2}-(2x-7)(2x+7)>0$ tengsizlikning natural "
    r"yechimlari nechta?",
    r"$(3x-5)^{2}-(3x-8)(3x+8)>0$ tengsizlikning natural "
    r"yechimlari nechta?",
    r"$(x-3)^{2}-(x-4)(x+4)-3(x+12)<16$ tengsizlikning eng kichik "
    r"butun yechimini toping.",
    r"$(x-4)^{2}-(x-2)(x+2)-4(x-3)<8$ tengsizlikning eng kichik "
    r"butun yechimini toping.",
    r"$(x+3)^{3}-(x-3)^{3}-2(3x+2)^{2}+2>0$ tengsizlikni nechta "
    r"natural son qanoatlantiradi?",
    r"$(x+1)^{3}-x(x+1)^{2}-x^{2}+3>0$ tengsizlikning eng kichik "
    r"butun yechimini toping.",
    sis(r"2(x-1)\le 6", r"3(x-2)\ge -3")
    + " tengsizliklar sistemasining butun yechimlari "
      "yig'indisini toping.",
    sis(r"5(x-1)\le 10", r"4(x-2)\ge -8")
    + " tengsizliklar sistemasining butun yechimlari "
      "yig'indisini toping.",
    r"$-7\le 1-4x\le 13$ qo'sh tengsizlikning butun yechimlari "
    r"yig'indisini toping.",
    r"$-3\le 7-2x\le 11$ qo'sh tengsizlikning butun yechimlari "
    r"yig'indisini toping.",
]

# ── 291-bet, 74--83 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{2x^{2}-5x+3}{6}-\dfrac{4-x}{12}\ge "
    r"\dfrac{15+x^{2}}{3}-\dfrac{1-2x}{9}$ tengsizlikni "
    r"qanoatlantiruvchi eng katta butun sonni toping.",
    r"$(x+4)^{2}-(x-10)^{2}\le 140$ tengsizlikni qanoatlantiruvchi "
    r"eng katta butun sonni toping.",
    r"$x$ ning qanday qiymatida $6x+12-3(x+2)$ ifoda manfiy "
    r"qiymatlarni qabul qiladi?",
    r"$x$ ning qanday qiymatlarida $3x-8$ ifodaning qiymati "
    r"$4x+7$ ifodaning qiymatidan katta bo'ladi?",
    r"$x$ ning qanday qiymatlarida $3x+7$ va $2(x+3)$ ifodalarning "
    r"yig'indisi $3$ dan katta bo'ladi?",
    r"$n$ natural sonining nechta qiymatida $5n+2$ soni $40$ dan "
    r"katta, lekin $90$ dan kichik bo'ladi?",
    r"$n$ natural sonining nechta qiymatida $8n+5$ soni ikki xonali "
    r"son bo'ladi?",
    r"$n$ natural sonining nechta qiymatida $7n+3$ soni ikki xonali "
    r"son bo'ladi?",
    r"Agar $3<a<7$ va $4<b<7$ bo'lsa, $2a+3b$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $1<a\le 9$ va $3<b\le 7$ bo'lsa, $3a+b$ ning qiymatlar "
    r"sohasini toping.",
]

# ── 292-bet, 84--93 ───────────────────────────────────────────
MASALALAR += [
    r"Agar $-3<a<3$ va $-1\le b<4$ bo'lsa, $4a+3b$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $2<a<5$ va $3<b<7$ bo'lsa, $2a-b$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $1<a\le 4$ va $2\le b\le 8$ bo'lsa, $6a-2b$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $2<x<4$ va $y-3x+2=0$ bo'lsa, $y$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $1<x\le 5$ va $y+2x-3=0$ bo'lsa, $y$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $-2<x<6$ va $2y-5x+2=0$ bo'lsa, $y$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $1<x<7$ va $3y-x-2=0$ bo'lsa, $y$ ning qiymatlar "
    r"sohasini toping.",
    r"Agar $-3<x<5$ va $2y-4x+3=0$ bo'lsa, $y$ ning qiymatlar "
    r"sohasini toping.",
    r"$a,b,c$ natural sonlar va $c<6$; $a+b=4c-2$ bo'lsa, $ab$ ning "
    r"eng katta qiymatini toping.",
    r"$x,y$ natural sonlar va $x<20$, $3x+2y=92$ bo'lsa, $y$ ning "
    r"eng kichik qiymatini toping.",
]

# ── 293-bet, 94--103 ──────────────────────────────────────────
# DIQQAT: kitobning 293-beti skanda deyarli o'chib ketgan (eng qora
# piksel 179/255). 96--98 shartlari o'qildi va javob kaliti bilan
# aynan tasdiqlandi; 94, 95, 99--103 esa O'QILMADI -> SOURCE_UNCLEAR.
# Ular TO'QILMAYDI: o'rniga izoh qo'yiladi va qo'llanmaga kirmaydi.
YOQ_MATN = (r"\textit{\small(kitobning 293-beti skanda o'chib ketgan --- "
            r"shart o'qilmadi)}")
MANBA_YOQ = (94, 95, 99, 100, 101, 102, 103)

MASALALAR += [
    YOQ_MATN,                                            # 94
    YOQ_MATN,                                            # 95
    r"$(x-1)^{2}+(y-2)^{2}<2$ tengsizlikning butun yechimlarini "
    r"toping.",                                          # 96
    r"$(x+2)^{2}+(y-1)^{2}\le 1$ tengsizlikning butun yechimlarini "
    r"toping.",                                          # 97
    r"$x^{2}+\dfrac{16}{x^{2}}$ ning eng kichik qiymatini toping.",
    YOQ_MATN,                                            # 99
    YOQ_MATN,                                            # 100
    YOQ_MATN,                                            # 101
    YOQ_MATN,                                            # 102
    YOQ_MATN,                                            # 103
]

# ── 294-bet, 104--106 ─────────────────────────────────────────
MASALALAR += [
    r"$a$; $b$; $c$ musbat sonlar uchun "
    r"$(a+b+c)\left(\dfrac{1}{a}+\dfrac{1}{b}+\dfrac{1}{c}\right)\ge 9$ "
    r"tengsizlikni isbotlang.",
    r"$a$, $b$, $c$ musbat sonlar uchun "
    r"$\dfrac{a+b}{c}+\dfrac{b+c}{a}+\dfrac{c+a}{b}$ ifodaning eng "
    r"kichik qiymatini toping.",
    r"Agar $x$ musbat haqiqiy son bo'lsa, "
    r"$4x+\dfrac{16}{x^{2}}$ ning eng kichik qiymatini toping.",
]

IQTIDORLI = 96


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 294--295-betlaridagi JAVOBLAR bo'limi.
# 100, 102, 103, 104 -- "isbotlang" turidagi masalalar; kitobda
# javob berilmagan (chiziqcha qo'yiladi).
KALIT = [
    r"$(7;\infty)$", r"$(-\infty;-5)$", r"$(-\infty;-3]$",
    r"$(-\infty;-3]$", r"$(-\infty;2)$", r"$(2;\infty)$",
    r"$(-\infty;1]$", r"$(-\infty;2)$", r"$(-\infty;5)$",
    r"$(-\infty;-2]$", r"$[2;\infty)$", r"$(-3;\infty)$",
    r"$(11;\infty)$", r"$(-\infty;-2)$", r"$(-\infty;-7]$",
    r"$(-\infty;14]$", r"$(4;\infty)$", r"$(-\infty;0)$",
    r"$(1;\infty)$", r"$(-\infty;-4]$", r"$(-\infty;6)$",
    r"$(-\infty;1]$", r"$[-4;\infty)$", r"$(-\infty;3)$",
    r"$(-\infty;1]$", r"$(-\infty;1)$", r"$(4;\infty)$",
    r"$\left(-\infty;\tfrac{7}{3}\right]$", r"$(-\infty;1)$",
    r"$(-\infty;1)$",
    r"$(1;6)$", r"$(3;7)$", r"$[2;\infty)$", r"$(-2;1]$",
    r"$(3;\infty)$", r"$(-\infty;-1)$",
    r"$\left(-\infty;-\tfrac{3}{2}\right]$", r"$(3;\infty)$",
    r"$\varnothing$", r"$[4;\infty)$", r"$[1;2)$", r"$(-\infty;1)$",
    r"$(1;\infty)$", r"$\varnothing$",
    r"$\left[-\tfrac{4}{5};-\tfrac{1}{5}\right]$",
    r"$(-2;2]$", r"$(-2;4)$", r"$[-3;2]$", r"$(-3;5]$",
    r"$\left(-\tfrac{7}{3};\tfrac{2}{3}\right]$", r"$(4;\infty)$",
    r"$[-2;4]$", r"$[4;\infty)$", r"$(3;7)$",
    r"$\left[-\tfrac{14}{5};0\right]$",
    r"$0$", r"$4$", r"$5$", r"$7$", r"$10$", r"$-16$", r"$3$", r"$22$",
    r"$4$ ta", r"$2$ ta", r"$-2$", r"$3$",
    r"$1$", r"$-1$", r"$10$", r"$6$", r"$-3$", r"$12$", r"$-5$", r"$8$",
    r"$(-\infty;-2)$", r"$(-\infty;-15)$", r"$(-2;\infty)$",
    r"$10$ ta", r"$11$ ta", r"$13$ ta", r"$(18;35)$", r"$(6;34]$",
    r"$(-15;24)$", r"$(-3;7)$", r"$(-10;20]$", r"$(4;10)$",
    r"$[-7;1)$", r"$(-6;14)$", r"$(1;3)$",
    r"$\left(-\tfrac{15}{2};\tfrac{17}{2}\right)$", r"$81$", r"$19$",
    r"$16$", r"$22$",
    r"$(2;2)$, $(0;2)$, $(1;3)$, $(1;1)$, $(1;2)$",
    r"$(-2;1)$, $(-2;2)$, $(-3;1)$, $(-1;1)$, $(-2;0)$",
    r"$8$", r"$\tfrac{3}{2}$", r"---", r"$72$", r"---", r"---",
    r"---", r"$6$", r"$12$",
]

# Ustun eniga sig'maydigan uzun ifodalar.
KICHIK = {45: r"\small", 54: r"\small", 74: r"\small",
          104: r"\small", 105: r"\small"}

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 24-MAVZU
%%  "Chiziqli tengsizlik va tengsizliklar sistemasi"
%%  (284-296-betlar, 106 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob24_asl.py
%%
%%  96--106-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi.
%%  94, 95, 99--103-masalalar: kitobning 293-beti skanda o'chib
%%  ketgan; shart O'QILMADI va TO'QILMAYDI (SOURCE_UNCLEAR).
%%
%%  Kompilyatsiya:  xelatex IDC_alg_24-mavzu_asl.tex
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
              24.\ CHIZIQLI TENGSIZLIK VA TENGSIZLIKLAR SISTEMASI}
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
    print("  manbada yo'q: %d (%s)" % (len(MANBA_YOQ), list(MANBA_YOQ)))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
