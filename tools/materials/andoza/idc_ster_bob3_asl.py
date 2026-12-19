# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 3-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "To'g'ri burchakli parallelepiped", kitobning 24--33-beti,
67 masala. Javob kaliti 33-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 24..33 = PDF 24..33 (chop etilgan raqamdan
tekshirilgan).

TEKSHIRUV (`scratchpad/st3/oqilgan3.txt`): 67 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi. 65--67 --- yon sirt bo'ylab eng qisqa yo'l: sirtni
yoyib, 65 uchun sqrt(12^2+9^2)=15, 66 uchun sqrt(12^2+5^2)=13,
67 uchun to'liq aylanish sqrt(40^2+9^2)=41. Ziddiyat YO'Q.

KITOB IMLOSI (AYNAN saqlanadi): 25, 26 --- "Qirrralarining";
54 --- "Agar K nuqta FG qirrasining o'rtasi." (fe'lsiz).

CHIZMALAR. 14 masalada chizma bor, hammasi TikZ da qayta
chizilgan (RECONSTRUCTED_VECTOR). Uchlar nomlanishi: pastki
kvadrat A-B-C-D (tsiklik tartibda), E, F, G, H mos ravishda
ularning ustida --- kitobdagi har bir chizmada shu munosabat
saqlanadi (10-chizmada kitob D ni old-o'ngga chizgan, bu faqat
QARASH NUQTASI, tsiklik tartib o'zgarmaydi). 2-chizmada kitob
ustki uchlarni I, J, K, L deb belgilagan --- AYNAN saqlanadi.

    python tools/materials/andoza/idc_ster_bob3_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_3-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 3, 24, 33, 67
NOM = "To'g'ri burchakli parallelepiped"

# ── TikZ: 3D -> 2D qiyshiq proyeksiya ───────────────────────────
DY, DZ = 0.32, 0.285
AX, BY, CZ = 3.0, 2.4, 3.0      # chizmadagi o'lchovlar (sxematik)


def _xy(p):
    x, y, z = p
    return (x + DY * y, z + DZ * y)


def P(p) -> str:
    return "(%.2f,%.2f)" % _xy(p)


# Pastki kvadrat A-B-C-D, ustida E-F-G-H.
UCH = {"A": (0, 0, 0), "B": (AX, 0, 0), "C": (AX, BY, 0),
       "D": (0, BY, 0), "E": (0, 0, CZ), "F": (AX, 0, CZ),
       "G": (AX, BY, CZ), "H": (0, BY, CZ)}
# 2-chizmada ustki uchlar I, J, K, L deb nomlangan.
UCH_IJKL = {"A": UCH["A"], "B": UCH["B"], "C": UCH["C"],
            "D": UCH["D"], "I": UCH["E"], "J": UCH["F"],
            "K": UCH["G"], "L": UCH["H"]}

TOMON = {"A": "below left", "B": "below", "C": "right",
         "D": "above left", "E": "left", "F": "below right",
         "G": "right", "H": "above",
         "I": "left", "J": "below right", "K": "right",
         "L": "above"}

# Ko'rinadigan va ko'rinmaydigan qirralar (nomdan qat'i nazar).
KOR = [(0, 1), (1, 2), (4, 5), (5, 6), (6, 7), (7, 4),
       (0, 4), (1, 5), (2, 6)]
YASH = [(3, 0), (3, 2), (3, 7)]


def _ramka(ichi: str) -> str:
    return ("\\begin{tikzpicture}[scale=0.46,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}" % ichi)


def quti(uch=None, nuqta=None, kesim=(), chiziq=(), yoz=(),
         yolak=()) -> str:
    """Parallelepiped chizmasi (kub generatoridagi bilan bir xil API).

    `nuqta`  --- nom -> (nom_a, nom_b, t): ikki uch orasidagi nuqta.
    `kesim`  --- bo'yaladigan ko'pburchak nomlari.
    `chiziq` --- (a, b, uslub) qo'shimcha kesmalar.
    `yoz`    --- (a, b, matn, dx, dy) son belgilari.
    `yolak`  --- nomlar ketma-ketligi: qalin siniq chiziq.
    """
    asos = dict(uch or UCH)
    tartib = list(asos)              # A B C D E F G H (yoki I..L)
    u = dict(asos)
    for nom, (a, b, t) in (nuqta or {}).items():
        u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                       for i in range(3))

    s = []
    if kesim:
        s.append("\\fill[black!22] %s -- cycle;"
                 % " -- ".join(P(u[n]) for n in kesim))
    for i, j in KOR:
        s.append("\\draw %s -- %s;" % (P(u[tartib[i]]),
                                       P(u[tartib[j]])))
    for i, j in YASH:
        s.append("\\draw[dashed,line width=0.45pt] %s -- %s;"
                 % (P(u[tartib[i]]), P(u[tartib[j]])))
    for a, b, uslub in chiziq:
        s.append("\\draw%s %s -- %s;"
                 % (("[%s]" % uslub) if uslub else "",
                    P(u[a]), P(u[b])))
    if yolak:
        s.append("\\draw[line width=1.0pt] %s;"
                 % " -- ".join(P(u[n]) for n in yolak))
    for nom in tartib + list(nuqta or {}):
        joy = TOMON.get(nom, "above left")
        s.append("\\fill %s circle (1.1pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(u[nom]), joy, P(u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = _xy(m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return _ramka("\n".join(s))


QALIN = "line width=1.1pt"
PUNKTIR = "dashed,line width=0.45pt"


def chizmalar() -> dict[int, str]:
    return {
        2: quti(UCH_IJKL,
                yoz=[("A", "B", "5", 0, -0.32),
                     ("B", "C", "6", 0.18, -0.26),
                     ("C", "K", "8", 0.30, 0)]),
        10: quti(chiziq=[("A", "G", QALIN)],
                 yoz=[("A", "B", "6", 0, -0.32),
                      ("B", "C", "8", 0.18, -0.26),
                      ("C", "G", "24", 0.34, 0)]),
        14: quti(kesim=("A", "E", "G", "C"),
                 chiziq=[("A", "G", QALIN)],
                 yoz=[("A", "B", "4", 0, -0.32),
                      ("B", "C", "3", 0.18, -0.26),
                      ("A", "G", "13", 0.18, 0.18)]),
        37: quti(),
        41: quti(chiziq=[("E", "G", ""), ("E", "B", ""),
                         ("G", "B", "")],
                 yoz=[("E", "G", "8", 0, 0.26),
                      ("E", "B", "6", -0.30, 0),
                      ("G", "B", "8", 0.30, 0)]),
        43: quti(chiziq=[("E", "G", ""), ("E", "B", ""),
                         ("G", "B", "")],
                 yoz=[("E", "G", r"$\sqrt{261}$", 0, 0.28),
                      ("E", "B", "10", -0.34, 0),
                      ("G", "B", "17", 0.34, 0)]),
        47: quti(nuqta={"K": ("F", "G", 0.5)},
                 chiziq=[("A", "K", PUNKTIR)],
                 yoz=[("A", "E", "12", -0.34, 0),
                      ("A", "B", "4", 0, -0.32),
                      ("B", "C", "6", 0.18, -0.26),
                      ("A", "K", "$x$", 0.20, 0.10)]),
        49: quti(nuqta={"K": ("F", "G", 0.8)},
                 chiziq=[("A", "K", PUNKTIR)],
                 yoz=[("A", "E", "5", -0.32, 0),
                      ("A", "B", "6", 0, -0.32),
                      ("B", "C", "10", 0.20, -0.26),
                      ("A", "K", "$x$", 0.20, 0.10)]),
        51: quti(kesim=("D", "A", "F"),
                 chiziq=[("D", "F", PUNKTIR), ("A", "F", "")],
                 yoz=[("A", "B", "16", 0, -0.32),
                      ("B", "C", "8", 0.18, -0.26),
                      ("B", "F", "12", 0.32, 0)]),
        53: quti(nuqta={"I": ("F", "G", 0.5)},
                 kesim=("A", "I", "D"),
                 chiziq=[("A", "I", ""), ("I", "D", PUNKTIR),
                         ("A", "D", PUNKTIR)]),
        55: quti(kesim=("A", "F", "C"),
                 chiziq=[("A", "F", ""), ("F", "C", ""),
                         ("A", "C", PUNKTIR)],
                 yoz=[("A", "E", r"$\sqrt{99}$", -0.48, 0),
                      ("A", "B", r"$\sqrt{70}$", 0, -0.34),
                      ("B", "C", r"$\sqrt{126}$", 0.34, -0.26)]),
        65: quti(nuqta={"I": ("B", "C", 0.3),
                        "J": ("C", "G", 0.45)},
                 yolak=("A", "I", "J", "H"),
                 yoz=[("A", "E", "9", -0.32, 0),
                      ("A", "B", "3", 0, -0.32),
                      ("B", "C", "6", 0.20, -0.26)]),
        66: quti(nuqta={"I": ("B", "C", 0.3),
                        "J": ("C", "G", 0.45)},
                 yolak=("A", "I", "J", "H"),
                 yoz=[("A", "E", "5", -0.32, 0),
                      ("A", "B", "4", 0, -0.32),
                      ("B", "C", "4", 0.20, -0.26)]),
        67: quti(nuqta={"I": ("B", "C", 0.3),
                        "J": ("C", "G", 0.45),
                        "K": ("G", "H", 0.55)},
                 yolak=("A", "I", "J", "K", "E"),
                 yoz=[("A", "E", "9", -0.32, 0),
                      ("A", "B", "12", 0, -0.32),
                      ("B", "C", "8", 0.20, -0.26)]),
    }


_P = "To'g'ri burchakli parallelepiped"
_p = "to'g'ri burchakli parallelepiped"

MATN: dict[int, str] = {
    1: "Eni, bo'yi va balandligi mos ravishda 4;5 va 6 ga teng "
       "bo'lgan %s yon sirtining yuzini toping." % _p,
    2: r"$ABCDIJKL$ %s; $AB=5$; $BC=6$; $CK=8$; $S_{yon}=?$" % _p,
    3: "Asosining tomonlari 4 va 5 ga teng bo'lgan %s yon "
       "sirtining yuzi 90 ga teng. Parallelepipedning balandligi "
       "uzunligini toping." % _p,
    4: "Asosining tomonlari 7 va 11 ga teng bo'lgan %s yon "
       "sirtining yuzi 216 ga teng. Parallelepipedning balandligi "
       "uzunligini toping." % _p,
    5: "Asosining tomonlari 2:3 nisbatda, balandligi 4 ga teng "
       "bo'lgan %s berilgan. Parallelepiped yon sirtining yuzi "
       "120 ga teng bo'lsa, asosining yuzini toping." % _p,
    6: "Qirralarining uzunligi 4;5 va 6 ga teng bo'lgan %sning "
       "to'la sirti yuzini toping." % _p,
    7: "Qirralarining uzunligi 5;6 va 8 ga teng bo'lgan %sning "
       "to'la sirti yuzini toping." % _p,
    8: "Qirralarining uzunliklari nisbati 1:2:3 kabi bo'lgan "
       "%sning to'la sirtining yuzi 198 ga teng. Parallelepiped "
       "qirralari yig'indisini toping." % _p,
    9: "Qirralarining uzunliklari 2:3:4 kabi nisbatda bo'lgan %s "
       "to'la sirtining yuzi 208 ga teng. Parallelepiped barcha "
       "qirralarining yig'indisini toping." % _p,
    10: r"$ABCDEFGH-$ %s; $AD=6$; $DC=8$; $CG=24$; $AG=?$" % _p,
    11: "Qirralarining uzunligi 12;16 va 21 ga teng bo'lgan "
        "%sning diagonali uzunligini toping." % _p,
    12: "Asosining tomonlari 12 va 15 ga teng bo'lgan %sning "
        "diagonali 21 ga teng. Parallelepiped balandligini "
        "toping." % _p,
    13: "Asosining tomonlari 2 va 3 ga teng bo'lgan %sning "
        "diagonali 7 ga teng. Uning balandligini toping." % _p,
    14: r"$ABCDEFGH-$ %s; $AB=4$; $BC=3$; $AG=13$; "
        r"$S_{AEGC}=?$" % _p,
    15: "%s asosining tomonlari 12 va 16 ga teng. Parallelepiped "
        "diagonalining uzunligi 25 ga teng bo'lsa, uning diagonal "
        "kesim yuzini toping." % _P,
    16: r"%s asosining tomonlari 6 va 8 ga teng. Parallelepipedning "
        r"diagonali asos tekisligi bilan $45^\circ$ li burchak "
        r"tashkil qilsa, parallelepiped to'la sirtining yuzini "
        r"toping." % _P,
    17: r"Asosining tomonlari 8 va 15 ga, diagonali esa asos "
        r"tekisligi bilan $45^\circ$ ga teng bo'lgan %s to'la "
        r"sirtining yuzini toping." % _p,
    18: "%sning barcha qirralari yig'indisi 24 ga, diagonali 4 ga "
        "teng. Parallelepiped to'la sirtining yuzini toping." % _P,
    19: "%sning barcha qirralari yig'indisi 36 ga, diagonali 7 ga "
        "teng. Parallelepiped to'la sirtining yuzini toping." % _P,
    20: "%sning barcha qirralari yig'indisi 48 ga, diagonali 8 ga "
        "teng. Parallelepiped to'la sirtining yuzini toping." % _P,
    21: "%s to'la sirtining yuzi 125 ga, diagonali 10 ga teng "
        "bo'lsa, barcha qirralari yig'indisini toping." % _P,
    22: "%s to'la sirtining yuzi 175 ga, diagonali 15 ga teng. "
        "Parallelepipedning barcha qirralari yig'indisini "
        "toping." % _P,
    23: "%s to'la sirtining yuzi 69 ga, barcha qirralari "
        "yig'indisi esa 52 ga teng. Parallelepiped diagonalining "
        "uzunligini toping." % _P,
    24: "%s to'la sirtining yuzi 145 ga, barcha qirralari "
        "yig'indisi esa 68 ga teng. Parallelepiped diagonalining "
        "uzunligini toping." % _P,
    25: "Qirrralarining uzunliklari 4;6 va 8 ga teng bo'lgan "
        "%sning hajmini toping." % _p,
    26: "Qirrralarining uzunliklari 6;10 va 12 ga teng bo'lgan "
        "%sning hajmini toping." % _p,
    27: "Asosining tomonlari 6 va 8 ga, diagonali esa 26 ga teng "
        "bo'lgan %sning hajmini toping." % _p,
    28: "Asosining tomonlari 12 va 16 ga, diagonali esa 29 ga teng "
        "bo'lgan %sning hajmini toping." % _p,
    29: "Qirralarining uzunliklari 6:3:2 kabi nisbatda bo'lgan "
        "%sning diagonali 14 ga teng. Parallelepiped hajmini "
        "toping." % _p,
    30: "Qirralarining uzunliklari 2:3:6 kabi nisbatda bo'lgan "
        "%sning diagonali 35 ga teng bo'lsa, uning hajmini "
        "toping." % _p,
    31: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=2$ tenglik o'rinli bo'lsa, parallelepiped "
        r"to'la sirti yuzining hajmiga nisbatini toping." % _P,
    32: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=1$ tenglik o'rinli bo'lsa, parallelepiped "
        r"to'la sirti yuzining hajmiga nisbatini toping." % _P,
    33: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=\frac{1}{4}$ tenglik o'rinli. Parallelepiped "
        r"to'la sirtining yuzi 80 ga teng bo'lsa, uning hajmini "
        r"toping." % _P,
    34: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=\frac{11}{6}$ tenglik o'rinli. Parallelepiped "
        r"to'la sirtining yuzi 55 ga teng bo'lsa, uning hajmini "
        r"toping." % _P,
    35: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=\frac{5}{6}$ tenglik o'rinli. Agar "
        r"parallelepiped hajmi 54 ga teng bo'lsa, uning to'la "
        r"sirtining yuzini toping." % _P,
    36: r"%sning $a;b;c$ qirralari uchun $\frac{1}{a}+\frac{1}{b}"
        r"+\frac{1}{c}=\frac{3}{4}$ tenglik o'rinli. Agar "
        r"parallelepiped hajmi 72 ga teng bo'lsa, uning to'la "
        r"sirtining yuzini toping." % _P,
    37: r"$ABCDEFGH-$ %s; $S_{ABEF}=18$; $S_{BCGF}=24$; "
        r"$S_{EFGH}=12$; $V=?$" % _p,
    38: "%s yoqlarining yuzalari 12; 15 va 20 ga teng. "
        "Parallelepiped hajmini toping." % _P,
    39: "%s yoqlarining yuzalari 20; 24 va 30 ga teng. "
        "Parallelepiped diagonali uzunligini toping." % _P,
    40: "%s yoqlarining yuzalari 12; 18 va 54 ga teng. "
        "Parallelepiped diagonali uzunligini toping." % _P,
    41: r"$ABCDEFGH-$ %s; $EG=8$; $EB=6$; $GB=8$; $AG=?$" % _p,
    42: "%sning yoqlari diagonallari uzunliklari mos ravishda 12; "
        "14 va 16 ga teng. Parallelepipedning diagonalini "
        "toping." % _P,
    43: r"$ABCDEFGH-$ %s; $EB=10$; $EG=\sqrt{261}$; $GB=17$; "
        r"$V=?$" % _p,
    44: r"%sning yoqlari diagonallari uzunliklari mos ravishda 10; "
        r"$\sqrt{136}$ va $\sqrt{164}$ ga teng. Parallelepipedning "
        r"hajmini toping." % _P,
    45: r"%sning yoqlari diagonallari uzunliklari mos ravishda 5; "
        r"$\sqrt{34}$ va $\sqrt{41}$ ga teng. Parallelepiped to'la "
        r"sirtining yuzini toping." % _P,
    46: r"%sning yoqlari diagonallari uzunliklari mos ravishda "
        r"$\sqrt{41}$; $\sqrt{52}$ va $\sqrt{61}$ ga teng. "
        r"Parallelepiped to'la sirtining yuzini toping." % _P,
    47: r"$ABCDEFGH-$ %s; $AB=4$;$BC=6$; $AE=12$; $FK=KG$; "
        r"$AK=?$" % _p,
    48: r"$ABCDEFGH$ %sda $AB=6$; $BC=16$ va $AE=24$. Agar $K$ "
        r"nuqta $FG$ qirrasining o'rtasi bo'lsa, $AK$ kesma "
        r"uzunligini toping." % _p,
    49: r"$ABCDEFGH-$ %s; $AE=5$; $AB=6$; $BC=10$; $FK{:}KG=4{:}1$; "
        r"$AK=?$" % _p,
    50: r"$ABCDEFGH$ %sda $AB=12$; $BC=20$ va $AE=15$. Agar $K$ "
        r"nuqta $FG$ qirrada olingan bo'lib, $FK:KG=4$ bo'lsa, "
        r"$AK$ ni toping." % _p,
    51: r"$ABCDEFGH-$ %s; $AB=16$; $BC=8$; $BF=12$; "
        r"$S_{DAF}=?$" % _p,
    52: r"$ABCDEFGH$ %sda $AB=12$; $BC=10$ va $AE=5$ bo'lsa, $AFD$ "
        r"uchburchakning yuzini toping." % _p,
    53: r"$ABCDEFGH-$ %s; $AE=20$; $AB=15$; $BC=10$; $FI=IG$; "
        r"$S_{AID}=?$" % _p,
    54: r"$ABCDEFGH$ %sda $AB=20$; $BC=12$ va $AE=21$. Agar $K$ "
        r"nuqta $FG$ qirrasining o'rtasi. $AKD$ uchburchakning "
        r"yuzini toping." % _p,
    55: r"$ABCDEFGH-$ %s; $AE=\sqrt{99}$; $AB=\sqrt{70}$; "
        r"$BC=\sqrt{126}$; $S_{AFC}=?$" % _p,
    56: r"$ABCDEFGH$ %sda $AB=\sqrt{42}$; $BC=\sqrt{102}$ va "
        r"$AE=\sqrt{154}$. $AFC$ uchburchak yuzini toping." % _p,
    57: "%sning nechta simmetriya tekisligi mavjud?" % _P,
    58: "Asosi kvadrat bo'lgan %sning nechta simmetriya tekisligi "
        "mavjud?" % _p,
    59: "Qirralari 12; 14 va 16 bo'lgan %s tomoni 1 ga teng "
        "bo'lgan kubchalarga ajratib chiqildi. Parallelepipeddan "
        "1 kubcha qalinligidagi tashqi sirtni olib tashlash uchun "
        "nechta kubcha olib tashlanishi kerak?" % _p,
    60: "Qirralari 22; 27 va 30 bo'lgan %s tomoni 1 ga teng "
        "bo'lgan kubchalarga ajratib chiqildi. Parallelepipeddan "
        "1 kubcha qalinligidagi tashqi sirtni olib tashlash uchun "
        "nechta kubcha olib tashlanishi kerak?" % _p,
    61: "Parallelepiped qirralari 6, 8 va 10 ga teng. Uning barcha "
        "sirti bo'yaldi va qirrasi 1 ga teng bo'lgan kubchalarga "
        "ajratildi. Nechta kubchaning faqat 1 ta yog'i bo'yalgan?",
    62: "Parallelepiped qirralari 10, 12 va 15 ga teng. Uning "
        "barcha sirti bo'yaldi va qirrasi 1 ga teng bo'lgan "
        "kubchalarga ajratildi. Nechta kubchaning faqat 1 ta yog'i "
        "bo'yalgan?",
    63: "Parallelepiped qirralari 8, 8 va 12 ga teng. Uning barcha "
        "sirti bo'yaldi va qirrasi 1 ga teng bo'lgan kubchalarga "
        "ajratildi. Nechta kubchaning faqat 2 ta yog'i bo'yalgan?",
    64: "Parallelepiped qirralari 7, 9 va 10 ga teng. Uning barcha "
        "sirti bo'yaldi va qirrasi 1 ga teng bo'lgan kubchalarga "
        "ajratildi. Nechta kubchaning faqat 2 ta yog'i bo'yalgan?",
    65: r"$ABCDEFGH-$ %s; $AB=3$; $BC=6$; $AE=9$; "
        r"$(AI+IJ+JH)_{min}=?$" % _p,
    66: r"$ABCDEFGH-$ %s; $AB=4$; $BC=4$; $AE=5$; "
        r"$(AI+IJ+JH)_{min}=?$" % _p,
    67: r"$ABCDEFGH-$ %s; $AB=12$; $BC=8$; $AE=9$; "
        r"$(AI+IJ+JK+KE)_{min}=?$" % _p,
}


# ── JAVOBLAR (kitobning 33-betidan AYNAN) ───────────────────────
KALIT = [
    "108", "176", "5", "6", "54", "148", "236", "72", "72", "26",
    "29", r"$6\sqrt{2}$", "6", "60",
    "300", "376", "1022", "20", "32", "80", "60", "80", "10", "12",
    "192", "720", "1152", "4032",
    "288", "4500", "4", "2", "160", "15", "90", "108", "72", "60",
    r"$\sqrt{77}$", "11", r"$\sqrt{82}$", r"$\sqrt{298}$",
    "720", "480", "94", "148", "13", "26", r"$5\sqrt{5}$", "25",
    "80", "65", "125", "174", "84", r"$21\sqrt{15}$",
    "3", "5", "1008", "3820", "208", "628", "88", "80", "15", "13",
    "41",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 3-MAVZU
%%  "To'g'ri burchakli parallelepiped"
%%  (24-33-betlar, 67 masala, 14 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob3_asl.py
%%
%%  67/67 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_3-mavzu_asl.tex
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
  3.\ TO'G'RI BURCHAKLI PARALLELEPIPED}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{3.\ To'g'ri burchakli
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
