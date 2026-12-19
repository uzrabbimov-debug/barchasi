# -*- coding: utf-8 -*-
"""UZZEHN Matematika FINAL PILOT workbook (.tex -> .pdf) + taksonomiya + QA.

Manba: IDC "Geometriya", 10-bob "Uchburchaklar o'xshashligi" (121--136-bet).
Savol matni va chizmalar `IDC_geometriya_10-mavzu_asl.tex` ko'chirmasidan
o'qiladi -- ya'ni ko'chirma bilan pilot bitta manbadan chiqadi.

Avvalgi namunadan (69-mavzu/01-qism) uchta farq:

  1. TAKSONOMIYA. Sarlavha -- usul turi, va HAR SARLAVHA BIR MARTA
     chiqadi. Nom `method_types` jadvalidan (subtopic 167) olinadi,
     masalaga biriktirish `idc_geo_bob10_kitob.USUL` dan -- ikkalasi
     ham tekshirilgan manba, model taxmini emas.
  2. CHIZMA. Kitobda chizma bo'lsa u ham ko'chiriladi (TikZ, 1:1).
     Chizmasiz masalada o'quvchiga "chizma uchun joy" eslatmasi.
  3. ISH MAYDONI. Hammasiga bir xil 34 mm emas -- masala turiga
     qarab A..E (32..115 mm).

    python tools/materials/andoza/pilot_workbook.py
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

ASL = ILDIZ / "oquv_materiallari" / "matematika" / "IDC_geometriya_10-mavzu_asl.tex"
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / "pilot"

KITOB = "IDC Geometriya"
BOB, BET_BOSH, BET_OXIR = 10, 121, 136
SUBTOPIC = 167
BOLIM = "Planimetriya"
MAVZU = "Uchburchaklar tengligi va o'xshashligi"
QISM = "O'xshashlik alomatlari; o'xshashlik koeffitsienti va yuzalar nisbati"

# ── Ish maydoni turlari (§7) ───────────────────────────────────
# Savol blokidan KEYIN qo'shiladigan katakli maydon balandligi.
# Matn maydoni balandligi 266 mm, shuning uchun D ~ 1/3, E ~ 1/2 bet.
MAYDON = {
    "A": ("32mm", "juda sodda / nazariy"),
    "B": ("46mm", "1--2 qadamli"),
    "C": ("62mm", "o'rtacha geometriya"),
    "D": ("76mm", "chizma + hisob"),
    "E": ("96mm", "murakkab"),
}

# ── Pilot tarkibi ──────────────────────────────────────────────
# (masala raqami, ish maydoni turi). Tartib -- kitobniki.
# 9 masala: 3 sodda, 3 o'rta, 3 qiyin; 7 chizmali, 2 chizmasiz.
TANLOV = [
    (5, "B"), (6, "B"), (8, "B"), (13, "C"), (19, "C"),
    (33, "C"), (65, "D"), (73, "D"), (84, "E"),
]

# ── Nazariya (§10) ─────────────────────────────────────────────
# Manba: materials/qoidalar/topic-238-qism-2.tex (8-sinf Geometriya +
# IDC 10-bob). Pilotda faqat tanlangan 8 usulga tegishli qismi.
NAZARIYA = r"""
{\color{brand}\bfseries Asosiy qoida.} Ikki uchburchak o'xshash bo'lsa,
mos burchaklari teng va mos tomonlari proporsional:
\[\frac{AB}{MN}=\frac{BC}{NK}=\frac{AC}{MK}=k\]
$k$ --- o'xshashlik koeffitsienti. $\triangle ABC\sim\triangle MNK$
yozuvida harflar tartibi muhim: $A\!\leftrightarrow\!M$,
$B\!\leftrightarrow\!N$, $C\!\leftrightarrow\!K$.

\vspace{2mm}
{\color{brand}\bfseries O'xshashlik alomatlari.}
\begin{qoida}
\item \emph{burchak-burchak} --- ikki burchagi mos ravishda teng;
\item \emph{tomon-burchak-tomon} --- ikki tomoni proporsional va ular
      orasidagi burchak teng;
\item \emph{tomon-tomon-tomon} --- uchala tomoni proporsional.
\end{qoida}

\vspace{2mm}
{\color{brand}\bfseries Muhim xossa.} Perimetrlar nisbati $k$ ga,
yuzalar nisbati $k^{2}$ ga teng:
\[\frac{P_1}{P_2}=k,\qquad \frac{S_1}{S_2}=k^{2}\]

\vspace{2mm}
{\color{brand}\bfseries Tales teoremasi.} $DE\parallel BC$ bo'lsa
\[\frac{AD}{DB}=\frac{AE}{EC},\qquad
  \frac{AD}{AB}=\frac{AE}{AC}=\frac{DE}{BC}\]

\vspace{2mm}
{\color{brand}\bfseries "Kapalak".} $CD\parallel AB$ va kesmalar $O$ da
kesishsa, $\triangle COD\sim\triangle BOA$, demak
$\dfrac{CO}{OB}=\dfrac{DO}{OA}=\dfrac{CD}{AB}$.

\vspace{2mm}
{\color{brand}\bfseries To'g'ri burchakka ichki chizilgan kvadrat}
(tomonlari katetlarda yotadi): $a=\dfrac{b\,c}{b+c}$.

\vspace{2.5mm}
{\color{ogoh}\bfseries $\triangle$ ADASHMANG.}
\begin{qoida}
\item Yuzalar nisbatiga $k$ emas, $k^{2}$ qo'yiladi.
\item $\angle AED=\angle ABC$ bo'lsa $DE$ \emph{parallel emas} ---
      nisbat "kesishgan" tartibda yoziladi:
      $\dfrac{AE}{AB}=\dfrac{AD}{AC}$.
\item Tales teoremasida $\dfrac{AD}{DB}$ va $\dfrac{AD}{AB}$ ---
      boshqa-boshqa nisbatlar; qaysi biri kerakligini shartdan aniqlang.
\end{qoida}

\vspace{2.5mm}
{\color{brand}\bfseries Masala yechish tartibi.}
$1)$ qaysi ikki uchburchak o'xshashligini aniqlang (parallellik,
vertikal burchak yoki umumiy burchak); $2)$ mos uchlarni to'g'ri
juftlang; $3)$ nisbatni yozing va noma'lumni toping; $4)$ perimetr
so'ralsa $k$, yuza so'ralsa $k^{2}$ ni ishlating.
"""


# ── ko'chirmani o'qish ─────────────────────────────────────────
def asldan_oqi() -> dict[int, tuple[str, str | None]]:
    """`IDC_geometriya_10-mavzu_asl.tex` dan {raqam: (matn, chizma)}."""
    tana = ASL.read_text(encoding="utf-8").split("\\begin{document}", 1)[1]
    bolak = re.split(r"\\masala\{(\d+)\}", tana)
    natija = {}
    for i in range(1, len(bolak), 2):
        n, tan = int(bolak[i]), bolak[i + 1]
        tan = re.split(r"\\(?:section|end\{document\})", tan)[0]
        j = tan.find("\\chizma{")
        if j < 0:
            natija[n] = (tan.strip(), None)
            continue
        k, chuqur, p = j + len("\\chizma{"), 1, j + len("\\chizma{")
        while chuqur and p < len(tan):
            chuqur += {"{": 1, "}": -1}.get(tan[p], 0)
            p += 1
        natija[n] = (tan[:j].strip(), tan[k:p - 1])
    return natija


def makroslar() -> str:
    """Asl fayldan TikZ shakl makroslarini oladi (tikzset..suv belgisigacha)."""
    tana = ASL.read_text(encoding="utf-8")
    bosh = tana.index("\\tikzset{")
    oxir = tana.index("% \u2500\u2500\u2500 Suv belgisi")
    return tana[bosh:oxir].rstrip()


def usullar() -> dict[int, tuple[int, str, str]]:
    """{order: (method_type_id, nom, qiyinlik)} -- subtopic 167 uchun."""
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    return {r["order"]: (r["id"], r["name"], r["difficulty"]) for r in db.execute(
        'SELECT id, "order", name, difficulty FROM method_types '
        "WHERE subtopic_id=?", (SUBTOPIC,))}


# ── hujjat ─────────────────────────────────────────────────────
BOSH = r"""%% AVTOMATIK YASALGAN -- qo'lda tahrirlamang.
%% python tools/materials/andoza/pilot_workbook.py
\documentclass[11pt]{article}
\usepackage[a4paper,left=5mm,right=5mm,top=17mm,bottom=15mm,
            headsep=4mm,footskip=9mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
\usepackage{fancyhdr}
\usepackage{eso-pic}
\usepackage{changepage}
\usepackage[framemethod=default]{mdframed}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}
\definecolor{ogoh}{HTML}{C2410C}
\definecolor{katakch}{HTML}{AFC3E8}

\usetikzlibrary{calc,arrows.meta,angles,quotes,decorations.markings}

\providecommand{\tg}{\operatorname{tg}}
\providecommand{\ctg}{\operatorname{ctg}}

\setlength{\parindent}{0pt}
\linespread{1.08}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\newlength{\ustun}\setlength{\ustun}{97mm}
\newlength{\tolaken}\setlength{\tolaken}{200mm}

%% ── UZZEHN kolontitullari (§11) ──────────────────────────────
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyhead[L]{\makebox[\tolaken]{%
  \begin{minipage}{\tolaken}
    {\color{brand}\naz\bfseries\footnotesize UZZEHN\;\textperiodcentered\;MATEMATIKA}%
    \hfill{\color{kul}\naz\footnotesize BOLIMNOMI}\\[0.6mm]
    {\color{nazbr}\hrule height 0.6pt}
  \end{minipage}}}
\fancyfoot[L]{\makebox[\tolaken]{%
  {\color{kul}\naz\footnotesize uzzehn.uz\;\textperiodcentered\;@uzzehn\_bot}%
  \hfill{\color{kul}\naz\footnotesize\thepage}}}

%% ── Suv belgisi (§11--12): 30° qiya, juda shaffof ────────────
\definecolor{suvoch}{gray}{0.915}
\definecolor{suvkul}{gray}{0.66}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){%
    \rotatebox{30}{\color{suvoch}%
      \fontsize{58}{58}\selectfont UZZEHN}}}}

%% Nazariya faqat 1-betda; uning yonidagi o'ng ustun ham ish maydoni.
\newcommand{\katakOngChiz}{\begin{tikzpicture}[overlay]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (108mm,20mm) grid (205mm,233mm);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (108mm,20mm) grid (205mm,233mm);
  \end{tikzpicture}}
\AddToShipoutPictureBG{\AtPageLowerLeft{%
  \ifnum\value{page}=1 \katakOngChiz\fi}}

%% ── Katakli ish maydoni ──────────────────────────────────────
\newcommand{\katakband}[2]{%
  \begin{tikzpicture}[baseline=0pt]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (0,0) grid (#1,-#2);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (0,0) grid (#1,-#2);
  \end{tikzpicture}}

\newsavebox{\chapquti}
\newlength{\chapbal}

\newcommand{\oqfon}[1]{{\setlength{\fboxsep}{1.4mm}%
  \colorbox{white}{\parbox{\dimexpr\linewidth-2.8mm}{#1}}}}

%% Savol oq fonda, katak butun enda savol tagida va o'ngida.
\newcommand{\misolQator}[2]{%
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti+#2}%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\chapbal}}%
    \usebox{\chapquti}\end{minipage}%
  \par\vspace{3mm}}

\newcommand{\oqyolak}[1]{\par\nointerlineskip\noindent
  \makebox[\linewidth][l]{\textcolor{white}{\rule{\tolaken}{#1}}}\par
  \nointerlineskip}
\newcommand{\tolablok}[2]{%
  \oqyolak{2.5mm}%
  \noindent\makebox[\linewidth][l]{%
    \setlength{\fboxsep}{1.6mm}%
    \colorbox{#1}{\parbox{\dimexpr\tolaken-3.2mm}{#2}}}\par\nointerlineskip
  \oqyolak{2.5mm}}

\newcommand{\mavzu}[1]{%
  \tolablok{white}{%
    \centering{\color{brand}\bfseries\LARGE #1\par}\vspace{1.5mm}
    {\color{brand}\hrule height 1pt}\vspace{4mm}}}

\newcommand{\qism}[1]{%
  \tolablok{white}{%
    {\color{brand}\bfseries\large #1\par}\vspace{1.5mm}
    {\color{nazbr}\hrule height .8pt}\vspace{3mm}}}

%% Usul turi sarlavhasi -- HAR BIRI BIR MARTA (§4, §19).
\newcommand{\usul}[3]{%
  \par\vspace{2mm}%
  \tolablok{usulbg}{\naz\small\color{brand}\textbf{#1)~#2}%
    \hfill{\color{kul}\footnotesize #3}}%
  \vspace{1.5mm}}

\newcommand{\misol}[1]{{\color{brand}\bfseries #1.}\quad}

%% Kitobda chizma yo'q -- o'quvchi o'zi chizadi (§5).
\newcommand{\chizmaJoy}{\par\vspace{1.2mm}%
  {\color{kul}\naz\footnotesize\itshape Chizma va yechim uchun joy}\par}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}}%
  \vspace{0.6mm}}

%% Misol sahifa o'rtasida bo'linmasin (§9).
\newenvironment{misolblok}
  {\par\vspace{1mm}\noindent\begin{minipage}{\linewidth}}
  {\end{minipage}\par\vspace{2mm}}

%% Nazariya chap ustunda; yonida katakli maydon.
\newmdenv[
  backgroundcolor=nazbg, linecolor=nazbr, linewidth=0.8pt,
  innertopmargin=2.4mm, innerbottommargin=2.4mm,
  innerleftmargin=2.6mm, innerrightmargin=2.6mm,
  skipabove=0mm, skipbelow=4mm,
  splittopskip=3mm, splitbottomskip=2mm,
]{nazquti}

\newcommand{\nazariya}[2]{%
  \begin{adjustwidth}{0pt}{\dimexpr\tolaken-\ustun}
  \begin{nazquti}\naz\small\sloppy\emergencystretch=2em
    {\color{brand}\bfseries #1}\par\vspace{2mm}
    #2
  \end{nazquti}
  \end{adjustwidth}}

\newenvironment{qoida}
  {\begin{itemize}[leftmargin=3.8mm,itemsep=1.2mm,topsep=0.6mm,
                   label=\textcolor{brand}{\textbullet}]}
  {\end{itemize}}

%% ── Kitob chizmalari uchun TikZ makroslari (ko'chirmadan) ────
"""


def yig() -> Path:
    CHIQISH.mkdir(parents=True, exist_ok=True)
    masalalar = asldan_oqi()
    import idc_geo_bob10_kitob as K
    us = usullar()

    tan = []
    for n, tur in TANLOV:
        if n not in masalalar:
            raise SystemExit("XATO: %d-masala ko'chirmada yo'q" % n)
        if n not in K.USUL:
            raise SystemExit("XATO: %d-masala usulsiz" % n)
        tan.append((n, tur, K.USUL[n], K.BALL[n]))

    # Guruhlash: usul bo'yicha, birinchi masala tartibida (§4).
    tartib, guruh = [], {}
    for n, tur, u, ball in tan:
        if u not in guruh:
            guruh[u] = []
            tartib.append(u)
        guruh[u].append((n, tur, ball))

    t = [BOSH.replace("BOLIMNOMI", BOLIM), makroslar(), "",
         "\\begin{document}",
         "\\mavzu{%s}" % MAVZU,
         "\\qism{%s}" % QISM,
         "\\nazariya{Uchburchaklar o'xshashligi}{%s}" % NAZARIYA,
         "\\par\\vspace{2mm}"]

    qator, k = [], 0
    for i, u in enumerate(tartib, 1):
        mt_id, nom, qiy = us[u]
        bosh = True
        for n, tur, ball in guruh[u]:
            k += 1
            matn, chizma = masalalar[n]
            ich = ["\\misol{%d}%s" % (k, matn)]
            ich.append("\\chizma{%s}" % chizma if chizma else "\\chizmaJoy")
            blok = ["\\begin{misolblok}"]
            if bosh:
                blok.append("\\usul{%d}{%s}{%s}" % (i, nom, qiy))
                bosh = False
            blok.append("\\misolQator{%s}{%s}" % ("\n".join(ich), MAYDON[tur][0]))
            blok.append("\\end{misolblok}")
            t.append("\n".join(blok))
            qator.append({
                "N": k, "Bo'lim": BOLIM, "Mavzu": MAVZU, "Qismiy mavzu": QISM,
                "Usul turi": nom, "method_type_id": mt_id,
                "Savol raqami": n, "Source book": KITOB,
                "Source file": ASL.name, "Source page": "%d-%d" % (BET_BOSH, BET_OXIR),
                "Chizma bor": "ha" if chizma else "yo'q",
                "Chizma manbasi": "ORIGINAL_TIKZ" if chizma else "MANBADA_YO'Q",
                "Difficulty": "%d/5" % ball,
                "Working area type": tur,
                "Working area": MAYDON[tur][0],
                "QA status": "AUTO_QA_PASS",
            })

    t.append("\\end{document}")
    tex = CHIQISH / "UZZEHN_Matematika_FINAL_PILOT_Workbook.tex"
    tex.write_text("\n".join(t) + "\n", encoding="utf-8")

    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode",
                            "-halt-on-error", tex.name],
                           cwd=CHIQISH, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if r.returncode:
        xato = [x for x in r.stdout.splitlines() if x.startswith("!")][:8]
        raise SystemExit("xelatex xato:\n" + "\n".join(xato or r.stdout[-2500:]))

    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = "Pilot_Taxonomy"
    ustun = list(qator[0])
    ws.append(ustun)
    for h in ws[1]:
        h.font = Font(bold=True)
    for q in qator:
        ws.append([q[u] for u in ustun])
    for i, u in enumerate(ustun, 1):
        en = max(len(str(u)), *(len(str(q[u])) for q in qator))
        ws.column_dimensions[ws.cell(1, i).column_letter].width = min(en + 2, 52)
    ws.freeze_panes = "A2"
    wb.save(CHIQISH / "Pilot_Taxonomy.xlsx")

    csvy = CHIQISH / "Pilot_Taxonomy.csv"
    with csvy.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustun)
        w.writeheader()
        w.writerows(qator)
    return tex.with_suffix(".pdf")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    pdf = yig()
    print("tayyor:", pdf.relative_to(ILDIZ))


if __name__ == "__main__":
    main()
