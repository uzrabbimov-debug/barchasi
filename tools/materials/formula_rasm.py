# -*- coding: utf-8 -*-
"""Aralash matn (o'zbekcha + LaTeX) -> shaffof PNG.

Barcha bo'laklar bitta `standalone` hujjatga yig'iladi va bitta xelatex
yurishida chiqariladi — har bo'lak alohida bet. So'ng PyMuPDF bilan
yuqori aniqlikda PNG ga o'giriladi.

LaTeX punkti = PowerPoint punkti, shuning uchun rasm slaydga o'z tabiiy
o'lchamida qo'yiladi va shrift o'lchami aynan mos tushadi.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import fitz

DPI = 320

# LaTeX matn rejimida maxsus belgilar
QOCHISH = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
           "^": r"\textasciicircum{}", "$": r"\$"}

BOSH = r"""\documentclass[multi=preview,border=28pt]{standalone}
\usepackage{fontspec}
\usepackage{amsmath}
\usepackage{unicode-math}
\usepackage{xcolor}
% Matn va formula bitta oilada — Cambria + Cambria Math
\setmainfont{Cambria}
\setmathfont{Cambria Math}
\definecolor{matnrang}{HTML}{0D1230}
\definecolor{formularang}{HTML}{3B4BC8}
\definecolor{oqrang}{HTML}{EEF1F6}
\setlength{\parindent}{0pt}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\begin{document}
"""


def _matn_qochish(s: str) -> str:
    """Formuladan tashqaridagi matnni LaTeX uchun xavfsiz qiladi."""
    s = s.replace("&nbsp;", "~").replace("&thinsp;", "\\,")
    s = s.replace("\\", "")            # HTML qismida qolgan teskari chiziq
    chiq = []
    for c in s:
        chiq.append(QOCHISH.get(c, c))
    return "".join(chiq)


def latexga(s: str, *, formula_rangi: str = "formularang",
            matn_rangi: str = "matnrang") -> str:
    """`matn $formula$ <b>qalin</b>` -> LaTeX qatori."""
    s = s.replace("---", "—")
    bolinish = re.compile(r"(\$\$.*?\$\$|\\\[.*?\\\]|\$[^$]*\$)", re.S)
    chiq = []
    for bolak in bolinish.split(s):
        if not bolak:
            continue
        ich = None
        if bolak.startswith("$$") and bolak.endswith("$$"):
            ich = bolak[2:-2]
        elif bolak.startswith("\\[") and bolak.endswith("\\]"):
            ich = bolak[2:-2]
        elif bolak.startswith("$") and bolak.endswith("$") and len(bolak) > 1:
            ich = bolak[1:-1]
        if ich is not None:
            chiq.append(r"\textcolor{%s}{$%s$}" % (formula_rangi, ich.strip()))
            continue
        # matn qismi: <b>/<em> -> \textbf
        for qism in re.split(r"(</?b>|</?em>)", bolak):
            if qism in ("<b>", "<em>"):
                chiq.append(r"\textbf{")
            elif qism in ("</b>", "</em>"):
                chiq.append("}")
            elif qism:
                chiq.append(_matn_qochish(re.sub(r"<[^>]+>", "", qism)))
    return r"\textcolor{%s}{%s}" % (matn_rangi, "".join(chiq))


class Rasmxona:
    """Bo'laklarni yig'ib, bitta yurishda PNG ga aylantiradi."""

    def __init__(self, papka: Path):
        self.papka = papka
        self.papka.mkdir(parents=True, exist_ok=True)
        self.buyurtma: list[tuple[str, str]] = []      # (kalit, latex)
        self.olcham: dict[str, tuple[float, float]] = {}

    def qosh(self, matn: str, *, pt: float, en_pt: float,
             qalin: bool = False, matn_rangi: str = "matnrang",
             formula_rangi: str = "formularang") -> str:
        """Bo'lakni navbatga qo'yadi va kalitini qaytaradi."""
        tana = latexga(matn, formula_rangi=formula_rangi,
                       matn_rangi=matn_rangi)
        if qalin:
            tana = r"\bfseries " + tana
        kod = (r"\begin{preview}\begin{minipage}{%.1fpt}"
               r"\fontsize{%.1f}{%.1f}\selectfont %s\strut\par"
               r"\end{minipage}\end{preview}" % (en_pt, pt, pt * 1.34, tana))
        kalit = hashlib.md5(kod.encode()).hexdigest()[:16]
        if kalit not in dict(self.buyurtma):
            self.buyurtma.append((kalit, kod))
        return kalit

    def yasa(self) -> None:
        """Bitta xelatex yurishi + PNG larga bo'lish."""
        yetishmagan = [(k, kod) for k, kod in self.buyurtma
                       if not (self.papka / f"{k}.png").exists()]
        if not yetishmagan:
            self._olchamlarni_oq()
            return
        tex = BOSH + "\n".join(kod for _, kod in yetishmagan) + "\n\\end{document}\n"
        with tempfile.TemporaryDirectory() as vaqt:
            ish = Path(vaqt) / "f.tex"
            ish.write_text(tex, encoding="utf-8")
            p = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "f.tex"],
                cwd=vaqt, capture_output=True, text=True, errors="replace")
            pdf = Path(vaqt) / "f.pdf"
            if not pdf.exists():
                xato = [l for l in (p.stdout or "").splitlines()
                        if l.startswith("!")]
                raise SystemExit("xelatex xato: " + str(xato[:6]))
            hujjat = fitz.open(pdf)
            if len(hujjat) != len(yetishmagan):
                raise SystemExit("bet soni mos emas: %d != %d"
                                 % (len(hujjat), len(yetishmagan)))
            from PIL import Image
            k = DPI / 72
            for bet, (kalit, _) in zip(hujjat, yetishmagan):
                pix = bet.get_pixmap(matrix=fitz.Matrix(k, k), alpha=True)
                yol = self.papka / f"{kalit}.png"
                pix.save(yol)
                # standalone betlarni bir xil o'lchamda beradi —
                # siyoh chegarasi bo'yicha o'zimiz kesamiz
                with Image.open(yol) as im:
                    im = im.convert("RGBA")
                    quti = im.getbbox()
                    if quti:
                        chet = int(DPI * 0.012)
                        quti = (max(quti[0] - chet, 0), max(quti[1] - chet, 0),
                                min(quti[2] + chet, im.width),
                                min(quti[3] + chet, im.height))
                        im.crop(quti).save(yol)
            hujjat.close()
        self._olchamlarni_oq()

    def _olchamlarni_oq(self) -> None:
        from PIL import Image
        for kalit, _ in self.buyurtma:
            yol = self.papka / f"{kalit}.png"
            with Image.open(yol) as im:
                w, h = im.size
            self.olcham[kalit] = (w / DPI, h / DPI)     # duymda

    def yol(self, kalit: str) -> Path:
        return self.papka / f"{kalit}.png"


if __name__ == "__main__":
    from vebinar_matematika import ILDIZ
    r = Rasmxona(ILDIZ / "brand" / "vebinar" / "_formula")
    a = r.qosh("Hisoblang: $\\dfrac{3}{\\sqrt{3}}+\\dfrac{1}{2+\\sqrt{3}}$",
               pt=23, en_pt=828)
    b = r.qosh("Nisbat: $\\dfrac{44k^2}{9k}=\\dfrac{44k}{9}$ — bu $k$ ga "
               "bog'liq, <b>yagona son emas</b>.", pt=17, en_pt=850)
    c = r.qosh("$\\sqrt{6+\\sqrt{16-8\\sqrt3}}\\cdot\\left(2\\sqrt3-2\\right)$",
               pt=23, en_pt=828)
    r.yasa()
    for k in (a, b, c):
        print(k, r.olcham[k], r.yol(k).exists())
