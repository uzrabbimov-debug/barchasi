# Test savoli ekrani — dizayn

**Sana:** 2026-08-12 · **Turi:** loyiha · **Chuqurlik:** bitta ekran, oxirigacha
**Qamrov:** bot chat ekrani (Mini App keyingi bosqichda, shu qarorlar asosida)

---

## Nega aynan shu ekran

O'quvchi vaqtining katta qismini shu yerda o'tkazadi. Bosh sahifa bir marta
ko'riladi, savol ekrani — yuz marta. Dizayn tizimi ham shu ekrandan tug'iladi:
matn ierarxiyasi, tugma holatlari, ranglar, formula renderi — hammasi shu
yerda sinovdan o'tadi.

---

## Hozirgi holat va uning muammolari

Manba: `bot/handlers/oquv/journey.py:528-606`, `bot/keyboards.py:159-181`.

```
[SAVOL RASMI: matn + A/B/C/D]
📚 Algebra — savol 3/10
⏱ Javobni tanlang 👇
  [A] [B]
  [C] [D]
  [🎬 Tushunmadim]
        ↓ javob
  callback.message.delete()     ← savol o'chiriladi
        ↓
❌ Noto'g'ri
Sizning javob: B) 42
To'g'ri javob: C) 36
💡 Tushuntirish: ...
⏱ 24 sek
```

### Muammo 1 — savol yo'qoladi (eng jiddiy)

`journey.py:596` da `callback.message.delete()`. Tushuntirish savolsiz o'qiladi.
«Bu yerda x ni ildiz ostiga o'tkazamiz» degan gap qaysi tenglama haqida ekani
ko'rinmasa, o'rganish bo'lmaydi.

Bitta qator kod, lekin butun o'quv qiymatini yo'qotadi.

### Muammo 2 — chat devor bo'ladi

Har savol — yangi rasm xabari, har javob — yana bitta xabar. 10 savoldan
keyin 20 ta xabar. Orqaga qaytib ko'rish imkonsiz.

### Muammo 3 — xatodan keyin darrov javob

Miya javobni ko'rgach izlashni to'xtatadi. Keyingi safar yana adashadi.

---

## Qabul qilingan qarorlar

| № | Qaror | Sabab |
|---|---|---|
| 1 | **Savol qoladi, izoh o'sha xabar captioniga qo'shiladi** | Savolga qarab turib izoh o'qiladi; chat ikki barobar qisqaradi |
| 2 | **Javob + o'xshash misol** | Mustahkamlash: usulni ikkinchi misolda qo'llash esda qoldiradi |
| 3 | **Ko'rsatkichlar: 3/10 · streak · vaqt · XP** | To'rttasi ham, lekin bitta ixcham qatorda |

### Caption cheklovi tekshirildi

Telegram rasm izohi — **1024 belgi**.

| Manba | O'rtacha izoh | Eng uzun | 900+ belgi |
|---|---|---|---|
| `tests` (620) | 59 | 140 | 0 ta |
| `question_bank_v2` (20 815) | 185 | 1054 | **8 ta (0,04%)** |

Ya'ni caption varianti amalda hamma savolga yetadi. 900 belgidan oshsa —
izoh alohida xabar bo'lib, savol rasmiga **reply** qilib yuboriladi (vizual
bog'liqlik saqlanadi).

---

## Yangi ekran

### Savol holati

```
┌─ [SAVOL RASMI] ──────────────────────┐
│   x² − 5x + 6 = 0  tenglamani yeching │
│                                       │
│   A) 2 va 3        B) 1 va 6          │
│   C) −2 va −3      D) ildiz yo'q      │
└───────────────────────────────────────┘
 Algebra · savol 3/10 · 🔥 4

  [ A ]  [ B ]
  [ C ]  [ D ]
  [ 🎬 Tushunmadim ]
```

O'zgarishlar:
- «⏱ Javobni tanlang 👇» olib tashlandi — tugmalar o'zi ko'rinib turibdi
- Ko'rsatkichlar bitta qatorga yig'ildi
- Vaqt savol paytida ko'rsatilmaydi (asabiylashtiradi), faqat javobdan keyin

### To'g'ri javob

```
┌─ [SAVOL RASMI — o'sha joyida] ────────┐
└───────────────────────────────────────┘
 Algebra · savol 3/10 · 🔥 5 · ⏱ 24s · +15 XP

 ✅ To'g'ri — C) 2 va 3

 Vieta: x₁+x₂ = 5,  x₁·x₂ = 6

  [ ➡️ Keyingi savol ]
```

### Xato javob — ikki bosqich

Birinchi bosqich (javob **aytilmaydi**):

```
 ❌ Javob to'g'ri emas — siz B) ni tanladingiz

 💡 Ko'paytmasi 6, yig'indisi 5 bo'lgan
    ikki sonni toping

  [ 🔄 Qayta urinaman ]
  [ 👁 Javobni ko'rsat ]
```

Ikkinchi bosqich (javob ko'rsatilgach yoki qayta topilgach):

```
 ✅ To'g'ri javob — C) 2 va 3

 Vieta: x₁+x₂ = 5,  x₁·x₂ = 6

 📝 Shu usulda yana bitta:
    x² − 7x + 12 = 0

  [ ▶️ Shuni ishlayman ]  [ ➡️ Keyingi ]
```

**Nega ikki bosqich:** o'zi topgan javob berilgan javobdan kuchliroq yodda
qoladi. Ishora usulni eslatadi, javobni aytmaydi. «Javobni ko'rsat» tugmasi
doim ochiq — hech kim qamalib qolmaydi.

---

## ⚠️ Bloklovchi bog'liqlik: o'xshash misol

Tanlangan 2-qaror **hozir texnik jihatdan bajarilmaydi**.

| Manba | `method_type_id` to'ldirilgan |
|---|---|
| `tests` — bot hozir shundan beradi | **0 / 620** |
| `question_bank_v2` | **20 815 / 20 815 (100%)** |

Botning jadvalida «bu savol qaysi usulga tegishli» ma'lumoti umuman yo'q.
O'xshash misolni faqat `topic_id` bo'yicha tanlash mumkin bo'lardi — lekin
bitta mavzuda o'nlab har xil usul bor, natijada «o'xshash» emas, tasodifiy
misol chiqadi. Bu foyda emas, zarar: o'quvchi «nega bu menga berildi?» deydi.

**Yechim:** savol bankasi ko'prigi. Bank ulangach:
- 1380 ta usul turida 3+ savol bor — o'xshash misol shulardan olinadi
- bir vaqtning o'zida bot 620 emas, 20 815 savolga ega bo'ladi
- mock ham shu ko'prik ustiga quriladi

Ko'prik qurilmaguncha: qadam 2 ning «o'xshash misol» qismi **ko'rsatilmaydi**
(ishora va javob ishlaydi). Yolg'on «o'xshash» ko'rsatgandan ko'ra
ko'rsatmagan yaxshi.

---

## Ko'rsatkichlar qatori

```
Algebra · savol 3/10 · 🔥 4 · ⏱ 24s · +15 XP
```

Qoidalar:
- **Fan/mavzu nomi** — doim
- **savol N/M** — doim
- **🔥 streak** — faqat 2+ ketma-ket to'g'ri javobdan keyin
- **⏱ vaqt** — faqat javobdan keyin, savol paytida yo'q
- **+XP** — faqat to'g'ri javobda

Ya'ni savol paytida qator qisqa, javobdan keyin to'liq. Ekran tinch qoladi.

---

## Formula renderi

Hozirgi tizim saqlanadi va u to'g'ri tanlov:

- Savol → `render_test_card_png()` — server tomonda LaTeX → PNG
- CDN ga bog'liqlik yo'q, sekin internetda ham bir xil ko'rinadi
- Telefonda shrift muammosi yo'q

Mini App'da esa KaTeX CDN dan yuklanadi — **bu xavf**: CDN yiqilsa formulalar
o'rniga xom LaTeX chiqadi. Mini App bosqichida hal qilinadi (yechim: bot
ishlatayotgan PNG renderni Mini App ham ishlatsin).

---

## Amalga oshirish tartibi

| № | Ish | Bog'liqlik |
|---|---|---|
| 1 | `message.delete()` ni olib tashlash, caption'ga o'tish | yo'q |
| 2 | Ko'rsatkichlar qatori | yo'q |
| 3 | Xato → ishora → qayta urinish | yo'q |
| 4 | 900+ belgi uchun reply zaxirasi | yo'q |
| 5 | **O'xshash misol** | **bank ko'prigi** |

1–4 darrov qilinadi. 5 ko'prikdan keyin.

---

## Ochiq savollar

1. **Ishora matni qayerdan?** Hozir bazada «ishora» maydoni yo'q — faqat
   `explanation` bor. Variantlar: (a) izohning birinchi jumlasi, (b) usul
   turining `canonical_template` maydoni (3832 tasida bor), (c) alohida
   maydon qo'shib, qo'lda to'ldirish. **Tavsiya: (b)** — usul shabloni
   aynan «qanday yechiladi» ni aytadi, javobni aytmaydi. Lekin bu ham
   bank ko'prigiga bog'liq.

2. **Qayta urinishda XP beriladimi?** Ikkinchi urinishda topsa — to'liq XP
   emas, yarmi? Yoki umuman yo'qmi?

3. **Mini App'da xuddi shu oqim bo'ladimi**, yoki u yerda boshqacha
   (masalan, savol yuqorida qotib turadi, izoh pastdan chiqadi)?
