# -*- coding: utf-8 -*-
"""STEREOMETRIYA 7-mavzusi: PIRAMIDA HAJMI VA KESIK PIRAMIDA.

Kitobning 69--80-beti, 70 masala. Ko'chirma ---
`oquv_materiallari/matematika/STER_7-mavzu_asl.tex`.

Bazada mavzu topic 143 ("Piramida"), qism mavzular 195 va 196.
`TOPIC = 251` --- nazariya fayllaridagi eski raqam.

Bu mavzuning HAMMA masalasi 196-qism mavzuga (hajm va kesik
piramida) tegishli; 195 (apofema, burchaklar) 6-mavzuda ishlatildi.

TEKSHIRUV: 70/70 masala kitob kaliti bilan mos
(`scratchpad/st3/oqilgan7.txt`). KEY_MISMATCH yo'q.

TAKSONOMIYA BO'SHLIG'I (§6) --- yangi node YARATILMADI:

  * 5, 6, 11, 12, 17, 18, 30--33 --- muntazam OLTIBURCHAKLI va
    BESHBURCHAKLI piramida hajmi hamda uning BO'LAGI hajmi.
    Bazada faqat uch- va to'rtburchakli node bor; hozircha
    196/1 ("umumiy formula") ostida.
  * 19--22 --- muntazam TETRAEDR va OKTAEDR hajmi. Node YO'Q;
    hozircha 196/3 (tetraedr) va 196/1 (oktaedr) ostida.
  * 23--26 --- yon qirralari o'zaro PERPENDIKULYAR piramida.
    Node YO'Q; hozircha 196/1.
  * 27, 28 --- yoq yuzi va undan uchgacha masofa orqali hajm.
    Node YO'Q; hozircha 196/1.
  * 34--36 --- yon qirrasi asosga perpendikulyar (og'ma) piramida.
    Node YO'Q; hozircha 196/1.
  * 37--46 --- barcha yon QIRRALARI (37--41) yoki barcha yon
    YOQLARI (42--46) asos bilan bir xil burchak hosil qilgan
    holdagi umumiy formulalar. Node YO'Q; hozircha 196/1.
  * 47--50 --- kesik piramida DIAGONALI va balandligi. "Yon
    apofema" node i eng yaqini; hozircha 196/6.
  * 63, 64 --- kesik va to'liq piramida hajmlari NISBATI.
    Node YO'Q; hozircha 196/4.
"""

TOPIC = 251   # nazariya fayllaridagi eski raqam; baza topic 143

IQTIDORLI: set = set()

VAQTINCHA = (5, 6, 11, 12, 17, 18) + tuple(range(19, 37)) \
    + tuple(range(37, 51)) + (63, 64)

QISMLAR = [
    (2, [
        (3, "Muntazam uchburchak piramida hajmi",
         [1, 2, 7, 8, 13, 14, 19, 20, 21, 22]),
        (2, "Muntazam to'rtburchak piramida hajmi",
         [3, 4, 9, 10, 15, 16, 29]),
        (1, "Piramida hajmi (umumiy formula)",
         [5, 6, 11, 12, 17, 18, 23, 24, 25, 26, 27, 28, 30, 31,
          32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44,
          45, 46]),
        (6, "Kesik piramida yon apofemasi", [47, 48, 49, 50]),
        (5, "Muntazam kesik piramida yon sirti",
         [51, 52, 53, 54, 55, 56]),
        (7, "Kesik piramida to'la sirti", [57, 58, 59, 60]),
        (4, "Kesik piramida hajmi",
         [61, 62, 63, 64, 67, 68, 69, 70]),
        (9, "Kesik piramida hajmi (asos tomonlari orqali)",
         [65, 66]),
    ]),
]
