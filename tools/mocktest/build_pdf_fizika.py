# -*- coding: utf-8 -*-
"""Fizika mockini rasmiy namuna ko'rinishidagi PDF ga renderlaydi (xelatex).

Konfiguratsiya `build_fizika.py` dan olinadi — yagona haqiqat manbai.
Matematikanikidan farqlar: `\\shakl{}` tozalanadi, O topshiriqlari bazadan
parse qilinadi, `method_types` yo'qligi uchun «Usul» o'rniga «Mavzu».
"""
import os, re, io, sys, json, sqlite3, subprocess, shutil, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"d:\soxb\testyangiloyiha"

spec = importlib.util.spec_from_file_location(
    "bmf", os.path.join(HERE, "build_fizika.py"))
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)              # md fayllarni ham qayta quradi

OUTDIR, DB, SLUG, NAME, DARAJA = bm.OUTDIR, bm.DB, bm.SLUG, bm.NAME, bm.DARAJA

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

% Yo'qolib ketadigan belgilar (tools/qbank/render.py dan) — fizikada
% yunon harflari MATNDA ham ko'p uchraydi, shuning uchun to'liq xarita.
\newunicodechar{α}{\ensuremath{\alpha}}\newunicodechar{β}{\ensuremath{\beta}}
\newunicodechar{γ}{\ensuremath{\gamma}}\newunicodechar{δ}{\ensuremath{\delta}}
\newunicodechar{Δ}{\ensuremath{\Delta}}\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{η}{\ensuremath{\eta}}\newunicodechar{θ}{\ensuremath{\theta}}
\newunicodechar{λ}{\ensuremath{\lambda}}\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{ξ}{\ensuremath{\xi}}
\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}
\newunicodechar{υ}{\ensuremath{\upsilon}}\newunicodechar{φ}{\ensuremath{\varphi}}
\newunicodechar{χ}{\ensuremath{\chi}}\newunicodechar{ψ}{\ensuremath{\psi}}
\newunicodechar{ω}{\ensuremath{\omega}}\newunicodechar{Ω}{\ensuremath{\Omega}}
\newunicodechar{Σ}{\ensuremath{\Sigma}}\newunicodechar{Φ}{\ensuremath{\Phi}}
\newunicodechar{Π}{\ensuremath{\Pi}}\newunicodechar{Θ}{\ensuremath{\Theta}}
\newunicodechar{Λ}{\ensuremath{\Lambda}}\newunicodechar{ϑ}{\ensuremath{\vartheta}}
\newunicodechar{∙}{\ensuremath{\cdot}}\newunicodechar{⋅}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≤}{\ensuremath{\leq}}\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{ℓ}{\ensuremath{\ell}}\newunicodechar{∞}{\ensuremath{\infty}}
\newunicodechar{°}{\ensuremath{^\circ}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{→}{\ensuremath{\rightarrow}}
% O'zbek apostroflari — Latin Modern da yo'q, jimgina yo'qoladi
\newunicodechar{ʻ}{`}\newunicodechar{ʼ}{'}
\newunicodechar{‘}{`}\newunicodechar{’}{'}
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

\newcommand{\topshiriq}[2]{%
  \Needspace*{9\baselineskip}%
  \vspace{5mm}\noindent\textbf{#1.}\hfill{\ttfamily[#2]}\par\vspace{1.5mm}}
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


def tex_text(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t, flags=re.S)
    return t


_MATH = re.compile(r"(\$\$.*?\$\$|\$[^$]*\$)", re.S)
_CMD = re.compile(r"\\[a-zA-Z]+")


def tex_expl(t):
    """Yechim matnini LaTeX uchun xavfsiz qiladi.

    Fizika izohlari IKKI XIL formatda: ba'zilari LaTeX (`\\dfrac{}{}`),
    ba'zilari oddiy matn (`m/s^2`, `F_{A}`). O'lchov ko'rsatdiki, bitta
    izohda ikkalasi BIRGA uchramaydi — shuning uchun har matn bo'lagi
    uchun alohida qaror qabul qilinadi.

    Oddiy matn bo'lagida `^` va `_` matematik muhitdan tashqarida turadi
    va xelatex `! Missing $ inserted` bilan yiqiladi.
    """
    if not t:
        return "(yechim bazada yo`q)"
    # Bazada ba'zi izohlarda HAQIQIY `\n` belgilar ketma-ketligi bor
    # (qator ko'chirish emas, ikkita belgi). LaTeX uni `\nQarshiliksiz`
    # kabi noma'lum buyruq deb o'qiydi va yiqiladi.
    t = re.sub(r"\\n(?=[A-Za-z])", " ", t)
    t = t.replace("\\n", " ")
    parts = _MATH.split(t)
    for i in range(0, len(parts), 2):        # juft indekslar — matn
        s = parts[i]
        # `^` va `_` MATN bo'lagida HAR DOIM xato — bo'lakda LaTeX buyrug'i
        # bor-yo'qligidan qat'i nazar o'raladi. (`^{\circ}` -> `$^{\circ}$`
        # ikkala holda ham to'g'ri.)
        s = re.sub(r"\^\{([^}]*)\}", r"$^{\1}$", s)
        s = re.sub(r"\^(-?\w+)", r"$^{\1}$", s)
        s = re.sub(r"_\{([^}]*)\}", r"$_{\1}$", s)
        s = re.sub(r"_(\w+)", r"$_{\1}$", s)
        if not _CMD.search(s):
            # faqat sof matn bo'lagida — LaTeX bo'lagida `\%` allaqachon bor
            s = s.replace("%", r"\%").replace("&", r"\&").replace("#", r"\#")
        parts[i] = s
    return "".join(parts)


def fig(slot, width=0.60):
    for ext in ("jpg", "png"):
        p = os.path.join(OUTDIR, "rasm", f"{slot:02d}-chizma.{ext}")
        if os.path.exists(p):
            return (f"\n\\vspace{{2mm}}\n\\begin{{center}}\n"
                    f"\\includegraphics[width={width}\\linewidth,"
                    f"height=48mm,keepaspectratio]{{{p.replace(chr(92),'/')}}}\n"
                    f"\\end{{center}}\n\\vspace{{1mm}}\n")
    return ""


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def q(qid):
    return c.execute("""SELECT q.*, t.name_uz_lat AS topic, st.name AS subtopic
                        FROM question_bank_v2 q
                        LEFT JOIN topics t ON t.id=q.topic_id
                        LEFT JOIN subtopics st ON st.id=q.subtopic_id
                        WHERE q.id=?""", (qid,)).fetchone()


slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=4 ORDER BY slot_no")}

V = [PREAMBLE.replace("__HEADER__", "Fizika fanidan namunaviy test topshiriqlari")
             .replace("__ROOT__", ROOT.replace("\\", "/"))]
V.append(r"\begin{center}\Large\bfseries FIZIKA\par\normalsize\mdseries" + "\n"
         + NAME.replace("«", "``").replace("»", "''")
         + r"\\[1mm] Qiyinlik darajasi: " + DARAJA
         + r" \quad$\cdot$\quad 45 topshiriq \quad$\cdot$\quad 150 daqiqa"
         + r" \quad$\cdot$\quad 100 ball" + "\n" + r"\end{center}"
         + "\n\\vspace{3mm}\n")

for n in range(1, 33):
    row = q(bm.Y1[n])
    ball = slots[n]["ball"].replace(".", ",")
    o = bm.opts_of(row, n)
    V.append(f"\\topshiriq{{{n}}}{{{ball} ball}}")
    V.append(tex_text(bm.stem_mcq(row, n)))
    V.append(fig(n))
    V.append(r"\begin{itemize}[leftmargin=9mm,itemsep=0.35ex,topsep=1.2mm,label={}]")
    for k in "ABCD":
        V.append(f"  \\item {k})~{o[k]}")
    V.append(r"\end{itemize}")

# Y-2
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

# O
V.append("\n\\vspace{6mm}\n")
for n in range(36, 46):
    row = q(bm.O[n])
    intro, qa, qb, ka, kb = bm.split_open(row, n)
    need = 24 if fig(n) else 12
    V.append(f"\n\\Needspace*{{{need}\\baselineskip}}"
             f"\\vspace{{5mm}}\\noindent\\textbf{{{n}.}}~{tex_text(intro)}\\par")
    V.append(fig(n, 0.48))
    V.append(r"\vspace{1.5mm}\hfill{\ttfamily[1,5 ball]}\par")
    V.append(r"\hspace{4mm}\textbf{a)} " + tex_text(qa) + r"\par")
    V.append(r"\javobchiziq{a}")
    V.append(r"\vspace{1.5mm}\hfill{\ttfamily[1,7 ball]}\par")
    V.append(r"\hspace{4mm}\textbf{b)} " + tex_text(qb) + r"\par")
    V.append(r"\javobchiziq{b}")
    V.append(r"\diqqat")
V.append("\n\\end{document}\n")

# ── Yechim PDF ──
S = [PREAMBLE.replace("__HEADER__", NAME.replace("«", "``").replace("»", "''")
                      + " --- javoblar va yechimlar")
             .replace("__ROOT__", ROOT.replace("\\", "/"))]
S.append(r"\begin{center}\Large\bfseries JAVOBLAR VA TO`LIQ YECHIMLAR\par"
         r"\normalsize\mdseries " + NAME.replace("«", "``").replace("»", "''")
         + r"\end{center}\vspace{3mm}" + "\n")
S.append(r"\noindent\textbf{Javoblar kaliti}\par\vspace{2mm}" + "\n")
keys = [(n, q(bm.Y1[n])["answer_key"]) for n in range(1, 33)]
keys += [(n, bm.Y2[n][1]) for n in (33, 34, 35)]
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
    o = bm.opts_of(row, n)
    ball = slots[n]["ball"].replace(".", ",")
    S.append(f"\n\\vspace{{4mm}}\\noindent\\textbf{{{n}.}} ({ball} ball)\\quad "
             f"Javob: \\textbf{{{row['answer_key']}) {o[row['answer_key']]}}}\\par")
    S.append(r"\small\textit{Mavzu: " + (row["subtopic"] or row["topic"] or "—")
             + r"}\normalsize\par\vspace{1mm}")
    S.append(tex_expl(bm.clean(row["answer_explanation"])))

S.append(r"\section*{II qism. Y-2 (33--35)}")
S.append(bm.Y2_INTRO + r"\par\vspace{2mm}")
S.append(bm._c["Y2_SOLUTION"])
for n in (33, 34, 35):
    text, key = bm.Y2[n]
    S.append(f"\n\\noindent\\textbf{{{n}.}} (2,2 ball)\\quad {text}\\quad "
             f"Javob: \\textbf{{{key}) {bm.Y2_POOL[ord(key)-65]}}}\\par")

S.append(r"\section*{III qism. O (36--45)}")
for n in range(36, 46):
    row = q(bm.O[n])
    intro, qa, qb, ka, kb = bm.split_open(row, n)
    S.append(f"\n\\vspace{{4mm}}\\noindent\\textbf{{{n}.}} "
             f"(1,5 + 1,7 = 3,2 ball)\\par")
    S.append(r"\hspace{4mm}\textbf{a)} " + tex_text(qa)
             + r"\quad$\rightarrow$\quad\textbf{" + ka + r"}\par")
    S.append(r"\hspace{4mm}\textbf{b)} " + tex_text(qb)
             + r"\quad$\rightarrow$\quad\textbf{" + kb + r"}\par\vspace{1mm}")
    S.append(tex_expl(bm.clean(row["answer_explanation"])))
S.append("\n\\end{document}\n")

BUILD = os.path.join(OUTDIR, "_build")
os.makedirs(BUILD, exist_ok=True)
ok = True
for tag, body in (("variant", V), ("yechim", S)):
    tex = os.path.join(BUILD, f"{SLUG}-{tag}.tex")
    io.open(tex, "w", encoding="utf-8").write("\n".join(body))
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode",
                            "-halt-on-error", f"-output-directory={BUILD}", tex],
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    pdf = os.path.join(BUILD, f"{SLUG}-{tag}.pdf")
    # DIQQAT: xelatex `-halt-on-error` bilan to'xtaganda ham YARIM PDF
    # qoldiradi. Faqat fayl borligini tekshirish YOLG'ON «OK» beradi —
    # shuning uchun chiqish kodi va log ham tekshiriladi.
    log = os.path.join(BUILD, f"{SLUG}-{tag}.log")
    xato = []
    if os.path.exists(log):
        xato = [ln for ln in io.open(log, encoding="utf-8", errors="replace")
                if ln.startswith("!")]
    if r.returncode != 0 or xato:
        ok = False
        print(f"XATO {tag}: xelatex chiqish kodi {r.returncode}, "
              f"logda {len(xato)} ta xato")
        for ln in xato[:5]:
            print("   ", ln.rstrip())
        if os.path.exists(pdf):
            n_bet = "?"
            try:
                import fitz
                n_bet = fitz.open(pdf).page_count
            except Exception:
                pass
            print(f"    (yarim PDF qoldi: {n_bet} bet — nusxalanmadi)")
        continue
    if os.path.exists(pdf):
        dst = os.path.join(OUTDIR, f"{SLUG}-{tag}.pdf")
        shutil.copy(pdf, dst)
        print(f"OK  {tag}: {dst}  ({os.path.getsize(dst)//1024} KB)")
    else:
        ok = False
        print(f"XATO {tag}: PDF yaratilmadi")
        out = (r.stdout or "") + (r.stderr or "")
        for line in out.splitlines():
            if line.startswith("!") or "Undefined" in line:
                print("   ", line)
sys.exit(0 if ok else 1)
