# -*- coding: utf-8 -*-
"""IDC-1 10-mavzu, «To'rtburchaklar» bo'lagi (hujjat 10a).

Kitobning 10-mavzusi «Geometrik shakllar» bazadagi TO'RTTA turli
mavzuga tegishli, shuning uchun qo'llanmada to'rtga bo'lindi
(10a--10d). Ko'chirma BITTA: `IDC_alg_10-mavzu_asl.tex`.

Bu hujjat: baza mavzusi 131 «To'rtburchaklar», qism mavzular
169 (2-qism) va 170 (3-qism). `TOPIC = 239` — ESKI raqam;
nazariya fayllari `topic-239-qism-2.tex` va `-3.tex` shu nom
bilan topiladi, baza mavzusi esa qism mavzudan yechiladi.

QAMROV (24 ta): 1--15, 51--55, 113--116.

TAKSONOMIYA BO'SHLIG'I (§6). Yangi node YARATILMADI; quyidagilar
mavjud eng yaqin node ustiga qo'yildi va `TEMPORARY_MAPPING` deb
belgilandi:
  * 51--55 — MURAKKAB (rektilinear) shakl perimetri. Canonical
    joyi yo'q; hozircha 170/4 "Koordinatalar bilan perimetr".
  * 113, 115, 116 — kvadratlardan tuzilgan shaklda yuzalar
    nisbati. Hozircha 169/33 va 169/25.
"""

TOPIC = 239   # eski raqam; baza mavzusi (131) qism mavzudan yechiladi

IQTIDORLI = {113, 114, 115, 116}

VAQTINCHA = (51, 52, 53, 54, 55, 113, 115, 116)

QISMLAR = [
    (2, [
        (5, "Kvadrat yuzi", [1, 3, 4]),
        (9, "Kvadratda perimetr va yuza bog'liqligi", [2, 5]),
        (3, "To'g'ri to'rtburchak perimetri", [6, 7, 114]),
        (1, "To'g'ri to'rtburchak yuzi", [8, 9]),
        (18, "Tomonlar bo'yicha tenglama (perimetr va yuza)",
         [10, 11, 14, 15]),
        (11, "Yuza va bir tomon orqali ikkinchi tomon", [12, 13]),
        (33, "Kesma davomi va yuzalar nisbati",
         [113, 115]),                              # TEMPORARY
        (25, "O'rta nuqtalardan keyin qolgan soha yuzasi",
         [116]),                                   # TEMPORARY
    ]),
    (3, [
        (4, "Koordinatalar bilan perimetr",
         [51, 52, 53, 54, 55]),                    # TEMPORARY
    ]),
]
