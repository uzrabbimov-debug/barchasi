# -*- coding: utf-8 -*-
"""IDC-2 ning 7-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Modulli tengsizliklar" (bazada topic 92, qism mavzular
90--91).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.
Taksonomiya bo'shlig'i yo'q: 100/100 masala canonical node ustiga
tushdi.
"""

TOPIC = 200   # eski raqam; baza topic 92 ga qism mavzudan yechiladi

VAQTINCHA: tuple[int, ...] = ()

QISMLAR = [
    (1, [
        (1, "|x|<a ko'rinishi (a>0)", [16, 17, 20]),
        (2, "|x|>a ko'rinishi (a>0)", [18, 19, 21]),
        (3, "|ax+b|<c ko'rinishi", [22, 23, 25, 27]),
        (4, "|ax+b|>c ko'rinishi", [24, 26, 28]),
        (5, "Maxsus hollar (|f|>0, |f|≤0)",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
        (6, "|f(x)|<g(x) — o'ng tomon o'zgaruvchili",
         [61, 62, 63, 66, 68, 69, 85]),
        (7, "|f(x)|>g(x) — o'ng tomon o'zgaruvchili",
         [64, 65, 67, 70, 83, 84]),
        (8, "|f(x)|<|g(x)| — kvadratga ko'tarish",
         [31, 32, 33, 34, 35, 36, 37, 38, 40]),
        (9, "Modulli tengsizlik butun yechimlari",
         [96, 97, 98, 99, 100]),
    ]),
    (2, [
        (1, "Ikki tomonlama modul a<|x|<b", [46, 47, 48, 49, 50]),
        (3, "Ikki modul yig'indisi |x−a|+|x−b|<c",
         [76, 77, 81, 91, 92, 93, 94]),
        (4, "Ikki modul yig'indisi |x−a|+|x−b|>c",
         [71, 72, 73, 74, 75, 78, 79, 80]),
        (6, "Modulli kasr |f/g|<1",
         [39, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60,
          82, 86, 87, 88, 89, 90]),
        (7, "Modul ichida kvadrat |x²−a|≤b",
         [29, 30, 41, 42, 43, 44, 45, 95]),
    ]),
]
