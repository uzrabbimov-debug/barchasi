# -*- coding: utf-8 -*-
"""IDC "Geometriya" bobini O'QUVCHI QO'LLANMASIGA aylantiradi.

Tuzilishi (talab, 2026-09-04):
  1. qism-mavzu nazariyasi;
  2. misol turi sarlavhasi;
  3. o'sha turga tegishli barcha masalalar, kitob tartibida;
  4. har masaladan keyin to'liq A4 varaq katakli ish maydoni;
  5. oxirida kitobning javob kaliti.

MANBA -- bobning ASL KO'CHIRMASI (`IDC_geometriya_<N>-mavzu_asl.tex`).
Savol matni ham, chizma ham o'sha fayldan olinadi, shuning uchun
qo'llanma ko'chirmadan ajralib ketmaydi. Chizma makroslari har bobda
o'ziga xos, shuning uchun ko'chirmaning PREAMBULASI ham ko'chiriladi.

Misol turi xaritasi `idc_geo_bob<N>_kitob.py` dagi `USUL` lug'atidan
(masala raqami -> `method_types."order"`), nomlar bazadan olinadi.
Xarita bo'lmasa hamma masala bitta "Bob masalalari" turiga tushadi va
skript buni OGOHLANTIRISH bilan aytadi.

    python tools/materials/andoza/idc_geo_qollanma.py 19
    python tools/materials/andoza/idc_geo_qollanma.py --hammasi
"""
from __future__ import annotations

import argparse
import importlib
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR                        # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "oquv_materiallari" / "matematika"
QOIDALAR = ILDIZ / "materials" / "qoidalar"
CHIQISH = MATN / "idc-geometriya-qollanma"

# Nazariya manbasi bo'yicha izoh: qaysi qism-mavzu Usmonovdan qayta
# yozilgan bo'lsa, shu yerda ko'rsatiladi. Qolganlari IDC asosida.
USMONOV = {
    178: "I.\\,Usmonov, «Matematikadan qo'llanma», II qism, "
         "V bob «Aylana va doira», 97--100-betlar",
}


def ulan():
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    return db


# ── ko'chirmani o'qish ─────────────────────────────────────────
MAKROS = ("\\newcommand", "\\renewcommand", "\\providecommand", "\\def",
          "\\newlength", "\\setlength", "\\newsavebox", "\\definecolor",
          "\\tikzset", "\\tikzstyle", "\\newenvironment", "\\input",
          "\\usetikzlibrary", "\\pgfmathsetmacro")


def _muvozanat(matn: str) -> str:
    """Qavslar muvozanatlashgan eng uzun boshlang'ich bo'lakni qaytaradi."""
    chuqur, oxirgi = 0, 0
    i = 0
    while i < len(matn):
        c = matn[i]
        if c == "\\" and i + 1 < len(matn):
            i += 2
            continue
        if c == "{":
            chuqur += 1
        elif c == "}":
            chuqur -= 1
            if chuqur < 0:
                return matn[:oxirgi]
        if chuqur == 0:
            oxirgi = i + 1
        i += 1
    return matn if chuqur == 0 else matn[:oxirgi]


def _blok(matn: str, i: int) -> int:
    """`i` dan boshlangan buyruqning oxiri (barcha qavslari yopilgan joy).

    `\\newcommand{\\ucTom}[6]{...}` kabi e'lonlarda ketma-ket bir necha
    `[..]` va `{..}` guruh keladi -- hammasi qamrab olinadi.
    """
    j = i
    while j < len(matn) and matn[j] not in "{[":
        if matn[j] == "\n":
            return j
        j += 1
    while j < len(matn):
        while j < len(matn) and matn[j] in " \t\n":
            j += 1
        if j >= len(matn) or matn[j] not in "{[":
            return j
        yop = "}" if matn[j] == "{" else "]"
        ochq = matn[j]
        chuqur, j = 0, j
        while j < len(matn):
            c = matn[j]
            if c == "\\":
                j += 2
                continue
            if c == ochq:
                chuqur += 1
            elif c == yop:
                chuqur -= 1
                if chuqur == 0:
                    j += 1
                    break
            j += 1
    return j


def makroslarni_yig(matn: str):
    """(makroslar, makrossiz matn) juftligi.

    Ba'zi boblar chizma makroslarini `\\begin{document}` dan keyin,
    hatto masalalar orasida e'lon qiladi (7-bobda `\\ucTom` 380-satrda).
    Ular preambulaga ko'chiriladi, matndan esa olib tashlanadi --
    aks holda ta'rif masala tanasining ichida qolib ketardi.
    """
    natija, qoldiq, i = [], [], 0
    while i < len(matn):
        eng, kim = None, None
        for m in MAKROS:
            k = matn.find(m, i)
            if k >= 0 and (eng is None or k < eng):
                eng, kim = k, m
        if eng is None:
            break
        j = _blok(matn, eng)
        qoldiq.append(matn[i:eng])
        natija.append(matn[eng:j])
        i = j
    qoldiq.append(matn[i:])
    return "\n".join(natija), "".join(qoldiq)


def guruh_xaritasi(tana: str):
    """(\\guruh sarlavhalari {raqam: matn}, sarlavhasiz tana).

    27--30-boblarda kitob bir nechta masalani umumiy sarlavha ostida
    beradi ("1--10. A(-3;4), ... nuqtalar berilgan"). Qo'llanmada har
    masala alohida betda turadi, shuning uchun sarlavha o'z guruhidagi
    HAR bir masalaga qaytariladi -- aks holda berilgani yo'qoladi.
    Guruh chegarasi sarlavhaning birinchi argumentida: `\\guruh{11--20}`.
    """
    xar: dict[int, str] = {}
    chiqish: list[str] = []
    i = 0
    while i < len(tana):
        g = tana.find("\\guruh", i)
        if g < 0:
            chiqish.append(tana[i:])
            break
        j = _blok(tana, g)
        blok = tana[g:j]
        m = re.match(r"\\guruh\{(\d+)(?:-+(\d+))?\}", blok)
        if m:
            bosh = int(m.group(1))
            oxir = int(m.group(2)) if m.group(2) else bosh
            for no in range(bosh, oxir + 1):
                xar[no] = blok
        chiqish.append(tana[i:g])
        i = j
    return xar, "".join(chiqish)


def kochirmani_ajrat(yol: Path):
    """(preambula, [(raqam, tana)], [javoblar], {raqam: guruh}) to'rtligi."""
    s = yol.read_text(encoding="utf-8")
    i = s.index(r"\begin{document}")
    preambula = s[:i]
    tana = s[i + len(r"\begin{document}"):]

    # Sahifa tartibi qo'llanmada boshqacha -- ko'chirmaning kolontituli,
    # geometry sozlamasi va \raggedbottom olib tashlanadi.
    preambula = re.sub(r"\\usepackage\[a4paper[^\]]*\]\{geometry\}\s*", "",
                       preambula, flags=re.S)
    for buyruq in (r"\\pagestyle\{fancy\}", r"\\fancyhf\{\}",
                   r"\\renewcommand\{\\headrulewidth\}\{[^}]*\}",
                   r"\\fancyhead\[[^\]]*\]\{.*?\}\s*\n",
                   r"\\fancyfoot\[[^\]]*\]\{.*?\}\s*\n",
                   r"\\raggedbottom"):
        preambula = re.sub(buyruq, "", preambula)

    # javoblar
    javoblar = []
    j = tana.find("JAVOBLAR")
    if j > 0:
        blok = tana[j:]
        m = re.search(r"\\begin\{enumerate\}(.*?)\\end\{enumerate\}", blok, re.S)
        if m:
            javoblar = [x.strip() for x in
                        re.split(r"\\item\s", m.group(1))[1:]]
        tana = tana[:j]

    # `\begin{document}` dan keyin e'lon qilingan makroslar (7-bob)
    keyingi, tana = makroslarni_yig(tana)
    if keyingi:
        preambula = preambula + "\n" + keyingi + "\n"

    # guruh sarlavhalari (27--30-boblar)
    guruhlar, tana = guruh_xaritasi(tana)

    # masalalar
    parcha = re.split(r"\\masala\{(\d+)\}", tana)
    masalalar = []
    for k in range(1, len(parcha), 2):
        raqam = int(parcha[k])
        matn = parcha[k + 1]
        matn = re.split(r"\\end\{multicols\}|\{\\centering", matn)[0]
        masalalar.append((raqam, _muvozanat(matn.strip()).strip()))
    return preambula, masalalar, javoblar, guruhlar


# `_kitob.py` yo'q boblar uchun qo'lda guruhlash: {bob: [(nom, [raqamlar])]}
QOLDA = {}
for _bob, _modul in ((20, "idc_geo_bob20_qollanma"),
                     (21, "idc_geo_bob21_qollanma"),
                     (22, "idc_geo_bob22_qollanma"),
                     (23, "idc_geo_bob23_qollanma"),
                     (24, "idc_geo_bob24_qollanma"),
                     (25, "idc_geo_bob25_qollanma"),
                     (26, "idc_geo_bob26_qollanma"),
                     (27, "idc_geo_bob27_qollanma"),
                     (28, "idc_geo_bob28_qollanma"),
                     (29, "idc_geo_bob29_qollanma"),
                     (30, "idc_geo_bob30_qollanma")):
    try:
        QOLDA[_bob] = __import__(_modul).USULLAR
    except Exception:                 # noqa: BLE001 -- ixtiyoriy manba
        pass


def usul_xaritasi(bob: int, subtopic: int):
    """{masala raqami: (tur tartibi, tur nomi)} yoki None."""
    if bob in QOLDA:
        return {no: (i, nom)
                for i, (nom, raqamlar) in enumerate(QOLDA[bob], 1)
                for no in raqamlar}
    try:
        mod = importlib.import_module("idc_geo_bob%d_kitob" % bob)
    except ModuleNotFoundError:
        return None
    xarita = getattr(mod, "USUL", None)
    if not xarita:
        return None
    db = ulan()
    nomlar = {r["order"]: r["name"] for r in db.execute(
        'SELECT "order", name FROM method_types WHERE subtopic_id = ? '
        'ORDER BY "order"', (subtopic,))}
    db.close()
    return {no: (t, nomlar.get(t, "Misol turi %d" % t))
            for no, t in xarita.items()}


def nazariya_yoli(subtopic: int) -> Path | None:
    db = ulan()
    r = db.execute('SELECT topic_id, "order" FROM subtopics WHERE id = ?',
                   (subtopic,)).fetchone()
    db.close()
    if r is None:
        return None
    p = QOIDALAR / ("topic-%d-qism-%d.tex" % (r["topic_id"], r["order"]))
    return p if p.exists() else None


def qism_nomi(subtopic: int) -> tuple[str, str, str]:
    db = ulan()
    r = db.execute(
        "SELECT s.name qism, t.name_uz_lat mavzu, t.section bolim "
        "FROM subtopics s JOIN topics t ON t.id = s.topic_id WHERE s.id = ?",
        (subtopic,)).fetchone()
    db.close()
    return (r["bolim"] or "", r["mavzu"] or "", r["qism"] or "")


QOSHIMCHA = r"""
%% ── QO'LLANMA QATLAMI (idc_geo_qollanma.py qo'shadi) ──────────
\usepackage[a4paper,left=12mm,right=12mm,top=15mm,bottom=15mm,
            footskip=9mm]{geometry}
\usepackage[framemethod=default]{mdframed}
\definecolor{katakch}{HTML}{AFC3E8}

%% Nazariya fayllari o'zbekcha trigonometrik belgilarni ishlatadi;
%% ba'zi ko'chirmalarda ular e'lon qilinmagan.
\providecommand{\tg}{\operatorname{tg}}
\providecommand{\ctg}{\operatorname{ctg}}
\providecommand{\arctg}{\operatorname{arctg}}
\providecommand{\arcctg}{\operatorname{arcctg}}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize IDC «Geometriya» ·
  @@BOB@@-bob · @@QISM@@}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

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

\newcommand{\usulband}[2]{%
  \noindent\colorbox{usulbg}{%
    \parbox{\dimexpr\textwidth-3.2mm}{\vspace{0.8mm}
      {\naz\small\color{brand}\textbf{#1)~#2}}\vspace{0.8mm}}}%
  \par\vspace{2.5mm}}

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
  % Nazariya tugagan betda joy qolsa, katak maydoni sig'may keyingi
  % betga surilardi -- birinchi savol kataksiz chiqardi. Har savol
  % beti aniq yangi betdan boshlanadi.
  \clearpage
  \sbox{\savolquti}{\begin{minipage}{\textwidth}#1\end{minipage}}%
  \setlength{\qoldiq}{\dimexpr\textheight-\ht\savolquti-\dp\savolquti-7mm}%
  % Savol va katak bitta vbox: alohida qo'yilganda sahifa quruvchisi
  % katakni ba'zan tushirib qoldirardi (1-bobning 1-masalasi).
  \noindent\vbox{%
    \hbox{\usebox{\savolquti}}%
    \vspace{2.5mm}%
    \ifdim\qoldiq>12mm\hbox{\katakband{\textwidth}{\qoldiq}}\fi}%
  \newpage}
"""


def yasa(bob: int, faqat_tex: bool = False) -> tuple[int, int, int]:
    b = BOBLAR[bob]
    asl = MATN / ("IDC_geometriya_%d-mavzu_asl.tex" % bob)
    if not asl.exists():
        print("  %2d-bob: ko'chirma YO'Q (%s)" % (bob, asl.name))
        return (0, 0, 1)

    preambula, masalalar, javoblar, guruhlar = kochirmani_ajrat(asl)
    if len(masalalar) != b.savol:
        print("  OGOH: %d-bobda %d masala topildi, reyestrda %d"
              % (bob, len(masalalar), b.savol))

    bolim, mavzu, qism = qism_nomi(b.subtopic)
    xarita = usul_xaritasi(bob, b.subtopic)
    if xarita is None:
        print("  OGOH: %d-bob uchun usul xaritasi yo'q -- "
              "hamma masala bitta turga tushadi" % bob)

    naz = nazariya_yoli(b.subtopic)
    manba = USMONOV.get(b.subtopic)

    CHIQISH.mkdir(parents=True, exist_ok=True)
    asos = b.fayl_asosi()
    tex = CHIQISH / (asos + ".tex")

    t = [preambula.rstrip(),
         QOSHIMCHA.replace("@@BOB@@", str(bob)).replace("@@QISM@@", qism[:60]),
         "\n\\begin{document}\n"]

    t.append(r"""
{\centering
{\color{kul}\naz\small %s\ \ ·\ \ %s\par}\vspace{1.5mm}
{\color{brand}\naz\LARGE\textbf{%d-bob.\ %s}\par}\vspace{1.5mm}
{\color{kul}\naz\small IDC «Geometriya», %d--%d-betlar\ \ ·\ \ %d masala\par}
\vspace{1mm}{\color{brand}\hrule height 1pt}\par\vspace{4mm}}
""" % (bolim, mavzu, bob, b.nom, b.bet_bosh, b.bet_oxir, len(masalalar)))

    if naz is not None:
        t.append("{\\color{brand}\\naz\\large\\textbf{Nazariya}}"
                 "\\par\\vspace{2mm}\n")
        if manba:
            t.append("{\\color{kul}\\naz\\footnotesize Manba: %s.\\par}"
                     "\\vspace{2mm}\n" % manba)
        t.append("\\input{%s}\n\\newpage\n" % naz.as_posix())

    # Masalalar kitob tartibida. Sarlavha tur o'zgarganda chiqadi, LEKIN
    # tur RAQAMI bir marta beriladi: kitobda bir tur bir necha joyda
    # uchraydi (19-bobda 5-tur 7--10 va 74-masalalarda). Raqam har safar
    # oshirilsa, bitta tur ikki xil raqam bilan chiqib qolardi.
    tur_raqami: dict[int, int] = {}
    oxirgi = None
    for raqam, matn in masalalar:
        ichi = []
        tur = xarita.get(raqam) if xarita else None
        nom = tur[1] if tur else "Bob masalalari"
        kalit = tur[0] if tur else 0
        if kalit != oxirgi:
            oxirgi = kalit
            if kalit not in tur_raqami:
                tur_raqami[kalit] = len(tur_raqami) + 1
            ichi.append("\\usulband{%d}{%s}\n" % (tur_raqami[kalit], nom))
        if raqam in guruhlar:
            ichi.append(guruhlar[raqam] + "\n")
        ichi.append("\\masala{%d} %s\n" % (raqam, matn))
        t.append("\\savolbet{%%\n%s}\n" % "".join(ichi))

    if javoblar:
        t.append(r"""
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par
{\color{kul}\naz\footnotesize IDC «Geometriya», %d-bet\par}\vspace{2mm}}

{\footnotesize
\begin{multicols}{4}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}
""" % (b.bet_oxir, "\n".join("\\item %s" % j for j in javoblar)))

    t.append("\n\\end{document}\n")
    tex.write_text("".join(t), encoding="utf-8")

    if faqat_tex:
        print("  %2d-bob: %s (%d masala, %d tur) -- faqat tex"
              % (bob, asos, len(masalalar), len(tur_raqami)))
        return (len(masalalar), len(tur_raqami), 0)

    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                       cwd=CHIQISH, capture_output=True, text=True,
                       errors="replace")
    log = (CHIQISH / (asos + ".log")).read_text(encoding="utf-8",
                                                errors="replace")
    xato = [x for x in log.splitlines() if x.startswith("! ")]
    over = [x for x in log.splitlines() if "Overfull" in x]
    pdf = CHIQISH / (asos + ".pdf")
    holat = "OK" if not xato and pdf.exists() else "XATO"
    print("  %2d-bob: %-3s %3d masala, %2d tur, javob %3d | "
          "LaTeX xato %d, overfull %d | %s"
          % (bob, holat, len(masalalar), len(tur_raqami), len(javoblar),
             len(xato), len(over), asos + ".pdf"))
    for x in xato[:3]:
        print("        ", x)
    return (len(masalalar), len(tur_raqami), len(xato))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("boblar", nargs="*", type=int)
    ap.add_argument("--hammasi", action="store_true")
    ap.add_argument("--faqat-tex", action="store_true", dest="faqat_tex")
    a = ap.parse_args()
    boblar = sorted(BOBLAR) if a.hammasi else (a.boblar or [])
    if not boblar:
        ap.error("bob raqamini bering yoki --hammasi")

    jami_m = jami_x = 0
    tayyor = []
    for n in boblar:
        m, _, x = yasa(n, a.faqat_tex)
        jami_m += m
        jami_x += x
        if m and not x:
            tayyor.append(n)
    print("\nTayyor: %d bob, %d masala | xatoli: %d"
          % (len(tayyor), jami_m, jami_x))
    print("Papka: %s" % CHIQISH.relative_to(ILDIZ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
