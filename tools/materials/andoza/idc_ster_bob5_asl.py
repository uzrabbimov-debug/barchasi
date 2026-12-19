# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 5-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Prizma", kitobning 44--56-beti, 81 masala. Javob kaliti
56-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 44..56 = PDF 44..56.

TEKSHIRUV (`scratchpad/st3/oqilgan5.txt`): 81 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi. KEY_MISMATCH YO'Q.

KITOB IMLOSI (AYNAN saqlanadi): 10, 11 --- "diaganallari";
78 --- "chizlar" ("chiziqlar" o'rniga).

CHIZMALAR. 26 masalada chizma bor; hammasi `idc_ster_prizma`
yordamchisi orqali TikZ da qayta chizilgan (RECONSTRUCTED_VECTOR).
Asos ko'pburchagi va uch nomlari kitobdagidek.

    python tools/materials/andoza/idc_ster_bob5_asl.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_ster_prizma import (  # noqa: E402
    PUNKTIR, QALIN, muntazam, prizma)

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_5-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 5, 44, 56, 81
NOM = "Prizma"

# Asos ko'pburchaklari (pol tekisligida).
UCH3 = muntazam(3, 1.75, 90.0)      # oldda UCH turadi
UCH3E = muntazam(3, 1.75, 30.0)     # oldda QIRRA turadi
UCH4 = muntazam(4, 1.55, 45.0)
UCH5 = muntazam(5, 1.55)
UCH6 = muntazam(6, 1.55)
UCH8 = muntazam(8, 1.60)

# Trapetsiya va to'rtburchak asoslar (A, B, C, D tartibida).
TRAP = [(-1.5, -0.9), (1.5, -0.9), (0.9, 0.9), (-0.9, 0.9)]
TRAP_TB = [(-1.4, -0.9), (1.6, -0.9), (1.6, 0.9), (-1.4, 0.15)]


def uch(n, past, tepa, h, **kw):
    return prizma(n, h, past, tepa_nomlar=tepa, **kw)


def chizmalar() -> dict[int, str]:
    T3 = ("C", "A", "B")            # UCH3E: old-chap, old-o'ng, orqa
    T3U = ("F", "D", "E")
    H6 = ("A", "B", "C", "D", "E", "F")
    H6U = ("G", "H", "I", "J", "K", "L")
    return {
        21: uch(UCH3, ("A", "B", "C"), ("D", "E", "F"), 3.0,
                yoz=[("C", "F", "5", -0.38, 0),
                     ("C", "A", "6", -0.10, -0.34)]),
        22: uch(UCH5, ("A", "B", "C", "D", "E"),
                ("F", "G", "H", "I", "J"), 2.8,
                yoz=[("A", "F", "4", -0.38, 0),
                     ("A", "B", "5", 0, -0.34)]),
        25: uch(UCH6, H6, H6U, 2.8,
                chiziq=[("A", "C", PUNKTIR)],
                yoz=[("F", "L", "4", -0.40, 0),
                     ("A", "C", r"$7\sqrt{3}$", 0.20, -0.20)]),
        27: uch(UCH6, H6, H6U, 3.0,
                chiziq=[("A", "H", "")],
                yoz=[("F", "L", "8", -0.40, 0),
                     ("A", "H", "10", 0.28, 0.10)]),
        29: uch(UCH8, ("A", "B", "C", "D", "E", "F", "G", "H"),
                ("I", "J", "K", "L", "M", "N", "O", "P"), 2.8,
                chiziq=[("A", "J", "")],
                yoz=[("G", "O", "9", -0.40, 0),
                     ("A", "J", "15", 0.28, 0.10)]),
        35: uch(TRAP, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 2.8,
                chiziq=[("B", "C", PUNKTIR)],
                yoz=[("B", "F", "5", 0.34, 0),
                     ("A", "B", "6", 0, -0.34),
                     ("A", "D", "8", -0.34, 0),
                     ("D", "C", "6", 0.10, 0.26),
                     ("B", "C", "10", 0.34, -0.10)]),
        39: uch(TRAP_TB, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 2.8,
                yoz=[("C", "G", "9", 0.34, 0),
                     ("A", "D", "10", -0.20, 0.24),
                     ("A", "B", "8", 0, -0.34),
                     ("C", "B", "16", 0.34, -0.14)]),
        41: uch(UCH3E, T3, T3U, 3.0,
                yoz=[("A", "D", "8", -0.38, 0),
                     ("A", "B", "6", 0.10, -0.34)]),
        45: uch(TRAP, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 2.8,
                yoz=[("A", "E", "10", -0.38, 0),
                     ("A", "D", "15", -0.34, 0.10),
                     ("D", "C", "12", 0.10, 0.26),
                     ("A", "B", "37", 0, -0.34),
                     ("B", "C", "20", 0.34, -0.10)]),
        47: uch(UCH3E, T3, T3U, 3.0,
                chiziq=[("D", "B", "")],
                yoz=[("D", "B", r"$4\sqrt{2}$", -0.30, 0.14)]),
        51: uch(UCH4, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 3.0,
                chiziq=[("A", "G", PUNKTIR), ("A", "C", PUNKTIR)],
                yoz=[("A", "E", "7", -0.38, 0),
                     ("A", "B", "6", 0, -0.34)]),
        57: uch(UCH4, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 3.2,
                kesim=("A", "C", "G", "E"),
                chiziq=[("A", "C", PUNKTIR)],
                yoz=[("A", "E", r"$8\sqrt{2}$", -0.52, 0),
                     ("A", "B", "6", 0, -0.34)]),
        59: uch(UCH6, H6, H6U, 3.0,
                kesim=("A", "G", "I", "C"),
                chiziq=[("A", "C", PUNKTIR), ("G", "I", "")],
                yoz=[("A", "G", r"$9\sqrt{3}$", -0.52, 0),
                     ("B", "C", "6", 0.10, -0.34)]),
        61: uch(UCH3E, T3, T3U, 3.0,
                yoz=[("A", "D", "10", -0.38, 0),
                     ("A", "B", "14", 0.10, -0.30),
                     ("B", "C", "13", 0.34, -0.14),
                     ("A", "C", "15", 0, -0.36)]),
        65: uch(UCH6, H6, H6U, 3.0,
                chiziq=[("A", "G", "")],
                yoz=[("A", "G", r"$8\sqrt{3}$", -0.52, 0),
                     ("B", "C", "10", 0.10, -0.34)]),
        69: uch(TRAP_TB, ("A", "B", "C", "D"),
                ("E", "F", "G", "H"), 2.8,
                chiziq=[("A", "D", PUNKTIR)],
                yoz=[("A", "E", "8", -0.38, 0),
                     ("A", "B", "15", -0.30, -0.24),
                     ("B", "C", "9", 0.34, -0.14),
                     ("C", "D", "20", 0.34, 0.10),
                     ("A", "D", "34", 0.20, 0.10)]),
        71: uch(UCH6, H6, H6U, 3.0,
                chiziq=[("H", "B", ""), ("G", "D", PUNKTIR),
                        ("A", "D", PUNKTIR)],
                yoz=[("H", "B", r"$2\sqrt{3}$", -0.52, 0)],
                burchak=[("D", -0.30, 0.30, r"$45^\circ$")]),
        73: uch(UCH3E, T3, T3U, 3.0,
                nuqta={"K": ("A", "D", 0.5), "N": ("B", "C", 0.5),
                       "P": ("A", "B", 0.34)},
                kesim=("K", "P", "N", "F"),
                chiziq=[("K", "P", ""), ("P", "N", PUNKTIR),
                        ("N", "F", ""), ("F", "K", "")]),
        74: uch(UCH3E, T3, T3U, 3.0,
                nuqta={"K": ("A", "D", 0.5), "N": ("B", "C", 0.5),
                       "P": ("A", "C", 0.34)},
                kesim=("K", "P", "N", "E"),
                chiziq=[("K", "P", ""), ("P", "N", PUNKTIR),
                        ("N", "E", ""), ("E", "K", "")]),
        75: uch(UCH6, H6, H6U, 3.0,
                nuqta={"K": ("D", "J", 0.5), "P": ("B", "H", 0.25)},
                kesim=("A", "F", "K", "P"),
                chiziq=[("A", "F", ""), ("F", "K", PUNKTIR),
                        ("K", "P", PUNKTIR), ("P", "A", "")]),
        76: uch(UCH3E, T3, T3U, 3.2,
                chiziq=[("B", "C", PUNKTIR), ("D", "E", "")]),
        77: uch(UCH3E, T3, T3U, 3.2,
                chiziq=[("B", "F", ""), ("A", "E", "")]),
        78: uch(UCH3E, T3, T3U, 3.2,
                nuqta={"G": ("A", "B", 0.5), "G_1": ("D", "E", 0.5)},
                chiziq=[("A", "G", PUNKTIR), ("E", "G_1", "")]),
        79: uch(UCH3E, T3, T3U, 3.2,
                chiziq=[("D", "C", ""), ("D", "B", ""),
                        ("C", "B", PUNKTIR)]),
        80: uch(UCH3E, T3, T3U, 3.2,
                chiziq=[("D", "C", ""), ("E", "C", ""),
                        ("D", "E", "")]),
        81: uch(UCH3E, T3, T3U, 3.2,
                kesim=("A", "C", "E"),
                chiziq=[("A", "C", PUNKTIR), ("C", "E", ""),
                        ("E", "A", ""), ("D", "F", ""),
                        ("F", "B", ""), ("B", "D", PUNKTIR)]),
    }


_M = "Muntazam"

MATN: dict[int, str] = {
    1: "Prizmaning qirralar soni 30 ta bo'lsa, yon yoqlari sonini "
       "toping.",
    2: "Prizmaning qirralar soni 45 ta bo'lsa, yon yoqlari sonini "
       "toping.",
    3: "Prizmaning qirralari soni 54 ta bo'lsa, yoqlari sonini "
       "toping.",
    4: "Prizmaning qirralari soni 15 ta bo'lsa, yoqlari sonini "
       "toping.",
    5: "Prizmaning yoqlari soni 32 ta bo'lsa, qirralari sonini "
       "toping.",
    6: "Prizmaning yoqlari soni 16 ta bo'lsa, qirralari sonini "
       "toping.",
    7: "Prizmaning yon yoqlari soni 20 ta bo'lsa, qirralari sonini "
       "toping.",
    8: "Prizmaning yon yoqlari soni 12 ta bo'lsa, qirralari sonini "
       "toping.",
    9: "Prizmaning qirralar soni 60 ta bo'lsa, diagonallari sonini "
       "toping.",
    10: "Prizmaning qirralar soni 27 ta bo'lsa, diaganallari "
        "sonini toping.",
    11: "Prizmaning qirralar soni 36 ta bo'lsa, diaganallari "
        "sonini toping.",
    12: "Prizmaning uchlari soni 30 ta. Qirralari sonini toping.",
    13: "Prizmaning uchlari soni 20 ta. Qirralari sonini toping.",
    14: "Prizmaning diagonallar soni 70 ta. Prizma uchlari sonini "
        "toping.",
    15: "Prizmaning diagonallar soni 180 ta. Prizma uchlari sonini "
        "toping.",
    16: "Prizmaning qirralari soni uchlari sonidan 6 taga ko'p. "
        "Prizmaning diagonallar sonini toping.",
    17: "Prizmaning qirralari soni uchlari sonidan 8 taga ko'p. "
        "Prizmaning diagonallar sonini toping.",
    18: "Prizmaning diagonallari soni uchlari sonidan 5 marta "
        "ko'p. Prizmaning yoqlari sonini toping.",
    19: "Prizmaning diagonallari soni qirralari sonidan 2 marta "
        "ko'p. Prizmaning yoqlari sonini toping.",
    20: "Prizmaning diagonallari soni qirralari sonidan 4 marta "
        "ko'p. Prizmaning yoqlari sonini toping.",
    21: r"$ABCDEF$-to'g'ri prizma. $ABC$-muntazam uchburchak. "
        r"$CE=5$; $AC=6$; $S_{yon}=?$",
    22: r"%s beshburchakli prizmada: $AB=5$; $AF=4$; "
        r"$S_{yon}=?$" % _M,
    23: r"%s uchburchakli prizmaning balandligi 5 ga, asosining "
        r"medianasi $1{,}5\sqrt{3}$ ga teng. Prizmaning yon sirti "
        r"yuzini toping." % _M,
    24: r"%s uchburchakli prizmaning balandligi $2\sqrt{3}$ ga, "
        r"asosining bissektrisasi 6 ga teng. Prizmaning yon sirti "
        r"yuzini toping." % _M,
    25: r"%s oltiburchakli prizmada: $AC=7\sqrt{3}$; $FL=4$; "
        r"$S_{yon}=?$" % _M,
    26: "%s oltiburchakli prizmaning balandligi 5 ga, asosining "
        "katta diagonali 18 ga teng. Prizma yon sirti yuzini "
        "toping." % _M,
    27: r"%s oltiburchakli prizmada: $LF=8$; $AH=10$; "
        r"$S_{yon}=?$" % _M,
    28: "%s oltiburchakli prizmaning balandligi 20 ga, yon "
        "yog'ining diagonali 25 ga teng. Prizmaning yon sirti "
        "yuzini toping." % _M,
    29: r"%s sakkizburchakli prizmada: $OG=9$; $AJ=15$; "
        r"$S_{yon}=?$" % _M,
    30: "%s sakkizburchakli prizmaning balandligi 10 ga, yon "
        "yog'ining diagonali 26 ga teng. Prizma yon sirti yuzini "
        "toping." % _M,
    31: r"%s $n$ burchakli prizmaning balandligi 18 ga, yon "
        r"yog'ining diagonali 30 ga teng. Agar prizma yon "
        r"sirtining yuzi 2160 ga teng bo'lsa, $n$ ni toping." % _M,
    32: r"%s $n$ burchakli prizmaning balandligi 24 ga, yon "
        r"yog'ining diagonali 25 ga teng. Agar prizma yon "
        r"sirtining yuzi 5880 ga teng bo'lsa, $n$ ni toping." % _M,
    33: "%s oltiburchakli prizmaning balandligi 10 ga, yon "
        "sirtining yuzi 360 ga teng. Prizma asosining yuzini "
        "toping." % _M,
    34: "%s oltiburchakli prizmaning balandligi 8 ga, yon "
        "sirtining yuzi 96 ga teng. Prizma asosining yuzini "
        "toping." % _M,
    35: r"$AB=6$; $AD=8$; $DC=6$; $BC=10$; $BF=5$; $S_{yon}=?$",
    36: "To'g'ri prizmaning balandligi 6 ga teng bo'lib, asosi "
        "teng yonli trapetsiyadan iborat. Trapetsiya asoslari 10 "
        "va 12 ga, yon tomonlari 9 ga teng bo'lsa, prizma yon "
        "sirtining yuzini toping.",
    37: "To'g'ri prizmaning asosi teng yonli trapetsiyadan iborat. "
        "Trapetsiyaning asoslari 8 va 10 ga, yon tomonlari 6 ga "
        "teng. Agar prizma katta yog'ining yuzi 80 ga teng bo'lsa, "
        "yon sirtining yuzini toping.",
    38: "To'g'ri prizmaning asosi teng yonli trapetsiyadan iborat. "
        "Trapetsiyaning asoslari 10 va 12 ga, yon tomonlari 8 ga "
        "teng. Agar prizma kichik yog'ining yuzi 80 ga teng "
        "bo'lsa, yon sirtining yuzini toping.",
    39: r"$AD=10$; $AB=8$; $CB=16$; $CG=9$; $S_{yon}=?$",
    40: "To'g'ri prizmaning balandligi 10 ga teng bo'lib, asosi "
        "to'g'ri burchakli trapetsiyadan iborat. Trapetsiyaning "
        "asoslari va kichik yon tomoni mos ravishda 12, 20 va 6 ga "
        "teng. Prizma yon sirtining yuzini toping.",
    41: r"%s uchburchakli prizmada: $AD=8$; $AB=6$; "
        r"$S_{to'la}=?$" % _M,
    42: "%s uchburchakli prizmaning balandligi 10 ga, asosining "
        "tomoni 8 ga teng. Prizma to'la sirtining yuzini "
        "toping." % _M,
    43: r"%s oltiburchakli prizmaning balandligi 6 ga, asosining "
        r"kichik diagonali $8\sqrt{3}$ ga teng. Prizma to'la "
        r"sirtining yuzini toping." % _M,
    44: "%s oltiburchakli prizmaning balandligi 15 ga, asosining "
        "katta diagonali 16 ga teng. Prizma to'la sirtining yuzini "
        "toping." % _M,
    45: r"$ABCDEFGH$-to'g'ri prizma. $ABCD$-trapetsiya; $AB=37$; "
        r"$BC=20$; $CD=12$; $DA=15$; $AE=10$; $S_{to'la}=?$",
    46: "To'g'ri prizmaning asosi trapetsiyadan iborat. Trapetsiya "
        "asoslari 10 va 31 ga, yon tomonlari 13 va 20 ga teng. "
        "Agar prizma balandligi 10 ga teng bo'lsa, to'la sirti "
        "yuzini toping.",
    47: r"%s uchburchakli prizmaning yon yoqlari kvadratlar; "
        r"$DB=4\sqrt{2}$; $S_{to'la}=?$" % _M,
    48: r"%s uchburchakli prizmaning barcha yon yoqlari diagonali "
        r"$6\sqrt{2}$ ga teng bo'lgan kvadratdan iborat. Prizma "
        r"to'la sirtining yuzini toping." % _M,
    49: r"%s oltiburchakli prizmaning katta diagonali asos "
        r"tekisligi bilan $45^\circ$ burchak hosil qiladi. Agar "
        r"prizmaning balandligi 20 ga teng bo'lsa, to'la sirtining "
        r"yuzini toping." % _M,
    50: r"%s oltiburchakli prizmaning kichik diagonali asos "
        r"tekisligi bilan $30^\circ$ burchak hosil qiladi. Agar "
        r"prizmaning balandligi 2 ga teng bo'lsa, to'la sirtining "
        r"yuzini toping." % _M,
    51: r"%s to'rtburchakli prizmada: $AE=7$; $AB=6$; $AG=?$" % _M,
    52: r"%s to'rtburchakli prizmaning balandligi $\sqrt{41}$ ga, "
        r"asosining tomoni 8 ga teng. Prizma diagonalining "
        r"uzunligini toping." % _M,
    53: r"%s oltiburchakli prizmaning balandligi $\sqrt{46}$ ga, "
        r"asosining tomoni 9 ga teng. Prizmaning kichik diagonali "
        r"uzunligini toping." % _M,
    54: r"%s oltiburchakli prizmaning balandligi $2\sqrt{6}$ ga, "
        r"asosining tomoni 10 ga teng. Prizmaning kichik diagonali "
        r"uzunligini toping." % _M,
    55: "%s oltiburchakli prizmaning balandligi 7 ga, asosining "
        "tomoni 12 ga teng. Prizmaning katta diagonali uzunligini "
        "toping." % _M,
    56: "%s oltiburchakli prizmaning balandligi 18 ga, asosining "
        "tomoni 12 ga teng. Prizmaning katta diagonali uzunligini "
        "toping." % _M,
    57: r"%s to'rtburchakli prizmada: $AB=6$; $AE=8\sqrt{2}$; "
        r"$S_{ACGE}=?$" % _M,
    58: r"%s to'rtburchakli prizmaning balandligi $10\sqrt{2}$ ga, "
        r"asosining tomoni 8 ga teng. Prizma diagonal kesim yuzini "
        r"toping." % _M,
    59: r"%s oltiburchakli prizmada: $BC=6$; $AG=9\sqrt{3}$; "
        r"$S_{AGIC}=?$" % _M,
    60: "%s oltiburchakli prizma balandligi 7 ga, asosining tomoni "
        "10 ga teng. Prizmaning katta diagonal kesimi yuzini "
        "toping." % _M,
    61: r"To'g'ri prizmada: $AB=14$; $BC=13$; $AC=15$; $AD=10$; "
        r"$V=?$",
    62: "Uchburchakli prizma asosining tomonlari 12; 16 va 20 ga "
        "teng. Agar prizmaning balandligi 15 ga teng bo'lsa, uning "
        "hajmini toping.",
    63: r"Uchburchakli prizma asosining tomonlari 10 va 8 ga, ular "
        r"orasidagi burchak $30^\circ$ ga teng. Agar prizmaning "
        r"balandligi 9 ga teng bo'lsa, uning hajmini toping.",
    64: r"Uchburchakli prizma asosining tomonlari $10\sqrt{3}$ va "
        r"12 ga, ular orasidagi burchak $60^\circ$ ga teng. Agar "
        r"prizmaning balandligi 8 ga teng bo'lsa, uning hajmini "
        r"toping.",
    65: r"%s oltiburchakli prizmada: $BC=10$; $AG=8\sqrt{3}$; "
        r"$V=?$" % _M,
    66: r"%s oltiburchakli prizmaning balandligi $5\sqrt{3}$ ga, "
        r"asosining tomoni 6 ga teng. Prizmaning hajmini "
        r"toping." % _M,
    67: "Asosi teng yonli trapetsiyadan iborat prizmaning "
        "balandligi 12 ga teng. Trapetsiyaning balandligi 10 ga "
        "teng bo'lib, diagonallari o'zaro perpendikulyar. "
        "Prizmaning hajmini toping.",
    68: "Asosi teng yonli trapetsiyadan iborat prizmaning "
        "balandligi 10 ga teng. Trapetsiyaning o'rta chizig'i 12 "
        "ga teng bo'lib, diagonallari o'zaro perpendikulyar. "
        "Prizmaning hajmini toping.",
    69: r"To'g'ri prizmada: $ABCD$-trapetsiya; $AB=15$; $BC=9$; "
        r"$CD=20$; $DA=34$; $AE=8$; $V=?$",
    70: "To'rtburchakli prizmaning asosi trapetsiyadan iborat. "
        "Trapetsiyaning asoslari 5 va 19 ga, yon tomonlari 13 va "
        "15 ga teng. Agar prizmaning balandligi 5 ga teng bo'lsa, "
        "uning hajmini toping.",
    71: r"%s oltiburchakli prizmada: $HB=2\sqrt{3}$; "
        r"$\angle GDA=45^\circ$; $V=?$" % _M,
    72: r"%s oltiburchakli prizmaning katta diagonali asos "
        r"tekisligi bilan $45^\circ$ li burchak tashkil qiladi. "
        r"Agar prizmaning balandligi $6\sqrt{3}$ ga teng bo'lsa, "
        r"uning hajmini toping." % _M,
    73: r"$ABCDEF$ uchburchakli to'g'ri prizma berilgan. $AD$ "
        r"qirraning o'rtasi $K$ nuqta, $BC$ qirraning o'rtasi $N$ "
        r"nuqta bo'lsin. $K;N$ va $F$ nuqtalar orqali o'tkazilgan "
        r"tekislik $AB$ ni $P$ nuqtada kesadi. "
        r"$\dfrac{AP}{PB}$ ni toping.",
    74: r"$ABCDEF$ uchburchakli to'g'ri prizma berilgan. $AD$ "
        r"qirraning o'rtasi $K$ nuqta, $BC$ qirraning o'rtasi $N$ "
        r"nuqta bo'lsin. $K;N$ va $E$ nuqtalar orqali o'tkazilgan "
        r"tekislik $AC$ ni $P$ nuqtada kesadi. "
        r"$\dfrac{PC}{AP}$ ni toping.",
    75: r"%s oltiburchakli $ABCDEFA_1B_1C_1D_1E_1F_1$ prizma "
        r"berilgan. $DD_1$ qirraning o'rtasi $K$ nuqta. $A;F$ va "
        r"$K$ nuqtalar orqali o'tkazilgan tekislik $BB_1$ qirrani "
        r"$P$ nuqtada kesadi. $\dfrac{BP}{BB_1}$ ni toping." % _M,
    76: r"%s uchburchakli $ABCDEF$ prizma berilgan. Prizmaning "
        r"barcha yon yoqlari kvadrat. $BC$ va $DE$ qirralar "
        r"orasidagi burchakni toping." % _M,
    77: r"%s uchburchakli $ABCDEF$ prizma berilgan. Prizmaning "
        r"barcha yon yoqlari kvadrat. $BF$ va $AE$ diagonallar "
        r"orasidagi burchakni toping." % _M,
    78: r"%s uchburchakli $ABCDEF$ prizma berilgan. $ABC$ asosning "
        r"og'irlik markazi $G$, $DEF$ ning og'irlik markazi esa "
        r"$G_1$ nuqta. $AG$ va $EG_1$ to'g'ri chizlar orasidagi "
        r"burchakni toping." % _M,
    79: r"%s uchburchakli $ABCDEF$ prizma berilgan. Prizma yon "
        r"qirrasining asos tomoniga nisbati 3:4. $ABC$ va $DCB$ "
        r"uchburchaklar yotgan tekisliklar orasidagi burchak "
        r"kosinusini toping." % _M,
    80: r"%s uchburchakli $ABCDEF$ prizma berilgan. Asosining "
        r"tomoni yon qirradan 2 marta katta. $ABC$ va $DEC$ "
        r"tekisliklar orasidagi burchakni toping." % _M,
    81: r"%s uchburchakli $ABCDEF$ prizma berilgan. Asosining "
        r"tomoni yon qirradan 2 marta katta. $ACE$ va $DFB$ "
        r"tekisliklar orasidagi burchakni toping." % _M,
}


# ── JAVOBLAR (kitobning 56-betidan AYNAN) ───────────────────────
KALIT = [
    "10", "15", "20", "7", "90", "42", "60", "36", "340", "54",
    "108", "45", "30", "20", "30", "18", "40", "15", "11", "17",
    "90", "100", "45", "72", "168", "270", "288", "1800", "864",
    "1920", "5", "35", r"$54\sqrt{3}$", r"$6\sqrt{3}$", "150",
    "240", "240", "380", "396", "480",
    r"$18\sqrt{3}+144$", r"$32\sqrt{3}+240$",
    r"$192\sqrt{3}+288$", r"$192\sqrt{3}+720$", "1428", "1232",
    r"$48+8\sqrt{3}$", r"$108+18\sqrt{3}$",
    r"$1200+300\sqrt{3}$", r"$24+12\sqrt{3}$",
    "11", "13", "17", "18", "25", "30", "96", "160", "162", "140",
    "840", "1440", "180", "720", "3600", "810", "1200", "1440",
    "2064", "720", "27", "729", r"$\frac{1}{2}$", "2",
    r"$\frac{1}{4}$", r"$60^\circ$", r"$\arccos\frac{1}{4}$",
    r"$120^\circ$ yoki $60^\circ$", r"$\frac{2}{\sqrt{7}}$",
    r"$30^\circ$", r"$60^\circ$",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 5-MAVZU
%%  "Prizma"
%%  (44-56-betlar, 81 masala, 26 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob5_asl.py
%%
%%  81/81 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_5-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 5.\ PRIZMA}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{5.\ Prizma}}\par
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
