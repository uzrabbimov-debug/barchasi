# -*- coding: utf-8 -*-
"""IDC-2 ning 15-mavzusi, 3-hujjat (15c): ARALASHMA va QOTISHMA
masalalari.

Kitobning 15-mavzusi bazadagi uchta boshqa-boshqa mavzuga
tegishli, shu sababli qo'llanmada uchga bo'linadi. Bu hujjat
aralashma masalalarini oladi: 64--90 (jami 27 masala).

Mavzu "Aralashma va qotishma masalalari" (bazada topic 156,
qism mavzular 225 va 226). `TOPIC = 264` --- nazariya
fayllaridagi eski raqam (`materials/qoidalar/topic-264-qism-1.tex`,
`-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 79--84 --- eritmaning bir qismi TO'KIB yuborilib, o'rniga
    suv quyiladi (bir yoki ikki marta). Canonical node 225/5
    ("suv qo'shib suyultirish") massa ORTADIGAN holat uchun
    yozilgan; bu yerda massa o'zgarmaydi. Hozircha 225/5 ostida.
  * 73--75 --- yog'liligi turlicha ikki sutni aralashtirib
    BERILGAN yog'lilikni olish (noma'lum --- ikkinchi miqdor).
    225/3 natijaviy foizni topish haqida; hozircha 225/3 ostida.

Bu hujjatdagi masalalar "Iqtidorli o'quvchilar uchun"
bo'limiga tushmaydi (kitobda u 91-masaladan boshlanadi).
"""

TOPIC = 264   # nazariya fayllaridagi eski raqam; baza topic 156

IQTIDORLI: set = set()

VAQTINCHA = (73, 74, 75, 79, 80, 81, 82, 83, 84)

QISMLAR = [
    (1, [
        (3, "Ikki eritmani aralashtirish (natijaviy foiz)",
         [70, 71, 72, 73, 74, 75]),           # 73-75 TEMP
        (5, "Suv qo'shib suyultirish (foiz kamayadi)",
         [67, 68, 69, 79, 80, 81, 82, 83, 84,
          85, 86, 87]),                       # 79-84 TEMP
        (6, "Suv bug'latib foizni oshirish", [88, 89, 90]),
        (7, "Namlik (uzum-mayiz) --- quruq modda saqlanadi",
         [76, 77, 78]),
    ]),
    (2, [
        (1, "Qotishmadagi metall massasi (foizdan)", [64, 65, 66]),
    ]),
]
