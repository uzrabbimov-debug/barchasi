# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 4-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "To'g'ri parallelepiped", kitobning 34--43-beti, 56 masala.
Javob kaliti 43-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 34..43 = PDF 34..43.

TEKSHIRUV (`scratchpad/st3/oqilgan4.txt`): 56 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi (53--55 --- romboedr: qirrasi a, hamma yoq burchagi
60 bo'lganda V = a^3/sqrt(2), h = a*sqrt(6)/3; 56 --- kesim 45
gradus bo'lgani uchun h = m va S_yon = 2*sqrt(2)*Q). KEY_MISMATCH
YO'Q.

KITOB IMLOSI (AYNAN saqlanadi): 47, 48 --- "O'gma" (Og'ma o'rniga).

CHIZMALAR. 20 masalada chizma bor, hammasi TikZ da qayta
chizilgan (RECONSTRUCTED_VECTOR). Uchlar: pastki parallelogramm
A-B-C-D (tsiklik), E, F, G, H mos ravishda ularning ustida ---
kitobdagi har bir chizmada shu munosabat. Kitob bu mavzuda
jismni qarama-qarshi tomondan chizgan (A old-chapda, D old-
o'ngda), bu FAQAT qarash nuqtasi.

    python tools/materials/andoza/idc_ster_bob4_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_4-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 4, 34, 43, 56
NOM = "To'g'ri parallelepiped"

# ── TikZ: 3D -> 2D qiyshiq proyeksiya ───────────────────────────
DY, DZ = 0.32, 0.285


def _xy(p):
    x, y, z = p
    return (x + DY * y, z + DZ * y)


def P(p) -> str:
    return "(%.2f,%.2f)" % _xy(p)


# Asos parallelogramm: AB = u, AD = v; yon qirra = w.
U = (3.0, 0.0, 0.0)
V = (0.75, 2.3, 0.0)
W = (0.0, 0.0, 3.0)              # to'g'ri parallelepiped
W_OGMA = (1.15, 0.35, 2.55)      # og'ma parallelepiped

TOMON = {"A": "below left", "B": "below", "C": "right",
         "D": "below right", "E": "left", "F": "below right",
         "G": "right", "H": "above"}


def _ramka(ichi: str) -> str:
    return ("\\begin{tikzpicture}[scale=0.46,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}" % ichi)


def _uchlar(w=W, u=U, v=V) -> dict:
    A = (0.0, 0.0, 0.0)
    B = tuple(A[i] + u[i] for i in range(3))
    D = tuple(A[i] + v[i] for i in range(3))
    C = tuple(B[i] + v[i] for i in range(3))
    t = {"A": A, "B": B, "C": C, "D": D}
    for nom, p in (("E", A), ("F", B), ("G", C), ("H", D)):
        t[nom] = tuple(p[i] + w[i] for i in range(3))
    return t


# Ko'rinadigan / ko'rinmaydigan qirralar (D --- yashirin uch).
KOR = [("A", "B"), ("B", "C"), ("E", "F"), ("F", "G"),
       ("G", "H"), ("H", "E"), ("A", "E"), ("B", "F"),
       ("C", "G")]
YASH = [("D", "A"), ("D", "C"), ("D", "H")]

PUNKTIR = "dashed,line width=0.45pt"
QALIN = "line width=1.1pt"


def quti(nuqta=None, kesim=(), chiziq=(), yoz=(), burchak=(),
         ogma=False, w=None) -> str:
    """Parallelepiped chizmasi.

    `burchak` --- (uch, a, b, matn): `uch` dagi burchak yozuvi
                  (yoyi chizilmaydi, kitobdagidek kichik yozuv).
    """
    u = _uchlar(w or (W_OGMA if ogma else W))
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))
    s = []
    if kesim:
        s.append("\\fill[black!22] %s -- cycle;"
                 % " -- ".join(P(u[n]) for n in kesim))
    for a, b in KOR:
        s.append("\\draw %s -- %s;" % (P(u[a]), P(u[b])))
    for a, b in YASH:
        s.append("\\draw[%s] %s -- %s;" % (PUNKTIR, P(u[a]),
                                           P(u[b])))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[a]), P(u[b])))
    for nom in ("A", "B", "C", "D", "E", "F", "G", "H"):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(u[nom]), TOMON[nom], P(u[nom]), nom))
    for nom in (nuqta or {}):
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,above left=1pt] at %s {$%s$};"
                 % (P(u[nom]), P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = _xy(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    for nom, dx, dy, matn in burchak:
        px, py = _xy(u[nom])
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return _ramka("\n".join(s))


D30 = r"$30^\circ$"
D45 = r"$45^\circ$"
D60 = r"$60^\circ$"


def chizmalar() -> dict[int, str]:
    return {
        1: quti(kesim=("A", "B", "F", "E"),
                yoz=[("A", "E", "5", -0.34, 0),
                     ("A", "B", "4", 0, -0.32),
                     ("B", "C", "6", 0.30, -0.22)]),
        5: quti(chiziq=[("A", "G", PUNKTIR), ("C", "G", "")],
                yoz=[("A", "E", r"$2\sqrt{3}$", -0.52, 0)],
                burchak=[("A", 0.62, 0.16, D60),
                         ("C", -0.62, 0.16, D30)]),
        10: quti(yoz=[("A", "B", "4", 0, -0.32),
                      ("B", "C", r"$6\sqrt{3}$", 0.42, -0.22)],
                 burchak=[("A", 0.62, 0.16, D60)]),
        13: quti(chiziq=[("E", "C", PUNKTIR)],
                 yoz=[("A", "B", "6", 0, -0.32),
                      ("B", "C", "8", 0.30, -0.22),
                      ("E", "C", "14", 0.22, 0.10)],
                 burchak=[("A", 0.62, 0.16, D60)]),
        15: quti(chiziq=[("D", "F", PUNKTIR),
                         ("D", "B", PUNKTIR)],
                 yoz=[("A", "B", r"$4\sqrt{3}$", 0, -0.34),
                      ("B", "C", "5", 0.30, -0.22),
                      ("A", "E", r"$\sqrt{39}$", -0.52, 0)],
                 burchak=[("A", 0.62, 0.16, D30),
                          ("D", -0.50, 0.14, r"$\alpha$")]),
        16: quti(chiziq=[("C", "E", PUNKTIR),
                         ("C", "A", PUNKTIR)],
                 yoz=[("A", "B", "6", 0, -0.32),
                      ("B", "C", "4", 0.30, -0.22),
                      ("A", "E", r"$\sqrt{19}$", -0.52, 0)],
                 burchak=[("A", 0.62, 0.16, D60),
                          ("C", -0.58, 0.16, r"$\alpha$")]),
        17: quti(yoz=[("A", "B", r"$8\sqrt{2}$", 0, -0.34),
                      ("B", "C", "6", 0.30, -0.22),
                      ("A", "E", "5", -0.34, 0)],
                 burchak=[("A", 0.62, 0.16, D45)]),
        21: quti(yoz=[("A", "E", "$S_1$", 0.55, -0.30),
                      ("B", "F", "$S_2$", -0.45, -0.30)],
                 burchak=[("A", 0.62, 0.16, D60)]),
        23: quti(chiziq=[("A", "C", PUNKTIR), ("A", "G", PUNKTIR)],
                 yoz=[("A", "B", "5", 0, -0.32),
                      ("D", "H", "6", -0.34, 0)],
                 burchak=[("D", -0.50, 0.14, r"$\alpha$")]),
        25: quti(chiziq=[("B", "D", PUNKTIR), ("B", "H", PUNKTIR)],
                 yoz=[("B", "D", "12", 0.10, -0.26),
                      ("A", "E", "12", -0.34, 0)],
                 burchak=[("B", 0.42, 0.20, r"$\alpha$")]),
        29: quti(chiziq=[("A", "C", PUNKTIR), ("A", "G", PUNKTIR),
                         ("B", "D", PUNKTIR), ("B", "H", PUNKTIR)],
                 yoz=[("A", "E", "5", -0.34, 0)],
                 burchak=[("A", 0.62, 0.16, D30),
                          ("B", -0.62, 0.18, D45)]),
        33: quti(chiziq=[("A", "C", PUNKTIR), ("B", "D", PUNKTIR)],
                 yoz=[("D", "H", "18", -0.40, 0),
                      ("A", "C", "8", 0.10, 0.22),
                      ("B", "D", "6", -0.10, -0.24)]),
        37: quti(chiziq=[("A", "C", PUNKTIR), ("B", "D", PUNKTIR)],
                 yoz=[("D", "H", "5", -0.34, 0),
                      ("A", "C", "8", 0.10, 0.22),
                      ("B", "D", "6", -0.10, -0.24)]),
        39: quti(yoz=[("A", "E", "8", -0.34, 0),
                      ("A", "B", "6", 0, -0.32)],
                 burchak=[("A", 0.62, 0.16, D30)]),
        41: quti(chiziq=[("A", "C", PUNKTIR), ("A", "G", PUNKTIR),
                         ("B", "D", PUNKTIR), ("B", "H", PUNKTIR)],
                 yoz=[("A", "E", "3", -0.34, 0)],
                 burchak=[("A", 0.62, 0.16, D30),
                          ("B", -0.62, 0.18, D60)]),
        45: quti(ogma=True,
                 yoz=[("A", "B", "6", 0, -0.32)],
                 burchak=[("A", 0.60, 0.16, D30)]),
        47: quti(ogma=True,
                 yoz=[("A", "B", "6", 0, -0.32),
                      ("B", "C", "8", 0.30, -0.22),
                      ("B", "F", "8", 0.34, 0)],
                 burchak=[("A", 0.60, 0.16, D60),
                          ("B", 0.46, 0.20, D60)]),
        49: quti(ogma=True,
                 yoz=[("A", "B", "8", 0, -0.32),
                      ("A", "E", "10", -0.42, 0.10)],
                 burchak=[("A", 0.60, 0.16, D30),
                          ("C", -0.30, 0.24, D30)]),
        51: quti(ogma=True,
                 nuqta={"I": ("A", "E", 0.42), "K": ("B", "F", 0.42),
                        "J": ("C", "G", 0.42), "L": ("D", "H", 0.42)},
                 kesim=("I", "K", "J", "L"),
                 chiziq=[("I", "K", ""), ("K", "J", ""),
                         ("J", "L", PUNKTIR), ("L", "I", PUNKTIR)],
                 yoz=[("A", "E", "6", -0.42, 0),
                      ("I", "K", "4", -0.10, 0.24),
                      ("K", "J", "5", 0.24, -0.10)]),
        53: quti(ogma=True,
                 yoz=[("A", "B", "12", 0, -0.32),
                      ("B", "C", "12", 0.34, -0.22),
                      ("B", "F", "12", 0.38, 0)],
                 burchak=[("A", 0.60, 0.16, D60),
                          ("B", 0.46, 0.20, D60)]),
    }


_T = "To'g'ri parallelepiped"
_t = "to'g'ri parallelepiped"
_O = "Og'ma parallelepiped"

MATN: dict[int, str] = {
    1: r"%sda: $AD=4$; $DC=6$; $EA=5$; $S_{yon}=?$" % _T,
    2: "%s asosining tomonlari 5 va 6 ga, yon qirrasi esa 8 ga "
       "teng. Parallelepipedning yon sirtini toping." % _T,
    3: "%s yon yoqlarining diagonallari 17 va 10 ga, balandligi "
       "esa 8 ga teng. Parallelepipedning yon sirtini toping." % _T,
    4: "%s yon yoqlarining diagonallari 15 va 20 ga, balandligi "
       "esa 12 ga teng. Parallelepipedning yon sirtini "
       "toping." % _T,
    5: r"%sda: $\angle GCD=30^\circ$; $\angle GAD=60^\circ$; "
       r"$HA=2\sqrt{3}$; $S_{yon}=?$" % _T,
    6: r"%sning yon yog'i diagonallari asos tekisligi bilan "
       r"$30^\circ$ va $60^\circ$ burchak tashkil qiladi. Agar "
       r"parallelepiped balandligi $4\sqrt{3}$ ga teng bo'lsa, "
       r"uning yon sirtini toping." % _T,
    7: r"%s asosining tomonlari 4 va 6 ga teng bo'lib, ular "
       r"$30^\circ$ li burchak tashkil qiladi. Parallelepipedning "
       r"balandligi 5 ga teng bo'lsa, to'la sirti yuzini "
       r"toping." % _T,
    8: r"%s asosining tomonlari 5 va 4 ga teng bo'lib, ular "
       r"$30^\circ$ li burchak tashkil qiladi. Parallelepipedning "
       r"balandligi 6 ga teng bo'lsa, to'la sirti yuzini "
       r"toping." % _T,
    9: r"%s asosining tomonlari 6 va 5 ga teng bo'lib, ular "
       r"$30^\circ$ li burchak tashkil qiladi. Agar "
       r"parallelepipedning to'la sirti 135 ga teng bo'lsa, uning "
       r"yon sirtini toping." % _T,
    10: r"%sda: $AD=4$; $DC=6\sqrt{3}$; $\angle BAD=60^\circ$; "
        r"$S_{to'la}=200$; $S_{yon}=?$" % _T,
    11: r"%s asosining tomonlari $4\sqrt{3}$ va 6 ga teng bo'lib, "
        r"ular $30^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepipedning balandligi 5 ga teng bo'lsa, uning "
        r"kichik diagonali uzunligini toping." % _T,
    12: r"%s asosining tomonlari 8 va $5\sqrt{2}$ ga teng bo'lib, "
        r"ular $45^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepipedning balandligi 6 ga teng bo'lsa, uning "
        r"kichik diagonali uzunligini toping." % _T,
    13: r"%sda: $AD=6$; $\angle BAD=60^\circ$; $DC=8$; $EC=14$; "
        r"$EA=?$" % _T,
    14: r"%s asosining tomonlari $4\sqrt{3}$ va 6 ga teng bo'lib, "
        r"ular $30^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepipedning katta diagonali 16 ga teng bo'lsa, "
        r"uning balandligini toping." % _T,
    15: r"%sda: $CB=5$; $AB=4\sqrt{3}$; $\angle DAB=30^\circ$; "
        r"$AE=\sqrt{39}$ $\angle FDB=?$" % _T,
    16: r"%sda: $CB=4$; $AB=6$; $\angle DAB=60^\circ$; "
        r"$EA=\sqrt{19}$; $\mathrm{ctg}(\angle GCE)=?$" % _T,
    17: r"%sda: $AB=8\sqrt{2}$; $CB=6$; $\angle BAD=45^\circ$; "
        r"$EA=5$; $V=?$" % _T,
    18: r"%s asosining tomonlari $6\sqrt{2}$ va 10 ga teng bo'lib, "
        r"ular $45^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepiped balandligi 4 ga teng bo'lsa, uning "
        r"hajmini toping." % _T,
    19: r"%s asosining tomonlari 8 va $9\sqrt{2}$ ga teng bo'lib, "
        r"ular $45^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepipedning hajmi 288 ga teng bo'lsa, uning "
        r"balandligini toping." % _T,
    20: r"%s asosining tomonlari 6 va $6\sqrt{3}$ ga teng bo'lib, "
        r"ular $60^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepipedning hajmi 324 ga teng bo'lsa, uning "
        r"balandligini toping." % _T,
    21: r"%sda: $\angle DAB=60^\circ$; $S_{ABCD}=6$; "
        r"$S_1=10\sqrt{3}$; $S_2=20$; $V=?$" % _T,
    22: r"%s asosining o'tkir burchagi $30^\circ$ ga, yuzi 12 ga "
        r"teng. Agar parallelepiped yon yoqlari yuzalari 60 va 80 "
        r"ga teng bo'lsa, uning hajmini toping." % _T,
    23: r"%sda: $ABCD$-romb; $EC$-katta diagonal; $AB=5$; "
        r"$\sin\alpha=\frac{24}{25}$; $GC=6$; $EC=?$" % _T,
    24: r"%s asosining o'tkir burchagi $60^\circ$, kichik "
        r"diagonali 8 ga teng bo'lgan rombdan iborat. Agar "
        r"parallelepiped balandligi 8 ga teng bo'lsa, uning katta "
        r"diagonalini toping." % _T,
    25: r"%sda: $ABCD$-romb; $EA=12$; $DB=12$; $\alpha=?$" % _T,
    26: r"%sning asosi o'tkir burchagi $60^\circ$ ga, kichik "
        r"diagonali 6 ga teng bo'lgan rombdan iborat. "
        r"Parallelepipedning katta diagonali 12 ga teng. "
        r"Parallelepiped katta diagonali va asos tekisligi "
        r"orasidagi burchakni toping." % _T,
    27: r"%s asosining tomonlari 8 va 5 ga teng bo'lib, ular "
        r"$60^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepiped balandligi 7 ga teng bo'lsa, kichik "
        r"diagonali asos tekisligi bilan qanday burchak tashkil "
        r"qiladi?" % _T,
    28: r"%s asosining tomonlari 8 va 6 ga teng bo'lib, ular "
        r"$60^\circ$ li burchak tashkil qiladi. Agar "
        r"parallelepiped balandligi $\sqrt{37}$ teng bo'lsa, katta "
        r"diagonalining asos tekisligi bilan tashkil qilgan "
        r"burchakning tangensini toping." % _T,
    29: r"%sda: $ABCD$-romb; $\angle GAB=30^\circ$; "
        r"$\angle HBD=45^\circ$; $EA=5$; $S_{yon}=?$" % _T,
    30: r"%s asosi rombdan iborat. Parallelepipedning "
        r"diagonallari asos tekisligi bilan $30^\circ$ va "
        r"$45^\circ$ burchak tashkil qiladi. Agar parallelepiped "
        r"balandligi 8 ga teng bo'lsa, uning yon sirti yuzini "
        r"toping." % _T,
    31: r"%s asosining o'tkir burchagi $30^\circ$ ga, tomoni 6 ga "
        r"teng bo'lgan rombdan iborat. Agar parallelepiped "
        r"balandligi 15 ga teng bo'lsa, uning to'la sirtini "
        r"toping." % _T,
    32: r"%s asosining o'tkir burchagi $30^\circ$ ga, tomoni 8 ga "
        r"teng bo'lgan rombdan iborat. Agar parallelepiped "
        r"balandligi 5 ga teng bo'lsa, uning to'la sirtini "
        r"toping." % _T,
    33: r"%sda: $ABCD$-romb; $BD=6$; $AC=8$; $GC=18$; "
        r"$S_{to'la}=?$" % _T,
    34: "%sning asosi diagonallari 12 va 5 ga teng bo'lgan "
        "rombdan iborat. Agar parallelepipedning balandligi 4 ga "
        "teng bo'lsa, uning to'la sirtini toping." % _T,
    35: "%s asosi rombdan iborat. Agar parallelepipedning "
        "diagonal kesim yuzalari 24 va 32 ga teng bo'lsa, uning "
        "yon sirtini toping." % _T,
    36: r"%s asosi rombdan iborat. Agar parallelepipedning "
        r"diagonal kesim yuzalari $S_1$ va $S_2$ ga teng bo'lsa, "
        r"uning yon sirtini toping." % _T,
    37: r"%sda: $ABCD$-romb; $BD=6$; $AC=8$; $GC=5$; $V=?$" % _T,
    38: "%sning asosi diagonallari 10 va 12 ga teng bo'lgan "
        "rombdan iborat. Agar parallelepiped balandligi 4 ga teng "
        "bo'lsa, uning hajmini toping." % _T,
    39: r"%s asosi tomoni 6 ga, o'tkir burchagi $30^\circ$ ga teng "
        r"bo'lgan rombdan iborat. Agar parallelepiped balandligi "
        r"8 ga teng bo'lsa, uning hajmini toping." % _T,
    40: r"%s asosi tomoni 8 ga, o'tkir burchagi $45^\circ$ ga teng "
        r"bo'lgan rombdan iborat. Agar parallelepiped balandligi "
        r"$3\sqrt{2}$ ga teng bo'lsa, uning hajmini toping." % _T,
    41: r"%sda: $ABCD$-romb; $\angle HBD=60^\circ$; "
        r"$\angle GAC=30^\circ$; $EA=3$; $V=?$" % _T,
    42: r"%sning asosi rombdan iborat. Parallelepiped balandligi "
        r"4 ga teng bo'lib, diagonallari asos tekisligi bilan "
        r"$30^\circ$ va $60^\circ$ burchak tashkil qiladi. "
        r"Parallelepipedning hajmini toping." % _T,
    43: "%sning asosi yuzi 24 ga teng bo'lgan rombdan iborat. "
        "Parallelepipedning diagonal kesim yuzalari 30 va 40 ga "
        "teng bo'lsa, parallelepipedning hajmini toping." % _T,
    44: r"%sning asosi yuzi $S$ ga teng bo'lgan rombdan iborat. "
        r"Parallelepipedning diagonal kesim yuzalari $S_1$ va "
        r"$S_2$ ga teng bo'lsa, parallelepipedning hajmini "
        r"toping." % _T,
    45: r"%sning barcha yoqlari tomoni 6 ga, o'tkir burchagi "
        r"$30^\circ$ ga teng rombdan iborat. Parallelepipedning "
        r"to'la sirtini toping." % _O,
    46: r"%sning barcha yoqlari tomoni 10 ga, o'tkir burchagi "
        r"$30^\circ$ ga teng rombdan iborat. Parallelepipedning "
        r"to'la sirtini toping." % _O,
    47: r"O'gma parallelepipedning asosi tomonlari 6 va 8 ga, "
        r"o'tkir burchagi esa $60^\circ$ ga teng bo'lgan "
        r"parallelogrammdan iborat. Parallelepipedning barcha yon "
        r"yoqlari o'tkir burchagi $60^\circ$ ga teng bo'lgan "
        r"parallelogrammdan iborat. Parallelepipedning yon qirrasi "
        r"8 ga teng bo'lsa, to'la sirtini toping.",
    48: r"O'gma parallelepipedning asosi tomonlari 8 va 10 ga, "
        r"o'tkir burchagi esa $45^\circ$ ga teng bo'lgan "
        r"parallelogrammdan iborat. Parallelepipedning barcha yon "
        r"yoqlari o'tkir burchagi $45^\circ$ ga teng bo'lgan "
        r"parallelogrammdan iborat. Parallelepipedning yon qirrasi "
        r"6 ga teng bo'lsa, to'la sirtini toping.",
    49: r"%sda: $ABCD$-romb; $AD=8$; $\angle BAD=30^\circ$ "
        r"$HA=10$, yon qirralari asos tekisligi bilan $30^\circ$ "
        r"burchak hosil qiladi. $V=?$" % _O,
    50: r"%sning asosi tomoni 10 ga, o'tkir burchagi $45^\circ$ ga "
        r"teng bo'lgan rombdan iborat. Parallelepipedning barcha "
        r"yon qirralari 8 ga teng bo'lib, asos tekisligi bilan "
        r"$30^\circ$ burchak hosil qiladi. Parallelepipedning "
        r"hajmini toping." % _O,
    51: "%sning perpendikulyar kesimi tomoni 4 va 5 ga teng "
        "bo'lgan to'g'ri to'rtburchakdan iborat. Agar yon qirra "
        "uzunligi 6 ga teng bo'lsa, parallelepiped hajmini "
        "toping." % _O,
    52: "%sning perpendikulyar kesimi tomoni 6 va 8 ga teng "
        "bo'lgan to'g'ri to'rtburchakdan iborat. Agar yon qirra "
        "uzunligi 10 ga teng bo'lsa, parallelepiped hajmini "
        "toping." % _O,
    53: r"Parallelepiped barcha yoqlari tomoni 12 ga, o'tkir "
        r"burchagi $60^\circ$ ga teng bo'lgan romblardan iborat. "
        r"Parallelepipedning balandligini toping.",
    54: r"Parallelepiped barcha yoqlari tomoni 18 ga, o'tkir "
        r"burchagi $60^\circ$ ga teng bo'lgan romblardan iborat. "
        r"Parallelepipedning balandligini toping.",
    55: r"Parallelepiped barcha yoqlari tomoni 6 ga, o'tkir "
        r"burchagi $60^\circ$ ga teng bo'lgan romblardan iborat. "
        r"Parallelepipedning hajmini toping.",
    56: r"%s asosi rombdan iborat. Ostki asosining bir tomoni va "
        r"ustki asosining bu tomonga qarama-qarshi tomoni orqali "
        r"kesim o'tkazildi. Kesim yuzi $Q$ ga teng bo'lib, asos "
        r"tekisligi bilan $45^\circ$ burchak tashkil qiladi. "
        r"Parallelepiped yon sirti yuzini toping." % _T,
}


# ── JAVOBLAR (kitobning 43-betidan AYNAN) ───────────────────────
KALIT = [
    "100", "176", "336", "600", r"$32\sqrt{3}$", r"$128\sqrt{3}$",
    "124", "128", "105", "128", r"$\sqrt{37}$", r"$\sqrt{70}$",
    r"$4\sqrt{3}$", "10", r"$60^\circ$", r"$\frac{1}{2}$",
    "240", "240", "4",
    "6", r"$30\sqrt{2}$", r"$120\sqrt{2}$", "10", "16",
    r"$45^\circ$", r"$30^\circ$", r"$45^\circ$",
    r"$\frac{1}{2}$", "100", "256", "396", "224", "408", "164",
    "80", r"$2\sqrt{S_1^2+S_2^2}$", "120", "240",
    "144", "192", r"$\frac{27}{2}$", "32", "120",
    r"$\frac{\sqrt{2SS_1S_2}}{2}$", "108", "300",
    r"$160\sqrt{3}$", r"$188\sqrt{2}$", "160", r"$200\sqrt{2}$",
    "120", "480", r"$4\sqrt{6}$", r"$6\sqrt{6}$",
    r"$108\sqrt{2}$", r"$2\sqrt{2}Q$",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 4-MAVZU
%%  "To'g'ri parallelepiped"
%%  (34-43-betlar, 56 masala, 20 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob4_asl.py
%%
%%  56/56 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_4-mavzu_asl.tex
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
  4.\ TO'G'RI PARALLELEPIPED}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{4.\ To'g'ri
parallelepiped}}\par\vspace{1mm}}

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
