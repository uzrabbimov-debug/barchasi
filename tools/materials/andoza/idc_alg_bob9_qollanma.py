# -*- coding: utf-8 -*-
"""IDC-1 ning 9-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Nisbat, proporsiya, qism va foiz" (reyestrda 178, bazada 70 —
izohi `idc_alg_boblar.baza_topic` da). To'rt qism mavzu:

    1 — Nisbat va proporsiya, proporsiyaning asosiy xossasi
    2 — To'g'ri va teskari proporsional bog'lanish
    3 — Foiz tushunchasi; sonning foizini va foizidan sonni topish
    4 — Foizli oshirish/kamaytirish; ketma-ket foizli o'zgarishlar

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 178

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Proporsiyaning noma'lum hadini topish",
         list(range(56, 66))),
        (3, "Sonni berilgan nisbatda ikki qismga bo'lish",
         [81, 82, 86, 87]),
        (4, "Sonni uch qismli nisbatda bo'lish", [83, 85, 88, 89, 90]),
        (None, "Sonni to'rt qismli nisbatda bo'lish", [84]),
        (7, "Ikki nisbatni umumiy had orqali birlashtirish",
         [111, 112]),
        (None, "Nisbati berilgan proporsiyaning hadlarini topish",
         [113, 114]),
    ]),
    (2, [
        (1, "To'g'ri proporsional bog'lanish (oddiy uch qoida)",
         [71, 72, 73, 74, 75, 77]),
        (2, "Teskari proporsional bog'lanish (uch qoida)",
         [76, 78, 80]),
        (7, "Tezlik va vaqtning teskari bog'lanishi", [79]),
        (8, "Murakkab uch qoida (ikki omilli)", [115, 116]),
        (9, "Bog'lanish turini aniqlash (to'g'ri/teskari)",
         [119, 120]),
        (None, "Masshtab bo'yicha masofani hisoblash",
         list(range(66, 71))),
    ]),
    (3, [
        (None, "Sonning berilgan qismini topish", list(range(1, 9))),
        (None, "Qismi berilgan sonni topish", list(range(9, 16))),
        (1, "Sonning foizini topish", list(range(16, 23))),
        (2, "Foizidan butun sonni topish", list(range(23, 31))),
        (None, "Bajarilmay qolgan qismni topish", [31, 37, 107, 108]),
        (None, "Qism qatnashgan matnli masala",
         [32, 33, 34, 35, 36, 38, 39, 40]),
        (6, "So'zli masala: qismning foizi", [41, 43]),
        (3, "Bir son ikkinchisining necha foizi",
         [44, 45, 46, 50, 51]),
        (8, "Bir son ikkinchisidan necha foiz ko'p/kam",
         [52, 53, 54, 55]),
        (None, "Qismlar yig'indisini berilgan foizga tenglashtirish",
         list(range(91, 96))),
        (7, "Foizli qismlar yig'indisini hisoblash",
         list(range(96, 101))),
        (None, "Qolgan qism orqali butun yo'lni topish", [109, 110]),
    ]),
    (4, [
        (2, "Sonni foizga kamaytirish", [42]),
        (5, "Oshirishdan keyin dastlabki sonni topish", [47, 49]),
        (6, "Kamaytirishdan keyin dastlabki sonni topish", [48]),
        (7, "Ketma-ket o'zgarishning natijaviy foizini topish",
         list(range(101, 107))),
        (None, "Dastlabki narxni tiklash uchun kerakli foiz",
         [117, 118]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(111, 121))
