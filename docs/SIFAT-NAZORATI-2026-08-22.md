# Sifat nazorati — 2026-08-22 ish kuni

Maqsad: botni uch fanda (matematika, fizika, tarix) to'liq tayyor holatga
keltirish. Tartib: **avval darvozalar, keyin ma'lumot**.

Qat'iy qoida: **matematika o'zgarmaydi**. Quyidagi ishlarning hech biri
matematika savollariga, render preambulasiga yoki botdagi 18 072 ta
matematika savoliga tegmaydi.

---

## 1. Topilgan nuqsonlar

### N-1. Fizika botga umuman chiqmagan — 10 688 savol
**Holat:** topildi, tuzatilmoqda (2-bosqichda ko'chiriladi)

Bankda `qc_passed` va botga tayyor 10 688 savol bor edi, `tests`
jadvalida esa atigi 29 ta. `tools/qbank/bank_to_bot.py` fizika uchun to'liq
ishlatilmagan. Foydalanuvchi fizika tanlasa 29 ta savol aylanardi.

**Nega sezilmagan:** mavjud 21 darvozaning hammasi bank ICHIDAGI
butunlikni tekshiradi. Bank bilan bot orasidagi bo'shliqni hech kim
o'lchamasdi.

**Chora:** `tools/qbank/bot_darvoza.py` — yangi darvoza. Har savolni
bitta sababga biriktiradi, sabablar yig'indisi jamiga teng bo'lishi
shart. `--qatiy` bilan relizni to'xtatadi.

### N-2. Bir rasmni 192 ta savol bo'lishgan — fizika
**Holat:** topildi, darvoza yozildi, tuzatish tayyor

96 ta rasm fayli 192 ta savol tomonidan bo'lishilgan. Sababi: rasm nomi
`<pdf-nomi>_p<bet>_<raqam>` dan yasaladi; turli papkadagi bir nomli
manba fayllari bir xil nom beradi va ikkinchi savol birinchisining
rasmini ustiga yozadi.

Shundan **37 tasi haqiqiy dublikat** (matni bir xil — dedup o'tkazib
yuborgan), **59 tasi butunlay boshqa savollar**.

**Nega jiddiy:** `qc_visual='pass'` belgisi "rasm manba beti bilan
solishtirildi" degani. Rasm boshqa savolniki bo'lsa, bu belgi hech
narsani tasdiqlamaydi. Savol tekshirilgan KO'RINADI.

**Nega sezilmagan:** `images_exist` darvozasi faylning BORLIGINI
tekshiradi. Fayl bor, eni ham 1080 px — darvoza mamnun.

**Chora:** `_gate_rasm_yagona` darvozasi + `migrations/rasm_yagona_tuzatish.py`.

### N-3. 30 ta fizika savoli hech qachon render qilinmagan
**Holat:** TUZATILDI

`source_kind='muallif'` (Excel kanonik shabloni asosida yozilgan)
30 ta savolda: `subject_id` NULL, `classify_level` NULL, `image_path`
NULL — lekin `status='qc_passed'` va `qc_visual='pass'`.

`subject_id` NULL bo'lgani fan bo'yicha har qanday so'rovdan ularni
yashirardi (`subject.fan(None)` xato beradi).

**Chora:** `migrations/muallif_savollarni_butunlash.py`.

> **Shu ish davomida qilingan xato va uning tuzatilishi.** Birinchi
> urinishda 30 savol bir xil nom oldi (`_p0_x.jpg` — bet=0, raqam=NULL)
> va har render oldingisining ustiga yozdi. Ya'ni N-2 nuqsoni aynan
> qaytadan yaratildi. `rasm_yagona` darvozasi buni darrov ushladi;
> qatorlar tozalanib, nomga `_id<id>` qo'shilgan holda qayta render
> qilindi. Darvoza yozilmaganda bu jimgina o'tib ketardi.

### N-4. `subject_consistent` darvozasi NULL ni ko'rmasdi
**Holat:** TUZATILDI

Darvoza `q.subject_id IS NOT NULL` sharti bilan boshlanardi — ya'ni eng
yomon holat (fan umuman ko'rsatilmagan) tekshiruvdan ozod edi.

### N-5. `answer_key` variant harfi emas — NUQSON EMAS
**Holat:** tekshirildi, yopildi

1122 ta savolda `answer_key` A/B/C/D emas. Tekshiruv natijasi:
1067 tasi qonuniy `answer_kind='ochiq'` (javob qiymati), 55 tasi
`needs_human` backlogda. **Botga chiqadigan birorta MCQ savolda buzuq
kalit yo'q** — bu nuqson emas.

### N-7. Savol generatori QC belgilarini QATTIQ YOZIB QO'YGAN
**Holat:** ildiz sabab topildi, tuzatish kutilmoqda

`tools/materials/andoza/*_bazaga_qosh.py` — 43 skriptdan **22 tasi**
bazaga shunday yozadi:

    VALUES (..., 'pass','pass','pass','qc_passed', ...)

Ya'ni uchala sifat belgisi va yakuniy holat SHART-SHAROITSIZ beriladi.
Ayni paytda:

* `image_path` YOZILMAYDI va render umuman chaqirilmaydi;
* `subject_id` va `classify_level` yozilmaydi.

`qc_visual='pass'` "render qilingan rasm ko'z bilan tekshirildi"
degan ma'noni bildiradi. Bu yerda ko'riladigan rasmning O'ZI yo'q.
Ya'ni belgi hech narsani tasdiqlamaydi, lekin savol shu belgi bilan
botga chiqishga haqli bo'lib qoladi.

**Bu bir martalik nuqson emas.** 2026-08-22, 04:00 da bu skriptlardan
biri (`fizika_t268_q3_bazaga_qosh.py`) ISHLAB TURGANDA aniqlandi:
bank 8 soniyada 4 qatorga o'sib borardi. Men tuzatgan 30 qatordan
keyin darhol 108+ yangisi paydo bo'ldi.

> **Loyihada bir vaqtda 4 ta Claude sessiyasi ishlayapti** va ular
> bitta `data/ai_ustoz.db` ga yozadi. Bu holatda darvoza natijasi
> beqaror bo'ladi: bir daqiqada toza, keyingisida buzuq.

**Tuzatish yo'nalishi:** bunday skriptlar `store.py save` orqali
yozishi kerak — u render qiladi, `subject_id` ni `topic_id` dan
aniqlaydi, dublikat tekshiradi va QC belgilarini CHAQIRUVCHIdan oladi.
Muallif savolida manba beti yo'q, shuning uchun `qc_visual` faqat
render muvaffaqiyatli (overflow'siz) bo'lgandagina 'pass' bo'lishi
mumkin.

### N-6. Tarix manba matni buzuq keladi
**Holat:** normallashtirish yozildi va sinovdan o'tdi

48 ta tarix PDF sida shrift xaritasi buzuq:
`‗` (U+2017) — 12 534, `‘` — 9 893, `’` — 1 829 marta.
Bu belgilar Latin Modern shriftida yo'q; xelatex ularni **jimgina
tashlab ketadi** — rasmda `o‗z` o'rniga `oz` chiqadi va buni faqat odam
ko'zi payqaydi.

**Chora:** `tools/qbank/tarix_latex.py` — normallashtirish + `tekshir()`.

### N-8. Tarix «javob fayllari» yolg'on kalit beradi
**Holat:** TUZATILDI (kalit o'quvchisi almashtirildi)

`mavzularboyicha/tarix/.../TMS.*JAVOBLARI.pdf` fayllari kalit varaqasi
EMAS — ular testning javobi belgilangan nusxasi va matn qatlami test
bilan **bayt-ba-bayt bir xil** (tekshirildi: 1-bet 2401/2401 belgi).

`pdf_extract.KALIT_JUFT` («raqam + harf» naqshi) bunday matnga
qo'llanganda savol matnidan tasodifiy juftliklarni yig'adi.
`TMS.11-MART` uchun u **9 ta «kalit»** bergan edi va ularning hammasi
yolg'on — `3 B` aslida «3. … B) Taxmasp II» matnidan olingan.

Yolg'on kalit eng qimmat xato turi: savol `qc_answer='pass'` belgisini
oladi va NOTO'G'RI javob bilan botga chiqadi.

**Chora:** `tools/qbank/tarix_kalit.py` — ikki usul (belgilangan matn:
rang/qalin; chizma belgisi), har savolga bitta belgi talabi, qamrov
tekshiruvi. Ishonchsiz bo'lsa BO'SH qaytaradi. Natija: 35 ta ishonchli
kalit (2 fayl), qolgan fayllar rad etildi — 9 yolg'on kalit o'rniga.

### N-9. OCR dan buzilgan manba «to'liq savol» bo'lib ko'rinadi
**Holat:** TUZATILDI (o'lchov + chegara qo'shildi)

`Majburiy Fanlar 600 ta TEST.pdf` — skanerdan OCR qilingan va uch fanli
(ona tili, matematika, tarix). Matni buzuq:

    Fossiya imperiyasining Buxoro amiriigidagi birin.hi
    A) Kattaqo'rg'on   ts) Samarqand   C) Buxoro   D) Kogon

Ajratuvchi undan **524 ta «to'liq variantli» savol** qaytaradi. Ular
bazaga tushsa hech bir mavjud darvoza ushlamaydi: LaTeX to'g'ri, render
toza, variantlar joyida — faqat MATN o'qib bo'lmaydigan.

**O'lchov tanlovi (o'lchash bilan hal qilindi, 1000 so'zga uchrash):**

| Nomzod belgi | Toza fayllar | Buzuq fayl | Xulosa |
|---|---|---|---|
| so'z ichida nuqta | 0.0 – 6.8 | 16.4 | 2.4x — zaif |
| bir harfli bo'lak | 5.4 – 31.7 | 18.4 | ajratmaydi |
| **apostrof + bo'shliq** (`qo' shimcha`) | **0.0 – 0.68** | **4.18** | **6x — aniq** |

Chegara 1.5 — ikkala guruhdan ham uzoq.

### N-10. Bo'sh mavzular foydalanuvchiga ko'rinadi
**Holat:** o'lchandi, qaror kutilmoqda

`tools/qbank/bot_tayyorlik.py` natijasi:

| Fan | Mavzu | Savolli mavzu | Bo'sh |
|---|---|---|---|
| Matematika | 213 | 105 | **108** |
| Fizika | 22 | 1 | 21 (eksportdan keyin tuzaladi) |
| Tarix | 51 | 0 | 51 (savol banki hali yo'q) |

Matematikaning 108 bo'sh mavzusida **bankda ham savol yo'q** — bu
quvur nuqsoni emas, kontent bo'shlig'i. Foydalanuvchi bunday mavzuni
tanlasa hech narsa olmaydi.

Qaror kerak: bunday mavzular menyuda ko'rinmasinmi, yoki «tayyorlanmoqda»
belgisi bilan tursinmi. Hozir ular oddiy mavzudek ko'rinadi.

### N-11. Ko'chirilgan savol matnida LaTeX qoldig'i
**Holat:** TUZATILDI (ildiz + 12 113 qator)

Fizika eksportidan keyin darrov topildi: `bank_to_bot.savol_matni()`
variantlar jadvalini `\begin{tabular}` dan boshlab kesardi, undan
OLDINGI `\par\medskip\noindent` esa qolardi.

    Qisqa tutashuv toki necha Amper?
    \par\medskip
    \noindent

Bot savolni Pillow bilan MATN qilib chizadi (`render_test_card_png`) —
ya'ni bu buyruqlar o'quvchining ekranida ko'rinardi.

Matematika korpusida bu ketma-ketlik yo'q (u yerda faqat `\medskip`),
shuning uchun nuqson yillar davomida sezilmagan va faqat fizika
ko'chirilgandan keyin — bir vaqtning o'zida 11 942 savolda — ko'rindi.

**Chora:** `BOSH_MEDSKIP` kengaytirildi (`\par`, `\noindent`,
`\smallskip`, `\bigskip`), `migrations/botdagi_latex_qoldigini_tozalash.py`
12 113 qatorni tozaladi. `\[ ... \]` formulalariga tegilmadi.

### N-12. Chizmaga tayangan savol botga chiqib ketgan
**Holat:** fizikada tuzatildi, matematikada ATAYLAB qoldirildi

Botda `tests` jadvalida rasm maydoni yo'q — savol matn sifatida
chiziladi. Shunga qaramay «Jism K nuqtadan otildi (rasmga qarang)»
kabi savollar botga chiqqan edi: eksport `figure_kind='none'` belgisiga
tayanadi, u esa ISHONCHSIZ.

Mavjud `chizmaga_murojaat` darvozasi ularning **birortasini ham**
ushlamagan: naqsh `-da`/`-dan` kelishiklariga qurilgan, «rasmga
qarang» esa yo'nalish kelishigi.

**Chora ikki qatlamda:**
1. `gates.CHIZMAGA_MUROJAAT` kengaytirildi (yo'nalish kelishigi +
   bosh harfli belgi) — bank uchun, ANIQ bo'lishi shart.
2. `bank_to_bot.CHIZMAGA_TAYANADI` — eksport uchun, ATAYLAB KENG.
   Bu yerda xato narxi assimetrik: ortiqcha ushlansa savol bankda
   qoladi, o'tkazib yuborilsa o'quvchi yechib bo'lmaydigan savol oladi.

**Matematika bo'yicha qaror (foydalanuvchi, 2026-08-22):** birinchi
ishga tushirishda 482 qator o'chgan edi, ulardan **301 tasi
matematika** — hammasi zaxiradan qaytarildi
(`migrations/matematikani_tiklash.py`). Matematikada chizmali savollar
botda qoladi. Skriptga qo'sh himoya qo'yildi: `--fan` majburiy va
matematika uchun `--matematikaga-ruxsat` talab qilinadi.

Fizikada 181 ta savol botdan olindi (bankda qoladi).

**Keyingi bosqich (foydalanuvchi qarori):** botga chizma qo'llab-quvvatlashi
qo'shiladi — bankda 900+ render qilingan rasmli savol tayyor turibdi.

### N-13. Usul mavzu darajasida bo'lsa, qism mavzu noto'g'ri yozilardi
**Holat:** TUZATILDI

Rasmiy hujjat 20 ta usul nomining hammasini har qism mavzuga bermaydi.
Moslashtirish (Y-2), jadvalli test, Eyler-Venn va xaritali topshiriq —
har MAVZUGA bittadan (426 emas, **51 ta**) va mavzuning BIRINCHI qism
mavzusiga yozilgan.

`store.resolve_taxonomy()` qism mavzuni USULDAN oladi. Natijada Misr
shaxslari haqidagi moslashtirish savoli «Nil vodiysi va uning aholisi»
qism mavzusiga tushdi — foydalanuvchi o'sha qism mavzuni mashq qilganda
begona savol chiqardi.

**Chora:** `subtopic_id` ochiq berilgan bo'lsa va u usul MAVZUSIGA
tegishli bo'lsa — o'sha ishlatiladi. Ochiq berilmasa xatti-harakat
o'zgarmaydi (matematika va fizika partiyalari tegilmaydi). Boshqa
mavzuning qism mavzusi berilsa — aniq xato, jimgina qabul qilinmaydi.

`tarix_usul.usul_id()` ga ham mavzu darajasidagi zaxira qidiruv
qo'shildi: qism mavzuda usul topilmasa, ayni mavzu ichidan qidiriladi.

### N-14. Chizmaga tayangan savol darvozadan o'tib ketardi
**Holat:** TUZATILDI (naqsh kengaytirildi + 27 savol karantinga)

`gates.CHIZMAGA_MUROJAAT` naqshi `-da`/`-dan` kelishiklariga qurilgan
edi va yo'nalish kelishigini ko'rmasdi. Kengaytirilgandan keyin
**27 ta fizika savoli** topildi: matnida «rasmga qarang», «sxemaga
ko'ra», «Rasmda O markazidan…» deyiladi, chizmasi esa yo'q —
`status='qc_passed'`. Bunday savolni o'quvchi yecha olmaydi.

`migrations/chizmasiz_savollarni_karantinga.py` ularni `needs_human`
ga tushirdi (o'chirilmadi — chizma qo'shilsa qaytariladi).

### N-15. Botda xom LaTeX belgilari ko'rinardi
**Holat:** TUZATILDI (`bank_to_bot.matn_tozala`)

Bot savolni Pillow bilan MATN qilib chizadi, ya'ni LaTeX buyruqlari
ekranda aynan o'zi bo'lib ko'rinadi. Tarix savollari kiritilgach darhol
sezildi: «`<<Malik al-Mashriq>>`», «`Portugaliya --- kengash`»,
ro'yxatlarda esa `\par\smallskip` va `\\`.

Chora: `matn_tozala()` — `<<`/`>>` → « », `---` → —, `\par`/`\smallskip`
va `\\` → qator uzilishi, `\textbf{X}` → X. `$...$` bloklariga
TEGILMAYDI (ularni bot tomonida `latex_render` Unicode ga aylantiradi).

> **Shu qoidada topilgan o'z xatom.** Dastlabki versiya har `\\` ni
> qator uzilishi deb oldi. Matematika korpusining **1 431 qatorida**
> esa buyruqlar IKKI marta qochirilgan (`\\in`, `\\cdot`, `\\mathbb`)
> va qoida ularni `<qator>in`, `<qator>cdot` ga aylantirib formulani
> BUZARDI. Tuzatildi: `\\` dan keyin harf kelsa tegilmaydi. Ikkala
> holat ham test bilan qo'riqlanadi.

### N-16. Matematika korpusida ikki marta qochirilgan LaTeX
**Holat:** topildi, TEGILMADI (matematika muzlatilgan)

Botdagi 1 431 ta matematika savolida buyruqlar `\\in`, `\\cdot`,
`\\mathbb` shaklida saqlangan (bitta emas, ikkita teskari chiziq).
Bu eski importdan qolgan nuqson: `latex_render.simple_to_unicode()`
bunday yozuvni tanimaydi, ya'ni formula o'quvchiga xom holda ko'rinishi
mumkin.

Foydalanuvchi qarori bo'yicha matematikaga tegilmadi. Tuzatish kerak
bo'lsa: `UPDATE tests SET question_text = REPLACE(question_text, '\\\\', '\\')`
— lekin bu 18 711 qatorga ta'sir qiladi va alohida tekshiruvni talab
etadi.

---

## 2. Qo'shilgan darvozalar

| Darvoza | Nima tekshiradi | Nega kerak |
|---|---|---|
| `bot_darvoza.py` | bank -> bot bo'shlig'i, har savol bitta sababda | N-1 |
| `_gate_rasm_yagona` | bir rasm — bir savol | N-2, N-3, N-7 |
| `_gate_subject_consistent` (kengaytirildi) | `subject_id` NULL ham nuqson | N-4 |
| `tarix_latex.tekshir()` | xom apostrof, kirill, reklama, qochirilmagan belgi | N-6 |
| `tarix_latex` OCR o'lchovi | savol darajasida buzuq matn | N-9 |
| `tarix_import.manba_sifati()` | fayl darajasida buzuq manba | N-9 |
| `tarix_kalit` qamrov talabi | ishonchsiz kalitni RAD etadi | N-8 |

**Yolg'on signal qoidasi.** `tekshir()` ning birinchi versiyasi jadval
ajratuvchisi `&` ni nuqson deb hisobladi — har savolda yolg'on signal.
Tuzatildi: tekshiruv faqat ODAM yozgan matn bo'laklariga qo'llanadi,
LaTeX tuzilmasiga emas. Yolg'on signal beradigan darvozaga hech kim
ishonmaydi, ishonilmagan darvoza esa yo'q darvoza bilan barobar.

---

## 3. Tarix — qurilgan poydevor

Rasmiy manba: `Tarix_Milliy_Sertifikat_RASMIY_mavzular_savol_turlari.xlsx`
("TARIX FANIDAN MILLIY TEST TIZIMI UCHUN TEST SPETSIFIKATSIYASI",
VM 2020-yil 12-oktabrdagi 646-son qarori).

Bazaga kiritildi (`migrations/seed_tarix_taksonomiya.py`):

| | Soni |
|---|---|
| Bo'lim | 3 |
| Mavzu (`topics`) | 51 |
| Qism mavzu (`subtopics`) | 426 |
| Usul turi (`method_types`) | 4 938 |
| Savol o'rni (`exam_slots`) | 45 |

Rasmiy imtihon tuzilmasi: **45 topshiriq / 100 ball / 90 daqiqa**

| Tur | Izoh | Soni |
|---|---|---|
| Y-1 | bitta to'g'ri javobli yopiq test | 32 |
| Y-2 | moslashtirish (matching) | 3 |
| O | ochiq, qisqa javob | 10 |

**Ochiq savol masalasi.** Bot hozir faqat variantli (MCQ) savolni
biladi. Ya'ni "45 o'rin to'liq qoplansin" maqsadi bankda bajarilsa ham,
foydalanuvchiga 45 tadan 32 tasi yetadi. Y-2 va O rejimlari bot tomonida
alohida ish talab qiladi.

---

## 3b. Xavfsizlik va maxfiylik auditi

### Yaxshi holatda ✅
| Nima | Holat |
|---|---|
| WebApp `initData` | HMAC-SHA256, `hash` ajratib olinadi, `compare_digest`, `auth_date` 24 soat |
| Admin handlerlari | 9 modulning HAMMASIDA tekshiruv bor (`admin_only` / `_admin` / `_can` / `is_expert`) |
| `DEV_AUTH_BYPASS` | standart `False`, `.env` da yoqilmagan |
| Sirlar | `.env` va `*.db` `.gitignore` da |
| Kontent himoyasi | `protect_content=True` (admindan tashqari) |
| SQL | SQLAlchemy va parametrlangan so'rovlar — inyeksiya yo'li topilmadi |

> Dastlabki avtomatik tekshiruvim admin handlerlarida «tekshiruvsiz»
> deb 40 ta funksiya ko'rsatgan edi — bu YOLG'ON signal bo'ldi: har
> modul o'z yordamchisini boshqa nom bilan chaqiradi (`_admin`, `_can`,
> `is_expert`). Qayta tekshirilganda hammasi qoplangan.

### Tuzatish talab qiladi ⚠️

**X-1. Tezlik cheklovi (rate limit) YO'Q.** `bot/middlewares.py` da faqat
`DatabaseMiddleware` va `UserMiddleware` bor. Bir foydalanuvchi tugmani
ketma-ket bosib bazani va AI ni cheksiz yuklay oladi.

**X-2. AI uchun kunlik cheklov yo'q.** AI rejimlari premium bilan
chegaralangan (bu yaxshi) va `max_tokens` belgilangan, lekin bitta
premium foydalanuvchi kuniga necha marta chaqirishi cheklanmagan —
xarajat xavfi.

**X-3. Butun bazani Telegram orqali yuborish yo'li bor.**
`expert_admin.cb_db_file` — `role='admin'` tekshiruvi bilan himoyalangan,
lekin u BUTUN `ai_ustoz.db` ni (barcha foydalanuvchi ma'lumotlari bilan)
Telegram chatiga yuboradi. Telegram serverida nusxa qoladi.

**Hozirgi xavf darajasi past:** bazada 11 foydalanuvchi, 0 telefon
raqami, 0 to'lov, 0 AI yozishmasi. Ya'ni bu tuzilmaviy xavf —
foydalanuvchi soni o'sishidan OLDIN yopilishi kerak.

---

## 3c. Tarix manbalari — o'lchangan qamrov

36 test faylidan matn qatlami bilan ajratilgani:

| Ko'rsatkich | Soni |
|---|---|
| Ajratilgan savol boshi | 5 391 |
| To'liq variantli (4 ta variant + matn) | **1 713** (32%) |
| Ishonchli kalit topilgan | 35 (2 fayl) |
| Buzuq manba (OCR) | 1 fayl — 524 «to'liq» savol RAD ETILDI |

Eng boy ikki manba: `Milliy Sertifikat namunasidagi testlar (kitob).pdf`
(453 ta, toza) va TMS/BMBA seriyasi (~500 ta, 20+ fayl).

Qolgan 68% — moslashtirish jadvallari, ko'p bandli va rasmga tayangan
savollar. Ular matn qatlamidan chiqmaydi: fizikadagi kabi bet rasmini
o'qish kerak (`store.py pages`).

---

## 4. Keyingi qadamlar

| # | Ish | Holat |
|---|---|---|
| 1 | 192 bo'lishilgan rasmni ajratish | ✅ 192/192, xato 0 |
| 2 | `tests.source` indeksi | ✅ so'rov 2 daq -> 0.0 s |
| 3 | Fizikani botga chiqarish | ✅ 29 -> 11 761 savol, 22/22 mavzu |
| 4 | LaTeX qoldig'ini tozalash | ✅ 12 113 qator |
| 5 | Chizmali savollarni botdan olish | ✅ fizika 181; matematika tiklandi |
| 6 | X-1 tezlik cheklovi | ✅ `ThrottleMiddleware` + 6 test |
| 7 | Tarix taksonomiyasi | ✅ 51/426/4938 + 45 savol o'rni |
| 8 | Tarix quvuri (LaTeX, kalit, usul, import) | ✅ 47 test bilan |
| 9 | Tarix savollari (birinchi partiya) | ✅ 3 savol — uchidan-uchiga sinaldi |
| 10 | Muallif savollarini butunlash | ⏳ 1181 qator render qilinmoqda |
| 11 | Tarix savollarini to'liq import qilish | 🔜 asosiy qolgan ish |
| 12 | N-7 ildizi (generator skriptlari) | 🔜 22 skript tuzatilishi kerak |
| 13 | Botga chizma qo'llab-quvvatlash | 🔜 foydalanuvchi tasdiqladi |
| 14 | X-2 AI kunlik cheklovi | ❌ kerak emas (foydalanuvchi qarori) |
| 15 | N-10 bo'sh mavzular | ❌ tegilmaydi (foydalanuvchi qarori) |

### Birinchi tarix fayli TO'LIQ yopildi

`TMS.19-MART(@tarixtestmaster).pdf` — 10 bet, 45 savol. Har bet rasm
sifatida o'qildi va matn ajratuvchining natijasi bilan solishtirildi.

| Natija | Soni |
|---|---|
| Bankka kirdi, `qc_passed` | **36** |
| Bankka kirdi, `needs_human` | 7 |
| Taksonomiyaga sig'madi (hujjatlashtirildi) | 2 |
| **Jami** | **45** |

Shundan botga **25 ta** chiqdi (10 tasi ochiq javobli, 1 tasi chizma
filtriga tushdi, 7 tasi ekspert ko'rigida).

**Matn ajratuvchi yolg'iz yetarli emasligi tasdiqlandi:** 45 savoldan
14 tasida ro'yxatlar (`1) … a) …`), jadval yoki diagramma matn
qatlamidan TUSHIB QOLGAN edi va bet rasmidan qo'lda tiklandi.

**Manbaning javob varaqasi ochiq savollar uchun ISHONCHLI kalit
beradi.** `...JAVOBLARI.pdf` da 36-45 savollarning javoblari
to'ldirilgan holda turadi (`Javob: a)____MURG'OB____`). Bu
`tarix_kalit.ochiq_javoblar()` bilan avtomatlashtirildi va darhol
foyda berdi: №36 uchun mustaqil yechgan javobim («Valid I») manba
kaliti («Abdumalik ibn Marvon») bilan mos kelmadi va tuzatildi.

### Ikkinchi fayl: RASMIY namunaviy test — 45/45 (2026-08-23)

`mavzularboyicha/tarix/Tarix-namuna.pdf` — «Tarix fanidan namunaviy
test topshiriqlari». Bu manba to'plamdagi eng ishonchlisi: rasmiy
imtihon shakli, har savolda BALL qiymati ko'rsatilgan
(`[1,3 ball]`, `[2,2 ball]`, `[3,2 ball]`) va tuzilma spetsifikatsiyaga
aynan mos — 32 ta Y-1, 3 ta Y-2, 10 ta ochiq topshiriq.

| Natija | Soni |
|---|---|
| `qc_passed` | **42** |
| `needs_human` | 3 (№11 Amir Haydar xati, №26 kanallar, №17 xarita) |
| **Jami** | **45** |

Ball qiymatlari `difficulty_ball` ustuniga o'sha holicha saqlandi —
ular rasmiy og'irlikni bildiradi va mock test tuzishda ishlatiladi.

Manbada javob kaliti YO'Q (javob joylari bo'sh), shuning uchun 45 ta
javobning hammasi mustaqil yechildi va har birida yechim izohi
yozildi.

### Manba inventarizatsiyasi (2026-08-23)

Foydalanuvchi ko'rsatmasi bo'yicha butun `mavzularboyicha/tarix`
papkasi manbaga aylantirildi:

| Nima | Soni | Roli |
|---|---|---|
| `Tarix-namuna.pdf` | 1 | RASMIY namuna — eng ishonchli |
| `Tarix-spets.pdf` | 1 | spetsifikatsiya (taksonomiya manbai) |
| `Milliy sertifikat testlari/` | 50 PDF + 5 DOCX | mashq testlari |
| `maktab darsliklari/` | 11 | faktni tasdiqlash (savol manbai EMAS) |
| `Milliysertifikat Telegram/` | 0 | bo'sh |
| `...testlari.rar` | 111 MB | o'sha papkaning arxivi, yangi narsa yo'q |

`tools/qbank/tarix_reja.py` — har fayl bo'yicha ish rejasi: nechta
savol chiqadi, manba qanchalik toza, kaliti bormi, bankka qancha
kirgan. Jami **1 802 ta to'liq variantli savol** o'lchandi.

### Tarix importining haqiqiy hajmi (o'lchangan)

Birinchi partiya (TMS.19-MART, 1-bet) uchidan-uchiga bajarildi va
quyidagini ko'rsatdi:

* Matn ajratuvchi 3 savoldan 2 tasida ro'yxatlarni (`1) … a) …`)
  **tushirib qoldirgan** — ular bet rasmidan qo'lda tiklandi.
* Manba kaliti ishonchsiz, javob har savolda mustaqil yechildi.
* 3 savoldan 1 tasi (`#3`) chinakam noaniq chiqdi va `needs_human`
  bo'ldi: «Germaniya» Prussiya (Gogensollernlar) deb olinsa C,
  Muqaddas Rim imperiyasi (Gabsburglar) deb olinsa D.

Ya'ni tarixda ham fizikadagi kabi: **matn qatlami qoralama, bet rasmi
haqiqat manbai**. 36 fayldan ~1700 nomzod chiqadi, lekin har biri
ko'z bilan tekshirilishi kerak.
