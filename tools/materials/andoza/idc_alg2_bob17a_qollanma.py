# -*- coding: utf-8 -*-
"""IDC-2 17-mavzusi, A-qism: FUNKSIYA SOHASI VA GRAFIGI.

Kitobning 243--255-beti, 110 masaladan 78 tasi. Ko'chirma ---
`oquv_materiallari/matematika/IDC2_alg_17-mavzu_asl.tex`.

Bazada mavzu topic 97 ("Funksiya tushunchasi va uning xossalari"),
qism mavzular 98 va 100. `TOPIC = 205` --- nazariya fayllaridagi
eski raqam (16-mavzuda ham shu ishlatilgan).

Qamrov: 1--30 (grafikdan funksiyani tanish), 31--70 va 105--110
(qiymatlar sohasi), 103--104 (modullar yig'indisining eng kichik
qiymati). 71--102 --- B-qismda (teskari funksiya).

TEKSHIRUV: 110/110 masala kitob kaliti bilan mos
(`scratchpad/.../i2m17/`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 1--30 --- BERILGAN GRAFIKKA ko'ra funksiya formulasini
    tanlash (parallel ko'chirish va cho'zish). Bazada "grafik
    almashtirishlari" node i YO'Q; hozircha 100-qism mavzusining
    tegishli funksiya oilasiga eng yaqin node lari ostida
    (1--5 kvadrat, 6--10 chiziqli/modul, 11--15 hosila,
    16--20 ildiz, 21--25 ko'rsatkichli, 26--30 kasr).
  * 103, 104 --- $|x-a_1|+...+|x-a_n|$ yig'indisining eng kichik
    qiymati (mediana). Node YO'Q; hozircha 100/3 ostida.
"""

TOPIC = 205   # nazariya fayllaridagi eski raqam; baza topic 97

IQTIDORLI = set(range(101, 111))

VAQTINCHA = tuple(range(1, 31)) + (103, 104)

QISMLAR = [
    (1, [
        (7, "Chiziqli funksiya qiymatlar sohasi", [31, 32]),
        (8, "Kvadrat funksiya qiymatlar sohasi (uchi orqali)",
         [33, 34, 35, 36, 37]),
        (10, "Ildizli funksiya qiymatlar sohasi",
         [38, 39, 40, 41, 56, 57, 58, 59, 60]),
        (11, "Modulli funksiya qiymatlar sohasi",
         [42, 43, 44, 45, 51, 52, 53, 54, 55, 66, 67, 68, 69, 70]),
        (9, "Kasr funksiya qiymatlar sohasi",
         [46, 47, 48, 49, 50, 61, 62, 63, 64, 65,
          105, 106, 107, 108, 109, 110]),
    ]),
    (2, [
        (2, "Kvadrat funksiya monotonlik oraliqlari",
         [1, 2, 3, 4, 5]),
        (1, "Chiziqli funksiya monotonligi (k ishorasi)",
         [6, 7, 8, 9, 10]),
        (5, "Hosila bilan o'sish oralig'i", [11, 12, 13, 14, 15]),
        (9, "Ildiz funksiya monotonligi", [16, 17, 18, 19, 20]),
        (6, "Ko'rsatkichli funksiya monotonligi",
         [21, 22, 23, 24, 25]),
        (8, "Kasr funksiya monotonligi", [26, 27, 28, 29, 30]),
        (3, "Funksiya nollari (kvadrat)", [103, 104]),
    ]),
]
