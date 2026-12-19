# -*- coding: utf-8 -*-
"""Matematika vebinari misollari — 20 ta.

Tanlov manbasi: **Milliy sertifikatda tushgan original savollar**.
Bazada `source_pdf` maydoni «Milliy sertifikat...» bilan boshlanadigan
savollargina olindi — hech bir misol qo'llanma yoki mashq to'plamidan
emas, hammasi imtihonda haqiqatan tushgan.

Qo'shimcha filtrlar:

    status = 'qc_passed'      — sifat nazoratidan o'tgan
    answer_kind = 'mcq'       — to'rt variantli
    figure_kind = 'none'      — chizmasiz (slaydda rasm kerak emas)
    qc_answer = qc_visual = 'pass'

Har misol Milliy sertifikat variantining aniq savol o'rniga qo'yilgan:

    1-2    Sonlar va amallar
    3-13   Algebraik shakl almashtirishlar
    14-19  Tenglama va tengsizliklar
    20-21  Funksiyalar
    22-23  Matematik analiz asoslari
    24-30  Geometriya
    31-32  To'plam, kombinatorika, ehtimollar
    33-35  Geometriya (moslashtirish)
    36-45  Ochiq savollar

Qiyinlik: 2 oson · 18 qiyin. Barcha javoblar qo'lda qayta hisoblab
tekshirilgan.

    (topic_id, mavzu, savol_id, daraja, savol_o'rni, qadamlar)

Slaydda yechim ko'rsatilmaydi (ustoz jonli ishlaydi), shuning uchun
`qadamlar` bo'sh — notiq uchun kalit fikr `IZOH` da.
"""

MISOLLAR = [
 (178, "Foiz va nisbat", 12679, "oson", "1-savol", []),
 (174, "Sonning xona soni", 13331, "qiyin", "2-savol", []),
 (181, "Qisqa ko'paytirish", 16283, "oson", "3-savol", []),
 (184, "Ko'paytuvchilarga ajratish", 17045, "qiyin", "4-savol", []),
 (186, "Kub ildiz", 13364, "qiyin", "5-savol", []),
 (213, "Geometrik progressiya", 15654, "qiyin", "7-savol", []),
 (215, "Ketma-ketliklar", 14606, "qiyin", "8-savol", []),
 (218, "Trigonometrik ayniyat", 14715, "qiyin", "9-savol", []),
 (190, "Yuqori darajali tenglama", 11853, "qiyin", "12-savol", []),
 (194, "Ko'rsatkichli tenglama", 6823, "qiyin", "14-savol", []),
 (200, "Modulli tengsizlik", 6868, "qiyin", "18-savol", []),
 (199, "Ko'paytuvchili tengsizlik", 16546, "qiyin", "19-savol", []),
 (209, "Funksional tenglama", 10532, "qiyin", "20-savol", []),
 (226, "Hosila", 9074, "qiyin", "22-savol", []),
 (230, "Aniq integral", 10343, "qiyin", "23-savol", []),
 (235, "Kvadrat va diagonal", 8266, "qiyin", "24-savol", []),
 (236, "To'g'ri burchakli uchburchak", 10545, "qiyin", "25-savol", []),
 (256, "Shar va konus", 9507, "qiyin", "28-savol", []),
 (257, "To'plamlar", 12905, "qiyin", "31-savol", []),
 (260, "Ehtimollar", 15122, "qiyin", "32-savol", []),
]


# Slaydda ko'rsatish tartibi osondan qiyinga qarab quriladi. Quyidagi
# juftliklar shu tartib tuzilgandan keyin o'rin almashtiriladi
# (1 dan boshlab sanaladi) — ustoz so'ragan tartib shunday.
ALMASHTIRISH = [(2, 3)]


# Notiq uchun kalit fikrlar. Slaydda ko'rinmaydi — faqat izohlar
# maydonida turadi.
IZOH = {
 12679: "Ikki bosqichli foiz. «Qolgan pul» — 40 %, undan 30 % olinadi. "
        "Ko'pchilik 30 % ni butun maoshdan hisoblab, 4 500 000 deb xato "
        "qiladi. Shu tuzoqni ovoz chiqarib aytib o'ting.",
 13331: "Sanamang — tub ko'paytuvchilarga ajrating. Ikkilar va "
        "beshlar soni teng chiqadi, ular birlashib o'nning "
        "darajasini beradi, qolgan uchlar esa oldidagi kichik sonni "
        "hosil qiladi. «Nechta nol bor?» degan savolni bering.",
 16283: "To'la kvadratni ko'rish mashqi: birinchi uchta had — "
        "qavs ichidagi ayirmaning kvadrati. Ortib qolgan sonni "
        "alohida qo'shasiz, tamom. Qavsni ochib hisoblash ham "
        "to'g'ri javob beradi, lekin uch barobar ko'p vaqt oladi.",
 17045: "Sofi Jermen ayniyati: to'rt marta y ning to'rtinchi darajasi "
        "qo'shuv bir ikkita ko'paytuvchiga ajraladi. Bu yerda y — "
        "ikkining yigirma to'rtinchi darajasi. Katta daraja "
        "ko'rsangiz, ko'rsatkichni to'rtga bo'lib ko'ring.",
 13364: "Klassik usul: yig'indini s deb belgilab, kubga ko'taring. "
        "s kubi 108 qo'shuv 18 s ga teng chiqadi, s = 6 osongina "
        "topiladi. Kalkulyator bilan urinish — vaqt yo'qotish.",
 15654: "Kvadratlar yig'indisini ikkita qavsning ko'paytmasi "
        "ko'rinishida yozish butun masalani ochadi. «Kamayuvchi» "
        "so'zi maxrajni yarimga tenglashtiradi.",
 14606: "Har bir kasr birdan ozgina katta. Beshtasini birga bo'lib "
        "yozsangiz, qoldiqlar teleskopik yig'indi beradi: o'ttizdan "
        "bir — beshdan bir ayiruv oltidan bir.",
 14715: "Ikki qadam: avval sinus va kosinus ko'paytmasini toping, "
        "keyin oltinchi darajalar yig'indisi ayniyatini eslang. "
        "Umumiy maxrajga keltirish — birinchi harakat.",
 11853: "Ko'paytuvchilarni to'g'ri juftlang: bir bilan to'rt, "
        "minus ikki bilan yetti — ikkalasi ham bir xil kvadrat uchhad "
        "beradi. Noto'g'ri juftlash — eng ko'p uchraydigan xato.",
 6823: "Bir jinsli tenglama. Ikkala tomonni yigirma beshning "
       "darajasiga bo'ling va yangi o'zgaruvchi kiriting. «Nechta "
       "ildiz?» degan savolga yangi o'zgaruvchi musbat bo'lishi "
       "shartini tekshirmasdan javob bermang.",
 6868: "Ikki qavat modul — ichkaridan tashqariga. Ichki modul ikki "
       "bilan o'n ikki orasida bo'ladi, keyin ikkita oraliq chiqadi. "
       "Butun yechimlarni sanashda chegaralarni unutmang.",
 16546: "Guruhlash: ko'rsatkichli ifodani va to'qqizni qavsdan "
        "chiqarsangiz, ikkita ko'paytuvchi ko'rinadi. Ko'rsatkichli va "
        "kvadrat ifoda bitta tengsizlikda turganda — doim guruhlashga "
        "urining.",
 10532: "Almashtirish usuli: x o'rniga ikki bo'linadi x qo'yib, "
        "ikkinchi tenglama hosil qilinadi. Ikkitasidan sistema tuzib "
        "funksiya topiladi. Bu usul har yili tushadi.",
 9074: "Modul ostidagi ifodaning ishorasini avval tekshiring: berilgan "
       "nuqtada manfiy chiqadi, demak modul minus bilan ochiladi. "
       "Ishorani tekshirmay hosila olish — tayyor xato.",
 10343: "Ko'paytmani differensiallash teskarisiga: integral ostidagi "
        "ifoda x bilan funksiya ko'paytmasining hosilasi. Shuni "
        "ko'rgan zahoti masala bir qatorda hisoblanadi.",
 8266: "Chizmasiz masala — doskada o'zingiz chizing. Diagonalni "
       "abssissa o'qiga qo'ying, markazdan yarim diagonal chiqadi. "
       "Koordinata usuli geometriyada eng ishonchli yo'l.",
 10545: "Ikki mediana — ikki tenglama. Qo'shsangiz katetlar "
        "kvadratlarining yig'indisi, ayirsangiz ayirmasi chiqadi. "
        "«Sistemani qo'shib-ayirish» — shu turkumning kaliti.",
 9507: "Sharga ichki chizilgan eng katta konus balandligi radiusning "
       "uchdan to'rt qismiga teng — buni yodda saqlash kerak. "
       "Shartda pi uchga tenglashtirilgani javobni butun qiladi.",
 12905: "«To'ldiruvchi» qaysi to'plamga nisbatan olinishini aniqlang — "
        "universum sifatida barcha to'plamlar birlashmasi olinadi. "
        "Shuni belgilamasdan boshlash — eng ko'p xato.",
 15122: "Toq son bo'lishi uchun oxirgi raqam bir yoki to'qqiz. "
        "Birinchi raqam nolga teng bo'lolmaydi — shuning uchun "
        "sanashni oxirgi xonadan boshlang.",
}
