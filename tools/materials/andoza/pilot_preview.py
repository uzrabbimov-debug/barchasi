# -*- coding: utf-8 -*-
"""Katak rejimini solishtirish uchun 3 betlik preview.

Ikki fayl chiqadi, ikkalasining MAZMUNI bir xil:

  PREVIEW_A_tasdiqlangan.pdf  -- 2026-09-09 da tasdiqlangan pilot:
                                 katak faqat misolning ish maydonida.
  PREVIEW_B_katak-foni.pdf    -- taklif: katak butun betning foni.

Betlar: 1) nazariya, 2) ikki mashq savoli, 3) bitta murakkab savol.

    python tools/materials/andoza/pilot_preview.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pilot_workbook as P  # noqa: E402

CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / "pilot" / "preview"

# 2-bet: ikki mashq savoli (B). 3-bet: bitta murakkab savol (E).
TANLOV = [(5, "B"), (6, "B"), (84, "E")]

# ── Tasdiqlangan pilotdagi misol qatori (katak faqat ish maydonida) ──
TASDIQ_QATOR = r"""\newcommand{\misolQator}[2]{%
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti+#2}%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\chapbal}}%
    \usebox{\chapquti}\end{minipage}%
  \par\vspace{3mm}}"""

# ── Taklif: katak butun betning foni ────────────────────────────
FON_QATOR = r"""\newcommand{\katakFon}{\begin{tikzpicture}[overlay]
    \draw[katakch, line width=0.2pt, opacity=0.5, step=5mm]
      (5mm,16mm) grid (205mm,265mm);
    \draw[katakch, line width=0.45pt, opacity=0.75, step=25mm]
      (5mm,16mm) grid (205mm,265mm);
  \end{tikzpicture}}
\AddToShipoutPictureBG{\AtPageLowerLeft{\katakFon}}
\newcommand{\misolQator}[2]{%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}%
  \par\vspace{\dimexpr#2+3mm}}"""

# Tasdiqlangan variantda nazariya yonidagi katak 1-betda chiziladi;
# fon variantida u umumiy fonning bir qismi, alohida kerak emas.
NAZ_KATAK = r"""\AddToShipoutPictureBG{\AtPageLowerLeft{%
  \ifnum\value{page}=1 \katakOngChiz\fi}}"""


def yasa(rejim: str) -> Path:
    CHIQISH.mkdir(parents=True, exist_ok=True)
    masalalar = P.asldan_oqi()
    us = P.usullar()
    import idc_geo_bob10_kitob as K

    bosh = P.BOSH.replace("BOLIMNOMI", P.BOLIM)
    if rejim == "fon":
        assert TASDIQ_QATOR in bosh
        bosh = bosh.replace(TASDIQ_QATOR, FON_QATOR)
        bosh = bosh.replace(NAZ_KATAK, "")

    t = [bosh, P.makroslar(), "",
         "\\begin{document}",
         "\\mavzu{%s}" % P.MAVZU,
         "\\qism{%s}" % P.QISM,
         "\\nazariya{Uchburchaklar o'xshashligi}{%s}" % P.NAZARIYA,
         "\\clearpage"]

    oxirgi, k, tartib = None, 0, 0
    for i, (n, tur) in enumerate(TANLOV):
        if n == 84:                       # 3-bet: murakkab savol yolg'iz
            t.append("\\clearpage")
        k += 1
        matn, chizma = masalalar[n]
        u = K.USUL[n]
        ich = ["\\begin{misolblok}"]
        if u != oxirgi:
            oxirgi = u
            tartib += 1
            mt_id, nom, qiy = us[u]
            ich.append("\\usul{%d}{%s}{%s}" % (tartib, nom, qiy))
        savol = ["\\misol{%d}%s" % (k, matn),
                 "\\chizma{%s}" % chizma if chizma else "\\chizmaJoy"]
        ich.append("\\misolQator{%s}{%s}" % ("\n".join(savol), P.MAYDON[tur][0]))
        ich.append("\\end{misolblok}")
        t.append("\n".join(ich))

    t.append("\\end{document}")
    nom = ("PREVIEW_A_tasdiqlangan" if rejim == "tasdiq"
           else "PREVIEW_B_katak-foni")
    tex = CHIQISH / (nom + ".tex")
    tex.write_text("\n".join(t) + "\n", encoding="utf-8")
    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                       cwd=CHIQISH, capture_output=True, text=True,
                       errors="replace")
    return tex.with_suffix(".pdf")


if __name__ == "__main__":
    for r in ("tasdiq", "fon"):
        p = yasa(r)
        print("tayyor:", p.relative_to(ILDIZ), p.exists())
