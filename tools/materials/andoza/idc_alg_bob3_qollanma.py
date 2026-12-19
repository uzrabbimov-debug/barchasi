# -*- coding: utf-8 -*-
"""IDC-1 ning 3-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu bazadagi 172-mavzuga tegishli, u to'rt qism mavzudan iborat:

    1 — Sonning kanonik yoyilmasi (tub ko'paytuvchilarga ajratish)
    2 — EKUB va EKUK topish
    3 — EKUB(a;b)·EKUK(a;b)=a·b munosabati; o'zaro tub sonlar
    4 — Ko'paytmasi berilgan sonlar uchun EKUB/EKUK qiymati

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

# Bazadagi mavzu: 172 "Sonlarni tub ko'paytuvchilarga ajratish, EKUB
# va EKUK"
TOPIC = 172

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Faktorialli ifodani hisoblash",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        (None, "Darajali ifodani hisoblash",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
        (1, "Sonni tub ko'paytuvchilarga ajratish",
         [21, 22, 23, 24, 25, 26, 27, 28, 29]),
        (3, "Katta sonni tub ko'paytuvchilarga ajratish", [30]),
        (9, "Faktorialni tub ko'paytuvchilarga ajratish", [101, 103]),
        (None, "Faktorial qiymatidagi noma'lum raqamni topish",
         [104, 105]),
    ]),
    (2, [
        (1, "EKUB ni tub yoyilma orqali topish",
         [31, 32, 33, 34, 35, 36, 37]),
        (5, "Uch sonning EKUB ini topish", [38, 39, 40]),
        (2, "EKUK ni tub yoyilma orqali topish",
         [41, 42, 43, 44, 45, 46, 47]),
        (None, "Uch sonning EKUK ini topish", [48, 49, 50]),
        (10, "EKUB va EKUK ni birga topish",
         [51, 52, 53, 54, 55, 76, 77, 78]),
        (7, "Amaliy masala — EKUB (teng ulushlar)",
         [56, 57, 58, 60]),
        (None, "Amaliy masala — hajmni bir xil kublar bilan "
               "to'ldirish", [59]),
        (8, "Amaliy masala — EKUK (birga takrorlanish)",
         [61, 62, 63, 64, 65]),
        (None, "Diagonal kesib o'tadigan katakchalar soni", [102]),
    ]),
    (3, [
        (5, "O'zaro tub sonlarni aniqlash", [66, 67, 68, 69, 70]),
        (None, "Oraliqdagi o'zaro tub sonlar juftliklari soni",
         [71, 72, 73, 74, 75]),
        (2, "Munosabatdan EKUK ni topish", [81, 82]),
        (3, "Munosabatdan EKUB ni topish", [83, 84]),
        (6, "O'zaro tub sonlar EKUK i ko'paytmaga teng", [85]),
        (None, "Darajali ifodalarning EKUB va EKUKi", [86, 87, 90]),
        (None, "O'zaro tub qilish uchun umumiy bo'luvchiga bo'lish",
         [88, 89]),
        (8, "EKUB va EKUK bo'yicha sonlar juftini tuzish",
         [91, 92, 93, 94, 95]),
        (None, "EKUK va ko'paytma bo'yicha sonlar juftini tuzish",
         [96, 97, 98, 99, 100]),
        (7, "Ketma-ket sonlar o'zaro tubligi", [109]),
        (None, "O'zaro tub sonlar tengligidan yig'indini topish",
         [110]),
    ]),
    (4, [
        (8, "EKUB va EKUK berilgan — ko'paytmani topish", [79, 80]),
        (None, "Ko'paytmasi berilgan, 10 ga bo'linmaydigan sonlar",
         [106]),
        (None, "Raqamlari ko'paytmasi berilgan son mavjudmi",
         [107]),
        (None, "Juft-juft o'zaro tub murakkab sonlar to'plami",
         [108]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(101, 111))
