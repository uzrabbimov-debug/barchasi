# -*- coding: utf-8 -*-
"""IDC "2-kitob" 5-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ratsional tengsizliklar (2-qism)", 64--75-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 90 masalaning 90 tasi ham skandan o'qildi va kitobning
74-betidagi javob kaliti bilan algebraik tekshirildi (90/90 mos).

BITTA ISTISNO --- 41-masala:
  skanda daraja ko'rsatkichining IKKINCHI raqami so'ngan
  ("$(x^{2}-5x)^{1?}<(8-3x)^{1?}$"). Kalit ($(-2;4)$) ko'rsatkich
  TOQ ekanini bir qiymatli aniqlaydi (juft ko'rsatkichda javob
  boshqacha chiqadi), lekin raqamning O'ZI vizual aniqlanmaydi.
  Shuning uchun 41-masala `SOURCE_RECONSTRUCTED_WITH_KEY`
  (`reconstruction_basis = ANSWER_KEY_CONSISTENCY`,
   `requires_expert_review = true`, `publish_eligible = false`)
  deb belgilanadi --- `SOURCE_VERIFIED` EMAS.

    python tools/materials/andoza/idc_alg2_bob5_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_5-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 5, 64, 75, 90
NOM = "Ratsional tengsizliklar (2-qism)"

IQTIDORLI = 81
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-10. Tengsizliklar sistemasini yeching.",
    11: ("11-14. Qo'shtengsizlikning yechimi bo'ladigan butun "
         "sonlar nechta?"),
    15: "15-20. Tengsizliklar sistemasini yeching.",
    21: "21-26. Funksiyaning aniqlanish sohasini toping.",
    31: "31-65. Tengsizlikni yeching.",
    82: "82-84. Tengsizlikni yeching.",
    85: "85-88. Tengsizliklar sistemasini yeching.",
}


def sis(a: str, b: str) -> str:
    return r"\[\begin{cases}%s\\%s\end{cases}\]" % (a, b)


def ildiz_shart(chap: str, ong: str, shart: str) -> str:
    return (r"$%s$ ning qanday qiymatlarida $%s$ tenglamaning "
            r"ildizi %s?" % (chap, ong, shart))


# ── 64--65-bet, 1--10: tengsizliklar sistemasi ────────────────
MASALALAR: list[str] = [
    sis("x<3", "(x-1)(x+5)\\le 0"),
    sis("x>2", "x^{2}-3x<0"),
    sis("x>1", "x^{2}-3x\\le 0"),
    sis("2x-3>1", "x^{2}-3x\\le 0"),
    sis("x^{2}+8x-8>1", "x^{2}+4x\\le 0"),
    sis("4x^{2}>49", "x^{2}-4x-5\\le 0"),
    sis("x^{2}-3x>0", "x^{2}-2x-8\\le 0"),
    sis("x^{2}-3x-4<0", "x^{2}-3x+2\\ge 0"),
    sis("(x-1)^{2}+(x+3)^{2}\\ge 10", "x^{2}-8x\\le 0"),
    sis("(x-2)^{2}+(x-4)^{2}\\le 20", "x^{2}-3x\\ge 0"),
]

# ── 65-bet, 11--14: qo'shtengsizlik ───────────────────────────
MASALALAR += [
    r"$0\le x^{2}-6x\le 7$",
    r"$5x\le x^{2}+6\le 7x$",
    r"$7x\le x^{2}+10\le 11x$",
    r"$0\le\dfrac{x-4}{x-2}\le\dfrac{1}{2}$",
]

# ── 65--66-bet, 15--20: tengsizliklar sistemasi ───────────────
MASALALAR += [
    sis(r"x<\dfrac{25}{x}", r"x>\dfrac{36}{x}"),
    sis(r"x<\dfrac{9}{x}", r"x>\dfrac{49}{x}"),
    sis(r"\dfrac{1}{3x^{2}-2x}>\dfrac{1}{5}",
        r"\dfrac{1}{3x^{2}-2x}<1"),
    sis(r"\dfrac{1}{4x^{2}-3x}>\dfrac{1}{7}",
        r"\dfrac{1}{4x^{2}-3x}<1"),
    sis(r"\dfrac{2}{x}<\dfrac{4}{x^{2}}", r"x^{2}\le 4"),
    sis(r"\dfrac{3}{x}<\dfrac{7}{x^{2}}", r"x^{2}\le 9"),
]

# ── 66-bet, 21--26: aniqlanish sohasi ─────────────────────────
MASALALAR += [
    r"$y=\sqrt{x^{2}-9}+\dfrac{2}{\sqrt{7-x}}$",
    r"$y=\sqrt{x^{2}-16}+\dfrac{2}{\sqrt{5-x}}$",
    r"$y=\sqrt{x^{2}-25}+\dfrac{2}{\sqrt{x+6}}$",
    r"$y=\sqrt{x^{2}-4}-\sqrt{x^{2}-3x-4}$",
    r"$y=\sqrt{x^{2}-4x}-\sqrt{25-x^{2}}$",
    r"$y=\sqrt{8x-x^{2}}-\dfrac{1}{x-2}$",
]

# ── 66--67-bet, 27--30 ────────────────────────────────────────
MASALALAR += [
    (sis("x^{2}+8x-9<0", "x^{2}+15x+56\\ge 0")
     + " tengsizliklar sistemasining butun yechimlari nechta?"),
    (sis("x^{2}-3x+2>0", "x^{2}-12x+32\\le 0")
     + " tengsizliklar sistemasining butun yechimlari "
       "yig'indisini toping."),
    (sis(r"\dfrac{x+2}{x^{2}-3x-10}<0",
         r"\dfrac{1}{x^{2}-8x+12}\le 0")
     + " tengsizliklar sistemasining eng katta va eng kichik "
       "butun yechimlari ayirmasini toping."),
    (sis("x^{2}-8x+16>0", "x^{2}-2x-15\\le 0")
     + " tengsizliklar sistemasining butun yechimlari "
       "yig'indisini toping."),
]

# ── 67--70-bet, 31--65: tengsizlikni yeching ──────────────────
MASALALAR += [
    r"$x^{4}+3x^{2}-4>0$",
    r"$x^{4}-13x^{2}+36\le 0$",
    r"$x^{4}+7x^{2}+12>0$",
    r"$x^{4}-5x^{2}+4\ge 0$",
    r"$x^{8}-17x^{4}+16\le 0$",
    r"$x^{9}>5^{9}$",
    r"$x^{7}>2^{7}$",
    r"$x^{4}\le x^{7}$",
    r"$x^{8}\le 3^{8}$",
    r"$(x-4)^{7}>(2x+3)^{7}$",
    r"$\left(x^{2}-5x\right)^{13}<(8-3x)^{13}$",
    r"$(5x-4)^{7}\le x^{14}$",
    r"$(3x-2)^{9}\ge x^{18}$",
    r"$(5x+4)^{22}<(4x+5)^{22}$",
    r"$(5-4x)^{12}>(10-9x)^{12}$",
    r"$(x-2)^{8}<\left(x^{2}-4\right)^{8}$",
    r"$(x-3)^{12}>\left(x^{2}-9\right)^{12}$",
    r"$\left(x^{2}-x+1\right)\left(x^{2}-x+3\right)<15$",
    r"$\left(x^{2}+2x+3\right)\left(x^{2}+2x+4\right)\ge 42$",
    r"$\left(x^{2}+5x+1\right)\left(x^{2}+5x+7\right)+9\le 0$",
    r"$\left(x^{2}-x\right)\left(x^{2}-x+2\right)\le 48$",
    r"$x(x+1)(x+2)(x+3)<120$",
    r"$(x-4)(x-3)(x-2)(x-1)\le 24$",
    r"$x(x+1)(x+3)(x+4)\le 40$",
    r"$(x-2)^{4}+6(x-2)^{2}-7<0$",
    r"$(x+1)^{4}-8(x+1)^{2}-9\le 0$",
    r"$(x-3)^{4}-5(x-3)^{2}-36\ge 0$",
    r"$\left(x^{2}-2x\right)^{2}+(x-1)^{2}\le 13$",
    r"$\left(x^{2}+2x\right)^{2}+(x+1)^{2}\le 73$",
    r"$x^{2}\le\dfrac{25x+125}{x+5}$",
    r"$x^{2}\ge\dfrac{9x-27}{x-3}$",
    r"$\dfrac{x^{2}-3x+1}{x-3}+\dfrac{1}{x-2}\ge x$",
    r"$\dfrac{x^{2}-5x+1}{x-5}\le x+\dfrac{2}{x-3}$",
    r"$\dfrac{x^{2}-2x-1}{x-2}+\dfrac{x^{3}-3x^{2}+2}{x-3}"
    r"\le x+x^{2}$",
    r"$\dfrac{x^{2}-4x-3}{x-4}+\dfrac{x^{3}-6x^{2}+5}{x-6}"
    r"\ge x+x^{2}$",
]

# ── 70--72-bet, 66--80: parametrli ────────────────────────────
MASALALAR += [
    ildiz_shart("k", r"\left(k^{2}-3k-4\right)x=k^{2}-9",
                "manfiy bo'ladi"),
    ildiz_shart("k", r"\left(k^{2}-25\right)x=(k-4)^{2}",
                "manfiy bo'ladi"),
    ildiz_shart("a", r"\dfrac{3x-2}{x-1}=a", "musbat bo'ladi"),
    ildiz_shart("a", r"\dfrac{x-4}{2x+1}=a+1", "manfiy bo'ladi"),
    ildiz_shart("a", r"\dfrac{x+3}{4-x}=a-2", "musbat bo'ladi"),
    r"$a$ ning qanday qiymatlarida $ax-3a=4$ tenglama ildizi "
    r"$2$ dan katta bo'ladi?",
    ildiz_shart("a", "ax+4a=10", "$1$ dan kichik bo'ladi"),
    ildiz_shart("b", "b(4-x)=6", "manfiy bo'ladi"),
    ildiz_shart("b", "b(2+x)=6", "$1$ dan katta bo'ladi"),
    r"$p$ ning qanday qiymatlarida $x^{2}+px+16=0$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$a$ ning qanday qiymatlarida $4x^{2}+ax+9=0$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$k$ ning qanday qiymatlarida $x^{2}-kx+k+3=0$ tenglama "
    r"yechimga ega bo'lmaydi?",
    r"$k$ ning qanday qiymatarida "
    r"$x^{2}-2(k+2)x+20-k^{2}=0$ tenglama $2$ ta ildizga "
    r"ega bo'ladi?",
    r"$a$ ning qanday qiymatlarida $ax^{2}-6x+a>0$ tengsizlik "
    r"$x$ ning ixtiyoriy qiymatida o'rinli bo'ladi?",
    r"$k$ ning qanday qiymatlarida $kx^{2}+12x+k+5<0$ "
    r"tengsizlik yechimga ega bo'lmaydi?",
]

# ── 72-bet, 81--84: iqtidorli o'quvchilar uchun ───────────────
MASALALAR += [
    r"$a$ manfiy son bo'lsa, $-x\le\dfrac{1}{ax}$ tengsizlikni "
    r"yeching.",
    r"$\left(x^{2}+x-2\right)\left(x^{2}+7x+10\right)>112$",
    r"$\dfrac{72}{\left(x^{2}+4x-5\right)^{2}}"
    r"+\dfrac{17}{x^{2}+4x-5}+1\ge 0$",
    r"$\dfrac{12}{\left(x^{2}+6x+5\right)^{2}}"
    r"+\dfrac{7}{x^{2}+6x+5}+1\ge 0$",
]

# ── 73-bet, 85--90 ────────────────────────────────────────────
MASALALAR += [
    sis(r"\left(5x^{2}-12x+4\right)^{2}"
        r"+\left(2x^{2}-7x+6\right)^{2}\le 0",
        "x^{5}-2x^{4}-x^{2}+5\\ge 0"),
    sis(r"\left(5x^{2}-17x+6\right)^{2}"
        r"+\left(3x^{2}-13x+12\right)^{2}\le 0",
        "x^{5}-3x^{4}-x^{2}+10\\ge 0"),
    sis(r"\left(x^{2}-5x-6\right)^{2}\le 0",
        r"\dfrac{1}{x^{15}+14x-18}<0"),
    sis(r"\left(x^{2}-2x-3\right)^{2}\le 0",
        r"\dfrac{1}{x^{15}-14x-19}>0"),
    ("Tengsizliklar sistemasining barcha butun yechimlarini "
     "toping."
     + sis(r"\dfrac{1}{5(x-2)^{2}+6(y-4)^{2}}\ge\dfrac{1}{7}",
           r"\dfrac{1}{8(x-3)^{2}+7(y-5)^{2}}\ge\dfrac{1}{9}")),
    ("Tengsizliklar sistemasining barcha butun yechimlarini "
     "toping."
     + sis(r"\dfrac{1}{4(x-1)^{2}+5(y-3)^{2}}\ge\dfrac{1}{6}",
           r"\dfrac{1}{7(x-2)^{2}+6(y-4)^{2}}\ge\dfrac{1}{8}")),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 74-betidagi javoblar bo'limi.
# 90/90 javob algebraik qayta hisoblab tasdiqlandi.
KALIT = [
    r"$[-5;1]$", r"$(2;3)$", r"$(1;3]$", r"$(2;3]$",
    r"$\varnothing$", r"$(3{,}5;5]$", r"$[-2;0)\cup(3;4]$",
    r"$(-1;1]\cup[2;4)$", r"$[0;8]$", r"$[3;6]\cup\{0\}$",
    r"$4$", r"$6$", r"$8$", r"$3$",
    r"$(-6;-5)$", r"$(-7;-3)$",
    r"$\left(-1;-\tfrac{1}{3}\right)\cup\left(1;\tfrac{5}{3}\right)$",
    r"$\left(-1;-\tfrac{1}{4}\right)\cup\left(1;\tfrac{7}{4}\right)$",
    r"$[-2;0)\cup(0;2)$",
    r"$[-3;0)\cup\left(0;\tfrac{7}{3}\right)$",
    r"$(-\infty;-3]\cup[3;7)$", r"$(-\infty;-4]\cup[4;5)$",
    r"$(-6;-5]\cup[5;\infty)$", r"$(-\infty;-2]\cup[4;\infty)$",
    r"$[-5;0]\cup[4;5]$", r"$[0;2)\cup(2;8]$",
    r"$9$ ta", r"$30$", r"$1$", r"$5$",
    r"$(-\infty;-1)\cup(1;\infty)$", r"$[-3;-2]\cup[2;3]$",
    r"$\mathbf{R}$",
    r"$(-\infty;-2]\cup[-1;1]\cup[2;\infty)$",
    r"$[-2;-1]\cup[1;2]$",
    r"$(5;\infty)$", r"$(2;\infty)$", r"$[1;\infty)\cup\{0\}$",
    r"$[-3;3]$", r"$(-\infty;-7)$", r"$(-2;4)$",
    r"$(-\infty;1]\cup[4;\infty)$", r"$[1;2]$", r"$(-1;1)$",
    r"$\left(1;\tfrac{15}{13}\right)$",
    r"$(-\infty;-3)\cup(-1;2)\cup(2;\infty)$",
    r"$(-4;-2)$", r"$(-1;2)$",
    r"$(-\infty;-3]\cup[1;\infty)$", r"$\{-1;-4\}$",
    r"$[-2;3]$", r"$(-5;2)$", r"$[0;5]$", r"$[-5;1]$",
    r"$(1;3)$", r"$[-4;2]$", r"$(-\infty;0]\cup[6;\infty)$",
    r"$[-1;3]$", r"$[-4;2]$", r"$(-5;5]$",
    r"$(-\infty;-3]\cup(3;\infty)$",
    r"$\left(2;\tfrac{5}{2}\right]\cup(3;\infty)$",
    r"$(3;5)\cup[7;\infty)$", r"$(-\infty;-1]\cup(2;3)$",
    r"$[1;4)\cup(6;\infty)$",
    r"$(-3;-1)\cup(3;4)$", r"$(-5;4)\cup(4;5)$",
    r"$(-\infty;2)\cup(3;\infty)$",
    r"$(-\infty;-5)\cup\left(-\tfrac{1}{2};\infty\right)$",
    r"$(-\infty;1)\cup\left(\tfrac{11}{4};\infty\right)$",
    r"$(-\infty;-4)\cup(0;\infty)$",
    r"$(-\infty;0)\cup(2;\infty)$",
    r"$\left(0;\tfrac{3}{2}\right)$", r"$(0;2)$",
    r"$(-8;8)$", r"$(-12;12)$", r"$(-2;6)$",
    r"$(-\infty;-4)\cup(2;\infty)$", r"$(3;\infty)$",
    r"$(4;\infty)$",
    r"$\left[-\tfrac{1}{\sqrt{-a}};0\right)\cup"
    r"\left[\tfrac{1}{\sqrt{-a}};\infty\right)$",
    r"$(-\infty;-6)\cup(2;\infty)$",
    r"$(-\infty;-5)\cup(-5;-3]\cup[-1;1)\cup(1;\infty)\cup\{-2\}$",
    r"$(-\infty;-5)\cup(-5;-4]\cup[-2;-1)\cup(-1;\infty)\cup\{-3\}$",
    r"$x=2$", r"$x=3$", r"$x=-1$", r"$x=3$",
    r"$x=2,\ y=5$;\ \ $x=3,\ y=4$",
    r"$x=1,\ y=4$;\ \ $x=2,\ y=3$",
]

KICHIK: dict[int, str] = {n: r"\small" for n in (
    17, 18, 27, 28, 29, 30, 64, 65, 66, 67,
    83, 84, 85, 86, 87, 88, 89, 90)}

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 5-MAVZU
%%  "Ratsional tengsizliklar (2-qism)"
%%  (64-75-betlar, 90 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob5_asl.py
%%
%%  81--84-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_5-mavzu_asl.tex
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
  5.\ RATSIONAL TENGSIZLIKLAR (2-QISM)}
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
