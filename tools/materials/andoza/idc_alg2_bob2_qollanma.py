# -*- coding: utf-8 -*-
"""IDC-2 ning 2-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ko'phadlar" (bazada topic 74, qism mavzular 42--44).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`.
"""

TOPIC = 182   # eski raqam; baza topic 74 ga qism mavzular orqali yechiladi

QISMLAR = [
    (1, [
        (7, "Ko'phadni standart shaklga keltirish",
         [1, 2, 3, 4, 5, 6]),
        (5, "Ko'phadlarni ko'paytirish (uch hadli ko'paytuvchi)",
         [7, 8, 9, 10]),
        (8, "Ko'paytmada berilgan had koeffitsientini topish",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 57, 58, 59]),
        (11, "Ayniyatdagi koeffitsientlarni topish",
         [21, 22, 23, 24, 25, 26, 27, 28,
          29, 30, 31, 32, 33, 34, 35, 36,
          60, 61, 62, 63, 64, 69, 70, 108, 109, 110]),
        (13, "Almashtirish ($t=\\ldots$) bilan soddalashtirish",
         [76, 77, 78, 79, 80, 81, 82, 83, 84]),
    ]),
    (2, [
        (3, "Qoldiqli bo'lish",
         [96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107]),
        (4, "Bezu teoremasi bilan qoldiqni topish",
         [37, 38, 39, 40, 41, 42, 43, 44, 45, 46]),
        (8, "Berilgan qoldiq bo'yicha parametrni topish",
         [65, 66, 67, 68]),
        (9, "To'liq bo'linish sharti bilan parametrni topish",
         [47, 48, 49, 50, 51, 52, 53, 54, 55, 56,
          71, 72, 73, 74, 75]),
    ]),
    (3, [
        (9, "Butun (ratsional) ildizlarni tanlash",
         [85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95]),
    ]),
]
