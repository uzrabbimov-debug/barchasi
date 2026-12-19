# Tarif tuzilmasi va o'quv sikli — yakuniy qaror

> Sana: 2026-09-02 · Manba: egasi bilan so'rovnoma (14 ta qaror)
> Holat: **qaror qabul qilindi, amalga oshirilmagan**
> Bu hujjat — bajarish uchun asos. Kodda hali eski tartib turibdi.

---

## 1. TARIF TUZILMASI

### Asosiy qoida (bitta jumlada)

> **«Har fanning birinchi 3 mavzusi — to'liq sizniki. Undan keyingisi — kursda.»**

3 mavzu — *istisno zonasi*: ichida video, nazariya, qadam-baqadam yechim,
adaptiv yo'l — hammasi ochiq. Tashqarisida hech biri yo'q.

### Bepul vs Premium

| Imkoniyat | BEPUL | PREMIUM |
|---|---|---|
| Har fanning **1–3-mavzusi** | ✅ to'liq (video + nazariya + yechim + adaptiv yo'l) | ✅ |
| 4-mavzudan boshlab | ❌ qulf | ✅ to'liq |
| Kundalik mashq (3 mavzudan keyin) | **kuniga 10 savol, yechimsiz** | cheksiz |
| Video | fan boshidagi 1 ta (1-mavzu videosi) | hammasi |
| Nazariya (PDF qo'llanma) | faqat 3 mavzu ichida | ✅ |
| Qadam-baqadam yechim | faqat 3 mavzu ichida | ✅ |
| Sinov testi + zaif mavzular | **oyiga 1 marta** | cheksiz + progress kuzatuvi |
| Mock test | ✅ (narxi 0 bo'lsa) | ✅ **har doim bepul** |
| Reyting, streak, Zehan Coin, referral | ✅ | ✅ |
| Ota-ona hisoboti | ❌ | ✅ |

**«Birinchi 3 mavzu» ta'rifi:** har fanda `topic.order` bo'yicha dastlabki 3 ta
(savoli bor mavzular ichidan). Matematika, Fizika, Tarix — har birida alohida.

### Kundalik chegara

- Hozirgi `DAILY_FREE_LIMIT = 20` → **10** ga tushiriladi.
- 3 mavzudan tashqarida bepul foydalanuvchi savol ishlaydi, **to'g'ri/xato**
  ko'radi, lekin **yechim ko'rmaydi**. «Nega xato qildim?» — har kunlik
  premium sababi.

### Mock test — alohida narxlanadi

- `mock_tests` jadvaliga **`price_uzs`** maydoni qo'shiladi (default `0`).
- `0` → hammaga bepul. `> 0` → chek yuborish orqali sotib olinadi va
  **faqat o'sha mock** ochiladi (mavjud `Payment` oqimi qayta ishlatiladi).
- **Premium a'zoga hamma mock har doim bepul** — narxidan qat'i nazar.
- Eski `access_level` maydoni bekor qilinadi (yoki `price_uzs` bilan
  almashtiriladi) — ikki mexanizm bir vaqtda turmasin.

---

## 2. AI — O'QUVCHIGA KO'RSATILMAYDI

**Qaror: bot o'quvchiga AI javob bermaydi. Hamma narsa bazadan.**

### O'chiriladi (A — o'quvchiga ko'rinadigan)

| Joy | Nima o'chadi |
|---|---|
| `bot/handlers/umumiy/ai_handlers.py` | AI tutor suhbati, AI savol tanlash, mavzu tushuntirish |
| `bot/handlers/ekspert/ustoz.py` + `oxirgi_chora` | javobsiz matnga AI javobi |
| `bot/services/ai/yechim.py` | AI yozgan qadam-baqadam yechim |
| `bot/services/kontent/nazariya.py`, `journey.py:900` | AI matnli dars / nazariya matni |
| `bot/handlers/mock/mock_premium.py:1644` | AI mock tahlili |
| `webapp/server.py` | `/api/tutor/chat`, `/api/explain/{topic_id}` |

### Saqlanadi (B — admin kontent quvuri)

`document_extractor.py` (skaner PDF OCR, javobi belgilanmagan savolni
yechish), `bulk_import.py`, `expert_flow.py` — savol bankasini to'ldirish
uchun kerak, o'quvchiga ko'rinmaydi, xarajati nazorat ostida.

### O'rniga nima turadi

- **Yechim** → `tests.explanation` (bazada **30 701 ta tayyor**, o'rt. 200 belgi).
- **Nazariya** → tayyor PDF qo'llanma betlari (rasm ko'rinishida).
- «AI matnli dars» tugmasi **butunlay olib tashlanadi** — bo'sh tugma qolmasin.

> ⚠️ Qarz: 2 155 savolda tushuntirish 40 belgidan qisqa — sifat quvuriga kiritilsin.

---

## 3. PREMIUM O'QUVCHINING O'QUV SIKLI

### Yangi oqim

```
fan tanlash
   ↓
BLOK MINI-TASHXISI: har blok boshida o'sha blokdan 8–10 savol
   ↓  (bir marta 200 savol emas — faqat hozir kerak bo'lgan joy o'lchanadi)
BOT MAVZUNI TANLAYDI: sinovda yiqilgan → boshlangan-tugallanmagan → ishlanmagan
   ↓
VIDEO (ixtiyoriy — «bilaman» desa o'tkazib yuboradi)
   ↓
NAZARIYA (mavzu boshida, videodan keyin — birinchi bet + «Testga o'tish»)
   ↓
TEST TO'PLAMI: har qism-mavzudan 3 savol (9–36 ta, mavzu hajmiga qarab)
   ↓
DARVOZA: ≥80% VA zaif qism qolmasa → o'zlashtirildi ✅
   │
   ├─ yiqildi (1-marta) → qism-mavzu rejimi (5 misol turi × 2 savol)
   │                       + VIDEO ENDI MAJBURIY
   └─ yiqildi (2-marta) → OLDINGI (asos) MAVZUGA QAYTARILADI
                          «Bu joy qiynayapti — avval falonchini mustahkamlaymiz»
   ↓
TAKROR TEKSHIRUVI: 7 / 30 / 90 kundan keyin 5 tadan savol
   to'g'ri → mustahkamlandi · yiqildi → mavzu qaytadan ochiladi
```

### Qarorlar va sabablari

| Qaror | Nima o'zgaradi | Nega |
|---|---|---|
| **Takror 7-30-90 kun** | `UserTopicProgress` ga `keyingi_takror` sanasi | Hozir `mastered=True` bo'lgach mavzu **hech qachon qaytmaydi** — sentabrda o'rganilgan mart imtihonida esdan chiqadi |
| **Blok mini-tashxisi** | `PLACEMENT_QUESTIONS=10` o'rniga har blokda 8–10 savol | 213 mavzuli fanda 10 savol tashxis emas, taxmin: 203 mavzu o'lchanmay qoladi |
| **Yiqilsa asos mavzuga** | `consecutive_fails >= 2` → oldingi mavzu | Sabab ko'pincha shu mavzuda emas, undan oldingi asosda. Hozir o'quvchi qamalib qoladi — chiqish yo'li yo'q |
| **Savol soni moslashadi** | 30 ta o'rniga: qism-mavzu soni × 3 | 3 qismli mavzuga 30 savol ko'p, 12 qismliga kam. O'lchov adolatli bo'ladi |
| **Video: yiqilsa majburiy** | 1-urinishda ixtiyoriy, 2-da shart | Biladigan o'quvchi zerikmaydi; yiqilgan o'quvchi esa xuddi shu xatoni takrorlamaydi |
| **Nazariya videodan keyin** | Mavzu boshida 1-bet ko'rsatiladi | Klassik tartib: ko'r → o'qi → ishla |
| **Vaqt — faqat mockda** | Kundalik mashqda vaqt bosimi yo'q | Brend shiori: «o'rganishning **xotirjam** yo'li». Tezlik imtihon repetitsiyasida o'lchanadi |

### O'zgarmaydigan qoidalar (allaqachon to'g'ri)

1. Bilgan qism-mavzu qayta berilmaydi.
2. Yechim ko'rilgan savol ballga ham, Zehan Coin ga ham kirmaydi.
3. 30 kun ichida to'g'ri ishlangan savol takrorlanmaydi.
4. Mavzuni bot tanlaydi — o'quvchi emas.
5. Sinov testi faqat tekshirilgan baza savollaridan tuziladi (AI to'qimaydi).

---

## 4. HAL QILINMAGAN SAVOLLAR

1. **Narx.** Kodda 199k/499k/899k/1599k; hujjatlarda 449k va 999k/1999k.
   Qaror yo'q — hamma marketing shunga bog'liq.
2. **Nazariya majburiymi?** «Videodan keyin ko'rsatilsin» deyildi; ushlab
   turadimi yoki «Testga o'tish» bilan o'tib ketiladimi — aniqlashtirilsin.
   *(Amaldagi taxmin: ko'rsatiladi, lekin ushlab turmaydi.)*
3. **Blok mini-tashxisi qayta topshiriladimi?** Blok tugagach yana
   o'lchanadimi yoki bir marta?
4. **Bepul 10 savol qaysi mavzulardan?** Faqat ochiq 3 mavzudanmi yoki
   butun fandanmi (yechimsiz)?

---

## 5. BAJARISH REJASI

> Bu bo'lim 02.09.2026 da qaytadan yozildi. Sabab: serverga yuklangan
> videolar ko'rinadimi degan savol tekshirilganda, video zanjirining
> **uzilgani isbotlandi**. Shuning uchun reja endi tarifdan emas, video
> zanjirini tiklashdan boshlanadi.

### 5.0 Isbot: hozir video ko'rinmaydi

`python -m tools.supurgi.videolar_holati` (yangi tekshiruv vositasi) jonli baza
ustida quyidagini qaytardi:

```
VIDEOLAR HOLATI · 2 yozuv · 339 mavzu
Turlari: micro=1, text=1
Mavzu ekranida chiqadigan video: 0 / 339 mavzu
Tekshirilayotgan bot: @claudeaisoohib_bot
❌ #1 [micro] … file_id ishlamadi (wrong file_id) — ZAXIRA YO'Q
❌ #2 [text]  … yetkazish yo'li yo'q (file_id/kanal/havola — hech biri)
⚠️ LESSON_VIDEO_CHANNEL_ID bo'sh
```

Uchta alohida nosozlik, uchalasi ham «video yuklandi» deb xabar bergan:

1. **`kind='main'` yozuv umuman yo'q.** Mavzu ekrani faqat
   `kind='main'` ni o'qiydi (`journey.py` → `_get_main_lesson`). Bazadagi
   yagona video `kind='micro'` — u faqat «Tushunmadim» bosilganda va
   savolning usuli mos kelganda chiqadi. Ya'ni 339 mavzuning **hech
   birida** mavzu boshida video yo'q.
2. **`file_id` boshqa bot ostida yuklangan.** Telegram javobi:
   «wrong file_id». `file_id` — botga bog'langan kalit; bot tokeni
   almashsa yoki baza boshqa botga ko'chirilsa, u ishlamay qoladi.
   Bugungi jurnalda bot `@claudeaisoohib_bot` ostida ishlayapti, brendda
   esa `@uzzehn_bot` — ikki token o'rtasida ko'chirish bo'lgan.
3. **Zaxira yo'l yo'q.** `LESSON_VIDEO_CHANNEL_ID` bo'sh, shuning uchun
   videoning kanaldagi nusxasi ham, havolasi ham yo'q.
   `_send_lesson_video` uchala yo'lni ketma-ket sinaydi va uchalasi ham
   bo'sh bo'lgani uchun `False` qaytaradi — o'quvchi jimgina videosiz
   qoladi, xato xabari ham chiqmaydi.

**Savolga javob:** yo'q, serverdagi eski versiyaga yuklangan videolar
yangi versiyada o'z-o'zidan ko'rinmaydi. Ular baza qaysi bot ostida
yuklangan bo'lsa, **faqat o'sha bot** ostida ochiladi. Serverdagi
haqiqiy holatni bilish uchun o'sha yerda shu buyruq ishga tushirilsin:

```bash
python -m tools.supurgi.videolar_holati        # file_id larni Telegram'dan so'raydi
python -m tools.supurgi.videolar_holati --tez  # tarmoqsiz, faqat baza
```

Natija ikki xil bo'lishi mumkin:
- **hammasi ✅** — serverdagi bot tokeni videolar yuklangan bot bilan bir
  xil, video zanjiri butun. Unda 5.1 dan faqat «kanal zaxirasi» qismi
  bajariladi;
- **❌ / ⚠️ bor** — quyidagi 5.1 to'liq bajariladi.

---

### 5.1 Video zanjirini ishonchli qilish · **birinchi navbatda**

**Maqsad.** Video bir marta yuklangach, bot tokeni almashsa ham,
baza ko'chirilsa ham ko'rinishda qolsin.

| Ish | Fayl | Izoh |
|---|---|---|
| `LESSON_VIDEO_CHANNEL_ID` to'ldirilsin | `.env` | Yopiq kanal ochiladi, bot unga admin qilinadi. Har yuklangan video o'sha kanalga ham joylanadi va `tg_channel_id` + `tg_message_id` yoziladi |
| Yuklashda kanalga nusxa majburiy | `bot/handlers/ekspert/expert_flow.py` (`msg_katta_video`, micro yo'li) | Hozir faqat `tg_file_id` yoziladi. Kanal nusxasi bo'lsa, `file_id` o'lsa ham video ochiladi |
| Ishlamaydigan `file_id` jimgina yutilmasin | `bot/handlers/oquv/journey.py` (`_send_lesson_video`) | Hozir uchala yo'l ham bo'sh bo'lsa `False` qaytadi va o'quvchi hech narsa ko'rmaydi. Adminga bildirishnoma yuborilsin |
| Yuklashdan keyin darrov tekshirilsin | `expert_flow.py` | Yuklangach `get_file` bilan sinaladi; ishlamasa mutaxassisga o'sha zahoti aytiladi — «yuklandi» deb aldamasin |
| Eski yozuvlar tozalansin | `tools/supurgi/videolar_holati.py` | Ishlamaydigan `file_id` li yozuvlar `is_published=0` ga o'tkazilsin: bo'sh havola turgandan ko'ra «video tayyorlanmoqda» halolroq |

**Tayyor deb hisoblanadi:** `python -m tools.supurgi.videolar_holati` bironta
❌ bermasa va kamida bitta mavzuda `kind='main'` video chiqsa.

**Xavf.** Kanal id noto'g'ri bo'lsa yoki bot unga admin qilinmasa,
nusxa olish jimgina yiqiladi. Shuning uchun 5.1 ning oxirgi qadami —
bitta sinov videosi yuklab, `videolar_holati` bilan tasdiqlash.

---

### 5.2 AI'ni o'quvchidan uzish

**Maqsad.** Bot o'quvchiga nazoratsiz javob bermasin, AI xarajati nolga
tushsin. Admin import quvuri (OCR, PDF) tegilmaydi.

| Ish | Fayl |
|---|---|
| AI tutor, AI savol, mavzu tushuntirish o'chiriladi | `bot/handlers/umumiy/ai_handlers.py` (router `main.py` dan olib tashlanadi) |
| Javobsiz matn AI'ga ketmasin | `bot/handlers/ekspert/ustoz.py`, `oxirgi_chora.py` |
| AI yechim o'rniga baza tushuntirishi | `bot/services/ai/yechim.py` |
| AI matnli dars tugmasi butunlay olib tashlansin | `bot/handlers/oquv/journey.py:879` (`cb_text_lesson`) va uni chaqiradigan tugma |
| Mock AI tahlili o'chiriladi | `bot/handlers/mock/mock_premium.py:1644` |
| Mini App AI yo'llari o'chiriladi | `webapp/server.py` — `/api/tutor/chat`, `/api/explain/{topic_id}` |

**Tayyor deb hisoblanadi:** `grep -rn "ai_service\|services import ai" bot/handlers bot/services`
faqat `document_extractor.py`, `bulk_import.py`, `expert_flow.py` da qolsa.

**Xavf.** `cb_text_lesson` olib tashlanganda uni chaqiradigan tugma
qolib ketsa — «o'lik tugma» paydo bo'ladi. `tools/supurgi/audit_buttons.py`
aynan shuni topadi, o'zgarishdan keyin ishga tushirilsin.

---

### 5.3 Yechim bazadan berilsin

**Maqsad.** AI uzilgach qadam-baqadam yechim yo'qolmasin.

Ma'lumot tayyor: **30 701 / 30 717** savolda `tests.explanation` bor
(o'rtacha 200 belgi). Yechim tugmasi o'sha maydondan o'qisin.

- `bot/services/ai/yechim.py` — AI chaqiruvi o'rniga `tests.explanation`.
- Tushuntirish bo'sh yoki 40 belgidan qisqa bo'lsa (**2 155 ta savol**),
  tugma umuman ko'rsatilmasin — bo'sh oyna chiqmasin.
- Shu 2 155 savol ro'yxati sifat quvuriga qarz sifatida yoziladi.

**Tayyor deb hisoblanadi:** yechim tugmasi tarmoqsiz ishlasa
(`AI_API_KEY` bo'sh holatda sinovdan o'tsa).

---

### 5.4 Tarif tuzilmasi: 3 mavzu qulfi

**Maqsad.** 1-bo'limdagi qaror kodga tushsin.

| Ish | Joy |
|---|---|
| Har fanning `order` bo'yicha dastlabki 3 mavzusi bepul | yangi yordamchi: `bot/services/sotuv/tarif.py` |
| 4-mavzudan boshlab qulf (video, nazariya, yechim, adaptiv yo'l) | `journey.py` — hozirgi `is_premium(user)` tekshiruvlari shu yordamchiga o'tadi |
| Kunlik chegara 20 → 10 | `bot/services/oquv/test_engine.py:18` |
| 3 mavzudan tashqarida yechim ko'rsatilmasin | `journey.py:1642` |

**Diqqat — hal qilinmagan savol:** bepul foydalanuvchining kunlik 10
savoli faqat ochiq 3 mavzudanmi yoki butun fandanmi? Hozircha
**butun fandan, yechimsiz** deb yozildi (4-bo'limdagi 4-savol).

**Tayyor deb hisoblanadi:** yangi bepul akkaunt bilan sinovda 4-mavzu
qulf ko'rsatsa, 1–3-mavzu to'liq ochilsa.

---

### 5.5 Mock testga alohida narx

- `mock_tests` jadvaliga `price_uzs INTEGER DEFAULT 0` (avto-migratsiya
  `bot/database.py` dagi ALTER ro'yxatiga qo'shiladi).
- `0` → hammaga bepul. `> 0` → chek orqali sotib olinadi, faqat o'sha
  mock ochiladi. Premium a'zoga **har doim bepul**.
- Eski `access_level` maydoni bekor qilinadi — ikki mexanizm bir vaqtda
  turmasin, aks holda qaysi biri kuchda ekani bilinmay qoladi.
- Sotib olish `Payment` oqimini qayta ishlatadi (`premium.py`), yangi
  to'lov turi sifatida.

**Tayyor deb hisoblanadi:** narxi qo'yilgan mock bepul foydalanuvchida
qulf, premiumda ochiq bo'lsa; chek tasdiqlangach faqat o'sha mock
ochilsa.

---

### 5.6 Takror tekshiruvi (7 / 30 / 90 kun)

**Maqsad.** O'zlashtirilgan mavzu unutilishini tizim ushlasin.

- `UserTopicProgress` ga `keyingi_takror` (DateTime) va `takror_bosqichi`
  (Integer) qo'shiladi.
- `adaptiv.mavzuni_yakunla` mavzuni `mastered` qilganda `keyingi_takror`
  = +7 kun qo'yadi.
- Kunlik qorovul (`bot/services/umumiy/notifier.py` da allaqachon bor sikl)
  muddati kelgan mavzudan **5 ta savol** beradi.
- To'g'ri → bosqich oshadi (7 → 30 → 90). Yiqildi → `mastered=False`,
  mavzu qaytadan ochiladi va bosqich noldan boshlanadi.

**Tayyor deb hisoblanadi:** sinovda vaqtni oldinga surib (`keyingi_takror`
ni qo'lda o'tgan sanaga qo'yib) takror to'plami chiqsa.

---

### 5.7 Sikl aniqligi: savol soni va asos mavzuga qaytish

- **Savol soni moslashadi:** `MAVZU_TESTI = 30` o'rniga
  `qism_soni × 3` (`adaptiv.py`). Eng kami 9, eng ko'pi 36.
- **2 marta yiqilsa asos mavzuga:** `consecutive_fails >= 2` bo'lganda
  `keyingi_mavzu` o'rniga **oldingi** mavzu (`Topic.order` bo'yicha bir
  qadam orqa) ochiladi va sabab aytiladi.
- **Video yiqilgandan keyin majburiy:** 1-urinishda ixtiyoriy,
  2-urinishdan oldin video ko'rilmasa test ochilmaydi (`journey.py`).

**Xavf.** Orqaga qaytish cheksiz aylanishga aylanmasin: bir mavzuga
ko'pi bilan bir marta orqaga qaytiladi, ikkinchisida ustozga
yo'naltiriladi (bu mexanizm `MENTOR_FAIL_THRESHOLD` da bor).

---

### 5.8 Blok mini-tashxisi

**Maqsad.** 10 savollik umumiy sinov o'rniga har blok boshida 8–10
savollik aniq o'lchov.

- `placement.py` qayta yoziladi: `PLACEMENT_QUESTIONS = 10` butun fan
  uchun emas, **blok** uchun ishlaydi.
- Blok tugagach keyingi blok tashxisi ochiladi.
- Natija `placement_weak` ga emas, `UserTopicProgress` ga yoziladi —
  shunda adaptiv dvigatel uni to'g'ridan-to'g'ri ishlatadi.

Bu eng katta o'zgarish, shuning uchun oxirida turadi.

---

### 5.9 Tarqatish (deploy) haqida ogohlantirish

Serverga yangi kod **avtomatik chiqmaydi**. Hozirgi `uzzehn_deploy.zip`
bugun 18:19 da yig'ilgan, lekin ichidagi `bot/services/oquv/matritsa.py`
**31-avgustdan** — ya'ni bugungi tahlil o'zgarishlari (fan filtri,
«Kim oqsayapti», «Zaif savollar») zipda **yo'q**.

Tartib:

```bash
python make_deploy.py          # yangi zip yig'iladi
# WinSCP bilan serverga yuklanadi
bash full_update.sh            # kod almashtiriladi, .env va data/ tegilmaydi
python -m tools.supurgi.videolar_holati  # video zanjiri tekshiriladi
```

Loyihada git yo'q, shuning uchun orqaga qaytarishning yagona yo'li —
`full_update.sh` yasagan zaxira. Bu bosqichlarni **bittalab** chiqarish
sababi ham shu: bir vaqtda ikkitasi chiqsa, nima buzilganini ajratib
bo'lmaydi.

---

### Tartib va bog'liqliklar

| # | Ish | Hajm | Nimaga bog'liq |
|---|---|---|---|
| 5.1 | Video zanjiri | o'rtacha | — (birinchi: premiumning asosiy va'dasi) |
| 5.2 | AI'ni uzish | kichik | — (bugundan xarajatni to'xtatadi) |
| 5.3 | Yechim bazadan | kichik | 5.2 |
| 5.4 | 3 mavzu qulfi | o'rtacha | 5.1, 5.3 (qulf ortida ishlaydigan narsa bo'lsin) |
| 5.5 | Mock narxi | o'rtacha | 5.4 |
| 5.6 | Takror 7-30-90 | o'rtacha | — |
| 5.7 | Sikl aniqligi | o'rtacha | 5.6 |
| 5.8 | Blok tashxisi | katta | 5.7 |

Birinchi ikkitasi bir kunlik ish va ikkalasi ham bugungi zararni
to'xtatadi: 5.1 — premiumda sotilayotgan narsa aslida ko'rinmayotganini,
5.2 — nazoratsiz xarajatni.
