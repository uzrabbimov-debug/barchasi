# -*- coding: utf-8 -*-
"""Matematika shablonlari: chiziqli, kvadrat va modulli funksiyalar."""
from __future__ import annotations

from .engine import BLUE, Bosqich, GOLD, GREEN, GREY, RED, Shablon, TEAL, WHITE, seg

MV = (-6.2, 6.2, -5.4, 5.4)
XR, YR = (-6, 6), (-5.2, 5.2)
YL = (-5.2, 5.2)


def _ax(cv):
    cv.axes(XR, YR, "x", "y", step=(1, 1))


def _f(cv, t, f, a, b, color, label=None, at=None, w=4, x0=-6, x1=6, dash=False):
    k = seg(t, a, b)
    cv.curve(f, x0, x1, color, w, prog=k, ylim=YL, dash=dash, n=240)
    if label and k >= 1:
        x = at if at is not None else x1 - 0.8
        y = f(x)
        cv.text((x, y), label, color, 17, True, dy=-20)


def _pt(cv, t, a, p, label, color=WHITE, dy=-22, dx=0):
    k = seg(t, a, a + 0.6)
    if k:
        cv.dot(p, color, 7, alpha=int(255 * k))
        cv.text(p, label, color, 16, True, dx=dx, dy=dy, alpha=int(255 * k))


# =================================================================== CHIZIQLI
def _c1(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x + 1, 0.5, 3.0, GOLD, "y = x + 1", at=3.2)
    _pt(cv, t, 3.4, (0, 1), "(0; 1)", dx=36, dy=0)
    _pt(cv, t, 4.2, (-1, 0), "(−1; 0)", dx=-40, dy=-14)


def _c2(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: 0.5 * x, 0.4, 2.0, TEAL, "k = 1/2", at=4.6)
    _f(cv, t, lambda x: x, 2.0, 3.6, GOLD, "k = 1", at=3.8)
    _f(cv, t, lambda x: 2 * x, 3.6, 5.2, BLUE, "k = 2", at=2.2)


def _c3(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: -x, 0.5, 2.5, RED, "k = −1", at=-3.8)
    _f(cv, t, lambda x: -2 * x, 2.5, 4.5, GOLD, "k = −2", at=-2.2)


def _c4(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x + 2, 0.4, 2.0, TEAL, "b = 2", at=-4.5)
    _f(cv, t, lambda x: x, 2.0, 3.6, GOLD, "b = 0", at=-4.0)
    _f(cv, t, lambda x: x - 2, 3.6, 5.2, BLUE, "b = −2", at=-1.4)
    _pt(cv, t, 5.4, (0, 2), "(0; 2)", TEAL, dx=36, dy=0)
    _pt(cv, t, 5.6, (0, -2), "(0; −2)", BLUE, dx=40, dy=0)


def _c5(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: 2 * x - 1, 0.5, 2.2, GOLD, "y = 2x − 1", at=2.6)
    _f(cv, t, lambda x: 2 * x + 2, 2.2, 3.8, TEAL, "y = 2x + 2", at=1.0)
    _f(cv, t, lambda x: -0.5 * x, 4.0, 5.6, RED, "y = −x/2", at=-4.6)


def _c6(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: 2 * x - 4, 0.5, 3.0, GOLD, "y = 2x − 4", at=4.3)
    _pt(cv, t, 3.4, (2, 0), "(2; 0)", TEAL, dx=34, dy=12)
    _pt(cv, t, 4.2, (0, -4), "(0; −4)", BLUE, dx=44, dy=0)


CHIZIQLI = Shablon(
    "chiziqli_funksiya", "MATEMATIKA", "ALGEBRA  /  FUNKSIYA GRAFIKLARI", "CHIZIQLI FUNKSIYA",
    "y = kx + b grafigi va xossalari", "k — burchak koeffitsiyenti  •  b — ozod had", MV,
    bosqichlar=[
        Bosqich("Ko‘rinishi", "y = kx + b", "Grafigi — to‘g‘ri chiziq",
                ("To‘g‘ri chiziqni chizish uchun ikki nuqta yetarli.", "y = x + 1: (0; 1) va (−1; 0)."), _c1),
        Bosqich("k > 0", "Funksiya o‘suvchi", "k qancha katta bo‘lsa, chiziq shuncha tik",
                ("x ortsa, y ham ortadi.", "Chiziq Ox o‘qi bilan o‘tkir burchak hosil qiladi."), _c2),
        Bosqich("k < 0", "Funksiya kamayuvchi", "Chiziq o‘ngdan pastga tushadi",
                ("x ortsa, y kamayadi.", "Chiziq Ox o‘qi bilan o‘tmas burchak hosil qiladi."), _c3),
        Bosqich("b — siljish", "Oy bilan kesishish: (0; b)", "b o‘zgarsa, chiziq parallel siljiydi",
                ("k bir xil bo‘lgan chiziqlar parallel.", "b > 0 — yuqoriga, b < 0 — pastga siljish."), _c4),
        Bosqich("Parallel va perpendikulyar", "k_1 = k_2 — parallel", "k_1 · k_2 = −1 — perpendikulyar",
                ("y = 2x − 1 va y = 2x + 2 — parallel.", "y = 2x − 1 va y = −x/2: 2 · (−1/2) = −1."), _c5),
        Bosqich("O‘qlar bilan kesishish", "Ox: y = 0,   Oy: x = 0", "Ox bilan (−b/k; 0), Oy bilan (0; b)",
                ("y = 2x − 4: 2x − 4 = 0 → x = 2.", "Kesishish nuqtalari: (2; 0) va (0; −4)."), _c6),
    ])

# =================================================================== KVADRAT
KV = (-3.2, 7.2, -4.6, 6.4)


def _kax(cv):
    cv.axes((-3, 7), (-4.4, 6.2), "x", "y", step=(1, 1))


def _kf(cv, t, f, a, b, color, label=None, at=None, w=4, x0=-3, x1=7):
    k = seg(t, a, b)
    cv.curve(f, x0, x1, color, w, prog=k, ylim=(-4.4, 6.2), n=260)
    if label and k >= 1:
        x = at
        cv.text((x, f(x)), label, color, 17, True, dy=-20)


def _k1(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x * x, 0.5, 3.2, GOLD, "y = x²", at=1.9)
    _pt(cv, t, 3.4, (0, 0), "uchi (0; 0)", TEAL, dx=60, dy=14)
    k = seg(t, 4.2, 5.0)
    if k:
        cv.line((0, -5), (0, 5), TEAL, 2, dash=True, alpha=int(255 * k))


def _k2(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x * x, 0.5, 2.6, GOLD, "a > 0", at=1.8)
    _f(cv, t, lambda x: -x * x, 2.8, 4.9, RED, "a < 0", at=1.8)


def _k3(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: 0.5 * x * x, 0.4, 2.0, TEAL, "a = 1/2", at=2.9)
    _f(cv, t, lambda x: x * x, 2.0, 3.6, GOLD, "a = 1", at=-2.0)
    _f(cv, t, lambda x: 2 * x * x, 3.6, 5.2, BLUE, "a = 2", at=1.4)


def _k4(cv, t):
    _kax(cv)
    _kf(cv, t, lambda x: x * x - 4 * x + 3, 0.5, 3.0, GOLD, "y = x² − 4x + 3", at=5.0)
    _pt(cv, t, 3.4, (2, -1), "uchi (2; −1)", TEAL, dy=24)
    k = seg(t, 4.2, 5.0)
    if k:
        cv.line((2, -4.4), (2, 6), TEAL, 2, dash=True, alpha=int(255 * k))
        cv.text((2, 5.6), "x = 2", TEAL, 16, True, dx=34, alpha=int(255 * k))


def _k5(cv, t):
    _kax(cv)
    for i, (c0, col, lab) in enumerate(((3, GOLD, "D > 0 — 2 ta ildiz"), (4, TEAL, "D = 0 — 1 ta ildiz"),
                                        (5, BLUE, "D < 0 — ildiz yo‘q"))):
        a0 = 0.4 + 1.6 * i
        _kf(cv, t, lambda x, c0=c0: x * x - 4 * x + c0, a0, a0 + 1.6, col, None)
        k = seg(t, a0 + 1.2, a0 + 1.8)
        if k:
            cv.text((6.9, -2.3 - 0.8 * i), lab, col, 16, True, anchor="rm", alpha=int(255 * k))


def _k6(cv, t):
    _kax(cv)
    _kf(cv, t, lambda x: x * x - 4 * x + 3, 0.5, 3.0, GOLD, None)
    _pt(cv, t, 3.4, (1, 0), "x₁ = 1", TEAL, dy=24, dx=-14)
    _pt(cv, t, 4.0, (3, 0), "x₂ = 3", TEAL, dy=24, dx=14)


KVADRAT = Shablon(
    "kvadrat_funksiya", "MATEMATIKA", "ALGEBRA  /  FUNKSIYA GRAFIKLARI", "KVADRAT FUNKSIYA",
    "y = ax² + bx + c — parabola", "D = b² − 4ac  •  x₀ = −b/2a", MV,
    bosqichlar=[
        Bosqich("Parabola", "y = x^2", "Uchi (0; 0), simmetriya o‘qi x = 0",
                ("Grafik Oy o‘qiga nisbatan simmetrik.", "x = ±1 da y = 1, x = ±2 da y = 4."), _k1),
        Bosqich("a ning ishorasi", "a > 0 — tarmoqlar yuqoriga", "a < 0 — tarmoqlar pastga",
                ("a > 0 bo‘lsa, uchi — eng kichik qiymat,", "a < 0 bo‘lsa, uchi — eng katta qiymat."), _k2),
        Bosqich("|a| ning kattaligi", "|a| katta — parabola torroq", "|a| kichik — parabola kengroq",
                ("a parabolaning «ochiqligi»ni belgilaydi.", "a = 2 da tarmoqlar tikroq ko‘tariladi."), _k3),
        Bosqich("Parabola uchi", "x_0 = −b/2a,   y_0 = f(x_0)", "Simmetriya o‘qi: x = x_0",
                ("y = x² − 4x + 3: x₀ = 4/2 = 2,", "y₀ = 4 − 8 + 3 = −1. Uchi (2; −1)."), _k4, view=KV),
        Bosqich("Diskriminant", "D = b^2 − 4ac", "D > 0 — 2 ta, D = 0 — 1 ta, D < 0 — ildiz yo‘q",
                ("Ildizlar — parabolaning Ox bilan", "kesishish nuqtalari."), _k5, view=KV),
        Bosqich("Ildizlar formulasi", "x_{1,2} = (−b ± √D) / 2a", "y = x^2 − 4x + 3,   D = 4",
                ("x₁ = (4 − 2)/2 = 1,  x₂ = (4 + 2)/2 = 3.", "Tekshirish (Viyet): 1 + 3 = 4,  1 · 3 = 3."), _k6,
                view=KV),
    ])

# =================================================================== MODUL
def _m1(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: abs(x), 0.5, 3.2, GOLD, "y = |x|", at=3.2)
    _pt(cv, t, 3.4, (0, 0), "(0; 0)", TEAL, dx=36, dy=14)


def _m2(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: abs(x), 0.4, 2.0, GREY, None, w=2, dash=True)
    _f(cv, t, lambda x: abs(x - 2), 2.2, 4.4, GOLD, "y = |x − 2|", at=5.0)
    _pt(cv, t, 4.6, (2, 0), "(2; 0)", TEAL, dy=24)


def _m3(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: abs(x), 0.4, 2.0, GREY, None, w=2, dash=True)
    _f(cv, t, lambda x: abs(x) + 1, 2.0, 3.6, TEAL, "y = |x| + 1", at=-3.3)
    _f(cv, t, lambda x: abs(x) - 2, 3.6, 5.2, GOLD, "y = |x| − 2", at=4.6)


def _m4(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x * x - 4, 0.4, 2.4, GREY, "y = x² − 4", at=2.6, w=2, dash=True)
    _f(cv, t, lambda x: abs(x * x - 4), 2.8, 5.0, GOLD, "y = |x² − 4|", at=-2.6)


def _m5(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: x - 2, 0.4, 2.4, GREY, "y = x − 2", at=-1.0, w=2, dash=True)
    _f(cv, t, lambda x: abs(x) - 2, 2.8, 5.0, GOLD, "y = |x| − 2", at=4.0)


def _m6(cv, t):
    _ax(cv)
    _f(cv, t, lambda x: abs(x - 1), 0.4, 2.4, GOLD, "y = |x − 1|", at=4.6)
    _f(cv, t, lambda x: 2, 2.6, 3.8, TEAL, "y = 2", at=-4.6)
    _pt(cv, t, 4.0, (-1, 2), "x = −1", WHITE)
    _pt(cv, t, 4.6, (3, 2), "x = 3", WHITE)


MODUL = Shablon(
    "modulli_funksiya", "MATEMATIKA", "ALGEBRA  /  FUNKSIYA GRAFIKLARI", "MODULLI FUNKSIYA",
    "|x| va uning almashtirishlari", "|x| = x, x ≥ 0  •  |x| = −x, x < 0", MV,
    bosqichlar=[
        Bosqich("y = |x|", "Grafigi — «burchak» shaklida", "|x| ≥ 0 — qiymati manfiy emas",
                ("x ≥ 0 da y = x, x < 0 da y = −x.", "Grafik Oy o‘qiga nisbatan simmetrik."), _m1),
        Bosqich("Gorizontal siljish", "y = |x − a|", "a > 0 — o‘ngga, a < 0 — chapga",
                ("y = |x − 2| grafigi y = |x| ni", "2 birlik o‘ngga surishdan hosil bo‘ladi."), _m2),
        Bosqich("Vertikal siljish", "y = |x| + b", "b > 0 — yuqoriga, b < 0 — pastga",
                ("y = |x| − 2 grafigi Ox ni", "x = −2 va x = 2 nuqtalarda kesadi."), _m3),
        Bosqich("y = |f(x)|", "Ox dan pastki qism yuqoriga akslanadi", "Grafik Ox dan pastga tushmaydi",
                ("y = x² − 4 ning −2 < x < 2 dagi qismi", "Ox ga nisbatan simmetrik akslanadi."), _m4),
        Bosqich("y = f(|x|)", "O‘ng qism Oy ga nisbatan akslanadi", "Chap qism tashlab yuboriladi",
                ("y = x − 2 dan y = |x| − 2 hosil bo‘ladi:", "x ≥ 0 qismi Oy ga nisbatan akslanadi."), _m5),
        Bosqich("Tenglama: |x − 1| = 2", "Grafiklar kesishgan nuqtalar", "Ikki yechim: x = −1 va x = 3",
                ("x − 1 = 2 → x = 3;  x − 1 = −2 → x = −1.", "Grafik usul javobni ko‘rgazmali tekshiradi."), _m6),
    ])

SHABLONLAR = [CHIZIQLI, KVADRAT, MODUL]
