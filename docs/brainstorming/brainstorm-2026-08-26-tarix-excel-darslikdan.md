# Brainstorm — Tarix Excel: mavzular va savol turlari (darslikdan)

**Sana:** 2026-08-26
**Turi:** loyiha
**Namuna:** `Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx`
(231 mavzu qatori, 2141 misol turi)

---

## 1. Talab

Matematika faylining tarix ekvivalenti. Mavzular foydalanuvchi bergan
**yangi darsliklardan**, yetmagan joyi **eski nashrdan** to'ldiriladi.

## 2. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Taksonomiya | **Rasmiy skelet + darslik qism mavzulari** — Bo'lim/Mavzu rasmiy hujjatdan (imtihon shunga qarab tuziladi), Qism mavzu darslik DARSIDAN |
| Namunaviy savol | **Darslik matnidan**, `(7-sinf Jahon, 56-bet)` havolasi bilan. O'ylab topilgan fakt yozilmaydi |
| Har darsga tur soni | **5-15**, darsning mazmuniga qarab |
| Yetkazish | **To'liq fayl bir marta** |

## 3. Xom ashyo (o'lchangan)

| | Miqdor |
|---|---|
| Darsliklardan ajratilgan savollar | **1616** |
| Mundarijadan dars ro'yxati | **359 dars** (11 kitob) |
| Rasmiy taksonomiya | 51 mavzu / 426 qism mavzu / 4938 usul |

### Darslar kitob bo'yicha

| Kitob | Dars |
|---|---|
| 6-sinf Qadimgi dunyo tarixi (2022) | 53 |
| 9-sinf O'zbekiston tarixi (2024) | 38 |
| 9-sinf Jahon tarixi (2024) | 35 |
| 10-sinf Jahon / O'zbekiston tarixi (2022) | 34 / 34 |
| 8-sinf O'zbekiston tarixi (2023) | 32 |
| 7-sinf O'zbekiston tarixi (2022) | 30 |
| **11-sinf Jahon tarixi (eski nashr)** | **30** |
| 8-sinf Jahon tarixi (2024) | 26 |
| 7-sinf Jahon tarixi (2022) | 24 |
| **11-sinf O'zbekiston tarixi (eski nashr)** | **23** |

Yangi 11-sinf darsliklari SKAN — mundarijasi matn sifatida yo'q, **0**
dars berdi. Eski nashr ularning o'rnini to'liq bosdi (30 + 23 dars) va
rasmiy taksonomiyaning eng katta bo'shlig'ini — 1.25 «Eng yangi tarix
(1991-2017)» va 1.26 «Milliy istiqlol davri» — yopadi.

## 4. Nega mundarija, sarlavha emas

Dars sarlavhasini bet ichidan qidirish TASNIFLASH uchun yetarli signal
beradi, lekin ro'yxat sifatida shovqinli. 7-sinf Jahon tarixida u
topgan «sarlavhalar»: «MUALLIFLAR», «1mavzu mavzu», «SHIMOLIY DENGIZ»
(xarita yozuvi), «TARIXIY MUSHOHADA!», «Konung – qabila boshlig'i…»
(atama izohi). Bunday ro'yxat Excel ustuni bo'lolmaydi.

Mundarija esa muallif tuzgan rasmiy ro'yxat.

### Mundarija ajratuvchisidagi to'rt xato (topildi va tuzatildi)

| # | Xato | Chora |
|---|---|---|
| M-1 | `_tozala()` takroriy nuqtalarni qisqartirib **nuqtali yetakchini yo'q qilardi** — mundarija umuman topilmasdi | `[.…]{1,}` |
| M-2 | 8-sinf O'zbekistonda bet raqami **umuman yo'q**, 9-sinflarda nuqta yo'q — shaklga tayanish 3 kitobni bo'sh qoldirgan | «MUNDARIJA» so'zi bo'yicha ham topish (`M U N D A R I J A` shakli ham) |
| M-3 | Uzun dars nomi **bir necha qatorga bo'lingan**, har qator alohida «dars» bo'lardi (8-uzb: 123 ta soxta, aslida 32) | Kichik harfdan boshlangan qator — davomi |
| M-4 | Mundarija **butun kitob** bo'ylab qidirilardi — buzuq shriftli kitobda 35 daqiqa | Faqat birinchi 12 va oxirgi 20 bet |

Qo'shimcha: bosh harfli qatorlar (`AMIR TEMUR VA TEMURIYLAR DAVRI`)
dars emas, **bo'lim** deb belgilanadi va Excel'da «Mavzu» darajasiga
tushadi. Nashriyot suv belgisi (`RESPUBLIKA TA'LIM` / `MARKAZI`) kesiladi.

## 5. Excel tuzilmasi

| Varaq | Ustunlar |
|---|---|
| **Mavzular** | ID, Bo'lim, Mavzu (rasmiy), Qism mavzu (darslik darsi), Manba kitob, Kitob beti |
| **Savol turlari** | T/r, ID, Bo'lim, Mavzu, Qism mavzu, Usul nomi, Kanonik shablon, Namunaviy savol, **Javob**, Qiyinlik, Kognitiv daraja, **Manba** |
| **Qamrov** | Kitob bo'yicha dars/tur soni, o'rtacha zichlik |

Matematika faylidan ikki ustun ko'p — **Javob** va **Manba**: har
namunaviy savol darslikning aniq betiga bog'lanadi va tekshirsa bo'ladi.

Mazmun `data/tarix_excel_mazmun.json` da alohida saqlanadi; Excel undan
yasaladi, shunda fayl qayta yaratilganda mehnat yo'qolmaydi.

## 6. Vositalar

| Fayl | Vazifa |
|---|---|
| `tools/qbank/tarix_mundarija.py` | Mundarijadan dars ro'yxati |
| `tools/qbank/tarix_excel.py` | Excel yozuvchi (3 varaq) |
| `tools/qbank/tarix_darslik.py` | Savol ajratish (1616) |
| `tools/qbank/tarix_darslik_yoz.py` | MCQ partiyasini tekshirib bazaga yozish |
| `tools/qbank/tarix_darslik_daftar.py` | O'girish jarayonining hisob daftari |

## 7. Qolgan ish va uning hajmi

Skelet tayyor: **Mavzular varag'i 359 qator bilan to'ldi.**
Qolgani — mazmun:

1. Har darsni rasmiy Bo'lim/Mavzuga biriktirish — **359 qaror**
2. Har darsga 5-15 savol turi + kanonik shablon — **~2500-3500 qator**
3. Har turga darslik matnidan namunaviy savol va javob

Bu bir seansda tugamaydi. Foydalanuvchi «to'liq fayl bir marta»
tanlagani uchun oraliq fayl berilmaydi, lekin har bosqichda qancha
tayyor bo'lgani aytiladi.
