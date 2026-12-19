# -*- coding: utf-8 -*-
"""IDC-2 ning 13-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Geometrik progressiya" (bazada topic 105, qism mavzular
116 va 117). `TOPIC = 213` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-213-qism-1.tex`, `-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi (pastki indeks va
daraja belgilari LaTeX uchun so'z/oddiy belgi bilan yozildi).

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * CHEKSIZ KAMAYUVCHI GP --- eng katta bo'shliq. Bazada bu
    mavzu uchun alohida qism mavzu ham, usul turi ham YO'Q
    (116 --- n-had/maxraj, 117 --- dastlabki n ta had yig'indisi).
    71--95, 121--125 shu sababli mavjud eng yaqin node ustiga
    qo'yildi:
      71--80, 91--95, 122--124 --> 117/1 (yig'indi formulasi);
      81--85 --> 116/11 (b-n = c marta q darajasi ko'rinishi);
      86--90 --> 117/6 (yig'indilar nisbatidan q);
      96--100 --> 117/9 (amaliy yig'indi; geometrik shakllar).
  * 31--35 --- ketma-ket UCHTA hadning ko'paytmasi (kub ildiz).
    Canonical node YO'Q (116/4 faqat ikkita had haqida);
    hozircha 116/4 ostida.
  * 66--68, 70 --- yig'indilar AYIRMASI orqali had
    ($S_n-S_{n-1}=b_n$). Canonical node YO'Q; hozircha 116/7
    va 116/2 ostida.
  * 102--104 --- ikki son orasiga bir nechta had qo'yish
    (geometrik interpolatsiya). Canonical node YO'Q; hozircha
    116/2 ostida. 101 (bitta had) esa 116/4 --- canonical.
  * 106--116 --- AP va GP ning ARALASH shartlari. Canonical
    node YO'Q; hozircha 116/5 ostida.
  * 119, 120 --- 3 ning darajalari butun qismi yig'indisi
    (117/8 faqat 2 ning darajalari haqida); hozircha 117/8.
  * 121, 125 --- GP va AP birgalikda / hadlar ko'paytmasini
    yig'indilar orqali ifodalash. Canonical node YO'Q;
    hozircha 116/5 va 116/4 ostida.

116--125-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
"""

TOPIC = 213   # nazariya fayllaridagi eski raqam; baza topic 105

IQTIDORLI = set(range(116, 126))

VAQTINCHA = (tuple(range(31, 36)) + (66, 67, 68, 70)
             + tuple(range(71, 101)) + tuple(range(102, 105))
             + tuple(range(106, 117)) + tuple(range(119, 126)))

QISMLAR = [
    (1, [
        (1, "n-hadni formula bilan topish",
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        (2, "Maxrajni (q) topish",
         [11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
          70, 102, 103, 104, 105]),          # 70, 102-104 TEMP
        (4, "Xarakteristik xossa (o'rta geometrik)",
         [21, 22, 23, 24, 25, 31, 32, 33, 34, 35,
          101, 116, 125]),                   # 31-35,116,125 TEMP
        (5, "Uch son GP tashkil etishi sharti",
         [36, 37, 38, 39, 40,
          106, 107, 108, 109, 110, 111, 112, 113, 114, 115,
          121]),                             # 106-115,121 TEMP
        (7, "Ikki had orasidagi bog'lanish",
         [26, 27, 28, 29, 30, 66, 67, 68]),  # 66-68 TEMP
        (8, "Had tartib raqamini topish", [69]),
        (11, "b-n = c marta q darajasi ko'rinishdan b1 va q",
         [51, 52, 53, 54, 55, 81, 82, 83, 84, 85]),  # 81-85 TEMP
    ]),
    (2, [
        (1, "Yig'indi formulasi (q birga teng emas)",
         [41, 42, 43, 44, 45, 56, 57, 58, 59, 60,
          71, 72, 73, 74, 75, 76, 77, 78, 79, 80,
          91, 92, 93, 94, 95, 122, 123, 124]),  # 71-80,91-95,
                                                # 122-124 TEMP
        (3, "Oxirgi had orqali yig'indi", [46, 47, 48, 49, 50]),
        (6, "Yig'indilar nisbatidan q ni topish",
         [61, 62, 63, 64, 65, 86, 87, 88, 89, 90]),  # 86-90 TEMP
        (8, "2 ning darajalari yig'indisi",
         [117, 118, 119, 120]),                      # 119,120 TEMP
        (9, "Amaliy: har qadamda q barobar ortishi (yig'indi)",
         [96, 97, 98, 99, 100]),                     # hammasi TEMP
    ]),
]
