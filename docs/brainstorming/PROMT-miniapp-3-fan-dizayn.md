# PROMT — 3 fanli Mini App dizayni (brainstorm uchun)

> Quyidagi matnni to'liq nusxalab `/brainstorm` ga yuboring.
> Tayyorlangan: 2026-08-12 · Manba: loyihaning real kodi va bazasi tahlili.

---

## PROMT (nusxalanadigan qism)

Telegram Mini App uchun **noldan mukammal dizayn tizimi va ekran arxitekturasini**
o'ylab chiqamiz. Natija shunday bo'lishi kerakki, uni **serverda hozir ishlab
turgan mini app o'rniga bosqichma-bosqich chiqarib yuborish** mumkin bo'lsin —
ya'ni dizayn "chiroyli konsept" emas, **deploy qilinadigan** bo'lsin.

### 1. Mahsulot nima

O'zbekistondagi **Milliy Sertifikat va DTM ga tayyorlov** platformasi.
Telegram bot + Mini App. Foydalanuvchi — 15-18 yoshli abituriyent, telefonda,
ko'pincha sekin internetda. Ota-ona ham farzand progressini kuzatadi.

Brend: ekspert o'qituvchi nomidan yuritiladi ("AI" so'zi brendda ishlatilmaydi).
Ohang: **do'st, ustoz, g'amxo'r** — sotuvchi emas. "Siz" deb murojaat.
Qo'rqitish, buyruq, "hoziroq sotib ol" yo'q.

### 2. Uchta fan — asosiy talab

Mini app **bir vaqtning o'zida uch fanni** ko'tarishi kerak:

| Fan | Kontent o'ziga xosligi |
|---|---|
| **Matematika** | LaTeX formulalar (KaTeX), kasr/ildiz/daraja, geometrik shakllar (SVG/TikZ dan render), grafiklar |
| **Fizika** | Formulalar + **o'lchov birliklari**, vektorlar, sxemalar (elektr zanjiri, kuchlar), jadval-konstantalar, kattalik belgilari |
| **Kimyo** | Kimyoviy formulalar (indekslar: H₂SO₄), **reaksiya tenglamalari** (→, ⇄, koeffitsiyentlar), tuzilish formulalari, Mendeleyev jadvali, moddalar rangi/holati |

Uchalasi ham bitta ilova ichida, lekin **har biri o'z his-tuyg'usiga ega**
bo'lishi kerak (rang aksenti, ikonografiya, kontent bloklari) — shu bilan birga
**bitta dizayn tizimi** ichida qolishi shart. Fan almashtirish (subject switcher)
markaziy tajriba: user bir kunda ikkita fanni aralashtirib ishlaydi.

Muhim savol: fanni **qayerda** almashtirish kerak — global header'dami,
onboarding'dami, yoki har bir bo'limda alohidami? Har variantning navigatsiyaga,
statistika/streak hisobiga va premium mantiqiga ta'sirini ko'rib chiqing.

### 3. Hozirgi holat (serverda turgani)

**Texnika:** FastAPI backend + statik SPA (bitta `index.html`, vanilla JS,
CSS). Telegram WebApp SDK, KaTeX (CDN), Inter shrifti.
Fayllar: `webapp/static/index.html` (410 qator), `css/style.css` (1729),
`css/modern.css` (270), `js/app.js` (1096). Backend: `webapp/server.py`.

**Mavjud API (shartnoma buzilmasligi kerak yoki kengaytmasi hujjatlashtirilsin):**
`/api/me`, `/api/topics`, `/api/leaderboard`, `/api/weak-topics`,
`/api/test/next`, `/api/test/answer`, `/api/topic/{id}/progress`,
`/api/tutor/chat`, `/api/mock/start`, `/api/mock/submit`,
`/api/explain/{topic_id}`, `/api/admin/*`, `/api/health`.

**Mavjud ekranlar:** Bosh sahifa (user kartasi, 3 ta stat — streak/XP/aniqlik,
kunlik CTA, tezkor tugmalar, mavzular grid, progress ro'yxati, zaif mavzular,
premium banner) · Barcha mavzular · Test (savol + variantlar + feedback) ·
Natija · Reyting · Profil (sozlamalar, tema) · Tutor (chat, premium lock) ·
Mock test (DTM simulyatsiya: 10 savol / 20 daqiqa) · Admin panel (3 tab:
umumiy, mavzular jadvali, foydalanuvchilar).

**Pastki nav:** Bosh · Test · Tutor · Reyting · Profil (+ Admin yashirin).

**Hozirgi dizayn muammolari (tanqidiy baholang):** rang o'zgaruvchilari haddan
tashqari ko'p (9 ta gradient, jumladan `--gradient-sunset`, `--gradient-ocean`
— brendga aloqasi yo'q), hamma joyda emoji ikonalar (🏠🧪👨‍🏫🏆👤) —
"template" hissi beradi, Telegram tema o'zgaruvchilari bilan o'z palitrasi
aralashib ketgan, bir fanga mo'ljallangan (fan tushunchasi UI da umuman yo'q),
`style.css` 1729 qator — tizim emas, to'plam.

**Brend palitrasi (asos sifatida, lekin qayta ko'rib chiqilsin):**
Indigo `#5145E5` · Teal `#06B6D4` · Oltin `#FBBF24` · Navy `#1E1B4B` ·
Kulrang `#64748B`. Shior: "Bilimga — ishonch bilan".

### 4. Baza va kontent hajmi (dizayn shu raqamlarga bardosh berishi kerak)

- `subjects` — 4 yozuv (math, math_sert, physics, english); yangi fan qo'shish
  kod o'zgartirmasdan bo'lishi kerak
- `topics` 288 · `subtopics` 364 · `method_types` **3832** · `tests` 620
- `question_bank_v2` — **20 815 savol** (LaTeX matn + rasm variantlari)
- Gamifikatsiya: `badges` (10), `user_badges`, `user_topic_progress`,
  `user_unlocked_stages`, streak/XP/aniqlik
- Boshqa mexanizmlar: `promocodes` (yopiq kanaldan kod → test to'plami),
  `referrals`, `parent_links` (ota-ona kuzatuvi), `certificate_grants`,
  `payments`, `mentor_alerts`, `ai_chats`, `speaking_attempts`

Ya'ni: mavzular ro'yxati **288 ta**, usul turlari **3832 ta** — oddiy
"grid of cards" bu hajmda ishlamaydi. Ierarxiya, qidiruv, filtr va
"keyingi qadam" tavsiyasi dizaynning markaziy masalasi.

### 5. Nima kerakligini aniqlashtiring va yechim taklif qiling

Quyidagilarni **birma-bir** ochib bering, har biri bo'yicha 2-3 variant
taklif qiling va **bittasini tavsiya qiling** (nega — asoslab):

**A. Dizayn tizimi**
1. Rang tizimi: brend + 3 fan aksenti + semantik ranglar (to'g'ri/xato/ogohlantirish).
   Telegram'ning `themeParams` bilan qanday yashaydi? Light/dark ikkalasi ham.
2. Tipografika: o'zbek lotin diakritikalari (o', g', sh, ch) + LaTeX matni bir
   qatorda turganda qanday ko'rinadi? Shrift tanlovi va o'lchov shkalasi.
3. Ikonografiya: emoji o'rniga nima? (line icon set / custom / fan belgilari)
4. Spacing, radius, soya, animatsiya tokenlari — nechta bo'lsin, ortiqchasi kesilsin.
5. Komponentlar ro'yxati: savol kartasi, variant tugmasi, feedback bloki,
   progress halqasi, mavzu kartasi, streak indikatori, premium lock, skeleton,
   toast, bottom sheet.

**B. Kontent renderi (eng nozik qism)**
6. Formula render: KaTeX qoladimi yoki server tomonda oldindan render? Sekin
   internetda CDN yiqilsa nima bo'ladi?
7. Fizika sxemalari va kimyo tuzilish formulalari — SVG, rasm yoki inline?
   Dark mode'da rasm fonlari qanday?
8. Kimyo reaksiya tenglamalari uzun bo'lganda kichik ekranda qanday ko'chadi?
9. Savol matni + 4 variant + shakl — 360px enlikda qanday joylashadi?

**C. Navigatsiya va axborot arxitekturasi**
10. Fan almashtirish joyi va mexanikasi (yuqoridagi savol).
11. 288 mavzu / 3832 usul turi ichida yo'l topish: qidiruv, filtr, "davom
    ettirish", tavsiya. Foydalanuvchi ilovani ochganda **birinchi ko'radigan
    narsa** nima bo'lishi kerak?
12. Bottom nav nechta element? Hozirgi 5+1 to'g'rimi?
13. Ota-ona ko'rinishi alohida ekranmi yoki alohida ilovami?

**D. O'quv tajribasi (bu shunchaki UI emas)**
14. Test sessiyasi ritmi: savol → javob → izoh → keyingi. Qayerda to'xtash,
    qayerda tabriklash, qayerda "dam ol" deyish?
15. Xato javobdan keyin nima ko'rsatiladi — to'g'ri javobmi, yechimmi,
    o'xshash misolmi? Uchalasining ta'sirini solishtiring.
16. Zaif mavzular bilan ishlash tsikli qanday yopiladi?
17. Streak/XP/badge — motivatsiya beradimi yoki bezovta qiladimi? O'zbek
    abituriyent konteksti uchun qaysi mexanika ishlaydi?

**E. Biznes qatlami**
18. Premium lock qayerda va qanday ko'rsatiladi — bosim o'tkazmasdan, lekin
    qiymatni ko'rsatib. Brend ohangiga zid bo'lmasin.
19. Promokod tajribasi (yopiq kanaldan kod → test) mini app'da qanday joy oladi?
20. Referral va sertifikat ekranlari.

**F. Texnik ko'chirish (server yangilanishi)**
21. Hozirgi vanilla JS SPA saqlanadimi, yoki framework'ga o'tiladimi? Har
    variantning narxi (bundle hajmi, deploy murakkabligi, Telegram ichida
    ishga tushish tezligi).
22. Yangi dizaynni **bosqichma-bosqich** chiqarish rejasi: qaysi ekran birinchi,
    eski API bilan qanday yashaydi, orqaga qaytish (rollback) qanday.
23. Mavjud API'ga qanday **minimal** qo'shimchalar kerak (masalan
    `/api/subjects`, `/api/me` ga `subject_id`) — shartnoma buzilmasin.
24. Ishlash mezonlari: birinchi ekran necha soniyada, offline holat, 3G da.

### 6. Sifat mezoni

Yakuniy dizayn shu savollarga "ha" deb javob berishi kerak:

- Foydalanuvchi ilovani ochib **10 soniya ichida** nima qilishini biladimi?
- Uch fan bir ilovada turganda **chalkashlik** yo'qmi?
- Matematik formula, fizik sxema va kimyoviy tenglama **bir xil sifatda**
  ko'rinadimi?
- Dizayn "shablon" emas, **o'z yuziga ega** — lekin arzon "kreativ" ham emasmi?
- 288 mavzu va 20 000 savolni ko'targanda ham **sodda** qoladimi?
- Uni serverdagi mavjud ilovaga **bosqichma-bosqich** chiqarib bo'ladimi?

### 7. Kutilayotgan natija

Brainstorm yakunida quyidagilar bo'lsin:

1. **Qarorlar ro'yxati** — har bandi bo'yicha tanlangan variant va sababi
2. **Dizayn tokenlari** — aniq qiymatlar bilan (rang, shrift, spacing, radius)
3. **Ekranlar xaritasi** — qaysi ekran, nima ko'rsatadi, qayerga olib boradi
4. **Komponentlar ro'yxati** — nomlari va holatlari (default/hover/disabled/loading)
5. **3 fan farqlanishi jadvali** — nima umumiy, nima har fanga xos
6. **Ko'chirish rejasi** — bosqichlar, API o'zgarishlari, risklar
7. **Ochiq savollar** — nima hal qilinmagan, kimdan javob kerak

Menga savol berishdan tortinmang — noaniq joyni taxmin qilib emas, so'rab
aniqlang. Har bir taklif uchun "nega aynan shunday" degan javob bo'lsin.
