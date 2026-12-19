# -*- coding: utf-8 -*-
"""Mock testni rasmiy namuna ko'rinishidagi PDF ga renderlaydi (xelatex).

Konfiguratsiya `build_mock.py` dan olinadi — yagona haqiqat manbai.
Ikkita PDF chiqaradi: variant (javobsiz) va yechim (to'liq yechimlar bilan).
"""
import os, re, io, sys, json, sqlite3, subprocess, shutil, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"d:\soxb\testyangiloyiha"

spec = importlib.util.spec_from_file_location("bm", os.path.join(HERE, "build_mock.py"))
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)          # md fayllarni ham qayta quradi — maqsadli

OUTDIR = bm.OUTDIR
DB = bm.DB

# ─────────────────────────── Preamble ────────────────────────────
# Asos: tools/qbank/render.py dagi sinovdan o'tgan preamble.
# DIQQAT: xelatex yo'q glifni JIMGINA tashlab ketadi — shuning uchun
# o'zbek tilidagi apostrof variantlari ham xaritaga kiritilgan.
PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[a4paper,top=20mm,bottom=18mm,left=22mm,right=22mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{array}
\usepackage{needspace}
\usepackage{newunicodechar}
\setmainfont{Latin Modern Roman}
\setlength{\parindent}{0pt}
\linespread{1.12}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000

% ── Yo'qolib ketadigan belgilar (render.py dan) ──
\newunicodechar{α}{\ensuremath{\alpha}}
\newunicodechar{β}{\ensuremath{\beta}}
\newunicodechar{γ}{\ensuremath{\gamma}}
\newunicodechar{Δ}{\ensuremath{\Delta}}
\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{θ}{\ensuremath{\theta}}
\newunicodechar{λ}{\ensuremath{\lambda}}
\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{π}{\ensuremath{\pi}}
\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{σ}{\ensuremath{\sigma}}
\newunicodechar{φ}{\ensuremath{\varphi}}
\newunicodechar{ω}{\ensuremath{\omega}}
\newunicodechar{Ω}{\ensuremath{\Omega}}
\newunicodechar{∙}{\ensuremath{\cdot}}
\newunicodechar{⋅}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≤}{\ensuremath{\leq}}
\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{ℓ}{\ensuremath{\ell}}
% O'zbek apostroflari — Latin Modern da yo'q, jimgina yo'qoladi
\newunicodechar{ʻ}{`}
\newunicodechar{ʼ}{'}
\newunicodechar{‘}{`}
\newunicodechar{’}{'}
% Kirill ko'rinishdosh harflar
\newunicodechar{А}{A}\newunicodechar{В}{B}\newunicodechar{С}{C}
\newunicodechar{Е}{E}\newunicodechar{М}{M}\newunicodechar{Н}{H}
\newunicodechar{О}{O}\newunicodechar{Р}{P}\newunicodechar{Т}{T}
\newunicodechar{Х}{X}\newunicodechar{К}{K}\newunicodechar{а}{a}
\newunicodechar{е}{e}\newunicodechar{о}{o}\newunicodechar{р}{p}
\newunicodechar{с}{c}\newunicodechar{х}{x}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[C]{\itshape __HEADER__}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{1pt}

% Topshiriq sarlavhasi: chapda raqam, o'ngda ball.
% \Needspace* — savol sahifa chegarasida variantlaridan ajralib qolmasin
% (rasmiy namunada har topshiriq butun turadi).
\newcommand{\topshiriq}[2]{%
  \Needspace*{9\baselineskip}%
  \vspace{5mm}\noindent\textbf{#1.}\hfill{\ttfamily[#2]}\par\vspace{1.5mm}}
% Y-2 blokidagi topshiriq: ramka ichida \hfill ishlamaydi, shuning uchun
% raqam va ball alohida qatorda beriladi.
\newcommand{\topshiriqY}[2]{%
  \par\vspace{3.5mm}\noindent\textbf{#1.}\hfill{\ttfamily[#2]}\par\nobreak
  \vspace{1mm}\noindent}
\newcommand{\javobchiziq}[1]{%
  \par\vspace{1mm}\hspace{4mm}\emph{Javob}: #1)~\rule{55mm}{0.5pt}\par}
\newcommand{\diqqat}{%
  \par\vspace{1.5mm}\hspace{4mm}\textbf{Diqqat!} Javoblaringizni javoblar
  varaqasiga ko`chirib yozing.\par}

\graphicspath{{__ROOT__/}}
\begin{document}
"""


def esc_text(t):
    """Markdown qoldiqlarini LaTeX ga o'giradi (matematik muhitga tegmaydi)."""
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t, flags=re.S)


def latex_stem(row, slot):
    """latex_body dan savol matni: variantlar jadvali va tikz olib tashlanadi,
    \\[..\\] displey matematikasi SAQLANADI (LaTeX da to'g'ri ishlaydi)."""
    if slot in bm.STEM_FIX:
        return esc_text(bm.STEM_FIX[slot])
    lb = row["latex_body"]
    for marker in ("\\medskip", "\\begin{tabular}", "\nA)"):
        i = lb.find(marker)
        if i > 0:
            lb = lb[:i]
    lb = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", lb, flags=re.S)
    lb = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", lb, flags=re.S)
    return lb.strip()


def fig(slot, width=0.62):
    """Chizma. Balandlik ham cheklanadi — aks holda O topshirig'i bir betga
    sig'may, a)/b) bandlari keyingi betga tushib ketadi."""
    p = os.path.join(OUTDIR, "rasm", f"{slot:02d}-chizma.png")
    if not os.path.exists(p):
        return ""
    rel = p.replace("\\", "/")
    return (f"\n\\vspace{{2mm}}\n\\begin{{center}}\n"
            f"\\includegraphics[width={width}\\linewidth,"
            f"height=52mm,keepaspectratio]{{{rel}}}\n"
            f"\\end{{center}}\n\\vspace{{1mm}}\n")


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def q(qid):
    return c.execute(
        "SELECT q.*, m.name AS mname FROM question_bank_v2 q "
        "LEFT JOIN method_types m ON m.id=q.method_type_id WHERE q.id=?",
        (qid,)).fetchone()


slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=1 ORDER BY slot_no")}

# ───────────────────────── VARIANT PDF ─────────────────────────
V = [PREAMBLE
     .replace("__HEADER__", "Matematika fanidan namunaviy test topshiriqlari")
     .replace("__ROOT__", ROOT.replace("\\", "/"))]

V.append(r"\begin{center}\Large\bfseries MATEMATIKA\par\normalsize\mdseries"
         "\n" + bm.NAME.replace("«", "``").replace("»", "''") +
         r"\\[1mm] Qiyinlik darajasi: " + bm.DARAJA +
         r" \quad$\cdot$\quad 45 topshiriq \quad$\cdot$\quad 150 daqiqa"
         r" \quad$\cdot$\quad 100 ball" + "\n" + r"\end{center}" + "\n\\vspace{3mm}\n")

for n in range(1, 33):
    row = q(bm.Y1[n])
    ball = slots[n]["ball"].replace(".", ",")
    o = json.loads(row["options_json"])
    V.append(f"\\topshiriq{{{n}}}{{{ball} ball}}")
    V.append(latex_stem(row, n))
    V.append(fig(n))
    V.append(r"\begin{itemize}[leftmargin=9mm,itemsep=0.35ex,topsep=1.2mm,label={}]")
    for k in "ABCD":
        V.append(f"  \\item {k})~{o[k]}")
    V.append(r"\end{itemize}")

# Y-2 bloki — namunadagi kabi ramkali, o'ngda A–F ustuni
V.append("\n\\vspace{6mm}\n")
qlist = [f"\\topshiriqY{{{n}}}{{2,2 ball}}\\textbf{{{bm.Y2[n][0]}}}"
         for n in (33, 34, 35)]
pool = r"\\[1.4ex] ".join(f"{chr(65+i)})~{v}" for i, v in enumerate(bm.Y2_POOL))
V.append(r"\noindent\fbox{\begin{minipage}{\dimexpr\linewidth-2\fboxsep-2\fboxrule}"
         "\n" + r"\begin{minipage}[t]{0.76\linewidth}" + "\n"
         r"\textbf{Topshiriqlar (33--35) va javob variant (A--F) larini o`zaro "
         r"moslashtiring.}\par\vspace{2mm}" + "\n" + bm.Y2_INTRO + "\n"
         + "\n".join(qlist) + "\n" + r"\end{minipage}\hfill"
         r"\begin{minipage}[t]{0.20\linewidth}\vspace{0pt}" + "\n"
         + pool + "\n" + r"\end{minipage}" + "\n" + r"\end{minipage}}" + "\n")

# O bloki
V.append("\n\\vspace{6mm}\n")
for n in range(36, 46):
    qid, intro, qa, aa, qb, ab = bm.O[n]
    row = q(qid)
    # chizmali O topshirig'i uchun ko'proq joy talab qilinadi
    need = 26 if os.path.exists(
        os.path.join(OUTDIR, "rasm", f"{n:02d}-chizma.png")) else 12
    V.append(f"\n\\Needspace*{{{need}\\baselineskip}}"
             f"\\vspace{{5mm}}\\noindent\\textbf{{{n}.}}~"
             + esc_text(intro or latex_stem(row, n)) + r"\par")
    V.append(fig(n, 0.48))
    V.append(r"\vspace{1.5mm}\hfill{\ttfamily[1,5 ball]}\par")
    V.append(r"\hspace{4mm}\textbf{a)} " + esc_text(qa) + r"\par")
    V.append(r"\javobchiziq{a}")
    V.append(r"\vspace{1.5mm}\hfill{\ttfamily[1,7 ball]}\par")
    V.append(r"\hspace{4mm}\textbf{b)} " + esc_text(qb) + r"\par")
    V.append(r"\javobchiziq{b}")
    V.append(r"\diqqat")

V.append("\n\\end{document}\n")

# ───────────────────────── YECHIM PDF ─────────────────────────
S = [PREAMBLE
     .replace("__HEADER__", bm.NAME.replace("«", "``").replace("»", "''")
              + " --- javoblar va yechimlar")
     .replace("__ROOT__", ROOT.replace("\\", "/"))]
S.append(r"\begin{center}\Large\bfseries JAVOBLAR VA TO`LIQ YECHIMLAR\par"
         r"\normalsize\mdseries " + bm.NAME.replace("«", "``").replace("»", "''")
         + r"\end{center}\vspace{3mm}" + "\n")

# Kalitlar jadvali
S.append(r"\noindent\textbf{Javoblar kaliti}\par\vspace{2mm}" + "\n")
keys = []
for n in range(1, 33):
    keys.append((n, q(bm.Y1[n])["answer_key"]))
for n in (33, 34, 35):
    keys.append((n, bm.Y2[n][1]))
S.append(r"\noindent\begin{tabular}{" + "c|" * 16 + "c}")
for chunk in (keys[:16], keys[16:32], keys[32:]):
    if not chunk:
        continue
    S.append(" & ".join(f"\\textbf{{{n}}}" for n, _ in chunk) + r"\\ \hline")
    S.append(" & ".join(k for _, k in chunk) + r"\\[1.5mm]")
S.append(r"\end{tabular}\par\vspace{2mm}" + "\n")
S.append(r"\noindent\textit{36--45 (ochiq topshiriqlar) javoblari quyida "
         r"yechimlar bilan birga keltirilgan.}\par\vspace{4mm}" + "\n")

S.append(r"\section*{I qism. Y-1 (1--32)}")
for n in range(1, 33):
    row = q(bm.Y1[n])
    o = json.loads(row["options_json"])
    ball = slots[n]["ball"].replace(".", ",")
    S.append(f"\n\\vspace{{4mm}}\\noindent\\textbf{{{n}.}} ({ball} ball)\\quad "
             f"Javob: \\textbf{{{row['answer_key']}) {o[row['answer_key']]}}}\\par")
    S.append(r"\small\textit{Usul: " + bm.MNAME_FIX.get(n, row["mname"] or "—")
             + r"}\normalsize\par\vspace{1mm}")
    S.append(row["answer_explanation"] or "(yechim bazada yo`q)")

S.append(r"\section*{II qism. Y-2 (33--35)}")
S.append(bm.Y2_INTRO + r"\par\vspace{2mm}")
S.append(r"Asos --- tomoni $6$ bo`lgan muntazam uchburchak."
         r"\[S_{\text{asos}}=\frac{\sqrt3}{4}\cdot 6^{2}=9\sqrt3,\qquad"
         r"S_{\text{yon}}=P\cdot h=18\cdot 3\sqrt3=54\sqrt3,\]"
         r"\[S_{\text{to`la}}=2S_{\text{asos}}+S_{\text{yon}}"
         r"=18\sqrt3+54\sqrt3=72\sqrt3.\]")
for n in (33, 34, 35):
    text, key = bm.Y2[n]
    S.append(f"\n\\noindent\\textbf{{{n}.}} (2,2 ball)\\quad {text}\\quad "
             f"Javob: \\textbf{{{key}) {bm.Y2_POOL[ord(key)-65]}}}\\par")

S.append(r"\section*{III qism. O (36--45)}")
for n in range(36, 46):
    qid, intro, qa, aa, qb, ab = bm.O[n]
    row = q(qid)
    S.append(f"\n\\vspace{{4mm}}\\noindent\\textbf{{{n}.}} (1,5 + 1,7 = 3,2 ball)\\par")
    S.append(r"\hspace{4mm}\textbf{a)} " + esc_text(qa)
             + r"\quad$\rightarrow$\quad\textbf{" + aa + r"}\par")
    S.append(r"\hspace{4mm}\textbf{b)} " + esc_text(qb)
             + r"\quad$\rightarrow$\quad\textbf{" + ab + r"}\par\vspace{1mm}")
    S.append(row["answer_explanation"] or "(yechim bazada yo`q)")

S.append("\n\\end{document}\n")

# ───────────────────────── Kompilyatsiya ─────────────────────────
BUILD = os.path.join(OUTDIR, "_build")
os.makedirs(BUILD, exist_ok=True)
ok = True
for tag, body in (("variant", V), ("yechim", S)):
    tex = os.path.join(BUILD, f"{bm.SLUG}-{tag}.tex")
    io.open(tex, "w", encoding="utf-8").write("\n".join(body))
    for _ in range(2):                      # ikki marta — sahifa raqamlari uchun
        r = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
             f"-output-directory={BUILD}", tex],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
    pdf = os.path.join(BUILD, f"{bm.SLUG}-{tag}.pdf")
    if os.path.exists(pdf):
        dst = os.path.join(OUTDIR, f"{bm.SLUG}-{tag}.pdf")
        shutil.copy(pdf, dst)
        print(f"OK  {tag}: {dst}  ({os.path.getsize(dst)//1024} KB)")
    else:
        ok = False
        print(f"XATO {tag}: PDF yaratilmadi")
        out = (r.stdout or "") + (r.stderr or "")
        for line in out.splitlines():
            if line.startswith("!") or "Error" in line or "Undefined" in line:
                print("   ", line)
sys.exit(0 if ok else 1)
