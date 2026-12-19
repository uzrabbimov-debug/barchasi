# -*- coding: utf-8 -*-
"""IDC-2 ning 11-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Arifmetik progressiya" (bazada topic 103, qism mavzular
112 va 113). `TOPIC = 211` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-211-qism-1.tex`, `-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi (belgilar
LaTeX uchun so'z bilan yozildi).

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 76--85 --- ikki son orasiga had qo'yish (arifmetik
    interpolatsiya). Canonical joyi: topic 104 / qism mavzu 115 /
    usul 1. Bitta hujjat bitta mavzuga tegishli bo'lgani uchun
    hozircha 112/2 va 113/3 ostida.
  * 86--95 --- amaliy (matnli) masalalar. Canonical joyi:
    topic 104 / qism 115 / usul 2 va 8; hozircha 112/1 ostida.
  * 109, 110 --- berilgan ORALIQDAGI hadlar SONI. Canonical
    node YO'Q (112/10 faqat birinchi manfiy had haqida);
    hozircha 112/10 ostida.
  * 121, 122 --- teleskopik yig'indi. Canonical node YO'Q;
    hozircha 113/3 ostida.
  * 124 --- kubik tenglama ildizlari AP tashkil etishi.
    Canonical node YO'Q; hozircha 112/5 ostida.

121--127-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 211   # nazariya fayllaridagi eski raqam; baza topic 103

IQTIDORLI = set(range(121, 128))

VAQTINCHA = (tuple(range(76, 96)) + (109, 110, 121, 122, 124))

QISMLAR = [
    (1, [
        (1, "n-hadni formula bilan topish",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 26,
          41, 42, 43, 44, 45, 46, 47, 48, 49, 50,
          86, 87, 88, 89, 90, 91, 92, 93, 94, 95]),   # 86-95 TEMP
        (2, "Ayirmani (d) ikki had orqali topish",
         [15, 19, 76, 77, 84, 85]),                    # 76-85 TEMP
        (3, "Birinchi hadni (a1) topish", [11, 16, 20, 21]),
        (4, "Had tartib raqamini (n) topish",
         [31, 32, 33, 34, 35, 36, 37, 38, 39, 40]),
        (5, "Xarakteristik xossa (o'rta had)",
         [71, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105,
          123, 124, 127]),                             # 124 TEMP
        (6, "Uch son AP tashkil etishi sharti", [72, 73, 74, 75]),
        (8, "Ikki had orqali a1 va d ni topish (sistema)",
         [12, 14, 17, 18, 23, 28, 29, 116, 126]),
        (9, "a-n = pn+q ko'rinishdagi ketma-ketlik (d = p)",
         [56, 57, 58, 59, 60, 61, 62, 63]),
        (10, "Birinchi manfiy hadni aniqlash (tengsizlik)",
         [64, 65, 106, 107, 108, 109, 110, 111, 112, 113, 114]),
    ]),
    (2, [
        (1, "Teng indeksli hadlar yig'indisi xossasi", [25]),
        (2, "Chetdan simmetrik hadlar yig'indisi tengligi", [125]),
        (3, "Ikki had orasidagi bog'lanish (d ma'lum)",
         [78, 79, 80, 81, 82, 83, 121, 122]),          # hammasi TEMP
        (4, "Ikki uzoq had ayirmasidan d topish",
         [24, 27, 30, 51, 52, 53, 54, 55, 115]),
        (5, "Teng oraliqli uch had yig'indisi = 3 marta o'rta had",
         [69, 70, 120]),
        (6, "Chetki hadlar yig'indisidan o'rta hadni topish",
         [22, 66, 117, 118]),
        (7, "Indekslar yig'indisi teng juftliklar tengligi",
         [67, 68, 119]),
    ]),
]
