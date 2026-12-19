# -*- coding: utf-8 -*-
"""Yangi bazadan LaTeX/PDF qo'llanma yasaydi.

Dizayn mavjud qo'llanmalar bilan bir xil: chap ustunda savol, o'ng
ustunda yechim, orqa fonda katakli ish maydoni.

    python tools/materials/yangibaza_hujjat.py --bolim kinematika
    python tools/materials/yangibaza_hujjat.py --bolim ozgarmas_tok \
        --sarlavha "10. O'zgarmas tok qonunlari"
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
CHIQISH = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"

BOSH = r"""\documentclass[11pt]{article}
\usepackage[a4paper,left=5mm,right=5mm,top=13mm,bottom=16mm,footskip=11mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{array}
\usepackage{tikz}
\usepackage{fancyhdr}
%% Yechimsiz hujjat ikki ustunda oqadi. Ilgari savollar juftlab
%% qotirilgan edi va baland savol butun qatorni cho'zib, yonidagi
%% ustunda katta bo'sh joy qoldirardi.
\usepackage{multicol}
\usepackage{eso-pic}
%% `angles,quotes` -- burchak yoylari; `decorations.markings` -- o'q
%% ustidagi belgilar; `decorations.pathmorphing` -- prujina (coil).
%% Bittasi yetishmasa TikZ «I do not know the key» deb to'xtaydi.
\usetikzlibrary{calc,positioning,arrows.meta,patterns,angles,quotes,
  decorations.pathreplacing,decorations.markings,decorations.pathmorphing}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}
\definecolor{katakch}{HTML}{AFC3E8}

%% Suvbelgi. `eso-pic` ning BG qatlami sahifa mazmunidan OLDIN
%% chiziladi, shuning uchun savol matni, chizma va katak suvbelgi
%% USTIDA turadi -- eski JPEG quvurida bu `darker` aralashtirish
%% bilan qilingan edi, PDF da esa qatlam tartibining o'zi yetarli.
%% Vektor bo'lib qoladi: hujjat rasterga aylantirilmaydi.
%% `_` matematik indeks emas -- ekranlanmasa «Missing $ inserted».
\definecolor{sbdiag}{gray}{0.90}
\definecolor{sbburchak}{gray}{0.62}
\newcommand{\suvbelgimatn}{@uzzehn\_bot}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){\rotatebox{30}{%
    \color{sbdiag}\naz\fontsize{72}{72}\selectfont\suvbelgimatn}}}%
  \AtPageLowerLeft{\raisebox{7mm}{\makebox[\paperwidth][r]{%
    \color{sbburchak}\naz\scriptsize\suvbelgimatn\hspace{6mm}}}}%
}
\definecolor{tzaso}{HTML}{2A2E7A}
\definecolor{tzurg}{HTML}{C2410C}
\definecolor{tzoch}{HTML}{E8EAF6}
\definecolor{tzyash}{HTML}{15803D}

%% Chizma uslublari -- materials/tikz/asosiy.tex bilan bir xil bo'lishi
%% shart, chunki chizmalar shu nomlar bilan bazaga yozilgan.
\tikzset{
  tzbelgi/.style   = {font=\scriptsize, text=tzaso},
  tzchiz/.style    = {thick, tzaso},
  tzurgch/.style   = {thick, tzurg},
  tzstrelka/.style = {thick, tzaso, -{Latex[length=1.8mm]}},
  tzurgstr/.style  = {thick, tzurg, -{Latex[length=1.8mm]}},
}

%% O'zbek an'anasidagi trigonometriya nomlari. Yozuv standarti
%% `\tg`, `\ctg` ni talab qiladi (`\tan`, `\cot` MAN ETILGAN), lekin
%% LaTeX da bunday makros yo'q -- aniqlamasak «Undefined control
%% sequence» beradi va savol matni hujjatdan TUSHIB QOLADI.
\DeclareMathOperator{\tg}{tg}
\DeclareMathOperator{\ctg}{ctg}
\DeclareMathOperator{\arctg}{arctg}
\DeclareMathOperator{\arcctg}{arcctg}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000 \exhyphenpenalty=10000
\sloppy \emergencystretch=3em

\newlength{\ustun}\setlength{\ustun}{97mm}
\newlength{\tolaken}\setlength{\tolaken}{200mm}

\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\makebox[\tolaken]{\color{kul}\footnotesize\naz
  @@KOLONTITUL@@ \textperiodcentered{} \thepage}}

%% Katakli ish maydoni -- yechim ustuni orqasida
%% Katak ORQA FON bo'lishi kerak. `\vbox to 0pt` balandlik egallamaydi,
%% shuning uchun yechim matni uning USTIGA yoziladi -- aks holda katak
%% alohida blok bo'lib, matnni pastga surib yuboradi.
\newcommand{\katak}[2]{%
  \vbox to 0pt{\vskip-2.4mm\hbox{%
    \begin{tikzpicture}[baseline=0pt]
      \draw[katakch, line width=0.2pt, opacity=0.4, step=5mm] (0,0) grid (#1,-#2);
      \draw[katakch, line width=0.4pt, opacity=0.65, step=25mm] (0,0) grid (#1,-#2);
    \end{tikzpicture}}\vss}}

%% Savol + yechim juftligi
\newcommand{\juft}[2]{%
  \noindent\begin{minipage}[t]{\ustun}\raggedright #1\end{minipage}%
  \hspace{6mm}%
  \begin{minipage}[t]{\ustun}\raggedright\small #2\end{minipage}%
  \par\vspace{4mm}}

%% Ikki savol yonma-yon (yechimsiz hujjat uchun). `\juft` dan farqi --
%% o'ng ustunda `\small` yo'q: u yerda ham SAVOL turadi, yechim emas,
%% shuning uchun ikkala ustun bir xil shriftda bo'lishi kerak.
\newcommand{\juftsavol}[2]{%
  \noindent\begin{minipage}[t]{\ustun}\raggedright #1\end{minipage}%
  \hspace{6mm}%
  \begin{minipage}[t]{\ustun}\raggedright #2\end{minipage}%
  \par\vspace{4mm}}

%% Yechim uchun katakli ish joyi. `\katak` dan farqi -- BALANDLIK
%% EGALLAYDI: bu yerda maqsad matn orqasiga fon qo'yish emas, savol
%% ostida o'quvchi ishlaydigan bo'sh joy qoldirish.
\newcommand{\ishjoy}[1]{%
  \par\vspace{1.2mm}%
  \noindent\begin{tikzpicture}
    %% `\linewidth` -- multicol ichida ustun kengligi. Qotirilgan
    %% `\ustun` bo'lsa katak ustundan toshib ketardi.
    \draw[katakch, line width=0.2pt, opacity=0.45, step=5mm]
      (0,0) grid (\linewidth,-#1mm);
    \draw[katakch, line width=0.4pt, opacity=0.7, step=25mm]
      (0,0) grid (\linewidth,-#1mm);
  \end{tikzpicture}\par}

%% Bitta savol -- bitta varaq. Savol tepada, qolgan BUTUN varaq
%% katakli ish joyi. Balandlik o'lchab hisoblanadi: savolni avval
%% qutiga solamiz, balandligini bilamiz, qolganini katak egallaydi.
%% `\pagegoal` bilan hisoblash ishonchsiz (varaqda material yo'q
%% bo'lsa `\maxdimen` qaytaradi), shuning uchun quti usuli.
\newlength{\qoldiq}
\newcommand{\savolbet}[1]{%
  \par\noindent\parbox{\textwidth}{\raggedright #1}\par
  %% Katak VARAQDA QOLGAN joyni egallashi kerak. `\textheight` dan
  %% hisoblash noto'g'ri edi: varaqning tepasida bo'lim sarlavhasi
  %% ham turadi va katak varaqqa sig'may keyingi betga o'tib,
  %% butun bo'sh varaq hosil qilardi. `\pagegoal - \pagetotal` --
  %% shu varaqda haqiqatan qolgan joy.
  \setlength{\qoldiq}{\dimexpr\pagegoal-\pagetotal-9mm\relax}%
  %% Varaqda hali material bo'lmasa `\pagegoal` = `\maxdimen`.
  \ifdim\pagegoal>1200pt \setlength{\qoldiq}{0pt}\fi
  \ifdim\qoldiq>18mm
    \par\vspace{4mm}%
    \noindent\begin{tikzpicture}
      \draw[katakch, line width=0.2pt, opacity=0.45, step=5mm]
        (0,0) grid (\textwidth,-\qoldiq);
      \draw[katakch, line width=0.4pt, opacity=0.7, step=25mm]
        (0,0) grid (\textwidth,-\qoldiq);
    \end{tikzpicture}%
  \fi
  \newpage}

%% Qism-mavzu sarlavhasi -- `\bolimsar` dan mayda, ichkariroq.
\newcommand{\qismsar}[1]{%
  \par\vspace{2mm}\noindent
  \colorbox{tzoch}{\parbox{\dimexpr\textwidth-4mm\relax}{\vspace{0.8mm}%
    \naz\footnotesize\color{brand}#1\vspace{0.8mm}}}\par\vspace{2mm}}

%% Qism-mavzu nazariyasi -- savollardan OLDIN, ramkali blokda.
\newcommand{\nazariyabloq}[1]{%
  \par\noindent
  \fcolorbox{katakch}{white}{\parbox{\dimexpr\textwidth-5mm\relax}{%
    \vspace{1.5mm}\small #1\vspace{1.5mm}}}\par\vspace{3mm}}

\newcommand{\savolraq}[1]{\textbf{#1.}\quad}

%% Misol turi -- savol QAYSI USUL bilan yechilishi. Excel dagi
%% «Misol turlari» varag'idan keladi. Qism-mavzu «Issiqlik miqdori»
%% deydi, misol turi esa «Isitgich quvvati va vaqt» deb aniq usulni
%% aytadi -- o'quvchi uchun eng foydali ma'lumot shu.
\newcommand{\misolturi}[1]{%
  \par{\naz\scriptsize\color{kul}#1}\par\vspace{0.8mm}}

\newcommand{\yechimsar}{\textcolor{brand}{\naz\footnotesize\textbf{Yechilishi}}\par\nopagebreak}
\newcommand{\qadam}[1]{\par #1}
\newcommand{\javob}[1]{\par\vspace{0.6mm}\textbf{Javob:}~#1}
\newcommand{\shakl}[1]{\par\vspace{1.5mm}\begin{center}#1\end{center}\vspace{1mm}}

%% `\makebox` qotirilgan kenglik beradi va uzun sarlavha (manbalar
%% ro'yxati bilan) varaqdan chiqib ketardi. `\parbox` o'rab tashlaydi.
\newcommand{\bolimsar}[1]{%
  \par\vspace{3mm}\noindent
  \colorbox{tzoch}{\parbox{\dimexpr\textwidth-4mm\relax}{\vspace{1mm}%
    \naz\small\color{brand}\textbf{#1}\vspace{1mm}}}\par\vspace{3mm}}

\begin{document}
"""


def variantlar(a, b, c, d):
    return (
        "\n\\par\\medskip\n"
        "\\noindent\\begin{tabular}{@{}p{0.46\\linewidth}p{0.46\\linewidth}@{}}\n"
        f"A) {a} & B) {b} \\\\[1.4ex]\n"
        f"C) {c} & D) {d}\n"
        "\\end{tabular}")


def tartibla(rows, db, qism_bilan: bool = False):
    """Savollarni manba bloki va qiyinligi bo'yicha saralaydi.

    Talab: qism-mavzu ichida avval Innova, keyin BMBA, keyin DTM,
    har blok ichida OSONDAN QIYINGA. Birinchi marta ishlayotgan
    o'quvchi qiyin savoldan boshlamasin.
    """
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from manbalar import savol_tartibi
    nomlar = {r["id"]: r["nom"] for r in db.execute("SELECT id, nom "
                                                    "FROM manbalar")}

    def kalit(r):
        t = savol_tartibi(nomlar.get(r["manba_id"], ""), r["daraja"],
                          r["manba_bet"] or 0, r["manba_raqam"] or 0)
        return ((r["qism_mavzu"],) + t) if qism_bilan else t

    return sorted(rows, key=kalit)


def savol_bolagi(r, raqam: int | None = None) -> str:
    """Savol raqami, matni, chizmasi va 4 varianti -- yechimsiz.

    `raqam` berilsa o'sha ishlatiladi. Mavzu bo'yicha hujjatda
    savollar turli manbadan keladi va ularning manbadagi raqamlari
    to'qnashadi (DTM kinematika 1 ham, Ruziyev 1.8 dagi 1 ham «1»),
    shuning uchun hujjat ichida ketma-ket raqamlanadi.
    """
    b = r"\savolraq{%d} %s" % (raqam or r["manba_raqam"], r["matn"])
    try:
        tur = r["misol_turi_nomi"]
    except (IndexError, KeyError):
        tur = None
    if tur:
        # Excel dan XOM matn keladi: `%`, `_`, `Cᵥ`, `√`, `⇒` bo'lishi
        # mumkin. Xavfsizlantirmasa xelatex «Missing $ inserted» beradi
        # -- bir mavzu hujjatida 52 xato bo'lgan edi.
        sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
        from latex_matn import xavfsiz
        b = "\\misolturi{%s}\n%s" % (xavfsiz(tur), b)
    if r["shakl"]:
        b += "\n\\shakl{%s}" % r["shakl"]
    return b + variantlar(r["variant_a"], r["variant_b"],
                          r["variant_c"], r["variant_d"])


ISH_JOY_MM = 26          # savol ostidagi katakli joy balandligi


def _qism_nomlari() -> dict[str, dict]:
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from qism_mavzular import royxat
    return {q["id"]: q for q in royxat()}


def _manba_royxati(db, rows) -> str:
    """Hujjatdagi savollar qaysi to'plamlardan kelgan."""
    idlar = {r["manba_id"] for r in rows}
    nomlar = [db.execute("SELECT nom FROM manbalar WHERE id = ?",
                         (i,)).fetchone()[0] for i in sorted(idlar)]
    return ", ".join(nomlar)


def yechimsiz_tana(rows, sarlavha: str, manbalar: str = "") -> list[str]:
    """Yechimsiz hujjat: ikki savol yonma-yon, ostida ish joyi.

    Uch narsa muhim:
      * savollar QISM-MAVZU tartibida guruhlanadi va har guruh o'z
        sarlavhasi bilan boshlanadi -- mutaxassis qaysi savol qaysi
        qism-mavzuga tegishli ekanini ko'rib turadi;
      * har savol ostida katakli ish joyi bor -- o'quvchi shu yerda
        yechadi;
      * sarlavhada HAQIQIY manbalar ro'yxati turadi. Ilgari
        «DTM 2019 to'plami» deb qotirib yozilgan edi, holbuki
        savollar bir necha to'plamdan keladi.
    """
    nomlar = _qism_nomlari()
    tana = [r"\bolimsar{%s \textperiodcentered{} %d ta savol%s}"
            % (sarlavha, len(rows),
               (r" \textperiodcentered{} " + manbalar) if manbalar else "")]

    naz = nazariya_matnlari()
    raqam, oldingi = 0, None
    for r in rows:
        bosh = ""
        if r["qism_mavzu"] != oldingi:
            oldingi = r["qism_mavzu"]
            q = nomlar.get(oldingi)
            bosh = "\\qismsar{%s}\n" % (
                f"{q['id']} \\textperiodcentered{{}} {q['nom']}"
                if q else str(oldingi))
            # Nazariya savollardan OLDIN: o'quvchi ishlashdan avval
            # ta'rif va formulalarni ko'rib oladi.
            if oldingi in naz:
                bosh += "\\nazariyabloq{%s}\n" % naz[oldingi]
        raqam += 1
        tana.append("\\savolbet{%s%s}" % (bosh, savol_bolagi(r, raqam)))
    return tana


def nazariya_matnlari() -> dict[str, str]:
    """Tayyor nazariya bloklari: {qism_mavzu: LaTeX matn}.

    `nazariya` jadvali hali bo'lmasa yoki bo'sh bo'lsa -- bo'sh
    lug'at qaytadi va hujjat nazariyasiz teriladi.
    """
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    bor = db.execute("SELECT name FROM sqlite_master WHERE type='table' "
                     "AND name='nazariya'").fetchone()
    if not bor:
        return {}
    natija = {}
    for r in db.execute("SELECT qism_mavzu, matn, formulalar, xatolar "
                        "FROM nazariya WHERE holat = 'tayyor'"):
        bolaklar = [r["matn"]]
        if r["formulalar"]:
            bolaklar.append(r"\par\vspace{1mm}\textbf{Asosiy formulalar.} "
                            + r["formulalar"])
        if r["xatolar"]:
            bolaklar.append(r"\par\vspace{1mm}\textbf{Diqqat.} "
                            + r["xatolar"])
        natija[r["qism_mavzu"]] = "\n".join(bolaklar)
    return natija


def hujjat(bolim: str | None, nom: str, sarlavha: str,
           yechimsiz: bool = False, mavzu: int | None = None,
           qism: str | None = None) -> Path:
    """Savollarni tanlaydi: `bolim` (DTM kitobi) yoki `mavzu` (Excel).

    Ikki xil kesim kerak, chunki manbalar ikkita:
      * `--bolim` -- DTM 2019 kitobining bo'limi. Faqat o'sha kitob
        savollarini beradi, boshqa to'plamlardan kelganlar `bolim`
        siz bo'lgani uchun tushmaydi.
      * `--mavzu N` -- Milliy sertifikat dasturining N-mavzusi.
        MANBADAN QAT'I NAZAR shu mavzuning barcha savollarini oladi,
        qism-mavzu tartibida. Dastur tuzilmasi bo'yicha qo'llanma
        shu rejimda yasaladi.

    Ilgari tanlash bet oralig'i bilan edi -- bu xato manbai: kitobda
    bir varaqda oldingi bo'lim tugab keyingisi boshlanadi, ustiga
    `manba_bet` qiymatlari ham ishonchsiz.
    """
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    if qism is not None:
        rows = tartibla(db.execute(
            "SELECT s.*, t.nom AS misol_turi_nomi FROM savollar s "
            "LEFT JOIN misol_turlari t ON t.id = s.misol_turi_id "
            "WHERE s.qism_mavzu = ? AND s.holat = 'tayyor'",
            (qism,)).fetchall(), db)
        kim = f"{qism} qism-mavzusi"
    elif mavzu is not None:
        rows = tartibla(db.execute(
            "SELECT s.*, t.nom AS misol_turi_nomi FROM savollar s "
            "LEFT JOIN misol_turlari t ON t.id = s.misol_turi_id "
            "WHERE s.qism_mavzu LIKE ? AND s.holat = 'tayyor'",
            (f"{mavzu:02d}%",)).fetchall(), db, qism_bilan=True)
        kim = f"{mavzu}-mavzu"
    else:
        rows = db.execute(
            "SELECT * FROM savollar WHERE bolim = ? AND holat = 'tayyor' "
            "ORDER BY manba_raqam", (bolim,)).fetchall()
        kim = f"'{bolim}' bo'limi"
    if not rows:
        sys.exit(f"{kim}da tayyor savol yo'q")

    if yechimsiz:
        tana = yechimsiz_tana(rows, sarlavha, _manba_royxati(db, rows))
        return _ter(tana, rows, nom, sarlavha)

    tana = [r"\bolimsar{%s \textperiodcentered{} DTM 2019 to'plami "
            r"\textperiodcentered{} %d ta savol}" % (sarlavha, len(rows))]
    for i, r in enumerate(rows, 1):
        savol = savol_bolagi(r, i)

        # Oxirgi qadam faqat javobni takrorlasa ("Javob: B.") -- u
        # `\javob{}` da alohida bosiladi, ikki marta chiqmasin.
        qadamlar = [q for q in (r["yechim"] or "").split("\n") if q.strip()]
        qadamlar = [re.sub(r"\s*Javob\s*:\s*[A-D]\s*[.)]?\s*$", "", q)
                    for q in qadamlar]
        qadamlar = [q for q in qadamlar if q.strip()]
        yechim = ["\\yechimsar"]
        yechim += ["\\qadam{%s}" % q for q in qadamlar]
        yechim.append("\\javob{%s}" % r["javob"])
        # yechim ustuni orqasidagi katak: qadamlar soniga qarab
        balandlik = max(1.4, 0.62 * len(qadamlar) + 0.9)
        yechim.insert(0, "\\vspace{-1mm}\\makebox[0pt][l]{\\katak{9.4}{%.1f}}"
                      % balandlik)
        tana.append("\\juft{%s}{%s}" % (savol, "\n".join(yechim)))

    return _ter(tana, rows, nom, sarlavha)


def _ter(tana: list[str], rows, nom: str, sarlavha: str) -> Path:
    """Tayyor tanani TeX ga yozib, xelatex bilan teradi."""
    CHIQISH.mkdir(parents=True, exist_ok=True)
    tex = CHIQISH / f"{nom}.tex"
    tex.write_text(BOSH.replace("@@KOLONTITUL@@", sarlavha) + "\n".join(tana)
                   + "\n\\end{document}\n", encoding="utf-8")

    r = subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                       cwd=CHIQISH, capture_output=True)
    log = (CHIQISH / f"{nom}.log").read_text(encoding="utf-8", errors="replace")
    xatolar = re.findall(r"^! (.+)$", log, re.M)
    print(f"{len(rows)} savol, {sum(1 for x in rows if x['shakl'])} chizma")
    print(f"LaTeX xato: {len(xatolar)}")
    for x in xatolar[:5]:
        print(f"   {x}")
    pdf = CHIQISH / f"{nom}.pdf"
    if pdf.exists():
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                              text=True).stdout
        m = re.search(r"^Pages:\s+(\d+)", info, re.M)
        print(f"PDF: {pdf.relative_to(ILDIZ)} ({m.group(1) if m else '?'} bet)")
    for chiqindi in ("aux", "log", "out"):
        (CHIQISH / f"{nom}.{chiqindi}").unlink(missing_ok=True)
    return pdf


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bolim", default=None,
                   help="bo'lim kaliti, masalan kinematika, ozgarmas_tok")
    p.add_argument("--nom", default=None, help="chiqish fayli nomi")
    p.add_argument("--sarlavha", default=None)
    p.add_argument("--mavzu", type=int, default=None,
                   help="Excel mavzu raqami (1..22) -- barcha manbadan")
    p.add_argument("--qism", default=None,
                   help="qism-mavzu ID si (masalan 0107) -- eng mayda kesim")
    p.add_argument("--yechimsiz", action="store_true",
                   help="yechim ustunisiz -- ikki savol yonma-yon")
    a = p.parse_args()
    if not a.bolim and a.mavzu is None and a.qism is None:
        p.error("--bolim, --mavzu yoki --qism berilishi kerak")
    nom = (a.nom or a.qism or a.bolim
           or (f"mavzu{a.mavzu:02d}" if a.mavzu else "hujjat"))
    hujjat(a.bolim, nom, a.sarlavha or nom.capitalize(), a.yechimsiz,
           a.mavzu, a.qism)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
