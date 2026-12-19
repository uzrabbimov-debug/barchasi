# -*- coding: utf-8 -*-
"""IDC-1 ning 5-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu bazadagi "Qoldiqli bo'lish. Oxirgi raqam" mavzusiga tegishli
(reyestrda 174, bazada 66 — izohi `idc_alg_boblar.baza_topic` da).
To'rt qism mavzu bor, lekin kitobning bu mavzusi faqat DASTLABKI
IKKITASINI qoplaydi:

    1 — Qoldiqli bo'lish: a=bq+r; qoldiqlar arifmetikasi
    2 — Darajaning oxirgi raqami; oxirgi ikki raqam
    3 — Sonning ma'lum xonasidagi raqam  (kitobda masala yo'q)
    4 — Sonning necha xonali ekanligi    (kitobda masala yo'q)

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

# Reyestrdagi (eski) mavzu raqami — nazariya fayli shu nom bilan
# turadi: `materials/qoidalar/topic-174*.tex`.
TOPIC = 174

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (None, "Bo'linma va qoldiqni birga topish", [1, 2, 3]),
        (None, "Bo'linuvchi, bo'linma va qoldiqdan bo'luvchini topish",
         [4, 5, 6, 7]),
        (4, "Bo'linma va qoldiqdan sonni tiklash", [8, 9, 10]),
        (1, "Qoldiqli bo'lish formulasi (a=bq+r)",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),
        (6, "Ko'paytma qoldig'i", [21, 22, 23, 24, 25, 26]),
        (7, "Darajaning qoldig'i", [27, 28, 29, 30, 117, 118]),
        (None, "Katta bo'luvchi qoldig'idan kichigini topish",
         [31, 32, 33, 34, 35]),
        (None, "Karrali ifodaning qoldig'i", [36, 37, 38, 39, 40]),
        (None, "Ikki son qoldiqlari bo'yicha ko'paytma qoldig'i",
         [41, 42, 43]),
        (5, "Yig'indi qoldig'i (qoldiqlar arifmetikasi)",
         [44, 45, 46, 47, 48, 49, 50]),
        (None, "Qoldiqlari bir xil bo'ladigan bo'luvchini topish",
         [51, 52, 53, 54, 55]),
        (14, "Bir necha shartli qoldiqdan sonni topish",
         [99, 100, 101, 102, 103, 104, 105]),
        (None, "Bo'linma bilan qoldiq teng bo'ladigan sonlar soni",
         [106, 107]),
        (None, "Tub sonning qoldig'i murakkab bo'lishi", [108]),
        (8, "Ko'paytmaning oxirgi raqami", [56, 57, 58, 59]),
    ]),
    (2, [
        (None, "Ko'paytmalar yig'indisi va ayirmasining oxirgi raqami",
         [60, 61, 62, 63, 64, 65]),
        (2, "Asos oxiri 2,3,7,8 bo'lganda (4 davrli)",
         [66, 67, 68, 69, 70, 71, 72, 73, 78, 79, 80, 81, 82, 83, 84,
          85]),
        (3, "Asos oxiri 4 yoki 9 bo'lganda (2 davrli)",
         [74, 75, 86, 87]),
        (4, "Asos oxiri 0,1,5,6 bo'lganda (o'zgarmas)", [76, 77]),
        (11, "Daraja minorasi (takror darajaning oxirgi raqami)", [88]),
        (6, "Ikki darajaning yig'indisi oxirgi raqami",
         [89, 90, 92, 93, 94]),
        (7, "Ikki darajaning ayirmasi oxirgi raqami", [91]),
        (None, "Daraja va ko'paytma aralash ifodaning oxirgi raqami",
         [95]),
        (None, "Faktorial ko'paytmalar ayirmasining oxirgi raqami",
         [96, 97, 98]),
        (None, "Arifmetik qator yig'indisining oxirgi raqami",
         [109, 110]),
        (None, "Kvadratlar yig'indisining oxirgi raqami", [111, 112]),
        (10, "Faktoriallar yig'indisining oxirgi raqami",
         [113, 115, 116]),
        (9, "Darajaning oxirgi ikki raqami", [114]),
        (None, "To'rtinchi darajalar yig'indisi qanday raqam bilan "
               "tugaydi", [119]),
        (None, "Faktoriallar yig'indisi to'la kvadrat bo'lish sharti",
         [120]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
IQTIDORLI = set(range(108, 121))
