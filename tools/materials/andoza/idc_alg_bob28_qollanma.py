# -*- coding: utf-8 -*-
"""IDC-1 ning 28-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Kvadrat tenglama va uning ildizlari" (reyestrda 189; bazada
topic 81, qism mavzular 63--65).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`.
"""

TOPIC = 189

QISMLAR = [
    (1, [
        (3, "Chala kvadrat tenglama $b=0$",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        (2, "Chala kvadrat tenglama $c=0$",
         [11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28,
          29, 30]),
        (4, "Diskriminant $D=0$ --- karrali ildiz",
         [16, 17, 18, 19, 20]),
        (1, "To'liq kvadrat tenglamani diskriminant bilan yechish",
         [31, 32, 33, 34, 35, 36, 37, 38, 41, 43, 45]),
        (5, "Diskriminant $D<0$ --- haqiqiy ildiz yo'q", [44]),
        (6, "Yetakchi koeffitsient $a\ne 1$ bo'lgan tenglama",
         [39, 40, 42]),
        (8, "Ko'paytuvchilarga ajratish ($a\ne 1$)",
         [46, 47, 48, 49, 50, 51, 52, 53, 54, 55]),
        (11, "Diskriminant belgisi bo'yicha ildizlar sonini aniqlash",
         [99, 102, 105, 106, 107, 108, 109, 110, 111, 112, 113,
          114, 115, 116, 117, 118, 119]),
    ]),
    (2, [
        (8, "Kasrni qisqartirish (ildizlar orqali ajratish)",
         [56, 57, 58, 59, 60, 61, 62, 63, 64, 65]),
        (1, "Viyet teoremasi --- ildizlar yig'indisi va ko'paytmasi",
         [66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 96, 101]),
        (3, "Ildizlar kvadratlari yig'indisi $x_1^{2}+x_2^{2}$",
         [103, 130]),
        (10, "Parametrni simmetrik shart orqali topish",
         [86, 87, 88, 89, 90, 91, 92, 93, 94, 95]),
        (9, "Bir ildiz berilgan --- ikkinchisi va koeffitsient",
         [97, 98, 100, 104]),
    ]),
    (3, [
        (10, "Kasrli tenglamani kvadrat tenglamaga keltirish",
         [76, 77, 78, 79, 80, 81, 82, 83, 84, 85]),
        (4, "Kvadratlar yig'indisi nolga teng bo'lish sharti",
         [120, 121, 122, 123, 126, 127]),
        (3, "Yangi ildizli tenglama tuzish (masshtablangan)",
         [124, 125, 128, 129]),
    ]),
]
