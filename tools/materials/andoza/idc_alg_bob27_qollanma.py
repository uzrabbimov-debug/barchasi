# -*- coding: utf-8 -*-
"""IDC-1 ning 27-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Ildizli ifodalar" (reyestrda 186; bazada topic 78, qism
mavzular 54--57 --- 26-mavzu bilan bir xil taksonomiya bo'limi).

18--29 va 89--103-masalalar bu yerda YO'Q: kitobning 331 va
338--339-betlari skanga tushmagan.

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`.
"""

TOPIC = 186

# Skanga tushmagan bet tufayli SHARTI yo'q masalalar.
# 18--29 va 89--103: kitobning 338--339-betlari skanga tushmagan
# (shart to'qilmaydi -- qo'llanmaga kirmaydi).
YOQ = tuple(range(18, 30)) + tuple(range(89, 104))

QISMLAR = [
    (2, [
        (6, "Ildizli ikkihadlarni ko'paytirish",
         [1, 2, 3, 4, 6, 7, 8, 9]),
        (8, "Ildizli ikkihad kvadrati", [5, 10]),
        (3, "Ildiz ostidan ko'paytuvchini chiqarish",
         [11, 12, 13, 76, 77]),
        (7, "Qo'shma ifodalar ko'paytmasi", [14, 15, 16, 17]),
        (10, "Ko'p ildizli ifodani soddalashtirib yig'ish",
         [41, 42, 43, 44, 45, 78, 79, 80, 81, 82, 83, 84, 85,
          86, 87, 88]),
        (2, "Ildizlarni bo'lish",
         [46, 47, 48, 49, 50, 51, 52, 53, 54, 55]),
        (5, "Soddalashtirib o'xshash hadlarni yig'ish",
         [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40]),
        (9, "Ildizli ifoda darajasi", [104, 105, 112, 115]),
    ]),
    (1, [
        (2, r"$\sqrt{a^{2}}=|a|$ --- o'zgaruvchili ifoda",
         [56, 57, 58, 59, 60, 61]),
        (3, "Ta'rif sohasini hisobga olib soddalashtirish",
         [62, 63, 64, 65]),
    ]),
    (3, [
        (1, "Bitta ildizli maxrajni qutqarish", [66, 67, 68]),
        (4, r"Qo'shma bilan qutqarish: maxraj $\sqrt{a}-\sqrt{b}$",
         [69, 70, 71]),
        (5, r"Qo'shma bilan qutqarish: maxraj $\sqrt{a}+$ son",
         [72, 73, 74]),
        (8, "Ikki ildizli koeffitsiyentli maxraj",
         [75, 116, 117, 118]),
        (9, "Qutqarib sodda natija olish", [111, 113, 114]),
    ]),
    (4, [
        (3, r"$\sqrt{a+\sqrt{b}}$ ni $2\sqrt{\ }$ ko'rinishiga "
            r"keltirib yoyish",
         [106, 107, 108, 109, 110]),
    ]),
]
