# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 6-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Piramida", kitobning 57--68-beti, 75 masala. Javob kaliti
68-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 57..68 = PDF 57..68.

TEKSHIRUV (`scratchpad/st3/oqilgan6.txt`): 75 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi. KEY_MISMATCH YO'Q.

KITOB IMLOSI (AYNAN saqlanadi):
  * 2 --- "asosining tomoni tomoni 24" (so'z takrorlangan);
  * 30 --- "tangensini toping toping" (so'z takrorlangan);
  * 55 --- "yoqlari soni nechta." (so'roq belgisi yo'q).

CHIZMALAR. 18 masalada chizma bor; `idc_ster_prizma.piramida`
va `.oktaedr` yordamchilari orqali TikZ da qayta chizilgan
(RECONSTRUCTED_VECTOR).

    python tools/materials/andoza/idc_ster_bob6_asl.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_ster_prizma import (  # noqa: E402
    PUNKTIR, muntazam, oktaedr, piramida)

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_6-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 6, 57, 68, 75
NOM = "Piramida"

K4 = muntazam(4, 1.70, 45.0)        # kvadrat asos
U3 = muntazam(3, 1.80, 90.0)        # uchburchak, oldda uch
U3E = muntazam(3, 1.80, 30.0)       # uchburchak, oldda qirra
O6 = muntazam(6, 1.90)              # oltiburchak


def chizmalar() -> dict[int, str]:
    return {
        1: piramida(K4, 3.0, ("A", "B", "C", "D"), markaz="H",
                    yoz=[("H", "S", "6", -0.26, 0),
                         ("B", "C", "16", 0.10, -0.32)]),
        4: piramida(K4, 3.0, ("A", "B", "C", "D"), markaz="H",
                    chiziq=[("S", "C", "")],
                    yoz=[("H", "S", "7", -0.26, 0),
                         ("S", "C", "11", 0.30, 0.10)]),
        13: piramida(K4, 3.0, ("A", "B", "C", "D"), markaz="H",
                     chiziq=[("H", "C", PUNKTIR), ("S", "C", "")],
                     yoz=[("H", "S", r"$8\sqrt{3}$", -0.50, 0)],
                     burchak=[("C", -0.62, 0.20, r"$30^\circ$")]),
        15: piramida(K4, 3.0, ("B", "C", "D", "A"), markaz="H",
                     nuqta={"L": ("B", "C", 0.5)},
                     chiziq=[("H", "L", PUNKTIR), ("S", "L", "")],
                     yoz=[("H", "S", r"$3\sqrt{3}$", -0.50, 0)],
                     burchak=[("B", 0.50, 0.22, r"$60^\circ$")]),
        21: piramida(U3E, 3.0, ("A", "B", "C"), markaz="H",
                     chiziq=[("S", "C", "")],
                     yoz=[("S", "C", "3", 0.30, 0.10)]),
        26: piramida(U3E, 3.0, ("A", "B", "C"),
                     nuqta={"L": ("C", "A", 0.5)},
                     chiziq=[("S", "L", "")],
                     yoz=[("S", "L", r"$4\sqrt{3}$", -0.52, 0)]),
        31: piramida(U3E, 3.0, ("A", "B", "C"), uch_nomi="D",
                     chiziq=[("D", "B", "")],
                     yoz=[("D", "B", "4", 0.30, 0.10)]),
        34: piramida(U3E, 3.0, ("A", "B", "C"), markaz="E",
                     nuqta={"L": ("A", "B", 0.5)},
                     chiziq=[("S", "L", "")],
                     yoz=[("E", "S", r"$\sqrt{13}$", -0.52, 0),
                          ("S", "L", "5", 0.26, 0.10)]),
        40: piramida(U3, 3.0, ("B", "C", "A"), markaz="O",
                     burchak=[("B", 0.50, 0.22, r"$60^\circ$")]),
        43: piramida(U3, 3.0, ("B", "C", "A"), markaz="O",
                     yoz=[("B", "C", "13", 0, -0.34),
                          ("A", "B", "15", -0.26, 0.18),
                          ("A", "C", "14", 0.26, 0.18)],
                     burchak=[("B", 0.50, 0.22, r"$60^\circ$")]),
        57: piramida(U3E, 3.0, ("A", "B", "C"), uch_nomi="D",
                     markaz="E",
                     yoz=[("A", "D", "10", -0.34, 0.16),
                          ("A", "B", r"$6\sqrt{3}$", 0.10, -0.34)]),
        59: piramida(O6, 3.0,
                     ("A", "B", "C", "D", "E", "F"), markaz="G",
                     chiziq=[("S", "A", "")],
                     yoz=[("S", "A", "20", -0.44, 0.10)]),
        60: piramida(U3E, 3.0, ("A", "B", "C"), uch_nomi="E",
                     markaz="G",
                     nuqta={"F": ("A", "B", 0.5)},
                     chiziq=[("G", "F", PUNKTIR), ("E", "F", "")],
                     yoz=[("A", "B", r"$24\sqrt{3}$",
                           0.10, -0.36)]),
        63: piramida(O6, 3.0,
                     ("A", "B", "C", "D", "G", "H"), markaz="F",
                     yoz=[("F", "S", r"$9\sqrt{3}$", -0.50, 0)],
                     burchak=[("D", 0.30, 0.26, r"$60^\circ$")]),
        65: piramida(O6, 3.0,
                     ("A", "B", "C", "D", "G", "H"), markaz="F",
                     chiziq=[("S", "D", "")],
                     yoz=[("F", "S", "12", -0.28, 0),
                          ("S", "D", r"$\sqrt{252}$", 0.52, 0.10)]),
        69: oktaedr("10"),
        71: piramida(U3E, 3.0, ("A", "B", "C"), uch_nomi="D",
                     nuqta={"E": ("A", "B", 0.5),
                            "F": ("D", "C", 0.5),
                            "G": ("B", "D", 0.42)},
                     chiziq=[("E", "G", ""), ("G", "F", "")]),
        73: piramida(U3E, 3.0, ("A", "B", "C"), markaz="O",
                     nuqta={"H": ("O", "S", 0.55)},
                     chiziq=[("O", "H", PUNKTIR)],
                     yoz=[("A", "B", r"$12\sqrt{3}$",
                           0.10, -0.36)]),
    }


_M4 = "Muntazam to'rtburchakli piramida"
_M3 = "Muntazam uchburchakli piramida"
_M6 = "Muntazam oltiburchakli piramida"

MATN: dict[int, str] = {
    1: r"%sda: $SH$-balandlik; $SH=6$; $BC=16$; Piramidaning "
       r"apofemasini toping." % _M4,
    2: "%sning apofemasi 13 ga, asosining tomoni tomoni 24 ga "
       "teng. Piramidaning balandligini toping." % _M4,
    3: "%s balandligi 7 ga, asosining perimetri 32 ga teng. "
       "Piramida yon qirrasini toping." % _M4,
    4: r"%sda: $SH$-balandlik. $SH=7$; $SC=11$; "
       r"$P_{ABCD}=?$" % _M4,
    5: r"%s balandligi $\sqrt{13}$ ga, asosi 6 ga teng. "
       r"Piramidaning apofemasini toping." % _M3,
    6: "%s balandligi 4 ga, apofemasi 5 ga teng. Piramida "
       "asosining perimetrini toping." % _M3,
    7: "%s balandligi 3 ga, yon qirrasi 6 ga teng. Piramida "
       "asosining perimetrini toping." % _M3,
    8: r"%s balandligi $\sqrt{37}$ ga, asosi tomoni 9 ga teng. "
       r"Piramida yon qirrasini toping." % _M3,
    9: "%s apofemasi 8 ga, yon qirrasi 10 ga teng. Piramida asosi "
       "yuzini toping." % _M4,
    10: "%s apofemasi 12 ga, yon qirrasi 15 ga teng. Piramida "
        "asosi perimetrini toping." % _M4,
    11: "%s yon qirrasi 5 ga, apofemasi 4 ga teng. Piramida asosi "
        "yuzini toping." % _M3,
    12: "%s yon qirrasi 17 ga, apofemasi 15 ga teng. Piramida "
        "asosi yuzini toping." % _M3,
    13: r"%sda: $SH$-balandlik; $SH=8\sqrt{3}$; "
        r"$\angle SCH=30^\circ$; $S_{ABCD}=?$" % _M4,
    14: r"%sning balandligi asosining tomonidan $\sqrt{2}$ marta "
        r"kichik. Piramidaning barcha yon qirralari asos tekisligi "
        r"bilan qanday burchak tashkil etadi?" % _M4,
    15: r"%sda: $SH$-balandlik; $SH=3\sqrt{3}$. Asosidagi ikki "
        r"yoqli burchagi $60^\circ$. Piramida apofemasini "
        r"toping." % _M4,
    16: r"%sning balandligi $4\sqrt{2}$ ga teng bo'lib, asosidagi "
        r"ikki yoqli burchagi $45^\circ$ ga teng. Piramida "
        r"apofemasini toping." % _M4,
    17: r"%sning balandligi $6\sqrt{3}$ ga teng bo'lib, barcha yon "
        r"qirralari asos tekisligi bilan $45^\circ$ li burchak "
        r"tashkil qiladi. Piramida asosi perimetrini toping." % _M3,
    18: r"%sning balandligi 8 ga teng bo'lib, barcha yon qirralari "
        r"asos tekisligi bilan $30^\circ$ li burchak tashkil "
        r"qiladi. Piramida asosi yuzini toping." % _M3,
    19: r"%sning apofemasi $4\sqrt{3}$ ga teng bo'lib, asosidagi "
        r"ikki yoqli burchagi $60^\circ$ ga teng. Piramida asosi "
        r"perimetrini toping." % _M3,
    20: r"%sning asosidagi ikki yoqli burchagi $60^\circ$ ga teng. "
        r"Agar uning asosi tomoni 8 ga teng bo'lsa, piramida "
        r"balandligini toping." % _M3,
    21: r"$ABCS$-muntazam tetraedr; $SH$-balandlik; $SC=3$; $SH=?$",
    22: "Qirrasi 8 ga teng bo'lgan muntazam tetraedrning "
        "apofemasini toping.",
    23: "Qirralari yig'indisi 54 ga teng bo'lgan muntazam "
        "tetraedrning balandligini toping.",
    24: "Qirralari yig'indisi 72 ga teng bo'lgan muntazam "
        "tetraedrning apofemasini toping.",
    25: r"Balandligi $3\sqrt{6}$ ga teng bo'lgan muntazam tetraedr "
        r"asosi perimetrini toping.",
    26: r"$ABCS$-muntazam tetraedr; $SL$-apofema; $SL=4\sqrt{3}$; "
        r"$S_{asos}=?$",
    27: r"Balandligi $\sqrt{8}$ ga teng bo'lgan muntazam tetraedr "
        r"apofemasini toping.",
    28: r"Apofemasi $6\sqrt{2}$ ga teng bo'lgan muntazam tetraedr "
        r"balandligini toping.",
    29: "Muntazam tetraedr apofemasining balandligiga nisbatini "
        "toping.",
    30: "Muntazam tetraedr apofemasi va balandligi orasidagi "
        "burchakning tangensini toping toping.",
    31: r"$ABCD$-muntazam tetraedr; $DB=4$; $S_{to'la}=?$",
    32: "Qirrasi 8 ga teng bo'lgan muntazam tetraedrning to'la "
        "sirtini toping.",
    33: "Yon sirti 30 ga teng bo'lgan muntazam tetraedrning to'la "
        "sirtini toping.",
    34: r"$SABC$-muntazam uchburchakli piramida; $SE$-balandlik; "
        r"$SL$-apofema; $SE=\sqrt{13}$; $SL=5$; $S_{yon}=?$",
    35: "Balandligi 4 ga, apofemasi 8 ga teng bo'lgan muntazam "
        "uchburchakli piramidaning yon sirtini toping.",
    36: "Balandligi 6 ga, apofemasi 8 ga teng bo'lgan muntazam "
        "to'rtburchakli piramidaning yon sirtini toping.",
    37: "Balandligi 5 ga, apofemasi 13 ga teng bo'lgan muntazam "
        "to'rtburchakli piramidaning yon sirtini toping.",
    38: r"Balandligi $\sqrt{24}$ ga, apofemasi 6 ga teng bo'lgan "
        r"muntazam oltiburchakli piramidaning yon sirtini toping.",
    39: "Balandligi 3 ga, apofemasi 6 ga teng bo'lgan muntazam "
        "oltiburchakli piramidaning yon sirtini toping.",
    40: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. $S_{asos}=20$; "
        r"$S_{yon}=?$" % _M3,
    41: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. Agar yon sirti yuzi "
        r"28 ga teng bo'lsa, piramidaning asosi yuzini "
        r"toping." % _M3,
    42: "%s asosining yuzi 15 ga, yon sirtining yuzi esa 30 ga "
        "teng. Piramidaning yon yog'i va asos tekisligi orasidagi "
        "burchakni toping." % _M3,
    43: r"Uchburchakli piramidada: $BC=13$; $AC=14$; $AB=15$. "
        r"Piramidaning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. $S_{yon}=$?",
    44: r"Uchburchakli piramida asosining tomonlari 5;7 va 8 ga "
        r"teng. Agar piramidaning barcha yon yoqlari asos tekisligi "
        r"bilan $30^\circ$ burchak tashkil qilsa, piramida yon "
        r"sirtini toping.",
    45: "Uchburchakli piramida asosining tomonlari 7;24 va 25 ga, "
        "balandligi esa 4 ga teng. Agar piramidaning barcha yon "
        "yoqlari asos tekisligi bilan bir xil burchak tashkil "
        "qilsa, piramida yon sirtini toping.",
    46: "Uchburchakli piramida asosining tomonlari 15;20 va 25 ga, "
        "balandligi esa 12 ga teng. Agar piramidaning barcha yon "
        "yoqlari asos tekisligi bilan bir xil burchak tashkil "
        "qilsa, piramida yon sirtini toping.",
    47: "Uchburchakli piramida asosining tomonlari 13;14 va 15 ga, "
        "balandligi esa 3 ga teng. Agar piramidaning barcha yon "
        "yoqlari asos tekisligi bilan bir xil burchak tashkil "
        "qilsa, piramida yon sirtini toping.",
    48: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$30^\circ$ burchak tashkil qiladi. Agar piramida "
        r"balandligi $\sqrt{3}$ ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M3,
    49: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$30^\circ$ burchak tashkil qiladi. Agar piramida "
        r"balandligi $2\sqrt{3}$ ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M3,
    50: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. Agar piramida "
        r"balandligi $4\sqrt{3}$ ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M4,
    51: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. Agar piramida "
        r"balandligi $5\sqrt{3}$ ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M4,
    52: "Qirrasi 30 ta bo'lgan piramidaning uchlari soni nechta?",
    53: "Qirrasi 36 ta bo'lgan piramidaning yoqlari soni nechta?",
    54: "Yoqlari 10 ta bo'lgan piramidaning qirralari soni nechta?",
    55: "Uchlari 15 ta bo'lgan piramidaning yoqlari soni nechta.",
    56: "Asosidagi diagonallar soni 20 ta bo'lgan piramidaning yon "
        "yoqlari soni nechta?",
    57: r"$ABC$-muntazam uchburchak; $DE$-balandlik; "
        r"$AD=CD=BD=10$; $AB=6\sqrt{3}$; $DE=?$",
    58: r"Tomonlari $6\sqrt{2}$ bo'lgan to'rtburchakning "
        r"uchlaridan bir xil 10 uzoqlikda joylashgan nuqta "
        r"to'rtburchak tekisligidan qanday masofada yotadi?",
    59: "Tomonlari 12 bo'lgan muntazam oltiburchakning uchlaridan "
        "bir xil 20 uzoqlikda joylashgan nuqta oltiburchak "
        "tekisligidan qanday masofada yotadi?",
    60: r"Tomonlari $24\sqrt{3}$ bo'lgan muntazam uchburchakning "
        r"tomonlaridan bir xil 20 uzoqlikda joylashgan nuqta "
        r"uchburchak tekisligidan qanday masofada yotadi?",
    61: "Tomonlari 18 bo'lgan to'rtburchakning barcha uchlaridan "
        "bir xil 15 uzoqlikda joylashgan nuqta to'rtburchak "
        "tekisligidan qanday masofada yotadi?",
    62: "$A$ nuqta oltiburchakning barcha tomonlaridan 12 ga, "
        "barcha uchlaridan esa 13 ga teng masofada yotadi. "
        "Oltiburchakning perimetrini toping.",
    63: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. $SF$-balandlik; "
        r"$SF=9\sqrt{3}$; $S_{to'la}=?$" % _M6,
    64: r"%sning barcha yon yoqlari asos tekisligi bilan "
        r"$60^\circ$ burchak tashkil qiladi. Agar piramida "
        r"balandligi $6\sqrt{3}$ ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M6,
    65: r"%sning barcha yon qirralari $\sqrt{252}$ ga teng; "
        r"$SF$-balandlik; $SF=12$; $S_{to'la}=?$" % _M6,
    66: r"%sning barcha yon qirralari $\sqrt{273}$ ga, balandligi "
        r"9 ga teng. Piramida to'la sirtini toping." % _M6,
    67: r"%sning barcha yon yoqlari asos tekisligi bilan tashkil "
        r"qilgan burchak tangensi $\frac{4}{3}$ ga teng. Agar "
        r"piramida balandligi 8 ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M6,
    68: r"%sning barcha yon yoqlari asos tekisligi bilan tashkil "
        r"qilgan burchak tangensi $\frac{3}{4}$ ga teng. Agar "
        r"piramida balandligi 9 ga teng bo'lsa, piramida to'la "
        r"sirtini toping." % _M6,
    69: r"Muntazam oktaedrda: $CE=10$; $S_{to'la}=?$",
    70: "Muntazam oktaedrning qirrasi 12 ga teng bo'lsa, "
        "oktaedrning to'la sirti yuzini toping.",
    71: "Hasharot chetlari uzunligi 1 bo'lgan muntazam tetraedr "
        "yuzasida yashaydi. U tetraedr bir qirrasining o'rta "
        "nuqtasidan qarama-qarshi qirrasining o'rta nuqtasiga qadar "
        "sayohat qilishni xohlaydi. Bunday sayohatning eng qisqa "
        "uzunligi qancha? (izoh: Tetraedrning qarama-qarshi "
        "qirrasi umumiy uchga ega bo'lmagan qirrasi)",
    72: "Hasharot chetlari uzunligi 1 bo'lgan muntazam tetraedr "
        "yuzasida yashaydi. U tetraedr bir uchidan qarama-qarshi "
        "yoqning o'rtasiga qadar sayohat qilishni xohlaydi. Bunday "
        "sayohatning eng qisqa uzunligi qancha?",
    73: r"%s asosining tomoni $12\sqrt{3}$ ga, balandligi 8 ga "
        r"teng. Uning asosiga tashqi chizilgan aylana markazidan "
        r"yon yog'igacha bo'lgan masofani toping." % _M3,
    74: "%sning asosi tomoni 40 ga, balandligi 15 ga teng. Uning "
        "asosiga tashqi chizilgan aylana markazidan yon yog'igacha "
        "bo'lgan masofani toping." % _M4,
    75: "Muntazam tetraedrning qirrasi 3 ga teng. Uning asosiga "
        "ichki chizilgan aylana markazidan yon yog'igacha bo'lgan "
        "masofani toping.",
}


# ── JAVOBLAR (kitobning 68-betidan AYNAN) ───────────────────────
KALIT = [
    "10", "5", "9", "48", "4", r"$18\sqrt{3}$", "27", "8", "144",
    "72", r"$9\sqrt{3}$", r"$64\sqrt{3}$", "1152", r"$45^\circ$",
    "6", "8", "54", r"$144\sqrt{3}$", "36", "4",
    r"$\sqrt{6}$", r"$4\sqrt{3}$", r"$3\sqrt{6}$", r"$6\sqrt{3}$",
    "27", r"$16\sqrt{3}$", "3", "8", r"$\frac{3\sqrt{2}}{4}$",
    r"$\frac{\sqrt{2}}{4}$", r"$16\sqrt{3}$", r"$64\sqrt{3}$",
    "40", "90", "288", r"$64\sqrt{7}$", "624", "72",
    "108", "40", "14", r"$60^\circ$", "168", "20", "140", "390",
    "105", r"$27\sqrt{3}+54$", r"$108\sqrt{3}+216$", "192",
    "300", "16", "19", "18", "15", "8", "8", "8",
    "16", "16", r"$3\sqrt{7}$", "60", r"$486\sqrt{3}$",
    r"$216\sqrt{3}$", r"$432\sqrt{3}$", r"$648\sqrt{3}$",
    r"$192\sqrt{3}$", r"$648\sqrt{3}$", r"$200\sqrt{3}$",
    r"$288\sqrt{3}$", "1", r"$\frac{2\sqrt{3}}{3}$", "4,8", "12",
    r"$\frac{\sqrt{6}}{3}$",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 6-MAVZU
%%  "Piramida"
%%  (57-68-betlar, 75 masala, 18 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob6_asl.py
%%
%%  75/75 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_6-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 6.\ PIRAMIDA}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{6.\ Piramida}}\par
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
