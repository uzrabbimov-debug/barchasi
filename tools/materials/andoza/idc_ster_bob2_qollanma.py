# -*- coding: utf-8 -*-
"""STEREOMETRIYA 2-mavzusi: KUB.

Kitobning 17--23-beti, 50 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_2-mavzu_asl.tex`.

Bazada mavzu topic 141 ("Kub va parallelepiped", bo'lim
"Stereometriya"), qism mavzular 191 va 192. `TOPIC = 249` ---
nazariya fayllaridagi eski raqam.

Kitobning 2, 3 va 4-mavzulari (Kub / To'g'ri burchakli
parallelepiped / To'g'ri parallelepiped) bazada BITTA mavzuga
tegishli. Yangi node YARATILMADI (§6): har kitob mavzusi o'z
hujjatini oladi, farqi `usul` (method_type) darajasida.

TAKSONOMIYA: `usul` raqami --- bazadagi `method_types."order"`.
Nomlar BAZADAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI, quyidagilar
VAQTINCHA eng yaqin node ostida:

  * 1, 2, 49 --- kub ELEMENTLARI (yoq/qirra/uch soni, simmetriya
    tekisliklari soni). Bazada bunday node YO'Q; hozircha 191/1.
  * 23--26 --- qirra o'zgarganda hajm/sirt necha foiz yoki necha
    marta o'zgarishi. Node YO'Q; 23--25 hozircha 191/1, 26 esa
    191/2 ostida.
  * 34--36 --- kubni kichik kubchalarga ajratish (birlik
    almashuvi bilan). Node YO'Q; hozircha 191/1.
  * 37--42 --- KOMBINATSIYA jism (kubdan kub qirqilgan yoki
    ustiga qo'yilgan). Node YO'Q; hajm so'ralganda 191/1, to'la
    sirt so'ralganda 191/2 ostida.
  * 45, 46 --- sirt bo'ylab ENG QISQA yo'l (yoyib chizish). Node
    YO'Q; hozircha 192/5.
  * 48, 50 --- qo'shni yoqlarning AYQASH diagonallari orasidagi
    burchak va masofa. Eng yaqini 192/1 (fazoviy diagonallar
    orasidagi burchak); hozircha o'sha ostida.
  * 28 --- diagonal va yon YOQ orasidagi burchak; 192/3 yon QIRRA
    haqida. Hozircha 192/3 ostida.

ALOHIDA BELGI (§11, §12): 46-masala KEY_MISMATCH --- kalit
qiymati kubning fazoviy diagonalidan katta. Tafsiloti
`idc_ster_bob2_asl.py` izohida. SOURCE_VERIFIED emas.
"""

TOPIC = 249   # nazariya fayllaridagi eski raqam; baza topic 141

IQTIDORLI: set = set()

VAQTINCHA = (1, 2, 49) + tuple(range(23, 27)) \
    + tuple(range(34, 43)) + (45, 46, 48, 50, 28)

QISMLAR = [
    (1, [
        (1, "Kub hajmi",
         [5, 9, 10, 18, 20, 1, 2, 49, 23, 24, 25, 34, 35, 36,
          37, 38]),
        (2, "Kub to'la sirti",
         [4, 6, 11, 14, 26, 39, 40, 41, 42]),
        (9, "Kub sirtidan qirrani topish (teskari masala)",
         [3, 7, 8, 12]),
        (3, "Kub fazoviy diagonali", [13, 15, 17]),
        (4, "Kub yon (yoq) diagonali", [16, 22]),
    ]),
    (2, [
        (4, "Diagonal kesim yuzi",
         [19, 21, 29, 30, 31, 33, 47]),
        (5, "Vektorlar bilan diagonal uzunligi",
         [32, 43, 44, 45, 46]),
        (2, "Fazoviy diagonal va asos tekisligi orasidagi burchak",
         [27]),
        (3, "Fazoviy diagonal va yon qirra orasidagi burchak",
         [28]),
        (1, "Kub fazoviy diagonallari orasidagi burchak",
         [48, 50]),
    ]),
]
