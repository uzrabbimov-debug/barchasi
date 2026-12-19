# -*- coding: utf-8 -*-
"""IDC-1 ning 4-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu bazadagi 173-mavzuga tegishli, u uch qism mavzudan iborat:

    1 — Sonning natural bo'luvchilari sonini topish formulasi
    2 — Barcha bo'luvchilar yig'indisi va ko'paytmasi
    3 — Bo'linuvchanlikning asosiy xossalari

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

# Bazadagi mavzu: 173 "Bo'linuvchanlik. Sonning natural bo'luvchilar
# soni va yig'indisi"
TOPIC = 173

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Bo'luvchilar sonini formula bilan topish",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        (None, "Umumiy bo'luvchilar sonini topish (EKUB orqali)",
         [21, 22, 23, 24, 25, 26, 27, 28, 29, 30]),
        (9, "Katta sonning bo'luvchilari soni",
         [31, 32, 33, 34, 35, 36, 37, 38, 39, 40]),
        (None, "Bo'luvchilar soni berilgan — darajani topish",
         [41, 42, 43, 44, 45]),
        (7, "Bo'luvchilar soni toq bo'lgan sonlar", [84, 85]),
        (None, "Ko'paytmasi berilgan natural sonlar juftliklari soni",
         [81, 82, 83]),
        (None, "Toq sonni 4 ga ko'paytirganda bo'luvchilar soni",
         [97]),
        (None, "O'zaro tub sonlar ko'paytmasining bo'luvchilar soni",
         [98]),
        (None, "Bo'luvchilar soni berilgan sonlarni topish",
         [99, 100]),
    ]),
    (2, [
        (1, "Barcha bo'luvchilar yig'indisi formulasi",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
    ]),
    (3, [
        (None, "Faktorialdagi tub ko'paytuvchi darajasi",
         [46, 47, 48, 49, 50, 91]),
        (None, "Oraliq ko'paytmadagi tub ko'paytuvchi darajasi",
         [51, 52, 53, 54, 55]),
        (None, "Qo'shma songa bo'linish darajasi", [90, 92, 93]),
        (None, "Ko'paytma oxiridagi nollar soni",
         [56, 57, 58, 59, 60, 86, 95, 96]),
        (None, "Oraliq ko'paytmasi oxiridagi nollar soni",
         [61, 62, 63, 64, 65]),
        (None, "Oraliqda berilgan songa bo'linadiganlar soni",
         [66, 67, 68, 69, 72, 73]),
        (None, "Oraliqda berilgan songa bo'linmaydiganlar soni",
         [70, 71, 74, 75]),
        (6, "Ham a ham b ga bo'linsa EKUK ga bo'linishi",
         [76, 77, 78, 79, 80, 87, 88]),
        (None, "Na biriga, na ikkinchisiga bo'linmaydiganlar soni",
         [89, 94]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(91, 101))
