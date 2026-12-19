# -*- coding: utf-8 -*-
"""IDC-1 10-mavzu, «Aylana va doira» bo'lagi (hujjat 10c).

Baza mavzusi 134 «Aylana va doira», qism mavzu 175 (1-qism).
`TOPIC = 242` — ESKI raqam (nazariya: `topic-242-qism-1.tex`).

QAMROV (25 ta): 41--50, 56--67, 106--108.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:
  * 56--60, 107 — CHIZIQ (yoy) UZUNLIGI. Bazada bu turdagi
    "egri chiziq uzunligi" node yo'q; hozircha 175/20 "Yarim
    doiralar va egri chiziqli shakllar yuzi" ostiga qo'yildi.
  * 108 — uchta aylananing chegaralari uzunligi; hozircha
    175/6 "Yoy uzunligi (gradus orqali)".

SOURCE_UNCLEAR: 107-masalada chizmada BIRORTA HAM son yo'q
(qarang `idc_alg_bob10_asl.py` izohi). Shart to'ldirilmadi.
"""

TOPIC = 242   # eski raqam; baza mavzusi (134) qism mavzudan yechiladi

IQTIDORLI = {106, 107, 108}

VAQTINCHA = (56, 57, 58, 59, 60, 107, 108)

QISMLAR = [
    (1, [
        (1, "Aylana uzunligi", [41, 42, 43]),
        (3, "Uzunlikdan radiusni topish", [44, 45]),
        (2, "Doira yuzi", [46, 47, 48]),
        (4, "Yuzadan radiusni topish", [49, 50]),
        (20, "Yarim doiralar va egri chiziqli shakllar yuzi",
         [56, 57, 58, 59, 60,                      # TEMPORARY
          63, 64, 65, 67, 107]),                   # 107 TEMPORARY
        (19, "Bo'yalgan soha yuzi (doira, uchburchak va kvadrat "
             "orqali)", [61, 62, 66, 106]),
        (6, "Yoy uzunligi (gradus orqali)", [108]),  # TEMPORARY
    ]),
]
