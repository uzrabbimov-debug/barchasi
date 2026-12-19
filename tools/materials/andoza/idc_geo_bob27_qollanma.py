# -*- coding: utf-8 -*-
"""27-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
berilgani va yechim yo'li bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Ikki nuqta bo'yicha vektor koordinatalari: "
     r"$\overrightarrow{AB}=(x_B-x_A;\,y_B-y_A)$", list(range(1, 11))),
    (r"Chizmadan vektor koordinatalarini o'qish", list(range(11, 21))),
    (r"Chizmadagi vektorlar ustida amallar", list(range(21, 26))),
    (r"Vektor va bir uchi bo'yicha ikkinchi nuqta",
     list(range(26, 31))),
    (r"Vektorlarning chiziqli kombinatsiyasi", list(range(31, 36))),
    (r"Vektorni bazis vektorlar bo'yicha yoyish",
     list(range(36, 41))),
    (r"Vektor tenglamasidan nuqtani topish", list(range(41, 46))),
    (r"Vektor uzunligi: $|\vec a|=\sqrt{x^{2}+y^{2}+z^{2}}$",
     [46, 47, 48]),
    (r"Uzunlik shartidan parametrni topish", [49, 50, 51]),
    (r"Birlik vektor sharti: $|\vec a|=1$", [52, 53, 54, 55]),
    (r"Yig'indi va ayirma vektorining uzunligi",
     [56, 57, 58, 59, 60]),
    (r"Parallelogramm ayniyati: "
     r"$|\vec a+\vec b|^{2}+|\vec a-\vec b|^{2}=2(|\vec a|^{2}+|\vec b|^{2})$",
     [61, 62, 63, 64, 65]),
    (r"Parallelogrammda vektorlarni $\vec a$ va $\vec b$ orqali yoyish",
     list(range(66, 72))),
    (r"Muntazam oltiburchakda vektorlar", list(range(72, 77))),
    (r"Iqtidorli o'quvchilar uchun", list(range(77, 84))),
]
