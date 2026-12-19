# -*- coding: utf-8 -*-
"""STEREOMETRIYA 8-mavzusi: SILINDR.

Kitobning 81--91-beti, 60 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_8-mavzu_asl.tex`.

Bazada mavzu topic 144 ("Silindr"), qism mavzular 197 va 198.
`TOPIC = 252` --- nazariya fayllaridagi eski raqam.

TEKSHIRUV: 60/60 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan8.txt`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 26--30 --- to'g'ri to'rtburchakni tomoni atrofida
    AYLANTIRISH (aylanish jismi). Node YO'Q; hozircha 197/4.
  * 34--36, 38--40 --- yon sirt YOYILMASI kvadrat emas (umumiy
    to'g'ri to'rtburchak, diagonal va burchak orqali). Bazada
    faqat "yoyilmasi kvadrat" node i bor; hozircha 197/6.
  * 41, 42 --- silindrning BO'LAGI (sektor) hajmi. Node YO'Q;
    hozircha 198/3.
  * 43, 44 --- metall ERITIB qayta shakl berish. Node YO'Q;
    hozircha 198/4.
  * 47--51 --- OG'MA silindr (yasovchi, perpendikulyar kesim).
    Bazada og'ma silindr uchun node YO'Q; hozircha 198/3.
  * 52, 53 --- OG'DIRILGAN idishda qolgan suv. Node YO'Q;
    hozircha 198/4.
  * 58--60 --- asos bilan burchak hosil qilgan kesim (ellips) va
    ikki asosdagi nuqtalarni tutashtiruvchi kesma. Node YO'Q;
    hozircha 198/6.
"""

TOPIC = 252   # nazariya fayllaridagi eski raqam; baza topic 144

IQTIDORLI: set = set()

VAQTINCHA = tuple(range(26, 31)) + (34, 35, 36, 38, 39, 40) \
    + (41, 42, 43, 44) + tuple(range(47, 54)) + (58, 59, 60)

QISMLAR = [
    (1, [
        (2, "Silindr yon sirti", [1, 2, 6]),
        (5, "Yon sirt orqali balandlik (teskari)", [3, 4, 5, 10]),
        (3, "Silindr to'la sirti", [11, 12, 27]),
        (7, "Silindr asos yuzi", [14, 15]),
        (1, "Silindr hajmi", [16, 17, 18, 19, 20, 21, 22]),
        (4, "Diametr berilgan silindr hajmi",
         [25, 26, 28, 29, 30]),
        (8, "Yon sirt yoyilmasi kvadrat bo'lgan silindr",
         [31, 32, 33, 37]),
        (6, "Hajm orqali radius (teskari)",
         [34, 35, 36, 38, 39, 40]),
    ]),
    (2, [
        (1, "Silindr o'q kesimi yuzi", [7, 8]),
        (2, "O'q kesimi kvadrat bo'lgan silindr", [9, 13, 23, 24]),
        (3, "O'q kesimi o'lchovlari orqali hajm",
         [41, 42, 47, 48, 49, 50, 51]),
        (4, "Amaliy: silindrik idish sig'imi (litr)",
         [43, 44, 52, 53]),
        (5, "Ichi bo'sh silindr (truba) metall hajmi", [45, 46]),
        (6, "O'qqa parallel kesim (vatar kesimi)",
         [54, 55, 56, 57, 58, 59, 60]),
    ]),
]
