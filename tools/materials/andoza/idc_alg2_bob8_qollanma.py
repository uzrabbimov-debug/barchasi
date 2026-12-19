# -*- coding: utf-8 -*-
"""IDC-2 ning 8-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ratsional ko'rsatkichli daraja va uning xossalari"
(bazada topic 72, qism mavzular 36--38).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). 21--30 va 129--130 (12 ta) ---
ildizli ifodaning ANIQLANISH SOHASI (ODZ). Canonical joyi:
topic 85 / qism mavzu 74 / usul 5 "ODZ (aniqlik sohasi) ni topish".
Yangi node YARATILMADI; ular mavjud eng yaqin node ustiga
qo'yildi va manifestda `TEMPORARY_MAPPING` deb belgilandi.
"""

TOPIC = 180   # eski raqam; baza topic 72 ga qism mavzudan yechiladi

VAQTINCHA = tuple(range(21, 31)) + (129, 130)

QISMLAR = [
    (1, [
        (1, "Ratsional darajani ildiz ko'rinishida yozish",
         [6, 7, 8, 9, 10]),
        (2, "Ildizni ratsional daraja ko'rinishida yozish",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
        (3, "Ratsional darajani aniq hisoblash",
         [41, 42, 43, 44, 45]),
        (4, "Manfiy kasr ko'rsatkichli darajani hisoblash", [56]),
        (5, "1/2 ko'rsatkich — kvadrat ildiz",
         [21, 22, 23, 24, 25, 26, 27, 28, 29, 30,   # TEMPORARY
          129, 130]),
        (9, "Asosni tub darajaga keltirib hisoblash",
         [46, 47, 48, 49, 50]),
    ]),
    (2, [
        (1, "Bir xil ko'rsatkichli ildizlar ko'paytmasi",
         [66, 67, 68, 69, 70, 71, 72, 73, 74, 75,
          76, 77, 78, 79, 80]),
        (2, "Bir xil ko'rsatkichli ildizlar bo'linmasi",
         [61, 62, 63, 64, 65]),
        (3, "Ildizdan ildiz (ildizlarni birlashtirish)", [53, 54]),
        (4, "Turli ko'rsatkichli ildizlarni daraja orqali "
            "ko'paytirish", [51, 57, 58, 59, 60]),
        (5, "Ildiz ostidan ko'paytuvchini chiqarish", [52, 55]),
        (8, "Ildiz va modul: ildiz-n(a^n)",
         [31, 32, 33, 34, 35, 36, 37, 38, 39, 40]),
        (9, "Maxrajni irratsionallikdan qutqarish",
         [91, 92, 93, 94, 95, 96, 97, 98, 99, 100]),
        (10, "Ildizni daraja orqali qisqartirish",
         [118, 119, 120, 121, 122, 123]),
        (11, "Turli ildizlarni umumiy ko'rsatkichga keltirib "
             "taqqoslash",
         [81, 82, 83, 84, 85, 86, 87, 88, 89, 90]),
    ]),
    (3, [
        (3, "Ratsional darajani ratsional darajaga ko'tarish",
         [1, 2, 3, 4, 5]),
        (7, "Sonli ratsional darajalarni bo'lib hisoblash",
         [116, 117]),
        (8, "Qavs ochish: ratsional darajali ko'paytuvchi",
         [124, 125]),
        (9, "Yig'indi kvadrati (ratsional darajalar bilan)",
         [126, 127, 128]),
        (10, "Ayirma va yig'indi ko'paytmasi (ratsional darajalar)",
         [101, 102, 103, 104, 105, 106, 107, 108, 109, 110,
          111, 112, 113, 114, 115]),
    ]),
]
