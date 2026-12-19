# -*- coding: utf-8 -*-
"""IDC-1 ning 14-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ko'phadlar va ular ustida amallar" (reyestrda 182). Uch qism
mavzu:

    1 (subtopic 42) — Ko'phadlarni qo'shish, ayirish, ko'paytirish
    2 (subtopic 43) — Ko'phadni ko'phadga bo'lish; Bezu va Gorner
    3 (subtopic 44) — Ko'phad ildizlari; ildiz va koeffitsientlar

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 182

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Ko'phadlarni qo'shish", list(range(1, 11))),
        (2, "Ko'phadlarni ayirish (qavs oldida minus)",
         list(range(11, 16))),
        (3, "Bir hadni ko'phadga ko'paytirish",
         list(range(16, 39))),
        (4, "Ikki hadli ko'phadlarni ko'paytirish",
         [39, 49, 50, 51, 52, 53]),
        (5, "Ko'phadlarni ko'paytirish (uch hadli ko'paytuvchi)",
         list(range(40, 49))),
        (None, "Ayniyatdagi koeffitsientlarni topish", list(range(81, 91))),
        (10, "Ko'phadlar yig'indi/ayirmasini soddalashtirish",
         [101, 102]),
        (None, "O'nlik xona birliklari bilan ifoda tuzish",
         list(range(91, 101))),
        (None, "Almashtirish (t = ...) bilan soddalashtirish",
         list(range(106, 111))),
        (None, "Matnli masala bo'yicha ifoda tuzish", [125]),
    ]),
    (2, [
        (1, "Ko'phadni bir hadga bo'lish", list(range(54, 61))),
        (2, "Ko'phadni ko'phadga burchak usulida bo'lish",
         list(range(71, 81))),
        (None, "Asosi 2 bo'lgan daraja shaklida yozish",
         list(range(61, 71))),
    ]),
    (3, [
        (None, "Shart tenglamasi bilan darajani pasaytirish",
         [114, 115, 121, 122, 123]),
        (3, "Viyet teoremasi (yig'indi va ko'paytma)",
         [103, 104, 105, 124]),
        (5, "Ildizlarning simmetrik ifodasi x1²+x2²", [111, 112, 113]),
        (None, "Simmetrik ifodalarni ayniy almashtirish",
         list(range(116, 121))),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(116, 126))
