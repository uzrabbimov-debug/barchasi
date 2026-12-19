# -*- coding: utf-8 -*-
"""IDC-1 ning 25-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Chiziqli funksiya, uning grafigi va xossalari" (reyestrda 206;
bazada topic 98, qism mavzular 101 va 102).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi (koordinata tekisligi, simmetriya va
funksiya qiymati mavzulari qism mavzu 101 dan oldingi bosqich).
"""

TOPIC = 206

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Koordinata tekisligi: nuqta koordinatasini o'qish",
         [1, 2]),
        (None, "Koordinata tekisligida nuqtani belgilash",
         [3, 4, 5, 6, 7, 8, 9, 10]),
        (None, "Nuqtaning o'q va koordinata boshiga nisbatan "
               "simmetriyasi", list(range(11, 21))),
        (None, "Funksiyaning berilgan nuqtadagi qiymati",
         [21, 22, 23, 24, 25, 26]),
        (7, "Qiymatdan argumentni topish", [27, 28, 29, 30]),
        (None, "Chiziqli funksiya grafigini yasash",
         list(range(31, 46))),
        (2, "Nuqtaning grafikka tegishliligini tekshirish",
         list(range(46, 53))),
        (6, "Ikki nuqtadan chiziqli funksiya tenglamasi",
         [53, 54, 55, 56, 57, 58, 59, 60]),
        (1, "Ikki nuqtadan burchak koeffitsientini topish", [61, 62]),
        (5, "$k$ va nuqtadan tenglama tuzish", [63, 64, 65]),
        (3, "$Ox$ va $Oy$ o'qlari bilan kesishish nuqtalari",
         [66, 67, 68, 69, 70]),
        (9, "Grafikdan $k$ va $b$ ni o'qish",
         [81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 106, 107]),
    ]),
    (2, [
        (9, "Chiziq va o'qlar hosil qilgan uchburchak yuzasi",
         [71, 72, 73, 74, 75]),
        (2, "Ikki chiziq kesishish nuqtasi",
         [76, 77, 78, 79, 80, 109]),
        (1, "Parallellik shartini aniqlash", [91, 95, 98, 100]),
        (3, "Perpendikulyarlik koeffitsientini topish",
         [92, 93, 94, 97]),
        (6, "Ustma-ust tushishni aniqlash", [96, 99]),
        (4, "Berilganga parallel chiziq tuzish", [101, 103]),
        (5, "Berilganga perpendikulyar chiziq tuzish",
         [102, 104, 105, 115]),
        (7, "Parallellikdan parametrni topish", [108, 113, 114]),
        (None, "Kesma uzunligi va nuqtadan chiziqqacha masofa",
         [110, 111, 112]),
    ]),
]
