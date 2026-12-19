# -*- coding: utf-8 -*-
"""MS-M-02 «Cho'qqi» — bitta to'liq kompilyatsiya bo'ladigan .tex fayl.

MANBA: `question_bank_v2.latex_body` — loyihada savollarning LaTeX manbai
shu maydonda saqlanadi (alohida .tex fayllar yo'q). Chizmalar ham shu
yerdagi `tikzpicture` kodidan olinadi, skrinshotdan EMAS — shuning uchun
watermark tabiiy ravishda yo'q.

Har topshiriq ustida `% id=... | manba` izohi turadi.
"""
import sqlite3, json, os, io, sys, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"d:\soxb\testyangiloyiha"
OUT = os.path.join(ROOT, "mocktestlar", "matematika", "ms-m-02-choqqi")

spec = importlib.util.spec_from_file_location("bm", os.path.join(HERE, "build_mock_m02.py"))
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
FIG_SLOTS = {n: (bm.Y1.get(n) or bm.O[n][0])
             for n in (20, 26, 27, 28, 39, 41, 42, 43, 45)}

# 3-shart bo'yicha yorliq joyi tuzatiladigan chizmalar.
# Geometriya O'ZGARMAYDI — faqat yozuv o'rni.
FIG_PATCH = {
    # ── 20: to'r yarim butun nuqtadan boshlanardi — o'qlar katakcha
    #        O'RTASIDA qolib, grafikdan tenglama o'qib bo'lmasdi.
    #
    #        REGRESSIYA ESLATMASI (F7): oldingi aylanishda «-3»
    #        yorlig'i to'g'ri chiziq ostidan chiqarilsin deb alohida
    #        `below left` node ga ajratilgan edi. `below left` uni
    #        CHAPGA suradi va «-4» bilan qo'shilib «-4-3» bo'lib
    #        ko'rinadi. To'g'ri yechim — yorliqni ko'chirish emas,
    #        unga oq fon berish: chiziq ostida qolsa ham o'qiladi.
    20: [(r"\draw[help lines,step=1] (-4.5,-1.5) grid (2.5,4.5);",
          r"\draw[help lines,step=1] (-4,-1) grid (2,4);"),
         (r"\foreach \x in {-4,-3,-2,-1,1,2} \node[below] at (\x,0)"
          r" {\scriptsize $\x$};", ""),
         # Qalin chiziq yorliqlardan KEYIN chizilardi va oq fon
         # ustidan o'tib «-3» ni kesib tashlardi. Endi yorliqlar
         # chiziqdan KEYIN chiziladi — ular eng ustida turadi.
         (r"\draw[very thick] (-4.1,-1.47) -- (0.3,4.4);",
          r"\draw[very thick] (-4.1,-1.47) -- (0.3,4.4);"
          "\n"
          # Yorliqlarni SURISH ikki marta regressiya berdi:
          # `below left` «-4» bilan, `below right` «-2» bilan
          # qo'shib yubordi. Yechim — hammasini markazda
          # qoldirib, PASTROQQA tushirish: chiziq y=-0,22 da
          # x=-3,16 dan o'tadi, «-3» yorlig'i esa faqat
          # x=[-3,1; -2,9] ni egallaydi — kesishmaydi.
          r"\foreach \x in {-4,-3,-2,-1,1,2}"
          r" \node[below] at (\x,-0.22) {\scriptsize $\x$};")],
    # ── 39: «4» yorlig'i o'q USTIDA, qolgan barcha son o'q ostida edi.
    39: [(r"\node[above right] at (4,0.1) {\scriptsize $4$};",
          r"\node[below] at (4,0) {\scriptsize $4$};")],
    # ── 42: GH va LE kesmalari hamda G, H, M, N nuqtalari shartda ham,
    #        a)/b) bandlarida ham UMUMAN tilga olinmagan — o'quvchi
    #        javobga aloqasi yo'q obyektlarni izlashga majbur bo'lardi.
    42: [(r"\draw (G)--(H);", ""),
         (r"\draw (L)--(E);", ""),
         (r"\node[above] at (G) {$G$};", ""),
         (r"\node[below] at (H) {$H$};", ""),
         (r"\node[right] at (M) {$M$};", ""),
         (r"\node[right] at (N) {$N$};", "")],
    # ── 43: E va F yorliqlari oltiburchak ICHIGA, B--B1 va C--C1
    #        punktir qirralari ustiga tushardi — harflar chizib
    #        tashlangandek ko'rinardi.
    43: [(r"\node[above right] at (E) {$E$};",
          r"\node[above right,fill=white,inner sep=1pt] at (E) {$E$};"),
         (r"\node[above left] at (F) {$F$};",
          r"\node[above left,fill=white,inner sep=1pt] at (F) {$F$};")],
}

TEXT_PATCH = {}

# 5-shart: belgilash izchilligi. Bazada shartda `IE\perp AB`, keyin `EI=x`
# deb yozilgan — ikki xil o'qiladi. BAZADA HAM TUZATILISHI KERAK.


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



# ─────────────────────── Javob taqsimotini muvozanatlash ─────────────
# Bazadan tanlangan holicha taqsimot buzuq edi: A=15 (47%), D=3, va
# 7-pozitsiyadan boshlab uchta bir xil javob ketma-ket kelardi.
# SAVOL VA TO'G'RI JAVOB O'ZGARMAYDI — faqat variantlar o'rni almashadi.
# PERM `muvozanat.py` bilan hisoblangan (natija: 8/8/8/8, ketma-ketlik yo'q).
# R17: BITTA manba. Nusxa ko'chirilsa, ikkitasi vaqt o'tib bir-biridan
# ajralib qoladi va PDF bilan variant fayli zid javob ko'rsatadi.
PERM = bm.PERM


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


# ─────────────────────────── Preambula ───────────────────────────────
PRE = r"""% !TEX program = xelatex
% =====================================================================
%  MS-M-02 «Cho'qqi» — Milliy Sertifikat, matematika
%  Manba: question_bank_v2.latex_body (savol ID lari izohlarda)
%  Kompilyatsiya: xelatex ms-m-02-choqqi.tex  (ikki marta)
% =====================================================================
\documentclass[12pt,a4paper]{article}
\usepackage[top=22mm,bottom=20mm,left=22mm,right=22mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,angles,quotes,patterns,arrows.meta,decorations.pathmorphing}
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

\begin{document}
"""

TITUL = r"""
\thispagestyle{empty}
\begin{center}
  {\Large\bfseries MATEMATIKA}\\[2mm]
  {\large Milliy sertifikat --- namunaviy test varianti}\\[4mm]
  {\large\bfseries MS-M-02 ``Cho'qqi''}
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
    for _k, _v in bm.OPT_FIX.get(n, {}).items():
        o[_k] = _v
    kalit = row["answer_key"]
    o, kalit = perm_apply(o, kalit, n)
    src = f"{row['source_pdf']}, {row['source_page']}-bet"
    if row["source_number"]:
        src += f", №{row['source_number']}"
    manba.append((n, row["id"], kalit, src,
                  "shart tuzatilgan" if n in bm.STEM_FIX else ""))
    L.append(f"\n% ---- {n}-topshiriq | baza id={row['id']} | {src}"
             + (" | SHART TUZATILGAN" if n in bm.STEM_FIX else "") + "\n")
    # Chizmali savolda chizma + 4 variant makrosdagi standart
    # joyga sig'maydi (27-topshiriqda A) bir betda, B-D
    # keyingisida qolgan edi).
    if n in FIG_SLOTS:
        L.append(r"\Needspace*{22\baselineskip}")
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
# Bo'lim sarlavhasi bet oxirida YOLG'IZ qolmasin — birinchi
# topshiriq bilan birga keyingi betga ko'chsin.
L.append("\n\\vspace{6mm}\n\\Needspace*{16\\baselineskip}\n"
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
# Bo'lim sarlavhasi bet oxirida YOLG'IZ qolmasin — birinchi
# topshiriq bilan birga keyingi betga ko'chsin.
L.append("\n\\vspace{6mm}\n\\Needspace*{16\\baselineskip}\n"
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
keys = []
for _n in range(1, 33):
    _r = q(bm.Y1[_n])
    _o = json.loads(_r["options_json"])
    for _kk, _vv in bm.OPT_FIX.get(_n, {}).items():
        _o[_kk] = _vv
    _, _k = perm_apply(_o, _r["answer_key"], _n)
    keys.append((_n, _k))
keys += [(n, bm.Y2[n][1]) for n in (33, 34, 35)]
L.append("\n\\newpage\n" + r"\section*{JAVOBLAR KALITI}" + "\n")
L.append(r"\noindent\renewcommand{\arraystretch}{2.4}" + "\n")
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
tex = os.path.join(OUT, "ms-m-02-choqqi.tex")
io.open(tex, "w", encoding="utf-8").write("\n".join(L))

print(f"yozildi: {tex}")
print(f"ball yig'indisi (hisoblab): {jami:.1f}")
print(f"topshiriqlar: {len(manba)} (Y-1 32 + O 10) + Y-2 3 = {len(manba)+3}")
json.dump(manba, io.open(os.path.join(HERE, "manba_m02.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
