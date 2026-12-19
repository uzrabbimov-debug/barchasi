# -*- coding: utf-8 -*-
"""IDC-2 ning 10-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Irratsional tengsizliklar" (bazada topic 93, qism mavzu 92).
`TOPIC = 201` --- nazariya faylidagi eski raqam
(`materials/qoidalar/topic-201-qism-1.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI; quyidagilar
mavjud eng yaqin node ustiga qo'yildi va `TEMPORARY_MAPPING`
deb belgilandi:

  * 1, 2, 20, 21, 83 --- TOQ ko'rsatkichli ildiz (3, 5, 7).
    Bazadagi to'qqizta usul ham KVADRAT ildiz uchun yozilgan.
    Canonical node YO'Q.
  * 56--64 --- yangi o'zgaruvchi kiritish (t=ildiz-x, t=4-ildiz-x)
    bilan kvadrat tengsizlikka keltirish. Canonical node YO'Q
    (tenglamalar tomonida bor: topic 85 / qism 75 / usul 2).
  * 99, 100 --- IKKI o'zgaruvchili (x, y) tengsizlik. Canonical
    node YO'Q.
  * 101--105 --- "Iqtidorli o'quvchilar uchun" bo'limi; ichma-ich
    ildiz va murakkab kasr. Canonical node YO'Q.
"""

TOPIC = 201   # nazariya faylidagi eski raqam; baza topic 93

IQTIDORLI = set(range(101, 106))

VAQTINCHA = ((1, 2, 20, 21, 83) + tuple(range(56, 65))
             + (99, 100) + tuple(range(101, 106)))

QISMLAR = [
    (1, [
        (1, "ildiz-f(x) kichik g(x): sistemaga keltirish", [68, 69]),
        (2, "ildiz-f(x) katta g(x): ikki holatga ajratish",
         [20, 65, 66, 67, 71, 72, 73, 101, 103]),   # 20,101,103 TEMP
        (3, "ildiz-f(x) kichik ildiz-g(x) ko'rinishi",
         [33, 34, 35, 36, 37, 38, 39, 40, 41, 42,
          80, 81, 82, 83, 92, 93, 94, 95, 96, 97, 98]),  # 83 TEMP
        (4, "ildiz-f(x) katta-teng a (a musbat konstanta)",
         [5, 6, 15, 16, 17, 22, 57, 58, 60, 62]),   # 57-62 TEMP
        (5, "ildiz-f(x) kichik-teng a (a manfiy emas konstanta)",
         [4, 9, 13, 14, 18, 19, 21, 59, 61, 63]),   # 21,59-63 TEMP
        (6, "Ildiz ostidagi ifoda ODZ sini topish",
         [1, 2, 10, 23, 24, 26,
          74, 75, 76, 77, 78, 79, 89, 90, 91]),     # 1,2 TEMP
        (7, "ildiz-f(x) katta a, a manfiy (ODZ da doim to'g'ri)",
         [7, 8]),
        (8, "ildiz-f(x) kichik a, a musbat emas (yechim yo'q)", [3, 11, 12]),
        (9, "ildiz-(x kvadrat minus k) kichik a (murakkab ODZ)",
         [25, 27, 28, 29, 30, 31, 32,
          43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55,
          56, 64, 70, 84, 85, 86, 87, 88, 99, 100,
          102, 104, 105]),                          # bir qismi TEMP
    ]),
]
