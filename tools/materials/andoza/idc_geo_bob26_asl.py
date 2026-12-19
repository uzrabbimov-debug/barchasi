# -*- coding: utf-8 -*-
"""IDC «Geometriya» 26-bob — "Koordinatalar sistemasi".

Kitobning 332--340-betlari (85 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Bobda atigi olti chizma bor -- koordinata panjarasi. 1--2-masalada
nuqtalar qo'yilgan, 3--4 va 79--80-masalada esa o'quvchi o'zi
belgilashi uchun bo'sh panjara beriladi.

Yasash:  python tools/materials/andoza/idc_geo_bob26_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_26-mavzu_asl.tex"
JAMI = 85

BIRLIK = 0.52          # bitta katak sm da


def panjara(xmin, xmax, ymin, ymax, nuqtalar=(), qadam=BIRLIK):
    """Koordinata tekisligi; `nuqtalar` -- (nom, x, y, dx, dy)."""
    t = [r"\begin{tikzpicture}[x=%scm,y=%scm]" % (qadam, qadam),
         # Panjara butun koordinatalarda: `grid` boshlang'ich burchakdan
         # 1 qadam bilan chizadi, shuning uchun chegara ham butun.
         r"\draw[help lines,color=nazbr,step={(1,1)}] (%s,%s) grid (%s,%s);"
         % (xmin - 1, ymin - 1, xmax + 1, ymax + 1),
         r"\draw[->,thick] (%s,0) -- (%s,0);" % (xmin - 0.9, xmax + 0.9),
         r"\draw[->,thick] (0,%s) -- (0,%s);" % (ymin - 0.9, ymax + 0.9)]
    for x in range(xmin, xmax + 1):
        if x:
            t.append(r"\node[font=\scriptsize,inner sep=1.2pt,"
                     r"anchor=%s] at (%s,-0.08) {$%s$};"
                     % ("north" if x > 0 else "north", x, x))
    for y in range(ymin, ymax + 1):
        if y:
            t.append(r"\node[font=\scriptsize,inner sep=1.2pt,"
                     r"anchor=east] at (-0.1,%s) {$%s$};" % (y, y))
    for nom, x, y, dx, dy in nuqtalar:
        t += [r"\fill (%s,%s) circle (1.9pt);" % (x, y),
              r"\node[font=\footnotesize] at (%s,%s) {$%s$};"
              % (x + dx, y + dy, nom)]
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
SIM = (r" nuqtani %s nisbatan simmetrik ko'chirishdan hosil bo'lgan "
       r"nuqtaning koordinatalarini toping.")
OQ = r"$%s$ o'qiga"
TEK = r"$%s$ tekisligiga"


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    q(1, r"$A$; $B$; $C$; $D$; $E$; $F$ nuqtalarning koordinatalarini "
      r"yozing.",
      panjara(-4, 3, -3, 3,
              (("A", 2, 3, 0.0, 0.7), ("B", -2, 2, 0.0, 0.7),
               ("C", -1, 0, 0.0, 0.7), ("D", 2, -1, 0.0, -0.7),
               ("E", -3, -1, 0.0, -0.7), ("F", 0, -2, 0.6, -0.3))))
    q(2, r"$A$; $B$; $C$; $D$; $E$; $F$ nuqtalarning koordinatalarini "
      r"yozing.",
      panjara(-4, 3, -3, 3,
              (("A", 0, 0, -0.5, 0.5), ("B", -3, 2, 0.0, 0.7),
               ("C", -2, 0, 0.0, 0.7), ("D", 1, 3, 0.0, 0.7),
               ("E", 0, -2, 0.6, -0.35), ("F", 3, -2, 0.0, -0.7))))
    q(3, r"$A(-4;2)$; $B(5;0)$; $C(-3;-4)$; $D(4;1)$; $E(0;3)$ va "
      r"$F(3;-2)$ nuqtalarni koordinatalar tekisligida tasvirlang.",
      panjara(-4, 5, -4, 3))
    q(4, r"$A(4;4)$; $B(-2;3)$; $C(0;-4)$; $D(-3;-3)$; $E(5;-2)$ va "
      r"$F(-2;0)$ nuqtalarni koordinatalar tekisligida tasvirlang.",
      panjara(-4, 5, -4, 4))
    q(5, r"$a$ ning nechta natural qiymatida $A(a-4;-2)$ nuqta "
      r"koordinatalar tekisligining uchinchi choragida yotadi?")
    q(6, r"$a$ ning nechta natural qiymatida $A(6-a;-2)$ nuqta "
      r"koordinatalar tekisligining to'rtinchi choragida yotadi?")
    q(7, r"$b$ ning nechta natural qiymatida $B(4;7-2b)$ nuqta "
      r"koordinatalar tekisligining birinchi choragida yotadi?")
    q(8, r"$b$ ning qanday qiymatlarida $B(b+2;11-2b)$ nuqta "
      r"koordinatalar tekisligining ikkinchi choragida yotadi?")
    q(9, r"$C(4;3)$ nuqtadan $OX$ va $OY$ o'qlarigacha bo'lgan "
      r"masofalar yig'indisini toping.")
    q(10, r"$C(-4;5)$ nuqtadan $OX$ va $OY$ o'qlarigacha bo'lgan "
      r"masofalar yig'indisini toping.")
    q(11, r"$D(5;-12)$ nuqtadan koordinata boshigacha bo'lgan "
      r"masofani toping.")
    q(12, r"$D(6;8)$ nuqtadan koordinata boshigacha bo'lgan masofani "
      r"toping.")
    q(13, r"$A(k-3;-4)$ nuqtadan $OY$ o'qigacha bo'lgan masofa 2 ga "
      r"teng. Bunday shartni qanoatlantiruvchi $k$ ning barcha "
      r"qiymatlari yig'indisini toping.")
    q(14, r"$A(k+2;1)$ nuqtadan $OY$ o'qigacha bo'lgan masofa 5 ga "
      r"teng. Bunday shartni qanoatlantiruvchi $k$ ning barcha "
      r"qiymatlari ko'paytmasini toping.")
    q(15, r"$B(3;k+1)$ nuqtadan $OX$ o'qigacha bo'lgan masofa 4 ga "
      r"teng. Bunday shartni qanoatlantiruvchi $k$ ning barcha "
      r"qiymatlari yig'indisini toping.")
    q(16, r"$B(-2;k-2)$ nuqtadan $OX$ o'qigacha bo'lgan masofa 5 ga "
      r"teng. Bunday shartni qanoatlantiruvchi $k$ ning barcha "
      r"qiymatlari ko'paytmasini toping.")
    q(17, r"$k>0$ va $C(k-2;1-k)$ nuqtadan $OY$ o'qigacha bo'lgan "
      r"masofa 3 ga teng bo'lsa, bu nuqtadan $OX$ o'qigacha bo'lgan "
      r"masofani toping.")
    q(18, r"$k>0$ va $D(k-10;k-3)$ nuqtadan $OX$ o'qigacha bo'lgan "
      r"masofa 5 ga teng bo'lsa, bu nuqtadan $OY$ o'qigacha bo'lgan "
      r"masofani toping.")
    q(19, r"$k$ ning qanday qiymatlarida $A(k-1;8-k)$ nuqtadan "
      r"koordinata boshigacha bo'lgan masofa 5 ga teng bo'ladi?")
    q(20, r"$k$ ning qanday qiymatlarida $A(k+3;k+10)$ nuqtadan "
      r"koordinata boshigacha bo'lgan masofa 13 ga teng bo'ladi?")

    # 21--40: simmetriya
    sim = (
        (21, "P(5;4)", OQ % "OX"), (22, "P(4;-2)", OQ % "OX"),
        (23, "P(-3;-4)", OQ % "OY"), (24, "P(-2;7)", OQ % "OY"),
        (25, "P(3;-6)", "koordinatalar boshiga"),
        (26, "P(-2;-5)", "koordinatalar boshiga"),
        (27, "A(3;2;-4)", OQ % "OX"), (28, "A(-5;5;4)", OQ % "OX"),
        (29, "B(4;-2;5)", OQ % "OY"), (30, "B(-6;3;-7)", OQ % "OY"),
        (31, "C(-4;3;-9)", OQ % "OZ"), (32, "C(1;-1;1)", OQ % "OZ"),
        (33, "D(2;4;-3)", "koordinatalar boshiga"),
        (34, "D(-5;-2;3)", "koordinatalar boshiga"),
        (35, "E(2;-3;-4)", TEK % "OXY"), (36, "E(-5;3;7)", TEK % "OXY"),
        (37, "F(9;-12;5)", TEK % "OXZ"), (38, "F(3;-3;-3)", TEK % "OXZ"),
        (39, "K(-2;-3;-4)", TEK % "OYZ"), (40, "K(6;-2;-1)", TEK % "OYZ"),
    )
    for no, nuq, nima in sim:
        q(no, ("$%s$" % nuq) + SIM % nima)

    # 41--44: kesma o'rtasi
    q(41, r"$A(6;8)$ va $B(4;-2)$ nuqtalar berilgan. $AB$ kesma "
      r"o'rtasidagi nuqtaning koordinatalarini toping.")
    q(42, r"$A(-4;3)$ va $B(2;-7)$ nuqtalar berilgan. $AB$ kesma "
      r"o'rtasidagi nuqtaning koordinatalarini toping.")
    q(43, r"$A(2;-3;5)$ va $B(-4;11;-3)$ nuqtalar berilgan. $AB$ kesma "
      r"o'rtasidagi nuqtaning koordinatalarini toping.")
    q(44, r"$A(3;-1;1)$ va $B(-5;7;-11)$ nuqtalar berilgan. $AB$ kesma "
      r"o'rtasidagi nuqtaning koordinatalarini toping.")

    # 45--48: ikkinchi uch
    q(45, r"Agar kesmaning bir uchi $A(2;7)$, o'rtasi $C(3;2)$ nuqtada "
      r"bo'lsa, kesmaning ikkinchi uchi koordinatalarini toping.")
    q(46, r"Agar kesmaning bir uchi $A(-1;3)$, o'rtasi $C(5;-2)$ "
      r"nuqtada bo'lsa, kesmaning ikkinchi uchi koordinatalarini "
      r"toping.")
    q(47, r"Agar kesmaning bir uchi $A(1;-1;4)$, o'rtasi $C(2;3;2)$ "
      r"nuqtada bo'lsa, kesmaning ikkinchi uchi koordinatalarini "
      r"toping.")
    q(48, r"Agar kesmaning bir uchi $A(5;3;1)$, o'rtasi $C(1;3;5)$ "
      r"nuqtada bo'lsa, kesmaning ikkinchi uchi koordinatalarini "
      r"toping.")

    # 49--50: nuqtaga nisbatan simmetriya
    q(49, r"$A(2;7)$ nuqtani $B(-1;3)$ nuqtaga nisbatan simmetrik "
      r"ko'chirishdan hosil bo'lgan nuqtaning koordinatalarini toping.")
    q(50, r"$A(-3;2)$ nuqtani $B(2;1)$ nuqtaga nisbatan simmetrik "
      r"ko'chirishdan hosil bo'lgan nuqtaning koordinatalarini toping.")

    # 51--54: kesmani nisbatda bo'lish
    for no, a, b, nis in ((51, "A(3;9)", "B(-3;6)", "2:1"),
                          (52, "A(5;2)", "B(-1;8)", "2:1"),
                          (53, "A(3;7)", "B(8;-3)", "3:2"),
                          (54, "A(-2;5)", "B(6;-7)", "3:1")):
        q(no, r"$%s$ va $%s$ nuqtalar berilgan. $AB$ kesmani $A$ "
          r"uchidan boshlab hisoblaganda $%s$ nisbatda bo'luvchi $C$ "
          r"nuqtaning koordinatalarini toping." % (a, b, nis))

    # 55--57: og'irlik markazi
    q(55, r"Uchlari $A(2;7)$; $B(4;-1)$ va $C(6;3)$ nuqtalarda bo'lgan "
      r"uchburchak og'irlik markazining koordinatalarini toping.")
    q(56, r"Uchlari $A(-2;7)$; $B(8;2)$ va $C(-6;9)$ nuqtalarda "
      r"bo'lgan uchburchak og'irlik markazining koordinatalarini "
      r"toping.")
    q(57, r"Uchlari $A(-4;4;3)$; $B(7;-4;9)$ va $C(12;6;-3)$ "
      r"nuqtalarda bo'lgan uchburchak og'irlik markazining "
      r"koordinatalarini toping.")

    # 58--60: parallelogramm to'rtinchi uchi
    for no, a, b, c in ((58, "A(3;2)", "B(4;-1)", "C(5;-3)"),
                        (59, "A(-3;1)", "B(5;4)", "C(2;-11)"),
                        (60, "A(4;3)", "B(-2;9)", "C(0;-2)")):
        q(no, r"Uchlari $%s$; $%s$; $%s$ nuqtalarda bo'lgan $ABCD$ "
          r"parallelogramm $D$ uchining koordinatalarini toping."
          % (a, b, c))

    # 61--64: kesma uzunligi
    for no, a, b in ((61, "A(2;-1)", "B(-1;-5)"),
                     (62, "A(-5;3)", "B(0;-9)"),
                     (63, "A(4;5;3)", "B(-2;2;1)"),
                     (64, "A(-2;7;0)", "B(4;1;-3)")):
        q(no, r"Uchlari $%s$ va $%s$ nuqtalarda bo'lgan $AB$ kesma "
          r"uzunligini toping." % (a, b))

    # 65--68
    q(65, r"$OX$ o'qida shunday $M$ nuqtani topingki, bu nuqtadan "
      r"$N(2;2)$ nuqtagacha bo'lgan masofa $\sqrt{13}$ ga teng "
      r"bo'lsin.")
    q(66, r"$OY$ o'qida shunday $K$ nuqtani topingki, bu nuqtadan "
      r"$L(-5;2)$ nuqtagacha bo'lgan masofa $\sqrt{41}$ ga teng "
      r"bo'lsin.")
    q(67, r"$A(-3;4;-7)$ nuqtadan $OZ$ o'qigacha bo'lgan masofani "
      r"toping.")
    q(68, r"$A(-2;-3;4)$ nuqtadan $OY$ o'qigacha bo'lgan masofani "
      r"toping.")

    # 69--72: mediana uzunligi
    q(69, r"Uchlari $A(2;4)$; $B(1;-3)$ va $C(5;5)$ nuqtalarda bo'lgan "
      r"$ABC$ uchburchakning $AD$ medianasi uzunligini toping.")
    q(70, r"Uchlari $A(-1;3)$; $B(3;5)$ va $C(3;0)$ nuqtalarda bo'lgan "
      r"$ABC$ uchburchakning $CF$ medianasi uzunligini toping.")
    q(71, r"Uchlari $A(3;2;-1)$; $B(1;-1;5)$ va $C(-1;3;-1)$ "
      r"nuqtalarda bo'lgan $ABC$ uchburchakning $AD$ medianasi "
      r"uzunligini toping.")
    q(72, r"Uchlari $A(1;-2;4)$; $B(3;1;3)$ va $C(1;-1;7)$ nuqtalarda "
      r"bo'lgan $ABC$ uchburchakning $AD$ medianasi uzunligini toping.")

    # 73--74: teng uzoqlashgan nuqta
    q(73, r"$x$ ning qanday qiymatida $A(x;2;3)$ nuqta $B(1;3;1)$ va "
      r"$C(-1;1;2)$ nuqtalardan teng uzoqlashgan bo'ladi?")
    q(74, r"$x$ ning qanday qiymatida $A(x;-1;0)$ nuqta $B(-1;2;4)$ va "
      r"$C(3;2;-1)$ nuqtalardan teng uzoqlashgan bo'ladi?")

    # 75--76: diagonallar o'rtalari
    q(75, r"Uchlari $A(2;3)$; $B(3;7)$; $C(8;5)$ va $D(5;3)$ "
      r"nuqtalarda bo'lgan $ABCD$ to'rtburchakning diagonallari "
      r"o'rtalari orasidagi masofani toping.")
    q(76, r"Uchlari $A(3;-1)$; $B(4;3)$; $C(7;5)$ va $D(8;3)$ "
      r"nuqtalarda bo'lgan $ABCD$ to'rtburchakning diagonallari "
      r"o'rtalari orasidagi masofani toping.")

    # 77--78
    q(77, r"$x$ va $y$ ning qanday qiymatlarida uchlari $A(3;2)$; "
      r"$B(5;3)$; $C(7;3)$ va $D(x;y)$ nuqtalarda bo'lgan $ABCD$ "
      r"to'rtburchak parallelogramm bo'ladi?")
    q(78, r"$x$ va $y$ ning qanday qiymatlarida uchlari $A(-1;3)$; "
      r"$B(1;5)$; $C(3;5)$ va $D(x;y)$ nuqtalarda bo'lgan $ABCD$ "
      r"to'rtburchak parallelogramm bo'ladi?")

    # 79--85: iqtidorli o'quvchilar uchun
    q(79, r"Uchlari $A(1;2)$; $B(3;5)$ va $C(5;1)$ nuqtalarda bo'lgan "
      r"uchburchak yuzini toping.", panjara(-1, 6, -1, 5))
    q(80, r"Uchlari $A(-2;2)$; $B(0;3)$ va $C(4;2)$ nuqtalarda bo'lgan "
      r"uchburchak yuzini toping.", panjara(-2, 4, -1, 4))
    q(81, r"$(4;8)$ nuqtadan koordinata tekisligining to'rtinchi "
      r"choragi bissektrisasigacha bo'lgan eng qisqa masofani toping.")
    q(82, r"$(-2;6)$ nuqtadan koordinata tekisligining birinchi "
      r"choragi bissektrisasigacha bo'lgan eng qisqa masofani toping.")
    q(83, r"Uchlari $A(2;7)$ va $B(34;31)$ nuqtalarda bo'lgan $AB$ "
      r"kesmaga nechta butun koordinatali nuqta tegishli bo'ladi?")
    q(84, r"Uchlari $A(3;2)$ va $B(43;27)$ nuqtalarda bo'lgan $AB$ "
      r"kesmaga nechta butun koordinatali nuqta tegishli bo'ladi?")
    q(85, r"Uchlari $A(2;2)$; $B(6;6)$ va $C(1;4)$ nuqtalarda bo'lgan "
      r"$ABC$ uchburchakning $AB$ tomoni va $CD$ medianasi orasidagi "
      r"burchakni toping.")
    return m


# Kitobning javob kaliti (340-bet) -- so'zma-so'z ko'chirilgan.
# 3 va 4-masalada javob berilmagan (nuqtalarni chizish topshirig'i).
KALIT = [
    r"$A(2;3)$, $B(-2;2)$, $C(-1;0)$, $D(2;-1)$, $E(-3;-1)$, $F(0;-2)$",
    r"$A(0;0)$, $B(-3;2)$, $C(-2;0)$, $D(1;3)$, $E(0;-2)$, $F(3;-2)$",
    "---", "---",
    "$3$", "$5$", "$3$", r"$(-\infty;-2)$", "$7$", "$9$", "$13$", "$10$",
    "$6$", "$-21$", "$-2$", "$-21$", "$4$", "$2$", "$4;5$", "$2;-15$",
    "$(5;-4)$", "$(4;2)$", "$(3;-4)$", "$(2;7)$", "$(-3;6)$", "$(2;5)$",
    "$(3;-2;4)$", "$(-5;-5;-4)$", "$(-4;-2;-5)$", "$(6;3;7)$",
    "$(4;-3;-9)$", "$(-1;1;1)$", "$(-2;-4;3)$", "$(5;2;-3)$",
    "$(2;-3;4)$", "$(-5;3;-7)$", "$(9;12;5)$", "$(3;3;-3)$",
    "$(2;-3;-4)$", "$(-6;-2;-1)$", "$(5;3)$", "$(-1;-2)$", "$(-1;4;1)$",
    "$(-1;3;-5)$", "$(4;-3)$", "$(11;-7)$", "$(3;7;0)$", "$(-3;3;9)$",
    "$(-4;-1)$", "$(7;0)$", "$(-1;7)$", "$(1;6)$", "$(6;1)$", "$(4;-4)$",
    "$(4;3)$", "$(0;6)$", "$(5;2;3)$", "$(4;0)$", "$(-6;-14)$",
    "$(6;-8)$", "$5$", "$13$", "$7$", "$9$", "$(5;0)$; $(-1;0)$",
    "$(0;6)$; $(0;-2)$", "$5$", r"$2\sqrt5$", r"$\sqrt{10}$",
    r"$2\sqrt5$", r"$\sqrt{19}$", r"$\sqrt6$", r"$\frac{3}{4}$",
    r"$-\frac{7}{8}$", r"$\sqrt2$", r"$\sqrt2$", "$x=5$; $y=2$",
    "$x=1$; $y=3$", "$7$", "$3$", r"$6\sqrt2$", r"$4\sqrt2$", "$9$",
    "$6$", r"$45^{\circ}$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 26-MAVZU
%%  "Koordinatalar sistemasi" (332–340-betlar, 85 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob26_asl.py
%%
%%  79--85-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_26-mavzu_asl.tex
%% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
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

\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections}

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
\fancyhead[L]{\color{brand}\naz\footnotesize 26.\ KOORDINATALAR SISTEMASI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}
\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{#1}\vspace{0.8mm}}

\tikzset{
  nuq/.style={circle,fill,inner sep=1.05pt},
  chiz/.style={thick},
  belgi/.style={font=\footnotesize,fill=white,inner sep=0.7pt},
  boya/.style={fill=nazbr,fill opacity=0.55},
}
%% DIQQAT: makroslar argumentni QAVSI BILAN oladi -- `\lb{(1,2)}{(0,0.2)}{$A$}`.
\newcommand{\lb}[3]{\node[belgi] at ($#1+#2$) {#3};}
\newcommand{\lbm}[4]{\node[belgi] at ($#1!0.5!#2+#3$) {#4};}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{26.\ Koordinatalar sistemasi}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 332--340-betlar\ \ ·\ \ 85 masala}
\par\vspace{2.5mm}}

\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{3}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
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
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s" % yoq)
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn, chizma in m:
        if no == 79:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
        if chizma:
            tana.append("\\chizma{%s}\n" % chizma)
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for x in m if x[2])
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d (chizmali %d, chizmasiz %d)"
          % (len(m), chizmali, len(m) - chizmali))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
