# -*- coding: utf-8 -*-
"""Har savolni va har chizmani PNG rasmga aylantiradi.

Rasmlar to'g'ridan-to'g'ri qism-mavzu papkasiga yoziladi:

    testlar/NN-mavzu/NNNN-qism/savol_rasmlari/  savol + chizma + variantlar
    testlar/NN-mavzu/NNNN-qism/chizmalar/       faqat chizma

Rasm nomi MANBADAGI o'ringa bog'langan (`01-kinematika-007.png`,
`m2-47-005.png`), qism-mavzuga emas -- tasnif o'zgarsa ham nom
barqaror qoladi.

Tezlik uchun har qism-mavzuga BITTA hujjat teriladi (har savol --
alohida varaq), keyin `pdfcrop` varaqlarni alohida qirqadi va
`pdftoppm` PNG ga chiqaradi. Har savolga alohida xelatex chaqirilsa
900 dan ortiq marta bo'lardi.

    python tools/materials/testlar_rasm.py              # hammasi
    python tools/materials/testlar_rasm.py 1801 1802    # tanlangan qism
    python tools/materials/testlar_rasm.py --yangi      # rasmi yo'qlar
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat, slug  # noqa: E402
from yangibaza_hujjat import variantlar  # noqa: E402
from testlarni_joylash import rasm_nomi  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
NASHR = ILDIZ / "fanlar" / "fizika" / "testlar"
DPI = 200

# Rasm uchun preambula: sarlavha/kolontitul yo'q, katak yo'q, sahifa tor.
# `pdfcrop` keyin har varaqni mazmuni bo'yicha qirqadi, shuning uchun
# balandlik katta olinadi -- ortiqchasi kesiladi.
# Savol rasmi TOR varaqda (telefonda o'qishga qulay), chizma esa KENG
# varaqda teriladi. 104 mm da ko'p panelli chizma varaqdan chiqib
# ketardi va `pdfcrop` uni kesib tashlardi -- TikZ kodi to'g'ri bo'lsa
# ham rasmda panel yo'qolardi. LaTeX xato bermaydi: jim nuqson.
BOSH = r"""\documentclass[11pt]{article}
\usepackage[paperwidth=@@KEN@@,paperheight=320mm,margin=4mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{array}
\usepackage{tikz}
\usetikzlibrary{calc,positioning,arrows.meta,patterns,angles,quotes,
  decorations.pathreplacing,decorations.markings,decorations.pathmorphing}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}
\definecolor{tzaso}{HTML}{2A2E7A}
\definecolor{tzurg}{HTML}{C2410C}
\definecolor{tzoch}{HTML}{E8EAF6}
\definecolor{tzyash}{HTML}{15803D}
\definecolor{katakch}{HTML}{AFC3E8}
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
\pagestyle{empty}
\linespread{1.06}
\hyphenpenalty=10000 \exhyphenpenalty=10000
\sloppy \emergencystretch=3em
\newlength{\ustun}\setlength{\ustun}{96mm}

\newcommand{\savolraq}[1]{\textbf{#1.}\quad}
\newcommand{\shakl}[1]{\par\vspace{1.5mm}\begin{center}#1\end{center}\vspace{1mm}}

\begin{document}
%% Tor sahifada teng tekislash so'zlar orasini cho'zib yuboradi --
%% rasm o'qishga noqulay bo'ladi. O'ngdan tekislanmasin.
\raggedright
"""


def ter(tex_matni: str, ish: Path, nom: str) -> Path | None:
    """xelatex + pdfcrop. Qirqilgan PDF yo'lini qaytaradi."""
    tex = ish / f"{nom}.tex"
    tex.write_text(tex_matni, encoding="utf-8")
    subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                   cwd=ish, capture_output=True)
    pdf = ish / f"{nom}.pdf"
    if not pdf.exists():
        return None
    log = (ish / f"{nom}.log").read_text(encoding="utf-8", errors="replace")
    xatolar = re.findall(r"^! (.+)$", log, re.M)
    if xatolar:
        print(f"      LaTeX xato {len(xatolar)}: {xatolar[0][:60]}")
    qirqilgan = ish / f"{nom}-crop.pdf"
    subprocess.run(["pdfcrop", "--margins", "6", str(pdf), str(qirqilgan)],
                   capture_output=True, text=True)
    return qirqilgan if qirqilgan.exists() else pdf


SUVBELGI = "@uzzehn_bot"
SHRIFTLAR = ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def _shrift(olcham: int):
    from PIL import ImageFont
    for yol in SHRIFTLAR:
        if Path(yol).exists():
            return ImageFont.truetype(yol, olcham)
    return ImageFont.load_default()


def suvbelgi(png: Path) -> None:
    """Markazda och diagonal + pastki o'ngda kichik `@uzzehn_bot`.

    PDF da suvbelgi `eso-pic` ning orqa qatlamida turadi, bu yerda esa
    unday qatlam yo'q -- PNG allaqachon yassi rasm. Shuning uchun
    «orqada» effekti `darker` aralashtirish bilan olinadi: har piksel
    uchun eng TO'Q qiymat tanlanadi, natijada qora savol matni
    suvbelgi ustidan g'olib chiqadi, suvbelgi esa faqat oq bo'sh
    joylarda ko'rinadi.

    DIQQAT: suvbelgi `pdfcrop` dan KEYIN qo'yiladi. Oldin qo'yilsa
    u butun varaqni to'ldirib, `pdfcrop` ni qirqishdan to'xtatadi va
    har rasm A4 bo'lib qolardi -- LaTeX xato bermaydi, jim nuqson.
    """
    from PIL import Image, ImageChops, ImageDraw

    rasm = Image.open(png).convert("RGB")
    en, bal = rasm.size

    diag = _shrift(max(38, en // 7))
    olch = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    q = olch.textbbox((0, 0), SUVBELGI, font=diag)
    tw, th = q[2] - q[0], q[3] - q[1]
    plita = Image.new("RGB", (tw + 40, th + 40), (255, 255, 255))
    ImageDraw.Draw(plita).text((20, 20 - q[1]), SUVBELGI, font=diag,
                               fill=(228, 228, 228))
    plita = plita.rotate(30, expand=True, resample=Image.BICUBIC,
                         fillcolor=(255, 255, 255))
    fon = Image.new("RGB", (en, bal), (255, 255, 255))
    fon.paste(plita, ((en - plita.width) // 2, (bal - plita.height) // 2))
    rasm = ImageChops.darker(fon, rasm)

    burchak = _shrift(max(13, en // 45))
    chiz = ImageDraw.Draw(rasm)
    q = chiz.textbbox((0, 0), SUVBELGI, font=burchak)
    tw, th = q[2] - q[0], q[3] - q[1]
    chek = max(6, en // 90)
    chiz.text((en - tw - chek, bal - th - chek * 2), SUVBELGI,
              font=burchak, fill=(158, 158, 158))
    rasm.save(png)


def png_ga(pdf: Path, ish: Path, oldqo: str) -> list[Path]:
    subprocess.run(["pdftoppm", "-png", "-r", str(DPI), str(pdf),
                    str(ish / oldqo)], capture_output=True)
    fayllar = sorted(ish.glob(f"{oldqo}-*.png"))
    for p in fayllar:
        suvbelgi(p)
    return fayllar


def qism_rasm(rows: list[sqlite3.Row], papka: Path) -> dict:
    natija = {"savol": 0, "chizma": 0,
              "kutilgan_savol": len(rows),
              "kutilgan_chizma": sum(1 for r in rows if r["shakl"])}
    s_papka, c_papka = papka / "savol_rasmlari", papka / "chizmalar"
    for p in (s_papka, c_papka):
        p.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as t:
        ish = Path(t)
        bolaklar = []
        for r in rows:
            b = r"\savolraq{%d} %s" % (r["manba_raqam"], r["matn"])
            if r["shakl"]:
                b += "\n\\shakl{%s}" % r["shakl"]
            b += variantlar(r["variant_a"], r["variant_b"],
                            r["variant_c"], r["variant_d"])
            bolaklar.append(b)
        pdf = ter(BOSH.replace("@@KEN@@", "104mm")
                  + "\n\\newpage\n".join(bolaklar)
                  + "\n\\end{document}\n", ish, "savol")
        if pdf:
            for i, png in enumerate(png_ga(pdf, ish, "s")):
                if i >= len(rows):
                    break
                shutil.move(str(png), s_papka / rasm_nomi(rows[i]))
                natija["savol"] += 1

        chizmali = [r for r in rows if r["shakl"]]
        if chizmali:
            pdf = ter(BOSH.replace("@@KEN@@", "260mm")
                      + "\n\\newpage\n".join(r["shakl"] for r in chizmali)
                      + "\n\\end{document}\n", ish, "chizma")
            if pdf:
                for i, png in enumerate(png_ga(pdf, ish, "c")):
                    if i >= len(chizmali):
                        break
                    shutil.move(str(png), c_papka / rasm_nomi(chizmali[i]))
                    natija["chizma"] += 1
    return natija


def main() -> int:
    faqat_yangi = "--yangi" in sys.argv
    tanlov = {a for a in sys.argv[1:] if a.isdigit()}
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    guruh: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for r in db.execute("SELECT * FROM savollar WHERE qism_mavzu IS NOT NULL "
                        "ORDER BY qism_mavzu, bolim, manba_raqam"):
        guruh[r["qism_mavzu"]].append(r)

    print(f"{'QISM-MAVZU':<12}{'SAVOL':>12}{'CHIZMA':>10}")
    print("-" * 34)
    jami_s = jami_c = 0
    kam = []
    for q in royxat():
        rows = guruh.get(q["id"], [])
        if not rows or (tanlov and q["id"] not in tanlov):
            continue
        papka = (NASHR / f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}"
                 / q["papka"])
        if faqat_yangi:
            bor = {p.name for p in (papka / "savol_rasmlari").glob("*.png")} \
                if (papka / "savol_rasmlari").exists() else set()
            if all(rasm_nomi(r) in bor for r in rows):
                continue
        n = qism_rasm(rows, papka)
        jami_s += n["savol"]
        jami_c += n["chizma"]
        tola = (n["savol"] == n["kutilgan_savol"]
                and n["chizma"] == n["kutilgan_chizma"])
        if not tola:
            kam.append(q["id"])
        print(f"{' ' if tola else '!'}{q['id']:<11}"
              f"{n['savol']:>5}/{n['kutilgan_savol']:<6}"
              f"{n['chizma']:>4}/{n['kutilgan_chizma']:<5}", flush=True)
    print("-" * 34)
    print(f"{'JAMI':<12}{jami_s:>12}{jami_c:>10}")
    if kam:
        print(f"\nto'liq chiqmagan: {', '.join(kam)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
