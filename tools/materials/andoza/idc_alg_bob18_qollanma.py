# -*- coding: utf-8 -*-
"""IDC-1 ning 18-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ko'paytuvchilarga ajratish (2-qism)" (reyestrda 184 —
17-mavzuning davomi). Uch qism mavzu:

    1 (subtopic 48) — Umumiy ko'paytuvchini chiqarish; guruhlash
    2 (subtopic 49) — Qisqa ko'paytirish formulalari bilan ajratish
    3 (subtopic 50) — Kvadrat uchhadni ajratish (ax²+bx+c)

18--31-masalalar RO'YXATDA YO'Q: ularning sharti kitobning skanga
tushmagan 203-betida qolgan (`idc_alg_bob18_asl.py` ga qarang).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 184

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Umumiy bir hadli ko'paytuvchini qavsdan chiqarish",
         [61, 62, 63, 64, 72, 73, 74, 75]),
        (3, "Umumiy ikki hadli ko'paytuvchini chiqarish",
         [65, 66, 81, 82, 85]),
        (9, "Guruhlashdan so'ng formuladan foydalanish",
         [67, 68, 69, 70, 71, 76, 77, 83, 84]),
        (None, "Ajratish orqali son qiymatini hisoblash",
         [111, 112]),
    ]),
    (2, [
        (1, "Kvadratlar ayirmasi", [1, 2, 3, 4, 5]),
        (2, "Koeffitsiyentli kvadratlar ayirmasi",
         [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
        (8, "Ifoda kvadratini guruhlab ayirish (a²−(b+c)²)",
         [16, 17, 51, 52, 53, 54, 55]),
        (7, "Yig'indi/ayirma kubi formulasi bilan ajratish",
         [32, 33, 34, 35]),
        (None, "Kublar yig'indisi va ayirmasini ajratish",
         list(range(36, 51))),
        (9, "To'la kvadratga to'ldirib ajratish (x⁴+4 tipi)",
         [56, 57, 58, 59]),
        (5, "Ikki o'zgaruvchili kvadratlar ayirmasi", [60]),
        (6, "Takroriy kvadratlar ayirmasi (a⁴−b⁴)", [78, 79, 80]),
        (None, "a³+b³+c³ ayniyati (a+b+c=0 holi)",
         [86, 87, 88, 89, 90, 91, 92, 93]),
        (None, "Formulalar bilan tez sonli hisoblash",
         list(range(94, 111))),
    ]),
    (3, [
        (7, "Bikvadrat trinomni ajratish (x⁴+px²+q)", [123]),
        (None, "Simmetrik ko'phadlarni ajratish",
         [113, 118, 119, 122, 126]),
        (None, "Butun ildizni tanlab ajratish",
         [114, 115, 116, 117, 121]),
        (None, "Almashtirish bilan ajratish",
         [120, 124, 125, 127, 128]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(113, 129))

# Sharti skanga tushmagan masalalar (kitobning 203-beti) —
# qo'llanmaga kiritilmaydi.
YOQ = set(range(18, 32))
