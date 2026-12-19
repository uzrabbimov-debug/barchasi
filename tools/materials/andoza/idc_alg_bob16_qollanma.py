# -*- coding: utf-8 -*-
"""IDC-1 ning 16-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Qisqa ko'paytirish formulalari (2-qism)" (reyestrda 183 —
15-mavzu bilan bir xil mavzu, uning davomi). Uch qism mavzu:

    1 (subtopic 45) — (a±b)², a²−b² (kvadratlar ayirmasi)
    2 (subtopic 46) — (a±b)³, a³±b³ (kublar yig'indisi va ayirmasi)
    3 (subtopic 47) — Maxsus ayniyatlar; shartli qiymat topish

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 183

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (9, "Kvadratlar ayirmasi bilan ifodani soddalashtirish",
         [56, 57, 58, 59, 60]),
        (None, "Ayniyatdagi darajalarni topish", [61, 62, 63]),
        (11, "a+b va ab berilganda a²+b² ni topish",
         [64, 65, 66, 69, 70, 71]),
        (None, "a²+b² va ab berilganda a+b ni topish", [89, 90]),
        (12, "Kvadratlar ayirmasini takroriy ajratish",
         [97, 98, 99, 100, 101]),
        (3, "Kvadratlar ayirmasini ko'paytuvchiga ajratish",
         [102, 103]),
        (None, "To'la kvadratni tanib, natural sonni topish",
         [112, 113]),
    ]),
    (2, [
        (1, "(a+b)³ ni yoyish (yig'indi kubi)",
         [1, 2, 4, 5, 8, 10, 12, 14, 15, 17, 18, 19, 20]),
        (2, "(a−b)³ ni yoyish (ayirma kubi)",
         [3, 6, 7, 9, 11, 13, 16]),
        (None, "* o'rniga kerakli ifodani topish",
         [21, 22, 23, 24, 25]),
        (None, "Ko'phadni kub shaklida yozish",
         [26, 27, 28, 29, 30]),
        (3, "Kublar yig'indisini ajratish a³+b³",
         list(range(31, 41))),
        (4, "Kublar ayirmasini ajratish a³−b³",
         [41, 42, 43, 44, 45]),
        (10, "(a+b)³ − (a−b)³ ayniyati", [46]),
        (9, "(a+b)³ + (a−b)³ ayniyati", [48]),
        (None, "Kub va kvadrat formulalarini birga qo'llash",
         [47, 49, 50, 51, 52, 53, 54, 55]),
        (None, "Kublar yig'indisi orqali x+y ni topish", [95, 96]),
        (None, "Darajalar yig'indisidan xⁿ ni topish", [114, 115]),
    ]),
    (3, [
        (1, "a+b va ab berilgan, a²+b² ni topish", [68, 72, 73, 106]),
        (2, "a−b va ab berilgan, a²+b² ni topish", [67, 74, 75]),
        (4, "a+1/a berilgan, a²+1/a² ni topish",
         [76, 77, 82, 83, 105]),
        (5, "a−1/a berilgan, a²+1/a² ni topish", [78, 80, 81, 104]),
        (6, "a+1/a berilgan, a³+1/a³ ni topish", [84, 86]),
        (7, "a+b va ab berilgan, a³+b³ ni topish", [107]),
        (8, "a+b+c va ab+bc+ca berilgan, a²+b²+c² ni topish",
         [91, 92]),
        (10, "a+1/a berilgan, a⁴+1/a⁴ ni topish", [79, 87, 88]),
        (None, "a−1/a berilgan, a³−1/a³ ni topish", [85]),
        (None, "a−1/a berilgan, a⁵−1/a⁵ ni topish", [111]),
        (None, "a+1/a berilgan, a⁵+1/a⁵ ni topish", [110]),
        (None, "x+y va xy orqali x⁴+y⁴ ni topish", [93, 94, 108]),
        (None, "x+y va xy orqali x⁶+y⁶ ni ifodalash", [109]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(106, 116))
