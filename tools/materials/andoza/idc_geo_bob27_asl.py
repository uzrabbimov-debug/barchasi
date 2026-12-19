# -*- coding: utf-8 -*-
"""IDC «Geometriya» 27-bob — "Vektorlar. 1-qism".

Kitobning 341--348-betlari (83 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmadagi nuqtalar va vektorlar kitobning JAVOB KALITIDAN teskari
hisoblab tiklangan: masalan 13-javob $\\vec{AB}=(9;5)$ va 12-javob
$\\vec{BM}=(-9;-6)$ bir vaqtda $A(-3;-2)$, $B(6;3)$, $M(-3;-3)$ ni
beradi. Shu sababli chizma javoblarga to'la mos.

Yasash:  python tools/materials/andoza/idc_geo_bob27_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_27-mavzu_asl.tex"
JAMI = 83


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def yorliq(P, dx, dy, matn) -> str:
    return r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, matn)


def orta(P, Q, dx, dy, matn) -> str:
    return r"\lbm{%s}{%s}{(%s,%s)}{%s}" % (k(P), k(Q), dx, dy, matn)


def tashqariga(P, O, matn, masofa=0.26) -> str:
    d = birlik((P[0] - O[0], P[1] - O[1]))
    return yorliq(P, round(masofa * d[0], 3), round(masofa * d[1], 3), matn)


def teng_belgi(P, Q, t=0.5, uzun=0.1):
    """Kesma o'rtasiga qiya tenglik shtrixi."""
    d = birlik((Q[0] - P[0], Q[1] - P[1]))
    n = (-d[1], d[0])
    M = (P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1]))
    u = birlik((d[0] + n[0] * 1.7, d[1] + n[1] * 1.7))
    return r"\draw[line width=0.7pt] %s -- %s;" % (
        k((M[0] - uzun * u[0], M[1] - uzun * u[1])),
        k((M[0] + uzun * u[0], M[1] + uzun * u[1])))


# ── koordinata panjarasi (11--25) ──────────────────────────────
def panjara(xmin, xmax, ymin, ymax, nuqtalar=(), oqlar=(), qadam=0.5):
    """`nuqtalar` -- (nom, x, y, dx, dy); `oqlar` -- (nom, x1,y1,x2,y2,dx,dy)."""
    t = [r"\begin{tikzpicture}[x=%scm,y=%scm]" % (qadam, qadam),
         r"\draw[help lines,color=nazbr,step={(1,1)}] (%s,%s) grid (%s,%s);"
         % (xmin - 1, ymin - 1, xmax + 1, ymax + 1),
         r"\draw[->,thick] (%s,0) -- (%s,0);" % (xmin - 1.2, xmax + 1.2),
         r"\draw[->,thick] (0,%s) -- (0,%s);" % (ymin - 1.2, ymax + 1.2)]
    for x in range(xmin, xmax + 1):
        if x:
            t.append(r"\node[font=\scriptsize,inner sep=1.2pt,"
                     r"anchor=north] at (%s,-0.08) {$%s$};" % (x, x))
    for y in range(ymin, ymax + 1):
        if y:
            t.append(r"\node[font=\scriptsize,inner sep=1.2pt,"
                     r"anchor=east] at (-0.1,%s) {$%s$};" % (y, y))
    for nom, x, y, dx, dy in nuqtalar:
        t += [r"\fill (%s,%s) circle (2pt);" % (x, y),
              r"\node[font=\footnotesize] at (%s,%s) {$%s$};"
              % (x + dx, y + dy, nom)]
    for nom, x1, y1, x2, y2, dx, dy in oqlar:
        t += [r"\draw[-{Stealth[length=5pt]},line width=1.1pt] "
              r"(%s,%s) -- (%s,%s);" % (x1, y1, x2, y2),
              r"\node[font=\footnotesize] at (%s,%s) {$\vec{%s}$};"
              % ((x1 + x2) / 2.0 + dx, (y1 + y2) / 2.0 + dy, nom)]
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── parallelogramm (66--71) ────────────────────────────────────
def parallelogramm():
    A, B = (0.0, 0.0), (0.9, 2.0)
    D = (2.6, 0.0)
    C = (B[0] + D[0], B[1])
    E = ((A[0] + C[0]) / 2.0, (A[1] + C[1]) / 2.0)
    F = (A[0] + 0.75 * (C[0] - A[0]), A[1] + 0.75 * (C[1] - A[1]))
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(B), k(D)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(A), k(B)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(A), k(D)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(A), k(C)),
         orta(A, B, -0.24, 0.0, r"$\vec{a}$"),
         orta(A, D, 0.0, -0.26, r"$\vec{b}$"),
         teng_belgi(E, F), teng_belgi(F, C),
         r"\nuqta{%s}" % k(E), r"\nuqta{%s}" % k(F),
         yorliq(E, 0.02, -0.24, "$E$"), yorliq(F, -0.06, 0.22, "$F$"),
         yorliq(A, -0.24, -0.06, "$A$"), yorliq(B, -0.1, 0.24, "$B$"),
         yorliq(C, 0.22, 0.16, "$C$"), yorliq(D, 0.22, -0.14, "$D$"),
         r"\end{tikzpicture}"]
    return "\n".join(t)


# ── muntazam oltiburchak (72--76) ──────────────────────────────
def oltiburchak_ab():
    R = 1.6
    P = [(R * math.cos(math.radians(240 + i * 60)),
          R * math.sin(math.radians(240 + i * 60))) for i in range(6)]
    A, B, C, D, E, F = P
    O = (0.0, 0.0)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in P),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(A), k(B)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(B), k(C)),
         orta(A, B, 0.0, -0.26, r"$\vec{a}$"),
         orta(B, C, 0.26, -0.04, r"$\vec{b}$")]
    for nom, p in zip("ABCDEF", P):
        t.append(tashqariga(p, O, "$%s$" % nom))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── trapetsiya, AD:BC = 5:2 (77--81) ───────────────────────────
def trapetsiya_oe():
    A, D = (0.0, 0.0), (3.6, 0.0)
    h = 1.55
    B = (0.85, h)
    C = (B[0] + 3.6 * 2.0 / 5.0, h)
    # diagonallar kesishmasi: AO:OC = AD:BC = 5:2
    O = (A[0] + 5.0 / 7.0 * (C[0] - A[0]), A[1] + 5.0 / 7.0 * (C[1] - A[1]))
    # E -- CD tomonida, OE || AD
    tt = (O[1] - C[1]) / (D[1] - C[1])
    E = (C[0] + tt * (D[0] - C[0]), O[1])
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(A), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(B), k(D)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(A), k(B)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(D), k(C)),
         r"\draw[-{Stealth[length=5pt]},line width=1.1pt] %s -- %s;"
         % (k(O), k(E)),
         orta(A, B, -0.24, -0.04, r"$\vec{a}$"),
         orta(D, C, 0.26, 0.0, r"$\vec{b}$"),
         r"\nuqta{%s}" % k(O),
         yorliq(O, -0.04, 0.22, "$O$"), yorliq(E, 0.2, 0.14, "$E$"),
         yorliq(A, -0.24, -0.08, "$A$"), yorliq(B, -0.1, 0.24, "$B$"),
         yorliq(C, 0.06, 0.24, "$C$"), yorliq(D, 0.22, -0.12, "$D$"),
         r"\end{tikzpicture}"]
    return "\n".join(t)


# ── beshburchak va tomonlar o'rtalari (82) ─────────────────────
def beshburchak_ortalar():
    A, B = (0.0, 0.0), (2.1, 0.05)
    C, D = (2.45, 2.75), (0.35, 2.9)
    E = (0.0, 1.55)
    uch = [A, B, C, D, E]
    nom = ["A", "B", "C", "D", "E"]
    # o'rtalar: O(AB), P(BC), R(CD), S(DE), T(EA)
    ort = (("O", A, B, 0.0, -0.24), ("P", B, C, 0.24, 0.0),
           ("R", C, D, 0.0, 0.24), ("S", D, E, 0.22, 0.06),
           ("T", E, A, 0.22, 0.0))
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in uch)]
    for nomi, X1, X2, dx, dy in ort:
        M = ((X1[0] + X2[0]) / 2.0, (X1[1] + X2[1]) / 2.0)
        t += [r"\nuqta{%s}" % k(M), yorliq(M, dx, dy, "$%s$" % nomi)]
    sil = {"A": (-0.22, -0.16), "B": (0.22, -0.16), "C": (0.22, 0.16),
           "D": (-0.06, 0.24), "E": (0.22, 0.06)}
    for n, p in zip(nom, uch):
        t.append(yorliq(p, sil[n][0], sil[n][1], "$%s$" % n))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── to'g'ri to'rtburchak va kvadrat (83) ───────────────────────
def togri_kvadrat():
    A, B = (0.0, 0.0), (3.6, 0.0)
    C, D = (3.6, 2.2), (0.0, 2.2)
    G = (1.8, 1.1)
    s = 1.55
    kv = [(G[0] + s * math.cos(math.radians(270 + i * 90)),
           G[1] + s * math.sin(math.radians(270 + i * 90)))
          for i in range(4)]
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in kv),
         r"\nuqta{%s}" % k(G), yorliq(G, 0.2, 0.06, "$G$"),
         yorliq(A, -0.22, -0.14, "$A$"), yorliq(B, 0.22, -0.14, "$B$"),
         yorliq(C, 0.22, 0.14, "$C$"), yorliq(D, -0.22, 0.14, "$D$")]
    for nomi, p in zip(("A_1", "B_1", "C_1", "D_1"), kv):
        t.append(tashqariga(p, G, "$%s$" % nomi, 0.28))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
# Chizmadagi nuqtalar javob kalitidan tiklangan (11--20).
NUQTALAR = (("A", -3, -2, -0.45, 0.4), ("B", 6, 3, 0.4, 0.4),
            ("C", 3, -4, 0.4, 0.4), ("D", -2, 1, -0.45, 0.4),
            ("E", 2, 4, 0.45, 0.4), ("F", 0, 4, -0.45, 0.4),
            ("M", -3, -3, -0.45, -0.4), ("N", 0, -3, 0.45, -0.4),
            ("O", -1, -2, 0.0, 0.45))
# Vektorlar: a(-3;-2), b(2;-3), c(-1;3), d(3;1), e(-2;-3)
OQLAR = (("a", 4, 4, 1, 2, 0.35, 0.3), ("b", -3, 4, -1, 1, -0.4, 0.25),
         ("c", 1, -2, 0, 1, 0.8, -0.1), ("d", -4, -2, -1, -1, -0.1, -0.4),
         ("e", 5, 0, 3, -3, 0.45, 0.1))


def _chizma(m):
    """Guruh sarlavhasiga qo'shiladigan chizma.

    Chizma masalaga emas, GURUH sarlavhasiga tegishli: qo'llanmada
    sarlavha guruhdagi har bir masalaga qaytariladi, shuning uchun
    chizma ham har bir savol beti bilan birga chiqadi.
    """
    return "\n" + r"\chizma{%s}" % m


CHIZMA_NUQTA = _chizma(panjara(-4, 6, -4, 4, NUQTALAR))
CHIZMA_OQ = _chizma(panjara(-4, 5, -3, 4, (), OQLAR))
CHIZMA_PAR = _chizma(parallelogramm())
CHIZMA_OLTI = _chizma(oltiburchak_ab())
CHIZMA_TRAP = _chizma(trapetsiya_oe())

SARLAVHA = {
    1: (r"$A(-3;4)$, $B(0;5)$, $C(7;0)$, $D(5;-9)$, $E(-4;-4)$ "
        r"nuqtalar berilgan. Quyidagi vektorlarning koordinatalarini "
        r"toping."),
    11: r"Chizmaga ko'ra quyidagi vektorlarning koordinatalarini toping."
        + CHIZMA_NUQTA,
    21: r"Chizmaga ko'ra quyidagi vektorlarning koordinatalarini toping."
        + CHIZMA_OQ,
    31: (r"$\vec{a}(-4;2;1)$, $\vec{b}(3;0;7)$, $\vec{c}(2;5;-1)$ "
         r"vektorlar berilgan. $\vec{m}$ ning koordinatalarini toping."),
    66: r"Chizmaga ko'ra quyidagilarni $\vec{a}$ va $\vec{b}$ orqali "
        r"ifodalang.",
    72: r"$ABCDEF$ muntazam oltiburchak. Quyidagilarni $\vec{a}$ va "
        r"$\vec{b}$ orqali ifodalang.",
    77: r"Trapetsiyaning katta asosining kichik asosiga nisbati $5:2$ "
        r"kabi bo'lsa, so'ralganlarni $\vec{a}$ va $\vec{b}$ orqali "
        r"ifodalang. ($OE\parallel AD$)" + CHIZMA_TRAP,
}
GURUH = {1: "1--10", 11: "11--20", 21: "21--25", 31: "31--35",
         66: "66--71", 72: "72--76", 77: "77--81"}


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--10
    for no, v in enumerate(("AB", "CA", "AD", "BE", "AC",
                            "EC", "EA", "DA", "DE", "CE"), 1):
        q(no, r"$\overrightarrow{%s}$" % v)

    # 11--20 (chizma 11-masalada)
    for i, v in enumerate(("CN", "BM", "AB", "CE", "MF",
                           "EA", "AD", "EM", "ON", "OD")):
        no = 11 + i
        q(no, r"$\overrightarrow{%s}$" % v)

    # 21--25 (chizma 21-masalada)
    amal = ((21, r"$\vec{a}+\vec{b}$"), (22, r"$\vec{c}-\vec{d}$"),
            (23, r"$\vec{c}+\vec{d}$"), (24, r"$\vec{a}-\vec{c}$"),
            (25, r"$\vec{c}-\vec{e}$"))
    for no, matn in amal:
        q(no, matn + r" vektorning koordinatalarini toping.")

    # 26--30
    q(26, r"$A(-4;3)$ nuqta $\overrightarrow{AB}(5;7)$ vektorning "
      r"boshi bo'lsa, $B$ nuqtaning koordinatalarini toping.")
    q(27, r"$A(5;-7)$ vektorning boshi, $\overrightarrow{AB}(3;2)$ "
      r"bo'lsa, $B$ nuqtaning koordinatalarini toping.")
    q(28, r"$A(0;1)$ vektorning boshi, $\overrightarrow{AB}(-7;5)$ "
      r"bo'lsa, $B$ nuqtaning koordinatalarini toping.")
    q(29, r"$B(-4;3)$ vektorning oxiri, $\overrightarrow{AB}(2;9)$ "
      r"bo'lsa, $A$ nuqtaning koordinatalarini toping.")
    q(30, r"$B(-4;3)$ vektorning oxiri, $\overrightarrow{AB}(-5;3)$ "
      r"bo'lsa, $A$ nuqtaning koordinatalarini toping.")

    # 31--35
    for no, ifoda in ((31, r"3\vec{a}-4\vec{b}"),
                      (32, r"-\vec{a}-2\vec{b}"),
                      (33, r"\vec{b}-4\vec{c}"),
                      (34, r"\vec{a}-4\vec{c}"),
                      (35, r"-2\vec{a}+\vec{c}")):
        q(no, r"$\vec{m}=%s$" % ifoda)

    # 36--40: yoyish
    yoy = ((36, r"$\vec{a}(-2;4)$; $\vec{b}(-1;7)$; $\vec{c}(5;-5)$",
            r"$\vec{c}$", r"$\vec{a}$ va $\vec{b}$"),
           (37, r"$\vec{a}(1;5)$; $\vec{b}(2;-3)$; $\vec{c}(-4;-7)$",
            r"$\vec{c}$", r"$\vec{a}$ va $\vec{b}$"),
           (38, r"$\vec{a}(3;1)$; $\vec{b}(-1;4)$; $\vec{c}(2;18)$",
            r"$\vec{c}$", r"$\vec{a}$ va $\vec{b}$"),
           (39, r"$\vec{a}(-4;4)$; $\vec{b}(-2;1)$; $\vec{c}(4;0)$",
            r"$\vec{c}$", r"$\vec{a}$ va $\vec{b}$"),
           (40, r"$\vec{a}(-2;4;1)$; $\vec{b}(-1;7;2)$; "
            r"$\vec{c}(5;-9;0)$; $\vec{d}(-10;24;4)$",
            r"$\vec{d}$", r"$\vec{a}$, $\vec{b}$ va $\vec{c}$"))
    for no, berilgan, kim, kimlar in yoy:
        q(no, r"%s vektorlar berilgan. %s vektorni %s vektorlar "
          r"bo'yicha yoying." % (berilgan, kim, kimlar))

    # 41--45
    NUQ = r"$A(-4;3)$, $B(1;7)$, $C(5;-3)$ nuqtalar berilgan. Agar "
    for no, shart in (
            (41, r"$3\overrightarrow{AB}+4\overrightarrow{CD}=0$"),
            (42, r"$2\overrightarrow{AB}+3\overrightarrow{DC}=0$"),
            (43, r"$2\overrightarrow{AB}+3\overrightarrow{AD}=0$"),
            (44, r"$\overrightarrow{AB}+2\overrightarrow{BC}"
                 r"-\overrightarrow{AD}=0$"),
            (45, r"$4\overrightarrow{AB}-2\overrightarrow{BC}"
                 r"+3\overrightarrow{AD}=0$")):
        q(no, NUQ + shart + r" bo'lsa, $D$ nuqtaning koordinatalarini "
          r"toping.")

    # 46--48
    for no, v in ((46, "(-4;3;5)"), (47, "(1;2;4)"), (48, "(0;1;-1)")):
        q(no, r"$\vec{a}%s$ vektorning uzunligini toping." % v)

    # 49--51
    for no, v, uz in ((49, "(2;3;k)", r"\sqrt{62}"),
                      (50, "(2k;-5;k)", "15"), (51, "(-k;5;3k)", "25")):
        q(no, r"$\vec{a}%s$ va $|\vec{a}|=%s$ bo'lsa, $k$ ning "
          r"qiymatini toping." % (v, uz))

    # 52--54
    for no, v in ((52, r"\left(m;-\dfrac{2}{7};\dfrac{3}{7}\right)"),
                  (53, r"\left(2m;-\dfrac{2}{3};m\right)"),
                  (54, r"\left(m;\dfrac{5}{7};\dfrac{3}{7}\right)")):
        q(no, r"$\vec{a}%s$ birlik vektor bo'lsa, $m$ ning qiymatini "
          r"toping." % v)

    q(55, r"$\vec{a}(-2;1;0)$; $\vec{b}(4;2;m)$ vektorlar berilgan. "
      r"$\dfrac{\vec{a}+\vec{b}}{10}$ birlik vektor bo'lsa, $m$ ning "
      r"qiymatini toping.")

    # 56--60
    uzun = ((56, r"$\vec{a}(-2;1;0)$; $\vec{b}(2;5;-3)$",
             r"|\vec{a}+\vec{b}|"),
            (57, r"$\vec{a}(5;-1;-2)$; $\vec{b}(-2;1;0)$",
             r"|3\vec{a}+\vec{b}|"),
            (58, r"$\vec{a}(1{,}5;3;-1)$; $\vec{b}(2;7;-4)$",
             r"|2\vec{a}-\vec{b}|"),
            (59, r"$\vec{a}(-2;1;0)$; $\vec{b}(2;5;-3)$",
             r"|4\vec{a}+\vec{b}|"),
            (60, r"$\vec{a}(-2;1;0)$; $\vec{b}(2;5;-3)$",
             r"|\vec{a}-\vec{b}|"))
    for no, berilgan, nima in uzun:
        q(no, r"%s bo'lsa, $%s$ ni toping." % (berilgan, nima))

    # 61--65
    shartlar = (
        (61, r"|\vec{a}|=3", r"|\vec{a}+\vec{b}|=7",
         r"|\vec{a}-\vec{b}|=5", r"|\vec{b}|"),
        (62, r"|\vec{a}|=4", r"|\vec{a}+\vec{b}|=8",
         r"|\vec{a}-\vec{b}|=6", r"|\vec{b}|"),
        (63, r"|\vec{b}|=5", r"|\vec{a}+\vec{b}|=10",
         r"|\vec{a}-\vec{b}|=8", r"|\vec{a}|"),
        (64, r"|\vec{b}|=1", r"|\vec{a}+\vec{b}|=5",
         r"|\vec{a}-\vec{b}|=3", r"|\vec{a}|"),
        (65, r"|\vec{a}|=8", r"|\vec{b}|=4",
         r"|\vec{a}+\vec{b}|=10", r"|\vec{a}-\vec{b}|"))
    for no, s1, s2, s3, nima in shartlar:
        q(no, r"$%s$; $%s$; $%s$ bo'lsa, $%s$ ni toping."
          % (s1, s2, s3, nima))

    # 66--71 (chizma 66-masalada)
    for i, v in enumerate((r"\overrightarrow{AC}", r"\overrightarrow{BD}",
                           r"\overrightarrow{BE}", r"\overrightarrow{AF}",
                           r"\overrightarrow{CD}+\overrightarrow{DE}",
                           r"\overrightarrow{BF}")):
        no = 66 + i
        q(no, "$%s$" % v)

    # 72--76 (chizma 72-masalada)
    for i, v in enumerate(("FC", "CD", "DA", "EA", "FD")):
        no = 72 + i
        q(no, r"$\overrightarrow{%s}$" % v)

    # 77--81 (chizma 77-masalada)
    for i, v in enumerate(("BC", "AD", "AO", "OE", "AE")):
        no = 77 + i
        q(no, r"$\overrightarrow{%s}$" % v)

    q(82, r"$P,R,S,T,O$ nuqtalar tomonlarning mos ravishda o'rtalari "
      r"bo'lsa, $\overrightarrow{PC}+\overrightarrow{RD}"
      r"+\overrightarrow{SE}+\overrightarrow{TA}$ ni toping.",
      beshburchak_ortalar())
    q(83, r"$ABCD$ to'g'ri to'rtburchak va $A_{1}B_{1}C_{1}D_{1}$ "
      r"kvadrat va $G$ og'irlik markazi bo'lsa, "
      r"$\overrightarrow{AA_{1}}+\overrightarrow{BB_{1}}"
      r"+\overrightarrow{CC_{1}}+\overrightarrow{DD_{1}}$ ni toping.",
      togri_kvadrat())
    return m


# Kitobning javob kaliti (348-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    "$(3;1)$", "$(-10;4)$", "$(8;-13)$", "$(-4;-9)$", "$(10;-4)$",
    "$(11;4)$", "$(1;8)$", "$(-8;13)$", "$(-9;5)$", "$(-11;-4)$",
    "$(-3;1)$", "$(-9;-6)$", "$(9;5)$", "$(-1;8)$", "$(3;7)$",
    "$(-5;-6)$", "$(1;3)$", "$(-5;-7)$", "$(1;-1)$", "$(-1;3)$",
    "$(-1;-5)$", "$(-4;2)$", "$(2;4)$", "$(-2;-5)$", "$(1;6)$",
    "$(1;10)$", "$(8;-5)$", "$(-7;6)$", "$(-6;-6)$", "$(1;0)$",
    "$(-24;6;-25)$", "$(-2;-2;-15)$", "$(-5;-20;11)$", "$(-12;-18;5)$",
    "$(10;1;-3)$", r"$\vec{c}=-3\vec{a}+\vec{b}$",
    r"$\vec{c}=-2\vec{a}-\vec{b}$", r"$\vec{c}=2\vec{a}+4\vec{b}$",
    r"$\vec{c}=\vec{a}-4\vec{b}$",
    r"$\vec{d}=2\vec{a}+\vec{b}-\vec{c}$",
    r"$\left(-\frac{5}{4};-6\right)$",
    r"$\left(\frac{25}{3};-\frac{1}{3}\right)$",
    r"$\left(-\frac{22}{3};\frac{1}{3}\right)$", "$(9;-13)$",
    "$(-8;-9)$", r"$5\sqrt2$", r"$\sqrt{21}$", r"$\sqrt2$", r"$\pm7$",
    r"$\pm2\sqrt{10}$", r"$\pm2\sqrt{15}$", r"$\pm\frac{6}{7}$",
    r"$\pm\frac{1}{3}$", r"$\pm\frac{\sqrt{15}}{7}$", r"$\pm\sqrt{87}$",
    r"$3\sqrt5$", r"$\sqrt{209}$", r"$\sqrt6$", r"$3\sqrt{14}$",
    r"$\sqrt{41}$", r"$2\sqrt7$", r"$\sqrt{34}$", r"$\sqrt{57}$", "$4$",
    r"$2\sqrt{15}$", r"$\vec{a}+\vec{b}$", r"$\vec{b}-\vec{a}$",
    r"$\frac{\vec{b}-\vec{a}}{2}$", r"$\frac{3}{4}(\vec{a}+\vec{b})$",
    r"$\frac{-\vec{a}-\vec{b}}{2}$", r"$\frac{3\vec{b}-\vec{a}}{4}$",
    r"$2\vec{a}$", r"$\vec{b}-\vec{a}$", r"$-2\vec{b}$",
    r"$\vec{a}-2\vec{b}$", r"$\vec{a}+\vec{b}$",
    r"$\frac{2(\vec{a}-\vec{b})}{3}$",
    r"$\frac{5(\vec{a}-\vec{b})}{3}$",
    r"$\frac{5(5\vec{a}-2\vec{b})}{21}$",
    r"$\frac{10(\vec{a}-\vec{b})}{21}$",
    r"$\frac{5(7\vec{a}-4\vec{b})}{21}$", r"$\overrightarrow{BO}$",
    "$0$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 27-MAVZU
%%  "Vektorlar. 1-qism" (341–348-betlar, 83 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob27_asl.py
%%
%%  77--83-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_27-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 27.\ VEKTORLAR.\ 1-QISM}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}
\newcommand{\guruh}[2]{%
  \needspace{5\baselineskip}%
  \vspace{2.8mm}\par\noindent
  {\color{brand}\naz\small\textbf{#1.}}\ \small #2\par}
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
{\color{brand}\naz\Large\textbf{27.\ Vektorlar.\ 1-qism}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 341--348-betlar\ \ ·\ \ 83 masala}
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
        if no == 77:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}{%s}\n" % (GURUH[no], SARLAVHA[no]))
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
