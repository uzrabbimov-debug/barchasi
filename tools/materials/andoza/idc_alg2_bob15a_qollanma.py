# -*- coding: utf-8 -*-
"""IDC-2 ning 15-mavzusi, 1-hujjat (15a): HARAKATGA oid masalalar.

Kitobning 15-mavzusi ("Matnli masalalar (2-qism)") bazadagi
uchta boshqa-boshqa mavzuga tegishli, shu sababli qo'llanmada
uchga bo'linadi. Bu hujjat harakat masalalarini oladi:
1--45 va 93--98 (jami 51 masala).

Mavzu "Harakatga oid masalalar" (bazada topic 154, qism mavzular
221 va 222). `TOPIC = 262` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-262-qism-1.tex`, `-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi (belgilar LaTeX
uchun so'z bilan yozildi).

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 25--27 --- bir tomonga ketayotgan ikki harakatlanuvchi
    ORASIDAGI masofa (quvib yetish emas). Canonical node YO'Q;
    hozircha 222/8 ostida.
  * 40--42 --- SHAMOL yo'nalishi bo'yicha uchish. Matematik
    tuzilishi oqim masalasi bilan bir xil, lekin canonical node
    faqat suv oqimi haqida; hozircha 222/2 ostida.
  * 96--98 --- yo'lning TENG BO'LMAGAN ulushlarida turli tezlik.
    221/4 faqat TENG masofalar haqida; hozircha 221/3 ostida.
"""

TOPIC = 262   # nazariya fayllaridagi eski raqam; baza topic 154

IQTIDORLI = set(range(93, 99))

VAQTINCHA = ((25, 26, 27) + (40, 41, 42) + (96, 97, 98))

QISMLAR = [
    (1, [
        (1, "Yo'l, tezlik, vaqt asosiy bog'lanishi",
         [1, 2, 3, 4, 5, 6, 7, 8, 9]),
        (3, "O'rtacha tezlik --- umumiy yo'l bo'linadi umumiy vaqt",
         [96, 97, 98]),                       # hammasi TEMP
    ]),
    (2, [
        (2, "Oqim bo'yicha masofa yoki vaqtni topish",
         [37, 38, 39, 40, 41, 42]),           # 40-42 TEMP
        (5, "Oqim bo'yicha borib-qaytish umumiy vaqti",
         [43, 44, 45]),
        (6, "Qarama-qarshi harakat --- uchrashuv vaqti",
         [10, 11, 12, 13, 14, 15, 16, 17, 18, 93, 94, 95]),
        (7, "Uchrashuv joyi --- bosilgan masofalar",
         [19, 20, 21, 22, 23, 24]),
        (8, "Bir tomonga harakat --- quvib yetish vaqti",
         [25, 26, 27]),                       # hammasi TEMP
        (9, "Kechikib chiqib quvib yetish",
         [28, 29, 30, 31, 32, 33]),
        (12, "Aylana bo'ylab harakat (bir aylanaga quvib yetish)",
         [34, 35, 36]),
    ]),
]
