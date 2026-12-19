# -*- coding: utf-8 -*-
"""STEREOMETRIYA 4-mavzusi: TO'G'RI PARALLELEPIPED.

Kitobning 34--43-beti, 56 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_4-mavzu_asl.tex`.

Bazada mavzu topic 141 ("Kub va parallelepiped"), qism mavzular
191 va 192. `TOPIC = 249` --- nazariya fayllaridagi eski raqam.
Kitobning 2, 3, 4-mavzulari bitta baza mavzusiga tegishli; yangi
node YARATILMADI (§6).

TEKSHIRUV: 56/56 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan4.txt`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI. Bu
mavzudagi masalalar ASOSI PARALLELOGRAMM (ko'pincha romb) bo'lgan
parallelepipedga oid; bazada 191/192 node lari to'g'ri burchakli
holat uchun yozilgan. Shuning uchun butun mavzu VAQTINCHA eng
yaqin node lar ostida turibdi:

  * yon/to'la sirt --- 191/6;  hajm --- 191/5;
  * diagonal uzunligi --- 191/7;
  * diagonal va asos tekisligi orasidagi burchak --- 192/2;
  * 45--52 --- OG'MA parallelepiped (perpendikulyar kesim,
    yon qirra bilan burchak). Bazada og'ma parallelepiped uchun
    node YO'Q;
  * 53--55 --- ROMBOEDR (hamma qirra teng, hamma yoq burchagi
    60). Node YO'Q; balandlik so'ralganda 191/8, hajm
    so'ralganda 191/5 ostida.
"""

TOPIC = 249   # nazariya fayllaridagi eski raqam; baza topic 141

IQTIDORLI: set = set()

# Butun mavzu (asosi parallelogramm) vaqtincha xaritalangan.
VAQTINCHA = tuple(range(1, 57))

QISMLAR = [
    (1, [
        (6, "To'g'ri burchakli parallelepiped to'la sirti",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 29, 30, 31, 32, 33, 34,
          35, 36, 45, 46, 47, 48, 56]),
        (5, "To'g'ri burchakli parallelepiped hajmi",
         [17, 18, 19, 20, 21, 22, 37, 38, 39, 40, 41, 42, 43, 44,
          49, 50, 51, 52, 55]),
        (7, "To'g'ri burchakli parallelepiped diagonali",
         [11, 12, 13, 14, 23, 24]),
        (8, "Diagonal orqali uchinchi o'lchov (teskari masala)",
         [53, 54]),
    ]),
    (2, [
        (2, "Fazoviy diagonal va asos tekisligi orasidagi burchak",
         [15, 16, 25, 26, 27, 28]),
    ]),
]
