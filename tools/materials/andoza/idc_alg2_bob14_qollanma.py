# -*- coding: utf-8 -*-
"""IDC-2 ning 14-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Matnli masalalar (1-qism)". Kitobdagi bu bob YAGONA
canonical mavzuga tushmaydi: u o'rta arifmetik/geometrik,
sonlarning raqamlari va foiz masalalarini birga beradi. Eng
ko'p qamrovni beruvchi canonical mavzu --- bazadagi topic 70
"Nisbat, proporsiya, qism va foiz" (qism mavzular 29--32).
`TOPIC = 178` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-178-qism-1..4.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN AYNAN olindi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * O'RTA ARIFMETIK va O'RTA GEOMETRIK --- eng katta bo'shliq.
    Butun bazada "o'rta arifmetik" nomli node YO'Q, "o'rta
    geometrik" esa faqat geometrik progressiya ichida
    (topic 105 / qism 116 / usul 4) bor. Shu sababli:
      1--6, 10--12, 16--18, 95--97 --> 29/6 (yig'indi berilgan);
      7--9, 13--15 --> 29/5 (ayirma berilgan);
      22--31, 89--94, 98--100 --> 29/8 (o'rta proporsional);
      32--34 --> 29/2 (nisbatni soddalashtirish).
  * 19--21, 35--37 --- OG'IRLIKLI o'rtacha (guruhlar bo'yicha).
    Canonical node YO'Q; hozircha 32/9 (aralashma ulushi)
    ostida --- matematik tuzilishi aralashma masalasi bilan
    bir xil.
  * 38--52 --- sonning RAQAMLARI bilan bog'liq masalalar.
    Canonical joyi: topic 62 / qism mavzu 1 ("Raqam va xona
    tushunchasi"), ya'ni BOSHQA mavzuda. Bitta hujjat bitta
    mavzuga tegishli bo'lgani uchun hozircha 29/9 (tenglamaga
    keltiriladigan proporsiya) ostida --- 50--52 haqiqatan
    proporsiya, 38--49 esa TEMPORARY_MAPPING.

95--100-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 178   # nazariya fayllaridagi eski raqam; baza topic 70

IQTIDORLI = set(range(95, 101))

VAQTINCHA = (tuple(range(1, 38)) + tuple(range(38, 50))
             + tuple(range(89, 101)))

QISMLAR = [
    (1, [
        (2, "Nisbatni soddalashtirish", [32, 33, 34]),
        (5, "Nisbat va sonlar ayirmasi berilgan",
         [7, 8, 9, 13, 14, 15]),
        (6, "Nisbat va sonlar yig'indisi berilgan",
         [1, 2, 3, 4, 5, 6, 10, 11, 12, 16, 17, 18,
          95, 96, 97]),
        (8, "O'rta proporsional (uzluksiz proporsiya)",
         [22, 23, 24, 25, 26, 27, 28, 29, 30, 31,
          89, 90, 91, 92, 93, 94, 98, 99, 100]),
        (9, "Tenglamaga keltiriladigan proporsiya",
         [38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49,
          50, 51, 52]),                       # 38-49 TEMP
        (10, "Nisbatning bir hadi berilganda ikkinchisini topish",
         [53, 54, 55]),
    ]),
    (2, [
        (7, "Tezlik va vaqtning teskari bog'lanishi",
         [86, 87, 88]),
    ]),
    (3, [
        (1, "Sonning foizini topish", [56, 57, 58]),
        (2, "Foizidan butun sonni topish", [77, 78, 79]),
        (3, "Bir son ikkinchisining necha foizi", [71, 72, 73]),
        (8, "Bir son ikkinchisidan necha foiz ko'p/kam",
         [59, 60, 61]),
    ]),
    (4, [
        (3, "Ketma-ket oshirish va kamaytirish", [63, 64, 69]),
        (4, "Ikki marta ketma-ket oshirish", [62, 68, 70]),
        (5, "Oshirishdan keyin dastlabki sonni topish", [66, 67]),
        (6, "Kamaytirishdan keyin dastlabki sonni topish", [65]),
        (7, "Ketma-ket o'zgarishning natijaviy foizini topish",
         [80, 81, 82, 83, 84, 85]),
        (8, "Murakkab foiz (yillik daromad)", [74, 75, 76]),
        (9, "Aralashma/eritmadagi ulush foizi",
         [19, 20, 21, 35, 36, 37]),           # hammasi TEMP
    ]),
]
