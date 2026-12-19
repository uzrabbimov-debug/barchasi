# -*- coding: utf-8 -*-
"""IDC "2-kitob" 4-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ratsional tengsizliklar(1-qism)", 50--63-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q. Mavzu butunlay matnli/formulali.

MANBA HOLATI. 112 masalaning 112 tasi ham skandan o'qildi va
kitobning 61--62-betidagi javob kaliti bilan algebraik tekshirildi
(112/112 mos). Ikki o'rin so'ngan:

  * 19--23 guruh sarlavhasining OXIRGI SO'ZI ("natural") skanda
    o'qilmaydi. Kalit (1, 3, 3, 4, 4) shu so'zni bir qiymatli
    tasdiqlaydi: javoblar eng kichik BUTUN emas, eng kichik
    NATURAL yechim. Shu sabab u SOURCE_RECONSTRUCTED_WITH_KEY
    deb belgilanadi, SOURCE_VERIFIED emas.
  * 23-masalada tengsizlik belgisi so'ngan; "<" va "$\le$" bir xil
    to'plam beradi (surat 1, hech qachon 0 emas), shuning uchun
    javobga ta'sir qilmaydi. Skanda o'qilgani ($\le$) yozildi.

    python tools/materials/andoza/idc_alg2_bob4_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_4-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 4, 50, 63, 112
NOM = "Ratsional tengsizliklar(1-qism)"

IQTIDORLI = 101
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-18. Tengsizlikni yeching.",
    19: "19-23. Tengsizlikning eng kichik natural yechimini toping.",
    24: ("24-35. Tengsizlikning yechimi bo'ladigan oraliq "
         "uzunligini toping."),
    36: ("36-40. Tengizlikning eng katta manfiy butun yechimini "
         "toping."),
    41: "41-55. Tengsizlikni yeching.",
    56: "56-61. Tengsizlikni yeching",
    62: "62-91. Tengsizlikni yeching.",
    92: ("92-100. Funksyaning aniqlanish sohasiga tegishli butun "
         "sonlar nechta?"),
    101: "101-104. Tengsizlikni yeching.",
}


def k(surat: str, maxraj: str, belgi: str) -> str:
    """Kasrli tengsizlik."""
    return r"$\dfrac{%s}{%s} %s 0$" % (surat, maxraj, belgi)


def sis(a: str, b: str) -> str:
    return r"$\begin{cases}%s\\%s\end{cases}$" % (a, b)


def param(harf: str, a: str, b: str, shart: str) -> str:
    # Sistema alohida qatorda: 2 ustunli sahifada satrga sig'maydi.
    return (r"$%s$ parametrining qanday qiymatlarida"
            "\n" r"\[\begin{cases}%s\\%s\end{cases}\]" "\n"
            r"tenglamalar sistemasining yechimlari $%s$ tengsizlikni "
            r"qanoatlantiradi?" % (harf, a, b, shart))


def juft(chap: str) -> str:
    return (r"$%s$ tengsizlikni qanoatlantiruvchi barcha $(x,y)$ "
            r"butun sonlar juftliklarini toping." % chap)


def juftlik(chap: str) -> str:
    return (r"$%s$ tengsizlikni qanoatlantiruvchi barcha $(x,y)$ "
            r"sonlar juftligini toping." % chap)


# ── 50--51-bet, 1--18: tengsizlikni yeching ───────────────────
MASALALAR: list[str] = [
    k("4", "x-3", ">"),
    k("2", "3-2x", "<"),
    r"$-\dfrac{2}{5-x}>0$",
    k("125", "3x-10", "<"),
    k("x^{2}+3", "x-9", ">"),
    k("-x^{4}-1", "2x-5", "<"),
    r"$(x-5)(x-7)\le 0$",
    r"$(x-2)(x-6)>0$",
    r"$(x-3)(5x+3)<0$",
    r"$(2x-1)(x-5)\le 0$",
    r"$x(x+4)\le 0$",
    r"$(5x-7)(7+5x)<0$",
    k("x-2", "4-x", ">"),
    k("x-4", "x+1", r"\le"),
    k("x+7", "4-x", r"\ge"),
    k("4-3x", "x+2", ">"),
    k("5-2x", "x+4", ">"),
    k("x-2", "x-7", r"\le"),
]

# ── 51-bet, 19--23: eng kichik natural yechim ─────────────────
MASALALAR += [
    k("(x-2)(2x+1)", "x-3", ">"),
    k("(x+3)(x-2)", "(x+1)(x-4)", "<"),
    k("(x+2)(x-3)", "(3x+1)", r"\ge"),
    k("(x+5)(x+1)", "(x-3)(4x-2)", r"\ge"),
    k("1", "(x-3)(x-5)(2x+1)", r"\le"),
]

# ── 52-bet, 24--35: yechim oralig'ining uzunligi ──────────────
MASALALAR += [
    r"$x^{2}-5x<0$",
    r"$-x^{2}-4x\ge 0$",
    r"$-x^{2}-2x>0$",
    r"$3x+x^{2}\le 0$",
    r"$5x+2x^{2}<0$",
    r"$4x^{2}-7x<0$",
    r"$(x-2)(x-6)<0$",
    r"$(x-3)(7-x)\ge 0$",
    k("x-2", "x-6", r"\le"),
    k("x+1", "6-x", r"\ge"),
    r"$x^{2}-4x\le 0$",
    r"$8x-x^{2}\ge 0$",
]

# ── 53-bet, 36--40: eng katta manfiy butun yechim ─────────────
MASALALAR += [
    r"$x^{2}+5x-6>0$",
    r"$x^{2}-6x+8>0$",
    r"$2x^{2}+3x-5>0$",
    r"$5x^{2}+3x-2\le 0$",
    r"$3x^{3}+7x^{2}-10x\ge 0$",
]

# ── 53--54-bet, 41--55: tengsizlikni yeching ──────────────────
MASALALAR += [
    k("x^{2}+3x-4", "x^{2}+5x+6", ">"),
    k("x^{2}+7x+12", "x^{2}+x-2", "<"),
    k("-x^{2}+5x+6", "x^{2}-7x+12", r"\le"),
    k("2x^{2}+3x-5", "x^{2}+4x", r"\ge"),
    k("x^{2}+3x+2", "2x^{2}+3x+1", "<"),
    r"$x^{2}+2x+3>0$",
    r"$6x^{2}+5x+4<0$",
    r"$-2x^{2}+3x-8>0$",
    r"$-3x^{2}+7x-5<0$",
    r"$2x^{2}+7x+14>0$",
    k("3x^{2}+2x+7", "x-2", ">"),
    k("x+3", "x^{2}-5x+12", "<"),
    k("x^{2}-3x+2", "x^{2}+7x+18", r"\le"),
    k("x^{2}+5x", "-x^{2}+x-1", r"\ge"),
    k("-2x^{2}+7x-12", "x^{2}+8x+15", r"\ge"),
]

# ── 54--55-bet, 56--61 ────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{2}{2x+3}>\dfrac{1}{4}$",
    r"$\dfrac{2}{x-1}>\dfrac{1}{7}$",
    r"$\dfrac{x-1}{2-x}>2$",
    r"$\dfrac{x-3}{3x+1}<2$",
    r"$\dfrac{x}{2x+5}>\dfrac{1}{2}$",
    r"$\dfrac{4}{5x-4}>\dfrac{2}{3}$",
]

# ── 55--58-bet, 62--91 ────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{2}{x+1}>\dfrac{3}{x+2}$",
    r"$\dfrac{6}{5-x}>\dfrac{5}{x+6}$",
    r"$\dfrac{2}{10-x}+\dfrac{7}{x}>0$",
    r"$\dfrac{10}{x}+\dfrac{12}{x-2}<0$",
    r"$\dfrac{2}{x-3}<\dfrac{1}{x}$",
    r"$(x-2)(x-3)^{2}(x-4)\ge 0$",
    r"$x^{2}(x-2)(x-5)^{57}>0$",
    r"$(x-1)(x-2)^{2}(x-3)^{3}(x-4)^{4}\le 0$",
    r"$x(x-5)^{5}(x-6)^{6}(x+4)>0$",
    r"$x^{7}(x+2)(x+3)^{3}(x-4)\le 0$",
    r"$(x-3)^{20}(x+3)^{31}(x-2)^{8}\ge 0$",
    r"$(x-3)(2x+1)<(x-3)(3x+5)$",
    r"$(x+2)\left(x^{2}+4\right)<5x(x+2)$",
    r"$\left(x^{2}-9\right)(x+7)>\left(x^{2}-9\right)(5-x)$",
    r"$x^{2}\left(x^{2}-16\right)<(5x+6)\left(x^{2}-16\right)$",
    r"$x-2\le\dfrac{25}{x-2}$",
    r"$x+1\ge\dfrac{16}{x+1}$",
    k("x^{3}-2x^{2}-15x", "x^{2}-2x-15", r"\ge"),
    k("x^{3}-9x", "x^{2}-9", r"\le"),
    r"$\dfrac{2x-4}{x^{2}-3x-10}\ge 1$",
    r"$\dfrac{x+11}{x^{2}+3x+2}<2$",
    r"$\dfrac{19x+53}{x^{2}-4x+3}<-1$",
    r"$\dfrac{5x+3}{x^{2}+x-2}>1$",
    k("x^{2}-4", "x^{2}-x-12", ">"),
    k("20-x-x^{2}", "x^{2}-5x+6", r"\le"),
    k(r"\left(1-(x+1)^{2}\right)(x-4)^{2}", r"x\left(x^{2}-x-6\right)",
      r"\ge"),
    r"$\dfrac{x^{2}+5x+1}{x^{2}-4}+\dfrac{3}{x-2}\le 0$",
    r"$\dfrac{x^{2}-7x-2}{x^{2}+3x+2}-\dfrac{2x-8}{x+2}\ge 0$",
    r"$\dfrac{x^{2}-5x+64}{x^{2}-11x+30}\le\dfrac{10}{5-x}$",
    r"$\dfrac{2x^{2}-14x+6}{x^{2}-4x+3}\ge\dfrac{3x-8}{x-3}$",
]

# ── 58--59-bet, 92--100: aniqlanish sohasi ────────────────────
MASALALAR += [
    r"$y=\sqrt{5x-x^{2}}$",
    r"$y=\sqrt{26-x^{2}}$",
    r"$y=\sqrt{\dfrac{x-2}{7-x}}$",
    r"$y=\sqrt{\dfrac{x^{2}-4}{36-x^{2}}}$",
    r"$y=\sqrt{5-4x-x^{2}}$",
    r"$y=\sqrt{8-5x-3x^{2}}$",
    r"$y=\sqrt{-\dfrac{x^{2}+10x+25}{x^{2}-7x+12}}$",
    r"$y=\sqrt{\dfrac{-3}{x^{2}+12x+32}}$",
    r"$y=\sqrt{\dfrac{-x^{2}+5x-9}{x^{2}+7x-8}}$",
]

# ── 59--60-bet, 101--112: iqtidorli o'quvchilar uchun ─────────
MASALALAR += [
    r"$x^{7}+x^{3}+x\ge 138$",
    r"$x^{6}+3x^{4}+6x^{2}<10$",
    r"$\dfrac{2}{x^{2}+6x+10}+\dfrac{5}{x^{2}+6x+14}\ge 3$",
    r"$\dfrac{4}{x^{2}-8x+17}+\dfrac{3}{x^{2}-8x+19}\ge 5$",
    param("c", "x+7y=c", "2x-y=5", "x>y-2"),
    param("a", "x-2y=2a", "3x+5y=4", "x+y>0"),
    param("a", "x+2y=a^{2}+4a+4", "4x+y=4a^{2}+9a+2", "x+y>0"),
    param("a", "2x+5y=2a^{2}+a+25", "x+y=a^{2}+2a+5", "x-y>0"),
    juft(r"5(x-2)^{2}+3(y+2)^{2}\le 3"),
    juft(r"3(x-2)^{2}+2(y-5)^{2}\le 3"),
    juftlik(r"x^{2}+4x+6\le\dfrac{4}{y^{2}-2y+3}"),
    juftlik(r"x^{2}-6x+12\le\dfrac{3}{y^{2}-4y+7}"),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 61--62-betidagi javoblar bo'limi.
# 112/112 javob algebraik qayta hisoblab tasdiqlandi.
KALIT = [
    r"$(3;\infty)$", r"$(1{,}5;\infty)$", r"$(5;\infty)$",
    r"$\left(-\infty;\tfrac{10}{3}\right)$", r"$(9;\infty)$",
    r"$(2{,}5;\infty)$", r"$[5;7]$",
    r"$(-\infty;2)\cup(6;\infty)$",
    r"$\left(-\tfrac{3}{5};3\right)$",
    r"$\left[\tfrac{1}{2};5\right]$", r"$[-4;0]$",
    r"$\left(-\tfrac{7}{5};\tfrac{7}{5}\right)$", r"$(2;4)$",
    r"$(-1;4]$", r"$[-7;4)$",
    r"$\left(-2;\tfrac{4}{3}\right)$",
    r"$\left(-4;\tfrac{5}{2}\right)$", r"$[2;7)$",
    r"$1$", r"$3$", r"$3$", r"$4$", r"$4$",
    r"$5$", r"$4$", r"$2$", r"$3$", r"$\tfrac{5}{2}$",
    r"$\tfrac{7}{4}$", r"$4$", r"$4$", r"$4$", r"$7$", r"$4$",
    r"$8$",
    r"$-7$", r"$-1$", r"$-3$", r"$-1$", r"$-1$",
    r"$(-\infty;-4)\cup(-3;-2)\cup(1;\infty)$",
    r"$(-4;-3)\cup(-2;1)$",
    r"$(-\infty;-1]\cup(3;4)\cup[6;\infty)$",
    r"$(-\infty;-4)\cup\left[-\tfrac{5}{2};0\right)\cup[1;\infty)$",
    r"$(-2;-1)\cup\left(-1;-\tfrac{1}{2}\right)$",
    r"$x\in\mathbf{R}$", r"$\varnothing$", r"$\varnothing$",
    r"$x\in\mathbf{R}$", r"$x\in\mathbf{R}$",
    r"$(2;\infty)$", r"$(-\infty;-3)$", r"$[1;2]$", r"$[-5;0]$",
    r"$(-5;-3)$",
    r"$\left(-\tfrac{3}{2};\tfrac{5}{2}\right)$", r"$(1;15)$",
    r"$\left(\tfrac{5}{3};2\right)$",
    r"$(-\infty;-1)\cup\left(-\tfrac{1}{3};\infty\right)$",
    r"$\left(-\infty;-\tfrac{5}{2}\right)$",
    r"$\left(\tfrac{4}{5};2\right)$",
    r"$(-\infty;-2)\cup(-1;1)$", r"$(-\infty;-6)\cup(-1;5)$",
    r"$(0;10)\cup(14;\infty)$",
    r"$(-\infty;0)\cup\left(\tfrac{10}{11};2\right)$",
    r"$(-\infty;-3)\cup(0;3)$",
    r"$(-\infty;2]\cup[4;\infty)\cup\{3\}$",
    r"$(-\infty;0)\cup(0;2)\cup(5;\infty)$",
    r"$[1;3]\cup\{4\}$",
    r"$(-4;0)\cup(5;6)\cup(6;\infty)$",
    r"$[-3;-2]\cup[0;4]$", r"$[-3;\infty)$",
    r"$(-\infty;-4)\cup(3;\infty)$", r"$(-\infty;-2)\cup(1;4)$",
    r"$(-3;-1)\cup(3;\infty)$", r"$(-4;-1)\cup(4;6)$",
    r"$(-\infty;-3]\cup(2;7]$", r"$[-5;-1)\cup[3;\infty)$",
    r"$[0;5)\cup(5;\infty)$", r"$(-\infty;-3)\cup(-3;0]$",
    r"$(-2;-1]\cup(5;6]$",
    r"$\left(-\infty;-\tfrac{7}{2}\right)\cup(-2;-1)\cup(1;\infty)$",
    r"$(-8;-7)\cup(1;3)$", r"$(-2;-1)\cup(1;5)$",
    r"$(-\infty;-3)\cup(-2;2)\cup(4;\infty)$",
    r"$(-\infty;-5]\cup(2;3)\cup[4;\infty)$",
    r"$(-\infty;-2)\cup(-2;0)\cup(0;3)\cup\{4\}$",
    r"$[-7;-2)\cup[-1;2)$", r"$[-3;-2)\cup(-1;2]$",
    r"$[-4;-1]\cup(5;6)$", r"$[-2;-1]\cup(1;3)$",
    r"$6$ ta", r"$11$ ta", r"$5$ ta", r"$8$ ta", r"$7$ ta",
    r"$4$ ta", r"$1$ ta", r"$3$ ta", r"$8$ ta",
    r"$[2;\infty)$", r"$(-1;1)$", r"$\{-3\}$", r"$\{4\}$",
    r"$c<70$", r"$a>-3$",
    r"$(-\infty;-2)\cup(-1;\infty)$",
    r"$(-\infty;-5)\cup(1;\infty)$",
    r"$x=2,\ y=-1$;\ \ $x=2,\ y=-3$;\ \ $x=2,\ y=-2$",
    (r"$x=2,\ y=6$;\ \ $x=1,\ y=5$;\ \ $x=3,\ y=5$;\ \ "
     r"$x=2,\ y=5$;\ \ $x=2,\ y=4$"),
    r"$x=-2,\ y=1$", r"$\varnothing$",
]

KICHIK: dict[int, str] = {n: r"\small" for n in (
    87, 88, 89, 90, 91, 103, 104,
    105, 106, 107, 108, 109, 110, 111, 112)}

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 4-MAVZU
%%  "Ratsional tengsizliklar(1-qism)"
%%  (50-63-betlar, 112 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob4_asl.py
%%
%%  101--112-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_4-mavzu_asl.tex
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
  4.\ RATSIONAL TENGSIZLIKLAR(1-QISM)}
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
