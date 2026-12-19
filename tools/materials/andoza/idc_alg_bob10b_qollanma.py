# -*- coding: utf-8 -*-
"""IDC-1 10-mavzu, «Uchburchaklar» bo'lagi (hujjat 10b).

Baza mavzusi 128 «Uchburchak yuzi», qism mavzu 161 (1-qism).
`TOPIC = 243` — ESKI raqam (nazariya: `topic-243-qism-1.tex`).

QAMROV (25 ta): 16--40.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI:
  * 16--20 — uchburchak PERIMETRI. Bazada alohida node yo'q;
    hozircha 161/20 "Perimetr va yuza bo'yicha tomonlarni topish".
  * 36--40 — PIK FORMULASI (katakli ko'pburchak yuzi). Canonical
    node yo'q; hozircha 161/9 "Koordinatalar bilan berilgan
    uchburchak yuzi" (26--35 bilan bir turda).
"""

TOPIC = 243   # eski raqam; baza mavzusi (128) qism mavzudan yechiladi

IQTIDORLI: set[int] = set()

VAQTINCHA = (16, 17, 18, 19, 20, 36, 37, 38, 39, 40)

QISMLAR = [
    (1, [
        (20, "Perimetr va yuza bo'yicha tomonlarni topish",
         [16, 17, 18, 19, 20]),                    # TEMPORARY
        (4, "To'g'ri burchakli uchburchak yuzi", [21, 22, 24]),
        (1, "Asos va balandlik orqali yuza", [23]),
        (7, "Yuza orqali balandlikni topish", [25]),
        (9, "Koordinatalar bilan berilgan uchburchak yuzi",
         [26, 27, 28, 29, 30, 31, 32, 33, 34, 35,
          36, 37, 38, 39, 40]),                    # 36-40 TEMPORARY
    ]),
]
