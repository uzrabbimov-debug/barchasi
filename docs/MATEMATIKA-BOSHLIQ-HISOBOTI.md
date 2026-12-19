# Matematika — bo'shliq hisoboti

> Bu fayl `scripts/matematika_boshliq_hisoboti.py` tomonidan yasaladi.
> Qo'lda tahrirlamang — qayta ishga tushiring.
> Yasaldi: 2026-09-04 12:43. Manba: `fanlar/matematika/` + `data/ai_ustoz.db`.

## Umumiy holat

| Nima | Bor | Kerak | Bo'shliq |
|---|--:|--:|--:|
| Mavzu | 97 | 97 | 0 |
| Qism mavzu | 230 | 230 | 0 |
| Usul turi (misol turi) | 2356 | 2356 | 0 |
| Savoli bor usul turi | 1691 | 2356 | **665** |
| Nazariya yozilgan qism | 230 | 230 | **0** |
| Qo'llanma PDF bor qism | 230 | 230 | **0** |
| Yechim PDF bor qism | 229 | 230 | **1** |
| Savol (jami test) | 18153 | — | — |

Nazariya, qo'llanma va yechim **bosma material sifatida to'liq**. Yagona ochiq bo'shliq — savoli yo'q usul turlari.

## Yozilgan, lekin o'quvchiga ko'rinmaydi

Nazariya `materials/qoidalar/*.tex` da — bu bosma qo'llanma uchun. Bot va mini ilova esa bazadagi `description` maydonidan o'qiydi. Ikki joy bog'lanmagan, shuning uchun mehnat qilingan nazariyani o'quvchi ko'rmayapti.

| Qayerda | Yozilgan | Kerak |
|---|--:|--:|
| `materials/qoidalar/*.tex` (bosma) | 230 | 230 |
| `topics.description` (bot: mavzu) | **1** | 97 |
| `subtopics.description` (bot: qism) | **0** | 230 |

## Bo'limlar kesimi

| № | Bo'lim | Mavzu | Qism | Usul | Savolsiz usul | Nazariyasiz qism |
|--:|---|--:|--:|--:|--:|--:|
| 01 | Sonlar nazariyasi va ular ustida amallar | 9 | 32 | 307 | 19 | 0 |
| 02 | Algebraik ifodalar va shakl almashtirishlar | 8 | 26 | 257 | 58 | 0 |
| 03 | Tenglamalar | 11 | 27 | 245 | 50 | 0 |
| 04 | Tengsizliklar | 7 | 12 | 107 | 15 | 0 |
| 05 | Funksiyalar | 6 | 14 | 140 | 35 | 0 |
| 06 | Progressiyalar va ketma-ketliklar | 5 | 9 | 89 | 22 | 0 |
| 07 | Trigonometriya | 9 | 17 | 159 | 30 | 0 |
| 08 | Matematik analiz asoslari | 7 | 15 | 141 | 26 | 0 |
| 09 | Planimetriya | 16 | 35 | 535 | 269 | 0 |
| 10 | Stereometriya | 9 | 20 | 168 | 65 | 0 |
| 11 | To'plamlar, kombinatorika va ehtimollar nazariyasi | 5 | 13 | 110 | 42 | 0 |
| 12 | Matnli va amaliy masalalar | 5 | 10 | 98 | 34 | 0 |

## Ish tartibi

Bo'limlar tartibi bo'yicha yuriladi (01 → 12): oldingi bo'lim keyingisiga prerekvizit, shuning uchun eng katta teshikdan emas, boshidan boshlanadi. Har bo'lim ichida manba ustuvorligi — chapdan o'ngga: birinchisi matnli va mavzuga to'g'ridan-to'g'ri mos (eng arzon), oxirgisi skan (sahifani ko'rish kerak).

| № | Bo'lim | Savolsiz usul | Manba ustuvorligi |
|--:|---|--:|---|
| 01 | Sonlar nazariyasi va ular ustida amallar | 19 | 5-6-sinf Matematika → Usmonov I → IDC-1 |
| 02 | Algebraik ifodalar va shakl almashtirishlar | 58 | 7-sinf Algebra → 8-sinf Algebra → Usmonov I → IDC-1 |
| 03 | Tenglamalar | 50 | 8-9-sinf Algebra → Usmonov I → IDC-2 |
| 04 | Tengsizliklar | 15 | 8-9-sinf Algebra → Usmonov I → IDC-2 |
| 05 | Funksiyalar | 35 | 9-sinf Algebra → 10-sinf Matematika → Usmonov II |
| 06 | Progressiyalar va ketma-ketliklar | 22 | 9-sinf Algebra → Usmonov II → IDC-2 |
| 07 | Trigonometriya | 30 | 10-sinf Matematika → Usmonov II → IDC-3 |
| 08 | Matematik analiz asoslari | 26 | 10-11-sinf Matematika → Usmonov II → IDC-3 |
| 09 | Planimetriya | 269 | IDC Geometriya → 7-8-9-sinf Geometriya → Turk litsey to'plami |
| 10 | Stereometriya | 65 | IDC STEREOMETRIYA → 11-sinf Matematika 1-qism |
| 11 | To'plamlar, kombinatorika va ehtimollar nazariyasi | 42 | 10-11-sinf Matematika → Usmonov II → IDC-3 |
| 12 | Matnli va amaliy masalalar | 34 | Usmonov I-II → 1-9 Abituriyent → mock_test/ |

**Qat'iy qoida:** savol shablondan to'qilmaydi. Har savol real manbadan olinadi va `source_book` / `source_page_book` rost yoziladi — sabab `migrations/toqilgan_savollarni_chiqarish.py` izohida.

## Mavzular — tartib bilan

Ustunlar: **Qism** qism-mavzu soni · **U** usul turi soni · **B** savoli yo'q usul soni · **T** bazadagi test soni · **N** nazariya yozilgan qism · **Q** qo'llanma PDF · **Y** yechim PDF — uchalasi ham `bor/qism` nisbati, to'liq bo'lmasa qalin.

### 01. Sonlar nazariyasi va ular ustida amallar

- **Nazariya manbasi:** 5-6-sinf Matematika
- **Savol manbasi (ustuvorlik bo'yicha):** 5-6-sinf Matematika → Usmonov I → IDC-1

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 170 | Natural sonlar va ular ustida amallar | 4 | 40 | 11 | 196 | 4/4 | 6/4 | 5/4 |
| 171 | Bo'linish belgilari, tub va murakkab sonlar | 4 | 43 |  | 204 | 4/4 | 5/4 | 5/4 |
| 172 | Tub ko'paytuvchilarga ajratish, EKUB va EKUK | 4 | 36 |  | 173 | 4/4 | 5/4 | 5/4 |
| 173 | Bo'linuvchanlik. Bo'luvchilar soni va yig'indisi | 3 | 27 |  | 135 | 3/3 | 4/3 | 4/3 |
| 174 | Qoldiqli bo'lish. Oxirgi raqam | 4 | 41 |  | 277 | 4/4 | 5/4 | 5/4 |
| 175 | Oddiy kasrlar va ular ustida amallar | 3 | 26 |  | 289 | 3/3 | 4/3 | 4/3 |
| 176 | O'nli va davriy o'nli kasrlar. Haqiqiy sonlar | 3 | 28 |  | 270 | 3/3 | 4/3 | 4/3 |
| 177 | Ratsional sonlar va modul | 3 | 28 |  | 120 | 3/3 | 4/3 | 4/3 |
| 178 | Nisbat, proporsiya, qism va foiz | 4 | 38 | 8 | 334 | 4/4 | 4/4 | 4/4 |

<details><summary>Savoli yo'q usul turlari (19 ta)</summary>

**170 — Natural sonlar va ular ustida amallar** (11 ta)

- `tip-004_berilgan-xonadagi-raqamni-aniqlash`
- `tip-005_raqamning-xona-qiymatini-topish`
- `tip-007_raqamlar-ornini-almashtirish`
- `tip-009_ketma-ket-bolish`
- `tip-002_raqamlardan-eng-kichik-sonni-tuzish`
- `tip-005_takrorlanmas-raqamli-sonlar-sonini-sanash`
- `tip-006_nol-bilan-takrorlanmas-raqamli-sonlar-soni`
- `tip-009_raqamlari-har-xil-ikki-xonali-sonlar-soni`
- `tip-005_barcha-ikki-xonali-sonlar-yigindisi`
- `tip-008_berilgan-sondan-boshlab-n-ta-ketma-ket-son-yigindi`
- `tip-009_raqamlari-yigindisi-berilgan-ikki-xonali-sonlar-so`

**178 — Nisbat, proporsiya, qism va foiz** (8 ta)

- `tip-005_nisbat-va-sonlar-ayirmasi-berilgan`
- `tip-006_nisbat-va-sonlar-yigindisi-berilgan`
- `tip-004_teskari-proporsionallikda-qiymat-topish-xy-k`
- `tip-005_birgalikda-ish-ikki-quvur-ishchi`
- `tip-006_birgalikda-ish-uch-obyekt`
- `tip-004_foizni-onli-va-oddiy-kasrga-aylantirish`
- `tip-005_ulushni-kasrni-foizga-aylantirish`
- `tip-010_ketma-ket-ikki-chegirmani-bitta-chegirma-bilan-taq`

</details>

### 02. Algebraik ifodalar va shakl almashtirishlar

- **Nazariya manbasi:** 7-8-sinf Algebra
- **Savol manbasi (ustuvorlik bo'yicha):** 7-sinf Algebra → 8-sinf Algebra → Usmonov I → IDC-1

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 179 | Daraja va uning xossalari, darajali ifodalar | 3 | 29 | 5 | 278 | 3/3 | 3/3 | 3/3 |
| 180 | Ratsional ko'rsatkichli daraja | 3 | 31 | 15 | 138 | 3/3 | 3/3 | 3/3 |
| 181 | O'lchov birliklar, birhadlar va algebraik ifodalar | 3 | 27 | 7 | 189 | 3/3 | 3/3 | 3/3 |
| 182 | Ko'phadlar va ular ustida amallar | 3 | 29 | 9 | 351 | 3/3 | 3/3 | 3/3 |
| 183 | Qisqa ko'paytirish formulalari | 3 | 32 | 2 | 329 | 3/3 | 3/3 | 3/3 |
| 184 | Ko'paytuvchilarga ajratish | 3 | 28 | 7 | 274 | 3/3 | 3/3 | 3/3 |
| 185 | Algebraik kasrlar | 3 | 30 | 4 | 305 | 3/3 | 3/3 | 3/3 |
| 186 | Arifmetik kvadrat ildiz va ildizli ifodalar | 5 | 51 | 9 | 416 | 5/5 | 5/5 | 5/5 |

<details><summary>Savoli yo'q usul turlari (58 ta)</summary>

**179 — Daraja va uning xossalari, darajali ifodalar** (5 ta)

- `tip-003_standart-korinishdan-oddiy-songa-qaytarish`
- `tip-008_standart-korinishdagi-sonni-darajaga-kotarish`
- `tip-009_standart-korinishdagi-sonlarni-taqqoslash`
- `tip-003_harfli-ifodani-kopaytirish-bolish-orqali-soddalash`
- `tip-004_koeffitsientli-darajalar-nisbatini-soddalashtirish`

**180 — Ratsional ko'rsatkichli daraja** (15 ta)

- `tip-001_ratsional-darajani-ildiz-korinishida-yozish`
- `tip-002_ildizni-ratsional-daraja-korinishida-yozish`
- `tip-005_1-2-korsatkich-kvadrat-ildiz`
- `tip-006_aralash-m-2-korsatkichli-darajani-hisoblash`
- `tip-007_kasr-asosli-ratsional-darajani-hisoblash`
- `tip-003_ildizdan-ildiz-ildizlarni-birlashtirish`
- `tip-004_turli-korsatkichli-ildizlarni-daraja-orqali-kopayt`
- `tip-005_ildiz-ostidan-kopaytuvchini-chiqarish`
- `tip-006_kopaytuvchini-ildiz-ostiga-kiritish`
- `tip-007_ildizni-darajaga-kotarish`
- `tip-010_ildizni-daraja-orqali-qisqartirish`
- `tip-001_bir-asosli-ratsional-darajalarni-kopaytirish`
- `tip-003_ratsional-darajani-ratsional-darajaga-kotarish`
- `tip-007_sonli-ratsional-darajalarni-bolib-hisoblash`
- `tip-008_qavs-ochish-ratsional-darajali-kopaytuvchi`

**181 — O'lchov birliklar, birhadlar va algebraik ifodalar** (7 ta)

- `tip-002_birhad-koeffitsientini-aniqlash`
- `tip-006_oxshash-birhadlarni-qoshish-va-ayirish`
- `tip-008_tartibsiz-yozilgan-birhadni-standart-shaklga-kelti`
- `tip-009_birhadlar-darajasini-taqqoslash`
- `tip-006_tezlik-birliklarini-otkazish-km-soat-m-s`
- `tip-008_birlik-bilan-yuza-hisoblash-amaliy`
- `tip-004_kasr-qiymat-bilan-hisoblash`

**182 — Ko'phadlar va ular ustida amallar** (9 ta)

- `tip-006_oxshash-hadlarni-ixchamlash`
- `tip-007_gorner-sxemasi-bilan-p-a-qiymatini-hisoblash`
- `tip-001_berilgan-sonning-ildiz-ekanini-tekshirish`
- `tip-002_kvadrat-kophad-ildizlarini-kopaytuvchiga-ajratib-t`
- `tip-003_viyet-teoremasi-yigindi-va-kopaytma`
- `tip-005_ildizlarning-simmetrik-ifodasi-x12-x22`
- `tip-006_ildizlar-teskarilari-yigindisi-1-x1-1-x2`
- `tip-007_berilgan-ildizlar-boyicha-kvadrat-tenglama-tuzish`
- `tip-010_ildizlar-ayirmasi-kvadrati-x1-x2-2`

**183 — Qisqa ko'paytirish formulalari** (2 ta)

- `tip-011_a-b-va-ab-berilganda-a2-b2-ni-topish`
- `tip-003_a-b-va-a-b-berilgan-ab-ni-topish`

**184 — Ko'paytuvchilarga ajratish** (7 ta)

- `tip-007_manfiy-umumiy-kopaytuvchini-chiqarish`
- `tip-003_tola-kvadrat-yigindi-trinomi`
- `tip-004_tola-kvadrat-ayirma-trinomi`
- `tip-004_diskriminant-ildizlar-orqali-ajratish`
- `tip-006_bosh-koeffitsiyenti-manfiy-trinom`
- `tip-009_tola-kvadrat-korinishidagi-ax2-bx-c`
- `tip-010_katta-koeffitsiyentli-orta-hadni-ajratish`

**185 — Algebraik kasrlar** (4 ta)

- `tip-007_kasrlarni-umumiy-maxrajga-keltirish`
- `tip-001_bir-xil-maxrajli-kasrlarni-qoshish`
- `tip-004_ichma-ich-uyalangan-kasr`
- `tip-008_qarama-qarshi-maxrajli-kasrlar-yigindisi`

**186 — Arifmetik kvadrat ildiz va ildizli ifodalar** (9 ta)

- `tip-004_kopaytma-ildizi-xossasi`
- `tip-008_a-2-a-xossasi`
- `tip-004_oxshash-ildizlarni-qoshish-ayirish`
- `tip-008_oddiy-a-2-b-holati`
- `tip-009_katta-juftli-a-2-b`
- `tip-005_daraja-ildizi-kasr-korsatkich`
- `tip-008_bolinma-ildizi-xossasi`
- `tip-009_bir-xil-darajali-ildizlarni-kopaytirish`
- `tip-011_manfiy-kasr-korsatkichli-daraja`

</details>

### 03. Tenglamalar

- **Nazariya manbasi:** 8-9-sinf Algebra
- **Savol manbasi (ustuvorlik bo'yicha):** 8-9-sinf Algebra → Usmonov I → IDC-2

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 187 | Chiziqli tenglamalar | 2 | 18 | 2 | 296 | 2/2 | 2/2 | 2/2 |
| 188 | Chiziqli tenglamalar sistemasi | 2 | 17 | 5 | 207 | 2/2 | 2/2 | 2/2 |
| 189 | Kvadrat tenglama va Viyet teoremasi | 3 | 32 | 7 | 272 | 3/3 | 3/3 | 3/3 |
| 190 | Ratsional va yuqori darajali tenglamalar | 3 | 24 | 5 | 233 | 3/3 | 3/3 | 3/3 |
| 191 | Nochiziqli tenglamalar sistemasi | 2 | 15 | 1 | 193 | 2/2 | 2/2 | 2/2 |
| 192 | Modulli ifodalar va tenglamalar | 3 | 31 | 9 | 248 | 3/3 | 3/3 | 3/3 |
| 193 | Irratsional tenglamalar | 2 | 18 | 3 | 262 | 2/2 | 2/2 | 2/2 |
| 194 | Ko'rsatkichli tenglamalar | 2 | 17 | 5 | 266 | 2/2 | 2/2 | 2/2 |
| 195 | Logarifmik tenglamalar | 3 | 27 | 4 | 578 | 3/3 | 3/3 | 3/3 |
| 196 | Trigonometrik tenglamalar | 3 | 28 | 2 | 332 | 3/3 | 3/3 | 3/3 |
| 197 | Parametrli tenglama va tengsizliklar | 2 | 18 | 7 | 130 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (50 ta)</summary>

**187 — Chiziqli tenglamalar** (2 ta)

- `tip-001_ax-b-boyicha-yechim-soni-tahlili`
- `tip-008_parametrga-bogliq-toliq-holatlar-tahlili`

**188 — Chiziqli tenglamalar sistemasi** (5 ta)

- `tip-009_kramer-determinant-usuli-2-2`
- `tip-002_yechimsiz-sistema-parallel-chiziqlar`
- `tip-003_yagona-yechim-sharti-parametr`
- `tip-006_determinant-0-ni-tekshirish`
- `tip-007_chiziqlarning-ozaro-holati-geometrik`

**189 — Kvadrat tenglama va Viyet teoremasi** (7 ta)

- `tip-007_juft-koeffitsient-formulasi-d-4`
- `tip-008_kopaytuvchilarga-ajratish-a-1`
- `tip-009_irratsional-ildizli-tenglama-d-toliq-kvadrat-emas`
- `tip-002_yetakchi-koeffitsientli-tenglama-tuzish`
- `tip-004_ikkala-ildiz-musbat-bolish-sharti`
- `tip-007_ildizlardan-biri-nol-bolish-sharti`
- `tip-008_qarama-qarshi-ildizlar-sharti`

**190 — Ratsional va yuqori darajali tenglamalar** (5 ta)

- `tip-001_kasr-ratsional-tenglama-odz-topish`
- `tip-008_maxrajdagi-kvadrat-uchhad-boyicha-odz`
- `tip-003_bikvadrat-haqiqiy-yechim-yoq-holati`
- `tip-004_bikvadratni-kopaytuvchilarga-ajratish`
- `tip-002_toq-darajali-qaytma-tenglama-x-1-ildiz`

**191 — Nochiziqli tenglamalar sistemasi** (1 ta)

- `tip-005_s-va-p-uchun-ikkinchi-darajali-sistema`

**192 — Modulli ifodalar va tenglamalar** (9 ta)

- `tip-001_modul-tarifi-boyicha-son-moduli`
- `tip-003_x-a-tenglama-yechimlari-soni`
- `tip-007_modul-kopaytma-va-bolinma-xossasi`
- `tip-008_a-b-tengligi-xossasi`
- `tip-001_x-a-b-nuqtadan-masofa-sifatida`
- `tip-002_x-a-x-b-teng-masofadagi-nuqta-orta-nuqta`
- `tip-007_x-a-b-kesma-geometrik-tengsizlik`
- `tip-009_uch-modul-yigindisining-minimumi-median-nuqta`
- `tip-010_x-a-b-b-0-yechim-yoq-masofa-manfiy-emas`

**193 — Irratsional tenglamalar** (3 ta)

- `tip-004_begona-chetki-ildizni-tekshirib-chiqarish`
- `tip-007_ikki-hadli-tenglama-ildiz-ostida-bir-xil-tortburch`
- `tip-008_almashtirishdan-song-manfiy-ildizni-rad-etish`

**194 — Ko'rsatkichli tenglamalar** (5 ta)

- `tip-007_manfiy-va-musbat-darajali-hadlarni-qavsga-olish`
- `tip-002_ikki-hadli-bir-jinsli-a-a-2x-b-ab-x`
- `tip-003_bir-jinsli-manfiy-ildizni-rad-etish`
- `tip-004_bir-jinsli-ikkala-ildiz-butun-son`
- `tip-006_ikki-hadli-bir-jinsli-logarifmik-javob`

**195 — Logarifmik tenglamalar** (4 ta)

- `tip-008_asosdagi-nomalum-log-x-b-c-x-b-1-c`
- `tip-006_bir-nechta-asos-geometrik-yigindi-korinishida`
- `tip-004_ikkala-ildiz-ham-odz-da-simmetrik-yechim`
- `tip-007_odz-ni-oldindan-yozib-song-yechish-standart-tartib`

**196 — Trigonometrik tenglamalar** (2 ta)

- `tip-004_sin-x-1-2-manfiy-qiymat-oraliqdagi-ildizlar`
- `tip-005_maxsus-qiymatda-bitta-ildiz-sin-x-1`

**197 — Parametrli tenglama va tengsizliklar** (7 ta)

- `tip-002_ikkala-ildiz-musbat-viet-d-shartlari`
- `tip-003_ildizlar-har-xil-ishorali-kopaytma-manfiy`
- `tip-004_ikkala-ildiz-berilgan-k-sonidan-katta`
- `tip-005_bitta-ildiz-berilgan-oraliqda-f-a-f-b-0`
- `tip-006_modullar-yigindisi-grafigi-va-y-a-yechimlar-soni`
- `tip-008_ildizlar-ayirmasi-berilgan-x1-x2-sharti`
- `tip-009_kvadrat-uchburchak-uchi-va-ildizlarning-nolga-nisb`

</details>

### 04. Tengsizliklar

- **Nazariya manbasi:** 8-9-sinf Algebra
- **Savol manbasi (ustuvorlik bo'yicha):** 8-9-sinf Algebra → Usmonov I → IDC-2

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 198 | Chiziqli tengsizlik va tengsizliklar sistemasi | 2 | 18 | 5 | 216 | 2/2 | 2/2 | 2/2 |
| 199 | Kvadrat va ratsional tengsizliklar | 2 | 19 | 2 | 266 | 2/2 | 2/2 | 2/2 |
| 200 | Modulli tengsizliklar | 2 | 17 | 2 | 171 | 2/2 | 2/2 | 2/2 |
| 201 | Irratsional tengsizliklar | 1 | 9 |  | 161 | 1/1 | 1/1 | 1/1 |
| 202 | Ko'rsatkichli tengsizliklar | 2 | 17 | 4 | 100 | 2/2 | 2/2 | 2/2 |
| 203 | Logarifmik tengsizliklar | 2 | 17 | 2 | 125 | 2/2 | 2/2 | 2/2 |
| 204 | Trigonometrik tengsizliklar | 1 | 10 |  | 110 | 1/1 | 1/1 | 1/1 |

<details><summary>Savoli yo'q usul turlari (15 ta)</summary>

**198 — Chiziqli tengsizlik va tengsizliklar sistemasi** (5 ta)

- `tip-007_sonli-oraliqlar-ustida-amallar`
- `tip-009_matnli-masaladan-chiziqli-tengsizlik-tuzish`
- `tip-005_uch-tengsizlikdan-iborat-sistema`
- `tip-008_sistemaning-eng-katta-butun-yechimi`
- `tip-009_matnli-masaladan-sistema-tuzish`

**199 — Kvadrat va ratsional tengsizliklar** (2 ta)

- `tip-008_x2-manfiy-son-maxsus-hol`
- `tip-009_irratsional-ildizli-kvadrat-tengsizlik`

**200 — Modulli tengsizliklar** (2 ta)

- `tip-001_ikki-tomonlama-modul-a-x-b`
- `tip-002_a-x-c-b-korinishi`

**202 — Ko'rsatkichli tengsizliklar** (4 ta)

- `tip-008_ildizli-asos-2-x`
- `tip-009_ikki-tomon-ham-korsatkichli-chiziqli-korsatkich`
- `tip-006_koeffitsientli-kvadrat-almashtirish`
- `tip-007_kasr-asosli-almashtirish-1-2-x`

**203 — Logarifmik tengsizliklar** (2 ta)

- `tip-007_log2x-k-t2-ikki-oraliq`
- `tip-008_t-lg-x-yagona-oraliq-yopiq`

</details>

### 05. Funksiyalar

- **Nazariya manbasi:** 9-sinf Algebra + 10-sinf Matematika
- **Savol manbasi (ustuvorlik bo'yicha):** 9-sinf Algebra → 10-sinf Matematika → Usmonov II

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 205 | Funksiya tushunchasi va uning xossalari | 3 | 36 | 9 | 272 | 3/3 | 3/3 | 3/3 |
| 206 | Chiziqli funksiya | 2 | 18 | 1 | 135 | 2/2 | 2/2 | 2/2 |
| 207 | Kvadrat funksiya | 3 | 28 | 13 | 135 | 3/3 | 3/3 | 3/3 |
| 208 | Teskari funksiya | 2 | 17 | 5 | 99 | 2/2 | 2/2 | 2/2 |
| 209 | Funksiyalar kompozitsiyasi va funksional tenglamalar | 2 | 18 |  | 247 | 2/2 | 2/2 | 2/2 |
| 210 | Ko'rsatkichli va logarifmik funksiya | 2 | 23 | 7 | 144 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (35 ta)</summary>

**205 — Funksiya tushunchasi va uning xossalari** (9 ta)

- `tip-006_maxrajda-kvadrat-uchhad-nollarni-chiqarish`
- `tip-013_tangens-funksiya-aniqlanish-sohasi`
- `tip-009_sin-kx-asosiy-davri`
- `tip-010_cos-kx-asosiy-davri-kasr-koeffitsient`
- `tip-011_tg-kx-asosiy-davri`
- `tip-012_davriylikdan-qiymat-topish`
- `tip-001_chiziqli-funksiya-monotonligi-k-ishorasi`
- `tip-003_funksiya-nollari-kvadrat`
- `tip-004_funksiya-noli-chiziqli`

**206 — Chiziqli funksiya** (1 ta)

- `tip-008_burchak-koeffitsientining-manosi-ozgarish-tezligi`

**207 — Kvadrat funksiya** (13 ta)

- `tip-003_tarmoqlar-yonalishini-aniqlash`
- `tip-001_kesmada-eng-kichik-uchi-kesma-ichida-a-0`
- `tip-002_kesmada-eng-katta-uchi-ichida-a-0-chetlarda`
- `tip-003_kesmada-qiymatlar-uchi-tashqarida-monoton`
- `tip-004_kesmada-eng-katta-a-0-uchi-ichida`
- `tip-007_ildiz-funksiya-kesmada`
- `tip-008_trigonometrik-funksiya-kesmada`
- `tip-009_modulli-funksiya-kesmada`
- `tip-001_tarmoqlar-yonalishi-orqali-a-ishorasi`
- `tip-002_oy-kesim-orqali-c-ishorasi`
- `tip-006_viyet-orqali-ildizlar-ishorasi`
- `tip-007_ildizlar-turli-ishorada-ekanini-aniqlash`
- `tip-008_parametrda-ikkita-musbat-ildiz-sharti`

**208 — Teskari funksiya** (5 ta)

- `tip-008_teskari-funksiya-mavjudligi-sharti`
- `tip-004_f-va-f-1-kesishish-joyi-osuvchi`
- `tip-005_kesishish-nuqtasini-hisoblash`
- `tip-006_korsatkichli-va-logarifmik-grafik-simmetriyasi`
- `tip-007_kubik-funksiya-grafik-nuqtasining-aksi`

**210 — Ko'rsatkichli va logarifmik funksiya** (7 ta)

- `tip-002_monotonlik-a-1`
- `tip-003_monotonlik-0-a-1`
- `tip-004_barcha-grafiklar-0-1-dan-otishi`
- `tip-005_grafik-nuqtasidan-asosni-topish`
- `tip-008_gorizontal-asimptota`
- `tip-005_barcha-grafiklar-1-0-dan-otishi`
- `tip-012_korsatkichli-funksiya-bilan-teskari-bogliqlik`

</details>

### 06. Progressiyalar va ketma-ketliklar

- **Nazariya manbasi:** 9-sinf Algebra
- **Savol manbasi (ustuvorlik bo'yicha):** 9-sinf Algebra → Usmonov II → IDC-2

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 211 | Arifmetik progressiya | 2 | 18 | 2 | 172 | 2/2 | 2/2 | 2/2 |
| 212 | Arifmetik progressiya yig'indisi | 2 | 20 |  | 220 | 2/2 | 2/2 | 2/2 |
| 213 | Geometrik progressiya | 2 | 21 | 7 | 188 | 2/2 | 2/2 | 2/2 |
| 214 | Cheksiz kamayuvchi geometrik progressiya | 1 | 10 | 4 | 74 | 1/1 | 1/1 | 1/1 |
| 215 | Ketma-ketliklar | 2 | 20 | 9 | 47 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (22 ta)</summary>

**211 — Arifmetik progressiya** (2 ta)

- `tip-007_berilgan-son-progressiya-hadi-ekanini-tekshirish`
- `tip-008_uch-ketma-ket-had-yigindisi-orqali-ortasi`

**213 — Geometrik progressiya** (7 ta)

- `tip-009_musbat-hadli-gp-da-q-ni-topish-ildiz`
- `tip-010_progressiya-turini-maxraj-belgisiga-qarab-aniqlash`
- `tip-011_bn-c-qn-korinishdan-b1-va-q`
- `tip-002_q-1-holatida-yigindi`
- `tip-007_yigindi-va-b1-dan-q-tenglama`
- `tip-009_amaliy-har-qadamda-q-barobar-ortishi-yigindi`
- `tip-010_yigindi-berilganda-n-ni-topish-q-3`

**214 — Cheksiz kamayuvchi geometrik progressiya** (4 ta)

- `tip-002_sof-davriy-onlik-kasrni-oddiy-kasrga-aylantirish`
- `tip-005_kop-xonali-davriy-kasrni-oddiy-kasrga`
- `tip-007_sakrayotgan-koptok-masofasi`
- `tip-010_parametrli-yigindi-berilganda-maxrajni-topish`

**215 — Ketma-ketliklar** (9 ta)

- `tip-002_chiziqli-rekurrent-an-1-k-an-b`
- `tip-004_rekurrentdan-arifmetik-progressiyani-aniqlash`
- `tip-005_rekurrentdan-geometrik-progressiyani-aniqlash`
- `tip-006_kasrli-rekurrent`
- `tip-009_yigindi-shartli-rekurrent-sn-orqali`
- `tip-010_kopaytmali-rekurrent-an-1-n-an`
- `tip-003_umumiy-had-1-n-n-1-uchun-sn-formulasi`
- `tip-008_faktorial-teleskopik-yigindi`
- `tip-009_ayirma-korinishdagi-had-bn-bn-1-yigindisi`

</details>

### 07. Trigonometriya

- **Nazariya manbasi:** 10-sinf Matematika
- **Savol manbasi (ustuvorlik bo'yicha):** 10-sinf Matematika → Usmonov II → IDC-3

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 216 | Trigonometriya. Asosiy tushunchalar | 2 | 18 | 5 | 113 | 2/2 | 2/2 | 2/2 |
| 217 | Trigonometrik funksiya qiymatlari | 2 | 19 | 9 | 83 | 2/2 | 2/2 | 2/2 |
| 218 | Asosiy trigonometrik ayniyatlar | 2 | 18 | 6 | 167 | 2/2 | 2/2 | 2/2 |
| 219 | Keltirish formulalari va uchburchak teoremalari | 2 | 18 | 4 | 199 | 2/2 | 2/2 | 2/2 |
| 220 | Qo'shish formulalari | 1 | 11 |  | 180 | 1/1 | 1/1 | 1/1 |
| 221 | Ikkilangan va yarim burchak formulalari | 2 | 20 |  | 304 | 2/2 | 2/2 | 2/2 |
| 222 | Yig'indi va ko'paytma uchun formulalar | 2 | 15 |  | 169 | 2/2 | 2/2 | 2/2 |
| 223 | Teskari trigonometrik funksiyalar | 2 | 22 | 2 | 173 | 2/2 | 2/2 | 2/2 |
| 224 | Trigonometrik funksiyalar va ularning xossalari | 2 | 18 | 4 | 195 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (30 ta)</summary>

**216 — Trigonometriya. Asosiy tushunchalar** (5 ta)

- `tip-004_yoy-uzunligi-burchak-gradusda`
- `tip-005_markaziy-burchakni-yoy-va-radius-orqali-topish`
- `tip-009_standart-burchak-radian-qiymati-jadval`
- `tip-001_gradusdagi-burchak-choragini-aniqlash`
- `tip-009_oq-ustidagi-burchak-qiymati`

**217 — Trigonometrik funksiya qiymatlari** (9 ta)

- `tip-001_sin-ning-jadval-qiymati`
- `tip-002_cos-ning-jadval-qiymati`
- `tip-003_tg-ning-jadval-qiymati`
- `tip-004_ctg-ning-jadval-qiymati`
- `tip-001_burchakni-0-360-oraliqqa-keltirish`
- `tip-002_manfiy-burchakni-musbat-koterminalga-keltirish`
- `tip-006_necha-marta-toliq-aylanishni-topish`
- `tip-008_yordamchi-bazaviy-burchakni-topish`
- `tip-009_ikki-burchak-koterminalligini-tekshirish`

**218 — Asosiy trigonometrik ayniyatlar** (6 ta)

- `tip-001_cos-ni-sin-orqali-ifodalash`
- `tip-002_sin-ni-cos-orqali-ifodalash`
- `tip-003_sin-ni-tg-orqali-ifodalash`
- `tip-004_cos-ni-tg-orqali-ifodalash`
- `tip-007_sin2-ni-tg-orqali-ifodalash`
- `tip-008_ifodani-ctg-orqali-ifodalash`

**219 — Keltirish formulalari va uchburchak teoremalari** (4 ta)

- `tip-005_tashqi-chizilgan-aylana-radiusi`
- `tip-006_uchburchak-yuzasi-ikki-tomon-va-burchak`
- `tip-007_uchinchi-burchakni-topib-qollash`
- `tip-008_kosinus-teoremasi-orqali-burchak-turini-aniqlash`

**223 — Teskari trigonometrik funksiyalar** (2 ta)

- `tip-008_sin-arcsin-x-x-kompozitsiyasi`
- `tip-009_cos-arcsin-x-aralash-kompozitsiya`

**224 — Trigonometrik funksiyalar va ularning xossalari** (4 ta)

- `tip-002_cos-juftligini-qiymatda-ishlatish`
- `tip-009_davriylik-xossasidan-qiymat-topish`
- `tip-005_y-sinx-davri`
- `tip-006_amplituda-va-davrni-birga-topish`

</details>

### 08. Matematik analiz asoslari

- **Nazariya manbasi:** 11-sinf Matematika 1-qism
- **Savol manbasi (ustuvorlik bo'yicha):** 10-11-sinf Matematika → Usmonov II → IDC-3

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 225 | Hosila. Sodda funksiyalar hosilasi | 2 | 18 | 3 | 188 | 2/2 | 2/2 | 2/2 |
| 226 | Murakkab funksiya hosilasi | 2 | 19 | 1 | 213 | 2/2 | 2/2 | 2/2 |
| 227 | Hosilaning geometrik va mexanik ma'nosi | 2 | 18 | 5 | 165 | 2/2 | 2/2 | 2/2 |
| 228 | Funksiyani hosila yordamida tekshirish | 2 | 18 | 6 | 105 | 2/2 | 2/2 | 2/2 |
| 229 | Eng katta va eng kichik qiymat | 2 | 19 | 4 | 59 | 2/2 | 2/2 | 2/2 |
| 230 | Boshlang'ich funksiya va aniqmas integral | 2 | 19 | 2 | 242 | 2/2 | 2/2 | 2/2 |
| 231 | Aniq integral va yuza | 3 | 30 | 5 | 285 | 3/3 | 3/3 | **2/3** |

<details><summary>Savoli yo'q usul turlari (26 ta)</summary>

**225 — Hosila. Sodda funksiyalar hosilasi** (3 ta)

- `tip-004_chiziqli-funksiya-hosilasi-kx`
- `tip-002_ozgarmas-kopaytuvchini-chiqarish`
- `tip-006_teskari-funksiya-hosilasi-1-v`

**226 — Murakkab funksiya hosilasi** (1 ta)

- `tip-009_kasr-murakkab-manfiy-daraja`

**227 — Hosilaning geometrik va mexanik ma'nosi** (5 ta)

- `tip-008_kesishuv-nuqtasida-urinma`
- `tip-001_oniy-tezlik-koordinataning-hosilasi`
- `tip-006_tekis-tezlanuvchan-harakatda-tezlik`
- `tip-008_ortacha-tezlik`
- `tip-009_harakat-tavsifi-tezlashish-yoki-sekinlashish`

**228 — Funksiyani hosila yordamida tekshirish** (6 ta)

- `tip-004_ekstremum-nuqta-va-turini-aniqlash-f-ishorasi`
- `tip-005_ikkinchi-hosila-alomati`
- `tip-007_botiqlik-qavariqlik-va-burilish-nuqtasi`
- `tip-003_kubik-funksiya-ekstremumlari`
- `tip-004_ekstremum-qiymatlar-yigindisi`
- `tip-007_kasr-ratsional-funksiya-ekstremumi`

**229 — Eng katta va eng kichik qiymat** (4 ta)

- `tip-003_eng-kam-perimetr-berilgan-yuza`
- `tip-006_devorga-tegib-turgan-uchastka-uch-tomon`
- `tip-009_yigindisi-berilgan-sonlar-kvadratlari-yigindisi-mi`
- `tip-010_ochiq-qutining-eng-kam-sirti-berilgan-hajm`

**230 — Boshlang'ich funksiya va aniqmas integral** (2 ta)

- `tip-004_tezlanishdan-tezlik-boshlangich-shart`
- `tip-008_urinma-qiyaligidan-egri-chiziqni-tiklash`

**231 — Aniq integral va yuza** (5 ta)

- `tip-002_parabola-aylanishidan-hajm`
- `tip-004_konus-hajmini-integral-orqali-topish`
- `tip-006_silindr-hajmini-integral-orqali-topish`
- `tip-007_korsatkichli-funksiya-aylanishidan-hajm`
- `tip-010_aylanish-hajmidan-parametr-chegara-topish`

</details>

### 09. Planimetriya

- **Nazariya manbasi:** 7-8-9-sinf Geometriya
- **Savol manbasi (ustuvorlik bo'yicha):** IDC Geometriya → 7-8-9-sinf Geometriya → Turk litsey to'plami

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 232 | Burchaklar, masofalar va parallel chiziqlar | 2 | 37 | 19 | 202 | 2/2 | 4/2 | 2/2 |
| 233 | Uchburchakda burchaklar va uchburchak tengsizligi | 2 | 41 | 20 | 232 | 2/2 | 4/2 | 2/2 |
| 234 | To'g'ri burchakli uchburchak | 2 | 32 | 13 | 288 | 2/2 | 3/2 | 2/2 |
| 235 | Sinuslar va kosinuslar teoremasi | 2 | 27 | 14 | 105 | 2/2 | 3/2 | 2/2 |
| 236 | Uchburchak yuzi | 2 | 29 | 13 | 401 | 2/2 | 3/2 | 2/2 |
| 237 | Bissektrisa, mediana va balandlik | 3 | 53 | 32 | 346 | 3/3 | 5/3 | 3/3 |
| 238 | Uchburchaklar tengligi va o'xshashligi | 2 | 51 | 38 | 276 | 2/2 | 4/2 | 2/2 |
| 239 | To'rtburchaklar | 3 | 74 | 49 | 327 | 3/3 | 6/3 | 3/3 |
| 240 | Trapetsiya | 2 | 38 | 21 | 184 | 2/2 | 4/2 | 2/2 |
| 241 | Ko'pburchaklar | 2 | 28 | 13 | 172 | 2/2 | 3/2 | 2/2 |
| 242 | Aylana va doira | 2 | 29 | 16 | 139 | 2/2 | 3/2 | 2/2 |
| 243 | Aylanada burchaklar; vatar, urinma, kesuvchi | 2 | 18 | 1 | 375 | 2/2 | 2/2 | 2/2 |
| 244 | Uchburchak va to'rtburchakka ichki/tashqi chizilgan aylana | 2 | 19 | 1 | 322 | 2/2 | 2/2 | 2/2 |
| 245 | Koordinatalar sistemasi va vektorlar | 3 | 26 | 6 | 229 | 3/3 | 3/3 | 3/3 |
| 246 | To'g'ri chiziq va aylana tenglamasi | 2 | 19 | 4 | 154 | 2/2 | 2/2 | 2/2 |
| 247 | Cheva, Menelay, Karno va Styuart teoremalari | 2 | 14 | 9 | 28 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (269 ta)</summary>

**232 — Burchaklar, masofalar va parallel chiziqlar** (19 ta)

- `tip-007_nuqta-atrofidagi-burchaklar-yigindisi-360`
- `tip-013_kesma-qismlari-ac-ab-bc`
- `tip-014_kesmalar-nisbati-boyicha-bolaklarni-topish`
- `tip-015_teng-bolaklarga-ega-kesma-ad-de-ec-cb`
- `tip-016_ustma-ust-tushuvchi-kesmalar`
- `tip-017_nuqtalar-orasidagi-masofa-va-nuqtalar-tartibi`
- `tip-018_kesma-ortalari-orasidagi-masofa`
- `tip-019_yoyiq-yoki-togri-burchakning-berilgan-qismi`
- `tip-020_qoshni-burchaklarning-trigonometrik-funksiyalari`
- `tip-003_tashqi-almashinuvchi-burchaklar-tengligi`
- `tip-009_tomonlari-parallel-burchaklar-teng-yoki-toldiruvch`
- `tip-010_uchburchak-uchidan-parallel-togri-chiziq-otkazish`
- `tip-011_parallellar-orasida-teng-burchaklarga-bolingan-bur`
- `tip-012_uchta-parallel-togri-chiziq-orasidagi-burchaklar`
- `tip-013_ikki-bukilishli-siniq-chiziq-yigindi-360-daraja`
- `tip-014_zinapoyasimon-siniq-chiziq-burchagi`
- `tip-015_ikkita-nurli-murakkab-siniq-chiziq`
- `tip-016_parallel-chiziqlardagi-burchaklar-ayirmasi`
- `tip-017_bissektrisa-va-parallel-togri-chiziq`

**233 — Uchburchakda burchaklar va uchburchak tengsizligi** (20 ta)

- `tip-010_burchak-turi-boyicha-uchburchakni-aniqlash`
- `tip-011_besh-burchakli-yulduz-uchlaridagi-burchaklar`
- `tip-012_tashqi-bissektrisalar-orasidagi-burchak`
- `tip-013_balandlik-va-bissektrisa-orasidagi-burchak`
- `tip-014_kvadrat-va-muntazam-uchburchak-birikmasi`
- `tip-015_teng-kesmalar-zanjiri-bolgan-tortburchak-ab-bc-cd`
- `tip-016_teng-yonli-uchburchaklar-zanjiri-teng-kesmalar-bil`
- `tip-017_tashqi-chizilgan-aylana-markazi-orqali-burchak-oa`
- `tip-018_togri-burchakli-uchburchakda-mediana-va-balandlik`
- `tip-019_ichkariga-qaragan-tortburchak-bumerang`
- `tip-013_orta-chiziq-va-uning-uzunligi`
- `tip-014_orta-chiziqlar-uchburchagi-perimetri`
- `tip-015_mediana-asosining-teng-bolaklari`
- `tip-016_teng-yonli-uchburchakda-balandlik-va-mediana-ustma`
- `tip-017_perpendikulyar-va-ogmalar-masofalar-tartibi`
- `tip-018_parametrli-harfli-tomonlar-uchun-uchburchak-sharti`
- `tip-019_tomonlari-arifmetik-progressiya-tashkil-etuvchi-uc`
- `tip-020_ketma-ket-orta-chiziq-uchburchaklari-cheksiz-yigin`
- `tip-021_varignon-parallelogrammi-tomonlar-ortalari-tortbur`
- `tip-022_nuqtadan-uchlargacha-masofalar-mumkinligi`

**234 — To'g'ri burchakli uchburchak** (13 ta)

- `tip-007_kvadrat-diagonali`
- `tip-013_gipotenuzaga-tushirilgan-mediana-yarim-gipotenuza`
- `tip-014_katetga-tushirilgan-mediana`
- `tip-015_mediana-va-balandlik-hosil-qilgan-uchburchak`
- `tip-016_zinapoyasimon-siniq-chiziq-uchlari-orasidagi-masof`
- `tip-017_ketma-ket-balandliklar-zanjiri`
- `tip-018_tomonlari-progressiya-tashkil-etuvchi-togri-burcha`
- `tip-019_mediana-yoki-balandlik-ajratgan-perimetrlar`
- `tip-020_katetlardagi-nuqtalar-va-togri-burchak-sharti`
- `tip-021_togri-burchakli-uchburchakda-trigonometrik-nisbatl`
- `tip-022_orta-perpendikulyar-ajratgan-kesmalar-nisbati`
- `tip-005_maxsus-burchaklar-qiymatlari-30-45-60`
- `tip-008_sin2-cos2-1-ayniyati-bilan-hisoblash`

**235 — Sinuslar va kosinuslar teoremasi** (14 ta)

- `tip-004_togri-burchakli-uchburchak-tashqi-aylanasi`
- `tip-006_berilgan-tomon-va-burchakdan-r`
- `tip-007_teng-tomonli-uchburchak-tashqi-aylanasi`
- `tip-005_togri-burchakni-tekshirish-cosc-0`
- `tip-009_maxsus-burchakli-togri-burchakli-uchburchak-30-45`
- `tip-010_15-va-75-darajali-togri-burchakli-uchburchak`
- `tip-011_sinuslar-teoremasi-bilan-tomon-topish`
- `tip-012_gipotenuzaga-balandlik-va-maxsus-burchaklar`
- `tip-013_ichma-ich-togri-burchakli-uchburchaklar-zanjiri`
- `tip-014_kesishuvchi-kesmalar-vertikal-burchak-orqali-kosin`
- `tip-015_tortburchakda-kosinuslar-teoremasi`
- `tip-016_styuart-teoremasi-ichki-kesma-uzunligi`
- `tip-017_burchak-turiga-kora-tomon-oraligi`
- `tip-018_bissektrisalar-kesishmasi-orqali-tomon-topish`

**236 — Uchburchak yuzi** (13 ta)

- `tip-011_mediana-yuzani-teng-ikkiga-boladi`
- `tip-012_orta-chiziq-hosil-qilgan-uchburchak-yuzi`
- `tip-013_kesishuvchi-kesmalar-hosil-qilgan-uchburchaklar-yu`
- `tip-014_gipotenuzaga-balandlik-va-oxshashlik-orqali-yuza`
- `tip-015_ichki-nuqtadan-tomonlargacha-masofalar-orqali-yuza`
- `tip-016_tomonlardagi-nuqtalar-nisbati-orqali-yuza`
- `tip-017_balandliklar-boyicha-uchburchak-mavjudligi`
- `tip-018_mediana-va-tomon-orasidagi-burchak-orqali-yuza`
- `tip-019_tomonga-yasalgan-kvadrat-va-uchburchak-yuzi`
- `tip-020_perimetr-va-yuza-boyicha-tomonlarni-topish`
- `tip-005_teng-tomonli-uchburchak-ichki-va-tashqi-radiuslari`
- `tip-008_yuza-orqali-r-ni-topish-teskari-masala`
- `tip-009_tomonlar-kopaytmasini-r-va-s-orqali-topish`

**237 — Bissektrisa, mediana va balandlik** (32 ta)

- `tip-009_togri-burchakli-uchburchakda-bissektrisa-asosi-orq`
- `tip-010_bissektrisa-uzunligi-burchak-orqali-l-2ab-cos-a-2`
- `tip-011_bissektrisada-teng-kesmalar-sharti-al-bl-lc-al`
- `tip-012_bissektrisa-uchburchak-yuzini-tomonlarga-proporsio`
- `tip-013_bissektrisa-hosil-qilgan-teng-uchburchaklar`
- `tip-014_bissektrisa-nuqtasidan-tomonlargacha-teng-masofa`
- `tip-015_45-gradusli-bissektrisa-va-uchburchak-yuzi`
- `tip-016_ichki-markaz-orqali-yuza-s-p-r-2`
- `tip-017_bissektrisa-asoslari-boyicha-perimetr-chegaralari`
- `tip-018_bissektrisa-uzunligi-va-geron-formulasi-bilan-yuza`
- `tip-019_uchdan-ichki-markazgacha-masofa-ai-r-sin-a-2`
- `tip-020_bissektrisa-hosil-qilgan-burchaklar-va-trigonometr`
- `tip-021_perimetrlar-orqali-tomonlarni-topish`
- `tip-022_ikki-otkir-burchak-bissektrisalari-togri-burchakli`
- `tip-010_mediana-asosi-tomonni-teng-ikkiga-bolishi`
- `tip-011_ogirlik-markazidan-chiquvchi-kesmalar-vektor-usuli`
- `tip-012_ozaro-perpendikulyar-medianalar`
- `tip-013_ogirlik-markazidan-tomongacha-masofa-va-yuza`
- `tip-014_medianalar-orasidagi-burchak-orqali-yuza`
- `tip-015_teng-yonli-uchburchakda-mediana-ayni-vaqtda-baland`
- `tip-016_ogirlik-markazidan-tomonga-perpendikulyar`
- `tip-017_mediana-va-burchak-orqali-yuza`
- `tip-018_ikki-uchburchakning-ogirlik-markazlari`
- `tip-019_mediana-va-trigonometrik-munosabatlar`
- `tip-020_ogirlik-markazi-va-ichki-markaz-orasidagi-masofa`
- `tip-021_kesma-kvadratlari-ayirmasi-stewart-natijasi`
- `tip-022_medianada-olingan-nuqtalar-va-yuza-nisbati`
- `tip-023_mediana-va-balandlik-asoslari-orasidagi-kesma`
- `tip-001_balandlikni-yuza-orqali-topish`
- `tip-002_uch-balandlik-bir-nuqtada-kesishishi-ortomarkaz`
- `tip-003_togri-burchakli-uchburchakda-ortomarkaz`
- `tip-004_teng-tomonli-uchburchak-balandligi`

**238 — Uchburchaklar tengligi va o'xshashligi** (38 ta)

- `tip-001_tomon-burchak-tomon-tbt-alomati`
- `tip-002_burchak-tomon-burchak-btb-alomati`
- `tip-003_tomon-tomon-tomon-ttt-alomati`
- `tip-005_tenglikdan-nomalum-tomonni-topish`
- `tip-006_tenglikdan-nomalum-burchakni-topish`
- `tip-006_tomon-tomon-tomon-oxshashlik-alomati`
- `tip-012_kesishuvchi-kesmalarda-cd-ab-kapalak`
- `tip-013_uchburchakni-ikkita-parallel-kesma-uchga-bolishi`
- `tip-014_vertikal-burchak-va-teng-burchak-sharti`
- `tip-015_togri-burchakli-uchburchaklarda-oxshashlik`
- `tip-016_trapetsiyada-asoslarga-parallel-kesma`
- `tip-017_trapetsiya-diagonallari-va-ular-orqali-otuvchi-kes`
- `tip-018_bissektrisa-va-unga-parallel-kesma`
- `tip-019_togri-burchakka-ichki-chizilgan-kvadrat`
- `tip-020_uchburchak-asosiga-otirgan-tortburchak`
- `tip-021_teng-kesmalar-sharti-bilan-parallel-kesma`
- `tip-022_kvadrat-va-togri-tortburchakda-oxshashlik`
- `tip-023_ichki-markaz-ogirlik-markazi-va-parallellik`
- `tip-024_oxshash-kesmalar-ketma-ketligi-yigindisi`
- `tip-025_parallel-va-kesishuvchi-kesmalar-kombinatsiyasi`
- `tip-026_parallel-kesmalar-hosil-qilgan-qatlamlar-yuzalari`
- `tip-027_ikki-kichik-uchburchak-orqali-butun-yuza`
- `tip-028_ichki-nuqtadan-uchta-parallel-uchta-kichik-uchburc`
- `tip-029_ichki-nuqtadan-hosil-bolgan-uchta-parallelogramm`
- `tip-030_uchta-chevian-hosil-qilgan-ichki-uchburchak-rout`
- `tip-031_muntazam-uchburchak-va-togri-burchakli-bolak`
- `tip-032_muntazam-uchburchak-ichidagi-nuqta`
- `tip-033_mediana-va-bissektrisa-orasidagi-uchburchak-yuzi`
- `tip-034_asosga-parallel-chiziq-yuzani-berilgan-nisbatda-bo`
- `tip-035_tomonlardagi-nuqtalar-orqali-yuzalar-nisbati`
- `tip-036_togri-burchakli-uchburchakda-ogirlik-markazi-va-yu`
- `tip-037_bissektrisa-va-mediana-kesishishi-hosil-qilgan-yuz`
- `tip-038_medianalar-orqali-uchburchak-yuzi`
- `tip-039_balandlik-va-bissektrisa-orasidagi-burchak`
- `tip-040_medianalar-va-orta-chiziq-hosil-qilgan-kichik-yuza`
- `tip-041_uchdan-otkazilgan-parallel-va-bissektrisa`
- `tip-042_tomonlar-davomidagi-nuqtalar-orqali-yuza`
- `tip-043_uch-teng-bolak-va-kesishuvchi-togri-chiziqlar`

**239 — To'rtburchaklar** (49 ta)

- `tip-006_romb-tomonini-perimetr-orqali-topish`
- `tip-011_romb-diagonali-burchakni-teng-ikkiga-boladi`
- `tip-012_romb-balandligi-tomon-va-burchak-orqali`
- `tip-013_diagonallar-kesishmasidan-tomongacha-masofa`
- `tip-014_balandlik-tomonni-bolgan-bolaklari`
- `tip-015_diagonal-bolaklari-orqali-burchak-trigonometriyasi`
- `tip-016_romb-ichidagi-uchburchak-yuzining-butun-yuzaga-nis`
- `tip-017_uchburchakka-ichki-chizilgan-romb`
- `tip-018_diagonallar-va-tomon-munosabati-d1-2-d2-2-4a-2`
- `tip-019_romb-burchaklari-va-balandliklar-orasidagi-burchak`
- `tip-020_rombga-ichki-chizilgan-kvadrat-va-tomondagi-nuqtal`
- `tip-021_parallelogrammda-bissektrisa-teng-yonli-uchburchak`
- `tip-022_parallelogramm-balandligi-va-burchaklari`
- `tip-023_diagonallar-va-ular-orasidagi-burchak-orqali-yuza`
- `tip-024_diagonallar-kesishmasidagi-uchburchaklar-yuzi`
- `tip-025_ichki-shakl-yuzining-butun-yuzaga-nisbati`
- `tip-026_diagonal-va-tomondagi-nisbatlar-oxshashlik`
- `tip-027_teng-kesmalardan-uchburchaklar-tengligi`
- `tip-028_parallelogrammda-metrik-munosabatlar`
- `tip-012_tortburchak-burchaklari-yigindisi-360-daraja`
- `tip-013_tortburchakda-ikki-bissektrisa-orasidagi-burchak`
- `tip-014_diagonallar-va-ular-orasidagi-burchak-orqali-yuza`
- `tip-015_tortburchakni-diagonal-bilan-ikki-uchburchakka-ajr`
- `tip-016_togri-tortburchak-diagonallarining-bolaklari-va-bu`
- `tip-017_britaniya-bayrogi-teoremasi`
- `tip-018_tomonlar-boyicha-tenglama-perimetr-va-yuza`
- `tip-019_tomondagi-nuqta-va-pifagor-teoremasi`
- `tip-020_diagonalga-tushirilgan-perpendikulyar`
- `tip-021_bissektrisa-va-teng-yonli-uchburchak-togri-tortbur`
- `tip-022_kvadratda-diagonal-va-burchaklar`
- `tip-023_kvadrat-diagonali-orqali-yuza-va-perimetr`
- `tip-024_kvadratda-bolak-trapetsiya-yuzasi`
- `tip-025_varignon-parallelogrammi-orta-nuqtalar-tortburchag`
- `tip-026_orta-nuqtalardan-keyin-qolgan-soha-yuzasi`
- `tip-027_diagonal-uchburchaklari-yuzalari-kopaytmasi`
- `tip-028_markazlari-umumiy-ikki-kvadrat-kesishmasi`
- `tip-029_diagonallar-orasidagi-burchak-sinus-va-kosinus`
- `tip-030_ichki-chizilgan-kvadrat-va-tortburchak`
- `tip-031_romb-sharti-bilan-tomonni-topish`
- `tip-032_tomonlarga-yasalgan-kvadratlar-markazlari`
- `tip-033_kesma-davomi-va-yuzalar-nisbati`
- `tip-034_burchak-orqali-togri-tortburchak-yuzi`
- `tip-035_cheksiz-kvadratlar-ketma-ketligi`
- `tip-036_diagonalda-teng-kesmalar-sharti`
- `tip-002_trapetsiya-orta-chizigi`
- `tip-004_koordinatalar-bilan-perimetr`
- `tip-005_koordinatalar-bilan-diagonal-uzunligi`
- `tip-006_koordinatalar-bilan-tortburchak-turini-aniqlash`
- `tip-010_trapetsiya-balandligini-yuza-orqali-topish`

**240 — Trapetsiya** (21 ta)

- `tip-005_togri-burchakli-trapetsiya-burchaklari`
- `tip-010_trapetsiya-bissektrisalari-hosil-qilgan-burchak`
- `tip-011_trapetsiyada-teng-yonli-uchburchaklar-bissektrisa`
- `tip-012_orta-chiziq-va-diagonallar-hosil-qilgan-kesmalar`
- `tip-013_balandlik-tushirib-togri-burchakli-uchburchak-hosi`
- `tip-014_trapetsiya-burchaklari-va-yon-tomonlar-proyeksiyal`
- `tip-015_diagonallar-kesishmasi-va-oxshash-uchburchaklar`
- `tip-016_asoslarga-parallel-kesma-va-yon-tomon-nisbati`
- `tip-017_diagonallari-perpendikulyar-trapetsiya`
- `tip-018_trapetsiya-diagonali-va-yon-tomon-orasidagi-togri`
- `tip-019_trapetsiyaning-metrik-va-aralash-masalalari`
- `tip-010_trapetsiya-yuzi-orta-chiziq-va-balandlik`
- `tip-011_yuza-orqali-asos-yoki-balandlikni-topish`
- `tip-012_yon-tomonlar-boyicha-balandlikni-topish`
- `tip-013_burchak-orqali-balandlik-va-yuza`
- `tip-014_diagonal-yon-tomonga-perpendikulyar-bolgan-trapets`
- `tip-015_diagonallar-hosil-qilgan-uchburchaklar-yuzi`
- `tip-016_asoslar-nisbati-va-yuzalar-nisbati`
- `tip-017_yon-tomon-ortasi-orqali-yuza`
- `tip-018_diagonallar-va-ular-orasidagi-burchak-orqali-yuza`
- `tip-019_asoslarga-parallel-kesma-yuzani-bolishi`

**241 — Ko'pburchaklar** (13 ta)

- `tip-010_diagonallar-soni-va-tomonlar-soni-orasidagi-tengla`
- `tip-011_muntazam-kopburchak-markazidagi-burchaklar`
- `tip-012_muntazam-kopburchakda-diagonal-va-tomon-orasidagi`
- `tip-013_umumiy-tomonli-ikki-muntazam-kopburchak`
- `tip-014_muntazam-oltiburchak-diagonallari-uzunligi`
- `tip-015_ichki-nuqtadan-tomonlargacha-masofalar-yigindisi`
- `tip-016_muntazam-kopburchak-yuzi-tomon-yoki-diagonal-orqal`
- `tip-017_muntazam-kopburchak-ichidagi-shakl-yuzi`
- `tip-018_tomonlar-ortalaridan-hosil-bolgan-kopburchak`
- `tip-019_kopburchak-burchaklari-boyicha-nostandart-masalala`
- `tip-006_teng-tomonli-uchburchak-yuzi-balandlik-orqali`
- `tip-007_teng-tomonli-uchburchak-yuzi-tashqi-radius-orqali`
- `tip-008_yuzadan-tomonni-topish-teng-tomonli-uchburchak`

**242 — Aylana va doira** (16 ta)

- `tip-010_sektor-yuzi-radian-orqali`
- `tip-011_radius-va-vatar-markazdan-vatargacha-masofa`
- `tip-012_diametrga-tayangan-ichki-chizilgan-burchak`
- `tip-013_diametrga-tushirilgan-perpendikulyar-proporsional`
- `tip-014_urinma-va-radius-togri-burchakli-uchburchak`
- `tip-015_ikki-aylananing-ozaro-joylashuvi`
- `tip-016_urinma-kesuvchi-va-urinmalar-orasidagi-burchak`
- `tip-017_kesishuvchi-vatarlar-va-parallel-vatarlar`
- `tip-018_burchakka-ichki-chizilgan-aylana-va-urinma-kesma`
- `tip-019_boyalgan-soha-yuzi-doira-uchburchak-va-kvadrat-orq`
- `tip-020_yarim-doiralar-va-egri-chiziqli-shakllar-yuzi`
- `tip-001_gradusdan-radianga-otkazish`
- `tip-002_radiandan-gradusga-otkazish`
- `tip-005_markaziy-burchak-yoyning-gradus-olchoviga-teng`
- `tip-008_toliq-va-yarim-aylananing-radian-olchovi`
- `tip-009_maxsus-burchaklarni-radianga-aylantirish`

**243 — Aylanada burchaklar; vatar, urinma, kesuvchi** (1 ta)

- `tip-008_diametrli-ichki-uchburchak-burchagi`

**244 — Uchburchak va to'rtburchakka ichki/tashqi chizilgan aylana** (1 ta)

- `tip-001_ichki-chizilgan-tortburchak-burchagi`

**245 — Koordinatalar sistemasi va vektorlar** (6 ta)

- `tip-006_uch-uchidan-uchburchak-perimetri`
- `tip-009_masofalar-orqali-uchburchak-turini-aniqlash`
- `tip-004_vektorlar-ayirmasi`
- `tip-005_vektorni-skalyarga-kopaytirish`
- `tip-006_skalyar-ishorasidan-burchak-turini-aniqlash`
- `tip-007_vektor-proyeksiyasi`

**246 — To'g'ri chiziq va aylana tenglamasi** (4 ta)

- `tip-004_chiziqning-oqlar-bilan-kesishishi`
- `tip-008_diametr-uchlaridan-aylana-tenglamasi`
- `tip-001_ikki-chiziqning-kesishish-nuqtasi`
- `tip-009_chiziqlar-hosil-qilgan-uchburchak-yuzi`

**247 — Cheva, Menelay, Karno va Styuart teoremalari** (9 ta)

- `tip-001_cheva-teoremasi-uchinchi-nisbatni-topish`
- `tip-002_cheva-teoremasi-uzunliklardan-nisbat`
- `tip-003_cheva-teoremasi-medianalar-kesishuvi`
- `tip-004_cheva-teoremasi-bissektrisalar-insentr`
- `tip-007_menelay-teoremasi-boshqa-nisbatni-topish`
- `tip-002_median-uzunligi-styuartning-xususiy-holi`
- `tip-003_bissektrisa-uzunligi-styuart-orqali`
- `tip-005_karno-teoremasi-masofalar-yigindisi`
- `tip-007_medianalar-kvadratlari-yigindisi`

</details>

### 10. Stereometriya

- **Nazariya manbasi:** 11-sinf Matematika 1-qism
- **Savol manbasi (ustuvorlik bo'yicha):** IDC STEREOMETRIYA → 11-sinf Matematika 1-qism

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 248 | Fazoda to'g'ri chiziq va tekisliklar | 3 | 27 | 12 | 82 | 3/3 | 3/3 | 3/3 |
| 249 | Kub va parallelepiped | 2 | 18 | 5 | 63 | 2/2 | 2/2 | 2/2 |
| 250 | Prizma | 2 | 17 | 8 | 36 | 2/2 | 2/2 | 2/2 |
| 251 | Piramida va kesik piramida | 2 | 18 | 3 | 78 | 2/2 | 2/2 | 2/2 |
| 252 | Silindr | 2 | 16 | 9 | 26 | 2/2 | 2/2 | 2/2 |
| 253 | Konus va kesik konus | 2 | 16 | 6 | 39 | 2/2 | 2/2 | 2/2 |
| 254 | Shar va sfera | 2 | 16 | 10 | 13 | 2/2 | 2/2 | 2/2 |
| 255 | Jismlarning kombinatsiyalari | 3 | 24 | 5 | 66 | 3/3 | 3/3 | 3/3 |
| 256 | Eng katta/kichik qiymatga oid fazoviy masalalar | 2 | 16 | 7 | 44 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (65 ta)</summary>

**248 — Fazoda to'g'ri chiziq va tekisliklar** (12 ta)

- `tip-001_ikki-togri-chiziqning-fazoda-ozaro-vaziyati`
- `tip-004_ikki-tekislikning-parallellik-alomati`
- `tip-005_chiziqning-tekislikka-perpendikulyarlik-alomati`
- `tip-006_vektorlar-bilan-parallellikni-tekshirish`
- `tip-007_vektorlar-bilan-perpendikulyarlikni-tekshirish`
- `tip-008_ikki-tekislik-orasidagi-burchak-normallar-orqali`
- `tip-009_parallel-tekisliklar-orasidagi-masofa`
- `tip-010_parallellik-va-perpendikulyarlik-nazariy-tasdiqlar`
- `tip-007_nuqtadan-tekislikkacha-masofa-koordinata-formulasi`
- `tip-005_kubda-ikki-yoqli-burchak-diagonal-tekislik`
- `tip-007_perpendikulyar-tekisliklar-ikki-yoqli-burchak-90`
- `tip-008_ikki-yoqli-burchak-koordinata-normallar-usuli`

**249 — Kub va parallelepiped** (5 ta)

- `tip-003_kub-fazoviy-diagonali`
- `tip-009_kub-sirtidan-qirrani-topish-teskari-masala`
- `tip-003_fazoviy-diagonal-va-yon-qirra-orasidagi-burchak`
- `tip-006_diagonallar-kvadratlari-yigindisi`
- `tip-007_yoq-diagonali-va-asos-qirrasi-orasidagi-burchak`

**250 — Prizma** (8 ta)

- `tip-003_muntazam-uchburchak-prizma-hajmi`
- `tip-005_muntazam-tortburchak-prizma-hajmi`
- `tip-007_muntazam-oltiburchak-prizma-yon-sirti`
- `tip-003_yon-yoq-diagonali-va-asos-orasidagi-burchak`
- `tip-004_kesim-yuzi-orqali-balandlik-teskari`
- `tip-005_muntazam-uchburchak-prizmaning-simmetriya-kesimi`
- `tip-006_qoshni-yon-yoqlar-orasidagi-ikki-yoqli-burchak`
- `tip-008_ogma-prizma-yon-sirti-perpendikulyar-kesim-perimet`

**251 — Piramida va kesik piramida** (3 ta)

- `tip-002_muntazam-piramida-yon-qirrasi`
- `tip-006_kesik-piramida-yon-apofemasi`
- `tip-007_kesik-piramida-tola-sirti`

**252 — Silindr** (9 ta)

- `tip-004_diametr-berilgan-silindr-hajmi`
- `tip-005_yon-sirt-orqali-balandlik-teskari`
- `tip-006_hajm-orqali-radius-teskari`
- `tip-008_yon-sirt-yoyilmasi-kvadrat-bolgan-silindr`
- `tip-001_silindr-oq-kesimi-yuzi`
- `tip-003_oq-kesimi-olchovlari-orqali-hajm`
- `tip-005_ichi-bosh-silindr-truba-metall-hajmi`
- `tip-006_oqqa-parallel-kesim-vatar-kesimi`
- `tip-008_silindr-yon-sirtini-boyash-amaliy-yuza`

**253 — Konus va kesik konus** (6 ta)

- `tip-001_konus-yasovchisi`
- `tip-006_hajmdan-balandlik-topish-teskari`
- `tip-008_konus-oq-kesimi-yuzi`
- `tip-001_konus-yon-sirt-yoyilmasi-sektor-markaziy-burchagi`
- `tip-002_sektor-yuzi-orqali-konus-yon-sirti`
- `tip-005_kesik-konus-yasovchisi`

**254 — Shar va sfera** (10 ta)

- `tip-003_diametr-berilgan-shar-hajmi`
- `tip-004_sirt-orqali-radius-teskari`
- `tip-005_hajm-orqali-radius-teskari`
- `tip-006_radius-ozgarganda-hajm-sirt-nisbati`
- `tip-008_diametr-orqali-sfera-sirti`
- `tip-001_shar-kesimi-radiusi`
- `tip-005_ikki-parallel-kesim-orasidagi-masofa`
- `tip-006_sharga-urinma-tekislik`
- `tip-007_segment-balandligi-orqali-kesim-radiusi`
- `tip-008_sferik-qalpoq-segment-sirti`

**255 — Jismlarning kombinatsiyalari** (5 ta)

- `tip-003_parallelepipedga-tashqi-chizilgan-shar`
- `tip-003_silindr-va-ichki-shar-sirtlari-nisbati-arximed`
- `tip-008_sharni-oz-ichiga-oluvchi-tashqi-silindr`
- `tip-003_muntazam-tetraedrga-tashqi-chizilgan-shar`
- `tip-005_tetraedr-tashqi-ichki-shar-radiuslari-nisbati`

**256 — Eng katta/kichik qiymatga oid fazoviy masalalar** (7 ta)

- `tip-006_kubga-sigadigan-eng-katta-shar`
- `tip-001_berilgan-hajmli-yopiq-silindrik-idish-min-material`
- `tip-002_berilgan-materialli-ochiq-silindrik-idish-max-hajm`
- `tip-003_berilgan-hajmli-kvadrat-asosli-ochiq-quti-min-mate`
- `tip-004_berilgan-hajmli-yopiq-quti-min-sirt-kub`
- `tip-006_goladan-eng-mustahkam-tosin-max-w-h2`
- `tip-008_kartondan-ochiq-quti-burchaklardan-kvadrat-kesish`

</details>

### 11. To'plamlar, kombinatorika va ehtimollar nazariyasi

- **Nazariya manbasi:** 10-11-sinf Matematika (qisman KITOBDA YO'Q)
- **Savol manbasi (ustuvorlik bo'yicha):** 10-11-sinf Matematika → Usmonov II → IDC-3

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 257 | To'plamlar | 3 | 25 | 10 | 106 | 3/3 | 3/3 | 3/3 |
| 258 | Kombinatorika | 3 | 26 | 3 | 240 | 3/3 | 3/3 | 3/3 |
| 259 | Nyuton binomi | 2 | 16 | 8 | 66 | 2/2 | 2/2 | 2/2 |
| 260 | Ehtimollar nazariyasi | 3 | 26 | 9 | 93 | 3/3 | 3/3 | 3/3 |
| 261 | Ma'lumotlar tahlili va statistika elementlari | 2 | 17 | 12 | 41 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (42 ta)</summary>

**257 — To'plamlar** (10 ta)

- `tip-001_ikki-toplam-birlashmasi-a-b`
- `tip-003_toplamlar-ayirmasi-a-b`
- `tip-008_de-morgan-qonunlari`
- `tip-007_a-x-b-shartli-toplamlar-soni`
- `tip-008_juft-elementli-qism-toplamlar-soni`
- `tip-002_faqat-bitta-toplamga-tegishlilar`
- `tip-004_aynan-bitta-toplamga-tegishlilar`
- `tip-006_uch-toplam-qoshish-ayirish-formulasi`
- `tip-007_uch-toplamda-aynan-ikkitasiga-tegishlilar`
- `tip-008_venn-diagrammasi-sohalarini-toldirish`

**258 — Kombinatorika** (3 ta)

- `tip-006_qoshni-sohalarni-turli-rangga-boyash`
- `tip-005_aylanma-orin-almashtirish-n-1`
- `tip-010_c-n-k-c-n-n-k-xossasi`

**259 — Nyuton binomi** (8 ta)

- `tip-004_paskal-uchburchagi-qatori`
- `tip-005_paskal-ayniyati-c-n-k-c-n-k-1-c-n-1-k-1`
- `tip-006_1-x-n-yoyilmasi`
- `tip-007_binomial-koeffitsientlar-simmetriyasi`
- `tip-008_yoyilmadagi-hadlar-soni-n-1`
- `tip-002_berilgan-x-darajali-hadni-topish`
- `tip-006_binomial-koeffitsientlar-yigindisi-2n`
- `tip-008_orta-had-n-juft-bolganda`

**260 — Ehtimollar nazariyasi** (9 ta)

- `tip-002_bitta-zar-tashlash-ehtimoli`
- `tip-006_oyin-kartalari-ehtimoli`
- `tip-007_geometrik-ehtimol`
- `tip-001_hodisalar-kopaytmasi-a-b`
- `tip-002_hodisalar-yigindisi-a-b`
- `tip-003_teskari-toldiruvchi-hodisa`
- `tip-004_birgalikmas-nomushtarak-hodisalar`
- `tip-006_bogliq-hodisalar-shartli-ehtimol`
- `tip-007_hodisalar-bogliqsizligini-tekshirish`

**261 — Ma'lumotlar tahlili va statistika elementlari** (12 ta)

- `tip-002_moda-eng-kop-uchraydigan-qiymat`
- `tip-003_mediana-toq-sonli-qator`
- `tip-004_mediana-juft-sonli-qator`
- `tip-005_tartiblab-mediana-topish`
- `tip-006_razmax-variatsiya-kengligi`
- `tip-009_moda-mediana-va-ortachani-birga-topish`
- `tip-001_ustunli-diagramma-qiymatlarni-jamlash`
- `tip-002_ustunli-diagramma-eng-katta-va-eng-kichik-farqi`
- `tip-003_doiraviy-diagramma-foizdan-sonni-topish`
- `tip-005_markaziy-burchakni-foiz-yoki-songa-aylantirish`
- `tip-006_nisbiy-chastota`
- `tip-008_diagramma-boyicha-ortacha-qiymat`

</details>

### 12. Matnli va amaliy masalalar

- **Nazariya manbasi:** Usmonov I-II (darslikda alohida bob yo'q)
- **Savol manbasi (ustuvorlik bo'yicha):** Usmonov I-II → 1-9 Abituriyent → mock_test/

| id | Mavzu | Qism | U | B | T | N | Q | Y |
|--:|---|--:|--:|--:|--:|:-:|:-:|:-:|
| 262 | Harakatga oid masalalar | 2 | 22 | 2 | 127 | 2/2 | 2/2 | 2/2 |
| 263 | Ishga (unumdorlikka) oid masalalar | 2 | 18 | 5 | 84 | 2/2 | 2/2 | 2/2 |
| 264 | Aralashma va qotishma masalalari | 2 | 19 | 5 | 90 | 2/2 | 2/2 | 2/2 |
| 265 | Foiz va moliyaviy masalalar | 2 | 20 | 13 | 17 | 2/2 | 2/2 | 2/2 |
| 266 | Amaliy optimallashtirish masalalari | 2 | 19 | 9 | 45 | 2/2 | 2/2 | 2/2 |

<details><summary>Savoli yo'q usul turlari (34 ta)</summary>

**262 — Harakatga oid masalalar** (2 ta)

- `tip-002_tezlik-birliklarini-almashtirish-km-soat-va-m-s`
- `tip-005_ortacha-tezlik-teng-vaqtlar-arifmetik-orta`

**263 — Ishga (unumdorlikka) oid masalalar** (5 ta)

- `tip-009_ish-haqini-vaqtga-qarab-taqsimlash-unum-teng`
- `tip-005_boshatuvchi-quvurni-topish-teskari`
- `tip-006_quvur-unumi-litr-vaqt-va-hajm-orqali-vaqt`
- `tip-007_ikki-quvur-unumlari-yigindisi-litr-bilan`
- `tip-008_qisman-tola-basseynni-toldirishni-yakunlash`

**264 — Aralashma va qotishma masalalari** (5 ta)

- `tip-001_aralashmadagi-modda-massasi-foizdan`
- `tip-004_oltin-probasi-namuna`
- `tip-005_metallar-nisbati-boyicha-massa`
- `tip-006_metall-qoshib-nisbatni-tenglashtirish`
- `tip-009_sof-oltin-qoshib-probani-oshirish`

**265 — Foiz va moliyaviy masalalar** (13 ta)

- `tip-002_oddiy-foiz-n-yillik-jami-summa`
- `tip-004_murakkab-foiz-jami-daromad`
- `tip-005_foiz-stavkasini-topish-oddiy-foiz`
- `tip-007_boshlangich-summani-topish-murakkab-foiz`
- `tip-008_yil-ichi-kapitalizatsiya-yarim-yillik`
- `tip-009_har-yili-har-xil-stavka-ketma-ket`
- `tip-010_qiymatning-yillik-kamayishi-amortizatsiya`
- `tip-001_narxni-foizga-oshirish`
- `tip-002_chegirma-narxni-foizga-kamaytirish`
- `tip-005_ketma-ket-ikki-chegirma`
- `tip-006_narx-oshib-keyin-tushsa-natijaviy-ozgarish`
- `tip-008_sotuv-narxini-topish-tannarx-va-foyda-foizidan`
- `tip-009_chegirmadan-oldingi-narxni-topish-teskari`

**266 — Amaliy optimallashtirish masalalari** (9 ta)

- `tip-001_kvadrat-funksiya-eng-kichik-qiymati-uchi`
- `tip-002_berilgan-perimetrda-maksimal-yuza`
- `tip-003_devorga-tutash-maydon-bir-tomon-ochiq-maks-yuza`
- `tip-008_daromadni-maksimallashtirish-narx-talab`
- `tip-001_kvadrat-listdan-ochiq-quti-hajm-berilgan-kesim`
- `tip-004_tarnov-novcha-kesim-yuzasi-maksimal`
- `tip-008_narvon-ustun-pifagor-amaliy`
- `tip-009_simdan-aylana-perimetr-yuza`
- `tip-010_uchastka-yuza-va-perimetrdan-tomonlar`

</details>

