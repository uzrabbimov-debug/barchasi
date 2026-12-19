# -*- coding: utf-8 -*-
"""IDC-1 ning 13-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "O'lchov birliklar, birhadlar va algebraik ifodalar"
(reyestrda 181, bazada 73). Uch qism mavzu:

    1 — Birhad, koeffitsient va birhad darajasi; standart shakl
    2 — O'lchov birliklari va ular ustida amallar
    3 — Algebraik ifoda qiymatini hisoblash

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 181

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Shart bo'yicha algebraik ifoda tuzish",
         list(range(46, 56))),
        (None, "Qavslarni ochish (ishoralar qoidasi)",
         list(range(56, 66))),
        (4, "Birhadlarni ko'paytirish", [66, 67, 68, 69]),
        (5, "Birhadni darajaga ko'tarish", [70, 76]),
        (7, "Birhadlarni bo'lish", [71, 72, 73, 74, 75]),
        (1, "Birhadni standart shaklga keltirish", [77, 78, 79, 80]),
        (None, "Shakl perimetrini harflar bilan ifodalash",
         [86, 87, 88, 89, 90, 109, 110]),
        (None, "Matnli masala bo'yicha ifoda tuzish",
         list(range(91, 101))),
        (None, "Formuladan noma'lum kattalikni ifodalash",
         list(range(101, 109))),
    ]),
    (2, [
        (1, "Uzunlik birliklarini o'tkazish", list(range(1, 9))),
        (2, "Yuza birliklarini o'tkazish", list(range(9, 19))),
        (3, "Hajm va sig'im birliklarini o'tkazish",
         list(range(19, 26))),
        (4, "Massa birliklarini o'tkazish", list(range(26, 33))),
        (5, "Vaqt birliklarini o'tkazish", list(range(33, 41))),
    ]),
    (3, [
        (2, "Ikki o'zgaruvchili ifoda qiymatini hisoblash", [41, 42]),
        (3, "Manfiy qiymatlar bilan hisoblash", [43]),
        (8, "Formula bo'yicha qiymat hisoblash (amaliy)", [44, 45]),
        (5, "Avval soddalashtirib, keyin qiymat qo'yish",
         list(range(81, 86))),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(101, 111))
