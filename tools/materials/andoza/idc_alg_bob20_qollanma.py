# -*- coding: utf-8 -*-
"""IDC-1 ning 20-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Algebraik kasrlar (2-qism)" (reyestrda 185 — 19-mavzuning
davomi). Uch qism mavzu:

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
        (None, "Manfiy darajali ifodani qisqartirish",
         [31, 32, 33, 37, 38, 39, 40]),
        (None, "Teskari daraja bilan berilgan kasrni qisqartirish",
         [28, 29, 30, 34, 35, 36]),
    ]),
    (2, [
        (5, "Kasrlarni bo'lish", [1, 2, 3, 6, 9, 10]),
        (4, "Kasrlarni ko'paytirish", [4, 5, 7, 8, 11, 12, 16]),
        (6, "Ko'paytirishda ajratib qisqartirish", [17, 18, 19, 20]),
        (9, "Bo'lishda ajratib qisqartirish", [21, 22, 23, 24, 25]),
        (10, "Ikki kasr ayirmasini soddalashtirish", [26, 27]),
    ]),
    (3, [
        (1, "Ko'p qavatli (kompleks) kasrni soddalashtirish",
         [13, 14, 15, 44]),
        (5, "Umumiy maxrajga keltirib qisqartirish", [41, 42, 43]),
        (11, "Sonli ifodani formulalar bilan hisoblash",
         [45, 46, 47, 48]),
        (13, "Berilgan qiymatda kasr qiymatini topish",
         [49, 50, 51, 52, 55, 56, 73, 74]),
        (None, "Shartli ayniyat orqali qiymat topish",
         [53, 54, 57, 58, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85]),
        (None, "Kasr qisqarish sharti (parametrni topish)",
         [59, 60, 61, 62]),
        (None, "Teleskoplanuvchi yig'indini hisoblash",
         list(range(63, 73))),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(73, 86))
