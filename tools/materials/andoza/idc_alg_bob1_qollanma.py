# -*- coding: utf-8 -*-
"""IDC-1 ning 1-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Geometriya qo'llanmasida bitta bob bitta qism mavzuga tegishli edi va
guruhlash faqat misol turi darajasida bo'lardi. Bu yerda mavzu TO'RTTA
qism mavzuni qoplaydi (bazadagi 170-mavzu, 1--4-qismlar), shuning uchun
qo'llanma ikki bosqichda quriladi:

    qism mavzu  →  misol turi  →  masalalar (KITOB TARTIBIDA)

TAKSONOMIYA BITTA. Tur nomlari ATAYLAB to'qilmaydi: bazada (va
Excelda) 170-mavzu uchun 40 ta usul turi allaqachon bor va qo'llanma
avvalo o'shalarga bog'lanadi — `usul` maydonida ularning
`method_types."order"` raqami turadi. Aks holda o'quvchi qo'llanmada
bir nomni, botda boshqa nomni ko'rardi.

Kitobda taksonomiyada YO'Q guruh uchraganda `usul=None` qo'yiladi:
`idc_alg_usul_qosh.py` bunday turlarni bazaga qo'shadi va
`scripts/excel_usul_sinxron.py` ularni Excelga ko'chiradi. Shu tariqa
kitob, baza va Excel bir xil ro'yxatni yuritadi.

Har masala aynan bir marta uchraydi — `idc_alg_qollanma.py` buni
tekshiradi va uzilish bo'lsa yasashni to'xtatadi.
"""

# Bazadagi mavzu: 170 "Natural sonlar va ular ustida amallar"
TOPIC = 170

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (1, "Sonni xona qo'shiluvchilariga yoyish",
         [76, 77, 78, 79, 80]),
        (None, "Xona qo'shiluvchilari yig'indisidan sonni tiklash",
         [71, 72, 73, 74, 75]),
        (None, "Xonalar soni bo'yicha natural sonlarni sanash", [86]),
        (10, "10 ga ko'paytirishda xonalar siljishi", [104]),
    ]),
    (2, [
        (1, "Amallar tartibi (ko'paytirish oldin)",
         [1, 2, 3, 4, 5, 6, 7, 18]),
        (2, "Qavsli ifodani hisoblash",
         [8, 9, 10, 13, 14, 15, 16, 17, 19, 20]),
        (10, "Ichma-ich qavsli ifoda", [11]),
        (7, "Bo'lish va ko'paytirish aralash ifoda", [12]),
        (None, "Yig'indini ko'paytmaga almashtirib hisoblash",
         [21, 22, 23, 24, 25, 26]),
        (5, "Qo'shishda qulay guruhlash", [31, 32, 33, 34, 35]),
        (3, "Distributivlik bilan qulay hisoblash",
         [36, 37, 38, 39, 40, 41, 42, 43, 44, 45]),
        (None, "Narx va miqdorga oid matnli masalalar",
         [46, 47, 48, 49, 50, 51]),
        (None, "Harakat va ish unumdorligiga oid masalalar",
         [52, 53, 54, 55, 56]),
        (None, "Amal natijasidan noma'lum komponentni tiklash",
         [57, 58, 59, 60]),
        (None, "Har bir qo'shiluvchi o'zgarganda yig'indining o'zgarishi",
         [91, 92, 93, 94]),
        (None, "Taqsimlash va tenglashtirishga oid masalalar", [99]),
        (None, "Ikki noma'lumli matnli masalalar", [103, 105]),
    ]),
    (3, [
        (1, "Raqamlardan eng katta sonni tuzish", [82, 84]),
        (2, "Raqamlardan eng kichik sonni tuzish", [85]),
        (5, "Takrorlanmas raqamli sonlar sonini sanash", [90, 97]),
        (9, "Raqamlari har xil ikki xonali sonlar soni", [89]),
        (None, "Barcha raqamlardan takrorlamasdan son tuzish", [88]),
        (None, "Chapdan o'ngga va o'ngdan chapga bir xil o'qiladigan sonlar",
         [83]),
        (None, "Berilgan shartga ko'ra eng kichik sonni topish", [81, 87]),
        (None, "Raqamlarni o'chirib eng katta sonni hosil qilish", [100]),
    ]),
    (4, [
        (1, "1 dan n gacha natural sonlar yig'indisi", [98, 101]),
        (4, "Toq sonlar yig'indisi", [102]),
        (10, "Yig'indi berilgan — hadlar sonini topish", [27, 28, 29, 30]),
        (None, "Qo'sh tengsizlikni qanoatlantiruvchi natural sonlar",
         [61, 62, 63, 64, 65]),
        (None, "Ketma-ket sonlar qatorida nechta son borligi",
         [66, 67, 68, 69, 70]),
        (None, "Ketma-ket sonlarni yozganda hosil bo'lgan raqamlar soni",
         [95, 96, 109]),
        (None, "Raqamlar yig'indisi va o'chirishga oid murakkab masalalar",
         [106, 110]),
        (None, "Yig'indisi berilgan sonlarning ko'paytmasi", [108]),
        (None, "Kalendar va haftaning kunlariga oid masala", [107]),
    ]),
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi ostidagi masalalar.
# Qo'llanmada ular o'z qism mavzusiga tarqaladi, lekin belgisi qoladi.
IQTIDORLI = set(range(101, 111))
