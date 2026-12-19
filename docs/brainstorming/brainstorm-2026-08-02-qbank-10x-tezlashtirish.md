# Brainstorm: Savol bankasi quvurini 10x tezlashtirish (sifatga tegmasdan)

**Sana**: 2026-08-02
**Turi**: Loyihaga oid
**Oldingi sessiya**: [brainstorm-2026-07-26-savol-bankasi-latex-pipeline.md](brainstorm-2026-07-26-savol-bankasi-latex-pipeline.md)

---

## Mavzu

PDF dan matematika misollarini o'qish → LaTeX ga o'girish → yechish va
tekshirish → taksonomiyaga biriktirish → rasm generatsiya qilish → bazaga
saqlash. Bu quvurni **10 barobar** tezlashtirish, **sifatni umuman
o'zgartirmasdan**.

Boshlang'ich holat: 5048 savol, ~83% `qc_passed`, ~1800 bet qolgan.

---

## O'lchov: vaqt qayerga ketadi

Ikki agentning aniq telemetriyasi (taxmin emas):

| Agent | Savol | Vaqt | Token | s/savol | token/savol |
|---|---|---|---|---|---|
| IDC Geometriya b64–70 | 47 | 11 daq | 110k | 14.2 | 2 350 |
| IDC Geometriya b71–78 | 57 | 28 daq | 174k | 29.7 | 3 058 |

Bosqichlarga bo'linishi:

| Bosqich | Ulush | Hisob |
|---|---|---|
| xelatex render | **~5%** | 57 × 1.5s = 85s / 1690s |
| Agent boshlanish yuki | **~5%** | brif 15KB ≈ 4k token + taksonomiya |
| **Model fikrlashi** | **~90%** | transkripsiya, yechish, tekshirish |

### Birinchi muhim xulosa

`render.py`, `store.py`, rasm generatsiyasi — bularni **nolga tushirsak ham
atigi 10% yutamiz**. 10x ni infratuzilmadan olib bo'lmaydi. Bu sessiyaning
eng qimmatli natijasi: noto'g'ri joyni optimallashtirishdan saqlab qoldi.

### Ikkinchi muhim xulosa

Ikki agent orasidagi **2x tezlik farqi** tasodifiy emas. b71–78 sekinroq
ishladi, chunki qiyin qarorlar ko'p chiqdi (ildiz tanlash, chizma yorliqlarini
aniqlash). Ya'ni **sekinlik aynan sifat ishlab turgan joyda paydo bo'ladi** —
uni qisqartirish sifatni qisqartirish demak.

---

## Ko'rib chiqilgan savollar

- Vaqtning necha foizi renderda, necha foizi model fikrlashida?
- Kenglikni oshirish CPU ga tayanadimi? (8 yadro)
- Bir agentning ishini ikkiga bo'lish mumkinmi — OCR alohida, yechish alohida?
- 14 agent parallel ishlaganda sifat nimadan buziladi?
- Javob kalitini tekshirishni mexanik qilish mumkinmi?

---

## Muhokama qilingan variantlar

### Variant 1: Infratuzilmani optimallashtirish — RAD ETILDI

**Tavsif**: xelatex ni partiyalab chaqirish (5 savolni bitta PDF ga), rasm
kesishni tezlashtirish.

**Foyda**: mexanik, sifatga umuman ta'sir qilmaydi.
**Zarar**: **shift 5% bilan cheklangan**. O'lchov shuni ko'rsatdi.

**Qaror**: hozir qilinmaydi. Kenglik 14 ga chiqqanda CPU zaxirasini himoya
qilish uchun keyinroq foydali bo'lishi mumkin (sug'urta sifatida, tezlik
uchun emas).

### Variant 2: OCR va yechishni ajratish — RAD ETILDI

**Tavsif**: arzon agent rasmni LaTeX ga o'giradi, keyingisi yechadi. ~2x.

**Foyda**: yagona haqiqiy 10x yo'li.
**Zarar**: **sifatni buzadi** — foydalanuvchining asosiy sharti.

Shu sessiyaning o'zidan dalillar:
- **#60** — kosinuslar teoremasi ikkita ildiz berdi, agent $DC=48$ ni
  **chizmaga qarab** rad etdi ($B$ nuqta chiziqqa tushib qolardi)
- **#43** — 30° yoyi qaysi burchakka tegishli ekanini javobning butun
  chiqishi hal qildi
- **#3** — zoomdan keyin yoy boshqa burchakka tegishli ekani ma'lum bo'ldi

Bularning hammasi **yechayotgan agent rasmga qarab turgani uchun** topildi.
Transkripsiya tugagach bu ma'lumot yo'qoladi: transkripsiyachi qaysi
noaniqlik muhimligini bilmaydi, chunki u yechmaydi.

### Variant 3: Kenglik + pull-model — TANLANDI

**Tavsif**: agentlar ishni o'zlari oladi (`claim`), men dispetcherlikdan
chiqaman, kenglik 4 → 14.

**Foyda**: sifat mexanizmiga umuman tegilmaydi — har agent ayni ishni ayni
tarzda qiladi, faqat ko'proq agent va bo'sh vaqtsiz.

**Zarar**: usul tanlash izchilligi buziladi (quyida).

**Matematika**:

| Manba | Koeffitsiyent |
|---|---|
| Kenglik 4 → 14 | 3.5x |
| Dispetcher bo'shligini yo'qotish | 1.5x |
| Boshlanish yukini amortizatsiya | 1.15x |
| Kalit qidirishni olib tashlash | 1.1x |
| **Jami** | **≈ 6.6x** |

CPU to'siq emas: render 5% duty-cycle, 14 × 0.05 = 0.7 yadro (8 tadan).

---

## Xulosalar

### 10x emas, ~7x — va buni halol aytish kerak

Sifat shartini buzmasdan **7x realistik**. Qolgan farqni yopishning yagona
yo'li OCR/yechish ajratmasi va u shartni buzadi. Foydalanuvchi 7x variantini
ongli ravishda tanladi.

Bitta noaniqlik qoldi: hozirgi **haqiqiy** kenglik 4 mi yoki 2 mi — aniq
o'lchanmagan. Agar 2 bo'lsa, 10x avtomatik chiqadi.

### Kalit tekshiruvini mexanik qilish — tezroq VA ishonchliroq

Hozir agent kalit betini o'zi qidiradi, o'zi solishtiradi va "solishtirdim"
deb aytadi. Bu ishonchga asoslangan.

Yangi sxema: kalitlar `qbank_answer_keys` jadvaliga oldindan yuklanadi,
solishtirish `claim.py keys audit` bilan **retrospektiv** va **mexanik**
bajariladi — bazadagi ikki qiymat taqqoslanadi, agentning so'zi emas.

Agent-vaqtidagi tekshiruvdan kuchliroq, chunki **allaqachon saqlangan 5048
savolni ham** qamrab oladi.

### Yangi tur kamchilik topildi: QOPLANISH

Shu paytgacha faqat **yetishmayotgan** usullar qayd etilgan. `precedent`
buyrug'i ishga tushirilishi bilan teskari muammo chiqdi.

Taksonomiyada (t170–t266, 2140 usul) **aynan bir xil nomli 31 guruh** usul
bor, shundan **7 tasi ayni mavzu ichida** takrorlangan. Va saqlangan savollar
ular orasida bo'linib ketgan:

| Usul juftligi | Savollar taqsimoti |
|---|---|
| `526`/`557` (ikkalasi ham t186!) | 4 / 6 |
| `197`(t175) / `495`(t185) | 4 / 4 |
| `653`(t190) / `725`(t194) | 11 / 1 |
| `1486`(t234) / `1562`(t237) | 13 / 0 |
| `1512`(t235) / `1211`(t219) | 27 / 1 |

**Bo'shliqdan boshqacha xavf.** Bo'shliq ko'rinadi — savol joylashmaydi va
agent buni aytadi. Qoplanish **jimgina** buziladi: ikkala usul ham to'g'ri,
agent istalganini tanlaydi. Bir agentda sezilmasdi, **14 agentda muntazam
bo'ladi**.

Bu kamchilik faqat tezlashtirish uchun qurilgan asbob tufayli ko'rindi.

---

## Bajarilgan ishlar

- [x] `tools/qbank/claim.py` — yangi modul (`store.py` ga tegilmadi, jonli
      agent ishlab turgani uchun)
- [x] `claim` — atomik, **uzluksiz** bet bloki, 90 daqiqalik ijara
- [x] Ijara muddati o'tsa bet o'z-o'zidan bo'shaydi — agent yiqilsa betlari
      jimgina yo'qolmaydi (avval bunday himoya yo'q edi)
- [x] `precedent` — o'xshash savolda qaysi usul ishlatilgani
- [x] `keys load` / `keys audit` — mexanik javob solishtirish
- [x] Sxema o'z-o'zini migratsiya qiladi; `status` ustuniga tegilmagan,
      shuning uchun eski kod va jonli agentlar buzilmaydi
- [x] Sinovdan o'tkazildi: `claim` → `leases` → `drop` ishlaydi
- [x] Jonli agentning oralig'i (b89–97) ijaraga qo'yildi
- [x] `AGENT-BRIEF.md` — `claim` bo'limi va majburiy `precedent` qoidasi
- [x] `REPORT-gaps.md` — qoplanish kamchiligi qayd etildi

## Sessiyadan keyin qo'shilgan (ayni suhbatda)

Foydalanuvchi so'rovi: «har bir savol qaysi kitob qaysi betdan olinganligi
yozilsin» + «raqami, sonlari, matni bir xil dublikatni kiritma, lekin
tekshirilgan ro'yxatiga kitob nomi va sahifasini yozib ket».

- [x] Manba yozuvi tasdiqlandi: **5074 savolning hammasida** `source_book`,
      `source_page`, `source_number`, `source_ref` bor — bo'sh yozuv nolta
- [x] **`source_page_book`** ustuni — bo'lingan kitoblar uchun. IDC 3 da
      fayl nomidagi oraliq («102–205» = 104 bet) haqiqiy bet soniga (100)
      **mos kelmaydi**, ya'ni siljishni hisoblab bo'lmaydi; agent skandagi
      chop etilgan raqamni o'qiydi
- [x] **Takror savolni saqlashdan OLDIN ushlash** — `dedup_key` ustuni +
      indeks, `find_duplicate()`; render ham qilinmaydi
- [x] **`qbank_skipped_duplicates`** — «tekshirilgan» ro'yxati: kitob, bet,
      savol raqami, havolasi va qaysi savolning takrori ekani
- [x] Idempotentlik saqlandi: savol **o'zini** takror sanamaydi, aks holda
      partiyani qayta ishga tushirish ishni o'chirib yuborardi
- [x] Ledgerdagi yagona nomuvofiqlik topildi (26-iyuldan `in_progress` da
      osilgan bet) — `claim` uni o'z-o'zidan qayta tarqatadi

### Yangi kalit darrov bitta takrorni ushladi

`(2^98+1)/(2^49+2^25+1)` masalasi ikki mock testda bir xil, javobi ham bir
xil. **`dedup.py` buni ko'ra olmasdi** — u kitob *ichida* qidiradi, yangi
kalit esa kitoblararo. Ikki agent unga `430` va `473` deb har xil usul
qo'ygan — qoplanish muammosining yana bir dalili.

## Keyingi qadamlar

- [ ] Kalitlarni yuklash uchun arzon agentlar (har kitobga bitta, faqat kalit
      betlarini o'qiydi) → keyin `keys audit` bilan 5048 savolni tekshirish
- [ ] Qoplanish ro'yxatini taksonomiya egasiga ko'rsatish; bazadagi savollarni
      bitta usulga birlashtirish (qaytariladigan amal)
- [ ] Kenglikni 14 ga chiqarish va **haqiqiy tezlikni o'lchash** — 7x
      taxmini tasdiqlanadimi
- [ ] `store.py save` ga kalit tekshiruvini ulash (jonli agent bo'lmaganda)
- [ ] **`dedup.py` ni global kalitga o'tkazish** — hozir u faqat kitob
      ichidagi takrorni topadi, `dedup_key` esa kitoblararo ishlaydi

---

## Ochiq savol (foydalanuvchi qarori kerak)

**Mock 24-may 2-smena #29** — tomoni $2\sqrt3$ va ichki radiusi $2$ bo'lgan
muntazam ko'pburchak **mavjud emas**. Ikki xil o'qish ikki xil javob beradi,
ikkalasi ham variantlar orasida. Hozir javob A, `qc_answer: fail`.
