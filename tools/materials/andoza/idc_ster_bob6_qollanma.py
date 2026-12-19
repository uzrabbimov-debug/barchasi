# -*- coding: utf-8 -*-
"""STEREOMETRIYA 6-mavzusi: PIRAMIDA.

Kitobning 57--68-beti, 75 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_6-mavzu_asl.tex`.

Bazada mavzu topic 143 ("Piramida"), qism mavzular 195 va 196.
`TOPIC = 251` --- nazariya fayllaridagi eski raqam.

TEKSHIRUV: 75/75 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan6.txt`). KEY_MISMATCH yo'q.

QISM MAVZU 196 (piramida HAJMI; kesik piramida) bu mavzuda
ISHLATILMAYDI --- kitobning bu bo'limida hajmga oid birorta
masala yo'q. Ular 7-mavzuda ("Piramida hajmi va kesik
piramida") keladi.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 31--33, 48--51, 63--68 --- TO'LA sirt. Bazada faqat
    "Muntazam piramida yon sirti" (195/6) va "Bitta yon yoq
    yuzi" (195/8) bor; to'la sirt uchun alohida node YO'Q.
    Hozircha 195/8 ostida.
  * 52--56 --- piramida ELEMENTLARI sanog'i (qirra/uch/yoq
    soni, asos diagonallari). Node YO'Q; hozircha 195/7.
  * 58--62 --- ko'pburchak uchlaridan (yoki tomonlaridan) bir
    xil uzoqlikdagi nuqtaning tekislikkacha masofasi. Node
    YO'Q; hozircha 195/2 (uchlardan) va 195/5 (tomonlardan).
  * 69, 70 --- muntazam OKTAEDR. Node YO'Q; hozircha 195/7.
  * 71, 72 --- tetraedr YUZASI bo'ylab eng qisqa yo'l
    (yoyilma). Node YO'Q; hozircha 195/7.
  * 73--75 --- asosga tashqi/ichki chizilgan aylana
    markazidan yon yoqqacha masofa. Node YO'Q; hozircha
    195/3 (ikki yoqli burchak) ostida.
"""

TOPIC = 251   # nazariya fayllaridagi eski raqam; baza topic 143

IQTIDORLI: set = set()

VAQTINCHA = (31, 32, 33) + tuple(range(48, 52)) \
    + tuple(range(52, 63)) + tuple(range(63, 76))

QISMLAR = [
    (1, [
        (1, "Muntazam piramida apofemasi",
         [1, 2, 3, 5, 15, 16, 22, 24, 27]),
        (9, "Yon qirra va apofema orqali asos tomoni",
         [4, 7, 9, 10, 11, 12, 17, 18]),
        (2, "Muntazam piramida yon qirrasi",
         [8, 58, 59, 60, 61]),
        (3, "Yon yoq va asos orasidagi ikki yoqli burchak",
         [20, 42, 67, 68, 73, 74, 75]),
        (4, "Yon qirra va asos orasidagi burchak", [13, 14]),
        (5, "Apofema va balandlik orqali asos tomoni (teskari)",
         [6, 19, 62]),
        (6, "Muntazam piramida yon sirti",
         [35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47]),
        (7, "Muntazam uchburchak piramida elementlari",
         [21, 23, 25, 26, 28, 29, 30, 34, 52, 53, 54, 55, 56,
          57, 69, 70, 71, 72]),
        (8, "Bitta yon yoq yuzi",
         [31, 32, 33, 48, 49, 50, 51, 63, 64, 65, 66]),
    ]),
]
