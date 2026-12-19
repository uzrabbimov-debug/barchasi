# Fizika savol banki — supurgi hisoboti

**Sana:** 2026-09-06  
**Qamrov:** butun bank  
**Tekshirilgan savol:** 15413

Bu hisobot faqat XATO RO'YXATI. Hech narsa tuzatilmagan.

## Xato sinflari

| Sinf | Soni | Izoh |
|---|---|---|
| `HARF_ZID` | 1827 | izohdagi javob harfi kalitga zid |
| `SI_BUZUQ` | 667 | m/s2, kg/m3 — daraja belgisiz |
| `VARIANT_TAKROR` | 48 | ikki chalg'ituvchi bir xil |
| `VARIANT_KAM` | 34 | 4 tadan kam variant |
| `KALIT_YOQ` | 30 | answer_key A-E emas |
| `IKKI_TOGRI_JAVOB` | 23 | takror juftlikda KALIT bor — yechib bo'lmaydi |
| `IZOH_YOQ` | 19 | yechim matni bo'sh |
| `KALIT_VARIANTDA_YOQ` | 12 | kalit variantlar ro'yxatida yo'q |
| `KASR_YOQOLGAN` | 6 | importda kasr belgisi yo'qolgan |
| `KESIK_FUNKSIYA` | 5 | funksiya nomi kesilgan (arc, sin...) |

## `HARF_ZID` tafsiloti

Qaysi qoida topgani:

| Qoida | Soni |
|---|---|
| `JAVOB_HARFI` | 1784 |
| `KALIT_RAD_ETILGAN` | 30 |
| `FAQAT_HARFI` | 13 |

Izohdagi matn kalit variantiga mosmi (tuzatish asosi EMAS,
faqat tartiblash uchun):

| Matn kalitga mos | Soni | Ma'nosi |
|---|---|---|
| ha | 1179 | ehtimol faqat harf eskirgan |
| yo'q | 117 | fizik shubha kuchliroq |
| aniqlanmadi | 531 | harfdan keyin matn yo'q |

## Qayta yechish navbati

Fizik shubhasi kuchliroq bo'lganlar birinchi:

| # | ID | Mavzu | Kalit | Izohda | Qoida |
|---|---|---|---|---|---|
| 1 | 23913 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 2 | 23925 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 3 | 23930 | 11. Elektrostatika | C | B | `JAVOB_HARFI` |
| 4 | 23938 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 5 | 23957 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 6 | 23958 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 7 | 23966 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 8 | 23980 | 14. Magnit maydon | A | D | `JAVOB_HARFI` |
| 9 | 23981 | 14. Magnit maydon | B | C | `JAVOB_HARFI` |
| 10 | 24042 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 11 | 24043 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 12 | 24245 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 13 | 24269 | 21. Atom fizikasi | C | A | `JAVOB_HARFI` |
| 14 | 24292 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 15 | 24308 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | C | A | `JAVOB_HARFI` |
| 16 | 24369 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 17 | 24373 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 18 | 24386 | 12. O'zgarmas elektr toki | B | D | `JAVOB_HARFI` |
| 19 | 24386 | 12. O'zgarmas elektr toki | B | D | `FAQAT_HARFI` |
| 20 | 24387 | 13. Turli muhitlarda elektr toki | A | C | `JAVOB_HARFI` |
| 21 | 24389 | 15. Elektromagnit induksiya | C | D | `JAVOB_HARFI` |
| 22 | 24392 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 23 | 24411 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 24 | 24417 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 25 | 24437 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 26 | 24612 | 20. Yorug'likning kvant tabiati | B | C | `JAVOB_HARFI` |
| 27 | 24732 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 28 | 24744 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 29 | 24747 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 30 | 25115 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 31 | 25559 | 18. To'lqin optikasi | B | C | `JAVOB_HARFI` |
| 32 | 25601 | 15. Elektromagnit induksiya | B | C | `JAVOB_HARFI` |
| 33 | 25613 | 15. Elektromagnit induksiya | D | B | `JAVOB_HARFI` |
| 34 | 25616 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 35 | 25629 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 36 | 25653 | 14. Magnit maydon | D | A | `JAVOB_HARFI` |
| 37 | 25707 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | C | `JAVOB_HARFI` |
| 38 | 25719 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | C | `JAVOB_HARFI` |
| 39 | 25748 | 20. Yorug'likning kvant tabiati | B | C | `JAVOB_HARFI` |
| 40 | 25774 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 41 | 25808 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 42 | 25863 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 43 | 25917 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 44 | 26019 | 17. Fotometriya va geometrik optika | A | B | `JAVOB_HARFI` |
| 45 | 26023 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 46 | 26044 | 22. Atom yadrosi fizikasi | D | C | `JAVOB_HARFI` |
| 47 | 26759 | 14. Magnit maydon | B | C | `JAVOB_HARFI` |
| 48 | 26954 | 12. O'zgarmas elektr toki | A | C | `JAVOB_HARFI` |
| 49 | 27166 | 20. Yorug'likning kvant tabiati | D | A | `JAVOB_HARFI` |
| 50 | 27176 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 51 | 27356 | 14. Magnit maydon | D | C | `JAVOB_HARFI` |
| 52 | 27434 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 53 | 27576 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 54 | 27627 | 14. Magnit maydon | D | A | `JAVOB_HARFI` |
| 55 | 27968 | 7. Ideal gaz qonunlari | B | C | `JAVOB_HARFI` |
| 56 | 28630 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 57 | 28652 | 14. Magnit maydon | D | C | `JAVOB_HARFI` |
| 58 | 28753 | 7. Ideal gaz qonunlari | B | C | `JAVOB_HARFI` |
| 59 | 28837 | 14. Magnit maydon | C | A | `JAVOB_HARFI` |
| 60 | 29017 | 14. Magnit maydon | A | C | `JAVOB_HARFI` |
| 61 | 29379 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | C | D | `JAVOB_HARFI` |
| 62 | 29404 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | B | `JAVOB_HARFI` |
| 63 | 29448 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 64 | 29466 | 8. Termodinamika asoslari | A | D | `JAVOB_HARFI` |
| 65 | 29501 | 12. O'zgarmas elektr toki | D | C | `JAVOB_HARFI` |
| 66 | 29875 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 67 | 29929 | 19. Maxsus nisbiylik nazariyasi | D | C | `JAVOB_HARFI` |
| 68 | 29971 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 69 | 30256 | 18. To'lqin optikasi | A | B | `JAVOB_HARFI` |
| 70 | 30298 | 9. Issiqlik hodisalari va agregat holatlar | A | D | `JAVOB_HARFI` |
| 71 | 30438 | 21. Atom fizikasi | A | B | `JAVOB_HARFI` |
| 72 | 31067 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 73 | 31087 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 74 | 31155 | 12. O'zgarmas elektr toki | C | D | `JAVOB_HARFI` |
| 75 | 31567 | 8. Termodinamika asoslari | B | C | `JAVOB_HARFI` |
| 76 | 31583 | 11. Elektrostatika | C | D | `JAVOB_HARFI` |
| 77 | 31591 | 11. Elektrostatika | C | D | `JAVOB_HARFI` |
| 78 | 31664 | 14. Magnit maydon | B | A | `JAVOB_HARFI` |
| 79 | 31670 | 15. Elektromagnit induksiya | D | B | `JAVOB_HARFI` |
| 80 | 31693 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 81 | 31805 | 7. Ideal gaz qonunlari | D | C | `JAVOB_HARFI` |
| 82 | 31927 | 14. Magnit maydon | B | A | `JAVOB_HARFI` |
| 83 | 32015 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 84 | 32016 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 85 | 32022 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 86 | 32086 | 7. Ideal gaz qonunlari | A | C | `JAVOB_HARFI` |
| 87 | 32090 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | C | D | `JAVOB_HARFI` |
| 88 | 32103 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | E | D | `JAVOB_HARFI` |
| 89 | 32109 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 90 | 32145 | 20. Yorug'likning kvant tabiati | D | C | `JAVOB_HARFI` |
| 91 | 32166 | 19. Maxsus nisbiylik nazariyasi | E | D | `JAVOB_HARFI` |
| 92 | 32179 | 19. Maxsus nisbiylik nazariyasi | E | D | `JAVOB_HARFI` |
| 93 | 32557 | 4. Statika va gidro-aerostatika | D | E | `JAVOB_HARFI` |
| 94 | 32607 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 95 | 33019 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 96 | 33046 | 14. Magnit maydon | C | C varianti tok o'rniga kuchlanish U ni s | `KALIT_RAD_ETILGAN` |
| 97 | 33054 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 98 | 33069 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 99 | 33091 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 100 | 33205 | 14. Magnit maydon | D | C | `JAVOB_HARFI` |
| 101 | 33219 | 11. Elektrostatika | E | C | `JAVOB_HARFI` |
| 102 | 33379 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 103 | 33684 | 12. O'zgarmas elektr toki | D | C | `JAVOB_HARFI` |
| 104 | 34105 | 20. Yorug'likning kvant tabiati | C | A | `JAVOB_HARFI` |
| 105 | 35311 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 106 | 35559 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 107 | 35988 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 108 | 35988 | 4. Statika va gidro-aerostatika | A | B | `FAQAT_HARFI` |
| 109 | 37202 | 8. Termodinamika asoslari | C | D | `JAVOB_HARFI` |
| 110 | 39463 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 111 | 39796 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 112 | 39848 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 113 | 39855 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `FAQAT_HARFI` |
| 114 | 40100 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 115 | 40512 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 116 | 40952 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 117 | 40953 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 118 | 23936 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | B | `JAVOB_HARFI` |
| 119 | 24045 | 14. Magnit maydon | B | A | `JAVOB_HARFI` |
| 120 | 24110 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 121 | 24420 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 122 | 24498 | 22. Atom yadrosi fizikasi | B | B varianti mumkin emas | `KALIT_RAD_ETILGAN` |
| 123 | 24662 | 20. Yorug'likning kvant tabiati | B | B va D variantlarida birlik 'mm' deb yoz | `KALIT_RAD_ETILGAN` |
| 124 | 24719 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 125 | 24893 | 20. Yorug'likning kvant tabiati | A | C | `JAVOB_HARFI` |
| 126 | 24967 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 127 | 25137 | 1. Kinematika | E | E variantda maxraj 2 emas | `KALIT_RAD_ETILGAN` |
| 128 | 25169 | 12. O'zgarmas elektr toki | A | A va D variantlari) — keng tarqalgan xat | `KALIT_RAD_ETILGAN` |
| 129 | 25175 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 130 | 25413 | 19. Maxsus nisbiylik nazariyasi | B | B va C variantlaridagi h maxraji o'lchov | `KALIT_RAD_ETILGAN` |
| 131 | 25549 | 18. To'lqin optikasi | B | D | `JAVOB_HARFI` |
| 132 | 25555 | 18. To'lqin optikasi | B | C | `JAVOB_HARFI` |
| 133 | 25557 | 18. To'lqin optikasi | B | D | `JAVOB_HARFI` |
| 134 | 25561 | 18. To'lqin optikasi | B | A | `JAVOB_HARFI` |
| 135 | 25563 | 18. To'lqin optikasi | D | B | `JAVOB_HARFI` |
| 136 | 25571 | 18. To'lqin optikasi | B | C | `JAVOB_HARFI` |
| 137 | 25577 | 18. To'lqin optikasi | B | D | `JAVOB_HARFI` |
| 138 | 25580 | 18. To'lqin optikasi | A | C | `JAVOB_HARFI` |
| 139 | 25589 | 18. To'lqin optikasi | A | D | `JAVOB_HARFI` |
| 140 | 25597 | 19. Maxsus nisbiylik nazariyasi | C | D | `JAVOB_HARFI` |
| 141 | 25600 | 19. Maxsus nisbiylik nazariyasi | D | B | `JAVOB_HARFI` |
| 142 | 25606 | 19. Maxsus nisbiylik nazariyasi | D | B | `JAVOB_HARFI` |
| 143 | 25609 | 19. Maxsus nisbiylik nazariyasi | A | C | `JAVOB_HARFI` |
| 144 | 25612 | 19. Maxsus nisbiylik nazariyasi | A | D | `JAVOB_HARFI` |
| 145 | 25618 | 19. Maxsus nisbiylik nazariyasi | B | D | `JAVOB_HARFI` |
| 146 | 25621 | 19. Maxsus nisbiylik nazariyasi | B | D | `JAVOB_HARFI` |
| 147 | 25624 | 19. Maxsus nisbiylik nazariyasi | B | D | `JAVOB_HARFI` |
| 148 | 25644 | 19. Maxsus nisbiylik nazariyasi | B | A | `JAVOB_HARFI` |
| 149 | 25746 | 20. Yorug'likning kvant tabiati | B | C | `JAVOB_HARFI` |
| 150 | 25747 | 20. Yorug'likning kvant tabiati | A | C | `JAVOB_HARFI` |
| 151 | 25751 | 20. Yorug'likning kvant tabiati | C | D | `JAVOB_HARFI` |
| 152 | 25777 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 153 | 25779 | 20. Yorug'likning kvant tabiati | D | C | `JAVOB_HARFI` |
| 154 | 25783 | 17. Fotometriya va geometrik optika | B | C | `JAVOB_HARFI` |
| 155 | 25791 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 156 | 25793 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 157 | 25799 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 158 | 25802 | 17. Fotometriya va geometrik optika | D | C | `JAVOB_HARFI` |
| 159 | 25822 | 21. Atom fizikasi | D | A | `JAVOB_HARFI` |
| 160 | 25823 | 21. Atom fizikasi | D | C | `JAVOB_HARFI` |
| 161 | 25824 | 21. Atom fizikasi | B | D | `JAVOB_HARFI` |
| 162 | 25827 | 21. Atom fizikasi | A | C | `JAVOB_HARFI` |
| 163 | 25831 | 21. Atom fizikasi | A | D | `JAVOB_HARFI` |
| 164 | 25832 | 21. Atom fizikasi | A | C | `JAVOB_HARFI` |
| 165 | 25834 | 21. Atom fizikasi | D | D varianti 2,56·10$^{-19}$ — bu 16·e, ya | `KALIT_RAD_ETILGAN` |
| 166 | 25848 | 22. Atom yadrosi fizikasi | C | B | `JAVOB_HARFI` |
| 167 | 25856 | 21. Atom fizikasi | A | A varianti 10 — elektron QO'SHILGAN (man | `KALIT_RAD_ETILGAN` |
| 168 | 25861 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 169 | 25907 | 17. Fotometriya va geometrik optika | A | D | `JAVOB_HARFI` |
| 170 | 25909 | 17. Fotometriya va geometrik optika | D | C | `JAVOB_HARFI` |
| 171 | 25911 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 172 | 25919 | 17. Fotometriya va geometrik optika | C | A | `JAVOB_HARFI` |
| 173 | 25950 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 174 | 25963 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 175 | 25965 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 176 | 25969 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 177 | 25970 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 178 | 25972 | 17. Fotometriya va geometrik optika | C | A | `JAVOB_HARFI` |
| 179 | 26032 | 22. Atom yadrosi fizikasi | A | D | `JAVOB_HARFI` |
| 180 | 26033 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 181 | 26033 | 22. Atom yadrosi fizikasi | B | B varianti 3,7·10$^{-11}$ — λ ni N ga BO | `KALIT_RAD_ETILGAN` |
| 182 | 26037 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 183 | 26038 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 184 | 26042 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 185 | 26045 | 22. Atom yadrosi fizikasi | D | D varianti mₚ va m$_{n}$ oldidagi koeffi | `KALIT_RAD_ETILGAN` |
| 186 | 26458 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 187 | 27442 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 188 | 27450 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 189 | 27498 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 190 | 27628 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 191 | 27639 | 3. Saqlanish qonunlari | D | D varianti umuman ma'noli kattalik emas | `KALIT_RAD_ETILGAN` |
| 192 | 27791 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 193 | 28158 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 194 | 28240 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 195 | 28901 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 196 | 28942 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 197 | 28958 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 198 | 28990 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 199 | 29121 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 200 | 29169 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 201 | 29221 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 202 | 29227 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 203 | 29309 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 204 | 29333 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 205 | 29344 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 206 | 29350 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 207 | 29362 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 208 | 29368 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 209 | 29386 | 9. Issiqlik hodisalari va agregat holatlar | B | A | `JAVOB_HARFI` |
| 210 | 29428 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 211 | 29443 | 12. O'zgarmas elektr toki | B | C | `JAVOB_HARFI` |
| 212 | 29465 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 213 | 29480 | 22. Atom yadrosi fizikasi | B | D | `JAVOB_HARFI` |
| 214 | 29497 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 215 | 29595 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 216 | 29605 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 217 | 29639 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 218 | 29651 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 219 | 29681 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 220 | 29691 | 14. Magnit maydon | C | D | `JAVOB_HARFI` |
| 221 | 29705 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 222 | 29717 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 223 | 29729 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 224 | 29737 | 12. O'zgarmas elektr toki | A | B | `JAVOB_HARFI` |
| 225 | 29748 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 226 | 29799 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 227 | 29829 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 228 | 29878 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 229 | 29881 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 230 | 29884 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 231 | 29887 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 232 | 29896 | 15. Elektromagnit induksiya | B | C | `JAVOB_HARFI` |
| 233 | 29914 | 7. Ideal gaz qonunlari | B | D | `JAVOB_HARFI` |
| 234 | 29926 | 14. Magnit maydon | A | B | `JAVOB_HARFI` |
| 235 | 29935 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 236 | 29947 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 237 | 29951 | 14. Magnit maydon | B | C | `JAVOB_HARFI` |
| 238 | 29959 | 12. O'zgarmas elektr toki | D | B | `JAVOB_HARFI` |
| 239 | 29961 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 240 | 29987 | 9. Issiqlik hodisalari va agregat holatlar | D | B | `JAVOB_HARFI` |
| 241 | 29989 | 6. Molekulyar-kinetik nazariya asoslari | C | D | `JAVOB_HARFI` |
| 242 | 30096 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 243 | 30098 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 244 | 30107 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 245 | 30119 | 7. Ideal gaz qonunlari | A | C | `JAVOB_HARFI` |
| 246 | 30127 | 12. O'zgarmas elektr toki | A | D | `JAVOB_HARFI` |
| 247 | 30131 | 12. O'zgarmas elektr toki | A | B | `JAVOB_HARFI` |
| 248 | 30149 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | B | `JAVOB_HARFI` |
| 249 | 30227 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 250 | 30228 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 251 | 30234 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 252 | 30240 | 12. O'zgarmas elektr toki | C | D | `JAVOB_HARFI` |
| 253 | 30244 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 254 | 30250 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | C | D | `JAVOB_HARFI` |
| 255 | 30266 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 256 | 30272 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 257 | 30274 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 258 | 30296 | 8. Termodinamika asoslari | C | A | `JAVOB_HARFI` |
| 259 | 30300 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 260 | 30305 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | B | `JAVOB_HARFI` |
| 261 | 30312 | 13. Turli muhitlarda elektr toki | B | A | `JAVOB_HARFI` |
| 262 | 30321 | 9. Issiqlik hodisalari va agregat holatlar | C | B | `JAVOB_HARFI` |
| 263 | 30325 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 264 | 30328 | 12. O'zgarmas elektr toki | D | C | `JAVOB_HARFI` |
| 265 | 30329 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 266 | 30337 | 8. Termodinamika asoslari | D | B | `JAVOB_HARFI` |
| 267 | 30435 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 268 | 30472 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 269 | 30478 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 270 | 30547 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | C | `JAVOB_HARFI` |
| 271 | 30549 | 12. O'zgarmas elektr toki | D | B | `JAVOB_HARFI` |
| 272 | 30823 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 273 | 30842 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 274 | 30848 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 275 | 30854 | 17. Fotometriya va geometrik optika | B | C | `JAVOB_HARFI` |
| 276 | 30868 | 17. Fotometriya va geometrik optika | B | C | `JAVOB_HARFI` |
| 277 | 30944 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 278 | 30949 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 279 | 30954 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 280 | 31238 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 281 | 31351 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 282 | 31414 | 20. Yorug'likning kvant tabiati | C | D | `JAVOB_HARFI` |
| 283 | 31427 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 284 | 31487 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 285 | 31526 | 12. O'zgarmas elektr toki | A | C | `JAVOB_HARFI` |
| 286 | 31527 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 287 | 31603 | 11. Elektrostatika | D | E | `JAVOB_HARFI` |
| 288 | 31610 | 11. Elektrostatika | D | A | `JAVOB_HARFI` |
| 289 | 31618 | 11. Elektrostatika | A | D | `JAVOB_HARFI` |
| 290 | 31625 | 11. Elektrostatika | A | D | `JAVOB_HARFI` |
| 291 | 31639 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 292 | 31647 | 11. Elektrostatika | D | A | `JAVOB_HARFI` |
| 293 | 31653 | 11. Elektrostatika | A | E | `JAVOB_HARFI` |
| 294 | 31666 | 11. Elektrostatika | E | B | `JAVOB_HARFI` |
| 295 | 31708 | 11. Elektrostatika | B | E | `JAVOB_HARFI` |
| 296 | 31716 | 11. Elektrostatika | C | E | `JAVOB_HARFI` |
| 297 | 31724 | 11. Elektrostatika | E | A | `JAVOB_HARFI` |
| 298 | 31728 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 299 | 31764 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 300 | 31815 | 11. Elektrostatika | C | D | `JAVOB_HARFI` |
| 301 | 31820 | 11. Elektrostatika | D | C | `JAVOB_HARFI` |
| 302 | 31825 | 11. Elektrostatika | D | C | `JAVOB_HARFI` |
| 303 | 31852 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 304 | 31861 | 21. Atom fizikasi | D | C | `JAVOB_HARFI` |
| 305 | 31888 | 11. Elektrostatika | A | C | `JAVOB_HARFI` |
| 306 | 31899 | 20. Yorug'likning kvant tabiati | D | B | `JAVOB_HARFI` |
| 307 | 31906 | 20. Yorug'likning kvant tabiati | D | C | `JAVOB_HARFI` |
| 308 | 31916 | 8. Termodinamika asoslari | D | B | `JAVOB_HARFI` |
| 309 | 31949 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 310 | 32010 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 311 | 32039 | 1. Kinematika | A | B | `FAQAT_HARFI` |
| 312 | 32046 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 313 | 32055 | 5. Mexanik tebranishlar va to'lqinlar | C | C varianti — tuzoq), chunki T ~ $\sqrt{l | `KALIT_RAD_ETILGAN` |
| 314 | 32079 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | A | `JAVOB_HARFI` |
| 315 | 32084 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | C | D | `JAVOB_HARFI` |
| 316 | 32098 | 11. Elektrostatika | A | C | `JAVOB_HARFI` |
| 317 | 32122 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 318 | 32132 | 5. Mexanik tebranishlar va to'lqinlar | A | E | `JAVOB_HARFI` |
| 319 | 32137 | 5. Mexanik tebranishlar va to'lqinlar | A | E | `JAVOB_HARFI` |
| 320 | 32139 | 11. Elektrostatika | C | A | `JAVOB_HARFI` |
| 321 | 32153 | 5. Mexanik tebranishlar va to'lqinlar | B | E | `JAVOB_HARFI` |
| 322 | 32159 | 19. Maxsus nisbiylik nazariyasi | D | E | `JAVOB_HARFI` |
| 323 | 32178 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | A | `JAVOB_HARFI` |
| 324 | 32185 | 19. Maxsus nisbiylik nazariyasi | C | D | `JAVOB_HARFI` |
| 325 | 32239 | 19. Maxsus nisbiylik nazariyasi | B | C | `JAVOB_HARFI` |
| 326 | 32257 | 12. O'zgarmas elektr toki | A | C | `JAVOB_HARFI` |
| 327 | 32275 | 11. Elektrostatika | C | A | `JAVOB_HARFI` |
| 328 | 32295 | 4. Statika va gidro-aerostatika | D | E | `JAVOB_HARFI` |
| 329 | 32324 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `FAQAT_HARFI` |
| 330 | 32328 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 331 | 32339 | 20. Yorug'likning kvant tabiati | C | D | `JAVOB_HARFI` |
| 332 | 32349 | 21. Atom fizikasi | B | D | `JAVOB_HARFI` |
| 333 | 32354 | 12. O'zgarmas elektr toki | D | B | `JAVOB_HARFI` |
| 334 | 32363 | 1. Kinematika | C | D | `FAQAT_HARFI` |
| 335 | 32374 | 22. Atom yadrosi fizikasi | C | D | `JAVOB_HARFI` |
| 336 | 32386 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 337 | 32395 | 20. Yorug'likning kvant tabiati | B | C | `JAVOB_HARFI` |
| 338 | 32441 | 12. O'zgarmas elektr toki | C | D | `JAVOB_HARFI` |
| 339 | 32445 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 340 | 32450 | 14. Magnit maydon | C | A | `JAVOB_HARFI` |
| 341 | 32460 | 8. Termodinamika asoslari | C | D | `JAVOB_HARFI` |
| 342 | 32475 | 20. Yorug'likning kvant tabiati | B | D | `JAVOB_HARFI` |
| 343 | 32494 | 15. Elektromagnit induksiya | A | D | `JAVOB_HARFI` |
| 344 | 32524 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 345 | 32551 | 4. Statika va gidro-aerostatika | D | E | `JAVOB_HARFI` |
| 346 | 32572 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 347 | 32578 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 348 | 32584 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 349 | 32591 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 350 | 32598 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 351 | 32638 | 9. Issiqlik hodisalari va agregat holatlar | D | C | `JAVOB_HARFI` |
| 352 | 32649 | 12. O'zgarmas elektr toki | A | B | `JAVOB_HARFI` |
| 353 | 32701 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 354 | 32784 | 19. Maxsus nisbiylik nazariyasi | C | D | `JAVOB_HARFI` |
| 355 | 32817 | 11. Elektrostatika | D | A | `JAVOB_HARFI` |
| 356 | 32831 | 22. Atom yadrosi fizikasi | D | A | `JAVOB_HARFI` |
| 357 | 32835 | 21. Atom fizikasi | C | D | `JAVOB_HARFI` |
| 358 | 32841 | 22. Atom yadrosi fizikasi | B | A | `JAVOB_HARFI` |
| 359 | 32874 | 19. Maxsus nisbiylik nazariyasi | D | C | `JAVOB_HARFI` |
| 360 | 32912 | 22. Atom yadrosi fizikasi | C | A | `JAVOB_HARFI` |
| 361 | 32913 | 11. Elektrostatika | D | A | `JAVOB_HARFI` |
| 362 | 32915 | 22. Atom yadrosi fizikasi | D | C | `JAVOB_HARFI` |
| 363 | 32917 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 364 | 32920 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 365 | 32941 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 366 | 32948 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 367 | 32954 | 11. Elektrostatika | B | C | `JAVOB_HARFI` |
| 368 | 32959 | 21. Atom fizikasi | D | B | `JAVOB_HARFI` |
| 369 | 32987 | 1. Kinematika | D | A va D variantlari shu sababli noto'g'ri | `KALIT_RAD_ETILGAN` |
| 370 | 32997 | 11. Elektrostatika | D | B | `JAVOB_HARFI` |
| 371 | 33031 | 11. Elektrostatika | A | C | `JAVOB_HARFI` |
| 372 | 33097 | 22. Atom yadrosi fizikasi | D | B | `JAVOB_HARFI` |
| 373 | 33118 | 11. Elektrostatika | B | D | `JAVOB_HARFI` |
| 374 | 33123 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 375 | 33184 | 17. Fotometriya va geometrik optika | D | C, D variantlari (botiq linzalar) mos em | `KALIT_RAD_ETILGAN` |
| 376 | 33201 | 13. Turli muhitlarda elektr toki | A | C | `JAVOB_HARFI` |
| 377 | 33211 | 14. Magnit maydon | C | B | `JAVOB_HARFI` |
| 378 | 33229 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 379 | 33316 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 380 | 33322 | 12. O'zgarmas elektr toki | A | B | `JAVOB_HARFI` |
| 381 | 33329 | 14. Magnit maydon | B | C | `JAVOB_HARFI` |
| 382 | 33335 | 17. Fotometriya va geometrik optika | B | D | `JAVOB_HARFI` |
| 383 | 33342 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 384 | 33343 | 12. O'zgarmas elektr toki | B | E | `JAVOB_HARFI` |
| 385 | 33347 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 386 | 33351 | 12. O'zgarmas elektr toki | A | B | `JAVOB_HARFI` |
| 387 | 33377 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 388 | 33390 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 389 | 33475 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 390 | 33485 | 1. Kinematika | C | E | `JAVOB_HARFI` |
| 391 | 33490 | 22. Atom yadrosi fizikasi | C | D | `JAVOB_HARFI` |
| 392 | 33495 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 393 | 33496 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 394 | 33518 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 395 | 33522 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 396 | 33525 | 10. Suyuqlik va qattiq jismlar xossalari | B | D | `JAVOB_HARFI` |
| 397 | 33532 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 398 | 33535 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 399 | 33537 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 400 | 33542 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 401 | 33545 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 402 | 33556 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 403 | 33566 | 12. O'zgarmas elektr toki | B | D | `JAVOB_HARFI` |
| 404 | 33594 | 17. Fotometriya va geometrik optika | D | C | `JAVOB_HARFI` |
| 405 | 33644 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 406 | 33675 | 12. O'zgarmas elektr toki | C | A | `JAVOB_HARFI` |
| 407 | 33676 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 408 | 33677 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 409 | 33682 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 410 | 33686 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 411 | 33690 | 15. Elektromagnit induksiya | A | D | `JAVOB_HARFI` |
| 412 | 33708 | 22. Atom yadrosi fizikasi | D | B | `JAVOB_HARFI` |
| 413 | 33710 | 1. Kinematika | D | A | `FAQAT_HARFI` |
| 414 | 33725 | 4. Statika va gidro-aerostatika | E | D | `JAVOB_HARFI` |
| 415 | 33735 | 1. Kinematika | A | E | `JAVOB_HARFI` |
| 416 | 33745 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 417 | 33759 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 418 | 33772 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 419 | 33782 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 420 | 33927 | 1. Kinematika | B | B, D variantlarda tezlik SI ga o'tkazilm | `KALIT_RAD_ETILGAN` |
| 421 | 33949 | 1. Kinematika | D | E | `JAVOB_HARFI` |
| 422 | 33958 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 423 | 33966 | 5. Mexanik tebranishlar va to'lqinlar | E | C | `JAVOB_HARFI` |
| 424 | 33971 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 425 | 34011 | 11. Elektrostatika | D | C | `JAVOB_HARFI` |
| 426 | 34056 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 427 | 34058 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 428 | 34060 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 429 | 34143 | 21. Atom fizikasi | A | C | `JAVOB_HARFI` |
| 430 | 34166 | 7. Ideal gaz qonunlari | D | C | `JAVOB_HARFI` |
| 431 | 34169 | 8. Termodinamika asoslari | A | D | `JAVOB_HARFI` |
| 432 | 34175 | 11. Elektrostatika | C | D | `JAVOB_HARFI` |
| 433 | 34188 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 434 | 34197 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 435 | 34216 | 19. Maxsus nisbiylik nazariyasi | D | B va D variantlari noto'g'ri | `KALIT_RAD_ETILGAN` |
| 436 | 34238 | 13. Turli muhitlarda elektr toki | C | B | `JAVOB_HARFI` |
| 437 | 34248 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 438 | 34294 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 439 | 34319 | 5. Mexanik tebranishlar va to'lqinlar | E | C | `JAVOB_HARFI` |
| 440 | 34329 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 441 | 34341 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 442 | 34356 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | C | `JAVOB_HARFI` |
| 443 | 34366 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 444 | 34383 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 445 | 34393 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 446 | 34400 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 447 | 34404 | 11. Elektrostatika | A | C | `JAVOB_HARFI` |
| 448 | 34408 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 449 | 34412 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 450 | 34417 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | A | `JAVOB_HARFI` |
| 451 | 34419 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 452 | 34421 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 453 | 34427 | 17. Fotometriya va geometrik optika | D | C | `JAVOB_HARFI` |
| 454 | 34432 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 455 | 34438 | 5. Mexanik tebranishlar va to'lqinlar | E | A | `JAVOB_HARFI` |
| 456 | 34443 | 11. Elektrostatika | B | D | `JAVOB_HARFI` |
| 457 | 34444 | 9. Issiqlik hodisalari va agregat holatlar | C | B | `JAVOB_HARFI` |
| 458 | 34446 | 9. Issiqlik hodisalari va agregat holatlar | D | A | `JAVOB_HARFI` |
| 459 | 34459 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | C | `JAVOB_HARFI` |
| 460 | 34471 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 461 | 34499 | 12. O'zgarmas elektr toki | D | E | `JAVOB_HARFI` |
| 462 | 34526 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 463 | 34535 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 464 | 34536 | 11. Elektrostatika | D | A | `JAVOB_HARFI` |
| 465 | 34541 | 19. Maxsus nisbiylik nazariyasi | A | B | `JAVOB_HARFI` |
| 466 | 34635 | 5. Mexanik tebranishlar va to'lqinlar | B | B varianti (3 cm, 0,1 Hz) ikki xato | `KALIT_RAD_ETILGAN` |
| 467 | 34649 | 5. Mexanik tebranishlar va to'lqinlar | B | B va C variantlari ω ni 0,1 (uzunlikning | `KALIT_RAD_ETILGAN` |
| 468 | 34651 | 5. Mexanik tebranishlar va to'lqinlar | A | A va C variantlari (cos va sin ifodalari | `KALIT_RAD_ETILGAN` |
| 469 | 34685 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 470 | 34691 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 471 | 34698 | 7. Ideal gaz qonunlari | A | C | `JAVOB_HARFI` |
| 472 | 34704 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 473 | 34707 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 474 | 34709 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 475 | 34733 | 1. Kinematika | C | C va D variantlari noto'g'ri | `KALIT_RAD_ETILGAN` |
| 476 | 34762 | 7. Ideal gaz qonunlari | D | C | `JAVOB_HARFI` |
| 477 | 34771 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 478 | 34776 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 479 | 34809 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 480 | 34815 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 481 | 34838 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 482 | 34921 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 483 | 34922 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 484 | 34990 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 485 | 34992 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 486 | 34994 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 487 | 34996 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 488 | 35002 | 2. Dinamika. Nyuton qonunlari va kuchlar | E | D | `JAVOB_HARFI` |
| 489 | 35004 | 2. Dinamika. Nyuton qonunlari va kuchlar | E | B | `JAVOB_HARFI` |
| 490 | 35006 | 12. O'zgarmas elektr toki | D | B | `JAVOB_HARFI` |
| 491 | 35010 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | E | `JAVOB_HARFI` |
| 492 | 35014 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | E | `JAVOB_HARFI` |
| 493 | 35019 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 494 | 35022 | 2. Dinamika. Nyuton qonunlari va kuchlar | E | C | `JAVOB_HARFI` |
| 495 | 35024 | 2. Dinamika. Nyuton qonunlari va kuchlar | E | B | `JAVOB_HARFI` |
| 496 | 35026 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | E | `JAVOB_HARFI` |
| 497 | 35028 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | E | `JAVOB_HARFI` |
| 498 | 35031 | 2. Dinamika. Nyuton qonunlari va kuchlar | E | B | `JAVOB_HARFI` |
| 499 | 35038 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 500 | 35040 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 501 | 35058 | 17. Fotometriya va geometrik optika | C | A | `JAVOB_HARFI` |
| 502 | 35084 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 503 | 35086 | 5. Mexanik tebranishlar va to'lqinlar | E | C | `JAVOB_HARFI` |
| 504 | 35094 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 505 | 35129 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 506 | 35204 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 507 | 35210 | 6. Molekulyar-kinetik nazariya asoslari | C | C va E variantlari — nisbiy atom/molekul | `KALIT_RAD_ETILGAN` |
| 508 | 35216 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 509 | 35219 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 510 | 35222 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 511 | 35228 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 512 | 35234 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 513 | 35237 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 514 | 35242 | 9. Issiqlik hodisalari va agregat holatlar | D | B | `JAVOB_HARFI` |
| 515 | 35245 | 11. Elektrostatika | C | B | `JAVOB_HARFI` |
| 516 | 35251 | 11. Elektrostatika | B | C | `JAVOB_HARFI` |
| 517 | 35255 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 518 | 35257 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 519 | 35260 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 520 | 35261 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | E | `JAVOB_HARFI` |
| 521 | 35263 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | E | `JAVOB_HARFI` |
| 522 | 35277 | 13. Turli muhitlarda elektr toki | D | E | `JAVOB_HARFI` |
| 523 | 35295 | 14. Magnit maydon | D | B | `JAVOB_HARFI` |
| 524 | 35297 | 11. Elektrostatika | C | B | `JAVOB_HARFI` |
| 525 | 35323 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 526 | 35324 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 527 | 35325 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 528 | 35326 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 529 | 35329 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 530 | 35333 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 531 | 35335 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 532 | 35337 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 533 | 35339 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 534 | 35343 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 535 | 35345 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 536 | 35373 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 537 | 35375 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 538 | 35466 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 539 | 35531 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 540 | 35553 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 541 | 35554 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 542 | 35555 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 543 | 35556 | 1. Kinematika | A | E | `JAVOB_HARFI` |
| 544 | 35557 | 1. Kinematika | E | B | `JAVOB_HARFI` |
| 545 | 35560 | 1. Kinematika | C | E | `JAVOB_HARFI` |
| 546 | 35561 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 547 | 35562 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 548 | 35563 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 549 | 35564 | 1. Kinematika | D | E | `JAVOB_HARFI` |
| 550 | 35565 | 1. Kinematika | A | E | `JAVOB_HARFI` |
| 551 | 35566 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 552 | 35567 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 553 | 35570 | 1. Kinematika | C | E | `JAVOB_HARFI` |
| 554 | 35571 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 555 | 35572 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 556 | 35573 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 557 | 35574 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 558 | 35579 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 559 | 35581 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 560 | 35583 | 1. Kinematika | E | D | `JAVOB_HARFI` |
| 561 | 35585 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 562 | 35586 | 14. Magnit maydon | C | E | `JAVOB_HARFI` |
| 563 | 35587 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 564 | 35595 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 565 | 35597 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 566 | 35599 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 567 | 35601 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 568 | 35604 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 569 | 35607 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 570 | 35614 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 571 | 35674 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | E | `FAQAT_HARFI` |
| 572 | 35704 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 573 | 35707 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 574 | 35797 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 575 | 35802 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 576 | 35803 | 14. Magnit maydon | D | B | `JAVOB_HARFI` |
| 577 | 35804 | 11. Elektrostatika | D | B | `JAVOB_HARFI` |
| 578 | 35808 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 579 | 35815 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 580 | 35833 | 4. Statika va gidro-aerostatika | E | C | `JAVOB_HARFI` |
| 581 | 35857 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 582 | 35858 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 583 | 35905 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 584 | 35909 | 3. Saqlanish qonunlari | D | E | `JAVOB_HARFI` |
| 585 | 35974 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 586 | 35979 | 3. Saqlanish qonunlari | E | C | `JAVOB_HARFI` |
| 587 | 35982 | 14. Magnit maydon | C | A | `JAVOB_HARFI` |
| 588 | 35983 | 14. Magnit maydon | D | A | `JAVOB_HARFI` |
| 589 | 36021 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 590 | 36072 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 591 | 36191 | 3. Saqlanish qonunlari | E | D | `JAVOB_HARFI` |
| 592 | 36197 | 3. Saqlanish qonunlari | E | C | `JAVOB_HARFI` |
| 593 | 36207 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 594 | 36209 | 3. Saqlanish qonunlari | E | A | `JAVOB_HARFI` |
| 595 | 36233 | 3. Saqlanish qonunlari | A | E | `JAVOB_HARFI` |
| 596 | 36312 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 597 | 36314 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 598 | 36318 | 3. Saqlanish qonunlari | C | E | `JAVOB_HARFI` |
| 599 | 36326 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 600 | 36330 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 601 | 36332 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 602 | 36334 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 603 | 36337 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | A | E | `JAVOB_HARFI` |
| 604 | 36356 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | A | E | `JAVOB_HARFI` |
| 605 | 36375 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 606 | 36378 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 607 | 36380 | 3. Saqlanish qonunlari | D | E | `JAVOB_HARFI` |
| 608 | 36408 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 609 | 36473 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | E | `JAVOB_HARFI` |
| 610 | 36494 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | E | `JAVOB_HARFI` |
| 611 | 36519 | 3. Saqlanish qonunlari | B | E | `JAVOB_HARFI` |
| 612 | 36581 | 17. Fotometriya va geometrik optika | C | E | `JAVOB_HARFI` |
| 613 | 36666 | 17. Fotometriya va geometrik optika | A | E | `JAVOB_HARFI` |
| 614 | 36736 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 615 | 36742 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | C | `JAVOB_HARFI` |
| 616 | 36869 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 617 | 36915 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 618 | 36917 | 4. Statika va gidro-aerostatika | B | E | `JAVOB_HARFI` |
| 619 | 37033 | 14. Magnit maydon | A | D | `JAVOB_HARFI` |
| 620 | 37092 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 621 | 37093 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 622 | 37094 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 623 | 37095 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 624 | 37096 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 625 | 37097 | 1. Kinematika | E | B | `JAVOB_HARFI` |
| 626 | 37098 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 627 | 37099 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 628 | 37100 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 629 | 37101 | 1. Kinematika | E | D | `JAVOB_HARFI` |
| 630 | 37102 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 631 | 37103 | 1. Kinematika | E | B | `JAVOB_HARFI` |
| 632 | 37104 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 633 | 37105 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 634 | 37106 | 1. Kinematika | E | B | `JAVOB_HARFI` |
| 635 | 37107 | 1. Kinematika | E | D | `JAVOB_HARFI` |
| 636 | 37108 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 637 | 37152 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 638 | 37154 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 639 | 37156 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 640 | 37158 | 1. Kinematika | E | D | `JAVOB_HARFI` |
| 641 | 37160 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 642 | 37162 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 643 | 37164 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 644 | 37164 | 1. Kinematika | B | B varianti noto'g'ri | `KALIT_RAD_ETILGAN` |
| 645 | 37166 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 646 | 37167 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 647 | 37168 | 1. Kinematika | D | E | `JAVOB_HARFI` |
| 648 | 37243 | 12. O'zgarmas elektr toki | A | D | `JAVOB_HARFI` |
| 649 | 37246 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 650 | 37299 | 7. Ideal gaz qonunlari | A | C | `JAVOB_HARFI` |
| 651 | 37306 | 19. Maxsus nisbiylik nazariyasi | A | D | `JAVOB_HARFI` |
| 652 | 37340 | 19. Maxsus nisbiylik nazariyasi | C | A | `JAVOB_HARFI` |
| 653 | 37432 | 19. Maxsus nisbiylik nazariyasi | A | B | `JAVOB_HARFI` |
| 654 | 37455 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | E | D | `JAVOB_HARFI` |
| 655 | 37472 | 3. Saqlanish qonunlari | E | B | `JAVOB_HARFI` |
| 656 | 37476 | 7. Ideal gaz qonunlari | E | B | `JAVOB_HARFI` |
| 657 | 37488 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 658 | 37496 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 659 | 37519 | 20. Yorug'likning kvant tabiati | D | A | `JAVOB_HARFI` |
| 660 | 37527 | 20. Yorug'likning kvant tabiati | E | B | `JAVOB_HARFI` |
| 661 | 37566 | 20. Yorug'likning kvant tabiati | D | E | `JAVOB_HARFI` |
| 662 | 37656 | 20. Yorug'likning kvant tabiati | A | C | `JAVOB_HARFI` |
| 663 | 37674 | 20. Yorug'likning kvant tabiati | A | B | `JAVOB_HARFI` |
| 664 | 37703 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 665 | 37707 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 666 | 37716 | 15. Elektromagnit induksiya | E | B | `JAVOB_HARFI` |
| 667 | 37719 | 18. To'lqin optikasi | D | A | `FAQAT_HARFI` |
| 668 | 37737 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 669 | 37745 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 670 | 37748 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 671 | 37770 | 12. O'zgarmas elektr toki | D | C | `JAVOB_HARFI` |
| 672 | 37776 | 15. Elektromagnit induksiya | B | C | `JAVOB_HARFI` |
| 673 | 37784 | 21. Atom fizikasi | B | A | `JAVOB_HARFI` |
| 674 | 37803 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | D | `JAVOB_HARFI` |
| 675 | 37880 | 12. O'zgarmas elektr toki | A | D | `JAVOB_HARFI` |
| 676 | 37940 | 12. O'zgarmas elektr toki | C | A | `JAVOB_HARFI` |
| 677 | 37942 | 12. O'zgarmas elektr toki | A | D | `JAVOB_HARFI` |
| 678 | 37945 | 14. Magnit maydon | A | B | `JAVOB_HARFI` |
| 679 | 37963 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 680 | 37966 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 681 | 38128 | 14. Magnit maydon | B | D | `JAVOB_HARFI` |
| 682 | 38134 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 683 | 38153 | 6. Molekulyar-kinetik nazariya asoslari | C | E | `JAVOB_HARFI` |
| 684 | 38191 | 3. Saqlanish qonunlari | C | E | `JAVOB_HARFI` |
| 685 | 38200 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 686 | 38219 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 687 | 38222 | 11. Elektrostatika | C | B | `JAVOB_HARFI` |
| 688 | 38248 | 3. Saqlanish qonunlari | E | A | `JAVOB_HARFI` |
| 689 | 38250 | 7. Ideal gaz qonunlari | B | E | `JAVOB_HARFI` |
| 690 | 38254 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 691 | 38413 | 22. Atom yadrosi fizikasi | C | D | `JAVOB_HARFI` |
| 692 | 38421 | 17. Fotometriya va geometrik optika | D | C | `JAVOB_HARFI` |
| 693 | 38421 | 17. Fotometriya va geometrik optika | D | D va E variantlari noto'g'ri | `KALIT_RAD_ETILGAN` |
| 694 | 38439 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 695 | 38444 | 18. To'lqin optikasi | D | A | `JAVOB_HARFI` |
| 696 | 38458 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 697 | 38488 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 698 | 38490 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 699 | 38515 | 8. Termodinamika asoslari | C | A | `JAVOB_HARFI` |
| 700 | 38555 | 3. Saqlanish qonunlari | A | E | `JAVOB_HARFI` |
| 701 | 38591 | 1. Kinematika | E | B | `JAVOB_HARFI` |
| 702 | 38593 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 703 | 38598 | 4. Statika va gidro-aerostatika | E | B | `JAVOB_HARFI` |
| 704 | 38601 | 22. Atom yadrosi fizikasi | B | D | `JAVOB_HARFI` |
| 705 | 38658 | 7. Ideal gaz qonunlari | A | D | `JAVOB_HARFI` |
| 706 | 38659 | 10. Suyuqlik va qattiq jismlar xossalari | B | D | `JAVOB_HARFI` |
| 707 | 38661 | 12. O'zgarmas elektr toki | D | B | `JAVOB_HARFI` |
| 708 | 38691 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 709 | 38704 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 710 | 38706 | 1. Kinematika | B | E | `JAVOB_HARFI` |
| 711 | 38803 | 12. O'zgarmas elektr toki | D | C | `JAVOB_HARFI` |
| 712 | 38812 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 713 | 38820 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 714 | 38825 | 9. Issiqlik hodisalari va agregat holatlar | B | D | `JAVOB_HARFI` |
| 715 | 38833 | 21. Atom fizikasi | E | B | `JAVOB_HARFI` |
| 716 | 38843 | 22. Atom yadrosi fizikasi | A | C | `JAVOB_HARFI` |
| 717 | 38850 | 21. Atom fizikasi | E | C | `JAVOB_HARFI` |
| 718 | 38851 | 21. Atom fizikasi | D | B | `JAVOB_HARFI` |
| 719 | 38854 | 21. Atom fizikasi | E | B | `FAQAT_HARFI` |
| 720 | 38860 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 721 | 38874 | 9. Issiqlik hodisalari va agregat holatlar | C | A | `JAVOB_HARFI` |
| 722 | 38877 | 12. O'zgarmas elektr toki | C | B | `JAVOB_HARFI` |
| 723 | 38878 | 13. Turli muhitlarda elektr toki | B | D | `JAVOB_HARFI` |
| 724 | 38880 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 725 | 38882 | 22. Atom yadrosi fizikasi | D | A | `JAVOB_HARFI` |
| 726 | 38883 | 22. Atom yadrosi fizikasi | E | A | `JAVOB_HARFI` |
| 727 | 38886 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 728 | 38892 | 22. Atom yadrosi fizikasi | E | D | `JAVOB_HARFI` |
| 729 | 38903 | 21. Atom fizikasi | A | C | `JAVOB_HARFI` |
| 730 | 38913 | 7. Ideal gaz qonunlari | D | B | `JAVOB_HARFI` |
| 731 | 38921 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 732 | 38922 | 22. Atom yadrosi fizikasi | E | B | `JAVOB_HARFI` |
| 733 | 38923 | 22. Atom yadrosi fizikasi | A | E | `JAVOB_HARFI` |
| 734 | 38924 | 22. Atom yadrosi fizikasi | A | E | `JAVOB_HARFI` |
| 735 | 38925 | 22. Atom yadrosi fizikasi | D | C | `JAVOB_HARFI` |
| 736 | 38927 | 22. Atom yadrosi fizikasi | B | E | `JAVOB_HARFI` |
| 737 | 38929 | 22. Atom yadrosi fizikasi | C | A | `JAVOB_HARFI` |
| 738 | 38931 | 22. Atom yadrosi fizikasi | A | B | `JAVOB_HARFI` |
| 739 | 38937 | 22. Atom yadrosi fizikasi | D | B | `FAQAT_HARFI` |
| 740 | 38938 | 22. Atom yadrosi fizikasi | A | B | `FAQAT_HARFI` |
| 741 | 38944 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 742 | 38947 | 7. Ideal gaz qonunlari | C | D | `JAVOB_HARFI` |
| 743 | 38968 | 13. Turli muhitlarda elektr toki | B | A | `JAVOB_HARFI` |
| 744 | 38970 | 15. Elektromagnit induksiya | D | A | `JAVOB_HARFI` |
| 745 | 38973 | 21. Atom fizikasi | C | A | `JAVOB_HARFI` |
| 746 | 39004 | 12. O'zgarmas elektr toki | C | A | `JAVOB_HARFI` |
| 747 | 39012 | 22. Atom yadrosi fizikasi | A | C | `JAVOB_HARFI` |
| 748 | 39018 | 11. Elektrostatika | C | A | `JAVOB_HARFI` |
| 749 | 39021 | 12. O'zgarmas elektr toki | C | D | `JAVOB_HARFI` |
| 750 | 39050 | 14. Magnit maydon | C | A | `JAVOB_HARFI` |
| 751 | 39063 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 752 | 39092 | 7. Ideal gaz qonunlari | B | C | `JAVOB_HARFI` |
| 753 | 39100 | 11. Elektrostatika | B | A | `JAVOB_HARFI` |
| 754 | 39100 | 11. Elektrostatika | B | B va C variantlarida surat kq (kq^{2} em | `KALIT_RAD_ETILGAN` |
| 755 | 39104 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 756 | 39105 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 757 | 39108 | 9. Issiqlik hodisalari va agregat holatlar | D | D variantidagi «kritik temperaturadan pa | `KALIT_RAD_ETILGAN` |
| 758 | 39138 | 22. Atom yadrosi fizikasi | B | E | `JAVOB_HARFI` |
| 759 | 39144 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 760 | 39160 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 761 | 39160 | 22. Atom yadrosi fizikasi | B | B varianti (bitta γ) noto'g'ri | `KALIT_RAD_ETILGAN` |
| 762 | 39163 | 15. Elektromagnit induksiya | C | B | `JAVOB_HARFI` |
| 763 | 39183 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 764 | 39203 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 765 | 39204 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 766 | 39206 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 767 | 39236 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 768 | 39237 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 769 | 39238 | 8. Termodinamika asoslari | C | A | `JAVOB_HARFI` |
| 770 | 39240 | 11. Elektrostatika | A | D | `JAVOB_HARFI` |
| 771 | 39241 | 11. Elektrostatika | A | D | `JAVOB_HARFI` |
| 772 | 39244 | 7. Ideal gaz qonunlari | D | B | `JAVOB_HARFI` |
| 773 | 39259 | 15. Elektromagnit induksiya | C | A | `JAVOB_HARFI` |
| 774 | 39261 | 17. Fotometriya va geometrik optika | D | A | `JAVOB_HARFI` |
| 775 | 39262 | 17. Fotometriya va geometrik optika | A | B | `JAVOB_HARFI` |
| 776 | 39269 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 777 | 39273 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 778 | 39284 | 11. Elektrostatika | B | C | `JAVOB_HARFI` |
| 779 | 39288 | 8. Termodinamika asoslari | C | A | `JAVOB_HARFI` |
| 780 | 39297 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | A | B | `JAVOB_HARFI` |
| 781 | 39299 | 17. Fotometriya va geometrik optika | A | B | `JAVOB_HARFI` |
| 782 | 39307 | 11. Elektrostatika | D | C | `JAVOB_HARFI` |
| 783 | 39311 | 14. Magnit maydon | A | C | `JAVOB_HARFI` |
| 784 | 39312 | 15. Elektromagnit induksiya | D | A | `JAVOB_HARFI` |
| 785 | 39319 | 15. Elektromagnit induksiya | B | D | `JAVOB_HARFI` |
| 786 | 39323 | 20. Yorug'likning kvant tabiati | B | C | `JAVOB_HARFI` |
| 787 | 39324 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 788 | 39325 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | A | C | `JAVOB_HARFI` |
| 789 | 39327 | 17. Fotometriya va geometrik optika | A | B | `JAVOB_HARFI` |
| 790 | 39351 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 791 | 39356 | 7. Ideal gaz qonunlari | D | A | `JAVOB_HARFI` |
| 792 | 39399 | 15. Elektromagnit induksiya | D | C | `JAVOB_HARFI` |
| 793 | 39403 | 20. Yorug'likning kvant tabiati | D | B | `JAVOB_HARFI` |
| 794 | 39404 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 795 | 39410 | 7. Ideal gaz qonunlari | C | D | `JAVOB_HARFI` |
| 796 | 39412 | 8. Termodinamika asoslari | A | B | `JAVOB_HARFI` |
| 797 | 39413 | 9. Issiqlik hodisalari va agregat holatlar | D | C | `JAVOB_HARFI` |
| 798 | 39415 | 11. Elektrostatika | C | D | `JAVOB_HARFI` |
| 799 | 39416 | 13. Turli muhitlarda elektr toki | A | D | `JAVOB_HARFI` |
| 800 | 39417 | 14. Magnit maydon | C | D | `JAVOB_HARFI` |
| 801 | 39423 | 17. Fotometriya va geometrik optika | C | D | `JAVOB_HARFI` |
| 802 | 39433 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 803 | 39437 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 804 | 39442 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 805 | 39451 | 7. Ideal gaz qonunlari | D | B | `JAVOB_HARFI` |
| 806 | 39455 | 12. O'zgarmas elektr toki | D | A | `JAVOB_HARFI` |
| 807 | 39483 | 22. Atom yadrosi fizikasi | A | B | `JAVOB_HARFI` |
| 808 | 39495 | 9. Issiqlik hodisalari va agregat holatlar | A | B | `JAVOB_HARFI` |
| 809 | 39498 | 12. O'zgarmas elektr toki | B | D | `JAVOB_HARFI` |
| 810 | 39499 | 13. Turli muhitlarda elektr toki | A | D | `JAVOB_HARFI` |
| 811 | 39500 | 14. Magnit maydon | C | A | `JAVOB_HARFI` |
| 812 | 39508 | 15. Elektromagnit induksiya | A | B | `JAVOB_HARFI` |
| 813 | 39512 | 20. Yorug'likning kvant tabiati | D | B | `JAVOB_HARFI` |
| 814 | 39522 | 17. Fotometriya va geometrik optika | D | B | `JAVOB_HARFI` |
| 815 | 39546 | 7. Ideal gaz qonunlari | A | B | `JAVOB_HARFI` |
| 816 | 39548 | 12. O'zgarmas elektr toki | B | A | `JAVOB_HARFI` |
| 817 | 39636 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 818 | 39652 | 7. Ideal gaz qonunlari | C | B | `JAVOB_HARFI` |
| 819 | 39690 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 820 | 39743 | 11. Elektrostatika | B | B varianti noto'g'ri | `KALIT_RAD_ETILGAN` |
| 821 | 39759 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | B varianti (r_{1} − r_{2}) maxraji bilan | `KALIT_RAD_ETILGAN` |
| 822 | 39774 | 17. Fotometriya va geometrik optika | E | C | `JAVOB_HARFI` |
| 823 | 39777 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 824 | 39778 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 825 | 39783 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 826 | 39784 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 827 | 39785 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 828 | 39789 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 829 | 39791 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 830 | 39793 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 831 | 39795 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 832 | 39801 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 833 | 39805 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 834 | 39822 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 835 | 39829 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 836 | 39842 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 837 | 39843 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 838 | 39846 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 839 | 39850 | 5. Mexanik tebranishlar va to'lqinlar | B | B variantiga eng yaqin, boshqa variantla | `KALIT_RAD_ETILGAN` |
| 840 | 39866 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 841 | 39880 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 842 | 39884 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 843 | 39902 | 7. Ideal gaz qonunlari | D | C | `JAVOB_HARFI` |
| 844 | 39919 | 7. Ideal gaz qonunlari | B | D | `JAVOB_HARFI` |
| 845 | 39922 | 7. Ideal gaz qonunlari | A | B | `JAVOB_HARFI` |
| 846 | 39925 | 7. Ideal gaz qonunlari | A | A varianti aynan shu xato | `KALIT_RAD_ETILGAN` |
| 847 | 40037 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 848 | 40090 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 849 | 40095 | 1. Kinematika | D | A | `FAQAT_HARFI` |
| 850 | 40098 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 851 | 40116 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 852 | 40394 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 853 | 40395 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 854 | 40396 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 855 | 40398 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 856 | 40399 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 857 | 40400 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 858 | 40401 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 859 | 40402 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 860 | 40403 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 861 | 40404 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 862 | 40405 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 863 | 40406 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 864 | 40408 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 865 | 40409 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 866 | 40410 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 867 | 40411 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 868 | 40412 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 869 | 40413 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 870 | 40414 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 871 | 40415 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 872 | 40416 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 873 | 40417 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 874 | 40418 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 875 | 40420 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 876 | 40423 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 877 | 40424 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 878 | 40425 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 879 | 40426 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 880 | 40427 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 881 | 40428 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 882 | 40429 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 883 | 40431 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 884 | 40432 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 885 | 40434 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 886 | 40435 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 887 | 40436 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 888 | 40437 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 889 | 40438 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 890 | 40439 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 891 | 40441 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 892 | 40442 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 893 | 40443 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 894 | 40444 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 895 | 40445 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 896 | 40446 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 897 | 40447 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 898 | 40449 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 899 | 40450 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 900 | 40451 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 901 | 40452 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 902 | 40453 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 903 | 40454 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 904 | 40455 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 905 | 40456 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 906 | 40457 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 907 | 40458 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 908 | 40459 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 909 | 40461 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 910 | 40462 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 911 | 40464 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 912 | 40465 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 913 | 40468 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 914 | 40469 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 915 | 40472 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 916 | 40473 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 917 | 40475 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 918 | 40477 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 919 | 40480 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 920 | 40481 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 921 | 40482 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 922 | 40483 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 923 | 40484 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 924 | 40485 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 925 | 40486 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 926 | 40487 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 927 | 40488 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 928 | 40490 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 929 | 40491 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 930 | 40493 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 931 | 40497 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 932 | 40499 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 933 | 40500 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 934 | 40501 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 935 | 40502 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 936 | 40503 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 937 | 40504 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 938 | 40505 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 939 | 40506 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 940 | 40507 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 941 | 40508 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 942 | 40509 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 943 | 40510 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 944 | 40514 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 945 | 40518 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 946 | 40520 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 947 | 40521 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 948 | 40522 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 949 | 40523 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 950 | 40525 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 951 | 40527 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 952 | 40528 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 953 | 40530 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 954 | 40532 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 955 | 40533 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 956 | 40534 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 957 | 40535 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 958 | 40536 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 959 | 40538 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 960 | 40540 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 961 | 40541 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 962 | 40543 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 963 | 40544 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 964 | 40545 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 965 | 40550 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 966 | 40551 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 967 | 40552 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 968 | 40553 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 969 | 40555 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 970 | 40558 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 971 | 40560 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 972 | 40564 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 973 | 40565 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 974 | 40566 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 975 | 40567 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 976 | 40568 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 977 | 40569 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 978 | 40572 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 979 | 40573 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 980 | 40574 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | C | `JAVOB_HARFI` |
| 981 | 40575 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 982 | 40576 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 983 | 40578 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 984 | 40579 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 985 | 40580 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 986 | 40581 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 987 | 40582 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 988 | 40584 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 989 | 40585 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 990 | 40586 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 991 | 40587 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 992 | 40588 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 993 | 40589 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 994 | 40590 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 995 | 40591 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 996 | 40592 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 997 | 40593 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 998 | 40595 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 999 | 40596 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 1000 | 40597 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1001 | 40598 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 1002 | 40600 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 1003 | 40601 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1004 | 40603 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1005 | 40605 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 1006 | 40606 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 1007 | 40607 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1008 | 40608 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1009 | 40609 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1010 | 40611 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1011 | 40612 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1012 | 40613 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1013 | 40614 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1014 | 40615 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1015 | 40618 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 1016 | 40619 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1017 | 40620 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 1018 | 40621 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 1019 | 40622 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 1020 | 40623 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 1021 | 40624 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1022 | 40625 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1023 | 40626 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1024 | 40627 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 1025 | 40628 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | C | `JAVOB_HARFI` |
| 1026 | 40629 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1027 | 40630 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1028 | 40635 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1029 | 40636 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | A | `JAVOB_HARFI` |
| 1030 | 40637 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1031 | 40638 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1032 | 40640 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1033 | 40641 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1034 | 40642 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1035 | 40643 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1036 | 40644 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1037 | 40646 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1038 | 40647 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 1039 | 40648 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 1040 | 40649 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 1041 | 40651 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1042 | 40652 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 1043 | 40653 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1044 | 40654 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1045 | 40656 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1046 | 40657 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1047 | 40658 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | A | `JAVOB_HARFI` |
| 1048 | 40661 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | D | `JAVOB_HARFI` |
| 1049 | 40662 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1050 | 40663 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1051 | 40664 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 1052 | 40667 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | D | `JAVOB_HARFI` |
| 1053 | 40668 | 2. Dinamika. Nyuton qonunlari va kuchlar | B | D | `JAVOB_HARFI` |
| 1054 | 40669 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 1055 | 40670 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 1056 | 40671 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1057 | 40672 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | B | `JAVOB_HARFI` |
| 1058 | 40673 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | B | `JAVOB_HARFI` |
| 1059 | 40675 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | B | `JAVOB_HARFI` |
| 1060 | 40676 | 2. Dinamika. Nyuton qonunlari va kuchlar | A | C | `JAVOB_HARFI` |
| 1061 | 40677 | 2. Dinamika. Nyuton qonunlari va kuchlar | C | A | `JAVOB_HARFI` |
| 1062 | 40678 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1063 | 40681 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1064 | 40683 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1065 | 40685 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1066 | 40688 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1067 | 40689 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1068 | 40692 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1069 | 40693 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1070 | 40694 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1071 | 40695 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1072 | 40697 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1073 | 40698 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1074 | 40699 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1075 | 40701 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1076 | 40702 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1077 | 40704 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1078 | 40705 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1079 | 40706 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1080 | 40707 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1081 | 40708 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1082 | 40709 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1083 | 40710 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1084 | 40712 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1085 | 40713 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1086 | 40714 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1087 | 40716 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1088 | 40717 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1089 | 40718 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1090 | 40719 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1091 | 40720 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1092 | 40721 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1093 | 40722 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1094 | 40723 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1095 | 40724 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1096 | 40726 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1097 | 40729 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1098 | 40730 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1099 | 40731 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1100 | 40732 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1101 | 40733 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1102 | 40734 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1103 | 40736 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1104 | 40737 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1105 | 40738 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1106 | 40741 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1107 | 40742 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1108 | 40743 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1109 | 40744 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1110 | 40746 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1111 | 40747 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1112 | 40749 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1113 | 40750 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1114 | 40751 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1115 | 40752 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1116 | 40755 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1117 | 40756 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1118 | 40757 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1119 | 40758 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1120 | 40760 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1121 | 40762 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1122 | 40764 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1123 | 40765 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1124 | 40767 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1125 | 40768 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1126 | 40769 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1127 | 40771 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1128 | 40772 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1129 | 40773 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1130 | 40774 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1131 | 40776 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1132 | 40777 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1133 | 40778 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1134 | 40779 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1135 | 40780 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1136 | 40781 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1137 | 40783 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1138 | 40785 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1139 | 40787 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1140 | 40788 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1141 | 40789 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1142 | 40790 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1143 | 40791 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1144 | 40792 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1145 | 40793 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1146 | 40794 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1147 | 40795 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1148 | 40796 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1149 | 40797 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1150 | 40799 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1151 | 40800 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1152 | 40801 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1153 | 40802 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1154 | 40803 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1155 | 40804 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1156 | 40806 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1157 | 40807 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1158 | 40809 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1159 | 40810 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1160 | 40812 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1161 | 40813 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1162 | 40816 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1163 | 40817 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1164 | 40818 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1165 | 40819 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1166 | 40820 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1167 | 40821 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1168 | 40822 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1169 | 40823 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1170 | 40824 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1171 | 40825 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1172 | 40826 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1173 | 40828 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1174 | 40830 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1175 | 40831 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1176 | 40832 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1177 | 40834 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1178 | 40835 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1179 | 40837 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1180 | 40838 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1181 | 40839 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1182 | 40840 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1183 | 40842 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1184 | 40843 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1185 | 40845 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1186 | 40846 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1187 | 40847 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1188 | 40848 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1189 | 40849 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1190 | 40851 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1191 | 40853 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1192 | 40854 | 1. Kinematika | C | A | `JAVOB_HARFI` |
| 1193 | 40855 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1194 | 40857 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1195 | 40858 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1196 | 40859 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1197 | 40860 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1198 | 40862 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1199 | 40863 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1200 | 40864 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1201 | 40866 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 1202 | 40867 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1203 | 40869 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1204 | 40872 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1205 | 40873 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1206 | 40874 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1207 | 40875 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 1208 | 40876 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1209 | 40877 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1210 | 40878 | 1. Kinematika | D | B | `JAVOB_HARFI` |
| 1211 | 40879 | 1. Kinematika | B | D | `JAVOB_HARFI` |
| 1212 | 40880 | 1. Kinematika | B | C | `JAVOB_HARFI` |
| 1213 | 40881 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1214 | 40882 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1215 | 40883 | 1. Kinematika | D | C | `JAVOB_HARFI` |
| 1216 | 40884 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1217 | 40885 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 1218 | 40886 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1219 | 40887 | 1. Kinematika | B | A | `JAVOB_HARFI` |
| 1220 | 40888 | 1. Kinematika | C | D | `JAVOB_HARFI` |
| 1221 | 40889 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1222 | 40892 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1223 | 40894 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1224 | 40895 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1225 | 40896 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1226 | 40897 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1227 | 40898 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1228 | 40900 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1229 | 40901 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1230 | 40902 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1231 | 40904 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1232 | 40905 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1233 | 40907 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1234 | 40908 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1235 | 40910 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1236 | 40911 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1237 | 40912 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1238 | 40913 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1239 | 40914 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1240 | 40916 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1241 | 40917 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1242 | 40918 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1243 | 40919 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1244 | 40920 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1245 | 40922 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1246 | 40923 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1247 | 40924 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1248 | 40925 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1249 | 40926 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1250 | 40927 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1251 | 40929 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1252 | 40930 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1253 | 40931 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1254 | 40932 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1255 | 40935 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1256 | 40936 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1257 | 40939 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1258 | 40940 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1259 | 40941 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1260 | 40943 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1261 | 40945 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1262 | 40947 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1263 | 40948 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1264 | 40951 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1265 | 40954 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1266 | 40955 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1267 | 40956 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1268 | 40957 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1269 | 40958 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1270 | 40959 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1271 | 40960 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1272 | 40961 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1273 | 40962 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1274 | 40963 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1275 | 40964 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1276 | 40965 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1277 | 40966 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1278 | 40967 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1279 | 40968 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1280 | 40969 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1281 | 40970 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1282 | 40971 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1283 | 40974 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1284 | 40975 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1285 | 40976 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1286 | 40977 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1287 | 40978 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1288 | 40979 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1289 | 40980 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1290 | 40981 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1291 | 40984 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1292 | 40985 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1293 | 40986 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1294 | 40989 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1295 | 40990 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1296 | 40991 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1297 | 40993 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1298 | 40994 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1299 | 40996 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1300 | 40997 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1301 | 40998 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1302 | 40999 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1303 | 41000 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1304 | 41002 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1305 | 41003 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1306 | 41004 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1307 | 41005 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1308 | 41006 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1309 | 41008 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1310 | 41009 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1311 | 41010 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1312 | 41011 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1313 | 41012 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1314 | 41013 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1315 | 41014 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1316 | 41015 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1317 | 41017 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1318 | 41018 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1319 | 41020 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1320 | 41021 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1321 | 41024 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1322 | 41025 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1323 | 41026 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1324 | 41027 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1325 | 41028 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1326 | 41030 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1327 | 41031 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1328 | 41032 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1329 | 41033 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1330 | 41034 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1331 | 41035 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1332 | 41036 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1333 | 41037 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1334 | 41038 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1335 | 41039 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1336 | 41040 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1337 | 41041 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1338 | 41042 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1339 | 41043 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1340 | 41044 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1341 | 41045 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1342 | 41046 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1343 | 41049 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1344 | 41051 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1345 | 41052 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1346 | 41053 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1347 | 41054 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1348 | 41055 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1349 | 41056 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1350 | 41057 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1351 | 41058 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1352 | 41059 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1353 | 41061 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1354 | 41063 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1355 | 41064 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1356 | 41065 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1357 | 41066 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1358 | 41067 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1359 | 41069 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1360 | 41070 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1361 | 41071 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1362 | 41073 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1363 | 41074 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1364 | 41075 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1365 | 41076 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1366 | 41077 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1367 | 41078 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1368 | 41079 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1369 | 41080 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1370 | 41082 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1371 | 41083 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1372 | 41084 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1373 | 41086 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1374 | 41087 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1375 | 41088 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1376 | 41089 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1377 | 41090 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1378 | 41092 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1379 | 41093 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1380 | 41094 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1381 | 41096 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1382 | 41097 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1383 | 41098 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1384 | 41100 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1385 | 41101 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1386 | 41102 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1387 | 41103 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1388 | 41104 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1389 | 41105 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1390 | 41106 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1391 | 41107 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1392 | 41108 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1393 | 41109 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1394 | 41110 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1395 | 41111 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1396 | 41116 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1397 | 41118 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1398 | 41119 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1399 | 41121 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1400 | 41122 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1401 | 41123 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1402 | 41125 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1403 | 41126 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1404 | 41127 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1405 | 41128 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1406 | 41130 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1407 | 41131 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1408 | 41132 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1409 | 41133 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1410 | 41135 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1411 | 41136 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1412 | 41137 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1413 | 41138 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1414 | 41139 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1415 | 41140 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1416 | 41141 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1417 | 41143 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1418 | 41144 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1419 | 41145 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1420 | 41146 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1421 | 41147 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1422 | 41148 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1423 | 41150 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1424 | 41151 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1425 | 41152 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1426 | 41153 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1427 | 41154 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1428 | 41155 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1429 | 41156 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1430 | 41157 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1431 | 41158 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1432 | 41159 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1433 | 41160 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1434 | 41162 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1435 | 41163 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1436 | 41164 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1437 | 41165 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1438 | 41166 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1439 | 41167 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1440 | 41168 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1441 | 41169 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1442 | 41170 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1443 | 41171 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1444 | 41172 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1445 | 41173 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1446 | 41174 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1447 | 41175 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1448 | 41177 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1449 | 41178 | 3. Saqlanish qonunlari | A | C | `JAVOB_HARFI` |
| 1450 | 41179 | 3. Saqlanish qonunlari | C | D | `JAVOB_HARFI` |
| 1451 | 41180 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1452 | 41181 | 3. Saqlanish qonunlari | D | C | `JAVOB_HARFI` |
| 1453 | 41182 | 3. Saqlanish qonunlari | A | B | `JAVOB_HARFI` |
| 1454 | 41183 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1455 | 41184 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1456 | 41185 | 3. Saqlanish qonunlari | B | D | `JAVOB_HARFI` |
| 1457 | 41186 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 1458 | 41187 | 3. Saqlanish qonunlari | D | A | `JAVOB_HARFI` |
| 1459 | 41188 | 3. Saqlanish qonunlari | B | A | `JAVOB_HARFI` |
| 1460 | 41189 | 3. Saqlanish qonunlari | C | B | `JAVOB_HARFI` |
| 1461 | 41190 | 3. Saqlanish qonunlari | C | A | `JAVOB_HARFI` |
| 1462 | 41191 | 3. Saqlanish qonunlari | D | B | `JAVOB_HARFI` |
| 1463 | 41193 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1464 | 41194 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1465 | 41195 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1466 | 41196 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1467 | 41197 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1468 | 41198 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1469 | 41199 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1470 | 41201 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1471 | 41202 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1472 | 41203 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1473 | 41204 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1474 | 41205 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1475 | 41206 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1476 | 41208 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1477 | 41209 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1478 | 41210 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1479 | 41211 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1480 | 41212 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1481 | 41213 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1482 | 41214 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1483 | 41220 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1484 | 41221 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1485 | 41223 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1486 | 41225 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1487 | 41226 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1488 | 41229 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1489 | 41232 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1490 | 41233 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1491 | 41236 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1492 | 41238 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1493 | 41239 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1494 | 41240 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1495 | 41241 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1496 | 41242 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1497 | 41243 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1498 | 41244 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1499 | 41246 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1500 | 41247 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1501 | 41248 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1502 | 41249 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1503 | 41250 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1504 | 41251 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1505 | 41254 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1506 | 41255 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1507 | 41256 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1508 | 41257 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1509 | 41258 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1510 | 41259 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1511 | 41260 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1512 | 41261 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1513 | 41262 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1514 | 41263 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1515 | 41264 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1516 | 41265 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1517 | 41266 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1518 | 41269 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1519 | 41271 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1520 | 41272 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1521 | 41274 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1522 | 41275 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1523 | 41278 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1524 | 41279 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1525 | 41280 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1526 | 41281 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1527 | 41282 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1528 | 41283 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1529 | 41284 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1530 | 41286 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1531 | 41287 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1532 | 41288 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1533 | 41289 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1534 | 41294 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1535 | 41295 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1536 | 41296 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1537 | 41297 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1538 | 41298 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1539 | 41302 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1540 | 41303 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1541 | 41304 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1542 | 41305 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1543 | 41306 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1544 | 41307 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1545 | 41309 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1546 | 41311 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1547 | 41312 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1548 | 41313 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1549 | 41314 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1550 | 41315 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1551 | 41316 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1552 | 41317 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1553 | 41318 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1554 | 41319 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1555 | 41322 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1556 | 41323 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1557 | 41325 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1558 | 41327 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1559 | 41328 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1560 | 41330 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1561 | 41331 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1562 | 41332 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1563 | 41333 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1564 | 41334 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1565 | 41335 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1566 | 41338 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1567 | 41340 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1568 | 41341 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1569 | 41342 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1570 | 41343 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1571 | 41344 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1572 | 41346 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1573 | 41348 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1574 | 41350 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1575 | 41351 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1576 | 41352 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1577 | 41353 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1578 | 41354 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1579 | 41355 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1580 | 41356 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1581 | 41357 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1582 | 41360 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1583 | 41361 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1584 | 41363 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1585 | 41365 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1586 | 41366 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1587 | 41367 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1588 | 41369 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1589 | 41371 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1590 | 41372 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1591 | 41374 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1592 | 41376 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1593 | 41377 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1594 | 41378 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1595 | 41381 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1596 | 41382 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1597 | 41384 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1598 | 41385 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1599 | 41386 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1600 | 41388 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1601 | 41389 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1602 | 41390 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1603 | 41391 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1604 | 41392 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1605 | 41393 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1606 | 41394 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1607 | 41395 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1608 | 41396 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1609 | 41398 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1610 | 41399 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1611 | 41400 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1612 | 41401 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1613 | 41402 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1614 | 41404 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1615 | 41405 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1616 | 41406 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1617 | 41407 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1618 | 41409 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1619 | 41410 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1620 | 41412 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1621 | 41413 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1622 | 41415 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1623 | 41416 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1624 | 41417 | 4. Statika va gidro-aerostatika | C | D | `JAVOB_HARFI` |
| 1625 | 41418 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1626 | 41420 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1627 | 41422 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 1628 | 41423 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1629 | 41424 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1630 | 41425 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1631 | 41426 | 4. Statika va gidro-aerostatika | C | A | `JAVOB_HARFI` |
| 1632 | 41427 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1633 | 41428 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1634 | 41429 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1635 | 41430 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1636 | 41431 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1637 | 41437 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1638 | 41439 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1639 | 41440 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 1640 | 41441 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1641 | 41442 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1642 | 41443 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1643 | 41444 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1644 | 41445 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 1645 | 41448 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1646 | 41452 | 4. Statika va gidro-aerostatika | A | C | `JAVOB_HARFI` |
| 1647 | 41453 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1648 | 41454 | 4. Statika va gidro-aerostatika | B | A | `JAVOB_HARFI` |
| 1649 | 41456 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1650 | 41457 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1651 | 41458 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1652 | 41459 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1653 | 41460 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1654 | 41461 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1655 | 41462 | 4. Statika va gidro-aerostatika | B | C | `JAVOB_HARFI` |
| 1656 | 41463 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1657 | 41465 | 4. Statika va gidro-aerostatika | D | B | `JAVOB_HARFI` |
| 1658 | 41466 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 1659 | 41467 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 1660 | 41468 | 4. Statika va gidro-aerostatika | D | A | `JAVOB_HARFI` |
| 1661 | 41469 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1662 | 41473 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1663 | 41474 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1664 | 41475 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1665 | 41476 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1666 | 41477 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1667 | 41478 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1668 | 41479 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1669 | 41480 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1670 | 41482 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1671 | 41483 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1672 | 41484 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1673 | 41485 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1674 | 41486 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1675 | 41487 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1676 | 41488 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1677 | 41490 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1678 | 41491 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1679 | 41492 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1680 | 41493 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1681 | 41494 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1682 | 41495 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1683 | 41496 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1684 | 41497 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1685 | 41498 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1686 | 41501 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1687 | 41502 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1688 | 41503 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1689 | 41504 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1690 | 41505 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1691 | 41506 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1692 | 41507 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1693 | 41508 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1694 | 41509 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1695 | 41510 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1696 | 41511 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1697 | 41512 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1698 | 41513 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1699 | 41515 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1700 | 41516 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1701 | 41517 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1702 | 41518 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1703 | 41519 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1704 | 41520 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1705 | 41521 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1706 | 41523 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1707 | 41525 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1708 | 41527 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1709 | 41528 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1710 | 41529 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1711 | 41530 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1712 | 41532 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1713 | 41535 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1714 | 41536 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1715 | 41537 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1716 | 41538 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1717 | 41539 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1718 | 41541 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1719 | 41543 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1720 | 41544 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1721 | 41545 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1722 | 41546 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1723 | 41547 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1724 | 41548 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1725 | 41550 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1726 | 41553 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1727 | 41554 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1728 | 41555 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1729 | 41556 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1730 | 41557 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1731 | 41558 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1732 | 41559 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1733 | 41560 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1734 | 41562 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1735 | 41564 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1736 | 41566 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1737 | 41568 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1738 | 41569 | 5. Mexanik tebranishlar va to'lqinlar | A | C | `JAVOB_HARFI` |
| 1739 | 41570 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1740 | 41702 | 1. Kinematika | C | B | `JAVOB_HARFI` |
| 1741 | 41705 | 1. Kinematika | A | C | `JAVOB_HARFI` |
| 1742 | 41706 | 3. Saqlanish qonunlari | A | D | `JAVOB_HARFI` |
| 1743 | 41708 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1744 | 41709 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1745 | 41711 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1746 | 41712 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1747 | 41713 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1748 | 41714 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1749 | 41716 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1750 | 41718 | 5. Mexanik tebranishlar va to'lqinlar | D | B | `JAVOB_HARFI` |
| 1751 | 41721 | 5. Mexanik tebranishlar va to'lqinlar | C | D | `JAVOB_HARFI` |
| 1752 | 41722 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1753 | 41723 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1754 | 41724 | 5. Mexanik tebranishlar va to'lqinlar | C | B | `JAVOB_HARFI` |
| 1755 | 41725 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1756 | 41727 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1757 | 41730 | 5. Mexanik tebranishlar va to'lqinlar | A | B | `JAVOB_HARFI` |
| 1758 | 41731 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1759 | 41732 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1760 | 41733 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1761 | 41734 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1762 | 41735 | 5. Mexanik tebranishlar va to'lqinlar | B | D | `JAVOB_HARFI` |
| 1763 | 41736 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1764 | 41737 | 5. Mexanik tebranishlar va to'lqinlar | C | A | `JAVOB_HARFI` |
| 1765 | 41738 | 5. Mexanik tebranishlar va to'lqinlar | A | D | `JAVOB_HARFI` |
| 1766 | 41740 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `JAVOB_HARFI` |
| 1767 | 41742 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 1768 | 41743 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 1769 | 41784 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 1770 | 41788 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1771 | 41790 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1772 | 41791 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 1773 | 41792 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1774 | 41793 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 1775 | 41794 | 6. Molekulyar-kinetik nazariya asoslari | D | B | `JAVOB_HARFI` |
| 1776 | 41795 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1777 | 41796 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1778 | 41797 | 6. Molekulyar-kinetik nazariya asoslari | D | B | `JAVOB_HARFI` |
| 1779 | 41801 | 6. Molekulyar-kinetik nazariya asoslari | C | A | `JAVOB_HARFI` |
| 1780 | 41802 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1781 | 41803 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1782 | 41804 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `JAVOB_HARFI` |
| 1783 | 41806 | 6. Molekulyar-kinetik nazariya asoslari | D | B | `JAVOB_HARFI` |
| 1784 | 41807 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `JAVOB_HARFI` |
| 1785 | 41809 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1786 | 41810 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 1787 | 41811 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 1788 | 41812 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1789 | 41813 | 6. Molekulyar-kinetik nazariya asoslari | D | B | `JAVOB_HARFI` |
| 1790 | 41833 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1791 | 41834 | 6. Molekulyar-kinetik nazariya asoslari | D | C | `JAVOB_HARFI` |
| 1792 | 41835 | 6. Molekulyar-kinetik nazariya asoslari | B | A | `JAVOB_HARFI` |
| 1793 | 41838 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `JAVOB_HARFI` |
| 1794 | 41839 | 6. Molekulyar-kinetik nazariya asoslari | D | C | `JAVOB_HARFI` |
| 1795 | 41840 | 6. Molekulyar-kinetik nazariya asoslari | B | A | `JAVOB_HARFI` |
| 1796 | 41841 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1797 | 41842 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1798 | 41844 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1799 | 41845 | 6. Molekulyar-kinetik nazariya asoslari | C | D | `JAVOB_HARFI` |
| 1800 | 41846 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1801 | 41847 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `JAVOB_HARFI` |
| 1802 | 41848 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1803 | 41849 | 6. Molekulyar-kinetik nazariya asoslari | D | C | `JAVOB_HARFI` |
| 1804 | 41850 | 6. Molekulyar-kinetik nazariya asoslari | B | A | `JAVOB_HARFI` |
| 1805 | 41851 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1806 | 41852 | 6. Molekulyar-kinetik nazariya asoslari | C | D | `JAVOB_HARFI` |
| 1807 | 41854 | 6. Molekulyar-kinetik nazariya asoslari | A | C | `JAVOB_HARFI` |
| 1808 | 41858 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 1809 | 41859 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 1810 | 41861 | 6. Molekulyar-kinetik nazariya asoslari | C | D | `JAVOB_HARFI` |
| 1811 | 41863 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1812 | 41866 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1813 | 41867 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
| 1814 | 41868 | 6. Molekulyar-kinetik nazariya asoslari | C | D | `JAVOB_HARFI` |
| 1815 | 41870 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 1816 | 41897 | 6. Molekulyar-kinetik nazariya asoslari | A | D | `JAVOB_HARFI` |
| 1817 | 41899 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1818 | 41901 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1819 | 41903 | 6. Molekulyar-kinetik nazariya asoslari | C | B | `JAVOB_HARFI` |
| 1820 | 41904 | 6. Molekulyar-kinetik nazariya asoslari | C | A | `JAVOB_HARFI` |
| 1821 | 41905 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1822 | 41906 | 6. Molekulyar-kinetik nazariya asoslari | B | D | `JAVOB_HARFI` |
| 1823 | 41907 | 6. Molekulyar-kinetik nazariya asoslari | A | C | `JAVOB_HARFI` |
| 1824 | 41908 | 6. Molekulyar-kinetik nazariya asoslari | D | B | `JAVOB_HARFI` |
| 1825 | 41909 | 6. Molekulyar-kinetik nazariya asoslari | B | A | `JAVOB_HARFI` |
| 1826 | 41910 | 6. Molekulyar-kinetik nazariya asoslari | B | C | `JAVOB_HARFI` |
| 1827 | 41912 | 6. Molekulyar-kinetik nazariya asoslari | A | B | `JAVOB_HARFI` |
