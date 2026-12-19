# -*- coding: utf-8 -*-
"""IDC "1-kitob" 28-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Kvadrat tenglama va uning ildizlari", 348--...-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 36.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob28_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_28-mavzu_asl.tex")

MAVZU, BET_BOSH = 28, 348
NOM = "Kvadrat tenglama va uning ildizlari"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()

MASALALAR: list[str] = []

# ── 348-bet, 1--16 ────────────────────────────────────────────
MASALALAR += [
    r"$x^{2}=16$",
    r"$x^{2}=49$",
    r"$9x^{2}=4$",
    r"$x^{2}=2\dfrac{7}{9}$",
    r"$16x^{2}=81$",
    r"$x^{2}-18=31$",
    r"$27-x^{2}=31$",
    r"$49x^{2}-4=0$",
    r"$75-3x^{2}=0$",
    r"$\dfrac{x^{2}}{4}=\dfrac{25}{9}$",
    r"$x^{2}-6x=0$",
    r"$4x+3x^{2}=0$",
    r"$2x^{2}-9x=0$",
    r"$5x^{2}+x=0$",
    r"$x^{2}-12x=0$",
    r"$x^{2}-6x+9=0$",
]
SARLAVHA[1] = "1-30. Tenglamani yeching."

# ── 349-bet, 17--29 ───────────────────────────────────────────
MASALALAR += [
    r"$x^{2}+8x+16=0$",
    r"$4x^{2}+4x+1=0$",
    r"$25x^{2}+20x+4=0$",
    r"$100x^{2}-60x+9=0$",
    r"$\dfrac{x^{2}+x}{2}=\dfrac{x^{2}-x}{3}$",
    r"$\dfrac{x^{2}+3x}{4}=\dfrac{x^{2}-x}{3}$",
    r"$\dfrac{x^{2}+3x}{3}=\dfrac{4x+3}{4}$",
    r"$\dfrac{x^{2}+5x}{5}=\dfrac{9x+20}{9}$",
    r"$\dfrac{x^{2}+x+1}{2}=\dfrac{x^{2}-x+3}{6}$",
    r"$(x-4)^{2}+(x-2)^{2}=20$",
    r"$(2x-1)^{2}+(x-5)^{2}=26$",
    r"$\dfrac{x-3}{x-2}=\dfrac{2x+3}{x+2}$",
    r"$\dfrac{x+7}{x-7}=\dfrac{2x+5}{x-5}$",
]

# ── 350-bet, 30--41 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{x+6}{x-3}+\dfrac{x-9}{x+3}=\dfrac{45}{x^{2}-9}$",
    r"$x^{2}-4x+3=0$",
    r"$x^{2}+6x+8=0$",
    r"$x^{2}-5x+4=0$",
    r"$x^{2}+8x+15=0$",
    r"$2x^{2}+12x-14=0$",
    r"$x^{2}-x-\dfrac{15}{4}=0$",
    r"$x^{2}-12x+32=0$",
    r"$-x^{2}+7x-12=0$",
    r"$5x^{2}+15x+10=0$",
    r"$2x^{2}+12x+18=0$",
    r"$x^{2}+3{,}5x-4{,}5=0$",
]
SARLAVHA[31] = "31-50. Tenglamani yeching."

# ── 351-bet, 42--52 ───────────────────────────────────────────
MASALALAR += [
    r"$-3x^{2}+x+4=0$",
    r"$\dfrac{x^{2}-5x}{8}=\dfrac{3}{4}$",
    r"$\dfrac{2x^{2}+x}{6}+\dfrac{2-3x}{4}=\dfrac{x^{2}-6}{12}$",
    r"$\dfrac{x^{2}+4x}{4}=\dfrac{6+x}{8}+\dfrac{14+x}{8}$",
    r"$(x^{2}-9)(x^{2}-4)=0$",
    r"$(x^{2}-1)(x^{2}+5x-6)=0$",
    r"$(x^{2}-3x+2)(x^{2}+6x+8)=0$",
    r"$(x^{2}+7x+12)(x^{2}-8x+15)=0$",
    r"$(x^{2}-10x+16)(x^{2}-4x-32)=0$",
    r"$x^{2}-7x+12$",
    r"$x^{2}-6x+8$",
]
SARLAVHA[51] = "51-55. Ko'paytuvchilarga ajrating."

# ── 352-bet, 53--64 ───────────────────────────────────────────
MASALALAR += [
    r"$x^{2}-15x+54$",
    r"$x^{2}+10x+21$",
    r"$5x^{2}+8x+3$",
    r"$\dfrac{x^{2}+2x-3}{x^{2}+5x-6}$",
    r"$\dfrac{x^{2}-5x+6}{x^{2}+x-12}$",
    r"$\dfrac{x^{2}+6x-7}{x^{2}+8x-9}$",
    r"$\dfrac{x^{2}+2x-8}{x^{2}+3x-10}$",
    r"$\dfrac{x^{2}-8x+15}{x^{2}-6x+9}$",
    r"$\dfrac{x^{2}-4x-12}{x^{2}-3x-18}$",
    r"$\dfrac{2x^{2}-x-3}{x^{2}+3x+2}$",
    r"$\dfrac{3x^{2}-4x+1}{3x^{2}-7x+2}$",
    r"$\dfrac{3x^{2}-5x+2}{3x^{2}+x-2}$",
]
SARLAVHA[56] = "56-65. Kasrlarni qisqartiring."

# ── 353-bet, 65--75 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{6x^{2}-5x+1}{2x^{2}+x-1}$",
    r"$x+\dfrac{1}{x}=2{,}5$",
    r"$2x+\dfrac{3}{x}=5\dfrac{1}{2}$",
    r"$3x+\dfrac{2}{x}=7$",
    r"$\dfrac{12}{x^{2}}+\dfrac{1}{x}=1$",
    r"$\dfrac{18}{x^{2}}+\dfrac{3}{x}=1$",
    r"$\dfrac{7}{x}-\dfrac{3}{x^{2}}=2$",
    r"$\dfrac{13}{x}-\dfrac{21}{x^{2}}=2$",
    r"$\dfrac{1}{x-2}+\dfrac{3}{x}=2$",
    r"$\dfrac{4}{x+1}-\dfrac{1}{x}=\dfrac{-3}{x-4}$",
    r"$\dfrac{x+2}{x+3}-1=\dfrac{1}{3-2x-x^{2}}$",
]
SARLAVHA[66] = "66-85. Tenglamalarni yeching."

# ── 354-bet, 76--84 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{x-6}{x^{2}+x-2}+\dfrac{x}{x-1}=1$",
    r"$\dfrac{3}{x+4}-\dfrac{1}{x+3}=\dfrac{x+9}{x^{2}+7x+12}$",
    r"$\dfrac{4x+1}{x+3}+\dfrac{5x-3}{x-1}"
    r"=\dfrac{8x^{2}}{x^{2}+2x-3}$",
    r"$\dfrac{x}{x+5}-\dfrac{2}{x-9}"
    r"=\dfrac{-11x+15}{x^{2}-4x-45}$",
    r"$\dfrac{2x}{x+1}-\dfrac{3}{x+5}"
    r"=\dfrac{-8x^{2}}{x^{2}+6x+5}$",
    r"$\dfrac{7}{x^{2}-x}+\dfrac{1}{x^{2}-2x}"
    r"=\dfrac{x}{x^{2}-3x+2}$",
    r"$\dfrac{x+2}{x^{2}-2x}-\dfrac{1}{x^{2}-3x}"
    r"=\dfrac{1}{x^{2}-5x+6}$",
    r"$\dfrac{x-3}{x^{2}-3x+2}+\dfrac{2x-7}{x^{2}-4x+3}"
    r"=\dfrac{1}{x^{2}-5x+6}$",
    r"$\dfrac{1}{x^{2}+x-6}+\dfrac{x-2}{x^{2}+5x+6}"
    r"-\dfrac{2}{x^{2}-4}=0$",
]

# ── 355-bet, 85--94 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{3x-2}{x^{2}-17x+72}+\dfrac{x-4}{x^{2}-20x+96}"
    r"=\dfrac{x-6}{x^{2}-21x+108}$",
    r"$x^{2}+3mx+2m^{2}=0$",
    r"$x^{2}+5ax+6a^{2}=0$",
    r"$x^{2}-4ax+3a^{2}=0$",
    r"$x^{2}-7nx-18n^{2}=0$",
    r"$x^{2}+5bx-14b^{2}=0$",
    r"$2x^{2}-3ax+a^{2}=0$",
    r"$x^{2}-ax-2bx+2ab=0$",
    r"$x^{2}-2mx+2nx-4mn=0$",
    r"$x^{2}-3ax+4bx-12ab=0$",
]
SARLAVHA[86] = "86-95. Parametrli tenglamalarni yeching."

# ── 356-bet, 95--104 ──────────────────────────────────────────
MASALALAR += [
    r"$x^{2}-2ax-bx+a^{2}+ab=0$",
    r"$x+\dfrac{2}{x}=3$ tenglamaning ildizlari yig'indisini toping.",
    r"$\dfrac{x}{3}+\dfrac{6}{x}=3$ tenglamaning katta ildizini "
    r"toping.",
    r"$\dfrac{20}{x^{2}}+\dfrac{1}{x}=1$ tenglamaning natural "
    r"yechimini toping.",
    r"$\dfrac{6}{x+2}+1=\dfrac{x+11}{x+3}$ tenglama nechta haqiqiy "
    r"ildizga ega?",
    r"$\dfrac{7}{x-3}-\dfrac{1}{2}=\dfrac{x-2}{x-4}$ tenglamaning "
    r"butun yechimini toping.",
    r"$\dfrac{2x}{x-1}-\dfrac{3}{x+1}=\dfrac{4x^{2}}{x^{2}-1}$ "
    r"tenglama ildizlarining yig'indisini toping.",
    r"$\dfrac{4}{x^{2}-5x-36}=\dfrac{-1}{x+4}$ tenglama nechta "
    r"ildizga ega?",
    r"$\dfrac{3}{x+3}+\dfrac{x}{x+6}=\dfrac{5}{6}$ tenglama "
    r"ildizlari kvadratlari yig'indisini toping.",
    r"$\dfrac{2}{x+2}+\dfrac{1}{x}=\dfrac{1}{x-1}$ tenglamaning "
    r"katta ildizining kichik ildiziga nisbatini toping.",
]

# ── 357-bet, 105--114 ─────────────────────────────────────────
# 110-masalada skan xira; kitobning kaliti ($\pm2$) ozod hadning
# 1 ekanini bir qiymatli aniqlaydi.
MASALALAR += [
    r"$\dfrac{x}{x-2}+\dfrac{1}{x-4}=\dfrac{2}{x^{2}-6x+8}$ "
    r"tenglama nechta butun yechimga ega?",
    r"$a$ ning qanday qiymatlarida $x^{2}=a+4$ tenglama 1 ta "
    r"haqiqiy yechimga ega bo'ladi?",
    r"$x^{2}=5-a$ tenglama haqiqiy yechimga ega bo'ladigan $a$ ning "
    r"natural qiymatlari yig'indisini toping.",
    r"$x^{2}=a-4$ tenglama 2 ta haqiqiy yechimga ega bo'ladigan "
    r"$a$ ning eng kichik butun qiymatini toping.",
    r"$a$ ning qanday qiymatlarida $x^{2}=3a-6$ tenglama haqiqiy "
    r"yechimga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatlarida $x^{2}+ax+1=0$ tenglama 1 ta "
    r"haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $x^{2}-ax+8a=0$ tenglama 1 ta "
    r"haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $x^{2}-4x+a=0$ tenglama 2 ta "
    r"haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $x^{2}+8x-4a=0$ tenglama 2 ta "
    r"haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $x^{2}-10x+5a=0$ tenglama "
    r"haqiqiy ildizga ega bo'lmaydi?",
]

# ── 358-bet, 115--122 ─────────────────────────────────────────
MASALALAR += [
    r"$a$ ning qanday qiymatlarida $x^{2}+6x-3a=0$ tenglama "
    r"haqiqiy ildizga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatlarida $ax^{2}+4x+4=0$ tenglama 1 ta "
    r"haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $2ax^{2}+2ax+x+1=0$ tenglama "
    r"1 ta haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $(a^{2}-2a-3)x^{2}-2(a+1)x+1=0$ "
    r"tenglama 1 ta haqiqiy ildizga ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida "
    r"$(a^{2}+3a-4)x^{2}+2ax-2x+1=0$ tenglama 1 ta haqiqiy "
    r"ildizga ega bo'ladi?",
    r"Tenglamani yeching:\ $(x^{2}+4x+6)(x^{4}-8x^{2}+20)=8$",
    r"Tenglamani yeching:\ $(x^{2}+6x+10)(x^{4}-18x^{2}+82)=1$",
    r"Tenglamani yeching:\ $(x^{2}+4x+5)(y^{2}+2y+4)=3$",
]
IQTIDORLI = 120

# ── 359-bet, 123--130 ─────────────────────────────────────────
MASALALAR += [
    r"Tenglamani yeching:\ $2x^{2}-4x+4-4xy+4y^{2}=0$",
    r"Tenglamani yeching:\ "
    r"$(x-2)^{2}+(x^{2}-x-12)^{2}=(x^{2}-14)^{2}$",
    r"Tenglamani yeching:\ "
    r"$(x^{2}-4)^{2}+(x^{2}+x-20)^{2}=(2x^{2}+x-24)^{2}$",
    r"Tenglamani yeching:\ $\dfrac{1}{x^{2}+6x+10}"
    r"+\dfrac{4}{x^{4}-18x^{2}+82}=5$",
    r"Tenglamani yeching:\ $\dfrac{1}{x^{2}-4x+5}"
    r"+\dfrac{1}{x^{4}-4x^{3}+4x^{2}+1}=2$",
    r"Tenglamaning ildizlari yig'indisini toping:\ "
    r"$\dfrac{1}{x(x+1)}+\dfrac{1}{(x+1)(x+2)}+\ldots"
    r"+\dfrac{1}{(x+99)(x+100)}=\dfrac{1}{11}$",
    r"Tenglamaning ildizlari yig'indisini toping:\ "
    r"$\dfrac{1}{x(x+1)}+\dfrac{1}{(x+1)(x+2)}+\ldots"
    r"+\dfrac{1}{(x+999)(x+1000)}=\dfrac{1}{110}$",
    r"$x^{2}-8[x]+9=0$ tenglamaning barcha haqiqiy ildizlari "
    r"kvadratlari yig'indisini toping.",
]

JAMI = 130


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 360-betidagi javoblar bo'limi.
KALIT = [
    r"$\pm4$", r"$\pm7$", r"$\pm\tfrac{2}{3}$", r"$\pm\tfrac{5}{3}$",
    r"$\pm\tfrac{9}{4}$", r"$\pm7$", r"$\varnothing$",
    r"$\pm\tfrac{2}{7}$", r"$\pm5$", r"$\pm\tfrac{10}{3}$",
    r"$0;\,6$", r"$0;\,-\tfrac{4}{3}$", r"$0;\,\tfrac{9}{2}$",
    r"$0;\,-\tfrac{1}{5}$", r"$0;\,12$", r"$3$", r"$-4$",
    r"$-\tfrac{1}{2}$", r"$-\tfrac{2}{5}$", r"$\tfrac{3}{10}$",
    r"$0;\,-5$", r"$0;\,13$", r"$\pm\tfrac{3}{2}$",
    r"$\pm\tfrac{10}{3}$", r"$0;\,-2$", r"$0;\,6$",
    r"$0;\,\tfrac{14}{5}$", r"$0$", r"$0;\,11$", r"$0;\,1{,}5$",
    r"$3;\,1$", r"$-2;\,-4$", r"$1;\,4$", r"$-5;\,-3$",
    r"$-7;\,1$", r"$\tfrac{5}{2};\,-\tfrac{3}{2}$", r"$4;\,8$",
    r"$3;\,4$", r"$-1;\,-2$", r"$-3$", r"$-4{,}5;\,1$",
    r"$\tfrac{4}{3};\,-1$", r"$6;\,-1$", r"$\varnothing$",
    r"$-5;\,2$", r"$\pm3;\,\pm2$", r"$\pm1;\,-6$",
    r"$\pm2;\,1;\,-4$", r"$-4;\,\pm3;\,5$", r"$2;\,-4;\,8$",
    r"$(x-3)(x-4)$", r"$(x-2)(x-4)$", r"$(x-6)(x-9)$",
    r"$(x+7)(x+3)$", r"$(5x+3)(x+1)$",
    r"$\tfrac{x+3}{x+6}$", r"$\tfrac{x-2}{x+4}$",
    r"$\tfrac{x+7}{x+9}$", r"$\tfrac{x+4}{x+5}$",
    r"$\tfrac{x-5}{x-3}$", r"$\tfrac{x+2}{x+3}$",
    r"$\tfrac{2x-3}{x+2}$", r"$\tfrac{x-1}{x-2}$",
    r"$\tfrac{x-1}{x+1}$", r"$\tfrac{3x-1}{x+1}$",
    r"$2;\,0{,}5$", r"$2;\,\tfrac{3}{4}$", r"$2;\,\tfrac{1}{3}$",
    r"$-3;\,4$", r"$-3;\,6$", r"$3;\,\tfrac{1}{2}$",
    r"$\tfrac{7}{2};\,3$", r"$1;\,3$", r"$\tfrac{2}{3};\,1$",
    r"$2$", r"$2$", r"$4$", r"$-10$", r"$5$", r"$\tfrac{3}{10}$",
    r"$5;\,3$", r"$4;\,-1$", r"$4$", r"$0;\,5$", r"$\tfrac{1}{3}$",
    r"$-2m;\,-m$", r"$-2a;\,-3a$", r"$3a;\,a$", r"$-2n;\,9n$",
    r"$-7b;\,2b$", r"$a;\,\tfrac{a}{2}$", r"$a;\,2b$",
    r"$2m;\,-2n$", r"$3a;\,-4b$", r"$a;\,a+b$",
    r"$3$", r"$6$", r"$5$", r"$1$", r"$5$", r"$-\tfrac{3}{2}$",
    r"$1$", r"$45$", r"$-4$", r"$1$", r"$-4$", r"$15$", r"$5$",
    r"$a<2$", r"$\pm2$", r"$0;\,32$", r"$a<4$", r"$a>-4$",
    r"$a>5$", r"$a<-3$", r"$a=1$; $a=0$",
    r"$a=\tfrac{1}{2}$; $a=0$", r"$a=3$", r"$a=-4$",
    r"$-2$", r"$-3$", r"$x=-2$; $y=-1$", r"$x=2$; $y=1$",
    r"$-3;\,2;\,4$", r"$-5;\,-2;\,2;\,4$", r"$-3$", r"$2$",
    r"$-100$", r"$-1000$", r"$115$",
]

KICHIK = {127: r"\footnotesize"}
KICHIK.update({n: r"\small" for n in (85, 100, 101, 103, 104, 105, 118,
                                 119, 124, 125, 126, 128, 129)})

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 28-MAVZU
%%  "Kvadrat tenglama va uning ildizlari"
%%  (348-360-betlar, 130 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob28_asl.py
%%
%%  120--130-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_28-mavzu_asl.tex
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
              28.\ KVADRAT TENGLAMA VA UNING ILDIZLARI}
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
        raise SystemExit("XATO: masala tartibi uzilgan.")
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
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
