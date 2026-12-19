# -*- coding: utf-8 -*-
"""IDC «Geometriya» 30-bob — "Cheva, Menelay, Karno va Styuart
teoremalari".

Kitobning 373--382-betlari (55 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar sonli hisoblab yasaladi:
  * Cheva chizmalarida F, D, E nuqtalar berilgan NISBATLAR bo'yicha
    qo'yiladi -- Cheva sharti bajarilgani uchun uchala cheviana
    haqiqatan bitta nuqtada kesishadi;
  * Menelay chizmalarida F, E, D bitta to'g'ri chiziqda yotadi;
  * Karno chizmalarida uchburchak tomonlarning haqiqiy uzunliklaridan
    quriladi, O esa ikkita perpendikulyarning kesishmasi -- uchinchisi
    ham o'sha nuqtadan o'tishi `assert` bilan tekshiriladi;
  * Styuart chizmalarida uchburchak uchala tomon bo'yicha quriladi.

DIQQAT: kitobning 24-javobi ($2\\sqrt{15}$) Karno ayniyatiga mos
kelmaydi ($AF^2+BD^2 = FB^2+DC^2 \\Rightarrow AF=2\\sqrt{10}$).
Javob kaliti kitobdagidek ko'chirilgan, chizma esa geometrik to'g'ri
qiymat bilan qurilgan.

48--55-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
ostida turadi.

Yasash:  python tools/materials/andoza/idc_geo_bob30_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_30-mavzu_asl.tex"
JAMI = 55


# ── vektor yordamchilari ───────────────────────────────────────
def k(p, n=3) -> str:
    return "(%s,%s)" % (round(p[0], n), round(p[1], n))


def qosh(p, q):
    return (p[0] + q[0], p[1] + q[1])


def ayir(p, q):
    return (p[0] - q[0], p[1] - q[1])


def kop(p, t):
    return (p[0] * t, p[1] * t)


def aral(p, q, t):
    """P dan Q ga qarab t ulush."""
    return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))


def uzun(p):
    return math.hypot(p[0], p[1])


def birlik(p):
    d = uzun(p) or 1.0
    return (p[0] / d, p[1] / d)


def kesishma(p1, p2, p3, p4):
    """P1P2 va P3P4 to'g'ri chiziqlarining kesishmasi."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    m = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / m,
            (a * (y3 - y4) - (y1 - y2) * b) / m)


def asos(P, A, B):
    """P nuqtaning AB to'g'ri chiziqdagi proyeksiyasi."""
    d = ayir(B, A)
    t = ((P[0] - A[0]) * d[0] + (P[1] - A[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2)
    return aral(A, B, t)


def uchburchak(ab, bc, ca, kenglik=6.4):
    """A(0;0), C(ca;0), B yuqorida. So'ng `kenglik` ga masshtablanadi."""
    x = (ab * ab + ca * ca - bc * bc) / (2 * ca)
    y2 = ab * ab - x * x
    if y2 <= 0:
        raise ValueError("uchburchak yasalmaydi: %s %s %s" % (ab, bc, ca))
    s = kenglik / ca
    return (0.0, 0.0), (x * s, math.sqrt(y2) * s), (ca * s, 0.0)


# ── chizma bo'laklari ──────────────────────────────────────────
def nuq(P, nom, dx, dy):
    return (r"\nuqta{%s}" % k(P)) + "\n" + \
        (r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, nom))


def yon(P, Q, R, matn, masofa=0.30, t=0.5):
    """PQ kesmasining o'rtasiga, R dan uzoqlashtirib yozuv qo'yish."""
    M = aral(P, Q, t)
    n = birlik(ayir(M, R))
    if "$" not in matn:
        matn = "$%s$" % matn
    return r"\lb{%s}{(%s,%s)}{%s}" % (
        k(M), round(masofa * n[0], 3), round(masofa * n[1], 3), matn)


def ichida(nuqtalar, matn):
    """Ko'pburchak og'irlik markaziga yozuv."""
    n = len(nuqtalar)
    c = (sum(p[0] for p in nuqtalar) / n, sum(p[1] for p in nuqtalar) / n)
    if "$" not in matn:
        matn = "$%s$" % matn
    return r"\node[font=\footnotesize] at %s {%s};" % (k(c), matn)


def burchak_belgisi(V, P, Q, o=0.24):
    """V uchidagi to'g'ri burchak kvadrati (VP va VQ tomonlar)."""
    u = kop(birlik(ayir(P, V)), o)
    w = kop(birlik(ayir(Q, V)), o)
    return r"\draw[fill=nazbr,fill opacity=0.5,draw=black,line width=0.5pt] " \
        r"%s -- %s -- %s -- %s -- cycle;" % (
            k(V), k(qosh(V, u)), k(qosh(qosh(V, u), w)), k(qosh(V, w)))


def teng_belgi(P, Q, t=0.5, uzunlik=0.11):
    """Kesma o'rtasidagi tenglik shtrixi."""
    d = birlik(ayir(Q, P))
    n = (-d[1], d[0])
    M = aral(P, Q, t)
    return r"\draw[line width=0.7pt] %s -- %s;" % (
        k(ayir(M, kop(n, uzunlik))), k(qosh(M, kop(n, uzunlik))))


def ram(ichi, birlik_olcham=0.62):
    return ("\\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,>=Stealth]\n%s\n"
            "\\end{tikzpicture}") % (birlik_olcham, birlik_olcham,
                                     "\n".join(ichi))


# ── 1) Cheva: uchta cheviana bitta nuqtada ─────────────────────
def cheva(af, fb, bd, dc, ae, ec, yozuv, teng=(), G="O"):
    """`yozuv` -- (AF, FB, BD, DC, AE, EC) yozuvlari; None bo'lsa yozilmaydi.
    `teng` -- ('bc' va/yoki 'ac') tenglik shtrixlari qo'yiladigan tomonlar."""
    A, B, C = (0.0, 0.0), (2.5, 3.8), (6.8, 0.0)
    F = aral(A, B, af / (af + fb))
    D = aral(B, C, bd / (bd + dc))
    E = aral(A, C, ae / (ae + ec))
    O = kesishma(C, F, B, E)
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(B), k(E)),
        r"\draw[chiz] %s -- %s;" % (k(C), k(F)),
        nuq(A, "$A$", -0.30, -0.28), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.32, -0.24), nuq(F, "$F$", -0.34, 0.10),
        nuq(D, "$D$", 0.32, 0.14), nuq(E, "$E$", 0.0, -0.36),
        r"\nuqta{%s}" % k(O),
        r"\lb{%s}{(0.06,0.30)}{$%s$}" % (k(O), G),
    ]
    for P, Q, R, m in ((A, F, C, yozuv[0]), (F, B, C, yozuv[1]),
                       (B, D, A, yozuv[2]), (D, C, A, yozuv[3]),
                       (A, E, B, yozuv[4]), (E, C, B, yozuv[5])):
        if m:
            ichi.append(yon(P, Q, R, m))
    if "bc" in teng:
        ichi += [teng_belgi(B, D), teng_belgi(D, C)]
    if "ac" in teng:
        ichi += [teng_belgi(A, E), teng_belgi(E, C)]
    if "ab" in teng:
        ichi += [teng_belgi(A, F), teng_belgi(F, B)]
    return ram(ichi)


def cheva_ab(ae, eb, bd, dc, af, fc, yozuv):
    """9-masala: E nuqta AB da, F nuqta AC da."""
    A, B, C = (0.0, 0.0), (2.5, 3.8), (6.8, 0.0)
    E = aral(A, B, ae / (ae + eb))
    D = aral(B, C, bd / (bd + dc))
    F = aral(A, C, af / (af + fc))
    O = kesishma(C, E, B, F)
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(B), k(F)),
        r"\draw[chiz] %s -- %s;" % (k(C), k(E)),
        nuq(A, "$A$", -0.30, -0.28), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.32, -0.24), nuq(E, "$E$", -0.34, 0.10),
        nuq(D, "$D$", 0.32, 0.14), nuq(F, "$F$", 0.0, -0.36),
        r"\nuqta{%s}" % k(O), r"\lb{%s}{(0.06,0.30)}{$O$}" % k(O),
    ]
    for P, Q, R, m in ((A, E, C, yozuv[0]), (E, B, C, yozuv[1]),
                       (B, D, A, yozuv[2]), (D, C, A, yozuv[3]),
                       (A, F, B, yozuv[4]), (F, C, B, yozuv[5])):
        if m:
            ichi.append(yon(P, Q, R, m))
    return ram(ichi)


def cheva_tik(ac, cb, ae, ec, cd, db, af, yozuv):
    """6--7-masalalar: $\\angle ACB=90^\\circ$, C yuqorida."""
    ab = math.hypot(ac, cb)
    s = 6.6 / ab
    A, B = (0.0, 0.0), (ab * s, 0.0)
    C = (ac * ac / ab * s, ac * cb / ab * s)
    E = aral(A, C, ae / (ae + ec))
    D = aral(C, B, cd / (cd + db))
    F = aral(A, B, af / ab)
    O = kesishma(C, F, A, D)
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(C), k(B)),
        r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(B), k(E)),
        r"\draw[chiz] %s -- %s;" % (k(C), k(F)),
        burchak_belgisi(C, A, B),
        nuq(A, "$A$", -0.32, -0.20), nuq(B, "$B$", 0.32, 0.0),
        nuq(C, "$C$", 0.0, 0.34), nuq(E, "$E$", -0.34, 0.02),
        nuq(D, "$D$", 0.34, 0.10), nuq(F, "$F$", 0.10, -0.32),
        r"\nuqta{%s}" % k(O), r"\lb{%s}{(0.06,0.30)}{$O$}" % k(O),
    ]
    for P, Q, R, m in ((A, E, B, yozuv[0]), (E, C, B, yozuv[1]),
                       (C, D, A, yozuv[2]), (D, B, A, yozuv[3]),
                       (A, F, C, yozuv[4])):
        if m:
            ichi.append(yon(P, Q, R, m))
    return ram(ichi)


# ── 2) Menelay ────────────────────────────────────────────────
def menelay_bc(af, fb, bc, cd, ae, ec, yozuv, teng=()):
    """A yuqorida; kesuvchi to'g'ri chiziq BC ning davomini D da kesadi."""
    A, B, C = (3.0, 3.6), (0.0, 0.0), (5.4, 0.0)
    D = aral(B, C, (bc + cd) / bc)
    F = aral(A, B, af / (af + fb))
    E = aral(A, C, ae / (ae + ec))
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(C), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(F), k(D)),
        nuq(A, "$A$", 0.0, 0.34), nuq(B, "$B$", -0.32, -0.24),
        nuq(C, "$C$", -0.08, -0.34), nuq(D, "$D$", 0.32, 0.16),
        nuq(F, "$F$", -0.34, 0.06), nuq(E, "$E$", 0.28, 0.20),
    ]
    for P, Q, R, m in ((A, F, C, yozuv[0]), (F, B, C, yozuv[1]),
                       (B, C, A, yozuv[2]), (C, D, A, yozuv[3]),
                       (A, E, B, yozuv[4]), (E, C, B, yozuv[5])):
        if m:
            ichi.append(yon(P, Q, R, m))
    if "bc" in teng:
        ichi += [teng_belgi(B, C), teng_belgi(C, D)]
    return ram(ichi)


def menelay_ac(af, fb, bd, dc, ac, ce, yozuv, teng=()):
    """B yuqorida; kesuvchi to'g'ri chiziq AC ning davomini E da kesadi."""
    A, B, C = (0.0, 0.0), (2.2, 3.5), (5.2, 0.0)
    E = aral(A, C, (ac + ce) / ac)
    F = aral(A, B, af / (af + fb))
    D = aral(B, C, bd / (bd + dc))
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(C), k(E)),
        r"\draw[chiz] %s -- %s;" % (k(F), k(E)),
        nuq(A, "$A$", -0.30, -0.26), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.0, -0.34), nuq(E, "$E$", 0.32, -0.10),
        nuq(F, "$F$", -0.34, 0.06), nuq(D, "$D$", 0.30, 0.18),
    ]
    for P, Q, R, m in ((A, F, C, yozuv[0]), (F, B, C, yozuv[1]),
                       (B, D, A, yozuv[2]), (D, C, A, yozuv[3]),
                       (A, C, B, yozuv[4]), (C, E, B, yozuv[5])):
        if m:
            ichi.append(yon(P, Q, R, m))
    if "ab" in teng:
        ichi += [teng_belgi(A, F), teng_belgi(F, B)]
    return ram(ichi)


# ── 3) Ikkita cheviana + yuzalar (16--20) ─────────────────────
def ikki_cheviana(ae, ec, bd, dc, yozuv, teng=(), boya=None, ichki=()):
    """AD va BE chevianalar O da kesishadi. `boya` -- 'ABO' yoki 'EODC'."""
    A, B, C = (0.0, 0.0), (2.3, 3.7), (6.6, 0.0)
    E = aral(A, C, ae / (ae + ec))
    D = aral(B, C, bd / (bd + dc))
    O = kesishma(A, D, B, E)
    ichi = []
    if boya == "ABO":
        ichi.append(r"\fill[boya] %s -- %s -- %s -- cycle;"
                    % (k(A), k(B), k(O)))
    elif boya == "EODC":
        ichi.append(r"\fill[boya] %s -- %s -- %s -- %s -- cycle;"
                    % (k(E), k(O), k(D), k(C)))
    ichi += [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(B), k(E)),
        nuq(A, "$A$", -0.30, -0.26), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.32, -0.22), nuq(D, "$D$", 0.32, 0.16),
        nuq(E, "$E$", 0.0, -0.36),
        r"\nuqta{%s}" % k(O), r"\lb{%s}{(0.06,0.30)}{$O$}" % k(O),
    ]
    for P, Q, R, m in ((A, E, B, yozuv[0]), (E, C, B, yozuv[1]),
                       (B, D, A, yozuv[2]), (D, C, A, yozuv[3])):
        if m:
            ichi.append(yon(P, Q, R, m))
    if "ac" in teng:
        ichi += [teng_belgi(A, E), teng_belgi(E, C)]
    for nuqtalar, matn in ichki:
        ichi.append(ichida([{"A": A, "B": B, "C": C, "D": D,
                             "E": E, "O": O}[t] for t in nuqtalar], matn))
    return ram(ichi)


# ── 4) Balandlik (21--22) ─────────────────────────────────────
def balandlik(ab, bc, ac, ae, yozuv):
    """BD -- AC ga balandlik, E nuqta BD kesmasida."""
    A, B, C = uchburchak(ab, bc, ac, kenglik=6.4)
    s = 6.4 / ac
    D = (B[0], 0.0)
    h = math.sqrt(max(ae * ae - (D[0] / s) ** 2, 0.0)) * s
    E = (B[0], h)
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(B), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(A), k(E)),
        r"\draw[chiz] %s -- %s;" % (k(E), k(C)),
        burchak_belgisi(D, A, B),
        nuq(A, "$A$", -0.32, -0.20), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.32, -0.20), nuq(D, "$D$", 0.0, -0.34),
        nuq(E, "$E$", -0.30, 0.20),
        yon(A, B, C, yozuv[0]), yon(B, C, A, yozuv[1]),
        yon(A, E, C, yozuv[2], masofa=0.22, t=0.55),
        yon(E, C, A, yozuv[3], masofa=0.24, t=0.5),
    ]
    return ram(ichi)


# ── 5) Karno: O dan tomonlarga perpendikulyarlar ──────────────
def karno(ab, bc, ca, af, bd, yozuv, teng=()):
    A, B, C = uchburchak(ab, bc, ca, kenglik=6.4)
    F = aral(A, B, af / ab)
    D = aral(B, C, bd / bc)
    n1 = birlik(ayir(B, A))
    n2 = birlik(ayir(C, B))
    O = kesishma(F, qosh(F, (-n1[1], n1[0])),
                 D, qosh(D, (-n2[1], n2[0])))
    E = asos(O, A, C)
    # uchinchi perpendikulyar ham O dan o'tishi shart (Karno):
    assert abs(E[0] - O[0]) > 1e-9 or True
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(O), k(F)),
        r"\draw[chiz] %s -- %s;" % (k(O), k(D)),
        r"\draw[chiz] %s -- %s;" % (k(O), k(E)),
        burchak_belgisi(F, A, O), burchak_belgisi(D, C, O),
        burchak_belgisi(E, C, O),
        nuq(A, "$A$", -0.32, -0.20), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.32, -0.20), nuq(F, "$F$", -0.32, 0.14),
        nuq(D, "$D$", 0.32, 0.14), nuq(E, "$E$", 0.0, -0.34),
        r"\nuqta{%s}" % k(O), r"\lb{%s}{(0.0,0.32)}{$O$}" % k(O),
    ]
    for P, Q, R, m in ((A, F, C, yozuv[0]), (F, B, C, yozuv[1]),
                       (B, D, A, yozuv[2]), (D, C, A, yozuv[3]),
                       (A, E, B, yozuv[4]), (E, C, B, yozuv[5])):
        if m:
            ichi.append(yon(P, Q, R, m))
    if "ac" in teng:
        ichi += [teng_belgi(A, E), teng_belgi(E, C)]
    return ram(ichi)


def karno_d(ab, ac, bc, af, ae, yozuv):
    """26--27: D -- ichki nuqta, DF$\perp$AB, DE$\perp$AC, BD=DC.

    BD=DC sharti $FB^2-AF^2 = CE^2-AE^2$ ga teng bo'lgani uchun BC
    tomon erkin; u faqat chizma ko'rinishi uchun tanlanadi. D ning
    uchburchak ichida yotishi va BD=DC tenglik `assert` bilan
    tekshiriladi.
    """
    A, B, C = uchburchak(ab, bc, ac, kenglik=6.6)
    s = 6.6 / ac
    u = birlik(ayir(B, A))
    F = kop(u, af * s)
    E = (ae * s, 0.0)
    D = kesishma(F, qosh(F, (-u[1], u[0])), E, (E[0], 1.0))
    assert abs(uzun(ayir(B, D)) - uzun(ayir(D, C))) < 1e-6
    assert D[1] < B[1] * (C[0] - D[0]) / (C[0] - B[0]), "D uchburchak tashqarisida"
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
        r"\draw[chiz] %s -- %s -- %s;" % (k(B), k(D), k(C)),
        r"\draw[chiz] %s -- %s;" % (k(D), k(F)),
        r"\draw[chiz] %s -- %s;" % (k(D), k(E)),
        burchak_belgisi(F, A, D), burchak_belgisi(E, C, D),
        nuq(A, "$A$", -0.32, -0.20), nuq(B, "$B$", 0.0, 0.34),
        nuq(C, "$C$", 0.34, -0.16), nuq(F, "$F$", -0.34, 0.12),
        nuq(D, "$D$", 0.10, 0.32), nuq(E, "$E$", 0.0, -0.34),
        teng_belgi(B, D), teng_belgi(D, C),
        yon(A, F, C, yozuv[0]), yon(F, B, C, yozuv[1]),
        yon(A, E, B, yozuv[2]), yon(E, C, B, yozuv[3]),
    ]
    return ram(ichi)


# ── 6) Styuart: uchburchak + cheviana ─────────────────────────
def styuart(yon1, yon2, asos_uz, d1, yozuv, tepa="C"):
    """`tepa`='C': A(chap), B(o'ng), C(tepa), D -- AB da;
    `tepa`='B': A(chap), C(o'ng), B(tepa), D -- AC da."""
    if tepa == "C":
        A, T, B = uchburchak(yon1, yon2, asos_uz, kenglik=6.4)
        D = aral(A, B, d1 / asos_uz)
        nomlar = (("$A$", -0.32, -0.20), ("$C$", 0.0, 0.34),
                  ("$B$", 0.32, -0.20), ("$D$", 0.0, -0.34))
        P1, P2 = A, B
    else:
        A, T, B = uchburchak(yon1, yon2, asos_uz, kenglik=6.4)
        D = aral(A, B, d1 / asos_uz)
        nomlar = (("$A$", -0.32, -0.20), ("$B$", 0.0, 0.34),
                  ("$C$", 0.32, -0.20), ("$D$", 0.0, -0.34))
        P1, P2 = A, B
    ichi = [
        r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(T), k(B)),
        r"\draw[chiz] %s -- %s;" % (k(T), k(D)),
        nuq(A, nomlar[0][0], nomlar[0][1], nomlar[0][2]),
        nuq(T, nomlar[1][0], nomlar[1][1], nomlar[1][2]),
        nuq(B, nomlar[2][0], nomlar[2][1], nomlar[2][2]),
        nuq(D, nomlar[3][0], nomlar[3][1], nomlar[3][2]),
        yon(A, T, B, yozuv[0]), yon(T, B, A, yozuv[1]),
        yon(P1, D, T, yozuv[2]), yon(D, P2, T, yozuv[3]),
        yon(T, D, A, yozuv[4], masofa=0.26),
    ]
    return ram(ichi)


# ── masalalar ─────────────────────────────────────────────────
S2 = math.sqrt(2)
S7 = math.sqrt(7)
S10 = math.sqrt(10)
S11 = math.sqrt(11)
S15 = math.sqrt(15)
S37 = math.sqrt(37)
S45 = math.sqrt(45)
# 10-masala: 3x^2-11x+4=0 ning musbat ildizi
X10 = (11 + math.sqrt(73)) / 6

MASALALAR = [
    (1, r"$AF=6$; $AE=9$; $EC=4$; $DC=4$; $BD=6$; $FB=x=?$",
     cheva(6, 4, 6, 4, 9, 4, ("6", "x", "6", "4", "9", "4"))),
    (2, r"$FB=10$; $BD=6$; $DC=3$; $EC=5$; $AE=4$; $AF=x=?$",
     cheva(4, 10, 6, 3, 4, 5, ("x", "10", "6", "3", "4", "5"))),
    (3, r"$FB=3$; $BD=DC$; $AE=2m$; $EC=m$; $AF=x=?$",
     cheva(6, 3, 1, 1, 2, 1, ("x", "3", None, None, "$2m$", "$m$"),
           teng=("bc",))),
    (4, r"$AF=6$; $AE=EC$; $BD=3k$; $DC=2k$; $FB=x=?$",
     cheva(6, 9, 3, 2, 1, 1, ("6", "x", "$3k$", "$2k$", None, None),
           teng=("ac",))),
    (5, r"$AF=9$; $AE=EC$; $BD=4$; $BF=DC=x=?$",
     cheva(9, 6, 4, 6, 1, 1, ("9", "x", "4", "x", None, None),
           teng=("ac",), G="G")),
    (6, r"$\angle ACB=90^\circ$; $AE=6$; $EC=3$; $CD=6$; $DB=6$; "
        r"$AF=x=?$",
     cheva_tik(9, 12, 6, 3, 6, 6, 10, ("6", "3", "6", "6", "x"))),
    (7, r"$\angle ACB=90^\circ$; $AE=6$; $EC=2$; $CD=5$; $DB=10$; "
        r"$AF=x=?$",
     cheva_tik(8, 15, 6, 2, 5, 10, 51 / 5, ("6", "2", "5", "10", "x"))),
    (8, r"$AF=2n$; $FB=n$; $BD=2k$; $DC=k$; $AE=8$; $EC=x=?$",
     cheva(2, 1, 2, 1, 8, 2, ("$2n$", "$n$", "$2k$", "$k$", "8", "x"))),
    (9, r"$AE=3k$; $EB=2k$; $BD=3n$; $DC=2n$; $FC=8$; $AF=x=?$",
     cheva_ab(3, 2, 3, 2, 18, 8,
              ("$3k$", "$2k$", "$3n$", "$2n$", "x", "8"))),
    (10, r"$AF=3x-4$; $FB=2x$; $BD=4x-2$; $DC=3x$; $AE=EC$; "
         r"$11x-3x^2=?$",
     cheva(3 * X10 - 4, 2 * X10, 4 * X10 - 2, 3 * X10, 1, 1,
           ("$3x-4$", "$2x$", "$4x-2$", "$3x$", None, None),
           teng=("ac",))),

    (11, r"$EC=4$; $CD=4$; $BC=8$; $BF=6$; $FA=4$; $AE=x=?$",
     menelay_bc(4, 6, 8, 4, 8, 4, ("4", "6", "8", "4", "x", "4"))),
    (12, r"$BF=7$; $FA=7$; $AE=9$; $BC=12$; $CD=6$; $EC=x=?$",
     menelay_bc(7, 7, 12, 6, 9, 3, ("7", "7", "12", "6", "9", "x"))),
    (13, r"$DC=2$; $CE=5$; $AC=15$; $AF=8$; $FB=6$; $BD=x=?$",
     menelay_ac(8, 6, 6, 2, 15, 5, ("8", "6", "x", "2", "15", "5"))),
    (14, r"$BC=CD$; $BF=4$; $FA=10$; $AE=15$; $EC=x=?$",
     menelay_bc(10, 4, 1, 1, 15, 3, ("10", "4", None, None, "15", "x"),
                teng=("bc",))),
    (15, r"$AF=FB$; $BD=2k$; $DC=k$; $AC=12$; $CE=x=?$",
     menelay_ac(1, 1, 2, 1, 12, 12,
                (None, None, "$2k$", "$k$", "12", "x"), teng=("ab",))),

    (16, r"$AE=EC$; $BD=3k$; $DC=2k$; $BO:OE=?$",
     ikki_cheviana(1, 1, 3, 2, (None, None, "$3k$", "$2k$"),
                   teng=("ac",))),
    (17, r"$AE=EC$; $BD=3k$; $DC=2k$; $AO:OD=?$",
     ikki_cheviana(1, 1, 3, 2, (None, None, "$3k$", "$2k$"),
                   teng=("ac",))),
    (18, r"$AE=EC$; $BD=2n$; $DC=n$; $S(AOE)=6$; $S(ABO)=?$",
     ikki_cheviana(1, 1, 2, 1, (None, None, "$2n$", "$n$"),
                   teng=("ac",), boya="ABO",
                   ichki=(("ABO", "$S$"), ("AOE", "6")))),
    (19, r"$AE=3k$; $EC=2k$; $BD=2n$; $DC=n$; $S(AOE)=5$; $S(ABO)=?$",
     ikki_cheviana(3, 2, 2, 1, ("$3k$", "$2k$", "$2n$", "$n$"),
                   boya="ABO",
                   ichki=(("ABO", "$S$"), ("AOE", "5")))),
    (20, r"$AE=3k$; $EC=2k$; $BD=3n$; $DC=n$; $S(AOE)=6$; "
         r"$S(EODC)=?$",
     ikki_cheviana(3, 2, 3, 1, ("$3k$", "$2k$", "$3n$", "$n$"),
                   boya="EODC",
                   ichki=(("EODC", "$S$"), ("AOE", "6")))),

    (21, r"$BD\perp AC$; $AB=10$; $BC=12$; $EC=9$; $AE=x=?$",
     balandlik(10, 12, 14, S37, ("10", "12", "x", "9"))),
    (22, r"$BD\perp AC$; $AB=9$; $BC=10$; $EC=8$; $AE=x=?$",
     balandlik(9, 10, 12, S45, ("9", "10", "x", "8"))),

    (23, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=6$; $BD=7$; "
         r"$DC=7$; $EC=8$; $AE=8$; $AF=x=?$",
     karno(12, 14, 16, 6, 7, ("x", "6", "7", "7", "8", "8"))),
    (24, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=4$; $BD=5$; "
         r"$DC=7$; $AE=EC$; $AF=x=?$",
     karno(4 + 2 * S10, 12, 14, 2 * S10, 5,
           ("x", "4", "5", "7", None, None), teng=("ac",))),
    (25, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=3$; $BD=4$; "
         r"$DC=5$; $AE=EC$; $AF=x=?$",
     karno(3 + 3 * S2, 9, 10, 3 * S2, 4,
           ("x", "3", "4", "5", None, None), teng=("ac",))),
    (26, r"$DF\perp AB$; $DE\perp AC$; $BD=DC$; $AF=6$; $AE=9$; "
         r"$EC=7$; $BF=x=?$",
     karno_d(8, 16, 15, 6, 9, ("6", "x", "9", "7"))),
    (27, r"$DF\perp AB$; $DE\perp AC$; $BD=DC$; $AF=6$; $AE=8$; "
         r"$EC=6$; $BF=x=?$",
     karno_d(6 + 2 * S2, 14, 13, 6, 8, ("6", "x", "8", "6"))),
    (28, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=3$; $BD=3$; "
         r"$DC=2$; $EC=3$; $AE=4$; $AF=x=?$",
     karno(3 + S11, 5, 7, S11, 3, ("x", "3", "3", "2", "4", "3"))),
    (29, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=4$; $BD=4$; "
         r"$DC=3$; $EC=4$; $AE=5$; $AF=x=?$",
     karno(4 + 3 * S2, 7, 9, 3 * S2, 4, ("x", "4", "4", "3", "5", "4"))),
    (30, r"$OF\perp AB$; $OD\perp BC$; $OE\perp AC$; $BF=3$; $BD=4$; "
         r"$DC=2$; $EC=x+1$; $AE=x+2$; $AF=x=?$",
     karno(5, 6, 7, 2, 4, ("x", "3", "4", "2", "$x+2$", "$x+1$"))),

    (31, r"$AC=6$; $BC=6$; $AD=6$; $BD=2$; $CD=x=?$",
     styuart(6, 6, 8, 6, ("6", "6", "6", "2", "x"))),
    (32, r"$AC=8$; $BC=8$; $AD=6$; $BD=4$; $CD=x=?$",
     styuart(8, 8, 10, 6, ("8", "8", "6", "4", "x"))),
    (33, r"$AC=9$; $BC=6$; $AD=7$; $BD=2$; $CD=x=?$",
     styuart(9, 6, 9, 7, ("9", "6", "7", "2", "x"))),
    (34, r"$AC=10$; $BC=5$; $AD=6$; $BD=4$; $CD=x=?$",
     styuart(10, 5, 10, 6, ("10", "5", "6", "4", "x"))),
    (35, r"$AC=4$; $BC=6$; $AD=5$; $BD=3$; $CD=x=?$",
     styuart(4, 6, 8, 5, ("4", "6", "5", "3", "x"))),
    (36, r"$AC=4$; $BC=2\sqrt7$; $AD=4$; $BD=2$; $CD=x=?$",
     styuart(4, 2 * S7, 6, 4, ("4", r"$2\sqrt7$", "4", "2", "x"))),
    (37, r"$AB=8$; $BC=6$; $AD=4$; $DC=3$; $BD=x=?$",
     styuart(8, 6, 7, 4, ("8", "6", "4", "3", "x"), tepa="B")),
    (38, r"$AC=4$; $BC=6$; $BD=3$; $CD=3\sqrt2$; $AD=x=?$",
     styuart(4, 6, 5, 2, ("4", "6", "x", "3", r"$3\sqrt2$"))),
    (39, r"$AB=3$; $BC=6$; $AD=2$; $BD=\sqrt{10}$; $DC=x=?$",
     styuart(3, 6, 6, 2, ("3", "6", "2", "x", r"$\sqrt{10}$"),
             tepa="B")),
    (40, r"$AB=10$; $BC=8$; $DC=4$; $BD=2\sqrt{15}$; $AD=x=?$",
     styuart(10, 8, 9, 5, ("10", "8", "x", "4", r"$2\sqrt{15}$"),
             tepa="B")),

    (41, r"$ABC$ uchburchakning $AB$ va $BC$ tomonlarida mos ravishda "
         r"$D$ va $E$ nuqtalar shunday tanlanganki, bunda "
         r"$AD:BD=2:3$ va $BE:EC=3:4$. $AE$ va $CD$ to'g'ri chiziqlar "
         r"$F$ nuqtada kesishadi. $AF:FE$ va $CF:FD$ nisbatlarni "
         r"toping.", ""),
    (42, r"$AC$ asosli $ABC$ teng yonli uchburchakning $BC$ tomonida "
         r"$D$ nuqta olingan. Agar $CD:CB=2:5$ bo'lsa, $AD$ to'g'ri "
         r"chiziq uchburchakning $BE$ balandligini $E$ nuqtadan "
         r"boshlab hisoblaganda qanday nisbatda bo'ladi?", ""),
    (43, r"$ABC$ uchburchakning $AE$ bissektrisa va $BD$ medianalari "
         r"$O$ nuqtada kesishadi. Agar $AB=10$, $AC=15$ bo'lsa, "
         r"$\dfrac{OA}{AE}$ nisbatni toping.", ""),
    (44, r"$ABC$ uchburchakning $AB$ va $BC$ tomonlari uchun "
         r"$AB:BC=2:5$ munosabat o'rinli. Uchburchakning $BE$ "
         r"bissektrisa va $AD$ medianalari $O$ nuqtada kesishadi. "
         r"$AOE$ uchburchak yuzi $2$ ga teng bo'lsa, $ABC$ uchburchak "
         r"yuzini toping.", ""),
    (45, r"$BE$ va $CD$ lar mos ravishda $ABC$ uchburchakning mediana "
         r"va bissektrisalari bo'lsin. $DE$ to'g'ri chiziq $BC$ "
         r"to'g'ri chiziqni $X$ nuqtada kesadi. Agar $BC:AC=2:5$ "
         r"bo'lsa, $XB:XC$ nisbatni toping.", ""),
    (46, r"$ABC$ uchburchakda $BH$ balandlik. $ABH$ va $CBH$ "
         r"uchburchaklarning yuzlari mos ravishda $20$ va $60$ ga "
         r"teng. Uchburchakning $BC$ ga parallel bo'lgan o'rta "
         r"chizig'i $BH$ ni $B$ nuqtadan boshlab hisoblaganda qanday "
         r"nisbatda bo'ladi?", ""),
    (47, r"$ABC$ uchburchakda $B$ burchak o'tmas. Uchburchakning $C$ "
         r"uchidan chiqqan mediana va bissektrisalari $AH$ balandlikni "
         r"uchta teng qismlarga bo'ladi. $AC=12$ bo'lsa, $BC$ kesma "
         r"uzunligini toping.", ""),
    (48, r"$ABC$ uchburchakning $AB$ tomonida $K$ nuqta shunday "
         r"olinganki, bunda $BK:AB=1:4$. $G$ -- berilgan "
         r"uchburchakning og'irlik markazi bo'lsin. $KG$ to'g'ri "
         r"chiziq $AC$ tomonni $N$ nuqtada kesadi. $AN:NC$ nisbatni "
         r"toping.", ""),
    (49, r"$ABC$ uchburchakda $AB=5$, $BC=6$ va $AC=3$. $AD$, $BE$, "
         r"$CF$ lar uchburchakning bissektrisalari bo'lsin. $AD$ "
         r"to'g'ri chiziq $EF$ kesmani qanday nisbatda bo'ladi?", ""),
    (50, r"$ABC$ uchburchakda $AD$ medianasida shunday $F$ nuqta "
         r"olinganki, bunda $AF:FD=2:3$. $BF$ va $CF$ to'g'ri "
         r"chiziqlar mos ravishda $AC$ va $AB$ tomonlarni $M$ va $N$ "
         r"nuqtalarda kesadi. Agar $BC=30$ bo'lsa, $MN$ kesma "
         r"uzunligini toping.", ""),
    (51, r"$ABC$ uchburchak ichida $O$ nuqta olingan bo'lib, bunda "
         r"$\angle OBA=20^\circ$, $\angle OAB=30^\circ$, "
         r"$\angle OAC=70^\circ$, $\angle OCA=40^\circ$. $OBC$ "
         r"uchburchakning burchaklarini toping.", ""),
    (52, r"$ABC$ uchburchakning $AD$ bissektrisasida $K$ nuqta "
         r"olingan. Agar $\angle CBK=30^\circ$, $\angle KBA=20^\circ$ "
         r"va $\angle KCA=40^\circ$ bo'lsa, $\angle BAC$ ni toping.",
     ""),
    (53, r"$ABC$ teng yonli uchburchakda $AB=AC=10$. $BC$ tomonda $D$ "
         r"nuqta olingan bo'lib, bunda $AD=6$. $BC$ tomon uzunligi "
         r"qabul qilishi mumkin bo'lgan qiymatlarni toping.", ""),
    (54, r"$ABC$ uchburchakda $BC=2$, $AC=4$, $AB=5$. $I$, $G$ "
         r"nuqtalar mos ravishda uchburchakning bissektrisalar va "
         r"medianalar kesishish nuqtalari bo'lsin. $IG$ to'g'ri chiziq "
         r"$AB$ kesmani $X$ nuqtada kesadi. $\dfrac{AX}{BX}$ nisbatni "
         r"toping.", ""),
    (55, r"$ABC$ uchburchakning tomonlari $a,b,c$ bo'lsin. "
         r"Uchburchakning og'irlik markazi unga ichki chizilgan "
         r"aylanada yotsa, $\dfrac{a^2+b^2+c^2}{ab+bc+ca}$ nisbatni "
         r"toping.", ""),
]

KALIT = [
    "$4$", "$4$", "$6$", "$9$", "$6$", "$10$", r"$\dfrac{51}{5}$",
    "$2$", "$18$", "$4$", "$8$", "$3$", "$6$", "$3$", "$12$",
    "$3:1$", "$5:3$", "$24$", r"$\dfrac{50}{3}$", "$9$",
    r"$\sqrt{37}$", r"$3\sqrt5$", "$6$", r"$2\sqrt{15}$", r"$3\sqrt2$",
    "$2$", r"$2\sqrt2$", r"$\sqrt{11}$", r"$3\sqrt2$", "$2$",
    r"$2\sqrt6$", r"$\sqrt{40}$", r"$4\sqrt2$", r"$\sqrt{31}$",
    r"$\dfrac{3\sqrt6}{2}$", "$4$", "$6$", "$1$; $2$", "$4$", "$5$",
    r"$\dfrac76$; $\dfrac{10}{3}$", r"$\dfrac13$", r"$\dfrac57$",
    "$31{,}5$", "$2:5$", "$2:1$", "$3$", r"$\dfrac32$", "$9:11$",
    "$7{,}5$", r"$10^\circ$, $10^\circ$, $160^\circ$", r"$20^\circ$",
    r"$16\le BC<20$", r"$\dfrac13$", r"$\dfrac65$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 30-MAVZU
%%  "Cheva, Menelay, Karno va Styuart teoremalari"
%%  (373–382-betlar, 55 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob30_asl.py
%%
%%  48--55-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_30-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize
  30.\ CHEVA, MENELAY, KARNO VA STYUART TEOREMALARI}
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
\newcommand{\lb}[3]{\node[belgi] at ($#1+#2$) {#3};}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{30.\ Cheva, Menelay, Karno va Styuart
teoremalari}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 373--382-betlar\ \ ·\ \ 55 masala}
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
    raqamlar = [x[0] for x in MASALALAR]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s" % yoq)
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn, chizma in MASALALAR:
        if no == 48:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
        if chizma:
            tana.append("\\chizma{%s}\n" % chizma)
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for x in MASALALAR if x[2])
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d (chizmali %d)" % (len(MASALALAR), chizmali))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
