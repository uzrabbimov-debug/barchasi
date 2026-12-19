# -*- coding: utf-8 -*-
"""MS-F-02 «Zirva» — bitta to'liq kompilyatsiya bo'ladigan .tex fayl.

MANBA: `question_bank_v2.latex_body` (subject_id=4). Chizmalar shu yerdagi
`\\shakl{...}` ichidagi TikZ kodidan olinadi — skrinshotdan EMAS, shuning
uchun watermark yo'q.

Fizika chizmalari maxsus makroslarni talab qiladi (`\\fzyer`, `\\strob`,
`\\fzdevor`, `\\fzprujina`, `kul` rangi, `circuitikz`) — ular
`materials/tikz/{umumiy,asosiy,fizika}.tex` dan preambulaga JOYLANADI,
shunda fayl o'z-o'zicha kompilyatsiya bo'ladi.
"""
import sqlite3, json, os, io, sys, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"d:\soxb\testyangiloyiha"
OUT = os.path.join(ROOT, "mocktestlar", "fizika", "ms-f-02-zirva")

spec = importlib.util.spec_from_file_location(
    "bmf", os.path.join(HERE, "build_mock_f02.py"))
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)          # sys.stdout ni utf-8 ga o'raydi

c = sqlite3.connect(bm.DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=4 ORDER BY slot_no")}


def q(qid):
    return c.execute("SELECT * FROM question_bank_v2 WHERE id=?", (qid,)).fetchone()


# ─────────────────────── Matn normallashtirish ───────────────────────
def uz(t):
    """5-shart: markdown qoldiqsiz, apostrof bir xil, birliklar o'zbekcha."""
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t, flags=re.S)
    # Bazada apostrof o'rnida bir necha xil belgi ishlatilgan.
    # `\u201f` Latin Modern da YO'Q va xelatex uni JIMGINA
    # tashlab ketardi («to\u201fldirilgan» -> «toldirilgan»).
    t = t.replace("\u03d1", "v").replace("\u03c5", "v")  # theta/upsilon
    t = t.replace("m/\u0441", "m/s")   # kirillcha «s»
    t = re.sub(r"\bm/c\b", "m/s", t)   # lotincha «c» bilan
    t = t.replace("\\upsilon", "v").replace("\\vartheta", "v")   # makro shakli
    for _q in ("\u2018", "\u2019", "\u02bb", "\u02bc",
               "\u201b", "\u201f", "\u2032", "\u00b4"):
        t = t.replace(_q, "'")
    t = re.sub(r"\bcm\b", "sm", t)
    t = re.sub(r"\bcm\$\^\{2\}\$", "sm$^{2}$", t)
    # Kasrda nuqta emas, vergul (butun hujjatda vergul ishlatilgan)
    t = re.sub(r"(?<=\d)\.(?=\d)", "{,}", t)
    return math_xavfsiz(t)


_MATHSEG = re.compile(r"(\$\$.*?\$\$|\$[^$]*\$)", re.S)


def math_xavfsiz(t):
    """Matn bo'lagidagi `^` va `_` ni matematik muhitga o'raydi.

    Bazada variant va shart matnlarida `μ_{1}=μ_{2}=μ_{3}` kabi yozuvlar
    bor — `_` matematik muhitdan TASHQARIDA turadi va xelatex
    «Missing $ inserted» bilan yiqiladi. Bu murakkab darajada ayniqsa
    ko'p uchraydi (indeksli belgilashlar zichroq).
    """
    # BITTA o'tish: aks holda birinchi qoida `$μ_{1}$` yasaydi, keyingisi
    # esa uni QAYTA o'rab `$μ$_{1}$$` qilib qo'yadi.
    ATOM = r"[A-Za-zͰ-Ͽ0-9]+"
    parts = _MATHSEG.split(t)
    for i in range(0, len(parts), 2):          # juft indekslar — matn
        parts[i] = re.sub(ATOM + r"[_^]\{[^}]*\}",
                          lambda m: "$" + m.group(0) + "$", parts[i])
    return "".join(parts)


# ─────────────────────── Matn tuzatishlari (ekspert) ─────────────────
# Shart matni bazadan olinadi, quyidagilar faqat TERISH tuzatishlari.
TEXT_PATCH = {}

# Variant matnini tuzatish (qiymat o'zgarmaydi, faqat terish)
OPT_TEXT = {}


# ─────────────────────── Chizmalar (bazadagi TikZ) ───────────────────
def shakl_ichi(t):
    """\\shakl{...} ning ICHKI mazmuni (ichma-ich qavslar bilan)."""
    tag = "\\shakl{"
    j = t.find(tag)
    if j < 0:
        return None
    k = j + len(tag)
    depth, start = 1, k
    while k < len(t) and depth:
        if t[k] == "{":
            depth += 1
        elif t[k] == "}":
            depth -= 1
        k += 1
    return t[start:k - 1]


# 3-shart bo'yicha chizma tuzatishlari. Geometriya O'ZGARMAYDI —
# faqat yozuv o'rni, to'r chegarasi va tugun belgilari.
FIG_PATCH = {}

# ─────────────────────── Javob taqsimotini muvozanatlash ─────────────
# Bazadagi tanlov C ga qiyshaygan edi: A=8 B=5 C=12 D=7, qolaversa
# 1-2-3-4 topshiriqlarning HAMMASI C. Test-taktik o'quvchi faqat C
# belgilab 37,5% olardi.
# SAVOL VA TO'G'RI JAVOB O'ZGARMAYDI — faqat variantlar o'rni almashadi.
PERM = bm.PERM   # BITTA manba: build_mock_f02.py


def perm_apply(o, kalit, slot):
    """Ikki variantni almashtiradi va kalitni mos ravishda yangilaydi."""
    if slot not in PERM:
        return o, kalit
    a, b = PERM[slot]
    o = dict(o)
    o[a], o[b] = o[b], o[a]
    if kalit == a:
        kalit = b
    elif kalit == b:
        kalit = a
    return o, kalit


def tikz_of(slot, qid):
    inner = shakl_ichi(q(qid)["latex_body"])
    if not inner:
        raise SystemExit(f"slot {slot}: \\shakl topilmadi (id={qid})")
    # Ba'zi savollarda (16 — circuitikz zanjiri) `\shakl` ichida yana
    # `\begin{center}` bor. `\adjustbox` argumenti QUTI kutadi, `center`
    # esa vertikal rejim yaratadi -> «Missing \endgroup». O'ramni olamiz.
    inner = re.sub(r"^\s*\\begin\{center\}(.*)\\end\{center\}\s*$", r"\1",
                   inner, flags=re.S)
    for old, new in FIG_PATCH.get(slot, []):
        if old not in inner:
            raise SystemExit(f"slot {slot}: tuzatiladigan qator topilmadi:\n{old}")
        inner = inner.replace(old, new)
    # Tezlik belgisi chizmada ham shart matnidagidek bo'lsin. Chizma
    # mazmuni `uz()` dan O'TMAYDI, shuning uchun almashtirish shu yerda
    # takrorlanadi (5-topshiriqning bosqichlar chizmasida `\upsilon`
    # qolib ketgan edi, matnda esa `v` turardi).
    inner = inner.replace("\\upsilon", "v").replace("\\vartheta", "v")
    return inner.strip()


def fig_block(slot):
    qid = bm.Y1.get(slot) or bm.O.get(slot)
    if slot not in CROP or qid is None:
        return ""
    return ("\n\\begin{center}\n"
            "\\adjustbox{height=5cm,keepaspectratio,max width=0.80\\linewidth}{%\n"
            + tikz_of(slot, qid) + "\n}\n\\end{center}\n")


# Chizmali slotlar BAZADAN aniqlanadi (nomzod ro'yxatidan emas —
# savol almashtirilganda nomzod eskirib qoladi).
CROP = set()
for _n in list(range(1, 33)) + list(range(36, 46)):
    _qid = bm.Y1.get(_n) or bm.O.get(_n)
    _fk = c.execute("SELECT figure_kind FROM question_bank_v2 WHERE id=?",
                    (_qid,)).fetchone()[0]
    if _fk and _fk != "none":
        CROP.add(_n)


def kutubxona(nom):
    p = os.path.join(ROOT, "materials", "tikz", nom)
    return io.open(p, encoding="utf-8").read()


# ─────────────────────────── Preambula ───────────────────────────────
PRE = r"""% !TEX program = xelatex
% =====================================================================
%  MS-F-02 «Zirva» — Milliy Sertifikat, fizika
%  Manba: question_bank_v2.latex_body, subject_id=4 (ID lar izohlarda)
%  Kompilyatsiya: xelatex ms-f-02-zirva.tex   (ikki marta)
%
%  DIQQAT: fizika uchun rasmiy spetsifikatsiya hujjati YO'Q — tuzilma
%  11 ta amaldagi mockdan chiqarilgan (docs/mocktest/Mocktest-fizika.md §0).
% =====================================================================
\documentclass[12pt,a4paper]{article}
\usepackage[top=22mm,bottom=20mm,left=22mm,right=22mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,angles,quotes,patterns,arrows.meta,decorations.pathmorphing}
\usepackage{circuitikz}
\usepackage{adjustbox}
\usepackage{enumitem}
\usepackage{fancyhdr}
\setlength{\headheight}{14.5pt}
\usepackage{needspace}
\usepackage{array}
\usepackage{newunicodechar}

\setmainfont{Latin Modern Roman}
\setlength{\parindent}{0pt}
\linespread{1.10}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000

%  xelatex YO'Q glifni JIMGINA tashlab ketadi — fizikada yunon harflari
%  matnda ham ko'p uchraydi, shuning uchun xarita to'liq.
\newunicodechar{α}{\ensuremath{\alpha}}\newunicodechar{β}{\ensuremath{\beta}}
\newunicodechar{γ}{\ensuremath{\gamma}}\newunicodechar{δ}{\ensuremath{\delta}}
\newunicodechar{Δ}{\ensuremath{\Delta}}\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{η}{\ensuremath{\eta}}\newunicodechar{θ}{\ensuremath{\theta}}
\newunicodechar{λ}{\ensuremath{\lambda}}\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{ξ}{\ensuremath{\xi}}
\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}
\newunicodechar{φ}{\ensuremath{\varphi}}\newunicodechar{χ}{\ensuremath{\chi}}
\newunicodechar{ψ}{\ensuremath{\psi}}\newunicodechar{ω}{\ensuremath{\omega}}
\newunicodechar{Ω}{\ensuremath{\Omega}}\newunicodechar{Σ}{\ensuremath{\Sigma}}
\newunicodechar{Φ}{\ensuremath{\Phi}}\newunicodechar{Π}{\ensuremath{\Pi}}
\newunicodechar{Θ}{\ensuremath{\Theta}}\newunicodechar{Λ}{\ensuremath{\Lambda}}
\newunicodechar{ϑ}{\ensuremath{\vartheta}}
%  DIQQAT: bazada TEZLIK ikki xil belgi bilan yozilgan — 7-topshiriq
%  shartida `ϑ` (U+03D1), variantlarida esa `υ` (U+03C5). Latin Modern da
%  Yunon harflari xaritasi. Tezlik belgisi (vartheta/upsilon)
%  endi butun hujjatda `v` ga keltirilgan — matnda ham,
%  chizmalarda ham (2-aylanish tuzatishi).
%  ga bog'laymiz — glif ham tiklanadi, belgilash ham izchil bo'ladi.
\newunicodechar{υ}{\ensuremath{\vartheta}}
\newunicodechar{∙}{\ensuremath{\cdot}}\newunicodechar{⋅}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≤}{\ensuremath{\leq}}\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{∞}{\ensuremath{\infty}}\newunicodechar{ℓ}{\ensuremath{\ell}}
\newunicodechar{°}{\ensuremath{^\circ}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{→}{\ensuremath{\rightarrow}}\newunicodechar{√}{\ensuremath{\surd}}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[C]{\itshape Fizika fanidan namunaviy test topshiriqlari}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.8pt}

%  Ball yozuvi: monospace EMAS, asosiy shrift, qalin, o'ng chetda.
\newcommand{\ball}[1]{{\bfseries[#1]}}
\newcommand{\topshiriq}[2]{%
  \Needspace*{12\baselineskip}%
  \vspace{5mm}\noindent\textbf{#1.}\hfill\ball{#2}\par\vspace{1.5mm}}
\newcommand{\topshiriqY}[2]{%
  \par\vspace{3.5mm}\noindent\textbf{#1.}\hfill\ball{#2}\par\nobreak
  \vspace{1mm}\noindent}
\newcommand{\javobchiziq}[1]{%
  \par\vspace{1mm}\hspace{5mm}\emph{Javob}: #1)~\rule{55mm}{0.5pt}\par}
\newcommand{\diqqat}{%
  \par\vspace{1.5mm}\hspace{5mm}\textbf{Diqqat!} Javoblaringizni javoblar
  varaqasiga ko'chirib yozing.\par}

%  Variantlar barcha topshiriqda BIR XIL: vertikal A) B) C) D)
\newenvironment{variantlar}
  {\begin{list}{}{\setlength{\leftmargin}{9mm}\setlength{\itemsep}{1.1ex}
   \setlength{\topsep}{1.2mm}\setlength{\parsep}{0pt}}}
  {\end{list}}
\newcommand{\vv}[2]{\item[#1)]~#2}

% =====================================================================
%  FIZIKA CHIZMA KUTUBXONALARI
%  Manba: materials/tikz/{umumiy,asosiy,fizika}.tex — fayl o'z-o'zicha
%  kompilyatsiya bo'lishi uchun shu yerga JOYLANDI (tartib muhim).
% =====================================================================
"""

DOC = r"""
\begin{document}
"""

TITUL = r"""
\thispagestyle{empty}
\begin{center}
  {\Large\bfseries FIZIKA}\\[2mm]
  {\large Milliy sertifikat --- namunaviy test varianti}\\[4mm]
  {\large\bfseries MS-F-02 ``Zirva''}
\end{center}

\vspace{6mm}
\noindent\begin{tabular}{@{}p{0.45\linewidth}p{0.45\linewidth}@{}}
\textbf{Topshiriqlar soni:} 45 ta & \textbf{Ajratilgan vaqt:} 150 daqiqa\\[1.2ex]
\textbf{Jami ball:} 100 & \textbf{Qiyinlik darajasi:} murakkab\\
\end{tabular}

\vspace{6mm}
\noindent\textbf{YO'RIQNOMA}
\begin{list}{$\bullet$}{\setlength{\leftmargin}{7mm}\setlength{\itemsep}{0.5ex}}
\item Test uch qismdan iborat:\\
      \textbf{1--32} --- bitta to'g'ri javobli yopiq topshiriqlar (Y-1);\\
      \textbf{33--35} --- moslashtirishni talab qiladigan topshiriqlar (Y-2);\\
      \textbf{36--45} --- qisqa javobli ochiq topshiriqlar (O), har biri
      \textbf{a)} va \textbf{b)} bandlardan iborat.
\item Har topshiriqning bali uning o'ng tomonida qavs ichida ko'rsatilgan.
\item Barcha hisob-kitob SI birliklarida bajariladi; javob birligi savolda
      qavs ichida ko'rsatilgan.
\item \textbf{1--35} topshiriqlar javobini javoblar varaqasidagi mos katakni
      belgilash bilan bildiring.
\item \textbf{36--45} topshiriqlarda javobni ajratilgan chiziqqa yozing va
      \emph{albatta} javoblar varaqasiga ko'chiring. Faqat varaqadagi javob
      baholanadi.
\item Hisob-kitob uchun qoralama beriladi; qoralamadagi yozuvlar baholanmaydi.
\end{list}

\vspace{4mm}
\begin{center}\rule{0.5\linewidth}{0.4pt}\end{center}
\newpage
"""


# ─────────────────────────── Hujjat qurish ──────────────────────────
L = [PRE]
for nom in ("umumiy.tex", "asosiy.tex", "fizika.tex"):
    L.append(f"\n% ---------- materials/tikz/{nom} ----------\n")
    L.append(kutubxona(nom))
L.append(DOC)
L.append(TITUL)

manba, jami = [], 0.0

L.append(r"\section*{I qism. Yopiq test topshiriqlari (Y-1)}" + "\n")
for n in range(1, 33):
    row = q(bm.Y1[n])
    ball = slots[n]["ball"].replace(".", ",")
    jami += float(slots[n]["ball"])
    o = bm.opts_of(row, n)
    for k, v in OPT_TEXT.get(n, {}).items():
        o[k] = v
    kalit = row["answer_key"]
    o, kalit = perm_apply(o, kalit, n)
    src = f"{os.path.basename(row['source_pdf'] or '')}, {row['source_page']}-bet"
    if row["source_number"]:
        src += f", №{row['source_number']}"
    izoh = []
    if n in bm.STEM_FIX:
        izoh.append("SHART TUZATILGAN")
    if n in bm.OPT_FIX:
        izoh.append("VARIANTLAR TUZATILGAN")
    manba.append((n, row["id"], kalit, src, "; ".join(izoh)))
    L.append(f"\n% ---- {n}-topshiriq | baza id={row['id']} | {src}"
             + (" | " + "; ".join(izoh) if izoh else "") + "\n")
    # Chizmali savolda chizma + 4 variant makrosdagi standart
    # joyga sig'maydi — variantlar keyingi betga ajralib
    # tushardi. Shuning uchun oldindan kengroq joy so'raladi.
    if n in CROP:
        L.append(r"\Needspace*{22\baselineskip}")
    L.append(f"\\topshiriq{{{n}}}{{{ball} ball}}")
    stem = uz(bm.stem_mcq(row, n))
    for a, b in TEXT_PATCH.get(n, []):
        stem = stem.replace(a, b)
    L.append(stem)
    L.append(fig_block(n))
    L.append(r"\begin{variantlar}")
    for k in "ABCD":
        L.append(f"  \\vv{{{k}}}{{{uz(str(o[k]))}}}")
    L.append(r"\end{variantlar}")

# ── Y-2 ──
src2 = q(bm.Y2_SRC)
jami += 3 * 2.2
L.append("\n\\vspace{6mm}\n"
         r"\section*{II qism. Moslashtirish topshiriqlari (Y-2)}" + "\n")
L.append(f"% ---- 33-35 | baza id={bm.Y2_SRC} (bitta tebranish, uchta kattalik)\n"
         "% DIQQAT: uchta band va A-F hovuzi bazada tayyor holda YO'Q,\n"
         "%         ular shu savoldan va uning yechimidan chiqarilgan.\n")
qlist = "\n".join(f"\\topshiriqY{{{n}}}{{2,2 ball}}\\textbf{{{uz(bm.Y2[n][0])}}}"
                  for n in (33, 34, 35))
pool = r"\\[1.6ex] ".join(f"{chr(65+i)})~{uz(v)}"
                          for i, v in enumerate(bm.Y2_POOL))
L.append(r"\noindent\fbox{\begin{minipage}{\dimexpr\linewidth-2\fboxsep-2\fboxrule}"
         "\n" + r"\begin{minipage}[t]{0.74\linewidth}" + "\n"
         r"\textbf{Topshiriqlar (33--35) va javob variant (A--F) larini o'zaro"
         r" moslashtiring.}\par\vspace{2mm}" + "\n" + uz(bm.Y2_INTRO) + "\n"
         + qlist + "\n" + r"\end{minipage}\hfill"
         + r"\begin{minipage}[t]{0.21\linewidth}\vspace{0pt}" + "\n"
         + pool + "\n" + r"\end{minipage}" + "\n" + r"\end{minipage}}" + "\n")

# ── O ──
L.append("\n\\vspace{6mm}\n"
         r"\section*{III qism. Ochiq test topshiriqlari (O)}" + "\n")
for n in range(36, 46):
    row = q(bm.O[n])
    intro, qa, qb, ka, kb = bm.split_open(row, n)
    jami += 3.2
    src = f"{os.path.basename(row['source_pdf'] or '')}, {row['source_page']}-bet"
    if row["source_number"]:
        src += f", №{row['source_number']}"
    izoh = "SAVOL QAYTA YOZILGAN" if n in bm.OPEN_FIX else "a)/b) bazadan"
    manba.append((n, row["id"], f"a) {ka}; b) {kb}", src, izoh))
    L.append(f"\n% ---- {n}-topshiriq | baza id={row['id']} | {src} | {izoh}\n")
    need = 20 if n in CROP else 11
    L.append(f"\\Needspace*{{{need}\\baselineskip}}"
             f"\\vspace{{5mm}}\\noindent\\textbf{{{n}.}}~{uz(intro)}\\par")
    L.append(fig_block(n))
    L.append(r"\vspace{1.5mm}\hfill\ball{1,5 ball}\par")
    L.append(r"\hspace{5mm}\textbf{a)} " + uz(qa) + r"\par")
    L.append(r"\javobchiziq{a}")
    L.append(r"\vspace{1.5mm}\hfill\ball{1,7 ball}\par")
    L.append(r"\hspace{5mm}\textbf{b)} " + uz(qb) + r"\par")
    L.append(r"\javobchiziq{b}")
    L.append(r"\diqqat")

# ── Javoblar kaliti ──
keys = []
for n in range(1, 33):
    _row = q(bm.Y1[n])
    _o = bm.opts_of(_row, n)
    for k, v in OPT_TEXT.get(n, {}).items():
        _o[k] = v
    _o, _k = perm_apply(_o, _row["answer_key"], n)
    keys.append((n, _k))
keys += [(n, bm.Y2[n][1]) for n in (33, 34, 35)]
L.append("\n\\newpage\n" + r"\section*{JAVOBLAR KALITI}" + "\n")
L.append(r"\noindent\renewcommand{\arraystretch}{1.3}" + "\n")
for chunk in (keys[:18], keys[18:35]):
    L.append(r"\noindent\begin{tabular}{|" + "c|" * len(chunk) + "}\\hline")
    L.append(" & ".join(f"\\textbf{{{n}}}" for n, _ in chunk) + r"\\ \hline")
    L.append(" & ".join(k for _, k in chunk) + r"\\ \hline")
    L.append(r"\end{tabular}\par\vspace{4mm}" + "\n")

L.append(r"\vspace{3mm}\noindent\textbf{Ochiq topshiriqlar (36--45):}"
         r"\par\vspace{2mm}" + "\n")
L.append(r"\noindent\begin{tabular}{|c|l|l|}\hline"
         r"\textbf{№} & \textbf{a)} & \textbf{b)}\\ \hline")
for n in range(36, 46):
    _, _, _, ka, kb = bm.split_open(q(bm.O[n]), n)
    L.append(f"{n} & {uz(ka)} & {uz(kb)}" + r"\\ \hline")
L.append(r"\end{tabular}" + "\n")

L.append("\n\\vspace{6mm}\n\\noindent\\textbf{Ballar hisobi.} "
         r"Y-1: $10\times1{,}3+22\times2{,}2=61{,}4$;\quad "
         r"Y-2: $3\times2{,}2=6{,}6$;\quad "
         r"O: $10\times(1{,}5+1{,}7)=32{,}0$.\\ "
         r"\textbf{Jami: }$61{,}4+6{,}6+32{,}0=\mathbf{100{,}0}$ ball." + "\n")
L.append("\n\\end{document}\n")

os.makedirs(OUT, exist_ok=True)
tex = os.path.join(OUT, "ms-f-02-zirva.tex")
io.open(tex, "w", encoding="utf-8").write("\n".join(L))

print(f"\nyozildi: {tex}")
print(f"ball yig'indisi (hisoblab): {jami:.1f}")
print(f"chizmali slotlar: {sorted(CROP)}")
json.dump(manba, io.open(os.path.join(HERE, "manba_f02.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
