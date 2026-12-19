# -*- coding: utf-8 -*-
"""IDC «Geometriya» 24-bob — "Trapetsiya va aylana".

Kitobning 311--321-betlari (75 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar sonli hisoblanadi. Ichki aylanali trapetsiya asos
burchaklari va radiusdan quriladi: markaz $O=(r\\frac{1+\\cos\\alpha}
{\\sin\\alpha},\\,r)$ bo'lganda aylana AD, BC va AB tomonlarga bir vaqtda
urinadi; katta asos uzunligi CD ham urinishi shartidan kelib chiqadi.
Shu sababli urinish nuqtalari chindan ham aylanada yotadi.

Yasash:  python tools/materials/andoza/idc_geo_bob24_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_24-mavzu_asl.tex"
JAMI = 75


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def asos(P, A, B):
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = ((P[0] - A[0]) * dx + (P[1] - A[1]) * dy) / (dx * dx + dy * dy)
    return (A[0] + t * dx, A[1] + t * dy)


def yorliq(P, dx, dy, matn) -> str:
    return r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, matn)


def orta(P, Q, dx, dy, matn) -> str:
    return r"\lbm{%s}{%s}{(%s,%s)}{%s}" % (k(P), k(Q), dx, dy, matn)


def tashqariga(P, O, matn, masofa=0.28) -> str:
    d = birlik((P[0] - O[0], P[1] - O[1]))
    return yorliq(P, round(masofa * d[0], 3), round(masofa * d[1], 3), matn)


def tburchak(P, Q, S, o=0.13) -> str:
    return (r"\fill[usulbg,draw=kul,line width=0.25pt] ($%s!%scm!%s$) -- "
            r"($($%s!%scm!%s$)+($%s!%scm!%s$)-%s$) -- ($%s!%scm!%s$) -- cycle;"
            % (k(P), o, k(Q), k(P), o, k(Q), k(P), o, k(S), k(P),
               k(P), o, k(S)))


def burchak_belgisi(V, P, Q, matn, radius=0.4, lab_masofa=0.24):
    a1 = math.degrees(math.atan2(P[1] - V[1], P[0] - V[0]))
    a2 = math.degrees(math.atan2(Q[1] - V[1], Q[0] - V[0]))
    if (a2 - a1) % 360 > 180:
        a1, a2 = a2, a1
    yoy = (a2 - a1) % 360
    s = [r"\fill[boya] %s -- ++(%s:%s) arc[start angle=%s, end angle=%s,"
         r" radius=%s] -- cycle;"
         % (k(V), round(a1, 2), radius, round(a1, 2),
            round(a1 + yoy, 2), radius)]
    if matn:
        o = math.radians(a1 + yoy / 2.0)
        s.append(yorliq(V, round((radius + lab_masofa) * math.cos(o), 3),
                        round((radius + lab_masofa) * math.sin(o), 3),
                        matn))
    return s


def teng_belgi(P, Q, son=1, t=0.5, uzun=0.09):
    """Kesma o'rtasiga tenglik shtrixlari."""
    d = birlik((Q[0] - P[0], Q[1] - P[1]))
    n = (-d[1], d[0])
    s = []
    for i in range(son):
        c = t + (i - (son - 1) / 2.0) * 0.055
        M = (P[0] + c * (Q[0] - P[0]), P[1] + c * (Q[1] - P[1]))
        # shtrix kesmaga qiya tushadi -- kitobdagidek
        u = birlik((d[0] + n[0] * 1.6, d[1] + n[1] * 1.6))
        s.append(r"\draw[line width=0.7pt] %s -- %s;"
                 % (k((M[0] - uzun * u[0], M[1] - uzun * u[1])),
                    k((M[0] + uzun * u[0], M[1] + uzun * u[1]))))
    return s


# ── Ichki chizilgan aylanali trapetsiya (1--41) ────────────────
def trap_nuqtalari(alpha, delta, r):
    ta, td = math.radians(alpha), math.radians(delta)
    x0 = r * (1 + math.cos(ta)) / math.sin(ta)
    x1 = r * (1 + math.cos(td)) / math.sin(td)
    d = x0 + x1
    h = 2 * r
    A, D = (0.0, 0.0), (d, 0.0)
    B = (h * math.cos(ta) / math.sin(ta), h)
    C = (d - h * math.cos(td) / math.sin(td), h)
    O = (x0, r)
    return A, B, C, D, O


def trapetsiya(alpha=72.0, delta=52.0, r=1.15,
               lab_ab=None, lab_bc=None, lab_cd=None, lab_ad=None,
               r_chiziq=False, lab_r="$r$", oe_nomi="E",
               orta_chiziq=None, orta_shtrix=False,
               urin_ab=None, urin_cd=None, urin_ab_nomi="E",
               urin_cd_nomi="F", lab_af=None,
               teng_yon=False, tik=False,
               burchak_a=None, burchak_d=None, burchak_o=None,
               kesma=(), lab_ao=None, lab_bo=None,
               lab_co=None, lab_do=None, oc_chiziq=None):
    """AD -- katta asos (pastda), BC -- kichik asos (tepada).

    Aylana markazi O, urinish nuqtalari: E (AD), G (BC),
    H yoki E (AB), F (CD).
    """
    A, B, C, D, O = trap_nuqtalari(alpha, delta, r)
    E = (O[0], 0.0)                       # AD ga urinish
    H = asos(O, A, B)                     # AB ga urinish
    F = asos(O, C, D)                     # CD ga urinish
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s circle (%s);" % (k(O), round(r, 3))]
    if tik:
        t += [tburchak(A, B, D), tburchak(B, A, C)]
    if r_chiziq:
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(E)),
              tburchak(E, O, D), r"\nuqta{%s}" % k(O),
              orta(O, E, 0.16, 0.0, lab_r),
              yorliq(O, 0.16, 0.1, "$O$"),
              yorliq(E, 0.0, -0.24, "$%s$" % oe_nomi)]
    for p1, p2 in kesma:
        nuq = {"A": A, "B": B, "C": C, "D": D, "O": O, "E": E,
               "H": H, "F": F}
        t.append(r"\draw[chiz] %s -- %s;" % (k(nuq[p1]), k(nuq[p2])))
    if kesma and not r_chiziq:
        t += [r"\nuqta{%s}" % k(O), yorliq(O, 0.16, -0.12, "$O$")]
    if oc_chiziq:
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(F)),
              r"\nuqta{%s}" % k(O), yorliq(O, -0.02, -0.22, "$O$"),
              yorliq(F, 0.2, 0.1, "$E$"), orta(O, F, 0.06, 0.16, oc_chiziq)]
    if orta_chiziq:
        M1 = ((A[0] + B[0]) / 2.0, (A[1] + B[1]) / 2.0)
        M2 = ((C[0] + D[0]) / 2.0, (C[1] + D[1]) / 2.0)
        t += [r"\draw[chiz] %s -- %s;" % (k(M1), k(M2)),
              orta(M1, M2, 0.0, -0.24, orta_chiziq),
              yorliq(M1, -0.2, 0.06, "$E$"), yorliq(M2, 0.2, 0.06, "$F$")]
        if orta_shtrix:
            t += teng_belgi(A, M1, 2) + teng_belgi(M1, B, 2)
            t += teng_belgi(C, M2, 1) + teng_belgi(M2, D, 1)
    if urin_ab:
        yuq, past = urin_ab
        t += [r"\nuqta{%s}" % k(H),
              yorliq(H, -0.22, 0.0, "$%s$" % urin_ab_nomi)]
        if yuq:
            t.append(orta(H, B, -0.24, 0.0, yuq))
        if past:
            t.append(orta(A, H, -0.24, 0.0, past))
    if urin_cd:
        yuq, past = urin_cd
        t += [r"\nuqta{%s}" % k(F), yorliq(F, 0.22, 0.0,
                                           "$%s$" % urin_cd_nomi)]
        if yuq:
            t.append(orta(C, F, 0.22, 0.06, yuq))
        if past:
            t.append(orta(F, D, 0.26, 0.0, past))
    if lab_af:
        t += [r"\nuqta{%s}" % k(H), yorliq(H, -0.22, 0.0, "$F$"),
              orta(A, H, -0.26, 0.0, lab_af)]
    if teng_yon:
        t += teng_belgi(A, B, 1) + teng_belgi(C, D, 1)
    if lab_ad and r_chiziq:
        # AD yorlig'i OE ning E uchiga tushmasin -- chapga suriladi.
        P4 = (A[0] + 0.28 * (D[0] - A[0]), A[1])
        t.append(yorliq(P4, 0.0, -0.24, lab_ad))
        lab_ad = None
    juft = ((A, B, lab_ab, (-0.26, 0.0)), (B, C, lab_bc, (0.0, 0.24)),
            (C, D, lab_cd, (0.26, 0.02)), (A, D, lab_ad, (0.0, -0.24)),
            (A, O, lab_ao, (-0.14, -0.14)), (B, O, lab_bo, (0.16, 0.1)),
            (C, O, lab_co, (-0.16, 0.12)), (D, O, lab_do, (0.1, -0.18)))
    for X1, X2, lab, sil in juft:
        if lab:
            t.append(orta(X1, X2, sil[0], sil[1], lab))
    if burchak_a:
        t += burchak_belgisi(A, D, B, burchak_a, 0.42)
    if burchak_d:
        t += burchak_belgisi(D, C, A, burchak_d, 0.42)
    if burchak_o:
        p1, p2, matn = burchak_o
        nuq = {"A": A, "B": B, "C": C, "D": D}
        t += burchak_belgisi(O, nuq[p1], nuq[p2], matn, 0.3)
    t += [yorliq(A, -0.2, -0.2, "$A$"), yorliq(B, -0.16, 0.22, "$B$"),
          yorliq(C, 0.16, 0.22, "$C$"), yorliq(D, 0.2, -0.2, "$D$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── Tashqi chizilgan aylanali (ichki chizilgan) trapetsiya ─────
def ichki_trap(yuqori=1.0, past=1.62, R=1.9,
               lab_ab=None, lab_bc=None, lab_cd=None, lab_ad=None,
               diagonal=(), lab_diag=None, burchak=(), markaz=False,
               lab_R=None, lab_ao=None, kesish_nomi="E"):
    """Teng yonli trapetsiya aylanaga ichki chizilgan.

    `yuqori`/`past` -- BC va AD ning markazdan balandligi (ishorali).
    """
    hb, ha = yuqori, -past
    xb = math.sqrt(max(R * R - hb * hb, 0.01))
    xa = math.sqrt(max(R * R - ha * ha, 0.01))
    A, D = (-xa, ha), (xa, ha)
    B, C = (-xb, hb), (xb, hb)
    O = (0.0, 0.0)
    P = {"A": A, "B": B, "C": C, "D": D, "O": O}
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D))]
    E = None
    for p1, p2 in diagonal:
        t.append(r"\draw[chiz] %s -- %s;" % (k(P[p1]), k(P[p2])))
    if lab_diag and diagonal:
        p1, p2 = diagonal[0]
        t.append(orta(P[p1], P[p2], 0.0, 0.2, lab_diag))
    if len(diagonal) == 2:
        # AC va BD kesishmasi
        E = ((A[0] * 0 + 0.0), (hb * xa + ha * xb) / (xa + xb))
        E = (0.0, (hb * xa + ha * xb) / (xa + xb))
        t += [r"\nuqta{%s}" % k(E), yorliq(E, 0.16, -0.14,
                                           "$%s$" % kesish_nomi)]
        P["E"] = E
    if markaz:
        t += [r"\nuqta{%s}" % k(O), yorliq(O, 0.02, -0.22, "$O$")]
    if lab_R:
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(C)),
              orta(O, C, 0.1, 0.14, lab_R)]
    if lab_ao:
        t += [r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
              orta(A, O, 0.0, -0.24, lab_ao)]
    for uch, p1, p2, lab, rad in burchak:
        t += burchak_belgisi(P[uch], P[p1], P[p2], lab, rad)
    juft = ((A, B, lab_ab, (-0.24, 0.0)), (B, C, lab_bc, (0.0, -0.24)),
            (C, D, lab_cd, (0.24, 0.0)), (A, D, lab_ad, (0.0, -0.24)))
    for X1, X2, lab, sil in juft:
        if lab:
            t.append(orta(X1, X2, sil[0], sil[1], lab))
    for nom in "ABCD":
        t.append(tashqariga(P[nom], O, "$%s$" % nom, 0.26))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
UM = dict(alpha=72.0, delta=52.0)          # ixtiyoriy trapetsiya
TENG = dict(alpha=66.0, delta=66.0)        # teng yonli
TIK = dict(alpha=90.0, delta=52.0)         # to'g'ri burchakli
TRAP = r"$ABCD$ - trapetsiya; "


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--3: urinma kesmalar xossasi
    q(1, r"$AB=5$; $BC=4$; $CD=8$; $AD=x=?$",
      trapetsiya(lab_ab="$5$", lab_bc="$4$", lab_cd="$8$", lab_ad="$x$",
                 **UM))
    q(2, r"$AB=8$; $BC=6$; $AD=12$; $CD=x=?$",
      trapetsiya(lab_ab="$8$", lab_bc="$6$", lab_ad="$12$", lab_cd="$x$",
                 **UM))
    q(3, r"$AB=8$; $BC=6$; $CD=12$; $AD=x=?$",
      trapetsiya(lab_ab="$8$", lab_bc="$6$", lab_cd="$12$", lab_ad="$x$",
                 **UM))

    # 4--6: perimetr
    for no, ab, cd in ((4, 12, 15), (5, 12, 16), (6, 15, 16)):
        q(no, r"$AB=%d$; $CD=%d$; $P(ABCD)=?$" % (ab, cd),
          trapetsiya(lab_ab="$%d$" % ab, lab_cd="$%d$" % cd, **UM))

    # 7--9: o'rta chiziq orqali perimetr
    for no, ef in ((7, 16), (8, 15), (9, 12)):
        q(no, r"$AE=EB$; $CF=FD$; $EF=%d$; $P(ABCD)=?$" % ef,
          trapetsiya(orta_chiziq="$%d$" % ef, orta_shtrix=True, **UM))

    # 10: urinish nuqtalari kesmalari
    q(10, r"$AE=8$; $EB=3$; $CF=2$; $FD=12$; $x-y=?$",
      trapetsiya(urin_ab=("$3$", "$8$"), urin_cd=("$2$", "$12$"),
                 lab_bc="$y$", lab_ad="$x$", **UM))

    # 11--12
    q(11, r"$BC=4$; $AD=12$; $AB=CD=x=?$",
      trapetsiya(lab_bc="$4$", lab_ad="$12$", lab_ab="$x$", lab_cd="$x$",
                 **TENG))
    q(12, r"$EF$ - o'rta chiziq; $EF=12$; $AB=CD=?$",
      trapetsiya(orta_chiziq="$12$", **UM))

    # 13--18: to'g'ri burchakli trapetsiya
    for no, bc, ad in ((13, 4, 9), (14, 6, 12), (15, 6, 18)):
        q(no, r"$BC=%d$; $AD=%d$; $AB=x=?$" % (bc, ad),
          trapetsiya(lab_bc="$%d$" % bc, lab_ad="$%d$" % ad,
                     lab_ab="$x$", tik=True, **TIK))
    for no, bc, ad in ((16, 4, 12), (17, 9, 18), (18, 8, 24)):
        q(no, r"$BC=%d$; $AD=%d$; $CD=x=?$" % (bc, ad),
          trapetsiya(lab_bc="$%d$" % bc, lab_ad="$%d$" % ad,
                     lab_cd="$x$", tik=True, **TIK))

    # 19--21: markazdan chiqqan kesmalar orasidagi burchak
    q(19, TRAP + r"$\angle AOB=?$",
      trapetsiya(kesma=(("O", "A"), ("O", "B")), **UM))
    for no, ba, ad in ((20, 60, 80), (21, 70, 80)):
        q(no, TRAP + r"$\angle BAD=%d^{\circ}$; "
          r"$\angle ADC=%d^{\circ}$; $\angle BOC=x=?$" % (ba, ad),
          trapetsiya(alpha=float(ba), delta=float(ad),
                     kesma=(("O", "B"), ("O", "C")),
                     burchak_o=("B", "C", "$x$"),
                     burchak_a=r"$%d^{\circ}$" % ba,
                     burchak_d=r"$%d^{\circ}$" % ad))

    # 22--23
    q(22, TRAP + r"$\angle BAD=60^{\circ}$; $AF=18$; $OE=r=?$",
      trapetsiya(alpha=60.0, delta=76.0, lab_af="$18$",
                 burchak_a=r"$60^{\circ}$", r_chiziq=True))
    q(23, r"$AB=CD$; $\angle BAD=45^{\circ}$; $P(ABCD)=48$; $OE=r=?$",
      trapetsiya(alpha=45.0, delta=45.0, teng_yon=True,
                 burchak_a=r"$45^{\circ}$", r_chiziq=True))

    # 24--26: teng yonli trapetsiyada r
    for no, bc, ad in ((24, 4, 9), (25, 6, 18), (26, 9, 16)):
        q(no, r"$AB=CD$; $BC=%d$; $AD=%d$; $OE=r=?$" % (bc, ad),
          trapetsiya(lab_bc="$%d$" % bc, lab_ad="$%d$" % ad,
                     teng_yon=True, r_chiziq=True, **TENG))

    # 27--29: to'g'ri burchakli trapetsiyada r
    for no, bc, ad in ((27, 3, 7), (28, 6, 12), (29, 4, 8)):
        q(no, r"$BC=%d$; $AD=%d$; $OE=r=?$" % (bc, ad),
          trapetsiya(lab_bc="$%d$" % bc, lab_ad="$%d$" % ad,
                     tik=True, r_chiziq=True, **TIK))

    # 30--32: urinish nuqtasi kesmalari orqali r
    for no, cf, fd in ((30, 3, 12), (31, 2, 8), (32, 4, 16)):
        q(no, r"$CF=%d$; $FD=%d$; $OE=r=?$" % (cf, fd),
          trapetsiya(urin_cd=("$%d$" % cf, "$%d$" % fd), tik=True,
                     r_chiziq=True, **TIK))

    # 33--35: OA va OB orqali yon tomon
    for no, bo, ao in ((33, 12, 16), (34, 8, 15), (35, 10, 24)):
        q(no, TRAP + r"$BO=%d$; $AO=%d$; $AB=x=?$" % (bo, ao),
          trapetsiya(kesma=(("O", "A"), ("O", "B")), lab_bo="$%d$" % bo,
                     lab_ao="$%d$" % ao, lab_ab="$x$", **UM))

    # 36--38: OC va OD orqali r
    for no, co, do in ((36, 7, 24), (37, 15, 20), (38, 10, 24)):
        q(no, TRAP + r"$CO=%d$; $DO=%d$; $r=?$" % (co, do),
          trapetsiya(kesma=(("O", "C"), ("O", "D")), lab_co="$%d$" % co,
                     lab_do="$%d$" % do, oc_chiziq="$r$", **UM))

    # 39--41
    q(39, r"$AB=CD$; $BC=12$; $\angle BAD=60^{\circ}$; $OC=x=?$",
      trapetsiya(alpha=60.0, delta=60.0, teng_yon=True, lab_bc="$12$",
                 burchak_a=r"$60^{\circ}$", kesma=(("O", "C"),),
                 lab_co="$x$"))
    for no, oe in ((40, 6), (41, 8)):
        q(no, r"$AB=CD$; $OE=%d$; $\angle BAD=45^{\circ}$; $S(ABCD)=?$"
          % oe,
          trapetsiya(alpha=45.0, delta=45.0, teng_yon=True,
                     r_chiziq=True, lab_r="$%d$" % oe,
                     burchak_a=r"$45^{\circ}$"))

    # 42--44: ichki chizilgan trapetsiya burchaklari
    q(42, TRAP + r"$\angle BAD=60^{\circ}$; $\angle ADC=x=?$",
      ichki_trap(burchak=(("A", "D", "B", r"$60^{\circ}$", 0.42),
                          ("D", "A", "C", "$x$", 0.42))))
    q(43, TRAP + r"$\angle BAD=72^{\circ}$; $\angle ADC=x=?$",
      ichki_trap(burchak=(("A", "D", "B", r"$72^{\circ}$", 0.42),
                          ("D", "A", "C", "$x$", 0.42))))
    q(44, TRAP + r"$\angle ADC=45^{\circ}$; $\angle BAD=x=?$",
      ichki_trap(burchak=(("D", "A", "C", r"$45^{\circ}$", 0.42),
                          ("A", "D", "B", "$x$", 0.42))))

    # 45--47: diagonallar kesishmasidagi burchak
    q(45, TRAP + r"$\angle BEA=72^{\circ}$; $\angle CAD=x=?$",
      ichki_trap(diagonal=(("A", "C"), ("B", "D")),
                 burchak=(("E", "B", "A", r"$72^{\circ}$", 0.34),
                          ("A", "C", "D", "$x$", 0.4))))
    q(46, TRAP + r"$\angle BEA=64^{\circ}$; $\angle ADB=x=?$",
      ichki_trap(diagonal=(("A", "C"), ("B", "D")),
                 burchak=(("E", "B", "A", r"$64^{\circ}$", 0.34),
                          ("D", "A", "B", "$x$", 0.4))))
    q(47, TRAP + r"$\angle BEA=72^{\circ}$; $\angle ADB=x=?$",
      ichki_trap(diagonal=(("A", "C"), ("B", "D")),
                 burchak=(("E", "B", "A", r"$72^{\circ}$", 0.34),
                          ("D", "A", "B", "$x$", 0.4))))

    # 48--49: kosinuslar teoremasi
    q(48, TRAP + r"$\angle BCD=120^{\circ}$; $AB=4$; $AD=8$; $BD=x=?$",
      ichki_trap(diagonal=(("B", "D"),), lab_diag="$x$",
                 lab_ab="$4$", lab_ad="$8$",
                 burchak=(("C", "B", "D", r"$120^{\circ}$", 0.4),)))
    q(49, TRAP + r"$\angle BCD=135^{\circ}$; $AB=5$; $AD=5\sqrt2$; "
      r"$BD=x=?$",
      ichki_trap(diagonal=(("B", "D"),), lab_diag="$x$",
                 lab_ab="$5$", lab_ad=r"$5\sqrt2$",
                 burchak=(("C", "B", "D", r"$135^{\circ}$", 0.4),)))

    # 50--53: tashqi chizilgan aylana radiusi
    q(50, r"$BC=9$; $AB=CD=10$; $AD=21$; $OC=R=?$",
      ichki_trap(lab_bc="$9$", lab_ab="$10$", lab_cd="$10$",
                 lab_ad="$21$", markaz=True, lab_R="$R$"))
    q(51, r"$BC=7$; $AB=13$; $CD=13$; $AD=17$; $OC=R=?$",
      ichki_trap(lab_bc="$7$", lab_ab="$13$", lab_cd="$13$",
                 lab_ad="$17$", markaz=True, lab_R="$R$"))
    q(52, r"$AB=BC=CD=12$; $AD=24$; $R=?$",
      ichki_trap(past=1.3, lab_bc="$12$", lab_ab="$12$", lab_cd="$12$",
                 lab_ad="$24$", diagonal=(("A", "C"),)))
    q(53, r"$AB=BC=CD=18$; $AD=36$; $R=?$",
      ichki_trap(past=1.3, lab_bc="$18$", lab_ab="$18$", lab_cd="$18$",
                 lab_ad="$36$"))

    # 54
    q(54, r"$\angle CAD=30^{\circ}$; $AO=20$; $P(ABCD)=?$",
      ichki_trap(past=0.0, diagonal=(("A", "C"),), markaz=True,
                 lab_ao="$20$",
                 burchak=(("A", "C", "D", r"$30^{\circ}$", 0.42),)))

    # 55--75: chizmasiz
    q(55, r"Aylanaga tashqi chizilgan trapetsiyaning perimetri 100 ga "
      r"teng. Trapetsiya o'rta chizig'i uzunligini toping.")
    q(56, r"Asoslarining uzunligi 4 va 9 ga teng bo'lgan teng yonli "
      r"trapetsiyaga ichki aylana chizish mumkin bo'lsa, "
      r"trapetsiyaning balandligi uzunligini toping.")
    q(57, r"Asoslarining uzunligi 25 va 16 ga teng bo'lgan teng yonli "
      r"trapetsiyaga ichki chizilgan aylana radiusini toping.")
    q(58, r"Teng yonli trapetsiyaga ichki chizilgan aylana markazidan "
      r"asoslari uchlarigacha bo'lgan masofalar 5 va 12 ga teng "
      r"bo'lsa, aylana radiusini toping.")
    q(59, r"Teng yonli trapetsiyaning asosidagi burchagi $60^{\circ}$ "
      r"ga teng. Trapetsiyaga ichki chizilgan aylana markazidan katta "
      r"asos uchigacha masofa 18 ga teng bo'lsa, aylana radiusini "
      r"toping.")
    q(60, r"Teng yonli trapetsiyaga ichki chizilgan aylana markazidan "
      r"asoslari uchlarigacha bo'lgan masofalar 12 va 16 ga teng "
      r"bo'lsa, trapetsiyaning yuzini toping.")
    q(61, r"Asoslari $AD>BC$ bo'lgan $ABCD$ trapetsiyaga ichki aylana "
      r"ham, tashqi aylana ham chizish mumkin. $BH$ trapetsiya "
      r"balandligi bo'lsin. Agar $\angle BAH=50^{\circ}$ bo'lsa, "
      r"$\angle CHD$ ni toping.")
    q(62, r"$ABCD$ trapetsiyaga ichki chizilgan aylana $AB$ yon "
      r"tomonini urinish nuqtasida 16 va 4 ga teng kesmalarga "
      r"ajratadi. Aylana radiusini toping.")
    q(63, r"Teng yonli trapetsiyaga ichki chizilgan aylana uning yon "
      r"tomonini urinish nuqtasida 4 va 9 ga teng kesmalarga ajratsa, "
      r"trapetsiya yuzini toping.")
    q(64, r"Trapetsiyaga ichki chizilgan aylana uning yon tomonini "
      r"urinish nuqtasida uzunligi 3 va 12 bo'lgan kesmalarga "
      r"ajratadi. Agar trapetsiyaning ikkinchi yon tomoni 17 ga teng "
      r"bo'lsa, trapetsiya yuzini toping.")
    q(65, r"O'tmas burchagi $150^{\circ}$ bo'lgan to'g'ri burchakli "
      r"trapetsiyaga doira ichki chizilgan. Trapetsiya katta yon "
      r"tomoni 24 ga teng bo'lsa, doira yuzini toping.")
    q(66, r"Asoslarining uzunliklari 4 va 7 ga teng bo'lgan to'g'ri "
      r"burchakli trapetsiyaga ichki chizilgan aylana radiusini "
      r"toping.")
    q(67, r"Asoslari 5 va 15 ga, yon tomoni $5\sqrt2$ ga teng bo'lgan "
      r"teng yonli trapetsiyaga tashqi chizilgan aylana radiusini "
      r"toping.")
    q(68, r"Teng yonli trapetsiyaning diagonali $d$ bo'lib asosi bilan "
      r"$\alpha$ burchak tashkil qiladi. Agar trapetsiyaga tashqi "
      r"chizilgan aylana markazi katta asosda yotsa, uning radiusini "
      r"toping.")
    q(69, r"Asoslari 4 va 8 ga, yon tomonlari esa 6 ga teng bo'lgan "
      r"trapetsiyaga tashqi chizilgan va ichki chizilgan aylanalar "
      r"radiuslarini toping.")
    q(70, r"$ABCD$ teng yonli trapetsiya radiusi 26 ga teng bo'lgan "
      r"aylanaga ichki chizilgan. Trapetsiyaning katta asosidagi "
      r"burchaklari $30^{\circ}$ bo'lib, uning yon tomoni 20 ga teng. "
      r"Trapetsiya o'rta chizig'i uzunligini toping.")
    q(71, r"Asoslari 2 va 8 ga teng bo'lgan trapetsiyaga ichki va "
      r"tashqi aylana chizish mumkin. Bu aylanalar markazlari "
      r"orasidagi masofani toping.")
    q(72, r"Teng yonli trapetsiyaga aylana ichki chizilgan. Bu aylana "
      r"markazidan trapetsiyaning asos uchlarigacha masofalar 12 va 5 "
      r"ga teng. Aylana uzunligini toping.")
    q(73, r"Teng yonli $ABCD$ trapetsiyada $AD$ va $BC$ asoslar mos "
      r"ravishda 15 va 5 ga teng. $O$ va $I$ nuqtalar mos ravishda "
      r"trapetsiyaning diagonallari kesishish nuqtasi va ichki "
      r"chizilgan aylana markazlari bo'lsa, $OAD$ va $CID$ "
      r"uchburchaklar yuzalari nisbatini toping.")
    q(74, r"$ABCD$ teng yonli trapetsiyaga aylana ichki chizilgan. Bu "
      r"aylana $BC$ kichik asosga $M$ nuqtada, $CD$ yon tomonga esa "
      r"$N$ nuqtada urinadi. Trapetsiyaning $CH$ balandligi $MN$ "
      r"kesmani $K$ nuqtada kesadi. Agar $MK:KN=3:2$ bo'lsa, $AD:BC$ "
      r"nisbatni aniqlang.")
    q(75, r"$w$ - teng yonli $ABCD$ trapetsiyaning $AB$, $CD$ yon "
      r"tomonlari va kichik $BC$ asosga urinadi. $z$ - esa shu "
      r"trapetsiyaning yon tomonlariga va katta asosga urinuvchi "
      r"aylana. Bizga ma'lumki $z$ va $w$ aylanalar bir-biriga "
      r"urinadi. Agar $AD=8$, $BC=2$ bo'lsa, trapetsiya yon tomonini "
      r"toping.")
    return m


# Kitobning javob kaliti (321-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    "$9$", "$10$", "$14$", "$54$", "$56$", "$62$", "$64$", "$60$", "$48$",
    "$15$", "$8$", "$12$", r"$\frac{72}{13}$", "$8$", "$9$", "$10$",
    "$15$", "$20$", r"$90^{\circ}$", r"$70^{\circ}$", r"$75^{\circ}$",
    r"$6\sqrt3$", r"$3\sqrt2$", "$3$", r"$3\sqrt3$", "$6$", "$2,1$",
    "$4$", r"$\frac{8}{3}$", "$6$", "$4$", "$8$", "$20$", "$17$", "$26$",
    r"$\frac{168}{25}$", "$12$", r"$\frac{120}{13}$", "$12$",
    r"$144\sqrt2$", r"$256\sqrt2$", r"$60^{\circ}$", r"$72^{\circ}$",
    r"$45^{\circ}$", r"$36^{\circ}$", r"$32^{\circ}$", r"$36^{\circ}$",
    r"$4\sqrt3$", "$5$", r"$\frac{85}{8}$", r"$\frac{13\sqrt2}{2}$",
    "$12$", "$18$", "$100$", "$25$", "$6$", "$10$", r"$\frac{60}{13}$",
    "$9$", "$384$", r"$65^{\circ}$", "$8$", "$156$", "$192$", r"$36\pi$",
    r"$\frac{28}{11}$", r"$\frac{5\sqrt{10}}{2}$",
    r"$\frac{d}{2\cos\alpha}$",
    r"$R=\frac{3\sqrt{34}}{4}$; $r=2\sqrt2$", "$24$", r"$\frac{15}{8}$",
    r"$\frac{120\pi}{13}$", r"$\frac{9}{4}$", "$5:1$", "$9$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 24-MAVZU
%%  "Trapetsiya va aylana" (311–321-betlar, 75 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob24_asl.py
%%
%%  71--75-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 55--75 chizmasiz, faqat matn bilan berilgan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_24-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 24.\ TRAPETSIYA VA AYLANA}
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
{\color{brand}\naz\Large\textbf{24.\ Trapetsiya va aylana}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 311--321-betlar\ \ ·\ \ 75 masala}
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
        if no == 71:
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
