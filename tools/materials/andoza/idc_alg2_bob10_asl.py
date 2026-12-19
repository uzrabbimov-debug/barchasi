# -*- coding: utf-8 -*-
"""IDC "2-kitob" 10-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Irratsional tengsizliklar", 132--142-bet (javob kaliti
143--144-betda, 145-bet -- "Qaydlar uchun" bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 105 masalaning 105 tasi ham skandan o'qildi va
kitobning 143--144-betidagi javob kaliti bilan yechib
tekshirildi (105/105 mos) --- `SOURCE_VERIFIED`.

Ildiz KO'RSATKICHLARI alohida 600 dpi da o'qildi (1--4, 20--22,
57--63-masalalar): 3, 7, 4, 10, 3, 5, 6 va h.k. Kalit ham
ko'rsatkich JUFT/TOQ ekanini bir qiymatli tasdiqlaydi
(masalan 21-masalada 5 dan boshqa ko'rsatkich {1,5} javobini
bermaydi).

101--105-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob10_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_10-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 10, 132, 142, 105
NOM = "Irratsional tengsizliklar"

IQTIDORLI = 101
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-73. Tengsizlikni yeching.",
    74: "74-79. Funksiyalarning aniqlanish sohasini toping.",
    80: "80-100. Tengsizlikni yeching.",
    101: "101-105. Tengsizlikni yeching.",
}


# ── 132--133-bet, 1--26 ───────────────────────────────────────
MASALALAR: list[str] = [
    r"$\sqrt[3]{2x-4}\ge0$",
    r"$\sqrt[7]{3x+5}\le0$",
    r"$\sqrt[4]{4x-6}<0$",
    r"$\sqrt[10]{3x-6}\le0$",
    r"$\sqrt{x}>2$",
    r"$\sqrt{x-5}>4$",
    r"$\sqrt{x}>-15$",
    r"$\sqrt{x-8}>-6$",
    r"$\sqrt{x-2}\le0$",
    r"$\sqrt{2x-1}\ge0$",
    r"$\sqrt{x}<-14$",
    r"$\sqrt{x-15}<-21$",
    r"$\sqrt{3-2x}<2$",
    r"$\sqrt{3x-6}<3$",
    r"$\sqrt{19+2x}>3$",
    r"$\sqrt{21+2x}\ge3$",
    r"$\sqrt{-0{,}5x-9}\ge5$",
    r"$17\sqrt{0{,}8x-8}\le1\tfrac{7}{10}$",
    r"$\sqrt{4x-16}\le32$",
    r"$\sqrt[3]{4x^{2}-2x-14}>-2$",
    r"$\sqrt[5]{4x^{2}-12x+41}\le2$",
    r"$\sqrt[6]{2x-x^{2}}\ge1$",
    r"$\sqrt{\dfrac{2x-2}{x-4}}>-1$",
    r"$\sqrt{\dfrac{0{,}5x+9}{4x-15}}>-5$",
    r"$\sqrt{\dfrac{x+2}{5-3x}}>\dfrac12$",
    r"$\sqrt{\dfrac{3+2x}{4-x}}>-\sqrt3$",
]

# ── 134--135-bet, 27--46 ──────────────────────────────────────
MASALALAR += [
    r"$\sqrt{\dfrac{x-2}{x-1}}\ge1$",
    r"$\sqrt{\dfrac{x-5}{1-2x}}\ge0{,}5$",
    r"$\sqrt{\dfrac{3x+1}{x+2}}<1$",
    r"$\sqrt{\dfrac{4x+2}{x-1}}\le2$",
    r"$\sqrt{\dfrac{x-7}{3x-21}}<6$",
    r"$\sqrt{\dfrac{9+3x}{8-x}}\le\sqrt{27}$",
    r"$\sqrt{x+2}<\sqrt{x}$",
    r"$\sqrt{x+3}>\sqrt{x}$",
    r"$\sqrt{2x-3}\le\sqrt{9x}$",
    r"$\sqrt{5x+7}\ge\sqrt{4x}$",
    r"$\sqrt{3x-10}>\sqrt{6-x}$",
    r"$\sqrt{10-6x}>\sqrt{x-7}$",
    r"$\sqrt{3x-2}>\sqrt{-x+4}$",
    r"$\sqrt{4x-9}>\sqrt{-x+5}$",
    r"$\sqrt{3x-4}<\sqrt{4-x}$",
    r"$\sqrt{4x-4}\le\sqrt{x+2}$",
    r"$\sqrt{x+4}\cdot(x-2)\le0$",
    r"$(x-1)\cdot\sqrt{-x^{2}+x+6}\ge0$",
    r"$(x+3)\sqrt{x^{2}-x-2}\ge0$",
    r"$(x-3)\sqrt{x^{2}+x-2}\le0$",
]

# ── 136-bet, 47--55 ───────────────────────────────────────────
MASALALAR += [
    r"$(2x+7)\sqrt{x^{2}+5x+6}\ge0$",
    r"$(8x+3)\sqrt{x^{2}-6x+8}\ge0$",
    r"$\sqrt{-25x^{2}+15x-2}\cdot\left(8x^{2}-6x+1\right)\ge0$",
    r"$\left(x^{2}+2x-8\right)\cdot\sqrt{x^{2}+x-2}\le0$",
    r"$\dfrac{6-x}{\sqrt{x^{2}-8x+7}}\ge0$",
    r"$\dfrac{(x-2)(x-4)}{\sqrt{x^{2}+x+1}}<0$",
    r"$\dfrac{|x-5|\cdot\sqrt{x^{2}-49}\cdot(x+3)}{x-8}\le0$",
    r"$\dfrac{|x+7|\sqrt{x^{2}-25}\cdot(x-8)}{x+9}<0$",
    r"$\dfrac{x-\sqrt{x}-2}{x-\sqrt{x}-6}>0$",
]

# ── 137-bet, 56--64 ───────────────────────────────────────────
MASALALAR += [
    r"$\sqrt{x}-3\le\dfrac{2}{\sqrt{x}-2}$",
    r"$2\sqrt{x}-3\sqrt[4]{x}+1\ge0$",
    r"$\sqrt{x}-5\sqrt[4]{x}+6\ge0$",
    r"$\sqrt{x}-8\sqrt[4]{x}+12\le0$",
    r"$3\sqrt{x}-7\sqrt[4]{x}+2\ge0$",
    r"$\sqrt[3]{x}-12\sqrt[6]{x}+27\le0$",
    r"$\sqrt[4]{x}-4\sqrt[8]{x}+3\ge0$",
    r"$2\sqrt[4]{x-1}-\sqrt{x-1}\ge1$",
    r"$\sqrt{\dfrac{x-1}{x+1}}-\sqrt{\dfrac{x+1}{x-1}}<\dfrac32$",
]

# ── 138--139-bet, 65--73 ──────────────────────────────────────
MASALALAR += [
    r"$\sqrt{x+6}>x$",
    r"$\sqrt{x+4}>2x+2$",
    r"$\sqrt{0{,}5x+14}>-x$",
    r"$\sqrt{6x-x^{2}}<3+x$",
    r"$\sqrt{2x-1}<x-2$",
    r"$x+5-\sqrt{25-10x+x^{2}}\le2x$",
    r"$0<x+\sqrt{3-2x}$",
    r"$0<2x+\sqrt{7+3x}$",
    r"$x<\sqrt{x+12}$",
]

# ── 139-bet, 74--79: aniqlanish sohasi ────────────────────────
MASALALAR += [
    r"$f\left(x\right)=\sqrt{7-2\sqrt{x-1}}$",
    r"$f\left(x\right)=\sqrt{8-4\sqrt{2x-6}}$",
    r"$f\left(x\right)=\sqrt{10-2\sqrt{5-x}}$",
    r"$f\left(x\right)=\sqrt{\sqrt{x-12}-x}$",
    r"$f(x)=\sqrt[3]{x-\sqrt[4]{8-2x}}$",
    r"$f(x)=\sqrt[4]{x-\sqrt{6-5x}}$",
]

# ── 139--141-bet, 80--100 ─────────────────────────────────────
MASALALAR += [
    r"$\sqrt{4x-3}+\sqrt{2x-1}\le\sqrt{2x+2}$",
    r"$\sqrt{x-3}+\sqrt{3x-7}\ge\sqrt{4x-10}$",
    r"$\sqrt{2x-3}+\sqrt{4x-2}\le\sqrt{6x-5}$",
    r"$\sqrt[3]{x-4}+\sqrt[3]{x+4}\ge\sqrt[3]{2x}$",
    r"$\left(x^{2}-16x\right)\sqrt{\dfrac{x^{2}-x-6}"
    r"{3x^{2}-16x+16}}\le0$",
    r"$\dfrac{\left(x^{2}+5x+4\right)\sqrt{x^{2}-5x+4}}"
    r"{25-10x-3x^{2}}\le0$",
    r"$(3x-4)\sqrt{3-x}\le3x-4$",
    r"$\dfrac{\sqrt{5x-1}}{x-2}\ge\dfrac{\sqrt{5x-1}}{x+1}$",
    r"$\dfrac{\sqrt{x-2}}{x+3}\le\dfrac{\sqrt{x-2}}{2x+3}$",
    r"$\dfrac{2x+4}{\sqrt{x-3}}<\dfrac{3x+7}{\sqrt{x-3}}$",
    r"$\dfrac{\sqrt{x+2}\cdot(x+1)}{x+1}\le5$",
    r"$\dfrac{\sqrt{x-3}\cdot(x-6)}{x-6}\le1$",
    r"$\sqrt{x^{2}-5x+6}+\sqrt{x^{2}-3x+2}\le\sqrt{2x^{2}-8x+8}$",
    r"$\sqrt{x^{2}-4x+3}+\sqrt{x^{2}-7x+6}"
    r"\le\sqrt{2x^{2}-11x+9}$",
    r"$\sqrt{2x^{2}-x-6}+\sqrt{3x^{2}-2x-8}"
    r"\le\sqrt{5x^{2}-3x-14}$",
    r"$\sqrt{16-x^{2}}+\sqrt{9-x^{2}}\ge7$",
    r"$\sqrt{16-x^{2}}+2\sqrt{9-x^{2}}+3\sqrt{4-x^{2}}\ge16$",
    r"$\sqrt{x^{2}+25}+\sqrt{x^{2}+49}\le12$",
    r"$3\sqrt{x^{2}+1}+2\sqrt{x^{2}+25}+\sqrt{x^{2}+49}\le20$",
    r"$\sqrt{16-|x|}-y^{2}\ge\sqrt{y-x^{2}-2}$",
    r"$\sqrt{81-|x|}-y^{2}\ge\sqrt{y-2x^{2}-3}$",
]

# ── 142-bet, 101--105: iqtidorli o'quvchilar uchun ────────────
MASALALAR += [
    r"$x+\dfrac{x}{\sqrt{x^{2}-1}}>\dfrac{35}{12}$",
    r"$\dfrac{1}{\sqrt{x+2\sqrt{x-1}}}"
    r"+\dfrac{1}{\sqrt{x-2\sqrt{x-1}}}>2$",
    r"$\sqrt{25-x^{2}}+\sqrt{x^{2}-7x}>3$",
    r"$\sqrt{\dfrac{1}{x^{2}}-\dfrac34}+\dfrac1x+\dfrac12<0$",
    r"$\sqrt{x+3}-\sqrt{-x-1}<1+\sqrt{(x+3)(-x-1)}$",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    18, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32,
    49, 50, 51, 52, 53, 54, 55, 56, 64,
    74, 75, 76, 77, 78, 79,
    80, 81, 82, 83, 84, 85, 87, 88, 89, 90, 91,
    92, 93, 94, 96, 98, 99, 100,
    101, 102, 103, 104, 105)}


# Kitobning 143--144-betidagi javoblar bo'limi (105/105).
KALIT = [
    r"$[2;\infty)$", r"$\left(-\infty;-\tfrac53\right]$",
    r"$\varnothing$", r"$\{2\}$", r"$(4;\infty)$",
    r"$(21;\infty)$", r"$[0;\infty)$", r"$[8;\infty)$",
    r"$\{2\}$", r"$\left[\tfrac12;\infty\right)$",
    r"$\varnothing$", r"$\varnothing$",
    r"$\left(-\tfrac12;\tfrac32\right]$", r"$[2;5)$",
    r"$(-5;\infty)$", r"$[-6;\infty)$", r"$(-\infty;-68]$",
    r"$\left[10;\tfrac{801}{80}\right]$", r"$[4;260]$",
    r"$(-\infty;-1)\cup(1{,}5;\infty)$",
    r"$\{1{,}5\}$", r"$\{1\}$",
    r"$(-\infty;1]\cup(4;\infty)$",
    r"$(-\infty;-18]\cup\left(\tfrac{15}{4};\infty\right)$",
    r"$\left(-\tfrac37;\tfrac53\right)$",
    r"$\left[-\tfrac32;4\right)$",
    r"$(-\infty;1)$", r"$\left(\tfrac12;\tfrac72\right]$",
    r"$\left[-\tfrac13;\tfrac12\right)$",
    r"$\left(-\infty;-\tfrac12\right]$",
    r"$(-\infty;7)\cup(7;\infty)$", r"$[-3;6{,}9]$",
    r"$\varnothing$", r"$[0;\infty)$",
    r"$\left[\tfrac32;\infty\right)$", r"$[0;\infty)$",
    r"$(4;6]$", r"$\varnothing$",
    r"$\left(\tfrac32;4\right]$",
    r"$\left(\tfrac{14}{5};5\right]$",
    r"$\left[\tfrac43;2\right)$", r"$[1;2]$", r"$[-4;2]$",
    r"$[1;3]\cup\{-2\}$", r"$[-3;-1]\cup[2;\infty)$",
    r"$(-\infty;-2]\cup[1;3]$",
    r"$\left[-\tfrac72;-3\right]\cup[-2;\infty)$",
    r"$\left[-\tfrac38;2\right]\cup[4;\infty)$",
    r"$\left[\tfrac15;\tfrac14\right]\cup\left\{\tfrac25\right\}$",
    r"$[-4;-2]\cup[1;2]$", r"$(-\infty;1)$", r"$(2;4)$",
    r"$[7;8)\cup\{-7\}$", r"$(-9;-7)\cup(-7;-5)\cup(5;8)$",
    r"$[0;4)\cup(9;\infty)$", r"$[0;1]\cup(4;16]$",
    r"$\left[0;\tfrac{1}{16}\right]\cup[1;\infty)$",
    r"$[0;16]\cup[81;\infty)$", r"$[16;1296]$",
    r"$\left[0;\tfrac{1}{81}\right]\cup[16;\infty)$",
    r"$\left[3^{6};9^{6}\right]$", r"$[0;1]\cup[3^{8};\infty)$",
    r"$\{2\}$",
    r"$\left(-\infty;-\tfrac53\right)\cup(1;\infty)$",
    r"$[-6;3)$", r"$[-4;0)$", r"$(-3{,}5;\infty)$", r"$[0;6]$",
    r"$(5;\infty)$", r"$(-\infty;\infty)$",
    r"$\left(-3;\tfrac32\right]$", r"$(-1;\infty)$",
    r"$[-12;4)$", r"$\left[1;\tfrac{53}{4}\right]$", r"$[3;5]$",
    r"$[-20;5]$", r"$\varnothing$", r"$(-\infty;4]$",
    r"$\left[1;\tfrac65\right]$",
    r"$\left[\tfrac34;1\right]$", r"$[3;\infty)$",
    r"$\left\{\tfrac32\right\}$", r"$[-4;0]\cup[4;\infty)$",
    r"$\left(\tfrac43;3\right]\cup(4;16]\cup\{-2\}$",
    r"$(-\infty;-5)\cup[-4;-1]\cup[4;\infty)\cup\{1\}$",
    r"$\left(-\infty;\tfrac43\right]\cup[2;3]$",
    r"$(2;\infty)\cup\left\{\tfrac15\right\}$", r"$2$",
    r"$(3;\infty)$", r"$[-2;-1)\cup(-1;23]$", r"$[3;4]$",
    r"$\{1;2;3\}$", r"$\{1;6\}$",
    r"$\left\{-\tfrac32;2\right\}$", r"$\{0\}$", r"$\{0\}$",
    r"$\{0\}$", r"$\{0\}$", r"$x=0;\ y=2$", r"$x=0;\ y=3$",
    r"$\left(1;\tfrac54\right)\cup\left(\tfrac53;\infty\right)$",
    r"$(1;2)\cup\left(2;\tfrac{5+\sqrt5}{2}\right)$",
    r"$[-5;0]$",
    r"$\left[-\tfrac{2\sqrt3}{3};-1\right)$",
    r"$\left[-3;2\sqrt{\sqrt5-2}-2\right)$",
]

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 10-MAVZU
%%  "Irratsional tengsizliklar"
%%  (132-142-betlar, 105 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob10_asl.py
%%
%%  101--105-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_10-mavzu_asl.tex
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
\usepackage{tikz}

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
  10.\ IRRATSIONAL TENGSIZLIKLAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{1.0mm}}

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
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
