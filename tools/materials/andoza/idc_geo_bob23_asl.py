# -*- coding: utf-8 -*-
"""IDC «Geometriya» 23-bob — "To'rtburchak va aylana".

Kitobning 297--310-betlari (87 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar sonli hisoblanadi. Tashqi chizilgan to'rtburchak aylanaga
o'tkazilgan to'rtta urinmaning kesishishidan quriladi (shunda urinish
haqiqiy bo'ladi), romb esa tomoni va burchagidan; ichki aylana markazi
diagonallar kesishmasi, radiusi -- markazdan tomongacha masofa.

Yasash:  python tools/materials/andoza/idc_geo_bob23_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_23-mavzu_asl.tex"
JAMI = 87


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def asos(P, A, B):
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = ((P[0] - A[0]) * dx + (P[1] - A[1]) * dy) / (dx * dx + dy * dy)
    return (A[0] + t * dx, A[1] + t * dy)


def kesish(P, u, Q, v):
    d = u[0] * v[1] - u[1] * v[0]
    s = ((Q[0] - P[0]) * v[1] - (Q[1] - P[1]) * v[0]) / d
    return (P[0] + s * u[0], P[1] + s * u[1])


def yorliq(P, dx, dy, matn) -> str:
    return r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, matn)


def orta(P, Q, dx, dy, matn) -> str:
    return r"\lbm{%s}{%s}{(%s,%s)}{%s}" % (k(P), k(Q), dx, dy, matn)


def tashqariga(P, O, matn, masofa=0.28) -> str:
    d = birlik((P[0] - O[0], P[1] - O[1]))
    return yorliq(P, round(masofa * d[0], 3), round(masofa * d[1], 3), matn)


def tburchak(P, Q, S, o=0.14) -> str:
    return (r"\fill[usulbg,draw=kul,line width=0.25pt] ($%s!%scm!%s$) -- "
            r"($($%s!%scm!%s$)+($%s!%scm!%s$)-%s$) -- ($%s!%scm!%s$) -- cycle;"
            % (k(P), o, k(Q), k(P), o, k(Q), k(P), o, k(S), k(P),
               k(P), o, k(S)))


def burchak_belgisi(V, P, Q, matn, radius=0.4, lab_masofa=0.26):
    a1 = math.degrees(math.atan2(P[1] - V[1], P[0] - V[0]))
    a2 = math.degrees(math.atan2(Q[1] - V[1], Q[0] - V[0]))
    if (a2 - a1) % 360 > 180:
        a1, a2 = a2, a1
    yoy = (a2 - a1) % 360
    s = [r"\fill[boya] %s -- ++(%s:%s) arc[start angle=%s, end angle=%s,"
         r" radius=%s] -- cycle;"
         % (k(V), round(a1, 2), radius, round(a1, 2),
            round(a1 + yoy, 2), radius)]
    o = math.radians(a1 + yoy / 2.0)
    s.append(yorliq(V, round((radius + lab_masofa) * math.cos(o), 3),
                    round((radius + lab_masofa) * math.sin(o), 3), matn))
    return s


# ── A oilasi (1--4): aylanaga tashqi chizilgan to'rtburchak ────
def tashqi_tortburchak(lab_an=None, lab_dm=None, lab_pb=None, lab_qc=None,
                       lab_ab=None, lab_cd=None, lab_ad=None, lab_bc=None):
    """Urinish nuqtalari: M (DA), N (AB), P (BC), Q (CD).

    To'rtburchak aylanaga o'tkazilgan to'rtta urinmaning kesishishidan
    quriladi -- shunda urinish nuqtalari chindan ham aylanada yotadi.
    """
    r = 1.5
    O = (0.0, 0.0)
    burchak = (58.0, 150.0, 235.0, 318.0)      # M, Q, P, N urinish nuqtalari
    U = [(r * math.cos(math.radians(b)), r * math.sin(math.radians(b)))
         for b in burchak]
    M, Q, P, N = U
    yon = [(-math.sin(math.radians(b)), math.cos(math.radians(b)))
           for b in burchak]
    D = kesish(M, yon[0], Q, yon[1])
    C = kesish(Q, yon[1], P, yon[2])
    B = kesish(P, yon[2], N, yon[3])
    A = kesish(N, yon[3], M, yon[0])
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), r),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D))]
    for X in (M, N, P, Q):
        t.append(r"\nuqta{%s}" % k(X))
    juft = ((A, N, lab_an, 0.28, None), (D, M, lab_dm, 0.28, None),
            (P, B, lab_pb, 0.28, None), (Q, C, lab_qc, 0.28, None),
            (A, B, lab_ab, 0.34, N), (C, D, lab_cd, 0.34, Q),
            (A, D, lab_ad, 0.34, M), (B, C, lab_bc, 0.34, P))
    for X1, X2, lab, uzoq, urin_n in juft:
        if not lab:
            continue
        # Butun tomon yorlig'i urinish nuqtasi belgisiga tushmasin:
        # yorliq urinish nuqtasidan uzoqroq chorakka suriladi.
        p = 0.5
        if urin_n is not None:
            uz = math.hypot(X2[0] - X1[0], X2[1] - X1[1]) ** 2
            tt = (((urin_n[0] - X1[0]) * (X2[0] - X1[0])
                   + (urin_n[1] - X1[1]) * (X2[1] - X1[1])) / uz)
            p = 0.25 if tt > 0.5 else 0.75
        nuq = (X1[0] + p * (X2[0] - X1[0]), X1[1] + p * (X2[1] - X1[1]))
        d = birlik((nuq[0] - O[0], nuq[1] - O[1]))
        t.append(yorliq(nuq, round(uzoq * d[0], 3),
                        round(uzoq * d[1], 3), lab))
    for X, nom in ((A, "$A$"), (B, "$B$"), (C, "$C$"), (D, "$D$")):
        t.append(tashqariga(X, O, nom))
    for X, nom in ((M, "$M$"), (N, "$N$"), (P, "$P$"), (Q, "$Q$")):
        t.append(tashqariga(X, O, nom, 0.24))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── B oilasi (5--8): aylanaga ichki chizilgan to'rtburchak ─────
def ichki_tortburchak(burchak=(), diagonal=(), burchaklar=(115.0, 55.0,
                                                          -25.0, 210.0)):
    """A, B, C, D aylanada; berilgan burchaklar belgilanadi."""
    R = 1.85
    O = (0.0, 0.0)
    P = {}
    for nom, b in zip("ABCD", burchaklar):
        P[nom] = (R * math.cos(math.radians(b)), R * math.sin(math.radians(b)))
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), R),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(P["A"]), k(P["B"]), k(P["C"]), k(P["D"]))]
    for p1, p2 in diagonal:
        t.append(r"\draw[chiz] %s -- %s;" % (k(P[p1]), k(P[p2])))
    for uch, p1, p2, lab in burchak:
        t += burchak_belgisi(P[uch], P[p1], P[p2], lab, 0.36)
    for nom in "ABCD":
        t.append(tashqariga(P[nom], O, "$%s$" % nom))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── C oilasi (9--11): aylanaga ichki chizilgan to'g'ri to'rtburchak
def togri_tortburchak(bc, cd, lab_bc, lab_cd):
    s = 3.4 / math.hypot(bc, cd)
    w, h = bc * s, cd * s
    O = (0.0, 0.0)
    B = (-w / 2, h / 2)
    C = (w / 2, h / 2)
    D = (w / 2, -h / 2)
    A = (-w / 2, -h / 2)
    R = math.hypot(w, h) / 2
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(O), k(C)),
         r"\nuqta{%s}" % k(O),
         orta(O, C, 0.0, 0.22, "$R$"),
         orta(B, C, 0.0, 0.26, lab_bc), orta(C, D, 0.28, 0.0, lab_cd)]
    for X, Q1, Q2 in ((A, B, D), (B, A, C), (C, B, D), (D, A, C)):
        t.append(tburchak(X, Q1, Q2, 0.13))
    for X, nom in ((A, "$A$"), (B, "$B$"), (C, "$C$"), (D, "$D$")):
        t.append(tashqariga(X, O, nom))
    t.append(yorliq(O, -0.06, -0.22, "$O$"))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── D/E/J oilalari (12--17, 37--39): kvadrat va aylanalar ──────
def kvadrat(ichki=False, tashqi=False, lab_a=None, lab_r=None, lab_R=None):
    """ABCD kvadrat: D yuqori chapda, C yuqori o'ngda, A pastda chapda."""
    a = 3.0
    D, C = (0.0, a), (a, a)
    A, B = (0.0, 0.0), (a, 0.0)
    O = (a / 2, a / 2)
    E = (a, a / 2)                      # ichki aylananing urinish nuqtasi
    t = [r"\begin{tikzpicture}[scale=1.0]"]
    if tashqi:
        t.append(r"\draw[chiz] %s circle (%s);"
                 % (k(O), round(a * math.sqrt(2) / 2, 3)))
    t.append(r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
             % (k(A), k(B), k(C), k(D)))
    if ichki:
        t.append(r"\draw[chiz] %s circle (%s);" % (k(O), a / 2))
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(E)))
        t.append(tburchak(E, O, C, 0.13))
        t.append(r"\nuqta{%s}" % k(O))
        t.append(orta(O, E, 0.0, -0.22, lab_r or "$r$"))
        t.append(yorliq(O, -0.16, 0.0, "$I$" if not tashqi else "$O$"))
        t.append(yorliq(E, 0.2, 0.06, "$E$"))
    if tashqi:
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(C) if not ichki else k(A)))
        t.append(r"\nuqta{%s}" % k(O))
        if not ichki:
            t.append(orta(O, C, 0.18, 0.06, lab_R or "$R$"))
            t.append(yorliq(O, -0.06, -0.2, "$O$"))
        else:
            t.append(orta(O, A, 0.2, 0.06, lab_R or "$R$"))
    if lab_a:
        t.append(orta(D, C, 0.0, 0.24, lab_a))
    for X, nom in ((A, "$A$"), (B, "$B$"), (C, "$C$"), (D, "$D$")):
        t.append(tashqariga(X, O, nom))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── F/G/K/O/Q oilalari (18--30, 40--45, 61--64, 68--70): romb ──
def romb(alpha=62.0, tomon=2.5, lab_ab=None, lab_bf=None, lab_r="$r$",
         lab_ae=None, lab_ed=None, lab_af=None, lab_bfs=None,
         burchak_a=None, burchak_b=None, diagonal=False, lab_ao=None,
         lab_od=None, lab_bo=None, lab_oc=None, bf_chizigi=False,
         boya=(), chiziq=(), fhge=False, urin=False):
    """ABCD romb: A pastda chapda, D pastda o'ngda, B va C tepada.

    Ichki aylana markazi -- diagonallar kesishmasi, radiusi markazdan
    tomongacha masofa. Urinish nuqtalari: E (AD), F (AB), H (BC), G (CD).
    """
    t_a = math.radians(alpha)
    A, D = (0.0, 0.0), (tomon, 0.0)
    B = (tomon * math.cos(t_a), tomon * math.sin(t_a))
    C = (B[0] + tomon, B[1])
    O = ((A[0] + C[0]) / 2.0, (A[1] + C[1]) / 2.0)
    r = tomon * math.sin(t_a) / 2.0
    E = asos(O, A, D)
    F = asos(O, A, B)
    H = asos(O, B, C)
    G = asos(O, C, D)
    nuqtalar = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": F,
                "G": G, "H": H, "O": O}
    t = [r"\begin{tikzpicture}[scale=1.0]"]
    for uchlar in boya:
        t.append(r"\fill[boya] %s -- cycle;"
                 % " -- ".join(k(nuqtalar[x]) for x in uchlar))
    t += [r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
          % (k(A), k(B), k(C), k(D)),
          r"\draw[chiz] %s circle (%s);" % (k(O), round(r, 3)),
          r"\draw[chiz] %s -- %s;" % (k(O), k(E)),
          tburchak(E, O, D, 0.13), r"\nuqta{%s}" % k(O),
          orta(O, E, 0.17, 0.0, lab_r)]
    for p1, p2 in chiziq:
        t.append(r"\draw[chiz] %s -- %s;"
                 % (k(nuqtalar[p1]), k(nuqtalar[p2])))
    if diagonal:
        t += [r"\draw[chiz] %s -- %s;" % (k(A), k(C)),
              r"\draw[chiz] %s -- %s;" % (k(B), k(D))]
    if bf_chizigi:
        Fb = asos(B, C, D)
        t += [r"\draw[chiz] %s -- %s;" % (k(B), k(Fb)),
              tburchak(Fb, B, C, 0.13),
              yorliq(Fb, 0.22, 0.0, "$F$")]
        if lab_bf:
            t.append(orta(B, Fb, 0.0, 0.22, lab_bf))
    if fhge:
        t += [r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
              % (k(F), k(H), k(G), k(E))]
    if urin or fhge:
        for X, nom, sil in ((F, "$F$", (-0.22, 0.02)),
                            (H, "$H$", (0.0, 0.24)),
                            (G, "$G$", (0.22, 0.02))):
            t += [r"\nuqta{%s}" % k(X), yorliq(X, sil[0], sil[1], nom)]
    juft = ((A, B, lab_ab, (-0.28, 0.0)), (A, E, lab_ae, (0.0, -0.26)),
            (E, D, lab_ed, (0.0, -0.26)), (A, F, lab_af, (-0.28, 0.0)),
            (B, F, lab_bfs, (-0.28, 0.0)),
            (A, O, lab_ao, (-0.2, 0.1)), (O, D, lab_od, (0.2, 0.1)),
            (B, O, lab_bo, (-0.2, 0.1)), (O, C, lab_oc, (0.2, 0.1)))
    for X1, X2, lab, sil in juft:
        if lab:
            t.append(orta(X1, X2, sil[0], sil[1], lab))
    if burchak_a:
        t += burchak_belgisi(A, D, B, burchak_a, 0.42)
    if burchak_b:
        t += burchak_belgisi(B, A, C, burchak_b, 0.42)
    t += [yorliq(A, -0.22, -0.16, "$A$"), yorliq(D, 0.22, -0.16, "$D$"),
          yorliq(B, -0.16, 0.22, "$B$"), yorliq(C, 0.22, 0.16, "$C$"),
          yorliq(E, 0.0, -0.24, "$E$"), yorliq(O, 0.16, 0.14, "$O$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── H oilasi (31--33): yarim aylanaga ichki to'g'ri to'rtburchak ─
def yarim_aylana(cd, ec, lab_cd, lab_ec):
    """AB diametr; C va D yarim aylanada, E va F esa AB da."""
    R = math.sqrt((cd / 2.0) ** 2 + ec * ec)
    s = 2.3 / R
    O = (0.0, 0.0)
    E = (-cd * s / 2.0, 0.0)
    F = (cd * s / 2.0, 0.0)
    C = (E[0], ec * s)
    D = (F[0], ec * s)
    A, B = (-R * s, 0.0), (R * s, 0.0)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s arc[start angle=180, end angle=0, radius=%s];"
         % (k(A), round(R * s, 3)),
         r"\draw[chiz] %s -- %s;" % (k(A), k(B)),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(E), k(C), k(D), k(F)),
         r"\draw[chiz] %s -- %s;" % (k(O), k(D)),
         r"\nuqta{%s}" % k(O),
         tburchak(E, C, F, 0.13), tburchak(F, D, E, 0.13),
         tburchak(C, E, D, 0.13), tburchak(D, C, F, 0.13),
         orta(C, D, 0.0, 0.24, lab_cd), orta(E, C, -0.36, 0.0, lab_ec),
         orta(O, D, 0.2, 0.0, "$R$"),
         yorliq(A, -0.24, 0.12, "$A$"), yorliq(B, 0.24, 0.12, "$B$"),
         yorliq(C, -0.1, 0.24, "$C$"), yorliq(D, 0.1, 0.24, "$D$"),
         yorliq(E, -0.1, -0.24, "$E$"), yorliq(F, 0.1, -0.24, "$F$"),
         yorliq(O, 0.0, -0.24, "$O$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── I oilasi (34--36): kvadrat uchidan o'tuvchi aylana ─────────
def kvadrat_aylana(nd, dp, lab_nd, lab_dp, lab_r="$R$", markaz_nuqta="A"):
    """CDAB kvadrat; aylana M, N, P nuqtalarda kesib, A dan o'tadi."""
    a = 3.0
    C, D = (0.0, a), (a, a)
    B, A = (0.0, 0.0), (a, 0.0)
    # N -- CD tomonida, P -- DA tomonida; aylana N, P, A dan o'tadi.
    s = a / (nd + dp) if (nd + dp) else 1.0
    N = (a - nd * s * 1.0, a)
    P = (a, a - dp * s * 1.0)
    O = markaz_aylana(N, P, A)
    R = math.hypot(A[0] - O[0], A[1] - O[1])
    M = (0.0, O[1] + math.sqrt(max(R * R - O[0] ** 2, 0.0)))
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- %s -- cycle;"
         % (k(A), k(B), k(C), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(O), k(A) if markaz_nuqta == "A"
                                     else k(P)),
         r"\nuqta{%s}" % k(O)]
    for X in (N, P, M):
        t.append(r"\nuqta{%s}" % k(X))
    for X, Q1, Q2 in ((A, B, D), (B, A, C), (C, B, D), (D, A, C)):
        t.append(tburchak(X, Q1, Q2, 0.13))
    t += [orta(N, D, 0.0, 0.24, lab_nd), orta(D, P, 0.24, 0.0, lab_dp),
          orta(O, A if markaz_nuqta == "A" else P, 0.16, 0.14, lab_r),
          yorliq(A, 0.2, -0.2, "$A$"), yorliq(B, -0.2, -0.2, "$B$"),
          yorliq(C, -0.2, 0.2, "$C$"), yorliq(D, 0.2, 0.2, "$D$"),
          yorliq(N, -0.04, 0.22, "$N$"), yorliq(P, 0.22, 0.06, "$P$"),
          yorliq(M, -0.22, 0.0, "$M$"), yorliq(O, 0.0, -0.22, "$O$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


def markaz_aylana(A, B, C):
    d = 2.0 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1])
               + C[0] * (A[1] - B[1]))
    ux = ((A[0] ** 2 + A[1] ** 2) * (B[1] - C[1])
          + (B[0] ** 2 + B[1] ** 2) * (C[1] - A[1])
          + (C[0] ** 2 + C[1] ** 2) * (A[1] - B[1])) / d
    uy = ((A[0] ** 2 + A[1] ** 2) * (C[0] - B[0])
          + (B[0] ** 2 + B[1] ** 2) * (A[0] - C[0])
          + (C[0] ** 2 + C[1] ** 2) * (B[0] - A[0])) / d
    return (ux, uy)


# ── L oilasi (46--48): to'g'ri to'rtburchak va yarim doira ─────
def boyalgan_yarim(cd, ad, lab_cd, lab_ad):
    """CD -- yuqori tomon, AD -- o'ng tomon; AD diametrli yarim doira."""
    s = 4.4 / max(cd, ad * 1.4)
    w, h = cd * s, ad * s
    B, A = (0.0, 0.0), (w, 0.0)
    C, D = (0.0, h), (w, h)
    M = (w, h / 2.0)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\fill[boya] %s rectangle %s;" % (k(B), k(D)),
         r"\fill[white] %s arc[start angle=90, end angle=270, radius=%s];"
         % (k(D), round(h / 2.0, 3)),
         r"\draw[chiz] %s rectangle %s;" % (k(B), k(D)),
         r"\draw[chiz] %s arc[start angle=90, end angle=270, radius=%s];"
         % (k(D), round(h / 2.0, 3))]
    for X, Q1, Q2 in ((A, B, D), (B, A, C), (C, B, D), (D, A, C)):
        t.append(tburchak(X, Q1, Q2, 0.13))
    t += [orta(C, D, 0.0, 0.24, lab_cd), orta(D, A, 0.24, 0.0, lab_ad),
          yorliq(A, 0.2, -0.2, "$A$"), yorliq(B, -0.2, -0.2, "$B$"),
          yorliq(C, -0.2, 0.2, "$C$"), yorliq(D, 0.2, 0.2, "$D$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── 49--51: chorak doira va kichik yarim doira ─────────────────
def boyalgan_chorak(cd, ad, lab_cd, lab_ad):
    """C dan radiusi AD bo'lgan chorak doira va ED diametrli yarim doira."""
    s = 4.4 / max(cd, ad * 1.4)
    w, h = cd * s, ad * s
    B, A = (0.0, 0.0), (w, 0.0)
    C, D = (0.0, h), (w, h)
    E = (h, h)                      # chorak doiraning yuqori tomondagi uchi
    kichik = (w - h) / 2.0
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\fill[boya] %s rectangle %s;" % (k(B), k(D)),
         r"\fill[white] %s -- %s arc[start angle=0, end angle=-90,"
         r" radius=%s] -- cycle;" % (k(C), k(E), round(h, 3)),
         r"\fill[white] %s arc[start angle=0, end angle=-180, radius=%s];"
         % (k(D), round(kichik, 3)),
         r"\draw[chiz] %s rectangle %s;" % (k(B), k(D)),
         r"\draw[chiz] %s arc[start angle=0, end angle=-90, radius=%s];"
         % (k(E), round(h, 3)),
         r"\draw[chiz] %s arc[start angle=0, end angle=-180, radius=%s];"
         % (k(D), round(kichik, 3)),
         r"\nuqta{%s}" % k(E)]
    for X, Q1, Q2 in ((A, B, D), (B, A, C), (C, B, D), (D, A, C)):
        t.append(tburchak(X, Q1, Q2, 0.13))
    t += [orta(C, E, 0.0, 0.24, lab_cd), orta(D, A, 0.24, 0.0, lab_ad),
          yorliq(A, 0.2, -0.2, "$A$"), yorliq(B, -0.2, -0.2, "$B$"),
          yorliq(C, -0.2, 0.2, "$C$"), yorliq(D, 0.2, 0.2, "$D$"),
          yorliq(E, -0.02, 0.22, "$E$"), r"\end{tikzpicture}"]
    return "\n".join(t)


# ── M oilasi (52--57): kvadrat va yarim doiralar ───────────────
def kvadrat_yarim(lab, tomonlar=("ong",), lab_joyi="yuqori"):
    """Kvadratdan tomonga qurilgan yarim doiralar olib tashlanadi.

    `tomonlar` -- yarim doira qaysi tomonga qurilgani: "ong", "chap",
    "past", "yuqori". Har biri ichkariga qarab bo'rtadi.
    """
    a = 3.2
    A, B = (0.0, 0.0), (a, 0.0)
    C, D = (a, a), (0.0, a)
    r = a / 2.0
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\fill[boya] %s rectangle %s;" % (k(A), k(C))]
    # Yarim doiralar kvadrat ICHIGA bo'rtadi. TikZ `start angle` dan
    # `end angle` ga to'g'ridan-to'g'ri buriladi: burchaklar shunday
    # tanlanganki, yoyning o'rtasi kvadrat ichida qoladi.
    yoy = {"ong": (k(C), 90, 270), "chap": (k(D), 90, -90),
           "past": (k(B), 0, 180), "yuqori": (k(D), 180, 360)}
    for nom in tomonlar:
        bosh, b1, b2 = yoy[nom]
        t.append(r"\fill[white] %s arc[start angle=%s, end angle=%s,"
                 r" radius=%s];" % (bosh, b1, b2, round(r, 3)))
    t.append(r"\draw[chiz] %s rectangle %s;" % (k(A), k(C)))
    for nom in tomonlar:
        bosh, b1, b2 = yoy[nom]
        t.append(r"\draw[chiz] %s arc[start angle=%s, end angle=%s,"
                 r" radius=%s];" % (bosh, b1, b2, round(r, 3)))
    t += [orta(D, C, 0.0, 0.24, lab) if lab_joyi == "yuqori"
          else orta(C, B, 0.24, 0.0, lab),
          yorliq(A, -0.2, -0.2, "$A$"), yorliq(B, 0.2, -0.2, "$B$"),
          yorliq(C, 0.2, 0.2, "$C$"), yorliq(D, -0.2, 0.2, "$D$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── N oilasi (58--60): gulbarglar ──────────────────────────────
def gulbarg(lab, ikkita=False):
    """Tomonlar o'rtasidan radiusi a/2 bo'lgan yarim doiralar.

    Qo'shni ikki yarim doiraning kesishmasi -- gulbarg.
    """
    a = 3.2
    r = a / 2.0
    D, C = (0.0, 0.0), (a, 0.0)
    A, B = (0.0, a), (a, a)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s rectangle %s;" % (k(D), k(B))]
    # A uchidagi gulbarg: yuqori va chap yarim doiralar kesishmasi
    t.append(r"\fill[boya] %s arc[start angle=180, end angle=270,"
             r" radius=%s] arc[start angle=0, end angle=90, radius=%s]"
             r" -- cycle;" % (k(A), round(r, 3), round(r, 3)))
    if ikkita:
        t.append(r"\fill[boya] %s arc[start angle=0, end angle=90,"
                 r" radius=%s] arc[start angle=180, end angle=270,"
                 r" radius=%s] -- cycle;" % (k(C), round(r, 3), round(r, 3)))
    yoylar = [((a / 2.0, a), 180, 360), ((0.0, a / 2.0), 90, -90)]
    if ikkita:
        yoylar += [((a / 2.0, 0.0), 0, 180), ((a, a / 2.0), 270, 90)]
    for markaz, b1, b2 in yoylar:
        bosh = (markaz[0] + r * math.cos(math.radians(b1)),
                markaz[1] + r * math.sin(math.radians(b1)))
        t.append(r"\draw[chiz] %s arc[start angle=%s, end angle=%s,"
                 r" radius=%s];" % (k(bosh), b1, b2, round(r, 3)))
    t += [orta(A, D, -0.24, 0.0, lab),
          yorliq(A, -0.2, 0.2, "$A$"), yorliq(B, 0.2, 0.2, "$B$"),
          yorliq(C, 0.2, -0.2, "$C$"), yorliq(D, -0.2, -0.2, "$D$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── P oilasi (65--67): burchaklardan chizilgan ikki yoy ────────
def ikki_yoy(en, boy, lab_en, lab_boy, tik=True):
    """Ikki qo'shni uchdan radiusi `en` bo'lgan yoy; bo'yalgan -- tashqarisi.

    tik=True  -- 66, 67: A pastda chapda, radius AB (eni);
    tik=False -- 65: A tepada chapda, radius AB (bo'yi).
    """
    s = 3.6 / max(en, boy)
    w, h = en * s, boy * s
    if tik:
        A, B = (0.0, 0.0), (w, 0.0)
        D, C = (0.0, h), (w, h)
        markazlar = (B, C)
        rad = w
    else:
        B, C = (0.0, 0.0), (h, 0.0)
        A, D = (0.0, w), (h, w)
        markazlar = (B, C)
        rad = w
    p0 = (min(A[0], B[0]), min(A[1], B[1]))
    p1 = (max(C[0], D[0]), max(C[1], D[1]))
    # Yoylar to'rtburchak ichida ko'rinadi -- qolgani qirqiladi.
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\begin{scope}",
         r"\clip %s rectangle %s;" % (k(p0), k(p1)),
         r"\fill[boya] %s rectangle %s;" % (k(p0), k(p1))]
    for M in markazlar:
        t.append(r"\fill[white] %s circle (%s);" % (k(M), round(rad, 3)))
    for M in markazlar:
        t.append(r"\draw[chiz] %s circle (%s);" % (k(M), round(rad, 3)))
    t.append(r"\end{scope}")
    t.append(r"\draw[chiz] %s rectangle %s;" % (k(p0), k(p1)))
    t += [yorliq(A, -0.2, 0.0, "$A$"), yorliq(B, 0.2, -0.2, "$B$"),
          yorliq(C, 0.2, 0.2, "$C$"), yorliq(D, -0.2, 0.2, "$D$"),
          orta(A, B, -0.26, 0.0, lab_en) if tik
          else orta(A, B, -0.26, 0.0, lab_en),
          orta(B, C, 0.0, -0.26, lab_boy),
          r"\end{tikzpicture}"]
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
KVADRAT = r"$ABCD$ - kvadrat; "
ROMB = r"$ABCD$ - romb; "
BOYALGAN = r"bo'yalgan soha yuzini toping."


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--4: tashqi chizilgan to'rtburchak
    q(1, r"$AN=6$; $DM=5$; $PB=4$; $QC=3$; $P(ABCD)=?$",
      tashqi_tortburchak(lab_an="$6$", lab_dm="$5$", lab_pb="$4$",
                         lab_qc="$3$"))
    q(2, r"$AN=7$; $DM=6$; $PB=5$; $QC=4$; $P(ABCD)=?$",
      tashqi_tortburchak(lab_an="$7$", lab_dm="$6$", lab_pb="$5$",
                         lab_qc="$4$"))
    q(3, r"$AB=7$; $CD=6$; $AD=8$; $BC=x=?$",
      tashqi_tortburchak(lab_ab="$7$", lab_cd="$6$", lab_ad="$8$",
                         lab_bc="$x$"))
    q(4, r"$AB=8$; $CD=9$; $BC=7$; $AD=x=?$",
      tashqi_tortburchak(lab_ab="$8$", lab_cd="$9$", lab_bc="$7$",
                         lab_ad="$x$"))

    # 5--8: ichki chizilgan to'rtburchak
    q(5, r"$\angle BCD=88^{\circ}$; $\angle BAD=\alpha=?$",
      ichki_tortburchak(burchak=(("C", "B", "D", r"$88^{\circ}$"),
                                 ("A", "B", "D", r"$\alpha$"))))
    q(6, r"$\angle BAD=80^{\circ}$; $\angle BCD=\alpha=?$",
      ichki_tortburchak(burchak=(("A", "B", "D", r"$80^{\circ}$"),
                                 ("C", "B", "D", r"$\alpha$"))))
    q(7, r"$\angle BAC=50^{\circ}$; $\angle BDC=\alpha=?$",
      ichki_tortburchak(diagonal=(("A", "C"), ("B", "D")),
                        burchak=(("A", "B", "C", r"$50^{\circ}$"),
                                 ("D", "B", "C", r"$\alpha$"))))
    q(8, r"$\angle BDC=60^{\circ}$; $\angle BAC=\alpha=?$",
      ichki_tortburchak(diagonal=(("A", "C"), ("B", "D")),
                        burchak=(("D", "B", "C", r"$60^{\circ}$"),
                                 ("A", "B", "C", r"$\alpha$"))))

    # 9--11: aylanaga ichki chizilgan to'g'ri to'rtburchak
    for no, bc, cd in ((9, 8, 6), (10, 12, 5), (11, 16, 12)):
        q(no, r"$BC=%d$; $CD=%d$; $OC=R=?$" % (bc, cd),
          togri_tortburchak(bc, cd, "$%d$" % bc, "$%d$" % cd))

    # 12--17: kvadrat va aylanalar
    q(12, KVADRAT + r"$DC=10$; $IE=r=?$",
      kvadrat(ichki=True, lab_a="$10$", lab_r="$r$"))
    q(13, KVADRAT + r"$IE=8$; $DC=a=?$",
      kvadrat(ichki=True, lab_a="$a$", lab_r="$8$"))
    q(14, KVADRAT + r"$IE=9$; $DC=a=?$",
      kvadrat(ichki=True, lab_a="$a$", lab_r="$9$"))
    q(15, KVADRAT + r"$DC=12$; $OC=R=?$",
      kvadrat(tashqi=True, lab_a="$12$", lab_R="$R$"))
    q(16, KVADRAT + r"$OC=10$; $DC=a=?$",
      kvadrat(tashqi=True, lab_a="$a$", lab_R="$10$"))
    q(17, KVADRAT + r"$OC=20$; $DC=a=?$",
      kvadrat(tashqi=True, lab_a="$a$", lab_R="$20$"))

    # 18--23: rombga ichki chizilgan aylana
    for no, bf in ((18, 10), (19, 12), (20, 18)):
        q(no, ROMB + r"$BF=%d$; $OE=r=?$" % bf,
          romb(bf_chizigi=True, lab_bf="$%d$" % bf))
    for no, ab, gr in ((21, 6, 60), (22, 8, 80), (23, 12, 80)):
        q(no, ROMB + r"$AB=%d$; $\angle BAD=%d^{\circ}$; $OE=r=?$"
          % (ab, gr),
          romb(alpha=float(gr), lab_ab="$%d$" % ab,
               burchak_a=r"$%d^{\circ}$" % gr))

    # 24--26: diagonallar orqali
    q(24, ROMB + r"$AO=12$; $OD=5$; $OE=r=?$",
      romb(diagonal=True, lab_ao="$12$", lab_od="$5$"))
    q(25, ROMB + r"$BO=12$; $OC=16$; $OE=r=?$",
      romb(diagonal=True, lab_bo="$12$", lab_oc="$16$"))
    q(26, ROMB + r"$BO=10$; $OC=24$; $OE=r=?$",
      romb(diagonal=True, lab_bo="$10$", lab_oc="$24$"))

    # 27--30: urinish nuqtasi ajratgan bo'laklar
    for no, ae, ed in ((27, 9, 4), (28, 16, 9), (29, 18, 8), (30, 25, 16)):
        q(no, ROMB + r"$AE=%d$; $ED=%d$; $OE=r=?$" % (ae, ed),
          romb(lab_ae="$%d$" % ae, lab_ed="$%d$" % ed))

    # 31--33: yarim aylanaga ichki to'g'ri to'rtburchak
    for no, cd, ec in ((31, 30, 8), (32, 30, 20), (33, 48, 10)):
        q(no, r"$CD=%d$; $EC=%d$; $OD=R=?$" % (cd, ec),
          yarim_aylana(cd, ec, "$%d$" % cd, "$%d$" % ec))

    # 34--36: kvadrat uchidan o'tuvchi aylana
    q(34, r"$ND=4$; $DP=2$; $OA=R=?$",
      kvadrat_aylana(4, 2, "$4$", "$2$", "$R$", "A"))
    q(35, r"$ND=6$; $DP=2$; $OP=R=?$",
      kvadrat_aylana(6, 2, "$6$", "$2$", "$R$", "P"))
    q(36, r"$ND=8$; $DP=4$; $OP=R=?$",
      kvadrat_aylana(8, 4, "$8$", "$4$", "$R$", "P"))

    # 37--39: kvadratga ichki va tashqi chizilgan aylanalar
    q(37, KVADRAT + r"$AO=8$; $OE=r$; $DC=a$; $r+a=?$",
      kvadrat(ichki=True, tashqi=True, lab_a="$a$", lab_r="$r$",
              lab_R="$8$"))
    q(38, KVADRAT + r"$OE=6$; $R=?$",
      kvadrat(ichki=True, tashqi=True, lab_a="$a$", lab_r="$6$",
              lab_R="$R$"))
    q(39, KVADRAT + r"$OE=12$; $R-a=?$",
      kvadrat(ichki=True, tashqi=True, lab_a="$a$", lab_r="$12$",
              lab_R="$R$"))

    # 40--45: romb yuzi
    for no, oe, gr in ((40, 6, 60), (41, 8, 70), (42, 10, 60)):
        q(no, ROMB + r"$OE=%d$; $\angle BAD=%d^{\circ}$; $S(ABCD)=?$"
          % (oe, gr),
          romb(alpha=float(gr), lab_r="$%d$" % oe,
               burchak_a=r"$%d^{\circ}$" % gr))
    q(43, ROMB + r"$AE=12$; $OE=6$; $S(ABCD)=?$",
      romb(lab_ae="$12$", lab_r="$6$", diagonal=False))
    q(44, ROMB + r"$OE=12$; $ED=9$; $S(ABCD)=?$",
      romb(lab_ed="$9$", lab_r="$12$"))
    q(45, ROMB + r"$OE=12$; $ED=8$; $S(ABCD)=?$",
      romb(lab_ed="$8$", lab_r="$12$"))

    # 46--51: to'g'ri to'rtburchak va doira bo'laklari
    for no, cd, ad in ((46, 10, 6), (47, 15, 10), (48, 16, 12)):
        q(no, r"$CD=%d$; $AD=%d$; %s" % (cd, ad, BOYALGAN),
          boyalgan_yarim(cd, ad, "$%d$" % cd, "$%d$" % ad))
    for no, cd, ad in ((49, 12, 8), (50, 16, 12), (51, 20, 12)):
        q(no, r"$CD=%d$; $AD=%d$; %s" % (cd, ad, BOYALGAN),
          boyalgan_chorak(cd, ad, "$%d$" % cd, "$%d$" % ad))

    # 52--57: kvadrat va yarim doiralar
    q(52, KVADRAT + r"$DC=10$; %s" % BOYALGAN,
      kvadrat_yarim("$10$", ("ong",)))
    q(53, KVADRAT + r"$BC=12$; %s" % BOYALGAN,
      kvadrat_yarim("$12$", ("past",), "ong"))
    q(54, KVADRAT + r"$BC=16$; %s" % BOYALGAN,
      kvadrat_yarim("$16$", ("past",), "ong"))
    q(55, KVADRAT + r"$AD=16$; %s" % BOYALGAN,
      kvadrat_yarim("$16$", ("yuqori", "past"), "ong"))
    q(56, KVADRAT + r"$DC=18$; %s" % BOYALGAN,
      kvadrat_yarim("$18$", ("chap", "ong")))
    q(57, KVADRAT + r"$DC=20$; %s" % BOYALGAN,
      kvadrat_yarim("$20$", ("chap", "ong")))

    # 58--60: gulbarglar
    q(58, KVADRAT + r"$AD=14$; %s" % BOYALGAN, gulbarg("$14$"))
    q(59, KVADRAT + r"$AD=8$; %s" % BOYALGAN, gulbarg("$8$"))
    q(60, KVADRAT + r"$AD=6$; %s" % BOYALGAN, gulbarg("$6$", ikkita=True))

    # 61--64: rombdagi bo'yalgan sohalar
    q(61, ROMB + r"$AE=9$; $ED=4$; $S(CED)=?$",
      romb(lab_ae="$9$", lab_ed="$4$", boya=(("C", "E", "D"),),
           chiziq=(("C", "E"),)))
    q(62, ROMB + r"$BF=9$; $FA=16$; $S(BFC)+S(CED)=?$",
      romb(lab_bfs="$9$", lab_af="$16$", urin=True,
           boya=(("B", "F", "C"), ("C", "E", "D")),
           chiziq=(("F", "C"), ("C", "E"))))
    q(63, ROMB + r"$BF=9$; $\angle ABC=120^{\circ}$; $S(AFCE)=?$",
      romb(alpha=60.0, lab_bfs="$9$", urin=True,
           burchak_b=r"$120^{\circ}$",
           boya=(("A", "F", "C", "E"),),
           chiziq=(("F", "C"), ("C", "E"), ("A", "F"), ("E", "A"))))
    q(64, ROMB + r"$AF=10$; $\angle ABC=120^{\circ}$; $S(AFCE)=?$",
      romb(alpha=60.0, lab_af="$10$", urin=True,
           burchak_b=r"$120^{\circ}$",
           boya=(("A", "F", "C", "E"),),
           chiziq=(("F", "C"), ("C", "E"), ("A", "F"), ("E", "A"))))

    # 65--67: ikki yoy orasidagi soha
    q(65, r"$AB=6$; $BC=6\sqrt3$; %s" % BOYALGAN,
      ikki_yoy(6, 6 * math.sqrt(3), "$6$", r"$6\sqrt3$", tik=False))
    q(66, r"$AB=8$; $AD=8\sqrt3$; %s" % BOYALGAN,
      ikki_yoy(8, 8 * math.sqrt(3), "$8$", r"$8\sqrt3$", tik=True))
    q(67, r"$AB=4$; $AD=4\sqrt3$; %s" % BOYALGAN,
      ikki_yoy(4, 4 * math.sqrt(3), "$4$", r"$4\sqrt3$", tik=True))

    # 68--70: urinish nuqtalari to'rtburchagi
    q(68, ROMB + r"$AE=25$; $ED=16$; $S(FHGE)=?$",
      romb(lab_ae="$25$", lab_ed="$16$", fhge=True))
    q(69, ROMB + r"$AE=12$; $\angle BAD=80^{\circ}$; $S(FHGE)=?$",
      romb(alpha=80.0, lab_ae="$12$", fhge=True,
           burchak_a=r"$80^{\circ}$"))
    q(70, ROMB + r"$ED=8$; $\angle BAD=70^{\circ}$; $S(FHGE)=?$",
      romb(alpha=70.0, lab_ed="$8$", fhge=True,
           burchak_a=r"$70^{\circ}$"))

    # 71--87: chizmasiz
    q(71, r"Kvadratning yuzi 144 ga teng. Bu kvadratga tashqi chizilgan "
      r"doira yuzini toping.")
    q(72, r"Kvadratning diagonali uzunligi $16\sqrt2$ ga teng. Bu "
      r"kvadratga ichki chizilgan aylana uzunligini toping.")
    q(73, r"Tomonlari 7 va 24 ga teng bo'lgan to'g'ri to'rtburchakka "
      r"tashqi chizilgan aylana radiusini toping.")
    q(74, r"Rombning perimetri 48 ga, o'tkir burchagi $30^{\circ}$ ga "
      r"teng. Bu rombga ichki chizilgan doira yuzini toping.")
    q(75, r"Rombning diagonallari uzunliklari 30 va 40 ga teng. Bu "
      r"rombga ichki chizilgan aylana radiusini toping.")
    q(76, r"Aylanaga ichki chizilgan to'rtburchakning ketma-ket kelgan "
      r"uchta burchagi burchaklari $2:3:7$ nisbatda. Uning kichik "
      r"burchagi necha gradus?")
    q(77, r"Aylanaga tashqi chizilgan to'rtburchakning ketma-ket "
      r"tomonlari 4;5 va 7 ga teng. To'rtburchak perimetrini toping.")
    q(78, r"Rombning perimetri 12 ga, unga ichki chizilgan aylana "
      r"uzunligi $2,5\pi$ ga teng. Romb yuzini toping.")
    q(79, r"Perimetri 48 ga, yuzi $\dfrac{432}{5}$ ga teng bo'lgan "
      r"rombga ichki chizilgan aylana uzunligini $\pi$ ga nisbatini "
      r"toping.")
    q(80, r"$ABCD$ qavariq to'rtburchakka ichki chizilgan aylana radiusi "
      r"3 ga teng. Agar uning $a\ne c$ qarama-qarshi tomonlari uchun "
      r"$a^{2}-c^{2}-12a+12c=0$ tenglik o'rinli bo'lsa, uning yuzini "
      r"toping.")
    q(81, r"Rombga ichki chizilgan aylana uning tomonini urinish "
      r"nuqtasida 4 va 9 ga teng kesmalarga ajratadi. Aylana radiusini "
      r"toping.")
    q(82, r"Rombga ichki chizilgan aylana tomoniga urinish nuqtasida uni "
      r"3 va 12 ga teng kesmalarga bo'ladi. Romb diagonallari "
      r"ko'paytmasini toping.")
    q(83, r"Romb yuzining unga ichki chizilgan doira yuziga nisbati "
      r"$\dfrac{4\sqrt2}{\pi}$ ga teng. Rombning o'tkir burchagini "
      r"toping.")
    q(84, r"To'g'ri to'rtburchakka tashqi chizilgan aylana markazidan "
      r"uning tomonlarigacha bo'lgan masofalar 10 va 10,5 ga teng. "
      r"Aylana uzunligining to'rtburchak perimetriga nisbatini toping.")
    q(85, r"Radiusi $r$ ga teng yarim aylanaga to'g'ri to'rtburchak "
      r"ichki chizilgan. To'rtburchakning katta tomoni yarim aylana "
      r"diametrida yotadi. Agar to'rtburchak tomonlari nisbati $1:4$ "
      r"kabi bo'lsa, uning yuzini toping.")
    q(86, r"Aylana to'g'ri to'rtburchakning uchta tomoniga urinib katta "
      r"tomonini kesadi. Agar to'rtburchak tomonlari 10 va 8 ga teng "
      r"bo'lsa, to'rtburchak katta tomonining aylana ichidagi qismi "
      r"uzunligini toping.")
    q(87, r"Aylana $ABCD$ kvadratning $A$ va $D$ uchlaridan o'tadi. "
      r"Kvadratning $B$ va $C$ uchlari aylana tashqarisida yotadi. "
      r"$C$ nuqtadan aylanaga $CE$ urinma o'tkazilgan. Agar $AB=2$ va "
      r"$CE=4$ bo'lsa, aylana radiusini toping.")
    return m


# Kitobning javob kaliti (310-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    "$36$", "$44$", "$5$", "$10$", r"$92^{\circ}$", r"$100^{\circ}$",
    r"$50^{\circ}$", r"$60^{\circ}$", "$5$", "$6,5$", "$10$", "$5$",
    "$16$", "$18$", r"$6\sqrt2$", r"$10\sqrt2$", r"$20\sqrt2$", "$5$",
    "$6$", "$9$", r"$1,5\sqrt3$", r"$4\sin 80^{\circ}$",
    r"$6\sin 80^{\circ}$", r"$\frac{60}{13}$", r"$\frac{48}{5}$",
    r"$\frac{120}{13}$", "$6$", "$12$", "$12$", "$20$", "$17$", "$25$",
    "$26$", "$5$", "$10$", "$10$", r"$12\sqrt2$", r"$6\sqrt2$",
    r"$12\sqrt2-24$", r"$96\sqrt3$", r"$\frac{256}{\sin 70^{\circ}}$",
    r"$\frac{800}{\sqrt3}$", "$180$", "$600$", "$624$", r"$60-4,5\pi$",
    r"$150-12,5\pi$", r"$192-18\pi$", r"$96-18\pi$", r"$192-38\pi$",
    r"$240-44\pi$", r"$100-12,5\pi$", r"$144-18\pi$", r"$256-32\pi$",
    r"$256-64\pi$", r"$324-81\pi$", r"$400-100\pi$",
    r"$\frac{49(\pi-2)}{2}$", r"$8\pi-16$", r"$9\pi-18$", "$24$", "$216$",
    r"$486\sqrt3$", r"$\frac{200}{\sqrt3}$", r"$27\sqrt3-12\pi$",
    r"$48\sqrt3-\frac{64\pi}{3}$", r"$12\sqrt3-\frac{16\pi}{3}$",
    r"$\frac{32000}{41}$", r"$288(\mathrm{tg}\,40^{\circ})^{2}\sin 80^{\circ}$",
    r"$128(\mathrm{tg}\,55^{\circ})^{2}\sin 110^{\circ}$", r"$72\pi$",
    r"$16\pi$", "$12,5$", r"$9\pi$", "$12$", r"$40^{\circ}$", "$22$",
    "$7,5$", "$7,2$", "$36$", "$6$", "$360$", "$45$", r"$\frac{29\pi}{82}$",
    r"$\frac{4r^{2}}{5}$", "$8$", r"$\sqrt{10}$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 23-MAVZU
%%  "To'rtburchak va aylana" (297–310-betlar, 87 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob23_asl.py
%%
%%  84--87-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 71--87 chizmasiz, faqat matn bilan berilgan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_23-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 23.\ TO'RTBURCHAK VA AYLANA}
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
{\color{brand}\naz\Large\textbf{23.\ To'rtburchak va aylana}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 297--310-betlar\ \ ·\ \ 87 masala}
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
        if no == 84:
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
