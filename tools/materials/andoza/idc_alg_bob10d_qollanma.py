# -*- coding: utf-8 -*-
"""IDC-1 10-mavzu, «Fazoviy jismlar» bo'lagi (hujjat 10d).

Baza mavzusi 141 «Kub va parallelepiped», qism mavzu 191 (1-qism).
`TOPIC = 141` — baza raqamining O'ZI (bu mavzu eski planimetriya
ro'yxatida yo'q).

QAMROV (18 ta): 92--105, 109--112.

NAZARIYA YO'Q: `materials/qoidalar/` da stereometriya qoidalari
hali yozilmagan (`topic-141-qism-1.tex` yo'q). Generator ogohlantirish
beradi, hujjat nazariya bloksiz chiqadi. Bu — mavjud texnik qarz.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:
  * 96--105 — MURAKKAB (pog'onali, o'yiqli, trapetsiya asosli)
    jism hajmi. Canonical joyi: mavzu 142 «Prizma», qism 193,
    usul 2 "To'g'ri prizma hajmi". Bitta hujjat bitta mavzuga
    tegishli bo'lgani uchun hozircha 191/5 ostida.
  * 109, 110 — bo'yalgan kubchalar. Canonical node yo'q;
    hozircha 191/2 "Kub to'la sirti".
  * 111, 112 — maydonni panjara bilan bo'lish (panjara uzunligi).
    Canonical node YO'Q; hozircha 191/1 ostida.
"""

TOPIC = 141   # baza mavzusining o'zi

IQTIDORLI = {109, 110, 111, 112}

VAQTINCHA = (96, 97, 98, 99, 100, 101, 102, 103, 104, 105,
             109, 110, 111, 112)

QISMLAR = [
    (1, [
        (6, "To'g'ri burchakli parallelepiped to'la sirti", [92, 95]),
        (5, "To'g'ri burchakli parallelepiped hajmi",
         [93, 94,
          96, 97, 98, 99, 100, 101, 102, 103, 104, 105]),  # TEMPORARY
        (2, "Kub to'la sirti", [109, 110]),                # TEMPORARY
        (1, "Kub hajmi", [111, 112]),                      # TEMPORARY
    ]),
]
