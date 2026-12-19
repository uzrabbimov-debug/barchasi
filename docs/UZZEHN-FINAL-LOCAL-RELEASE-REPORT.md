# UZZEHN — YAKUNIY LOKAL RELEASE HISOBOTI

> **Holat:** YAKUNLANDI (lokal). 20.09.2026.
> **Muhit:** LOKAL. Worktree `E:\soxb\_tmp\rc`, shox `integration/uzzehn-final-rc`,
> poydevor `9fbb702` (= productiondagi kod: 2048cba + biologiya merge + majburiy obuna).
> **Production:** TEGILMADI. SSH, scp, migratsiya, bot token, webhook, systemctl,
> real foydalanuvchiga xabar — hech biri bo'lmadi va egasining «PRODUCTIONGA CHIQAR»
> ruxsatisiz bo'lmaydi.

## 1. Ish tartibi

1. To'rtta o'qish-uchun audit (kontent, o'quv oqimi, admin/analitika, Mini App/xavfsizlik).
2. Topilgan ildiz sabablar bo'yicha lokal tuzatish (parallel, fayllar bo'lib berilgan).
3. Har tuzatishga sinov; so'ng regressiya (BEFORE = `9fbb702` toza worktree, AFTER = RC).
4. Hisobot va lokal commit.

## 2. Bajarilgan tuzatishlar

### 2.1 Savol siyosati — mutaxassis rad etgan savol chiqib ketardi

**Ildiz sabab.** «Savol o'quvchiga chiqadimi» qarori har yo'lda alohida yozilgan edi:
`savol_tanlash` faqat o'zining asosiy so'rovida AI savolini kesardi; adaptiv,
takrorlash, mock va xato daftari kesmasdi. `tests.review_status` ni esa HECH KIM
tekshirmasdi — mutaxassis «xato» yoki «tuzatish kerak» deb belgilagan savol
o'quvchiga chiqaverardi. Ustiga, `savol_tanlash._ball` sifat bonusini
`review_status == "ok"` bilan tekshirardi, panel esa `"tasdiq"` yozadi — bonus
hech qachon ishlamagan (o'lik shart).

**Tuzatish.** Yangi `bot/services/oquv/savol_siyosati.py` — yagona qaror joyi
(`sql_sharti()`, `yaroqlimi()`, `sifat_bonusi()`). Qo'llangan joylar:

| Fayl | Nima o'zgardi |
|---|---|
| `bot/services/oquv/savol_tanlash.py:108,173` | o'lik `"ok"` → kanonik holat; AI+rad shartlari markazlashdi |
| `bot/services/oquv/adaptiv.py` (6 so'rov) | mavzu/qism/usul savollari va «savoli bor mavzu» sanog'i bir xil filtrda |
| `bot/services/oquv/takrorlash.py:211` | takror to'plamiga rad etilgan savol tushmaydi |
| `bot/services/oquv/namuna.py:131` | namuna kartasi rad etilgan savoldan chizilmaydi |
| `bot/handlers/mock/mock_test.py`, `bot/services/mock/mock_store.py` | mock varaqasi ham shu shartda |
| `bot/services/oquv/xatolar.py` | `nashrda` = «qayta berish mumkin»: tarix qoladi, mashqqa chiqmaydi |

Savol MATNI hech qayerda o'zgartirilmadi; hech narsa «tuzatilmadi» yoki to'qilmadi —
faqat ko'rsatish/ko'rsatmaslik qaroriga tegildi.

**Sinov:** `tests/test_savol_siyosati.py` (5 ta) + `tests/test_oquv_dvigatel.py` dagi
mutaxassis sinovi kanonik holatga moslandi.

### 2.2 Video manbasi — yuklangan video «yo'q» hisoblanardi

**Ildiz sabab.** Video ikki xil saqlanadi: `lessons.tg_file_id` (botga
to'g'ridan-to'g'ri yuklangan) va `lessons.video_url` (YouTube navbatidan keyin).
`bot/services/oquv/darvoza.kontent_bormi` faqat `video_url` ni sanardi, ya'ni yangi
yuklangan video mavzuda BOR bo'lsa ham «videosiz» deb baholanardi — holbuki
`journey._video_yubor` uni ayni paytda yuborardi.

**Tuzatish.** Ikkala manba ham sanaladi (`darvoza.py:141-152`).
**Sinov:** `tests/test_video_manbasi.py` (3 ta).

### 2.3 Video o'chirish — tasdiqsiz va fan chegarasisiz DELETE

**Ildiz sabab.** `avid:clear:<topic_id>` bitta bosishda
`DELETE FROM lessons WHERE topic_id=?` qilardi: tasdiq yo'q, iz yo'q, qaytarib
bo'lmaydi; huquq tekshiruvi faqat «video yuklay oladimi» edi, MAVZU FANI
tekshirilmasdi — callback ni qo'lda yuborib boshqa fanning mavzusini tozalash
mumkin edi. Bu `video_slot` ning «eski versiya o'chirilmaydi» qoidasiga ham zid.

**Tuzatish** (`bot/handlers/admin/admin_video.py:147-225`): fan tekshiruvi
(`_fanga_ruxsatmi`), tasdiq ekrani, so'ng qator O'CHIRILMAYDI — `is_published=0`
bo'ladi va log yoziladi.
**Sinov:** `tests/test_video_manbasi.py` (2 ta).

### 2.4 Kunlik bepul chegara — fan bo'yicha emas, JAMI 20

**Ildiz sabab.** Chegara ikki joyda ikki xil edi: `daily_subject_usage`
(fan bo'yicha 20 ta) va eski `users.daily_test_count` (global, `+=` bilan
Pythonda oshadigan, poygaga chidamsiz ustun). Bepul o'quvchi 4 fanni ochib
kuniga 80 ta savol ishlay olardi; Mini App esa o'quvchiga uchinchi
raqamni ko'rsatardi.

**Tuzatish.**
- `bot/services/oquv/kvota.py` — hisob har fanda alohida yozilaveradi,
  lekin CHEGARA shu kundagi hamma fan yig'indisiga qo'yildi. Shart
  `UPDATE ... WHERE (SELECT sum(bepul_answered) ...) < chegara`
  ko'rinishida, ya'ni atomik: poygada ikkinchi so'rov 0 qator yangilaydi.
  `qaytar` endi manfiyga tushmaydi (global yig'indida bitta manfiy qator
  boshqa fanga bepul kvota sovg'a qilardi).
- Premium avvalgidek FANGA bog'liq: premium fanda chegara yo'q va u
  javoblar boshqa fanning bepul zaxirasini yemaydi.
- Eski darvozalar kanonik xizmatga ko'chirildi: `mistakes.py`,
  `katta_takror.py`, `webapp/ui_api.py` (holat ekrani, xato mashqi va
  sessiya hajmi). `tarif.qolgan_savol`/`chegara_tugadimi` DEPRECATED deb
  belgilandi (o'chirilmadi).

**Sinov:** `tests/test_kvota_global.py` (7) — 19/20/21; 10 matematika +
5 tarix + 5 fizika = 20, 21-si hamma fanda yopiq; 8 ta parallel urinishdan
faqat bittasi o'tadi.

### 2.5 Coin ikki marta berilardi

**Ildiz sabab.** `javob_qabul._dublikatmi` faqat `TopicAttempt` bor
oqimda ishlardi; `/test`, xato daftari, katta takror va Mini App
yo'llarida u DOIM `False` qaytarardi. Tez ikki marta bosilgan tugma
ikkinchi javobni ham qabul qilardi: kvota yeyilardi, coin qo'shilardi.
Karaoke esa «qayta urinish» tugmasi bilan har safar coin berardi.

**Tuzatish.** Dublikat oynasi `(user_id, test_id)` bo'yicha, tanlangan
variantga QARAMASDAN aniqlanadi va dublikat `band_qil` dan OLDIN
qaytadi; `record_attempt` da `xp` faqat urinish qatori haqiqatan
yozilgandan keyin (`flush`) qo'shiladi; dublikat aniqlansa kvota
qaytariladi (`DublikatJavob`); karaoke bir ibora uchun bir marta beradi.

**Sinov:** `tests/test_coin_idempotent.py` (5) — 20 ta tez bosish = 1 ta
kvota va 15 coin; karaoke 4 marta urinsa 25 coin bir marta.

### 2.6 Mini App nazariyasi eski/bo'sh chiqardi

**Ildiz sabab.** Botda nazariya uch qavatli (PDF qo'llanma → qism matni →
mavzu matni), Mini App esa faqat PDF qavatini bilardi — PDF yo'q mavzuda
ro'yxat JIMGINA bo'sh qaytardi. Eski `GET /api/topics` esa hali
`topics.description` (AI davridan qolgan matn) ni tarqatardi.

**Tuzatish.** Uch qavatli hal qiluvchi YAGONA joyga chiqarildi
(`nazariya_pdf.qism_qavati` / `mavzu_qavatlari`); `ui_api` va
`journey_api` o'sha joyga murojaat qiladi (mantiq ko'chirilmadi).
Javobda `tur: "pdf" | "matn"` belgisi bor; hech narsa topilmasa
`THEORY_MISSING` ogohlantirishi yoziladi (jim bo'shlik yo'q). Eski
`/api/topics` 410 qaytaradi (mijozi yo'qligi tekshirildi).
Nazariya ekranining premium tekshiruvi RESURS fani bo'yicha kanonik
zanjirga o'tkazildi (yumshatilmadi).

### 2.7 Mavzular jimgina yo'qolardi

`section_no = 0` (ustun sukuti) bo'lgan mavzu bot ro'yxatida ham, Mini
App'da ham KESILARDI — mavzu bazada bor, o'quvchida yo'q. Endi ikkala
ekranda oxirgi blok «Boshqa mavzular» sifatida chiqadi va so'rovga
`SECTION_NO_MISSING` yoziladi. Hech qanday LIMIT qo'shilmadi.

### 2.8 Mini App ketma-ketlik qulfini aylanib o'tish mumkin edi

`POST /api/j/olchov` va `/api/j/qism` mavzu qulfini QAYTA tekshirmasdi:
mijoz ixtiyoriy `topic_id` yuborib matematika/fizikada darslik tartibini
aylanib o'tardi. Endi bot bilan bir xil manba (`progressiya.holat`)
tekshiriladi, 403 `mavzu_qulflangan` qaytadi va log yoziladi; erkin
navigatsiyali fan (tarix) ta'sirlanmaydi.

### 2.9 Admin analitikasi: Fan → Auditoriya → Davr

**Ildiz sabab.** Vaqt oynasi uch joyda uch xil edi (`timedelta(hours=5)`
qo'lda yozilgan; sotuv Excel'i «bugun» ni UTC yarim tunidan, tahlil
Excel'i «7 kun» ni aylanma 7×24 soatdan olardi), auditoriya kesimi
umuman yo'q edi, «ishlagan/ishlamagan» ro'yxati yo'q edi, «Obunalar»
varag'i esa telefon raqamini xomligicha yozardi.

**Tuzatish.** Yagona `Davr` obyekti (`sorov.py`): Bugun / 24 soat /
Kecha / 7 kun / 30 kun / Hammasi / 📅 Oraliq — hammasi Asia/Tashkent
bo'yicha, chegaralari `bot/services/umumiy/vaqt.py` dan. Auditoriya
kesimi VAQTGA BOG'LIQ: obuna oralig'i tanlangan davr bilan kesishsa
o'quvchi o'sha davrda premium hisoblanadi (hozirgi holat emas).
Ishlagan/ishlamagan ta'rifi `diqqat.fanda_oxirgi_oqish` bilan bir xil
(fan ichidagi urinish ∪ o'quv hodisasi), `last_active_at` emas — va
ta'rif ekranda yozib qo'yiladi. Excel sarlavhasida Fan / Auditoriya /
Davr (aniq boshi→oxiri) / Timezone bor; to'liq telefon chiqsa
`EXPORT_PII` audit qatori yoziladi.

### 2.10 Nom birligi — «Zehan Coin»

31 faylda 76 ta `ZehnCoin` va JSON kaliti `zehncoin` → `zehan_coin`;
admin jadvalidagi xom `XP` ustuni ham «Zehan Coin» deb yozildi.


## 3. Sinov natijalari

Taqqos ADOLATLI qilingan: BEFORE — `9fbb702` dan ochilgan ALOHIDA toza
worktree (`E:\soxb\_tmpc_before`), AFTER — RC worktree. Ikkalasi bir xil
buyruq, bir xil muhit bilan yugurtirildi. `tests/e2e*` to'plamlari alohida
jarayonda ishlaydi (har biri import paytida `DATABASE_URL` ni o'rnatadi —
bitta jarayonda ikkinchisi butun sessiyani to'xtatardi).

### 3.1 To'liq to'plam

| | BEFORE (`9fbb702`) | AFTER (RC) |
|---|---|---|
| Asosiy to'plam | 50 failed, **1846 passed**, 344 skipped, 100 errors | 49 failed, **1932 passed**, 347 skipped, 100 errors |
| `tests/e2e` | 15 passed | 15 passed |
| `tests/e2e_biologiya` | 9 failed, 5 passed | 9 failed, 5 passed |
| `tests/e2e_fizika` | 38 skipped | 38 skipped |

**+86 sinov ko'paydi** (yangi yozilgan sinovlar), yiqilganlar soni kamaydi.

### 3.2 Yiqilganlar TO'PLAM sifatida

Sonni emas, ro'yxatni solishtirdim. Yiqilgan fayllar ikkala worktree'da
`BOT_TOKEN` berilgan holda qayta yugurtirildi (to'liq yugurishda token
yo'qligi 9 ta sinovni muhit sababli yiqitardi):

```
BEFORE: 39 failed, 361 passed, 54 skipped, 11 errors
AFTER:  37 failed, 359 passed, 58 skipped, 11 errors

YANGI YIQILGAN: 0
TUZALGAN:       2  (tests/test_nazariya_pdf.py — endi halol `skip`)
```

Qolgan 37 tasi ikkala tomonda AYNAN bir xil va hammasi kontent
artefaktlari yo'qligidan: `fanlar/biologiya/05_taksonomiya/...`,
`data/rebuild/fizika_...`, `question_bank_v2` jadvali — bular `.gitignore`
da, ya'ni ishchi nusxada yo'q. Bu sinovlar BANK QURISH quvuriga tegishli,
bot xulqiga emas.

Bitta qo'riqchi (`test_biology_final_clean.py::test_production_untouched`)
integratsiya shoxida yiqilgan edi: u «bank qurish ishi `bot/` kodiga
tegmasin» deb tekshiradi, bu yerda esa bot kodi ATAYLAB o'zgartiriladi.
Qo'riqchi o'chirilmadi — `integration/...` shoxida SABABI YOZILGAN holda
o'tkazib yuboriladi (kontent shoxlarida avvalgidek ishlaydi).

### 3.3 Lokal E2E — supurgi (12 rol, har tugma bosiladi)

Ikkala kodda bir xil, migratsiyalangan 36 MB lik lokal nusxa ustida
(`.backup` bilan olingan, `cp` emas):

| | BEFORE | AFTER |
|---|---|---|
| Xato | **0** | **0** |
| Jim ekran (bot javob bermadi) | **0** | **0** |
| Bosilgan tugma / qadam | 1358 | 1373 |
| «Huquq teshigi» | 22 | 22 (yangisi yo'q) |

22 ta «teshik» — kirish ochiqligi EMAS: handler'da `admin_only` bor va
begona rol admin ekraniga KIRMAYDI. Muammo javob matnida edi — odam
«⏳ Bu tugma eskirgan» degan YOLG'ON javob olardi va jurnalda bu haqiqiy
nosozlikdan farq qilmasdi. Endi xodim prefiksli tugma begona rolga
«🔒 Bu bo'lim faqat xodimlar uchun» deb javob beradi
(`bot/handlers/umumiy/oxirgi_chora.py`).

### 3.4 Baza tekshiruvi

Sxema O'ZGARMADI — `git diff` bo'yicha `bot/database.py`, modellar va
migratsiyalarda yangi ustun/jadval yo'q (faqat izoh va migratsiyadagi
`updated_at` tuzatishi). Shunga qaramay lokal nusxada tekshirildi:

```
quick_check       -> ok
integrity_check   -> ok
foreign_key_check -> (dev bazada 1 ta eski buzilish: user_topic_progress → topics)
```

Yo'l-yo'lakay `migrations/oraliq_va_daraja5.py` dagi `init_db` NOT NULL
tuzog'i tuzatildi: `app_settings.updated_at` ANIQ yozilmagani uchun
migratsiya HAR QANDAY bazada yiqilardi (ilgari bu faqat release
paketida tuzatilgan, kodga kirmagan edi).

## 4. Bajarilmagani va sababi

1. **15 ta premium foydalanuvchida `premium_subject_id` NULL** (hamma
   fan ochiq) va admin panelidagi «🌐 Barcha fanlar» tugmasi hali ham
   shunday yozuv yaratadi. Bu MAHSULOT qarori (shunday bo'lishi kerakmi
   yoki har fan alohida sotiladimi) — egasining qarorisiz o'zgartirmadim.
   Maʼlumotning o'zi productionda, unga tegilmadi.
2. **Biologiya taksonomiyasi 3/30 mavzu** — qolgan savollarning kaliti
   manbada yo'q. Savol TO'QILMAYDI, shuning uchun bank kengaytirilmadi.
3. **`journey.js` ga ikkinchi nazariya chizuvchisi qo'shilmadi**: u fayl
   nazariyani `ui.js` orqali ochadi, ikkinchi nusxa darrov eskirardi.
   Buning o'rniga shartni qulflaydigan sinov yozildi.
4. **Reyting ekrani** yangi «24 soat / kecha / oraliq» davrlarini
   qo'llab-quvvatlamaydi (eski kunlik/haftalik/oylik oynada qoladi) —
   u alohida hisoblash quvuriga ega.
5. **`tarif.bepul_xabari` / `sessiya_hajmi`** hali eski
   `users.daily_test_count` ni o'qiydi (faqat matn/hajm uchun);
   chegaraning O'ZI kvotadan olinadi.
6. **Emoji/UX «tiklash»** bo'yicha aniq nuqson topilmadi — supurgi
   1373 ekranda jim yoki bo'sh ekran ko'rsatmadi. Aniq misol bo'lsa,
   ayting.

## 5. Yakuniy xulosa

Bajarildi: 4 ta o'qish-uchun audit, 10 ta ildiz sabab tuzatildi, 58 fayl
o'zgardi (+1690/−412), 7 ta yangi sinov fayli, +86 o'tadigan sinov,
0 ta yangi yiqilish, supurgi 12 rolda 0 xato / 0 jim ekran.

PRODUCTIONGA HECH NARSA CHIQMADI: SSH/scp yo'q, migratsiya yo'q, token
yo'q, webhook yo'q, xabar yuborilmadi. Deploy faqat egasining aniq
«PRODUCTIONGA CHIQAR» ruxsatidan keyin bo'ladi.

Deploydan oldin egasi hal qilishi kerak bo'lgan savollar 4-bo'limda
(ayniqsa 1-band: NULL fanli premiumlar).

```
READY_FOR_PRODUCTION_DEPLOY = FALSE
```

Sabab: kod va sinovlar tayyor, lekin (a) deploy uchun ruxsat berilmagan,
(b) 4-bo'limdagi 1-band mahsulot qarorini kutmoqda, (c) bu paket hali
productionga o'xshash bazada (to'liq `data/` bilan) sinalmagan — buning
uchun mashq (rehearsal) bosqichi kerak va u ruxsatdan keyin bajariladi.
