# Fizika PDF va LaTeX tozalash — brainstorm

**Sana:** 2026-09-06
**Turi:** loyiha (deep dive)
**Qamrov:** faqat fizika (subject_id=4). Boshqa fanlarga tegilmaydi.

## 1. Boshlang'ich taxmin va haqiqat

So'rovda AN–BG qoidalari `fanlar/fizika` ichidagi PDF va `.tex` fayllarni
qo'lda tekshirib, qayta yozishni ko'zda tutadi. Tekshiruv boshqacha
manzara ko'rsatdi.

| Taxmin | Haqiqat |
|---|---|
| `fanlar/fizika` — asosiy papka | Tarqatish nusxasi: 1092 PDF, **0 ta .tex** |
| Eski `.tex` larni tuzatamiz | `.tex` avtomatik yasaladi; boshida `qo'lda tahrirlamang` yozuvi bor |
| Xato PDF/LaTeXda | Xato `data/ai_ustoz.db` → `question_bank_v2` ustunlarida |

**Asl zanjir:**

```
ai_ustoz.db (question_bank_v2)
      -> tools/materials/qollanma.py  (status='qc_passed' filtri)
      -> oquv_materiallari/fizika/innova/<NN>-mavzu_*/  (.tex + .pdf)
      -> tools/materials/telegram_yig.py
      -> fanlar/fizika/telegram-innova-*/  (tarqatish nusxasi)
```

Natija: `.tex` yoki PDF qo'lda tuzatilsa, keyingi generatsiyada tuzatish
yo'qoladi. Undan ham muhimi — bot ham shu bazadan o'qiydi, demak
faqat PDF tuzatilsa, bot xato javob berishda davom etadi.

## 2. Miqyos

Fizika savollari: **15 413**. Generatorga tushadigani (`qc_passed`): **11 662**.

| Holat | Soni |
|---|---|
| qc_passed | 11 662 |
| needs_human | 1 985 |
| toqima (to'qilgan) | 1 702 |
| takror / shubha / chala | 64 |

## 3. Aniqlangan xato sinflari

### 3.1 Izohdagi javob harfi kalitga zid
Butun bankda **1794 ta**. Lekin PDFga tushadigani (`qc_passed`) — kamchilik,
chunki qolgani allaqachon filtrdan o'tmaydi:

| status | zid holat |
|---|---|
| toqima | 978 |
| needs_human | 741 |
| takror | 42 |
| **qc_passed** | **31** |

Bitta qoida (`Javob X`) yetarli emas. Prozada harf keltiradigan holatlar
alohida qoida talab qiladi:

- ID 33710 — kalit `D` (fizik jihatdan to'g'ri), izoh: "Faqat **A** da
  ikkala shart ham bor". Harf eskirgan.
- ID 33712 — kalit `C` to'g'ri, izoh: "(**E** variant — aylana bo'ylab
  tekis harakat)". E varianti aslida "moduli tekis kamayib".
- PDF 13-savol — kalit `E`, izoh: "**A va E** variantlar tezlanishli
  harakatga tegishli". Izoh o'z kalitini rad etadi.

Qo'shimcha qoidalar sinovi (`qc_passed` bo'yicha):

| Qoida | Topildi |
|---|---|
| `Javob X` kalitga zid | 31 |
| `Faqat X da`, X ≠ kalit | 33 |
| Kalit varianti izohda rad etilgan | 24 (yolg'on ijobiy bor) |

**Sabab gipotezasi:** variantlar bir vaqtda aralashtirilgan
(`darslik_variantlarini_aralashtir.py` kabi migratsiya izi), `answer_key`
qayta bog'langan, `answer_explanation` matni esa bog'lanmagan.

**Yo'nalish tekshiruvi (namuna):** ko'p holatda izohdagi *matn* kalitga
mos, faqat *harf* eskirgan — masalan ID 41078: "Javob: **B**) 1000 Vt",
lekin 1000 Vt aslida `D` variant. Ya'ni kalit to'g'ri, harf eski.
Butun bank bo'yicha bu shakl ~1171 ta, qolgan ~623 tasi noaniq.

> Qaror: shunga qaramay har biri **mustaqil qayta yechiladi** — matn
> mosligi avtomatik tuzatish uchun asos qilib olinmaydi, faqat
> tartiblash uchun ishlatiladi.

### 3.2 Kasr belgisi importda yo'qolgan
Variantlar bazada kasrsiz saqlangan — fizikani jimgina buzadi.

- ID 31090: `{"A": "2(x−x0) t", "C": "v0t+ at2 2", "E": "x−x0 t"}`
  — aslida `2(x−x₀)/t`, `v₀t + at²/2`, `(x−x₀)/t`.
- ID 30740: `{"D": "t2/2v0"}` — `t²/(2v₀)` mi yoki `t²/2·v₀` mi, noaniq.

Bu OCR/import nuqsoni (AU qoidasi). Asl manbadan tiklanmasa —
`REVIEW_REQUIRED`, taxminiy son bilan yopilmaydi.

### 3.3 Buzuq SI birligi va daraja
`qc_passed` ichida **542 ta** yozuvda `m/s2`, `kg/m3`, `N/m2` kabi
ko'rinish. PDFda "5 m/s2tezlanish" bo'lib chiqadi.

### 3.4 Mavzuga mos kelmagan misol
"To'g'ri chiziqli tekis harakat" mavzusida `a ≠ 0` bo'lgan misollar:
PDF 7-savol (`x₁ = 5t + 0,2t²`), 12-savol (tezlanuvchan), 31-savol
(`S = 3t² + t + 2`). `topic_id` bog'lanishi qayta ko'riladi.

### 3.5 Sarlavha nomuvofiqligi
Nazariya sahifasi "To'g'ri chiziqli tekis harakat", kolontitul esa
"3. To'g'ri chiziqli tekis harakatni grafik ravishda tasvirlash",
ichki bo'lim "2) To'g'ri chiziqli tekis harakat...". Uch xil raqamlash.

## 4. Mavjud QC ishonchsizligi

`qc_answer='pass'` — 15 089 savolda. Shunga qaramay ularning ichida
kalit–izoh ziddiyati bor. Mavjud darvoza bu sinfni umuman tekshirmaydi.
Ya'ni `qc_passed` belgisi hozircha kafolat emas — yangi tekshiruvlar
qo'shilishi kerak.

## 5. Nusxa tuzog'i

Bir xil PDF `fanlar/fizika` ichida bir necha joyda: `telegram/` (310),
`Mutaxasisuchun/` (310), `innova/` (281), `telegram-innova-1-50/` (100),
`telegram-innova-1-20/` (40). `telegram_yig.py` izohida 2026-09-05 da
qurish tugamasdan nusxa olinib, 4 ta eski fayl tarqalgani qayd etilgan.
Bitta nusxa tuzatilsa, qolganlari eski holida qoladi.

## 6. Qabul qilingan qarorlar

1. **Qatlam:** baza tuzatiladi, so'ng `.tex` va PDF qayta yasaladi.
   Qo'lda `.tex` tahriri qilinmaydi.
2. **Hakamlik:** zid holatlarning har biri mustaqil qayta yechiladi.
   Avtomatik harf almashtirish qilinmaydi.
3. **Birinchi qadam:** butun fizika banki supuriladi va xato ro'yxati
   chiqariladi; tuzatish shundan keyin.

## 7. Keyingi qadam uchun ochiq savollar

- Supurgi hisoboti qayerda saqlansin — `docs/` dagi markdownmi yoki
  har mavzu papkasida `audit.json` (BA qoidasi)?
- `toqima` holatidagi 1702 savol nima bo'ladi? (matematikada 1900 tasi
  bankdan chiqarilgan edi)
- Qayta yechishda kalit o'zgarsa, botdagi javob tarixi va statistikaga
  ta'siri bormi?
- 542 ta buzuq SI birligi — bazada tuzatiladimi yoki generatorda
  normallashtiriladimi?

---

## 8. Supurgi natijasi (2026-09-06, bajarildi)

`tools/materials/fizika_supurgi.py` yozildi — faqat o'qiydi, bazaga
hech narsa yozmaydi. Ikki qamrovda ishlatiladi.

| Sinf | PDFga tushadigan (11 662) | Butun bank (15 413) |
|---|---|---|
| `HARF_ZID` | 66 | 1827 |
| `SI_BUZUQ` | 600 | 667 |
| `VARIANT_TAKROR` | 42 | 48 |
| `VARIANT_KAM` | 2 | 34 |
| `KALIT_YOQ` | 3 | 30 |
| `IKKI_TOGRI_JAVOB` | 8 | 23 |
| `IZOH_YOQ` | 3 | 19 |
| `KALIT_VARIANTDA_YOQ` | 0 | 12 |
| `KASR_YOQOLGAN` | 6 | 6 |
| `KESIK_FUNKSIYA` | 1 | 5 |

### Ko'p qoida nima berdi
`HARF_ZID` bitta `Javob X` qoidasi bilan 31 ta edi, uch qoida bilan 66 ta —
ikki barobar. `KALIT_RAD_ETILGAN` 23 ta va `FAQAT_HARFI` 12 ta holat
birinchi qoidaga umuman tushmagan.

### Rad etilgan qoidalar (yolg'on ijobiy bergani uchun)
- **Vergulsiz taqqoslash** — `2,5` bilan `25` bir xil ko'rindi, 322 ta
  yolg'on "takror variant" berdi. O'nlik ajratgich saqlanadigan bo'ldi (→ 50).
- **Yalang'och `m2`/`m3`** — `m₁ va m₂ massalar` indeksini ushladi,
  754 → 600.
- **Anagramma** (bir xil belgilar, boshqa tartib) — 645 ta topdi, ko'pi
  yolg'on: `370; 230` va `230; 370` ataylab turli javoblar,
  `\tfrac{6v}{5}` va `\tfrac{5v}{6}` to'g'ri yozilgan teskari kasrlar.
  Ishlatilmadi.

### Ochiq kamchilik
Formulaning tuzilishi importda yo'qolgani ishonchli aniqlanmayapti.
`IKKI_TOGRI_JAVOB` ichidagi 8 ta savol shuni ko'rsatdi:

- ID 33409 — to'rttala variant ham `"c"`, formula umuman yo'q;
- ID 32391 — `"ES T l π"` va `"T ES l π"`, ya'ni `ES/(Tlπ)` va
  `T/(ESlπ)` kasr chizig'isiz bir xil bo'lib qolgan;
- ID 33276 — `"β=arc"` uch marta, `arcsin(...)` kesilgan.

Bularni faqat aniq takror orqali topdik. Ajratuvchi belgi ma'lum —
buzilganlarida `$` ham, `\frac` ham yo'q — lekin uni regexdan kengroq
tekshiruvga aylantirish kerak.

### Chiqish fayllari
- `docs/FIZIKA-SUPURGI-PDF-<sana>.md` — PDFga tushadigan qamrov
- `docs/FIZIKA-SUPURGI-BANK-<sana>.md` — butun bank
- `oquv_materiallari/fizika/audit-pdf.json`, `audit-bank.json` — to'liq ro'yxat

`HARF_ZID` ro'yxati qayta yechish navbati bilan tartiblangan: izohdagi
matn kalitga mos kelmaganlar (fizik shubha kuchliroq) birinchi.
