# -*- coding: utf-8 -*-
"""IDC "1-kitob" mavzusini O'QUVCHI QO'LLANMASIGA aylantiradi.

Tuzilishi (talab, 2026-09-06) — geometriya qo'llanmasi bilan bir xil,
lekin qism mavzu darajasi qo'shilgan:

  1. mavzu boshida NAZARIYA (qism mavzu bo'yicha);
  2. qism mavzu sarlavhasi;
  3. misol turi sarlavhasi — har masalaning TEPASIDA;
  4. o'sha turga tegishli barcha masalalar, KITOB tartibida;
  5. har masaladan keyin to'liq A4 varaq katakli ish maydoni;
  6. javob kaliti CHOP ETILMAYDI (asl faylda saqlanadi, faqat
     ko'chirma to'liqligini tekshirish uchun ishlatiladi).

MANBA — mavzuning ASL KO'CHIRMASI (`IDC_alg_<N>-mavzu_asl.tex`).
Savol matni o'sha fayldan olinadi, ya'ni qo'llanma ko'chirmadan
ajralib ketmaydi.

    python tools/materials/andoza/idc_alg_qollanma.py 1
    python tools/materials/andoza/idc_alg_qollanma.py --hammasi
"""
from __future__ import annotations

import argparse
import importlib
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_alg_boblar import KITOB, MAVZULAR, baza_topic  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "oquv_materiallari" / "matematika"
QOIDALAR = ILDIZ / "materials" / "qoidalar"
CHIQISH = MATN / "idc-1-qollanma"


# Kitob kodi -> (reyestr moduli, chiqish papkasi nomi).
# `idc1` ro'yxatda YO'Q: u default reyestr, unga hech narsa
# qilinmaydi va IDC-1 hujjatlari bayt darajasida o'zgarmaydi.
KITOBLAR = {
    "idc2": ("idc_alg2_boblar", "idc-2-qollanma"),
    "ster": ("idc_ster_boblar", "stereometriya-qollanma"),
}


def kitobni_tanla(kod: str) -> None:
    """Reyestrni almashtiradi: `idc1` (default), `idc2` yoki `ster`.

    Hamma reyestr bir xil maydonlarni beradi (`belgi`, `qamrov`,
    `reja_moduli`, `kochirma`, `fayl_asosi`), shuning uchun
    generatorning qolgan qismi o'zgarmaydi. `idc1` da HECH NARSA
    qilinmaydi.
    """
    global KITOB, MAVZULAR, baza_topic, CHIQISH
    if kod == "idc1":
        return
    if kod not in KITOBLAR:
        raise SystemExit("noma'lum kitob: %s (%s)"
                         % (kod, ", ".join(["idc1"] + list(KITOBLAR))))
    modul, papka = KITOBLAR[kod]
    r = importlib.import_module(modul)
    KITOB = r.KITOB
    MAVZULAR = r.MAVZULAR
    baza_topic = r.baza_topic
    CHIQISH = MATN / papka


# ─────────────────────── ko'chirmani o'qish ───────────────────────

def javoblar_boshi(tana: str) -> int:
    """JAVOBLAR sarlavhasining o'rni; `%` izohidagisi hisobga olinmaydi.

    Ko'chirmaning bosh izohida ham "JAVOBLAR" so'zi uchrashi mumkin
    (27-mavzuda shunday bo'lgan). O'sha izohdan kesilsa masalalar
    qismi bo'sh qolib, hujjat 0 masala bilan chiqadi -- shuning uchun
    izoh qatorlari o'tkazib yuboriladi.
    """
    o = 0
    for qator in tana.splitlines(keepends=True):
        toza = qator.split("%", 1)[0]
        k = toza.find("JAVOBLAR")
        if k >= 0:
            return o + k
        o += len(qator)
    return -1


def kochirmani_ajrat(yol: Path) -> tuple[list[tuple[int, str]], list[str]]:
    """Asl `.tex` dan (masalalar, javoblar) ni ajratadi."""
    tana = yol.read_text(encoding="utf-8")

    j = javoblar_boshi(tana)
    if j < 0:
        raise SystemExit("%s: JAVOBLAR bo'limi topilmadi" % yol.name)
    masala_qismi, javob_qismi = tana[:j], tana[j:]

    javoblar = [m.strip() for m in
                re.findall(r"\\item\s+(.*?)(?=\n\\item|\n\\end\{enumerate\})",
                           javob_qismi, re.S)]

    parcha = re.split(r"\\masala\{(\d+)\}", masala_qismi)
    masalalar: list[tuple[int, str]] = []
    for i in range(1, len(parcha), 2):
        raqam = int(parcha[i])
        matn = parcha[i + 1]
        # Keyingi masalagacha bo'lgan bo'lak; oxirgisida hujjat
        # yopilishi qoladi.
        matn = matn.split(r"\end{multicols}")[0]
        matn = re.sub(r"\\vspace\{2mm\}\\par\\noindent.*?\\par", "", matn,
                      flags=re.S)
        # Ko'chirmadagi guruh sarlavhasi (`\guruh{26-35. ...}`) KEYINGI
        # masalalar to'plamiga tegishli, shuning uchun u oldingi
        # masala matnining oxirida qolib ketadi. Qo'llanmada guruh
        # ma'nosini `\usul{...}` nomi beradi — sarlavha olib tashlanadi.
        matn = re.sub(r"\\guruh\{[^{}]*\}", "", matn)
        masalalar.append((raqam, matn.strip()))
    return masalalar, javoblar


# ─────────────────────── baza ma'lumotlari ───────────────────────

def qism_nomlari(topic: int, qismlar: tuple = ()) -> dict[int, str]:
    if not BAZA.exists():
        return {}
    con = sqlite3.connect(BAZA)
    try:
        topic = baza_topic(con, topic, qismlar) or topic
        return {r[0]: r[1] for r in con.execute(
            'SELECT "order", name FROM subtopics WHERE topic_id = ?',
            (topic,))}
    finally:
        con.close()


def mavzu_nomi(topic: int, qismlar: tuple = ()) -> tuple[str, str]:
    """(bo'lim, mavzu nomi)"""
    if not BAZA.exists():
        return ("", "")
    con = sqlite3.connect(BAZA)
    try:
        topic = baza_topic(con, topic, qismlar) or topic
        r = con.execute(
            "SELECT section, name_uz_lat FROM topics WHERE id = ?",
            (topic,)).fetchone()
        return (r[0] or "", r[1] or "") if r else ("", "")
    finally:
        con.close()


def _blok_oxiri(matn: str, i: int) -> int:
    """`matn[i]` ochilish qavsidan boshlab, MOS yopilish qavsi indeksi."""
    chuqurlik = 0
    while i < len(matn):
        if matn[i] == "\\":            # qochirilgan belgi — sakraymiz
            i += 2
            continue
        if matn[i] == "{":
            chuqurlik += 1
        elif matn[i] == "}":
            chuqurlik -= 1
            if chuqurlik == 0:
                return i + 1
        i += 1
    raise SystemExit("nazariya blokining qavsi yopilmagan")


def nazariya(topic: int, qism_order: int) -> str | None:
    """Qism mavzu nazariyasi — LaTeX matni.

    Ikki manba bor va ikkalasi ham ishlatiladi:
      * `topic-<id>-qism-<n>.tex` — qism uchun alohida yozilgan fayl;
      * `topic-<id>.tex` — mavzuning butun qoidalari, ichida
        `\\qoidalar{1}{...}{...}`, `\\qoidalar{2}{...}` bloklari.
        Matematikaning 170--177-mavzularida aynan shu shakl ishlatilgan,
        shuning uchun kerakli blok qavslar bo'yicha kesib olinadi.
    """
    alohida = QOIDALAR / ("topic-%d-qism-%d.tex" % (topic, qism_order))
    if alohida.exists():
        return "\\input{%s}" % alohida.as_posix()

    butun = QOIDALAR / ("topic-%d.tex" % topic)
    if not butun.exists():
        return None
    matn = butun.read_text(encoding="utf-8")
    belgi = "\\qoidalar{%d}{" % qism_order
    i = matn.find(belgi)
    if i < 0:
        return None
    # `\qoidalar{N}` dan keyin ikki argument: sarlavha va tana.
    j = i + len(belgi) - 1                 # sarlavha `{` si
    j = _blok_oxiri(matn, j)
    j = _blok_oxiri(matn, matn.index("{", j))
    return matn[i:j]


# ─────────────────────── LaTeX andozasi ───────────────────────

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_qollanma.py @@MAVZU@@
%%
%%  Andoza — `oquv_materiallari/matematika/69-mavzu_.../01-qism_...tex`
%%  bilan bir xil: chap ustunda (97 mm) matn, o'ng tomonda va savol
%%  tagida katakli ish joyi; bir betga bir necha misol tushadi.
%% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
% Matn faqat chap ustunda oqadi; o'ng tomondagi bo'sh katak — o'quvchi
% misolni yechib ko'rsatadigan ish joyi.
\usepackage[a4paper,left=5mm,right=5mm,top=13mm,bottom=18mm,
            footskip=11.5mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
\usepackage{fancyhdr}
\usepackage{eso-pic}
\usepackage{refcount}          % \getpagerefnumber — katak oralig'i uchun
\usepackage{changepage}
\usepackage[framemethod=default]{mdframed}

%% Nazariya shakllari uch qatlamdan yig'iladi (izohi
%% `materials/tikz/umumiy.tex` da).
\input{@@TIKZ_UMUMIY@@}
\input{@@TIKZ_ASOSIY@@}
\input{@@TIKZ_FAN@@}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}
\definecolor{katakch}{HTML}{AFC3E8}

\setlength{\parindent}{0pt}
\linespread{1.08}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em

% Chekkalar teng (5 mm): 97 mm + 6 mm oraliq + 97 mm.
\newlength{\ustun}\setlength{\ustun}{97mm}
\newlength{\ustunong}\setlength{\ustunong}{97mm}
\newlength{\tolaken}\setlength{\tolaken}{200mm}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\makebox[\tolaken]{%
  \color{kul}\footnotesize\naz @@FOOT@@ \textperiodcentered{} \thepage}}

% ── Katakli ish maydoni ────────────────────────────────────────
%  Katak sahifa foni emas: u har misol yoniga, aynan kerakli balandlikda
%  chiziladi. Shuning uchun bo'sh qolgan joyda katak ko'rinmaydi.
\newcommand{\katakband}[2]{%
  \begin{tikzpicture}[baseline=0pt]
    \draw[katakch, line width=0.2pt, opacity=0.55, step=5mm]
      (0,0) grid (#1,-#2);
    \draw[katakch, line width=0.45pt, opacity=0.8, step=25mm]
      (0,0) grid (#1,-#2);
  \end{tikzpicture}}

\newsavebox{\chapquti}
\newlength{\chapbal}

% Matn katak ustida turmasin — orqasiga oq fon qo'yiladi.
\newcommand{\oqfon}[1]{{\setlength{\fboxsep}{1.2mm}%
  \colorbox{white}{\parbox{\dimexpr\linewidth-2.4mm}{#1}}}}

% Katak butun enda chiziladi, savol matni uning ustida oq fonda.
\newcommand{\misolQator}[2]{% #1 — savol, #2 — qo'shimcha ish joyi
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}%
    \oqfon{#1}\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti+#2}%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\chapbal}}%
    \usebox{\chapquti}\end{minipage}%
  \par\vspace{3mm}}

% Sarlavhalar ikkala ustun ustidan o'tadi va katakli fonni yopadi.
\newcommand{\oqyolak}[1]{\par\nointerlineskip\noindent
  \makebox[\linewidth][l]{\textcolor{white}{\rule{\tolaken}{#1}}}\par
  \nointerlineskip}
\newcommand{\tolablok}[2]{%
  \oqyolak{2.5mm}%
  \noindent\makebox[\linewidth][l]{%
    \setlength{\fboxsep}{1.6mm}%
    \colorbox{#1}{\parbox{\dimexpr\tolaken-3.2mm}{#2}}}\par\nointerlineskip
  \oqyolak{2.5mm}}

\newcommand{\mavzu}[2]{%
  \tolablok{white}{%
    \centering{\color{kul}\footnotesize\naz #1\par}\vspace{2mm}
    {\color{brand}\bfseries\LARGE #2\par}\vspace{1.5mm}
    {\color{brand}\hrule height 1pt}\vspace{5mm}}}

\newcommand{\qism}[2]{%
  \tolablok{white}{%
    {\color{brand}\bfseries\large #1)~#2\par}\vspace{1.5mm}
    {\color{nazbr}\hrule height .8pt}\vspace{3.5mm}}}

% Misol turi sarlavhasi — o'quvchi qaysi usulni o'rganayotganini biladi.
\newcommand{\usul}[2]{%
  \par\vspace{2.5mm}%
  \tolablok{usulbg}{\naz\small\color{brand}\textbf{#1)~#2}}%
  \vspace{2mm}}

\newcommand{\misol}[1]{\textbf{#1.}\quad}
% Kitobdagi "Iqtidorli o'quvchilar uchun" bo'limi belgisi.
\newcommand{\yulduz}[1]{{\color{brand}\small#1}\;}

% Ko'chirmadagi chizma (`\chizma{...}`) qo'llanmaga ham tushadi.
% Ilgari bu buyruq faqat `idc_pilot` andozasida bor edi, shu sababli
% 23- va 25-mavzular "Undefined control sequence" bilan yiqilardi.
% Ta'rif `idc_pilot` dagi bilan AYNAN bir xil.
\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}}%
  \vspace{0.6mm}}
\newcommand{\chizmaJoy}{\par\vspace{1.2mm}%
  {\color{kul}\naz\footnotesize\itshape Chizma va yechim uchun joy}\par}

% Misol sahifa o'rtasida bo'linib qolmasin — minipage uzilmaydi.
\newenvironment{misolblok}
  {\par\vspace{1mm}\noindent\begin{minipage}{\linewidth}}
  {\end{minipage}\par\vspace{2mm}}

% ── Nazariya: chap ustunda, o'ng ustunda katak ─────────────────
% Nazariya bir betga sig'masa mdframed uni bo'lib yuboradi — katak esa
% nazariya egallagan HAR BIR betda bo'lishi kerak. Oraliq `\label`
% orqali aniqlanadi, shu bois xelatex ikki marta ishlatiladi.
\newcommand{\katakOngChiz}{\begin{tikzpicture}[overlay]
    \draw[katakch, line width=0.2pt, opacity=0.55, step=5mm]
      (108mm,16mm) grid (205mm,281mm);
    \draw[katakch, line width=0.45pt, opacity=0.8, step=25mm]
      (108mm,16mm) grid (205mm,281mm);
  \end{tikzpicture}}
\newcommand{\katakOraliq}[2]{%
  \ifnum\getpagerefnumber{#1}=0\else
    \ifnum\value{page}<\getpagerefnumber{#1}\else
      \ifnum\value{page}>\getpagerefnumber{#2}\else
        \katakOngChiz
      \fi
    \fi
  \fi}
\newcommand{\katakOng}[1]{\label{qoidaBosh#1}}
\newcommand{\katakOngTugat}[1]{\label{qoidaOxir#1}}

\newmdenv[
  backgroundcolor=nazbg, linecolor=nazbr, linewidth=0.8pt,
  innertopmargin=2.4mm, innerbottommargin=2.4mm,
  innerleftmargin=2.6mm, innerrightmargin=2.6mm,
  skipabove=0mm, skipbelow=4mm,
  splittopskip=3mm, splitbottomskip=2mm,
]{nazquti}

% Nazariya chap ustunda: `adjustwidth` matn enini vaqtincha toraytiradi
% va blok baribir sahifada bo'lina oladi.
\newcommand{\nazariya}[2]{%
  \begin{adjustwidth}{0pt}{\dimexpr\tolaken-\ustun}
  \begin{nazquti}\naz\small\sloppy\emergencystretch=2em
    {\color{brand}\bfseries #1}\par\vspace{2mm}
    #2
  \end{nazquti}
  \end{adjustwidth}}

\newenvironment{qoida}
  {\begin{itemize}[leftmargin=3.8mm,itemsep=1.8mm,topsep=0pt,
                   label=\textcolor{brand}{\textbullet}]}
  {\end{itemize}}

\newcommand{\qoidalar}[3]{%
  \expandafter\gdef\csname qoidaS@#1\endcsname{#2}%
  \expandafter\gdef\csname qoida@#1\endcsname{#3}}
\newcommand{\qoidaBlok}[1]{%
  \nazariya{\csname qoidaS@#1\endcsname}{\csname qoida@#1\endcsname}}

% ── Suv belgisi ────────────────────────────────────────────────
\definecolor{suvoch}{gray}{0.90}
\definecolor{suvkul}{gray}{0.62}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){%
    \rotatebox{30}{\color{suvoch}%
      \fontsize{60}{60}\selectfont @uzzehn\_bot}}}}
\AddToShipoutPictureFG{%
  \AtPageLowerLeft{\raisebox{5mm}{%
    \makebox[\paperwidth][r]{%
      \color{suvkul}\scriptsize @uzzehn\_bot\hspace{6mm}}}}}

@@NAZINPUT@@

\begin{document}
@@KATAKORALIQ@@
\mavzu{@@BOLIM@@}{@@NOM@@}
"""

OXIR = "\n\\end{document}\n"

# Har misol tagida qoldiriladigan qo'shimcha katakli ish joyi.
ISH_JOYI = "34mm"


# ─────────────────────── yasash ───────────────────────

def yasa(raqam: int, faqat_tex: bool = False) -> tuple[int, int]:
    m = MAVZULAR[raqam]
    if not m.tayyormi:
        raise SystemExit("%d-mavzu hali ko'chirilmagan (reyestrda savol=0)"
                         % raqam)

    asl = MATN / m.kochirma
    if not asl.exists():
        raise SystemExit("ko'chirma topilmadi: %s" % asl)

    masalalar, javoblar = kochirmani_ajrat(asl)
    matni = dict(masalalar)
    if len(masalalar) != m.savol:
        raise SystemExit("%d-mavzuda %d masala topildi, reyestrda %d"
                         % (raqam, len(masalalar), m.savol))
    if len(javoblar) != m.savol:
        raise SystemExit("javob kaliti %d ta (kerak %d)"
                         % (len(javoblar), m.savol))

    reja = importlib.import_module(m.reja_moduli)

    # Har masala AYNAN bir marta uchrashi shart — aks holda o'quvchi
    # ba'zi masalani ikki marta ishlaydi, ba'zisini umuman ko'rmaydi.
    korilgan: list[int] = []
    for _sid, turlar in reja.QISMLAR:
        for _usul, _nom, raqamlar in turlar:
            korilgan.extend(raqamlar)
    # Skanga tushmagan bet tufayli sharti yo'q masalalar — reja
    # modulida `YOQ` to'plami bilan e'lon qilinadi va qo'llanmaga
    # kiritilmaydi (18-mavzuning 203-beti shunday).
    yoq_bet = set(getattr(reja, "YOQ", ()))
    # Bo'lingan mavzuda (10a--10d) hujjat butun ko'chirmani emas,
    # faqat o'z `qamrov` bo'lagini qoplashi shart.
    kutilgan = set(m.qamrov) if m.qamrov else set(range(1, m.savol + 1))
    yoq = sorted(kutilgan - set(korilgan) - yoq_bet)
    ortiq = sorted(set(korilgan) - kutilgan)
    takror = sorted({x for x in korilgan if korilgan.count(x) > 1})
    if yoq or takror or ortiq:
        raise SystemExit("guruhlash uzilgan — tushib qolgan: %s · "
                         "takrorlangan: %s · qamrovdan tashqari: %s"
                         % (yoq, takror, ortiq))

    nomlar = qism_nomlari(reja.TOPIC, m.qismlar)
    bolim, mavzu_nom = mavzu_nomi(reja.TOPIC, m.qismlar)
    iqtidorli = getattr(reja, "IQTIDORLI", set())

    CHIQISH.mkdir(parents=True, exist_ok=True)
    tex = CHIQISH / (m.fayl_asosi() + ".tex")

    tikz = ILDIZ / "materials" / "tikz"

    # Nazariya preambulada `\qoidalar{...}` bilan e'lon qilinadi,
    # hujjat ichida esa `\qoidaBlok{n}` bilan chap ustunga chiziladi.
    nazlar: dict[int, str] = {}
    for sid, _turlar in reja.QISMLAR:
        naz = nazariya(reja.TOPIC, sid)
        if naz:
            nazlar[sid] = naz
        else:
            print("  OGOH: %d-qism nazariyasi topilmadi" % sid)

    naz_input = "\n".join(nazlar[k] for k in sorted(nazlar))
    katak_oraliq = "\n".join(
        "\\AddToShipoutPictureBG{\\AtPageLowerLeft{"
        "\\katakOraliq{qoidaBosh%d}{qoidaOxir%d}}}" % (k, k)
        for k in sorted(nazlar))

    tana = [BOSH.replace("@@MAVZU@@", m.belgi)
                .replace("@@FOOT@@", "%s-mavzu. %s" % (m.belgi, m.nom))
                # LEAKAGE QA: bu qator o'quvchi PDF ining SARLAVHA
                # betida chop etiladi. Ilgari "IDC «1-kitob» · ..."
                # deb yozilardi — manba kitob nomi o'quvchiga
                # ko'rinmasligi kerak. Endi faqat bazadagi BO'LIM
                # nomi chiqadi.
                .replace("@@BOLIM@@", bolim or "Matematika")
                .replace("@@NOM@@", mavzu_nom or m.nom)
                .replace("@@NAZINPUT@@", naz_input)
                .replace("@@KATAKORALIQ@@", katak_oraliq)
                .replace("@@TIKZ_UMUMIY@@",
                         (tikz / "umumiy.tex").as_posix())
                .replace("@@TIKZ_ASOSIY@@",
                         (tikz / "asosiy.tex").as_posix())
                .replace("@@TIKZ_FAN@@",
                         (tikz / "matematika.tex").as_posix())]

    tur_raqami = 0
    for nechanchi, (sid, turlar) in enumerate(reja.QISMLAR):
        if nechanchi:
            tana.append("\n\\clearpage\n")
        tana.append("\\qism{%d}{%s}\n\n"
                    % (sid, nomlar.get(sid, "Qism mavzu %d" % sid)))
        if sid in nazlar:
            # Nazariya o'z betida qoladi: uning o'ng ustunidagi katak
            # overlay bilan chiziladi, misol qatoriga tushsa ikki katak
            # ustma-ust chiqadi.
            tana.append("\\katakOng{%d}\n\\qoidaBlok{%d}\n"
                        "\\katakOngTugat{%d}\n\\clearpage\n\n"
                        % (sid, sid, sid))

        for _usul, nom, raqamlar in turlar:
            tur_raqami += 1
            for i, no in enumerate(raqamlar):
                ichi = ["\\begin{misolblok}\n"]
                if i == 0:
                    ichi.append("\\usul{%d}{%s}\n" % (tur_raqami, nom))
                belgi = r"\yulduz{$\star$}" if no in iqtidorli else ""
                ichi.append("\\misolQator{\\misol{%d}%s %s}{%s}\n"
                            % (no, belgi, matni[no], ISH_JOYI))
                ichi.append("\\end{misolblok}\n\n")
                tana.append("".join(ichi))

    tana.append(OXIR)
    tex.write_text("".join(tana), encoding="utf-8")

    if faqat_tex:
        return (len(masalalar), 0)

    for _ in range(2):
        natija = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
             tex.name],
            cwd=CHIQISH, capture_output=True, text=True)
    if natija.returncode != 0:
        xato = [q for q in natija.stdout.splitlines() if q.startswith("! ")]
        raise SystemExit("LaTeX xatosi:\n" + "\n".join(xato[:10]))

    pdf = tex.with_suffix(".pdf")
    bet = 0
    try:
        chiq = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                              text=True, timeout=30)
        mos = re.search(r"^Pages:\s+(\d+)", chiq.stdout, re.M)
        bet = int(mos.group(1)) if mos else 0
    except Exception:
        pass
    return (len(masalalar), bet)


def main() -> int:
    p = argparse.ArgumentParser(description="IDC mavzu qo'llanmasi")
    p.add_argument("mavzu", nargs="?")
    p.add_argument("--kitob", default="idc1",
                   choices=("idc1",) + tuple(KITOBLAR))
    p.add_argument("--hammasi", action="store_true")
    p.add_argument("--faqat-tex", action="store_true")
    a = p.parse_args()
    kitobni_tanla(a.kitob)

    if not shutil.which("xelatex") and not a.faqat_tex:
        raise SystemExit("xelatex topilmadi")

    raqamlar = ([k for k, m in MAVZULAR.items() if m.tayyormi]
                if a.hammasi else [a.mavzu])
    if not a.hammasi and a.mavzu is not None and a.mavzu not in MAVZULAR:
        try:
            raqamlar = [int(a.mavzu)]
        except ValueError:
            raise SystemExit("noma'lum mavzu: %s" % a.mavzu)
    if not raqamlar or raqamlar == [None]:
        raise SystemExit("mavzu raqamini bering yoki --hammasi")

    for n in raqamlar:
        masala, bet = yasa(n, a.faqat_tex)
        print("%s-mavzu: %d masala · %d bet · %s"
              % (MAVZULAR[n].belgi, masala, bet, MAVZULAR[n].fayl_asosi()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
