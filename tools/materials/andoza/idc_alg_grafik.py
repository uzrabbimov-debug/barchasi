# -*- coding: utf-8 -*-
"""Koordinata tekisligidagi funksiya grafiklari uchun TikZ yordamchisi.

IDC-2 ning "Funksiya" mavzularida masala shartining O'ZI chizma
bo'lgan savollar bor (grafikka qarab funksiyani tanlash). Bu
yerdagi `grafik()` shunday chizmalarni yasaydi: o'qlar, bo'linma
belgilari, yengil to'r va funksiya egri chizig'i.

Funksiya TikZ ning `plot` sintaksisida beriladi (`\\x` --- argument),
masalan: `"(\\x)^2 - 2"`, `"abs(\\x) - 3"`, `"2^(\\x) - 1"`.
"""
from __future__ import annotations

TO_R = "black!14"


def _oq(xmin, xmax, ymin, ymax) -> list:
    s = ["\\draw[%s,line width=0.3pt] (%.2f,%.2f) grid (%.2f,%.2f);"
         % (TO_R, xmin, ymin, xmax, ymax)]
    s.append("\\draw[->,line width=0.7pt] (%.2f,0) -- (%.2f,0)"
             " node[right,font=\\tiny] {$x$};" % (xmin - 0.15, xmax + 0.35))
    s.append("\\draw[->,line width=0.7pt] (0,%.2f) -- (0,%.2f)"
             " node[above,font=\\tiny] {$y$};" % (ymin - 0.15, ymax + 0.35))
    for x in range(int(xmin), int(xmax) + 1):
        if x == 0:
            continue
        s.append("\\draw[line width=0.4pt] (%d,-0.07) -- (%d,0.07)"
                 " node[below=1.5pt,font=\\tiny] {$%d$};" % (x, x, x))
    for y in range(int(ymin), int(ymax) + 1):
        if y == 0:
            continue
        s.append("\\draw[line width=0.4pt] (-0.07,%d) -- (0.07,%d)"
                 " node[left=1.5pt,font=\\tiny] {$%d$};" % (y, y, y))
    return s


def grafik(bolaklar, *, xmin=-3.0, xmax=3.0, ymin=-3.0, ymax=4.0,
           yozuv=True, masshtab: float = 0.52) -> str:
    """Funksiya grafigi.

    `bolaklar` --- [(ifoda, x_bosh, x_oxir), ...]. Har bo'lak alohida
    chiziladi (giperbola shoxlari uchun ikkita bo'lak beriladi).
    `yozuv`    --- o'ng tomonda "$y=f(x)$" yozuvi.
    """
    s = _oq(xmin, xmax, ymin, ymax)
    s.append("\\clip (%.2f,%.2f) rectangle (%.2f,%.2f);"
             % (xmin - 0.45, ymin - 0.45, xmax + 0.5, ymax + 0.5))
    for ifoda, a, b in bolaklar:
        s.append("\\draw[line width=0.9pt,smooth,samples=120,"
                 "domain=%.3f:%.3f] plot (\\x,{%s});" % (a, b, ifoda))
    if yozuv:
        s.append("\\node[font=\\tiny,anchor=north east] at (%.2f,%.2f)"
                 " {$y=f(x)$};" % (xmax + 0.4, ymax + 0.4))
    return ("\\begin{tikzpicture}[scale=%.2f,baseline=0pt]\n%s\n"
            "\\end{tikzpicture}" % (masshtab, "\n".join(s)))


def egri(nuqtalar, *, xmin=-3.0, xmax=3.0, ymin=-3.0, ymax=4.0,
         yozuv=True, masshtab: float = 0.52) -> str:
    """Berilgan nuqtalardan o'tuvchi silliq egri chiziq.

    Kitobda formulasi berilmagan (faqat grafikdan o'qiladigan)
    funksiyalar uchun: chizma kitobdagi nuqtalardan o'tkaziladi.
    """
    s = _oq(xmin, xmax, ymin, ymax)
    s.append("\\clip (%.2f,%.2f) rectangle (%.2f,%.2f);"
             % (xmin - 0.45, ymin - 0.45, xmax + 0.5, ymax + 0.5))
    ip = " ".join("(%.2f,%.2f)" % p for p in nuqtalar)
    s.append("\\draw[line width=0.9pt,smooth] plot coordinates {%s};" % ip)
    if yozuv:
        s.append("\\node[font=\\tiny,anchor=north east] at (%.2f,%.2f)"
                 " {$y=f(x)$};" % (xmax + 0.4, ymax + 0.4))
    return ("\\begin{tikzpicture}[scale=%.2f,baseline=0pt]\n%s\n"
            "\\end{tikzpicture}" % (masshtab, "\n".join(s)))
