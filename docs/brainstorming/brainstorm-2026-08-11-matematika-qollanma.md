# Brainstorm — Matematika onlayn dars qo'llanmasi (qayta qurish)

**Sana:** 2026-08-11 · **Turi:** loyiha · **Chuqurlik:** Exploration

## 1. Maqsad

2140 misol turi bo'yicha onlayn dars o'tishga yaroqli qo'llanma. Har mavzu uchun
strukturalangan papka, ichida **Qo'llanma** (nazariya + misollar + ish joyi) va
**Yechim** (to'liq yechim + javob).

## 2. Hozirgi holat

- `tools/materials/varaq.py` — bitta mavzu uchun tex/pdf yasaydi (misol: mavzu-170).
- Misol manbai: `data/ai_ustoz.db` → `question_bank_v2` (17 907 yaroqli, matnli).
- Nazariya: `materials/qoidalar/topic-<id>.tex` — qo'lda yoziladi, hozircha faqat 170.
- `data/qbank.db`, `data/questions.db` — **bo'sh**, muqobil manba emas.

### Nima qanoatlantirmagan (aniqlangan)

1. **Misol qamrovi tor** — skript qism mavzudan atigi 8 ta misol tanlaydi, 40 ta
   misol turining ko'pchiligi tushib qoladi.
2. **Nazariya yetarli emas** — o'ngdagi kichik blokka kitobdagi ta'rif/teoremalar sig'maydi.

## 3. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Granularlik | **Mavzu (topic) darajasi — 97 papka** |
| Misol tartibi | **Misol turi sarlavha bilan**, har turdan 2 ta (sodda → murakkab) |
| Nazariya | **Qism mavzu boshida to'liq kenglikda** blok |
| Ish joyi | **Qoldiriladi** (hozirgidek, chop etishga mos) |
| Nazariya manbai | **Maktab darsliklari asos** (5–11 sinf, 12 PDF), Usmonov to'ldiradi |
| Nazariya shakllari | **TikZ bilan qayta chiziladi** — qayta ishlatiladigan kutubxona |
| Rasmli misollar | **Kiritiladi** (bazadagi 700 ta TikZ savol) |
| Bo'shliqni to'ldirish | **Kitob PDF'laridan qidirish** (Abituriyent 1-9, IDC, Mock) |
| Bo'shliq fayli | **Bitta XLSX** |

### Hal qilinmagan ziddiyat

Ish joyi + har turdan 2 ta ⇒ mavzuga ~44 misol × 30 mm ≈ **25–30 bet**.
Yumshatish variantlari: ikki ustunli sahifa, qism mavzu bo'yicha alohida PDF,
yoki ish joyini 30 mm → 18 mm ga qisqartirish. **1-mavzu namunasidan keyin qaror.**

## 4. Bo'shliq tahlili (bajarildi)

| Ko'rsatkich | Son |
|---|---|
| Misol turi (jami) | 2140 |
| 2 tadan kam misolga ega | **716** |
| — umuman misoli yo'q | 486 |
| — bor, lekin QC/rasm filtridan o'tmagan | 230 |
| QC shartini yumshatish bilan qutqariladigan | atigi 47 |
| **Yetishmayotgan misollar** | **1243** |

### Qaysi tipdagi misollar qolib ketyapti

Bo'lim kesimida (bo'shliq ulushi):

| Bo'lim | Misol turi | Bo'shliq | % |
|---|---|---|---|
| Stereometriya | 168 | 92 | **54%** |
| Matnli va amaliy masalalar | 98 | 45 | 45% |
| To'plamlar, kombinatorika, ehtimollar | 110 | 49 | 44% |
| Sonlar nazariyasi | 307 | 126 | 41% |
| Progressiyalar va ketma-ketliklar | 89 | 35 | 39% |
| Funksiyalar | 140 | 48 | 34% |
| Algebraik ifodalar | 257 | 79 | 30% |
| Tenglamalar | 245 | 67 | 27% |
| Planimetriya | 319 | 83 | 26% |
| Matematik analiz | 141 | 37 | 26% |
| Trigonometriya | 159 | 37 | 23% |
| Tengsizliklar | 107 | 18 | 16% |

Eng og'ir mavzular: 265 Foiz va moliyaviy (16/20 bo'sh), 254 Shar va sfera (13/16),
248 Fazoda to'g'ri chiziq (16/27), 247 Cheva–Menelay (10/14), 261 Statistika (12/17),
252 Silindr (10/16), 259 Nyuton binomi (10/16), 250 Prizma (10/17).

**Naqsh:** bo'shliq qiyinlik darajasiga bog'liq emas (hamma darajada ~31–38%),
lekin **fazoviy/rasm talab qiladigan** va **amaliy-moliyaviy** turlarda keskin yuqori.
Ya'ni asosiy sabab — savol bankasi matnli savollarga qiyshaygan, rasmli
stereometriya va real-hayot masalalari kam yig'ilgan.

**Chiqarilgan fayl:** `oquv_materiallari/matematika/gap_misol_turlari.xlsx`
- 1-varaq "Bo'shliqlar" — 716 qator: mavzu, qism mavzu, usul nomi, kanonik shablon,
  namunaviy misol, qiyinlik, chastota, mavjud/kerak/yetishmayapti, sabab,
  + to'ldirish uchun bo'sh ustunlar (manba, holat, izoh). Filtr yoqilgan.
- 2-varaq "Mavzu bo'yicha" — 97 mavzu kesimida xulosa.

## 5. Taklif etilayotgan papka strukturasi

```
oquv_materiallari/matematika/
  gap_misol_turlari.xlsx
  topic_map.xlsx                      # mavzu → Usmonov kitobi bet raqamlari
  01-mavzu_natural-sonlar/
    qollanma.tex / .pdf               # nazariya + misollar + ish joyi
    yechim.tex   / .pdf               # to'liq yechim + javob
    qoidalar.tex                      # kitobdan olingan nazariya (qo'lda tahrir)
    manbalar.md                       # qaysi misol qayerdan (audit izi)
  02-mavzu_bolinish-belgilari/
  ...
  97-mavzu_amaliy-optimallashtirish/
```

## 6. Bosqichlar

1. **Bo'shliq fayli** — ✅ bajarildi.
2. **topic_map.xlsx** — 97 mavzu × (darslik nomi + bet oralig'i) + Usmonov bet oralig'i.
   Mundarijalardan tuziladi; skan kitoblarda mundarija sahifasi vision bilan o'qiladi.
3. **TikZ kutubxonasi** — `materials/tikz/` asosiy shakl makroslari.
4. **1-mavzu namunasi** — 170-mavzu yangi struktura bo'yicha to'liq qayta qurilishi
   (darslikdan nazariya + TikZ shakllar, 40 misol turi × 2, rasmli misollar bilan).
   Ko'rib tasdiqlash.
5. **Skript yangilanishi** — `varaq.py` → misol turi bo'yicha 2 tadan tanlash,
   sarlavhali blok, to'liq kenglikdagi nazariya, TikZ qo'llab-quvvatlash,
   rasm filtrini olib tashlash, papkaga chiqarish.
6. **PDF'lardan bo'shliqni to'ldirish** — gap xlsx bo'yicha bosqichma-bosqich,
   eng og'ir bo'limlardan (stereometriya, moliyaviy masalalar) boshlab.
7. **97 mavzuga tarqatish** — batch generatsiya + QC.

## 7. Nazariya manbai — maktab darsliklari

`mavzularboyicha/matematika/kitoblar/maktab darsliklari/` — 12 PDF, barcha mavzular qoplangan.

| Kitob | Bet | Matn qatlami |
|---|---|---|
| 5-Sinf Matematika 1-qism | 144 | ✅ matnli |
| 5-Sinf Matematika 2-qism | 144 | ✅ matnli |
| 6-Sinf Matematika | 240 | ✅ matnli |
| 7-Sinf Algebra | 192 | ✅ matnli |
| 7-Sinf Geometriya | 160 | ✅ matnli |
| 8-Sinf Geometriya | 160 | ✅ matnli |
| 9-Sinf Geometriya | 160 | ✅ matnli |
| 11-Sinf Matematika 2-qism | 192 | ✅ matnli |
| **8-Sinf Algebra** | 240 | ⚠️ skan |
| **9-Sinf Algebra** | 240 | ⚠️ skan |
| **10-Sinf Matematika** | 144 | ⚠️ skan |
| **11-Sinf Matematika 1-qism** | 192 | ⚠️ skan |

Skan kitoblar aynan og'ir bo'limlarni qamraydi: kvadrat tenglama, progressiyalar,
trigonometriya, hosila, integral, stereometriya. Ular sahifa rasmi sifatida
o'qiladi (vision) — sekinroq, lekin to'siq emas. Bet xaritasi shuning uchun ham zarur.

**Manba tartibi:** ta'rif/teorema darslikdan **aslicha**; imtihonga xos qo'shimcha
formula va tezkor usullar (Cheva, Menelay, Styuart kabi) Usmonovdan qo'shiladi.
Qisqartirish faqat tushuntiruvchi gaplarga tegadi.

## 8. Rasmlar

### Misollardagi rasmlar

Bazada `figure_kind='tikz'` — **700 ta savol**, `latex_body` ichida **tayyor TikZ kodi**
(skan emas, vektor). `image_path` esa savolning manba skani — u ishlatilmaydi.

- Kiritish narxi past: `varaq.py` dagi `figure_kind` filtrini olib tashlash +
  preambulaga `\usepackage{tikz}`.
- Qamrovga ta'siri kichik: bo'shliq 716 → **699** tur. Rasmli savollar allaqachon
  to'liq turlarda to'plangan. Ya'ni rasm **sifat** uchun kiradi, bo'shliqni yopmaydi.
- Stereometriya bo'shlig'i (54%) rasm filtridan emas — u yerda savol umuman yig'ilmagan.

### Nazariyadagi rasmlar

100% shakl bilan; **TikZ da qayta chiziladi** (crop emas) — misollardagi 700 TikZ
bilan bir uslubda bo'lishi uchun.

Qayta ishlatiladigan chizma kutubxonasi (`materials/tikz/`) tuziladi:
uchburchak turlari · aylana va burchaklar · sonlar o'qi va oraliqlar · koordinata
tekisligi va grafiklar · to'rtburchaklar · fazoviy jismlar (kub, prizma, piramida,
silindr, konus, shar) · Venn diagrammasi · daraxt sxemasi (kombinatorika) ·
jadval/diagramma (statistika).

Hajm bahosi: 97 mavzu × 3–8 shakl ≈ **400+ chizma**. Kutubxona bo'lgach ko'pchiligi
parametr almashtirish bilan hosil bo'ladi.

## 9. Qamrov talabi (kengaytirilgan)

**Hech bir misol turi qolib ketmasin.** Har mavzuda barcha misol turlari o'z
sarlavhasi bilan chiqadi; bazada misol bo'lmasa `materials/qoshimcha/topic-<id>.json`
dan olinadi; u ham bo'lmasa PDF da qizil "Misol topilmadi" bloki turadi —
bo'shliq ko'rinmay qolmaydi.

To'ldirish manbalari (ustuvorlik tartibida):

| Manba | Holat |
|---|---|
| Maktab darsliklari (12 PDF) | 8 matnli / 4 skan |
| Usmonov I–II qism | matnli |
| `mavzularboyicha/matematika/mock_test/` (9 PDF) | qisman bazada |
| `1-9 Abituriyent.pdf` | bazada (5421 savol) |
| `mavzularboyicha/matematika/idc/` (9 PDF) | bazada (~8700 savol) |
| **`Matematika turk litsey to'plami.pdf`** (248 bet) | ⚠️ **skan, bazaga umuman kirmagan** |

Turk litsey to'plami — hali ishlatilmagan yirik zaxira, lekin matn qatlami yo'q;
undan misol olish vision orqali sahifa-sahifa boradi.

## 10. Ochiq savollar

- Skan darsliklardan nazariya chiqarish tezligi: 4 kitob × ~200 bet vision o'qish —
  bet xaritasi bo'yicha faqat kerakli bo'limlar o'qiladi, to'liq kitob emas.
- Chop etish hajmi (25–30 bet/mavzu) — 1-mavzu namunasidan keyin hal qilinadi.
