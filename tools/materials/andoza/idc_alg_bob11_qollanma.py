# -*- coding: utf-8 -*-
"""IDC-1 ning 11-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Daraja va uning xossalari, darajali ifodalar" (reyestrda 179,
bazada 71). Uch qism mavzu:

    1 — Butun (musbat/manfiy) ko'rsatkichli daraja va xossalari
    2 — Sonning standart ko'rinishi   (kitobning bu qismida masala YO'Q)
    3 — Darajali ifodalarni soddalashtirish va hisoblash

Standart ko'rinish (qism 2) kitobning 11-mavzusida umuman
uchramaydi, shuning uchun bu yerda faqat 1- va 3-qismlar bor.

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 179

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Ko'paytmani daraja ko'rinishida yozish",
         list(range(1, 11))),
        (8, "Manfiy asosli darajaning ishorasi (juft/toq ko'rsatkich)",
         [16, 17, 18, 19, 20, 64, 65]),
        (6, "Manfiy ko'rsatkichli daraja ta'rifi",
         [21, 22, 23, 24, 25, 26]),
        (9, "Kasr asosli manfiy daraja (teskarisiga o'tish)",
         [29, 30, 52, 53, 54]),
        (1, "Bir asosli darajalarni ko'paytirish", [31, 32]),
        (2, "Bir asosli darajalarni bo'lish", [33, 34]),
        (3, "Darajani darajaga ko'tarish", [35, 36]),
        (4, "Ko'paytmani darajaga ko'tarish", [37, 38]),
        (5, "Bo'linmani (kasrni) darajaga ko'tarish", [39, 40]),
        (7, "Nol ko'rsatkichli daraja", [56, 62]),
        (10, "Bir nechta xossani birga qo'llash", list(range(41, 51))),
    ]),
    (3, [
        (1, "Aralash sonli darajali ifodani hisoblash",
         [11, 12, 13, 14, 15, 27, 28, 51, 55]),
        (2, "Bir xil asosga keltirib hisoblash",
         list(range(66, 76)) + list(range(86, 91))),
        (5, "Qavsli birhadni darajaga ko'tarib soddalashtirish",
         list(range(76, 86))),
        (6, "Umumiy ko'paytuvchini chiqarib hisoblash",
         [91, 92, 107, 108, 109, 110]),
        (8, "Umumiy asosga keltirib hisoblash (manfiy daraja)",
         [57, 58, 59, 60, 61, 63, 103, 104, 105, 106]),
        (None, "Kasr asosli darajali ifodani hisoblash",
         list(range(93, 103))),
        (None, "Daraja tenglamasi va sonning xonalar soni",
         list(range(111, 116))),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(111, 116))
