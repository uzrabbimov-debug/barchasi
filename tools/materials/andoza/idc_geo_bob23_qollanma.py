# -*- coding: utf-8 -*-
"""23-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
chizmasi va berilgani bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Tashqi chizilgan to'rtburchak: urinma kesmalar va perimetr",
     list(range(1, 3))),
    (r"Tashqi chizilgan to'rtburchak: $AB+CD=BC+AD$", list(range(3, 5))),
    (r"Ichki chizilgan to'rtburchak: "
     r"$\angle A+\angle C=180^{\circ}$", list(range(5, 7))),
    (r"Bir yoyga tayangan burchaklar tengligi", list(range(7, 9))),
    (r"To'g'ri to'rtburchakka tashqi aylana: "
     r"$R=\dfrac{\sqrt{a^{2}+b^{2}}}{2}$", list(range(9, 12))),
    (r"Kvadratga ichki chizilgan aylana: $r=\dfrac{a}{2}$",
     list(range(12, 15))),
    (r"Kvadratga tashqi chizilgan aylana: $R=\dfrac{a\sqrt2}{2}$",
     list(range(15, 18))),
    (r"Rombga ichki chizilgan aylana: $r=\dfrac{h}{2}$",
     list(range(18, 21))),
    (r"Romb tomoni va burchagi orqali: $r=\dfrac{a\sin\alpha}{2}$",
     list(range(21, 24))),
    (r"Romb diagonallari orqali: $r=\dfrac{d_{1}d_{2}}{4a}$",
     list(range(24, 27))),
    (r"Urinish nuqtasi kesmalari orqali: $r=\sqrt{AE\cdot ED}$",
     list(range(27, 31))),
    (r"Yarim aylanaga ichki chizilgan to'g'ri to'rtburchak",
     list(range(31, 34))),
    (r"Kvadrat uchlaridan o'tuvchi aylana radiusi", list(range(34, 37))),
    (r"Kvadratning ichki va tashqi aylanalari birgalikda",
     list(range(37, 40))),
    (r"Romb yuzi: $S=\dfrac{4r^{2}}{\sin\alpha}$", list(range(40, 43))),
    (r"Romb yuzi: $S=2r\cdot(AE+ED)$", list(range(43, 46))),
    (r"To'g'ri to'rtburchakdan yarim doirani ayirish",
     list(range(46, 49))),
    (r"Chorak doira va yarim doira ayirmasi", list(range(49, 52))),
    (r"Kvadrat va tomonlariga qurilgan yarim doiralar",
     list(range(52, 58))),
    (r"Gulbarg: ikki yarim doira kesishmasi $\dfrac{r^{2}(\pi-2)}{2}$",
     list(range(58, 61))),
    (r"Rombdagi uchburchak va to'rtburchak yuzlari", list(range(61, 65))),
    (r"Qo'shni uchlardan chizilgan ikki yoy orasidagi soha",
     list(range(65, 68))),
    (r"Urinish nuqtalari to'rtburchagi $FHGE$", list(range(68, 71))),
    (r"Matnli masalalar: kvadrat va aylana", list(range(71, 74))),
    (r"Matnli masalalar: romb va ichki aylana",
     [74, 75, 78, 79, 81, 82, 83]),
    (r"Matnli masalalar: ichki va tashqi chizilgan to'rtburchak",
     [76, 77, 80]),
    (r"Iqtidorli o'quvchilar uchun", list(range(84, 88))),
]
