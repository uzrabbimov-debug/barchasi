# Fan, test, PDF va LaTeX mosligi auditi — 2026-09-06

Tekshirilgan loyiha: `E:\soxb\testyangiloyiha`.

**Xulosa: hammasi to'g'ri moslangan emas.** Fizika manbalari papkasida kamida **3 matematika PDFi** bor. Bundan tashqari fan ichidagi mavzu–qism–usul bog'lanishlari, yo'qolgan manba havolalari va eski eksport nusxalari muammo bo'lmoqda. Baza va o'quv materiallari o'zgartirilmadi.

## Noto'g'ri fan papkasidagi PDFlar

Quyidagi fayllar `mavzularboyicha/fizika/Fizika telegramdan yigilganlar/` ichida, lekin mazmuni matematika:

| Fayl | Ichki mazmundan dalil | Tegishli fan |
|---|---|---|
| `BAZA 2024 (2).pdf` | Qoldiq, tenglamalar sistemasi, tetraedr hajmi, trigonometrik tenglama savollari | Matematika |
| `Formula kitobcha (2).pdf` | «Elementar matematikaning asosiy formulalari» sarlavhasi; kirishida ham matematika qo'llanmasi deb ko'rsatilgan | Matematika |
| `Mock_4.pdf` | Kirishida «matematika fanidan ... 45 talik test» deb yozilgan | Matematika |

Ularni matematika manbalari papkasiga tasniflash kerak. Mos ravishda 15, 60 va 10 sahifa. Fayllar ushbu auditda ko'chirilmadi. Bankning `source_pdf` maydonida shu uch nomga mos yozuv topilmadi; boshqa nom bilan import bo'lgan-bo'lmagani ushbu tekshiruvdan kelib chiqmaydi.

## Qamrov va tekshirish usuli

- `data/ai_ustoz.db` faqat o'qish rejimida tekshirildi: 32 327 jonli test va 38 262 bank yozuvi.
- **4 190 PDF**, **2 988 LaTeX** fayli inventarizatsiya qilindi. PDFlarning **2 278** tasi SHA-256 bo'yicha noyob; ularda **63 166 sahifa** bor.
- Jonli test deganda `tests` jadvalidagi yozuvlar nazarda tutilgan; bu barcha testlar foydalanuvchiga albatta ko'rsatiladi degani emas.
- Har bir bank/test uchun mavjud mavzu, fan, qism-mavzu, usul hamda `bank:<id>` manbasi solishtirildi.
- Loyiha bo'ylab PDF/LaTeX inventari olinib, PDFlarning barcha sahifalaridan matn chiqarish sinovi va LaTeX fayllarining statik havola tekshiruvi bajarildi. Bir xil SHA-256 li PDFlar bir marta o'qilib, nusxalariga natija biriktirildi.
- Fan bo'yicha kalit so'z filtri faqat shubhali nomzodlarni tanlaydi. U semantik tasdiq o'rnini bosmaydi: masalan, fizikadagi aylana harakati matematika savoli bo'lib qolmaydi.
- Loyihaning `fanlar_testlar_nazorat` va `fanlar_kontent_nazorat` tekshiruvlari uch fan uchun bajarildi.
- Arxiv ZIP ichidagi fayllar, virtual muhit va Git ichki fayllari ochilmadi. Zaxira bazalar faol baza sifatida hisoblanmadi. Skan sahifalarga ommaviy OCR va barcha formulalarni alohida yechib tekshirish bajarilmadi. LaTeX fayllari qayta kompilyatsiya qilinmadi.

**To'liq mazmuniy tasdiq chegarasi:** barcha fayllar avtomatik tekshiruvga kirdi, ammo 63 ming sahifaning har bir savoli ekspert kabi alohida o'qib/yechib tekshirilgani yo'q. **89 PDF**da kam matnli sahifa bor; **49 PDF**ning barcha sahifasi kam matnli. Ular skan yoki grafik bo'lishi mumkin. Ushbu fayllarning fan/mavzu mosligi OCR yoki sahifalarni vizual ko'rib chiqmasdan to'liq tasdiqlanmaydi. `pdf_ocr_review_needed.json` ularni sahifa raqamlari bilan ko'rsatadi. Asl IDC geometriya kitobining 8-beti alohida vizual tekshirildi.

PDF ochish/matn chiqarish jarayonida yakuniy istisno bilan ochilmay qolgan fayl bo'lmadi. Ayrim PDFlar uchun MuPDF `ExtGState` resurs ogohlantirishlarini chiqardi; bu natijani barcha sahifalar vizual jihatdan benuqson deb talqin qilish mumkin emas.

## LaTeX havolalari

**710 LaTeX fayli**da mavjud bo'lmagan `D:/soxb/testyangiloyiha/...` manzillariga havola topildi. Masalan, `oquv_materiallari/fizika/01-mavzu_1-kinematika/01-mavzu_1-kinematika.tex` eski diskdagi `materials/tikz/asosiy.tex` va `materials/tikz/fizika.tex` fayllarini chaqiradi. Amaldagi loyiha E: diskda. Tavsiya: generator va manbalarda loyiha ildiziga nisbiy yo'llar ishlatish, keyin qayta yig'ish. Bu fan almashishi xatosidan alohida texnik nuqson.

Aniqlangan mavzu IDlarini fan papkasi bilan statik solishtirishda ziddiyat topilmadi. Bu faqat ID aniqlangan fayllarga tegishli; barcha LaTeX matnining semantik to'g'riligiga kafolat emas.

## Fanlar bo'yicha baza holati

| Fan | Testlar | Bankdagi aniq fan IDli yozuvlar | Natija |
|---|---:|---:|---|
| Matematika | 19 213 | 22 417 | 89 qo'shimcha geometriya yozuvida fan IDsi bo'sh; 9 yozuvda ichki tasnif ziddiyati |
| Fizika | 12 801 | 15 413 | 46 bank savolida mavzu–qism ziddiyati, shundan 40 tasida usul ham boshqa mavzuda |
| Tarix | 313 | 343 | 4 bank savolida qism–usul ziddiyati; 1 testning mavzusi bankdan farq qiladi |
| Ingliz tili | 0 | 0 | Fan yozuvi mavjud, tekshiriladigan test yo'q |
| Matematika darslik kursi | 0 | 0 | Alohida fan yozuvi mavjud, test yo'q |

89 ta fan IDsi bo'sh yozuv yuqoridagi 22 417 taga qo'shilmagan. Ularning matematika ekanligi mavzu zanjiri va IDC geometriya manbasidan kelib chiqadi.

## Tasdiqlangan bog'lanish muammolari

### 1. Fizika: 46 savol noto'g'ri mavzuga biriktirilgan

Bank IDlari **43828–43873**. Hozirgi `topic_id=268`: «2. Dinamika. Nyuton qonunlari va kuchlar». Savollar qiya/gorizontal otilgan jismning trayektoriyasi, tezligi, uchish vaqti, balandligi va masofasi haqida. Mavjud qism-mavzulari `239` va `238` esa **`topic_id=267`, «1. Kinematika»** tarkibida.

Masalan, **43828**: «Gorizontga burchak ostida otilgan jismning traektoriyasi qanday bo'ladi? Havoning qarshiligini hisobga olmang.» Qism `239`, usul `4611` ham Kinematikaga tegishli. Tavsiya: shu 46 savolning mavzusini 267 bilan muvofiqlashtirish; usulsiz savollarga usulni mazmunidan kelib chiqib alohida tanlash.

Ushbu 46 yozuvning barchasini jonli test deb qabul qilmaslik kerak: `tests.source` orqali tekshirilgan havolalarda ular topilmadi.

### 2. Matematika: 9 yozuvda qism/usul mos emas

- **2240, 2241, 2242, 2267, 2268**: tengsizlikning butun yechimlari soni/yig'indisi. Bank qismi `86`, usul qismi `87`. Fan va asosiy mavzu bir xil, pastki tasnif bir xil emas.
- **3120**: `2^100` va `5^100` ning xonalar soni. Mavzu `179`, usul `186` esa mavzu `174`da; qism ham `33`/`19` bo'lib ajralgan.
- **3562, 3820**: so'ralgan natija uchburchak yuzi, tanlangan usul esa ichki aylana markazidagi burchak usuli (`1473`, mavzu `233`). Savol ko'p bosqichli bo'lishi mumkin; mavzuni ko'r-ko'rona almashtirish o'rniga yuzaga oid asosiy usul tanlash kerak.
- **4956**: `AB=500, BC=200` bo'lganda `AC` qiymatlari. Mavzu `232`, usul `1476` esa mavzu `233`da. Asl `IDC Geometriya.pdf`, 8-bet, 48-masala tasviri ko'rildi: bob «Burchaklar va masofalar», savol uchta nuqta orasidagi masofalar haqida. Hozirgi bobni saqlab, shu bobga tegishli masofalar usulini tanlash ma'qul. Bankning o'zida ham `needs_human`. Dalil: `data/hisobot/fan_pdf_moslik_20260906/idc-page-8.png`.

### 3. Fan maydoni bo'sh: 89 geometriya savoli

`subject_id=NULL`; masalan, **43874, 43875, 43876**. Mavzu `243`: «Aylanada burchaklar; vatar, urinma, kesuvchi», manba «IDC Geometriya, 19-bob». Tavsiya: mavjud mavzu zanjiriga muvofiq matematika (`subject_id=1`) bilan to'ldirish. Bunda boshqa fanlarga ko'chirish kerak emas.

### 4. Tarix: tasnif va jonli nusxa ajralgan

- Bank **41746, 41769, 41871, 41882**: bankdagi qism-mavzu bilan usulning qism-mavzusi har xil.
- Jonli test **30686**, manba **bank:41758**: jonli mavzu `308`, bank mavzusi `605` — «Birinchi jahon urushining kelib chiqish sabablari va oqibatlari». Savol bir necha davrdagi voqealarni birlashtiradi, shu sababli bankdagi tor mavzuni ham avtomatik ravishda to'g'ri deb olish mumkin emas. Bitta tasdiqlangan tasnif ikkala yozuvga bir xil qo'llanishi kerak.

### 5. 213 testning ko'rsatgan bank yozuvi mavjud emas

- Fizika: **29** ta. Misollar: test **18733 → bank:22661**, **18734 → bank:22662**, **18735 → bank:22663**.
- Tarix: **184** ta.

Bu savol matni yo'q degani emas: test jadvalida matn bor, lekin ko'rsatilgan `question_bank_v2` yozuvini topib bo'lmaydi. Shuning uchun manba PDF/rasm/tasnif zanjiri bo'yicha qayta tekshirish uzilgan. Tavsiya: amaldagi manbaga qayta bog'lash yoki eski manba yozuvini dalil bilan tiklash.

Bir savolda bir nechta nuqson borligi sababli auditdagi **406 bayroq 362 alohida jadval/ID juftligiga** tegishli; 406 ta alohida savol deb talqin qilinmasin.

## Eksport papkalari va manba mosligi

Matematika test eksportida:

- **18 773** test bor, bazada **19 213**: **440** test eksportda yo'q.
- **11** mavzuda test soni farq qiladi.
- **1 449** savol matni bazadagidan farq qiladi.
- **1** usul/qism nomi farq qiladi.
- Usullar: eksportda **2 356**, bazada **2 368**.
- Kitob masalalarining usul bo'yicha eksportida **207** farq qayd etildi.
- **18 153** test rasmi mavjudligi, o'qilishi va o'lchami tekshiruvdan o'tdi.

Matematika kontent eksportida:

- **257 qo'llanma PDF** va **241 yechim PDF** manbasi bilan SHA-256 bo'yicha farq qiladi. Keyingi tekshiruvda shu 498 PDFning **497 tasida ajratilgan matn ham farqli**, **1 tasida matn bir xil** chiqdi (bo'shliq/qator tashlashlar hisobga olinmadi). Matn farqi kontent xatosini o'z-o'zidan tasdiqlamaydi: yangi tahrir, sarlavha, maket yoki boshqa o'zgarish bo'lishi mumkin; nusxalar sinxron emasligi tasdiqlandi.
- **1 LaTeX qoida** farq qiladi: `materials/qoidalar/topic-243-qism-2.tex` va uning `fanlar/matematika/nazariya/.../QOIDALAR.tex` nusxasi.
- Kitob yechimlari soni, usul namunasi soni va usul nomi tekshiruvlarida bittadan farq bor.

Fizika va tarixning `fanlar/<fan>/testlar`, `nazariya`, `qollanma`, `yechimlar`, `videolar` daraxtlarida nazorat kutgan `MANIFEST.json` mavjud emas. Bu fanlarda umuman material yo'q degani emas; mavjud eksportni shu manifestli nazorat bilan tasdiqlab bo'lmaydi.

Uch mock to'plamning savol soni bazadagi e'lon qilingan son bilan mos: fizika 45, matematika 30, tarix 45. Bank yozuvi topilgan mock elementlarda fan ID ziddiyati topilmadi; bu qo'lda kiritilgan va banksiz elementlarning mazmuniga umumiy kafolat emas.

## Dalil fayllari

Hisobot ma'lumotlari: `data/hisobot/fan_pdf_moslik_20260906/`.

- `database_issues.csv` va `.json`: barcha topilgan bog'lanish muammolari, ID, fan, matn va sabab.
- `subject_counts.json`, `topic_counts.csv`: fan va mavzu bo'yicha to'liq sanash.
- `pdf_inventory.csv`: har bir PDF, sahifa soni, matn ajratish holati, SHA-256, kam matnli sahifalar va boshlang'ich matn.
- `tex_inventory.csv`: har bir LaTeX fayli, statik havolalar va aniqlangan mavzu IDlari.
- `pdf_subject_candidates.json`: kalit so'z filtri belgilagan, alohida ko'riladigan PDFlar.
- `confirmed_pdf_subject_mismatches.json`: noto'g'ri fan papkasida ekanligi tasdiqlangan 3 PDF.
- `pdf_ocr_review_needed.json`: mazmunini qo'shimcha OCR/vizual ko'rik bilan tekshirish kerak bo'lgan 89 PDF.
- `bank_semantic_candidates.json`: 69 avtomatik nomzod; ko'rib chiqilganda boshqa fan atamasi ishlatilgani fan almashtirishga asos bo'lmadi.
- `export_file_differences.json`: manbasidan farqli 499 eksport fayli.
- `pdf_text/`: har bir noyob PDFdan ajratilgan to'liq matn.

Tuzatish tartibi: avval fizikadagi 46 mavzu xatosi va 89 bo'sh fan IDsi; keyin 213 uzilgan manba havolasi va matematika/tarixdagi qism–usul ziddiyatlari; undan so'ng eksportlarni amaldagi bazadan yangilash va takroriy nazorat. Ushbu audit tuzatishlarni bajarmadi.
