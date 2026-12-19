# -*- coding: utf-8 -*-
"""22-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
chizmasi va berilgani bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Markaziy va ichki burchak: $\angle AOC=2\angle ABC$",
     list(range(1, 4))),
    (r"Radius va tomon: $\angle OBC=90^{\circ}-\angle A$",
     list(range(4, 10))),
    (r"Markaz va ortomarkaz: $\angle OBH=|\angle A-\angle C|$",
     list(range(10, 13))),
    (r"Markazdan vatargacha masofa: $R^{2}=d^{2}+\left(\dfrac{a}{2}\right)^{2}$",
     list(range(13, 19))),
    (r"Sinuslar teoremasi: $a=2R\sin\alpha$", list(range(19, 22))),
    (r"Muntazam uchburchakda $R=\dfrac{a}{\sqrt3}=\dfrac{2h}{3}$",
     list(range(22, 27))),
    (r"Gipotenuza --- diametr: $R=\dfrac{c}{2}$", list(range(27, 30))),
    (r"Gipotenuzaga tushirilgan balandlik va $R$",
     list(range(30, 34))),
    (r"Teng yonli uchburchakda $R=\dfrac{abc}{4S}$",
     list(range(34, 37))),
    (r"Uch tomondan: Geron va $R=\dfrac{abc}{4S}$", list(range(37, 40))),
    (r"Balandlik orqali: $R=\dfrac{AC\cdot BC}{2\,CD}$",
     list(range(40, 43))),
    (r"$R$ berilganda tomonni topish", list(range(43, 46))),
    (r"$30^{\circ}$ li to'g'ri burchakli uchburchak", list(range(46, 49))),
    (r"Ikki burchak va $R$ orqali yuz", list(range(49, 52))),
    (r"Umumiy $R$ va $\alpha$: perimetr hamda yuz", list(range(52, 55))),
    (r"Balandliklar hosil qilgan to'rtburchak va uning aylanasi",
     list(range(55, 58))),
    (r"Eyler formulasi: $IO^{2}=R(R-2r)$", list(range(58, 64))),
    (r"Matnli masalalar: markaziy burchak va radius",
     list(range(64, 69))),
    (r"Matnli masalalar: bissektrisa, balandlik, yuz",
     list(range(69, 76))),
    (r"Aylana va uchburchak: qo'shimcha qurilmalar",
     list(range(76, 79))),
    (r"Iqtidorli o'quvchilar uchun", list(range(79, 84))),
]
