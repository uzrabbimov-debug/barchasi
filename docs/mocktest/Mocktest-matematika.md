# Mock test generatsiyasi — MATEMATIKA

> Milliy Sertifikat matematika mock testini bazadan yig'ish, tekshirish va saqlash
> metodikasi. Bu hujjat **ijro qo'llanmasi** — agent shu tartibda ishlaydi.
> Har savol-javobdan keyin eng yangi versiyaga yangilanadi (§13 O'zgarishlar).
>
> Boshqa fanlar uchun: `docs/mocktest/Mocktest-fizika.md`, `Mocktest-tarix.md` — §12 dagi
> umumlashtirish qoidasiga ko'ra shu shablondan ko'chiriladi.

---

## 1. Haqiqat manbalari

| Nima | Yo'l |
|---|---|
| Spetsifikatsiya | `mavzularboyicha/matematika/rasmiy/Matematika-Milliy-test-tizimi-spetsifikatsiyasi (3).pdf` |
| Rasmiy namuna variant | `mavzularboyicha/matematika/rasmiy/matem-3 (3).pdf` |
| Savol bazasi | `data/ai_ustoz.db` → `question_bank_v2` (subject_id = 1) |
| Usul turlari taksonomiyasi | `method_types` (`test_kind`, `ball_official`, `cognitive_level`) |
| Pozitsiya sxemasi | `exam_slots` (subject_id = 1 — §3 bo'yicha seed qilinadi) |

Konflikt bo'lsa ustuvorlik: **spetsifikatsiya → namuna → baza**.

---

## 2. Qat'iy invariantlar (buzilsa mock RAD ETILADI)

1. **45 ta topshiriq**, ishlash vaqti **150 daqiqa**.
2. **Jami ball = 100,0** — aynan.
3. Ball taqsimoti:
   - Y-1 (1–32): **aynan 10 tasi 1,3 ball**, **aynan 22 tasi 2,2 ball** → 61,4
   - Y-2 (33–35): 3 × 2,2 = 6,6
   - O (36–45): 10 × (a: 1,5 + b: 1,7 = 3,2) = 32,0
4. Har pozitsiya §3 dagi bo'limga tegishli bo'lishi shart — bo'lim almashtirilmaydi.
5. Bitta mock ichida **bir xil savol takrorlanmaydi** va **bir xil `method_type_id`
   ikki marta ishlatilmaydi** (geometriya bo'limidan tashqari — u yerda 11 pozitsiya
   bor, zarurat bo'lsa `subtopic_id` darajasida takrorlanmaslik yetarli).
6. Har savolning to'g'ri javobi **mustaqil qayta yechish** bilan tasdiqlangan bo'lishi
   shart (§8 QC-2).

---

## 3. Pozitsiya sxemasi (`exam_slots`, subject_id = 1)

`ball` — rasmiy ball, `kog` — kognitiv daraja, `ichki_sec` — `question_bank_v2.section_no`
qiymatlari (§4 moslashtiruvi).

| № | Spetsifikatsiya bo'limi | Tur | ball | kog | ichki_sec |
|---|---|---|---|---|---|
| 1 | Sonlar va amallar | Y-1 | 1,3 | quyi | 1 |
| 2 | Sonlar va amallar | Y-1 | 2,2 | yuqori | 1 |
| 3 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 4 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 5 | Algebraik shakl almashtirishlar | Y-1 | 1,3 | quyi | 2, 6, 7, 12 |
| 6 | Algebraik shakl almashtirishlar | Y-1 | 1,3 | quyi | 2, 6, 7, 12 |
| 7 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 8 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 9 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 10 | Algebraik shakl almashtirishlar | Y-1 | 1,3 | quyi | 2, 6, 7, 12 |
| 11 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 12 | Algebraik shakl almashtirishlar | Y-1 | 1,3 | quyi | 2, 6, 7, 12 |
| 13 | Algebraik shakl almashtirishlar | Y-1 | 2,2 | yuqori | 2, 6, 7, 12 |
| 14 | Tenglama va tengsizliklar | Y-1 | 2,2 | yuqori | 3, 4 |
| 15 | Tenglama va tengsizliklar | Y-1 | 2,2 | yuqori | 3, 4 |
| 16 | Tenglama va tengsizliklar | Y-1 | 1,3 | quyi | 3, 4 |
| 17 | Tenglama va tengsizliklar | Y-1 | 2,2 | yuqori | 3, 4 |
| 18 | Tenglama va tengsizliklar | Y-1 | 1,3 | quyi | 3, 4 |
| 19 | Tenglama va tengsizliklar | Y-1 | 2,2 | yuqori | 3, 4 |
| 20 | Funksiyalar | Y-1 | 1,3 | quyi | 5 |
| 21 | Funksiyalar | Y-1 | 2,2 | yuqori | 5 |
| 22 | Matematik analiz asoslari | Y-1 | 2,2 | yuqori | 8 |
| 23 | Matematik analiz asoslari | Y-1 | 2,2 | yuqori | 8 |
| 24 | Geometriya | Y-1 | 1,3 | quyi | 9, 10 |
| 25 | Geometriya | Y-1 | 1,3 | quyi | 9, 10 |
| 26 | Geometriya | Y-1 | 2,2 | yuqori | 9, 10 |
| 27 | Geometriya | Y-1 | 2,2 | yuqori | 9, 10 |
| 28 | Geometriya | Y-1 | 2,2 | yuqori | 9, 10 |
| 29 | Geometriya | Y-1 | 2,2 | yuqori | 9, 10 |
| 30 | Geometriya | Y-1 | 2,2 | yuqori | 9, 10 |
| 31 | To'plam, kombinatorika, ehtimollar | Y-1 | 2,2 | yuqori | 11 |
| 32 | To'plam, kombinatorika, ehtimollar | Y-1 | 2,2 | yuqori | 11 |
| 33 | Geometriya (moslashtirish) | Y-2 | 2,2 | yuqori | 9, 10 |
| 34 | Geometriya (moslashtirish) | Y-2 | 2,2 | yuqori | 9, 10 |
| 35 | Geometriya (moslashtirish) | Y-2 | 2,2 | yuqori | 9, 10 |
| 36 | Tenglama va tengsizliklar | O | 1,5+1,7 | — | 3, 4 |
| 37 | Tenglama va tengsizliklar | O | 1,5+1,7 | — | 3, 4 |
| 38 | Funksiyalar | O | 1,5+1,7 | — | 5 |
| 39 | Matematik analiz asoslari | O | 1,5+1,7 | — | 8 |
| 40 | Matematik analiz asoslari | O | 1,5+1,7 | — | 8 |
| 41 | Geometriya | O | 1,5+1,7 | — | 9, 10 |
| 42 | Geometriya | O | 1,5+1,7 | — | 9, 10 |
| 43 | Geometriya | O | 1,5+1,7 | — | 9, 10 |
| 44 | Geometriya | O | 1,5+1,7 | — | 9, 10 |
| 45 | To'plam, kombinatorika, ehtimollar | O | 1,5+1,7 | — | 11 |

**1,3-ballik 10 pozitsiya:** 1, 5, 6, 10, 12, 16, 18, 20, 24, 25.
Variantdan variantga bo'lim ichida **o'rni almashishi mumkin**, lekin **soni va
bo'lim bo'yicha taqsimoti o'zgarmaydi** (b1: 1 ta, b2: 4 ta, b3: 2 ta, b4: 1 ta,
b6: 2 ta, b5 va b7: 0 ta).

---

## 4. Bo'lim moslashtiruvi (ichki `section_no` → spetsifikatsiya bo'limi)

| Ichki `section_no` | Nomi | Spets. bo'limi |
|---|---|---|
| 1 | Sonlar nazariyasi va ular ustida amallar | 1 |
| 2 | Algebraik ifodalar va shakl almashtirishlar | 2 |
| 6 | Progressiyalar va ketma-ketliklar | 2 (spets. 2.4) |
| 7 | Trigonometriya | 2 (spets. 2.2) |
| 12 | Matnli va amaliy masalalar | 2 (spets. 2.4) |
| 3 | Tenglamalar | 3 |
| 4 | Tengsizliklar | 3 |
| 5 | Funksiyalar | 4 |
| 8 | Matematik analiz asoslari | 5 |
| 9 | Planimetriya | 6 |
| 10 | Stereometriya | 6 |
| 11 | To'plamlar, kombinatorika va ehtimollar | 7 |

**Bo'lim 2 ichidagi ichki balans** (11 pozitsiya, namunaga qarab):
daraja/ildiz + algebraik ifoda ≈ 4, trigonometriya ≈ 2, ko'rsatkichli/logarifmik ≈ 1,
progressiya ≈ 2, matnli/foiz/nisbat ≈ 2.

**Bo'lim 6 ichidagi balans** (Y-1 da 7 pozitsiya): planimetriya ≈ 5, stereometriya ≈ 2.
Y-2 (33–35) odatda stereometriya (namunada silindr→parallelepiped).
O (41–44): planimetriya ≈ 2, koordinata/vektor ≈ 1, stereometriya ≈ 1.

---

## 5. Qiyinlik darajalari

Foydalanuvchi **sodda / o'rta / murakkab** dan birini tanlaydi.
**Muhim:** ball tuzilishi (§2) uch darajada ham bir xil qoladi — spetsifikatsiya
buni qotirgan. O'zgaradigan narsa — **har pozitsiyaga tanlanadigan savolning
band ichidagi qiyinligi**.

| Daraja | 1,3-ballik slotlar | 2,2-ballik va Y-2 slotlar | O slotlar (36–45) |
|---|---|---|---|
| **sodda** | `oson` | `oson` (yetmasa `o'rta` ning pasti) | `oson` |
| **o'rta** | `oson` | `o'rta` | `o'rta` |
| **murakkab** | `o'rta` | `qiyin` | `qiyin` |

Manba maydonlari: `question_bank_v2.difficulty_level` (`oson` / `o'rta` / `qiyin`)
va zaxira sifatida `method_types.difficulty`.

`difficulty_level` qiymatlari bazada bir xil emas (`Oson (2/5)`, `o‘rta`, `Qiyin (4/5)`
kabi variantlar bor) — tanlashdan oldin normallashtiriladi:
kichik harf → `‘` ni `'` ga → `oson` / `o'rta` / `qiyin` kalit so'zi bo'yicha.

**Joriy standart daraja: `sodda`.**

---

## 6. Savol tanlash algoritmi (Y-1, 1–32)

Har `slot_no` uchun:

```sql
SELECT * FROM question_bank_v2
WHERE subject_id = 1
  AND status = 'qc_passed'          -- uchta QC dan o'tgan
  AND answer_key IS NOT NULL
  AND method_type_id IS NOT NULL
  AND section_no IN (<slot ichki_sec ro'yxati>)
  AND <difficulty_level normallashtirilgan> = <§5 band>
  AND id NOT IN (<shu mockda allaqachon olinganlar>)
  AND method_type_id NOT IN (<shu mockda ishlatilgan usullar>)
ORDER BY
  (method_types.cognitive_level = <slot kog>) DESC,   -- kognitiv moslik
  (figure_kind != 'none') DESC,                        -- §7 chizma afzalligi
  used_count ASC,                                      -- kam ishlatilgani
  priority ASC,                                        -- 1 = mock manbasi
  RANDOM()
LIMIT 1;
```

**Har savol olingandan keyin darhol baholanadi** (tanlash paytida, QC dan oldin):

1. `section_no` slot bo'limiga mosmi?
2. `method_types.cognitive_level` slot kognitiv darajasiga mosmi?
   (mos kelmasa — belgilanadi, keyingi nomzod olinadi; 3 urinishdan keyin
   moslikni yumshatib, sababi `qc_notes` ga yoziladi)
3. Normallashtirilgan `difficulty_level` §5 bandiga mosmi?
4. `latex_body` to'liqmi — savol matni + 4 variant (A–D) bormi?
5. `answer_key` A/B/C/D dan birimi va shu variant mavjudmi?

Bittasi ham «yo'q» bo'lsa — savol o'tkazib yuboriladi va keyingisi olinadi.

---

## 7. Chizmalar

- Namunada chizmali pozitsiyalar: 27, 33–35, 38, 39, 41–45.
- Tanlashda `figure_kind != 'none'` bo'lgan savol **afzal**, lekin **majburiy emas**
  (bazada `oson` bandda rasmli savol kam: geometriya 36 ta, funksiyalar 21 ta).
- Chizmali savol olinsa `image_path` fayli **mavjudligi tekshiriladi**; fayl yo'q bo'lsa
  savol rad etiladi va bazada `qc_visual = 'fail'`, `status = 'needs_human'` qilinadi.
- Chizma savol matnida zarur bo'lsa-yu, fayl yo'q bo'lsa — savol **ishlatilmaydi**.
  Yangi TikZ chizish bu bosqichda **qilinmaydi** (kelajakdagi kengaytma, §12).

---

## 8. Y-2 (33–35) — MCQ dan moslashtirish bloki yasash

Bazada Y-2 savollari yo'q. Shuning uchun bitta **umumiy kontekst** atrofidagi
uchta MCQ dan blok yig'iladi.

**Qoida:**
1. Bir xil `subtopic_id` (yoki juda yaqin) ga tegishli, javoblari **sonli** bo'lgan
   3 ta geometriya savoli tanlanadi (afzal: bittasi umumiy jismga oid — silindr,
   prizma, piramida).
2. Uchala savolning sharti umumiy kirish matniga birlashtiriladi
   (namunadagi «Uzunligi 6 m va asosining radiusi 5 dm... yog'och bo'lagidan...» kabi).
   Birlashtirish imkonsiz bo'lsa — uchtasi bir mavzuning uch bosqichi sifatida beriladi.
3. Javoblar A–F ro'yxati yasaladi: **3 ta to'g'ri javob + 3 ta chalg'ituvchi**.
   Chalg'ituvchilar o'sha savollarning MCQ variantlaridan olinadi (eng ko'p
   tanlanadigan xato javoblar), takrorlanmaydi, tartib aralashtiriladi.
4. Blokning har savoli 2,2 ball.

**Chalg'ituvchi tanlash mezoni:** to'g'ri javobga kattalik tartibida yaqin, lekin
teng emas; birliklar (dm², m³, %) aralashib ketmasin.

---

## 9. O (36–45) — MCQ dan ochiq topshiriq yasash

Har O topshirig'i **a)** va **b)** ikki banddan iborat (1,5 + 1,7 ball).

**Qoida:**
1. Slot bo'limidan **bir xil `subtopic_id` ga tegishli 2 ta MCQ** olinadi, yoki
   bitta ko'p bosqichli MCQ olinib, oraliq natijasi a) bandga aylantiriladi.
2. Variantlar (A–D) **olib tashlanadi**; savol «... ni toping» ko'rinishida qoladi.
3. a) band — soddaroq/oraliq natija (1,5 ball), b) band — yakuniy/qiyinroq (1,7 ball).
   Ikkalasi **bir kontekstga** tegishli bo'lishi shart.
4. Javob **qisqa** bo'lishi shart: son, nisbat, oraliq yoki sanoq.
   Isbot yoki uzun matn talab qiladigan savol O ga aylantirilmaydi.
5. Namunadagi kabi har band ostida `Javob: a) ______` chizig'i qo'yiladi va
   blok oxirida: `Diqqat! Javoblaringizni javoblar varaqasiga ko'chirib yozing.`

**Ikki bandga bo'linmaydigan holat:** agar mos juftlik topilmasa, bitta savol
olinib, a) = oraliq kattalikni topish, b) = yakuniy kattalikni topish tarzida
bo'linadi — bunda **yechim zanjiri** hujjatlanadi (2-faylda).

---

## 10. Sifat nazorati — «Bilimlarni baholash eksperti» agenti

Mock to'liq yig'ilgandan keyin **alohida agent** ishga tushadi. U savollarni
generatsiya qilgan agentdan **mustaqil** — mock faylini o'qiydi, bazani emas.

### 10.1 Tekshiruv ro'yxati

**A. Struktura darvozasi (avtomatik, birinchi navbatda)**
- [ ] 45 ta topshiriq bormi
- [ ] Ball yig'indisi **aynan 100,0** mi
- [ ] 1,3-ballik savollar soni **aynan 10** mi; bo'lim bo'yicha taqsimoti §3 ga mosmi
- [ ] Y-1 = 32, Y-2 = 3, O = 10 mi
- [ ] Har pozitsiya §3 dagi bo'limga tegishlimi
- [ ] Takroriy savol / takroriy `method_type_id` yo'qmi

**B. Mazmun eksperti tekshiruvi (har savol uchun)**
- [ ] **Savol mustaqil yechildimi** va javob kalit bilan mos keldimi
- [ ] Faqat **bitta** variant to'g'rimi (ikki to'g'ri javob yo'qmi)
- [ ] Chalg'ituvchilar ishonarlimi — aniq bema'ni javob yo'qmi
- [ ] Shart **to'liq** mi — yetishmayotgan ma'lumot yo'qmi
- [ ] Ikki xil talqin qilinmaydimi (noaniq ifoda yo'qmi)
- [ ] Chizma talab qilinsa — chizma bormi va shartga mosmi
- [ ] Birliklar (cm, cm², m³, °, %) to'g'ri va shartda ko'rsatilganmi
- [ ] Matn **o'zbek tilida**, imlo va matematik atamalar to'g'rimi
- [ ] LaTeX render xatosisiz chiqadimi (`$`, `\frac`, `\sqrt` yopilganmi)

**C. Spetsifikatsiyaga muvofiqlik**
- [ ] Savol o'z bo'limining spets. V-bo'limidagi mazmun elementiga tegishlimi
- [ ] Kognitiv daraja ball bilan mosmi (1,3 → quyi, 2,2 → yuqori)
- [ ] Qiyinlik foydalanuvchi tanlagan darajaga (§5) mosmi
- [ ] Namuna uslubiga mosmi — savol formulirovkasi qalin shrift bilan
      tugaydimi («... ni toping.»), variantlar A) B) C) D) tartibidami

**D. Umumiy sifat**
- [ ] Bir xil turdagi savol takrorlanmayaptimi (masalan 3 ta bir xil progressiya)
- [ ] Test bo'ylab qiyinlik oqimi tabiiy mi
- [ ] Namunadagi kabi bo'lim ichidagi mavzular xilma-xil mi

### 10.2 Verdikt va qayta ishlash sikli

Agent har savolga verdikt beradi: `OK` / `TUZATILDI` / `ALMASHTIRILSIN`.

| Verdikt | Harakat |
|---|---|
| `OK` | O'zgarishsiz qoladi |
| `TUZATILDI` | Agent aniq tuzatishni yozadi (kalit xato, imlo, birlik, LaTeX) → savol tuzatiladi **va bazada ham yangilanadi** (§11) |
| `ALMASHTIRILSIN` | Savol yaroqsiz → bazada `status='needs_human'` + sabab; §6 bo'yicha yangi savol olinadi |

**Sikl:** yig'ish → ekspert tekshiruvi → tuzatish/almashtirish → **qayta tekshiruv**.
Struktura darvozasi (A) `FAIL` bo'lsa yoki `ALMASHTIRILSIN` bo'lsa — sikl takrorlanadi.
**Maksimal 3 aylanish.** 3 dan keyin ham o'tmasa — mock saqlanmaydi, hisobot beriladi.

Mock faqat **A bandi to'liq PASS** va **`ALMASHTIRILSIN` = 0** bo'lganda tayyor
deb hisoblanadi.

---

## 11. Bazaga yozish

### 11.1 Savol o'zgarsa — baza yangilanadi

Ekspert `TUZATILDI` bergan har bir savol uchun `question_bank_v2` da:

| Maydon | Yangilanish |
|---|---|
| `latex_body`, `stem_text`, `options_json` | tuzatilgan matn |
| `answer_key`, `answer_explanation` | kalit xato bo'lsa to'g'rilanadi |
| `difficulty_level`, `method_type_id` | biriktirish xato bo'lsa to'g'rilanadi |
| `qc_answer` / `qc_classify` / `qc_visual` | `'pass'` |
| `qc_notes` | `[mock <nom>] <nima tuzatildi>` qo'shiladi |
| `status` | `'qc_passed'` |

`ALMASHTIRILSIN` bo'lganda: `status='needs_human'`,
`needs_human_reason='[mock <nom>] <sabab>'`.

**Yozishdan oldin baza zaxiralanadi:** `data/ai_ustoz_backup_YYYYMMDD_HHMM_mock.db`.

### 11.2 Mock faqat FINAL versiyada saqlanadi

Oraliq versiyalar bazaga yozilmaydi. Ekspert siklidan o'tgan **oxirgi** versiya
saqlanadi. Saqlanadigan ma'lumot:

- mock nomi, fan, qiyinlik darajasi, yaratilgan sana, jami ball, versiya raqami
- 45 pozitsiya: `slot_no`, `question_id`, `test_kind`, `ball`, bo'lim,
  `method_type_id`, `answer_key`, qiyinlik, manba
- ishlatilgan savollarning `used_count` +1 qilinadi

### 11.3 `exam_slots` seed

Matematika uchun `exam_slots` (subject_id = 1) **to'ldirilgan** (2026-08-26,
§3 jadvali asosida). Tarix (subject_id = 5) uchun ham mavjud.

### 11.4 Mock jadvallari

```sql
mock_tests(id, slug, name, subject_id, difficulty, version, total_ball,
           question_count, time_limit_min, variant_path, solution_path,
           qc_rounds, qc_fixed, qc_replaced, created_at)

mock_test_items(mock_id, slot_no, question_id, test_kind, ball, section,
                cognitive_level, difficulty_level, method_type_id,
                answer_key, source_ref, derived)
```

`derived = 1` — savol MCQ dan Y-2/O ga yasalgan (§8, §9).
`UNIQUE(slug, version)` — bir mockning bir nechta versiyasi saqlanadi, lekin
har generatsiya FINAL holatda yoziladi.

---

## 12. Chiqish fayllari

Har mockning **nomi** bo'ladi, masalan: `Sinov-01 «Poydevor»`.
Nom qolipi: `<Fan qisqartmasi>-<tartib> «<nom>»` — nom o'zbekcha, bir-ikki so'z.

Papka: `mocktestlar/matematika/<slug>/`

### Fayl 1 — `<slug>-variant.md`
Rasmiy namuna ko'rinishidagi to'liq variant + oxirida **to'liq metadata jadvali**:

```
| № | Bo'lim | Tur | Ball | Kognitiv | Qiyinlik | Kalit | Savol ID | Usul turi ID | Manba |
```

`Manba` = `source_pdf` + `source_page` + `source_number`.

Sarlavha bloki: mock nomi, fan, qiyinlik darajasi, 45 topshiriq, 150 daqiqa,
jami 100 ball, versiya va sana.

### Fayl 3–4 — PDF (rasmiy namuna ko'rinishi)
`<slug>-variant.pdf` va `<slug>-yechim.pdf` — xelatex bilan renderlanadi
(`tools/mocktest/build_pdf.py`). Variant PDF rasmiy namunaning tuzilishini
takrorlaydi: yuqorida kursiv sarlavha va chiziq, chapda topshiriq raqami,
o'ngda `[N,N ball]`, variantlar A) B) C) D) vertikal, Y-2 bloki ramkada
(o'ngda A–F ustuni), O topshiriqlarida javob chiziqlari va «Diqqat!» eslatmasi.
Yechim PDF i javoblar kaliti jadvali bilan boshlanadi.

**Majburiy darvoza:** `tools/mocktest/check_pdf.py` — xelatex yo'q glifni
jimgina tashlab ketgani uchun PDF matni qayta o'qib tekshiriladi
(topshiriq bo'linishi, yo'qolgan belgilar, ball yig'indisi, rasmlar soni).

### Fayl 2 — `<slug>-yechim.md`
Har 45 topshiriqning **to'liq yechimi**: berilgan → yechim qadamlari → javob.
Y-2 bloki uchun uchala savol yechimi va A–F moslashtiruv jadvali.
O topshiriqlari uchun a) va b) bandlar alohida yechiladi.
Yechim shunday yozilishi kerakki, o'quvchi **mustaqil tushunsin** — faqat javob emas.

---

## 13. Ishga tushirish tartibi (pipeline)

```
0. exam_slots (subject_id=1) bo'sh bo'lsa — §3 dan seed qil
1. Foydalanuvchidan qiyinlik darajasini ol (standart: sodda)
2. Mockga nom ber
3. Slot 1..32  → §6 bo'yicha Y-1 savollarini tanla (har birini darhol bahola)
4. Slot 33..35 → §8 bo'yicha Y-2 blokini yasa
5. Slot 36..45 → §9 bo'yicha O topshiriqlarini yasa
6. Struktura darvozasi (§10.1 A) — FAIL bo'lsa 3-qadamga qayt
7. Ekspert agentini ishga tushir (§10) — mustaqil kontekstda
8. TUZATILDI → tuzat + bazani yangila (§11.1)
   ALMASHTIRILSIN → bazada belgila + yangi savol ol → 6-qadamga qayt
   (maksimal 3 aylanish)
9. FINAL versiyani bazaga saqla (§11.2), used_count +1
10. 2 ta faylni yoz (§12)
11. Qisqa hisobot: nechta aylanish, nechta tuzatish, nechta almashtirish
```

---

## 14. Boshqa fanlarga umumlashtirish

Shu hujjat fanga bog'liq bo'lmagan **skelet** va fanga xos **to'ldiruv** dan iborat.

**O'zgarmaydigan qism:** §2 invariant tekshiruvi mantiqi, §6 tanlash algoritmi,
§10 ekspert sikli, §11 bazaga yozish, §12 fayl formati, §13 pipeline.

**Har fan uchun almashtiriladi:** §1 manbalar, §3 pozitsiya sxemasi va ball
taqsimoti, §4 bo'lim moslashtiruvi, §5 qiyinlik bandlari, §7–9 fanga xos
tur qoidalari.

**Diqqat:** har fanning ball sxemasi **boshqacha**. Masalan tarixda 1,3 / 2,2 / 3,2
uchta ball darajasi bor (`exam_slots`, subject_id = 5 ga qarang), matematikada esa
Y-1 uchun faqat 1,3 va 2,2. Yangi fan qo'shilganda matematika sxemasi
**o'zgartirilmasin** — alohida `Mocktest-<fan>.md` yoziladi.

Rejalashtirilgan: `docs/mocktest/Mocktest-fizika.md` (subject_id = 4, bazada 15 180 savol),
`Mocktest-tarix.md` (subject_id = 5, `exam_slots` tayyor, bazada 115 savol — kam).

---

## 14-a. Amaliyotdan chiqqan qattiq qoidalar

> Bular MS-M-01 ni yig'ish paytida topilgan haqiqiy nuqsonlar. Har biri
> darvoza — buzilsa mock chiqarilmaydi.

**R1. Render faqat `latex_body` dan.** `stem_text` — yo'qotishli sodda matn
maydoni. Unda funksiya nomi butunlay yo'qolib qolgan holatlar bor
(`Tenglamani yeching: x = 3/2` ← aslida `cos x = √3/2`). Qidiruv uchun
ishlatiladi, chiqarish uchun **hech qachon**.

**R2. Manba skrinshotini xom holda ishlatmang.** `image_path` dagi JPEG lar —
manba PDF sahifasining butun bo'lagi: savol matni + **A–D variantlari** +
vodiy belgisi. Ochiq (O) topshiriqda bu **javobni to'g'ridan-to'g'ri fosh
qiladi**. Har bir rasm chizma qismiga qirqilishi shart.
*Qirqish usuli:* qator-qorong'ilik profili bo'yicha bandlarga ajratiladi
(bo'sh oraliq ≥ 22 px), **eng baland band** — chizma (matn qatorlari ~45 px,
chizma 340+ px). Skript: `scratchpad/crop.py`.

**R3. Xom `tikzpicture` markdown da render qilinmaydi.** `latex_body` ichidagi
`\begin{center}…\end{center}` va `\begin{tikzpicture}…\end{tikzpicture}`
bloklari chiqarishdan oldin olib tashlanadi — rasm baribir alohida beriladi.

**R4. LaTeX → markdown moslashtiruvi.** `\[…\]` → `$$…$$`, `\(…\)` → `$…$`.
`\quad`, `\qquad`, `\\` — matematik muhitdan **tashqarida** bo'lsa olib
tashlanadi (ichida bo'lsa tegilmaydi). `\$` umuman ishlatilmasin — «dollar»
so'zi bilan yozilsin.

**R5. Metadata jadvalida ustunlar soni bir xil bo'lsin.** O qatorlarida
ikkala kalitni **bitta katakka** qo'ying (`a) …; b) …`), aks holda jadval
siljib, Savol ID va Manba noto'g'ri ustunga tushadi.

**R6. Kognitiv daraja — ball bilan mos.** 2,2-ballik slotga **bir formulali**
savol qo'yilmaydi (`∫₋₁¹4x dx = 0`, «aylana uzunligi» kabi). Rasmiy namunada
2,2-ballik savollar deyarli har doim ko'p bosqichli. Tekshiruv: yechim
kamida **uch qadamdanmi**?

**R7. O topshiriqlarida ikkala band ham SONLI javob.** Algebraik ifoda
(`n+4`, `r=a/2`) javob sifatida qabul qilinmaydi — §9, 4-qoida. Agar ifoda
chiqib qolsa, shartga aniq son bering («Tomoni $8$ ga teng kvadratga…»).
Va b) band a) dan **qiyinroq** bo'lsin.

**R8. O topshirig'ining sarlavhasi faqat KONTEKST beradi.** Manba MCQ ning
«…ni toping» jumlasi olib tashlanadi — aks holda sarlavha b) bandni so'zma-so'z
takrorlaydi.

**R9. Qo'shni pozitsiyalarda usul takrorlanmasin.** `method_type_id` bo'yicha
tekshiruv yetarli emas — mazmunan bir xil texnika ham bo'lmasin (16 va 17
ikkalasi diskriminant; 31 va 32 ikkalasi ko'paytirish qoidasi edi).

**R10. Ikki talqinli savol rad etiladi.** «Seyf kodi raqamlardan iborat» —
son deb qaralsa $9\cdot10^5$, belgilar ketma-ketligi deb qaralsa $10^6$.
Ikkala javob ham himoyalanadigan bo'lsa, savol yaroqsiz.

**R11. Manba xilma-xilligi.** Bitta manba PDF dan **ikkitadan ko'p** savol
olinmasin — aks holda mock yangi kombinatsiya emas, mavjud mockning nusxasi
bo'lib qoladi. MS-M-01 da 19 xil manba ishlatildi.

**R12. `oson` bandni `o'rta` dan ustun qo'ying.** Tanlash tartibida band
indeksi birinchi mezon bo'lsin, aks holda «sodda» mock `o'rta` savollarga
to'lib ketadi.

**R13. xelatex yo'q glifni JIMGINA tashlaydi.** Xato bermaydi, log ham toza
qoladi. PDF chiqargandan keyin `check_pdf.py` majburiy. Xaritaga o'zbek
apostroflari (`ʻ ʼ ‘ ’`) ham kiritilgan — Latin Modern da ular yo'q.
Tekshirishda LaTeX matematik gliflari **boshqa kod nuqtasi** bilan
chiqishini unutmang: `^\circ` → `◦` (U+25E6), `°` (U+00B0) EMAS.

**R14. Topshiriq sahifa chegarasida bo'linmasin.** Rasmiy namunada har
topshiriq butun turadi. `\Needspace*{9\baselineskip}` (Y-1) va chizmali
O topshiriqlari uchun `22\baselineskip` + rasm balandligi `52mm` bilan
cheklanadi.

**R15. Y-2 ramkasi ichida `\hfill` ishlamaydi.** Minipage ichida u noto'g'ri
oqadi va topshiriq raqamlari **bir pozitsiyaga siljib** ketadi (33 raqami
34-savol matnining oldida turadi) — o'quvchi uchun jiddiy chalg'itish.
Ramka ichida alohida `\topshiriqY` makrosi ishlatiladi.

---

**R16. To'rt variant qoidasi tanlovchida majburiy tekshirilsin.**
Fizikada topilgan nuqson (§13-a F9) matematika bazasida ham bo'lishi
mumkin: `options_json` da beshta kalit. `select.py` dagi `valid()` ga
`len(o) != 4 -> False` sharti qo'shildi. Bu ilgari yo'q edi, chunki
tekshiruv faqat A–D **mavjudligini** so'rardi.

**R17. PERM IKKI joyda emas, BITTA manbada turishi kerak.** Javob
taqsimotini muvozanatlovchi almashtirish `.tex` quruvchisida qo'llanib,
variant/yechim generatorida qo'llanmasa, ikkala fayl bir-biriga ZID
kalit beradi. MS-F-01 da aynan shu bo'lgan: PDF javoblar jadvali
1, 2, 4, 6, 12-topshiriqlar uchun A/B/D/B derdi, `-yechim.md` esa
to'rttasida C. Ikkala fayl ham xatosiz render bo'ladi, log toza,
sahifalar joyida — nuqsonni faqat `tools/mocktest/kalit_mosligi.py`
darvozasi ushlaydi. Qoida: PERM konfiguratsiyada saqlansin va HAR IKKI
generator o'shandan o'qisin; har build dan keyin `kalit_mosligi.py`
ishga tushirilsin.

**R18. PERM ni IKKI marta qo'llash — jimgina yiqiluvchi xato.**
`build_tex_*.py` variantlarni `bm.opts_of()` dan oladi va so'ng o'zining
`perm_apply()` sini yuritadi. Agar `opts_of` ning O'ZI ham PERM ni
qo'llasa, variantlar joyiga QAYTIB keladi, kalit esa bir marta
almashgan bo'lib qoladi — PDF noto'g'ri javobga ishora qiladi.
Qoida: PERM ni faqat BITTA bosqichda qo'llang. Markdown chiqishi uchun
alohida `opts_perm()` bo'lsin, `opts_of()` esa PERM'siz qolsin.

**R19. Harflar mos kelishi YETARLI EMAS — MATNNI solishtiring.**
PERM kalit harfiga qo'llanib, variantlar ro'yxatiga qo'llanmasa,
`.tex` va `.md` da harflar BIR XIL qoladi (darvoza «0 ZID» beradi),
lekin shu harf ostidagi JAVOB har xil bo'ladi. MS-M-02 da bu 9 ta
topshiriqda sodir bo'lgan: PDF «29) B = 2√3», variant fayli
«29) B = √3». `kalit_mosligi.py` endi kalit ostidagi variant MATNINI
ham solishtiradi.

**R20. Yechim PROZASIDAGI javob harfi ham tekshirilsin.**
Sarlavha to'g'ri permutatsiya qilinib, yechim tanasi bazadagi ESKI
harfni aytishda davom etishi mumkin («… = 80 sm. Javob A.» — sarlavha
esa B). O'quvchi hisobni to'g'ri qilib, harfni noto'g'ri belgilaydi.
Darvoza: `tools/mocktest/yechim_harfi.py`. Naqshlar TOR bo'lsin —
«diagonal K -> C» zanjir tuguni javob harfi emas.

**R18. Chizmada chizish TARTIBI muhim.** TikZ keyingi buyruqni oldingisi
USTIGA chizadi. `fill=white` bilan himoyalangan yorliq undan KEYIN
chizilgan qalin chiziq ostida baribir yo'qoladi. MS-M-02 №20 da aynan
shunday bo'ldi: oq fon qo'shildi, lekin `\draw[very thick]` yorliqdan
keyin turardi. Yechim — yorliqlarni chiziqdan KEYIN chiqarish.

**R19. Mockka xos yechim matnlari qattiq kodlanmasin.** `build_mock.py`
dagi Y-2 blokining chiqarilishi MS-M-01 ga qattiq yozilgan edi;
MS-M-02 uchun ishga tushirilganda **butunlay boshqa masalaning**
yechimi (uchburchakli prizma) chop etildi. Endi u
`_CFG.Y2_SOLUTION` dan olinadi.

**R20. Savol qayta yozilsa, bazadagi yechim izohi ESKIRADI.** №40 da
shart grafiksiz qayta yozilgach, izoh hamon «Grafikdan f(0)=6 …»
derdi. Ochiq topshiriqlar uchun ham `SOL_FIX` bo'lishi shart.

**R21. Bitta tuzatish — TO'RT artefakt.** Har bir mock to'rt faylda
yashaydi: `.tex`, `.pdf`, `-variant.md`, `-yechim.md` (ustiga rasmlar).
Yetti tekshiruv aylanishining beshtasida asosiy nuqson bir xil bo'ldi:
tuzatish bittasiga tegib, qolganiga tarqalmadi. Sabablari navbat bilan:
markdown quruvchisi JSON «suratdan» o'qirdi va surat eskirgan edi;
PERM ikki faylda nusxalangan edi; `OPT_TEXT` faqat `.tex` quruvchisida
yashardi; rasm quvuri boshqa mockka qattiq bog'langan edi.

Qoida: har qanday tuzatish KONFIGURATSIYA MODULIDA tursin, barcha
quruvchi o'shandan o'qisin, va har tuzatishdan keyin TO'RTALA artefakt
qayta qurilib, `kalit_mosligi.py` + `yechim_harfi.py` + `baza_kaliti.py`
darvozalari yuritilsin.

**R22. Bazaga saqlangan kalit ham tekshirilsin.** `mock_test_items`
ga PERM'GACHA bo'lgan manba kaliti yozilishi mumkin. Baza «haqiqat
manbai» sifatida ishlatilgani uchun bu eng xavfli nuqson: bosilgan
varaqada javob «A», bazada esa «C». MS-F-01 da 4 pozitsiyada aynan
shunday bo'lgan (mock PERM joriy qilinishidan oldin saqlangan).
Darvoza: `tools/mocktest/baza_kaliti.py`.

**R23. Rasm topilmasa, manba skrinshotiga QAYTMANG.** Manba
skrinshotida savol matni ham, A-D variantlari ham ko'rinadi. Ochiq
topshiriqda bu to'g'ri javobni talabaga OCHIQ ko'rsatadi — MS-M-02
ning 39, 41, 42, 43, 45-topshiriqlarida javob rasm ichida turgan edi.
Endi quruvchi rasm yo'q bo'lsa TO'XTAYDI. Chizmalar `.tex` dagi TikZ
manbasidan, FIG_PATCH tuzatishlari bilan renderlanadi — shunda
markdown dagi rasm PDF dagi chizma bilan aynan bir xil bo'ladi
(`render_fig_matematika.py`, `render_fig_fizika.py`).

## 15. Ma'lum cheklovlar

1. **Baza 100% MCQ.** Y-2 va O sun'iy yasaladi (§8, §9) — rasmiy namunadagi
   tabiiy ikki bosqichli ochiq masalalarga to'liq teng emas. Kelajakda rasmiy
   mock testlardan haqiqiy Y-2/O savollari bazaga kiritiladi.
2. **Chizmalar kam.** `oson` bandda rasmli savol: geometriya 36, funksiyalar 21,
   mat. analiz 12. Chizmali pozitsiyalar to'liq qoplanmasligi mumkin.
3. `difficulty_level` qiymatlari bir xil formatda emas — normallashtirish kerak (§5).
4. 2 115 ta matematika savoli `needs_human` holatida — ular tanlanmaydi.

---

## 16. O'zgarishlar

| Sana | O'zgarish |
|---|---|
| 2026-08-26 | Birinchi versiya. Spetsifikatsiya va namuna tahlil qilindi, ball invarianti (100,0 / 10×1,3 / 22×2,2) aniqlandi, baza qamrovi tekshirildi. Qaror: hamma 45 pozitsiya bazadan, standart daraja `sodda`. |
| 2026-08-26 | PDF render qo'shildi (`build_pdf.py`, xelatex) + `check_pdf.py` darvozasi. R13–R15 qoidalari. |
| 2026-08-26 | **MS-M-01 «Poydevor» yig'ildi** (birinchi amaliy ishga tushirish). `exam_slots` matematika uchun seed qilindi. Ekspert sikli 2 aylanish: 1-aylanish 28 OK / 13 tuzatildi / 4 almashtirildi, 2-aylanish 41 OK / 4 tuzatildi / 0 almashtirildi. §14-a «Amaliyotdan chiqqan qattiq qoidalar» (R1–R12) qo'shildi — eng muhimi R2 (qirqilmagan skrinshot ochiq topshiriqda javobni fosh qiladi). `mock_tests` va `mock_test_items` jadvallari yaratildi. |
| 2026-08-27 | **MS-M-02 «Cho'qqi»** (murakkab). `select.py` ga daraja parametri qo'shildi (`select.py <urug'> murakkab`). Ikki xato tuzatildi: O slotlari `used_ids` ga yozilmasdi (43 va 44 bir xil savolni olgan edi) va `valid()` beshta variantli savolni o'tkazib yuborardi (R16). |
| 2026-08-27 | **MS-M-02 «Cho'qqi» TUGADI**. Ekspert sikli **7 aylanish**. Uchta yangi darvoza yozildi: `kalit_mosligi.py` (kalit ostidagi javob MATNI), `yechim_harfi.py` (yechim prozasidagi harf), `baza_kaliti.py` (bazadagi kalit). Uchalasi ham render xatosi BERMAYDIGAN nuqsonlarni ushlaydi. Qoidalar: R21–R23. |
