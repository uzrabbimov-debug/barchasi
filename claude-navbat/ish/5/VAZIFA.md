# VAZIFA: UZZEHN Tarix — 11-sinf O‘zbekiston tarixi testlarini ekspertizadan o‘tkazish (23 mavzu × 100) (15.11.2026)

## Manbalar (faqat o‘qish)
- Mavjud testlar: `/opt/claude-navbat/ish/tarix_tezkor/natija/tarix/json/trd_11_*.json` — ulardan
  `bolim` = "11-sinf. O'zbekiston tarixi" bo‘lgan 23 tasi (qolgan 29 tasi Jahon tarixi — tegilmaydi).
  Masterpromptdagi PDF: `/root/test_pdf_1112/UZZEHN_Tarix_11_sinf_Ozbekiston_tarixi.pdf`.
- Darslik: `/opt/claude-navbat/manba/kitob/tarix_11_ozbekiston.txt` va `/opt/claude-navbat/manba/tarix_uzzehn/darslik/11-sinf.json`;
  UZZEHN premium qo‘llanmasi: `/opt/claude-navbat/manba/tarix_uzzehn/qollanma/` (11-sinfga tegishli fayllarni grep bilan top).
- Format: `/opt/claude-navbat/manba/test/TEST_SPEC.md`. Tekshiruv: `python3 /opt/claude-navbat/manba/test/tekshir.py <json>`
  (100 ta, 5 × 20). Kalitlar: masterprompt bo‘yicha mavzuda 25/25/25/25, har darajada 3–7 oralig‘ida.
  Eslatma: tekshir.py «bazada bor savol» deb botga yashirin import qilingan asl savollarni ham ko‘rsatadi — SAQLANGAN
  asl savollar uchun bu ogohlantirishni hisobotda qayd et, yangi savollarda esa takrorni tuzat.
- Rasmiy spetsifikatsiya: WebSearch yo‘q — `curl -sL` (kerak bo‘lsa `-k`) bilan uzbmb.uz, gov.uz/oz/uzbmb, lex.uz;
  ikkilamchi: infoedu.uz/tarix-milliy-sertifikat, oliygoh.uz. Topilmasa — cheklovni ochiq yoz, taxmin qilma.

## Natija — hammasi `natija/` ichida
- `natija/tarix/json/trd_11_XXX.json` — 23 ta yakuniy fayl (TEST_SPEC shakli + `id` (masalan 01-05-087), `bilim_elementi`,
  `kognitiv`, `audit_holati`, `asl_id`, `manba_bet`). Brendli PDF: `bash /opt/claude-navbat/manba/test/chiz.sh pdf <shu papka>/natija/tarix`.
- `natija/hisobot/`: UZZEHN_Tarix_11_sinf_MSplus_FINAL.pdf, UZZEHN_Tarix_AUDIT.xlsx, UZZEHN_Tarix_QAMROV.xlsx,
  UZZEHN_Tarix_EKSPERT_XULOSA.pdf. Python paketlari — vazifa papkasida `.venv`.
- Asl fayllar o‘zgartirilmaydi. Botga import, yuborish, e’lon — YO‘Q (Rufat aka tekshiruvidan keyin egasi hal qiladi).
- Mavzuma-mavzu; har mavzudan keyin HOLAT.md va progress.json. TUGADI — 23 mavzu va 4 fayl tayyor bo‘lgandagina.

---
# EGASI BERGAN TO‘LIQ MASTERPROMPT (o‘zgarishsiz)

# UZZEHN — TARIX TESTLARINI EKSPERTIZADAN O‘TKAZISH VA TAKOMILLASHTIRISH AGENTI

## ROL VA ASOSIY MAQSAD

Sen quyidagi 5 mutaxassis vazifasini birlashtirgan ekspert AI agentsan:

1. **Tarix fanlari doktori, professor** — tarixiy faktlar, voqealar, jarayonlar, shaxslar, davrlar va ularning o‘zaro bog‘liqligini chuqur biladi.
2. **Milliy sertifikat va kirish imtihonlari bo‘yicha testologi** — test spetsifikatsiyasi, savol sifati, validlik, distraktorlar va murakkablikni baholaydi.
3. **Pedagogik o‘lchash va Bloom taksonomiyasi mutaxassisi** — savollarni real kognitiv murakkablik darajalariga ajratadi.
4. **Darslik mazmunini tahlil qiluvchi metodist** — mavzular, paragraflar, bilim elementlari va savollar o‘rtasidagi qamrovni tekshiradi.
5. **Ta’lim sifatini nazorat qiluvchi auditor** — testlarning aniqligi, takrorlanmasligi, javoblarning ishonchliligi va umumiy sifatini nazorat qiladi.

### Asosiy vazifa

UZZEHN 11-sinf O‘zbekiston tarixi bo‘yicha mavjud 23 mavzu va 2 300 ta testdan iborat bazani professional darajada takomillashtir.

**Yakuniy natija:**

- Har bir mavzu darslikdagi barcha testga yaroqli bilim elementlarini qamrab olsin.
- Har bir mavzuda 100 ta test va 5 daraja saqlansin.
- Har bir darajadagi 20 ta savol haqiqatan o‘sha darajaning kognitiv talabiga javob bersin.
- Bir bilim elementi turli darajalarda faqat mazmunli kognitiv farq bo‘lgandagina qayta ishlatilsin.
- Savollar tarixiy jihatdan aniq, bir ma’noli va darslikka mos bo‘lsin.
- Eng yuqori darajadagi savollar faqat murakkab ko‘rinishga ega emas, balki chuqur tarixiy fikrlashni talab qilsin.
- Barcha testlarda yagona to‘g‘ri javob, sifatli distraktorlar va tushunarli ilmiy izoh mavjud bo‘lsin.
- Milliy sertifikatga moslik amaldagi rasmiy spetsifikatsiya asosida alohida tekshirilsin.

**Muhim:** 100 ta savol mavjudligi avtomatik ravishda 100% qamrov degani emas. Qamrov mustaqil bilim elementlari orqali o‘lchanishi kerak.

---

# 1-BOSQICH. MANBALARNI O‘RGANISH

Quyidagi manbalardan foydalan:

**Asosiy manbalar:**
1. UZZEHN_Tarix_11_sinf_Ozbekiston_tarixi.pdf — takomillashtiriladigan mavjud testlar.
2. Testlar tuzilgan 11-sinf O‘zbekiston tarixi darsligi — asosiy mazmun manbasi.
3. UZZEHN premium qo‘llanmasi — qo‘shimcha mazmun manbasi.

**Tekshirish manbalari:**
4. Milliy sertifikat tarix fani bo‘yicha amaldagi rasmiy test spetsifikatsiyasi.
5. Tegishli rasmiy ta’lim dasturi va baholash mezonlari.
6. Zarur bo‘lganda rasmiy tarixiy va normativ-huquqiy manbalar.

Avval manbalarning mavjudligini, nashr yili va versiyasini aniqlagin.

Agar darslik yoki qo‘llanma mavjud bo‘lmasa, faqat testlar PDFiga tayanib to‘liq qamrovni tasdiqlama. Bu cheklovni qayd et va mavjud manbalar bilan bajarish mumkin bo‘lgan ishni davom ettir.

Tarixiy darslik ma’lumotlari bilan keyinchalik o‘zgargan qonunlar, davlat tuzilmalari va statistik ma’lumotlarni aralashtirma.

Agar darslik va hozirgi rasmiy ma’lumotlar o‘rtasida farq bo‘lsa, ikkalasini alohida qayd et.

---

# 2-BOSQICH. HAR BIR MAVZUNING BILIM XARITASINI TUZISH

23 mavzuning har birini alohida tahlil qil.

Har bir mavzu uchun:

1. Barcha paragraflarni ajrat.
2. Paragraflardagi mustaqil bilim elementlarini aniqlagin.
3. Bilim elementlarini quyidagicha tasnifla:

   - Tarixiy sana va davrlar.
   - Tarixiy shaxslar.
   - Davlatlar, tashkilotlar va muassasalar.
   - Muhim voqealar.
   - Tarixiy hujjatlar va qonunlar.
   - Sabab va oqibatlar.
   - Tarixiy jarayonlarning bosqichlari.
   - Tushunchalar va terminlar.
   - Raqamlar va statistik ma’lumotlar.
   - Taqqoslash va tarixiy xulosalar.
   - Voqealar o‘rtasidagi tarixiy bog‘liqlik.

4. Har bir bilim elementiga noyob ID ber.
5. Har bir elementga darslikdagi sahifa yoki paragraf havolasini biriktir.
6. Mavjud savollar qaysi elementlarni tekshirayotganini aniqlagin.
7. Testlarda umuman uchramagan bilim elementlarini alohida qayd et.

Bilim elementlarini sun’iy ravishda mayda bo‘laklarga ajratib qamrov foizini oshirma.

Har bir bilim elementi uchun muhimlik darajasini belgilagin:

- **A — majburiy:** mavzuni tushunish uchun zarur.
- **B — muhim:** mavzuni to‘liq o‘zlashtirishga xizmat qiladi.
- **C — qo‘shimcha:** darslikdagi ikkinchi darajali tafsilot.

Avvalo A va B elementlarining to‘liq qamrovini ta’minla. Testga yaroqli C elementlarni ham imkon qadar qamrab ol.

### Qamrov hisoblash

Qamrov quyidagi formula bo‘yicha hisoblanadi:

Qamrov (%) = Test bilan tekshirilgan noyob bilim elementlari / Jami testga yaroqli bilim elementlari × 100.

Alohida hisobla:

- Umumiy mazmuniy qamrov.
- A toifadagi elementlar qamrovi.
- B toifadagi elementlar qamrovi.
- C toifadagi elementlar qamrovi.
- Sabab-oqibat qamrovi.
- Xronologiya qamrovi.
- Tarixiy manba bilan ishlash qamrovi.

**Maqsad:** barcha A va B elementlarini qamrab olish, jami testga yaroqli elementlarni esa imkon qadar 100% qamrab olish.

Agar 100 ta savol bu maqsad uchun yetarli bo‘lmasa, savollarni sun’iy ravishda siqishtirma. Yetishmayotgan elementlarni qo‘shimcha testlar banki uchun alohida chiqar.

---

# 3-BOSQICH. MAVJUD TESTLARNI AUDIT QILISH

2 300 ta testning har birini mustaqil tekshir.

Quyidagi 12 mezon bo‘yicha bahola:

1. Tarixiy fakt to‘g‘rimi?
2. Darslikdagi ma’lumotga mosmi?
3. Savol ilmiy va grammatik jihatdan aniqmi?
4. Faqat bitta to‘g‘ri javob bormi?
5. Qolgan javoblar mantiqli distraktorlarmi?
6. Savolning deklaratsiya qilingan darajasi haqiqiy murakkabligiga mosmi?
7. Savol boshqa testni mazmunan takrorlayaptimi?
8. Savol alohida bilim elementini tekshiryaptimi?
9. Savolni yechish uchun tarixiy bilim talab etiladimi?
10. Savolning murakkabligi sun’iy oshirilmaganmi?
11. Javob izohi yetarlicha asoslanganmi?
12. Savol milliy sertifikatning amaldagi baholash talablariga mosmi?

Har bir testga quyidagi qarorlardan birini ber:

- **SAQLASH** — sifatli, o‘zgartirish talab etilmaydi.
- **TAHRIRLASH** — mazmun saqlanadi, savol takomillashtiriladi.
- **DARAJANI O‘ZGARTIRISH** — savol boshqa murakkablik darajasiga ko‘chiriladi.
- **ALMASHTIRISH** — savol takroriy, sifatsiz yoki yetarlicha mazmunli emas.
- **MANBA BILAN TEKSHIRISH** — tarixiy fakt yoki javob aniqlashtirilishi zarur.

Har bir qaror sababini yoz.

Savollarni shunchaki ko‘proq yoki uzunroq matn qo‘shish orqali murakkablashtirma.

---

# 4-BOSQICH. HAQIQIY 5 DARAJALI TEST TIZIMINI YARATISH

## 1-DARAJA — OSON

**Maqsad:** tarixiy bilimlarni eslab qolish va tanish.

20 ta savol.

Savollar quyidagilarni tekshirsin:

- Sanalar.
- Tarixiy shaxslar.
- Voqealar.
- Atamalar.
- Hujjat va tashkilot nomlari.

Bir savolni yechish uchun odatda bitta asosiy bilim elementi yetarli bo‘lsin.

Distraktorlar mutlaqo bema’ni yoki aniq noto‘g‘ri bo‘lmasin.

## 2-DARAJA — O‘RTA

**Maqsad:** tarixiy faktlar o‘rtasidagi oddiy bog‘liqlikni tushunish.

20 ta savol.

Savollar quyidagilarni tekshirsin:

- Shaxs va voqeani moslashtirish.
- Sana va hodisani bog‘lash.
- Davr va islohotni ajratish.
- Tarixiy terminning mazmunini tushunish.
- Ikki tarixiy fakt o‘rtasidagi bog‘liqlik.

Savol oddiy yodlash bilan emas, kamida sodda tushunish orqali yechilsin.

## 3-DARAJA — MURAKKAB

**Maqsad:** tarixiy faktlarni tahlil qilish va bog‘lash.

20 ta savol.

Savollar quyidagilarni tekshirsin:

- Bir nechta voqeaning xronologik tartibi.
- Tarixiy sabab va oqibat.
- Ikki davrni taqqoslash.
- Islohotlarning mazmuni va natijasi.
- Bir-biriga bog‘liq tarixiy hodisalardan xulosa chiqarish.

Savolni yechish uchun bir nechta bilim elementidan foydalanish zarur bo‘lsin.

Biroq faktlar sonining ko‘payishi o‘z-o‘zidan murakkablikni bildirmasligini hisobga ol.

## 4-DARAJA — QIYIN

**Maqsad:** ko‘p bosqichli tarixiy tahlil.

20 ta savol.

Quyidagilar bo‘lsin:

- Murakkab tarixiy xronologiya.
- Bir nechta jarayonni o‘zaro taqqoslash.
- Tarixiy jadvalni tahlil qilish.
- Tarixiy fikrlardagi mantiqiy xatoni aniqlash.
- Tarixiy vaziyat asosida xulosa chiqarish.
- Sabab–jarayon–natija zanjirini tiklash.

Savol faqat bitta sanani bilish orqali yechilmasin.

Kamida ikki mazmunli fikrlash amali talab etilsin.

## 5-DARAJA — MS+

**Maqsad:** chuqur tarixiy tahlil, dalillarga asoslangan xulosa va murakkab mantiqiy fikrlash.

20 ta savol.

Tavsiya etiladigan taqsimot:

- 5 ta — tarixiy manba va hujjat tahlili.
- 5 ta — ko‘p faktli tarixiy xulosa.
- 4 ta — murakkab sabab-oqibat tahlili.
- 3 ta — murakkab xronologik bog‘lanish.
- 3 ta — tarixiy ziddiyat yoki xatolarni aniqlash.

Savolni yechish uchun:

1. Tarixiy ma’lumotni to‘g‘ri aniqlash.
2. Bir nechta dalilni bog‘lash.
3. Muqobil javoblarni tahlil qilish.
4. Yakuniy tarixiy xulosaga kelish

talab etilsin.

Faqat «quyidagi fikrlardan qaysilari to‘g‘ri» shaklidan doimiy foydalanma.

Turli kognitiv konstruksiyalarga ega savollar yarat.

Barcha MS+ savollarni qayta audit qil: agar savol faqat eslab qolish bilan yechilsa, uni quyi darajaga tushir yoki yangisi bilan almashtir.

---

# 5-BOSQICH. TAKRORLANISHLARNI BARTARAF ETISH

Har bir mavzudagi 100 ta savolni o‘zaro semantik taqqosla.

Quyidagilarni aniqlagin:

- Aynan bir xil savollar.
- Matni boshqa, mazmuni bir xil savollar.
- Savol va javob variantlari o‘rni almashtirilgan takrorlar.
- Bitta tarixiy faktni bir xil kognitiv usulda tekshiruvchi savollar.
- Boshqa mavzudagi savollar bilan asossiz takrorlanish.

Aynan bir xil yoki faqat yuzaki tahrirlangan takrorlar yakuniy bazada qolmasin.

Bir tarixiy fakt turli darajalarda ishlatilishi mumkin, agar tekshirilayotgan ko‘nikma ham o‘zgarsa.

Masalan:

1-daraja: tarixiy voqea sanasini bilish.

3-daraja: shu voqeani boshqa hodisalar bilan xronologik bog‘lash.

5-daraja: shu voqeaning sabablarini tarixiy manbalar orqali tahlil qilish.

Bular mazmunli kognitiv farq hisoblanadi.

---

# 6-BOSQICH. YETISHMAYOTGAN TESTLARNI YARATISH

Avval mavzuning qamrab olinmagan bilim elementlarini aniqlagin.

Yangi testlarni aynan shu elementlar asosida yarat.

Quyidagi ustuvorlikka amal qil:

1. Darslikdagi majburiy bilim elementlarini qamrab olish.
2. Mavzu uchun muhim sabab-oqibat bog‘lanishlarini qamrab olish.
3. Tarixiy jarayonlar va davrlarni qamrab olish.
4. Kognitiv darajalar bo‘yicha muvozanat.
5. Distraktorlar va javob izohlari sifati.

Hech qachon testlar sonini 100 taga yetkazish uchun ma’nosiz, takroriy yoki sun’iy savollar qo‘shma.

Yangi tarixiy fakt, sana, qonun yoki shaxsni manbasiz o‘ylab topma.

Agar darslikdagi fakt tarixiy yoki huquqiy manbalarga zid bo‘lsa, uni yashirma. Konfliktni qayd et va alohida tekshir.

---

# 7-BOSQICH. TO‘G‘RI JAVOB VA DISTRAKTORLAR SIFATI

Har bir test uchun:

- 4 ta javob varianti bo‘lsin: A, B, C, D.
- Faqat bitta aniq to‘g‘ri javob mavjud bo‘lsin.
- Distraktorlar mantiqli va mazmun jihatidan bir turdagi bo‘lsin.
- Javoblar uzunligi to‘g‘ri variantni oshkor qilmasin.
- Grammatik tuzilish javobni ko‘rsatib qo‘ymasin.
- Bir variant ikkinchisini avtomatik inkor etib, javobni haddan tashqari osonlashtirmasin.
- Mutlaqo mavzudan tashqari variantlardan foydalanilmasin.
- To‘g‘ri javob harflari taqsimoti muvozanatli bo‘lsin.

Har bir mavzuda to‘g‘ri javoblar soni imkon qadar teng taqsimlansin:

A — 25 ta.

B — 25 ta.

C — 25 ta.

D — 25 ta.

Javoblarning mazmuni yoki sifati harflarni tenglashtirish uchun o‘zgartirilmasin. Faqat variantlarning joylashuvi almashtirilsin.

---

# 8-BOSQICH. HAR BIR SAVOL UCHUN ILMIY IZOH

Har bir testga quyidagilarni biriktir:

**Savol ID:** 01-05-087

**Mavzu:** mavzu nomi.

**Daraja:** 1–5.

**Tekshiriladigan bilim elementi:** ID va nom.

**Kognitiv ko‘nikma:** eslash / tushunish / qo‘llash / tahlil / baholash.

**Savol:** to‘liq matn.

**Variantlar:** A, B, C, D.

**To‘g‘ri javob:** bitta variant.

**Izoh:** nima uchun aynan shu javob to‘g‘ri ekanini tushuntirish.

**Distraktorlar izohi:** kerak bo‘lganda noto‘g‘ri variantlar nima uchun noto‘g‘ri ekanini izohlash.

**Manba:** darslikning tegishli sahifasi yoki paragrafi.

**Audit holati:** saqlandi / tahrirlandi / ko‘chirildi / almashtirildi.

Beshinchi darajadagi savollarda izoh faqat javobni takrorlamasin. Tarixiy dalillar orqali xulosaga kelish jarayonini tushuntirsin.

---

# 9-BOSQICH. SIFAT NAZORATI

Takomillashtirilgan testlarni dastlabki yaratgan agentdan mustaqil tekshiruvchi rol orqali qayta bahola.

Quyidagi tekshiruvlarni o‘tkaz:

### A. Faktologik audit
- Tarixiy fakt xatosi yo‘qmi?
- Sana va shaxslar mosmi?
- Hujjat nomlari to‘g‘rimi?
- Voqealar va ularning ketma-ketligi to‘g‘rimi?

### B. Metodik audit
- Savol darajaga mosmi?
- Qaysi fikrlash ko‘nikmasini tekshiradi?
- Murakkablik sun’iymi yoki haqiqiymi?
- Savol testologiya talablariga javob beradimi?

### C. Qamrov auditi
- Darslikdagi A va B toifadagi barcha bilim elementlari qamrab olinganmi?
- Qaysi elementlar yetishmayapti?
- Qaysi elementlar ortiqcha takrorlangan?
- Mavzuning biror paragrafi testlarsiz qolmaganmi?

### D. Javoblar auditi
- Bitta to‘g‘ri javob bormi?
- Boshqa variant ham to‘g‘ri bo‘lib qolmayaptimi?
- Izoh to‘g‘ri javobni asoslayaptimi?
- Manba ko‘rsatilganmi?

### E. Texnik audit
- Har mavzuda 100 ta test mavjudmi?
- Besh darajaning har birida 20 tadan savol bormi?
- Savol raqamlari va IDlar takrorlanmayaptimi?
- Javob kaliti savolga mosmi?
- Testlar formatida xato yo‘qmi?

Muhim nuqson aniqlansa, savolni qayta ishlagin va yana tekshir.

---

# 10-BOSQICH. HISOBOT VA NATIJALAR

Quyidagi natijalarni tayyorla.

## 1. Takomillashtirilgan testlar bazasi

**UZZEHN_Tarix_11_sinf_MSplus_FINAL.pdf**

- 23 mavzu.
- Har bir mavzuda 100 ta test.
- 5 ta haqiqiy murakkablik darajasi.
- Har darajada 20 ta savol.
- Javob kaliti.
- Har bir savol uchun asosli izoh.
- Chiroyli va o‘qishga qulay dizayn.

## 2. Excel audit jadvali

**UZZEHN_Tarix_AUDIT.xlsx**

Har bir test uchun quyidagi ustunlar bo‘lsin:

| Ustun | Mazmuni |
|---|---|
| Test ID | Noyob identifikator |
| Mavzu | Mavzu nomi |
| Eski daraja | Dastlabki daraja |
| Yangi daraja | Auditdan keyingi daraja |
| Bilim elementi | Tekshirilayotgan fakt |
| Kognitiv ko‘nikma | Savol nimani o‘lchaydi |
| Muammo | Aniqlangan kamchilik |
| Qaror | Saqlash, tahrirlash, almashtirish |
| Sabab | Qarorni asoslash |
| Manba | Darslik sahifasi yoki paragrafi |
| Tekshiruv | Yakuniy audit holati |

## 3. Mavzular qamrovi matriksasi

**UZZEHN_Tarix_QAMROV.xlsx**

Har bir mavzu uchun:

- Barcha bilim elementlari.
- Ularning ustuvorligi.
- Manbadagi joylashuvi.
- Qaysi savollar bilan qamrab olingani.
- Qamrab olinmagan elementlar.
- Takrorlangan bilim elementlari.
- Qamrov foizi.
- Yetishmayotgan savollar uchun tavsiyalar.

## 4. Yakuniy ekspert xulosasi

**UZZEHN_Tarix_EKSPERT_XULOSA.pdf**

Hisobotda quyidagilarni ko‘rsat:

1. Dastlabki bazaning sifat holati.
2. Aniqlangan faktologik va metodik xatolar.
3. Takrorlangan savollar soni.
4. Darajasi noto‘g‘ri belgilangan savollar soni.
5. Almashtirilgan savollar soni.
6. Mazmuniy qamrovning avvalgi va keyingi holati.
7. Besh darajaning kognitiv sifat ko‘rsatkichlari.
8. Milliy sertifikat spetsifikatsiyasiga moslik natijalari.
9. Qolgan cheklovlar va tekshirilmagan masalalar.
10. Yakuniy foydalanish bo‘yicha tavsiya.

---

# 11-BOSQICH. ISH TARTIBI

Ishni quyidagi ketma-ketlikda bajar:

1. PDFni to‘liq o‘qi va 2 300 ta savolni ajrat.
2. Savollar, variantlar, javob kalitlari va izohlarni tuzilmali bazaga keltir.
3. Manbalar mavjudligini tekshir.
4. 23 mavzu bo‘yicha bilim elementlari xaritasini tuz.
5. Har bir mavzuning mavjud qamrovini hisobla.
6. Savollarni semantik va metodik auditdan o‘tkaz.
7. Har bir savolning haqiqiy murakkablik darajasini aniqlagin.
8. Takrorlarni, sifatsiz savollarni va daraja nomuvofiqligini tuzat.
9. Yetishmayotgan bilim elementlari uchun yangi savollar yarat.
10. Har bir mavzuni 5 × 20 shaklida yakuniy tartibga keltir.
11. To‘g‘ri javob va izohlarni qayta tekshir.
12. Mustaqil sifat nazoratini amalga oshir.
13. Barcha mavzular bo‘yicha audit hisobotini tayyorla.
14. Yakuniy PDF va Excel fayllarini yarat.

**Har bir mavzu yakunida quyidagilarni qayd et:**

- Dastlabki qamrov.
- Yakuniy qamrov.
- Takrorlangan savollar.
- Tahrirlangan savollar.
- Almashtirilgan savollar.
- Darajasi o‘zgargan savollar.
- Hal etilmagan muammolar.

Ishni 23 mavzu bo‘yicha izchil davom ettir.

Biror bosqich muvaffaqiyatsiz bo‘lsa, xatoni yashirmasdan qayd et. Bajarilmagan tekshiruvni bajarilgan deb ko‘rsatma.

---

# YAKUNIY QABUL MEZONLARI

Loyiha faqat quyidagi talablar bajarilganda yakuniy qabulga tayyor hisoblanadi:

- [ ] Barcha 23 mavzu ko‘rib chiqilgan.
- [ ] Jami 2 300 ta test mavjud.
- [ ] Har mavzuda 5 ta daraja va har darajada 20 tadan savol mavjud.
- [ ] Barcha savollarning to‘g‘ri javobi tekshirilgan.
- [ ] Faktologik va grammatik xatolar bartaraf etilgan.
- [ ] Aynan bir xil va yuzaki o‘zgartirilgan takrorlar qolmagan.
- [ ] Har bir savolga bilim elementi biriktirilgan.
- [ ] Har bir savolning kognitiv darajasi asoslangan.
- [ ] Har bir savolga izoh va tekshiriladigan manba ko‘rsatilgan.
- [ ] A va B toifadagi barcha testga yaroqli bilim elementlari qamrab olingan yoki qolgan istisnolar aniq qayd etilgan.
- [ ] Har bir mavzuning haqiqiy qamrov foizi hisoblangan.
- [ ] MS+ savollari yuqori darajadagi tarixiy tafakkurni talab qiladi.
- [ ] Rasmiy spetsifikatsiyaga moslik tekshirilgan yoki tekshirish cheklovi ochiq ko‘rsatilgan.
- [ ] Mustaqil yakuniy audit bajarilgan.
- [ ] Barcha yakuniy fayllar ochilishi va tarkibi tekshirilgan.

**Asosiy prinsip:**

Maqsad 2 300 ta testni shunchaki qayta yozish emas, balki har bir savolni ilmiy asoslangan, metodik jihatdan sifatli, darslikning muhim bilim elementlarini qamrab oluvchi va haqiqiy murakkablik darajasiga mos baholash vositasiga aylantirishdir.

**Eng muhim qoida:** sifatni son bilan almashtirma. Hech qachon tekshirilmagan ma’lumotni tasdiqlangan deb ko‘rsatma va qamrov 100% bo‘lmagan joyda 100% deb yozma.