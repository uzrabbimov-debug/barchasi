# -*- coding: utf-8 -*-
"""IDC-2 ning 6-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Modulli ifodalar va tenglamalar" (bazada topic 84,
qism mavzular 71--73).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). 81--90-masalalar --- MODUL QATNASHGAN
TENGLAMALAR SISTEMASI. Canonical taksonomiyada topic 84 ostida
"sistema" nodi yo'q. Yangi node YARATILMADI; ular mavjud eng yaqin
node (72 / 6 "Ikki modulli tenglama --- oraliqlar usuli") ustiga
qo'yildi va manifestda `TEMPORARY_MAPPING` deb belgilandi.
"""

TOPIC = 192   # eski raqam; baza topic 84 ga qism mavzudan yechiladi

VAQTINCHA = tuple(range(81, 91))

QISMLAR = [
    (1, [
        (1, "Modul ta'rifi bo'yicha son moduli", [1, 2, 3, 4, 5]),
        (3, "|x|=a tenglama yechimlari soni", [31, 32, 37]),
        (4, "Modul ostidagi ifoda belgisini aniqlash",
         [21, 22, 23, 24, 25, 26, 27, 28, 29, 30]),
        (7, "Modul ko'paytma va bo'linma xossasi",
         [16, 17, 19, 20, 69, 70]),
        (9, "Modullar yig'indisini oraliqda ifodalash",
         [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18]),
    ]),
    (2, [
        (1, "|f(x)|=a tenglama (a>0)", [34, 35, 36]),
        (2, "|f(x)|=a manfiy o'ng tomon (yechimsiz)", [33, 38]),
        (3, "|f(x)|=g(x) (o'ng tomon belgisi sharti)",
         [56, 57, 58, 59, 60, 61, 62, 63]),
        (4, "|f(x)|=|g(x)| tenglama", [41, 42, 43, 44, 45]),
        (5, "Modul ichida kvadrat ifoda |x²−a|=b", [39, 40]),
        (6, "Ikki modulli tenglama — oraliqlar usuli",
         [46, 47, 48, 49, 50, 66, 67, 68,
          81, 82, 83, 84, 85, 86, 87, 88, 89, 90,   # TEMPORARY
          91, 92, 93, 94, 95, 96, 97, 98, 99, 100,
          115, 116]),
        (8, "Ichma-ich (ikki qavat) modulli tenglama",
         [51, 52, 53, 54, 55, 117, 118, 119, 120]),
        (9, "Modulli tenglamada yangi o'zgaruvchi t=|x|",
         [71, 72, 73, 74, 75, 76, 77, 78, 79, 80,
          111, 112, 113]),
        (11, "Bitta modulli tenglama — o'ng tomon belgisi bo'yicha",
         [101, 102, 103, 104, 105, 106, 107, 108, 109, 110]),
    ]),
    (3, [
        (3, "|x−a|+|x−b|=c, c>|a−b| — masofalar yig'indisi "
            "(kesmadan tashqarida)", [65]),
        (4, "|x−a|+|x−b|=|a−b| — butun kesma yechim bo'ladi", [64]),
        (8, "|x−a|+|x−b| ifodaning eng kichik qiymati", [114]),
    ]),
]
