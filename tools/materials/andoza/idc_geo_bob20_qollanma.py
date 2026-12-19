# -*- coding: utf-8 -*-
"""IDC "Geometriya" 20-bobi uchun O'QUVCHI QO'LLANMASI (.tex -> .pdf).

Tuzilishi (talab, 2026-09-04):
  1. Usmonovdan olingan nazariya bloki (materials/qoidalar/topic-243-qism-2.tex);
  2. misol turi sarlavhasi;
  3. o'sha turga tegishli BARCHA IDC masalalari, kitob tartibida;
  4. har masaladan keyin to'liq A4 varaq katakli ish maydoni;
  5. oxirida kitobning javob kaliti.

Savol matni va chizmalar `idc_geo_bob20_asl.py` dan olinadi -- ya'ni
ko'chirma bilan qo'llanma bitta manbadan chiqadi va ajralib ketmaydi.

    python tools/materials/andoza/idc_geo_bob20_qollanma.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR, KITOB, lotin          # noqa: E402
from idc_geo_bob20_asl import masalalar, KALIT       # noqa: E402

BOB = 20
QISM_ID = 178
QISM_NOM = "Vatar, urinma va kesuvchining xossalari"
MAVZU_NOM = "Aylanada burchaklar; vatar, urinma, kesuvchi"
BOLIM_NOM = "Planimetriya"
NAZARIYA = ILDIZ / "materials" / "qoidalar" / "topic-243-qism-2.tex"
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / "20-bob-qollanma"

# ── misol turlari ──────────────────────────────────────────────
# (nom, masalalar). Tartib kitobniki: masala raqamlari o'sib boradi,
# shuning uchun o'quvchi kitobdan chalkashmasdan foydalanadi.
USULLAR = [
    ("Kesishuvchi vatarlar: $AE\\cdot EB=CE\\cdot ED$", list(range(1, 7))),
    ("Markazdan vatarga perpendikulyar; vatar va diametr",
     list(range(7, 11))),
    ("Tashqi nuqtadan o'tkazilgan ikki urinma teng", [11, 12]),
    ("Urinma va kesuvchi: $PA^{2}=PB\\cdot PC$", list(range(13, 19))),
    ("Tashqi nuqtadan ikkita kesuvchi: $PA\\cdot PB=PC\\cdot PD$",
     list(range(19, 23))),
    ("Ikki aylananing umumiy vatari va umumiy urinmasi",
     list(range(23, 27))),
    ("Urinma, kesuvchi va vatar birgalikda", list(range(27, 32))),
    ("Ichki urinuvchi aylanalar; umumiy urinma nuqtasi",
     list(range(32, 36))),
    ("Chiziqqa urinuvchi ikki aylana: $AB=2\\sqrt{r_1r_2}$",
     list(range(36, 42))),
    ("Urinish nuqtasining chiziqqacha masofasi: "
     "$CD=\\dfrac{2r_1r_2}{r_1+r_2}$", list(range(42, 45))),
    ("Urinish nuqtasida to'g'ri burchak: $AB=\\sqrt{AC^{2}+BC^{2}}$",
     list(range(45, 48))),
    ("Uchta o'zaro urinuvchi aylana: "
     "$\\dfrac{1}{\\sqrt{r_3}}=\\dfrac{1}{\\sqrt{r_1}}+\\dfrac{1}{\\sqrt{r_2}}$",
     list(range(48, 53))),
    ("Burchakka ichki chizilgan ikki aylana", [53, 54]),
    ("Markazlar orasidagi masofa va umumiy tashqi urinma",
     list(range(55, 60))),
    ("Diametrga va aylanaga urinuvchi aylana", list(range(60, 63))),
    ("Arbelos: $CD=\\sqrt{AD\\cdot DB}$", list(range(63, 66))),
    ("Arbelos yuzi: $S=\\dfrac{\\pi\\,CD^{2}}{4}$", list(range(66, 69))),
    ("Matnli masalalar: vatar, urinma va kesuvchi",
     list(range(69, 81))),
    ("Iqtidorli o'quvchilar uchun", list(range(81, 87))),
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash:
%%    python tools/materials/andoza/idc_geo_bob20_qollanma.py
%% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=15mm,bottom=15mm,
            footskip=9mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage[framemethod=default]{mdframed}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}
\definecolor{katakch}{HTML}{AFC3E8}

\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize
  IDC «Geometriya» · 20-bob · @@QISM@@}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\tikzset{
  nuq/.style={circle,fill,inner sep=1.05pt},
  chiz/.style={thick},
  belgi/.style={font=\footnotesize,fill=white,inner sep=0.7pt},
  boya/.style={fill=nazbr,fill opacity=0.55},
}
\newcommand{\tburT}[3]{%
  \fill[usulbg,draw=kul,line width=0.25pt]
    ($#1!0.20cm!#2$)
    -- ($($#1!0.20cm!#2$)+($#1!0.20cm!#3$)-#1$)
    -- ($#1!0.20cm!#3$) -- cycle;}
\newcommand{\lb}[3]{\node[belgi] at ($#1+#2$) {#3};}
\newcommand{\lbm}[4]{\node[belgi] at ($#1!0.5!#2+#3$) {#4};}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}
\newcommand{\chizma}[1]{\par\vspace{1.5mm}\centerline{#1}\vspace{1mm}}

%% ── Nazariya bloki (materials/qoidalar/*.tex formatida) ────────
\newcommand{\qoidalar}[3]{%
  \begin{mdframed}[backgroundcolor=nazbg,linecolor=nazbr,linewidth=0.6pt,
                   innerleftmargin=4mm,innerrightmargin=4mm,
                   innertopmargin=3mm,innerbottommargin=3mm,
                   roundcorner=2pt]
  {\naz\bfseries\color{brand}#2}\par\vspace{1.5mm}
  #3
  \end{mdframed}}
\newenvironment{qoida}
  {\begin{itemize}[leftmargin=4.5mm,itemsep=1.4mm,topsep=0.5mm,parsep=0pt,
                   label=\textcolor{brand}{\scriptsize$\blacksquare$}]}
  {\end{itemize}}

%% ── Misol turi lentasi ────────────────────────────────────────
\newcommand{\usul}[2]{%
  \noindent\colorbox{usulbg}{%
    \parbox{\dimexpr\textwidth-3.2mm}{\vspace{0.8mm}
      {\naz\small\color{brand}\textbf{#1)~#2}}\vspace{0.8mm}}}%
  \par\vspace{2.5mm}}

%% ── Katakli ish maydoni ───────────────────────────────────────
\newcommand{\katakband}[2]{%
  \begin{tikzpicture}[baseline=0pt]
    \draw[katakch, line width=0.2pt, opacity=0.55, step=5mm]
      (0,0) grid (#1,-#2);
    \draw[katakch, line width=0.45pt, opacity=0.8, step=25mm]
      (0,0) grid (#1,-#2);
  \end{tikzpicture}}

%% Savol betning tepasida, qolgan butun bet -- katakli ish maydoni.
\newsavebox{\savolquti}
\newlength{\qoldiq}
\newcommand{\savolbet}[1]{%
  \sbox{\savolquti}{\begin{minipage}{\textwidth}#1\end{minipage}}%
  \noindent\usebox{\savolquti}\par\vspace{2.5mm}%
  \setlength{\qoldiq}{\dimexpr\textheight-\ht\savolquti-\dp\savolquti-7mm}%
  \ifdim\qoldiq>12mm
    \noindent\katakband{\textwidth}{\qoldiq}%
  \fi
  \newpage}

\newcommand{\masalaNo}[1]{%
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}

\begin{document}
"""


def main() -> int:
    b = BOBLAR[BOB]
    m = {no: (matn, chizma) for no, matn, chizma in masalalar()}
    tekshir = sorted(x for u in USULLAR for x in u[1])
    if tekshir != sorted(m):
        raise SystemExit("XATO: usullarga taqsimlanmagan masala bor: %s"
                         % sorted(set(m) - set(tekshir)))

    CHIQISH.mkdir(parents=True, exist_ok=True)
    asos = b.fayl_asosi()
    tex = CHIQISH / (asos + ".tex")

    t = [BOSH.replace("@@QISM@@", QISM_NOM)]

    # 1) Sarlavha va nazariya
    t.append(r"""
{\centering
{\color{kul}\naz\small %s\ \ ·\ \ %s\par}\vspace{1.5mm}
{\color{brand}\naz\LARGE\textbf{20-bob.\ %s}\par}\vspace{1.5mm}
{\color{kul}\naz\small IDC «Geometriya», %d--%d-betlar\ \ ·\ \ %d masala\par}
\vspace{1mm}{\color{brand}\hrule height 1pt}\par\vspace{4mm}}

{\color{brand}\naz\large\textbf{Nazariya}}\par\vspace{2mm}
{\color{kul}\naz\footnotesize Manba: I.\,Usmonov, «Matematikadan
qo'llanma», II qism, V bob «Aylana va doira», 97--100-betlar.\par}
\vspace{2mm}
\input{%s}
\newpage
""" % (BOLIM_NOM, MAVZU_NOM, QISM_NOM, b.bet_bosh, b.bet_oxir, b.savol,
       NAZARIYA.as_posix()))

    # 2) Misol turlari va masalalar
    for i, (nom, raqamlar) in enumerate(USULLAR, 1):
        for j, no in enumerate(raqamlar):
            matn, chizma = m[no]
            ichi = []
            if j == 0:
                ichi.append("\\usul{%d}{%s}\n" % (i, nom))
            ichi.append("\\masalaNo{%d} %s\n" % (no, matn))
            if chizma:
                ichi.append("\\chizma{%s}\n" % chizma)
            t.append("\\savolbet{%%\n%s}\n" % "".join(ichi))

    # 3) Javob kaliti
    t.append(r"""
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par
{\color{kul}\naz\footnotesize IDC «Geometriya», %d-bet\par}\vspace{2mm}}

{\footnotesize
\begin{multicols}{4}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
""" % (b.bet_oxir, "\n".join("\\item %s" % j for j in KALIT)))

    tex.write_text("".join(t), encoding="utf-8")
    print("Yozildi: %s" % tex.relative_to(ILDIZ))

    for _ in range(2):                     # ikkinchi yurish -- bet raqamlari
        r = subprocess.run(["xelatex", "-interaction=nonstopmode",
                            tex.name], cwd=CHIQISH,
                           capture_output=True, text=True, errors="replace")
    log = (CHIQISH / (asos + ".log")).read_text(encoding="utf-8",
                                                errors="replace")
    xato = [x for x in log.splitlines() if x.startswith("! ")]
    over = [x for x in log.splitlines() if "Overfull" in x]
    print("  LaTeX xato: %d, overfull: %d" % (len(xato), len(over)))
    for x in xato[:5]:
        print("   ", x)
    pdf = CHIQISH / (asos + ".pdf")
    print("  PDF: %s" % (pdf.relative_to(ILDIZ) if pdf.exists() else "YO'Q"))
    return 1 if xato else 0


if __name__ == "__main__":
    raise SystemExit(main())
