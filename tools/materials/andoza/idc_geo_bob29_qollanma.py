# -*- coding: utf-8 -*-
"""29-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
berilgani va yechim yo'li bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Ikki nuqta bo'yicha burchak koeffitsiyenti: "
     r"$k=\dfrac{y_2-y_1}{x_2-x_1}$", [1, 2, 3]),
    (r"Burchak koeffitsiyenti shartidan parametrni topish", [4, 5, 6]),
    (r"Ikki nuqtadan o'tuvchi to'g'ri chiziq tenglamasi", [7, 8, 9]),
    (r"Grafikdan to'g'ri chiziq tenglamasini tiklash", [10, 11, 12]),
    (r"$OX$ o'qi bilan burchak: $k=\tg\varphi$", [13, 14, 15, 16, 17, 18]),
    (r"$OY$ o'qi bilan o'tkir burchak", [19, 20, 21]),
    (r"Ikki to'g'ri chiziq orasidagi o'tkir burchak", [22, 23, 24]),
    (r"Parallellik sharti: $k_1=k_2$", [25, 26]),
    (r"Perpendikulyarlik sharti: $k_1k_2=-1$", [27, 28]),
    (r"Umumiy ko'rinishdagi tenglamalarda parallellik", [29, 30]),
    (r"Umumiy ko'rinishdagi tenglamalarda perpendikulyarlik",
     [31, 32]),
    (r"To'g'ri chiziqlarning ustma-ust tushish sharti", [33, 34]),
    (r"Nuqtadan o'tuvchi va berilgan chiziqqa parallel to'g'ri chiziq",
     [35, 36]),
    (r"Nuqtadan o'tuvchi va berilgan chiziqqa perpendikulyar "
     r"to'g'ri chiziq", [37, 38]),
    (r"Nuqtadan to'g'ri chiziqqacha masofa: "
     r"$d=\dfrac{|Ax_0+By_0+C|}{\sqrt{A^2+B^2}}$", [39, 40, 41]),
    (r"Parallel to'g'ri chiziqlar orasidagi masofa", [42, 43, 44]),
    (r"Koordinata boshidan to'g'ri chiziqqacha masofa", [45]),
    (r"Kanonik tenglamadan aylana markazi", [46, 47, 48]),
    (r"Kanonik tenglamadan aylana radiusi", [49, 50]),
    (r"Umumiy tenglamani to'la kvadratga keltirish", [51, 52]),
    (r"Markaz va radius bo'yicha aylana tenglamasi", [53, 54, 55]),
    (r"Grafikdan aylana tenglamasini tiklash", [56, 57, 58]),
    (r"Koordinata o'qiga urinuvchi aylana",
     [59, 60, 61, 62, 63, 64]),
    (r"Berilgan nuqtadan o'tuvchi aylana", [65, 66, 67, 68]),
    (r"$x=c$ yoki $y=c$ to'g'ri chiziqqa urinuvchi aylana",
     [69, 70, 71, 72]),
    (r"Ikki parallel chiziqqa urinuvchi aylana", [73, 74]),
    (r"Umumiy tenglamadan aylana uzunligi", [75, 76]),
    (r"Tengsizlik bilan berilgan doira yuzi", [77, 78, 79]),
    (r"Yarim aylana uzunligi: $y=\sqrt{R^2-x^2}$", [80, 81]),
    (r"Yarim doira yuzi", [82, 83, 84]),
    (r"Aylananing koordinata o'qidan ajratgan kesmasi",
     [85, 86, 87, 88]),
    (r"Konsentrik aylana tenglamasi", [89, 90]),
    (r"To'g'ri chiziq kesgan vatar uzunligi", [91, 92]),
    (r"Nuqtadan aylanagacha masofa", [93, 94]),
    (r"Urinma kesmasining uzunligi", [95, 96]),
    (r"Iqtidorli o'quvchilar uchun: nuqta va aylananing o'zaro holati",
     [97, 98, 99]),
    (r"Ikki aylananing o'zaro holati", [100, 101, 102, 103]),
    (r"Modulli tengsizlik bilan berilgan figura yuzi", [104, 105]),
    (r"Aylanaga urinma: burchak koeffitsiyenti va tenglamasi",
     [106, 107, 108, 109]),
    (r"To'g'ri chiziqdan aylanagacha eng qisqa masofa", [110]),
]
