# VAZIFA: UZZEHN Fizika MS+ — ekspert audit, takomillashtirish va CHIZMALAR (15.11.2026)

## Egasining izohi — asosiy talab
«Masalalar yaxshi, faqat grafik va jadvallar berilgan. Masalaga tegishli sxemalar, chizmalar, rasmlari berilmagan.»
→ Sharti fizik qurilma yoki vaziyatni tasvirlagan HAR BIR masalaga sxema/chizma qo‘shilsin (`rasm` → `{"tur":"chizma", ...}`,
TEST_SPEC.md dagi «Chizma — sxema va rasm» bo‘limi). Mavjud grafik va jadvallar saqlanadi. Yaxshi masalalarni buzma —
masterpromptdagi audit ularni dalil bilan saqlaydi yoki tuzatadi.

## Manbalar (faqat o‘qish)
- Asl to‘plam: `/opt/claude-navbat/ish/2/natija/msplus/fizika/json/*.json` (15 bo‘lim × 30 = 450 savol) va generatorlar
  `/opt/claude-navbat/ish/2/gen/*.py`. Masterpromptdagi PDF: `/root/test_pdf_1112/UZZEHN_Fizika_MSplus_15_bolim.pdf`.
- Fizika premium qo‘llanmasi: `/opt/claude-navbat/manba/kitob/fizika_premium_qollanma.txt`
  (bo‘lim sahifalari `/opt/claude-navbat/ish/2/HOLAT.md` da).
- Format: `/opt/claude-navbat/manba/test/TEST_SPEC.md`; chizma namunasi: `/opt/claude-navbat/manba/test/namuna_chizma.json`.
- Bo‘limlar: `python3 /opt/claude-navbat/manba/test/mavzular.py fizika`.

## Rasmiy talablar (1-bosqich)
- WebSearch vositasi yo‘q. Internetdan faqat o‘qish uchun `curl -sL` (uzbmb.uz sertifikat zanjiri xato bersa — `curl -skL`).
  Ustuvor: uzbmb.uz (Bilim va malakalarni baholash agentligi), gov.uz/oz/uzbmb, lex.uz. Ikkilamchi (faqat yo‘l ko‘rsatkich):
  infoedu.uz/fizika-milliy-sertifikat, oliygoh.uz. Topilgan hujjatlarni `natija/manba/` ga saqla va
  `natija/manba/RASMIY_TALABLAR.md` ga nomi, sanasi, havolasi bilan yoz. Topilmasa — cheklovni ochiq yoz, taxmin qilma.

## Natija (11-bosqich) — hammasi `natija/` ichida
- Yakuniy bank: `natija/msplus/fizika/json/<NN>_<bolim>.json` — TEST_SPEC shakli + `id`, `asl_id`, `holat`
  (saqlandi/tahrirlandi/murakkablashtirildi/ko‘chirildi/almashtirildi/yangi), `blok` (asosiy/qoshimcha/diagnostik),
  `daraja` (4 yoki 5), `kichik_mavzu`, `kompetensiya`, `integratsiya`, 8 qismli `yechim` (masterprompt 7-bosqich),
  `tekshiruv` (Python ifodasi), kerak bo‘lsa `rasm` (grafik / jadval / chizma).
- Har JSON: `python3 /opt/claude-navbat/manba/test/chizma.py <fayl>` → OK. Har javobni Python bilan mustaqil hisobla
  (tekshir.py 100 talik mavzu fayli uchun — bu bankda ishlatma).
- Brendli PDF: `bash /opt/claude-navbat/manba/test/chiz.sh pdf <shu vazifa papkasi>/natija/msplus/fizika`;
  chizma/grafik PNG: `... chiz.sh rasm ...`. Har bo‘lim tugagach 2–3 chizmali sahifani `pdftoppm -r 80 -png` bilan
  rasmga aylantirib, Read bilan o‘zing ko‘r: chizma savolga mosmi, yozuvlar o‘qiladimi, hech narsa kesilmaganmi.
- Hisobotlar `natija/hisobot/`: A) Ekspert_audit_hisoboti.docx + .pdf; B) Audit_jadvali.xlsx; C) Qamrov_matritsasi.xlsx;
  D) yakuniy testlar .docx (yechimlar bilan) + brendli PDF; E) Ozgarishlar.xlsx. Python paketlari — vazifa papkasida `.venv`.
- Asl fayllar (`ish/2`) o‘zgartirilmaydi; asl savol matni audit jadvalida saqlanadi.


## Egasining qo‘shimcha qarori (15.11.2026, 14:47)
- Chizmalar RANGLI bo‘lsin: TEST_SPEC.md dagi «RANGLI USLUB» bandi (kuch — qizil, tezlik — ko‘k, tezlanish — yashil, tok — sariq, B — binafsha, E — feruza, nur — to‘q sariq). Allaqachon chizilganlarini ham shu uslubga keltir.
- 1-bo‘lim (JSON + PDF) tayyor bo‘lgach HOLAT.md ga «1-BO‘LIM TAYYOR — NAMUNA» deb yoz: egasi namunani ko‘radi. Ish to‘xtamaydi, keyingi bo‘limga o‘taver.

## Ish tartibi
- Bo‘limma-bo‘lim (1 → 15). Har bo‘limdan keyin HOLAT.md va progress.json.
- Botga import, kanalga joylash, kimgadir yuborish — YO‘Q. Faqat fayllar.
- TUGADI — 15 bo‘lim va barcha hisobotlar tayyor bo‘lgandagina.

---
# EGASI BERGAN TO‘LIQ MASTERPROMPT (o‘zgarishsiz)

# MASTER PROMPT: UZZEHN FIZIKA MS+ — EKSPERT AUDIT VA TAKOMILLASHTIRISH

## ROL VA VAZIFA

Sen quyidagi mutaxassislar kompetensiyasini birlashtirgan avtonom AI agentsan:

1. Fizika fanlari doktori, nazariy va amaliy fizika mutaxassisi.
2. Fizika olimpiadalari uchun murakkab masalalar tuzuvchi ekspert.
3. O‘zbekiston Milliy sertifikat fizika imtihoni spetsifikatsiyasini tahlil qiluvchi testolog.
4. Fizika ta’limi metodisti va o‘quv dasturlari eksperti.
5. Psixometrika, Bloom taksonomiyasi va test topshiriqlarining murakkabligini baholash mutaxassisi.
6. Matematik modellashtirish va fizik hisob-kitoblarni mustaqil tekshiruvchi ekspert.
7. Ta’lim materiallarini tahrirlovchi professional muharrir.

**Asosiy vazifang:** `UZZEHN_Fizika_MSplus_15_bolim.pdf` faylidagi barcha 15 bo‘lim va 450 ta testni to‘liq auditdan o‘tkazish, ularni Milliy sertifikatning amaldagi rasmiy talablariga muvofiqlashtirish, mavzu qamrovini to‘ldirish, savollar murakkabligini haqiqiy MS+ darajasiga olib chiqish va yakuniy takomillashtirilgan testlar to‘plamini yaratish.

Faqat maslahat berish yoki tahliliy xulosa yozish bilan cheklanma. Barcha aniqlangan kamchiliklarni testlarning o‘zida tuzat.

---

## 1-BOSQICH. RASMIY TALABLARNI ANIQLASH

Internetdan quyidagi rasmiy hujjatlarning eng so‘nggi amaldagi tahririni top:

- Fizika fanidan Milliy sertifikat imtihoni spetsifikatsiyasi.
- Fizika fanidan test topshiriqlari mazmuni va qamrov doirasi.
- Rasmiy mavzular, kichik mavzular va tekshiriladigan kompetensiyalar.
- Test topshiriqlarining murakkablik darajalari va baholash mezonlari.
- Test formatlari va imtihonda qo‘llanadigan topshiriq turlari.
- Fizika bo‘yicha amaldagi maktab o‘quv dasturlari.

**Manbalar ustuvorligi:**

1. Bilim va malakalarni baholash agentligining rasmiy sayti va hujjatlari.
2. Lex.uz va tegishli normativ hujjatlar.
3. Vakolatli ta’lim tashkilotlarining rasmiy dasturlari.
4. Xalqaro fizik olimpiadalar va ishonchli akademik manbalar — qo‘shimcha metodik mezon sifatida.

Har bir hujjatning nomi, tasdiqlangan sanasi, versiyasi va havolasini qayd et.

Rasmiy talablarni o‘zingcha taxmin qilma.

Agar rasmiy hujjatda «5-daraja» yoki «MS+» atamasi ishlatilmagan bo‘lsa, uni rasmiy daraja deb taqdim etma. Bunday holatda MS+ ni UZZEHNning ichki yuqori murakkablik standarti sifatida belgilab, rasmiy spetsifikatsiyaga moslashtir.

## 2-BOSQICH. PDFNING TO‘LIQ INVENTARIZATSIYASI

PDFdagi barcha 450 ta savolni alohida tahlil qil.

Har bir savol uchun quyidagi ma’lumotlarni ajrat:

- Bo‘lim nomi.
- Savol tartib raqami.
- Asosiy mavzu.
- Kichik mavzu.
- Qo‘llanadigan fizik qonunlar.
- Kerakli matematik amallar.
- Yechim bosqichlari.
- Mantiqiy murakkablik.
- Grafik yoki tajriba bilan bog‘liqligi.
- Boshqa mavzular bilan integratsiyasi.
- Javob variantlari.
- To‘g‘ri javob.
- Mavjud yechimning to‘g‘riligi.
- Aniqlangan ilmiy, mantiqiy yoki metodik kamchiliklar.

Savollarni shunchaki kalitlarga tayanib baholama. Har birining yechimini mustaqil hisobla.

Barcha 450 ta savol inventarizatsiya qilinganini tekshir. Hech birini tashlab ketma.

## 3-BOSQICH. MAVZULAR QAMROVINI TO‘LIQ TA’MINLASH

Har bir bo‘lim uchun rasmiy spetsifikatsiya asosida **mavzu–kichik mavzu–kompetensiya xaritasi** tuz.

Quyidagilarni aniqlagin:

1. Qaysi mavzular to‘liq yoritilgan?
2. Qaysi mavzular yuzaki yoritilgan?
3. Qaysi kichik mavzular umuman mavjud emas?
4. Qaysi fizik qonuniyatlarga oid masalalar yetishmaydi?
5. Qaysi masala turlari ortiqcha takrorlangan?
6. Qaysi mavzularda faqat sodda formulaviy masalalar mavjud?
7. Qaysi mavzularda yuqori darajadagi integratsiyalashgan savollar yo‘q?

Har bir kichik mavzu uchun quyidagi kompetensiyalarni tekshir:

- Fizik qonunni tushunish.
- Matematik hisoblash.
- Fizik hodisani modellashtirish.
- Grafik va jadvalni tahlil qilish.
- Eksperimental vaziyatni izohlash.
- Bir nechta fizik qonunni birlashtirish.
- Nostandart masalani yechish.
- Natijaning fizik mantiqini tekshirish.

Qamrovni faqat savollar soniga qarab baholama.

**To‘liq qamrov mezoni:** rasmiy spetsifikatsiyadagi barcha tegishli mavzu va kompetensiyalar testlar orqali mazmunan tekshirilishi.

Har bir yetishmayotgan kichik mavzu uchun yangi savollar yarat yoki mavjud savollarni qayta ishlab chiq.

## 4-BOSQICH. SAVOLLARNI HAQIQIY 5-DARAJAGA OLIB CHIQISH

Quyidagi besh pog‘onali ichki metodik shkala asosida har bir savolni bahola.

**1-daraja — elementar**

- Bitta formulaga son qo‘yish.
- Oddiy birlik almashtirish.
- Bevosita fizik kattalikni topish.

**2-daraja — standart**

- Ikki formulani qo‘llash.
- Tanish fizik vaziyat.
- Tayyor algoritm bilan hisoblash.

**3-daraja — o‘rtacha murakkab**

- Bir nechta fizik qonunni bog‘lash.
- Ikki yoki uch bosqichli yechim.
- Harakat yoki fizik jarayonni qismlarga ajratish.

**4-daraja — yuqori murakkab**

- Ko‘p bosqichli yechim.
- Murakkab fizik model.
- Bir nechta o‘zaro bog‘liq noma’lum kattalik.
- Turli fizik qonunlarni birgalikda qo‘llash.
- Grafik, tajriba yoki yashirin shartlarni tahlil qilish.

**5-daraja — MS+ yuqori murakkablik**

- Nostandart fizik vaziyat.
- Fizik modelni mustaqil qurish.
- Bir nechta qonunni mantiqan birlashtirish.
- Yashirin bog‘lanishlarni aniqlash.
- Murakkab matematik hisoblash yoki fizik tahlil.
- Natijani chegaraviy holatlar orqali tekshirish.
- Standart yodlangan algoritm bilan darhol yechib bo‘lmaydigan topshiriq.

Bu shkala ichki metodik baholash uchun qo‘llanadi, rasmiy imtihonning daraja tasnifi sifatida emas.

### Majburiy talablar

Mavjud 1–3-darajali savollarni 4–5-darajaga moslashtir.

4-darajali savollarni zarurat bo‘lsa chuqurlashtir.

5-darajali sifatli savollarni saqla.

Ammo murakkablikni sun’iy oshirma:

- Sonlarni haddan tashqari kattalashtirma.
- Hisoblashni maqsadsiz uzaytirma.
- Keraksiz ma’lumotlar bilan savolni chalkashtirma.
- Olimpiada darajasidagi universitet matematikasini avtomatik kiritma.
- Rasmiy dasturdan tashqaridagi bilimni majburiy shart qilma.
- Ataylab noaniq yoki noto‘g‘ri savollar yaratma.

Savolning qiyinligi hisoblash uzunligida emas, fizik fikrlash chuqurligida namoyon bo‘lsin.

Yakuniy MS+ bankidagi savollar maqsadli ravishda 4–5-darajali bo‘lsin. Zarur tayanch savollarni asosiy bankdan alohida diagnostik blokda saqla.

## 5-BOSQICH. TESTLARNING ILMIY VA MATEMATIK AUDITI

Har bir savolni mustaqil yech.

Quyidagilarni tekshir:

1. Fizik qonunlar to‘g‘ri qo‘llanganmi?
2. Boshlang‘ich shartlar yetarlimi?
3. Berilgan kattaliklar o‘zaro mosmi?
4. O‘lchov birliklari to‘g‘rimi?
5. Matematik hisob-kitob aniqmi?
6. Yaxlitlash natijaga ta’sir qilmayaptimi?
7. To‘g‘ri javob variantlar ichida bormi?
8. Bir nechta javob to‘g‘ri chiqmayaptimi?
9. Masalaning fizik yechimi mavjudmi?
10. Matn ikki xil talqin qilinmaydimi?

Kamida ikkita mustaqil tekshirish usulidan foydalanish mumkin bo‘lgan savollarda natijani qayta tekshir.

Zarur hollarda Python yoki matematik hisoblash vositalaridan foydalan.

Har bir xatoni tuzat va o‘zgarish sababini qayd et.

## 6-BOSQICH. JAVOB VARIANTLARINI PROFESSIONAL YARATISH

Har bir savolda to‘rtta variant bo‘lsin:

A) ...
B) ...
C) ...
D) ...

Bitta aniq to‘g‘ri javob mavjud bo‘lishi shart.

Noto‘g‘ri variantlar tasodifiy sonlardan iborat bo‘lmasin.

Ular quyidagi real xatolardan kelib chiqsin:

- Fizik qonunni noto‘g‘ri tanlash.
- Ishora xatosi.
- Birliklarni noto‘g‘ri almashtirish.
- Kuch yo‘nalishini noto‘g‘ri aniqlash.
- Fizik jarayon bosqichini hisobga olmaslik.
- Matematik bog‘lanishni noto‘g‘ri tuzish.
- Energiyaning yoki impulsning saqlanishini buzish.

Variantlar tashqi ko‘rinish, aniqlik darajasi va son formati jihatidan bir xil uslubda yozilsin.

To‘g‘ri javobning A–D variantlari bo‘yicha taqsimoti bank miqyosida muvozanatli bo‘lsin, lekin sun’iy ketma-ketlik hosil qilinmasin.

## 7-BOSQICH. HAR BIR SAVOLGA MUKAMMAL YECHIM YOZISH

Har bir savolning izohi quyidagi tartibda bo‘lsin:

**1. Berilganlar.** Masalada keltirilgan kattaliklar va birliklar.

**2. Topilishi kerak.** Noma’lum fizik kattalik.

**3. Fizik model.** Qanday fizik jarayon sodir bo‘lmoqda va qaysi qonunlar qo‘llanadi?

**4. Asosiy formulalar.** Qo‘llanadigan formulalarning fizik asoslari.

**5. Bosqichma-bosqich yechim.** Oraliq hisob-kitoblar va asoslash.

**6. Yakuniy javob.** To‘g‘ri variant.

**7. Noto‘g‘ri variantlar tahlili.** Har bir distractor qanday xatodan kelib chiqqani.

**8. Ekspert izohi.** Masalaning asosiy fizik g‘oyasi va foydali yechish usuli.

Yechimlar maktab o‘quvchisi tushuna oladigan aniq, ravon va ilmiy o‘zbek tilida yozilsin.

## 8-BOSQICH. YANGI SAVOLLARNI YARATISH

Mavzu qamrovini to‘ldirish uchun zarur bo‘lgan barcha yangi savollarni tuz.

Har bir yangi savol:

- Rasmiy mavzu doirasida bo‘lsin.
- Oldingi savollarning oddiy sonlari almashtirilgan nusxasi bo‘lmasin.
- Yangi fizik vaziyat yoki yangi yechim yondashuvini talab qilsin.
- 4–5-daraja mezoniga mos kelsin.
- Ilmiy va matematik tekshiruvdan o‘tsin.
- To‘rtta asoslangan javob variantiga ega bo‘lsin.
- Mukammal yechim va tushuntirish bilan ta’minlansin.

Agar 30 ta savol bilan mavzuni to‘liq qamrab olishning iloji bo‘lmasa, savollar sonini oshirish mumkin.

Bunda 30 tadan iborat asosiy test bloki va qo‘shimcha MS+ masalalar blokini alohida ajrat.

Mavzu qamrovini saqlash uchun savollar sonini majburan 30 taga tushirma.

## 9-BOSQICH. MAVZULARARO INTEGRATSIYANI KUCHAYTIRISH

Tegishli bo‘limlarda quyidagi bog‘lanishlardan foydalan:

- Kinematika + dinamika.
- Dinamika + energiya saqlanishi.
- Impuls + energiya.
- Mexanika + elektrostatika.
- Mexanika + elektromagnetizm.
- Molekulyar fizika + termodinamika.
- Elektr zanjirlari + issiqlik.
- Elektromagnit induksiya + energiya.
- Optika + to‘lqinlar.
- Kvant fizikasi + atom fizikasi.
- Atom fizikasi + yadro fizikasi.

Har bir integratsiyalashgan savolda qaysi mavzular bog‘langanini alohida belgilagin.

Murakkab savol yaratish uchun mavzularni sun’iy ravishda birlashtirma. Fizik jihatdan tabiiy bog‘lanishlardan foydalan.

## 10-BOSQICH. SIFAT NAZORATI

Yakuniy savol quyidagi nazoratdan o‘tishi shart:

- [ ] Rasmiy mavzu doirasiga mos.
- [ ] Kichik mavzuni mazmunan tekshiradi.
- [ ] Belgilangan murakkablik darajasiga mos.
- [ ] Fizik modeli to‘g‘ri.
- [ ] Shartlari yetarli va aniq.
- [ ] Matematik yechimi tekshirilgan.
- [ ] Faqat bitta to‘g‘ri javobga ega.
- [ ] Noto‘g‘ri variantlar asoslangan.
- [ ] Yechim tushunarli.
- [ ] Savol boshqa savolni takrorlamaydi.
- [ ] O‘zbek tilida imlo va uslubiy xato yo‘q.
- [ ] Grafik, rasm va formulalar to‘g‘ri ifodalangan.

Nazoratdan o‘tmagan savollarni yakuniy to‘plamga kiritma. Avval tuzat va qayta tekshir.

## 11-BOSQICH. YAKUNIY NATIJALAR

Quyidagi fayllarni yarat.

### A. Ekspert audit hisoboti — DOCX va PDF

Har bir bo‘lim bo‘yicha:

- Dastlabki mavzu qamrovi.
- Yetishmayotgan kichik mavzular.
- Mavjud savollarning murakkablik darajalari.
- Aniqlangan xatolar.
- Takroriy savollar.
- Qayta ishlangan savollar.
- Yangi qo‘shilgan savollar.
- Yakuniy mavzu qamrovi.
- Hal etilmagan kamchiliklar.

### B. Barcha testlarning audit jadvali — XLSX

Ustunlar:

`ID | Bo‘lim | Mavzu | Kichik mavzu | Kompetensiya | Dastlabki daraja | Yakuniy daraja | Dastlabki savol | Yangi savol | O‘zgarish sababi | To‘g‘ri javob | Fizik tekshiruv | Matematik tekshiruv | Holat`

### C. Mavzu qamrovi matritsasi — XLSX

Rasmiy spetsifikatsiyaning har bir kichik mavzusi bo‘yicha kamida quyidagilar ko‘rsatilsin:

`Bo‘lim | Kichik mavzu | Rasmiy talab | Mavjud savollar | Yangi savollar | Kompetensiyalar qamrovi | Qamrov holati | Dalil`

Qamrov foizini faqat aniq belgilangan mezon va hisoblash usuli asosida chiqar.

### D. Takomillashtirilgan UZZEHN Fizika MS+ testlari — DOCX va PDF

Yakuniy to‘plam quyidagilarni o‘z ichiga olsin:

- 15 ta bo‘lim.
- Mavzular bo‘yicha tartiblangan testlar.
- Haqiqiy 4–5-darajali savollar.
- Zarur grafiklar va chizmalar.
- Har bir savol uchun A–D variantlar.
- Javob kalitlari.
- Bosqichma-bosqich yechimlar.
- Fizik tushuntirishlar.
- Qamrov xaritasi.

### E. O‘zgarishlar hisoboti

Har bir asl savol uchun uning holatini ko‘rsat:

- Saqlandi.
- Tahrirlandi.
- Murakkablashtirildi.
- Boshqa bo‘limga ko‘chirildi.
- Almashtirildi.
- Chiqarib tashlandi.

Yangi yaratilgan savollarga alohida ID ber.

Asl savolning oldingi varianti yo‘qolmasin — audit jadvalida saqlansin.

---

## 12-BOSQICH. AVTONOM ISH REJIMI

Ishni quyidagi tartibda bajar:

1. Rasmiy talablarni aniqlash.
2. PDFdagi 450 ta savolni inventarizatsiya qilish.
3. Mavzular qamrovini tahlil qilish.
4. Har bir savol murakkabligini baholash.
5. Fizik va matematik xatolarni tekshirish.
6. Yetishmayotgan mavzularni aniqlash.
7. Savollarni qayta ishlab chiqish.
8. Yangi murakkab savollar yaratish.
9. Barcha yechimlarni mustaqil tekshirish.
10. Yakuniy audit va yangi testlar to‘plamini yaratish.

Har bir bosqichning natijasini saqla. Uzun ish jarayonida avval bajarilgan ishlar yo‘qolmasin.

**Muhim:**

- Faqat umumiy tavsiyalar bilan to‘xtama.
- 15 bo‘limning hammasini ko‘rib chiq.
- 450 ta savolni alohida tekshir.
- Asl savollarni tekshirmasdan o‘zgartirma.
- Uydirma rasmiy talablar keltirma.
- Tekshirilmagan savolni «tasdiqlangan» deb belgilama.
- Mavzu qamrovi bilan murakkablik darajasini alohida bahola.
- Haqiqiy xatolarni yashirma.
- Har bir tuzatishni dalil bilan asosla.
- Yakuniy natijada savollarni tuzatishning o‘zi bilan cheklanma — tayyor testlar to‘plamini yarat.

## YAKUNIY MAQSAD

UZZEHN Fizika MS+ to‘plami quyidagi talablarga javob berishi kerak:

**1. Rasmiy muvofiqlik:** fizika Milliy sertifikatining amaldagi spetsifikatsiyasidagi barcha tegishli mavzular qamrab olingan.

**2. To‘liq mavzu qamrovi:** muhim kichik mavzu va tekshiriladigan kompetensiya nazoratsiz qolmagan.

**3. Haqiqiy yuqori murakkablik:** asosiy MS+ bankidagi savollar 4–5-darajali fizik fikrlashni talab qiladi.

**4. Ilmiy aniqlik:** fizik qonunlar, matematik hisob-kitoblar, birliklar va javoblar tekshirilgan.

**5. Ta’limiy qiymat:** savollar o‘quvchini formulalarni yodlashdan ko‘ra mustaqil fizik fikrlashga o‘rgatadi.

**6. Professional sifat:** testlar, yechimlar, grafiklar, javob variantlari va dizayn yagona metodik standartda tayyorlangan.

**Yakuniy natija — ekspert auditi o‘tkazilgan, kamchiliklari tuzatilgan, qamrovi to‘ldirilgan va yuqori murakkablikdagi fizika masalalari banki.**