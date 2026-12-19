# Brainstorm — Tarix: yangi darsliklardan savol bankasi

**Sana:** 2026-08-26
**Turi:** loyiha
**Manba papka:** `mavzularboyicha/tarix/yangikitob/` (11 PDF, ~1888 bet)
**Taksonomiya:** `Tarix_Milliy_Sertifikat_RASMIY_mavzular_savol_turlari.xlsx`

---

## 1. Boshlang'ich holat (o'lchangan)

| Ko'rsatkich | Qiymat |
|---|---|
| Taksonomiya bazada | 51 mavzu / 426 qism mavzu / 4938 usul turi |
| Tarix banki (`question_bank_v2`, subject_id=5) | **88 savol** (75 qc_passed, 13 needs_human) |
| Qamrangan usul | 82 / 4938 = **1.7 %** |
| Qamrangan qism mavzu | 70 / 426 = **16 %** |
| Mavjud manbalar | `Tarix-namuna.pdf` (45), `TMS.19-MART.pdf` (43) |
| Rasmli savol | 2 ta (`figure_kind='cropped'`) |

`tools/qbank/subject.py` da darsliklar hozir **savol manbai emas** — faqat
fakt tasdiqlash uchun (`DARSLIKLAR` lug'ati). Bu ish shuni o'zgartiradi.

## 2. Manba tahlili — `yangikitob/`

| Kitob | Bet | Matn qatlami | Savol bloki |
|---|---|---|---|
| 6-sinf Qadimgi dunyo | 192 | bor | 43 |
| 7-sinf Jahon tarixi 2022 | 152 | bor | 22 |
| 7-sinf O'zbekiston tarixi 2022 | 192 | bor | 26 |
| 8-Jahon tarixi 2024 | 160 | bor | 25 |
| 8 uzb 2023 | 192 | bor | ~5 (boshqa tuzilma) |
| 9-O'zbekiston tarixi 2024 | 192 | bor | ~5 (boshqa tuzilma) |
| 9-sinf Jahon tarixi 2024 | 180 | bor | 31 + 16 topshiriq + 12 «sinang» |
| 10-Jahon tarixi 2022 | 180 | bor | 31 + 31 faollashtiruvchi |
| 10-O'zbekiston tarixi 2022 | 192 | bor | ~2 (boshqa tuzilma) |
| **11-sinf O'zbekiston tarixi** | 128 | **YO'Q — skan** | vision kerak |
| **11-sinf Jahon tarixi** | 128 | **YO'Q — skan** | vision kerak |

Rasm zichligi: bet boshiga 1.2–8.8 ta (xarita, portret, sxema, jadval).

## 3. Aniqlangan zidliklar va ularning yechimi

### Z-1. «Faqat mavjud savollar» vs «har usulga 2–3 savol (~12 000)»
Darsliklarda jami ~1200–1800 mavjud savol bor. 12 000 chiqmaydi.
**Qaror:** *«Yangi kitobdagi barchasini ol»* — hajm maqsad emas, **to'liqlik**
maqsad. 11 kitobdagi HAR savol olinadi, soni qancha chiqsa shuncha.

### Z-2. Darslik savollari ochiq, bot esa faqat MCQ chiqaradi
`tools/qbank/bank_to_bot.py:267` — `WHERE COALESCE(answer_kind,'mcq')='mcq'`.
Bankdagi 1111 ta fizika `ochiq` savoli shu sabab botda hech qachon
ko'rinmagan. Darslik savollari borligicha olinsa, xuddi shu taqdir.
**Qaror:** har ochiq savol MCQ ga aylantiriladi. To'g'ri javob ham,
3 ta chalg'ituvchi ham **shu darslik matnidan** olinadi (o'ylab
topilmaydi). Asl ochiq matn `source_ref` da saqlanadi.

### Z-3. Darslik savoli usul turiga sof tushmaydi
«Nima uchun tosh davri deb atashadi?» — 20 rasmiy usuldan birortasiga
to'liq mos emas. **Qaror:** `tools/qbank/tarix_usul.py` mantiqi ishlatiladi
(qism mavzu + savol turi alohida aniqlanadi), `classify_reason` majburiy.
Mos usul topilmasa — `needs_human`, taksonomiyaga tiqishtirilmaydi
(`docs/TARIX-TAKSONOMIYADAN-TASHQARI.md` qoidasi).

## 4. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Savol manbai | Darslikdagi **mavjud** savollar, barchasi |
| Hajm | Kitoblar berganicha (~1500–2000 kutilyapti) |
| 11-sinf skanlar | **Vision bilan o'qiladi** — o'tkazib yuborilmaydi |
| Rasm | Rasm bor joyda **imkon qadar rasmli savol**; savol rasmga tayansa `figure_kind='cropped'`, bet kesib olinadi |
| Ochiq savol | **MCQ ga aylantiriladi**, botga chiqadi |
| Sifat nazorati | **Yangi imlo darvozasi + mavjud 21 darvoza** |
| Tartib | **Avval darvozalar, keyin ma'lumot** |

## 5. Sifat nazorati — darvozalar

### Yangi: imlo darvozasi (`_gate_imlo`)
- `o'`/`o‘`/`oʻ` va `g'`/`g‘`/`gʻ` aralashuvi — bitta shaklga keltiriladi
- tutuq belgisi `'` vs `’` vs `ʼ` (`ma'naviy` / `ma’naviy`)
- OCR chiqindisi: `­` yumshoq defis, `\ufffd`, ikkilangan bo'shliq
- noto'g'ri bo'g'in ko'chirish qoldig'i (`mustahkam­lash` → `mustahkamlash`)
- lotin/kirill aralash so'z (`Nil vodiysi` ichida kirill `о`)

### Mavjud darvozalardan tarixga taalluqlilari
`gates.py` dagi 21 darvoza + `bot_darvoza.py` (bank↔bot bo'shlig'i) +
`_gate_rasm_yagona` (bir rasm — bir savol).

### Ko'rlik nuqtalari (`sifat-nazorati-korlik-nuqtalari` xotirasi)
Eng xavflisi — **render xatosi bermaydigan** nuqson: `%` qochirilmagan,
muallif imzosi (`@edurtm_uz`, `Respublika ta'lim markazi` — 6-sinfda
har betda bor!), keyingi bo'lim sarlavhasi variant ichida, chizmaga
tayanib chizmasi yo'q savol. Har biri uchun darvoza kerak.

## 6. Taklif qilinayotgan bosqichlar

1. **Darvozalar** — `_gate_imlo` + darslik imzosini kesish darvozasi;
   `subject.py` da darsliklarni savol manbai qilish
2. **Ajratish (matnli 9 kitob)** — savol bloklarini topish, savollarni
   bittalab ajratish, `source_book` + `source_page_book` bilan
3. **Ajratish (skan 2 kitob)** — bet → 200 DPI PNG → vision → savol
4. **MCQ ga aylantirish** — darslik matnidan javob + 3 chalg'ituvchi
5. **Biriktirish** — qism mavzu + usul turi, `classify_reason` bilan
6. **Rasm** — savol rasmga tayansa bet kesiladi, 1080 px JPEG
7. **Render + QC** — `latex_body` → xelatex → JPEG, uch qatlamli QC
8. **Botga ko'chirish** — `bank_to_bot.py`, `bot_darvoza.py` bilan tekshirish

## 7. Ochiq xavflar

- **8 uzb, 9-O'zb, 10-O'zb** kitoblarida savol bloki tuzilmasi boshqacha —
  ajratish naqshi ular uchun alohida sozlanishi kerak, aks holda
  «savol yo'q» deb noto'g'ri xulosa chiqadi
- **Skan kitoblardan** ajratilgan matnni manba beti bilan solishtirish shart
  (`qc_visual`), OCR xatosi imlo darvozasidan o'tib ketishi mumkin
- **Matematika muzlatilgan** — hech bir o'zgarish `subject_id=1` ga
  tegmasligi kerak (`qoidalar-uch-qatlam` xotirasi). Har o'zgarishdan
  keyin matematika renderining nazorat summasi tekshirilsin

---

## 8. Pilot — 6-sinf (2026-08-26, o'lchangan)

### Ikki ajratish usuli solishtirildi

| Nuqson sinfi | Matn asosida (`get_text()`) | **Blok asosida (`get_text("dict")`)** |
|---|---|---|
| Ifloslangan (rasm izohi/bet raqami yopishgan) | 39 (21 %) | **11 (6 %)** — qolgani soxta signal |
| Bo'g'in ko'chirish qoldig'i | 6 (3 %) | **1 (1 %)** |
| MCQ ga aylanmaydigan ijodiy topshiriq | 31 (17 %) | 26 (14 %) |
| Ko'p bo'lakli savol | 16 (9 %) | 13 (7 %) |
| **Toza** | 112 (61 %) | **137 (75 %)** |

**Xulosa:** ajratish `get_text("dict")` bilan, blok tuzilmasiga tayanib
qilinadi. 6-sinf darsligida savol bloki har doim `Akrobat-ExtraBold 16.8 pt`
sarlavhadan keyingi, **shu `x0` dagi 14.7 pt bloklar**. Rasm izohlari
12.6 pt, yon qutilar (`ESLAB QOLING!`, `Graffiti1C`) alohida blok —
o'zi tushib qoladi. `@edurtm_uz` (Arial 25.9) va «Respublika ta'lim
markazi» (ArialMT 10.9) ham shu tarzda chetlanadi — alohida darvoza
shart emas, lekin ehtiyot uchun qoldiriladi.

### 6-sinf hosili
- **183 savol**, 43 betdan
- ~26 tasi (14 %) ijodiy topshiriq — «hikoya tuzing», «tasavvur qiling»,
  «sayohat qiling» — **MCQ ga aylanmaydi**, karantinga
- ~157 tasi ishlatishga yaroqli
- Rasmga tayangan savol topildi: «Xaritadan Hindistonni toping…» —
  `figure_kind='cropped'` nomzodi

### Bundan chiqadigan taxmin (11 kitob)
183 × 43 blok nisbatida, matnli 9 kitobda ~250 blok → **~1000–1200 savol**,
ijodiylar chiqarilgach **~850–1000 ishlatishga yaroqli**. Skan 11-sinf
ikkitasi vision bilan qo'shiladi.

### Yangi darvoza talabi: `_gate_ijodiy`
«hikoya tuz», «tasavvur qil», «insho», «rasm chiz», «loyiha»,
«fikringizni bildir» kabi topshiriqlar MCQ ga aylantirilmaydi —
`needs_human_reason='ijodiy_topshiriq'` bilan karantinga. Aks holda
model o'zidan javob to'qiydi va bu **render xatosi bermaydi** —
aynan `sifat-nazorati-korlik-nuqtalari` xotirasidagi xavfli sinf.

---

## 9. Bajarilgan ish (2026-08-26)

### 9.1 Imlo qatlami — `tools/qbank/tarix_latex.py`
O'lchov: `yangikitob/` da **U+02BB 3668**, **U+02BC 526**, **yumshoq
defis 8959** marta uchraydi. Uchalasi ham normallashtirilmagan edi va
Latin Modern shriftida yo'q — xelatex ularni **jimgina tashlab ketadi**.
Natijada rasmda `ozbek`, `mano`, `mustahkam-lash` chiqardi, render esa
xatosiz tugardi.

Uch o'zgarish:
- `HARF_ICHIDA` ga `\u02bb` va `\u02bc` qo'shildi
- `_apostroflar()` so'z chetidagi shu belgilarni ham, yumshoq defisni ham tozalaydi
- `SHUBHALI` ga `yumshoq_defis` tekshiruvi qo'shildi

### 9.2 Ikki yangi darvoza — `tools/qbank/gates.py`
| Darvoza | Nima qiladi |
|---|---|
| `_gate_imlo` | `subject_id=5` da xom apostrof / yumshoq defis / kirill harfi `qc_passed` bo'lib o'tmasin |
| `_gate_ijodiy` | Ijodiy topshiriq MCQ bo'lib bankka kirmasin |

Ikkalasi ham **faqat tarixga** filtrlangan (`subject_id = 5`) —
matematika korpusi muzlatilgan (`qoidalar-uch-qatlam`).

### 9.3 Ajratuvchi — `tools/qbank/tarix_darslik.py` (yangi)
Ikki strategiya, chunki savol bloki har kitobda boshqacha nomlangan:
1. **Rubrika sarlavhasi** — 9 xil nom o'lchov bilan topildi
   (`SAVOL VA TOPSHIRIQLAR`, `IJODIY FAOLIYAT`, `MULOHAZA UCHUN`, …)
2. **Sarlavhasiz** — `1. 2. 3.` ketma-ketligi + savol belgisi.
   8-uzb va 9-O'zbekiston darsliklarida sarlavha umuman yo'q.

**Topilgan xato va tuzatilishi.** Birinchi urinishda 7-Jahon **0**,
8-Jahon **4** savol berdi (aslida 22 va 25 blok bor). Sabab: PyMuPDF
bloklarni sukut bo'yicha **o'qish tartibida qaytarmaydi**, va sarlavha
markazlangan (`x0=144.6`) bo'lsa-da savollar chap chetdan (`x0=74.1`)
boshlanadi — `abs(dx) > 12` sharti ularni kesib tashlagan. Tuzatildi:
`get_text("dict", sort=True)` + `x0` ga tayanmaydigan, mazmuniy
to'xtash sharti (keyingi rubrika sarlavhasi).

### 9.4 Sinovlar — `tests/qbank/test_tarix_darslik.py` (yangi, 31 ta)
Har darvoza **ikki tomonlama** sinaladi: nuqsonni ushlaydimi VA toza
savolda jim turadimi. Faqat birinchisi tekshirilsa, hamma narsani rad
etadigan darvoza ham «ishlayapti» ko'rinadi.

Qamrov: apostrof normallashtirish (6), darvozadan o'tmaslik (2), yolg'on
signal yo'qligi (1), bo'g'in ko'chirish (3), axlat kesish (5), ijodiy
topshiriqni tanish (9), darvozalar bazada (5) — shu jumladan
`test_imlo_darvozasi_matematikaga_tegmaydi`.

---

## 10. Topilgan va tuzatilgan xatolar (to'liq ro'yxat)

### Tarix qatlamida (bu ish keltirib chiqargan)

| # | Xato | Sabab | Chora |
|---|---|---|---|
| X-1 | `ʻ` 3668 + `ʼ` 526 ta belgi normallashtirilmagan | `HARF_ICHIDA` ro'yxatida yo'q edi | `tarix_latex.py` kengaytirildi + `_gate_imlo` |
| X-2 | Yumshoq defis 8959 ta | Hech qayerda tozalanmasdi | `_apostroflar()` da olib tashlanadi |
| X-3 | 7-Jahon **0**, 8-Jahon **4** savol | PyMuPDF bloklari o'qish tartibida emas; sarlavha markazlangan, savol chap chetda | `sort=True` + ustunni raqamli blokdan aniqlash |
| X-4 | Savol oxiriga rasm izohi yopishardi (7-O'zb da 16%) | `x0` sharti butunlay olib tashlangandi | Ustun **birinchi raqamli blok** bilan belgilanadi → 16 % dan **4 %** ga tushdi |
| X-5 | Ijodiy topshiriq MCQ bo'lib o'tishi mumkin | Darvoza yo'q edi | `_gate_ijodiy` |

### Avvaldan turgan (bu ish topdi, sababi boshqa)

| # | Xato | Aniqlangani |
|---|---|---|
| X-6 | **60 qator hech qachon render qilinmagan** — `image_path` va `classify_level` ikkalasi NULL, aynan bir xil 60 qator | Ular `store.save_question()` ni chetlab o'tib bazaga yozilgan. 41 matematika, 17 fizika, 2 fansiz. 2026-08-22 dagi N-3 nuqsonining takrori |
| X-7 | Bu qatorlarning standart slug'i `<pdf>_p0_x` — **hammasiga bir xil fayl nomi** | 2026-08-22 dagi N-2 (96 rasmni 192 savol bo'lishgan) nuqsonining takrori. Migratsiyada slug `muallif_id<id>` qilindi |
| X-8 | 62 savol bankda `qc_passed`, lekin **botga ko'chirilmagan** | 22 va 25-avgustda qo'shilgan qatorlar. Matematika etaloni: 20 786 → 20 827 |
| X-9 | `id=41743` — «Chizmada ko'rsatilgan to'lqin…», **chizmasi yo'q** | Muallif Excel shablonidan yozgan, kesib olinadigan manba beti yo'q → karantin yagona to'g'ri yo'l |

### Ochiq qaror: matematika etaloni
X-8 tuzatilgach `matematika-etalon.json` dagi `yetkazilgan_soni` va
`yetkazilgan_sha` o'zgaradi — korpus haqiqatan 43 qatorga o'sgan.
Etalonni qayta o'lchash qo'riqchining ma'nosini yo'qotmasligi uchun
**jimgina qilinmaydi**: o'sish ataylab ekani tasdiqlangach yoziladi.

---

## 11. Yana ikki xato (X-10, X-11) — hisobot va darvoza ziddiyati

### X-10. `bank_to_bot` 157 savolni sababsiz tashlardi
Hisobot «ko'chirishga tayyor: 236, qo'shildi: 79» der va qolgan 157
qayerga ketgani **aytilmasdi**. Sabab: `hisob["chizmaga_tayanadi"]`
sanalardi, lekin chop etiladigan ro'yxatda yo'q edi. Tashlash o'zi
to'g'ri (savol matnida rasmga murojaat bor, bot esa rasm ko'rsatmaydi),
ammo jimgina bo'lgani hisobotni ishonchsiz qilardi.
**Chora:** sabab ro'yxatga qo'shildi.

### X-11. `bot_darvoza` va `bank_to_bot` bir-biriga zid edi
Darvoza «157 fizika + 1 tarix savoli botga chiqishi kerak, lekin
chiqmagan» deb ogohlantirardi va `python tools/qbank/bank_to_bot.py --yoz`
buyrug'ini taklif qilardi. Buyruq bajarilsa — hech narsa o'zgarmasdi,
chunki ko'chiruvchi ularni to'g'ri rad etadi. Darvoza abadiy shikoyat
qilaverardi.

Sabab: `bot_darvoza.SABABLAR` da faqat `figure_kind` bo'yicha shart bor
edi; `bank_to_bot` esa savolning O'Z MATNIDA rasmga murojaat qidiradi
(`CHIZMAGA_TAYANADI`) — bu shart darvozada aks etmagan.
**Chora:** `matnda_chizma` sababi qo'shildi (matematika 1, 3 chetda —
`bank_to_bot` dagidek). Natija: **«Bankdagi barcha tayyor savollar
botda»**, bo'shliq nol.

## 12. Ish natijasi — darvozalar

Boshida: 24 darvozadan **4 tasi buzuq**.
Oxirida: **hammasi toza**, bank↔bot bo'shlig'i **nol**.

| Bosqich | Matematika botda | Fizika botda | Tarix botda |
|---|---|---|---|
| Boshida | 18 711 | 11 761 | 54 |
| Oxirida | 18 773 | 11 840 | 54 |

## 13. Ochiq masalalar

1. **`9-sinf jahon tarixi 2024.pdf` — 2122 s (35 daqiqa).** Buzuq
   o'rnatilgan shrift. Chora: `tools/qbank/tarix_darslik_ajrat.py` da
   kitob bo'yicha kesh (kalit: PDF hajmi+vaqti + ajratuvchi modul
   summasi, ya'ni qoida o'zgarsa kesh o'zi bekor bo'ladi).
2. **844 fizika + 19 tarix `ochiq javob` savoli botda ko'rinmaydi** —
   `tests` jadvalida ochiq javob oqimi yo'q. Darslik savollarini MCQ ga
   aylantirish qarori shu sababdan to'g'ri.
3. **11-sinf ikki skan darsligi** — vision bosqichi hali bajarilmagan.

---

## 14. Eski darsliklardan bo'shliqni to'ldirish

`yangikitob/` dagi ikkala 11-sinf darsligi SKAN — matn qatlami yo'q,
**0 savol** berdi. `maktab darsliklari/` dagi eski nashrida esa matn bor:

| Kitob | Matn/bet | Savol |
|---|---|---|
| 11-Sinf Jahon tarixi (eski) | 1706 | **80** |
| 11-Sinf O'zbekiston tarixi (eski) | 2160 | **77** |

Eski papkadan FAQAT shu ikkitasi olinadi — qolgan kitoblar ikkala
papkada ham bor va ikki marta ajratilsa takror bo'lardi.

Ular rasmiy taksonomiyaning eng katta bo'shlig'ini yopadi: 1.25 «Eng
yangi tarix (1991-2017)» va 1.26 «O'zbekiston tarixi (milliy istiqlol
davri)» — 24 qism mavzu.

### X-12. Span'larni bo'shliq bilan qo'shish — o'zim kiritgan nuqson

Eski kitoblarni ajratganda «**U krainada**», «**B elarus R espublikasi**»,
«**M oldova**», «**G' arb**» chiqdi. Sabab mening kodimda edi:

```
_qatorlar():  " ".join(s["text"] for s in l["spans"])
```

Sahifalovchi so'zning bosh harfini biroz yirikroq qilsa (12.6 pt,
qolgani 11.8 pt), u **alohida span** bo'lib chiqadi:

    span1 = 'M'   span2 = 'oldova iqtisodiy jihatdan …'

Span matni o'z bo'shliqlarini olib yuradi (`' asr oxiriga kelib '`),
shuning uchun ular orasiga bo'shliq qo'yish MATNGA YANGI BO'SHLIQ
qo'shadi. To'g'risi — `"".join`.

**Bu nuqson yangi kitoblarga ham tegishli edi** va render xatosi
bermaydi: savolni o'qigandagina seziladi. Tuzatilgach eski 11-Jahon
hosili 74 → 80 ga oshdi.

Sinovlar: `test_bosh_harf_alohida_spanda_bolsa_soz_butun_qoladi`,
`test_span_ichidagi_boshliq_saqlanadi` (35 sinov, hammasi o'tadi).
