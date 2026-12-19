# «Fizika milliy sertifikat savollari» — ajratish hisoboti

**Manba:** `mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/
Fizika kitoblar/Fizika Milliy sertifikat savollari.-разблокирован.pdf`
Muallif: Nurmatov Sohibjon (Pop tumani 9-maktab). 83 bet, LaTeX'da terilgan.
**Sana:** 06.09.2026 · **Vosita:** `tools/qbank/nurmatov_ajrat.py`
**Chiqish:** `tasks/nurmatov/xom_savollar.json`

Bu — **1-bosqich (ajratish)** hisoboti. Yechish va tasniflash hali
boshlanmagan; bazaga hech narsa yozilmagan.

## 1. Sanoq solishtiruvi (29-band)

| | |
|---|---|
| Ajratilgan savol | **651** |
| Bo'limlar | **16** (mundarijadagi hammasi) |
| Raqam uzilishi | **0** |
| Takror raqam | **0** |
| Yo'qotilgan test | **0** |

Solishtiruv usuli: manbada raqamlash har bo'lim ichida `1..N` uzluksiz
ketadi. Shuning uchun **uzilishning o'zi yo'qotilgan testni bildiradi** —
alohida qo'lda sanashga hojat yo'q, tekshiruv o'z-o'zini isbotlaydi.
Bu shart `tests/qbank/test_nurmatov_ajrat.py::test_raqamlar_uzluksiz`
da qulflangan.

| Bo'lim | Soni |
|---|---:|
| Kinematika | 34 |
| Dinamika | 37 |
| Saqlanish qonunlari | 36 |
| Statika | 9 |
| Bosim. Gidro va aerodinamika | 37 |
| Mexanik tebranishlar va to'lqinlar | 26 |
| Molekulyar fizika | 52 |
| Termodinamika | 32 |
| Elektrostatika | 41 |
| O'zgarmas tok qonunlari | 70 |
| Elektromagnetizm | 78 |
| Optika va yorug'likni to'lqin xossalari | 47 |
| Nisbiylik nazariyasi va kvant fizikasi | 33 |
| Atom va yadro fizikasi | 28 |
| 33-35 -savollar (moslashtirish) | 24 |
| Ochiq savollar | 67 |
| **Jami** | **651** |

Savol turi bo'yicha: 559 ta to'rt variantli, 24 ta moslashtirish (A–F),
67 ta ochiq savol, 1 ta variantsiz (manba nuqsoni, 4-bandga qarang).
147 tasining chizmasi bor.

## 2. TO'SIQ: manbada javob kaliti YO'Q

Butun kitob bo'yicha qidirildi — javob kaliti jadvali **umuman yo'q**.
«Ochiq savollar» bo'limidagi 64 ta «Javob :» qatori — o'quvchi
to'ldirishi uchun qo'yilgan bo'sh joy.

Buning oqibati aniq bo'lsin:

* 13-band bo'yicha har bir javob **mustaqil yechib topiladi**;
* lekin solishtirib ko'radigan **mustaqil manba yo'q** — javob faqat
  hisobga tayanadi;
* 15-band shu sababli tez-tez ishlaydi: hisob natijasi A–D orasida
  bo'lmasa, soxta harf tanlanmaydi, `DIQQAT` belgisi qo'yiladi.

## 3. Ajratishning ishlash usuli

Matn oqimi emas, **joylashuv** bo'yicha ajratiladi. `get_text()` grafik
o'qidagi raqamlarni savol matniga aralashtirib yuboradi:

> «... o'zgarishi tasvirlangan. 0 10 20 30 40 v, m/s t, s A B C»

Bunday matn 1-band talabini buzadi. Shuning uchun har qator o'z
o'lchami va koordinatasi bilan olinadi:

| Element | Alomat (o'lchangan) |
|---|---|
| Savol boshi | 12 pt, `x < 50` |
| Matn davomi | 12 pt, `x ≈ 57,6` |
| Variant | `A)`…`F)` |
| Bo'lim sarlavhasi | 14,3 pt |
| Grafik yorlig'i | 9,8 pt, yoki chizma yonidagi qisqa matn |
| Suv belgisi / futer | 62–89 pt / telefon qatori |

Yorliqlar o'chirilmaydi — ular `chizma_yorliq` maydonida **joyi bilan**
saqlanadi, chunki 9-band bo'yicha grafikni qayta chizishda aynan shu
koordinatalar kerak bo'ladi.

## 4. Manbadagi nuqsonlar (TUZATILMAGAN, faqat belgilangan)

27-band bo'yicha manba xatosi tuzatilmaydi, faqat belgilanadi:

| Joy | Nuqson |
|---|---|
| 19-bet, 24-savol | Variant harflari `A, C, C, D` — B o'rniga C yozilgan |
| 67-bet, 27-savol | Variant harflari `A, B, C, B` — D o'rniga B yozilgan |
| 56-bet, 62-savol | Javob variantlari **umuman berilmagan**, faqat chizma bor |
| 23 ta savol | Ildiz belgisi PDF'da alohida bo'lak — matnda `√ √ 2 2` bo'lib qoladi |
| 5 ta savol | Indeks/daraja alohida bo'lak (izotop massa soni: `²⁰⁹₈₄Po`) |

Oxirgi ikkitasi — **ajratishning chegarasi**, manba xatosi emas: PDF'da
ildiz belgisi va uning ostidagi son bog'lanmagan ikki bo'lak bo'lib
turadi. Qaysi son qaysi ildiz ostida ekanini **taxmin qilib bo'lmaydi**
(3-band), shuning uchun bu 28 savol joylashuvi bo'yicha qo'lda
tiklanadi. Misol — 3-bet 20-savol: variantlar aslida
`A) 180 · B) 180√2 · C) 90√2 · D) 90`.

Takror harfli ikki savolda **to'rttala variant ham o'z o'rnida**
saqlangan (7-band): variantlar lug'atga emas, ro'yxatga yig'iladi,
shuning uchun takror harf tufayli variant yo'qolmaydi.

Hammasi `nuqson` maydonida belgilangan (jami 31 savol) va
`test_nuqsonlar_belgilangan` da qulflangan.

## 5. Ajratishda tutilgan va tuzatilgan xatolar

Bular ajratuvchining o'z xatolari edi; har biri o'lchov bilan topilgan:

1. **PyMuPDF tuzog'i.** `Rect.intersects()` va `|` amali yuzasi nol
   bo'lgan to'rtburchakni e'tiborsiz qoldiradi. Kitobdagi grafiklar
   esa aynan nol qalinlikdagi chiziqlardan iborat (`w=0.0 h=120.7`),
   shuning uchun chizma to'dasi yig'ilmay, bitta egri chiziqqa
   qisqarib qolgan edi. Solishtirish va birlashtirish qo'lda yozildi.
2. **Tor chizma tashlab yuborilgan.** «eni>25 **va** bo'yi>25» sharti
   5-betdagi erkin tushish chizmasini (eni 18 pt) yo'qotgan, natijada
   uning yorliqlari savol matniga tushgan. Shart bir tomonga
   o'tkazildi, ustiga yo'llar soni ≥ 3 sharti qo'shildi.
3. **Bet chegarasida uzilish.** Savol bet oxirida boshlanib, chizmasi
   va variantlari keyingi betda bo'lishi mumkin (4-bet 31-savol).
   Har betda holat nolga qaytarilgani uchun 29 ta savol variantsiz
   qolgan edi.
4. **Yolg'iz raqam.** Kasr yoki izotop belgisi (`²⁰⁹₈₄Po`) bilan
   boshlangan savolda raqam alohida qatorda qoladi — 4 ta savol
   umuman topilmagan edi.
5. **Kolonsahifa qoidasi.** Bu kitobda sahifa raqami matn qatlamiga
   tushmaydi; qoida hech qachon haqiqiy raqamni tutmay, 69-bet
   pastidagi «17» blok boshini o'chirib yuborgan edi. Olib tashlandi.
6. **Moslashtirish bloklari.** «33-35 -savollar» — bitta umumiy shart
   va grafik, keyin 3 ta kichik topshiriq, hammasi **bitta** A–F
   ro'yxatini bo'lishadi. Ro'yxat y bo'yicha bo'linib ketardi; endi
   blok darajasida yig'ilib, a'zolarga ulashiladi.

Hammasi `tests/qbank/test_nurmatov_ajrat.py` da qulflangan (10 test).

## 6. Yechish: Kinematika (34/34)

`tasks/nurmatov/javoblar_kinematika.json` — birinchi bo'lim to'liq
yechildi. Har javob 13-band shaklida: berilgan → formula → hisob →
javob. Barcha 34 javob harfi manbadagi variantlar orasida mavjud,
chizma belgisi xom ma'lumot bilan mos (avtomatik solishtirildi,
nomuvofiqlik 0).

Chizmali 9 savolda (2, 13, 14, 15, 21, 31, 32, 33, 34) nuqtalar avval
PDF vektor yo'llaridan o'qildi, keyin sahifa rasmga aylantirilib
**ko'z bilan tasdiqlandi**. Bu ikkinchi qadam shart bo'lib chiqdi:
2-savolda C nuqtasining markeri (kichik doira) vektor to'dasiga
kirmagani uchun koordinata o'qishda tushib qolgan edi — faqat rasm
uni ko'rsatdi. C = (55 s; 20 m/s), BC yuzasi = 337,5 m.

15-band bir marta ham ishlamadi: 34 savolning hammasida hisob natijasi
variantlardan biriga aniq tushdi. Bu kalitsiz manba uchun yaxshi
alomat, lekin **tasdiq emas** — solishtiradigan mustaqil kalit yo'q.

## 7. Keyingi bosqichlar

1. Qolgan 15 bo'limni yechish (617 savol). Chizmali savollarda ikki
   qadam majburiy: vektor koordinatasi + rasmni ko'rish.
2. 28 ta bo'lakka bo'lingan matnni (ildiz, indeks) joylashuvi
   bo'yicha qo'lda tiklash.
3. Innova tasnifiga bog'lash (18-band: yangi mavzu nomi
   o'ylab topilmaydi).
4. `PHY_` kodli **alohida yangi jadval**ga yozish.
