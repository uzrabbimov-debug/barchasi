# -*- coding: utf-8 -*-
"""Silindr chizmalari uchun umumiy TikZ yordamchisi.

STEREOMETRIYA to'plamining 8-mavzusi ("Silindr") uchun. Silindr
tik holatda, asoslari ellips ko'rinishida chiziladi:

    ustki asos --- (0, h) markazli ellips (yarim o'qlar r va RY*r)
    pastki asos --- (0, 0) markazli ellips; orqa yarmi punktir.

Aylanadagi nuqtalar burchak (gradus) bilan beriladi: 0 --- o'ng,
180 --- chap, 90 --- orqa, 270 --- old.
"""
from __future__ import annotations

import math

RY = 0.32          # ellips yarim o'qlari nisbati
PUNKTIR = "dashed,line width=0.45pt"
QALIN = "line width=1.0pt"


def _n(p) -> str:
    return "(%.2f,%.2f)" % (p[0], p[1])


def _aylana(r: float, z: float, burchak: float):
    a = math.radians(burchak)
    return (r * math.cos(a), z + RY * r * math.sin(a))


def _gavda(r: float, h: float) -> list:
    s = []
    s.append("\\draw %s ellipse (%.2f and %.2f);"
             % (_n((0.0, h)), r, RY * r))
    s.append("\\draw %s arc (180:360:%.2f and %.2f);"
             % (_n((-r, 0.0)), r, RY * r))
    s.append("\\draw[%s] %s arc (180:0:%.2f and %.2f);"
             % (PUNKTIR, _n((-r, 0.0)), r, RY * r))
    s.append("\\draw %s -- %s;" % (_n((-r, 0.0)), _n((-r, h))))
    s.append("\\draw %s -- %s;" % (_n((r, 0.0)), _n((r, h))))
    return s


def _nuqtalar(r: float, h: float, nuqta) -> dict:
    u = {}
    for nom, (qayer, burchak) in (nuqta or {}).items():
        if qayer == "u":
            u[nom] = _aylana(r, h, burchak)
        elif qayer == "p":
            u[nom] = _aylana(r, 0.0, burchak)
        elif qayer == "mu":
            u[nom] = (0.0, h)
        elif qayer == "mp":
            u[nom] = (0.0, 0.0)
        elif qayer == "xy":
            u[nom] = tuple(burchak)
        else:
            raise ValueError("noma'lum joy: %s" % qayer)
    return u


def _yozuvlar(u, chiziq, yoz, belgi) -> list:
    s = []
    for a, b, uslub in chiziq or ():
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "", _n(u[a]), _n(u[b])))
    for nom, (x, y) in u.items():
        joy = belgi.get(nom, "above")
        s.append("\\fill %s circle (1.1pt);" % _n((x, y)))
        s.append("\\node[font=\\tiny,%s=1.5pt] at %s {$%s$};"
                 % (joy, _n((x, y)), nom))
    for a, b, matn, dx, dy in yoz or ():
        m = ((u[a][0] + u[b][0]) / 2.0 + dx,
             (u[a][1] + u[b][1]) / 2.0 + dy)
        s.append("\\node[font=\\tiny,inner sep=1pt] at %s {%s};"
                 % (_n(m), matn))
    return s


def _ram(s, masshtab: float) -> str:
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def silindr(r: float = 1.5, h: float = 3.0, *, nuqta=None, chiziq=(),
            yoz=(), belgi=None, erkin=(), masshtab: float = 0.78) -> str:
    """Tik silindr.

    `nuqta` --- nom -> ("u"|"p"|"mu"|"mp", burchak).
    `chiziq`, `yoz` --- nuqta nomlari orqali.
    `belgi`  --- nom -> yozuv joyi ("above", "below left", ...).
    `erkin`  --- (x, y, matn) --- ixtiyoriy joyga yozuv.
    """
    s = _gavda(r, h)
    u = _nuqtalar(r, h, nuqta)
    s += _yozuvlar(u, chiziq, yoz, belgi or {})
    for x, y, matn in erkin:
        s.append("\\node[font=\\tiny,inner sep=1pt] at %s {%s};"
                 % (_n((x, y)), matn))
    return _ram(s, masshtab)


def quvur(r1: float, r2: float, h: float, *, nuqta=None, chiziq=(),
          yoz=(), belgi=None, masshtab: float = 0.78) -> str:
    """Ichma-ich joylashgan ikkita silindr (metall quvurlar)."""
    s = _gavda(r1, h)
    s.append("\\draw %s ellipse (%.2f and %.2f);"
             % (_n((0.0, h)), r2, RY * r2))
    s.append("\\draw[%s] %s ellipse (%.2f and %.2f);"
             % (PUNKTIR, _n((0.0, 0.0)), r2, RY * r2))
    s.append("\\draw %s -- %s;" % (_n((-r2, 0.0)), _n((-r2, h))))
    s.append("\\draw %s -- %s;" % (_n((r2, 0.0)), _n((r2, h))))
    u = {}
    for nom, (qayer, burchak) in (nuqta or {}).items():
        rr = r2 if qayer.endswith("2") else r1
        u.update(_nuqtalar(rr, h, {nom: (qayer.rstrip("2"), burchak)}))
    s += _yozuvlar(u, chiziq, yoz, belgi or {})
    return _ram(s, masshtab)


def ogma(r: float, h: float, siljish: float, *, nuqta=None, chiziq=(),
         yoz=(), belgi=None, masshtab: float = 0.78) -> str:
    """Og'ma silindr: ustki asos `siljish` ga o'ngga surilgan."""
    s = []
    s.append("\\draw %s ellipse (%.2f and %.2f);"
             % (_n((siljish, h)), r, RY * r))
    s.append("\\draw %s arc (180:360:%.2f and %.2f);"
             % (_n((-r, 0.0)), r, RY * r))
    s.append("\\draw[%s] %s arc (180:0:%.2f and %.2f);"
             % (PUNKTIR, _n((-r, 0.0)), r, RY * r))
    s.append("\\draw %s -- %s;"
             % (_n((-r, 0.0)), _n((siljish - r, h))))
    s.append("\\draw %s -- %s;" % (_n((r, 0.0)), _n((siljish + r, h))))
    u = {}
    for nom, (qayer, burchak) in (nuqta or {}).items():
        if qayer == "u":
            x, y = _aylana(r, h, burchak)
            u[nom] = (x + siljish, y)
        elif qayer == "p":
            u[nom] = _aylana(r, 0.0, burchak)
        elif qayer == "mu":
            u[nom] = (siljish, h)
        elif qayer == "mp":
            u[nom] = (0.0, 0.0)
        elif qayer == "xy":
            u[nom] = burchak
    s += _yozuvlar(u, chiziq, yoz, belgi or {})
    return _ram(s, masshtab)


def ogdirilgan(r: float, h: float, *, suv_chap: float, suv_ong: float,
               nuqta=None, yoz=(), belgi=None,
               masshtab: float = 0.78) -> str:
    """Og'dirilgan idish: suv sathi qiya tekislik bo'ylab.

    `suv_chap`, `suv_ong` --- suv sathining chap va o'ng qirradagi
    balandligi.
    """
    s = _gavda(r, h)
    s.append("\\fill[black!12] %s -- %s -- %s arc (0:-180:%.2f and %.2f)"
             " -- cycle;"
             % (_n((-r, suv_chap)), _n((r, suv_ong)), _n((r, 0.0)),
                r, RY * r))
    s.append("\\draw %s -- %s;"
             % (_n((-r, suv_chap)), _n((r, suv_ong))))
    u = _nuqtalar(r, h, nuqta)
    s += _yozuvlar(u, (), yoz, belgi or {})
    return _ram(s, masshtab)


def yoyilma(r: float, h: float, tomon: float, nomlar, *, yoz=(),
            masshtab: float = 0.78) -> str:
    """Silindr va uning yon sirti yoyilmasi (yonma-yon).

    `nomlar` --- (past_chap, ust_chap, ust_ong, past_ong) yoyilma
    to'rtburchagining uchlari.
    """
    s = _gavda(r, h)
    x0 = r + 1.1
    a, b, c, d = nomlar
    p = {a: (x0, 0.0), b: (x0, h), c: (x0 + tomon, h),
         d: (x0 + tomon, 0.0)}
    s.append("\\draw[->,line width=0.8pt] %s -- %s;"
             % (_n((r + 0.25, h / 2.0)), _n((x0 - 0.25, h / 2.0))))
    s.append("\\draw %s rectangle %s;" % (_n(p[a]), _n(p[c])))
    joy = {a: "below left", b: "above left", c: "above right",
           d: "below right"}
    for nom, xy in p.items():
        s.append("\\fill %s circle (1.1pt);" % _n(xy))
        s.append("\\node[font=\\tiny,%s=1.5pt] at %s {$%s$};"
                 % (joy[nom], _n(xy), nom))
    for x, y, matn in yoz:
        s.append("\\node[font=\\tiny,inner sep=1pt] at %s {%s};"
                 % (_n((x, y)), matn))
    return _ram(s, masshtab)


def tortburchak(en: float, bo: float, nomlar=("A", "B", "C", "D"), *,
                yoz=(), masshtab: float = 0.78) -> str:
    """To'g'ri to'rtburchak (aylantirish masalalari uchun).

    `nomlar` --- (ust chap, ust o'ng, past o'ng, past chap).
    """
    a, b, c, d = nomlar
    p = {a: (0.0, bo), b: (en, bo), c: (en, 0.0), d: (0.0, 0.0)}
    joy = {a: "above left", b: "above right", c: "below right",
           d: "below left"}
    s = ["\\draw %s rectangle %s;" % (_n(p[d]), _n(p[b]))]
    for nom, xy in p.items():
        s.append("\\fill %s circle (1.1pt);" % _n(xy))
        s.append("\\node[font=\\tiny,%s=1.5pt] at %s {$%s$};"
                 % (joy[nom], _n(xy), nom))
    for x, y, matn in yoz:
        s.append("\\node[font=\\tiny,inner sep=1pt] at %s {%s};"
                 % (_n((x, y)), matn))
    return _ram(s, masshtab)
