# -*- coding: utf-8 -*-
"""IDC «Geometriya» 29-bob — "To'g'ri chiziq va aylana tenglamasi".

Kitobning 360--372-betlari (110 masala) aynan ko'chiriladi: masala
matni, chizmasi va kitobning javob kaliti.

Chizmalar (10--12, 56--58) kitobning JAVOB KALITIDAN tiklangan:
masalan 10-javob $y=\\frac43x+4$, 56-javob $(x-6)^2+(y-6)^2=13$ —
shu sababli chizma javobga aniq mos tushadi.

97--110-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
ostida turadi.

Yasash:  python tools/materials/andoza/idc_geo_bob29_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_29-mavzu_asl.tex"
JAMI = 110


def k(p, raqam=3) -> str:
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


# ── chizma yasovchilar ─────────────────────────────────────────
def _panjara(xmin, xmax, ymin, ymax, birlik=0.40):
    """Katakli fon + koordinata o'qlari."""
    return [
        r"\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,>=Stealth,"
        r"font=\tiny]" % (birlik, birlik),
        r"\draw[help lines,color=nazbr,step={(1,1)}] "
        r"(%d,%d) grid (%d,%d);" % (xmin, ymin, xmax, ymax),
        r"\draw[->,color=kul] (%d,0) -- (%.1f,0) node[below right]{$x$};"
        % (xmin, xmax + 0.7),
        r"\draw[->,color=kul] (0,%d) -- (0,%.1f) node[above left]{$y$};"
        % (ymin, ymax + 0.7),
    ]


def _belgilar(nuqtalar):
    """(x, y, matn) uchligi -- o'qdagi bo'linish yozuvi."""
    # DIQQAT: `color=` TikZ'da fill'ni ham bo'yaydi -- matn ko'rinmay
    # qoladi. Faqat matn rangini o'zgartiramiz.
    return [r"\node[belgi,text=kul] at (%s,%s) {$%s$};" % (x, y, m)
            for x, y, m in nuqtalar]


def _kesish(kx, b, xmin, xmax, ymin, ymax):
    """`y = kx + b` to'g'ri chiziqning katak chegarasidagi ikki uchi."""
    nuq = []
    for x in (xmin, xmax):
        y = kx * x + b
        if ymin - 1e-9 <= y <= ymax + 1e-9:
            nuq.append((x, y))
    if abs(kx) > 1e-9:
        for y in (ymin, ymax):
            x = (y - b) / kx
            if xmin - 1e-9 <= x <= xmax + 1e-9:
                nuq.append((x, y))
    # takrorlarni olib tashlaymiz
    toza = []
    for p in nuq:
        if all(abs(p[0] - q[0]) > 1e-6 or abs(p[1] - q[1]) > 1e-6
               for q in toza):
            toza.append(p)
    return toza[0], toza[-1]


def chiziq(kx, b, xmin, xmax, ymin, ymax, yozuv):
    """`y = kx + b` grafigi. `yozuv` -- o'qdagi bo'linish belgilari."""
    A, B = _kesish(kx, b, xmin, xmax, ymin, ymax)
    q = _panjara(xmin, xmax, ymin, ymax)
    q += _belgilar(yozuv)
    q.append(r"\draw[chiz] %s -- %s;" % (k(A), k(B)))
    q.append(r"\end{tikzpicture}")
    return "\n".join(q)


def aylana(cx, cy, ax, ay, xmin, xmax, ymin, ymax, yozuv):
    """Markazi $O(cx;cy)$, $A(ax;ay)$ nuqtadan o'tuvchi aylana."""
    r = math.hypot(ax - cx, ay - cy)
    q = _panjara(xmin, xmax, ymin, ymax)
    q += _belgilar(yozuv)
    q += [
        r"\draw[chiz] (%s,%s) circle[radius=%.4f];" % (cx, cy, r),
        r"\draw[dashed,color=kul] (0,%s) -- (%s,%s) -- (%s,0);"
        % (cy, cx, cy, cx),
        r"\draw[dashed,color=kul] (0,%s) -- (%s,%s) -- (%s,0);"
        % (ay, ax, ay, ax),
        r"\nuqta{(%s,%s)}" % (cx, cy),
        r"\nuqta{(%s,%s)}" % (ax, ay),
        r"\node[belgi] at (%.2f,%.2f) {$O$};" % (cx - 0.55, cy + 0.55),
        r"\node[belgi] at (%.2f,%.2f) {$A$};" % (ax + 0.55, ay + 0.55),
        r"\end{tikzpicture}",
    ]
    return "\n".join(q)


# 10-javob: y = 4x/3 + 4;  11-javob: y = -4x/5 - 4;  12: y = -x/2 + 3
CH10 = chiziq(4 / 3, 4, -5, 3, -3, 7,
              [(-3, -0.7, "-3"), (0.6, 4, "4")])
CH11 = chiziq(-4 / 5, -4, -7, 2, -7, 2,
              [(-5, 0.7, "-5"), (0.7, -4, "-4")])
CH12 = chiziq(-1 / 2, 3, -2, 8, -2, 5,
              [(6, -0.7, "6"), (0.6, 3, "3")])

# 56-javob: (x-6)^2+(y-6)^2=13;  57: (x-5)^2+(y-4)^2=8;
# 58: (x-2)^2+(y-1)^2=13
CH56 = aylana(6, 6, 8, 9, -1, 11, -1, 11,
              [(6, -0.7, "6"), (8, -0.7, "8"),
               (-0.7, 6, "6"), (-0.7, 9, "9")])
CH57 = aylana(5, 4, 7, 2, -1, 9, -1, 8,
              [(5, -0.7, "5"), (7, -0.7, "7"),
               (-0.7, 4, "4"), (-0.7, 2, "2")])
CH58 = aylana(2, 1, 5, 3, -3, 7, -3, 6,
              [(2, -0.7, "2"), (5, -0.7, "5"),
               (-0.7, 1, "1"), (-0.7, 3, "3")])


# ── masala matnlari ────────────────────────────────────────────
def burchak_koef(a, b):
    return (r"$%s$ va $%s$ nuqtalardan o'tuvchi to'g'ri chiziqning "
            r"burchak koeffitsiyentini toping." % (a, b))


def tenglama_tuz(a, b):
    return (r"$%s$ va $%s$ nuqtalardan o'tuvchi to'g'ri chiziq "
            r"tenglamasini tuzing." % (a, b))


def ox_burchak(t):
    return (r"$%s$ to'g'ri chiziq va $OX$ o'qining musbat yo'nalishi "
            r"orasidagi burchakni toping." % t)


def oy_burchak(a, b):
    return (r"$%s$ va $%s$ nuqtalardan o'tuvchi to'g'ri chiziq va $OY$ "
            r"o'qi orasidagi o'tkir burchakni toping." % (a, b))


def ikki_chiziq(t1, t2):
    return (r"$%s$ va $%s$ to'g'ri chiziqlar orasidagi o'tkir burchakni "
            r"toping." % (t1, t2))


def parallel_k(t1, t2):
    return (r"$k$ ning qanday qiymatida $%s$ va $%s$ to'g'ri chiziqlar "
            r"o'zaro parallel bo'ladi?" % (t1, t2))


def perp_k(t1, t2):
    return (r"$k$ ning qanday qiymatida $%s$ va $%s$ to'g'ri chiziqlar "
            r"o'zaro perpendikulyar bo'ladi?" % (t1, t2))


def masofa_nuqta(p, t):
    return (r"$%s$ nuqtadan $%s$ to'g'ri chiziqqacha bo'lgan masofani "
            r"toping." % (p, t))


def masofa_chiziq(t1, t2):
    return (r"$%s$ va $%s$ to'g'ri chiziqlar orasidagi masofani toping."
            % (t1, t2))


def markaz(t):
    return (r"$%s$ tenglama bilan berilgan aylana markazining "
            r"koordinatalarini toping." % t)


def radius(t):
    return r"$%s$ tenglama bilan berilgan aylana radiusini toping." % t


def urinuvchi(m, t):
    return (r"Markazi $%s$ nuqtada bo'lib, $%s$ to'g'ri chiziqqa "
            r"urinuvchi aylana tenglamasini tuzing." % (m, t))


def uzunlik(t):
    return (r"$%s$ tenglama bilan berilgan chiziqning uzunligini toping."
            % t)


def yuz_tengsizlik(t):
    return (r"$%s$ tengsizlik bilan berilgan figuraning yuzini toping."
            % t)


def yuz_chiziq(t):
    return (r"$%s$ chiziq va $OX$ o'qi bilan chegaralangan figura yuzini "
            r"toping." % t)


def kesma(t, oq):
    return (r"$%s$ aylananing %s o'qidan ajratgan kesmasi uzunligini "
            r"toping." % (t, oq))


def holat_nuqta(p, t):
    return (r"$%s$ nuqta va $%s$ aylana o'zaro qanday holatda "
            r"joylashadi? A) nuqta aylana tashqarisida yotadi. "
            r"B) nuqta aylana ichkarisida yotadi. C) nuqta aylanaga "
            r"tegishli bo'ladi." % (p, t))


def holat_aylana(t1, t2):
    return (r"$%s$ va $%s$ tenglamalar bilan berilgan aylanalar o'zaro "
            r"qanday holatda joylashadi? A) kesishadi B) urinadi "
            r"C) bir-birining ichida yotadi D) kesishmaydi." % (t1, t2))


def urinma_koef(t, p):
    return (r"$%s$ tenglama bilan berilgan aylanaga undagi $%s$ "
            r"nuqtadan o'tkazilgan urinmaning burchak koeffitsiyentini "
            r"toping." % (t, p))


def urinma_teng(t, p):
    return (r"$%s$ tenglama bilan berilgan aylanaga undagi $%s$ "
            r"nuqtadan o'tkazilgan urinma tenglamasini tuzing." % (t, p))


GRAFIK_CH = "Grafigi berilgan to'g'ri chiziq tenglamasini tuzing."
GRAFIK_AY = "Grafigi tasvirlangan aylana tenglamasini tuzing."

MASALALAR = [
    (1, burchak_koef("(-2;1)", "(1;4)"), ""),
    (2, burchak_koef("(2;1)", "(6;-2)"), ""),
    (3, burchak_koef("(5;-2)", "(0;3)"), ""),
    (4, r"$a$ ning qanday qiymatida $(3;4)$ va $(a;2)$ nuqtalardan "
        r"o'tuvchi to'g'ri chiziqning burchak koeffitsiyenti "
        r"$\dfrac15$ ga teng bo'ladi?", ""),
    (5, r"$b$ ning qanday qiymatida $(-1;-3)$ va $(7;b)$ nuqtalardan "
        r"o'tuvchi to'g'ri chiziqning burchak koeffitsiyenti "
        r"$\dfrac14$ ga teng bo'ladi?", ""),
    (6, r"$b$ ning qanday qiymatida $(-3;2)$ va $(2b;b)$ nuqtalardan "
        r"o'tuvchi to'g'ri chiziqning burchak koeffitsiyenti "
        r"$\dfrac14$ ga teng bo'ladi?", ""),
    (7, tenglama_tuz("(-1;-5)", "(3;7)"), ""),
    (8, tenglama_tuz("(-2;7)", "(4;-5)"), ""),
    (9, tenglama_tuz("(-3;2)", "(3;4)"), ""),
    (10, GRAFIK_CH, CH10),
    (11, GRAFIK_CH, CH11),
    (12, GRAFIK_CH, CH12),

    (13, ox_burchak(r"y=\sqrt3\,x-1"), ""),
    (14, ox_burchak("y=x+3"), ""),
    (15, ox_burchak(r"y=\dfrac{1}{\sqrt3}x-5"), ""),
    (16, ox_burchak(r"y=-\sqrt3\,x+7"), ""),
    (17, ox_burchak("y=-x-2"), ""),
    (18, ox_burchak(r"y=-\dfrac{1}{\sqrt3}x+2"), ""),
    (19, oy_burchak(r"(2;\sqrt3)", "(-1;0)"), ""),
    (20, oy_burchak("(2;5)", "(-2;1)"), ""),
    (21, oy_burchak(r"(4;-3\sqrt3)", r"(6;-\sqrt3)"), ""),
    (22, ikki_chiziq(r"y=\dfrac{1}{\sqrt3}x-4", "y=5-x"), ""),
    (23, ikki_chiziq(r"y=\sqrt3\,x-2", "y=3-x"), ""),
    (24, ikki_chiziq(r"y=\dfrac{1}{\sqrt3}x-5",
                     r"y=4-\dfrac{1}{\sqrt3}x"), ""),

    (25, parallel_k("y=kx+4", "y=2x+5"), ""),
    (26, parallel_k("y=kx-1", "y=-3x+1"), ""),
    (27, perp_k("y=kx+2", "y=4x+3"), ""),
    (28, perp_k("y=kx-3", "y=-5x+3"), ""),
    (29, r"$a$ ning qanday qiymatlarida $(a-2)\,x-3y-1=0$ va "
         r"$2x+6y+3=0$ to'g'ri chiziqlar o'zaro parallel bo'ladi?", ""),
    (30, r"$a$ ning qanday qiymatlarida $3x+(a+1)\,y+2=0$ va "
         r"$6x+(3a-1)\,y-1=0$ to'g'ri chiziqlar o'zaro parallel "
         r"bo'ladi?", ""),
    (31, r"$a$ ning qanday qiymatlarida $(a-1)\,x-2y-1=0$ va "
         r"$ax+y+2=0$ to'g'ri chiziqlar o'zaro perpendikulyar "
         r"bo'ladi?", ""),
    (32, r"$a$ ning qanday qiymatlarida $5x-(a-1)\,y+1=0$ va "
         r"$4x+(2a-5)\,y+3=0$ to'g'ri chiziqlar o'zaro perpendikulyar "
         r"bo'ladi?", ""),
    (33, r"$a$ va $b$ ning qanday qiymatlarida $ax-y-b=0$ va "
         r"$(a+2)\,x-2y+b-6=0$ to'g'ri chiziqlar ustma-ust tushadi?",
         ""),
    (34, r"$a$ va $b$ ning qanday qiymatlarida $x+ay+8-b=0$ va "
         r"$3x+(2a+5)\,y+8+b=0$ to'g'ri chiziqlar ustma-ust tushadi?",
         ""),

    (35, r"$(4;-2)$ nuqtadan o'tuvchi va $7x+2y-1=0$ to'g'ri chiziqqa "
         r"parallel bo'lgan to'g'ri chiziq tenglamasini tuzing.", ""),
    (36, r"$(-1;-5)$ nuqtadan o'tuvchi va $3x-5y-1=0$ to'g'ri chiziqqa "
         r"parallel bo'lgan to'g'ri chiziq tenglamasini tuzing.", ""),
    (37, r"$(2;2)$ nuqtadan o'tuvchi va $2x+3y-2=0$ to'g'ri chiziqqa "
         r"perpendikulyar bo'lgan to'g'ri chiziq tenglamasini tuzing.",
         ""),
    (38, r"$(-2;3)$ nuqtadan o'tuvchi va $3x-y-3=0$ to'g'ri chiziqqa "
         r"perpendikulyar bo'lgan to'g'ri chiziq tenglamasini tuzing.",
         ""),

    (39, masofa_nuqta("(3;2)", "3x-4y+5=0"), ""),
    (40, masofa_nuqta("(-1;5)", "x+y+1=0"), ""),
    (41, masofa_nuqta("(4;-1)", "2x+4y-1=0"), ""),
    (42, masofa_chiziq("y=x+2", "y=x-2"), ""),
    (43, masofa_chiziq("y=2x+1", "y=2x-4"), ""),
    (44, masofa_chiziq("y=3x-2", "y=3x+1"), ""),
    (45, r"Koordinata boshidan $3x+4y-7=0$ to'g'ri chiziqqacha bo'lgan "
         r"masofani toping.", ""),

    (46, markaz("(x-2)^2+(y-3)^2=16"), ""),
    (47, markaz("(x+5)^2+(y-2)^2=9"), ""),
    (48, markaz("(x-3)^2+(y+1)^2=4"), ""),
    (49, radius("(x-9)^2+(y+2)^2=25"), ""),
    (50, radius("(x+3)^2+(y-4)^2=49"), ""),
    (51, markaz("x^2+2x+y^2+4y-4=0"), ""),
    (52, radius("x^2+4x+y^2+8y-16=0"), ""),
    (53, r"Markazi $(3;2)$ nuqtada va radiusi $6$ ga teng bo'lgan "
         r"aylana tenglamasini tuzing.", ""),
    (54, r"Markazi $(-5;4)$ nuqtada va radiusi $3$ ga teng bo'lgan "
         r"aylana tenglamasini tuzing.", ""),
    (55, r"Markazi $(2;-4)$ nuqtada va radiusi $\sqrt7$ ga teng bo'lgan "
         r"aylana tenglamasini tuzing.", ""),
    (56, GRAFIK_AY, CH56),
    (57, GRAFIK_AY, CH57),
    (58, GRAFIK_AY, CH58),

    (59, urinuvchi("(4;3)", "OX"), ""),
    (60, urinuvchi("(2;-5)", "OX"), ""),
    (61, urinuvchi("(-2;1)", "OX"), ""),
    (62, urinuvchi("(1;5)", "OY"), ""),
    (63, urinuvchi("(-2;-2)", "OY"), ""),
    (64, urinuvchi("(3;-2)", "OY"), ""),
    (65, r"Markazi $(2;2)$ nuqtada bo'lib, koordinatalar boshidan "
         r"o'tuvchi aylana tenglamasini tuzing.", ""),
    (66, r"Markazi $(-3;-3)$ nuqtada bo'lib, koordinatalar boshidan "
         r"o'tuvchi aylana tenglamasini tuzing.", ""),
    (67, r"Markazi $(2;3)$ nuqtada bo'lib, $(-1;1)$ nuqtadan o'tuvchi "
         r"aylana tenglamasini tuzing.", ""),
    (68, r"Markazi $(-2;1)$ nuqtada bo'lib, $(1;-2)$ nuqtadan o'tuvchi "
         r"aylana tenglamasini tuzing.", ""),
    (69, urinuvchi("(5;4)", "x=3"), ""),
    (70, urinuvchi("(-2;-1)", "x=1"), ""),
    (71, urinuvchi("(-1;4)", "y=1"), ""),
    (72, urinuvchi("(-3;5)", "y=2"), ""),
    (73, r"Aylana markazining absissasi $x=5$ to'g'ri chiziqda yotadi. "
         r"Agar aylana $y=6$ va $y=2$ to'g'ri chiziqlarga urinsa, "
         r"aylana tenglamasini tuzing.", ""),
    (74, r"Aylana markazining ordinatasi $y=2$ to'g'ri chiziqda yotadi. "
         r"Agar aylana $x=3$ va $x=7$ to'g'ri chiziqlarga urinsa, "
         r"aylana tenglamasini tuzing.", ""),

    (75, uzunlik("x^2-4x+y^2-2y+1=0"), ""),
    (76, uzunlik("x^2-6x+y^2-8y=0"), ""),
    (77, yuz_tengsizlik(r"x^2+2x+y^2-6y+1\le0"), ""),
    (78, yuz_tengsizlik(r"x^2-10x+y^2+8y-8\le0"), ""),
    (79, yuz_tengsizlik(r"x^2-2x+y^2+4y+1\le0"), ""),
    (80, uzunlik(r"y=\sqrt{36-x^2}"), ""),
    (81, uzunlik(r"y=\sqrt{16-x^2}"), ""),
    (82, yuz_chiziq(r"y=\sqrt{9-x^2}"), ""),
    (83, yuz_chiziq(r"y=\sqrt{4-x^2}"), ""),
    (84, yuz_chiziq(r"y=\sqrt{8x-x^2}"), ""),
    (85, kesma("x^2-6x+y^2-4y+5=0", "absissa"), ""),
    (86, kesma("x^2-4x+y^2-2y+3=0", "absissa"), ""),
    (87, kesma("x^2+2x+y^2-4y-5=0", "ordinata"), ""),
    (88, kesma("x^2+10x+y^2-7y+6=0", "ordinata"), ""),

    (89, r"$A(3;2)$ nuqtadan o'tuvchi va $x^2+2x+y^2-2y-1=0$ aylanaga "
         r"konsentrik bo'lgan aylana tenglamasini tuzing.", ""),
    (90, r"$A(1;-4)$ nuqtadan o'tuvchi va $x^2+4x+y^2-6y+7=0$ aylanaga "
         r"konsentrik bo'lgan aylana tenglamasini tuzing.", ""),
    (91, r"$x+y-12=0$ to'g'ri chiziq va $x^2-4x+y^2-6y-12=0$ aylana "
         r"kesishishidan hosil bo'lgan vatar uzunligini toping.", ""),
    (92, r"$x+y-7=0$ to'g'ri chiziq va $x^2-2x+y^2-4y-5=0$ aylana "
         r"kesishishidan hosil bo'lgan vatar uzunligini toping.", ""),
    (93, r"$(5;-5)$ nuqtadan $x^2-4x+y^2+2y+1=0$ aylanagacha bo'lgan "
         r"masofani toping.", ""),
    (94, r"$(3;7)$ nuqtadan $x^2+y^2-6y-7=0$ aylanagacha bo'lgan "
         r"masofani toping.", ""),
    (95, r"$A(7;1)$ nuqtadan $x^2+y^2-4x-4y-5=0$ aylanaga urinma "
         r"o'tkazilgan. $A$ nuqtadan urinish nuqtasigacha bo'lgan "
         r"masofani toping.", ""),
    (96, r"$A(4;3)$ nuqtadan $x^2+y^2+2x+2y-7=0$ aylanaga urinma "
         r"o'tkazilgan. $A$ nuqtadan urinish nuqtasigacha bo'lgan "
         r"masofani toping.", ""),

    (97, holat_nuqta("P(1;1)", "x^2+2x+y^2+2y-2=0"), ""),
    (98, holat_nuqta("P(-1;3)", "x^2+4x+y^2-2y-5=0"), ""),
    (99, holat_nuqta("P(6;-1)", "x^2-6x+y^2+4y-5=0"), ""),
    (100, holat_aylana("x^2+y^2=4", "x^2-6x+y^2-8y+16=0"), ""),
    (101, holat_aylana("x^2+2x+y^2+2y-2=0", "x^2-4x+y^2+10y+20=0"), ""),
    (102, holat_aylana("x^2-2x+y^2+4y-4=0", "x^2-8x+y^2+8y+31=0"), ""),
    (103, holat_aylana("x^2-12x+y^2-12y+47=0",
                       "x^2-10x+y^2-8y+40=0"), ""),
    (104, yuz_tengsizlik(r"x^2+y^2\le4|x|"), ""),
    (105, yuz_tengsizlik(r"x^2+y^2\le6|y|"), ""),
    (106, urinma_koef("x^2+(y+1)^2=13", "P(3;1)"), ""),
    (107, urinma_koef("x^2+y^2+4x-6y-12=0", "P(1;-1)"), ""),
    (108, urinma_teng("x^2+y^2=20", "P(-2;4)"), ""),
    (109, urinma_teng("x^2+y^2=45", "P(6;-3)"), ""),
    (110, r"$3x-4y-20=0$ to'g'ri chiziqdan $x^2-2x+y^2-4y-4=0$ "
          r"aylanagacha bo'lgan eng qisqa masofani toping.", ""),
]

KALIT = [
    "$1$", r"$-\dfrac34$", "$-1$", "$-7$", "$-1$", r"$\dfrac{11}{2}$",
    "$y=3x-2$", "$y=-2x+3$", r"$y=\dfrac13x+3$", r"$y=\dfrac43x+4$",
    r"$y=-\dfrac45x-4$", r"$y=-\dfrac12x+3$",
    r"$60^\circ$", r"$45^\circ$", r"$30^\circ$", r"$120^\circ$",
    r"$135^\circ$", r"$150^\circ$", r"$60^\circ$", r"$45^\circ$",
    r"$30^\circ$", r"$75^\circ$", r"$75^\circ$", r"$60^\circ$",
    "$2$", "$-3$", r"$-\dfrac14$", r"$\dfrac15$", "$1$", "$3$",
    "$-1$ va $2$", "$-1{,}5$ va $5$", "$a=2$; $b=2$", "$a=5$; $b=4$",
    "$7x+2y-24=0$", "$3x-5y-22=0$", "$3x-2y-2=0$", "$x+3y-7=0$",
    r"$\dfrac65$", r"$\dfrac{5}{\sqrt2}$", r"$\dfrac{3\sqrt5}{10}$",
    r"$2\sqrt2$", r"$\sqrt5$", r"$\dfrac{3}{\sqrt{10}}$",
    r"$\dfrac75$",
    "$(2;3)$", "$(-5;2)$", "$(3;-1)$", "$5$", "$7$", "$(-1;-2)$",
    "$6$",
    "$(x-3)^2+(y-2)^2=36$", "$(x+5)^2+(y-4)^2=9$",
    "$(x-2)^2+(y+4)^2=7$", "$(x-6)^2+(y-6)^2=13$",
    "$(x-5)^2+(y-4)^2=8$", "$(x-2)^2+(y-1)^2=13$",
    "$(x-4)^2+(y-3)^2=9$", "$(x-2)^2+(y+5)^2=25$",
    "$(x+2)^2+(y-1)^2=1$", "$(x-1)^2+(y-5)^2=1$",
    "$(x+2)^2+(y+2)^2=4$", "$(x-3)^2+(y+2)^2=9$",
    "$(x-2)^2+(y-2)^2=8$", "$(x+3)^2+(y+3)^2=18$",
    "$(x-2)^2+(y-3)^2=13$", "$(x+2)^2+(y-1)^2=18$",
    "$(x-5)^2+(y-4)^2=4$", "$(x+2)^2+(y+1)^2=9$",
    "$(x+1)^2+(y-4)^2=9$", "$(x+3)^2+(y-5)^2=9$",
    "$(x-5)^2+(y-4)^2=4$", "$(x-5)^2+(y-2)^2=4$",
    r"$4\pi$", r"$10\pi$", r"$9\pi$", r"$49\pi$", r"$4\pi$",
    r"$6\pi$", r"$4\pi$", r"$4{,}5\pi$", r"$2\pi$", r"$8\pi$",
    "$4$", "$2$", "$6$", "$5$",
    "$(x+1)^2+(y-1)^2=17$", "$(x+2)^2+(y-3)^2=58$",
    r"$\sqrt2$", r"$2\sqrt2$", "$3$", "$1$", r"$\sqrt{13}$",
    r"$4\sqrt2$",
    "$A$", "$B$", "$B$", "$B$", "$B$", "$A$", "$C$",
    r"$8\pi$", r"$18\pi$", r"$-\dfrac32$", r"$\dfrac34$",
    r"$y=\dfrac12x+5$", "$y=2x-15$", "$2$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 29-MAVZU
%%  "To'g'ri chiziq va aylana tenglamasi" (360–372-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob29_asl.py
%%
%%  97--110-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_29-mavzu_asl.tex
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
  29.\ TO'G'RI CHIZIQ VA AYLANA TENGLAMASI}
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
}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{29.\ To'g'ri chiziq va aylana
tenglamasi}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 360--372-betlar\ \ ·\ \ 110 masala}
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
        if no == 97:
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
