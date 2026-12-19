# -*- coding: utf-8 -*-
"""STEREOMETRIYA 5-mavzusi: PRIZMA.

Kitobning 44--56-beti, 81 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_5-mavzu_asl.tex`.

Bazada mavzu topic 142 ("Prizma"), qism mavzular 193 va 194.
`TOPIC = 250` --- nazariya fayllaridagi eski raqam.

TEKSHIRUV: 81/81 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan5.txt`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 1--20 --- prizma ELEMENTLARI sanog'i (qirra/uch/yoq/
    diagonal soni, n burchakli prizma formulalari). Bazada
    bunday node YO'Q; hozircha 193/8 ostida.
  * 35--40, 45, 46, 67--70 --- asosi TRAPETSIYA bo'lgan
    prizma. Alohida node YO'Q; yon/to'la sirt uchun 193/1,
    hajm uchun 193/2 ostida.
  * 51--56 --- prizma DIAGONALI uzunligi (muntazam to'rt- va
    oltiburchakli). Node YO'Q; hozircha 194/3 ostida.
  * 73--75 --- KESIM tekisligi qirrani qanday nisbatda
    bo'lishi. Node YO'Q; hozircha 194/5 ostida.
  * 76--78 --- AYQASH qirralar/diagonallar orasidagi burchak.
    Node YO'Q; hozircha 194/3 ostida.
"""

TOPIC = 250   # nazariya fayllaridagi eski raqam; baza topic 142

IQTIDORLI: set = set()

VAQTINCHA = tuple(range(1, 21)) + (35, 36, 37, 38, 39, 40, 45, 46) \
    + tuple(range(51, 57)) + (67, 68, 69, 70) \
    + (73, 74, 75, 76, 77, 78)

QISMLAR = [
    (1, [
        (8, "Yon sirt orqali balandlikni topish (teskari)",
         list(range(1, 21)) + [31, 32, 33, 34]),
        (1, "To'g'ri prizma yon sirti",
         [21, 23, 24, 35, 36, 37, 38, 39, 40]),
        (7, "Muntazam oltiburchak prizma yon sirti",
         [22, 25, 26, 27, 28, 29, 30]),
        (4, "Muntazam uchburchak prizma to'la sirti",
         [41, 42, 47, 48, 45, 46]),
        (6, "Muntazam oltiburchak prizma hajmi",
         [43, 44, 49, 50, 65, 66, 71, 72]),
        (9, "Uchburchakli prizma hajmi (Geron formulasi bilan)",
         [61, 62, 63, 64]),
        (2, "To'g'ri prizma hajmi", [67, 68, 69, 70]),
    ]),
    (2, [
        (3, "Yon yoq diagonali va asos orasidagi burchak",
         [51, 52, 53, 54, 55, 56, 76, 77, 78]),
        (1, "Parallelepiped diagonal kesimi yuzi", [57, 58]),
        (2, "Muntazam oltiburchak prizmaning katta diagonal kesimi",
         [59, 60]),
        (5, "Muntazam uchburchak prizmaning simmetriya kesimi",
         [73, 74, 75, 79, 80, 81]),
    ]),
]
