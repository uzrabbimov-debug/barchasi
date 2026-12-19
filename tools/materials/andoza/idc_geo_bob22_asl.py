# -*- coding: utf-8 -*-
"""IDC «Geometriya» 22-bob — "Uchburchakka tashqi chizilgan aylana".

Kitobning 284--296-betlari (83 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Bu bobning deyarli hamma chizmasi bir xil qurilmadan iborat --
aylana va unga ichki chizilgan uchburchak. Shuning uchun bitta
moslashuvchan `tashqi()` funksiyasi ishlatiladi: uchlar aylanadagi
burchak bo'yicha qo'yiladi, qolgani (markazga kesmalar, burchak
belgilari, tomon yorliqlari, perpendikulyar asosi) parametr.

Yasash:  python tools/materials/andoza/idc_geo_bob22_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_22-mavzu_asl.tex"
JAMI = 83
RAD = 2.05                       # chizmadagi aylana radiusi (sm)


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


def nuq(burchak, r=RAD):
    a = math.radians(burchak)
    return (r * math.cos(a), r * math.sin(a))


def birlik(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def asos(P, A, B):
    """P dan AB to'g'ri chizig'iga tushirilgan perpendikulyar asosi."""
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


def burchak_belgisi(V, P, Q, matn, radius=0.42, lab_masofa=0.28):
    """V uchidagi burchak sektori va uning yorlig'i."""
    a1 = math.degrees(math.atan2(P[1] - V[1], P[0] - V[0]))
    a2 = math.degrees(math.atan2(Q[1] - V[1], Q[0] - V[0]))
    if (a2 - a1) % 360 > 180:
        a1, a2 = a2, a1
    s = [r"\fill[boya] %s -- ++(%s:%s) arc[start angle=%s, end angle=%s,"
         r" radius=%s] -- cycle;"
         % (k(V), round(a1, 2), radius, round(a1, 2),
            round(a1 + (a2 - a1) % 360, 2), radius)]
    orta_burchak = math.radians(a1 + ((a2 - a1) % 360) / 2.0)
    s.append(yorliq(V, round((radius + lab_masofa) * math.cos(orta_burchak), 3),
                    round((radius + lab_masofa) * math.sin(orta_burchak), 3), matn))
    return s


def tburchak(P, Q, S, o=0.15) -> str:
    return (r"\fill[usulbg,draw=kul,line width=0.25pt] ($%s!%scm!%s$) -- "
            r"($($%s!%scm!%s$)+($%s!%scm!%s$)-%s$) -- ($%s!%scm!%s$) -- cycle;"
            % (k(P), o, k(Q), k(P), o, k(Q), k(P), o, k(S), k(P),
               k(P), o, k(S)))


def tashqi(burchaklar=(200.0, 78.0, 340.0), miqyos=1.0,
           markazga=(), burchak=(), markaziy=None, tomon=(), kesma=(),
           perp=None, togri=None, r_yorliq=None, o_belgi=True,
           balandlik=None, teng=(),
           nomlar=("A", "B", "C"), qosh=()):
    """Aylana va unga ichki chizilgan uchburchak chizmasi.

    burchaklar -- A, B, C uchlarining aylanadagi o'rni (gradus);
    markazga   -- O bilan tutashtiriladigan uchlar nomlari;
    burchak    -- ((uch, yorliq), ...) uchdagi burchak belgisi;
    markaziy   -- (uch1, uch2, yorliq) -- O dagi markaziy burchak;
    tomon      -- (("AB", yorliq, siljish), ...) tomon uzunligi;
    kesma      -- ((P nomi, Q nomi, yorliq), ...) qo'shimcha kesma;
    perp       -- ("AC", yorliq) -- O dan tomonga perpendikulyar (asosi D);
    togri      -- to'g'ri burchak belgisi qo'yiladigan uch nomi;
    balandlik  -- (uch, tomon, yorliq) -- uchdan tomonga balandlik;
    teng       -- ((P, Q), ...) kesmalarga teng belgisi;
    r_yorliq   -- O dan qaysi uchga radius chizilishi (nom, yorliq).
    """
    P = {nomlar[i]: nuq(burchaklar[i], RAD * miqyos) for i in range(3)}
    O = (0.0, 0.0)
    A, B, C = P[nomlar[0]], P[nomlar[1]], P[nomlar[2]]
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(RAD * miqyos, 3)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C))]
    for nom in markazga:
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(P[nom])))
    if r_yorliq:
        nom, lab = r_yorliq
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(P[nom])))
        t.append(orta(O, P[nom], 0.0, 0.24, lab))
    for uch, lab in burchak:
        qolgan = [x for x in nomlar if x != uch]
        t += burchak_belgisi(P[uch], P[qolgan[0]], P[qolgan[1]], lab)
    if markaziy:
        u1, u2, lab = markaziy
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(P[u1])))
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(P[u2])))
        t += burchak_belgisi(O, P[u1], P[u2], lab, 0.34, 0.1)
    for nom, lab, sil in tomon:
        Q1, Q2 = P[nom[0]], P[nom[1]]
        t.append(orta(Q1, Q2, sil[0], sil[1], lab))
    for p1, p2, lab in kesma:
        X1 = O if p1 == "O" else P[p1]
        X2 = O if p2 == "O" else P[p2]
        t.append(r"\draw[chiz] %s -- %s;" % (k(X1), k(X2)))
        t.append(orta(X1, X2, 0.2, 0.0, lab))
    if perp:
        nom, lab = perp
        Q1, Q2 = P[nom[0]], P[nom[1]]
        D = asos(O, Q1, Q2)
        t.append(r"\draw[chiz] %s -- %s;" % (k(O), k(D)))
        t.append(tburchak(D, O, Q2, 0.13))
        t.append(orta(O, D, 0.18, 0.0, lab))
        t.append(yorliq(D, 0.24, -0.12, "$D$"))
    if balandlik:
        uch, tomon_nomi, lab = balandlik
        Q1, Q2 = P[tomon_nomi[0]], P[tomon_nomi[1]]
        D = asos(P[uch], Q1, Q2)
        t.append(r"\draw[chiz] %s -- %s;" % (k(P[uch]), k(D)))
        t.append(tburchak(D, P[uch], Q2, 0.13))
        if lab:
            t.append(orta(P[uch], D, 0.18, 0.0, lab))
        t.append(yorliq(D, 0.06, -0.24, "$D$"))
    for p1, p2 in teng:
        X1, X2 = P[p1], P[p2]
        M = ((X1[0] + X2[0]) / 2.0, (X1[1] + X2[1]) / 2.0)
        d = birlik((X2[0] - X1[0], X2[1] - X1[1]))
        t.append(r"\draw[chiz] ($%s+(%s,%s)$) -- ($%s+(%s,%s)$);"
                 % (k(M), round(-0.09 * d[1], 3), round(0.09 * d[0], 3),
                    k(M), round(0.09 * d[1], 3), round(-0.09 * d[0], 3)))
    if togri:
        qolgan = [x for x in nomlar if x != togri]
        t.append(tburchak(P[togri], P[qolgan[0]], P[qolgan[1]], 0.17))
    if o_belgi:
        t += [r"\nuqta{%s}" % k(O), yorliq(O, 0.05, 0.24, "$O$")]
    for nom in nomlar:
        t.append(tashqariga(P[nom], O, "$%s$" % nom))
    t += list(qosh)
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── 55--57: balandliklar va BEHD to'rtburchak ──────────────────
def orto(lab_ac, lab_burchak, nom1="E", nom2="D", gr_a=70.0, gr_c=50.0):
    """A, B, C uchburchak; A va C dan balandliklar, H -- kesishish.

    B, birinchi asos, H va ikkinchi asos bitta aylanada yotadi
    (BH -- shu aylananing diametri).
    """
    A, C = (0.0, 0.0), (4.6, 0.0)
    ta, tc = math.radians(gr_a), math.radians(gr_c)
    B = kesish(A, (math.cos(ta), math.sin(ta)),
               C, (-math.cos(tc), math.sin(tc)))
    E = asos(C, A, B)            # C dan AB ga
    D = asos(A, B, C)            # A dan BC ga
    H = kesish(A, (D[0] - A[0], D[1] - A[1]),
               C, (E[0] - C[0], E[1] - C[1]))
    M = ((B[0] + H[0]) / 2.0, (B[1] + H[1]) / 2.0)
    r = math.hypot(B[0] - M[0], B[1] - M[1])
    t = [r"\begin{tikzpicture}[scale=0.95]",
         r"\draw[chiz] %s circle (%s);" % (k(M), round(r, 3)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(A), k(D)),
         r"\draw[chiz] %s -- %s;" % (k(C), k(E)),
         tburchak(D, A, B, 0.13), tburchak(E, C, A, 0.13),
         r"\nuqta{%s}" % k(H),
         orta(A, C, 0.0, -0.28, lab_ac)]
    t += burchak_belgisi(B, A, C, lab_burchak, 0.38)
    t += [yorliq(A, -0.24, -0.16, "$A$"), yorliq(B, 0.0, 0.26, "$B$"),
          yorliq(C, 0.24, -0.16, "$C$"),
          yorliq(D, 0.24, 0.06, "$%s$" % nom2),
          yorliq(E, -0.24, 0.02, "$%s$" % nom1),
          yorliq(H, 0.02, -0.24, "$H$"), r"\end{tikzpicture}"]
    return "\n".join(t)


def kesish(P, u, Q, v):
    d = u[0] * v[1] - u[1] * v[0]
    s = ((Q[0] - P[0]) * v[1] - (Q[1] - P[1]) * v[0]) / d
    return (P[0] + s * u[0], P[1] + s * u[1])


def ichki_markaz(A, B, C):
    a = math.hypot(C[0] - B[0], C[1] - B[1])
    b = math.hypot(C[0] - A[0], C[1] - A[1])
    c = math.hypot(B[0] - A[0], B[1] - A[1])
    p = a + b + c
    I = ((a * A[0] + b * B[0] + c * C[0]) / p,
         (a * A[1] + b * B[1] + c * C[1]) / p)
    yuz = abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2
    return I, yuz / (p / 2)


def tashqi_markaz(A, B, C):
    d = 2.0 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1])
               + C[0] * (A[1] - B[1]))
    ux = ((A[0] ** 2 + A[1] ** 2) * (B[1] - C[1])
          + (B[0] ** 2 + B[1] ** 2) * (C[1] - A[1])
          + (C[0] ** 2 + C[1] ** 2) * (A[1] - B[1])) / d
    uy = ((A[0] ** 2 + A[1] ** 2) * (C[0] - B[0])
          + (B[0] ** 2 + B[1] ** 2) * (A[0] - C[0])
          + (C[0] ** 2 + C[1] ** 2) * (B[0] - A[0])) / d
    O = (ux, uy)
    return O, math.hypot(A[0] - ux, A[1] - uy)


# ── 58--60: to'g'ri burchakli uchburchakda I va O ──────────────
def ikki_markaz_togri(katet1, katet2, lab1, lab2, lab_x="$x$"):
    # Miqyos tashqi aylana radiusi bo'yicha tanlanadi -- shunda har
    # xil katetli chizmalar bir xil kattalikda chiqadi.
    C, A, B = (0.0, 0.0), (0.0, katet1), (katet2, 0.0)
    _, R0 = tashqi_markaz(A, B, C)
    s = 1.95 / R0
    A, B = (0.0, katet1 * s), (katet2 * s, 0.0)
    I, r = ichki_markaz(A, B, C)
    O, R = tashqi_markaz(A, B, C)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(O)),
         tburchak(C, A, B, 0.16),
         r"\nuqta{%s}" % k(I), r"\nuqta{%s}" % k(O),
         orta(I, O, 0.2, 0.06, lab_x),
         orta(A, C, -0.28, 0.0, lab1), orta(C, B, 0.0, -0.26, lab2),
         yorliq(A, -0.08, 0.26, "$A$"), yorliq(B, 0.24, 0.02, "$B$"),
         yorliq(C, -0.24, -0.16, "$C$"),
         yorliq(I, -0.24, -0.06, "$I$"), yorliq(O, 0.2, 0.14, "$O$"),
         r"\end{tikzpicture}"]
    return "\n".join(t)


# ── 61--63: teng yonli uchburchakda I va O ────────────────────
def ikki_markaz_teng(asos_uz, yon, lab_yon, lab_asos=None, lab_x="$x$"):
    h = math.sqrt(max(yon * yon - (asos_uz / 2.0) ** 2, 0.25))
    _, R0 = tashqi_markaz((0.0, 0.0), (asos_uz, 0.0), (asos_uz / 2.0, h))
    s = 1.95 / R0
    A, B = (0.0, 0.0), (asos_uz * s, 0.0)
    C = (asos_uz * s / 2.0, h * s)
    I, r = ichki_markaz(A, B, C)
    O, R = tashqi_markaz(A, B, C)
    t = [r"\begin{tikzpicture}[scale=1.0]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s circle (%s);" % (k(I), round(r, 3)),
         r"\draw[chiz] %s -- %s;" % (k(I), k(O)),
         r"\nuqta{%s}" % k(I), r"\nuqta{%s}" % k(O),
         orta(I, O, -0.18, 0.0, lab_x),
         orta(A, C, -0.28, 0.04, lab_yon), orta(C, B, 0.28, 0.04, lab_yon),
         yorliq(A, -0.26, -0.06, "$A$"), yorliq(B, 0.26, -0.06, "$B$"),
         yorliq(C, 0.0, 0.26, "$C$"),
         yorliq(I, 0.18, 0.1, "$I$"), yorliq(O, 0.18, -0.12, "$O$")]
    if lab_asos:
        t.append(orta(A, B, 0.0, -0.28, lab_asos))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


# ── masalalar (kitob tartibida) ────────────────────────────────
TASHQI_M = r"$O$ - uchburchakka tashqi chizilgan aylana markazi; "
TASHQI_Q = r"$O$ - tashqi chizilgan aylana markazi; "
R_RAD = r"$R$ - tashqi chizilgan aylana radiusi; "
TOGRI = r"$ABC$ - to'g'ri burchakli uchburchak; "
MUNT = r"$ABC$ - muntazam uchburchak; "
IO = (r"$I$ - ichki chizilgan aylana markazi; "
      r"$O$ - tashqi chizilgan aylana markazi; ")

# Uchlarning aylanadagi o'rni (gradus) -- kitobdagi chizmalarga mos.
YUQ = (200.0, 78.0, 340.0)          # A chapda, B tepada, C o'ngda
KENG = (192.0, 108.0, 352.0)        # A chapda, C o'ngda, B tepada-chapda
VATAR = (213.0, 97.0, 327.0)        # AC -- markazdan uzoqdagi vatar (13--18)


def masalalar():
    m = []

    def q(no, matn, chizma=None):
        m.append((no, matn, chizma))

    # 1--3: ichki va markaziy burchak
    for no, gr in ((1, 55), (2, 75), (3, 50)):
        q(no, TASHQI_M + r"$\angle ABC=%d^{\circ}$; $\angle AOC=x=?$" % gr,
          tashqi(YUQ, burchak=(("B", "$%d^{\\circ}$" % gr),),
                 markaziy=("A", "C", "$x$")))

    # 4--6: ∠BAC berilgan, ∠OBC topiladi
    for no, gr in ((4, 42), (5, 72), (6, 48)):
        q(no, TASHQI_M + r"$\angle BAC=%d^{\circ}$; $\angle OBC=x=?$" % gr,
          tashqi(YUQ, burchak=(("A", "$%d^{\\circ}$" % gr),),
                 kesma=(("O", "B", ""),),
                 qosh=burchak_belgisi(nuq(YUQ[1]), (0.0, 0.0),
                                      nuq(YUQ[2]), "$x$", 0.36)))

    # 7--9: ∠OBC berilgan, ∠BAC topiladi
    for no, gr in ((7, 50), (8, 65), (9, 56)):
        q(no, TASHQI_M + r"$\angle OBC=%d^{\circ}$; $\angle BAC=x=?$" % gr,
          tashqi(YUQ, burchak=(("A", "$x$"),),
                 kesma=(("O", "B", ""),),
                 qosh=burchak_belgisi(nuq(YUQ[1]), (0.0, 0.0),
                                      nuq(YUQ[2]),
                                      "$%d^{\\circ}$" % gr, 0.36)))

    # 10--12: H -- balandliklar kesishish nuqtasi
    for no, ga, gc in ((10, 70, 50), (11, 72, 40), (12, 65, 50)):
        q(no, TASHQI_Q + r"$H$ - balandliklar kesishgan nuqta; $x=?$",
          orto_ho(ga, gc))

    # 13--15: OD ⊥ AC, AC topiladi
    for no, od, bo in ((13, 5, 13), (14, 6, 10), (15, 12, 20)):
        q(no, TASHQI_Q + r"$OD\perp AC$; $OD=%d$; $BO=%d$; $AC=x=?$"
          % (od, bo),
          tashqi(VATAR, perp=("AC", "$%d$" % od),
                 kesma=(("O", "B", "$%d$" % bo),),
                 tomon=(("AC", "$x$", (0.0, -0.45)),)))

    # 16--18: OD ⊥ AC, BO topiladi
    for no, od, ac in ((16, 8, 30), (17, 10, 48), (18, 12, 32)):
        q(no, TASHQI_Q + r"$OD\perp AC$; $OD=%d$; $AC=%d$; $BO=x=?$"
          % (od, ac),
          tashqi(VATAR, perp=("AC", "$%d$" % od),
                 kesma=(("O", "B", "$x$"),),
                 tomon=(("AC", "$%d$" % ac, (0.0, -0.45)),)))

    # 19--21: sinuslar teoremasi
    for no, ac, gr in ((19, r"6\sqrt3", 60), (20, "8", 30),
                       (21, r"12\sqrt2", 45)):
        q(no, R_RAD + r"$AC=%s$; $\angle ABC=%d^{\circ}$; $R=?$" % (ac, gr),
          tashqi(YUQ, burchak=(("B", "$%d^{\\circ}$" % gr),),
                 tomon=(("AC", "$%s$" % ac, (0.0, -0.3)),),
                 r_yorliq=("A", "$R$")))

    # 22--26: muntazam uchburchak
    for no, tom in ((22, 12), (23, 18)):
        q(no, R_RAD + r"$ABC$ - muntazam uchburchak; $R=?$",
          tashqi((210.0, 90.0, 330.0), nomlar=("A", "C", "B"),
                 tomon=(("AC", "$%d$" % tom, (-0.32, 0.04)),
                        ("CB", "$%d$" % tom, (0.32, 0.04)),
                        ("AB", "$%d$" % tom, (0.0, -0.3))),
                 r_yorliq=("A", "$R$")))
    for no, cd in ((24, 24), (25, 15)):
        q(no, R_RAD + r"$ABC$ - muntazam uchburchak; $CD=%d$; $R=?$" % cd,
          tashqi((210.0, 90.0, 330.0), nomlar=("A", "C", "B"),
                 balandlik=("C", "AB", "$%d$" % cd),
                 r_yorliq=("A", "$R$")))
    q(26, r"$ABC$ - muntazam uchburchak; $CD$ - mediana; $CD=12$; $R=?$",
      tashqi((210.0, 90.0, 330.0), nomlar=("A", "C", "B"),
             balandlik=("C", "AB", "$12$"), teng=(("A", "B"),),
             r_yorliq=("A", "$R$")))

    # 27--29: gipotenuza -- diametr
    for no, ac, bc in ((27, 12, 16), (28, 10, 24), (29, 18, 24)):
        q(no, TOGRI + r"$AC=%d$; $BC=%d$; $R=?$" % (ac, bc),
          tashqi((0.0, 105.0, 180.0), nomlar=("A", "B", "C"),
                 togri="C", o_belgi=False,
                 tomon=(("AC", "$%d$" % ac, (0.0, -0.3)),
                        ("BC", "$%d$" % bc, (-0.32, 0.0)))))

    # 30--33: gipotenuzaga tushirilgan balandlik
    for no, cd, ad, nomi in ((30, 12, 9, "AD"), (31, 9, 3, "AD"),
                             (32, 8, 2, "AD"), (33, 8, 4, "BD")):
        q(no, TOGRI + r"$CD=%d$; $%s=%d$; $R=?$" % (cd, nomi, ad),
          tashqi((0.0, 105.0, 180.0), nomlar=("A", "B", "C"),
                 togri="C", o_belgi=False,
                 balandlik=("C", "AB", "$%d$" % cd),
                 qosh=(asos_yorliq((0.0, 105.0, 180.0),
                                   ("A", "B", "C"), "C", "AB",
                                   nomi[0], "$%d$" % ad),)))

    # 34--36: teng yonli uchburchak
    for no, yon, asos_uz in ((34, 10, 12), (35, 10, 16), (36, 17, 30)):
        q(no, r"$ABC$ - teng yonli uchburchak; $AC=BC=%d$; $AB=%d$; $R=?$"
          % (yon, asos_uz),
          tashqi((210.0, 90.0, 330.0), nomlar=("A", "C", "B"),
                 tomon=(("AC", "$%d$" % yon, (-0.32, 0.04)),
                        ("CB", "$%d$" % yon, (0.32, 0.04)),
                        ("AB", "$%d$" % asos_uz, (0.0, -0.3))),
                 r_yorliq=("A", "$R$")))

    # 37--39: uch tomoni berilgan
    for no, ab, bc, ac in ((37, 7, 6, 5), (38, 9, 8, 7), (39, 14, 15, 13)):
        q(no, r"$AB=%d$; $BC=%d$; $AC=%d$; $R=?$" % (ab, bc, ac),
          tashqi((210.0, 95.0, 335.0), nomlar=("A", "C", "B"),
                 tomon=(("AC", "$%d$" % ac, (-0.32, 0.04)),
                        ("CB", "$%d$" % bc, (0.32, 0.04)),
                        ("AB", "$%d$" % ab, (0.0, -0.3))),
                 r_yorliq=("A", "$R$")))

    # 40--42: balandlik orqali radius
    for no, ac, bc, cd in ((40, 6, 8, 4), (41, 9, 10, 6), (42, 8, 10, 5)):
        q(no, r"$AC=%d$; $BC=%d$; $CD=%d$; $R=?$" % (ac, bc, cd),
          tashqi(KENG, nomlar=("A", "C", "B"),
                 balandlik=("C", "AB", "$%d$" % cd),
                 tomon=(("AC", "$%d$" % ac, (-0.3, 0.02)),
                        ("CB", "$%d$" % bc, (0.3, 0.06))),
                 r_yorliq=("A", "$R$")))

    # 43--45: radius berilgan, tomon topiladi
    for no, ac, cd, r_uz, r_nomi in (
            (43, "8", "4", "12", "AO"), (44, "10", r"5\sqrt3", "8", "BO"),
            (45, "12", r"6\sqrt3", "10", "BO")):
        q(no, TASHQI_Q + r"$AC=%s$; $CD=%s$; $%s=%s$; $BC=x=?$"
          % (ac, cd, r_nomi, r_uz),
          tashqi(KENG, nomlar=("A", "C", "B"),
                 balandlik=("C", "AB", "$%s$" % cd),
                 tomon=(("AC", "$%s$" % ac, (-0.3, 0.02)),
                        ("CB", "$x$", (0.3, 0.06))),
                 kesma=(("O", "A" if r_nomi == "AO" else "B",
                         "$%s$" % r_uz),)))

    # 46--48: 30 gradusli to'g'ri burchakli uchburchak
    for no, ac in ((46, r"4\sqrt3"), (47, r"6\sqrt3"), (48, r"8\sqrt3")):
        q(no, TOGRI + r"$\angle BAC=30^{\circ}$; $AC=%s$; $R=?$" % ac,
          tashqi((180.0, 0.0, 70.0), nomlar=("A", "B", "C"),
                 togri="C", o_belgi=False,
                 burchak=(("A", r"$30^{\circ}$"),),
                 tomon=(("AC", "$%s$" % ac, (0.0, 0.28)),)))

    # 49--50: ikki burchak va radius orqali yuz
    for no, bo in ((49, 6), (50, 8)):
        q(no, r"$\angle BAC=45^{\circ}$; $\angle BCA=60^{\circ}$; "
          r"$BO=%d$; $S(ABC)=?$" % bo,
          tashqi((200.0, 340.0, 75.0), nomlar=("A", "B", "C"),
                 burchak=(("A", r"$45^{\circ}$"), ("C", r"$60^{\circ}$")),
                 kesma=(("O", "B", "$%d$" % bo),)))

    q(51, r"$AC=BC$; $\angle ACB=30^{\circ}$; $AO=8$; $S(ABC)=?$",
      tashqi((240.0, 300.0, 90.0), nomlar=("A", "B", "C"),
             burchak=(("C", r"$30^{\circ}$"),),
             kesma=(("O", "A", "$8$"),), teng=(("A", "C"), ("C", "B"))))

    # 52--54: umumiy R va alfa
    q(52, r"Tashqi chizilgan aylana radiusi $R$ ga teng; $P(ABC)=?$",
      tashqi((180.0, 0.0, 70.0), nomlar=("A", "B", "C"),
             togri="C", o_belgi=False,
             burchak=(("A", r"$\alpha$"),)))
    q(53, r"Tashqi chizilgan aylana radiusi $R$ ga teng; "
      r"$\alpha=60^{\circ}$; $P(ABC)=?$",
      tashqi((180.0, 0.0, 70.0), nomlar=("A", "B", "C"),
             togri="C", o_belgi=False,
             burchak=(("A", r"$\alpha$"),)))
    q(54, r"Tashqi chizilgan aylana radiusi $R$ ga teng; $S(ABC)=?$",
      tashqi((180.0, 0.0, 70.0), nomlar=("A", "B", "C"),
             togri="C", o_belgi=False,
             burchak=(("A", r"$\alpha$"),)))

    # 55--57: balandliklar hosil qilgan to'rtburchak
    q(55, r"$R$ - $BEHD$ to'rtburchakka tashqi chizilgan aylana radiusi; "
      r"$AC=12$; $R=?$", orto("$12$", r"$60^{\circ}$", "E", "D", 70.0, 50.0))
    q(56, r"$R$ - $BDHF$ to'rtburchakka tashqi chizilgan aylana radiusi; "
      r"$AC=8\sqrt2$; $R=?$",
      orto(r"$8\sqrt2$", r"$45^{\circ}$", "D", "F", 75.0, 60.0))
    q(57, r"$R$ - $BDHF$ to'rtburchakka tashqi chizilgan aylana radiusi; "
      r"$AC=6\sqrt2$; $R=?$",
      orto(r"$6\sqrt2$", r"$45^{\circ}$", "D", "F", 75.0, 60.0))

    # 58--60: to'g'ri burchakli uchburchakda IO
    for no, k1, k2 in ((58, 8, 6), (59, 24, 10), (60, 30, 16)):
        q(no, IO + r"$IO=x=?$",
          ikki_markaz_togri(k1, k2, "$%d$" % k1, "$%d$" % k2))

    # 61--63: teng yonli uchburchakda IO
    q(61, IO + r"$IO=x=?$",
      ikki_markaz_teng(12, 10, "$10$", "$12$"))
    q(62, IO + r"$AB=16$; $IO=x=?$",
      ikki_markaz_teng(16, 10, "$10$"))
    q(63, IO + r"$AB=30$; $IO=x=?$",
      ikki_markaz_teng(30, 17, "$17$"))

    # 64--83: chizmasiz
    q(64, r"$ABC$ uchburchakka tashqi chizilgan aylana markazi $O$ nuqta "
      r"bo'lsin. Agar $\angle BAC=65^{\circ}$ bo'lsa, $\angle BOC$ ni "
      r"toping.")
    q(65, r"Tomonlari 20;13;21 bo'lgan uchburchakka tashqi chizilgan "
      r"aylana radiusini toping.")
    q(66, r"$ABC$ uchburchakda $H-$balandliklar kesishish nuqtasi va "
      r"$O-$ tashqi chizilgan aylana markazi bo'lsin. Agar "
      r"$\angle BAC=40^{\circ}$ va $\angle ABC=80^{\circ}$ bo'lsa, "
      r"$\angle OBH=?$")
    q(67, r"$ABC$ uchburchakda $AB=12\sqrt3$ va $\angle ACB=60^{\circ}$ "
      r"bo'lsa, uchburchakka tashqi chizilgan aylana radiusini toping.")
    q(68, r"Asosi uzunligi 10 ga teng bo'lgan teng yonli uchburchakning "
      r"asosidagi burchagi $75^{\circ}$ bo'lsa, uchburchakka tashqi "
      r"chizilgan aylana radiusini toping.")
    q(69, r"Bissektrisasining uzunligi 12 ga teng bo'lgan muntazam "
      r"uchburchakka tashqi chizilgan aylana radiusini toping.")
    q(70, r"To'g'ri burchakli uchburchakka ichki va tashqi chizilgan "
      r"aylanalar radiuslari mos ravishda 3 va 7 ga teng. Uchburchak "
      r"yuzini toping.")
    q(71, r"Asosi uzunligi 8 ga va asosga tushirilgan balandligi 8 ga "
      r"teng bo'lgan teng yonli uchburchakka tashqi chizilgan aylana "
      r"radiusini toping.")
    q(72, r"Ikkita tomoninig uzunligi 10 va 8 ga, ular orasidagi "
      r"burchagi esa $60^{\circ}$ ga teng bo'lgan uchburchakka tashqi "
      r"chizilgan aylana radiusini toping.")
    q(73, r"Tomonining uzunligi 6 ga teng muntazam $ABC$ uchburchakning "
      r"$AC$ tomonida $DC=2AD$ shartni qanoatlantiruvchi $D$ nuqta "
      r"olingan. $ADB$ uchburchakka tashqi chizilgan aylana radiusini "
      r"toping.")
    q(74, r"$ABC$ uchburchakda $AC=12$; $AB=10$ va unga tashqi chizilgan "
      r"aylana radiusi 8 ga teng bo'lsin. Uchburchakning $A$ uchidan "
      r"chiqqan balandligi uzunligini toping.")
    q(75, r"Teng yonli o'tkir burchakli uchburchakning asosi 40 ga teng. "
      r"Tashqi chizilgan aylana markazidan asosgacha masofa 21 ga teng "
      r"bo'lsa, uchburchak yuzini hisoblang.")
    q(76, r"$ABC$ uchburchakda $AB=BC$. $BC$ yon tomonni diametr qilib "
      r"yasalgan aylana ikkinchi yon tomonni asos uchidan boshlab "
      r"hisoblaganda 4 va 6 ga teng kesmalarga ajratadi. Uchburchak "
      r"yuzini hisoblang.")
    q(77, r"$ABC$ uchburchakda $AB=3$; $BC=2$ va $\angle B=60^{\circ}$ ga "
      r"teng. $H-$uchburchakning balandliklari kesishish nuqtasi. "
      r"$AHC$ uchburchakka tashqi chizilgan aylana radiusini hisoblang.")
    q(78, r"$ABC$ uchburchakda $\angle ABC=60^{\circ}$ va $I-$ichki "
      r"chizilgan aylana markazi bo'lsin. Agar $AI=2$; $CI=3$ bo'lsa, "
      r"uchburchakka tashqi chizilgan aylana radiusini hisoblang.")
    q(79, r"Katetlari 8 va 15 bo'lgan to'g'ri burchakli uchburchakka "
      r"tashqi va ichki chizilgan aylana markazlari orasidagi masofani "
      r"toping.")
    q(80, r"Uchburchakka tashqi va ichki chizilgan aylana radiuslari "
      r"$R;r$ lar orasida $R^{2}+Rr-6r^{2}=0$ munosabat o'rinli bo'lsa, "
      r"uchburchakning kichik burchagini toping.")
    q(81, r"Tomonlari 12, 16 va 20 ga teng bo'lgan uchburchakka tashqi "
      r"va ichki chizilgan aylanalar markazlari orasidagi masofani "
      r"toping.")
    q(82, r"$ABC$ uchburchakning $BC$ tomonida $E$ nuqta olingan bo'lib, "
      r"$\angle BAE=60^{\circ}$, $\angle CAE=30^{\circ}$. Agar "
      r"$BE=2\sqrt3$ va $CE=4$ bo'lsa, $ABE$ va $ACE$ uchburchaklarga "
      r"tashqi chizilgan aylana markazlari orasidagi masofani toping.")
    q(83, r"$ABC$ uchburchakda $H,G$ va $O$ nuqtalar mos ravishda "
      r"uchburchakning balandliklar kesishish nuqtasi, og'irlik markazi "
      r"va tashqi chizilgan aylana markazi. Agar $OG=1$ bo'lsa, $OH$ "
      r"kesma uzunligini toping.")
    return m


# Kitobning javob kaliti (296-bet) -- so'zma-so'z ko'chirilgan.
KALIT = [
    r"$110^{\circ}$", r"$150^{\circ}$", r"$100^{\circ}$", r"$48^{\circ}$",
    r"$18^{\circ}$", r"$42^{\circ}$", r"$40^{\circ}$", r"$25^{\circ}$",
    r"$34^{\circ}$", r"$20^{\circ}$", r"$32^{\circ}$", r"$15^{\circ}$",
    "$24$", "$16$", "$32$", "$17$", "$26$", "$20$", "$6$", "$8$", "$12$",
    r"$4\sqrt3$", r"$6\sqrt3$", "$16$", "$10$", "$8$", "$10$", "$13$",
    "$15$", "$12,5$", "$15$", "$17$", "$10$", r"$\frac{25}{4}$",
    r"$\frac{25}{3}$", r"$\frac{289}{16}$", r"$\frac{35\sqrt6}{24}$",
    r"$\frac{21\sqrt5}{10}$", r"$\frac{65}{8}$", "$6$", r"$\frac{15}{2}$",
    "$8$", "$12$", r"$8\sqrt3$", r"$10\sqrt3$", "$4$", "$6$", "$8$",
    r"$9(3+\sqrt3)$", r"$16(3+\sqrt3)$", r"$16(2+\sqrt3)$",
    r"$2R(\cos\alpha+\sin\alpha+1)$", r"$R(\sqrt3+3)$",
    r"$R^{2}\sin 2\alpha$", r"$2\sqrt3$", r"$4\sqrt2$", r"$3\sqrt2$",
    r"$\sqrt5$", r"$\sqrt{65}$", r"$\sqrt{85}$", r"$\frac{5}{4}$", "$5$",
    r"$\frac{221}{16}$", r"$130^{\circ}$", r"$\frac{65}{6}$",
    r"$20^{\circ}$", "$12$", "$10$", "$8$", "$51$", "$5$", r"$2\sqrt7$",
    r"$\frac{2\sqrt{21}}{3}$", "$7,5$", "$1000$", "$40$",
    r"$\frac{\sqrt{21}}{3}$", r"$\frac{\sqrt{57}}{3}$",
    r"$\frac{\sqrt{85}}{2}$", r"$60^{\circ}$", r"$2\sqrt5$",
    r"$2\sqrt5$", "$3$",
]


# ── 10--12: H (ortomarkaz) va O bir chizmada ───────────────────
def orto_ho(gr_a, gr_c):
    """A va C burchagi berilgan uchburchak; H, O va ular orasidagi x."""
    A, C = (0.0, 0.0), (4.3, 0.0)
    ta, tc = math.radians(gr_a), math.radians(gr_c)
    B = kesish(A, (math.cos(ta), math.sin(ta)),
               C, (-math.cos(tc), math.sin(tc)))
    O, R = tashqi_markaz(A, B, C)
    H = (A[0] + B[0] + C[0] - 2 * O[0], A[1] + B[1] + C[1] - 2 * O[1])
    t = [r"\begin{tikzpicture}[scale=0.92]",
         r"\draw[chiz] %s circle (%s);" % (k(O), round(R, 3)),
         r"\draw[chiz] %s -- %s -- %s -- cycle;" % (k(A), k(B), k(C)),
         r"\draw[chiz] %s -- %s;" % (k(B), k(H)),
         r"\draw[chiz] %s -- %s;" % (k(B), k(O)),
         r"\nuqta{%s}" % k(H), r"\nuqta{%s}" % k(O)]
    t += burchak_belgisi(A, B, C, "$%d^{\\circ}$" % gr_a, 0.45)
    t += burchak_belgisi(C, A, B, "$%d^{\\circ}$" % gr_c, 0.45)
    t += burchak_belgisi(B, H, O, "$x$", 0.4)
    t += [yorliq(A, -0.24, -0.16, "$A$"), yorliq(B, 0.0, 0.26, "$B$"),
          yorliq(C, 0.24, -0.16, "$C$"),
          yorliq(H, -0.22, -0.04, "$H$"), yorliq(O, 0.22, -0.04, "$O$"),
          r"\end{tikzpicture}"]
    return "\n".join(t)


def asos_yorliq(burchaklar, nomlar, uch, tomon_nomi, boshi, lab):
    """Balandlik asosi bilan tomon uchi orasidagi kesma yorlig'i."""
    P = {nomlar[i]: nuq(burchaklar[i]) for i in range(3)}
    D = asos(P[uch], P[tomon_nomi[0]], P[tomon_nomi[1]])
    return orta(P[boshi], D, 0.0, -0.26, lab)


BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 22-MAVZU
%%  "Uchburchakka tashqi chizilgan aylana" (284–296-betlar, 83 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob22_asl.py
%%
%%  79--83-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 64--83 chizmasiz, faqat matn bilan berilgan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_22-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 22.\ UCHBURCHAKKA TASHQI CHIZILGAN AYLANA}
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
{\color{brand}\naz\Large\textbf{22.\ Uchburchakka tashqi chizilgan aylana}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 284--296-betlar\ \ ·\ \ 83 masala}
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
        if no == 79:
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
