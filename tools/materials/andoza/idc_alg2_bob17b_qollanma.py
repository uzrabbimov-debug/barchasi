# -*- coding: utf-8 -*-
"""IDC-2 17-mavzusi, B-qism: TESKARI FUNKSIYA.

Kitobning 243--255-beti, 110 masaladan 32 tasi (71--102).
Ko'chirma --- `oquv_materiallari/matematika/IDC2_alg_17-mavzu_asl.tex`.

Bazada mavzu topic 100 ("Teskari funksiya"), qism mavzular 106 va
107. `TOPIC = 100` --- bu topic ning o'zida qism mavzular bor,
shuning uchun eski raqam kerak emas.

TEKSHIRUV: 110/110 masala kitob kaliti bilan mos
(`scratchpad/.../i2m17/`). KEY_MISMATCH yo'q.

CHIZMA IZOHI: 96--100 da kitob funksiyaning formulasini bermaydi,
faqat grafigini beradi. Chizmalar skandagi tugun nuqtalar va
kitob kaliti bilan qayta tiklangan (RECONSTRUCTED_VECTOR;
tafsiloti ko'chirma modulining docstring ida).

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 81--85 --- kasr ifoda qisqargandan keyin CHIZIQLI bo'lib
    qoladigan funksiyaning teskarisi. Alohida node YO'Q;
    hozircha 106/2 ("kasr-chiziqli") ostida.
  * 101, 102 --- funksiya JADVAL ko'rinishida berilgan
    ($f(2)=4$ kabi) va teskari qiymatlar so'ralgan. Node YO'Q;
    hozircha 106/6 ostida.
"""

TOPIC = 100   # baza topic 100 ("Teskari funksiya")

IQTIDORLI = {101, 102}

VAQTINCHA = (81, 82, 83, 84, 85, 101, 102)

QISMLAR = [
    (1, [
        (1, "Chiziqli funksiya teskarisini topish",
         [71, 72, 73, 74, 75]),
        (2, "Kasr-chiziqli funksiya teskarisi",
         [76, 77, 78, 79, 80, 81, 82, 83, 84, 85]),
        (3, "Kvadrat funksiya teskarisi (soha cheklangan)",
         [86, 87, 88, 89, 90]),
        (6, "Teskari funksiya qiymati f(a) orqali",
         [91, 92, 93, 94, 95, 101, 102]),
    ]),
    (2, [
        (3, "f(a)=b dan teskari qiymatni topish",
         [96, 97, 98, 99, 100]),
    ]),
]
