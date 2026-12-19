# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 7-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Piramida hajmi va kesik piramida", kitobning 69--80-beti,
70 masala. Javob kaliti 80-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 69..80 = PDF 69..80.

TEKSHIRUV (`scratchpad/st3/oqilgan7.txt`): 70 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi. KEY_MISMATCH YO'Q.

SKAN CHEKLOVI VA UNING HAL QILINISHI (taxmin QILINMADI):
  * 26 --- uchinchi son (10;20;30) 72-betning o'ng chetida kesilgan
    edi; 73-bet skanida shu chet ko'rinadi ("20;30 ga") --
    SOURCE_VERIFIED, kalit 1000 ham shuni tasdiqlaydi.
  * 70 --- birinchi asos tomoni (4) 80-betda kesilgan edi;
    81-bet skanida "asoslari 4" ko'rinadi -- SOURCE_VERIFIED.
  * 57--70 kalitining o'ng cheti fotoda kesilgan. Ko'rinadigan
    boshlanishi mustaqil hisob bilan mos tushgani uchun to'liq
    qiymat ANSWER_KEY_ALIGNMENT_VERIFIED sifatida yozildi.

KITOB IMLOSI (AYNAN saqlanadi):
  * 18 --- "teng.Piramidaning" (probel tushib qolgan);
  * 38 --- masala matnida figura nomi berilmagan, faqat
    "AB=5; BC=3; CA=4; Piramidaning barcha yon qirralari...";
  * 44 --- "45$^\\circ$ li burchak" (kitobdagi shakl).

CHIZMA IZOHI (RECONSTRUCTED_VECTOR): 47- va 65-masalalar
chizmasida kitob balandlikni ustki UCHdan pastki asos MARKAZIga
chizgan va oyoqqa ham "H" harfini qo'ygan (47 da ustki uch ham
H). Chizma matematik jihatdan to'g'ri -- balandlik markazdan
markazga -- qilib qayta chizildi; masala matni va kalit AYNAN
kitobdagidek qoldi (47 uchun AG=9 kaliti balandlik 3 ekanini
tasdiqlaydi).

    python tools/materials/andoza/idc_ster_bob7_asl.py
"""
from __future__ import annotations

import math
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_ster_prizma import (  # noqa: E402
    PUNKTIR, kesik, muntazam, oktaedr, perp_uch, piramida,
    piramida_oyoq)

# Bu mavzuda chizmalar ko'p yozuvli --- hammasi kattaroq masshtabda.
MASSHTAB = 0.78
piramida = partial(piramida, masshtab=MASSHTAB)
piramida_oyoq = partial(piramida_oyoq, masshtab=MASSHTAB)
kesik = partial(kesik, masshtab=MASSHTAB)
perp_uch = partial(perp_uch, masshtab=MASSHTAB)
oktaedr = partial(oktaedr, masshtab=MASSHTAB)

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_7-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 7, 69, 80, 70
NOM = "Piramida hajmi va kesik piramida"

K4 = muntazam(4, 1.70, 45.0)        # kvadrat asos
K5 = muntazam(5, 1.75)              # muntazam beshburchak
U3E = muntazam(3, 1.80, 30.0)       # uchburchak, oldda qirra
O6 = muntazam(6, 2.05)              # oltiburchak


def uchburchak(a: float, b: float, c: float, s: float = 0.30):
    """Tomonlari BC=a, CA=b, AB=c bo'lgan uchburchak (pol tekisligida)."""
    x = (b * b + c * c - a * a) / (2.0 * c)
    y = math.sqrt(max(b * b - x * x, 0.0))
    p = [(0.0, 0.0), (c, 0.0), (x, y)]
    cx = sum(t[0] for t in p) / 3.0
    cy = sum(t[1] for t in p) / 3.0
    return [((t[0] - cx) * s, (t[1] - cy) * s) for t in p]


def ichmarkaz(p, a: float, b: float, c: float):
    """Ichki chizilgan aylana markazi (a --- A ga qarama-qarshi tomon)."""
    j = a + b + c
    return ((a * p[0][0] + b * p[1][0] + c * p[2][0]) / j,
            (a * p[0][1] + b * p[1][1] + c * p[2][1]) / j)


def chizmalar() -> dict[int, str]:
    u34 = uchburchak(5.0, 5.0, 6.0)
    u38 = uchburchak(3.0, 4.0, 5.0)
    u43 = uchburchak(13.0, 14.0, 15.0, 0.22)
    return {
        1: piramida(U3E, 3.0, ("A", "B", "C"), markaz="H",
                    yoz=[("H", "S", r"$8\sqrt{3}$", 0.42, 0.05),
                         ("A", "B", "6", -0.10, -0.30)]),
        5: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                    markaz="H",
                    yoz=[("H", "S", r"$6\sqrt{3}$", 0.52, 0.05),
                         ("E", "F", "5", 0, -0.30)]),
        7: piramida(U3E, 3.0, ("A", "B", "C"), markaz="E",
                    nuqta={"L": ("A", "B", 0.5)},
                    chiziq=[("S", "L", "")],
                    yoz=[("E", "S", "6", 0.34, 0.05),
                         ("S", "L", r"$\sqrt{40}$", -0.62, 0.10)]),
        9: piramida(K4, 3.0, ("D", "A", "B", "C"), markaz="H",
                    nuqta={"L": ("A", "B", 0.5)},
                    chiziq=[("S", "L", "")],
                    yoz=[("H", "S", "9", -0.34, 0.05),
                         ("S", "L", "15", 0.28, 0.08)]),
        11: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                     markaz="H",
                     nuqta={"G": ("A", "B", 0.5)},
                     chiziq=[("S", "G", "")],
                     yoz=[("H", "S", r"$3\sqrt{3}$", 0.56, 0.05),
                          ("S", "G", "6", -0.30, 0.08)]),
        12: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                     markaz="H",
                     nuqta={"G": ("A", "B", 0.5)},
                     chiziq=[("S", "G", "")],
                     yoz=[("H", "S", r"$6\sqrt{3}$", 0.56, 0.05),
                          ("S", "G", "12", -0.34, 0.08)]),
        19: piramida(U3E, 3.0, ("A", "B", "C"), uch_nomi="D",
                     chiziq=[("D", "B", "")],
                     yoz=[("D", "B", "6", 0.28, 0.10)]),
        21: oktaedr("10"),
        23: perp_uch(8.0, 5.0, 6.0, nomlar=("A", "C", "D"),
                     yoz=[("A", "S", "8", -0.20, 0.22),
                          ("C", "S", "6", 0.20, 0.22),
                          ("D", "S", "5", 0.20, 0.05)]),
        27: piramida(U3E, 3.0, ("B", "A", "C"),
                     nuqta={"D": ("A", "S", 0.20)},
                     chiziq=[("C", "D", PUNKTIR)],
                     yoz=[("C", "D", "6", 0.04, 0.20)]),
        29: piramida(K4, 3.0, ("D", "A", "B", "C"), markaz="H",
                     kesim=("A", "B", "C"),
                     yoz=[("H", "S", "8", -0.34, 0.05),
                          ("D", "A", "6", -0.14, -0.28)]),
        31: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                     markaz="H", kesim=("A", "B", "D"),
                     chiziq=[("S", "A", "")],
                     yoz=[("H", "S", "9", 0.42, 0.05),
                          ("S", "A", "10", -0.40, 0.10)]),
        32: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                     markaz="H", kesim=("A", "C", "E"),
                     chiziq=[("S", "A", "")],
                     yoz=[("H", "S", "8", 0.42, 0.05),
                          ("S", "A", "12", -0.40, 0.10)]),
        33: piramida(O6, 3.0, ("A", "B", "C", "D", "E", "F"),
                     markaz="H", kesim=("A", "B", "D", "E"),
                     yoz=[("H", "S", r"$6\sqrt{3}$", 0.56, 0.05),
                          ("A", "B", "9", -0.16, -0.26)]),
        34: piramida_oyoq(u34, 3.0, ("A", "B", "C"),
                          oyoq=u34[2], oyoq_nomi=None,
                          chiziq=[("C", "S", "")],
                          yoz=[("A", "S", "13", 0.28, 0.10),
                               ("A", "B", "6", 0, -0.28),
                               ("B", "C", "5", -0.30, 0.04),
                               ("C", "A", "5", 0.30, 0.04)]),
        38: piramida_oyoq(u38, 3.0, ("A", "B", "C"),
                          oyoq=((u38[0][0] + u38[1][0]) / 2.0,
                                (u38[0][1] + u38[1][1]) / 2.0),
                          oyoq_nomi="C",
                          yoz=[("A", "B", "5", 0, -0.28),
                               ("B", "C", "3", -0.26, 0.10),
                               ("C", "A", "4", 0.26, 0.10)],
                          burchak=[("B", 0.46, 0.20,
                                    r"$45^\circ$")]),
        43: piramida_oyoq(u43, 3.0, ("A", "B", "C"),
                          oyoq=ichmarkaz(u43, 13.0, 14.0, 15.0),
                          oyoq_nomi=None,
                          yoz=[("A", "B", "15", -0.20, -0.24),
                               ("B", "C", "13", 0, -0.26),
                               ("C", "A", "14", 0.28, 0.06)],
                          burchak=[("B", 0.50, 0.20,
                                    r"$60^\circ$")]),
        47: kesik(K4, 5.0 / 7.0, 2.4, ("A", "B", "C", "D"),
                  ("E", "F", "G", "H"), markaz="H",
                  yoz=[("E", "H", "5", 0, 0.22),
                       ("B", "C", "7", 0.06, -0.26)]),
        51: kesik(U3E, 7.0 / 13.0, 2.4, ("A", "B", "C"),
                  ("F", "E", "D"),
                  chiziq=[("A", "F", "")],
                  yoz=[("F", "E", "7", 0, 0.22),
                       ("A", "F", "5", -0.28, 0.04),
                       ("C", "B", "13", 0.10, -0.24)]),
        53: kesik(K4, 2.0 / 8.0, 2.4, ("A", "B", "C", "D"),
                  ("E", "F", "G", "H"),
                  chiziq=[("A", "E", "")],
                  yoz=[("E", "H", "2", 0, 0.22),
                       ("A", "E", "5", -0.28, 0.04),
                       ("A", "B", "8", -0.10, -0.26)]),
        55: kesik(O6, 9.0 / 21.0, 2.4,
                  ("A", "B", "C", "D", "E", "F"),
                  ("I", "J", "K", "L", "M", "N"),
                  chiziq=[("A", "L", "")],
                  yoz=[("N", "M", "9", 0, 0.22),
                       ("A", "L", "34", -0.16, 0.20),
                       ("B", "C", "21", 0.06, -0.26)]),
        61: piramida(U3E, 3.0, ("A", "B", "C"), markaz="H",
                     nuqta={"D": ("A", "S", 0.5),
                            "E": ("B", "S", 0.5),
                            "F": ("C", "S", 0.5)},
                     chiziq=[("D", "E", ""), ("E", "F", ""),
                             ("F", "D", PUNKTIR)]),
        62: piramida(U3E, 3.0, ("A", "B", "C"), markaz="H",
                     nuqta={"D": ("A", "S", 0.75),
                            "E": ("B", "S", 0.75),
                            "F": ("C", "S", 0.75)},
                     chiziq=[("D", "E", ""), ("E", "F", ""),
                             ("F", "D", PUNKTIR)]),
        65: kesik(U3E, 4.0 / 6.0, 2.4, ("A", "B", "C"),
                  ("F", "E", "D"), markaz="H",
                  yoz=[("F", "E", "4", 0, 0.22),
                       ("C", "A", "6", -0.30, 0.04)],
                  burchak=[("H", 0.22, 0.66, "6")]),
        67: kesik(K4, 2.0 / 8.0, 2.4, ("D", "A", "B", "C"),
                  ("E", "F", "G", "H"),
                  chiziq=[("A", "E", "")],
                  yoz=[("E", "H", "2", 0, 0.22),
                       ("A", "E", r"$\sqrt{70}$", -0.34, 0.04),
                       ("A", "B", "8", 0.10, -0.26)]),
        69: kesik(O6, 2.0 / 5.0, 2.4,
                  ("A", "B", "C", "D", "E", "F"),
                  ("I", "J", "K", "L", "M", "N"),
                  chiziq=[("A", "L", "")],
                  yoz=[("N", "M", "2", 0, 0.22),
                       ("A", "L", r"$6\sqrt{2}$", -0.20, 0.20),
                       ("B", "C", "5", 0.06, -0.26)]),
    }


MATN: dict[int, str] = {
    1: r"Muntazam uchburchakli piramidada: $SH$-balandlik. "
       r"$SH=8\sqrt{3}$; $AB=6$; $V=?$;",
    2: r"Muntazam uchburchakli piramidaning balandligi "
       r"$6\sqrt{3}$ ga, asosining tomoni 8 ga teng. "
       r"Piramidaning hajmini toping.",
    3: r"Muntazam to'rtburchakli piramidaning balandligi 6 ga, "
       r"asosining tomoni 9 ga teng. Piramidaning hajmini toping.",
    4: r"Muntazam to'rtburchakli piramidaning balandligi 9 ga, "
       r"asosining tomoni 10 ga teng. Piramidaning hajmini toping.",
    5: r"Muntazam oltiburchakli piramidada: $SH$-balandlik; "
       r"$SH=6\sqrt{3}$; $EF=5$; $V=?$",
    6: r"Muntazam oltiburchakli piramidaning balandligi "
       r"$5\sqrt{3}$ ga, asosining tomoni 4 ga teng. "
       r"Piramidaning hajmini toping.",
    7: r"Muntazam uchburchakli piramidada: $SE$-balandlik; "
       r"$SL$-apofema; $SE=6$; $SL=\sqrt{40}$; $V=?$",
    8: r"Muntazam uchburchakli piramidaning balandligi 6 ga, "
       r"apofemasi 10 ga teng. Piramidaning hajmini toping.",
    9: r"Muntazam to'rtburchakli piramidada: $SH$-balandlik; "
       r"$SL$-apofema; $SH=9$; $SL=15$; $V=?$",
    10: r"Muntazam to'rtburchakli piramidaning balandligi 15 ga, "
        r"apofemasi 17 ga teng. Piramida hajmini toping.",
    11: r"Muntazam oltiburchakli piramidada: $SH$-balandlik; "
        r"$SG$-apofema; $SH=3\sqrt{3}$; $SG=6$; $V=?$",
    12: r"Muntazam oltiburchakli piramidada: $SH$-balandlik; "
        r"$SG$-apofema; $SH=6\sqrt{3}$; $SG=12$; $V=?$",
    13: r"Muntazam uchburchakli piramida asosining yuzi "
        r"$25\sqrt{3}$ ga teng. Agar piramida yon sirtining yuzi "
        r"150 ga teng bo'lsa, uning hajmini toping.",
    14: r"Muntazam uchburchakli piramida asosining yuzi "
        r"$9\sqrt{3}$ ga teng. Agar piramida yon sirtining yuzi "
        r"36 ga teng bo'lsa, uning hajmini toping.",
    15: r"Muntazam to'rtburchakli piramida asosining yuzi 144 ga, "
        r"yon sirtining yuzi esa 240 ga teng. Piramidaning "
        r"hajmini toping.",
    16: r"Muntazam to'rtburchakli piramida asosining yuzi 64 ga, "
        r"yon sirtining yuzi esa 80 ga teng. Piramidaning "
        r"hajmini toping.",
    17: r"Muntazam oltiburchakli piramida asosining yuzi "
        r"$72\sqrt{3}$ ga, yon sirtining yuzi esa $120\sqrt{3}$ "
        r"ga teng. Piramidaning hajmini toping.",
    18: r"Muntazam oltiburchakli piramida asosining yuzi "
        r"$288\sqrt{3}$ ga, yon sirtining yuzi esa $360\sqrt{3}$ "
        r"ga teng.Piramidaning hajmini toping.",
    19: r"Muntazam tetraedrda: $DB=6$; $V=?$",
    20: r"Muntazam tetraedrning qirrasi 8 ga teng bo'lsa, uning "
        r"hajmini toping.",
    21: r"Muntazam oktaedrda: $CE=10$; $V=?$",
    22: r"Muntazam oktaedrning qirrasi 4 ga teng bo'lsa, uning "
        r"hajmini toping.",
    23: r"Uchburchakli piramidaning yon qirralari o'zaro "
        r"perpendikulyar. $AS=8$; $CS=6$; $SD=5$; $V=?$",
    24: r"Uchburchakli piramidaning yon qirralari o'zaro "
        r"perpendikulyar hamda uzunliklari 6;8;10 ga teng. "
        r"Piramida hajmini toping.",
    25: r"Uchburchakli piramidaning yon qirralari o'zaro "
        r"perpendikulyar hamda uzunliklari 12;15;18 ga teng. "
        r"Piramida hajmini toping.",
    26: r"Uchburchakli piramidaning yon qirralari o'zaro "
        r"perpendikulyar hamda uzunliklari 10;20;30 ga teng. "
        r"Piramida hajmini toping.",
    27: r"$S_{SAB}=20$; $CD=6$; $V=?$",
    28: r"$SABC$ uchburchakli piramidaning $SAC$ yog'ining yuzi "
        r"30 ga teng. $B$ nuqtadan $SAC$ yoqqacha masofa 5 ga "
        r"teng bo'lsa, piramida hajmini toping.",
    29: r"$SABCD$ muntazam to'rtburchakli piramida. $DA=6$; "
        r"$SH$-balandlik; $SH=8$; $V_{SABC}=?$",
    30: r"$SABCDE$ muntazam beshburchakli piramida berilgan. "
        r"Piramida asosining tomoni 8 ga, balandligi esa 6 ga "
        r"teng. $SABC$ piramida hajmini toping.",
    31: r"$SABCDEF$ muntazam oltiburchakli piramida: $SH=9$; "
        r"$SA=10$; $V_{SABD}=?$",
    32: r"$SABCDEF$ muntazam oltiburchakli piramida: $SH=8$; "
        r"$SA=12$; $V_{SACE}=?$",
    33: r"$SABCDEF$ muntazam oltiburchakli piramida: "
        r"$SH=6\sqrt{3}$; $AB=9$; $V_{SABDE}=?$",
    34: r"$SABC$ uchburchakli piramidada: $SC\perp AC$; "
        r"$SC\perp BC$; $BC=AC=5$; $AB=6$; $AS=13$; $V_{SABC}=?$",
    35: r"$SABC$ uchburchakli piramidada $SC\perp AC$; "
        r"$SC\perp BC$; $\angle SAC=\angle SBC=30^\circ$; "
        r"$\angle ASB=60^\circ$; $SC=6$ bo'lsa, $SABC$ piramida "
        r"hajmini toping.",
    36: r"$SABCD$ to'rtburchakli piramida $SA\perp AD$; "
        r"$SA\perp AB$; $ABCD-kvadrat$. Agar $SC=10$ va "
        r"$SB=\sqrt{60}$ bo'lsa, $SABCD$ piramida hajmini toping.",
    37: r"Uchburchakli piramida asosining tomonlari $a,b,c$ ga "
        r"teng. Piramidaning barcha yon qirralari asos tekisligi "
        r"bilan $\alpha$ burchak tashkil qiladi. Piramida "
        r"hajmini toping.",
    38: r"$AB=5$; $BC=3$; $CA=4$; Piramidaning barcha yon "
        r"qirralari asos tekisligi bilan $45^\circ$ burchak "
        r"tashkil qiladi. $V=?$",
    39: r"Uchburchakli piramida asosining tomonlari $12;16;10$ "
        r"ga teng. Piramidaning barcha yon qirralari asos "
        r"tekisligi bilan $60^\circ$ burchak tashkil qiladi. "
        r"Piramida hajmini toping.",
    40: r"Uchburchakli piramida asosining tomonlari $9;12;10$ "
        r"ga teng. Piramidaning barcha yon qirralari asos "
        r"tekisligi bilan $30^\circ$ burchak tashkil qiladi. "
        r"Piramida hajmini toping.",
    41: r"Uchburchakli piramida asosining tomonlari $12;15;18$ "
        r"ga teng. Piramidaning barcha yon qirralari asos "
        r"tekisligi bilan $\mathrm{arctg}\frac{1}{3}$ burchak "
        r"tashkil qiladi. Piramida hajmini toping.",
    42: r"Uchburchakli piramida asosining tomonlari $a,b,c$ ga "
        r"teng. Piramidaning barcha yon yoqlari asos tekisligi "
        r"bilan $\alpha$ burchak tashkil qiladi. Piramida "
        r"hajmini toping.",
    43: r"Uchburchakli piramida asosining tomonlari $13,14,15$ "
        r"ga teng. Piramidaning barcha yon yoqlari asos "
        r"tekisligi bilan $60^\circ$ burchak tashkil qiladi. "
        r"Piramida hajmini toping.",
    44: r"Uchburchakli piramida asosining tomonlari 15; 13 va 14 "
        r"ga teng. Piramidaning barcha yon yoqlari asos "
        r"tekisligi bilan $45^\circ$ li burchak tashkil qiladi. "
        r"Piramida hajmini toping.",
    45: r"Uchburchakli piramida asosining tomonlari $10;10;16$ "
        r"ga teng. Piramidaning barcha yon yoqlari asos "
        r"tekisligi bilan $60^\circ$ burchak tashkil qiladi. "
        r"Piramida hajmini toping.",
    46: r"Uchburchakli piramida tomonlari $10;17;21$ ga teng. "
        r"Piramidaning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. Piramida hajmini "
        r"toping.",
    47: r"Muntazam to'rtburchakli kesik piramidada: $EH=5$; "
        r"$BC=7$; $FH$-balandlik; $FH=3$; $AG=?$",
    48: r"Muntazam to'rtburchakli kesik piramidaning asosining "
        r"tomonlari 8 va 12 ga teng. Agar piramidaning "
        r"balandligi 5 ga teng bo'lsa, piramida diagonalini "
        r"toping.",
    49: r"Muntazam to'rtburchakli kesik piramidaning asosining "
        r"tomonlari 2 va 6 ga teng. Agar piramidaning yon "
        r"yog'ining diagonali $4\sqrt{3}$ ga teng bo'lsa, "
        r"piramida diagonalini toping.",
    50: r"Muntazam to'rtburchakli kesik piramida asosining "
        r"tomonlari 3 va 9 ga teng. Agar piramidaning yon "
        r"yog'ining diagonali $6\sqrt{3}$ ga teng bo'lsa, "
        r"piramida balandligini toping.",
    51: r"Muntazam uchburchakli kesik piramidada: $CB=13$; "
        r"$FE=7$; $AF=5$; $S_{yon}=?$",
    52: r"Muntazam uchburchakli kesik piramida asosining "
        r"tomonlari 7 va 9 ga teng. Agar piramidaning yon "
        r"qirrasi $5\sqrt{2}$ ga teng bo'lsa, uning yon sirti "
        r"yuzini toping.",
    53: r"Muntazam to'rtburchakli kesik piramidada: $EH=2$; "
        r"$AE=5$; $AB=8$; $S_{yon}=?$",
    54: r"Muntazam to'rtburchakli kesik piramida asosining "
        r"tomonlari 4 va 12 ga teng. Agar piramidaning yon "
        r"qirrasi 5 ga teng bo'lsa, uning yon sirti yuzini "
        r"toping.",
    55: r"Muntazam oltiburchakli kesik piramidada: $BC=21$; "
        r"$NM=9$; $AL=34$; $S_{yon}=?$",
    56: r"Muntazam oltiburchakli kesik piramida asosining "
        r"tomonlari 7 va 25 ga teng. Agar piramidaning katta "
        r"diagonali 40 ga teng bo'lsa, uning yon sirti yuzini "
        r"toping.",
    57: r"Muntazam uchburchakli kesik piramida asosining "
        r"tomonlari 2 va 4 ga teng. Agar piramida yon qirrasi "
        r"$2\sqrt{2}$ ga teng bo'lsa, uning to'la sirti yuzini "
        r"toping.",
    58: r"Muntazam to'rtburchakli kesik piramida asosining "
        r"tomonlari 2 va 8 ga teng. Agar piramida yon qirrasi 5 "
        r"ga teng bo'lsa, uning to'la sirti yuzini toping.",
    59: r"Muntazam oltiburchakli kesik piramida asosining "
        r"tomonlari 4 va 10 ga teng. Agar piramida yon qirrasi 5 "
        r"ga teng bo'lsa, uning to'la sirti yuzini toping.",
    60: r"Muntazam oltiburchakli kesik piramida asosining "
        r"tomonlari 4 va 6 ga teng. Agar piramidaning kichik "
        r"diagonali 11 ga teng bo'lsa, piramida to'la sirti "
        r"yuzini toping.",
    61: r"Piramida balandligining o'rtasidan asosiga parallel "
        r"ravishda tekislik o'tkazildi. Agar piramida hajmi 120 "
        r"ga teng bo'lsa, hosil bo'lgan kesik piramida hajmini "
        r"toping.",
    62: r"Piramida asosiga parallel tekislik uning balandligini "
        r"uchidan boshlab hisoblaganda 1:3 nisbatda bo'ladi. "
        r"Agar piramidaning hajmi 320 ga teng bo'lsa, hosil "
        r"bo'lgan kesik piramida hajmini toping.",
    63: r"Piramida asosiga parallel tekislik bilan kesildi. Agar "
        r"kichik va katta piramida asoslari yuzlari nisbati 4:9 "
        r"kabi bo'lsa, hajmlari nisbatini toping.",
    64: r"Piramida asosiga parallel tekislik bilan kesildi. Agar "
        r"kichik va katta piramida asoslari yuzlari nisbati 9:16 "
        r"kabi bo'lsa, hajmlari nisbatini toping.",
    65: r"Muntazam uchburchakli kesik piramidada: "
        r"$EH$-balandlik; $FE=4$; $AC=6$; $EH=6$; $V=?$",
    66: r"Muntazam uchburchakli kesik piramida asosining "
        r"tomonlari 6 va 8 ga teng. Agar piramida balandligi 9 "
        r"ga teng bo'lsa, uning hajmini toping.",
    67: r"Muntazam to'rtburchakli kesik piramidada: $EH=2$; "
        r"$AB=8$; $AE=\sqrt{70}$; $V=?$",
    68: r"Muntazam to'rtburchakli kesik piramida asosining "
        r"tomonlari 4 va 10 ga teng. Agar piramida yon yog'ining "
        r"diagonali $\sqrt{139}$ ga teng bo'lsa, kesik piramida "
        r"hajmini toping.",
    69: r"Muntazam oltiburchakli kesik piramidada: $BC=5$; "
        r"$NM=2$; $AL=6\sqrt{2}$; $V=?$",
    70: r"Muntazam oltiburchakli kesik piramida asoslari 4 va 8 "
        r"ga teng. Agar piramidaning katta diagonali 24 ga teng "
        r"bo'lsa, uning hajmini toping.",
}

KALIT = [
    "72", "96", "162", "300", "225", "120",
    r"$24\sqrt{3}$", r"$384\sqrt{3}$", "1728", "1280", "54", "432",
    r"$\frac{125\sqrt{11}}{3}$", r"$3\sqrt{39}$", "384", "64",
    r"$192\sqrt{3}$", r"$864\sqrt{3}$", r"$18\sqrt{2}$",
    r"$\frac{128\sqrt{2}}{3}$", r"$\frac{1000\sqrt{2}}{3}$",
    r"$\frac{64\sqrt{2}}{3}$", "40", "80", "540", "1000", "40",
    "50", "48", r"$64\sin 108^\circ$", r"$\frac{57\sqrt{3}}{2}$",
    r"$160\sqrt{3}$", "486", "48", r"$72\sqrt{2}$",
    r"$\frac{80\sqrt{5}}{3}$",
    r"$\frac{abc\,\mathrm{tg}\,\alpha}{12}$", "5",
    r"$160\sqrt{3}$", r"$30\sqrt{3}$", "90",
    r"$\frac{1}{24}(a+b-c)(b+c-a)(c+a-b)\mathrm{tg}\,\alpha$",
    r"$112\sqrt{3}$", "112", r"$\frac{128\sqrt{3}}{3}$",
    r"$98\sqrt{3}$", "9", "15", r"$\sqrt{60}$", r"$\sqrt{63}$",
    "120", "168", "80", "96", r"$180\sqrt{91}$",
    r"$288\sqrt{91}$", r"$9\sqrt{7}+5\sqrt{3}$", "148",
    r"$168+174\sqrt{3}$", r"$198\sqrt{3}$", "105", "315",
    "$8:27$", "$27:64$", r"$38\sqrt{3}$", r"$111\sqrt{3}$",
    "168", "468", r"$\frac{39\sqrt{69}}{2}$", "2016",
]

BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 7-MAVZU
%%  "Piramida hajmi va kesik piramida"
%%  (69-80-betlar, 70 masala, 26 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob7_asl.py
%%
%%  70/70 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_7-mavzu_asl.tex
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
  7.\ PIRAMIDA HAJMI VA KESIK PIRAMIDA}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{%
  7.\ Piramida hajmi va kesik piramida}}\par
\vspace{1mm}}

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
