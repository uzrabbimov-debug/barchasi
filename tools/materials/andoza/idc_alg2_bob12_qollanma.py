# -*- coding: utf-8 -*-
"""IDC-2 ning 12-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Arifmetik progressiya yig'indisi" (bazada topic 104, qism
mavzular 114 va 115). `TOPIC = 212` --- nazariya fayllaridagi
eski raqam (`materials/qoidalar/topic-212-qism-1.tex`,
`-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 105--111 --- kvadratlar va kublar yig'indisi
    (1^2+2^2+... , 1^3+2^3+...). Bu arifmetik progressiya EMAS.
    Canonical node YO'Q; hozircha 114/3 ("dastlabki n ta natural
    son yig'indisi") ostida.
  * 113--117 --- ko'paytmalar yig'indisi (k(k+1), k(3k-1) va h.k.).
    Canonical node YO'Q; hozircha 115/3 ostida.
  * 118, 119 --- S_n larning o'zaro bog'lanishi (S_100, S_200 dan
    S_300; S_n=m, S_m=n). Canonical node YO'Q; hozircha 114/10.
  * 120, 121 --- doskadagi qatorlar qonuniyati (n-qatordagi eng
    kichik son). Canonical node YO'Q; hozircha 115/2.
  * 112 --- kvadrat tenglamaga keltiriladigan yig'indi
    (x natural). Hozircha 115/6.

112--121-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 212   # nazariya fayllaridagi eski raqam; baza topic 104

IQTIDORLI = set(range(112, 122))

VAQTINCHA = tuple(range(105, 122))

QISMLAR = [
    (1, [
        (1, "Chetki hadlar bilan yig'indi",
         [6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
          26, 27, 28, 29, 30, 69, 89, 90, 91, 92, 93]),
        (2, "a1 va d bilan yig'indi", [1, 2, 3, 4, 5]),
        (3, "Dastlabki n ta natural son yig'indisi",
         [56, 70, 71,
          105, 106, 107, 108, 109, 110, 111]),      # 105-111 TEMP
        (4, "Dastlabki toq sonlar yig'indisi", [57, 101]),
        (5, "Dastlabki juft sonlar yig'indisi", [58]),
        (6, "Yig'indi berilganda n ni topish",
         [20, 25, 81, 94, 102]),
        (7, "Yig'indi orqali had: a-n = S-n minus S-(n-1)",
         [53, 55]),
        (8, "S-n = An kvadrat + Bn dan a1 va d ni topish",
         [51, 52, 54]),
        (9, "Oraliqdagi hadlar yig'indisi",
         [36, 37, 38, 39, 40, 41, 42, 43, 44, 45,
          46, 47, 48, 49, 50]),
        (10, "Ikki yig'indidan a1 va d (sistema)",
         [16, 17, 18, 19, 21, 22, 23, 24, 31, 32, 33, 34, 35,
          83, 84, 85, 86, 87, 88, 118, 119]),       # 118,119 TEMP
    ]),
    (2, [
        (2, "Amaliy: qatordagi o'rinlar soni (n-had)",
         [72, 74, 75, 77, 120, 121]),               # 120,121 TEMP
        (3, "Amaliy: barcha qatorlardagi jami (yig'indi)",
         [73, 76, 113, 114, 115, 116, 117]),        # 113-117 TEMP
        (4, "Diapazonda songa karrali sonlar yig'indisi",
         [59, 61, 62, 63, 65]),
        (5, "Barcha ikki xonali sonlar yig'indisi", [64]),
        (6, "Yig'indi berilganda n ni topish (kvadrat tenglama)",
         [95, 96, 97, 98, 99, 112]),                # 112 TEMP
        (7, "S, a1, n dan oxirgi hadni topish", [100, 103, 104]),
        (8, "Amaliy: oshib boruvchi jamg'arma/to'lov",
         [60, 78, 79, 80, 82]),
        (9, "Ketma-ket sonlar yig'indisidan eng kichigini topish",
         [68]),
        (10, "Berilgan oraliqda karrali sonlar yig'indisi",
         [66, 67]),
    ]),
]
