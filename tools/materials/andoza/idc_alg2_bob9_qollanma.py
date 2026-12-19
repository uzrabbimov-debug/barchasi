# -*- coding: utf-8 -*-
"""IDC-2 ning 9-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Irratsional tenglamalar" (bazada topic 85, qism mavzular
74 va 75). `TOPIC = 193` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-193-qism-1.tex`, `-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI; quyidagilar
mavjud eng yaqin node ustiga qo'yildi va `TEMPORARY_MAPPING`
deb belgilandi:

  * 11--20 --- ildiz ostidagi TO'LA KVADRAT (modul xossasi:
    ildiz-2(f^2)=|f|). Canonical joyi: topic 180 / qism mavzu 2 /
    usul 8 "Ildiz va modul: ildiz-n(a^n)". Bitta hujjat bitta
    mavzuga tegishli bo'lgani uchun hozircha 74/4 ostida.
  * 86--90 --- CHEKSIZ ichma-ich ildiz. Canonical node YO'Q;
    hozircha 75/3 "Takrorlanuvchi ifodani almashtirish" ostida.
  * 95 --- ko'rsatkichli va ildizli funksiya kesishmasi
    ($2^x=1-\\sqrt{x}$). Canonical node YO'Q; hozircha 74/2.
  * 97 --- TO'RTINCHI darajali ildiz. Canonical node YO'Q
    (74/1 va 74/2 kvadrat ildiz uchun); hozircha 74/2.
  * 103, 104 --- ikki ildizli KO'PAYTMA qavs ochilib chiziqli
    tenglamaga keladi. Canonical node YO'Q; hozircha 75/4.

101--111-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 193   # nazariya fayllaridagi eski raqam; baza topic 85

IQTIDORLI = set(range(101, 112))

VAQTINCHA = (tuple(range(11, 21)) + tuple(range(86, 91))
             + (95, 97, 103, 104))

QISMLAR = [
    (1, [
        (1, "ildiz-(f(x))=a --- ikki tomonni kvadratga oshirish",
         [1, 3, 4, 6, 7, 39]),
        (2, "ildiz-(f(x))=g(x) --- o'ng tomon manfiy emas sharti "
            "bilan",
         [41, 43, 44, 46, 47, 50,
          91, 92, 93, 94, 95, 96, 97, 98, 99]),   # 95, 97 TEMPORARY
        (3, "ildiz-(f)=ildiz-(g) --- radikallar tengligi",
         [36, 37]),
        (4, "Begona (chetki) ildizni tekshirib chiqarish",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]),  # TEMPORARY
        (5, "ODZ (aniqlik sohasi) ni topish",
         [21, 22, 23, 24, 25, 26]),
        (6, "ildiz-(f(x))=manfiy son --- yechim yo'q", [2]),
        (7, "ildiz-(f(x))=0 --- ildiz ostini nolga tenglash",
         [27, 28, 29, 30, 31, 32, 33, 34, 35]),
        (8, "Kub ildizli (toq darajali) tenglama --- ODZ "
            "cheklovsiz",
         [38, 40, 42, 45, 100]),
        (9, "Toq ildiz manfiy qiymatga teng bo'lishi mumkin", [5]),
        (10, "Ikkala ildiz ODZ dan biri chiqib ketishi",
         [66, 67, 68, 69, 70]),
    ]),
    (2, [
        (1, "Ikki marta kvadratga oshirish (ikki radikal)",
         [72, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 111]),
        (2, "Yangi o'zgaruvchi t=ildiz-x (kvadrat tenglamaga "
            "keltirish)",
         [48, 49, 56, 57, 58, 107, 108]),
        (3, "Takrorlanuvchi ifodani almashtirish t=f(x) (radikal "
            "ostidagi)",
         [61, 62, 63, 64, 65,
          86, 87, 88, 89, 90]),                    # TEMPORARY
        (4, "ildiz-A+ildiz-B=c --- qo'shib kvadratga oshirish "
            "(o'rta had bilan)",
         [71, 73, 74, 103, 104, 109, 110]),        # 103,104 TEMPORARY
        (5, "Kasr ildiz ostida --- ildiz-(f/g)=a",
         [8, 9, 10, 59, 60]),
        (6, "Kub ildizli almashtirish t=kub-ildiz-x", [105, 106]),
        (7, "Ikki hadli ildiz-tenglama, ildiz ostida bir xil "
            "to'rtburchak",
         [101, 102]),
        (8, "Almashtirishdan so'ng manfiy ildizni rad etish",
         [51, 52, 53, 54, 55]),
    ]),
]
