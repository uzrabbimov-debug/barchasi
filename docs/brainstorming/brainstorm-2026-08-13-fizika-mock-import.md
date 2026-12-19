# Brainstorm: Fizika Mock testlarini bazaga kiritish

**Sana**: 2026-08-13
**Turi**: Loyihaga oid
**Chuqurlik**: Deep dive

---

## 1. Mavzu

`mavzularboyicha/fizika/` dagi fizika manbalarini `question_bank_v2` bazasiga
matematikadagi sifat darajasida kiritish. Birinchi to'lqin —
`Ruziyev Akram Fizika milliy sertifikat/Fizika Mock testlar/`.

Har savol: bo'lim → mavzu → qism mavzu → **usul** ga biriktiriladi, to'g'ri javobi
yoziladi, sifat nazoratidan o'tkaziladi. Usul mavjud bo'lmasa — yangi usul
`Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx` va bazaga qo'shiladi.

---

## 2. Hozirgi holat (tekshirilgan)

### Taksonomiya — to'liq tayyor

| Qatlam | Fizika | Matematika |
|---|---|---|
| Bo'lim (`topics.section`) | 5 | 8 |
| Mavzu (`topics`, `subject_id=4`, id 267–288) | **22** | 145 |
| Qism mavzu (`subtopics`, `source_id` 10001–10134) | **134** | 230 |
| Usul (`method_types`, id 2141–3832, `source_id` 10001–11692) | **1692** | 2140 |
| Savol (`question_bank_v2`) | **163** | 20 786 |

ID fazolari allaqachon toza ajratilgan — to'qnashuv yo'q. Yangi usul
`source_id = 11693+` dan boshlanadi (xlsx `ID` ustuni = `source_id`).

Mavjud 163 fizika savoli mock'dan emas: kitob (10), qo'llanma (66), muallif (80),
milliy_sertifikat (7). Ya'ni **mock testlardan hozircha 0 ta savol bor**.

### Manba — hajm va o'qilishi

`Fizika Mock testlar/` ichida:

| Manba | Soni | Savol | Holat |
|---|---|---|---|
| `Milliy sertifikat doc/*.docx` | 14 | **630** (14 × 45) | Matn + variant + kalit **avtomatik chiqadi** ✅ |
| `Milliy sertifikat N.pdf` (1–22 seriya) | 18 | ~700 | **Matn qatlami bor** — OCR kerak emas ✅ |
| `Milliy sertifikat 07.04.2024.pdf` | 1 | 45 | Skan (CamScanner), lekin DOCX nusxasi bor ✅ |

DOCX'lardagi rasmlar: jami **98 ta savol rasmli**, hammasi joylashtirilgan PNG
(`word/media/*.png`) — Word'da chizilgan shakl (VML/wps) yo'q, ya'ni to'g'ridan-to'g'ri
ko'chirib olinadi.

Har mock: **1–35 test** (A/B/C/D) + **36–45 ochiq javobli** (a/b qismlari bilan).

### Mavjud pipeline (matematika etaloni)

```
store.py ledger init      → PDF betlarini qbank_pages ga ro'yxatlaydi
claim.py claim <pdf> <n>  → parallel agentlar bet bloklarini ijaraga oladi
[agent o'qiydi, yechadi, biriktiradi] → savol.json
store.py save savol.json  → LaTeX → JPEG render + question_bank_v2 ga yozadi
claim.py keys load/audit  → javob kaliti bilan solishtirish
gates.py                  → invariant darvozalari (buzilsa partiya rad etiladi)
dedup.py                  → takrorlarni topish
```

Qat'iy qoida: **tashqi API yo'q** (`gates.py` `FORBIDDEN_IMPORTS` bilan majburlaydi).
Faqat `xelatex`, `PyMuPDF`, `Pillow`, `sqlite3`.

---

## 3. Aniqlangan muammolar

### M1 — `docx_extract.py` uchta OMML tegini bilmaydi

Yassilanish sonlarni **jimgina buzadi**:

```
²²⁵₈₈Ra  →  "88225Ra"     (m:sPre — izotop yozuvi)
```

Sanoq (14 DOCX bo'yicha): `m:sPre` × 7 (izotop), `m:d` × 12 (qavslar),
`m:acc` × 22 (vektor strelkasi v⃗ / o'rtacha ⟨v⟩). Jami **41 ta joy**.
`m:sSub` (387) va `m:sSup` (120) allaqachon to'g'ri ishlanadi.

Fizikada bu halokatli: izotop, daraja, vektor — masalaning o'zi.

### M2 — Rasm savolga biriktirilmagan

`savollar()` funksiyasi `rasm_fayllari` ga **butun hujjatning media ro'yxatini**
qaytaradi (`media if b["rasm_bor"] else []`), qaysi rasm qaysi savolniki — noma'lum.
Tuzatish: `a:blip/@r:embed` → `word/_rels/document.xml.rels` → media fayli.

### M3 — Javob kaliti oxirgi savol matniga yopishib qolgan

45-savol matni: `"...Javob: b) ____ JAVOBLAR (07.04.2024) 1 A 2 B 3 A ..."`.
Kalit bloki alohida ajratilishi va `answer_key` ga tarqatilishi kerak.

### M4 — Rasm papkasi yassi

`data/qbank_v2_images/` da **20 623 fayl** (hammasi matematika). Fizika qo'shilsa
nomlar chalkashadi va FS sekinlashadi. `image_path` bazada `\` bilan yozilgan
(`data\qbank_v2_images\...`) — migratsiyada hisobga olinsin.

### M5 — `question_bank_v2` da `subject_id` yo'q

Fan faqat `topic_id → topics.subject_id` orqali bilinadi. Filtr, hisobot va
darvozalar uchun mo'rt. `UNIQUE(source_pdf, source_page, source_number)` ham
fanlararo to'qnashishi mumkin.

### M6 — Ledger betga bog'langan, DOCX'da bet yo'q

`qbank_pages` `(source_pdf, page_no)` bo'yicha ishlaydi. DOCX uchun ijara birligi
qayta ta'riflanishi kerak.

### M7 — Ochiq savollar uchun sxema yo'q

`options_json` va `answer_key` MCQ ga mo'ljallangan. 630 savolning **140 tasi**
(22%) variantsiz.

---

## 4. Qabul qilingan qarorlar

| # | Savol | Qaror |
|---|---|---|
| Q1 | Manba | **DOCX asosiy**, PDF faqat: DOCX'da yo'q testlar, chizma kesish, shubhali joyni tekshirish |
| Q2 | Rasm yo'llari | **To'liq migratsiya** — `data/qbank_v2_images/{matematika,fizika}/` |
| Q3 | Usul topilmasa | **Karantin + partiya oxirida birlashtirib qo'shish** |
| Q4 | Ochiq savollar | **Saqlanadi**, yangi `answer_kind` ustuni; a/b alohida savol (`source_number` = "36a") |
| Q5 | QC | **Mustaqil yechish + kalitga solishtirish**; farq bo'lsa `needs_human` |
| Q6 | Birinchi to'lqin | **Faqat 14 DOCX (630 savol)** — oxirigacha tugatiladi |

### Q3 — karantin oqimi (batafsil)

```
Agent: usulni 1692 lik ro'yxatdan topolmadi
  ↓
question_bank_v2: method_type_id = NULL
                  needs_human_reason = 'usul_yoq'
method_type_proposals: yangi qator (taklif nomi, shablon, sabab, savol id lari)
  ↓
[partiya tugagach, BITTA jarayon]
  ↓
Takliflar ko'riladi → o'xshashlari birlashtiriladi → yakuniy ro'yxat
  ↓
method_types ga yoziladi (source_id 11693, 11694, ...)
xlsx "Misol turlari" varag'iga qator qo'shiladi
savollar bog'lanadi, needs_human_reason tozalanadi
```

**Nega shunday:** 10 agent parallel ishlaganda "Tezliklarni qo'shish" /
"Nisbiy tezlik" / "Tezliklar klassik qo'shilishi" kabi dublikatlar muqarrar.
Karantin — yagona nuqtada ko'rish imkonini beradi va 1692 lik ro'yxatni toza saqlaydi.
`method_types.name_locked` ustuni allaqachon bor (hozir hammasi 0) — xlsx'dan
kelgan 1692 usul `name_locked=1` qilinadi, agent ularning nomini o'zgartira olmaydi.

### Q5 — QC uch qatlami fizikada

| Qatlam | Matematikada | Fizikada |
|---|---|---|
| `qc_visual` | render aslidek chiqdimi | + **birlik va indeks** to'g'ri terilganmi (M1 xatolari shu yerda tutiladi) |
| `qc_answer` | mustaqil yechim | mustaqil yechim **+ manbadagi kalit bilan solishtirish**; farq → `needs_human` |
| `qc_classify` | usul mos kelganmi | + qism mavzu mos kelganmi; usul yo'q bo'lsa → karantin |

Kalit bilan solishtirish ikki xatoni bir vaqtda tutadi: (a) kitob kalitidagi xato,
(b) ajratishdagi buzilish (masalan `50√3` → `503` bo'lsa mustaqil yechim mos kelmaydi).

---

## 5. Ko'rib chiqilgan variantlar

### Manba strategiyasi

| Variant | Ustunlik | Kamchilik | Qaror |
|---|---|---|---|
| DOCX asosiy | ~10x tez, kalit ichida, formula strukturali | 3 ta OMML teg tuzatilishi kerak | ✅ **Tanlandi** |
| Faqat PDF (vision) | Matematika bilan bir xil pipeline | Sekin; indeks/formula OCR xatosi | ❌ |
| Ikkalasi + solishtirish | Eng ishonchli | Ish ikki barobar | ❌ (dedup bosqichida qisman bo'ladi) |

### Rasm papkalari

| Variant | Qaror |
|---|---|
| `{matematika,fizika}/` to'liq migratsiya | ✅ **Tanlandi** — 3-4-fan qo'shilganda muammo bo'lmaydi |
| Faqat yangi fanlar papkaga | ❌ Nomuvofiq tuzilma |
| Nom prefiksi (`fz_`/`mt_`) | ❌ 20k+ fayl bitta papkada qolaveradi |

---

## 6. Texnik reja

### Bosqich 0 — Zaxira va sxema (bloklovchi)

- [ ] `data/ai_ustoz.db` → `ai_ustoz_backup_20260813_fizika_mock.db`
- [ ] Migratsiya `migrations/`:
  - `question_bank_v2.subject_id INTEGER REFERENCES subjects(id)` + mavjud
    20 949 qatorni `topic_id` orqali to'ldirish
  - `question_bank_v2.answer_kind TEXT DEFAULT 'mcq'` (`'mcq' | 'ochiq'`)
  - `method_types.name_locked = 1` — xlsx'dan kelgan 1692 + 2140 usul uchun
  - Yangi jadval `method_type_proposals`
  - Yangi jadval yoki `qbank_pages` kengaytmasi — DOCX ijara birligi uchun

### Bosqich 1 — `docx_extract.py` tuzatish

- [ ] `_omml()` ga: `m:sPre` (izotop), `m:d` (qavslar), `m:acc` (vektor/o'rtacha)
- [ ] `savollar()` — rasmni `r:embed` orqali **aynan o'z savoliga** biriktirish
- [ ] `kalitlar_inline()` — hujjat oxiridagi `JAVOBLAR (sana)` blokini ajratish,
      45-savol matnidan tozalash, `{raqam: harf}` va ochiq savollar uchun
      `{'36a': '12', '36b': '4√3'}` qaytarish
- [ ] Test: 14 DOCX × 45 = 630 savol chiqishi, hech biri bo'sh emas,
      41 ta OMML joyi to'g'ri terilgani ko'z bilan tekshiriladi

### Bosqich 2 — Rasm migratsiyasi (bir martalik)

- [ ] `migrations/rasm_fanlarga_ajratish.py`:
  `data/qbank_v2_images/*` → `.../matematika/*`, `image_path` UPDATE
  (`\` va `/` ikkalasi ham hisobga olinadi), tranzaksiya + tekshiruv + rollback
- [ ] `store.py`: `IMAGE_DIR` → `image_dir(subject_code)`
- [ ] `gates.py`: yangi darvoza — `image_path` fan papkasiga mos kelishi
- [ ] `tools/qbank/bank_to_bot.py`, `tools/qbank/make_bank_sheet.py` — yo'l ishlatishini yangilash
- [ ] Bot/webapp rasm ko'rsatishini smoke test

### Bosqich 3 — DOCX import pipeline

- [ ] `tools/qbank/docx_import.py` — ijara, ajratish, savol.json chiqarish
- [ ] `store.py save` — fizika savolini qabul qilish (subject_id, answer_kind,
      ochiq savol uchun `options_json=NULL`)
- [ ] Fizika LaTeX preamble: o'lchov birliklari (`\,\text{m/s}`), izotop
      (`^{225}_{88}\text{Ra}`), vektor (`\vec{v}`)
- [ ] Dedup: mavjud 163 fizika savoli bilan + DOCX ichidagi takrorlar

### Bosqich 4 — Biriktirish va karantin

- [ ] `claim.py precedent` fizikaga moslash (o'xshash savolda qaysi usul ishlatilgan)
- [ ] Agent ish tartibi: 1 DOCX = 1 ijara birligi (45 savol), 14 birlik
- [ ] `tools/qbank/usul_karantin.py` — takliflarni ko'rish, birlashtirish,
      DB + xlsx ga yozish

### Bosqich 5 — QC va darvozalar

- [ ] Fizikaga xos yangi darvozalar `gates.py` ga:
  - MCQ variantlarida o'lchov birligi bor (yoki savol matnida ko'rsatilgan)
  - `answer_kind='mcq'` → `answer_key ∈ {A,B,C,D}`; `'ochiq'` → matnli javob
  - Rasmli savol → `latex_body` da `\includegraphics` bor
  - Izotop/indeks sanity: element belgisidan oldin yalang'och raqam ketma-ketligi yo'q
- [ ] `claim.py keys audit` — DOCX ichki kaliti bilan solishtirish hisoboti
- [ ] Uch rakursdan audit (`docs/PROMT-fizika-misollar-tuzilmasi.md` § 5):
      ekspert metodist · bilimi nol o'quvchi · tayyorgarlikli abituriyent

### Bosqich 6 — Yakun

- [ ] `store.py report` — fizika qamrovi (1692 usuldan nechtasi yopildi)
- [ ] `needs_human` ro'yxati ko'rib chiqiladi
- [ ] `docs/qollanma-yoriqnoma.md` ga fizika bo'limi
- [ ] Keyingi to'lqin rejasi: PDF seriyasi 1–22 (~700 savol)

---

## 7. Risklar

| Risk | Ta'siri | Yumshatish |
|---|---|---|
| Rasm migratsiyasi 20 623 faylni buzadi | Butun matematika banki | DB zaxirasi + tranzaksiya + har qadamda sanoq tekshiruvi + rollback skripti |
| Dublikat usullar 1692 lik ro'yxatni ifloslantiradi | Taksonomiya buziladi | Karantin (Q3) + `name_locked=1` |
| Manbadagi kalit xato | Noto'g'ri javob bazaga kiradi | Mustaqil yechish majburiy (Q5), farq → `needs_human` |
| OMML yassilanishi sezilmay qoladi | Savol matematik jihatdan noto'g'ri | Mustaqil yechim kalitga mos kelmaydi → tutiladi; + izotop darvozasi |
| DOCX va PDF seriyalari ustma-ust tushadi | Takror savollar | 1-to'lqin faqat DOCX; PDF to'lqinida `dedup.py` majburiy |
| xlsx va DB bir-biridan uzoqlashadi | Manba haqiqati yo'qoladi | Usul faqat karantin skripti orqali qo'shiladi — u ikkalasiga birga yozadi |

---

## 8. Ochiq savollar (implementatsiyada hal qilinadi)

1. **Ochiq savol javobini normallashtirish** — `40/3`, `√3gh-R`, `10^{-21}`.
   Matn sifatida saqlanadimi yoki LaTeX qilib? Botda tekshirish qanday bo'ladi?
2. **`g = 10` kelishuvi** — `brainstorm-2026-08-11-fizika-qollanma.md` da qabul
   qilingan. Mock manbada `9,8` ishlatilgan savol chiqsa — o'sha savolda ko'rsatiladimi
   yoki `needs_human`?
3. **Rasmli savol renderi** — DOCX PNG'ini `\includegraphics` bilan qo'yish
   yetarlimi, yoki TikZ ga qayta chizish kerakmi? (Sifat vs tezlik. Tavsiya:
   1-to'lqinda PNG, TikZ keyingi bosqichda `materials/tikz/fizika.tex` bilan.)
4. **Bir savol bir necha usulga tegishli bo'lsa** — hozirgi sxemada `method_type_id`
   bitta. Asosiy usul tanlanadimi yoki `classify_reason` ga qo'shimcha yoziladimi?

---

## 9. Muvaffaqiyat mezoni

- 630 savol `question_bank_v2` da, `subject_id=4`
- 100% savol bo'lim + mavzu + qism mavzuga biriktirilgan
- ≥95% savol usulga biriktirilgan (qolgani karantindan o'tib qo'shiladi)
- 100% savolda `answer_key` bor va mustaqil yechim bilan tasdiqlangan
- `gates.py` (fizika darvozalari bilan) toza o'tadi
- `data/qbank_v2_images/` ildizida bo'sh fayl qolmagan, hammasi fan papkasida
- xlsx dagi usullar soni = bazadagi fizika usullari soni
