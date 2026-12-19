# Brainstorm: Fizika — mavzular bazasi va qo'llanmalar

**Sana**: 2026-08-11
**Turi**: Loyihaga oid
**Etalon**: [brainstorm-2026-08-11-matematika-qollanma.md](brainstorm-2026-08-11-matematika-qollanma.md)

---

## Mavzu

Matematikadagi kabi fizika bo'yicha mavzulashtirilgan nazariy qo'llanma +
misollar + to'liq yechim tayyorlash. Matematikadan farqi: **fizikada
klassifikatsiyalangan savollar bazasi yo'q** — faqat PDF manbalar bor.

---

## Kontekst — hozirgi holat

### Matematika pipeline (etalon)

| Qatlam | Baza joyi | 173-mavzu misolida |
|---|---|---|
| Bo'lim | `topics.section`, `topics.section_no` | I. Sonlar nazariyasi |
| Mavzu | `topics` (97 ta, subject_id=1) | id 173 |
| Qism mavzu | `subtopics` (230 ta) | 3 ta |
| Usul (misol turi) | `method_types` (2140 ta) | 27 ta |
| Misollar | `question_bank_v2` (20 660, klassifikatsiyalangan) | 54 ta |
| Qoidalar | `materials/qoidalar/topic-N.tex` | 25 qoida, 3 qism |
| Qo'shimcha misol | `materials/qoshimcha/topic-N.json` | bazada yetmagan turlar uchun |
| Generator | `tools/materials/qollanma.py <topic_id>` | qo'llanma.tex/pdf + yechim.tex/pdf |
| Hisobot | `manbalar.md` (har misol qayerdan) + `tekshiruv.md` (sifat auditi) | — |

Chiqish: `oquv_materiallari/matematika/<NN>-mavzu_<slug>/`

### Fizika manbalari

**Excel** — `mavzularboyicha/fizika/Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx`
Struktura matematikanikiga 1:1 mos (3 varaq: Mavzular / Misol turlari / Savol o'rni xaritasi).

- 5 bo'lim → 22 mavzu → 134 qism mavzu → **1692 usul**
- Har usulda: kanonik shablon, namunaviy ishlangan misol, qiyinlik (1..5/5), chastota + savol o'rni
- Savol o'rni xaritasi: 45 ta mock savol pozitsiyasi → mavzu ID lari

| Bo'lim | Mavzu | Qism mavzu |
|---|---|---|
| I. Mexanika | 5 | 47 |
| II. Molekulyar fizika va termodinamika | 5 | 30 |
| III. Elektr va magnetizm | 6 | 34 |
| IV. Optika | 2 | 11 |
| V. Kvant, atom va yadro fizikasi | 4 | 12 |

**PDF manbalar** (`mavzularboyicha/fizika/`):
- `Fizika yillar bazalari/` — DTM 2004-2021 bazalari, kalitlar (9 fayl)
- `Ruziyev Akram .../Fizika Mock testlar/` — Milliy sertifikat mock 1-22 (j.b.)
- `Ruziyev Akram .../Fizika kitoblar/` — Usmonov to'plamlari, Innova 2023, Milliy sertifikat 2026 (13 fayl)
- `Ruziyev Akram .../Fizika testlar/` — bo'limlar va mavzular bo'yicha testlar
- `Elektr Magn optika Xorazm Nazariya.pdf`, `Mexanika va molekular (2).pdf` — nazariya

**Klassifikatsiyalangan savollar: 0 ta.**

---

## Asosiy farq — hajm

Matematikada bir mavzu ≈ 2,4 qism mavzu / 22 usul → 765 satrlik qo'llanma, 54 misol.
Fizikada bir mavzu ≈ **6 qism mavzu / 77 usul** → 150+ misol, 2500+ satr.

Qism mavzu darajasida esa hajm barqaror: usul soni **min 10, max 17, mediana 13**.

---

## O'rganilgan savollar

- Baza "topic" qatlami Excel'ning qaysi darajasiga mos kelsin?
- Savollar bazasi yo'qligida misollar qayerdan olinadi?
- Fizikaga xos kelishuvlar (`g`, o'lchov birligi, konstantalar, sifat savollar)?
- Birinchi natija qanday hajmda bo'lsin?

---

## Muhokama qilingan variantlar

### 1. Baza darajasi

| Variant | Natija | Kamchilik |
|---|---|---|
| Qism mavzu → topic | 134 topic, ~12 usul | Excel ID lari va subtopic qatlami sun'iy yasaladi |
| **Mavzu → topic (TANLANDI)** | 22 topic, qism mavzu → subtopic | Qo'llanma katta → **qismlarga bo'linadi** |
| Aralash guruhlash | ~70 topic, 20-25 usul | Excel bilan 1:1 mos emas, qo'lda guruhlash |

### 2. Misol manbai

| Variant | Natija | Kamchilik |
|---|---|---|
| **Avval 1-mavzu qo'lda, keyin pipeline (TANLANDI)** | Format tez tasdiqlanadi | Har mavzu qo'lda — sekin, pipeline baribir kerak |
| Avval to'liq pipeline | Keyin hamma mavzu tez | Uzoq tayyorgarlik, format tasdiqlanmagan holda infra |
| Faqat muallif misollari | Eng tez | Real imtihon savollari yo'q — ishonch past |

### 3. Birinchi natija hajmi

Tanlandi: **1 qism mavzu to'liq** — "Mexanik harakat. Sanoq sistemasi. Ko'chish, yo'l va traektoriya"
(**14 usul → 28 misol**). Matematikadagi 4-mavzu (27 usul / 54 misol) ning yarmi.

---

## Qarorlar

1. **Baza darajasi**: Excel "Mavzu" → `topics` (22 ta), "Qism mavzu" → `subtopics` (134),
   "Usul nomi" → `method_types` (1692), "Bo'lim" → `topics.section` + `section_no` (I..V → 1..5).
2. **Yangi subject**: `subjects` ga `physics` qatori (id 4). Sxema o'zgarishi shart emas —
   `question_bank_v2.topic_id` subject'dan mustaqil.
3. **Misollar**: 1-qism mavzu misollari Usmonov kinematika to'plami + mock testlardan
   qo'lda tanlanadi va `question_bank_v2` ga to'liq metama'lumot bilan yoziladi
   (`tools/materials/andoza/topic173-bazaga-qosh.py` uslubida). Format tasdiqlangach —
   PDF→baza pipeline (`tools/qbank`) fizikaga moslanadi.
4. **Fizika kelishuvlari**:
   - `g = 10 m/s²` (mock uslubi) — agar manbada boshqacha bo'lsa, o'sha misolda alohida ko'rsatiladi
   - **O'lchov birligi hamma joyda majburiy emas** — yakuniy javob va variantlarda yoziladi,
     oraliq qadamlarda esa odatdagi fizika yozuvi bo'yicha (ortiqcha takrorlanmaydi)
   - Konstantalar jadvali va sifat (raqamsiz) savollar — **hozircha yo'q**, keyingi bosqichda ko'riladi
5. **Qo'llanma bo'linishi**: bitta mavzu qo'llanmasi qism mavzu bo'yicha alohida fayllarga
   chiqadi (`qollanma.py` ga `--qism <subtopic_id>` argumenti qo'shiladi).
6. **Chiqish yo'li**: `oquv_materiallari/fizika/<NN>-mavzu_<slug>/` —
   `qollanma.py` dagi qattiq yozilgan `CHIQISH` subject bo'yicha ajratiladi.

---

## Ochiq masalalar (keyinroq hal qilinadi)

- **Rasm/grafik**: kinematika grafiklari (x-t, v-t, a-t), vektor sxemalari, keyinroq elektr
  sxemalari (`circuitikz`). Matematikada `materials/tikz/asosiy.tex` bor — fizikaga
  alohida TikZ kutubxonasi kerak bo'ladi.
- **Matematik prerequisite**: fizika 1-mavzuda Pifagor teoremasi, aylana uzunligi kerak.
  Matematika mavzulari bilan bog'lanish qoidasi aniqlanmagan.
- **Muhim raqamlar (significant digits)** va yaxlitlash qoidasi kelishilmagan.
- **Ochiq savollar** (mock 36-savol) — test formatidan farqli, alohida ko'rinish kerakmi?
- **Bot/webapp UI**: yangi subject qo'shilishi fan tanlash interfeysiga ta'sir qiladi.

---

## Keyingi qadamlar

- [ ] Excel → baza import skripti (`tools/materials/fizika_import.py`): subject + 22 topic + 134 subtopic + 1692 method_type
- [ ] `qollanma.py` ga `--qism` argumenti va subject bo'yicha chiqish yo'li
- [ ] `materials/qoidalar/topic-<fizika1>.tex` — 1-qism mavzu nazariyasi (Usmonov + maktab darsligi asosida, manba ko'rsatilgan holda)
- [ ] 14 usul × 2 misol = 28 misol tanlash/yozish → `question_bank_v2` ga to'liq metama'lumot bilan
- [ ] `qollanma.pdf` + `yechim.pdf` generatsiya
- [ ] `manbalar.md` + `tekshiruv.md` (sifat auditi — matematikadagi 7 mezon bo'yicha)

---

## Bog'liq resurslar

- [tools/materials/qollanma.py](../../tools/materials/qollanma.py) — generator
- [tools/materials/andoza/topic173-bazaga-qosh.py](../../tools/materials/andoza/topic173-bazaga-qosh.py) — bazaga misol yozish andozasi
- [oquv_materiallari/matematika/04-mavzu_bolinuvchanlik-boluvchilar-soni-va/](../../oquv_materiallari/matematika/04-mavzu_bolinuvchanlik-boluvchilar-soni-va/) — etalon natija
- [materials/qoidalar/topic-173.tex](../../materials/qoidalar/topic-173.tex) — qoidalar andozasi
