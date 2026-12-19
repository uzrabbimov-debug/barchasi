# -*- coding: utf-8 -*-
"""IDC "Geometriya" 20-bobining ASL KO'CHIRMASINI (.tex) yasaydi.

Bob: "Vatar, urinma va kesuvchining xossalari", 258--270-bet, 86 masala.
Javob kaliti kitobning 270-betidan aynan ko'chirilgan.

NEGA GENERATOR. Chizmalar qo'lda emas, SONLI hisoblab chiziladi:
aylana bilan kesishish nuqtasi, urinma tegish nuqtasi, ikki aylana
markazlari orasidagi masofa -- hammasi formula bilan topiladi.
Qo'lda yozilganda nuqta bir necha millimetr surilib, chizma masala
shartiga zid bo'lib qolardi (9-bobdagi og'irlik markazi xatosi shundan
chiqqan edi).

    python tools/materials/andoza/idc_geo_bob20_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / "IDC_geometriya_20-mavzu_asl.tex"

BOB, BET_BOSH, BET_OXIR, JAMI = 20, 258, 270, 86
NOM = "Vatar, urinma va kesuvchining xossalari"


# ── kichik geometriya yordamchilari ────────────────────────────
def ayl_kesish(markaz, r, nuqta, yonalish):
    """(markaz, r) aylanasini `nuqta` dan `yonalish` bo'ylab kesib

    o'tuvchi to'g'ri chiziqning ikkala kesishish nuqtasi (t bo'yicha
    o'sish tartibida)."""
    (cx, cy), (px, py) = markaz, nuqta
    dx, dy = yonalish
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    fx, fy = px - cx, py - cy
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    disk = b * b - 4 * c
    if disk < 0:
        raise ValueError("chiziq aylanani kesmaydi")
    s = math.sqrt(disk)
    t1, t2 = (-b - s) / 2, (-b + s) / 2
    return ((px + t1 * dx, py + t1 * dy), (px + t2 * dx, py + t2 * dy))


def urinma_nuqta(markaz, r, p, chap=True):
    """`p` tashqi nuqtadan (markaz, r) aylanasiga urinma tegish nuqtasi."""
    (cx, cy), (px, py) = markaz, p
    dx, dy = px - cx, py - cy
    d = math.hypot(dx, dy)
    if d <= r:
        raise ValueError("nuqta aylana ichida")
    a = math.acos(r / d)                 # radius bilan markaz-nuqta orasidagi burchak
    b = math.atan2(dy, dx)
    t = b + a if chap else b - a
    return (cx + r * math.cos(t), cy + r * math.sin(t))


def k(p, raqam=3):
    return "(%s,%s)" % (round(p[0], raqam), round(p[1], raqam))


# ── chizma oilalari ────────────────────────────────────────────
def oila_A(ae, ed, ce, eb):
    """1--6: ikkita kesishuvchi vatar (AB tik, CD qiya, E kesishma)."""
    r, E = 2.0, (-0.30, 0.42)
    A = (E[0], math.sqrt(r * r - E[0] ** 2))
    B = (E[0], -math.sqrt(r * r - E[0] ** 2))
    C, D = ayl_kesish((0, 0), r, E, (math.cos(math.radians(17)),
                                     math.sin(math.radians(17))))
    return r"""\begin{tikzpicture}[scale=0.60]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(0,0.25)}{$A$} \lb{%s}{(0,-0.25)}{$B$}
\lb{%s}{(-0.25,0)}{$C$} \lb{%s}{(0.28,0.1)}{$D$}
\lb{%s}{(0.22,-0.12)}{$E$}
\lbm{%s}{%s}{(-0.22,0)}{%s} \lbm{%s}{%s}{(0.05,0.26)}{%s}
\lbm{%s}{%s}{(0,0.26)}{%s} \lbm{%s}{%s}{(-0.22,0)}{%s}
\end{tikzpicture}""" % (r, k(A), k(B), k(C), k(D),
                        k(A), k(B), k(C), k(D), k(A), k(B), k(C), k(D), k(E),
                        k(A), k(E), ae, k(E), k(D), ed,
                        k(C), k(E), ce, k(E), k(B), eb)


def oila_B(ae, ef, fb, ce, df):
    """7--10: AB diametr, E va F dan tik vatarlar (CE va DF)."""
    jami = ae + ef + fb
    r = 2.2
    bir = 2 * r / jami
    A, B = (-r, 0.0), (r, 0.0)
    Ex, Fx = -r + ae * bir, -r + (ae + ef) * bir
    C = (Ex, math.sqrt(max(r * r - Ex * Ex, 0.01)))
    D = (Fx, math.sqrt(max(r * r - Fx * Fx, 0.01)))
    return r"""\begin{tikzpicture}[scale=0.60]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;
\draw[chiz] (%s,0) -- %s;  \draw[chiz] (%s,0) -- %s;
\tburT{(%s,0)}{%s}{%s} \tburT{(%s,0)}{%s}{%s}
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{(0,0)}
\lb{%s}{(-0.24,0)}{$A$} \lb{%s}{(0.24,0)}{$B$}
\lb{%s}{(-0.1,0.24)}{$C$} \lb{%s}{(0.1,0.24)}{$D$}
\lb{(%s,0)}{(0,-0.26)}{$E$} \lb{(%s,0)}{(0,-0.26)}{$F$}
\lb{(0,0)}{(0,-0.26)}{$O$}
\lbm{%s}{(%s,0)}{(0,0.24)}{%s}
\lbm{(%s,0)}{(%s,0)}{(0,0.24)}{%s}
\lbm{(%s,0)}{%s}{(0,0.24)}{%s}
\lbm{(%s,0)}{%s}{(-0.24,0)}{%s}
\lbm{(%s,0)}{%s}{(0.24,0)}{%s}
\end{tikzpicture}""" % (
        r, k(A), k(B), Ex, k(C), Fx, k(D),
        Ex, k(C), k(B), Fx, k(D), k(B),
        k(A), k(B), k(C), k(D),
        k(A), k(B), k(C), k(D), Ex, Fx,
        k(A), Ex, ae, Ex, Fx, ef, Fx, k(B), fb,
        Ex, k(C), ce, Fx, k(D), df)


def oila_C(pa, pb):
    """11--12: P dan ikkita urinma (PA va PB)."""
    O, r, P = (0.0, 0.0), 1.15, (2.6, 0.75)
    A = urinma_nuqta(O, r, P, chap=True)
    B = urinma_nuqta(O, r, P, chap=False)
    return r"""\begin{tikzpicture}[scale=0.72]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{(0,0)}
\lb{%s}{(0.22,0.16)}{$P$} \lb{%s}{(-0.1,0.24)}{$A$} \lb{%s}{(0,-0.26)}{$B$}
\lb{(0,0)}{(-0.22,-0.05)}{$O$}
\lbm{%s}{%s}{(0,0.26)}{%s} \lbm{%s}{%s}{(0.26,0.02)}{%s}
\end{tikzpicture}""" % (r, k(A), k(P), k(B), k(A), k(B), k(P), k(A), k(B),
                        k(A), k(P), pa, k(P), k(B), pb)


def oila_D(pa, pb, bc):
    """13--18: PA urinma, P--B--C kesuvchi."""
    O, r, P = (0.0, 0.0), 1.25, (2.75, 0.55)
    A = urinma_nuqta(O, r, P, chap=True)
    B, C = ayl_kesish(O, r, P, (-1.0, -0.62))
    return r"""\begin{tikzpicture}[scale=0.70]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{(0,0)}
\lb{%s}{(0.22,0.14)}{$P$} \lb{%s}{(-0.05,0.26)}{$A$}
\lb{%s}{(0.24,0.06)}{$B$} \lb{%s}{(0.16,-0.22)}{$C$}
\lb{(0,0)}{(-0.24,0)}{$O$}
\lbm{%s}{%s}{(0,0.26)}{%s} \lbm{%s}{%s}{(0.26,0.06)}{%s}
\lbm{%s}{%s}{(0.26,0.06)}{%s}
\end{tikzpicture}""" % (r, k(A), k(P), k(P), k(C),
                        k(A), k(B), k(C), k(P), k(A), k(B), k(C),
                        k(A), k(P), pa, k(P), k(B), pb, k(B), k(C), bc)


def oila_E(pa, ab, pc, cd):
    """19--22: P dan ikkita kesuvchi (P--A--B va P--C--D)."""
    O, r, P = (0.0, 0.0), 1.5, (2.9, 1.05)
    A, B = ayl_kesish(O, r, P, (-1.0, -0.08))
    C, D = ayl_kesish(O, r, P, (-1.0, -0.62))
    return r"""\begin{tikzpicture}[scale=0.66]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{(0,0)}
\lb{%s}{(0.2,0.18)}{$P$} \lb{%s}{(0.02,0.26)}{$A$} \lb{%s}{(-0.26,0)}{$B$}
\lb{%s}{(0.26,0.04)}{$C$} \lb{%s}{(0.1,-0.26)}{$D$}
\lb{(0,0)}{(-0.24,-0.04)}{$O$}
\lbm{%s}{%s}{(0,0.26)}{%s} \lbm{%s}{%s}{(0,0.26)}{%s}
\lbm{%s}{%s}{(0.28,0.04)}{%s} \lbm{%s}{%s}{(0.28,0)}{%s}
\end{tikzpicture}""" % (r, k(P), k(B), k(P), k(D),
                        k(A), k(B), k(C), k(D), k(P), k(A), k(B), k(C), k(D),
                        k(A), k(P), pa, k(A), k(B), ab,
                        k(P), k(C), pc, k(C), k(D), cd)


def oila_F(ab, ed, dc):
    """23--26: kesishuvchi ikki aylana va ularning umumiy tashqi urinmasi.

    D, C -- aylanalar kesishmasi (umumiy vatar). E -- vatar davomining
    urinma bilan kesishishi; urinma tegish nuqtalari A va B. Hamma
    nuqta hisoblanadi, shuning uchun `EA = EB = sqrt(ED*EC)` chizmada
    ham aynan bajariladi.
    """
    O1, r1 = (0.0, 0.0), 1.50
    O2, r2 = (1.60, -0.45), 0.85
    dx, dy = O2[0] - O1[0], O2[1] - O1[1]
    d = math.hypot(dx, dy)
    # aylanalar kesishmasi
    a = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a)
    Mx, My = O1[0] + a * dx / d, O1[1] + a * dy / d
    D = (Mx - h * dy / d, My + h * dx / d)      # yuqoridagi kesishma
    C = (Mx + h * dy / d, My - h * dx / d)      # pastdagi kesishma
    # tashqi gomotetiya markazi -> umumiy tashqi urinma
    H = ((r1 * O2[0] - r2 * O1[0]) / (r1 - r2),
         (r1 * O2[1] - r2 * O1[1]) / (r1 - r2))
    A = urinma_nuqta(O1, r1, H, chap=True)
    B = urinma_nuqta(O2, r2, H, chap=True)
    # E: DC to'g'ri chizig'i bilan AB urinmasining kesishishi
    ux, uy = C[0] - D[0], C[1] - D[1]
    vx, vy = B[0] - A[0], B[1] - A[1]
    det = ux * (-vy) - (-vx) * uy
    t = ((A[0] - D[0]) * (-vy) - (-vx) * (A[1] - D[1])) / det
    E = (D[0] + t * ux, D[1] + t * uy)
    P1 = (A[0] - 0.5 * vx, A[1] - 0.5 * vy)
    P2 = (B[0] + 0.5 * vx, B[1] + 0.5 * vy)
    Cq = (C[0] + (C[0] - D[0]) * 0.10, C[1] + (C[1] - D[1]) * 0.10)
    return r"""\begin{tikzpicture}[scale=0.78]
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] %s -- %s;
\draw[chiz] %s -- %s;

uqta{%s}
uqta{%s}
uqta{%s}
uqta{%s}
\lb{%s}{(-0.1,0.24)}{$A$} \lb{%s}{(0.16,0.2)}{$B$}
\lb{%s}{(0.26,0.02)}{$D$} \lb{%s}{(0.08,-0.26)}{$C$}
\lb{%s}{(-0.26,0.14)}{$E$}
\lbm{%s}{%s}{(0.1,0.32)}{%s}
\lbm{%s}{%s}{(0.28,0)}{%s}
\lbm{%s}{%s}{(-0.28,0)}{%s}
\end{tikzpicture}""" % (
        k(O1), r1, k(O2), r2, k(P1), k(P2), k(E), k(Cq),
        k(A), k(B), k(D), k(C),
        k(A), k(B), k(D), k(C), k(E),
        k(A), k(B), ab, k(E), k(D), ed, k(D), k(C), dc)


def oila_G(pa, pd, ae, ce, eb):
    """27--29: PA urinma, P--D--E--C kesuvchi, AB vatari E da kesadi."""
    O, r, P = (0.0, 0.0), 1.55, (3.0, 1.15)
    A = urinma_nuqta(O, r, P, chap=True)
    D, C = ayl_kesish(O, r, P, (-1.0, -0.72))
    E = (0.12, -0.18)
    B = ayl_kesish(O, r, A, (E[0] - A[0], E[1] - A[1]))[1]
    return r"""\begin{tikzpicture}[scale=0.62]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(0.2,0.18)}{$P$} \lb{%s}{(-0.06,0.26)}{$A$}
\lb{%s}{(0.26,0.06)}{$D$} \lb{%s}{(-0.24,-0.12)}{$C$}
\lb{%s}{(0.24,0.12)}{$E$} \lb{%s}{(0.24,-0.14)}{$B$}
\lbm{%s}{%s}{(0,0.28)}{%s} \lbm{%s}{%s}{(0.3,0.06)}{%s}
\lbm{%s}{%s}{(-0.3,0)}{%s} \lbm{%s}{%s}{(-0.3,0)}{%s}
\lbm{%s}{%s}{(0.26,0)}{%s}
\end{tikzpicture}""" % (r, k(A), k(P), k(P), k(C), k(A), k(B),
                        k(A), k(B), k(C), k(D), k(E),
                        k(P), k(A), k(D), k(C), k(E), k(B),
                        k(A), k(P), pa, k(P), k(D), pd,
                        k(A), k(E), ae, k(C), k(E), ce, k(E), k(B), eb)


def oila_H(pa, pb, bc, pd, de):
    """30--31: PA urinma va P dan ikkita kesuvchi."""
    O, r, P = (0.0, 0.0), 1.5, (3.05, 1.15)
    A = urinma_nuqta(O, r, P, chap=True)
    B, C = ayl_kesish(O, r, P, (-1.0, -0.10))
    D, E = ayl_kesish(O, r, P, (-1.0, -0.75))
    return r"""\begin{tikzpicture}[scale=0.62]
\draw[chiz] (0,0) circle (%s);
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(0.2,0.18)}{$P$} \lb{%s}{(-0.04,0.26)}{$A$}
\lb{%s}{(0.04,0.26)}{$B$} \lb{%s}{(-0.26,0.02)}{$C$}
\lb{%s}{(0.24,0.1)}{$D$} \lb{%s}{(-0.1,-0.26)}{$E$}
\lbm{%s}{%s}{(0,0.28)}{%s} \lbm{%s}{%s}{(0.05,0.26)}{%s}
\lbm{%s}{%s}{(0,-0.28)}{%s} \lbm{%s}{%s}{(0.3,0.04)}{%s}
\lbm{%s}{%s}{(0.3,0)}{%s}
\end{tikzpicture}""" % (r, k(A), k(P), k(P), k(C), k(P), k(E),
                        k(A), k(B), k(C), k(D), k(E),
                        k(P), k(A), k(B), k(C), k(D), k(E),
                        k(A), k(P), pa, k(P), k(B), pb, k(B), k(C), bc,
                        k(P), k(D), pd, k(D), k(E), de)


def oila_I(pb, pa, cd):
    """32--35: katta aylana + unga ichki urinuvchi kichik aylana."""
    R, rr = 1.55, 0.62
    O1 = (0.0, 0.0)
    A = (0.0, -R)                       # ikkala aylananing urinish nuqtasi
    O2 = (0.0, -R + rr)
    P = (A[0] - 2.05, A[1])             # PA gorizontal urinma
    # P dan kichik aylanaga IKKINCHI urinma: u katta aylanani B va D da
    # kesadi. Shunda PC = PA tengligi chizmada ham bajariladi.
    C = urinma_nuqta(O2, rr, P, chap=False)   # chap=True gorizontal urinmani (A ni) qaytaradi
    B, D = ayl_kesish(O1, R, P, (C[0] - P[0], C[1] - P[1]))
    return r"""\begin{tikzpicture}[scale=0.66]
\draw[chiz] %s circle (%s);
\draw[chiz] %s circle (%s);
\draw[chiz] %s -- (%s,%s);
\draw[chiz] %s -- %s;
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(-0.22,-0.14)}{$P$} \lb{%s}{(0.06,-0.26)}{$A$}
\lb{%s}{(-0.14,0.22)}{$B$} \lb{%s}{(0.16,-0.18)}{$C$} \lb{%s}{(0.22,0.1)}{$D$}
\lbm{%s}{%s}{(0,-0.28)}{%s} \lbm{%s}{%s}{(-0.26,0.04)}{%s}
\lbm{%s}{%s}{(0.2,0.18)}{%s}
\end{tikzpicture}""" % (k(O1), R, k(O2), rr,
                        k(P), round(A[0] + 0.55, 3), round(A[1], 3),
                        k(P), k(D),
                        k(A), k(B), k(C), k(D), k(P),
                        k(P), k(A), k(B), k(C), k(D),
                        k(P), k(A), pa, k(P), k(B), pb, k(C), k(D), cd)


def _ikki_ayl_chiziqda(r1, r2):
    """Umumiy to'g'ri chiziqqa urinuvchi, o'zaro tashqi urinuvchi ikki aylana."""
    d = 2 * math.sqrt(r1 * r2)
    return (0.0, r1), (d, r2), d


def oila_J(r1, r2, lab_r1, lab_r2, lab_ab):
    """36--41: chiziqqa urinuvchi ikki aylana; A, B -- tegish nuqtalari."""
    m = 1.6 / max(r1, r2)
    R1, R2 = r1 * m, r2 * m
    O1, O2, d = _ikki_ayl_chiziqda(R1, R2)
    return r"""\begin{tikzpicture}[scale=0.80]
\draw[chiz] (%s,%s) -- (%s,%s);
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] %s -- (%s,0);  \draw[chiz] %s -- (%s,0);
\tburT{(%s,0)}{%s}{(%s,0)} \tburT{(%s,0)}{%s}{(%s,0)}
\nuqta{%s}\nuqta{%s}
\lb{%s}{(0.16,0.1)}{$O_1$} \lb{%s}{(0.18,0.1)}{$O_2$}
\lb{(%s,0)}{(0,-0.24)}{$A$} \lb{(%s,0)}{(0,-0.24)}{$B$}
\lbm{%s}{(%s,0)}{(-0.2,0)}{%s} \lbm{%s}{(%s,0)}{(-0.2,0)}{%s}
\lb{(%s,0)}{(0,-0.24)}{%s}
\end{tikzpicture}""" % (
        -0.9, 0, round(d + 0.9, 3), 0, k(O1), round(R1, 3), k(O2), round(R2, 3),
        k(O1), 0, k(O2), round(d, 3),
        0, k(O1), round(d, 3), round(d, 3), k(O2), 0,
        k(O1), k(O2), k(O1), k(O2), 0, round(d, 3),
        k(O1), 0, lab_r1, k(O2), round(d, 3), lab_r2,
        round(d / 2, 3), lab_ab)


def oila_K(r1, r2, lab_r1, lab_r2, lab_cd):
    """42--44: J oilasi + C (aylanalar urinish nuqtasi) va D (uning asosi)."""
    m = 1.5 / max(r1, r2)
    R1, R2 = r1 * m, r2 * m
    O1, O2, d = _ikki_ayl_chiziqda(R1, R2)
    t = R1 / (R1 + R2)                      # C = O1O2 kesmasini R1:R2 bo'ladi
    C = (O1[0] + t * (O2[0] - O1[0]), O1[1] + t * (O2[1] - O1[1]))
    return r"""\begin{tikzpicture}[scale=0.80]
\draw[chiz] (%s,%s) -- (%s,%s);
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] %s -- %s -- %s;
\draw[chiz] %s -- (%s,0);  \draw[chiz] %s -- (%s,0);  \draw[chiz] %s -- (%s,0);
\tburT{(%s,0)}{%s}{(%s,0)} \tburT{(%s,0)}{%s}{(%s,0)} \tburT{(%s,0)}{%s}{(%s,0)}
\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(-0.02,0.2)}{$O_1$} \lb{%s}{(0.2,0.08)}{$O_2$} \lb{%s}{(0,0.22)}{$C$}
\lb{(%s,0)}{(0,-0.24)}{$A$} \lb{(%s,0)}{(0,-0.24)}{$D$} \lb{(%s,0)}{(0,-0.24)}{$B$}
\lbm{%s}{(%s,0)}{(-0.2,0)}{%s} \lbm{%s}{(%s,0)}{(0.2,0)}{%s}
\lbm{%s}{(%s,0)}{(-0.16,0)}{%s}
\end{tikzpicture}""" % (
        -0.85, 0, round(d + 0.85, 3), 0, k(O1), round(R1, 3), k(O2), round(R2, 3),
        k(O1), k(C), k(O2),
        k(O1), 0, k(O2), round(d, 3), k(C), round(C[0], 3),
        0, k(O1), round(d, 3), round(d, 3), k(O2), 0,
        round(C[0], 3), k(C), round(d, 3),
        k(O1), k(O2), k(C), k(O1), k(O2), k(C),
        0, round(C[0], 3), round(d, 3),
        k(O1), 0, lab_r1, k(O2), round(d, 3), lab_r2,
        k(C), round(C[0], 3), lab_cd)


def oila_L(ac, bc, ab):
    """45--47: tashqi urinuvchi ikki aylana; AC, BC va AB."""
    R1, R2 = 1.15, 0.78
    O1, O2, d = _ikki_ayl_chiziqda(R1, R2)
    t = R1 / (R1 + R2)
    C = (O1[0] + t * (O2[0] - O1[0]), O1[1] + t * (O2[1] - O1[1]))
    return r"""\begin{tikzpicture}[scale=0.85]
\draw[chiz] (%s,%s) -- (%s,%s);
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] (0,0) -- %s -- (%s,0);
\nuqta{(0,0)}\nuqta{(%s,0)}\nuqta{%s}
\lb{(0,0)}{(-0.06,-0.24)}{$A$} \lb{(%s,0)}{(0.06,-0.24)}{$B$}
\lb{%s}{(0.16,0.16)}{$C$}
\lbm{(0,0)}{%s}{(-0.22,0)}{%s} \lbm{(%s,0)}{%s}{(0.22,0)}{%s}
\lb{(%s,0)}{(0,-0.24)}{%s}
\end{tikzpicture}""" % (
        -0.8, 0, round(d + 0.8, 3), 0, k(O1), R1, k(O2), R2,
        k(C), round(d, 3), round(d, 3), k(C),
        round(d, 3), k(C), k(C), ac, round(d, 3), k(C), bc,
        round(d / 2, 3), ab)


def oila_M(lab_ab, lab_ef, lab_cd):
    """48--52: chiziqqa va bir-biriga urinuvchi uchta aylana."""
    R1, R3 = 1.55, 0.62
    R2 = 1.0 / (1 / math.sqrt(R1) + 1 / math.sqrt(R3)) ** 2
    x1 = 0.0
    x3 = x1 + 2 * math.sqrt(R1 * R3)
    x2 = x1 + 2 * math.sqrt(R1 * R2)
    return r"""\begin{tikzpicture}[scale=0.86]
\draw[chiz] (%s,0) -- (%s,0);
\draw[chiz] (%s,%s) circle (%s);
\draw[chiz] (%s,%s) circle (%s);
\draw[chiz] (%s,%s) circle (%s);
\draw[chiz] (%s,%s) -- (%s,0);
\draw[chiz] (%s,%s) -- (%s,0);
\draw[chiz] (%s,%s) -- (%s,0);
\tburT{(%s,0)}{(%s,%s)}{(%s,0)} \tburT{(%s,0)}{(%s,%s)}{(%s,0)}
\nuqta{(%s,%s)}\nuqta{(%s,%s)}\nuqta{(%s,%s)}
\lb{(%s,%s)}{(0,0.22)}{$A$} \lb{(%s,%s)}{(-0.06,0.22)}{$E$} \lb{(%s,%s)}{(0.06,0.22)}{$C$}
\lb{(%s,0)}{(0,-0.24)}{$B$} \lb{(%s,0)}{(-0.02,-0.24)}{$F$} \lb{(%s,0)}{(0.06,-0.24)}{$D$}
\lb{(%s,%s)}{(-0.22,0)}{%s} \lb{(%s,%s)}{(-0.26,0)}{%s} \lb{(%s,%s)}{(0.24,0)}{%s}
\end{tikzpicture}""" % (
        -0.85, round(x3 + 0.9, 3),
        x1, round(R1, 3), round(R1, 3),
        round(x2, 3), round(R2, 3), round(R2, 3),
        round(x3, 3), round(R3, 3), round(R3, 3),
        x1, round(R1, 3), x1,
        round(x2, 3), round(R2, 3), round(x2, 3),
        round(x3, 3), round(R3, 3), round(x3, 3),
        x1, x1, round(R1, 3), round(x3, 3),
        round(x3, 3), round(x3, 3), round(R3, 3), x1,
        x1, round(R1, 3), round(x2, 3), round(R2, 3), round(x3, 3), round(R3, 3),
        x1, round(R1, 3), round(x2, 3), round(R2, 3), round(x3, 3), round(R3, 3),
        x1, round(x2, 3), round(x3, 3),
        x1, round(R1 / 2, 3), lab_ab,
        round(x2, 3), round(R2 / 2, 3), lab_ef,
        round(x3, 3), round(R3 / 2, 3), lab_cd)


def oila_N(ab, cd):
    """53--54: burchakka ichki chizilgan ikkita aylana."""
    # Burchak uchi S=(0,0), tomonlari +-`yarim`. Burchakka ichki chizilgan
    # aylananing markazi bissektrisada, uchdan r/sin(yarim) masofada yotadi.
    R1, R2 = 1.15, 0.52
    yarim = math.radians(15)
    O1 = (R1 / math.sin(yarim), 0.0)
    O2 = (R2 / math.sin(yarim), 0.0)
    # Tegish nuqtasi -- markazning tomonga proyeksiyasi
    A = (O2[0] * math.cos(yarim) ** 2, O2[0] * math.cos(yarim) * math.sin(yarim))
    B = (O1[0] * math.cos(yarim) ** 2, O1[0] * math.cos(yarim) * math.sin(yarim))
    C = (A[0], -A[1])
    D = (B[0], -B[1])
    uz = max(O1[0], O2[0]) + 1.3
    return r"""\begin{tikzpicture}[scale=0.40]
\draw[chiz] (0,0) -- (%s,%s);  \draw[chiz] (0,0) -- (%s,%s);
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(-0.1,0.42)}{$A$} \lb{%s}{(0.16,0.4)}{$B$}
\lb{%s}{(-0.1,-0.42)}{$C$} \lb{%s}{(0.16,-0.4)}{$D$}
\lbm{%s}{%s}{(0,0.44)}{%s} \lbm{%s}{%s}{(0,-0.44)}{%s}
\end{tikzpicture}""" % (
        round(uz * math.cos(yarim), 3), round(uz * math.sin(yarim), 3),
        round(uz * math.cos(yarim), 3), round(-uz * math.sin(yarim), 3),
        k(O1), round(R1, 3), k(O2), round(R2, 3),
        k(A), k(B), k(C), k(D), k(A), k(B), k(C), k(D),
        k(A), k(B), ab, k(C), k(D), cd)


def oila_O(r1, r2, lab_r1, lab_r2, lab_bd):
    """55--56: bir chiziqqa urinuvchi ikki aylana (BD berilgan)."""
    m = 1.5 / max(r1, r2)
    R1, R2 = r1 * m, r2 * m
    return r"""\begin{tikzpicture}[scale=0.86]
\draw[chiz] (%s,0) -- (%s,0);
\draw[chiz] (0,%s) circle (%s);  \draw[chiz] (%s,%s) circle (%s);
\draw[chiz] (0,%s) -- (0,0);  \draw[chiz] (%s,%s) -- (%s,0);
\tburT{(0,0)}{(0,%s)}{(%s,0)} \tburT{(%s,0)}{(%s,%s)}{(0,0)}
\nuqta{(0,%s)}\nuqta{(%s,%s)}
\lb{(0,%s)}{(0.06,0.2)}{$A$} \lb{(%s,%s)}{(0.08,0.2)}{$C$}
\lb{(0,0)}{(0,-0.24)}{$B$} \lb{(%s,0)}{(0,-0.24)}{$D$}
\lb{(0,%s)}{(-0.2,0)}{%s} \lb{(%s,%s)}{(-0.2,0)}{%s}
\lb{(%s,0)}{(0,-0.24)}{%s}
\end{tikzpicture}""" % (
        -1.9, 5.2, round(R1, 3), round(R1, 3), 4.0, round(R2, 3), round(R2, 3),
        round(R1, 3), 4.0, round(R2, 3), 4.0,
        round(R1, 3), 4.0, 4.0, 4.0, round(R2, 3),
        round(R1, 3), 4.0, round(R2, 3),
        round(R1, 3), 4.0, round(R2, 3), 4.0,
        round(R1 / 2, 3), lab_r1, 4.0, round(R2 / 2, 3), lab_r2,
        2.0, lab_bd)


def oila_P(r1, r2, lab_r1, lab_r2, lab_ab):
    """57--59: ikki aylananing UMUMIY ICHKI urinmasi."""
    m = 1.3 / max(r1, r2)
    R1, R2 = r1 * m, r2 * m
    L = 3.4                                  # urinma uzunligi (chizmada)
    d = math.hypot(L, R1 + R2)
    O1, O2 = (0.0, 0.0), (d, 0.0)
    ang = math.atan2(R1 + R2, L)
    A = (R1 * math.sin(ang), -R1 * math.cos(ang))
    B = (d - R2 * math.sin(ang), R2 * math.cos(ang))
    yon = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    P1 = (A[0] - 0.55 * yon[0], A[1] - 0.55 * yon[1])
    P2 = (B[0] + 0.55 * yon[0], B[1] + 0.55 * yon[1])
    return r"""\begin{tikzpicture}[scale=0.62]
\draw[chiz] %s circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] %s -- %s;
\draw[chiz] %s -- %s;  \draw[chiz] %s -- %s;
\tburT{%s}{%s}{%s} \tburT{%s}{%s}{%s}
\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{%s}{(-0.24,0.04)}{$O_1$} \lb{%s}{(0.26,0.04)}{$O_2$}
\lb{%s}{(0.02,-0.26)}{$A$} \lb{%s}{(-0.02,0.26)}{$B$}
\lbm{%s}{%s}{(0.22,0.06)}{%s} \lbm{%s}{%s}{(-0.2,0.06)}{%s}
\lbm{%s}{%s}{(0.06,0.28)}{%s}
\end{tikzpicture}""" % (
        k(O1), round(R1, 3), k(O2), round(R2, 3), k(P1), k(P2),
        k(O1), k(A), k(O2), k(B),
        k(A), k(O1), k(B), k(B), k(O2), k(A),
        k(O1), k(O2), k(A), k(B), k(O1), k(O2), k(A), k(B),
        k(O1), k(A), lab_r1, k(O2), k(B), lab_r2, k(A), k(B), lab_ab)


def oila_Q(R, r, lab_R, lab_r, lab_cb):
    """60--62: AB diametrga va katta aylanaga ichki urinuvchi kichik aylana."""
    m = 1.85 / R
    RR, rr = R * m, r * m
    O1 = (0.0, 0.0)
    dx = math.sqrt((RR - rr) ** 2 - rr * rr)
    O2 = (dx, rr)
    C = (dx, 0.0)
    D = (O1[0] + RR * O2[0] / (RR - rr), O1[1] + RR * O2[1] / (RR - rr))
    return r"""\begin{tikzpicture}[scale=0.78]
\draw[chiz] (0,0) circle (%s);  \draw[chiz] %s circle (%s);
\draw[chiz] (%s,0) -- (%s,0);
\draw[chiz] %s -- %s;
\nuqta{(0,0)}\nuqta{%s}\nuqta{(%s,0)}\nuqta{%s}\nuqta{(%s,0)}\nuqta{(%s,0)}
\lb{(0,0)}{(0,-0.24)}{$O_1$} \lb{%s}{(-0.24,0)}{$O_2$}
\lb{(%s,0)}{(-0.26,0)}{$A$} \lb{(%s,0)}{(0.26,0)}{$B$}
\lb{(%s,0)}{(-0.06,-0.24)}{$C$} \lb{%s}{(0.16,0.18)}{$D$}
\lb{(%s,0)}{(0,-0.26)}{%s} \lbm{%s}{%s}{(0.16,0.16)}{%s}
\lb{(%s,0)}{(0,-0.26)}{%s}
\end{tikzpicture}""" % (
        round(RR, 3), k(O2), round(rr, 3), round(-RR, 3), round(RR, 3),
        k(O2), k(D), k(O2), round(dx, 3), k(D), round(-RR, 3), round(RR, 3),
        k(O2), round(-RR, 3), round(RR, 3), round(dx, 3), k(D),
        round(-RR / 2, 3), lab_R, k(O2), k(D), lab_r,
        round((dx + RR) / 2, 3), lab_cb)


def oila_R(ad, db, lab_chap, lab_ong, lab_cd, boya=False):
    """63--68: arbelos -- AB yarim doira, AD va DB yarim doiralari."""
    m = 3.4 / (ad + db)
    a, b = ad * m, db * m
    R, r1, r2 = (a + b) / 2, a / 2, b / 2
    A, B = (0.0, 0.0), (a + b, 0.0)
    O, O1, O2 = (R, 0.0), (r1, 0.0), (a + r2, 0.0)
    D = (a, 0.0)
    C = (a, math.sqrt(a * b))
    boyash = ""
    if boya:
        boyash = (r"\fill[boya] (0,0) arc (180:0:%s) -- cycle;"
                  r"\fill[white] (0,0) arc (180:0:%s) -- cycle;"
                  r"\fill[white] (%s,0) arc (180:0:%s) -- cycle;"
                  % (round(R, 3), round(r1, 3), round(a, 3), round(r2, 3)))
    lab = ""
    if lab_chap:
        lab += r"\lbm{%s}{%s}{(0,0.22)}{%s}" % (k(O1), k(D), lab_chap)
    if lab_ong:
        lab += r"\lbm{%s}{%s}{(0,0.22)}{%s}" % (k(D), k(B), lab_ong)
    return r"""\begin{tikzpicture}[scale=0.62]
%s
\draw[chiz] (0,0) arc (180:0:%s);
\draw[chiz] (0,0) arc (180:0:%s);
\draw[chiz] (%s,0) arc (180:0:%s);
\draw[chiz] (0,0) -- (%s,0);
\draw[chiz] %s -- %s;
\tburT{%s}{%s}{%s}
\nuqta{(0,0)}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}\nuqta{%s}
\lb{(0,0)}{(-0.04,-0.28)}{$A$} \lb{%s}{(0.08,-0.28)}{$B$}
\lb{%s}{(-0.2,0.2)}{$D$} \lb{%s}{(0.06,0.26)}{$C$}
\lb{%s}{(0,-0.28)}{$O_1$} \lb{%s}{(0,-0.28)}{$O_2$}
%s\lbm{%s}{%s}{(0.2,0)}{%s}
\end{tikzpicture}""" % (
        boyash, round(R, 3), round(r1, 3), round(a, 3), round(r2, 3),
        round(a + b, 3), k(D), k(C), k(D), k(C), k(B),
        k(B), k(D), k(C), k(O1), k(O2), k(B), k(D), k(C), k(O1), k(O2),
        lab, k(D), k(C), lab_cd)


# ── masalalar ro'yxati ─────────────────────────────────────────
# (raqam, matn, chizma yoki None)
def masalalar():
    m = []
    A = [(1, "6", "12", "4", "$x$", "$AB$ va $CD$ vatarlar; $CE=6$; $ED=12$; $AE=4$; $BE=x=\\,$?"),
         (2, "5", "12", "6", "$x$", "$AB$ va $CD$ vatarlar; $CE=5$; $ED=12$; $AE=6$; $EB=x=\\,$?"),
         (3, "4", "12", "3", "$x$", "$AB$ va $CD$ vatarlar; $CE=4$; $ED=12$; $AE=3$; $EB=x=\\,$?"),
         (4, "5", "$x-1$", "4", "$x+2$", "$AB$ va $CD$ vatarlar; $CE=5$; $ED=x-1$; $AE=4$; $EB=x+2$; $x=\\,$?"),
         (5, "4", "$x-2$", "3", "$x+3$", "$AB$ va $CD$ vatarlar; $CE=4$; $ED=x-2$; $AE=3$; $EB=x+3$; $x=\\,$?"),
         (6, "6", "$x-3$", "5", "$x+2$", "$AB$ va $CD$ vatarlar; $CE=6$; $ED=x-3$; $AE=5$; $EB=x+2$; $x=\\,$?")]
    for no, ce, ed, ae, eb, matn in A:
        m.append((no, matn, oila_A(ae, ed, ce, eb)))

    B = [(7, 3, 9, 6, "$x$", "$y$", "$AE=3$; $EF=9$; $FB=6$; $x=\\,$?"),
         (8, 2, 8, 8, "$x$", "$y$", "$AE=2$; $EF=8$; $FB=8$; $y=\\,$?"),
         (9, 3, 12, 6, "6", "$x$", "$AE=3$; $CE=6$; $FB=6$; $DF=x=\\,$?"),
         (10, 8, 12, 6, "12", "$x$", "$AE=8$; $CE=12$; $FB=6$; $DF=x=\\,$?")]
    for no, ae, ef, fb, ce, df, matn in B:
        m.append((no, matn, oila_B(ae, ef, fb, ce, df)))

    m.append((11, "$PA$ va $PB$ urinmalar. $PA=6$; $PB=x=\\,$?", oila_C("6", "$x$")))
    m.append((12, "$PA$ va $PB$ urinmalar. $PA=2x-3$; $PB=3x-10$; $PA=\\,$?",
              oila_C("$2x-3$", "$3x-10$")))

    D = [(13, "$x$", "6", "2", "$PB=6$; $BC=2$; $PA=x=\\,$?"),
         (14, "$x$", "4", "5", "$PB=4$; $BC=5$; $PA=x=\\,$?"),
         (15, "6", "3", "$x$", "$PA=6$; $PB=3$; $BC=x=\\,$?"),
         (16, "10", "5", "$x$", "$PA=10$; $PB=5$; $BC=x=\\,$?"),
         (17, "12", "$x$", "10", "$PA=12$; $BC=10$; $PB=x=\\,$?"),
         (18, "12", "$x$", "7", "$PA=12$; $BC=7$; $PB=x=\\,$?")]
    for no, pa, pb, bc, matn in D:
        m.append((no, matn, oila_D(pa, pb, bc)))

    E = [(19, "3", "$x$", "4", "5", "$PA=3$; $PC=4$; $CD=5$; $AB=x=\\,$?"),
         (20, "6", "6", "$x$", "1", "$PA=6$; $AB=6$; $CD=1$; $PC=x=\\,$?"),
         (21, "$x$", "6", "$x+1$", "3", "$AB=6$; $CD=3$; $PA=x$; $PC=x+1$;\\ \\ $x=\\,$?"),
         (22, "$x$", "4", "3", "$x+1$", "$AB=4$; $PC=3$; $PA=x$; $CD=x+1$; $BP=\\,$?")]
    for no, pa, ab, pc, cd, matn in E:
        m.append((no, matn, oila_E(pa, ab, pc, cd)))

    F = [(23, "$x$", "4", "5", "$ED=4$; $DC=5$; $AB=x=\\,$?"),
         (24, "$x$", "8", "10", "$ED=8$; $DC=10$; $AB=x=\\,$?"),
         (25, "12", "4", "$x$", "$ED=4$; $AB=12$; $DC=x=\\,$?"),
         (26, "20", "5", "$x$", "$ED=5$; $AB=20$; $DC=x=\\,$?")]
    for no, ab, ed, dc, matn in F:
        m.append((no, matn, oila_F(ab, ed, dc)))

    G = [(27, "6", "3", "16", "4", "$x$",
          "$PA=6$; $PD=3$; $AE=16$; $CE=4$; $EB=x=\\,$?"),
         (28, "12", "8", "$x$", "6", "3",
          "$PA=12$; $PD=8$; $CE=6$; $EB=3$; $AE=x=\\,$?"),
         (29, "8", "4", "$x+2$", "4", "$x$",
          "$PA=8$; $PD=4$; $CE=4$; $AE=x+2$; $EB=x$; $x=\\,$?")]
    for no, pa, pd, ae, ce, eb, matn in G:
        m.append((no, matn, oila_G(pa, pd, ae, ce, eb)))

    m.append((30, "$PB=4$; $PD=3$; $DE=9$; $PA=x$; $BC=y$; $x+y=\\,$?",
              oila_H("$x$", "4", "$y$", "3", "9")))
    m.append((31, "$PB=9$; $BC=7$; $PD=8$; $PA=x$; $DE=y$; $x+y=\\,$?",
              oila_H("$x$", "9", "7", "8", "$y$")))

    I = [(32, "8", "12", "$x$", "$PB=8$; $PA=12$; $CD=x=\\,$?"),
         (33, "4", "10", "$x$", "$PB=4$; $PA=10$; $CD=x=\\,$?"),
         (34, "6", "8", "$x$", "$BC=6$; $PA=8$; $CD=x=\\,$?"),
         (35, "6", "9", "$x$", "$BC=6$; $PA=9$; $CD=x=\\,$?")]
    for no, pb, pa, cd, matn in I:
        # 34--35 da PB emas, BC berilgan -- yorliq B va C orasiga qo'yiladi
        m.append((no, matn, oila_I(pb, pa, cd)))

    J = [(36, 9, 4, "9", "4", "$x$", "$O_1A=9$;\\ \\ $O_2B=4$; $AB=x=\\,$?"),
         (37, 16, 4, "16", "4", "$x$", "$O_1A=16$;\\ \\ $O_2B=4$; $AB=x=\\,$?"),
         (38, 25, 16, "25", "16", "$x$", "$O_1A=25$;\\ \\ $O_2B=16$; $AB=x=\\,$?"),
         (39, 10, 2.5, "10", "$x$", "10", "$O_1A=10$; $AB=10$;\\ \\ $O_2B=x=\\,$?"),
         (40, 8, 4.5, "8", "$x$", "12", "$O_1A=8$; $AB=12$;\\ \\ $O_2B=x=\\,$?"),
         (41, 6, 8 / 3, "6", "$x$", "8", "$O_1A=6$; $AB=8$;\\ \\ $O_2B=x=\\,$?")]
    for no, r1, r2, l1, l2, lab, matn in J:
        m.append((no, matn, oila_J(r1, r2, l1, l2, lab)))

    K = [(42, 6, 4, "6", "4", "$x$", "$O_1A=6$;\\ \\ $O_2B=4$; $CD=x=\\,$?"),
         (43, 10, 8, "10", "8", "$x$", "$O_1A=10$;\\ \\ $O_2B=8$; $CD=x=\\,$?"),
         (44, 12, 9, "12", "9", "$x$", "$O_1A=12$;\\ \\ $O_2B=9$; $CD=x=\\,$?")]
    for no, r1, r2, l1, l2, lab, matn in K:
        m.append((no, matn, oila_K(r1, r2, l1, l2, lab)))

    L = [(45, "4", "3", "$x$", "$AC=4$; $BC=3$; $AB=x=\\,$?"),
         (46, "10", "8", "$x$", "$AC=10$; $BC=8$; $AB=x=\\,$?"),
         (47, "16", "12", "$x$", "$AC=16$; $BC=12$; $AB=x=\\,$?")]
    for no, ac, bc, ab, matn in L:
        m.append((no, matn, oila_L(ac, bc, ab)))

    M = [(48, "4", "$x$", "1", "$AB=4$; $CD=1$; $EF=x=\\,$?"),
         (49, "9", "$x$", "4", "$AB=9$; $CD=4$; $EF=x=\\,$?"),
         (50, "16", "$x$", "9", "$AB=16$; $CD=9$; $EF=x=\\,$?"),
         (51, "16", "$\\frac{16}{9}$", "$x$",
          "$AB=16$; $EF=\\dfrac{16}{9}$; $CD=x=\\,$?"),
         (52, "$x$", "$\\frac{9}{16}$", "1",
          "$EF=\\dfrac{9}{16}$; $CD=1$; $AB=x=\\,$?")]
    for no, ab, ef, cd, matn in M:
        m.append((no, matn, oila_M(ab, ef, cd)))

    m.append((53, "$AB=8$; $CD=2x-4$; $x=\\,$?", oila_N("8", "$2x-4$")))
    m.append((54, "$AB=3x+4$; $CD=4x-6$; $x=\\,$?", oila_N("$3x+4$", "$4x-6$")))

    m.append((55, "$AB=10$; $CD=3$; $BD=24$; $AC=\\,$?", oila_O(10, 3, "10", "3", "24")))
    m.append((56, "$AB=20$; $CD=11$; $BD=40$; $AC=\\,$?", oila_O(20, 11, "20", "11", "40")))

    P = [(57, 10, 6, "10", "6", "16", "$O_1A=10$;\\ \\ $O_2B=6$; $AB=16$;\\ \\ $O_1O_2=\\,$?"),
         (58, 8, 6, "8", "6", "14", "$O_1A=8$;\\ \\ $O_2B=6$; $AB=14$;\\ \\ $O_1O_2=\\,$?"),
         (59, 9, 3, "9", "3", "18", "$O_1A=9$;\\ \\ $O_2B=3$; $AB=18$;\\ \\ $O_1O_2=\\,$?")]
    for no, r1, r2, l1, l2, lab, matn in P:
        m.append((no, matn, oila_P(r1, r2, l1, l2, lab)))

    Q = [(60, 18, 5, "18", "5", "$x$", "$O_1A=18$;\\ \\ $O_2D=5$; $CB=x=\\,$?"),
         (61, 16, 6, "16", "6", "$x$", "$O_1A=16$;\\ \\ $O_2D=6$; $CB=x=\\,$?"),
         (62, 32, 7, "32", "7", "$x$", "$O_1A=32$;\\ \\ $O_2D=7$; $O_1C=x=\\,$?")]
    for no, R, r, l1, l2, lab, matn in Q:
        m.append((no, matn, oila_Q(R, r, l1, l2, lab)))

    R = [(63, 18, 8, "9", "4", "$x$", "$O_1D=9$;\\ \\ $O_2B=4$; $CD=x=\\,$?"),
         (64, 32, 18, "16", "9", "$x$", "$O_1D=16$;\\ \\ $O_2B=9$; $CD=x=\\,$?"),
         (65, 48, 12, "$x$", "6", "24", "$CD=24$;\\ \\ $O_2B=6$;\\ \\ $O_1A=x=\\,$?")]
    for no, ad, db, l1, l2, lcd, matn in R:
        m.append((no, matn, oila_R(ad, db, l1, l2, lcd)))

    S = [(66, 32, 8, "16", "$CD=16$; Bo'yalgan soha yuzini toping"),
         (67, 36, 16, "24", "$CD=24$; Bo'yalgan soha yuzini toping"),
         (68, 32, 12.5, "20", "$CD=20$; Bo'yalgan soha yuzini toping")]
    for no, ad, db, lcd, matn in S:
        m.append((no, matn, oila_R(ad, db, "", "", lcd, boya=True)))

    matnli = [
        (69, "Aylanadagi $AB$ va $CD$ vatarlar $E$ nuqtada kesishadi. "
             "Agar $AE=6$; $BE=12$; $CE=4$ bo'lsa, $DE$ kesma uzunligini toping."),
        (70, "Aylana tashqarisidagi $A$ nuqtadan aylanaga $AB$ urinma va $ACD$ "
             "kesuvchi o'tkazilgan. Agar $AC=4$; $CD=5$ bo'lsa, $AB$ urinma "
             "uzunligini toping."),
        (71, "Aylana tashqarisidagi $A$ nuqtadan aylanaga $ABC$ va $ADE$ "
             "kesuvchilar o'tkazilgan. Agar $AB=6$; $BC=12$; $AD=4$ bo'lsa, "
             "$DE$ kesma uzunligini toping."),
        (72, "Aylana tashqarisidagi $A$ nuqtadan aylanaga $AB$ urinma va $ACD$ "
             "kesuvchi o'tkazilgan. Agar $AB=2\\sqrt{6}$; $AC=2CD$ bo'lsa, "
             "$AD$ ni toping."),
        (73, "Aylana tashqarisidagi $A$ nuqtadan aylanaga o'tkazilgan urinmalar "
             "orasidagi burchak $120^{\\circ}$ ga teng. Agar urinmaning uzunligi "
             "$12$ ga teng bo'lsa, $A$ nuqtadan aylana markazigacha bo'lgan "
             "masofani toping."),
        (74, "Aylananing $AB$ vatari $CD$ vatarining o'rtasidan o'tadi. Agar "
             "$AB=20$ va $CD=16$ bo'lsa, $AB$ vatar kesishish nuqtasida qanday "
             "uzunlikdagi kesmalarga ajraladi?"),
        (75, "Aylanada ko'rsatilgan tartibda $A$; $C$; $B$; $D$ nuqtalar olingan. "
             "$AB$ va $CD$ vatarlar $E$ nuqtada kesishadi. Agar $AB=11$; $CD=10$ "
             "va $AE+CE=7$ bo'lsa, $BE$ kesma uzunligini toping."),
        (76, "Aylanaga undan tashqaridagi $A$ nuqtadan $ABC$ va $ADE$ kesuvchilar "
             "o'tkazildi. Agar biror $x$ soni uchun $AB=x$; $BC=7x+2$; $AD=x+1$ "
             "va $DE=4x+1$ tengliklar o'rinli bo'lsa, $A$ nuqtadan aylanaga "
             "o'tkazilgan urinma uzunligini toping."),
        (77, "Radiuslari $8$ va $18$ ga teng aylanalar o'zaro tashqi ravishda "
             "urinadi. Bu aylanalarning umumiy tashqi urinmasi uzunligini toping."),
        (78, "Markazlari orasidagi masofa $12$ ga, radiuslari $3$ va $6$ ga teng "
             "bo'lgan aylanalarning umumiy ichki urinmasi uzunligini hisoblang."),
        (79, "Radiuslari $5$ va $25$ ga teng aylanalar markazlari orasidagi masofa "
             "$29$ ga teng. Bu aylanalarning umumiy tashqi urinmasi uzunligini "
             "toping."),
        (80, "Aylana tashqarisidagi $A$ nuqtadan aylanaga $ABC$ kesuvchi va $AD$ "
             "urinma o'tkazilgan. Agar $AD:AB=4:1$ va $BC=4AD-1$ tengliklar "
             "o'rinli bo'lsa, $AB$ kesma uzunligini toping."),
    ]
    for no, matn in matnli:
        m.append((no, matn, None))

    iqtidorli = [
        (81, "Aylana tashqarisidagi $K$ nuqtadan aylanaga $KAB$ va $KCD$ "
             "kesuvchilar o'tkazilgan. Agar $\\dfrac{KA}{KC}=\\dfrac{1}{2}$ va "
             "$\\dfrac{KC}{BA}=\\dfrac{2}{15}$ bo'lsa, $\\dfrac{KD}{AB}$ ni toping."),
        (82, "Katetlarining uzunliklari $15$ va $20$ ga teng bo'lgan to'g'ri "
             "burchakli uchburchakning katetlarini diametr qilib aylanalar "
             "yasalgan. Bu aylanalarning umumiy vatari uzunligini hisoblang."),
        (83, "Radiusi $5$ ga teng bo'lgan aylanaga undan tashqaridagi $A$ nuqtadan "
             "$AB$ va $AC$ urinmalar o'tkazildi. Agar aylana markazidan $BC$ "
             "vatargacha masofa $3$ ga teng bo'lsa, aylana markazidan $A$ "
             "nuqtagacha masofani toping."),
        (84, "$AB$ diametrli aylana tashqarisida $C$ nuqta olingan. $AC$ va $BC$ "
             "kesmalar aylanani mos ravishda $D$ va $E$ nuqtalarda kesadi. Agar "
             "$AC=6$; $BD=4$; $AE=3$ bo'lsa, $BC$ kesma uzunligini toping."),
        (85, "Radiuslari nisbati $10:17$ kabi bo'lgan ikkita kesishuvchi aylana "
             "markazlarini tutashtiruvchi kesma aylanalarning umumiy vatari "
             "orqali uzunliklari $6$ va $15$ ga teng ikkita kesmaga bo'linadi. "
             "Aylanalarning umumiy vatari uzunligini toping."),
        (86, "Ikkita aylana $A$ va $B$ nuqtalarda kesishadi. $AD$ va $AE$ kesmalar "
             "bu aylanalarga urinmalardir. Bunda $D$; $E$ nuqtalar aylanalarda "
             "yotadi. Agar $BD=4BE$ bo'lsa, $AD:AE$ nisbatni toping."),
    ]
    for no, matn in iqtidorli:
        m.append((no, matn, None))
    return m


# Kitobning 270-betidagi JAVOBLAR kaliti (aynan ko'chirilgan)
KALIT = [
    "18", "10", "16", "13", "17", "28", "$3\\sqrt{5}$", "$4\\sqrt{5}$",
    "$3\\sqrt{6}$", "$2\\sqrt{30}$", "6", "11", "$4\\sqrt{3}$", "6", "9", "15",
    "8", "9", "9", "8", "4", "7", "12", "24", "5", "15", "$\\dfrac{5}{4}$", "8",
    "$\\sqrt{33}-1$", "11", "22", "6", "15", "24", "18", "12", "16", "40",
    "2,5", "4,5", "$\\dfrac{8}{3}$", "4,8", "$\\dfrac{80}{9}$",
    "$\\dfrac{72}{7}$", "5", "$2\\sqrt{41}$", "20", "$\\dfrac{4}{9}$",
    "$\\dfrac{36}{25}$", "$\\dfrac{144}{49}$", "4", "9", "6", "10", "25", "41",
    "$16\\sqrt{2}$", "$14\\sqrt{2}$", "$6\\sqrt{13}$", "6", "8", "24", "12",
    "24", "24", "$64\\pi$", "$144\\pi$", "$100\\pi$", "18", "6", "23", "6",
    "24", "4 va 16", "8", "6", "24", "$3\\sqrt{7}$", "21", "1",
    "$\\dfrac{8}{15}$", "12", "$\\dfrac{25}{3}$", "8", "16", "$2:1$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 20-MAVZU
%%  "Vatar, urinma va kesuvchining xossalari" (258–270-betlar, 86 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob20_asl.py
%%
%%  81--86-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi; 69--86 chizmasiz, faqat matn bilan berilgan.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_20-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 20.\ VATAR, URINMA VA KESUVCHINING XOSSALARI}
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
%% DIQQAT: bu fayldagi makroslar argumentni QAVSI BILAN oladi --
%% `\lb{(1,2)}{(0,0.2)}{$A$}` yoki `\lb{(A)}{...}`. Generator
%% koordinatalarni sonli hisoblab, `(x,y)` ko'rinishida beradi.
\newcommand{\tburT}[3]{%
  \fill[usulbg,draw=kul,line width=0.25pt]
    ($#1!0.20cm!#2$)
    -- ($($#1!0.20cm!#2$)+($#1!0.20cm!#3$)-#1$)
    -- ($#1!0.20cm!#3$) -- cycle;}
\newcommand{\lb}[3]{\node[belgi] at ($#1+#2$) {#3};}
\newcommand{\lbm}[4]{\node[belgi] at ($#1!0.5!#2+#3$) {#4};}
\newcommand{\nuqta}[1]{\node[nuq] at #1 {};}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{20.\ Vatar, urinma va kesuvchining xossalari}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 258--270-betlar\ \ ·\ \ 86 masala}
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
        if no == 81:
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
