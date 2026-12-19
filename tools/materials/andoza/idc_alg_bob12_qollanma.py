# -*- coding: utf-8 -*-
"""IDC-1 ning 12-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Kitobning 12-mavzusi ("2-qism") ham bazadagi 179 (bazada 71)
"Daraja va uning xossalari, darajali ifodalar" mavzusiga tegishli:
u standart ko'rinish (qism 2) va darajali ifodalarni hisoblash
(qism 3) ni qoplaydi. Shu sababli 11- va 12-mavzular BIR XIL
topic raqamiga tayanadi -- nazariya ham o'sha
`materials/qoidalar/topic-179-qism-*.tex` dan olinadi.

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 179

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Daraja tengligidan ko'rsatkichni topish",
         list(range(1, 16))),
        (None, "Bir xil ko'rsatkichli darajalar nisbati",
         list(range(16, 21))),
    ]),
    (2, [
        (None, "Sonni xona birliklari yig'indisiga yoyish",
         list(range(21, 26))),
        (3, "Standart ko'rinishdan oddiy songa qaytarish",
         list(range(26, 31))),
        (1, "Katta sonni standart ko'rinishga keltirish",
         [31, 32, 33, 36]),
        (2, "Kichik (kasr) sonni standart ko'rinishga keltirish",
         [34, 35, 37]),
        (7, "Ko'paytirish natijasini normallashtirish (mantissa ≥ 10)",
         [38, 39, 40]),
        (4, "Standart ko'rinishdagi sonlarni ko'paytirish",
         list(range(41, 46))),
        (6, "Standart ko'rinishdagi sonlarni qo'shish (bir xil daraja)",
         [103, 104, 105]),
    ]),
    (3, [
        (None, "Sonning natural bo'luvchilari sonini topish",
         list(range(46, 56))),
        (None, "Sonning xonalari soni va raqamlari yig'indisi",
         list(range(56, 66))),
        (2, "Bir xil asosga keltirib hisoblash",
         list(range(66, 81)) + [99, 100, 101, 102]),
        (9, "O'zgaruvchi ko'rsatkichli ifodani soddalashtirish",
         [81, 82, 83, 84, 85, 92, 93, 94, 97, 98]),
        (1, "Aralash sonli darajali ifodani hisoblash",
         [86, 87, 88, 89, 90, 91, 95, 96]),
        (None, "Ikki daraja tenglamasidan noma'lumni topish",
         list(range(106, 111))),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(106, 111))
