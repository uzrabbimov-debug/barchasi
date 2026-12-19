# -*- coding: utf-8 -*-
"""IDC-1 ning 15-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Qisqa ko'paytirish formulalari (1-qism)" (reyestrda 183). Uch
qism mavzudan ikkitasi ishlatiladi — kitobning bu qismida kub
formulalari (2-qism mavzu) uchramaydi:

    1 (subtopic 45) — (a±b)², a²−b² (kvadratlar ayirmasi)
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
         list(range(1, 24))),
        (12, "Kvadratlar ayirmasini takroriy ajratish", [24, 25]),
        (4, "Kvadratlar ayirmasi bilan tez sonli hisoblash",
         [26, 27, 28, 29, 30, 122, 123]),
        (1, "Yig'indi kvadrati formulasi",
         [31, 33, 36, 38, 40, 41, 44, 45, 46, 49, 52]),
        (2, "Ayirma kvadrati formulasi",
         [32, 34, 35, 37, 39, 42, 43, 47, 48, 50, 51]),
        (5, "Yig'indi kvadrati bilan tez sonli hisoblash",
         [53, 55, 57, 60]),
        (6, "Ayirma kvadrati bilan tez sonli hisoblash",
         [54, 56, 58, 59]),
        (None, "Uch hadli ifoda kvadratini yoyish",
         list(range(61, 71))),
        (10, "Yig'indi va ayirma kvadratlari yig'indisi",
         list(range(71, 81))),
        (None, "Ayniyatdan musbat koeffitsientlarni topish",
         list(range(81, 91))),
        (7, "To'la kvadratni yig'ish (ko'paytuvchiga ajratish)",
         list(range(91, 100))),
        (None, "Darajali ifodani kvadrat shaklida yozish",
         list(range(100, 106))),
        (None, "To'la kvadratni ajratib yozish",
         list(range(106, 111))),
        (None, "To'la kvadrat orqali eng kichik qiymatni topish",
         list(range(111, 119))),
        (3, "Kvadratlar ayirmasini ko'paytuvchiga ajratish",
         [125, 126, 127, 128]),
        (None, "Kasr ifodaning butun qiymatlarini topish",
         [129, 130]),
        (None, "Bo'linuvchanlikni kvadratlar ayirmasi bilan isbotlash",
         [133, 134]),
    ]),
    (3, [
        (1, "a+b va ab berilgan, a²+b² ni topish", [119]),
        (8, "a+b+c va ab+bc+ca berilgan, a²+b²+c² ni topish",
         [120, 124]),
        (4, "a+1/a berilgan, a²+1/a² ni topish", [131]),
        (6, "a+1/a berilgan, a³+1/a³ ni topish", [132]),
        (None, "To'la kvadrat sharti bo'yicha qiymat hisoblash", [121]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(131, 135))
