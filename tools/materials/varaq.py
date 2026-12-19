# -*- coding: utf-8 -*-
"""Mavzu bo'yicha ishchi varaq (worksheet) yasaydi.

Har qism mavzu uchun:
  - o'ngda NAZARIYA bloki (qoidalar `materials/qoidalar/topic-<id>.tex` dan),
  - chapda 8 ta misol: oson -> qiyin, har "daraja" uchun ikkitadan,
  - har misoldan keyin mutaxassis ishlashi uchun ochiq joy.

Yechim va javob bosilmaydi; qiyinlik so'zlari ("sodda", "og'ir") ham
yozilmaydi -- misollar shunchaki osondan qiyinga qarab tartiblanadi.

Ishlatish:
    python tools/materials/varaq.py 170
    python tools/materials/varaq.py 170 --misol 8 --chiqish materials

Qoidalar fayli bo'lmasa, `method_types.canonical_template` dan vaqtinchalik
fayl yaratiladi va uning boshiga ogohlantirish yoziladi -- keyin uni
kitobdagi ta'riflar bilan almashtirish kifoya, skriptga tegilmaydi.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import subprocess
import tempfile
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QOIDALAR = ILDIZ / "materials" / "qoidalar"

# Bazada uch daraja bor (oson / o'rta / qiyin), varaqda esa to'rt bosqich
# kerak. O'rta daraja ikki bosqichga bo'linadi -- shunda ramp silliq chiqadi.
BOSQICHLAR = ["oson", "o'rta", "o'rta", "qiyin"]

# Ishlash uchun ochiq joy: misol qiyinlashgani sari kengayadi.
JOY_MM = [28, 30, 34, 36, 40, 44, 48, 52]


# ─────────────────────────── baza ───────────────────────────

def ulan() -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def daraja(x: str | None) -> str:
    """Bazada 'o‘rta' (U+2018) varianti ham uchraydi -- birxillashtiramiz."""
    return (x or "").replace("\u2018", "'").replace("\u2019", "'").strip()


def savollar(db, subtopic_id: int) -> dict[str, list[sqlite3.Row]]:
    """Qism mavzu savollarini darajalar bo'yicha guruhlaydi.

    Rasm talab qiladigan savollar olinmaydi: varaqda faqat matn bo'ladi.
    """
    rows = db.execute(
        """SELECT q.id, q.latex_body, q.answer_key, q.answer_explanation,
                  q.difficulty_level,
                  q.source_book, q.source_page_book, q.method_type_id,
                  m."order" AS m_order, m.name AS m_name
           FROM question_bank_v2 q
           JOIN method_types m ON m.id = q.method_type_id
           WHERE m.subtopic_id = ?
             AND q.status = 'qc_passed'
             AND q.qc_visual = 'pass' AND q.qc_answer = 'pass'
             AND (q.figure_kind IS NULL OR q.figure_kind IN ('', 'none'))
           ORDER BY m."order", q.id""",
        (subtopic_id,)).fetchall()

    guruh: dict[str, list[sqlite3.Row]] = {"oson": [], "o'rta": [], "qiyin": []}
    for r in rows:
        guruh.setdefault(daraja(r["difficulty_level"]), []).append(r)
    return guruh


def tanla(guruh: dict[str, list], nechta: int) -> list[sqlite3.Row]:
    """Osondan qiyinga qarab `nechta` savol tanlaydi.

    Bir usul turidan ikki marta olinmaydi (imkon boricha) -- shunda sakkiz
    misol qism mavzuning turli usullarini qamrab oladi. Daraja yetmasa,
    qo'shni darajadan to'ldiriladi.
    """
    olingan, ishlatilgan_usul = [], set()
    kerak = {d: BOSQICHLAR.count(d) * nechta // len(BOSQICHLAR) for d in set(BOSQICHLAR)}

    for d in ["oson", "o'rta", "qiyin"]:
        nomzodlar = guruh.get(d, [])
        # avval hali ishlatilmagan usullardan
        for r in nomzodlar:
            if len([x for x in olingan if daraja(x["difficulty_level"]) == d]) >= kerak.get(d, 0):
                break
            if r["method_type_id"] in ishlatilgan_usul:
                continue
            olingan.append(r)
            ishlatilgan_usul.add(r["method_type_id"])
        # yetmasa, takroriy usuldan ham
        for r in nomzodlar:
            if len([x for x in olingan if daraja(x["difficulty_level"]) == d]) >= kerak.get(d, 0):
                break
            if r not in olingan:
                olingan.append(r)

    # umumiy son yetmasa, qolgan har qanday savol bilan to'ldiramiz
    if len(olingan) < nechta:
        for d in ["o'rta", "qiyin", "oson"]:
            for r in guruh.get(d, []):
                if len(olingan) >= nechta:
                    break
                if r not in olingan:
                    olingan.append(r)

    tartib = {"oson": 0, "o'rta": 1, "qiyin": 2}
    olingan.sort(key=lambda r: (tartib.get(daraja(r["difficulty_level"]), 1), r["m_order"]))
    return olingan[:nechta]


# ─────────────────────────── qoidalar ───────────────────────────

def qoida_fayli(db, topic_id: int) -> Path:
    """Mavzu qoidalari faylini qaytaradi; bo'lmasa vaqtinchalik yaratadi."""
    yol = QOIDALAR / f"topic-{topic_id}.tex"
    if yol.exists():
        return yol

    QOIDALAR.mkdir(parents=True, exist_ok=True)
    qismlar = db.execute(
        'SELECT id, "order", name FROM subtopics WHERE topic_id=? ORDER BY "order"',
        (topic_id,)).fetchall()

    satrlar = [
        "% ⚠️ VAQTINCHALIK: bu qoidalar bazadagi `canonical_template` dan",
        "%    avtomatik yig'ilgan. Kitobdagi ta'riflar bilan almashtiring —",
        "%    skriptga tegish shart emas, faqat shu faylni tahrirlang.",
        "%",
        "%    Har qism mavzu uchun \\qoidalar{<tartib raqami>}{...} bloki.",
        "",
    ]
    for q in qismlar:
        satrlar.append('\\qoidalar{%d}{%s}{%%' % (q["order"], matn_himoya(q["name"])[:60]))
        satrlar.append("\\begin{qoida}")
        for m in db.execute(
                'SELECT name, canonical_template FROM method_types '
                'WHERE subtopic_id=? ORDER BY "order"', (q["id"],)):
            shablon = (m["canonical_template"] or "").strip()
            satrlar.append("\\item %s" % (matn_himoya(shablon) or matn_himoya(m["name"])))
        satrlar.append("\\end{qoida}}")
        satrlar.append("")
    yol.write_text("\n".join(satrlar), encoding="utf-8")
    print(f"  ⚠️  qoidalar fayli yaratildi (vaqtinchalik): {yol.relative_to(ILDIZ)}")
    return yol


def tana_tozala(s: str) -> str:
    """Savol tanasini varaqqa moslaydi.

    Bankdagi javob variantlari `\\medskip` dan keyin `tabular` bilan
    beriladi. Agar oldidan xatboshi tugamasa, jadval matn qatoriga qo'shilib
    o'ngga suzib ketadi -- shuning uchun majburiy `\\par` qo'yamiz.
    """
    s = s.strip()
    s = re.sub(r"\s*\\medskip\s*\\begin\{tabular\}",
               "\n\\\\par\\\\medskip\n\\\\noindent\\\\begin{tabular}", s)
    return keng_formula(s)


def keng_formula(s: str) -> str:
    """`multline*` / `gather*` bloklarini ustunga sig'adigan qilib qayta yozadi.

    Bank savollari 82 mm li ustun uchun yozilgan: uzun ko'paytma `multline*`
    bilan ikkiga bo'lingan. A4 varaqda bu blok oxirgi qatorni o'ng chekkaga
    itarib yuboradi. Shuning uchun qatorlarni birlashtiramiz va butun
    ifodani kerak bo'lsa ustun eniga siqamiz.
    """
    def bitta(m):
        ich = m.group(1).strip()
        # "\cdot{} \\ {}\cdot" — uzilish joyida amal belgisi ikki marta
        # takrorlanadi; birlashtirganda bittasi qoladi.
        ich = re.sub(r"(\\[a-zA-Z]+)\{\}\s*\\\\\s*\{\}\1", r"\1", ich)
        ich = re.sub(r"\{\}\s*\\\\\s*\{\}", " ", ich)
        ich = re.sub(r"\\\\", " ", ich)
        ich = " ".join(ich.split())
        return ("\\par\\medskip\n\\noindent\\begin{center}\n"
                "\\resizebox{\\ifdim\\width>\\linewidth \\linewidth"
                "\\else\\width\\fi}{!}{$\\displaystyle %s$}\n"
                "\\end{center}\\par" % ich)

    return re.sub(r"\\begin\{(?:multline|gather|align)\*?\}(.*?)\\end\{(?:multline|gather|align)\*?\}",
                  bitta, s, flags=re.S)


def matn_himoya(s: str) -> str:
    """Oddiy matnni LaTeX uchun xavfsiz qiladi va formulalarni $...$ ga oladi."""
    s = s.replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")
    s = s.replace("·", r"$\cdot$").replace("≥", r"$\geq$").replace("≤", r"$\leq$")
    s = s.replace("−", "-").replace("⇒", r"$\Rightarrow$").replace("²", r"$^2$")
    s = s.replace("_", r"\_").replace("^", r"\^{}")
    return s


# ─────────────────────────── LaTeX ───────────────────────────

BOSH = r"""% ═══════════════════════════════════════════════════════════════
%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%  Qayta yasash:  python tools/materials/varaq.py @@TOPIC@@
%  Qoidalar:      materials/qoidalar/topic-@@TOPIC@@.tex
% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
\usepackage[a4paper,margin=14mm,top=13mm,bottom=13mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}

\setmainfont{Latin Modern Roman}       % misollar — savol bankasi shrifti
\newfontfamily\naz{Latin Modern Sans}  % nazariya — boshqacha shrift

\definecolor{brand}{HTML}{2A2E7A}      % mavzu nomlari — bitta rang
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}

\pagestyle{empty}
\setlength{\parindent}{0pt}
\linespread{1.1}

\newcommand{\mavzu}[2]{%
  \begin{center}
    {\color{kul}\footnotesize\naz #1\par}\vspace{2mm}
    {\color{brand}\bfseries\LARGE #2\par}
  \end{center}
  \vspace{1mm}{\color{brand}\hrule height 1pt}\vspace{5mm}}

\newcommand{\qism}[2]{%
  \vspace{1mm}{\color{brand}\bfseries\large #1)~#2\par}
  \vspace{1.5mm}{\color{nazbr}\hrule height .8pt}\vspace{4mm}}

\newcommand{\misol}[1]{\textbf{#1.}\quad}
\newcommand{\joy}[1]{\par\vspace{#1}\vspace{6mm}}
% Yechimli variantda ish joyi o'rniga yechim va javob bosiladi.
\newcommand{\yechim}[2]{\par\vspace{1.4mm}%
  {\leftskip4mm\textit{Yechilishi.}~#1\par}%
  \vspace{.6mm}{\leftskip4mm\textbf{Javob:}~#2\par}\vspace{4mm}}

% Sarlavha kitobdagi bo'lim nomi bo'ladi — qoidalar faylida beriladi.
\newcommand{\nazariya}[2]{%
  \fcolorbox{nazbr}{nazbg}{%
    \parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{%
      \naz\small\vspace{1mm}
      {\color{brand}\bfseries #1}\par\vspace{2mm}
      #2\vspace{1mm}}}}

\newenvironment{qoida}
  {\begin{itemize}[leftmargin=3.6mm,itemsep=1.7mm,topsep=0pt,
                   label=\textcolor{brand}{\textbullet}]}
  {\end{itemize}}

% Qoidalar fayli \qoidalar{N}{...} ko'rinishida yoziladi; ularni
% \csname ... \endcsname orqali kerakli joyda chaqiramiz.
\newcommand{\qoidalar}[3]{%
  \expandafter\gdef\csname qoidaS@#1\endcsname{#2}%
  \expandafter\gdef\csname qoida@#1\endcsname{#3}}
\newcommand{\qoidaBlok}[1]{%
  \nazariya{\csname qoidaS@#1\endcsname}{\csname qoida@#1\endcsname}}

% Yuqori qism: chapda dastlabki misollar, o'ngda nazariya.
% Suzuvchi blok (wrapfig) ishlatilmaydi — u sahifa uzilishida siljib,
% keyingi sahifadagi blok bilan ustma-ust tushardi.
\newenvironment{chap}{\noindent\begin{minipage}[t]{.60\textwidth}}{\end{minipage}\hfill}
\newenvironment{ong}{\begin{minipage}[t]{.365\textwidth}\vspace{0pt}}{\end{minipage}\par\vspace{7mm}}

\input{@@QOIDALAR@@}

\begin{document}
\mavzu{@@BOLIM@@}{@@MAVZU@@}
"""


def misol_ortidan(r, joy_mm: int, yechimli: bool) -> str:
    """Misoldan keyin nima keladi: ish joyimi yoki yechimmi."""
    if not yechimli:
        return "\\joy{%dmm}" % joy_mm
    izoh = (r["answer_explanation"] or "").strip() or "---"
    return "\\yechim{%s}{%s}" % (izoh, r["answer_key"] or "---")


def varaq(topic_id: int, nechta: int, chiqish: Path, yechimli: bool = False) -> Path:
    db = ulan()
    t = db.execute(
        "SELECT id, name_uz_lat, section_no FROM topics WHERE id=?", (topic_id,)).fetchone()
    if not t:
        sys.exit(f"topic {topic_id} topilmadi")

    qfayl = qoida_fayli(db, topic_id)
    chiqish.mkdir(parents=True, exist_ok=True)

    # LaTeX matnida "%" ko'p (izohlar), shuning uchun %-formatlash emas,
    # belgili o'rin egallar ishlatiladi.
    bosh = BOSH
    for kalit, qiymat in {
        "@@TOPIC@@": str(topic_id),
        "@@QOIDALAR@@": qfayl.as_posix(),
        "@@BOLIM@@": f"{t['section_no']}-bo'lim \\textperiodcentered{{}} Matematika",
        "@@MAVZU@@": t["name_uz_lat"],
    }.items():
        bosh = bosh.replace(kalit, qiymat)
    tana = [bosh]

    qismlar = db.execute(
        'SELECT id, "order", name FROM subtopics WHERE topic_id=? ORDER BY "order"',
        (topic_id,)).fetchall()

    hisobot = []
    for i, q in enumerate(qismlar):
        tanlangan = tanla(savollar(db, q["id"]), nechta)
        hisobot.append((q["order"], q["name"], len(tanlangan), tanlangan))

        if i:
            tana.append("\n\\newpage\n")
        tana.append("\\qism{%d}{%s}\n\n" % (q["order"], matn_himoya(q["name"])))

        # dastlabki ikki misol nazariya bloki yonida
        tana.append("\\begin{chap}\n")
        for n, r in enumerate(tanlangan[:2], 1):
            tana.append("\\misol{%d} %s\n%s\n\n"
                        % (n, tana_tozala(r["latex_body"]),
                           misol_ortidan(r, JOY_MM[n - 1], yechimli)))
        tana.append("\\end{chap}\n\\begin{ong}\n\\qoidaBlok{%d}\n\\end{ong}\n\n" % q["order"])

        # qolganlari butun enda
        for n, r in enumerate(tanlangan[2:], 3):
            tana.append("\\misol{%d} %s\n%s\n\n"
                        % (n, tana_tozala(r["latex_body"]),
                           misol_ortidan(r, JOY_MM[min(n - 1, len(JOY_MM) - 1)], yechimli)))

    tana.append("\\end{document}\n")

    nom = f"mavzu-{topic_id}-{slug(t['name_uz_lat'])}"
    if yechimli:
        nom += "-yechimli"
    tex = chiqish / f"{nom}.tex"
    tex.write_text("".join(tana), encoding="utf-8")
    return tex, hisobot


def slug(s: str) -> str:
    s = s.lower().replace("'", "").replace("‘", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")[:40]


def yig(tex: Path) -> Path | None:
    """xelatex bilan PDF yasaydi.

    Yig'ish vaqtinchalik papkada boradi: agar tayyor PDF ko'ruvchida ochiq
    bo'lsa, xelatex uni yoza olmay xato berardi (va eski fayl turgani uchun
    modul "tayyor" deb yolg'on aytardi).
    """
    if not shutil.which("xelatex"):
        print("  xelatex topilmadi — faqat .tex yasaldi")
        return None

    with tempfile.TemporaryDirectory() as vaqt:
        ish = Path(vaqt) / tex.name
        ish.write_text(tex.read_text(encoding="utf-8"), encoding="utf-8")
        for _ in range(2):            # ikki yurish
            p = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", ish.name],
                cwd=vaqt, capture_output=True, text=True, errors="replace")

        chiqib_pdf = ish.with_suffix(".pdf")
        if not chiqib_pdf.exists():
            xato = [l for l in (p.stdout or "").splitlines() if l.startswith("!")]
            print("  XATO:", xato[:3] or "PDF yasalmadi")
            return None

        # chetdan chiqib ketgan qatorlar — jimgina o'tkazib yubormaymiz
        log = ish.with_suffix(".log")
        if log.exists():
            chiqib = log.read_text(encoding="utf-8", errors="replace").count("Overfull \\hbox")
            if chiqib:
                print(f"  ⚠️  {chiqib} ta qator ustundan chiqib ketgan (Overfull hbox)")

        nishon = tex.with_suffix(".pdf")
        try:
            shutil.copyfile(chiqib_pdf, nishon)
        except PermissionError:
            nishon = tex.with_name(tex.stem + "-yangi.pdf")
            shutil.copyfile(chiqib_pdf, nishon)
            print(f"  ⚠️  {tex.stem}.pdf band (ko'ruvchida ochiq) — "
                  f"natija {nishon.name} ga saqlandi")
        return nishon


def main() -> None:
    p = argparse.ArgumentParser(description="Mavzu bo'yicha ishchi varaq yasaydi")
    p.add_argument("topic_id", type=int, help="topics.id (masalan 170)")
    p.add_argument("--misol", type=int, default=8, help="har qism mavzuga misol soni")
    p.add_argument("--chiqish", default="materials", help="chiqish papkasi")
    p.add_argument("--yechim", action="store_true",
                   help="ish joyi o'rniga yechim va javob bilan alohida PDF")
    a = p.parse_args()

    tex, hisobot = varaq(a.topic_id, a.misol, ILDIZ / a.chiqish, a.yechim)
    print(f"\n{tex.relative_to(ILDIZ)}")
    for order, nom, soni, tanlangan in hisobot:
        belgi = "OK " if soni == a.misol else "KAM"
        print(f"  {belgi} {order}) {soni}/{a.misol} misol — {nom[:56]}")
        if soni < a.misol:
            print(f"       bazada yetarli savol yo'q — qolganini qo'lda qo'shish kerak")
    pdf = yig(tex)
    if pdf:
        print(f"\n{pdf.relative_to(ILDIZ)} tayyor")


if __name__ == "__main__":
    main()
