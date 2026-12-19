# -*- coding: utf-8 -*-
"""STEREOMETRIYA 3-mavzusi: TO'G'RI BURCHAKLI PARALLELEPIPED.

Kitobning 24--33-beti, 67 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_3-mavzu_asl.tex`.

Bazada mavzu topic 141 ("Kub va parallelepiped"), qism mavzular
191 va 192. `TOPIC = 249` --- nazariya fayllaridagi eski raqam.
Kitobning 2, 3, 4-mavzulari bitta baza mavzusiga tegishli; yangi
node YARATILMADI (§6), farq `usul` darajasida.

TEKSHIRUV: 67/67 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan3.txt`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 1--5 --- YON sirt (to'la sirt emas). Alohida node YO'Q;
    hozircha 191/6 ("to'la sirti") ostida.
  * 31--36 --- 1/a + 1/b + 1/c orqali S/V nisbati. Node YO'Q;
    hajm so'ralganda 191/5, sirt so'ralganda 191/6 ostida.
  * 51--56 --- parallelepiped ichidagi UCHBURCHAK yuzi. Node
    YO'Q; eng yaqini 192/4 (kesim yuzi), hozircha o'sha ostida.
  * 57, 58 --- simmetriya tekisliklari soni. Node YO'Q;
    hozircha 191/6.
  * 59--64 --- birlik kubchalarga ajratish va bo'yalgan yoqlar.
    Node YO'Q; hozircha 191/5.
  * 65--67 --- YON SIRT bo'ylab eng qisqa yo'l (sirtni yoyish).
    Node YO'Q; hozircha 192/5.
"""

TOPIC = 249   # nazariya fayllaridagi eski raqam; baza topic 141

IQTIDORLI: set = set()

VAQTINCHA = tuple(range(1, 6)) + tuple(range(31, 37)) \
    + tuple(range(51, 65)) + (65, 66, 67)

QISMLAR = [
    (1, [
        (6, "To'g'ri burchakli parallelepiped to'la sirti",
         [1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 31, 32, 35,
          36, 45, 46, 57, 58]),
        (5, "To'g'ri burchakli parallelepiped hajmi",
         [25, 26, 27, 28, 29, 30, 33, 34, 37, 38, 43, 44,
          59, 60, 61, 62, 63, 64]),
        (7, "To'g'ri burchakli parallelepiped diagonali",
         [10, 11, 23, 24, 39, 40, 41, 42]),
        (8, "Diagonal orqali uchinchi o'lchov (teskari masala)",
         [8, 9, 12, 13, 21, 22]),
    ]),
    (2, [
        (4, "Diagonal kesim yuzi",
         [14, 15, 51, 52, 53, 54, 55, 56]),
        (5, "Vektorlar bilan diagonal uzunligi",
         [47, 48, 49, 50, 65, 66, 67]),
    ]),
]
