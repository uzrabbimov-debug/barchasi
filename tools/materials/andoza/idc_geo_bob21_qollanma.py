# -*- coding: utf-8 -*-
"""21-bob masalalarining misol turlari bo'yicha guruhlanishi.

Kitobda misollar turlarga ajratilmagan, ammo ketma-ket kelgan
masalalar bir xil usul bilan yechiladi. Shu guruhlar qo'llanmada
sarlavha bo'lib chiqadi -- `idc_geo_qollanma.py` shu ro'yxatni oladi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
chizmasi va berilgani bilan bir turdagi masalalardan iborat.
"""

USULLAR = [
    (r"Ichki markazdan tomongacha masofa: $IE=IF=IG=r$",
     list(range(1, 9))),
    (r"Urinish nuqtasi ajratgan bo'laklar: $BE=BF$, $AE=AG$, $CF=CG$",
     list(range(9, 15))),
    (r"Urinma kesmalar tengligi bilan noma'lumni topish",
     list(range(15, 18))),
    (r"Tomonlaridan urinma kesma: $AD=p-a$",
     list(range(18, 22))),
    (r"Burchakni kesuvchi urinma va hosil bo'lgan perimetr",
     list(range(22, 25))),
    (r"Markazdan o'tuvchi parallel chiziq va perimetr",
     list(range(25, 29))),
    (r"To'g'ri burchakli uchburchakda $r=\dfrac{a+b-c}{2}$",
     list(range(29, 34))),
    (r"Muntazam uchburchakda $r=\dfrac{h}{3}=\dfrac{a}{2\sqrt3}$",
     list(range(34, 38))),
    (r"Geron formulasi va $r=\dfrac{S}{p}$", list(range(38, 46))),
    (r"Burchak orqali: $r=AD\cdot\mathrm{tg}\dfrac{\alpha}{2}$",
     [46, 47]),
    (r"Markazdan uchgacha masofa: $IC^{2}=r^{2}+(p-c)^{2}$",
     [48, 49]),
    (r"To'g'ri burchakli uchburchak yuzi: $S=r\cdot p$",
     list(range(50, 56))),
    (r"Kesuvchi ajratgan ikki aylana: $MN=\dfrac{|AD-DB|}{2}$",
     list(range(56, 59))),
    (r"Balandlik ajratgan ikki aylana: $I_1I_2=\sqrt{r_1^{2}+r_2^{2}}$",
     [59, 60]),
    (r"Matnli masalalar: urinma kesmalar va radius",
     list(range(61, 66))),
    (r"Urinish uchburchagining burchaklari", [66]),
    (r"Gipotenuza, perimetr va yuz orqali radius",
     list(range(67, 74))),
    (r"Teng yonli uchburchakda radius va yon tomon", [74, 75]),
    (r"Balandlik ajratgan ikki aylana: $AD$ ni topish", [76, 77]),
    (r"Urinish uchburchagi $DEF$ ning yuzi", [78, 79]),
    (r"Nisbatlar, mediana va parallel urinma (qo'shimcha)",
     list(range(80, 86))),
]
