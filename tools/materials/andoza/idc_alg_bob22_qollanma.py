# -*- coding: utf-8 -*-
"""IDC-1 ning 22-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Chiziqli tenglamalar sistemasi" (reyestrda 188). Ikki qism
mavzu:

    1 (subtopic 61) — O'rniga qo'yish, qo'shish (algebraik) usullari
    2 (subtopic 62) — Sistema yechimlari soni; parametrli sistemalar

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 188

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "O'rniga qo'yish usuli", list(range(1, 15))),
        (2, "Qo'shish usuli (o'zgaruvchini yo'qotish)",
         list(range(15, 22)) + [26, 27, 28]),
        (3, "Bitta tenglamani ko'paytirib qo'shish", [22, 23]),
        (4, "Ikkala tenglamani ko'paytirib qo'shish", [24, 25]),
        (5, "Kasrli koeffitsientli sistemani butunlashtirish",
         list(range(29, 36))),
        (None, "Kvadratlar ayirmasidan foydalanib yechish",
         list(range(36, 41))),
        (8, "Uch noma'lumli chiziqli sistema",
         list(range(41, 46)) + [85, 86, 97, 98]),
        (None, "Berilgan yechim bo'yicha koeffitsiyentlarni topish",
         list(range(46, 51))),
        (None, "Ayniyatdan noaniq koeffitsiyentlarni topish",
         list(range(51, 66))),
        (None, "Yangi o'zgaruvchi kiritib yechish ($1/x$, $1/y$)",
         list(range(81, 85))),
        (None, "Ko'paytma ko'rinishidagi sistema",
         [87, 88, 89, 90]),
        (None, "Kvadratga to'ldirib modul qiymatini topish", [91, 92]),
        (None, "Kvadratlar yig'indisi nolga teng bo'lgan hol", [93, 94]),
        (None, "Teskari qiymatlarga o'tib yechish", [95, 96]),
        (None, "Nisbat orqali berilgan sistema", [99, 100]),
        (None, "Tenglamani butun sonlarda yechish", [101, 102]),
    ]),
    (2, [
        (1, "Koeffitsientlar nisbati bo'yicha yechim soni",
         list(range(66, 71))),
        (4, "Yechimsizlik sharti (parametr)", list(range(71, 76))),
        (5, "Cheksiz yechim sharti (parametr)", list(range(76, 81))),
    ]),
]
