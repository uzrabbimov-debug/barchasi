# -*- coding: utf-8 -*-
"""IDC-1 ning 23-mavzusi: masalalarning QISM MAVZU va MISOL TURI
bo'yicha guruhlanishi.

Mavzu "Tenglama va tenglamalar sistemasi orqali yechiladigan matnli
masalalar" (reyestrda 188).

TAKSONOMIYA BO'SHLIG'I: bazada umumiy «matnli masalalar (tenglama
orqali)» qism mavzusi YO'Q -- `topics` da nom bor (181), lekin unga
bog'langan `subtopics` qatori yo'q va nazariya fayli ham yo'q.
Shuning uchun mavzu bazadagi eng yaqin qism mavzuga -- 61
("O'rniga qo'yish, qo'shish (algebraik) usullari") ga bog'landi:
kitob bu masalalarni aynan tenglama va sistema orqali yechadi.
Bu bog'lanish MUTAXASSIS KO'RIGIGA chiqariladi (`QA_AUDIT.md`).

TAKSONOMIYA BITTA: `usul` maydonidagi raqam — bazadagi
`method_types."order"`; kitobda uchraydigan, taksonomiyada YO'Q
guruhga `None` qo'yiladi.
"""

TOPIC = 188

# [(qism id, [(usul "order" yoki None, nom, [masala raqamlari]), ...])]
QISMLAR = [
    (1, [
        (6, "Ikki noma'lumli matnli masala",
         [1, 2, 3, 4, 5] + list(range(58, 64))),
        (None, "Ketma-ket sonlarga oid masala", list(range(6, 16))),
        (None, "Geometrik shakl perimetri va yuziga oid masala",
         list(range(16, 26))),
        (None, "Kasrga oid masala", list(range(26, 30))),
        (None, "Yo'lning qismiga oid masala", list(range(30, 34))),
        (None, "Idish sig'imiga oid masala", [34, 35]),
        (None, "Yoshga oid masala", list(range(36, 46))),
        (None, "Taqsimot va xaridga oid masala",
         list(range(46, 52)) + list(range(64, 69))),
        (None, "Chizmali geometrik masala", list(range(52, 58))),
        (None, "Boshlar va oyoqlar (hayvonlarga oid) masala",
         [69, 70, 71, 72]),
        (None, "Tangalar va almashtirishga oid masala", [73, 74, 75]),
        (None, "Ikki xonali sonning raqamlariga oid masala",
         list(range(76, 80))),
        (None, "Foiz va narx o'zgarishiga oid masala",
         list(range(80, 84))),
        (None, "O'rtacha qiymat va sanoqqa oid masala",
         [84, 85, 86, 87, 88]),
        (None, "Butun yechimli (Diofant) matnli masala",
         [89, 90, 91, 92]),
        (None, "Murakkab matnli masala (iqtidorli o'quvchilar uchun)",
         list(range(93, 101))),
    ]),
]
