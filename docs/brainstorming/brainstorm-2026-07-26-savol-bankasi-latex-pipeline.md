# Brainstorm: Savol bankasi — LaTeX pipeline va mavzuga biriktirish

**Date**: 2026-07-26
**Type**: Project-related

---

## Topic Overview

`mavzularboyicha/mock_test` va `mavzularboyicha/idc` papkalaridagi PDF testlarni to'liq qayta ishlash:
PDF → LaTeX → tekshirilgan → telefon eniga mos, watermarkli JPEG → bazaga saqlash, va har bir savolni
tegishli **bo'lim / mavzu / qism-mavzu / usul turi** ga biriktirish. Maqsad — 2140 usul turining
har biriga sifatli misol biriktirish.

---

## Context — mavjud holat (2026-07-26 da o'lchangan)

| | mock_test | idc |
|---|---|---|
| PDF soni | 9 | 9 |
| Betlar | 1048 (34 tasi skan) | 1523 — **hammasi skan** |
| `question_bank` dagi qatorlar | ~2387 | ~4753 |
| `answer` to'ldirilgan | **0** | **0** |
| Rasm | yo'q | 4863 crop (`data/idc_images/`) |

Umumiy `question_bank`: 7140 qator. `match_score` avg **0.337**, 3158 qator 0.3 dan past.
2140 usuldan faqat **1067 tasi** qamrab olingan.

IDC matni OCR chiqindisi. Namuna saqlangan "savol":
`"Sonlarni tub ko'paytuvchilarga ajratish，EKUBva EKUK | Geometrik shakllar 10."` — bu savol emas.

**Asosiy xulosa:** bu yaxshilash emas, **qayta qurish**. Mavjud bankning katta qismi ishlatib bo'lmaydi.

### Mavjud toolchain (mahalliy, tekshirilgan)
`xelatex` / `pdflatex` / `lualatex` ✅ · `convert` (ImageMagick) ✅ · PyMuPDF (`fitz`) ✅ ·
OpenCV (`cv2`) ✅ · PIL ✅ · `openai` ✅ · SQLAlchemy ✅
Yo'q: `magick`, `gs`, `matplotlib`, `anthropic` — lekin kerak emas (fitz PDF→PNG ni o'zi qiladi).

`.env`: `AI_MODEL=gpt-4o` (bot uchun), `AI_BASE_URL=https://api.openai.com/v1`

---

## Key Questions Explored

- Rasm sifati: skan crop tozalash yetarlimi, yoki chizmani qaytadan chizish kerakmi?
- Mavjud 7140 qatorli bankni saqlash / kengaytirish / tashlash?
- Usulga biriktirishning 0.337 aniqligini qanday ko'tarish?
- Sifat nazorati necha qatlam bo'lsin va nima tekshirilsin?
- Vision ishini kim bajaradi — tashqi model (API) yoki Claude o'zi?
- ~2570 bet hajmini bir seansda qanday uddalash mumkin?

---

## Ideas & Options Discussed

### Rasm/chizma tayyorlash

**Option A — To'liq qayta chizish (TikZ)** ✅ *tanlandi (zaxira bilan)*
Chizma skandan tushuniladi va TikZ da qaytadan chiziladi.
**Pros**: vektor sifat, watermark muammosi umuman yo'q (original rasm ishlatilmaydi), hamma savol bir xil stilda.
**Cons**: model chizmani noto'g'ri tushunsa geometriya buziladi; qimmatroq.

**Option B — Gibrid (matn LaTeX + original crop, inpaint)**  → *zaxira sifatida qoldi*
**Pros**: xavfsiz, tez.
**Cons**: sifat skan darajasidan oshmaydi, inpaint izlari qoladi.

**Qaror**: A asosiy, B zaxira. Vizual hakam original crop ↔ yangi renderni solishtiradi;
mos kelmasa B ga tushadi yoki `needs_human` ga belgilanadi.

### Baza

**Option 1 — `question_bank_v2` yangi jadval** ✅ *tanlandi*
Eski `question_bank` pilot tasdiqlanguncha turaveradi, bot undan ishlaydi. Keyin almashtiriladi.
**Pros**: bot hech qachon misolsiz qolmaydi, rollback oson.
**Cons**: vaqtincha ikki jadval.

Rad etilgan: eski jadvalni kengaytirish (bot aralash sifat ko'rsatadi), noldan tozalash (bot misolsiz qoladi).

### Usulga biriktirish

Hozirgi: sof embedding kosinus (OpenAI API), ostona 0.30 → avg 0.337, yarim usul qamrovsiz.

**Yangi (API'siz)**: Claude savolni o'qib **mavzu / qism-mavzuni o'zi aniqlaydi** → shu qism-mavzuga
tegishli usullar ro'yxati bazadan olinadi (odatda 5–20 ta) → ular ichidan tanlaydi va **sababini yozadi**.
Embedding umuman ishlatilmaydi. Bu ham aniqroq (kosinus taxmini emas, o'qib tanlash),
ham tashqi servisga bog'liq emas.

### Sifat nazorati — 3 qatlam ✅ *tanlandi*

1. **Vizual** — render qilingan LaTeX ↔ original crop solishtiriladi (matn to'liqmi, formula/chizma to'g'rimi)
2. **Javob** — savol mustaqil qayta yechiladi, natija kalit bilan solishtiriladi
3. **Biriktirish** — bo'lim / mavzu / qism-mavzu / usul + qiyinlik darajasi tekshiriladi

Har qanday qatlamda shubha bo'lsa → `needs_human`, bazaga kirmaydi. Jimgina o'tib ketish yo'q.

### Kim bajaradi

**Qaror (foydalanuvchi tomonidan qat'iy belgilangan)**: **hech qanday API'ga ulanilmaydi.**
Barcha ko'rish / transkripsiya / biriktirish / sifat tekshiruvini **Claude o'zi** bajaradi.
LaTeX→rasm konversiyasi faqat mahalliy kutubxonalar bilan (xelatex + fitz + PIL/cv2 + sqlite3).
`.env` dagi `AI_API_KEY` bu pipeline'da ishlatilmaydi.

**Natijadagi cheklov**: ~2570 bet bir kontekstga sig'maydi. Shuning uchun pipeline **resumable** —
har bet/savol holati ledger'da (`pending / extracted / rendered / qc_passed / needs_human / rejected`),
istalgan seans qolgan joydan davom etadi. Bir turda ~20-30 bet.
Taxminiy: mock_test ~40-50 tur, IDC ~60-80 tur. Aniq tezlik pilotdan keyin ma'lum bo'ladi.

---

## Conclusions

### Pipeline

```
PDF beti (300 DPI rasm)
  1. SEGMENT      savol chegaralari → savol crop'lari
  2. TRANSCRIBE   Claude: {latex, variantlar A-D, chizma → TikZ, kalit javob, qiyinlik}
  3. RENDER       xelatex → PDF → 1080px JPEG
  4. QC-1 vizual  original crop ↔ render
  5. QC-2 javob   mustaqil yechish → kalit bilan solishtirish
  6. CLASSIFY     Claude mavzu/qism-mavzuni aniqlaydi → shu qism-mavzu usullaridan tanlaydi + sabab
  7. QC-3         bo'lim/mavzu/qism-mavzu/usul/qiyinlik tekshiruvi
  8. WATERMARK    @uzzehn_bot
  9. SAVE         question_bank_v2
```

### Render standarti

- Qog'oz eni **90 mm ≈ 1080 px @ 305 DPI**, chekka 4 mm
- **XeLaTeX**, 11pt, **STIX Two Text** (o'zbek `oʻ / gʻ / ʼ` belgilarini qo'llaydi), fallback Latin Modern
- Chiqish: **JPEG q92**; balandlik erkin, 1920 px dan oshsa → belgilanadi
- Hamma savol qat'iy bir xil preamble → bir xil shrift/stil kafolati

### Watermark ✅

**Burchak + markazda och diagonal**: pastki o'ng burchakda kichik kulrang `@uzzehn_bot` +
markazda ~8% shaffoflikdagi diagonal yozuv. Formulalarni deyarli to'smaydi, nusxadan himoya qiladi.

### Bosqichlar ✅

1. Pipeline quriladi (skriptlar + schema + ledger)
2. **Pilot**: 3 mavzu × 5-6 usul (~30-40 savol), savollar **mock_test va IDC ikkalasidan**
   (matnli va skanli — ikkala eng qiyin holat birdan ko'rinadi)
3. **To'xtash** — foydalanuvchi sifatni baholaydi, tuzatishlar kiritiladi
4. Tasdiqdan keyin: mock_test to'liq → keyin IDC to'liq
5. Har PDF uchun qamrov hisoboti: `topilgan / o'tgan / rad etilgan` — "bitta ham test qolib ketmasin"
   talabi shu bilan tekshiriladi

---

## Action Items

- [ ] `question_bank_v2` schema: `latex_source`, `tikz_source`, `image_path`, `answer_key`,
      `topic_id`, `subtopic_id`, `method_type_id`, `difficulty`, `qc_visual`, `qc_answer`,
      `qc_classify`, `status`, `source_pdf`, `source_page`, `needs_human_reason`
- [ ] Ledger (resumable): har bet va savol holati, seanslararo davom etish
- [ ] `render_question.py` — LaTeX → 1080px JPEG + watermark (xelatex + fitz + PIL)
- [ ] Sahifa segmentatsiyasi: 300 DPI render + savol chegaralarini ajratish
- [ ] Standart LaTeX preamble (STIX Two Text, 90mm geometry, bir xil stil)
- [ ] Usul nomzodlarini bazadan olish helper'i (qism-mavzu → usullar ro'yxati) — embeddingsiz
- [ ] Pilot: 3 mavzu × 5-6 usul, ikkala manbadan
- [ ] Qamrov hisoboti generatori

---

## Related Resources

- `migrations/extract_questions.py`, `migrations/match_questions.py` — eski pipeline (o'rnini bosadi;
  `match_questions.py` OpenAI embedding ishlatgan — endi umuman ishlatilmaydi)
- `migrations/seed_method_types.py` — 2140 usul turi manbai
- `Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx` — usul turlari manbai
- `data/idc_images/` — 4863 mavjud crop (zaxira B uchun asqotadi)
- Xotira: `question-bank-pipeline`, `ai-ustoz-product-context`
