# -*- coding: utf-8 -*-
"""IDC-2 ning 16-mavzusi, 2-hujjat (16b): FUNKSIYALAR
KOMPOZITSIYASI VA FUNKSIONAL TENGLAMALAR.

Kitobning 16-mavzusi bazadagi ikkita boshqa-boshqa mavzuga
tegishli (izohni 16a hujjatida ko'ring). Bu hujjat kompozitsiya
va funksional tenglamalarga oid masalalarni oladi:
1--30, 66, 67, 86--116, 119, 120 (jami 65).

Mavzu "Funksiyalar kompozitsiyasi va funksional tenglamalar"
(bazada topic 101, qism mavzular 108 va 109). `TOPIC = 209` ---
nazariya fayllaridagi eski raqam
(`materials/qoidalar/topic-209-qism-1.tex`, `-qism-2.tex`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam --- bazadagi
`method_types."order"`. Nomlar BAZADAN olindi; faqat xavfsiz
belgilarga almashtirildi (16a dagi izohga qarang).

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:

  * 1--5, 23--30 --- BERILGAN f(x) uchun f(a) ni bevosita
    hisoblash (shu jumladan to'liq kvadrat/kub ko'rinishiga
    keltirib irratsional argumentda). Bazada "funksiya
    qiymatini hisoblash" uchun kanonik node YO'Q; hozircha
    108/1 ostida.
  * 11--15 --- BO'LAKLI berilgan funksiya qiymati. Node yo'q;
    hozircha 108/1 ostida.
  * 108, 109 --- g funksiyasining KO'P KARRA kompozitsiyasi.
    108/5 f ning o'z-o'ziga kompozitsiyasi haqida; hozircha
    108/5 ostida (119, 120 esa unga to'g'ridan-to'g'ri mos).
  * 86--88 --- ko'rsatkichli funksiyada koeffitsientni topish.
    109/6 multiplikativ tenglama haqida; hozircha 109/6 ostida.
  * 110--112 --- f(x) va f(1-x) ning yig'indisi (juftlab
    guruhlash). 109/3 f(x) va f(-x) haqida; hozircha 109/3
    ostida.
  * 113, 114 --- kasrni ayirmaga yoyib TELESKOPIK yig'indi.
    Node yo'q; hozircha 109/8 ostida.

106--116, 119, 120-masalalar kitobda "Iqtidorli o'quvchilar
uchun" bo'limida.
"""

TOPIC = 209   # nazariya fayllaridagi eski raqam; baza topic 101

IQTIDORLI = set(range(106, 117)) | {119, 120}

VAQTINCHA = (tuple(range(1, 6)) + tuple(range(11, 16))
             + tuple(range(23, 31)) + (86, 87, 88, 108, 109)
             + tuple(range(110, 115)))

QISMLAR = [
    (1, [
        (1, "f(g(a)) sonli qiymati",
         [7, 8, 9] + list(range(1, 6)) + list(range(11, 16))
         + list(range(23, 31))),              # 1-5, 11-15, 23-30 TEMP
        (2, "g(f(a)) sonli qiymati (tartib muhim)", [6, 10]),
        (5, "f(f(x)) --- o'z-o'ziga kompozitsiya",
         [108, 109, 119, 120]),               # 108, 109 TEMP
        (6, "Almashtirishdan f(x) ni tiklash",
         list(range(16, 23)) + [115, 116]),
    ]),
    (2, [
        (3, "f(x)+f(-x) yig'indisini topish",
         [106, 107, 110, 111, 112]),          # 110-112 TEMP
        (4, "af(x)+bf(-x)=g(x) sistemasini yechish", [66, 67]),
        (5, "Additiv (Koshi) tenglamadan qiymat", [101, 102, 103]),
        (6, "Multiplikativ tenglamadan qiymat",
         [92, 93, 94, 98, 99, 100, 86, 87, 88]),  # 86-88 TEMP
        (7, "Rekurrent bog'lanishdan qiymat",
         [89, 90, 91, 104, 105]),
        (8, "Qiymat qo'yib f(1) ni topish",
         [95, 96, 97, 113, 114]),             # 113, 114 TEMP
    ]),
]
