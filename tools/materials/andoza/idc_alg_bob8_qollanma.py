# -*- coding: utf-8 -*-
"""IDC-1 ning 8-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ratsional sonlar va ular ustida amallar" (reyestrda 177,
bazada 69 — izohi `idc_alg_boblar.baza_topic` da). Uch qism mavzu:

    1 — Ratsional va irratsional sonlar; sonlar o'qi
    2 — Modul (absolyut qiymat) va uning xossalari
    3 — Sonlarni taqqoslash; ildizli/darajali sonlarni tartiblash

Kitobning bu mavzusi butun va ratsional sonlar ARIFMETIKASIGA
bag'ishlangan; irratsionallik va ildizli taqqoslash (qism 3)
KEYINGI mavzularda uchraydi, shuning uchun bu yerda qism 3 dan
masala yo'q. Qism 1 ga ko'p yangi tur qo'shiladi — kitob qamragan
mavzular (butun sonlar ustida amallar, [x] va {x}, ishorasi
almashinuvchi qatorlar) taksonomiyada yo'q edi.

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 177

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Butun sonlarni qo'shish va ayirish", list(range(1, 8))),
        (None, "Butun sonlarni ko'paytirish va bo'lish (ishoralar)",
         list(range(8, 15))),
        (None, "Ratsional sonlar bilan amallar tartibi",
         list(range(15, 21))),
        (None, "Kasrli ratsional ifodani hisoblash",
         list(range(21, 36))),
        (None, "O'nli va oddiy kasr aralash ratsional ifoda",
         list(range(36, 46))),
        (None, "Son o'qida siljish bo'yicha nuqta koordinatasi",
         list(range(46, 51))),
        (None, "Son qaysi butun sonlar orasida yotishi", [51, 53]),
        (7, "Kesma o'rtasining koordinatasi", [52, 54]),
        (5, "Sonlar o'qida ikki nuqta orasidagi masofa", [55, 97]),
        (None, "Chizmadagi sonlar bo'yicha ifoda ishorasi",
         list(range(56, 61))),
        (None, "Grafik bo'yicha harorat o'zgarishini o'qish",
         list(range(61, 66))),
        (None, "Tengsizlikning butun yechimlari soni va yig'indisi",
         list(range(76, 81))),
        (None, "Qarama-qarshi va teskari son", list(range(81, 86))),
        (None, "Butun va kasr qism ([x], {x}) qatnashgan ifoda",
         list(range(86, 91))),
        (None, "Ratsional sonlar bilan matnli masalalar",
         list(range(91, 97))),
        (None, "Ishorasi almashinuvchi yig'indini juftlab hisoblash",
         list(range(98, 103)) + [103]),
        (None, "Ifodada ishoralarni tanlab nolga keltirish", [104]),
        (None, "Ko'paytmasi berilgan sonlar yig'indisining eng kichik "
               "qiymati", [105]),
    ]),
    (2, [
        (2, "Modulli sonli ifodani hisoblash", list(range(66, 73))),
        (5, "Ichma-ich modulli ifoda", [73, 74, 75]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = {103, 104, 105}
