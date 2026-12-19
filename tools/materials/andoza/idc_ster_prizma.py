# -*- coding: utf-8 -*-
"""Prizma chizmalari uchun umumiy TikZ yordamchisi.

STEREOMETRIYA to'plamining 5-mavzusi (va keyingi mavzulari)
uchun. Asos ko'pburchagi "pol" tekisligida (x, y) bilan
beriladi va kitobdagi qiyshiq proyeksiya bilan ekranga
tushiriladi:

    ekran = (x + 0.32*y,  z + 0.285*y)

Shu bilan barcha prizma chizmalari (uchburchakli, to'rt-,
besh-, olti-, sakkizburchakli va trapetsiya asosli) BITTA
funksiyadan chiqadi.
"""
from __future__ import annotations

import math

DY, DZ = 0.32, 0.285
PUNKTIR = "dashed,line width=0.45pt"
QALIN = "line width=1.1pt"


def ekran(p):
    x, y, z = p
    return (x + DY * y, z + DZ * y)


def P(p) -> str:
    return "(%.2f,%.2f)" % ekran(p)


def muntazam(n: int, r: float = 1.6, burilish: float = 0.0):
    """Muntazam n burchak --- pol tekisligidagi (x, y) nuqtalar.

    `burilish` --- gradusda; 0 da old tomonda QIRRA turadi
    (oltiburchak), vertex oldda bo'lishi uchun 90/n qo'shiladi.
    """
    ch = []
    for k in range(n):
        a = math.radians(-90.0 + 180.0 / n + burilish + k * 360.0 / n)
        ch.append((r * math.cos(a), r * math.sin(a)))
    return ch


def prizma(asos, balandlik: float, nomlar, *, kesim=(), chiziq=(),
           yoz=(), nuqta=None, burchak=(), tepa_nomlar=None,
           masshtab: float = 0.58) -> str:
    """Prizma chizmasi.

    `asos`        --- pol tekisligidagi (x, y) nuqtalar ro'yxati
                      (soat strelkasiga teskari, oldi pastda).
    `nomlar`      --- pastki uchlar nomlari (asos bilan bir tartibda).
    `tepa_nomlar` --- ustki uchlar nomlari (default: keyingi harflar).
    `nuqta`       --- nom -> (nom_a, nom_b, t): ikki uch orasida.
    `kesim`       --- bo'yaladigan ko'pburchak nomlari.
    `chiziq`      --- (a, b, uslub).
    `yoz`         --- (a, b, matn, dx, dy).
    `burchak`     --- (uch, dx, dy, matn).
    """
    n = len(asos)
    if tepa_nomlar is None:
        tepa_nomlar = nomlar[n:] if len(nomlar) > n else []
    past = nomlar[:n]
    u = {}
    for i, (x, y) in enumerate(asos):
        u[past[i]] = (x, y, 0.0)
        u[tepa_nomlar[i]] = (x, y, balandlik)
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))

    # Ko'rinmaydigan uchlar --- eng orqadagi (y eng katta) uch.
    orqa = max(range(n), key=lambda i: asos[i][1])
    yashirin = past[orqa]

    s = []
    if kesim:
        s.append("\\fill[black!20] %s -- cycle;"
                 % " -- ".join(P(u[k]) for k in kesim))
    # ustki asos --- to'liq ko'rinadi
    for i in range(n):
        j = (i + 1) % n
        s.append("\\draw %s -- %s;" % (P(u[tepa_nomlar[i]]),
                                       P(u[tepa_nomlar[j]])))
    # pastki asos: orqa uchga tegishli ikki qirra ko'rinmaydi
    for i in range(n):
        j = (i + 1) % n
        uslub = PUNKTIR if orqa in (i, j) else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[past[j]])))
    # yon qirralar
    for i in range(n):
        uslub = PUNKTIR if i == orqa else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[tepa_nomlar[i]])))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[a]), P(u[b])))

    for i, nom in enumerate(past):
        joy = "below" if nom != yashirin else "above"
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(u[nom]), joy, P(u[nom]), nom))
    for i, nom in enumerate(tepa_nomlar):
        joy = "above" if i != orqa else "above"
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(u[nom]), joy, P(u[nom]), nom))
    for nom in (nuqta or {}):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,above left=1pt] at %s {$%s$};"
                 % (P(u[nom]), P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    for nom, dx, dy, matn in burchak:
        px, py = ekran(u[nom])
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def piramida(asos, balandlik: float, nomlar, uch_nomi="S", *,
             markaz=None, kesim=(), chiziq=(), yoz=(), nuqta=None,
             burchak=(), masshtab: float = 0.58) -> str:
    """Piramida chizmasi (uchi asos markazining ustida).

    `markaz`  --- markaz nuqtasining nomi (masalan "H"); berilsa
                  markaz va balandlik punktir bilan chiziladi.
    Qolgan parametrlar `prizma` dagi bilan bir xil.
    """
    n = len(asos)
    past = nomlar[:n]
    cx = sum(p[0] for p in asos) / n
    cy = sum(p[1] for p in asos) / n
    u = {}
    for i, (x, y) in enumerate(asos):
        u[past[i]] = (x, y, 0.0)
    u[uch_nomi] = (cx, cy, balandlik)
    if markaz:
        u[markaz] = (cx, cy, 0.0)
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))

    orqa = max(range(n), key=lambda i: asos[i][1])
    s = []
    if kesim:
        s.append("\\fill[black!20] %s -- cycle;"
                 % " -- ".join(P(u[k]) for k in kesim))
    for i in range(n):
        j = (i + 1) % n
        uslub = PUNKTIR if orqa in (i, j) else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[past[j]])))
    for i in range(n):
        uslub = PUNKTIR if i == orqa else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[uch_nomi])))
    if markaz:
        s.append("\\draw[%s] %s -- %s;"
                 % (PUNKTIR, P(u[markaz]), P(u[uch_nomi])))
        s.append("\\draw[line width=0.3pt] %s rectangle "
                 "++(0.22,0.22);"
                 % P((u[markaz][0], u[markaz][1], 0.0)))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[a]), P(u[b])))
    mx, my = ekran((cx, cy, 0.0))
    for i, nom in enumerate(past):
        if not nom:
            s.append("\\fill %s circle (1.1pt);" % P(u[nom]))
            continue
        px, py = ekran(u[nom])
        dx, dy = px - mx, py - my
        joy = "below" if dy < -0.05 else ("above" if dy > 0.35 else "")
        if dx < -0.25:
            joy = (joy + " left").strip()
        elif dx > 0.25:
            joy = (joy + " right").strip()
        s.append("\\fill %s circle (1.1pt);" % P(u[nom]))
        s.append("\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (joy or "below", P(u[nom]), nom))
    s.append("\\fill %s circle (1.1pt);"
             "\\node[font=\\tiny,above=1pt] at %s {$%s$};"
             % (P(u[uch_nomi]), P(u[uch_nomi]), uch_nomi))
    if markaz:
        s.append("\\node[font=\\tiny,below left=1pt] at %s {$%s$};"
                 % (P(u[markaz]), markaz))
    for nom in (nuqta or {}):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,below right=1pt] at %s {$%s$};"
                 % (P(u[nom]), P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    for nom, dx, dy, matn in burchak:
        px, py = ekran(u[nom])
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def oktaedr(qirra_yozuv="", masshtab: float = 0.58) -> str:
    """Muntazam oktaedr: kvadrat A,B,C,D + ikki uch E (tepa), F (past)."""
    r = 1.7
    kv = muntazam(4, r, 45.0)
    u = {}
    for nom, (x, y) in zip(("A", "B", "C", "D"), kv):
        u[nom] = (x, y, 0.0)
    u["E"] = (0.0, 0.0, r)
    u["F"] = (0.0, 0.0, -r)
    kor = [("A", "B"), ("A", "D"), ("A", "E"), ("A", "F"),
           ("C", "E"), ("C", "F"), ("D", "E"), ("D", "F")]
    yash = [("B", "C"), ("C", "D"), ("B", "E"), ("B", "F")]
    s = []
    for a, b in kor:
        s.append("\\draw %s -- %s;" % (P(u[a]), P(u[b])))
    for a, b in yash:
        s.append("\\draw[%s] %s -- %s;" % (PUNKTIR, P(u[a]), P(u[b])))
    joy = {"A": "right", "B": "above right", "C": "left",
           "D": "below", "E": "above", "F": "below"}
    for nom in ("A", "B", "C", "D", "E", "F"):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(u[nom]), joy[nom], P(u[nom]), nom))
    if qirra_yozuv:
        m = tuple((u["C"][i] + u["E"][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px - 0.34, py, qirra_yozuv))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def kesik(asos, nisbat: float, balandlik: float, nomlar, tepa_nomlar, *,
          markaz=None, kesim=(), chiziq=(), yoz=(), nuqta=None,
          burchak=(), masshtab: float = 0.58) -> str:
    """Kesik piramida chizmasi.

    `asos`        --- pastki ko'pburchak (x, y) nuqtalari.
    `nisbat`      --- ustki asos tomonining pastkiga nisbati.
    `nomlar`      --- pastki uchlar nomlari.
    `tepa_nomlar` --- ustki uchlar nomlari (pastkilar bilan bir tartibda:
                      tepa_nomlar[i] --- nomlar[i] ning ustida).
    `markaz`      --- berilsa, pastki asos markazi shu nom bilan
                      belgilanadi va undan ustki markazgacha punktir
                      balandlik chiziladi.
    """
    n = len(asos)
    past = nomlar[:n]
    cx = sum(p[0] for p in asos) / n
    cy = sum(p[1] for p in asos) / n
    u = {}
    for i, (x, y) in enumerate(asos):
        u[past[i]] = (x, y, 0.0)
        u[tepa_nomlar[i]] = (cx + (x - cx) * nisbat,
                             cy + (y - cy) * nisbat, balandlik)
    if markaz:
        u[markaz] = (cx, cy, 0.0)
        u["__t"] = (cx, cy, balandlik)
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))

    orqa = max(range(n), key=lambda i: asos[i][1])
    s = []
    if kesim:
        s.append("\\fill[black!20] %s -- cycle;"
                 % " -- ".join(P(u[k]) for k in kesim))
    for i in range(n):
        j = (i + 1) % n
        s.append("\\draw %s -- %s;" % (P(u[tepa_nomlar[i]]),
                                       P(u[tepa_nomlar[j]])))
    for i in range(n):
        j = (i + 1) % n
        uslub = PUNKTIR if orqa in (i, j) else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[past[j]])))
    for i in range(n):
        uslub = PUNKTIR if i == orqa else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[tepa_nomlar[i]])))
    if markaz:
        s.append("\\draw[%s] %s -- %s;"
                 % (PUNKTIR, P(u[markaz]), P(u["__t"])))
        s.append("\\draw[line width=0.3pt] %s rectangle ++(0.22,0.22);"
                 % P(u[markaz]))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "", P(u[a]), P(u[b])))

    mx, my = ekran((cx, cy, 0.0))
    for nom in past:
        px, py = ekran(u[nom])
        dx, dy = px - mx, py - my
        joy = "below" if dy < 0.05 else "above"
        if dx < -0.25:
            joy += " left"
        elif dx > 0.25:
            joy += " right"
        s.append("\\fill %s circle (1.1pt);" % P(u[nom]))
        s.append("\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (joy, P(u[nom]), nom))
    mx, my = ekran((cx, cy, balandlik))
    for nom in tepa_nomlar[:n]:
        px, py = ekran(u[nom])
        dx, dy = px - mx, py - my
        joy = "above" if dy > -0.05 else "below"
        if dx < -0.25:
            joy += " left"
        elif dx > 0.25:
            joy += " right"
        s.append("\\fill %s circle (1.1pt);" % P(u[nom]))
        s.append("\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (joy, P(u[nom]), nom))
    if markaz:
        s.append("\\node[font=\\tiny,below right=1pt] at %s {$%s$};"
                 % (P(u[markaz]), markaz))
    for nom in (nuqta or {}):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,below right=1pt] at %s {$%s$};"
                 % (P(u[nom]), P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    for nom, dx, dy, matn in burchak:
        px, py = ekran(u[nom])
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def perp_uch(a: float, b: float, c: float, nomlar=("A", "C", "D"),
             uch_nomi="S", yoz=(), masshtab: float = 0.58) -> str:
    """Yon qirralari o'zaro perpendikulyar uchburchakli piramida.

    S uchidan uchta o'zaro perpendikulyar qirra chiqadi; ular
    kitobdagi kabi yotiq ko'rinishda chiziladi.
    """
    u = {uch_nomi: (0.0, 0.0, 0.0),
         nomlar[0]: (-a * 0.55, 0.0, 0.0),
         nomlar[1]: (c * 0.55, 0.0, 0.0),
         nomlar[2]: (0.0, 0.0, -b * 0.42)}
    s = []
    s.append("\\fill[black!12] %s -- %s -- %s -- cycle;"
             % (P(u[nomlar[0]]), P(u[uch_nomi]), P(u[nomlar[2]])))
    s.append("\\fill[black!18] %s -- %s -- %s -- cycle;"
             % (P(u[nomlar[1]]), P(u[uch_nomi]), P(u[nomlar[2]])))
    s.append("\\draw[%s] %s -- %s;"
             % (PUNKTIR, P(u[nomlar[0]]), P(u[nomlar[1]])))
    for nom in nomlar:
        s.append("\\draw %s -- %s;" % (P(u[uch_nomi]), P(u[nom])))
    joy = {nomlar[0]: "left", nomlar[1]: "right",
           nomlar[2]: "below", uch_nomi: "above"}
    for nom in list(nomlar) + [uch_nomi]:
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=2pt] at %s {$%s$};"
                 % (P(u[nom]), joy[nom], P(u[nom]), nom))
    for x, y, matn, dx, dy in yoz:
        m = tuple((u[x][i] + u[y][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))


def piramida_oyoq(asos, balandlik: float, nomlar, uch_nomi="S", *,
                  oyoq=None, oyoq_nomi=None, kesim=(), chiziq=(),
                  yoz=(), nuqta=None, burchak=(),
                  masshtab: float = 0.58) -> str:
    """Uchi ixtiyoriy nuqta ustida turgan piramida.

    `oyoq`      --- balandlik oyog'ining (x, y) koordinatasi
                    (default: asos markazi).
    `oyoq_nomi` --- berilsa, oyoq nuqtasi shu nom bilan belgilanadi
                    va undan uchgacha punktir balandlik chiziladi.
    """
    n = len(asos)
    past = nomlar[:n]
    if oyoq is None:
        oyoq = (sum(p[0] for p in asos) / n, sum(p[1] for p in asos) / n)
    u = {}
    for i, (x, y) in enumerate(asos):
        u[past[i]] = (x, y, 0.0)
    u[uch_nomi] = (oyoq[0], oyoq[1], balandlik)
    u["__o"] = (oyoq[0], oyoq[1], 0.0)
    if oyoq_nomi:
        u[oyoq_nomi] = u["__o"]
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))

    orqa = max(range(n), key=lambda i: asos[i][1])
    s = []
    if kesim:
        s.append("\\fill[black!20] %s -- cycle;"
                 % " -- ".join(P(u[k]) for k in kesim))
    for i in range(n):
        j = (i + 1) % n
        uslub = PUNKTIR if orqa in (i, j) else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[past[j]])))
    for i in range(n):
        uslub = PUNKTIR if i == orqa else ""
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[past[i]]), P(u[uch_nomi])))
    if oyoq_nomi:
        s.append("\\draw[%s] %s -- %s;"
                 % (PUNKTIR, P(u["__o"]), P(u[uch_nomi])))
        s.append("\\draw[line width=0.3pt] %s rectangle ++(0.22,0.22);"
                 % P(u["__o"]))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "", P(u[a]), P(u[b])))

    cx = sum(p[0] for p in asos) / n
    cy = sum(p[1] for p in asos) / n
    mx, my = ekran((cx, cy, 0.0))
    for nom in past:
        px, py = ekran(u[nom])
        dx, dy = px - mx, py - my
        joy = "below" if dy < 0.05 else "above"
        if dx < -0.25:
            joy += " left"
        elif dx > 0.25:
            joy += " right"
        s.append("\\fill %s circle (1.1pt);" % P(u[nom]))
        s.append("\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (joy, P(u[nom]), nom))
    s.append("\\fill %s circle (1.1pt);"
             "\\node[font=\\tiny,above=1pt] at %s {$%s$};"
             % (P(u[uch_nomi]), P(u[uch_nomi]), uch_nomi))
    if oyoq_nomi:
        s.append("\\node[font=\\tiny,below left=1pt] at %s {$%s$};"
                 % (P(u["__o"]), oyoq_nomi))
    for nom in (nuqta or {}):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,below right=1pt] at %s {$%s$};"
                 % (P(u[nom]), P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = ekran(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    for nom, dx, dy, matn in burchak:
        px, py = ekran(u[nom])
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return ("\\begin{tikzpicture}[scale=%.2f,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}"
            % (masshtab, "\n".join(s)))
