# -*- coding: utf-8 -*-
"""IDC "2-kitob" 9-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Irratsional tenglamalar", 118--129-bet (javob kaliti
129--130-betda, 131-bet -- "Qaydlar uchun" bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 111 masalaning 111 tasi ham skandan o'qildi.
110 tasi kitobning 129--130-betidagi javob kaliti bilan
hisoblab tekshirildi (110/110 mos) -- `SOURCE_VERIFIED`.

  * 97-masala. Ildiz ko'rsatkichi skanda siyoh bilan to'lib
    ketgan. 900 dpi da qayta o'qildi va shu mavzudagi TASDIQLANGAN
    "3" ko'rsatkichi (5-masala, kaliti $\\pm1$) bilan yonma-yon
    solishtirildi: "3" ingichka va ochiq, 97-dagi belgi esa
    to'la uchburchak -- ya'ni "4". Kalit ("1 ta") bu ikkisini
    ajratmaydi (har ikkala o'qishda ham ildiz bitta), shuning
    uchun o'qish CHIZIQ SHAKLIGA asoslangan.

  * 109-masala. SOURCE BUG -- kalit shart bilan mos EMAS.
    Shart skanda ochiq o'qiladi (600 dpi):
        sqrt(x) + sqrt(x+7) + sqrt(x^2+7x) = 35 - 2x
    Kitob kaliti: 9. Lekin x=9 da chap tomon 3+4+12=19,
    o'ng tomon 35-18=17. Haqiqiy ildiz x ~ 8,4011 (irratsional).
    Kalit ham, shart ham skanda aniq -- demak xato KITOBDA.
    Shart KITOBDAGIDEK ko'chirildi, kalit ham KITOBDAGIDEK
    (9) qoldirildi; bu masala `KEY_MISMATCH` deb belgilanadi va
    HECH QACHON `ANSWER_KEY_ALIGNMENT_VERIFIED` bo'lmaydi.

101--111-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
Kitobdagi sarlavha "101-110" deb yozilgan, lekin bo'limda 111 ta
masala bor (111-masala ham shu bo'limda). Sarlavha
KITOBDAGIDEK qoldirildi.

    python tools/materials/andoza/idc_alg2_bob9_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_9-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 9, 118, 129, 111
NOM = "Irratsional tenglamalar"

IQTIDORLI = 101
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-20. Tenglamani yeching.",
    21: "21-40. Tenglamani yeching.",
    41: "41-60. Tenglamani yeching.",
    61: ("61-65. Tenglamaning butun ildizlari yig'indisini "
         "toping."),
    66: "66-70. Tenglamaning haqiqiy ildizlari sonini toping.",
    71: "71-90. Tenglamani yeching.",
    91: "91-100. Tenglamaning haqiqiy yechimlari sonini toping.",
    101: "101-110. Tenglamani yeching.",
}


def teng(chap: str, ong: str) -> str:
    return r"$%s=%s$" % (chap, ong)


# ── 118--119-bet, 1--20 ───────────────────────────────────────
MASALALAR: list[str] = [
    r"$\sqrt{x}=3$",
    r"$\sqrt{x}=-2$",
    r"$\sqrt{x-4}=3$",
    r"$\sqrt{x^{2}-144}=5$",
    r"$\sqrt[3]{x^{2}-9}=-2$",
    r"$\sqrt{x+1+\sqrt2}=\sqrt[4]{2}$",
    r"$\sqrt{x-2\sqrt3-1}=\sqrt3-1$",
    r"$\sqrt{\dfrac{x+1}{x-1}}=3$",
    r"$\sqrt{\dfrac{4-x}{x+2}}=\dfrac{1}{\sqrt3}$",
    r"$\sqrt{\dfrac{x+3}{x+4}}=\dfrac{1}{\sqrt5}$",
    r"$\sqrt{\left|x^{2}+6x+9\right|}=x+3$",
    r"$\sqrt{x^{2}+4x+4}-x-2=0$",
    r"$\sqrt{(x-3)^{2}}=3-x$",
    r"$\sqrt{x^{2}-10x+25}=5-x$",
    r"$\sqrt{x^{2}-6x+9}+3=x$",
    r"$\sqrt{x^{2}+8x+16}-x=4$",
    r"$\sqrt{\left(x^{2}-1\right)^{2}}=1-x^{2}$",
    r"$\sqrt{\left(x^{2}-4\right)^{2}}=x^{2}-4$",
    r"$\sqrt{\left(x^{2}-3x+2\right)^{2}}=3x-x^{2}-2$",
    r"$\sqrt{x^{4}-18x^{2}+81}=9-x^{2}$",
]

# ── 119--121-bet, 21--40 ──────────────────────────────────────
MASALALAR += [
    r"$\dfrac{x^{2}-x-6}{\sqrt{x}}=0$",
    r"$\dfrac{x^{2}-5x+6}{\sqrt{x-2}}=0$",
    r"$\dfrac{x^{2}+4x+3}{\sqrt{1-x}}=0$",
    r"$\dfrac{4x^{2}-5x-6}{\sqrt{-x}}=0$",
    r"$\dfrac{x^{2}+6x-7}{\sqrt{x+3}}=0$",
    r"$\dfrac{5x^{2}-7x-6}{\sqrt{x+1}}=0$",
    r"$\left(16-x^{2}\right)\sqrt{3-x}=0$",
    r"$\left(25-x^{2}\right)\sqrt{27-3x}=0$",
    r"$\left(x^{2}-4\right)\sqrt{x^{2}-9}=0$",
    r"$\left(x^{2}-4x+3\right)\sqrt{x-4}=0$",
    r"$\left(x^{2}+5x+6\right)\sqrt{x^{2}-2x-3}=0$",
    r"$\left(x^{2}-4x+3\right)\sqrt{x^{2}-6x+8}=0$",
    r"$\sqrt{x^{2}+4x-5}\cdot\sqrt{x^{2}+7x}=0$",
    r"$\sqrt{x^{2}-6x+8}\cdot\sqrt{x^{2}-5x+6}=0$",
    r"$\sqrt{x^{2}+9x+20}\cdot\sqrt{x^{2}+8x+12}=0$",
    r"$\sqrt{2x-3}=\sqrt{x-2}$",
    r"$\sqrt{7x-8}=\sqrt{-6x+6}$",
    r"$\sqrt[3]{13x-14}=\sqrt[3]{9-11x}$",
    r"$\sqrt[4]{x^{2}+5x}=\sqrt6$",
    r"$\sqrt[3]{x+1}=\sqrt[3]{x^{2}-5}$",
]

# ── 121--123-bet, 41--60 ──────────────────────────────────────
MASALALAR += [
    r"$\sqrt{3x^{2}-6x-16}=2x-1$",
    r"$\sqrt[3]{x^{3}+19}=x+1$",
    r"$\sqrt{4-x}=2+x$",
    r"$3+\sqrt{3x+1}=x$",
    r"$\sqrt[3]{8x^{3}+19}=2x+1$",
    r"$\sqrt{x+1}=x-5$",
    r"$2\sqrt{x+5}=x+2$",
    r"$4+2\sqrt{x-4}=x$",
    r"$x-2\sqrt{x-6}=6$",
    r"$\sqrt{x^{2}-x-2}=x-3$",
    r"$\dfrac{3}{3+\sqrt{x}}-\dfrac{5}{3\sqrt{x}+x}"
    r"=\dfrac{1}{4}$",
    r"$\dfrac{3}{4+\sqrt{x}}-\dfrac{5}{4\sqrt{x}+x}"
    r"=\dfrac{1}{12}$",
    r"$2\sqrt{x+1}-\dfrac{4}{\sqrt{x+1}}+7=0$",
    r"$10\sqrt{x+3}-\dfrac{6}{\sqrt{x+3}}+17=0$",
    r"$25\sqrt{x-3}-\dfrac{3}{\sqrt{x-3}}-22=0$",
    r"$\sqrt{x}=12-\sqrt[4]{x}$",
    r"$x+4=5\sqrt{x}$",
    r"$2x^{3}-x\sqrt{x}-120=0$",
    r"$\sqrt{\dfrac{2-x}{2+x}}-4\sqrt{\dfrac{2+x}{2-x}}=-3$",
    r"$\sqrt{\dfrac{2-x}{x-1}}-7\sqrt{\dfrac{x-1}{2-x}}=6$",
]

# ── 123--124-bet, 61--65: butun ildizlar yig'indisi ───────────
MASALALAR += [
    r"$x^{3}+\sqrt{x^{3}-4}=10$",
    r"$x^{2}+3x+\sqrt{x^{2}+3x-1}=13$",
    r"$x^{2}-2x+2\sqrt{x^{2}-2x-4}=12$",
    r"$x^{2}+2x+\sqrt{x^{2}+2x+6}=6$",
    r"$x^{3}+5+\sqrt{x^{3}+1}=16$",
]

# ── 124-bet, 66--70: haqiqiy ildizlar soni ────────────────────
MASALALAR += [
    r"$\sqrt{x-2}\cdot\left(x^{2}-9\right)=\sqrt{x-2}$",
    r"$\sqrt{x-3}\cdot\left(x^{2}+3x+3\right)=\sqrt{x-3}$",
    r"$\sqrt{x^{2}+3x}\cdot\left(x^{2}+x-3\right)"
    r"=\sqrt{x^{2}+3x}$",
    r"$\dfrac{\sqrt{x+2}\left(x^{2}+5x+7\right)}{\sqrt{x+2}}=1$",
    r"$\dfrac{\sqrt{x^{2}+3x-4}\cdot\left(x^{2}+5x+5\right)}"
    r"{\sqrt{x^{2}+3x-4}}=1$",
]

# ── 124--126-bet, 71--90 ──────────────────────────────────────
MASALALAR += [
    r"$\sqrt{x-1}+\sqrt{x+2}=3$",
    r"$\sqrt{x+2}=\sqrt{4x+8}-4$",
    r"$\sqrt{x+3}+\sqrt{x+8}=5$",
    r"$\sqrt{x-2}+\sqrt{2x-3}=5$",
    r"$2\sqrt{x+2}+\sqrt{2-4x}=\sqrt{10}$",
    r"$\sqrt{x+1}+\sqrt{x+2}=\sqrt{4x+5}$",
    r"$2\sqrt{1+4x}-4\sqrt{x}-2=0$",
    r"$\sqrt{x-6}-\sqrt{x+9}+3=0$",
    r"$\sqrt{8-x}=2+\sqrt{2x+3}$",
    r"$\sqrt{3x}-\sqrt{2x-5}=-2$",
    r"$\sqrt{x+1}+\sqrt{x+2}=\sqrt{2x+3}$",
    r"$\sqrt{x+3}+\sqrt{2x+1}=\sqrt{3x+4}$",
    r"$\sqrt{2x-1}+\sqrt{x-2}=\sqrt{3x-3}$",
    r"$\sqrt{x^{2}-1}=\sqrt{2x^{2}-5}-\sqrt{x^{2}-4}$",
    r"$\sqrt{2x-1}=\sqrt{x^{2}-4}-\sqrt{x^{2}+2x-3}$",
    r"$\sqrt[3]{x\sqrt[3]{x\sqrt[3]{x\ldots}}}=4$",
    r"$\sqrt[3]{x\sqrt[3]{x\sqrt[3]{x\ldots}}}=2$",
    r"$\sqrt{x:\sqrt{x:\sqrt{x:\ldots}}}=6$",
    r"$\sqrt{x+\sqrt{x+\sqrt{x+\ldots}}}=2$",
    r"$\sqrt{x-\sqrt{x-\sqrt{x-\ldots}}}=3$",
]

# ── 127--128-bet, 91--100: haqiqiy yechimlar soni ─────────────
MASALALAR += [
    r"$x-3=\sqrt{x}$",
    r"$x^{2}+4x=\sqrt{x+5}$",
    r"$x^{3}-1=\sqrt{x}$",
    r"$x^{3}+1=\sqrt{x-1}$",
    r"$2^{x}=1-\sqrt{x}$",
    r"$2x-1=\sqrt{x+2}$",
    r"$-2x+3=\sqrt[4]{x}$",
    r"$-x^{2}+3=\sqrt{x+7}$",
    r"$-x^{2}+4x+3=\sqrt{x+1}$",
    r"$-x^{2}+2x+3=\sqrt[3]{x}$",
]

# ── 128--129-bet, 101--111: iqtidorli o'quvchilar uchun ───────
MASALALAR += [
    r"$\sqrt{x-4\sqrt{x-4}}+\sqrt{x+4\sqrt{x-4}}=4$",
    r"$\sqrt{x-2\sqrt{x-1}}+\sqrt{x+2\sqrt{x-1}}=2$",
    r"$\left(\sqrt{x+3}+3\right)\left(\sqrt{x+6}-4\right)=x-6$",
    r"$\left(\sqrt{x+3}+4\right)\left(\sqrt{x}-3\right)=x-13$",
    r"$\sqrt[3]{35+\sqrt{x}}+\sqrt[3]{35-\sqrt{x}}"
    r"=\sqrt[3]{250}$",
    r"$\sqrt[3]{36-\sqrt{x}}+\sqrt[3]{36+\sqrt{x}}=6$",
    r"$x^{2}+2x\sqrt{x}+2x+\sqrt{x}=42$",
    r"$x^{2}+4x\sqrt{x}+5x+2\sqrt{x}=12$",
    r"$\sqrt{x}+\sqrt{x+7}+\sqrt{x^{2}+7x}=35-2x$",
    r"$\sqrt{x}+\sqrt{x+3}+2\sqrt{x^{2}+3x}=9-2x$",
    r"$\sqrt{x-8}+\sqrt{x+1}=\dfrac{6}{\sqrt[3]{x}}$",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    8, 9, 10, 11, 17, 18, 19,
    21, 22, 23, 24, 25, 26, 31, 32, 33, 34, 35,
    51, 52, 53, 54, 55, 59, 60,
    62, 63, 68, 69, 70,
    101, 102, 103, 104, 105, 109, 110, 111)}


# Kitobning 129--130-betidagi javoblar bo'limi (111/111).
# DIQQAT: 109-kalit shart bilan mos emas -- yuqoridagi
# izohga qarang (SOURCE BUG, KEY_MISMATCH).
KALIT = [
    r"$9$", r"$\varnothing$", r"$13$", r"$\pm13$", r"$\pm1$",
    r"$-1$", r"$5$", r"$\tfrac54$", r"$2{,}5$", r"$-\tfrac{11}{4}$",
    r"$[-3;\infty)$", r"$[-2;\infty)$", r"$(-\infty;3]$",
    r"$(-\infty;5]$", r"$[3;\infty)$", r"$[-4;\infty)$",
    r"$[-1;1]$", r"$(-\infty;-2]\cup[2;\infty)$", r"$[1;2]$",
    r"$[-3;3]$",
    r"$3$", r"$3$", r"$-1;-3$", r"$-\tfrac34$", r"$1$",
    r"$-\tfrac35;2$", r"$-4;3$", r"$9;\pm5$", r"$\pm3$", r"$4$",
    r"$\pm3;-2;-1$", r"$1,2,4$", r"$-7;1$", r"$2;4$", r"$-6;-2$",
    r"$\varnothing$", r"$\varnothing$", r"$\tfrac{23}{24}$",
    r"$4;-9$", r"$-2;3$",
    r"$\varnothing$", r"$-3;2$", r"$0$", r"$8$",
    r"$-\tfrac32;1$", r"$8$", r"$4$", r"$4;8$", r"$6;10$",
    r"$\varnothing$",
    r"$16;25$", r"$900;4$", r"$-\tfrac34$", r"$-\tfrac{291}{100}$",
    r"$4$", r"$81$", r"$1;16$", r"$4$", r"$0$", r"$\tfrac{51}{50}$",
    r"$2$", r"$-3$", r"$2$", r"$-2$", r"$2$",
    r"2 ta", r"1 ta", r"3 ta", r"0 ta", r"0 ta",
    r"$2$", r"$14$", r"$1$", r"$6$", r"$-2;\tfrac12$", r"$-1$",
    r"$0$", r"$7$", r"$-1$", r"$\varnothing$",
    r"$-1$", r"$-\tfrac12$", r"$2$", r"$\pm2$", r"$\varnothing$",
    r"$16$", r"$4$", r"$216$", r"$2$", r"$12$",
    r"1 ta", r"2 ta", r"1 ta", r"$\varnothing$", r"1 ta",
    r"1 ta", r"1 ta", r"2 ta", r"2 ta", r"2 ta",
    r"$[4;8]$", r"$[1;2]$", r"$-2$", r"$1$", r"$361$", r"$784$",
    r"$4$", r"$1$", r"$9$", r"$1$", r"$8$",
]

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 9-MAVZU
%%  "Irratsional tenglamalar"
%%  (118-129-betlar, 111 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob9_asl.py
%%
%%  101--111-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%  109-masala: kitob kaliti shart bilan mos emas (SOURCE BUG).
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_9-mavzu_asl.tex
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
  9.\ IRRATSIONAL TENGLAMALAR}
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
