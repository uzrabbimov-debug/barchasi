# -*- coding: utf-8 -*-
"""STEREOMETRIYA 1-mavzusi: FAZODA TO'G'RI CHIZIQ VA TEKISLIKLAR.

Kitobning 3--16-beti, 80 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_1-mavzu_asl.tex`.

Bazada mavzu topic 140 ("Fazoda to'g'ri chiziq va tekisliklar",
bo'lim "Stereometriya"), qism mavzular 188, 189, 190.
`TOPIC = 248` --- nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-248-qism-1..3.tex`).

Kitobning bu mavzusi FAQAT 2- va 3-qism mavzuga tegishli:
og'ma/proyeksiya/perpendikulyar (189) va ikki yoqli burchak
hamda uch perpendikulyar teoremasi (190). 1-qism mavzu (188 ---
parallellik va perpendikulyarlik alomatlari) bo'yicha kitobda
masala YO'Q, shuning uchun u hujjatga kiritilmadi. Yangi node
YARATILMADI (§6).

TAKSONOMIYA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi; `\\usul{}{...}`
matematik rejimdan tashqarida terilgani uchun tire belgisi
xavfsiz yozuvga almashtirildi. Ma'no o'zgarmadi.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI,
quyidagilar VAQTINCHA eng yaqin node ostida turibdi:

  * 26--35 --- tekislikning ikki tomonidagi (yoki bir
    tomonidagi) kesma va uning uchlarini bo'luvchi nuqtadan
    tekislikkacha masofa (trapetsiya o'rta chizig'i / nisbat).
    Bazada bu uchun node YO'Q; hozircha 189/3 ostida.
  * 16--25 --- AC va BD perpendikulyarlar, kesmaning
    tekislikdagi proyeksiyasi. Alohida node YO'Q; uzunlik
    so'ralganda 189/1, proyeksiya so'ralganda 189/2 ostida.
  * 51--60 --- bir nuqtadan tushirilgan IKKI og'ma uchlari
    orasidagi masofa. Node YO'Q; hozircha 189/8 ("teng
    og'malar va teng proyeksiyalar xossasi") ostida.
  * 73--75 --- uchburchakning tekislikdagi proyeksiyasi yuzi
    (S_pr = S*cos). 190/6 shu formulaga eng yaqin node.

ALOHIDA BELGI (§11, §12): 37-masala KEY_MISMATCH. Matn ham,
kalit ham AYNAN saqlangan, lekin masala SOURCE_VERIFIED deb
belgilanMAYDI --- tafsiloti `idc_ster_bob1_asl.py` izohida.
"""

TOPIC = 248   # nazariya fayllaridagi eski raqam; baza topic 140

# Kitobda "Iqtidorli o'quvchilar uchun" bo'limi yo'q.
IQTIDORLI: set = set()

VAQTINCHA = tuple(range(16, 36)) + tuple(range(51, 61)) \
    + tuple(range(73, 76))

QISMLAR = [
    (2, [
        (1, "Og'ma uzunligi (Pifagor bilan)",
         [2, 5, 9, 16, 19, 20, 22, 24, 25]),
        (2, "Proyeksiya uzunligini topish",
         [1, 3, 8, 11, 13, 15, 17, 18, 21, 23]),
        (3, "Perpendikulyar (nuqta-tekislik masofasi) uzunligi",
         [4, 12, 14] + list(range(26, 36))),   # 26--35 TEMP
        (6, "Burchak orqali masofa (perpendikulyar) topish",
         [6, 7, 10]),
        (4, "Og'ma va tekislik orasidagi burchak (tangens)",
         [38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50,
          61, 62]),
        (5, "Og'ma va proyeksiya orasidagi burchak (kosinus)",
         [36, 37, 39]),
        (8, "Teng og'malar va teng proyeksiyalar xossasi",
         list(range(51, 61))),                 # hammasi TEMP
    ]),
    (3, [
        (2, "Ikki yoqli burchakning chiziqli burchagi (ta'rif)",
         [63, 64, 65, 68, 69, 70]),
        (1, "Uch perpendikulyar haqidagi teorema (to'g'ri "
            "qo'llash)", [66, 67]),
        (6, "Ikki yoqli burchak - proyeksiya yuzi orqali",
         [71, 72, 73, 74, 75]),                # 73--75 TEMP
        (3, "Uch perpendikulyar teoremasi bilan masofa "
            "hisoblash", [76, 77, 78, 79, 80]),
    ]),
]
