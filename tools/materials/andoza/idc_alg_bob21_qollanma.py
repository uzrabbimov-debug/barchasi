# -*- coding: utf-8 -*-
"""IDC-1 ning 21-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Chiziqli tenglamalar" (reyestrda 187). Ikki qism mavzu:

    1 (subtopic 59) — Chiziqli tenglamani yechish; parametrli
                      chiziqli tenglama
    2 (subtopic 60) — Tenglama yechimlari soni (yagona, cheksiz,
                      yechimsiz)

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 187

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Sodda chiziqli tenglama ax+b=0",
         [1, 2, 3, 7, 8, 9, 10, 11, 12]),
        (None, "Bo'linish ko'rinishidagi sodda tenglama", [4, 5, 6]),
        (4, "Bir xil o'zgaruvchili kasrli tenglama",
         [13, 14, 29, 30, 31, 32]),
        (2, "Qavslarni ochib yechish", [15, 16, 17, 18, 19]),
        (3, "Har ikki tomonda o'zgaruvchi bo'lgan tenglama",
         [20, 21, 22, 23, 24, 25, 26, 27, 28]),
        (5, "Umumiy maxrajli kasrli tenglama",
         [33, 34, 35, 36, 37, 38, 39, 40]),
        (9, "Proporsiya orqali chiziqli tenglama",
         [41, 42, 43, 44, 51, 52, 53]),
        (10, "Ko'p qavsli taqsimotli tenglama", [45, 46]),
        (None, "Qisqa ko'paytirish formulalari bilan yechish",
         [47, 48, 49, 50]),
        (None, "Kasrni maxrajga ko'paytirib yechish", [54]),
        (None, "Aralash sonli kasrli tenglama", [55, 56]),
        (None, "Ko'p qavatli kasrli tenglama",
         [57, 58, 59, 60, 97, 98, 99, 100, 101, 102]),
        (None, "Ildizi berilgan tenglamadan parametrni topish",
         [66, 67, 68, 69, 70]),
        (6, "Parametrli tenglama ax=b (x ni a orqali)",
         [71, 72, 73, 74, 75, 119, 120]),
        (7, "Parametrni qisqartirib yechish",
         [91, 92, 93, 94, 95, 96]),
        (None, "Ayniy almashtirish bilan soddalashtirib yechish",
         [103, 104, 105]),
        (None, "Teleskoplanuvchi yig'indili tenglama",
         [106, 107, 108, 117, 118]),
        (None, "Ko'paytma ko'rinishidagi tenglama", [115, 116]),
        (None, "Ko'phadni ko'paytuvchilarga ajratib yechish", [112]),
        (None, "Cheksiz davomli kasrli tenglama", [113, 114]),
        (None, "Ifoda ma'noga ega bo'lmaydigan qiymatlar yig'indisi",
         [109, 110, 111]),
    ]),
    (2, [
        (3, "Cheksiz ko'p yechim (ayniyat)", [61, 65]),
        (2, "Yechimsiz chiziqli tenglama (yolg'on tenglik)",
         [62, 63, 64]),
        (5, "Yechimsizlik sharti (parametr)", [76, 77, 78, 79, 80]),
        (6, "Cheksiz yechim sharti (parametr)", [81, 82, 83]),
        (7, "Ayniyat sharti — koeffitsientlarni tenglash", [84, 85]),
        (4, "Yagona yechim sharti (parametr)",
         [86, 87, 88, 89, 90]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(106, 121))
