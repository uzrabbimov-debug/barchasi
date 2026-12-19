# -*- coding: utf-8 -*-
"""IDC-2 ning 15-mavzusi, 2-hujjat (15b): ISHGA (unumdorlikka)
oid masalalar.

Kitobning 15-mavzusi bazadagi uchta boshqa-boshqa mavzuga
tegishli, shu sababli qo'llanmada uchga bo'linadi. Bu hujjat
ish masalalarini oladi: 46--63, 91, 92, 99--101 (jami 23 masala).

Mavzu "Ishga (unumdorlikka) oid masalalar" (bazada topic 155,
qism mavzular 223 va 224). `TOPIC = 263` --- nazariya
fayllaridagi eski raqam (`materials/qoidalar/topic-263-qism-1.tex`,
`-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 55--57 --- biri OLDIN yolg'iz ishlaydi, keyin ikkinchisi
    QO'SHILADI. Canonical node 223/5 esa teskarisi haqida
    ("birga boshlab, biri ketgach"); hozircha 223/5 ostida.
    (Quvurlar tomonida bu holat uchun node bor --- 224/4 ---
    lekin bu masalalar ishchilar haqida.)
  * 61--63 --- ikki quvurning vaqtlari FARQI berilgan (nisbati
    emas). 224/9 nisbat haqida; hozircha 224/1 ostida.
  * 99--101 --- ikki kishining bir soatdagi unumi va sarflagan
    vaqtlari FARQI berilgan. Canonical node YO'Q; hozircha
    223/8 ostida.

91--101-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 263   # nazariya fayllaridagi eski raqam; baza topic 155

IQTIDORLI = {91, 92, 99, 100, 101}

VAQTINCHA = (55, 56, 57, 61, 62, 63, 99, 100, 101)

QISMLAR = [
    (1, [
        (1, "Birgalikda ishlash --- umumiy vaqt", [49, 50, 51]),
        (2, "Uch ishchi birgalikda", [91, 92]),
        (3, "Birgalikda vaqtdan bittasining vaqtini topish",
         [52, 53, 54]),
        (4, "Belgilangan vaqtda bajarilgan ish ulushi",
         [46, 47, 48]),
        (5, "Birga boshlab, biri ketgach qolganini yakunlash",
         [55, 56, 57]),                       # hammasi TEMP
        (8, "Unumdorlik oshsa vaqt qanchaga qisqaradi",
         [99, 100, 101]),                     # hammasi TEMP
    ]),
    (2, [
        (1, "Ikki quvur birgalikda to'ldirish",
         [61, 62, 63]),                       # hammasi TEMP
        (2, "To'ldiruvchi va bo'shatuvchi quvur birga",
         [58, 59, 60]),
    ]),
]
