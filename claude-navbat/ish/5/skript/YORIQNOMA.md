# YO‘RIQNOMA — bitta mavzuni ekspertizadan o‘tkazish (11-sinf O‘zbekiston tarixi)

Ishchi papka: `/opt/claude-navbat/ish/5`. Mavzu raqami NN (01–23), mavzu kodi `trd_11_0NN`.
Avval `/opt/claude-navbat/ish/CLAUDE.md` qoidalariga amal qil (faqat shu papkada yoz; servis, docker, tarmoq — yo‘q;
hech kimga xabar yo‘q). Ko‘nikmalarni yukla: `tarix-fan-doktori`, `test-tuzish-mutaxassisi`, `uzbek-til-mutaxassisi`.
To‘liq topshiriq (masterprompt) — `/opt/claude-navbat/ish/5/VAZIFA.md`; bu yo‘riqnoma uni bitta mavzu uchun aniqlashtiradi.

## Kirish materiallari (`ish_mat/NN/`)
- `darslik.txt` — darslik matni (N. Jo‘rayev, A. Zamonov, «O‘zbekiston tarixi (Mustaqillik davri)», 11-sinf, 2018).
  `[bet N]` belgisidan keyingi matn N-betda. ASOSIY MANBA.
- `qollanma.txt` — UZZEHN premium qo‘llanmasi (qo‘shimcha manba; darslikka zid bo‘lsa — darslik ustun, ziddiyatni qayd et).
- `asl.json` — mavjud 100 ta test (har birida `asl_id`, masalan `trd_11_002#017`). O‘ZGARTIRILMAYDI.

## Natijalar (hammasi JSON, UTF-8, `ensure_ascii=False`)
1. `ish_mat/NN/xarita.json` — bilim xaritasi:
```json
{"mavzu_kodi": "trd_11_002", "mavzu": "...",
 "paragraflar": [{"p": "P1", "nom": "Mustaqillik Deklaratsiyasining qabul qilinishi", "bet": "5–6"}],
 "elementlar": [{"id": "E02-01", "nom": "1990-yil 20-iyun — Mustaqillik Deklaratsiyasi qabul qilindi (Oliy Kengash II sessiyasi)",
                 "toifa": "sana", "muhimlik": "A", "paragraf": "P1", "bet": "5", "testga_yaroqli": true, "istisno": null}],
 "manba_konflikt": [{"masala": "...", "darslik": "...", "qollanma_yoki_hozirgi": "...", "holat": "tekshirilmagan / hal qilindi: ..."}],
 "qoshimcha_bank": [{"element": "E02-41", "tavsiya": "Qaysi daraja va qanday konstruksiyada savol tuzish mumkin"}],
 "mavzu_xulosa": {"dastlabki_muammolar": "2–4 jumla", "hal_etilmagan": "..."}}
```
   - `toifa`: sana | shaxs | tashkilot | voqea | hujjat | sabab-oqibat | bosqich | tushuncha | raqam | taqqoslash | boglanish.
   - Element — mustaqil, testga yaroqli bilim birligi (bitta sana+voqea, bitta hujjat va mazmuni, bitta sabab→oqibat
     bog‘lanishi va h.k.). Sun’iy maydalama: odatda mavzuda 35–70 ta element chiqadi (matn hajmiga qarab).
   - Muhimlik: A — mavzuni tushunish uchun zarur; B — muhim; C — ikkinchi darajali tafsilot.
   - `testga_yaroqli: false` — faqat umumiy da’vat/baho gaplari, tekshirib bo‘lmaydigan fikrlar uchun.
   - A/B element yakuniy testlarda qamralmasa, `istisno` ga aniq sabab yoz (masalan «100 talik limit — qo‘shimcha bankka»),
     va `qoshimcha_bank` ga qo‘sh. Barcha qamralmagan elementlar `qoshimcha_bank` da bo‘lsin.
   - `manba_konflikt`: darslik ↔ qo‘llanma ziddiyatlari; darslik (2018) ma’lumoti keyin o‘zgargan bo‘lsa
     (masalan 2023-yilgi yangi tahrirdagi Konstitutsiya, keyin tuzilgan/qayta nomlangan vazirlik va tashkilotlar,
     yangilangan statistika) — bilganingni yoz, lekin `holat` ga «rasmiy manba bilan tekshirilmagan» deb belgila.
     Savollarda faqat darslik ma’lumotidan foydalan va kerak bo‘lsa vaqtni aniq ko‘rsat («darslik yozilgan 2018-yilgacha»,
     «1992-yilgi Konstitutsiyaga ko‘ra»), shunda keyingi o‘zgarish javobni ikki ma’noli qilmaydi.

2. `ish_mat/NN/audit.json` — 100 ta ASL savolning har biri uchun bitta yozuv (ro‘yxat):
```json
{"asl_id": "trd_11_002#017", "eski_daraja": 1, "haqiqiy_daraja": 1, "bilim_elementi": "E02-05 — nomi",
 "be_idlar": ["E02-05"], "kognitiv_haqiqiy": "eslash", "buzilgan_mezonlar": [5, 11],
 "muammo": "Distraktorlardan biri mavzuga aloqasiz; izoh javobni asoslamaydi", "fakt_xato": false,
 "takror_bilan": [], "qaror": "TAHRIRLASH", "sabab": "...", "manba": "6-bet", "yakuniy_holat": "tahrirlandi"}
```
   - 12 mezon (VAZIFA.md 3-bosqich) raqamlari bilan `buzilgan_mezonlar` ga yoz; muammo bo‘lmasa `[]` va `muammo: "—"`.
   - `qaror`: SAQLASH | TAHRIRLASH | DARAJANI O‘ZGARTIRISH | ALMASHTIRISH | MANBA BILAN TEKSHIRISH.
     MANBA BILAN TEKSHIRISH — faktni darslikdan topib aniqlashtirishni talab qilgan holat; uni darslik bo‘yicha hal qil
     va `yakuniy_holat` da natijani ko‘rsat (tahrirlandi yoki almashtirildi), sababda nima topilganini yoz.
   - `yakuniy_holat`: saqlandi | tahrirlandi | ko‘chirildi | almashtirildi — yakuniy testdagi `audit_holati` bilan bir xil.
   - `takror_bilan`: mazmunan takrorlagan boshqa asl savollar (`asl_id`). `fakt_xato`: darslikka zid fakt yoki noto‘g‘ri kalit.
   - `haqiqiy_daraja`: savolning haqiqiy kognitiv talabiga ko‘ra 1–5.

3. `ish_mat/NN/yakuniy_xom.json` — yakuniy 100 ta test ro‘yxati, 5 × 20 (har darajada aniq 20 ta):
```json
{"daraja": 3, "tur": "Sabab-oqibat", "ms_turi": null, "savol": "...", "A": "...", "B": "...", "C": "...", "D": "...",
 "kalit": "C", "izoh": "...", "distraktor_izoh": "...", "bilim_elementi": "E02-07 — nomi", "be_idlar": ["E02-07", "E02-09"],
 "kognitiv": "tahlil", "manba_bet": "6–7", "audit_holati": "tahrirlandi", "asl_id": "trd_11_002#031"}
```
   - QAT’IY 1:1 BOG‘LANISH: har yakuniy savolning `asl_id` i bor va 100 ta asl savolning har biri aynan bir marta
     ishlatiladi. Saqlangan/tahrirlangan/ko‘chirilgan savol — o‘zining `asl_id` i bilan; almashtirilgan asl savol o‘rniga
     yozilgan yangi savol — o‘sha almashtirilgan asl savolning `asl_id` i bilan (yangi savol boshqa darajada bo‘lishi mumkin).
   - `audit_holati`: saqlandi (matn, variantlar, kalit, izoh mazmunan o‘zgarmagan; izohni boyitish va variant o‘rnini
     almashtirish mumkin) | tahrirlandi | ko‘chirildi (darajasi o‘zgardi; matn ham tahrirlangan bo‘lsa ham «ko‘chirildi») | almashtirildi.
   - `kognitiv`: eslash | tushunish | qo‘llash | tahlil | baholash.
   - `tur`: Fakt | Tushuncha | Sabab-oqibat | Xronologiya | Taqqoslash | Manba tahlili | Grafik/jadval | Qo‘llash
     («Masala» tarixda ishlatilmaydi).
   - `ms_turi` (faqat 5-darajada, aks holda null): manba (5 ta) | kop_faktli (5) | sabab_oqibat (4) | xronologik (3) | ziddiyat (3).
   - `bilim_elementi` — `be_idlar[0]` va uning nomi; `be_idlar` — savol tekshiradigan barcha elementlar (3–5-darajada odatda 2+).
   - `manba_bet` — darslik beti(lar)i, masalan "6" yoki "6–7".
   - Ixtiyoriy: 4–5-darajada tarixiy jadval tahlili uchun `"rasm": {"tur": "jadval", "ustunlar": [...], "qatorlar": [[...]]}`
     (shunda savolda «jadvalda berilgan» deyish mumkin). Faqat darslikdagi ma’lumotdan.

## Darajalar (masterprompt bo‘yicha)
1. OSON — eslash: sana, shaxs, voqea, atama, hujjat/tashkilot nomi. Bitta element. Distraktorlar bema’ni emas.
2. O‘RTA — tushunish: shaxs↔voqea, sana↔hodisa, davr↔islohot, termin mazmuni, ikki fakt bog‘liqligi.
3. MURAKKAB — qo‘llash/tahlil: bir nechta voqea xronologiyasi, sabab-oqibat, ikki davrni taqqoslash, islohot mazmuni
   va natijasi, bog‘liq hodisalardan xulosa. Kamida 2 element.
4. QIYIN — tahlil: murakkab xronologiya, jarayonlarni taqqoslash, jadval tahlili, fikrdagi mantiqiy xatoni topish,
   vaziyatdan xulosa, sabab–jarayon–natija zanjiri. Kamida ikki fikrlash amali; bitta sanani bilish yetmasin.
5. MS+ — tahlil/baholash: (manba) darslikdagi hujjat/nutq/qonun parchasini qisqa iqtibos qilib tahlil;
   (kop_faktli) ko‘p faktdan xulosa; (sabab_oqibat) murakkab sabab-oqibat; (xronologik) murakkab xronologik bog‘lanish;
   (ziddiyat) tarixiy fikrdagi xato/ziddiyatni topish. Konstruksiyalar turlicha bo‘lsin — faqat «qaysi fikrlar to‘g‘ri»
   shakli emas. Faqat eslash bilan yechiladigan savol 5-darajada qolmaydi (quyi darajaga ko‘chir yoki almashtir).
   Murakkablikni matnni uzaytirish bilan oshirma.

## Test sifati qoidalari
- Faqat darslik (va unga zid bo‘lmagan qo‘llanma) faktlari. Yangi sana, shaxs, qonun, raqam o‘ylab topilmaydi.
- 4 variant, bitta aniq to‘g‘ri. Distraktorlar bir jinsli, mavzu ichidan, uzunligi va grammatik shakli bir xil;
  to‘g‘ri javob eng uzun yoki eng batafsil bo‘lib ajralib qolmasin. «Barcha javoblar», «hech biri» — yo‘q.
- Variantlar o‘zaro mantiqan bog‘lanmasin («A va B to‘g‘ri» kabi variantlar yo‘q) — kalitlar keyin skript bilan
  muvozanatlanadi, variantlar o‘rni almashishi mumkin. Shu sabab IZOHDA VARIANT HARFLARINI TILGA OLMA
  («B variant noto‘g‘ri» emas, «1993-yil — bu …ning sanasi, shuning uchun mos emas» deb yoz).
  Raqamlangan fikrlar (1, 2, 3, 4) va «1, 3» kabi variantlar mumkin.
- Savol ≤ 300 belgi, variant ≤ 120 belgi (jadval `rasm` da bo‘lsa, savol qisqa qoladi).
- Savolda «darslikdagi», «qo‘llanmadagi», «rasmda», «jadvalda berilgan» (rasm maydonisiz) so‘zlari ishlatilmaydi
  («darslikka ko‘ra» mumkin, lekin ortiqcha ishlatma).
- Izoh: nega shu javob to‘g‘ri (1–3 jumla; 5-darajada 3–5 jumla — dalildan xulosagacha mulohaza zanjiri).
  `distraktor_izoh`: asosiy noto‘g‘ri variantlar nega noto‘g‘ri (qisqa; harflarsiz).
- Imlo: lotin; o‘ g‘ — ‘ (U+2018); tutuq — ’ (U+2019); ASCII ' va ` ishlatma; kirill harfi yo‘q (GKChP ruscha
  nomini savolga yozma). Tabiiy adabiy o‘zbek tili, tarjima ohangisiz.
- Takror: bir fakt bir xil kognitiv usulda ikki marta so‘ralmasin. Bir fakt turli darajada faqat ko‘nikma o‘zgarsa.
  Tahrirlangan va yangi savol asl bazadagi biror savol matni bilan so‘zma-so‘z bir xil bo‘lmasin.
- Boshqa mavzular faktlarini savolga kiritma (mavzu doirasida qol).

## Ish tartibi
1. `darslik.txt` ni to‘liq o‘qi (paragraflar va betlar), `qollanma.txt` ni o‘qi → `xarita.json`.
2. `asl.json` dagi 100 savolning har birini o‘quvchi kabi yechib ko‘r, darslik bilan solishtir, 12 mezon bo‘yicha
   baholab `audit.json` ni yoz. Ish katta — Python yordamida qism-qism yozishing mumkin (masalan avval
   `ish_mat/NN/qism_1.json` … `qism_5.json`, so‘ng birlashtir). Yordamchi skriptlarni `ish_mat/NN/` ichida saqla.
3. Qamralmagan A/B elementlar uchun almashtiriladigan savollar o‘rniga yangi savollar yoz; har darajada 20 ta bo‘lsin
   → `yakuniy_xom.json`. Avval A va B elementlar, sabab-oqibat, jarayon va davrlar; keyin C.
4. `python3 skript/yakunla.py NN` (tartiblaydi, kalitlarni 25/25/25/25 qiladi, ID beradi: NN-0D-SSS, audit.json ga
   yangi_id yozadi) → `python3 skript/tekshir_mavzu.py NN`. XATOLAR bo‘lsa — `yakuniy_xom.json`/`audit.json`/`xarita.json`
   ni tuzatib, yakunla.py + tekshir_mavzu.py ni qayta ishga tushir, toki «OK» bo‘lmaguncha. OGOHLANTIRISHLARni ko‘rib chiq
   (asosli bo‘lmasa tuzat).
5. «Bazada bor savol» faqat saqlangan/ko‘chirilgan asl savollar uchun ruxsat — tekshir_mavzu.py buni o‘zi ajratadi.
6. Oxirida o‘zing mustaqil tekshiruvchi sifatida yakuniy 100 savolni yana bir bor yechib chiq: kalit to‘g‘rimi,
   boshqa variant ham to‘g‘ri emasmi, fakt darslikdagi bilan bir xilmi.

## Yakuniy javobing (qisqa, 15 qatorgacha)
Mavzu NN: tekshir_mavzu.py natijasi; elementlar soni (A/B/C); dastlabki va yakuniy qamrov %;
qarorlar soni (SAQLASH/TAHRIRLASH/DARAJA/ALMASHTIRISH/MANBA); fakt xatolar soni; takrorlar soni;
hal etilmagan muammolar va manba ziddiyatlari.

## Qayta ishga tushish
Ish uzilib qolishi mumkin. Shuning uchun natijalarni erta va bosqichma-bosqich faylga yoz: avval `xarita.json`, keyin
`audit.json` (qism-qism bo‘lsa ham), keyin `qism_1.json`…`qism_5.json` (har daraja 20 ta), oxirida `yakuniy_xom.json`.
Ishni boshlashda `ish_mat/NN/` da oldingi urinishdan qolgan fayllar bo‘lsa — ularni tekshirib, davom ettir (qaytadan boshlama).
