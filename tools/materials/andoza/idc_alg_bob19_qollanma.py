# -*- coding: utf-8 -*-
"""IDC-1 ning 19-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Algebraik kasrlar (1-qism)" (reyestrda 185). Uch qism mavzu:

    1 (subtopic 51) — Algebraik kasrni qisqartirish; umumiy maxraj
    2 (subtopic 52) — Algebraik kasrlar ustida amallar
    3 (subtopic 53) — Murakkab ratsional ifodalarni soddalashtirish

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 185

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Bir hadli umumiy ko'paytuvchi bilan qisqartirish",
         [1, 2, 3, 4, 5, 6]),
        (None, "Qavsdan chiqarib qisqartirish", [7, 8, 9, 10]),
        (2, "Kvadratlar ayirmasi bilan qisqartirish",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]),
        (3, "To'la kvadrat bilan qisqartirish",
         [22, 23, 24, 25, 26, 27, 28, 29]),
        (None, "Ikki bosqichli kvadratlar ayirmasi (a⁴−b⁴)",
         [30, 31, 32, 33, 34]),
        (6, "Kublar formulasi bilan qisqartirish",
         [35, 36, 37, 38, 40]),
        (9, "Umumiy ko'paytuvchi va formulani birga qo'llash", [39]),
        (None, "Guruhlab ko'paytuvchilarga ajratib qisqartirish",
         [70, 71, 72, 73, 74, 83, 84, 85]),
    ]),
    (2, [
        (4, "Kasrlarni ko'paytirish", [41, 44, 45, 46, 47, 48]),
        (5, "Kasrlarni bo'lish", [42, 43, 49, 50]),
        (10, "Ikki kasr ayirmasini soddalashtirish", [51, 53]),
        (None, "Formulalar bilan qisqartirib qo'shish", [52, 68, 69]),
        (2, "Har xil maxrajli kasrlarni qo'shish",
         [54, 56, 59, 60, 61, 62, 63, 64]),
        (3, "Har xil maxrajli kasrlarni ayirish", [55, 57, 58]),
        (None, "Uch kasrli ifodani soddalashtirish", [65, 67]),
        (8, "Ajraladigan maxrajli kasrlarni ayirish", [66]),
        (9, "Bo'lishda ajratib qisqartirish", [81, 82]),
    ]),
    (3, [
        (7, "Surat va maxrajni ajratib to'la qisqartirish",
         [75, 76, 77, 78, 79, 80]),
        (None, "Sonli ifodani formulalar bilan hisoblash",
         list(range(86, 95))),
        (None, "Kasr butun bo'lishi sharti (bo'luvchini tanlash)",
         [95, 96, 97, 98, 99, 100, 103, 104, 105, 106]),
        (None, "Berilgan qiymatda kasr qiymatini topish",
         [101, 102, 107, 108]),
        (None, "Simmetrik ifodalarni soddalashtirish", [109, 110]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(103, 111))
