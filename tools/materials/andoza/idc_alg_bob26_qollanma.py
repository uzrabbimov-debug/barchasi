# -*- coding: utf-8 -*-
"""IDC-1 ning 26-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Arifmetik kvadrat ildiz va uning xossalari" (reyestrda 186;
bazada topic 78, qism mavzular 54--58).

1--18-masalalar bu yerda YO'Q: kitobning 314-beti skanga tushmagan
(shart o'qilmadi, to'qilmadi).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`.
"""

TOPIC = 186

# Skanga tushmagan bet tufayli SHARTI yo'q masalalar.
# 1--18-masalalar: kitobning 314-beti skanga tushmagan
# (shart to'qilmaydi -- qo'llanmaga kirmaydi).
YOQ = tuple(range(1, 19))

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (4, "Ko'paytma ildizi xossasi", [19, 20, 21, 24]),
        (5, "Bo'linma ildizi xossasi", [22, 23, 25]),
        (1, r"$\sqrt{a^{2}}=|a|$ --- sonli holat",
         [66, 67, 68, 69, 70, 71, 72, 73, 74, 75]),
        (7, "Ildizning ta'rif sohasi", [123, 124]),
        (10, r"$\sqrt{(m-\sqrt{n})^{2}}$ --- ishorani aniqlash",
         [111, 112, 113]),
    ]),
    (2, [
        (3, "Ildiz ostidan ko'paytuvchini chiqarish",
         [26, 27, 28, 29, 30, 114, 115, 116]),
        (6, "Ildizli ikkihadlarni ko'paytirish",
         [31, 32, 33, 34, 35, 50, 52]),
        (8, "Ildizli ikkihad kvadrati", [36, 37, 38, 39, 40, 53, 54]),
        (7, "Qo'shma ifodalar ko'paytmasi",
         [41, 42, 43, 44, 45, 51, 55]),
        (10, "Ko'p ildizli ifodani soddalashtirib yig'ish",
         [46, 47, 48, 49, 56, 57, 58, 59, 60, 125, 126]),
        (9, "Ildizli ifoda darajasi", [137, 138]),
        (5, "Soddalashtirib o'xshash hadlarni yig'ish",
         [61, 62, 63, 64, 65]),
    ]),
    (3, [
        (1, "Bitta ildizli maxrajni qutqarish", [86, 88]),
        (2, "Koeffitsiyentli ildizli maxraj", [87, 89]),
        (3, r"Qo'shma bilan qutqarish: maxraj $a+\sqrt{b}$",
         [90, 91, 92, 94]),
        (4, r"Qo'shma bilan qutqarish: maxraj $\sqrt{a}-\sqrt{b}$",
         [93, 95]),
        (6, "Suratida ham ildiz bo'lgan holat",
         [96, 97, 98, 121, 122]),
        (7, "Qutqarib ikki kasr yig'indisini topish",
         [99, 100, 101, 102, 103, 104, 105, 106, 133, 134]),
        (8, "Ikki ildizli koeffitsiyentli maxraj", [135, 136]),
        (9, "Qutqarib sodda natija olish",
         [107, 108, 109, 110, 139, 140]),
    ]),
    (4, [
        (1, r"$\sqrt{a+2\sqrt{b}}$ ko'rinishini yoyish",
         [76, 78, 79]),
        (2, r"$\sqrt{a-2\sqrt{b}}$ ko'rinishini yoyish", [77]),
        (6, "Ikki qo'shaloq radikal yig'indisi",
         [81, 82, 83, 84, 129, 130, 131, 132]),
        (7, "Ikki qo'shaloq radikal ayirmasi", [80, 85]),
        (9, r"Katta juftli $\sqrt{a+2\sqrt{b}}$", [127, 128]),
    ]),
    (5, [
        (1, "n-darajali ildizni ta'rif bilan hisoblash",
         [117, 118, 119, 120, 141, 142]),
    ]),
]
