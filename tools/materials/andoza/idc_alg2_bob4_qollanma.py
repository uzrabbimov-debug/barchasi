# -*- coding: utf-8 -*-
"""IDC-2 ning 4-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ratsional tengsizliklar(1-qism)" (bazada topic 91
"Kvadrat va ratsional tengsizliklar", qism mavzular 88--89).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Kitobning 105, 106, 109--112
masalalari (6 ta) canonical topic 91 ostidagi hech bir qism
mavzuga to'liq mos kelmaydi:

  * 105, 106 --- sistemani yechib, parametr bo'yicha CHIZIQLI
    tengsizlik chiqadi;
  * 109--112 --- kvadratlar yig'indisi chegaralangan, butun
    yechim juftliklari.

Yangi node YARATILMADI. Ular mavjud eng yaqin node ustiga
qo'yildi va manifestda `TEMPORARY_MAPPING` deb belgilandi.
Canonical joylashuv mutaxassis ko'rigidan keyin aniqlanadi.
"""

TOPIC = 199   # eski raqam; baza topic 91 ga qism mavzudan yechiladi

QISMLAR = [
    (1, [
        (1, "D>0, a>0, > holati (ildizlardan tashqarida)",
         [36, 37,
          105, 106,          # TEMPORARY_MAPPING (chiziqli, parametr)
          107, 108]),
        (2, "D>0, a>0, < holati (ildizlar orasida)", [30]),
        (3, "Manfiy bosh koeffitsient (a<0)", [31, 96]),
        (4, "D=0 holati (to'la kvadrat)",
         [109, 110, 111, 112]),   # TEMPORARY_MAPPING
        (5, "D<0 holati (haqiqiy ildiz yo'q)", [46, 47, 48, 49, 50]),
        (6, "Chala kvadrat tengsizlik (c=0)",
         [24, 25, 26, 27, 28, 29, 34, 35, 92]),
        (7, "Chala kvadrat tengsizlik (b=0)", [93]),
        (10, "Keltirilmagan kvadrat (a≠1)", [38, 39, 97]),
    ]),
    (2, [
        (1, "Sodda kasr tengsizlik (>0 yoki <0)",
         [1, 2, 3, 4, 13, 16, 17]),
        (2, "Kasr ≤0 yoki ≥0 (maxrajni chetlash)",
         [14, 15, 18, 32, 33, 94]),
        (3, "Surat yoki maxraj kvadrat uchhad",
         [41, 42, 43, 44, 45, 79, 80]),
        (4, "Kasrni bir tomonga o'tkazish (0 bilan taqqoslash)",
         [62, 63, 64, 65, 66, 77, 78, 88, 89, 90, 91]),
        (5, "Kasrni konstanta bilan taqqoslash",
         [56, 57, 58, 59, 60, 61, 81, 82, 83, 84]),
        (6, "Maxrajda doimiy belgili ifoda (x²+1)",
         [5, 6, 51, 52, 53, 54, 55, 99, 100, 103, 104]),
        (7, "Ikki kvadratning nisbati", [85, 86, 95]),
        (8, "Ko'phadlar ko'paytmasi (intervallar usuli)",
         [7, 8, 9, 10, 11, 12,
          19, 20, 21, 22, 23,
          40, 73, 74, 75, 76, 101, 102]),
        (9, "Juft karrali ildiz (belgi almashmaydi)",
         [67, 68, 69, 70, 71, 72, 87, 98]),
    ]),
]
