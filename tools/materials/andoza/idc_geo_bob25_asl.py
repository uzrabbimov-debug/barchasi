# -*- coding: utf-8 -*-
"""IDC «Geometriya» 25-bob — "Ko'pburchak va aylana".

Kitobning 322--331-betlari (61 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar sonli hisoblanadi. Muntazam n-burchak uchlari
$270^{\\circ}-\\frac{180^{\\circ}}{n}+k\\cdot\\frac{360^{\\circ}}{n}$
burchaklarda yotadi -- shunda pastki tomon gorizontal bo'lib, uchlar
kitobdagi tartibda (A pastda chapda) joylashadi. Ichki aylana radiusi
$r=R\\cos\\frac{\\pi}{n}$, urinish nuqtalari tomon o'rtalarida.

Yasash:  python tools/materials/andoza/idc_geo_bob25_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_25-mavzu_asl.tex"
JAMI = 61


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def kesish(P, u, Q, v):
    d = u[0] * v[1] - u[1] * v[0]
    s = ((Q[0] - P[0]) * v[1] - (Q[1] - P[1]) * v[0]) / d
    return (P[0] + s * u[0], P[1] + s * u[1])


def yorliq(P, dx, dy, matn) -> str:
    return r"\lb{%s}{(%s,%s)}{%s}" % (k(P), dx, dy, matn)


def orta(P, Q, dx, dy, matn) -> str:
    return r"\lbm{%s}{%s}{(%s,%s)}{%s}" % (k(P), k(Q), dx, dy, matn)


def tashqariga(P, O, matn, masofa=0.26) -> str:
    d = birlik((P[0] - O[0], P[1] - O[1]))
    return yorliq(P, round(masofa * d[0], 3), round(masofa * d[1], 3), matn)


def tburchak(P, Q, S, o=0.13) -> str:
    return (r"\fill[usulbg,draw=kul,line width=0.25pt] ($%s!%scm!%s$) -- "
            r"($($%s!%scm!%s$)+($%s!%scm!%s$)-%s$) -- ($%s!%scm!%s$) -- cycle;"
            % (k(P), o, k(Q), k(P), o, k(Q), k(P), o, k(S), k(P),
               k(P), o, k(S)))


def uchlar(n, R, boshlanish=None):
    """Muntazam n-burchak uchlari, kitobdagi tartibda."""
    b0 = 270.0 - 180.0 / n if boshlanish is None else boshlanish
    return [(R * math.cos(math.radians(b0 + i * 360.0 / n)),
             R * math.sin(math.radians(b0 + i * 360.0 / n)))
            for i in range(n)]


# ── muntazam ko'pburchak (7--27, 37--40) ───────────────────────
def mun(n, nomlar, ichki=False, tashqi=False, kat=1.72,
        lab_tomon=None, tomon_juft=None, tomon_sil=(0.0, 0.24),
        lab_r=None, r_tomon=None, r_nomi="K", r_sil=(0.16, 0.0),
        lab_R=None, R_uchi=None, R_sil=(0.0, 0.18),
        diag=None, lab_diag=None, diag_sil=(0.0, 0.2),
        halqa=False, boshlanish=None):
    """Muntazam n-burchak; `ichki` -- ichki aylana, `tashqi` -- tashqi.

    O'lchov: chizma har doim `kat` radiusli doiraga sig'adi.
    """
    R = kat
    P = uchlar(n, R, boshlanish)
    nuq = dict(zip(nomlar, P))
    O = (0.0, 0.0)
    r = R * math.cos(math.pi / n)
    t = [r"\begin{tikzpicture}[scale=1.0]"]
    if halqa:
        t += [r"\fill[boya] %s circle (%s);" % (k(O), round(R, 3)),
              r"\fill[white] %s circle (%s);" % (k(O), round(r, 3))]
    if tashqi or halqa:
        t.append(r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)))
    t.append(r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in P))
    if ichki or halqa:
        t.append(r"\draw[chiz] %s circle (%s);" % (k(O), round(r, 3)))
    if lab_r and r_tomon:
        X1, X2 = nuq[r_tomon[0]], nuq[r_tomon[1]]
        M = ((X1[0] + X2[0]) / 2.0, (X1[1] + X2[1]) / 2.0)
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(M)),
              tburchak(M, O, X2), r"\nuqta{%s}" % k(O),
              orta(O, M, r_sil[0], r_sil[1], lab_r),
              yorliq(O, 0.14, 0.12, "$I$"),
              tashqariga(M, O, "$%s$" % r_nomi, 0.2)]
    if lab_R and R_uchi:
        X = nuq[R_uchi]
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(X)),
              r"\nuqta{%s}" % k(O),
              orta(O, X, R_sil[0], R_sil[1], lab_R),
              yorliq(O, -0.08, -0.2, "$O$")]
    if halqa and not (lab_R or lab_r):
        t += [r"\nuqta{%s}" % k(O), yorliq(O, 0.0, -0.2, "$O$")]
    if diag:
        X1, X2 = nuq[diag[0]], nuq[diag[1]]
        t.append(r"\draw[chiz] %s -- %s;" % (k(X1), k(X2)))
        if lab_diag:
            t.append(orta(X1, X2, diag_sil[0], diag_sil[1], lab_diag))
    if lab_tomon and tomon_juft:
        X1, X2 = nuq[tomon_juft[0]], nuq[tomon_juft[1]]
        t.append(orta(X1, X2, tomon_sil[0], tomon_sil[1], lab_tomon))
    for nom, p in zip(nomlar, P):
        t.append(tashqariga(p, O, "$%s$" % nom))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── ichma-ich ikki ko'pburchak (28--36) ────────────────────────
def ikki_kop(n_t, nom_t, n_i, nom_i, kat=1.55,
             lab_t=None, t_juft=None, t_sil=(0.24, 0.0),
             lab_i=None, i_juft=None, i_sil=(0.0, 0.2),
             lab_R=None, R_uchi=None, R_sil=(0.0, 0.18),
             boshlanish_t=None, boshlanish_i=None, tik=False):
    """Aylanaga tashqi `n_t`-burchak, ichki `n_i`-burchak chizilgan."""
    rc = kat
    Rt = rc / math.cos(math.pi / n_t)
    Pt = uchlar(n_t, Rt, boshlanish_t)
    Pi = uchlar(n_i, rc, boshlanish_i)
    nt = dict(zip(nom_t, Pt))
    ni = dict(zip(nom_i, Pi))
    O = (0.0, 0.0)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(rc, 3)),
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in Pt),
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in Pi)]
    if tik:
        for i in range(n_i):
            t.append(tburchak(Pi[i], Pi[i - 1], Pi[(i + 1) % n_i], 0.12))
    if lab_R and R_uchi:
        X = ni[R_uchi]
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(X)),
              orta(O, X, R_sil[0], R_sil[1], lab_R)]
    t += [r"\nuqta{%s}" % k(O), yorliq(O, 0.0, -0.2, "$O$")]
    if lab_t and t_juft:
        X1, X2 = nt[t_juft[0]], nt[t_juft[1]]
        t.append(orta(X1, X2, t_sil[0], t_sil[1], lab_t))
    if lab_i and i_juft:
        X1, X2 = ni[i_juft[0]], ni[i_juft[1]]
        t.append(orta(X1, X2, i_sil[0], i_sil[1], lab_i))
    for nom, p in zip(nom_t, Pt):
        t.append(tashqariga(p, O, "$%s$" % nom, 0.24))
    for nom, p in zip(nom_i, Pi):
        t.append(tashqariga(p, O, "$%s$" % nom, 0.2))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── aylanaga tashqi chizilgan ixtiyoriy ko'pburchak (1--6) ─────
def urinma_kop(burchaklar, nomlar, r=1.35, yorliqlar=(),
               lab_r=None, r_indeks=0, r_nomi="H"):
    """Aylanaga o'tkazilgan urinmalar kesishmasidan quriladi.

    `burchaklar[i]` -- `nomlar[i]` va `nomlar[i+1]` uchlarini
    tutashtiruvchi tomonning urinish nuqtasi burchagi.
    """
    n = len(burchaklar)
    O = (0.0, 0.0)
    U = [(r * math.cos(math.radians(b)), r * math.sin(math.radians(b)))
         for b in burchaklar]
    yon = [(-math.sin(math.radians(b)), math.cos(math.radians(b)))
           for b in burchaklar]
    # nomlar[i] -- (i-1)-tomon bilan i-tomonning kesishmasi
    P = [kesish(U[i - 1], yon[i - 1], U[i], yon[i]) for i in range(n)]
    nuq = dict(zip(nomlar, P))
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), r),
         r"\draw[chiz] %s -- cycle;" % " -- ".join(k(p) for p in P)]
    if lab_r:
        M = U[r_indeks]
        t += [r"\draw[chiz] %s -- %s;" % (k(O), k(M)),
              tburchak(M, O, P[r_indeks], 0.12), r"\nuqta{%s}" % k(O),
              orta(O, M, -0.18, 0.0, lab_r),
              yorliq(O, 0.14, 0.1, "$I$"),
              tashqariga(M, O, "$%s$" % r_nomi, 0.2)]
    for juft, matn in yorliqlar:
        X1, X2 = nuq[juft[0]], nuq[juft[1]]
        M = ((X1[0] + X2[0]) / 2.0, (X1[1] + X2[1]) / 2.0)
        d = birlik(M)
        t.append(orta(X1, X2, round(0.28 * d[0], 3),
                      round(0.28 * d[1], 3), matn))
    for nom, p in zip(nomlar, P):
        t.append(tashqariga(p, O, "$%s$" % nom))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
OLTI_B = (195.0, 145.0, 95.0, 35.0, 335.0, 265.0)    # 1--3
BESH_B = (250.0, 175.0, 115.0, 45.0, 345.0)          # 4--6
BESH = r"$ABCDE$ - muntazam beshburchak; "
OLTI = r"$ABCDEF$ - muntazam oltiburchak; "
SAKKIZ = r"$ABCDEFGH$ - muntazam sakkizburchak; "
ICHMA = (r"Aylanaga $ABCDE$ - muntazam beshburchak tashqi, "
         r"$FHJKLM$ - muntazam oltiburchak ichki chizilgan. ")
ICHMA_KV = (r"Aylanaga $ABCDEF$ - muntazam oltiburchak tashqi, "
            r"$IJKL$ - kvadrat ichki chizilgan. ")
ICHMA_UCH = (r"Aylanaga $ABCDEF$ - muntazam oltiburchak tashqi, "
             r"$MNP$ - muntazam uchburchak ichki chizilgan. ")
BOYA = r"$S_{\text{bo'yalgan soha}}=?$"


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--3: aylanaga tashqi chizilgan oltiburchak
    q(1, r"$BC=7$; $CD=8$; $DE=9$; $EF=8$; $FA=7$; $AB=x=?$",
      urinma_kop(OLTI_B, "ABCDEF",
                 yorliqlar=((("B", "C"), "$7$"), (("C", "D"), "$8$"),
                            (("D", "E"), "$9$"), (("E", "F"), "$8$"),
                            (("F", "A"), "$7$"), (("A", "B"), "$x$"))))
    q(2, r"$BC=6$; $CD=8$; $DE=7$; $EF=8$; $FA=9$; $AB=x=?$",
      urinma_kop(OLTI_B, "ABCDEF",
                 yorliqlar=((("B", "C"), "$6$"), (("C", "D"), "$8$"),
                            (("D", "E"), "$7$"), (("E", "F"), "$8$"),
                            (("F", "A"), "$9$"), (("A", "B"), "$x$"))))
    q(3, r"$AB=8$; $BC=9$; $CD=10$; $DE=11$; $EF=10$; $FA=x=?$",
      urinma_kop(OLTI_B, "ABCDEF",
                 yorliqlar=((("A", "B"), "$8$"), (("B", "C"), "$9$"),
                            (("C", "D"), "$10$"), (("D", "E"), "$11$"),
                            (("E", "F"), "$10$"), (("F", "A"), "$x$"))))

    # 4--6: perimetr, radius va yuz
    q(4, r"$P_{ABCDE}=40$; $r=5$; $S_{ABCDE}=?$",
      urinma_kop(BESH_B, "ABCDE", lab_r="$5$"))
    q(5, r"$P_{ABCDE}=60$; $r=8$; $S_{ABCDE}=?$",
      urinma_kop(BESH_B, "ABCDE", lab_r="$8$"))
    q(6, r"$S_{ABCDE}=60$; $r=4$; $P_{ABCDE}=?$",
      urinma_kop(BESH_B, "ABCDE", lab_r="$4$"))

    # 7--12: muntazam ko'pburchakning ichki aylanasi
    q(7, BESH + r"$AB=6$; $r=?$",
      mun(5, "ABCDE", ichki=True, lab_tomon="$6$", tomon_juft=("A", "B"),
          tomon_sil=(0.0, -0.24), lab_r="$r$", r_tomon=("E", "A"),
          r_nomi="F", r_sil=(0.0, 0.18)))
    q(8, BESH + r"$BC=8$; $r=?$",
      mun(5, "ABCDE", ichki=True, lab_tomon="$8$", tomon_juft=("B", "C"),
          tomon_sil=(0.26, 0.0), lab_r="$r$", r_tomon=("E", "A"),
          r_nomi="F", r_sil=(0.0, 0.18)))
    q(9, OLTI + r"$CD=10$; $r=?$",
      mun(6, "ABCDEF", ichki=True, lab_tomon="$10$",
          tomon_juft=("C", "D"), tomon_sil=(0.26, 0.06), lab_r="$r$",
          r_tomon=("A", "B"), r_nomi="K", r_sil=(0.16, 0.0)))
    q(10, OLTI + r"$DE=12$; $r=?$",
      mun(6, "ABCDEF", ichki=True, lab_tomon="$12$",
          tomon_juft=("D", "E"), tomon_sil=(0.0, 0.24), lab_r="$r$",
          r_tomon=("A", "B"), r_nomi="K", r_sil=(0.16, 0.0)))
    q(11, SAKKIZ + r"$DE=12$; $r=?$",
      mun(8, "ABCDEFGH", ichki=True, lab_tomon="$12$",
          tomon_juft=("D", "E"), tomon_sil=(0.26, 0.06), lab_r="$r$",
          r_tomon=("H", "G"), r_nomi="J", r_sil=(0.0, 0.18)))
    q(12, SAKKIZ + r"$FG=15$; $r=?$",
      mun(8, "ABCDEFGH", ichki=True, lab_tomon="$15$",
          tomon_juft=("F", "G"), tomon_sil=(-0.22, 0.14), lab_r="$r$",
          r_tomon=("H", "G"), r_nomi="J", r_sil=(0.0, 0.18)))

    # 13--18: tashqi aylana radiusi
    q(13, BESH + r"$DC=10$; $R=?$",
      mun(5, "ABCDE", tashqi=True, lab_tomon="$10$",
          tomon_juft=("C", "D"), tomon_sil=(0.2, 0.16), lab_R="$R$",
          R_uchi="E", R_sil=(0.0, 0.18)))
    q(14, BESH + r"$AB=12$; $R=?$",
      mun(5, "ABCDE", tashqi=True, lab_tomon="$12$",
          tomon_juft=("A", "B"), tomon_sil=(0.0, -0.24), lab_R="$R$",
          R_uchi="E", R_sil=(0.0, 0.18)))
    q(15, OLTI + r"$DE=10$; $R=?$",
      mun(6, "ABCDEF", tashqi=True, lab_tomon="$10$",
          tomon_juft=("D", "E"), tomon_sil=(0.0, -0.22), lab_R="$R$",
          R_uchi="C"))
    q(16, OLTI + r"$AF=15$; $R=?$",
      mun(6, "ABCDEF", tashqi=True, lab_tomon="$15$",
          tomon_juft=("F", "A"), tomon_sil=(-0.24, -0.06), lab_R="$R$",
          R_uchi="C"))
    q(17, OLTI + r"$FD=8\sqrt3$; $R=?$",
      mun(6, "ABCDEF", tashqi=True, diag=("F", "D"),
          lab_diag=r"$8\sqrt3$", diag_sil=(0.0, 0.2), lab_R="$R$",
          R_uchi="B", R_sil=(0.16, 0.06)))
    q(18, OLTI + r"$FB=10\sqrt3$; $R=?$",
      mun(6, "ABCDEF", tashqi=True, diag=("F", "B"),
          lab_diag=r"$10\sqrt3$", diag_sil=(0.0, -0.2), lab_R="$R$",
          R_uchi="C"))

    # 19--27: radius orqali tomon va diagonal
    q(19, OLTI + r"$R=6$; $a=?$",
      mun(6, "ABCDEF", tashqi=True, lab_tomon="$a$",
          tomon_juft=("E", "F"), tomon_sil=(-0.24, 0.1), lab_R="$6$",
          R_uchi="C"))
    q(20, OLTI + r"$R=8$; $EC=a=?$",
      mun(6, "ABCDEF", tashqi=True, diag=("E", "C"), lab_diag="$a$",
          diag_sil=(0.1, 0.16), lab_R="$8$", R_uchi="A",
          R_sil=(-0.18, 0.0)))
    q(21, BESH + r"$R=5$; $a=?$",
      mun(5, "ABCDE", tashqi=True, lab_tomon="$a$",
          tomon_juft=("D", "E"), tomon_sil=(-0.2, 0.16), lab_R="$5$",
          R_uchi="C"))
    q(22, BESH + r"$R=4$; $EB=a=?$",
      mun(5, "ABCDE", tashqi=True, diag=("E", "B"), lab_diag="$a$",
          diag_sil=(-0.1, -0.18), lab_R="$4$", R_uchi="C"))
    q(23, SAKKIZ + r"$a=8$; $R=?$",
      mun(8, "ABCDEFGH", tashqi=True, lab_tomon="$8$",
          tomon_juft=("F", "E"), tomon_sil=(0.0, 0.22), lab_R="$R$",
          R_uchi="C", R_sil=(0.0, -0.18)))
    q(24, SAKKIZ + r"$a=10$; $R=?$",
      mun(8, "ABCDEFGH", tashqi=True, lab_tomon="$10$",
          tomon_juft=("G", "H"), tomon_sil=(-0.24, 0.0), lab_R="$R$",
          R_uchi="C", R_sil=(0.0, -0.18)))
    q(25, SAKKIZ + r"$R=10$; $a=?$",
      mun(8, "ABCDEFGH", tashqi=True, lab_tomon="$a$",
          tomon_juft=("A", "B"), tomon_sil=(0.0, -0.22), lab_R="$10$",
          R_uchi="C", R_sil=(0.0, -0.18)))
    q(26, SAKKIZ + r"$R=12$; $a=?$",
      mun(8, "ABCDEFGH", tashqi=True, diag=("G", "E"), lab_diag="$a$",
          diag_sil=(0.0, -0.2), lab_R="$12$", R_uchi="C",
          R_sil=(0.0, -0.18)))
    q(27, SAKKIZ + r"$R=15$; $a=?$",
      mun(8, "ABCDEFGH", tashqi=True, diag=("G", "D"), lab_diag="$a$",
          diag_sil=(0.0, 0.2), lab_R="$15$", R_uchi="B",
          R_sil=(0.16, 0.0)))

    # 28--30: beshburchak va oltiburchak
    q(28, ICHMA + r"$BC=18$; $a=?$",
      ikki_kop(5, "ABCDE", 6, "FHJKLM", lab_t="$18$",
               t_juft=("B", "C"), lab_i="$a$", i_juft=("M", "L"),
               i_sil=(-0.16, 0.14)))
    q(29, ICHMA + r"$LK=20$; $a=?$",
      ikki_kop(5, "ABCDE", 6, "FHJKLM", lab_t="$a$",
               t_juft=("A", "B"), t_sil=(0.0, -0.24), lab_i="$20$",
               i_juft=("L", "K"), i_sil=(0.0, -0.2)))
    q(30, ICHMA + r"$OJ=R=12$; $b=?$; $a=?$",
      ikki_kop(5, "ABCDE", 6, "FHJKLM", lab_t="$a$",
               t_juft=("A", "B"), t_sil=(0.0, -0.24), lab_i="$b$",
               i_juft=("M", "L"), i_sil=(-0.16, 0.14), lab_R="$12$",
               R_uchi="J", R_sil=(0.0, 0.18)))

    # 31--33: oltiburchak va kvadrat
    q(31, ICHMA_KV + r"$DC=12$; $a=?$",
      ikki_kop(6, "ABCDEF", 4, "IJKL", tik=True, lab_t="$12$",
               t_juft=("D", "C"), lab_i="$a$", i_juft=("L", "I"),
               i_sil=(-0.18, 0.0)))
    q(32, ICHMA_KV + r"$LK=16$; $a=?$",
      ikki_kop(6, "ABCDEF", 4, "IJKL", tik=True, lab_t="$a$",
               t_juft=("A", "B"), t_sil=(0.0, -0.24), lab_i="$16$",
               i_juft=("L", "K"), i_sil=(0.0, -0.2)))
    q(33, ICHMA_KV + r"$OJ=16$; $a+b=?$",
      ikki_kop(6, "ABCDEF", 4, "IJKL", tik=True, lab_t="$a$",
               t_juft=("A", "B"), t_sil=(0.0, -0.24), lab_i="$b$",
               i_juft=("L", "K"), i_sil=(0.0, -0.2), lab_R="$16$",
               R_uchi="J", R_sil=(0.14, 0.12)))

    # 34--36: oltiburchak va muntazam uchburchak
    q(34, ICHMA_UCH + r"$DC=10$; $a=?$",
      ikki_kop(6, "ABCDEF", 3, "MNP", boshlanish_i=355.0, lab_t="$10$",
               t_juft=("D", "C"), lab_i="$a$", i_juft=("N", "P"),
               i_sil=(-0.2, 0.0)))
    q(35, ICHMA_UCH + r"$MP=9$; $a=?$",
      ikki_kop(6, "ABCDEF", 3, "MNP", boshlanish_i=355.0, lab_t="$a$",
               t_juft=("B", "C"), t_sil=(0.24, -0.1), lab_i="$9$",
               i_juft=("P", "M"), i_sil=(0.0, -0.2)))
    q(36, ICHMA_UCH + r"$ON=8$; $a\cdot b=?$",
      ikki_kop(6, "ABCDEF", 3, "MNP", boshlanish_i=355.0, lab_t="$a$",
               t_juft=("E", "D"), t_sil=(0.0, 0.22), lab_i="$b$",
               i_juft=("P", "M"), i_sil=(0.0, -0.2), lab_R="$8$",
               R_uchi="N", R_sil=(-0.16, 0.06)))

    # 37: muntazam oltiburchak yuzi
    q(37, OLTI + r"$OC=10$; $S_{ABCDEF}=?$",
      mun(6, "ABCDEF", tashqi=True, lab_R="$10$", R_uchi="C"))

    # 38--40: halqa yuzi
    q(38, OLTI + r"$a=ED=20$; " + BOYA,
      mun(6, "ABCDEF", halqa=True, lab_tomon="$20$",
          tomon_juft=("E", "D"), tomon_sil=(0.0, -0.2)))
    q(39, OLTI + r"$a=DC=15$; " + BOYA,
      mun(6, "ABCDEF", halqa=True, lab_tomon="$15$",
          tomon_juft=("D", "C"), tomon_sil=(0.24, 0.06)))
    q(40, BESH + r"$a=AB=10$; " + BOYA,
      mun(5, "ABCDE", halqa=True, lab_tomon="$10$",
          tomon_juft=("A", "B"), tomon_sil=(0.0, -0.22)))

    # 41--61: chizmasiz
    q(41, r"Muntazam oltiburchakning tomoni 9 ga teng. Unga tashqi "
      r"chizilgan aylananing radiusini toping.")
    q(42, r"Muntazam oltiburchakning kichik diagonali uzunligi "
      r"$12\sqrt3$ ga teng bo'lsa, unga tashqi chizilgan aylananing "
      r"radiusini toping.")
    q(43, r"Muntazam oltiburchakning katta diagonali uzunligi 36 ga "
      r"teng. Bu oltiburchakka ichki chizilgan aylananing radiusini "
      r"toping.")
    q(44, r"Muntazam beshburchakning tomoni $8\sin 36^{\circ}$ ga "
      r"teng. Unga tashqi chizilgan aylananing radiusini toping.")
    q(45, r"Muntazam sakkizburchakka tashqi chizilgan aylananing "
      r"radiusi 4 ga teng. Muntazam sakkizburchakning yuzini toping.")
    q(46, r"Tomonining uzunligi $2\sqrt{2-\sqrt2}$ ga teng muntazam "
      r"sakkizburchakka tashqi chizilgan doiraning yuzini toping.")
    q(47, r"Muntazam oltiburchakning yuzi $24\sqrt3$ ga teng. Bu "
      r"oltiburchakka ichki chizilgan aylananing radiusini toping.")
    q(48, r"Muntazam o'nikkiburchakka ichki chizilgan aylana radiusi "
      r"$4+2\sqrt3$ ga teng. O'nikkiburchakning tomonini toping.")
    q(49, r"Ixtiyoriy muntazam ko'pburchak uchun "
      r"$\dfrac{(R-r)(R+r)}{a^{2}}$ ifodaning qiymatini toping.")
    q(50, r"Yuzi 16 ga teng bo'lgan muntazam qirqburchakka ichki "
      r"chizilgan doiraning yuzi $4\pi$ ga teng. Qirqburchak "
      r"perimetrini toping.")
    q(51, r"Muntazam sakkizburchakning parallel tomonlari orasidagi "
      r"masofa 14 ga teng. Unga ichki chizilgan aylana radiusini "
      r"toping.")
    q(52, r"Muntazam qirqburchakka ichki chizilgan va tashqi chizilgan "
      r"aylanalar orasidagi halqa yuzi $9\pi$ ga teng. Qirqburchak "
      r"perimetrini toping.")
    q(53, r"Muntazam oltiburchakning tomoni 6 ga teng. Bu "
      r"oltiburchakka ichki aylana chizilgan. Aylanaga ichki chizilgan "
      r"kvadratning tomonini toping.")
    q(54, r"Muntazam o'nikkiburchakka tashqi chizilgan aylananing "
      r"radiusi 8 ga teng bo'lsa, uning yuzini toping.")
    q(55, r"Tomonlarining uzunliklari 2, 3, 4 va 5 ga teng bo'lgan "
      r"to'rtburchakka ichki va tashqi aylana chizish mumkin. "
      r"Uzunliklari 2 va 4 bo'lgan tomonlar orasidagi burchakning "
      r"kosinusini toping.")
    q(56, r"Muntazam o'nburchakning ichida olingan qandaydir nuqtadan "
      r"uning tomonlarigacha bo'lgan masofalar yig'indisi 120 ga teng. "
      r"Bu muntazam o'nburchakka ichki chizilgan aylana radiusini "
      r"toping.")
    q(57, r"Muntazam $A_{1}A_{2}\ldots A_{20}$ yigirmaburchak berilgan. "
      r"$\angle A_{1}A_{9}A_{12}$ ni toping.")
    q(58, r"Muntazam $A_{1}A_{2}\ldots A_{40}$ qirqburchak berilgan. "
      r"Qirqburchakning $A_{1}A_{4}$ va $A_{2}A_{7}$ diagonallari "
      r"orasidagi o'tkir burchakni toping.")
    q(59, r"Ketma-ket tomonlarining uzunliklari $6,7,8,9,10$ bo'lgan "
      r"oltiburchakka radiusi 1,5 ga teng aylana ichki chizilgan "
      r"bo'lsa, oltiburchakning yuzini toping.")
    q(60, r"Tomonlarining uzunliklari ketma-ket ravishda 3, 5, 7, 7, 4 "
      r"bo'lgan beshburchakka aylana ichki chizilgan. Uzunligi 5 ga "
      r"teng tomon aylana urinish nuqtasi orqali qanday uzunlikdagi "
      r"kesmalarga ajraladi?")
    q(61, r"Tomonlarining uzunliklari ketma-ket ravishda $3;4;9;11$ va "
      r"13 ga teng bo'lgan qavariq beshburchakka ichki aylana chizish "
      r"mumkinmi?")
    return m


# Kitobning javob kaliti (331-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    "$7$", "$6$", "$8$", "$100$", "$240$", "$30$",
    r"$3\,\mathrm{tg}\,54^{\circ}$", r"$4\,\mathrm{tg}\,54^{\circ}$",
    r"$5\sqrt3$", r"$6\sqrt3$", r"$6(\sqrt2+1)$",
    r"$\frac{15(\sqrt2+1)}{2}$", r"$\frac{5}{\sin 36^{\circ}}$",
    r"$\frac{6}{\sin 36^{\circ}}$", "$10$", "$15$", "$8$", "$10$",
    "$6$", r"$8\sqrt3$", r"$10\sin 36^{\circ}$", r"$8\sin 72^{\circ}$",
    r"$4\sqrt{4+2\sqrt2}$", r"$5\sqrt{4+2\sqrt2}$",
    r"$10\sqrt{2-\sqrt2}$", r"$12\sqrt2$", r"$15\sqrt{2+\sqrt2}$",
    r"$9\,\mathrm{ctg}\,36^{\circ}$", r"$40\,\mathrm{tg}\,36^{\circ}$",
    r"$a=24\,\mathrm{tg}\,36^{\circ}$; $b=12$", r"$6\sqrt6$",
    r"$\frac{16\sqrt6}{3}$", r"$\frac{16(\sqrt6+2)}{\sqrt3}$", "$15$",
    "$6$", "$128$", r"$150\sqrt3$", r"$100\pi$", r"$\frac{225\pi}{4}$",
    r"$25\pi$", "$9$", "$12$", r"$9\sqrt3$", "$4$", r"$32\sqrt2$",
    r"$4\pi$", r"$2\sqrt3$", "$4$", r"$\frac{1}{4}$", "$16$", "$7$",
    "$240$", r"$3\sqrt6$", "$192$", r"$-\frac{7}{23}$", "$12$",
    r"$81^{\circ}$", r"$18^{\circ}$", "$36$", "1 va 2", "yo'q",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 25-MAVZU
%%  "Ko'pburchak va aylana" (322–331-betlar, 61 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob25_asl.py
%%
%%  56--61-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 41--61 chizmasiz, faqat matn bilan berilgan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_25-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 25.\ KO'PBURCHAK VA AYLANA}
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
{\color{brand}\naz\Large\textbf{25.\ Ko'pburchak va aylana}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 322--331-betlar\ \ ·\ \ 61 masala}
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
        if no == 56:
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
