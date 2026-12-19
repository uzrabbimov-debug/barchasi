# -*- coding: utf-8 -*-
"""IDC-1 ning 17-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ko'paytuvchilarga ajratish (1-qism)" (reyestrda 184). Uch qism
mavzu:

    1 (subtopic 48) — Umumiy ko'paytuvchini chiqarish; guruhlash
    2 (subtopic 49) — Qisqa ko'paytirish formulalari bilan ajratish
    3 (subtopic 50) — Kvadrat uchhadni ajratish (ax²+bx+c)

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 184

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Umumiy bir hadli ko'paytuvchini qavsdan chiqarish",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14]),
        (2, "O'zgaruvchi darajasini qavsdan chiqarish", [11]),
        (8, "Sonli EKUB va harfiy umumiy ko'paytuvchi", [15]),
        (3, "Umumiy ikki hadli ko'paytuvchini chiqarish",
         [16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 31, 32,
          35, 36, 37, 38, 39]),
        (5, "Guruhlashda ishora almashishi",
         [26, 28, 29, 30, 33, 34]),
        (6, "Guruhlashda birni umumiy ko'paytuvchi qilib olish",
         [40]),
        (4, "Guruhlash usuli (2+2 had)",
         [46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58,
          60, 61]),
        (9, "Guruhlashdan so'ng formuladan foydalanish",
         [62, 63, 70]),
        (None, "Ko'p hadli guruhlash (3+3 va undan ortiq)",
         [59, 64, 65, 66, 67, 68, 69]),
        (None, "Umumiy ko'paytuvchi bilan tez hisoblash",
         [41, 42, 43, 44, 45, 76, 77, 78, 79, 80]),
        (None, "Ajratish orqali shartli qiymatni topish",
         [71, 72, 73, 74, 75]),
        (None, "Bo'linuvchanlikni ajratib isbotlash",
         [101, 102, 103, 104, 105]),
        (None, "(a+p)(b+q) ko'rinishiga keltirib natural yechim "
                "topish", [106, 107, 108]),
    ]),
    (2, [
        (8, "Ifoda kvadratini guruhlab ayirish (a²−(b+c)²)", [115]),
        (None, "Simmetrik ifodani ko'paytuvchilarga ajratish",
         [109, 110, 111]),
    ]),
    (3, [
        (1, "Keltirilgan trinomni Viyet bilan ajratish (x²+bx+c)",
         [81, 82, 83, 84, 86, 87]),
        (2, "Ishoralari aralash keltirilgan trinom",
         [85, 88, 89, 90]),
        (8, "Bir jinsli ikki o'zgaruvchili trinom",
         [91, 92, 93, 94, 95, 99, 100, 114]),
        (3, "O'rta hadni ajratish usuli (ax²+bx+c)", [96, 97, 98]),
        (7, "Bikvadrat trinomni ajratish (x⁴+px²+q)", [112, 113]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(108, 116))
