# -*- coding: utf-8 -*-
"""MS-M-01 «Poydevor» — bitta to'liq kompilyatsiya bo'ladigan .tex fayl.

MANBA: `question_bank_v2.latex_body` — loyihada savollarning LaTeX manbai
shu maydonda saqlanadi (alohida .tex fayllar yo'q). Chizmalar ham shu
yerdagi `tikzpicture` kodidan olinadi, skrinshotdan EMAS — shuning uchun
watermark tabiiy ravishda yo'q.

Har topshiriq ustida `% id=... | manba` izohi turadi.
"""
import sqlite3, json, os, io, sys, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"d:\soxb\testyangiloyiha"
OUT = os.path.join(ROOT, "mocktestlar", "matematika", "ms-m-01-poydevor")

spec = importlib.util.spec_from_file_location("bm", os.path.join(HERE, "build_mock.py"))
bm = importlib.util.module_from_spec(spec)
# build_mock import qilinganda sys.stdout ni utf-8 ga o'raydi va o'z
# hisobotini bosadi. Uni QAYTA o'ramaymiz — aks holda eski o'ram GC ga
# tushib, buffer yopiladi.
spec.loader.exec_module(bm)

c = sqlite3.connect(bm.DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=1 ORDER BY slot_no")}


def q(qid):
    return c.execute("SELECT * FROM question_bank_v2 WHERE id=?", (qid,)).fetchone()


# ─────────────────────── Matn normallashtirish ───────────────────────
def uz(t):
    """5-shart: apostrof bir xil, birliklar o'zbekcha, markdown qoldiqsiz."""
    # STEM_FIX matnlari markdown quvuri uchun yozilgan va `**qalin**`
    # ko'rinishida bo'lishi mumkin \u2014 LaTeX da bu YULDUZCHA bo'lib chop
    # etiladi (22 va 29-topshiriqlarda shunday bo'lgan edi).
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t, flags=re.S)
    t = t.replace("\u2018", "'").replace("\u2019", "'")
    t = t.replace("\u02bb", "'").replace("\u02bc", "'").replace("`", "'")
    # cm -> sm (faqat birlik sifatida, matematik ifoda ichida emas)
    t = re.sub(r"\bcm\b", "sm", t)
    t = t.replace(r"\text{cm}", r"\text{sm}")
    return t


def stem_of(row, slot):
    """Bazadagi latex_body dan shart matni (variantlar va tikz'siz)."""
    if slot in bm.STEM_FIX:
        return uz(bm.STEM_FIX[slot])
    t = row["latex_body"]
    i = t.find("\\begin{tabular}")
    if i > 0:
        t = t[:i]
    t = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)
    t = re.sub(r"\\(par|medskip|noindent|quad|qquad)\b", " ", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = uz(t.strip())
    for old, new in TEXT_PATCH.get(slot, []):
        t = t.replace(old, new)
    return t


# ─────────────────────── Chizmalar (bazadagi TikZ) ───────────────────
FIG_SLOTS = {26: 6964, 27: 8548, 38: 13997, 39: 12025, 41: 20577, 45: 14520}

# 3-shart bo'yicha yorliq joyi tuzatiladigan chizmalar.
# Geometriya O'ZGARMAYDI — faqat yozuv o'rni.
FIG_PATCH = {
    # «12» DE kesmasining o'rtasida emas, BC ga yaqin edi -> qaysi kesmaga
    # tegishli ekani noaniq (foydalanuvchi aynan shuni ko'rsatdi).
    # 26: bazadagi chizma SHARTGA ZID edi —
    #   (a) shartda $AB \parallel DE$, lekin AB qiyaligi 3,2/5,2 = 0,615,
    #       DE niki esa 1,6/1,55 = 1,032 (14 gradus farq, ko'z bilan seziladi);
    #   (b) masshtab javobga qarshi: CD/CA chizmada 3/8 = 0,375, holbuki
    #       javob x = 15 bo'lgani uchun 15/20 = 0,75 bo'lishi kerak — o'lchab
    #       yechmoqchi bo'lgan o'quvchi noto'g'ri javobga boradi.
    # D va E qayta hisoblandi: D=(2,0) -> CD/CA = 6/8 = 0,75;
    # E = C + 0,75(B-C) = (5,9; 2,4) -> DE qiyaligi 2,4/3,9 = 0,615 = AB.
    26: [(r"\coordinate (D) at (5,0);", r"\coordinate (D) at (2,0);"),
         (r"\coordinate (E) at (6.55,1.6);", r"\coordinate (E) at (5.9,2.4);"),
         (r"\draw[thick] (D)--(E);",
          r"\draw[thick] (D)--(E) node[midway,above left,inner sep=2.5pt]"
          r" {$12$};"),
         (r"\node at (5.4,1.5) {$12$};", r""),
         # `x` yozuvi DC ning yangi o'rtasiga
         (r"\node[below] at (6.5,0) {$x$};", r"\node[below] at (5,0) {$x$};")],
    # 27: yozuvlar \scriptsize edi — boshqa chizmalardan kichik.
    27: [(r"\node[left] at (0,1.5) {\scriptsize $3$};",
          r"\node[left] at (0,1.5) {$3$};"),
         (r"\node[below] at (2,0) {\scriptsize $4$};",
          r"\node[below] at (2,0) {$4$};"),
         (r"\node[above right] at (2,1.5) {\scriptsize $x$};",
          r"\node[above right] at (2,1.5) {$x$};")],
    # 38 va 39: funksiya nomi koordinata to'ri / egri chiziq ustida edi.
    # Chizma ICHIDA hech qanday joy yetarli emas — matn kengligi chizma
    # birligiga nisbatan katta (38 da 1 birlik = 5 mm), shuning uchun har
    # qanday ichki joylashuv `y` o'qi belgilarini yopadi.
    # Yechim: yozuv grafik maydonidan TASHQARIGA, ustiga chiqariladi.
    38: [(r"\node[font=\footnotesize] at (-1.6,2.4) {$y=f(x)$};",
          r"\node[font=\footnotesize] at (2.6,4.4) {$y=f(x)$};")],
    # 39 da scale=0.55 — 1 birlik atigi 5,5 mm, shuning uchun yozuv ~3,3
    # birlik keng. x=1,8 da u `y` o'qi yorlig'iga tegib ketardi («yy=f'(x)»).
    39: [(r"\node[right] at (1.0,2.6) {\scriptsize $y=f'(x)$};",
          r"\node[font=\footnotesize] at (3.0,3.2) {$y=f'(x)$};")],
}

# 5-shart: belgilash izchilligi. Bazada shartda `IE\perp AB`, keyin `EI=x`
# deb yozilgan — ikki xil o'qiladi. BAZADA HAM TUZATILISHI KERAK.
TEXT_PATCH = {
    25: [("EI = x", "IE = x"), ("$EI$", "$IE$"), ("EI=x", "IE=x")],
}


def tikz_of(slot):
    lb = q(FIG_SLOTS[slot])["latex_body"]
    m = re.search(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", lb, re.S)
    if not m:
        raise SystemExit(f"slot {slot}: bazada tikz yo'q")
    code = m.group(0)
    for old, new in FIG_PATCH.get(slot, []):
        if old not in code:
            raise SystemExit(f"slot {slot}: tuzatiladigan qator topilmadi:\n{old}")
        code = code.replace(old, new)
    return code


def fig_block(slot):
    if slot not in FIG_SLOTS:
        return ""
    # 6-shart: chizmalar 5-6 sm balandlikda. `max height` FAQAT kichraytiradi —
    # bazadagi tikz'lar tabiiy holda 2,5-3 sm, shuning uchun `height=` bilan
    # aniq o'lchamga keltiriladi, eni esa chegaralanadi.
    return ("\n\\begin{center}\n"
            "\\adjustbox{height=5cm,keepaspectratio,max width=0.80\\linewidth}{%\n"
            + tikz_of(slot) + "\n}\n\\end{center}\n")


# ─────────────────────────── Preambula ───────────────────────────────
PRE = r"""% !TEX program = xelatex
% =====================================================================
%  MS-M-01 «Poydevor» — Milliy Sertifikat, matematika
%  Manba: question_bank_v2.latex_body (savol ID lari izohlarda)
%  Kompilyatsiya: xelatex ms-m-01-poydevor.tex  (ikki marta)
% =====================================================================
\documentclass[12pt,a4paper]{article}
\usepackage[top=22mm,bottom=20mm,left=22mm,right=22mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,angles,quotes,arrows.meta}
\usepackage{adjustbox}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{needspace}
\usepackage{array}
\usepackage{newunicodechar}

%  Yagona shrift oilasi — matn ham, matematika ham Latin Modern.
\setmainfont{Latin Modern Roman}
\setlength{\parindent}{0pt}
\linespread{1.10}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000

%  xelatex YO'Q glifni jimgina tashlab ketadi — xaritasiz belgilar yo'qoladi.
\newunicodechar{α}{\ensuremath{\alpha}}\newunicodechar{β}{\ensuremath{\beta}}
\newunicodechar{γ}{\ensuremath{\gamma}}\newunicodechar{Δ}{\ensuremath{\Delta}}
\newunicodechar{ε}{\ensuremath{\varepsilon}}\newunicodechar{θ}{\ensuremath{\theta}}
\newunicodechar{λ}{\ensuremath{\lambda}}\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{φ}{\ensuremath{\varphi}}
\newunicodechar{ω}{\ensuremath{\omega}}\newunicodechar{Ω}{\ensuremath{\Omega}}
\newunicodechar{∙}{\ensuremath{\cdot}}\newunicodechar{⋅}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≤}{\ensuremath{\leq}}\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{∞}{\ensuremath{\infty}}\newunicodechar{ℓ}{\ensuremath{\ell}}
\newunicodechar{°}{\ensuremath{^\circ}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{√}{\ensuremath{\surd}}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[C]{\itshape Matematika fanidan namunaviy test topshiriqlari}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.8pt}

%  Ball yozuvi: monospace EMAS, asosiy shrift, qalin, o'ng chetda.
\newcommand{\ball}[1]{{\bfseries[#1]}}
\newcommand{\topshiriq}[2]{%
  \Needspace*{9\baselineskip}%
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

\begin{document}
"""

TITUL = r"""
\thispagestyle{empty}
\begin{center}
  {\Large\bfseries MATEMATIKA}\\[2mm]
  {\large Milliy sertifikat --- namunaviy test varianti}\\[4mm]
  {\large\bfseries MS-M-01 ``Poydevor''}
\end{center}

\vspace{6mm}
\noindent\begin{tabular}{@{}p{0.45\linewidth}p{0.45\linewidth}@{}}
\textbf{Topshiriqlar soni:} 45 ta & \textbf{Ajratilgan vaqt:} 150 daqiqa\\[1.2ex]
\textbf{Jami ball:} 100 & \textbf{Qiyinlik darajasi:} sodda\\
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
L = [PRE, TITUL]
manba, jami = [], 0.0

L.append(r"\section*{I qism. Yopiq test topshiriqlari (Y-1)}" + "\n")
for n in range(1, 33):
    row = q(bm.Y1[n])
    ball = slots[n]["ball"].replace(".", ",")
    jami += float(slots[n]["ball"])
    o = json.loads(row["options_json"])
    src = f"{row['source_pdf']}, {row['source_page']}-bet"
    if row["source_number"]:
        src += f", №{row['source_number']}"
    manba.append((n, row["id"], row["answer_key"], src,
                  "shart tuzatilgan" if n in bm.STEM_FIX else ""))
    L.append(f"\n% ---- {n}-topshiriq | baza id={row['id']} | {src}"
             + (" | SHART TUZATILGAN" if n in bm.STEM_FIX else "") + "\n")
    L.append(f"\\topshiriq{{{n}}}{{{ball} ball}}")
    L.append(stem_of(row, n))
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
L.append(f"% ---- 33-35 | baza id={bm.Y2_SRC} (bitta jism, uchta kattalik)\n"
         "% DIQQAT: uchta band va A-F hovuzi bazada tayyor holda YO'Q,\n"
         "%         ular shu savolning yechimidan chiqarilgan.\n")
qlist = "\n".join(f"\\topshiriqY{{{n}}}{{2,2 ball}}\\textbf{{{uz(bm.Y2[n][0])}}}"
                  for n in (33, 34, 35))
pool = r"\\[1.6ex] ".join(f"{chr(65+i)})~{v}" for i, v in enumerate(bm.Y2_POOL))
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
    qid, intro, qa, aa, qb, ab = bm.O[n]
    row = q(qid)
    jami += 3.2
    src = f"{row['source_pdf']}, {row['source_page']}-bet"
    if row["source_number"]:
        src += f", №{row['source_number']}"
    manba.append((n, qid, f"a) {aa}; b) {ab}", src, "a)/b) bandlarga bo'lingan"))
    need = 20 if n in FIG_SLOTS else 11
    L.append(f"\n% ---- {n}-topshiriq | baza id={qid} | {src}\n"
             "% DIQQAT: a)/b) bandlari bazada tayyor holda YO'Q,\n"
             "%         manba savoli va uning yechimidan chiqarilgan.\n")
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
keys = [(n, q(bm.Y1[n])["answer_key"]) for n in range(1, 33)]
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
    _, _, _, aa, _, ab = bm.O[n]
    L.append(f"{n} & {uz(aa)} & {uz(ab)}" + r"\\ \hline")
L.append(r"\end{tabular}" + "\n")

L.append("\n\\vspace{6mm}\n\\noindent\\textbf{Ballar hisobi.} "
         f"Y-1: $10\\times1{{,}}3+22\\times2{{,}}2=61{{,}}4$;\\quad "
         f"Y-2: $3\\times2{{,}}2=6{{,}}6$;\\quad "
         f"O: $10\\times(1{{,}}5+1{{,}}7)=32{{,}}0$.\\\\ "
         f"\\textbf{{Jami: }}$61{{,}}4+6{{,}}6+32{{,}}0=\\mathbf{{100{{,}}0}}$ ball.\n")
L.append("\n\\end{document}\n")

os.makedirs(OUT, exist_ok=True)
tex = os.path.join(OUT, "ms-m-01-poydevor.tex")
io.open(tex, "w", encoding="utf-8").write("\n".join(L))

print(f"yozildi: {tex}")
print(f"ball yig'indisi (hisoblab): {jami:.1f}")
print(f"topshiriqlar: {len(manba)} (Y-1 32 + O 10) + Y-2 3 = {len(manba)+3}")
json.dump(manba, io.open(os.path.join(HERE, "manba_matematika.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
