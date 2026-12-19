# -*- coding: utf-8 -*-
"""IDC-1 ning 7-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "O'nli kasrlar, davriy o'nli kasrlar. Haqiqiy sonlar ustida
amallar" (reyestrda 176, bazada 68 — izohi `idc_alg_boblar.baza_topic`
da). Uch qism mavzu:

    1 — O'nli kasrlar ustida amallar; yaxlitlash
    2 — Cheksiz davriy o'nli kasrni oddiy kasrga aylantirish
    3 — Haqiqiy sonlar ustida amallar; sonning butun va kasr qismi

Kitobning bu mavzusida yaxlitlash (qism 1 ning 4, 5, 9, 10-turlari) va
butun qism [a] bilan bog'liq turlarning ko'pi UCHRAMAYDI — ular baza
taksonomiyasida qoladi, qo'llanmaga esa faqat kitobda bori kiradi.

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 176

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (6, "O'nli kasrni oddiy kasrga aylantirish", list(range(1, 16))),
        (7, "Oddiy kasrni o'nli kasrga aylantirish", list(range(16, 26))),
        (1, "O'nli kasrlarni qo'shish va ayirish", list(range(26, 36))),
        (2, "O'nli kasrlarni ko'paytirish",
         list(range(36, 41)) + list(range(46, 51))
         + list(range(56, 60))),
        (3, "O'nli kasrlarni bo'lish (bo'luvchini butunlash)",
         list(range(41, 46)) + list(range(51, 56))
         + list(range(60, 66))),
        (8, "O'nli kasrlar bilan amallar tartibi", list(range(66, 81))),
        (None, "Ko'paytmali kasrni qisqartirib hisoblash",
         list(range(81, 86))),
        (None, "Umumiy ko'paytuvchini qavsdan chiqarib hisoblash",
         list(range(86, 91))),
        (None, "Ishorasi almashinuvchi o'nli kasrlar yig'indisi",
         [118, 119, 120]),
    ]),
    (2, [
        (1, "Sof davriy kasr (bir raqamli davr) → oddiy kasr", [91]),
        (2, "Sof davriy kasr (ko'p raqamli davr) → oddiy kasr", [93]),
        (5, "Butun qismli davriy kasrni oddiy kasrga aylantirish",
         [92, 94]),
        (3, "Aralash davriy kasr → oddiy kasr", [95, 96, 97]),
        (4, "Ko'p raqamli aralash davriy kasr → oddiy kasr",
         [98, 99, 100]),
        (None, "Oddiy kasrni davriy kasr ko'rinishiga keltirish",
         list(range(101, 106)) + [123, 124]),
        (None, "Davriy kasrlarni taqqoslash", list(range(106, 111))),
        (7, "Davriy kasrlar ustida amal (oddiy kasrga o'tib)",
         [111, 112, 114, 115]),
        (6, "Maxsus holat 0,(9)=1", [113]),
        (None, "Davriy kasrning berilgan o'rindagi raqami", [121, 122]),
        (None, "Davr uzunligini bo'lishni bajarmasdan aniqlash", [125]),
    ]),
    (3, [
        (3, "Sonning kasr qismini topish {a}=a−[a]",
         [116, 117, 127, 128]),
        (None, "Davriy kasrdan kvadrat ildiz (raqamlarni topish)",
         [126]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(121, 129))
