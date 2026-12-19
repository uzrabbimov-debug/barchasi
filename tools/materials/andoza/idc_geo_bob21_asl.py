# -*- coding: utf-8 -*-
"""IDC «Geometriya» 21-bob — "Uchburchakka ichki chizilgan aylana".

Kitobning 271--283-betlari (85 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar sonli hisoblanadi. Uchburchak berilgan tomon uzunliklaridan
tuziladi, ichki markaz va radius shu uchlardan chiqariladi, urinish
nuqtalari esa markazdan tomonga tushirilgan perpendikulyar asosi --
shunda aylana chindan ham uchala tomonga urinadi va chizmadagi
nisbatlar masala shartiga mos keladi.

Yasash:  python tools/materials/andoza/idc_geo_bob21_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_21-mavzu_asl.tex"
JAMI = 85


# ── geometriya yordamchilari ───────────────────────────────────
def uz(p, q) -> float:
    return math.hypot(q[0] - p[0], q[1] - p[1])


def ichki(A, B, C):
    """(markaz, radius) -- uchburchakka ichki chizilgan aylana."""
    a, b, c = uz(B, C), uz(A, C), uz(A, B)
    p = a + b + c
    I = ((a * A[0] + b * B[0] + c * C[0]) / p,
         (a * A[1] + b * B[1] + c * C[1]) / p)
    yuz = abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2
    return I, yuz / (p / 2)


def asos(P, A, B):
    """P nuqtadan AB to'g'ri chizig'iga tushirilgan perpendikulyar asosi."""
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = ((P[0] - A[0]) * dx + (P[1] - A[1]) * dy) / (dx * dx + dy * dy)
    return (A[0] + t * dx, A[1] + t * dy)


def bolib(A, B, t):
    return (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]))


def tuz(ab, bc, ca, kenglik=4.7):
    """Tomonlaridan uchburchak: A chapda pastda, B o'ngda pastda, C tepada.

    Kitobdagi chizmalar sxematik, ammo tomonlar nisbati saqlansa
    aylana urinish nuqtalari ham to'g'ri joyga tushadi.
    """
    x = (ab * ab + ca * ca - bc * bc) / (2.0 * ab)
    y2 = ca * ca - x * x
    y = math.sqrt(max(y2, 0.04))
    s = kenglik / max(ab, x, abs(x))
    s = min(s, 3.0 / y) if y > 0 else s
    return (0.0, 0.0), (ab * s, 0.0), (x * s, y * s)


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def tburchak(P, Q, S, o=0.15) -> str:
    """P uchidagi to'g'ri burchak belgisi (PQ va PS tomonlari bo'yicha)."""
    return (r"\fill[usulbg,draw=kul,line width=0.25pt] ($%s!%scm!%s$) -- "
            r"($($%s!%scm!%s$)+($%s!%scm!%s$)-%s$) -- ($%s!%scm!%s$) -- cycle;"
            % (k(P), o, k(Q), k(P), o, k(Q), k(P), o, k(S), k(P),
               k(P), o, k(S)))


def yorliq(P, dx, dy, matn) -> str:
    return r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, matn)


def orta(P, Q, dx, dy, matn) -> str:
    return r"\lbm{%s}{%s}{(%s,%s)}{%s}" % (k(P), k(Q), dx, dy, matn)


def tashqi(P, O, matn, masofa=0.28) -> str:
    """P nuqtasining yorlig'i -- O og'irlik markazidan tashqariga."""
    dx, dy = P[0] - O[0], P[1] - O[1]
    d = math.hypot(dx, dy) or 1.0
    return yorliq(P, round(masofa * dx / d, 3),
                  round(masofa * dy / d, 3), matn)


def belgilar(A, B, C, nom_a="$A$", nom_b="$B$", nom_c="$C$"):
    """Uchlarning yorliqlari -- har biri uchburchakdan tashqariga."""
    O = ((A[0] + B[0] + C[0]) / 3.0, (A[1] + B[1] + C[1]) / 3.0)
    s = []
    for P, nom in ((A, nom_a), (B, nom_b), (C, nom_c)):
        dx, dy = P[0] - O[0], P[1] - O[1]
        d = math.hypot(dx, dy) or 1.0
        s.append(yorliq(P, round(0.28 * dx / d, 3),
                        round(0.28 * dy / d, 3), nom))
    return s


# ── A/B oilalari uchun umumiy shakl (1--14) ────────────────────
A1, B1, C1 = (2.3, 3.0), (0.0, 0.0), (4.9, 0.0)
I1, R1 = ichki(A1, B1, C1)
E1 = asos(I1, A1, B1)
F1 = asos(I1, B1, C1)
G1 = asos(I1, A1, C1)


def bissektrisalar(A, B, C, I):
    return "\n".join(r"\draw[chiz] %s -- %s;" % (k(V), k(I))
                     for V in (A, B, C))


def oila_A(lab_e, lab_f, lab_g=None):
    """1--8: I dan tomonlarga perpendikulyarlar, ularning uzunliklari."""
    t = [r"\begin{tikzpicture}[scale=0.92]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A1), k(B1), k(C1)),
         bissektrisalar(A1, B1, C1, I1)]
    # Yorliq kesmaning o'ziga tushmasligi uchun perpendikulyar siljitiladi.
    for X, V, lab, ishora in ((E1, A1, lab_e, 1.0),
                              (F1, B1, lab_f, 1.0),
                              (G1, A1, lab_g, -1.0)):
        if lab is None:
            continue
        t.append(r"\draw[chiz] %s -- %s;" % (k(I1), k(X)))
        t.append(tburchak(X, I1, V, 0.13))
        d = birlik((X[0] - I1[0], X[1] - I1[1]))
        t.append(orta(I1, X, round(-0.3 * ishora * d[1], 3),
                      round(0.3 * ishora * d[0], 3), lab))
    t += belgilar(A1, B1, C1)
    t += [yorliq(E1, -0.22, 0.1, "$E$"), yorliq(F1, 0, -0.26, "$F$"),
          yorliq(G1, 0.24, 0.04, "$G$"), yorliq(I1, 0.17, 0.11, "$I$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


def oila_B(be=None, bf=None, ae=None, ag=None, fc=None, gc=None,
           g_bor=True):
    """9--14: tomonlarning urinish nuqtasi ajratgan bo'laklari."""
    t = [r"\begin{tikzpicture}[scale=0.92]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A1), k(B1), k(C1)),
         bissektrisalar(A1, B1, C1, I1)]
    oyoq = [(E1, A1), (F1, B1)] + ([(G1, A1)] if g_bor else [])
    for X, V in oyoq:
        t.append(r"\draw[chiz] %s -- %s;" % (k(I1), k(X)))
        t.append(tburchak(X, I1, V, 0.13))
    juft = ((B1, E1, be, (-0.26, 0.04)), (B1, F1, bf, (0, -0.26)),
            (A1, E1, ae, (-0.24, 0.06)), (A1, G1, ag, (0.26, 0.06)),
            (F1, C1, fc, (0, -0.26)), (G1, C1, gc, (0.28, 0.04)))
    for P, Q, lab, s in juft:
        if lab:
            t.append(orta(P, Q, s[0], s[1], lab))
    t += belgilar(A1, B1, C1)
    t += [yorliq(E1, -0.22, 0.1, "$E$"), yorliq(F1, 0, -0.26, "$F$"),
          yorliq(I1, 0.17, 0.11, "$I$")]
    if g_bor:
        t.append(yorliq(G1, 0.24, 0.04, "$G$"))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── kesishish yordamchilari ────────────────────────────────────
def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def chiziq_kesish(P, u, Q, v):
    """P+su va Q+tv to'g'ri chiziqlari kesishgan nuqta."""
    d = u[0] * v[1] - u[1] * v[0]
    s = ((Q[0] - P[0]) * v[1] - (Q[1] - P[1]) * v[0]) / d
    return (P[0] + s * u[0], P[1] + s * u[1])


def shakl_bca(bc, ca, ab, kenglik=4.6):
    """B chapda, C o'ngda, A tepada: kitobning 15--28-masalalar shakli."""
    B, C, A = tuz(bc, ca, ab, kenglik)
    I, r = ichki(A, B, C)
    return A, B, C, I, r


# ── C oilasi (15--21): ichki chizilgan aylana ──────────────────
def oila_C(bc=13.0, ca=11.0, ab=12.0, be=None, ae=None, ad=None, dc=None,
           bf=None, fc=None, ab_lab=None, ac_lab=None, bc_lab=None):
    A, B, C, I, r = shakl_bca(bc, ca, ab)
    E, F, D = asos(I, A, B), asos(I, B, C), asos(I, A, C)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3))]
    for X in (E, F, D):
        t.append(r"\nuqta{%s}" % k(X))
    juft = ((B, E, be, (-0.3, 0.02)), (A, E, ae, (-0.28, 0.04)),
            (A, D, ad, (0.28, 0.06)), (D, C, dc, (0.3, 0.04)),
            (B, F, bf, (0, -0.26)), (F, C, fc, (0, -0.26)),
            (A, B, ab_lab, (-0.5, 0.04)), (A, C, ac_lab, (0.5, 0.04)),
            (B, C, bc_lab, (0, -0.62)))
    for P, Q, lab, s in juft:
        if lab:
            t.append(orta(P, Q, s[0], s[1], lab))
    t += belgilar(A, B, C)
    t += [yorliq(E, -0.2, 0.1, "$E$"), yorliq(F, 0, -0.26, "$F$"),
          yorliq(D, 0.22, 0.04, "$D$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── D oilasi (22--24): burchakni kesuvchi urinma ───────────────
def oila_D(bc, ca, ab, uch, nom1, nom2, nom_urin, lab_ab, lab_ac, lab_bc):
    """Aylanaga urinma to'g'ri chiziq `uch` uchini kesib o'tadi."""
    A, B, C, I, r = shakl_bca(bc, ca, ab)
    E, F, D = asos(I, A, B), asos(I, B, C), asos(I, A, C)
    V = {"A": A, "B": B, "C": C}[uch]
    P, Q = [X for nom, X in (("A", A), ("B", B), ("C", C)) if nom != uch]
    d = birlik((V[0] - I[0], V[1] - I[1]))
    G = (I[0] + r * d[0], I[1] + r * d[1])
    perp = (-d[1], d[0])
    N = chiziq_kesish(G, perp, V, (P[0] - V[0], P[1] - V[1]))
    O = ((A[0] + B[0] + C[0]) / 3.0, (A[1] + B[1] + C[1]) / 3.0)
    K = chiziq_kesish(G, perp, V, (Q[0] - V[0], Q[1] - V[1]))
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(N), k(K))]
    for X in (E, F, D, G):
        t.append(r"\nuqta{%s}" % k(X))
    for P2, Q2, lab, s in ((A, B, lab_ab, (-0.5, 0.04)),
                           (A, C, lab_ac, (0.5, 0.04)),
                           (B, C, lab_bc, (0, -0.62))):
        if lab:
            t.append(orta(P2, Q2, s[0], s[1], lab))
    t += belgilar(A, B, C)
    t += [yorliq(E, -0.2, 0.08, "$E$"), yorliq(F, 0, -0.26, "$F$"),
          yorliq(D, 0.22, 0.02, "$D$"),
          tashqi(N, O, nom1), tashqi(K, O, nom2),
          tashqi(G, I, nom_urin, 0.3), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── E oilasi (25--28): markazdan o'tuvchi parallel chiziq ──────
def oila_E(bc, ca, ab, parallel, nom1, nom2, lab_ab, lab_ac, lab_bc):
    """I markazidan `parallel` tomoniga parallel to'g'ri chiziq."""
    A, B, C, I, r = shakl_bca(bc, ca, ab)
    E, F, D = asos(I, A, B), asos(I, B, C), asos(I, A, C)
    yon = {"BC": (C[0] - B[0], C[1] - B[1]),
           "AB": (B[0] - A[0], B[1] - A[1])}[parallel]
    if parallel == "BC":
        P1 = chiziq_kesish(I, yon, A, (B[0] - A[0], B[1] - A[1]))
        P2 = chiziq_kesish(I, yon, A, (C[0] - A[0], C[1] - A[1]))
    else:
        P1 = chiziq_kesish(I, yon, B, (C[0] - B[0], C[1] - B[1]))
        P2 = chiziq_kesish(I, yon, C, (A[0] - C[0], A[1] - C[1]))
    O = ((A[0] + B[0] + C[0]) / 3.0, (A[1] + B[1] + C[1]) / 3.0)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(P1), k(P2)),
         r"\nuqta{%s}" % k(I)]
    for X in (E, F, D):
        t.append(r"\nuqta{%s}" % k(X))
    for Pa, Qa, lab, s in ((A, B, lab_ab, (-0.5, 0.04)),
                           (A, C, lab_ac, (0.5, 0.04)),
                           (B, C, lab_bc, (0, -0.62))):
        if lab:
            t.append(orta(Pa, Qa, s[0], s[1], lab))
    t += belgilar(A, B, C)
    t += [yorliq(E, -0.2, 0.08, "$E$"), yorliq(F, 0, -0.26, "$F$"),
          yorliq(D, 0.22, 0.02, "$D$"), yorliq(I, 0.16, -0.1, "$I$"),
          tashqi(P1, O, nom1), tashqi(P2, O, nom2),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── F oilasi (29--33): to'g'ri burchakli, katetlar AC va AB ────
def oila_F(ac, ab, lab_ce=None, lab_eb=None, lab_af=None, lab_cf=None,
           lab_db=None, lab_ad=None, lab_ac=None, lab_ab=None, r_bor=False):
    """A -- to'g'ri burchak (chapda pastda), C tepada, B o'ngda pastda."""
    # Kitobdagi chizma sxematik: AC:AB nisbati juda katta bo'lsa
    # (33-masalada 40:9) chizma o'qilmay qoladi, shuning uchun
    # nisbat 1:2,4 dan tor bo'lmaydi.
    nisbat = max(min(ab / ac, 2.4), 0.42)
    A = (0.0, 0.0)
    C = (0.0, 3.15)
    B = (3.15 * nisbat, 0.0)
    I, r = ichki(A, B, C)
    F, E, D = asos(I, A, C), asos(I, C, B), asos(I, A, B)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         tburchak(A, B, C, 0.16), r"\nuqta{%s}" % k(I)]
    for X in (E, F, D):
        t.append(r"\nuqta{%s}" % k(X))
    if r_bor:
        t.append(r"\draw[chiz] %s -- %s;" % (k(I), k(D)))
        t.append(orta(I, D, 0.16, 0.0, "$r$"))
    juft = ((C, E, lab_ce, (0.26, 0.06)), (E, B, lab_eb, (0.26, 0.06)),
            (A, F, lab_af, (-0.3, 0.0)), (C, F, lab_cf, (-0.32, 0.0)),
            (D, B, lab_db, (0, -0.26)), (A, D, lab_ad, (0, -0.28)),
            (A, C, lab_ac, (-0.34, 0.0)), (A, B, lab_ab, (0, -0.5)))
    for P, Q, lab, sh in juft:
        if lab:
            t.append(orta(P, Q, sh[0], sh[1], lab))
    t += belgilar(A, B, C)
    t += [yorliq(E, 0.2, 0.08, "$E$"), yorliq(F, -0.22, 0.0, "$F$"),
          yorliq(D, 0.0, -0.24, "$D$"), yorliq(I, 0.16, 0.12, "$I$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── G oilasi (34--37): teng yonli, CD balandlik, r ─────────────
def oila_G(lab_h=None, lab_ab=None, belgi_teng=False, lab_r="$r$"):
    A, B, C = (0.0, 0.0), (4.3, 0.0), (2.15, 3.05)
    I, r = ichki(A, B, C)
    D, E = asos(I, A, B), asos(I, A, C)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(C), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(E)),
         tburchak(E, I, A, 0.13), r"\nuqta{%s}" % k(I)]
    if lab_h:
        t.append(orta(C, I, 0.2, 0.0, lab_h))
    t.append(orta(I, D, -0.18, 0.0, lab_r))
    if lab_ab:
        t.append(orta(A, B, 0, -0.52, lab_ab))
    if belgi_teng:
        for P, Q in ((A, D), (D, B)):
            M = bolib(P, Q, 0.5)
            t.append(r"\draw[chiz] ($%s+(0,-0.09)$) -- ($%s+(0,0.09)$);"
                     % (k(M), k(M)))
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.0, -0.26, "$D$"), yorliq(E, -0.22, 0.04, "$E$"),
          yorliq(I, 0.17, 0.06, "$I$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── H oilasi (38--47): ichki aylana va radius ID ───────────────
def oila_H(ab, bc, ca, lab_ca=None, lab_cb=None, lab_ab=None,
           lab_ad=None, burchak=None, nuqtalar=False):
    A, B, C = tuz(ab, bc, ca, 4.6)
    I, r = ichki(A, B, C)
    D = asos(I, A, B)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(D)),
         tburchak(D, I, B, 0.14), r"\nuqta{%s}" % k(I),
         orta(I, D, -0.17, 0.0, "$r$")]
    if nuqtalar:
        E, F = asos(I, A, C), asos(I, B, C)
        t += [r"\nuqta{%s}" % k(E), r"\nuqta{%s}" % k(F),
              yorliq(E, -0.2, 0.06, "$E$"), yorliq(F, 0.2, 0.06, "$F$")]
    # AB uzunligi D harfi bilan ustma-ust tushmasligi uchun pastroqda.
    juft = ((A, C, lab_ca, (-0.42, 0.06)), (C, B, lab_cb, (0.42, 0.06)),
            (A, B, lab_ab, (0, -0.58)), (A, D, lab_ad, (0, -0.28)))
    for P, Q, lab, s in juft:
        if lab:
            t.append(orta(P, Q, s[0], s[1], lab))
    if burchak:
        t.append(r"\fill[boya] %s -- ($%s!0.5cm!%s$) arc"
                 r"[start angle=%s, end angle=%s, radius=0.5] -- cycle;"
                 % (k(A), k(A), k(B),
                    0, round(math.degrees(math.atan2(C[1] - A[1],
                                                     C[0] - A[0])), 2)))
        t.append(yorliq(A, 0.62, 0.24, burchak))
    t += belgilar(A, B, C)
    t.append(yorliq(D, 0.0, -0.26, "$D$"))
    t.append(yorliq(I, 0.18, 0.08, "$I$"))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── I oilasi (48--49): to'g'ri burchakli, IC va IB kesmalari ───
def oila_I(ac, ab, lab_ic, lab_ib, lab_cb):
    s = min(3.1 / ac, 4.4 / ab, 1.0)
    A, C, B = (0.0, 0.0), (0.0, ac * s), (ab * s, 0.0)
    I, r = ichki(A, B, C)
    D = asos(I, C, B)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(B)),
         tburchak(A, B, C, 0.16), r"\nuqta{%s}" % k(I),
         r"\nuqta{%s}" % k(D),
         orta(I, C, -0.2, 0.0, lab_ic), orta(I, B, 0.0, -0.22, lab_ib),
         orta(C, D, 0.26, 0.06, lab_cb)]
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.22, 0.06, "$D$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── J oilasi (50--55): to'g'ri burchak A da, B tepada ──────────
def oila_J(ab, ac, lab_bd=None, lab_dc=None, lab_af=None, lab_ae=None,
           lab_id=None, lab_bc=None, boyalgan=True):
    s = min(3.0 / ab, 4.5 / ac, 1.0)
    A, B, C = (0.0, 0.0), (0.0, ab * s), (ac * s, 0.0)
    I, r = ichki(A, B, C)
    D, F, E = asos(I, B, C), asos(I, A, B), asos(I, A, C)
    t = [r"\begin{tikzpicture}[scale=1.0]"]
    if boyalgan:
        t.append(r"\fill[boya] %s -- %s -- %s -- cycle;"
                 % (k(A), k(B), k(C)))
    t += [r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
          r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
          tburchak(A, B, C, 0.16), r"\nuqta{%s}" % k(I),
          r"\nuqta{%s}" % k(D)]
    if lab_id:
        t.append(r"\draw[chiz] %s -- %s;" % (k(I), k(D)))
        t.append(tburchak(D, I, C, 0.13))
        t.append(orta(I, D, 0.14, -0.1, lab_id))
    juft = ((B, D, lab_bd, (0.1, 0.24)), (D, C, lab_dc, (0.22, 0.16)),
            (A, F, lab_af, (-0.24, 0.0)), (A, E, lab_ae, (0, -0.26)),
            (B, C, lab_bc, (0.26, 0.2)))
    for P, Q, lab, sh in juft:
        if lab:
            t.append(orta(P, Q, sh[0], sh[1], lab))
    if lab_af:
        t += [r"\nuqta{%s}" % k(F), yorliq(F, -0.22, 0.0, "$F$")]
    if lab_ae:
        t += [r"\nuqta{%s}" % k(E), yorliq(E, 0.0, -0.24, "$E$")]
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.1, 0.22, "$D$"), yorliq(I, -0.2, 0.0, "$I$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── K oilasi (56--58): CD kesuvchi, ikki ichki aylana ──────────
def oila_K(ad, db, lab_ad, lab_db, lab_mn=None):
    """A, B asosda; C tepada; CD kesmasi ikki uchburchakka ajratadi."""
    ab = ad + db
    s = 4.6 / ab
    A, B = (0.0, 0.0), (ab * s, 0.0)
    C = (ab * s * 0.42, 3.0)
    D = (ad * s, 0.0)
    I1, r1 = ichki(A, C, D)
    I2, r2 = ichki(D, C, B)
    M, N = asos(I1, C, D), asos(I2, C, D)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(C), k(D)),
         r"\draw[chiz] %s circle (%s);" % (k(I1), round(r1, 3)),
         r"\draw[chiz] %s circle (%s);" % (k(I2), round(r2, 3)),
         r"\nuqta{%s}" % k(I1), r"\nuqta{%s}" % k(I2),
         r"\nuqta{%s}" % k(M), r"\nuqta{%s}" % k(N),
         orta(A, D, 0, -0.28, lab_ad), orta(D, B, 0, -0.28, lab_db)]
    if lab_mn:
        t.append(orta(M, N, -0.24, 0.0, lab_mn))
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.0, -0.26, "$D$"), yorliq(M, 0.2, 0.08, "$M$"),
          yorliq(N, -0.2, -0.08, "$N$"),
          yorliq(I1, 0.2, 0.0, "$I_1$"), yorliq(I2, 0.2, 0.0, "$I_2$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── L oilasi (59--60, 76--77): AD balandlik, ikki ichki aylana ─
def oila_L(lab_r1, lab_r2, lab_x, x_joyi="markazlar"):
    """A -- to'g'ri burchak; AD gipotenuzaga tushirilgan balandlik."""
    A, C, B = (0.0, 0.0), (0.0, 4.0), (3.5, 0.0)
    D = asos(A, C, B)
    I1, r1 = ichki(A, C, D)
    I2, r2 = ichki(A, D, B)
    M, N = asos(I1, C, B), asos(I2, C, B)
    K1, K2 = asos(I1, A, D), asos(I2, A, D)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
         r"\draw[chiz] %s circle (%s);" % (k(I1), round(r1, 3)),
         r"\draw[chiz] %s circle (%s);" % (k(I2), round(r2, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I1), k(M)),
         r"\draw[chiz] %s -- %s;" % (k(I2), k(N)),
         tburchak(M, I1, C, 0.12), tburchak(N, I2, B, 0.12),
         tburchak(A, B, C, 0.16),
         r"\nuqta{%s}" % k(I1), r"\nuqta{%s}" % k(I2),
         orta(I1, M, -0.06, 0.24, lab_r1), orta(I2, N, 0.2, 0.14, lab_r2)]
    if x_joyi == "markazlar":
        t.append(r"\draw[chiz] %s -- %s;" % (k(I1), k(I2)))
        t.append(orta(I1, I2, -0.24, -0.12, lab_x))
        t.append(r"\nuqta{%s}" % k(K1))
        t.append(yorliq(K1, 0.16, 0.14, "$K$"))
    else:
        t.append(orta(A, D, -0.26, -0.14, lab_x))
        t.append(r"\nuqta{%s}" % k(K1))
        t.append(yorliq(K1, 0.16, 0.14, "$K$"))
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.22, 0.1, "$D$"), yorliq(M, 0.16, 0.14, "$M$"),
          yorliq(N, 0.16, 0.14, "$N$"),
          yorliq(I1, -0.22, -0.06, "$I_1$"),
          yorliq(I2, -0.06, -0.24, "$I_2$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── M oilasi (74--75): teng yonli, burchak belgisi bilan ───────
def oila_M(lab_r, lab_yon=None, burchak_uch="A", burchak_lab=r"$\alpha$"):
    A, B, C = (0.0, 0.0), (4.2, 0.0), (2.1, 3.15)
    I, r = ichki(A, B, C)
    D, F, E = asos(I, A, B), asos(I, A, C), asos(I, C, B)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(D)),
         tburchak(D, I, B, 0.13), r"\nuqta{%s}" % k(I),
         r"\nuqta{%s}" % k(F), r"\nuqta{%s}" % k(E),
         orta(I, D, 0.16, 0.0, lab_r)]
    if lab_yon:
        t.append(orta(C, E, 0.3, 0.06, lab_yon))
    V, P, Q = {"A": (A, B, C), "C": (C, A, B)}[burchak_uch]
    t.append(r"\fill[boya] ($%s!0.55cm!%s$) -- %s -- ($%s!0.55cm!%s$)"
             r" -- cycle;" % (k(V), k(P), k(V), k(V), k(Q)))
    d1 = birlik((P[0] - V[0], P[1] - V[1]))
    d2 = birlik((Q[0] - V[0], Q[1] - V[1]))
    yo = birlik((d1[0] + d2[0], d1[1] + d2[1]))
    t.append(yorliq(V, round(0.6 * yo[0], 3), round(0.6 * yo[1], 3),
                    burchak_lab))
    t += belgilar(A, B, C)
    t += [yorliq(D, 0.0, -0.26, "$D$"), yorliq(F, -0.22, 0.04, "$F$"),
          yorliq(E, 0.22, 0.04, "$E$"), yorliq(I, 0.18, 0.06, "$I$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── N oilasi (78--79): DEF urinish uchburchagi ─────────────────
def oila_N(ab, bc, ca, lab_ca, lab_cb, lab_ab):
    A, B, C = tuz(ab, bc, ca, 4.6)
    I, r = ichki(A, B, C)
    D, E, F = asos(I, A, C), asos(I, C, B), asos(I, A, B)
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\fill[boya] %s -- %s -- %s -- cycle;" % (k(D), k(E), k(F)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(D), k(E), k(F)),
         r"\nuqta{%s}" % k(I),
         orta(A, C, -0.48, 0.06, lab_ca), orta(C, B, 0.48, 0.06, lab_cb),
         orta(A, B, 0, -0.56, lab_ab)]
    t += belgilar(A, B, C)
    t += [yorliq(D, -0.22, 0.04, "$D$"), yorliq(E, 0.22, 0.06, "$E$"),
          yorliq(F, 0.0, -0.26, "$F$"), yorliq(I, 0.2, 0.0, "$I$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
BISS = r"$I$-bissektrisalar kesishish nuqtasi. "
TOGRI = r"$ABC$-to'g'ri burchakli uchburchak; "
MUNT = r"$ABC$-muntazam uchburchak; "
ICHKI_M = r"$I$ - ichki aylana markazi; "


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--8: I dan tomongacha masofalar
    q(1, BISS + r"$EI=4$; $IF=x=?$", oila_A("$4$", "$x$"))
    q(2, BISS + r"$IF=5$; $EI=x=?$", oila_A("$x$", "$5$"))
    q(3, BISS + r"$IF=x+1$; $EI=3-x$; $x=?$",
      oila_A("$3-x$", "$x+1$"))
    q(4, BISS + r"$IF=x+2$; $EI=6-x$; $x=?$",
      oila_A("$6-x$", "$x+2$"))
    q(5, BISS + r"$IF=6$; $EI=x$; $IG=y$;\quad $x+y=?$",
      oila_A("$x$", "$6$", "$y$"))
    q(6, BISS + r"$IF=5$; $EI=x-1$; $IG=y-2$;\quad $2x+3y=?$",
      oila_A("$x-1$", "$5$", "$y-2$"))
    q(7, BISS + r"$x+y+z=24$; $IF=z$; $EI=x$; $IG=y$; $x,y,z=?$",
      oila_A("$x$", "$z$", "$y$"))
    q(8, BISS + r"$x+y+z=33$; $IF=z$; $EI=x$; $IG=y$; $x,y,z=?$",
      oila_A("$x$", "$z$", "$y$"))

    # 9--14: urinish nuqtalari ajratgan bo'laklar
    q(9, BISS + r"$BF=6$; $BE=x=?$",
      oila_B(be="$x$", bf="$6$", g_bor=False))
    q(10, BISS + r"$BF=10$; $BE=x+2$, $x=?$",
      oila_B(be="$x+2$", bf="$10$", g_bor=False))
    q(11, BISS + r"$BF=10$; $BE=x$; $AE=8$; $AG=y$; $x+2y=?$",
      oila_B(be="$x$", bf="$10$", ae="$8$", ag="$y$"))
    q(12, BISS + r"$BF=8$; $BE=x+2$; $AE=9$; $AG=y-1$; $x+y=?$",
      oila_B(be="$x+2$", bf="$8$", ae="$9$", ag="$y-1$"))
    q(13, BISS + r"$BF=x-1$; $BE=8$; $AG=10$; $AE=y+1$; "
      r"$FC=9$; $GC=z-2$; $x+y+z=?$",
      oila_B(be="$8$", bf="$x-1$", ae="$y+1$", ag="$10$",
             fc="$9$", gc="$z-2$"))
    q(14, BISS + r"$BF=x-2$; $BE=9$; $AG=10$; $AE=y-1$; "
      r"$FC=10$; $GC=z+1$; $x+2y+3z=?$",
      oila_B(be="$9$", bf="$x-2$", ae="$y-1$", ag="$10$",
             fc="$10$", gc="$z+1$"))

    # 15--21: ichki chizilgan aylana, urinma kesmalar
    q(15, r"$BE=10$; $BF=x=?$", oila_C(be="$10$", bf="$x$"))
    q(16, r"$BE=9$; $FC=7$; $BF=x$; $DC=y$; $x+2y=?$",
      oila_C(be="$9$", fc="$7$", bf="$x$", dc="$y$"))
    q(17, r"$BE=10$; $FC=8$; $DA=6$; $BF=x$; $DC=y$; $AE=z$; $x+y+z=?$",
      oila_C(be="$10$", fc="$8$", ad="$6$", bf="$x$", dc="$y$",
             ae="$z$"))
    q(18, r"$BA=10$; $AC=12$; $BC=14$; $BF=x=?$",
      oila_C(bc=14, ca=12, ab=10, ab_lab="$10$", ac_lab="$12$",
             bc_lab="$14$", bf="$x$"))
    q(19, r"$BA=14$; $AC=12$; $BC=16$; $DC=x=?$",
      oila_C(bc=16, ca=12, ab=14, ab_lab="$14$", ac_lab="$12$",
             bc_lab="$16$", dc="$x$"))
    q(20, r"$BA=13$; $AC=12$; $BC=14$; $EA=x=?$",
      oila_C(bc=14, ca=12, ab=13, ab_lab="$13$", ac_lab="$12$",
             bc_lab="$14$", ae="$x$"))
    q(21, r"$BA=16$; $AC=12$; $BC=18$; $AD=x=?$",
      oila_C(bc=18, ca=12, ab=16, ab_lab="$16$", ac_lab="$12$",
             bc_lab="$18$", ad="$x$"))

    # 22--24: burchakni kesuvchi urinma
    q(22, r"$BA=10$; $AC=8$; $BC=12$; $NK$-aylanaga urinma; "
      r"$P_{\mathrm{ANK}}=?$",
      oila_D(12, 8, 10, "A", "$N$", "$K$", "$G$",
             "$10$", "$8$", "$12$"))
    q(23, r"$BA=12$; $AC=10$; $BC=14$; $NK$-aylanaga urinma; "
      r"$P_{\mathrm{ANK}}=?$",
      oila_D(14, 10, 12, "A", "$N$", "$K$", "$G$",
             "$12$", "$10$", "$14$"))
    q(24, r"$BA=10$; $AC=10$; $BC=12$; $MN$-aylanaga urinma; "
      r"$P_{\mathrm{BNM}}=?$",
      oila_D(12, 10, 10, "B", "$M$", "$N$", "$G$",
             "$10$", "$10$", "$12$"))

    # 25--28: markazdan o'tuvchi parallel chiziq
    q(25, r"$BA=13$; $AC=11$; $I$-ichki chizilgan aylana markazi; "
      r"$LK\parallel BC$; $P_{\mathrm{ALK}}=?$",
      oila_E(12, 11, 13, "BC", "$L$", "$K$", "$13$", "$11$", None))
    q(26, r"$BA=14$; $AC=12$; $I$-ichki chizilgan aylana markazi; "
      r"$LK\parallel BC$; $P_{\mathrm{ALK}}=?$",
      oila_E(13, 12, 14, "BC", "$L$", "$K$", "$14$", "$12$", None))
    q(27, r"$BA=12$; $AC=12$; $BC=14$; $I$-ichki chizilgan aylana "
      r"markazi; $MN\parallel AB$; $P_{\mathrm{MNC}}=?$",
      oila_E(14, 12, 12, "AB", "$M$", "$N$", "$12$", "$12$", "$14$"))
    q(28, r"$BA=14$; $AC=12$; $BC=16$; $I$-ichki chizilgan aylana "
      r"markazi; $AB\parallel MN$; $P_{\mathrm{MNC}}=?$",
      oila_E(16, 12, 14, "AB", "$M$", "$N$", "$14$", "$12$", "$16$"))

    # 29--33: to'g'ri burchakli uchburchak
    q(29, TOGRI + r"$CE=6$; $EB=4$; $AF=x=?$",
      oila_F(8, 6, lab_ce="$6$", lab_eb="$4$", lab_af="$x$"))
    q(30, TOGRI + r"$CE=9$; $EB=6$; $AF=x=?$",
      oila_F(12, 9, lab_ce="$9$", lab_eb="$6$", lab_af="$x$"))
    q(31, TOGRI + r"$CF=21$; $DB=4$; $AD=?$",
      oila_F(24, 7, lab_cf="$21$", lab_db="$4$", lab_ad="$x$"))
    q(32, TOGRI + r"$AC=12$; $AB=5$; $r=?$",
      oila_F(12, 5, lab_ac="$12$", lab_ab="$5$"))
    q(33, TOGRI + r"$AC=40$; $AB=9$; $r=?$",
      oila_F(40, 9, lab_ac="$40$", lab_ab="$9$"))

    # 34--37: muntazam uchburchak
    q(34, MUNT + r"$CD$- mediana; $h=15$; $r=?$",
      oila_G(lab_h="$15$", belgi_teng=True))
    q(35, MUNT + r"$CD$- bissektrisa; $h=18$; $r=?$",
      oila_G(lab_h="$18$"))
    q(36, MUNT + r"$AB=12$; $ID=r=?$", oila_G(lab_ab="$12$"))
    q(37, MUNT + r"$AB=6\sqrt3$; $ID=r=?$",
      oila_G(lab_ab=r"$6\sqrt3$"))

    # 38--47: radius va tomonlar
    q(38, r"$AC=10$; $CB=10$; $AB=12$; $r=?$",
      oila_H(12, 10, 10, "$10$", "$10$", "$12$", nuqtalar=True))
    q(39, r"$AC=20$; $CB=20$; $AB=32$; $r=?$",
      oila_H(32, 20, 20, "$20$", "$20$", "$32$"))
    q(40, r"$AC=15$; $CB=15$; $AB=24$; $r=?$",
      oila_H(24, 15, 15, "$15$", "$15$", "$24$"))
    q(41, r"$AC=25$; $CB=25$; $AB=40$; $r=?$",
      oila_H(40, 25, 25, "$25$", "$25$", "$40$"))
    q(42, r"$AC=12$; $CB=14$; $AB=16$; $r=?$",
      oila_H(16, 14, 12, "$12$", "$14$", "$16$"))
    q(43, r"$AC=7$; $CB=8$; $AB=9$; $r=?$",
      oila_H(9, 8, 7, "$7$", "$8$", "$9$"))
    q(44, r"$AC=13$; $CB=14$; $AB=15$; $r=?$",
      oila_H(15, 14, 13, "$13$", "$14$", "$15$"))
    q(45, r"$AC=18$; $CB=20$; $AB=22$; $r=?$",
      oila_H(22, 20, 18, "$18$", "$20$", "$22$"))
    q(46, r"$AD=10$; $\angle CAD=60^{\circ}$; $r=?$",
      oila_H(16, 14, 12, lab_ad="$10$", burchak=r"$60^{\circ}$"))
    q(47, r"$AD=8$; $\cos\alpha=\dfrac{3}{5}$; $r=?$",
      oila_H(16, 14, 12, lab_ad="$8$", burchak=r"$\alpha$"))

    # 48--49: IC va IB
    q(48, TOGRI + ICHKI_M + r"$IC=10$; $IB=4\sqrt2$; $CB=?$",
      oila_I(12, 8, "$10$", r"$4\sqrt2$", "$x$"))
    q(49, TOGRI + ICHKI_M + r"$IC=8$; $IB=6\sqrt2$; $CB=?$",
      oila_I(12, 7, "$8$", r"$6\sqrt2$", "$x$"))

    # 50--55: yuz
    q(50, TOGRI + ICHKI_M + r"$CD=8$; $DB=4$; $S_{\mathrm{ABC}}=?$",
      oila_J(6.25, 10.25, lab_bd="$4$", lab_dc="$8$"))
    q(51, TOGRI + ICHKI_M + r"$CD=10$; $DB=6$; $S_{\mathrm{ABC}}=?$",
      oila_J(9.14, 13.14, lab_bd="$6$", lab_dc="$10$"))
    q(52, TOGRI + ICHKI_M + r"$EC=12$; $FB=8$; $S_{\mathrm{ABC}}=?$",
      oila_J(12, 16, lab_af="$8$", lab_ae="$12$"))
    q(53, TOGRI + ICHKI_M + r"$BC=10$; $ID=2$; $S_{\mathrm{ABC}}=?$",
      oila_J(6, 8, lab_id="$2$", lab_bc="$10$"))
    q(54, TOGRI + ICHKI_M + r"$BC=18$; $ID=4$; $S_{\mathrm{ABC}}=?$",
      oila_J(11, 15, lab_id="$4$", lab_bc="$18$"))
    q(55, TOGRI + ICHKI_M + r"$BC=25$; $ID=3$; $S_{\mathrm{ABC}}=?$",
      oila_J(15, 20, lab_id="$3$", lab_bc="$25$"))

    # 56--58: ikki ichki aylana, MN
    q(56, r"$ABC$-teng yonli uchburchak; $AD=10$; $DB=4$; "
      r"$\angle CAB=\angle ABC$; $MN=?$",
      oila_K(10, 4, "$10$", "$4$"))
    q(57, r"$ABC$-teng yonli uchburchak; $AD=12$; $DB=6$; "
      r"$\angle CAB=\angle ABC$; $MN=?$",
      oila_K(12, 6, "$12$", "$6$"))
    q(58, r"$ABC$-teng yonli uchburchak; $AD=15$; $MN=3$; "
      r"$\angle CAB=\angle ABC$; $DB=x=?$",
      oila_K(15, 5, "$15$", "$x$", lab_mn="$3$"))

    # 59--60: balandlik ajratgan ikki aylana
    q(59, TOGRI + r"$I_1M=8$; $I_2N=6$; $IK=x=?$",
      oila_L("$8$", "$6$", "$x$"))
    q(60, TOGRI + r"$I_1M=12$; $I_2N=9$; $IK=?$",
      oila_L("$12$", "$9$", "$x$"))

    # 61--73: chizmasiz
    q(61, r"Tomonlari 7; 8; 9 bo'lgan uchburchakka ichki chizilgan "
      r"aylana uning kichik tomonini urinish nuqtasida qanday "
      r"uzunlikdagi kesmalarga ajratadi?")
    q(62, r"Tomonining uzunligi $4\sqrt3$ bo'lgan muntazam "
      r"uchburchakka ichki chizilgan aylana radiusini toping.")
    q(63, r"Muntazam uchburchak balandligi 15 ga teng. Unga ichki "
      r"chizilgan aylana radiusini toping.")
    q(64, r"Yuzasi $36\sqrt3$ ga teng bo'lgan muntazam uchburchakka "
      r"ichki chizilgan aylana radiusini toping.")
    q(65, r"Tomonlari 20; 13; 21 bo'lgan uchburchakka ichki chizilgan "
      r"aylana radiusini toping.")
    q(66, r"$ABC$ uchburchakka ichki chizilgan aylana uning $AB$; "
      r"$BC$ va $CA$ tomonlariga mos ravishda $D$; $E$; $F$ "
      r"nuqtalarda urinadi. Agar $\angle BAC=50^{\circ}$ va "
      r"$\angle ABC=80^{\circ}$ bo'lsa, $\angle DEF=?$")
    q(67, r"To'g'ri burchakli uchburchakka ichki chizilgan aylana "
      r"markazidan gipotenuza uchlarigacha bo'lgan masofalar "
      r"$\sqrt7$ va $\sqrt{14}$ ga teng bo'lsa, uchburchak "
      r"gipotenuzasini toping.")
    q(68, r"$ABC$ teng yonli ($AB=BC$) uchburchakda $AB:AC=5:6$. "
      r"Uchburchakka ichki chizilgan aylana radiusi 9 ga teng "
      r"bo'lsa, uchburchak yuzini toping.")
    q(69, r"$ABC$ uchburchakda $H-$ balandliklar kesishish nuqtasi, "
      r"$I-$ ichki chizilgan aylana markazi bo'lsin. Agar "
      r"$\angle BAC=40^{\circ}$ va $\angle ABC=75^{\circ}$ bo'lsa, "
      r"$\angle HAI=?$")
    q(70, r"Katetlari 2,25 va 3 ga teng bo'lgan to'g'ri burchakli "
      r"uchburchakka ichki chizilgan aylana radiusini toping.")
    q(71, r"To'g'ri burchakli uchburchakning gipotenuzasi unga ichki "
      r"chizilgan aylana urinish nuqtasida 9 va 14 ga teng "
      r"kesmalarga ajraladi. Uchburchak yuzini toping.")
    q(72, r"$ABC$ uchburchakka ichki chizilgan aylana radiusi 5 ga "
      r"teng bo'lsin. $\dfrac{1}{h_a}+\dfrac{1}{h_b}+\dfrac{1}{h_c}$ "
      r"ifoda qiymatini toping.")
    q(73, r"To'g'ri burchakli uchburchakka ichki chizilgan aylana "
      r"katetlardan birini to'g'ri burchak uchidan boshlab "
      r"hisoblaganda uzunligi $a$ va $b$ bo'lgan kesmalarga "
      r"ajratadi. Bu uchburchak perimetrini toping.")

    # 74--85: iqtidorli o'quvchilar uchun
    q(74, r"$ABC$-teng yonli uchburchak; $BC=10$; "
      r"$\sin\alpha=\dfrac{12}{13}$; $r=?$",
      oila_M("$r$", lab_yon="$10$", burchak_uch="A"))
    q(75, r"$ABC$-teng yonli uchburchak; $r=5$; "
      r"$\cos\dfrac{\alpha}{2}=\dfrac{12}{13}$; $AC=BC=?$",
      oila_M("$5$", burchak_uch="C"))
    q(76, TOGRI + r"$I_1M=16$; $I_2N=12$; $AD=x=?$",
      oila_L("$16$", "$12$", "$x$", x_joyi="AD"))
    q(77, TOGRI + r"$I_1M=20$; $I_2N=15$; $AD=x=?$",
      oila_L("$20$", "$15$", "$x$", x_joyi="AD"))
    q(78, r"$AC=8$; $CB=15$; $BA=17$; $S_{\mathrm{DEF}}=?$",
      oila_N(17, 15, 8, "$8$", "$15$", "$17$"))
    q(79, r"$AC=13$; $CB=14$; $BA=15$; $S_{\mathrm{DEF}}=?$",
      oila_N(15, 14, 13, "$13$", "$14$", "$15$"))
    q(80, r"$ABC$ uchburchakka ichki chizilgan aylana uning $AB$; "
      r"$BC$ va $CA$ tomonlariga mos ravishda $D$; $E$; $F$ "
      r"nuqtalarda urinadi. Agar $\dfrac{AD}{DB}=\dfrac43$ va "
      r"$\dfrac{BE}{EC}=\dfrac23$ bo'lsa, $\dfrac{CF}{FA}=?$")
    q(81, r"$ABC$ uchburchakda $AD$; $BE$; $CF$ balandliklar "
      r"o'tkazildi. Agar $AB=10$; $BC=10$ va $CA=12$ bo'lsa, "
      r"$BFD$ uchburchakka ichki chizilgan aylana radiusini toping.")
    q(82, r"$ABC$ uchburchakda $CD$ mediana. $ACD$ va $BCD$ "
      r"uchburchaklarga ichki chizilgan aylanalar $CD$ ga $M$ va "
      r"$N$ nuqtalarda urinadi. Agar $AC-BC=4$ bo'lsa, $MN$ kesma "
      r"uzunligini toping.")
    q(83, r"$ABC$ teng yonli uchburchakning $AC$ asosida $D$ nuqta "
      r"olingan bo'lib, $AD=4$ va $DC=2$. $ABD$ va $DBC$ "
      r"uchburchaklarga ichki chizilgan aylanalar $DB$ ga $M$ va "
      r"$N$ nuqtalarda urinadi. $MN$ kesma uzunligini toping.")
    q(84, r"Tomonlarining uzunliklari 10, 17, 21 ga teng bo'lgan "
      r"uchburchakning katta tomoniga balandlik tushirilgan. Hosil "
      r"bo'lgan ikkita to'g'ri burchakli uchburchaklarga ichki "
      r"chizilgan aylana markazlari orasidagi masofani toping.")
    q(85, r"Tomonlari uzunliklari 13, 37, 40 ga teng bo'lgan "
      r"uchburchakka ichki aylana chizilgan. Bu aylanaga urinuvchi "
      r"va uchburchakning 40 ga teng bo'lgan tomoniga parallel "
      r"to'g'ri chiziq uchburchakni ikkita qismga ajratadi. Hosil "
      r"bo'lgan uchburchakli qismga ichki chizilgan aylana "
      r"radiusini toping.")
    return m


# Kitobning javob kaliti (283-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    "$4$", "$5$", "$1$", "$2$", "$12$", "$33$", "$8;8;8$", "$11;11;11$",
    "$6$", "$8$", "$26$", "$16$", "$29$", "$60$", "$10$", "$23$", "$24$",
    "$6$", "$7$", "$5,5$", "$5$", "$6$", "$8$", "$12$", "$24$", "$26$",
    "$26$", "$28$", "$2$", "$3$", "$3$", "$2$", "$4$", "$5$", "$6$",
    r"$2\sqrt3$", "$3$", "$3$", r"$\frac{16}{3}$", "$4$",
    r"$\frac{20}{3}$", r"$\sqrt{15}$", r"$\sqrt5$", "$4$", r"$4\sqrt2$",
    r"$\frac{10\sqrt3}{3}$", "$4$", r"$2\sqrt{53}$", r"$2\sqrt{58}$",
    "$32$", "$60$", "$96$", "$24$", "$88$", "$84$", "$3$", "$3$", "$9$",
    "$10$", "$15$", "3 va 4", "$2$", "$5$", r"$2\sqrt3$",
    r"$\frac{14}{3}$", r"$65^{\circ}$", r"$\sqrt{35}$", "$432$",
    r"$5^{\circ}$", "$0,75$", "$126$", "$0,2$",
    r"$\frac{2b(a+b)}{b-a}$", r"$\frac{10}{3}$", "$19,5$", "$48$",
    "$60$", r"$\frac{180}{17}$", r"$\frac{1344}{65}$", "$9:8$",
    r"$\frac{21}{25}$", "$2$", "$1$", r"$\sqrt{26}$",
    r"$\frac{16}{27}$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 21-MAVZU
%%  "Uchburchakka ichki chizilgan aylana" (271–283-betlar, 85 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob21_asl.py
%%
%%  74--85-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 61--73 va 80--85 chizmasiz, faqat matn bilan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_21-mavzu_asl.tex
%% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}

\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize 21.\ UCHBURCHAKKA ICHKI CHIZILGAN AYLANA}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}
\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{#1}\vspace{0.8mm}}

\tikzset{
  nuq/.style={circle,fill,inner sep=1.05pt},
  chiz/.style={thick},
  belgi/.style={font=\footnotesize,fill=white,inner sep=0.7pt},
  boya/.style={fill=nazbr,fill opacity=0.55},
}
%% DIQQAT: makroslar argumentni QAVSI BILAN oladi -- `\lb{(1,2)}{(0,0.2)}{$A$}`.
\newcommand{\lb}[3]{\node[belgi] at ($#1+#2$) {#3};}
\newcommand{\lbm}[4]{\node[belgi] at ($#1!0.5!#2+#3$) {#4};}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{21.\ Uchburchakka ichki chizilgan aylana}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 271--283-betlar\ \ ·\ \ 85 masala}
\par\vspace{2.5mm}}

\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s" % yoq)
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn, chizma in m:
        if no == 74:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
        if chizma:
            tana.append("\\chizma{%s}\n" % chizma)
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for x in m if x[2])
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d (chizmali %d, chizmasiz %d)"
          % (len(m), chizmali, len(m) - chizmali))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
