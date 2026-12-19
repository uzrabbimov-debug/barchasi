# @uzzehn_bot — hozir qanday ishlaydi

> Holat: 2026-30-avgust. Serverda ishlab turgan versiya.
> Bu hujjat **hozirgi haqiqat** — reja emas. Ochiq ishlar oxirgi bo'limda.

Botning ikkita yuzi bor va ikkalasi bitta bazaga tayanadi:

| Yuz | Qayerda | Nima uchun |
|---|---|---|
| **Telegram bot** | @uzzehn_bot | kundalik mashq, testlar, tahlil, xabarlar |
| **Mini App** | uzzehn.uz (FastAPI) | mock test javob varaqasi, savol rasmlari, matematik klaviatura |

Ikkalasi **bir xil dvigatelni** chaqiradi (`bot/services/`), shuning uchun
ball va daraja qaerda hisoblansa ham bir xil chiqadi — ikki xil haqiqat
bo'lishi mumkin emas.

---

## 1. O'quvchi yo'li

### 1.1. Kirish va ro'yxat

`/start` → ism va telefon so'raladi (reyting jadvalida ism turadi, telefon
esa sertifikat va aloqa uchun), so'ng fan tanlanadi. Fanlar: **Matematika**,
**Fizika (MS)**, **Tarix (MS)** faol; ingliz tili va MS-matematika bazada
bor, lekin o'chirilgan.

Asosiy menyu: `🚀 O'rganish` · `🔄 Fan: …` · `📈 Rivojim` · `📊 Tahlil` ·
`⚙️ Menyu` · `📱 Mini App`.

### 1.2. Daraja aniqlash (`/daraja`)

Bepul kirish nuqtasi: bir necha savol beriladi va o'quvchining boshlang'ich
darajasi aniqlanadi. Natijaga qarab mavzular ochiladi.

### 1.3. Adaptiv o'quv sikli — «journey»

```
Mavzular → mavzu → mutaxassis videosi → test
   ≥ 80%  → keyingi mavzu ochiladi
   < 80%  → qayta ishlash (bir necha marta yiqilsa mentorga xabar)
```

Har mavzuda savollar **savol bankasidan** olinadi: hozir bazada
~37,7 ming savol (matematika ~20,8 ming, fizika ~15,2 ming, tarix ~137)
va 339 ta mavzu.

### 1.4. Test ishlash (`/test`)

Tasodifiy yoki mavzu bo'yicha test. **Bepul limit: kuniga 3 ta test**
(`DAILY_FREE_LIMIT = 3`); premium va adminlarda limit yo'q.

### 1.5. Xato daftari (`/xatolar`)

Noto'g'ri yechilgan savollar to'planadi va takrorlanmaguncha qaytariladi.

### 1.6. Tahlil (`/tahlil`) va Rivojim

Bepul foydalanuvchiga o'z natijasi ko'rsatiladi va kurs taklif qilinadi;
premiumda mavzu kesimi, zaif joylar va tavsiyalar.

### 1.7. Qo'shimchalar

- `🏆 Reyting` — umumiy jadval
- `/ref` — do'st chaqirish
- `/code` — promokod bilan test to'plami
- `👨‍👩‍👧 Ota-onamni ulash` — ota-ona paneli: bola natijalari, mavzular kesimi
- `/speaking` — og'zaki mashq (karaoke rejimi)
- `/sertifikat`, `/profile`, `/privacy`

---

## 2. Mock test — asosiy qism

Milliy Sertifikat formatidagi to'liq imtihon: **45 topshiriq / 100 ball**
(matematikada 30 savol). Hozir uchta variant tayyor:

| Mock | Kod | Savol | Rasm | Kalit |
|---|---|---|---|---|
| MS-F-01 «Sodda» (fizika) | 101 | 45 | 45 ✅ | 45 ✅ |
| Tarix MOCK — 22.03.2026 | 322 | 45 | 45 ✅ | 45 ✅ |
| Matematika MOCK-3 | 303 | 30 | 30 ✅ | **0 ⚠️** |

### 2.1. Kirish yo'llari

1. Menyu → `🎓 Mock test` yoki `/mock` → variantlar ro'yxati
2. **Test kodi**: chatga `322` deb yozish
3. **Havola**: `t.me/uzzehn_bot?start=mock322` (kanal posti uchun)
4. To'g'ridan-to'g'ri Mini App havolasi (`?startapp=mock322`) — BotFather'da
   Mini App qisqa nomi yozilgach ishlaydi

Ism yoki telefon bo'lmasa — **Mini App o'zi so'raydi** (botga qaytib borish
shart emas), so'ng test darhol ochiladi va taymer ketadi.

### 2.2. Javob varaqasi (Mini App)

- **Savol rasmi javob tugmalari ustida** — PDF'dan kesilgan aynan asl
  ko'rinish (formulalar, chizmalar, jadvallar buzilmaydi)
- Rasm **bo'laklarga bo'lib** ko'rsatiladi: matn qatori ekran eniga
  cho'ziladi, chizma o'z nisbatini saqlaydi → shrift ~2 barobar kattaroq
- Rasmga bosilsa — to'liq ekran
- Yopiq savol: A/B/C/D tugmalari; **moslashtirish** savolida A–F
- Ochiq savol: **matematik klaviatura** (√, kasr, daraja, π, sin/cos…)
  yoki erkin matn — tarixda matn, fizika/matematikada formulali
- Istalgan savolni tashlab ketib, keyin qaytish mumkin;
  `⏭ Keyingi belgilanmagan: N-savol` tugmasi bor
- Har bosish **darhol serverga yoziladi** — telefon o'chsa ham javob joyida
- Taymer **serverdan** hisoblanadi: sahifani yangilash vaqtni qaytarmaydi;
  30/10/5 daqiqa qolganda ogohlantirish, vaqt tugasa avtomatik yakunlanadi

Botda ham to'liq oqim bor (savol-javob rejimi) — Mini App ochilmagan holat
uchun. U yerda savol **telefon uchun yig'ilgan karta** ko'rinishida keladi.

### 2.3. Yakunlash

Yakunlashdan oldin tekshiruv ekrani: to'liq javob berilgan / belgilanmagan
savollar ro'yxati, keyin tasdiq. Javobsiz savol **0 ball** beradi, lekin
natijada «noto'g'ri» emas, «javobsiz» deb ko'rsatiladi.

### 2.4. Natija va tahlil

```
💯 Xom ball: 68 / 100  (68%)
📐 T-ball: 61,4
🏅 Sertifikat darajasi: B+
🎯 OTM balli: 87,8 (1-fan) · 59,5 (2-fan)
📈 A darajasiga 3,6 T-ball yetmadi
```

Tahlil bo'limlari:

- **🗺 Javoblar xaritasi** — ✅ / ❌ / ⬜️ tekis ustunlarda
- **📊 Bo'limlar kesimi** — qaysi bo'limda necha ball yo'qolgan
- **⏱ Vaqt tahlili** — jami, o'rtacha, eng ko'p vaqt ketgan savollar,
  shoshilib qilingan xatolar
- **🔍 Xato sababi** — vaqt va javob naqshidan taxmin (vaqt yetmadi / usul
  notanish / shoshilish / mavzu bo'shligi)
- **🧠 Shaxsiy reja** — 7 kunlik; **3 kuni ochiq**, qolgan kunlarning
  nomi ko'rinadi, vazifasi kurs ichida (`🎯 To'liq rejani ochish` → kurs
  videosi + admin bilan aloqa)
- **🔁 Qayta ishlash** — xatolardan yig'ilgan qisqa test
- **🏆 Reyting** — shu mockni ishlagan hamma; har kishidan eng yaxshi
  urinish, teng ballda tezroq tugatgan yuqorida
- **📐 Ball qanday hisoblanadi?** — baholash mantig'i ochiq tushuntiriladi

### 2.5. Baholash — Rasch → T-ball → daraja → OTM

1. **Rasch (1PL)**: javoblardan qobiliyat θ topiladi
2. **T-ball**: `Z = (θ − μ) / σ`, `T = 50 + 10·Z` — μ va σ shu mockni
   yakunlagan guruhdan olinadi
3. **Daraja**: ≥70 A+ · 65 A · 60 B+ · 55 B · 50 C+ · 46 C · <46 yo'q
4. **OTM balli**: `min(maks, T × maks / 65)`; 1-fan 93, 2-fan 63

Guruh 15 tadan kam bo'lsa T ishonchsiz — natija **«taxminiy»** deb ochiq
belgilanadi va guruh to'lgach qayta hisoblanadi. Batafsil:
[BAHOLASH-SHKALASI.md](mocktest/BAHOLASH-SHKALASI.md).

---

## 3. Admin ishi

### 3.1. `/mockadmin` — mock testlarni boshqarish

Hamma sozlama bot ichidan, faylga tegmasdan:

- variant yaratish (fan → nom → struktura → kod → kalit)
- **kalitni ID bo'yicha kiritish**: `1A 2B 3C … 36a) 12; 36b) 4/pi`
- kod va kodning amal qilish muddati
- **taymerli / taymersiz**, **bepul / premium**, kirish rejimi
  (botda ishlash / javob varaqasi / ikkalasi), urinishlar soni
- `🟢 E'lon qilish` / `🔴 Yopish` — yopilganda natijalar guruhga yuboriladi
- qatnashchilar ro'yxati: kim, qachon, nechta xato, necha ball
- har bir qatnashchining javoblari
- **Excel eksport**: umumiy jadval + savol kesimi (har savolga to'g'ri %)

### 3.2. Boshqa admin buyruqlari

`/panel` (boshqaruv markazi) · `/grant` (premium berish) · `/kursvideo`
(kurs videosini qo'yish) · promokodlar · sertifikatlar · video grafigi ·
`/diagnostika` · bulk import (savol bankasini yuklash).

---

## 4. Texnik tuzilish

```
bot/
  main.py              routerlar, buyruqlar, middleware
  handlers/            30 ta modul (mock_premium, mock_admin, journey, …)
  services/            dvigatel: mock_engine, mock_store, rasch, mock_rasm,
                       mock_soat (taymer qorovuli), mock_excel, ai, tahlil…
  database.py          SQLAlchemy modellari (40 jadval)
  mock_models.py       mock jadvallari
webapp/
  server.py            FastAPI; statik fayllar shu yerdan beriladi
  mock_api.py          /api/mock/open|answer|finish|result|rasm|profile
  static/mock.html     javob varaqasi
migrations/            import/export va sxema migratsiyalari
tools/mocktest/        PDF'dan savol kartalarini kesish
scripts/               sifat darvozalari
```

**Stek:** aiogram 3.15 · FastAPI · SQLAlchemy 2 (async) · SQLite ·
PyMuPDF (PDF kesish) · Pillow (kartalar) · openpyxl (Excel).

### 4.1. Sifat darvozalari

| Darvoza | Nima ushlaydi |
|---|---|
| `pytest` (530+ test) | mantiq xatolari |
| `scripts/check_question_images.py` | kesilgan, bo'sh, juda past/baland savol rasmlari |
| `matndan_karta` ichidagi mazmun tekshiruvi | kartada raqam, A–D yoki a)/b) yo'qligi |
| `tests/test_bogliqliklar.py` | `requirements.txt` da e'lon qilinmagan kutubxona |
| `scripts/check_deploy_zip.py` | paketdagi sintaksis xatosi, yetishmagan fayl/rasm |

### 4.2. Yangilanish

```bash
cd /root/uzzehn && unzip -o uzzehn_deploy.zip full_update.sh && bash full_update.sh
```

Skript: zaxira → kod → paketlar → migratsiyalar → **restartdan oldin
import tekshiruvi** → xato bo'lsa hammasini zaxiradan tiklaydi. `.env`,
jonli baza va `venv/` tegilmaydi.

---

## 5. Ochiq ishlar

| Ish | Holat |
|---|---|
| Matematika mockining 30 ta javob kaliti | **kutilmoqda** — kalitsiz e'lon qilinmaydi |
| Mocklarni e'lon qilish | 3 tadan 1 tasi e'lon qilingan |
| Kurs videosi (`/kursvideo`) | qo'yilmagan |
| Mini App qisqa nomi (BotFather) | yozilmagan — `?startapp=` havolasi shundan keyin ishlaydi |
| Til fanlari (yozma ish) baholash | funksiyalar tayyor, mock yo'q |
| Savol bankasi darvozalari | 5 ta test yiqilgan (IDC Geometriya qatorlari, `gradus_tuzat`) |
| Rasch kalibratsiyasi | savol qiyinligi hozircha ball og'irligidan taxmin qilinadi |

---

## Rollar — kim nima qiladi

Rol mantig'i bitta joyda: [`bot/services/sotuv/rollar.py`](../bot/services/sotuv/rollar.py).

| Rol | Nima qiladi | Kim beradi |
|---|---|---|
| **Bosh admin** | hamma funksiya + rol berish + jamoa faolligi | `.env` dagi `ADMIN_IDS` (botdan berib bo'lmaydi) |
| **Admin** | premium, promokod, sertifikat, savol bankasi | bosh admin |
| **Video admin** | faqat **o'ziga biriktirilgan fan** bo'yicha video yuklash | bosh admin (`/rol <id> video <fan_id>`) |
| **Mutaxassis** | faqat tahlil: xatolar matritsasi, o'quvchilar holati | bosh admin |
| **O'quvchi** | oddiy foydalanuvchi | — |

Buyruqlar (faqat bosh admin):

```
/jamoa                      kim qanday rolda, oxirgi faolligi, shu haftadagi videolari
/rol 1702918533 video 4     fizikaga video admin
/rol 1702918533 mutaxassis  tahlil ko'ruvchi
/rol 1702918533 free        rolni olib tashlash
```

Video admin o'z fanidan boshqa mavzuni **ro'yxatda ham ko'rmaydi** — fizika
videochisi tarix mavzusiga video qo'ya olmaydi. Eski `expert` roli
`video` ga ko'chirildi (`migrations/rol_kochir.py`); fanga biriktirilmagan
video adminlar migratsiya chiqishida ogohlantirish bilan ko'rsatiladi.

---

## 01.09.2026 qo'lyozmasi — bajarilgan bandlar

| № | Talab | Qanday bajarildi |
|---|---|---|
| 1 | O'qituvchi testlarni tasodifiy tekshirsin | `/tekshir` yoki «🔍 Testlarni tekshirish»: tekshirilmagan savol chiqadi, ✅/🚫 bilan belgilanadi (`tests.reviewed_at`) |
| 2 | Brend nomi | `ui.brend()` — `UZZEHN · uzzehn.uz · @uzzehn_bot`, salomlashuvda |
| 3 | «Testda xato» tugmasi | Javob ekranida; bosilsa adminlarga savol boradi + «🚫 Savolni yopish» |
| 4 | Testlar API dan emas | `journey` va sinov testida AI generatsiya olib tashlandi |
| 5, 11 | «Bilmadim»ga undash matni | Sinov testi ekranida |
| 6 | Mavzu/qism-mavzuni tahrirlash | Mavzu ekranida «✏️ Tahrirlash» (admin va mutaxassisga) |
| 7 | Matnli dars 1-beti telefonga sig'sin | Dars betlarga bo'linadi, «Keyingi bet» bilan |
| 8 | Video dars o'chmasin | Mavzu videosi chatda qoladi |
| 9 | Video yo'q bo'lsa «Bilmadim» chiqmasin | Tugma faqat qisqa video biriktirilgan savolda |
| 10 | «Yechim ko'rilgani uchun ball berilmadi» | Javob ekranida |
| 12 | Ketma-ket «Bilmadim» → o'rganishga | 5 tadan keyin to'plam yopiladi, qism-mavzular ochiladi |
| 13 | XP → Zehan Coin | Barcha foydalanuvchi matnlarida |
| 14 | Mavzular ro'yxati ko'rsatilmasin | Bot bilmagan mavzuni o'zi ochadi |

Qo'shimcha: mavzuda katta video bo'lmasa, nazariya **API orqali tayyorlanib
rasm ko'rinishida** beriladi (`bot/services/kontent/nazariya.py`) va `topics.description`
ga saqlanadi — ikkinchi o'quvchiga model qayta chaqirilmaydi.
