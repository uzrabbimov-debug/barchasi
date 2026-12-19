# -*- coding: utf-8 -*-
"""IDC-1 ning 2-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu bazadagi 171-mavzuga ("Bo'linish belgilari, tub va murakkab
sonlar") tegishli, u to'rt qism mavzudan iborat:

    1 — 2, 3, 4, 5, 6, 8, 9, 10, 11, 25 ga bo'linish belgilari
    2 — Tub va murakkab sonlar; birga teng bo'lmagan bo'luvchilar
    3 — Eratosfen g'alviri; sonni tublikka tekshirish
    4 — Berilgan oraliqda ma'lum songa bo'linadigan sonlar

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`. Kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi; `idc_alg_usul_qosh.py` ularni bazaga,
`scripts/excel_usul_sinxron.py` esa Excelga ko'chiradi.

Har masala aynan bir marta uchraydi — `idc_alg_qollanma.py` buni
tekshiradi va uzilish bo'lsa yasashni to'xtatadi.
"""

# Bazadagi mavzu: 171 "Bo'linish belgilari, tub va murakkab sonlar"
TOPIC = 171

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "2 ga bo'linish belgisi", [11, 12]),
        (7, "3 ga bo'linish belgisi", [13, 14]),
        (4, "4 ga bo'linish belgisi", [15, 16]),
        (2, "5 ga bo'linish belgisi", [17, 18]),
        (9, "6 ga bo'linish belgisi", [19, 20]),
        (6, "8 ga bo'linish belgisi", [21, 22]),
        (8, "9 ga bo'linish belgisi", [23, 24]),
        (3, "10 ga bo'linish belgisi", [25, 26]),
        (10, "11 ga bo'linish belgisi", [27, 28]),
        (None, "12 ga bo'linish belgisi", [29, 30]),
        (None, "2 ga bo'linish uchun noma'lum raqamni topish",
         [31, 32]),
        (11, "3 ga bo'linish uchun noma'lum raqamni topish",
         [33, 34, 76, 78, 79, 81]),
        (13, "4 ga bo'linish uchun noma'lum raqamni topish",
         [35, 36, 82]),
        (None, "5 ga bo'linish uchun noma'lum raqamni topish",
         [37, 38]),
        (None, "6 ga bo'linish uchun noma'lum raqamni topish",
         [39, 40]),
        (None, "8 ga bo'linish uchun noma'lum raqamni topish",
         [41, 42]),
        (12, "9 ga bo'linish uchun noma'lum raqamni topish",
         [43, 44]),
        (None, "10 ga bo'linish uchun noma'lum raqamni topish",
         [45, 46]),
        (None, "11 ga bo'linish uchun noma'lum raqamni topish",
         [47, 48, 77, 91, 92]),
        (None, "12 ga bo'linish uchun noma'lum raqamni topish",
         [49, 50]),
        (None, "Bir vaqtda bir necha belgiga bo'linish",
         [83, 84, 85, 87, 88, 93, 94, 95]),
        (None, "Noma'lum raqamlar yig'indisining eng katta qiymati",
         [80, 86]),
        (None, "Takroriy yozuvdan hosil bo'lgan sonning "
               "bo'linuvchanligi", [89, 90, 98, 102]),
        (None, "Ketma-ket sonlar yozuvidan hosil bo'lgan sonning "
               "bo'linuvchanligi", [96, 97]),
        (None, "Raqamlar yig'indisini takroran olish (9 ga qoldiq)",
         [99]),
        (None, "Berilgan raqamlardan bo'linadigan son tuzish",
         [100, 101]),
    ]),
    (2, [
        (None, "Sonning barcha natural bo'luvchilarini yozish",
         [1, 2, 3, 4]),
        (None, "Ko'paytmasi berilgan tub sonlar juftini topish",
         [61, 62]),
        (None, "Yig'indisi berilgan tub sonlar juftini topish",
         [63, 64, 65]),
        (None, "Tomonlari tub son bo'lgan to'g'ri to'rtburchak",
         [66, 67, 68, 69, 70]),
        (None, "Ifodasi tub son bo'ladigan natural sonni topish",
         [71, 72, 73, 74, 75]),
        (None, "Ikkita murakkab son yig'indisiga yoyilmaydigan tub "
               "sonlar", [103]),
        (None, "Parametrli ifoda tub bo'lish sharti", [104]),
        (None, "Ayirmasi murakkab bo'ladigan sonlarni tanlash", [105]),
    ]),
    (3, [
        (6, "Ketma-ket sonlar orasidan tubni tanlash",
         [51, 52, 53, 54, 55, 56]),
        (8, "G'alvir yordamida oraliqdagi tublar soni", [57, 58, 59]),
        (None, "Oraliqdagi murakkab sonlar soni", [60]),
    ]),
    (4, [
        (None, "Berilgan oraliqdagi karrali sonlarni yozish",
         [5, 6, 7]),
        (1, "[1;n] da d ga bo'linadiganlar soni", [8, 9]),
        (2, "[a;b] da d ga bo'linadiganlar soni", [10]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
# Qo'llanmada ular o'z qism mavzusiga tarqaladi, lekin belgisi qoladi.
IQTIDORLI = set(range(91, 106))
