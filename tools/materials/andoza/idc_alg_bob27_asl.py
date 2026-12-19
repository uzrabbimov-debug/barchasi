# -*- coding: utf-8 -*-
"""IDC "1-kitob" 27-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ildizli ifodalar", 330--343-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 31.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob27_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_27-mavzu_asl.tex")

MAVZU, BET_BOSH = 27, 330
NOM = "Ildizli ifodalar"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()

MASALALAR: list[str] = []

# ── 330-bet, 1--17 ────────────────────────────────────────────
MASALALAR += [
    r"$\sqrt{a}\,(\sqrt{a}+\sqrt{b})$",
    r"$\sqrt{ab}\,(\sqrt{ab}+\sqrt{b})$",
    r"$(\sqrt{a}+\sqrt{b})(\sqrt{a}-\sqrt{b})$",
    r"$(\sqrt{x}+2\sqrt{y})(\sqrt{x}-2\sqrt{y})$",
    r"$(\sqrt{a}+2\sqrt{b})^{2}$",
    r"$(\sqrt{x}+3)(\sqrt{x}-3)$",
    r"$(\sqrt{a}+\sqrt{b})(a-\sqrt{ab}+b)$",
    r"$(\sqrt{a}+\sqrt{b})(a+b)$",
    r"$(a-1)(\sqrt{a}+1)$",
    r"$(\sqrt{a}-\sqrt{b})^{3}$",
    r"$a+2\sqrt{a}$",
    r"$a+\sqrt{ab}$",
    r"$a\sqrt{b}+b\sqrt{a}$",
    r"$a-b$",
    r"$x-4y$",
    r"$x-9$",
    r"$4a-1$",
]
SARLAVHA[1] = "1-10. Qavslarni oching."
SARLAVHA[11] = "11-25. Ildizli ifodalarni ko'paytuvchilarga ajrating."

# ── 331-bet: SKANGA TUSHMAGAN (18--29-masalalar) ──────────────
YOQ_MATN = (r"\textit{\small(kitobning 331-beti skanga tushmagan --- "
            r"shart yo'q)}")
MANBA_YOQ = tuple(range(18, 30))
MASALALAR += [YOQ_MATN] * 12

# ── 332-bet, 30--40 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{7a^{2}-21}{\sqrt{3}+a}$",
    r"$\dfrac{x-y}{x+2\sqrt{xy}+y}$",
    r"$\dfrac{a-2\sqrt{a}+1}{a-1}$",
    r"$\dfrac{a-4}{a-4\sqrt{a}+4}$",
    r"$\dfrac{x-6\sqrt{x}\,y+9y^{2}}{3y-\sqrt{x}}$",
    r"$\dfrac{a-b}{a\sqrt{a}-b\sqrt{b}}$",
    r"$\dfrac{4x-y}{4x-4\sqrt{xy}+y}$",
    r"$\dfrac{a\sqrt{a}-b\sqrt{b}}"
    r"{\left(\sqrt{a}+\sqrt{b}\right)^{2}-\sqrt{ab}}$",
    r"$\dfrac{a\sqrt{a}-27}{\sqrt{a}-3}$",
    r"$\dfrac{b\sqrt{b}-125}{b-10\sqrt{b}+25}$",
    r"$\dfrac{\sqrt{c}-3}{c-6\sqrt{c}+9}$",
]

# ── 333-bet, 41--50 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{a\sqrt{a}+1}{a-\sqrt{a}+1}+\dfrac{1-a}{1+\sqrt{a}}$",
    r"$\dfrac{x\sqrt{x}-\sqrt{x}}{\sqrt{x}+1}"
    r"-\dfrac{x^{2}-1}{(x+1)(\sqrt{x}-1)}$",
    r"$\dfrac{a\sqrt{a}-8}{a+2\sqrt{a}+4}-\dfrac{a-4}{\sqrt{a}-2}$",
    r"$\dfrac{a\sqrt{a}-\sqrt{a}}{\sqrt{a}+1}"
    r"-\dfrac{a\sqrt{a}-8}{\sqrt{a}-2}$",
    r"$\dfrac{2x-10}{\sqrt{x}+\sqrt{5}}"
    r"+\dfrac{x\sqrt{x}-5\sqrt{5}}{x+\sqrt{5x}+5}$",
    r"$\dfrac{x-16}{8x}:\dfrac{\sqrt{x}+4}{4\sqrt{x}}$",
    r"$\dfrac{a-25}{a-3\sqrt{a}}:\dfrac{\sqrt{a}+5}{9-a}$",
    r"$\dfrac{3c-3d}{c+\sqrt{cp}}\cdot"
    r"\dfrac{\sqrt{c}+\sqrt{p}}{6\sqrt{d}-6\sqrt{c}}$",
    r"$\dfrac{4x}{2\sqrt{x}-\sqrt{y}}:\dfrac{12x\sqrt{x}}{4x-y}:"
    r"\dfrac{2x}{6x-3\sqrt{xy}}$",
    r"$\dfrac{x-10\sqrt{x}+25}{3\sqrt{x}+12}:"
    r"\dfrac{2\sqrt{x}-10}{x-16}$",
]
SARLAVHA[41] = "41-55. Soddalashtiring."

# ── 334-bet, 51--59 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{2-2a}{4\sqrt{a}+8\sqrt{b}}\cdot"
    r"\dfrac{a+4\sqrt{ab}+4b}{5-5\sqrt{a}}$",
    r"$\dfrac{a-25}{a+12\sqrt{a}+36}\cdot"
    r"\dfrac{3\sqrt{a}+18}{2\sqrt{a}+10}$",
    r"$\dfrac{5\sqrt{a}-10\sqrt{b}}{\sqrt{a}-5}:"
    r"\dfrac{4b-4\sqrt{ab}+a}{15-3\sqrt{a}}$",
    r"$\dfrac{a-\sqrt{a}}{2\sqrt{a}+2}\cdot"
    r"\dfrac{a+2\sqrt{a}+1}{a+4\sqrt{a}}:\dfrac{3\sqrt{a}-3}{a-16}$",
    r"$\dfrac{c+4\sqrt{c}+4}{2\sqrt{c}+2}\cdot"
    r"\dfrac{c+\sqrt{c}}{c-6\sqrt{c}+9}:\dfrac{c+2\sqrt{c}}"
    r"{6\sqrt{c}-18}$",
    r"$\sqrt{(a-3)^{2}}$, bunda $a\ge 3$;",
    r"$\sqrt{(b-4)^{2}}$, bunda $b<4$;",
    r"$\sqrt{(a-2)^{2}}+\sqrt{(a-4)^{2}}$, bunda $2\le a\le 4$;",
    r"$\sqrt{(a-3)^{2}}+\sqrt{(a-5)^{2}}$, bunda $a<3$;",
]
SARLAVHA[56] = "56-65. Ifodalarni soddalashtiring."

# ── 335-bet, 60--71 ───────────────────────────────────────────
# 62--65 da tashqi ildiz ichki ildizni ham qamraydi; bu shart
# bo'yicha tekshirildi (natija har safar to'liq kvadratga keladi).
MASALALAR += [
    r"$\sqrt{y^{2}-10y+25}+\sqrt{y^{2}-14y+49}$, bunda $y\ge 7$;",
    r"$\sqrt{x^{2}-4x+4}+\sqrt{x^{2}+8x+16}$, bunda "
    r"$-4\le x\le 2$;",
    r"$\sqrt{a^{2}+a+4+\sqrt{a^{2}-6a+9}}$, bunda $a\ge 3$;",
    r"$\sqrt{a^{2}-13a+45+\sqrt{a^{2}-8a+16}}$, bunda $a<4$;",
    r"$\sqrt{20a+92+\sqrt{a^{4}+16a^{2}+64}}$, bunda $a<-10$;",
    r"$\sqrt{10a+23+\sqrt{a^{4}+4a^{2}+4}}$, bunda $a<-5$;",
    r"$\dfrac{y}{\sqrt{x}}$",
    r"$\dfrac{a+3}{\sqrt{a^{2}-9}}$",
    r"$\dfrac{a^{2}b}{\sqrt{ab}}$",
    r"$\dfrac{4}{\sqrt{a}+\sqrt{b}}$",
    r"$\dfrac{a^{2}-b}{a-\sqrt{b}}$",
    r"$\dfrac{25b^{2}-3a}{\sqrt{3a}-5b}$",
]
SARLAVHA[66] = "66-75. Kasr maxrajini irratsionallikdan qutqaring."

# ── 336-bet, 72--80 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{1}{\sqrt{x+3}-2}$",
    r"$\dfrac{2}{3-\sqrt{2x-1}}$",
    r"$\dfrac{a-3\sqrt{a}+9}{\sqrt{a}-3}$",
    r"$\dfrac{1}{\sqrt{a}+\sqrt{b}-\sqrt{a+b}}$",
    r"$8\sqrt{\dfrac{a}{16}}-3\sqrt{\dfrac{a}{9}}$",
    r"$9\sqrt{\dfrac{b}{9}}+4\sqrt{\dfrac{b}{4}}$",
    r"$\dfrac{x}{\sqrt{x}-2}+\dfrac{4}{2-\sqrt{x}}$",
    r"$\dfrac{a}{\sqrt{a}-10}-\dfrac{20\sqrt{a}-100}{\sqrt{a}-10}$",
    r"$\dfrac{3\sqrt{a}}{5\sqrt{a}+5}+\dfrac{4\sqrt{a}}{7\sqrt{a}+7}$",
]
SARLAVHA[76] = "76-95. Soddalashtiring."

# ── 337-bet, 81--88 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{\sqrt{x}+3}{\sqrt{xy}+x}-\dfrac{\sqrt{y}-3}"
    r"{\sqrt{xy}+y}$",
    r"$\dfrac{\sqrt{a}-1}{2\sqrt{a}+2}+\dfrac{\sqrt{a}+1}"
    r"{3-3\sqrt{a}}+\dfrac{5\sqrt{a}-1}{3a-3}$",
    r"$\left(\sqrt{x}-\dfrac{x}{\sqrt{x}+1}\right)\cdot"
    r"\dfrac{x-1}{\sqrt{x}}$",
    r"$\dfrac{\sqrt{a}-2}{\sqrt{a}-3}\cdot\left(\sqrt{a}"
    r"+\dfrac{\sqrt{a}}{2-\sqrt{a}}\right)$",
    r"$\dfrac{a-16}{\sqrt{a}+3}\cdot\dfrac{1}{a+4\sqrt{a}}"
    r"-\dfrac{\sqrt{a}+4}{a-3\sqrt{a}}$",
    r"$\left(\dfrac{\sqrt{a}}{\sqrt{a}-\sqrt{b}}"
    r"-\dfrac{\sqrt{b}}{\sqrt{a}+\sqrt{b}}\right)\cdot"
    r"\dfrac{a-b}{a^{2}+ab}$",
    r"$\left(\dfrac{\sqrt{a}+\sqrt{b}}{\sqrt{a}-\sqrt{b}}"
    r"-\dfrac{\sqrt{a}-\sqrt{b}}{\sqrt{a}+\sqrt{b}}\right)\cdot"
    r"\dfrac{a-b}{\sqrt{ab}}$",
    r"$\left(\dfrac{\sqrt{a}-3}{a-4\sqrt{a}+4}"
    r"+\dfrac{\sqrt{a}+3}{a-4}\right):\dfrac{1}{\sqrt{a}-2}$",
]

# ── 338--339-betlar: SKANGA TUSHMAGAN (89--103-masalalar) ─────
YOQ_MATN2 = (r"\textit{\small(kitobning 338--339-betlari skanga "
             r"tushmagan --- shart yo'q)}")
MANBA_YOQ += tuple(range(89, 104))
MASALALAR += [YOQ_MATN2] * 15

# ── 340-bet, 104--111 ─────────────────────────────────────────
MASALALAR += [
    r"Agar $x=\dfrac{\sqrt{7}-6}{4}$ bo'lsa, $x(x+1)(x+2)(x+3)$ "
    r"ning qiymatini toping.",
    r"Ifodaning qiymatini toping:\ "
    r"$[\sqrt{1}]+[\sqrt{2}]+\ldots+[\sqrt{10}]$",
    r"$\sqrt{a+6\sqrt{a-9}}$",
    r"$\sqrt{a+2\sqrt{a-1}}$",
    r"$\sqrt{a+1+4\sqrt{a-3}}$",
    r"$\sqrt{2+2\sqrt{1-a^{2}}}$",
    r"$\sqrt{3a-1+2\sqrt{2a^{2}-a}}$",
    r"Hisoblang: $\dfrac{1}{\sqrt{1^{3}+2^{3}}}"
    r"+\dfrac{1}{\sqrt{1^{3}+2^{3}+3^{3}}}+\ldots"
    r"+\dfrac{1}{\sqrt{1^{3}+2^{3}+3^{3}+\ldots+1000^{3}}}$",
]
SARLAVHA[106] = "106-110. Soddalashtiring."
IQTIDORLI = 111

# ── 341-bet, 112--118 ─────────────────────────────────────────
MASALALAR += [
    r"Hisoblang: $[\sqrt{2^{2}-2}]+[\sqrt{3^{2}-3}]"
    r"+[\sqrt{4^{2}-4}]+\ldots+[\sqrt{100^{2}-100}]$",
    r"$a$ ning qanday qiymatlarida $a+\sqrt{35}$ va "
    r"$\dfrac{1}{a}-\sqrt{35}$ ifodalarning qiymatlari butun son "
    r"bo'ladi?",
    r"$a$ ning qanday qiymatlarida $a+\sqrt{15}$ va "
    r"$\dfrac{1}{a}-\sqrt{15}$ ifodalarning qiymatlari butun son "
    r"bo'ladi?",
    r"Agar $[\sqrt{1}]+[\sqrt{2}]+\ldots+[\sqrt{a}]=13$ bo'lsa, "
    r"$a$ ning qiymatini toping.",
    r"Kasrni qisqartiring: $\dfrac{a-b}{\sqrt{-a}+\sqrt{-b}}$",
    r"Kasrni qisqartiring: "
    r"$\dfrac{a+b-2\sqrt{ab}}{\sqrt{-a}+\sqrt{-b}}$",
    r"$\dfrac{1}{\sqrt{a-b}+\sqrt{a}+\sqrt{b}}$ kasr maxrajini "
    r"irratsionallikdan qutqaring.",
]

# ── 342--343-betlar: SKANGA TUSHMAGAN ─────────────────────────
# Bu ikki betda mavzuning qolgan masalalari (119-...) va JAVOBLAR
# bo'limi turadi. Ular skanda YO'Q, shuning uchun:
#   * mavzuning haqiqiy masala soni ANIQ EMAS (>= 118);
#   * 27-mavzu uchun JAVOB KALITI umuman mavjud emas, ya'ni
#     ko'chirma boshqa mavzulardagidek kalit bilan tekshirilmadi.
# Ikkalasi ham SOURCE_UNCLEAR sifatida qayd etiladi.
JAMI = 118
KALIT_YOQ = True


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK = {n: r"\small" for n in (49, 54, 55, 82, 85, 86, 87, 88,
                                 111, 112, 118)}

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 27-MAVZU
%%  "Ildizli ifodalar"
%%  (330-343-betlar; skanda 330, 332-337, 340-341-betlar bor)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob27_asl.py
%%
%%  SKANGA TUSHMAGAN BETLAR:
%%    331      -> 18--29-masalalar
%%    338-339  -> 89--103-masalalar
%%    342-343  -> 119-... masalalar va javob kaliti
%%  Shu sababli mavzuning to'liq masala soni aniq emas va bu
%%  mavzuda javob kaliti yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_27-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 27.\ ILDIZLI IFODALAR}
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
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1mm}}
{\centering{\color{kul}\naz\footnotesize\textit{Kitobning javoblar
bo'limi (342--343-betlar) skanga tushmagan --- kalit mavjud emas.}
\par\vspace{1.5mm}}}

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
    tana.append(OXIR % ("\n".join(["\\item ---"] * JAMI)))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  manbada yo'q: %d %s" % (len(MANBA_YOQ), list(MANBA_YOQ)))
    print("  javob kaliti: YO'Q (342-343-betlar skanda yo'q)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
