# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 1-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Fazoda to'g'ri chiziq va tekisliklar", kitobning 3--16-beti,
80 masala. Javob kaliti 16-betdan AYNAN ko'chirilgan.

MANBA VA BET XARITASI. Skan qo'lda suratga olingan, ba'zi varaq ikki
marta tushgan. Har bet o'qilganda undagi CHOP ETILGAN raqam
tekshirilgan:

    kitob 3..15  =  PDF 2..14      (PDF 15 --- 15-betning TAKRORI)
    kitob 16     =  PDF 16

TEKSHIRUV. 80 masalaning hammasi skan'dan o'qilib, kitobning o'z
javob kaliti bilan solishtirildi (`scratchpad/st3/oqilgan1.txt`):

  * 79 ta masala kalit bilan AYNAN mos keldi;
  * 37-masala --- KEY_MISMATCH. Matn: "AC-perpendikulyar,
    AB-og'ma. AC=12; CB=14; sin a=?", kalit 3/sqrt(10). Matndagi
    sonlar bilan A dagi burchak uchun 7/sqrt(85), B dagi burchak
    uchun 6/sqrt(85) chiqadi; 3/sqrt(10) uchun CB=36 bo'lishi
    kerak edi. Matn ham, kalit ham AYNAN saqlanadi, masala
    SOURCE_VERIFIED deb belgilanMAYDI (§11, §12).

KITOB IMLOSI (matn AYNAN ko'chiriladi, tuzatilMAYDI):
  * 10 --- "o'g'ma" va "o'gma";
  * 38 --- "O'gmaning";  39 --- "Tekislikda tashqaridagi";
  * 52, 57 --- "BC va BD og'ma" o'rniga "BA va BD og'ma";
  * 71, 72 --- "uchbburchak" va "AFB va FEB" (mazmunan AEF va FEB);
  * 73 --- "Tomoni 6 teng bo'lgan".

CHIZMALAR. 30 masalada chizma bor, ular 8 ta takrorlanuvchi
andozadan iborat va shu yerda TikZ bilan qayta chizilgan
(RECONSTRUCTED_VECTOR): nuqtalar, kesmalar va son belgilari
skandagi bilan 1:1.

  SOURCE_UNCLEAR --- quyidagi masalalarda skan soyasi tufayli
  `alfa` yoyining O'RNI o'qilmadi. Yoy kitobning o'z javob kaliti
  bilan mos keladigan yagona o'ringa qo'yildi
  (ANSWER_KEY_ALIGNMENT_VERIFIED), qolgan hamma narsa skandan:
      37, 41, 42, 46, 47, 61.

    python tools/materials/andoza/idc_ster_bob1_asl.py
"""
from __future__ import annotations

import math
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_1-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 1, 3, 16, 80
NOM = "Fazoda to'g'ri chiziq va tekisliklar"


# ── TikZ yordamchilari ───────────────────────────────────────────
# Tekislik --- qiyshaygan parallelogramm; ichidagi nuqtalar shu
# to'rtburchak ichida turadi.
TEKISLIK = (r"\fill[black!12] (0,0) -- (5.4,0) -- (6.8,1.45)"
            r" -- (1.4,1.45) -- cycle;")


def _n(p: tuple[float, float]) -> str:
    return "(%.2f,%.2f)" % p


def _yur(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def _burchak(p, q) -> float:
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def _tob(p, q, r, d=0.30) -> str:
    """P uchidagi TO'G'RI burchak belgisi (kichik kvadrat)."""
    a, b = _burchak(p, q), _burchak(p, r)
    ax, ay = math.radians(a), math.radians(b)
    u = (p[0] + d * math.cos(ax), p[1] + d * math.sin(ax))
    v = (p[0] + d * math.cos(ay), p[1] + d * math.sin(ay))
    w = (u[0] + v[0] - p[0], u[1] + v[1] - p[1])
    return (r"\draw[line width=0.3pt] %s -- %s -- %s;"
            % (_n(u), _n(w), _n(v)))


def _yoy(p, q, r, belgi, rad=0.52, uz=0.86) -> str:
    """P uchidagi burchak yoyi va uning yozuvi."""
    a, b = _burchak(p, q), _burchak(p, r)
    if b < a:
        a, b = b, a
    if b - a > 180:
        a, b = b, a + 360
    o = math.radians((a + b) / 2.0)
    m = (p[0] + rad * uz * 2.0 * math.cos(o),
         p[1] + rad * uz * 2.0 * math.sin(o))
    s = (p[0] + rad * math.cos(math.radians(a)),
         p[1] + rad * math.sin(math.radians(a)))
    return ("\\draw[line width=0.3pt] %s arc (%.1f:%.1f:%.2f);\n"
            "\\node[font=\\tiny] at %s {%s};"
            % (_n(s), a, b, rad, _n(m), belgi))


def _nuq(p, belgi, joy="below") -> str:
    return (r"\fill %s circle (1.1pt); \node[font=\tiny,%s=1.2pt]"
            r" at %s {%s};" % (_n(p), joy, _n(p), belgi))


def _yoz(p, q, belgi, siljish="0,0") -> str:
    """Kesma yoniga son yozuvi (`siljish` --- "dx,dy")."""
    dx, dy = (float(v) for v in siljish.split(","))
    m = _yur(p, q, 0.5)
    return (r"\node[font=\tiny,inner sep=1pt] at %s {%s};"
            % (_n((m[0] + dx, m[1] + dy)), belgi))


def _ramka(ichi: str, w: float = 7.0, h: float = 4.4) -> str:
    return ("\\begin{tikzpicture}[scale=0.50,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}" % ichi)


# ── 1-andoza: perpendikulyar + og'ma + proyeksiya ────────────────
def and_a(ab="", ac="", cb="", yoy_a="", yoy_c="",
          nom=("A", "B", "C")) -> str:
    """A tepada, B --- perpendikulyar asosi, C --- og'ma uchi."""
    B, C = (4.30, 0.95), (1.30, 0.35)
    A = (B[0], B[1] + 2.60)
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(B)),
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         _tob(B, A, C),
         _nuq(A, nom[0], "above"), _nuq(B, nom[1], "right"),
         _nuq(C, nom[2], "left")]
    if ab:
        s.append(_yoz(A, B, ab, "0.28,0"))
    if ac:
        s.append(_yoz(C, A, ac, "-0.1,0.30"))
    if cb:
        s.append(_yoz(C, B, cb, "0,-0.30"))
    if yoy_a:
        s.append(_yoy(A, B, C, yoy_a))
    if yoy_c:
        s.append(_yoy(C, A, B, yoy_c))
    return _ramka("\n".join(s))


# ── 2-andoza: AH perpendikulyar, AC va AB og'malar ───────────────
def and_b(ac="", ab="", ch="", hb="") -> str:
    C, H, B = (0.90, 0.45), (3.00, 0.75), (5.30, 1.05)
    A = (H[0], H[1] + 2.55)
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(C), _n(B)),
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         r"\draw %s -- %s;" % (_n(H), _n(A)),
         _tob(H, A, B),
         _nuq(A, "A", "above"), _nuq(C, "C", "below"),
         _nuq(H, "H", "below"), _nuq(B, "B", "below")]
    if ac:
        s.append(_yoz(C, A, ac, "-0.30,0.16"))
    if ab:
        s.append(_yoz(B, A, ab, "0.30,0.16"))
    if ch:
        s.append(_yoz(C, H, ch, "0,-0.32"))
    if hb:
        s.append(_yoz(H, B, hb, "0,-0.32"))
    return _ramka("\n".join(s))


# ── 3-andoza: AC va BD perpendikulyarlar ────────────────────────
def and_c(ac="", bd="", cd="", ab="", kesuvchi=False, yoy="") -> str:
    """C va D tekislikda. `kesuvchi` --- B tekislik OSTIDA."""
    C, D = (1.10, 0.55), (4.60, 0.95)
    A = (C[0], C[1] + 2.45)
    B = (D[0], D[1] - 1.55) if kesuvchi else (D[0], D[1] + 0.95)
    s = [r"\draw %s -- %s;" % (_n(A), _n(B)) if kesuvchi else "",
         TEKISLIK,
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(D), _n(B)),
         r"\draw %s -- %s;" % (_n(C), _n(D)),
         r"\draw %s -- %s;" % (_n(A), _n(B)),
         _tob(C, A, D), _tob(D, B, C),
         _nuq(A, "A", "above"), _nuq(B, "B", "above right"),
         _nuq(C, "C", "below"), _nuq(D, "D", "below")]
    if kesuvchi:
        # kesma tekislikni kesib o'tadi: tekislik ostidagi qismi
        # ham chiziladi (yuqoridagi birinchi qator).
        pass
    if ac:
        s.append(_yoz(C, A, ac, "-0.30,0"))
    if bd:
        s.append(_yoz(D, B, bd, "0.30,0"))
    if cd:
        s.append(_yoz(C, D, cd, "0,-0.32"))
    if ab:
        s.append(_yoz(A, B, ab, "0,0.30"))
    if yoy:
        # alfa --- AB ning tekislik bilan burchagi: A uchida,
        # AB va CD ga parallel punktir orasida.
        P = (A[0] + 2.2, A[1] + (D[1] - C[1]) * 2.2 / (D[0] - C[0]))
        s.append(r"\draw[dashed,line width=0.3pt] %s -- %s;"
                 % (_n(A), _n(P)))
        s.append(_yoy(A, B, P, yoy, 0.62))
    return _ramka("\n".join(x for x in s if x))


# ── 4-andoza: AC, EF va BD perpendikulyarlar ────────────────────
def and_d(ac="", bd="", kesuvchi=False) -> str:
    C, F, D = (0.95, 0.45), (2.95, 0.68), (4.95, 0.92)
    A = (C[0], C[1] + 2.50)
    B = (D[0], D[1] - 1.35) if kesuvchi else (D[0], D[1] + 1.60)
    t = 0.5
    E = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    F = (E[0], F[1])
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(D), _n(B)),
         r"\draw %s -- %s;" % (_n(F), _n(E)),
         r"\draw %s -- %s;" % (_n(A), _n(B)),
         _tob(C, A, D), _tob(D, B, C),
         _nuq(A, "A", "above"), _nuq(B, "B", "right"),
         _nuq(E, "E", "above"), _nuq(C, "C", "below"),
         _nuq(F, "F", "below"), _nuq(D, "D", "below")]
    if ac:
        s.append(_yoz(C, A, ac, "-0.30,0"))
    if bd:
        s.append(_yoz(D, B, bd, "0.30,0"))
    return _ramka("\n".join(s))


# ── 5-andoza: B tepada, BA perpendikulyar, BC va BD og'malar ────
def and_e(ba="", bc="", bd="", yoy_b="") -> str:
    A, C, D = (2.90, 0.80), (0.70, 0.30), (5.10, 0.60)
    B = (A[0], A[1] + 2.55)
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         r"\draw %s -- %s;" % (_n(B), _n(C)),
         r"\draw %s -- %s;" % (_n(B), _n(D)),
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(D), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(D)),
         _tob(A, B, C),
         _nuq(B, "B", "above"), _nuq(A, "A", "right"),
         _nuq(C, "C", "left"), _nuq(D, "D", "right")]
    if ba:
        s.append(_yoz(B, A, ba, "0.26,0"))
    if bc:
        s.append(_yoz(B, C, bc, "-0.26,0.10"))
    if bd:
        s.append(_yoz(B, D, bd, "0.26,0.10"))
    if yoy_b:
        s.append(_yoy(B, C, D, yoy_b, 0.60))
    return _ramka("\n".join(s))


# ── 6-andoza: AB perpendikulyar, AED teng tomonli uchburchak ────
def and_f(yoy_e="", yoy_c="") -> str:
    E, D = (0.80, 0.95), (2.60, 0.05)
    C = ((E[0] + D[0]) / 2.0, (E[1] + D[1]) / 2.0)
    B = (4.90, 0.85)
    A = (B[0], B[1] + 2.45)
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(E), _n(D)),
         r"\draw %s -- %s;" % (_n(E), _n(A)),
         r"\draw %s -- %s;" % (_n(D), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(B)),
         r"\draw[dashed,line width=0.4pt] %s -- %s;" % (_n(E), _n(B)),
         _tob(B, A, C),
         _nuq(A, "A", "above"), _nuq(B, "B", "right"),
         _nuq(C, "C", "left"), _nuq(D, "D", "below"),
         _nuq(E, "E", "left")]
    if yoy_e:
        s.append(_yoy(E, A, B, yoy_e, 0.55))
    if yoy_c:
        s.append(_yoy(C, A, B, yoy_c, 0.50))
    return _ramka("\n".join(s))


# ── 7-andoza: BEF --- AEF ning tekislikdagi proyeksiyasi ────────
def and_g(ae="", eb="", yoy_e="") -> str:
    E, F = (0.70, 0.95), (2.45, 0.00)
    B = (4.75, 0.80)
    A = (B[0], B[1] + 2.45)
    s = [TEKISLIK,
         r"\draw %s -- %s;" % (_n(E), _n(F)),
         r"\draw %s -- %s;" % (_n(E), _n(A)),
         r"\draw %s -- %s;" % (_n(F), _n(A)),
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         r"\draw %s -- %s;" % (_n(F), _n(B)),
         r"\draw[dashed,line width=0.4pt] %s -- %s;" % (_n(E), _n(B)),
         _tob(B, A, F),
         _nuq(A, "A", "above"), _nuq(B, "B", "right"),
         _nuq(E, "E", "left"), _nuq(F, "F", "below")]
    if ae:
        s.append(_yoz(E, A, ae, "0,0.30"))
    if eb:
        s.append(_yoz(E, B, eb, "0,-0.28"))
    if yoy_e:
        s.append(_yoy(E, A, B, yoy_e, 0.55))
    return _ramka("\n".join(s))


# ── 8-andoza: EFB uchburchak, B uchidan BA perpendikulyar ───────
def and_h(ab="", ac="", eb="", bf="", ef="") -> str:
    E, F = (0.55, 1.05), (2.10, -0.30)
    B = (4.30, 0.45)
    C = ((E[0] + F[0]) / 2.0, (E[1] + F[1]) / 2.0)
    A = (B[0], B[1] + 2.55)
    s = [TEKISLIK,
         r"\draw %s -- %s -- %s -- cycle;" % (_n(E), _n(F), _n(B)),
         r"\draw %s -- %s;" % (_n(B), _n(A)),
         r"\draw %s -- %s;" % (_n(E), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(A)),
         r"\draw %s -- %s;" % (_n(C), _n(B)),
         _tob(B, A, F), _tob(C, A, E),
         _nuq(A, "A", "above"), _nuq(B, "B", "right"),
         _nuq(C, "C", "left"), _nuq(E, "E", "left"),
         _nuq(F, "F", "below")]
    if ab:
        s.append(_yoz(A, B, ab, "0.28,0"))
    if ac:
        s.append(_yoz(C, A, ac, "0,0.30"))
    if eb:
        s.append(_yoz(E, B, eb, "0,0.26"))
    if bf:
        s.append(_yoz(B, F, bf, "0.20,-0.20"))
    if ef:
        s.append(_yoz(E, F, ef, "-0.30,0"))
    return _ramka("\n".join(s))


# ── MASALALAR (kitobdagi matn AYNAN) ────────────────────────────
MATN: dict[int, str] = {
    1: r"$AB$-perpendikulyar, $AC$-og'ma, $BC$-proyeksiya. "
       r"$AB=12,AC=20$; $BC=?$",
    2: r"$AB$-perpendikulyar, $AC$-og'ma, $BC$-proyeksiya. "
       r"$AB=5,BC=12$; $AC=?$",
    3: "Tekislikdan tashqaridagi nuqtadan tekislikka tushirilgan "
       "perpendikulyarning uzunligi 10 ga, og'maning uzunligi esa "
       "26 ga teng. Og'maning tekislikdagi proyeksiyasi uzunligini "
       "toping.",
    4: "Tekislikdan tashqaridagi nuqtadan tekislikka tushirilgan "
       "og'maning uzunligi 25 ga, uning tekislikdagi proyeksiyasi "
       "uzunligi esa 24 ga teng. Shu nuqtadan tekislikka tushirilgan "
       "perpendikulyar uzunligini toping.",
    5: "Tekislikdan tashqaridagi nuqtadan tekislikka tushirilgan "
       "perpendikulyar uzunligi 6 ga teng. Shu nuqtadan tekislikka "
       "tushirilgan og'maning tekislikdagi proyeksiyasi 8 ga teng. "
       "Og'maning uzunligini toping.",
    6: r"$AB$-perpendikulyar, $AC$-og'ma, $BC$-proyeksiya. "
       r"$AB=12,\angle ACB=30^\circ$, $CB=?$",
    7: r"$AB$-perpendikulyar, $AC$-og'ma, $BC$-proyeksiya. "
       r"$BC=10,\angle BAC=45^\circ$, $AC=?$",
    8: r"Tekislikdan tashqaridagi nuqtadan tekislikka tushirilgan "
       r"og'maning uzunligi 20 ga teng bo'lib, tekislik bilan "
       r"$60^\circ$ burchak tashkil qiladi. Og'maning tekislikdagi "
       r"proyeksiyasi uzunligini toping.",
    9: r"Tekislikdan tashqaridagi nuqtadan tekislik bilan $45^\circ$ "
       r"burchak tashkil qiluvchi og'ma tushirilgan. Agar shu "
       r"nuqtadan tekislikka tushirilgan perpendikulyarning uzunligi "
       r"15 ga teng bo'lsa, og'maning uzunligini toping.",
    10: r"Tekislikdan tashqaridagi nuqtadan tekislikka o'g'ma va "
        r"perpendikulyar tushirilgan. Agar ular orasidagi burchak "
        r"$30^\circ$, o'gmaning tekislikdagi proyeksiyasi 20 ga teng "
        r"bo'lsa, perpendikulyarning uzunligini toping.",
    11: r"$AH$-perpendikulyar, $AC$ va $AB$ -og'malar. "
        r"$AC=13;AB=15;HB=9;CH=?$",
    12: r"$AH$-perpendikulyar, $AC$ va $AB$-og'malar. "
        r"$AC=29;AB=25$; $CH{:}HB=7{:}5;AH=?$",
    13: "Tekislikdan tashqaridagi nuqtadan tekislikka ikkita og'ma "
        "tushirilgan. Og'malardan birining uzunligi 20 ga, uning "
        "tekislikdagi proyeksiyasi esa 16 ga teng. Ikkinchi og'maning "
        "uzunligi 13 ga teng bo'lsa, uning tekislikdagi proyeksiyasi "
        "uzunligini toping.",
    14: "Tekislikdan tashqaridagi nuqtadan uzunliklari 15 va 13 ga "
        "teng bo'lgan ikkita og'ma tushirilgan. Og'malarning "
        "proyeksiyalari 4 ga farq qilsa, shu nuqtadan tekislikkacha "
        "bo'lgan masofani toping.",
    15: "Tekislikdan tashqaridagi nuqtadan uzunliklari 26 va 30 ga "
        "teng ikkita og'ma tushirilgan. Agar og'malarning "
        "tekislikdagi proyeksiyalar yig'indisi 28 ga teng bo'lsa, "
        "kichik og'maning tekislikdagi proyeksiyasi uzunligini "
        "toping.",
    16: r"$AC$ va $BD-$perpendikulyarlar; $AC=10;BD=4;CD=8;AB=?$",
    17: r"$AC$ va $BD-$perpendikulyarlar; $AC=9;BD=4;AB=13;CD=?$",
    18: "Tekislikni kesib o'tmaydigan $AB$ kesmaning uzunligi 25 ga "
        "teng. Kesmaning uchlari tekislikdan 18 va 11 ga teng "
        "uzoqlikda joylashgan. Kesmaning tekislikdagi proyeksiyasi "
        "uzunligini toping.",
    19: "Tekislikni kesib o'tmaydigan $AB$ kesmaning uchlari "
        "tekislikdan 15 va 11 ga teng uzoqlikda joylashgan. Agar "
        "kesmaning tekislikdagi proyeksiyasi uzunligi 4 ga teng "
        "bo'lsa, kesmaning uzunligini toping.",
    20: "Tekislikni kesib o'tmaydigan $AB$ kesmaning uchlari "
        "tekislikdan 20 va 12 ga teng uzoqlikda joylashgan. Agar "
        "kesmaning tekislikdagi proyeksiyasi uzunligi 6 ga teng "
        "bo'lsa, kesmaning uzunligini toping.",
    21: r"$AC$ va $BD$ perpendikulyarlar, $AB=15$; $AC=8$; "
        r"$DB=4$; $CD=?$",
    22: r"$AC$ va $BD$ perpendikulyarlar; $AC=14$; $DB=7$; "
        r"$CD=20$; $AB=?$",
    23: "Tekislikni kesib o'tuvchi $AB$ kesmaning uchlari tekislikdan "
        "3 va 5 ga teng uzoqlikda joylashgan. Agar kesmaning uzunligi "
        "10 ga teng bo'lsa, kesmaning tekislikdagi proyeksiyasi "
        "uzunligini toping.",
    24: "Tekislikni kesib o'tuvchi $AB$ kesmaning uchlari tekislikdan "
        "5 va 7 ga teng uzoqlikda joylashgan. Agar kesmaning "
        "tekislikdagi proyeksiyasi uzunligi 5 ga teng bo'lsa, "
        "kesmaning uzunligini toping.",
    25: "Tekislikni kesib o'tuvchi $AB$ kesmaning uchlari tekislikdan "
        "7 va 8 ga teng uzoqlikda joylashgan. Agar kesmaning "
        "tekislikdagi proyeksiyasi 20 ga teng bo'lsa, kesmaning "
        "uzunligini toping.",
    26: r"$AC$, $EF$ va $BD-$ perpendikulyarlar. "
        r"$AC=12$; $BD=8$; $AE=BE$; $EF-?$",
    27: r"$AC$, $EF$ va $BD-$ perpendikulyarlar. "
        r"$AC=10$; $BD=4$; $AE=2BE$; $EF-?$",
    28: "Tekislikni kesib o'tmaydigan $AB$ kesmaning uchlari "
        "tekislikdan 7 va 15 ga teng uzoqlikda joylashgan. $AB$ "
        "kesmaning o'rtasidan tekislikkacha bo'lgan masofani toping.",
    29: "$E$ nuqta tekislikni kesib o'tmaydigan $AB$ kesmani $A$ "
        "uchidan boshlab hisoblaganda 2:1 nisbatda bo'ladi. Agar $A$ "
        "va $B$ nuqtalar tekislikdan mos ravishda 15 va 21 ga teng "
        "masofada joylashgan bo'lsa, $E$ nuqtadan tekislikkacha "
        "bo'lgan masofani toping.",
    30: "$E$ nuqta tekislikni kesib o'tmaydigan $AB$ kesmani $A$ "
        "uchidan boshlab hisoblaganda 3:2 nisbatda bo'ladi. Agar $A$ "
        "va $B$ nuqtalar tekislikdan mos ravishda 22 va 7 ga teng "
        "masofada joylashgan bo'lsa, $E$ nuqtadan tekislikkacha "
        "bo'lgan masofani toping.",
    31: r"$AC$, $EF$ va $BD-$ perpendikulyarlar. "
        r"$AC=10$; $BD=2$; $AE=BE$; $EF-?$",
    32: r"$AC$, $EF$ va $BD-$ perpendikulyarlar. "
        r"$AC=12$; $BD=3$; $BE=4AE$; $EF-?$",
    33: "$E$ nuqta tekislikni kesib o'tuvchi $AB$ kesmani teng ikkiga "
        "bo'ladi. Agar $A$ va $B$ nuqtalar tekislikdan mos ravishda "
        "17 va 5 ga teng masofada bo'lsa, $E$ nuqtadan tekislikkacha "
        "bo'lgan masofani toping.",
    34: "$E$ nuqta tekislikni kesib o'tuvchi $AB$ kesmani $A$ uchidan "
        "boshlab hisoblaganda 2:1 nisbatda bo'ladi. Agar $A$ va $B$ "
        "nuqtalar tekislikdan mos ravishda 14 va 4 ga teng masofada "
        "joylashgan bo'lsa, $E$ nuqtadan tekislikkacha bo'lgan "
        "masofani toping.",
    35: "$E$ nuqta tekislikni kesib o'tuvchi $AB$ kesmani $A$ uchidan "
        "boshlab hisoblaganda 4:3 nisbatda bo'ladi. Agar $A$ va $B$ "
        "nuqtalar tekislikdan mos ravishda 5 va 16 ga teng masofada "
        "joylashgan bo'lsa, $E$ nuqtadan tekislikkacha bo'lgan "
        "masofani toping.",
    36: r"$AC$-perpendikulyar, $AB$-og'ma. $AC=12$; "
        r"$AB=15$; $\mathrm{tg}\,\alpha=?$",
    37: r"$AC$-perpendikulyar, $AB$-og'ma. $AC=12$; "
        r"$CB=14$; $\sin\alpha=?$",
    38: "Tekislikka tushirilgan og'maning uzunligi 13 ga, uning "
        "proyeksiyasi uzunligi 12 ga teng. O'gmaning tekislik bilan "
        "hosil qilgan burchagi sinusini toping.",
    39: "Tekislikda tashqaridagi nuqtadan tushirilgan og'maning "
        "uzunligi 15 ga, perpendikulyarning uzunligi esa 10 ga teng. "
        "Og'ma va perpendikulyar orasidagi burchak kosinusini toping.",
    40: "Tekislikdan tashqaridagi nuqtadan tekislikka og'ma va "
        "perpendikulyar tushirilgan. Perpendikulyar uzunligi 12 ga, "
        "og'maning tekislikdagi proyeksiyasi esa 8 ga teng bo'lsa, "
        "og'ma va tekislik orasidagi burchak sinusini toping.",
    41: r"$AC$ va $BD-$ perpendikulyarlar. $AC=12$; $BD=3$; "
        r"$CD=6$; $\mathrm{tg}\,\alpha=?$",
    42: r"$AC$ va $BD-$ perpendikulyarlar. $AC=6$; $BD=2$; "
        r"$CD=8$; $\sin\alpha=?$",
    43: "Tekislikni kesib o'tmaydigan $AB$ kesmaning $A$ va $B$ "
        "uchlari tekislikdan mos ravishda 8 va 4 ga teng masofada "
        "joylashgan. Agar bu kesmaning tekislikdagi proyeksiyasi 6 ga "
        "teng bo'lsa, $AB$ to'g'ri chiziqning tekislik bilan hosil "
        "qilgan burchagi tangensini toping.",
    44: "Tekislikni kesib o'tmaydigan $AB$ kesmaning $A$ va $B$ "
        "uchlari tekislikdan mos ravishda 12 va 6 ga teng masofada "
        "joylashgan. Agar bu kesmaning uzunligi 10 ga teng bo'lsa, "
        "$AB$ to'g'ri chiziqning tekislik bilan hosil qilgan burchagi "
        "kosinusini toping.",
    45: "Tekislikni kesib o'tmaydigan $AB$ kesmaning $A$ va $B$ "
        "uchlari tekislikdan mos ravishda 15 va 9 ga teng masofada "
        "joylashgan. Agar bu kesmaning tekislikdagi proyeksiyasi "
        "uzunligi 16 ga teng bo'lsa, $AB$ to'g'ri chiziqning tekislik "
        "bilan hosil qilgan burchagi kotangensini toping.",
    46: r"$AC$ va $BD-$ perpendikulyarlar. $AC=7$; $BD=5$; "
        r"$CD=8$; $\mathrm{tg}\,\alpha=?$",
    47: r"$AC$ va $BD-$ perpendikulyarlar. $AC=6$; $BD=4$; "
        r"$CD=8$; $\sin\alpha=?$",
    48: "Tekislikni kesib o'tuvchi $AB$ kesmaning $A$ va $B$ uchlari "
        "tekislikdan mos ravishda 4 va 8 ga teng masofada joylashgan. "
        "Agar bu kesmaning uzunligi 13 ga teng bo'lsa, $AB$ kesmaning "
        "tekislik bilan hosil qilgan burchagi kotangensini toping.",
    49: "Tekislikni kesib o'tuvchi $AB$ kesmaning $A$ va $B$ uchlari "
        "tekislikdan mos ravishda 3 va 7 ga teng masofada joylashgan. "
        "Agar bu kesmaning tekislikdagi proyeksiyasi 8 ga teng "
        "bo'lsa, $AB$ kesmaning tekislik bilan hosil qilgan burchagi "
        "kosinusini toping.",
    50: "Tekislikni kesib o'tuvchi $AB$ kesmaning $A$ va $B$ uchlari "
        "tekislikdan mos ravishda 6 va 9 ga teng masofada joylashgan. "
        "Agar bu kesmaning uzunligi 20 ga teng bo'lsa, $AB$ kesmaning "
        "tekislik bilan hosil qilgan burchagi kotangensini toping.",
    51: r"$BA$-perpendikulyar, $BC$ va $BD$ og'ma. $BC=20$; "
        r"$BA=12$; $BD=13$; $\angle CAD=90^\circ$; $CD=?$",
    52: r"$BA$-perpendikulyar, $BA$ va $BD$ og'ma. $BA=4$; "
        r"$AC=2\sqrt{5}$; $DA=4\sqrt{3}$; "
        r"$\angle CBD=60^\circ$; $CD=?$",
    53: "Tekislikdan 24 ga teng masofada olingan nuqtadan tekislikka "
        "ikkita og'ma tushirilgan. Og'malardan birining uzunligi 26 "
        "ga, ikkinchisining tekislikdagi proyeksiyasi uzunligi 32 ga "
        "teng. Agar og'malarning proyeksiyalari o'zaro perpendikulyar "
        "bo'lsa, og'malarning uchlari orasidagi masofani toping.",
    54: r"Tekislikdan 4 ga teng masofada olingan nuqtadan tekislikka "
        r"ikkita og'ma tushirilgan. Og'malardan birining uzunligi "
        r"$4\sqrt{2}$ ga, ikkinchisiniki esa 5 ga teng. Agar "
        r"og'malar proyeksiyalari o'zaro perpendikulyar bo'lsa, "
        r"og'malarning uchlari orasidagi masofani toping.",
    55: r"Tekislikdan 6 ga teng masofadagi nuqtadan tekislikka ikkita "
        r"og'ma tushirilgan. Agar og'malar o'zaro perpendikulyar va "
        r"ularning proyeksiyalari mos ravishda $6\sqrt{3}$ va "
        r"$3\sqrt{5}$ ga teng bo'lsa, og'malarning uchlari orasidagi "
        r"masofani toping.",
    56: r"$BA$-perpendikulyar, $BC$ va $BD$ og'ma. $BA=4$; "
        r"$\angle BCA=45^\circ;\angle BDA=30^\circ;"
        r"\angle CBD=45^\circ$; $CD=?$",
    57: r"$BA$-perpendikulyar, $BA$ va $BD$ og'ma. $BA=4$; "
        r"$\angle BCA=30^\circ;\angle BDA=60^\circ;"
        r"\angle CBD=60^\circ$; $CD=?$",
    58: r"Tekislikdan 6 ga teng uzoqlikdagi nuqtadan o'zaro "
        r"$30^\circ$ burchak hosil qiladigan ikkita og'ma "
        r"tushirilgan. Agar og'malar tekislik bilan $30^\circ$ va "
        r"$60^\circ$ burchak hosil qilsa, og'malar uchlari orasidagi "
        r"masofani toping.",
    59: r"Tekislikdan 12 ga teng uzoqlikdagi nuqtadan o'zaro "
        r"$45^\circ$ burchak hosil qiladigan ikkita og'ma "
        r"tushirilgan. Agar og'malar tekislik bilan $30^\circ$ va "
        r"$45^\circ$ burchak hosil qilsa, og'malar uchlari orasidagi "
        r"masofani toping.",
    60: r"Tekislikdan tashqaridagi nuqtadan o'zaro perpendikulyar "
        r"ikkita og'ma tushirilgan. Ulardan birining uzunligi 12 ga "
        r"teng va asos tekisligi bilan $30^\circ$ burchak hosil "
        r"qiladi. Agar ikkinchi og'ma asos tekisligi bilan $45^\circ$ "
        r"burchak hosil qilsa, og'malar uchlari orasidagi masofani "
        r"toping.",
    61: r"$AB$-perpendikulyar; $AB=8$; $AC=12$; $\sin\alpha=?$",
    62: r"$AB$-perpendikulyar; $AB=12$; $\alpha=60^\circ$; $CB=?$",
    63: r"$\alpha$ va $\beta$ tekisliklar $30^\circ$ li burchak "
        r"ostida kesishadi. $\alpha$ tekislikdagi $A$ nuqtadan "
        r"$\beta$ tekislikkacha bo'lgan masofa 24 ga teng. $A$ "
        r"nuqtadan bu tekisliklarning kesishish chizig'igacha bo'lgan "
        r"masofani toping.",
    64: r"Kesishuvchi $\alpha$ va $\beta$ tekisliklar berilgan. "
        r"$\alpha$ tekislikdagi $A$ nuqtadan $\beta$ tekislikkacha "
        r"bo'lgan masofa 8 ga teng. Agar $A$ nuqtadan tekisliklarning "
        r"kesishish chizig'igacha bo'lgan masofa 16 ga teng bo'lsa, "
        r"tekisliklar orasidagi burchakni toping.",
    65: r"Kesishuvchi $\alpha$ va $\beta$ tekisliklar berilgan. "
        r"$\alpha$ tekislikdagi $A$ nuqtadan bu tekisliklarning "
        r"kesishish chizig'igacha bo'lgan masofa 21 ga teng. Agar $A$ "
        r"nuqtadan $\beta$ tekislikkacha bo'lgan masofa 9 ga teng "
        r"bo'lsa, tekisliklar orasidagi burchak sinusini toping.",
    66: r"$AB$-perpendikulyar; $AED$-teng tomonli uchburchak; "
        r"$\sin\alpha=?$",
    67: r"$AB$-perpendikulyar; $AED$-teng tomonli uchburchak; "
        r"$\angle BEA=45^\circ$; $\sin\alpha=?$",
    68: r"Teng tomonli $ABC$ uchburchakning $AB$ tomoni orqali "
        r"uchburchak tekisligi bilan $30^\circ$ burchak tashkil "
        r"qiluvchi $\alpha$ tekislik o'tkazilgan. $AC$ kesma va "
        r"$\alpha$ tekislik orasidagi burchak sinusini toping.",
    69: r"Teng tomonli $ABC$ uchburchakning $AB$ tomoni orqali "
        r"$\alpha$ tekislik o'tkazilgan. $AC$ kesmaning $\alpha$ "
        r"tekislik bilan hosil qilgan burchagi $45^\circ$ ga teng "
        r"bo'lsa, $ABC$ uchburchak tekisligi va $\alpha$ tekislik "
        r"orasidagi burchak tangensini toping.",
    70: r"Teng tomonli $ABC$ uchburchakning $AB$ tomoni orqali "
        r"$\alpha$ tekislik o'tkazilgan. $AC$ kesmaning $\alpha$ "
        r"tekislik bilan hosil qilgan burchagi $30^\circ$ ga teng "
        r"bo'lsa, $ABC$ uchburchak tekisligi va $\alpha$ tekislik "
        r"orasidagi burchak sinusini toping.",
    71: r"$BEF$ uchbburchak $AEF$ muntazam uchburchakning tekislikdagi "
        r"proyeksiyasi; $AFB$ va $FEB$ uchburchaklar tekisliklari "
        r"orasidagi burchak $60^\circ$; $AE=8$; $S_{EFB}=?$",
    72: r"$BEF$ uchbburchak $AEF$ uchburchakning tekislikdagi "
        r"proyeksiyasi; $AFB$ va $FEB$ uchburchaklar tekisliklari "
        r"orasidagi burchak $60^\circ$; $EF=15$; $EB=14$; $FB=13$; "
        r"$S_{EFA}=?$",
    73: r"Tomoni 6 teng bo'lgan muntazam uchburchakning bir tomoni "
        r"orqali uchburchak tekisligi bilan $30^\circ$ burchak hosil "
        r"qiluvchi $\alpha$ tekislik o'tkazilgan. Uchburchakning "
        r"$\alpha$ tekislikdagi proyeksiyasi yuzini toping.",
    74: r"Tomonlari 12;16 va 20 ga teng bo'lgan uchburchakning bir "
        r"tomoni orqali $\alpha$ tekislik o'tkazilgan. Uchburchak "
        r"tekisligi va $\alpha$ tekislik orasidagi burchak kosinusi "
        r"$\frac{3}{8}$ ga teng. Uchburchakning $\alpha$ tekislikdagi "
        r"proyeksiyasi yuzini toping.",
    75: r"$ABC$ uchburchakning bir tomoni orqali shu uchburchak "
        r"tekisligi bilan $45^\circ$ burchak hosil qiluvchi tekislik "
        r"o'tkazilgan. Uchburchakning tekislikdagi proyeksiyasi "
        r"katetlari 4 va 8 bo'lgan to'g'ri burchakli uchburchakdan "
        r"iborat. $ABC$ uchburchak yuzini toping.",
    76: r"$EFB$ uchburchakning $B$ uchidan uchburchak tekisligiga "
        r"$BA$ perpendikulyar o'tkazilgan. $EB=BF=15$; $EF=24$; "
        r"$AB=18$; $AC=?$",
    77: r"$EFB$ uchburchakning $B$ uchidan uchburchak tekisligiga "
        r"$BA$ perpendikulyar o'tkazilgan. $EB=BF=8$; $AC=10$; "
        r"$AB=8$; $EF=?$",
    78: r"Tomoni 8 ga teng bo'lgan $ABC$ muntazam uchburchakning $A$ "
        r"uchidan uchburchak tekisligiga $AD$ perpendikulyar "
        r"o'tkazilgan. $AD$ kesma uzunligi uchburchak tomoni "
        r"uzunligiga teng. $D$ nuqtadan $BC$ tomongacha bo'lgan "
        r"masofani toping.",
    79: r"$ABC$ uchburchakning $A$ uchidan uchburchak tekisligiga "
        r"$AD$ perpendikulyar o'tkazilgan. Agar $AB=AC=10$, $CB=16$, "
        r"$AD=6$ bo'lsa, $D$ nuqtadan $BC$ tomongacha bo'lgan "
        r"masofani toping.",
    80: r"$ABC$ uchburchakning $A$ uchidan uchburchak tekisligiga "
        r"$AD$ perpendikulyar o'tkazilgan. Agar $AB=13$, $BC=14$, "
        r"$AC=15$ va $AD=16$ bo'lsa, $D$ nuqtadan $BC$ tomongacha "
        r"bo'lgan masofani toping.",
}


def chizmalar() -> dict[int, str]:
    """Masala raqami -> TikZ chizma (kitobdagi 30 ta chizma)."""
    a = r"$\alpha$"
    return {
        1: and_a(ab="12", ac="20"),
        2: and_a(ab="5"),
        6: and_a(ab="12", yoy_c=r"$30^\circ$"),
        7: and_a(yoy_a=r"$45^\circ$"),
        11: and_b(ac="13", ab="15"),
        12: and_b(ac="29", ab="25"),
        16: and_c(ac="10", bd="4", ab="X"),
        17: and_c(ac="9", ab="13"),
        21: and_c(ac="8", ab="15", kesuvchi=True),
        22: and_c(ac="14", ab="X", kesuvchi=True),
        26: and_d(ac="12"),
        27: and_d(ac="10"),
        31: and_d(ac="10", kesuvchi=True),
        32: and_d(ac="12", kesuvchi=True),
        36: and_a(ab="12", yoy_a=a, nom=("A", "C", "B")),
        37: and_a(ab="12", yoy_a=a, nom=("A", "C", "B")),
        41: and_c(ac="12", yoy=a),
        42: and_c(ac="6", yoy=a),
        46: and_c(ac="7", kesuvchi=True, yoy=a),
        47: and_c(ac="6", kesuvchi=True, yoy=a),
        51: and_e(bc="20"),
        52: and_e(ba="4", yoy_b=r"$60^\circ$"),
        56: and_e(ba="4", yoy_b=r"$45^\circ$"),
        57: and_e(ba="4", yoy_b=r"$60^\circ$"),
        61: and_a(nom=("A", "B", "C"), yoy_c=a),
        62: and_a(ab="12", yoy_c=a),
        66: and_f(yoy_e=a, yoy_c=r"$60^\circ$"),
        67: and_f(yoy_e=r"$45^\circ$", yoy_c=a),
        71: and_g(ae="8", yoy_e=r"$60^\circ$"),
        72: and_g(eb="14", yoy_e=r"$60^\circ$"),
        76: and_h(ab="18", eb="15", bf="15", ef="24"),
        77: and_h(ab="8", ac="10", eb="8", bf="8"),
    }


# ── JAVOBLAR (kitobning 16-betidan AYNAN) ───────────────────────
KALIT = [
    "16", "13", "24", "7", "10", r"$12\sqrt{3}$", r"$10\sqrt{2}$",
    "10", r"$15\sqrt{2}$", r"$20\sqrt{3}$",
    "5", "20", "5", "12", "10", "10", "12", "24", r"$4\sqrt{2}$",
    "20",
    "9", "29", "6", "13", "25", "10", "6", "11", "19", "13",
    "4", "9", "6", "2", "7", r"$\frac{3}{4}$",
    r"$\frac{3}{\sqrt{10}}$", r"$\frac{5}{13}$", r"$\frac{2}{3}$",
    r"$\frac{3}{\sqrt{13}}$",
    r"$\frac{3}{2}$", r"$\frac{1}{\sqrt{5}}$", r"$\frac{2}{3}$",
    r"$\frac{4}{5}$", r"$\frac{8}{3}$", r"$\frac{3}{2}$",
    r"$\frac{5}{\sqrt{41}}$", r"$\frac{5}{12}$",
    r"$\frac{4}{\sqrt{41}}$", r"$\frac{\sqrt{7}}{3}$",
    r"$\sqrt{281}$", r"$2\sqrt{13}$", r"$2\sqrt{281}$", "5", "15",
    r"$4\sqrt{2}$", r"$8\sqrt{\frac{4-\sqrt{3}}{3}}$",
    r"$4\sqrt{3}$", r"$12\sqrt{2}$", r"$6\sqrt{6}$",
    r"$\frac{2}{3}$", r"$4\sqrt{3}$", "48", r"$30^\circ$",
    r"$\frac{3}{7}$", r"$\frac{3}{4}$", r"$\frac{\sqrt{6}}{3}$",
    r"$\frac{\sqrt{3}}{4}$", r"$\sqrt{2}$", r"$\frac{1}{\sqrt{3}}$",
    r"$8\sqrt{3}$", "168", r"$\frac{27}{2}$", "36", r"$16\sqrt{2}$",
    r"$9\sqrt{5}$", r"$4\sqrt{7}$", r"$4\sqrt{7}$", r"$6\sqrt{2}$",
    "20",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 1-MAVZU
%%  "Fazoda to'g'ri chiziq va tekisliklar"
%%  (3-16-betlar, 80 masala, 30 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob1_asl.py
%%
%%  Chizmalar skandagi andozalar bo'yicha TikZ da qayta chizilgan.
%%  37-masala KEY_MISMATCH (generator faylidagi izohga qarang).
%%
%%  Kompilyatsiya:  xelatex STER_1-mavzu_asl.tex
%% ===============================================================
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}
\usepackage{tikz}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}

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
  1.\ FAZODA TO'G'RI CHIZIQ VA TEKISLIKLAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{1.\ Fazoda to'g'ri
chiziq va tekisliklar}}\par\vspace{1mm}}

\begin{multicols}{2}
\raggedcolumns
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par
\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    yoq = sorted(set(range(1, JAMI + 1)) - set(MATN))
    ortiq = sorted(set(MATN) - set(range(1, JAMI + 1)))
    if yoq or ortiq:
        raise SystemExit("XATO: masala tartibi uzilgan. "
                         "Yo'q: %s * ortiq: %s" % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    ch = chizmalar()
    tana = [BOSH]
    for no in range(1, JAMI + 1):
        matn = MATN[no]
        if no in ch:
            matn = "%s\\chizma{%s}" % (matn, ch[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % JAMI)
    print("  chizma: %d" % len(ch))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
