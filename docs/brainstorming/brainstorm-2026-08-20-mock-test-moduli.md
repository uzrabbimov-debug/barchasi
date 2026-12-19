# Mock test moduli — arxitektura qarorlari

**Sana:** 2026-08-20
**Turi:** loyihaga oid
**Holat:** qarorlar qabul qilindi, texnik dekompozitsiyaga tayyor

---

## Mavzu

Telegram botga admin boshqaruvidagi to'liq «Mock test» moduli qo'shish:
admin mock yaratadi, savol yuklaydi, vaqt belgilaydi, yoqadi/o'chiradi,
natijalarni ko'radi va e'lon qiladi.

Boshlang'ich talab tayyor shablon ko'rinishida keldi. Shablon umumiy
loyiha uchun yozilgani sababli bu loyihaning ikkita muhim xususiyatini
hisobga olmagan edi — quyida ular va qabul qilingan qarorlar.

---

## Mavjud holat (kod o'qib aniqlandi)

| Narsa | Holat |
|---|---|
| Texnologiya | Python + aiogram 3.15, SQLite (`data/ai_ustoz.db`), SQLAlchemy 2.0 async, APScheduler |
| Admin panel | Bot ichida, `ADMIN_IDS` orqali (`bot/handlers/admin/admin_panel.py`) |
| Mock moduli | **Allaqachon bor** — `bot/handlers/mock/mock_test.py`, 280 qator |
| Mavjud mock imkoniyati | 10 savol, 20 daqiqa, premium; admin boshqaruvi, orqaga qaytish, reyting, mavzu tahlili YO'Q |

### Savol kontenti quvuri

```
question_bank_v2  (35 959 qator, 31 844 tasi qc_passed)
        │  mualliflik + 21 ta sifat darvozasi + rasm/LaTeX render
        │
        │  tools/qbank/bank_to_bot.py   (faqat qc_passed va uchala QC 'pass')
        ▼
tests  (30 497 qator)  ← bot savolni SHU jadvaldan beradi
```

### Fanlar bo'yicha qamrov

| Fan | `qc_passed` | Botda nashr etilgan |
|---|---|---|
| Matematika (`math`, id 1) | 18 653 | 18 711 |
| Fizika (`physics`, id 4) | 13 088 | 11 761 |
| Tarix (`history`, id 5) | **46** | **25** |
| Ingliz tili (id 2) | 0 | 0 |
| `math_sert` (id 3) | 0 | 0 |

Tarix amalda bo'sh — xlsx fayli bor, importi qilinmagan.

---

## Ko'rib chiqilgan asosiy savollar

### 1. Mock savollari qayerdan olinsin?

Shablon `mock_questions` jadvaliga savol matni, A/B/C/D, to'g'ri javob va
izohni **nusxalashni** taklif qilgan edi.

**Nega bu xato bo'lardi.** Kontent uchinchi nusxaga aylanadi:
bank tuzatilganda mockdagi nusxa eski holicha qoladi; 21 ta sifat
darvozasi mock savollarini umuman ko'rmaydi; rasm va LaTeX renderi
bog'lanmaydi. Loyihada aynan shunday jim nuqsonlar ovlanayotgan paytda
bu qadam orqaga bo'lardi.

| Variant | Foyda | Zarar |
|---|---|---|
| **Bankka havola** ✅ | Sifat darvozalari, rasm, usul bog'lanishi meros bo'ladi; 35 959 savol darhol tayyor | Snapshot kerak — kalit keyin o'zgarsa eski natija buzilmasin |
| Nusxa (shablondagidek) | Mock bankdan mustaqil | Kontentning 3-nusxasi, darvozalar tashqarisida |
| Aralash | Moslashuvchan | Ikki yo'l ikki xil sifat darajasini beradi |

**QAROR: bankka havola.** `mock_questions` kontentni emas, `test_id` va
`bank_id` ni saqlaydi. Yagona nusxa — `correct_snapshot`, chunki mock
topshirilgandan keyin bankdagi kalit tuzatilsa ham topshirilgan natija
o'zgarmasligi kerak.

### 2. Mavjud `mock_test.py` bilan nima qilinsin?

**QAROR: eskisi yangisiga ko'chiriladi.** Qattiq kodlangan 10 savol /
20 daqiqa sozlamasi admin yaratadigan doimiy **«Tezkor mock»** yozuviga
aylantiriladi. Kod bitta bo'lib qoladi, sozlama bazaga ko'chadi.
`ai:mock` tugmasi yangi ro'yxatga ulanadi.

### 3. Kirish huquqi

**QAROR: har mockda alohida** — `mock_tests.is_premium_only`. Admin bir
mockni bepul (jalb qilish uchun), boshqasini premium qilib qo'ya oladi.

### 4. Rasmli savollar

**Topilma:** `tests` jadvalida rasm ustuni **yo'q**, va `bank_to_bot.py`
faqat `figure_kind='none'` savollarni ko'chiradi. Ya'ni chizma yasash
ishi (bugungi 52 ta, navbatda 687 ta) foydalanuvchiga umuman yetib
bormayapti.

**QAROR: `tests` jadvaliga `image_path` ustuni qo'shiladi** va
`bank_to_bot.py` rasmli savollarni ham nashr qiladi.

Bu shablonning «mavjud jadvallarni o'zgartirma» qoidasidan ataylab
chetga chiqish. Asosi: o'zgarish **qo'shimcha va buzmaydigan**
(nullable ustun), foydasi esa mockdan ancha keng —

**951 ta tayyor rasmli savol butun bot uchun ochiladi**
(578 matematika, 373 fizika).

### 5. Ball modeli

DTM ball tizimi uch fanni talab qiladi (3.1 / 2.1 / 1.1), tarix esa
bo'sh. Qat'iy DTM tuzilishi qattiq kodlansa, modul tarix import
qilinguncha ishlamay turadi.

**QAROR: koeffitsiyent sozlanadigan, fanlar erkin.** Admin har mockka
fanlarni va koeffitsiyentini o'zi belgilaydi:

```json
{
  "fanlar": [
    {"subject_id": 1, "koef": 3.1, "soni": 30},
    {"subject_id": 4, "koef": 2.1, "soni": 30}
  ],
  "max_ball": 156.0
}
```

Tarix to'lgach faqat yangi qator qo'shiladi — **kod o'zgarmaydi**.

### 6. Admin savol yuklashi

Shablon uchta yo'lni so'ragan: qo'lda, Excel, bankdan. Bankka havola
modelida uchalasi to'g'ridan-to'g'ri mockga yozilsa, qo'lda va Excel
savollari sifat darvozalarini chetlab o'tadi.

**QAROR: mockga savol faqat bankdan tanlab olinadi.** Excel yoki qo'lda
yozilgan yangi savol avval `question_bank_v2` ga tushadi, darvozalardan
o'tadi, `bank_to_bot.py` bilan nashr etiladi va shundan keyingina mockga
tanlanadi. Uchala yo'l ham saqlanadi, lekin **hammasi bitta sifat
eshigidan** o'tadi.

---

## Jadval sxemasi (yangi jadvallar)

```
mock_tests
  id, title, subjects (JSON), duration_min,
  start_at, end_at, is_active, is_premium_only, allow_retake,
  score_config (JSON), created_by, created_at

mock_questions
  id, mock_id -> mock_tests.id
      test_id -> tests.id              (matn, variantlar, kalit)
      bank_id -> question_bank_v2.id   (rasm, chizma, usul)
      order, subject_id
      correct_snapshot                  (natija muzlatilishi uchun)

mock_attempts
  id, mock_id, user_id, started_at, finished_at, status,
  score, correct_count, wrong_count, empty_count, rank,
  current_index                         (bot qayta ishga tushsa davom etish)

mock_answers
  id, attempt_id, question_id, chosen, is_correct, answered_at
```

**Indekslar:** `(mock_id, user_id)`, `(attempt_id)`, `(mock_id, order)`.

**Mavjud jadvalga yagona o'zgarish:** `tests.image_path` (nullable).

---

## Ochiq masalalar

1. **Tarix banki bo'sh** (46 savol). To'liq uch fanli DTM mocki uchun
   tarix importi kerak — alohida ish sifatida rejalashtiriladi.
2. **Foydalanuvchilar soni hozir 11 ta.** «Barchaga e'lon yuborish»
   funksiyasidagi 30 xabar/soniya cheklovi hozircha sinovdan
   o'tkazilmaydi, lekin kodda bo'lishi kerak.
3. **`test_attempts` da atigi 29 yozuv** — reyting va «top 7%» kabi
   ko'rsatkichlar dastlab kam ma'lumotda ishlaydi. Ishtirokchi soni
   kam bo'lganda reytingni ko'rsatmaslik chegarasi kerak.

---

## Keyingi qadam

`/ct` — texnik dekompozitsiya. Shu hujjat kirish materiali bo'ladi.
