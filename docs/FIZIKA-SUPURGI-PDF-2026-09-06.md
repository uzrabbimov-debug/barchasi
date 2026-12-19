# Fizika savol banki — supurgi hisoboti

**Sana:** 2026-09-06  
**Qamrov:** faqat qc_passed (PDFga tushadigan)  
**Tekshirilgan savol:** 11662

Bu hisobot faqat XATO RO'YXATI. Hech narsa tuzatilmagan.

## Xato sinflari

| Sinf | Soni | Izoh |
|---|---|---|
| `SI_BUZUQ` | 600 | m/s2, kg/m3 — daraja belgisiz |
| `HARF_ZID` | 66 | izohdagi javob harfi kalitga zid |
| `VARIANT_TAKROR` | 42 | ikki chalg'ituvchi bir xil |
| `IKKI_TOGRI_JAVOB` | 8 | takror juftlikda KALIT bor — yechib bo'lmaydi |
| `KASR_YOQOLGAN` | 6 | importda kasr belgisi yo'qolgan |
| `KALIT_YOQ` | 3 | answer_key A-E emas |
| `IZOH_YOQ` | 3 | yechim matni bo'sh |
| `VARIANT_KAM` | 2 | 4 tadan kam variant |
| `KESIK_FUNKSIYA` | 1 | funksiya nomi kesilgan (arc, sin...) |

## `HARF_ZID` tafsiloti

Qaysi qoida topgani:

| Qoida | Soni |
|---|---|
| `JAVOB_HARFI` | 31 |
| `KALIT_RAD_ETILGAN` | 23 |
| `FAQAT_HARFI` | 12 |

Izohdagi matn kalit variantiga mosmi (tuzatish asosi EMAS,
faqat tartiblash uchun):

| Matn kalitga mos | Soni | Ma'nosi |
|---|---|---|
| ha | 8 | ehtimol faqat harf eskirgan |
| yo'q | 10 | fizik shubha kuchliroq |
| aniqlanmadi | 48 | harfdan keyin matn yo'q |

## Qayta yechish navbati

Fizik shubhasi kuchliroq bo'lganlar birinchi:

| # | ID | Mavzu | Kalit | Izohda | Qoida |
|---|---|---|---|---|---|
| 1 | 24392 | 17. Fotometriya va geometrik optika | C | B | `JAVOB_HARFI` |
| 2 | 24437 | 17. Fotometriya va geometrik optika | B | A | `JAVOB_HARFI` |
| 3 | 25707 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | B | C | `JAVOB_HARFI` |
| 4 | 26044 | 22. Atom yadrosi fizikasi | D | C | `JAVOB_HARFI` |
| 5 | 33046 | 14. Magnit maydon | C | C varianti tok o'rniga kuchlanish U ni s | `KALIT_RAD_ETILGAN` |
| 6 | 33379 | 17. Fotometriya va geometrik optika | A | C | `JAVOB_HARFI` |
| 7 | 35311 | 5. Mexanik tebranishlar va to'lqinlar | B | A | `JAVOB_HARFI` |
| 8 | 35988 | 4. Statika va gidro-aerostatika | A | B | `JAVOB_HARFI` |
| 9 | 35988 | 4. Statika va gidro-aerostatika | A | B | `FAQAT_HARFI` |
| 10 | 39855 | 5. Mexanik tebranishlar va to'lqinlar | D | C | `FAQAT_HARFI` |
| 11 | 25137 | 1. Kinematika | E | E variantda maxraj 2 emas | `KALIT_RAD_ETILGAN` |
| 12 | 25169 | 12. O'zgarmas elektr toki | A | A va D variantlari) — keng tarqalgan xat | `KALIT_RAD_ETILGAN` |
| 13 | 25413 | 19. Maxsus nisbiylik nazariyasi | B | B va C variantlaridagi h maxraji o'lchov | `KALIT_RAD_ETILGAN` |
| 14 | 25644 | 19. Maxsus nisbiylik nazariyasi | B | A | `JAVOB_HARFI` |
| 15 | 25834 | 21. Atom fizikasi | D | D varianti 2,56·10$^{-19}$ — bu 16·e, ya | `KALIT_RAD_ETILGAN` |
| 16 | 25856 | 21. Atom fizikasi | A | A varianti 10 — elektron QO'SHILGAN (man | `KALIT_RAD_ETILGAN` |
| 17 | 26033 | 22. Atom yadrosi fizikasi | B | C | `JAVOB_HARFI` |
| 18 | 26033 | 22. Atom yadrosi fizikasi | B | B varianti 3,7·10$^{-11}$ — λ ni N ga BO | `KALIT_RAD_ETILGAN` |
| 19 | 26045 | 22. Atom yadrosi fizikasi | D | D varianti mₚ va m$_{n}$ oldidagi koeffi | `KALIT_RAD_ETILGAN` |
| 20 | 27639 | 3. Saqlanish qonunlari | D | D varianti umuman ma'noli kattalik emas | `KALIT_RAD_ETILGAN` |
| 21 | 28901 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 22 | 29121 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 23 | 29169 | 4. Statika va gidro-aerostatika | C | B | `JAVOB_HARFI` |
| 24 | 29333 | 4. Statika va gidro-aerostatika | A | D | `JAVOB_HARFI` |
| 25 | 29428 | 4. Statika va gidro-aerostatika | B | D | `JAVOB_HARFI` |
| 26 | 30547 | 16. Elektromagnit tebranishlar, o'zgaruvchan tok va to'lqinlar | D | C | `JAVOB_HARFI` |
| 27 | 31351 | 3. Saqlanish qonunlari | B | C | `JAVOB_HARFI` |
| 28 | 31487 | 1. Kinematika | A | B | `JAVOB_HARFI` |
| 29 | 31916 | 8. Termodinamika asoslari | D | B | `JAVOB_HARFI` |
| 30 | 32039 | 1. Kinematika | A | B | `FAQAT_HARFI` |
| 31 | 32055 | 5. Mexanik tebranishlar va to'lqinlar | C | C varianti — tuzoq), chunki T ~ $\sqrt{l | `KALIT_RAD_ETILGAN` |
| 32 | 32324 | 6. Molekulyar-kinetik nazariya asoslari | D | A | `FAQAT_HARFI` |
| 33 | 32363 | 1. Kinematika | C | D | `FAQAT_HARFI` |
| 34 | 32987 | 1. Kinematika | D | A va D variantlari shu sababli noto'g'ri | `KALIT_RAD_ETILGAN` |
| 35 | 33184 | 17. Fotometriya va geometrik optika | D | C, D variantlari (botiq linzalar) mos em | `KALIT_RAD_ETILGAN` |
| 36 | 33518 | 5. Mexanik tebranishlar va to'lqinlar | D | A | `JAVOB_HARFI` |
| 37 | 33710 | 1. Kinematika | D | A | `FAQAT_HARFI` |
| 38 | 33927 | 1. Kinematika | B | B, D variantlarda tezlik SI ga o'tkazilm | `KALIT_RAD_ETILGAN` |
| 39 | 34188 | 1. Kinematika | E | C | `JAVOB_HARFI` |
| 40 | 34216 | 19. Maxsus nisbiylik nazariyasi | D | B va D variantlari noto'g'ri | `KALIT_RAD_ETILGAN` |
| 41 | 34421 | 5. Mexanik tebranishlar va to'lqinlar | B | C | `JAVOB_HARFI` |
| 42 | 34438 | 5. Mexanik tebranishlar va to'lqinlar | E | A | `JAVOB_HARFI` |
| 43 | 34635 | 5. Mexanik tebranishlar va to'lqinlar | B | B varianti (3 cm, 0,1 Hz) ikki xato | `KALIT_RAD_ETILGAN` |
| 44 | 34649 | 5. Mexanik tebranishlar va to'lqinlar | B | B va C variantlari ω ni 0,1 (uzunlikning | `KALIT_RAD_ETILGAN` |
| 45 | 34651 | 5. Mexanik tebranishlar va to'lqinlar | A | A va C variantlari (cos va sin ifodalari | `KALIT_RAD_ETILGAN` |
| 46 | 34733 | 1. Kinematika | C | C va D variantlari noto'g'ri | `KALIT_RAD_ETILGAN` |
| 47 | 34809 | 1. Kinematika | E | A | `JAVOB_HARFI` |
| 48 | 35210 | 6. Molekulyar-kinetik nazariya asoslari | C | C va E variantlari — nisbiy atom/molekul | `KALIT_RAD_ETILGAN` |
| 49 | 35466 | 1. Kinematika | A | D | `JAVOB_HARFI` |
| 50 | 35674 | 2. Dinamika. Nyuton qonunlari va kuchlar | D | E | `FAQAT_HARFI` |
| 51 | 35815 | 4. Statika va gidro-aerostatika | D | C | `JAVOB_HARFI` |
| 52 | 35909 | 3. Saqlanish qonunlari | D | E | `JAVOB_HARFI` |
| 53 | 36869 | 1. Kinematika | D | A | `JAVOB_HARFI` |
| 54 | 36917 | 4. Statika va gidro-aerostatika | B | E | `JAVOB_HARFI` |
| 55 | 37340 | 19. Maxsus nisbiylik nazariyasi | C | A | `JAVOB_HARFI` |
| 56 | 37719 | 18. To'lqin optikasi | D | A | `FAQAT_HARFI` |
| 57 | 38515 | 8. Termodinamika asoslari | C | A | `JAVOB_HARFI` |
| 58 | 38854 | 21. Atom fizikasi | E | B | `FAQAT_HARFI` |
| 59 | 38937 | 22. Atom yadrosi fizikasi | D | B | `FAQAT_HARFI` |
| 60 | 38938 | 22. Atom yadrosi fizikasi | A | B | `FAQAT_HARFI` |
| 61 | 39108 | 9. Issiqlik hodisalari va agregat holatlar | D | D variantidagi «kritik temperaturadan pa | `KALIT_RAD_ETILGAN` |
| 62 | 39743 | 11. Elektrostatika | B | B varianti noto'g'ri | `KALIT_RAD_ETILGAN` |
| 63 | 39850 | 5. Mexanik tebranishlar va to'lqinlar | B | B variantiga eng yaqin, boshqa variantla | `KALIT_RAD_ETILGAN` |
| 64 | 39925 | 7. Ideal gaz qonunlari | A | A varianti aynan shu xato | `KALIT_RAD_ETILGAN` |
| 65 | 40095 | 1. Kinematika | D | A | `FAQAT_HARFI` |
| 66 | 40116 | 1. Kinematika | B | A | `JAVOB_HARFI` |
