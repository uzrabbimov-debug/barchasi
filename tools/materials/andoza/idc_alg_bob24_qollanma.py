# -*- coding: utf-8 -*-
"""IDC-1 ning 24-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Chiziqli tengsizlik va tengsizliklar sistemasi" (reyestrda 198;
bazada topic 90, qism mavzular 86 va 87).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`.

94, 95, 99--103-masalalar bu yerda YO'Q: kitobning 293-beti skanda
o'chib ketgan, shart o'qilmadi (SOURCE_UNCLEAR) va to'qilmaydi.
"""

TOPIC = 198

# Skanda O'CHIB KETGAN 293-bet tufayli SHARTI yo'q masalalar
# (shart to'qilmaydi -- qo'llanmaga kirmaydi).
YOQ = (94, 95, 99, 100, 101, 102, 103)

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Sodda chiziqli tengsizlik (musbat koeffitsient)",
         [1, 2, 5, 6]),
        (2, "Manfiy koeffitsientda belgi almashishi",
         [3, 4, 7, 8, 9, 10, 11, 12]),
        (3, "Qavslarni ochib yechish",
         [13, 14, 15, 16, 17, 18, 19, 20, 29, 30]),
        (4, "Kasrli chiziqli tengsizlik (maxrajni yo'qotish)",
         [21, 22, 23, 24, 25, 26, 27, 28]),
        (5, "Qo'sh (ikki tomonlama) chiziqli tengsizlik",
         [46, 47, 48, 49, 50, 51, 52, 53, 54, 55]),
        (8, "Eng katta/eng kichik butun yechimni topish",
         [56, 57, 58, 59, 61, 63, 66, 67, 69, 74, 75]),
        (9, "Matnli masaladan chiziqli tengsizlik tuzish",
         [76, 77, 78, 79, 80, 81]),
    ]),
    (2, [
        (1, "Ikki chiziqli tengsizlik sistemasi (kesishma)",
         [31, 32, 33, 34, 35, 36, 37, 38, 40, 41, 43, 45]),
        (4, "Yechimi bo'sh sistema (kesishmaydi)", [39, 44]),
        (7, "Kasrli koeffitsientli sistema", [42]),
        (3, "Natural yechimlarni topish", [60, 62, 64, 65, 68]),
        (6, "Butun yechimlar yig'indisini topish", [70, 71, 72, 73]),
        (9, "Matnli masaladan sistema tuzish",
         [82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93]),
        (None, "Iqtidorli o'quvchilar uchun (qo'shimcha tengsizliklar)",
         [96, 97, 98, 104, 105, 106]),
    ]),
]
