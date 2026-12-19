# -*- coding: utf-8 -*-
"""IDC-2 ning 16-mavzusi, 1-hujjat (16a): FUNKSIYA TUSHUNCHASI VA
XOSSALARI.

Kitobning 16-mavzusi ("Funksiya (1-qism)", 228--240-bet, 120
masala) bazadagi IKKITA boshqa-boshqa mavzuga tegishli, shu
sababli qo'llanmada ikkiga bo'linadi. Ko'chirma BITTA ---
kitobga sodiq; hujjatlar uning bo'laklarini oladi. Yangi node
YARATILMADI (§6). IDC-1 ning 10-mavzusi va IDC-2 ning
15-mavzusidagi qaror bilan bir xil yondashuv.

Bu hujjat aniqlanish sohasi, juft-toqlik va grafikni o'qishga
oid masalalarni oladi: 31--65, 68--85, 117--118 (jami 55).

Mavzu "Funksiya tushunchasi va uning xossalari" (bazada topic
97, qism mavzular 98, 99 va 100). `TOPIC = 205` --- nazariya
fayllaridagi eski raqam (`materials/qoidalar/topic-205-qism-1.tex`,
`-qism-2.tex`, `-qism-3.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi; faqat
`\\usul{}{...}` matematik rejimdan tashqarida terilgani uchun
`>`, `<`, `_`, `^` va Unicode belgilar (≠, ≥, −, —) xavfsiz
yozuvga almashtirildi. Ma'no o'zgarmadi.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 71--85 --- BERILGAN GRAFIKDAN qiymat o'qish, tenglama va
    tengsizlik yechish. Bazada "funksiya grafigini o'qish" uchun
    kanonik node YO'Q (eng yaqini 100/11 --- grafik Ox o'qini
    kesish nuqtalari soni). O'n beshtasi ham hozircha 100/11
    ostida. Bu mavzuning eng katta bo'shlig'i.
  * 32, 33, 38 --- MODUL qatnashgan aniqlanish sohasi. 98/1 va
    98/2 modulsiz holat uchun yozilgan; hozircha o'sha ikki
    node ostida.
  * 39 --- ICHMA-ICH ildiz. Node yo'q; hozircha 98/2 ostida.
  * 117, 118 --- PARAMETRLI aniqlanish sohasi (diskriminant
    sharti). 98/6 parametrsiz holat haqida; hozircha 98/6
    ostida.
  * 68--70 --- juft va toq funksiyalardan tuzilgan h(x) ning
    qiymati. Node yo'q; hozircha 99/6 ostida.

117--118-masalalar kitobda "Iqtidorli o'quvchilar uchun"
bo'limida (u 106-masaladan boshlanadi).
"""

TOPIC = 205   # nazariya fayllaridagi eski raqam; baza topic 97

IQTIDORLI = {117, 118}

VAQTINCHA = (32, 33, 38, 39) + tuple(range(68, 71)) + \
    tuple(range(71, 86)) + (117, 118)

QISMLAR = [
    (1, [
        (2, "Kvadrat ildiz ostidagi ifoda manfiy emas",
         [34, 35, 38, 39]),                   # 38, 39 TEMP
        (4, "Kvadrat uchhad ildiz ostida (interval usuli)",
         [36, 37, 40]),
        (6, "Maxrajda kvadrat uchhad (nollarni chiqarish)",
         [31, 117, 118]),                     # 117, 118 TEMP
        (1, "Kasr funksiya aniqlanish sohasi (maxraj noldan "
            "farqli)", [32, 33]),             # hammasi TEMP
    ]),
    (2, [
        (1, "Juftlikni ta'rif bo'yicha tekshirish",
         [41, 44, 45, 51, 52, 53, 54]),
        (2, "Toqlikni ta'rif bo'yicha tekshirish",
         [42, 43, 46, 49]),
        (3, "Na juft na toq ekanini aniqlash", [55, 56, 57, 60]),
        (4, "Ko'phadning juftligi daraja bo'yicha", [61, 62]),
        (5, "Toq funksiya qiymati: f(-a) teng -f(a)",
         [63, 64, 65]),
        (6, "Juft funksiya qiymati: f(-a) teng f(a)",
         [68, 69, 70]),                       # hammasi TEMP
        (7, "Kasr funksiya juft/toqligi", [47, 48, 50, 58, 59]),
    ]),
    (3, [
        (11, "Grafik Ox o'qini kesish nuqtalari soni",
         list(range(71, 86))),                # hammasi TEMP
    ]),
]
