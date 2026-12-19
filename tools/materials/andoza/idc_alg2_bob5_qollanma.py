# -*- coding: utf-8 -*-
"""IDC-2 ning 5-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ratsional tengsizliklar (2-qism)" (bazada topic 91
"Kvadrat va ratsional tengsizliklar", qism mavzular 88--89).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Bu mavzu kitobda BITTA bo'lsa ham,
canonical taksonomiyada UCH xil topicga tegishli masalalarni
birlashtiradi:

  * 1--20, 27--30, 85--90 (30 ta) --- TENGSIZLIKLAR SISTEMASI;
    canonical joyi: topic 90 / qism mavzu 87
    "Tengsizliklar sistemasi; butun/natural yechimlar";
  * 66--81 (16 ta) --- PARAMETRLI tenglama/tengsizlik;
    canonical joyi: topic 89 / qism mavzu 84
    "Parametrga bog'liq yechimlar sonini aniqlash";
  * qolgan 44 tasi --- topic 91 ning O'ZIGA tegishli.

Quvur bitta hujjatni bitta topicga bog'laydi, shuning uchun hujjat
ko'pchilik (44) tegishli topic 91 ga bog'landi. Yuqoridagi 46 ta
masala YANGI NODE YARATILMASDAN mavjud eng yaqin node ustiga
qo'yildi va manifestda `TEMPORARY_MAPPING` deb belgilandi.
Canonical joylashuv mutaxassis ko'rigidan keyin aniqlanadi.
"""

TOPIC = 199   # eski raqam; baza topic 91 ga qism mavzudan yechiladi

# Canonical joyi boshqa topicda bo'lgan masalalar (audit uchun).
VAQTINCHA = tuple(range(1, 21)) + (27, 28, 29, 30) \
    + tuple(range(66, 82)) + tuple(range(85, 91))

QISMLAR = [
    (1, [
        (1, "D>0, a>0, > holati (ildizlardan tashqarida)",
         [3, 4, 7, 8, 11, 12, 13, 27, 28, 30,
          31, 34, 36, 37, 40, 49, 57, 78, 82]),
        (2, "D>0, a>0, < holati (ildizlar orasida)",
         [1, 2, 43, 48, 51, 52, 53, 54, 55, 58, 59]),
        (3, "Manfiy bosh koeffitsient (a<0)", [45, 79, 80]),
        (4, "D=0 holati (to'la kvadrat)", [50, 85, 86, 87, 88]),
        (5, "D<0 holati (haqiqiy ildiz yo'q)", [5, 33, 75, 76, 77]),
        (6, "Chala kvadrat tengsizlik (c=0)",
         [9, 10, 38, 41, 46, 89, 90]),
        (7, "Chala kvadrat tengsizlik (b=0)",
         [6, 32, 35, 39, 44, 47, 56, 60]),
        (9, "Irratsional ildizli kvadrat tengsizlik", [81]),
        (10, "Keltirilmagan kvadrat (a≠1)", [42, 61]),
    ]),
    (2, [
        (1, "Sodda kasr tengsizlik (>0 yoki <0)", [15, 16, 19, 20]),
        (2, "Kasr ≤0 yoki ≥0 (maxrajni chetlash)",
         [14, 21, 22, 23, 24, 25, 26]),
        (3, "Surat yoki maxraj kvadrat uchhad", [17, 18]),
        (4, "Kasrni bir tomonga o'tkazish (0 bilan taqqoslash)",
         [62, 63, 64, 65]),
        (5, "Kasrni konstanta bilan taqqoslash", [29]),
        (6, "Maxrajda doimiy belgili ifoda (x²+1)", [83, 84]),
        (8, "Ko'phadlar ko'paytmasi (intervallar usuli)",
         [66, 67, 68, 69, 70, 71, 72, 73, 74]),
    ]),
]
