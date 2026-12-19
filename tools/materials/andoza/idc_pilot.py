# -*- coding: utf-8 -*-
"""IDC kitoblarini TASDIQLANGAN PILOT STANDARTIDA qo'llanmaga aylantiradi.

Standart namunasi: `oquv_materiallari/matematika/pilot/` (2026-09-09 da
tasdiqlangan). Uning uchta belgisi:

  1. TAKSONOMIYA. Usul turi sarlavhasi HAR BIRI BIR MARTA chiqadi va
     unga tegishli masalalar shu sarlavha ostida turadi. Nom va
     biriktirish tekshirilgan manbadan: geometriyada
     `idc_geo_bob<N>_kitob.USUL` yoki `idc_geo_bob<N>_qollanma.USULLAR`,
     algebrada `idc_alg_bob<N>_qollanma.QISMLAR`. Model taxmin qilmaydi.
  2. CHIZMA. Kitobda chizma bo'lsa ko'chirmadagi TikZ aynan olinadi;
     bo'lmasa o'quvchiga "Chizma va yechim uchun joy" eslatmasi.
  3. ISH MAYDONI masala turiga qarab A..E (32..96 mm), hammasiga bir
     xil emas.

Javob kaliti qo'llanmaga CHIQMAYDI (u `*_asl.tex` da qoladi).

    python tools/materials/andoza/idc_pilot.py geo 10
    python tools/materials/andoza/idc_pilot.py geo --hammasi
    python tools/materials/andoza/idc_pilot.py alg --hammasi
"""
from __future__ import annotations

import argparse
import importlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

MATN = ILDIZ / "oquv_materiallari" / "matematika"
CHIQISH = MATN / "idc-pilot"

# ── Ish maydoni (pilotda tasdiqlangan o'lchamlar) ──────────────
MAYDON = {"A": "32mm", "B": "46mm", "C": "62mm", "D": "76mm", "E": "96mm"}
BALLDAN = {1: "B", 2: "C", 3: "C", 4: "D", 5: "E"}
KEYINGI = {"A": "B", "B": "C", "C": "D", "D": "E", "E": "E"}


def maydon_turi(ball: int, chizma_bor: bool) -> str:
    """Qiyinlik + chizma holatidan ish maydoni turi.

    Chizmasiz masalada o'quvchi chizmani O'ZI chizadi, shuning uchun
    bir daraja kengroq joy beriladi (pilotdagi 8- va 9-masalalar).
    """
    tur = BALLDAN.get(ball, "C")
    return tur if chizma_bor else KEYINGI[tur]


def ballar(bob_modul: str, masala_raqamlari: list[int]) -> dict[int, int]:
    """{masala: 1..5}. `_kitob.py` dagi BALL bo'lsa o'sha, aks holda beshdan bir.

    IDC har bobni oson->qiyin tartibda beradi, `_kitob.py` dagi BALL
    jadvallari ham aynan shu qoida bilan yozilgan. Shuning uchun BALL
    yo'q boblarda kitob tartibi beshga bo'linadi.
    """
    try:
        b = getattr(importlib.import_module(bob_modul), "BALL", None)
        if b:
            return b
    except ModuleNotFoundError:
        pass
    n = len(masala_raqamlari)
    return {r: min(5, i * 5 // max(1, n) + 1)
            for i, r in enumerate(sorted(masala_raqamlari))}


# ── Pilot qatlami (ko'chirma preambulasi ustiga qo'shiladi) ────
QATLAM = r"""
%% ── UZZEHN PILOT QATLAMI (idc_pilot.py) ─────────────────────
%% Ko'chirma preambulasida bu nomlar bo'lishi mumkin (IDC-1 andozasi
%% aynan shu makroslar bilan yozilgan). Pilot qatlami ularni O'ZINIKI
%% bilan almashtiradi, shuning uchun avval bo'shatib olinadi.
\makeatletter
\def\pilotBosh#1{\expandafter\let\csname #1\endcsname\relax
  \expandafter\let\csname end#1\endcsname\relax}
\pilotBosh{katakband}\pilotBosh{katakFon}\pilotBosh{oqfon}
\pilotBosh{misolQator}\pilotBosh{oqyolak}\pilotBosh{tolablok}
\pilotBosh{mavzublok}\pilotBosh{qismblok}\pilotBosh{usulblok}
\pilotBosh{masala}\pilotBosh{chizma}\pilotBosh{chizmaJoy}\pilotBosh{guruh}
\pilotBosh{nazariyablok}\pilotBosh{misolblok}\pilotBosh{nazquti}
\pilotBosh{namuna}\pilotBosh{namunaquti}
\pilotBosh{chapquti}\pilotBosh{chapbal}\pilotBosh{ustun}\pilotBosh{tolaken}
\pilotBosh{katakOngChiz}\pilotBosh{katakOraliq}
\def\pilotBoshQoida{\pilotBosh{qoida}}
\makeatother
\usepackage[a4paper,left=5mm,right=5mm,top=17mm,bottom=15mm,
            headsep=4mm,footskip=9mm]{geometry}
\setlength{\headheight}{22.2pt}\addtolength{\topmargin}{-10.2pt}
\usepackage{eso-pic}
\usepackage{changepage}
\usepackage[framemethod=default]{mdframed}
\definecolor{katakch}{HTML}{AFC3E8}

\providecommand{\tg}{\operatorname{tg}}
\providecommand{\ctg}{\operatorname{ctg}}
\providecommand{\arctg}{\operatorname{arctg}}
\providecommand{\arcctg}{\operatorname{arcctg}}

\setlength{\parindent}{0pt}
\linespread{1.08}
\raggedbottom

\newlength{\ustun}\setlength{\ustun}{97mm}
\newlength{\tolaken}\setlength{\tolaken}{200mm}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyhead[L]{\makebox[\tolaken]{%
  \begin{minipage}{\tolaken}
    {\color{brand}\naz\bfseries\footnotesize UZZEHN\;\textperiodcentered\;MATEMATIKA}%
    \hfill{\color{kul}\naz\footnotesize @@BOLIM@@}\\[0.6mm]
    {\color{nazbr}\hrule height 0.6pt}
  \end{minipage}}}
\fancyfoot[L]{\makebox[\tolaken]{%
  {\color{kul}\naz\footnotesize uzzehn.uz\;\textperiodcentered\;@uzzehn\_bot}%
  \hfill{\color{kul}\naz\footnotesize\thepage}}}

\definecolor{suvoch}{gray}{0.915}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){%
    \rotatebox{30}{\color{suvoch}%
      \fontsize{58}{58}\selectfont UZZEHN}}}}

\newcommand{\katakband}[2]{%
  \begin{tikzpicture}[baseline=0pt]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (0,0) grid (#1,-#2);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (0,0) grid (#1,-#2);
  \end{tikzpicture}}

@@KATAK@@

\newsavebox{\chapquti}
\newlength{\chapbal}

\newcommand{\oqfon}[1]{{\setlength{\fboxsep}{1.4mm}%
  \colorbox{white}{\parbox{\dimexpr\linewidth-2.8mm}{#1}}}}

\newcommand{\oqyolak}[1]{\par\nointerlineskip\noindent
  \makebox[\linewidth][l]{\textcolor{white}{\rule{\tolaken}{#1}}}\par
  \nointerlineskip}
\newcommand{\tolablok}[2]{%
  \oqyolak{2.5mm}%
  \noindent\makebox[\linewidth][l]{%
    \setlength{\fboxsep}{1.6mm}%
    \colorbox{#1}{\parbox{\dimexpr\tolaken-3.2mm}{#2}}}\par\nointerlineskip
  \oqyolak{2.5mm}}

\newcommand{\mavzublok}[1]{%
  \tolablok{white}{%
    \centering{\color{brand}\bfseries\LARGE #1\par}\vspace{1.5mm}
    {\color{brand}\hrule height 1pt}\vspace{4mm}}}
\newcommand{\qismblok}[1]{%
  \tolablok{white}{%
    {\color{brand}\bfseries\large #1\par}\vspace{1.5mm}
    {\color{nazbr}\hrule height .8pt}\vspace{3mm}}}
\newcommand{\usulblok}[3]{%
  \par\vspace{2mm}%
  \tolablok{usulbg}{\naz\small\color{brand}\textbf{#1)~#2}%
    \hfill{\color{kul}\footnotesize #3}}%
  \vspace{1.5mm}}

\newcommand{\masala}[1]{{\color{brand}\bfseries #1.}\quad}
% Kitobdagi guruh sarlavhasi ("71--75. $x$ ni $y$ orqali ifodalang.").
% Manbada bor -- saqlanadi; ko'chirma uni `\guruh{...}` bilan beradi.
\newcommand{\guruh}[1]{\par\vspace{1.6mm}\noindent
  {\color{brand}\naz\small\bfseries #1}\par\vspace{0.6mm}}
\newcommand{\chizmaJoy}{\par\vspace{1.2mm}%
  {\color{kul}\naz\footnotesize\itshape Chizma va yechim uchun joy}\par}
\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}}%
  \vspace{0.6mm}}

\newenvironment{misolblok}
  {\par\vspace{1mm}\noindent\begin{minipage}{\linewidth}}
  {\end{minipage}\par\vspace{2mm}}

\newmdenv[
  backgroundcolor=nazbg, linecolor=nazbr, linewidth=0.8pt,
  innertopmargin=2.4mm, innerbottommargin=2.4mm,
  innerleftmargin=2.6mm, innerrightmargin=2.6mm,
  skipabove=0mm, skipbelow=4mm,
  splittopskip=3mm, splitbottomskip=2mm,
]{nazquti}
\newcommand{\nazariyablok}[2]{%
  \begin{adjustwidth}{0pt}{\dimexpr\tolaken-\ustun}
  \begin{nazquti}\naz\small\sloppy\emergencystretch=2em
    {\color{brand}\bfseries #1}\par\vspace{2mm}#2
  \end{nazquti}\end{adjustwidth}}

%% Nazariya ichidagi ISHLANGAN MISOL. Mashqdan aniq ajralib tursin:
%% NAMUNA yorlig'i, so'ng shart/yechish, oxirida alohida "Javob:".
%% "Javob:" bu yerda RUXSAT etilgan -- u tushuntirishning bir qismi;
%% mashq matnida esa mutlaqo bo'lmaydi (LEAKAGE/YECHIMSIZ darvozasi).
\newmdenv[
  backgroundcolor=white, linecolor=nazbr, linewidth=0pt,
  leftline=true, topline=false, bottomline=false, rightline=false,
  innerleftmargin=2.6mm, innerrightmargin=0mm,
  innertopmargin=1.2mm, innerbottommargin=1.2mm,
  skipabove=1.6mm, skipbelow=1.6mm,
]{namunaquti}
\newcommand{\namuna}[3]{%
  \begin{namunaquti}%
  {\color{brand}\naz\footnotesize\bfseries NAMUNA#1}\par\vspace{0.6mm}%
  #2%
  \ifx\relax#3\relax\else
    \par\vspace{0.8mm}{\color{brand}\bfseries Javob:}~#3%
  \fi
  \end{namunaquti}}

%% Ko'chirmadagi nazariya fayllari `\qoidalar{n}{sarlavha}{tana}` shaklida.
\providecommand{\qoidalar}[3]{\nazariyablok{#2}{#3}}
\providecommand{\shakl}[1]{\par\vspace{1.5mm}\begin{center}%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}%
  \end{center}\vspace{0.5mm}}
\pilotBoshQoida
\newenvironment{qoida}
  {\begin{itemize}[leftmargin=3.8mm,itemsep=1.2mm,topsep=0.6mm,
                   label=\textcolor{brand}{\textbullet}]}
  {\end{itemize}}
"""



# ── Katak rejimi ──────────────────────────────────────────────
# `tasdiq` -- 2026-09-09 da foydalanuvchi tasdiqlagan pilot: katak
# FAQAT misolning ish maydonida chiziladi, bo'sh joyda ko'rinmaydi.
# `fon`    -- taklif: katak butun betning foni. Bet oxiridagi oq
# maydon yo'qoladi, lekin bu tasdiqlangan ko'rinishdan OG'ISH,
# shuning uchun alohida ruxsatsiz ishlatilmaydi.
KATAK_TASDIQ = r"""
%% Katak har misol yoniga, aynan kerakli balandlikda chiziladi;
%% bo'sh qolgan joyda ko'rinmaydi (tasdiqlangan pilot).
\usepackage{refcount}
\newcommand{\nazbet}{\getpagerefnumber{nazOxir}}
\newcommand{\misolQator}[2]{%
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti+#2}%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\chapbal}}%
    \usebox{\chapquti}\end{minipage}%
  \par\vspace{3mm}}

%% Nazariya yonidagi o'ng ustun ham ish maydoni.
\newcommand{\katakOngChiz}{\begin{tikzpicture}[overlay]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (108mm,20mm) grid (205mm,233mm);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (108mm,20mm) grid (205mm,233mm);
  \end{tikzpicture}}
\AddToShipoutPictureBG{\AtPageLowerLeft{%
  \ifnum\value{page}<\nazbet \katakOngChiz\fi}}
"""

KATAK_FON = r"""
%% TAKLIF (hali tasdiqlanmagan): katak butun betning foni.
\newcommand{\katakFon}{\begin{tikzpicture}[overlay]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (5mm,16mm) grid (205mm,265mm);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (5mm,16mm) grid (205mm,265mm);
  \end{tikzpicture}}
\AddToShipoutPictureBG{\AtPageLowerLeft{\katakFon}}
\newcommand{\misolQator}[2]{%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}%
  \par\vspace{\dimexpr#2+3mm}}
"""

KATAK = {"tasdiq": KATAK_TASDIQ, "fon": KATAK_FON}
REJIM = "tasdiq"


def qatlam(bolim: str) -> str:
    return (QATLAM.replace("@@BOLIM@@", bolim)
            .replace("@@KATAK@@", KATAK[REJIM]))



def nom_xavfsiz(nom: str) -> str:
    """BAZADAN kelgan nomni LaTeX uchun xavfsiz qiladi.

    SABAB (generator 1.4). `method_types.name` maydonida matematik
    yozuvlar TEKIS MATN sifatida turadi: `Ildiz va modul: ildiz-n(a^n)`,
    `Kasr asos (1/a)^x=a^(-x)`, `Sonning kasr qismini topish {a}=a-[a]`
    va h.k. --- bazada 530 ta shunday nom bor. Ular `\\usulblok{...}`
    argumentiga XOM holda tushsa, `^`, `_`, `{`, `}`, `$`, `%`, `&`,
    `#`, `~` LaTeX uchun boshqaruv belgisi bo'lgani uchun
    "Missing $ inserted" xatosi chiqadi (IDC-2 8-mavzuda aynan shu
    ro'y berdi).

    Nom MAZMUNAN o'zgarmaydi: ekranlangan belgilar chop etilganda
    aynan bazadagidek ko'rinadi. Maxsus belgisi yo'q nomlar uchun bu
    funksiya AYNI matnni qaytaradi (shu sabab eski hujjatlar bayt
    darajasida o'zgarmaydi).

    ISTISNO --- nomda `$` bo'lsa, u ATAYIN LaTeX matematikasi deb
    qabul qilinadi va TEGILMAYDI. Bunga ikkita manba bor:
    bazadagi 7 ta nom (`$Ox$`, `$x_1^{2}+x_2^{2}$` kabi) va
    shu uslubda yozilgan qo'llanma fayllari. Tekis matnli nomlarda
    `$` uchramaydi, shuning uchun ajratish bir qiymatli.
    """
    if "$" in nom:
        return nom
    almashtirish = (
        ("\\", r"\textbackslash{}"),
        ("{", r"\{"), ("}", r"\}"),
        ("$", r"\$"), ("&", r"\&"), ("#", r"\#"),
        ("_", r"\_"), ("%", r"\%"),
        ("^", r"\^{}"), ("~", r"\textasciitilde{}"),
    )
    for eski, yangi in almashtirish:
        nom = nom.replace(eski, yangi)
    return nom


def izohsiz(matn: str) -> str:
    """LaTeX izohlarini olib tashlaydi (`\\%` -- literal, qoladi).

    Ko'chirmalarda masalalar orasida `% --- 4-bet ---` kabi izohlar bor.
    Ular `\\misolQator{...}` argumentining ichiga tushsa, `%` qatorning
    qolganini, jumladan yopuvchi qavsni ham izohga aylantiradi.
    """
    natija = []
    for qator in matn.split("\n"):
        i, chiqish = 0, []
        while i < len(qator):
            if qator[i] == "\\" and i + 1 < len(qator):
                chiqish.append(qator[i:i + 2])
                i += 2
                continue
            if qator[i] == "%":
                break
            chiqish.append(qator[i])
            i += 1
        yangi = "".join(chiqish)
        if yangi.strip() or not qator.strip():
            natija.append(yangi.rstrip())
    return "\n".join(natija).strip()


def _blokni_ol(matn: str, belgi: str) -> str:
    """`belgi` bilan boshlanadigan buyruqni argumenti bilan birga olib tashlaydi.

    Qavslar bo'yicha sanaladi -- regex bilan bo'lmaydi, chunki suv belgisi
    bloklarining ichida ham qavslar bor.
    """
    while True:
        i = matn.find(belgi)
        if i < 0:
            return matn
        j = matn.find("{", i)
        if j < 0:
            return matn
        chuqur, k = 0, j
        while k < len(matn):
            if matn[k] == "\\":
                k += 2
                continue
            if matn[k] == "{":
                chuqur += 1
            elif matn[k] == "}":
                chuqur -= 1
                if chuqur == 0:
                    k += 1
                    break
            k += 1
        matn = matn[:i] + matn[k:]


def _tozala(preambula: str) -> str:
    """Ko'chirma preambulasidan sahifa sozlamalari va eski suv belgisi olinadi.

    Ko'chirmada `@uzzehn_bot` suv belgisi bor; pilot standartida esa
    markazda `UZZEHN` turadi. Ikkalasi qolsa bir-birining ustiga tushadi.
    """
    p = re.sub(r"\\usepackage\[a4paper[^\]]*\]\{geometry\}\s*", "",
               preambula, flags=re.S)
    for buyruq in (r"\\pagestyle\{fancy\}", r"\\fancyhf\{\}",
                   r"\\renewcommand\{\\headrulewidth\}\{[^}]*\}",
                   r"\\fancyhead\[[^\]]*\]\{.*?\}\s*\n",
                   r"\\fancyfoot\[[^\]]*\]\{.*?\}\s*\n",
                   r"\\raggedbottom"):
        p = re.sub(buyruq, "", p, flags=re.S)
    for belgi in ("\\AddToShipoutPictureBG", "\\AddToShipoutPictureFG"):
        p = _blokni_ol(p, belgi)
    return p


_NAZ_INDEKS: dict[int, Path] | None = None


def nazariya_yoli(subtopic: int) -> Path | None:
    """Qism mavzu nazariyasi fayli.

    `materials/qoidalar/` fayllari ESKI mavzu raqamlari bilan nomlangan
    (topic-238-...), bazada esa matematika mavzulari qayta raqamlangan.
    Shuning uchun fayl nomiga emas, fayl boshidagi `(subtopic NNN)`
    izohiga qaraladi; u yo'q bo'lsa bazadagi yo'l sinaladi.
    """
    global _NAZ_INDEKS
    if _NAZ_INDEKS is None:
        _NAZ_INDEKS = {}
        for f in sorted((ILDIZ / "materials" / "qoidalar").glob("*.tex")):
            bosh = f.read_text(encoding="utf-8", errors="replace")[:600]
            for m in re.finditer(r"subtopic\s+(\d+)", bosh):
                _NAZ_INDEKS.setdefault(int(m.group(1)), f)
    if subtopic in _NAZ_INDEKS:
        return _NAZ_INDEKS[subtopic]
    import idc_geo_qollanma as G
    return G.nazariya_yoli(subtopic)


_MISOL = re.compile(
    r"\\item\s*\\textbf\{Misol([^}]*)\.\}", re.S)


def _band_oxiri(matn: str, bosh: int) -> int:
    r"""`\item` bandining oxiri.

    Ichma-ich muhitlar sanaladi: misol ichidagi
    `\begin{cases}...\end{cases}` band oxiri EMAS.
    """
    chuqur = 0
    for m in re.finditer(r"\\begin\{|\\end\{|\\item\b", matn[bosh:]):
        belgi = m.group(0)
        if belgi == "\\begin{":
            chuqur += 1
        elif belgi == "\\end{":
            if chuqur == 0:
                return bosh + m.start()
            chuqur -= 1
        elif chuqur == 0:
            return bosh + m.start()
    return len(matn)


def namunalar(matn: str) -> str:
    r"""Nazariya matnidagi `\item \textbf{Misol.}` bandlarini NAMUNA
    blokiga aylantiradi.

    Matn o'zgarmaydi -- faqat ko'rinishi ajraladi: NAMUNA yorlig'i,
    shart/yechish, oxirida alohida "Javob:". Band oxiri keyingi
    `\item` yoki muhit yopilishi bilan aniqlanadi.
    """
    natija, oxir = [], 0
    for m in _MISOL.finditer(matn):
        natija.append(matn[oxir:m.start()])
        tag = (m.group(1) or "").strip()
        tugash = _band_oxiri(matn, m.end())
        tana = matn[m.end():tugash].strip()
        # Oxirgi "Javob: ..." alohida qatorga chiqariladi.
        j = re.search(r"Javob:\s*(.+?)\s*$", tana, re.S)
        javob = ""
        if j:
            javob = j.group(1).rstrip()
            tana = tana[:j.start()].rstrip()
        natija.append("\\item[]\\namuna{%s}{%s}{%s}"
                      % ((" " + tag) if tag else "", tana, javob))
        oxir = tugash
    natija.append(matn[oxir:])
    return "".join(natija)


def nazariya_tayyor(yol: Path) -> Path:
    """Nazariya faylining NAMUNA blokli nusxasini qaytaradi.

    Asl `materials/qoidalar/` fayllari o'zgarmaydi; nusxa yig'ish
    papkasida turadi.
    """
    papka = CHIQISH / "_nazariya"
    papka.mkdir(parents=True, exist_ok=True)
    nusxa = papka / yol.name
    nusxa.write_text(namunalar(yol.read_text(encoding="utf-8")),
                     encoding="utf-8")
    return nusxa


def nazariya_yonaltir(matn: str) -> str:
    r"""Matndagi `\input{.../qoidalar/X.tex}` yo'llarini NAMUNA blokli
    nusxaga yo'naltiradi."""
    def almash(m):
        yol = Path(m.group(1))
        if yol.exists():
            return "\\input{%s}" % nazariya_tayyor(yol).as_posix()
        return m.group(0)
    return re.sub(r"\\input\{([^}]*qoidalar/[^}]+)\}", almash, matn)


def nazariya_manbalari(kitob: str, raqam: int) -> list[str]:
    """Hujjatga kiradigan nazariya fayllarining xom matni.

    QA nazariya blokidagi namuna misol javoblarini shu orqali sanaydi:
    masala maydoniga javob sizib chiqqanini ulardan ajratish uchun.
    """
    if kitob == "geo":
        from idc_boblar import BOBLAR
        qismlar = [BOBLAR[raqam].subtopic]
    else:
        reyestr = ALG_KITOBLAR.get(kitob, ALG_KITOBLAR["alg"])
        MAVZULAR = importlib.import_module(reyestr["reyestr"]).MAVZULAR
        qismlar = list(MAVZULAR[raqam].qismlar)
    matnlar = []
    for sid in qismlar:
        f = nazariya_yoli(sid)
        if f and f.exists():
            matnlar.append(f.read_text(encoding="utf-8", errors="replace"))
    return matnlar


def _hujjat(sarlavha: dict, nazariya: str | None, bloklar: list[str]) -> str:
    t = ["\\begin{document}",
         "\\mavzublok{%s}" % sarlavha["mavzu"]]
    if sarlavha.get("qism"):
        t.append("\\qismblok{%s}" % sarlavha["qism"])
    if nazariya:
        t.append(nazariya)
    t.append("\\label{nazOxir}\\par\\vspace{2mm}")
    t += bloklar
    t.append("\\end{document}")
    return "\n".join(t) + "\n"


def _yoz_va_yig(tex: Path, tana: str) -> tuple[int, int, int]:
    """(bet, LaTeX xatolari, overfull). Ikki yurish -- havolalar uchun."""
    tex.parent.mkdir(parents=True, exist_ok=True)
    tex.write_text(tana, encoding="utf-8")
    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                       cwd=tex.parent, capture_output=True, text=True,
                       errors="replace")
    log = tex.with_suffix(".log")
    s = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    xato = [x for x in s.splitlines() if x.startswith("! ")]
    over = [x for x in s.splitlines() if "Overfull" in x]
    # Bet soni `pdfinfo` dan olinadi. Logdan o'qish ishonchsiz: xelatex
    # uzun satrni bo'lib yozadi va "(48 pa\nges)" ko'rinishida chiqadi --
    # 5-mavzuda aynan shu sabab PDF tayyor bo'lsa ham "0 bet" chiqqan edi.
    bet = 0
    pdf = tex.with_suffix(".pdf")
    if pdf.exists():
        r2 = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                            text=True, errors="replace", timeout=60)
        m = re.search(r"^Pages:\s+(\d+)", r2.stdout, re.M)
        bet = int(m.group(1)) if m else 0
    return bet, len(xato), len(over)


# ═══════════════════ GEOMETRIYA ═══════════════════════════════

def geo_yasa(bob: int) -> dict:
    import idc_geo_qollanma as G
    from idc_boblar import BOBLAR

    b = BOBLAR[bob]
    asl = MATN / ("IDC_geometriya_%d-mavzu_asl.tex" % bob)
    if not asl.exists():
        return {"bob": bob, "holat": "KO'CHIRMA YO'Q"}

    preambula, masalalar, _javoblar, guruhlar = G.kochirmani_ajrat(asl)
    bolim, mavzu, qism = G.qism_nomi(b.subtopic)
    xarita = G.usul_xaritasi(bob, b.subtopic)
    nazyol = nazariya_yoli(b.subtopic)

    raqamlar = [r for r, _ in masalalar]
    ball = ballar("idc_geo_bob%d_kitob" % bob, raqamlar)

    bloklar, tur_raqami, oxirgi, chizmali = [], {}, None, 0
    qatorlar = []
    for k, (raqam, matn) in enumerate(masalalar, 1):
        tur = xarita.get(raqam) if xarita else None
        nom = tur[1] if tur else "Bob masalalari"
        kalit = tur[0] if tur else 0
        ich = ["\\begin{misolblok}"]
        if kalit != oxirgi:
            oxirgi = kalit
            if kalit not in tur_raqami:
                tur_raqami[kalit] = len(tur_raqami) + 1
            ich.append("\\usulblok{%d}{%s}{%d/5}"
                       % (tur_raqami[kalit], nom_xavfsiz(nom),
                          ball.get(raqam, 3)))
        bor = "\\begin{tikzpicture}" in matn or "\\chizma{" in matn
        chizmali += 1 if bor else 0
        t = maydon_turi(ball.get(raqam, 3), bor)
        savol = []
        if raqam in guruhlar:
            savol.append(izohsiz(guruhlar[raqam]))
        savol.append("\\masala{%d} %s" % (k, izohsiz(matn)))
        if not bor:
            savol.append("\\chizmaJoy")
        ich.append("\\misolQator{%s}{%s}" % ("\n".join(savol), MAYDON[t]))
        ich.append("\\end{misolblok}")
        bloklar.append("\n".join(ich))
        qatorlar.append({
            "N": k, "Bo'lim": bolim, "Mavzu": mavzu, "Qismiy mavzu": qism,
            "Usul turi": nom, "Savol raqami": raqam,
            "Source book": "IDC Geometriya", "Source file": asl.name,
            "Source page": "%d-%d" % (b.bet_bosh, b.bet_oxir),
            "Chizma bor": "ha" if bor else "yo'q",
            "Difficulty": "%d/5" % ball.get(raqam, 3),
            "Working area type": t, "Working area": MAYDON[t],
        })

    naz = ("\\input{%s}" % nazariya_tayyor(nazyol).as_posix()) \
        if nazyol else None
    tana = (_tozala(preambula).rstrip() + "\n"
            + qatlam(bolim or "Planimetriya") + "\n"
            + _hujjat({"mavzu": "%d-bob. %s" % (bob, b.nom), "qism": qism},
                      naz, bloklar))
    papka = CHIQISH / "geometriya"
    asos = b.fayl_asosi() if hasattr(b, "fayl_asosi") else ("bob-%02d" % bob)
    tex = papka / ("UZZEHN_Geometriya_%s.tex" % asos)
    bet, xato, over = _yoz_va_yig(tex, tana)
    return {"bob": bob, "nom": b.nom, "masala": len(masalalar),
            "tur": len(tur_raqami), "chizma": chizmali, "bet": bet,
            "xato": xato, "overfull": over, "nazariya": bool(nazyol),
            "pdf": tex.with_suffix(".pdf").name, "qatorlar": qatorlar,
            "holat": "OK" if not xato and bet else "XATO"}



# ═══════════════════ IDC-1 (ALGEBRA) ══════════════════════════

KITOB_PAPKA = {"geo": "geometriya", "alg": "idc-1", "alg2": "idc-2"}

ALG_KITOBLAR = {
    # IDC-1 qatori BUGUNGI xatti-harakatni AYNAN saqlaydi.
    "alg": {"reyestr": "idc_alg_boblar", "reja": "idc_alg_bob%d_qollanma",
            "ballar": "idc_alg_bob%d_kitob", "kitob_nomi": "IDC - 1",
            "papka": "idc-1"},
    "alg2": {"reyestr": "idc_alg2_boblar", "reja": "idc_alg2_bob%d_qollanma",
             "ballar": "idc_alg2_bob%d_kitob", "kitob_nomi": "IDC 2",
             "papka": "idc-2"},
}


def alg_yasa(raqam: int, kitob: str = "alg") -> dict:
    kit = ALG_KITOBLAR[kitob]
    import idc_alg_qollanma as A
    MAVZULAR = importlib.import_module(kit["reyestr"]).MAVZULAR

    m = MAVZULAR[raqam]
    if not m.tayyormi:
        return {"bob": raqam, "nom": m.nom, "holat": "KO'CHIRMA YO'Q"}

    asl = MATN / m.kochirma
    if not asl.exists():
        return {"bob": raqam, "nom": m.nom, "holat": "KO'CHIRMA YO'Q"}

    masalalar, _javoblar = A.kochirmani_ajrat(asl)
    matni = dict(masalalar)
    reja = importlib.import_module(kit["reja"] % raqam)
    nomlar = A.qism_nomlari(reja.TOPIC, m.qismlar)
    bolim, mavzu_nom = A.mavzu_nomi(reja.TOPIC, m.qismlar)

    ball = ballar(kit["ballar"] % raqam, list(matni))

    # Nazariya qism mavzu bo'yicha; ko'chirmadagi `\\qoidalar{n}{...}{...}`
    # bloklari preambulada e'lon qilinadi, hujjatda `\\qoidaBlok{n}` chaqiriladi.
    nazlar = {}
    for sid, _turlar in reja.QISMLAR:
        naz = A.nazariya(reja.TOPIC, sid)
        if naz:
            nazlar[sid] = nazariya_yonaltir(naz)

    bloklar, qatorlar, tur_raqami, chizmali, k = [], [], 0, 0, 0
    for sid, turlar in reja.QISMLAR:
        qnom = nomlar.get(sid, "Qism mavzu %d" % sid)
        bloklar.append("\\qismblok{%s}" % qnom)
        if sid in nazlar:
            bloklar.append("\\qoidaBlok{%d}\\par\\vspace{2mm}" % sid)
        for _usul, nom, raqamlar in turlar:
            tur_raqami += 1
            for i, no in enumerate(raqamlar):
                if no not in matni:
                    continue
                k += 1
                matn = matni[no]
                bor = "\\begin{tikzpicture}" in matn or "\\shakl{" in matn
                chizmali += 1 if bor else 0
                t = maydon_turi(ball.get(no, 3), True)
                ich = ["\\begin{misolblok}"]
                if i == 0:
                    ich.append("\\usulblok{%d}{%s}{%d/5}"
                               % (tur_raqami, nom_xavfsiz(nom),
                                  ball.get(no, 3)))
                ich.append("\\misolQator{\\masala{%d} %s}{%s}"
                           % (k, izohsiz(matn), MAYDON[t]))
                ich.append("\\end{misolblok}")
                bloklar.append("\n".join(ich))
                qatorlar.append({
                    "N": k, "Bo'lim": bolim, "Mavzu": mavzu_nom or m.nom,
                    "Qismiy mavzu": qnom, "Usul turi": nom,
                    "Savol raqami": no, "Source book": kit["kitob_nomi"],
                    "Source file": asl.name,
                    "Source page": "%d-%d" % (m.bet_bosh, m.bet_oxir),
                    "Chizma bor": "ha" if bor else "yo'q",
                    "Difficulty": "%d/5" % ball.get(no, 3),
                    "Working area type": t, "Working area": MAYDON[t],
                })

    preambula = A.BOSH.split("\\begin{document}")[0]
    for belgi, qiymat in (("@@NAZINPUT@@", "\n".join(nazlar[x] for x in sorted(nazlar))),
                          ("@@KATAKORALIQ@@", ""), ("@@MAVZU@@", str(raqam)),
                          ("@@FOOT@@", m.nom), ("@@BOLIM@@", bolim or "Matematika"),
                          ("@@NOM@@", mavzu_nom or m.nom),
                          ("@@TIKZ_UMUMIY@@", (ILDIZ / "materials/tikz/umumiy.tex").as_posix()),
                          ("@@TIKZ_ASOSIY@@", (ILDIZ / "materials/tikz/asosiy.tex").as_posix()),
                          ("@@TIKZ_FAN@@", (ILDIZ / "materials/tikz/matematika.tex").as_posix())):
        preambula = preambula.replace(belgi, qiymat)

    tana = (_tozala(preambula).rstrip() + "\n"
            + qatlam(bolim or "Matematika") + "\n"
            + _hujjat({"mavzu": "%d-mavzu. %s" % (raqam, m.nom)}, None, bloklar))
    tex = CHIQISH / kit["papka"] / ("UZZEHN_%s.tex" % m.fayl_asosi())
    bet, xato, over = _yoz_va_yig(tex, tana)
    return {"bob": raqam, "nom": m.nom, "masala": k, "tur": tur_raqami,
            "chizma": chizmali, "bet": bet, "xato": xato, "overfull": over,
            "nazariya": bool(nazlar), "pdf": tex.with_suffix(".pdf").name,
            "qatorlar": qatorlar, "holat": "OK" if not xato and bet else "XATO"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kitob", choices=["geo", "alg"])
    ap.add_argument("boblar", nargs="*", type=int)
    ap.add_argument("--hammasi", action="store_true")
    ap.add_argument("--katak", choices=["tasdiq", "fon"],
                    default="tasdiq",
                    help="katak rejimi (sukut: tasdiqlangan pilot)")
    a = ap.parse_args()

    global REJIM
    REJIM = a.katak

    if a.kitob == "geo":
        from idc_boblar import BOBLAR
        royxat = sorted(BOBLAR) if a.hammasi else a.boblar
        yasa = geo_yasa
    else:
        from idc_alg_boblar import MAVZULAR
        royxat = sorted(MAVZULAR) if a.hammasi else a.boblar
        yasa = alg_yasa

    if not royxat:
        ap.error("bob raqamini bering yoki --hammasi")

    natija, xatolar = [], 0
    for n in royxat:
        t0 = time.time()
        try:
            r = yasa(n)
        except Exception as e:                       # noqa: BLE001
            r = {"bob": n, "holat": "XATO: %s" % str(e)[:80]}
        r["soniya"] = round(time.time() - t0, 1)
        natija.append(r)
        xatolar += 0 if r.get("holat") == "OK" else 1
        print("  %2d %-6s %3s masala %2s tur %3s bet %4ss  %s"
              % (n, r.get("holat", "?")[:6], r.get("masala", "-"),
                 r.get("tur", "-"), r.get("bet", "-"), r["soniya"],
                 r.get("nom", "")[:34]))

    papka = CHIQISH / ("geometriya" if a.kitob == "geo" else "idc-1")
    papka.mkdir(parents=True, exist_ok=True)
    (papka / "hisobot.json").write_text(
        json.dumps([{k: v for k, v in r.items() if k != "qatorlar"}
                    for r in natija], ensure_ascii=False, indent=1),
        encoding="utf-8")

    # MANIFEST.json ni batch runner yuritadi (idc_batch.py):
    # bu yerda yozilsa, bitta bob qayta yasalganda butun
    # manifest ustidan yozib yuborilardi.

    print("\njami %d ta, xato %d ta" % (len(natija), xatolar))
    return 1 if xatolar else 0


if __name__ == "__main__":
    raise SystemExit(main())
