# -*- coding: utf-8 -*-
"""24-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
chizmasi va berilgani bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Urinma kesmalar xossasi: $AB+CD=BC+AD$", [1, 2, 3]),
    (r"Perimetr: $P=2(AB+CD)$", [4, 5, 6]),
    (r"O'rta chiziq orqali perimetr: $P=4\cdot EF$", [7, 8, 9, 12]),
    (r"Urinish nuqtasi ajratgan kesmalar", [10]),
    (r"Teng yonli trapetsiyada yon tomon: "
     r"$AB=\dfrac{BC+AD}{2}$", [11]),
    (r"To'g'ri burchakli trapetsiya: kichik yon tomon",
     [13, 14, 15]),
    (r"To'g'ri burchakli trapetsiya: og'ma yon tomon",
     [16, 17, 18]),
    (r"Yon tomon uchlariga o'tkazilgan kesmalar: "
     r"$\angle AOB=90^{\circ}$", [19]),
    (r"Asos burchaklari orqali $\angle BOC$", [20, 21]),
    (r"Urinma kesma va burchak orqali $r$", [22, 23]),
    (r"Teng yonli trapetsiyada $r=\dfrac{\sqrt{BC\cdot AD}}{2}$",
     [24, 25, 26]),
    (r"To'g'ri burchakli trapetsiyada $r$", [27, 28, 29]),
    (r"Urinish kesmalari orqali $r=\sqrt{CF\cdot FD}$", [30, 31, 32]),
    (r"$AOB$ to'g'ri burchakli uchburchak: "
     r"$AB=\sqrt{AO^{2}+BO^{2}}$", [33, 34, 35]),
    (r"Balandlik formulasi: $r=\dfrac{CO\cdot DO}{CD}$", [36, 37, 38]),
    (r"Teng yonli trapetsiyada $OC$", [39]),
    (r"Yuz: $S=r\cdot p$", [40, 41]),
    (r"Ichki chizilgan trapetsiya burchaklari", [42, 43, 44]),
    (r"Diagonallar kesishmasidagi burchak", [45, 46, 47]),
    (r"Kosinuslar teoremasi bilan diagonal", [48, 49]),
    (r"Tashqi chizilgan aylana radiusi", [50, 51, 52, 53]),
    (r"Diametr va ichki chizilgan burchak", [54]),
    (r"Matnli masalalar: o'rta chiziq va perimetr", [55, 70]),
    (r"Matnli masalalar: teng yonli trapetsiya va ichki aylana",
     [56, 57, 58, 59, 60, 63]),
    (r"Matnli masalalar: urinish kesmalari orqali $r$ va $S$",
     [62, 64]),
    (r"Matnli masalalar: to'g'ri burchakli trapetsiya", [65, 66]),
    (r"Matnli masalalar: tashqi chizilgan aylana",
     [61, 67, 68, 69]),
    (r"Iqtidorli o'quvchilar uchun", [71, 72, 73, 74, 75]),
]
