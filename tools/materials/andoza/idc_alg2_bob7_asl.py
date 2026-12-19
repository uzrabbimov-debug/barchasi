# -*- coding: utf-8 -*-
"""IDC "2-kitob" 7-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Modulli tengsizliklar", 90--102-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 100 masalaning 100 tasi ham skandan o'qildi va
kitobning 100--101-betidagi javob kaliti bilan algebraik
tekshirildi (100/100 mos).

Kitobning 94-beti chap ustuni so'ngan. To'rt masala (48--51)
500 dpi da qayta o'qildi; 49-masalaning surati ("$-60$") kalit
bilan ham tasdiqlandi: $(-3;3)$ javobi FAQAT $-60$ da chiqadi
($-66$ da tengsizlik yechimsiz bo'lar edi). Matn skandan
O'QILDI, kalit faqat tasdiq uchun ishlatildi --- shu sabab
`SOURCE_VERIFIED`, `SOURCE_RECONSTRUCTED` emas.

    python tools/materials/andoza/idc_alg2_bob7_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_7-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 7, 90, 102, 100
NOM = "Modulli tengsizliklar"

IQTIDORLI = 91
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-30. Tengsizlikni yeching.",
    31: "31-60. Tengsizlikni yeching.",
    61: "61-90. Tengsizlikni yeching.",
}


def a_qiy(shart: str) -> str:
    return (r"$a$ ning qanday qiymatlarida $%s$ tengsizlik cheksiz "
            r"ko'p yechimga ega bo'ladi?" % shart)


# ── 90--92-bet, 1--30 ─────────────────────────────────────────
MASALALAR: list[str] = [
    r"$|x|>-1$",
    r"$|3x|<-3$",
    r"$|2x+7|\ge -4$",
    r"$\left|x^{2}-4\right|>-4$",
    r"$\left|x^{2}-9\right|<-5$",
    r"$|x|\ge 0$",
    r"$|2x|\le 0$",
    r"$|x-3|\ge 0$",
    r"$|x-1|>0$",
    r"$|x-4|<0$",
    r"$|x-5|\le 0$",
    r"$\left|x^{2}-x-2\right|>0$",
    r"$\left|x^{2}-2x-3\right|\ge 0$",
    r"$\left|x^{2}-5x+4\right|<0$",
    r"$\left|x^{2}-6x+5\right|\le 0$",
    r"$|x|\le 2$",
    r"$|3x|\le 9$",
    r"$|2x|>6$",
    r"$|x|>3$",
    r"$|x|<4$",
    r"$|-x|\ge 2$",
    r"$|2-4x|<7$",
    r"$|1-5x|<1$",
    r"$|7+x|>2$",
    r"$|3-2x|<4$",
    r"$|4-2x|>5$",
    r"$|4x+1|<3$",
    r"$\left|3x+\dfrac{5}{2}\right|\ge 2$",
    r"$\left|x^{2}+5x\right|<6$",
    r"$\left|x^{2}+3x\right|\ge 4$",
]

# ── 92--95-bet, 31--60 ────────────────────────────────────────
MASALALAR += [
    r"$|2x-1|<|x-3|$",
    r"$|3x-2|>|x|$",
    r"$|x+2|\le|2x-1|$",
    r"$|5-x|\le|x-1|$",
    r"$\left|x^{2}-1\right|\le|x+1|$",
    r"$\left|x^{2}-2x-3\right|>|2x-6|$",
    r"$\left|\dfrac{1}{x}\right|>\left|\dfrac{2}{x+2}\right|$",
    r"$\left|\dfrac{3}{x-1}\right|\le\left|\dfrac{2}{x+5}\right|$",
    r"$\left|\dfrac{x^{2}-x-6}{x+2}\right|\ge 2$",
    r"$\dfrac{1}{|x-1|}>\dfrac{1}{|x+1|}$",
    r"$x^{2}-4|x|+3\ge 0$",
    r"$x^{2}-5|x|-6\ge 0$",
    r"$x^{2}-2|x|-3<0$",
    r"$x^{2}-5|x|+6\ge 0$",
    r"$(x+1)^{2}-2|x+1|-3\ge 0$",
    r"$\dfrac{-2}{|x|+1}\ge|x|-2$",
    r"$\dfrac{5}{|3-x|+4}>|3-x|$",
    r"$\dfrac{3}{|x-1|+1}>|x-1|-1$",
    r"$\dfrac{-60}{|x|+7}>|x|-9$",
    r"$\dfrac{5}{|x+2|+2}>|x+2|-2$",
    r"$|x|(x-3)\le 0$",
    r"$|x|(x-4)<0$",
    r"$|x|(x+2)>0$",
    r"$|x-2|(x-3)\ge 0$",
    r"$|x-1|\left(9-x^{2}\right)<0$",
    r"$\dfrac{|x-2|}{x^{2}-3x+2}\ge 0$",
    r"$\dfrac{|x-1|}{x^{2}-5x+6}\le 0$",
    r"$\dfrac{|x+3|}{x^{2}-3x+2}\le 0$",
    r"$\dfrac{|x|}{x^{2}-2x}>0$",
    r"$\dfrac{|x-3|}{x^{2}-4x+3}<0$",
]

# ── 95--98-bet, 61--90 ────────────────────────────────────────
MASALALAR += [
    r"$|x-2|<2x-7$",
    r"$|x-3|<3x-11$",
    r"$|x+1|<2x-1$",
    r"$|x+2|>3x-2$",
    r"$|2x+1|>3x-1$",
    r"$|x-4|<x^{2}-3x+1$",
    r"$|x+2|>x^{2}-2x+2$",
    r"$3x-1<2|x|$",
    r"$2x<|x|+1$",
    r"$2\,|x+1|>x+4$",
    r"$|x+1|+|x-2|>1$",
    r"$|x+2|+|x-3|>4$",
    r"$|x|+|x+3|>3$",
    r"$|x-2|+|x-6|>6$",
    r"$|x-1|+|2-x|>3$",
    r"$|x+3|+|x-4|\le 11$",
    r"$|x-2|+|x|\le 4$",
    r"$|2x-2|+|2x-6|>1$",
    r"$|4x-3|+|4x+5|>8$",
    r"$|5x-5|+|5x-3|>5$",
    r"$\dfrac{|x-2|+|x+5|}{15-x}\le 1$",
    r"$\dfrac{|x+4|}{|x+3|-1}\ge 1$",
    r"$x-2>\dfrac{5x-2}{|x+1|}$",
    r"$\dfrac{6}{|x|-3}\ge x+2$",
    r"$x^{2}+2x+5\ge|3x+1|+7x-3$",
    r"$\dfrac{3}{|x+1|-1}\ge|x|$",
    r"$\dfrac{x^{2}-|x|-12}{x^{2}+3x}\le 2$",
    r"$\dfrac{|3+x|+x+1}{|x+4|-1}\le 2$",
    r"$\dfrac{1}{|x+3|-1}\ge\dfrac{2}{|x+1|-2}$",
    r"$\dfrac{1}{3-x}+\dfrac{1}{|x-2|}\ge 2$",
]

# ── 99--100-bet, 91--100: iqtidorli o'quvchilar uchun ─────────
MASALALAR += [
    a_qiy("|x-2|+|x-4|<a"),
    a_qiy("|x-a|+|x-5|<3"),
    a_qiy("|x-2|-|x-4|<a"),
    r"$a$ ning qanday qiymatlarida $|x+5|-|x+3|<a$ tengsizlik "
    r"yechimga ega emas?",
    r"$\left|x^{2}+4x+3\right|\le a$ tengsizlikning yechimlari "
    r"to'plami faqat ikkita haqiqiy sondan iborat bo'lsa, $a$ ning "
    r"qiymatini toping.",
    r"$x^{2}|x-1|+x^{2}\le 2x-1$ tengsizlikning butun ildizlari "
    r"yig'indisini toping.",
    r"$2x\,|x-2|+x\le 4x-4$ tengsizlikning eng kichik natural va "
    r"eng katta manfiy butun yechimlarining yig'indisini toping.",
    r"$\left|x^{2}-16\right|\left(6x-x^{2}-5\right)\ge 0$ "
    r"tengsizlikning butun ildizlari soni $a$ va butun ildizlar "
    r"yig'indisi $b$ bo'lsa, $a\cdot b$ ning qiymatini toping.",
    r"$\left|9-x^{2}\right|\left(x^{2}-4x+3\right)\le 0$ "
    r"tengsizlikning butun ildizlari soni $a$ va butun ildizlari "
    r"yig'indisi $b$ bo'lsa, $a+b$ ning qiymatini toping.",
    r"$\left|x^{4}-7x^{3}+7x^{2}-17\right|\le 28$ tengsizlikning "
    r"butun yechimlari ko'paytmasini toping.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 100--101-betidagi javoblar bo'limi (100/100).
KALIT = [
    r"$x\in\mathbf{R}$", r"$\varnothing$", r"$x\in\mathbf{R}$",
    r"$x\in\mathbf{R}$", r"$\varnothing$", r"$x\in\mathbf{R}$",
    r"$0$", r"$x\in\mathbf{R}$", r"$(-\infty;1)\cup(1;\infty)$",
    r"$\varnothing$", r"$x=5$",
    r"$(-\infty;-1)\cup(-1;2)\cup(2;\infty)$",
    r"$x\in\mathbf{R}$", r"$\varnothing$", r"$x=1$; $x=5$",
    r"$[-2;2]$", r"$[-3;3]$", r"$(-\infty;-3)\cup(3;\infty)$",
    r"$(-\infty;-3)\cup(3;\infty)$", r"$(-4;4)$",
    r"$(-\infty;-2]\cup[2;\infty)$",
    r"$\left(-\tfrac{5}{4};\tfrac{9}{4}\right)$",
    r"$\left(0;\tfrac{2}{5}\right)$",
    r"$(-\infty;-9)\cup(-5;\infty)$",
    r"$\left(-\tfrac{1}{2};\tfrac{7}{2}\right)$",
    r"$\left(-\infty;-\tfrac{1}{2}\right)\cup"
    r"\left(\tfrac{9}{2};\infty\right)$",
    r"$\left(-1;\tfrac{1}{2}\right)$",
    r"$\left(-\infty;-\tfrac{3}{2}\right]\cup"
    r"\left[-\tfrac{1}{6};\infty\right)$",
    r"$(-6;-3)\cup(-2;1)$", r"$(-\infty;-4]\cup[1;\infty)$",
    r"$\left(-2;\tfrac{4}{3}\right)$",
    r"$\left(-\infty;\tfrac{1}{2}\right)\cup(1;\infty)$",
    r"$\left(-\infty;-\tfrac{1}{3}\right]\cup[3;\infty)$",
    r"$[3;\infty)$", r"$\{-1\}\cup[0;2]$",
    r"$(-\infty;-3)\cup(1;3)\cup(3;\infty)$",
    r"$\left(-\tfrac{2}{3};0\right)\cup(0;2)$",
    r"$[-17;-5)\cup(-5;-2{,}6]$",
    r"$(-\infty;-2)\cup(-2;1]\cup[5;\infty)$",
    r"$(0;1)\cup(1;\infty)$",
    r"$(-\infty;-3]\cup[-1;1]\cup[3;\infty)$",
    r"$(-\infty;-6]\cup[6;\infty)$", r"$(-3;3)$",
    r"$(-\infty;-3]\cup[-2;2]\cup[3;\infty)$",
    r"$(-\infty;-4]\cup[2;\infty)$", r"$[-1;1]$", r"$(2;4)$",
    r"$(-1;3)$", r"$(-3;3)$", r"$(-5;1)$", r"$(-\infty;3]$",
    r"$(-\infty;0)\cup(0;4)$", r"$(-2;0)\cup(0;\infty)$",
    r"$\{2\}\cup[3;\infty)$", r"$(-\infty;-3)\cup(3;\infty)$",
    r"$(-\infty;1)\cup(2;\infty)$", r"$\{1\}\cup(2;3)$",
    r"$\{-3\}\cup(1;2)$", r"$(-\infty;0)\cup(2;\infty)$",
    r"$(1;3)$", r"$(5;\infty)$", r"$(4;\infty)$",
    r"$(2;\infty)$", r"$(-\infty;2)$", r"$(-\infty;2)$",
    r"$(-\infty;-1)\cup(3;\infty)$", r"$(0;3)$",
    r"$(-\infty;1)$", r"$(-\infty;1)$",
    r"$(-\infty;-2)\cup(2;\infty)$",
    r"$x\in\mathbf{R}$", r"$x\in\mathbf{R}$",
    r"$(-\infty;-3)\cup(0;\infty)$",
    r"$(-\infty;1)\cup(7;\infty)$",
    r"$(-\infty;0)\cup(3;\infty)$", r"$[-5;6]$", r"$[-1;3]$",
    r"$x\in\mathbf{R}$",
    r"$\left(-\infty;-\tfrac{5}{4}\right)\cup"
    r"\left(\tfrac{3}{4};\infty\right)$",
    r"$\left(-\infty;\tfrac{3}{10}\right)\cup"
    r"\left(\tfrac{13}{10};\infty\right)$",
    r"$[-18;4]\cup(15;\infty)$", r"$(-\infty;-4)\cup(-2;\infty)$",
    r"$\left(-2-2\sqrt{2};-1\right)\cup(-1;0)\cup(6;\infty)$",
    r"$(-\infty;-3)\cup(3;4]$", r"$(-\infty;1]\cup[7;\infty)$",
    r"$[-3;-2)\cup\left(0;\sqrt{3}\right]$",
    r"$(-\infty;-3)\cup(0;\infty)$",
    r"$(-\infty;-5)\cup(-3;\infty)\cup\{-4\}$",
    r"$[-5;-4)\cup\left(-3;-\tfrac{7}{3}\right]\cup(-2;1)$",
    r"$\left[\dfrac{4-\sqrt{2}}{2};2\right)\cup(2;3)$",
    r"$(2;\infty)$", r"$(2;8)$", r"$(-2;\infty)$",
    r"$a\in(-\infty;-2]$", r"$a=0$", r"$1$", r"$0$", r"$66$",
    r"$7$", r"$0$",
]

KICHIK: dict[int, str] = {n: r"\small" for n in (
    37, 38, 39, 81, 87, 88, 89, 90,
    91, 92, 93, 94, 95, 96, 97, 98, 99, 100)}

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 7-MAVZU
%%  "Modulli tengsizliklar"
%%  (90-102-betlar, 100 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob7_asl.py
%%
%%  91--100-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_7-mavzu_asl.tex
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
  7.\ MODULLI TENGSIZLIKLAR}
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
