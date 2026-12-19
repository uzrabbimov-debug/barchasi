# -*- coding: utf-8 -*-
"""28-bob masalalarining misol turlari bo'yicha guruhlanishi.

Guruh chegaralari kitobning o'z tartibiga mos: har bir oraliq
berilgani va yechim yo'li bilan bir turdagi masalalardan iborat.
`idc_geo_qollanma.py` shu ro'yxatni sarlavha qilib oladi.
"""

USULLAR = [
    (r"Koordinatalari bo'yicha skalyar ko'paytma: "
     r"$\vec a\cdot\vec b=x_1x_2+y_1y_2+z_1z_2$", list(range(1, 7))),
    (r"Trigonometrik koordinatali vektorlar skalyar ko'paytmasi",
     [7, 8, 9]),
    (r"$\vec i,\vec j,\vec k$ orqali berilgan vektorlar", [10]),
    (r"Skalyar ko'paytma shartidan parametrni topish",
     list(range(11, 16))),
    (r"Modul va burchak bo'yicha: "
     r"$\vec a\cdot\vec b=|\vec a||\vec b|\cos\varphi$",
     list(range(16, 21))),
    (r"Perpendikulyarlik shartidan parametrni topish: "
     r"$\vec a\cdot\vec b=0$", list(range(21, 27))),
    (r"Perpendikulyarlik shartidagi $x$ qiymatlari ko'paytmasi",
     [27, 28]),
    (r"$\vec a+k\vec b\perp\vec a-k\vec b$ shartidan $k$", [29, 30]),
    (r"Koordinatali vektorlarda $\vec a+x\vec b\perp\vec b$",
     [31, 32, 33]),
    (r"Burchak berilganda perpendikulyarlik shartidan $k$",
     [34, 35, 36]),
    (r"O'zaro perpendikulyar birlik vektorlar kombinatsiyasi moduli",
     [37, 38, 39, 40]),
    (r"Burchak berilganda kombinatsiya moduli: "
     r"$|\vec a\pm k\vec b|^{2}=|\vec a|^{2}\pm2k\,\vec a\cdot\vec b"
     r"+k^{2}|\vec b|^{2}$", [41, 42, 43, 44]),
    (r"Birlik vektorlar kombinatsiyasining moduli", [45, 46, 47]),
    (r"Perpendikulyar birlik vektorlar: kombinatsiyalar skalyar "
     r"ko'paytmasi", [48, 49]),
    (r"Burchak berilganda kombinatsiyalar skalyar ko'paytmasi",
     [50, 51]),
    (r"Vektorga perpendikulyar birlik vektor (tekislikda)",
     [52, 53, 54, 55]),
    (r"Ikki vektorga perpendikulyar birlik vektor (fazoda)",
     [56, 57]),
    (r"Nuqtadan o'tuvchi va vektorga perpendikulyar to'g'ri chiziq",
     [58, 59, 60]),
    (r"Nuqtadan o'tuvchi va vektorga parallel to'g'ri chiziq",
     [61, 62, 63]),
    (r"To'rtburchak diagonallarining skalyar ko'paytmasi", [64, 65]),
    (r"Kvadratlar yig'indisi shartidan burchak", [66, 67]),
    (r"Vektorlar orasidagi burchak kosinusi: "
     r"$\cos\varphi=\dfrac{\vec a\cdot\vec b}{|\vec a||\vec b|}$",
     [68, 69, 70]),
    (r"Vektorlar orasidagi burchakning o'zini topish",
     [71, 72, 73, 74, 75]),
    (r"Kollinearlik sharti (tekislikda): $x_1y_2=x_2y_1$",
     [76, 77, 78, 79, 80]),
    (r"Kollinearlik sharti (fazoda): ikki parametrni topish",
     [81, 82, 83, 84, 85]),
    (r"Kollinear $\vec b$ ni skalyar ko'paytma bo'yicha topish",
     [86, 87, 88, 89]),
    (r"Yo'nalishdosh va qarama-qarshi yo'nalgan birlik vektor",
     [90, 91, 92, 93]),
    (r"Iqtidorli o'quvchilar uchun", list(range(94, 101))),
]
