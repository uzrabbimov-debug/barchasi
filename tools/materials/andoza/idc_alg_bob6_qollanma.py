# -*- coding: utf-8 -*-
"""IDC-1 ning 6-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Oddiy kasrlar va ular ustida amallar" (reyestrda 175, bazada
67 — izohi `idc_alg_boblar.baza_topic` da). Uch qism mavzu:

    1 — Oddiy kasr, qisqartirish, umumiy maxrajga keltirish
    2 — Kasrlarni qo'shish, ayirish, ko'paytirish, bo'lish
    3 — Aralash sonlar; ko'p qavatli (murakkab) kasrlar

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 175

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Kasrni EKUB orqali qisqartirish", list(range(1, 16))),
        (4, "Kasrlarni umumiy maxrajga keltirish (EKUK)",
         list(range(36, 46))),
        (5, "Kasrlarni krest-nakrest taqqoslash", list(range(46, 51))),
        (7, "Kasrlarni o'sish tartibida joylashtirish",
         list(range(51, 61)) + [146, 147]),
        (None, "Berilgan maxrajli kasrlar soni va yig'indisi",
         [136, 137, 138, 139, 140]),
        (None, "Kasrga ko'paytirganda butun son chiqadigan eng kichik "
               "son", [141, 142]),
        (None, "Qiymati berilgan kasrlar soni", [148]),
    ]),
    (2, [
        (1, "Bir xil maxrajli kasrlarni qo'shish/ayirish",
         list(range(61, 71))),
        (4, "Kasrlarni ko'paytirish (qisqartirish bilan)",
         list(range(71, 76))),
        (5, "Kasrlarni bo'lish (teskarisiga ko'paytirish)",
         list(range(76, 81))),
        (2, "Har xil maxrajli kasrlarni qo'shish", [81, 84, 85, 87, 89]),
        (3, "Har xil maxrajli kasrlarni ayirish", [82, 83, 86, 88, 90]),
        (6, "Butun son bilan kasr ustida amal", list(range(91, 96))),
        (7, "Amallar tartibi bilan kasrli ifoda",
         list(range(103, 113))),
        (8, "Qavsli ifoda (yig'indi va ayirma nisbati)",
         list(range(113, 123))),
        (None, "Teleskopik ko'paytma (1 ga kasr qo'shilgan ko'paytma)",
         list(range(126, 136))),
        (9, "Teleskopik yig'indi (1/(n(n+1)))", [149, 150, 151]),
        (None, "Surat va maxraj yoyiladigan teleskopik ko'paytma",
         [152]),
    ]),
    (3, [
        (1, "Aralash sonni noto'g'ri kasrga aylantirish",
         list(range(16, 26))),
        (2, "Noto'g'ri kasrni aralash songa aylantirish",
         list(range(26, 36))),
        (7, "Ikki qavatli (murakkab) kasrni soddalashtirish",
         list(range(96, 101))),
        (8, "Uzluksiz (davomli) kasrni hisoblash",
         [101, 102, 123, 143, 144, 145]),
        (9, "Surat va maxrajda amallar bo'lgan murakkab kasr",
         [124, 125]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(143, 153))
