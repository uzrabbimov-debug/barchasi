# UZZEHN — mahsulot holati anketasi (09.09.2026)

> Raqamlar **lokal `data/ai_ustoz.db` nusxasidan** olingan; serverdagi baza
> biroz farq qilishi mumkin. «Yo'q / reja» deb yozilgan joylar — hali
> qilinmagan.

---

## 1. Loyiha haqida umumiy ma'lumot

| | |
|---|---|
| Loyiha nomi | UZZEHN (kodda `BRAND_NAME`) |
| Shior | «O'rganishning xotirjam yo'li» |
| Telegram bot | @uzzehn_bot |
| Sayt / Mini App | uzzehn.uz · Mini App — o'sha serverdagi FastAPI (`WEBAPP_URL`), Telegram WebApp sifatida ochiladi |
| Nima uchun | Milliy sertifikat va DTM ga tayyorlanayotgan o'quvchi bir joyda: mavzu → video → nazariya → test → xato tahlili → mock oladi. Repetitor topa olmaydigan o'quvchiga tizimli, o'lchanadigan tayyorgarlik |
| Asosiy maqsad | Har mavzuni ≥80% ga o'zlashtirish + mock ballini oshirish |
| Auditoriya | 15–18 yosh, 9–11-sinf va abituriyentlar (onboardingda yosh: 15-16 / 17 / 18 / 19+) |
| Ota-onalar | Ha, cheklangan: «👨‍👩‍👧 Ota-onamni ulash» — kod bilan ulanadi (`parent_links`, `parent_link_codes`), farzand natijasini ko'radi |
| Asosiy mahsulot | **Ikkalasi** — onboardingda tanlanadi: Milliy Sertifikat / DTM / ikkalasi (`users.goal`) |
| Hozirgi fanlar (faol) | Matematika · Fizika (MS) · Tarix (MS) |
| Bazada bor, lekin **o'chirilgan** | Ingliz tili (MS), Matematika (MS alohida), Kimyo, Biologiya — `subjects.is_active = 0`, botda «tez orada» deb chiqadi |
| Keyingi fanlar | Kimyo, Biologiya, Ona tili, Ingliz tili — reja |

---

## 2. Botga kirgandan keyingi hozirgi flow

**Yangi o'quvchi:**

```
/start
 → Salomlashuv + til tanlash (🇺🇿 Lotin / Ўзбекча Кирилл)
 → Yosh (15-16 / 17 / 18 / 19+)
 → Maqsad (🎓 Milliy Sertifikat / 📚 DTM / 🚀 Ikkalasi)
 → FAN tanlash (Matematika / Fizika / Tarix; qolganlari «tez orada»)
 → «🎯 Darajamni aniqlash» taklifi  →  [Boshlash] yoki [Keyinroq]
 → BOSH MENYU
```

Telefon raqam, viloyat va sinf **so'ralmaydi** (bazada maydon bor, oqimda yo'q).

**Bosh menyudan o'quv oqimi:**

```
🚀 O'rganish
 → Bo'limlar ro'yxati → Mavzular ro'yxati (🔒 qulf / ✅ o'zlashtirildi belgisi bilan)
 → Mavzu ekrani:  🎬 Video dars · 📘 Nazariya (PDF/matn) · ✅ Testni boshlash
 → Test: savol → A/B/C/D → darhol to'g'ri/xato + yechim
        · «🤔 Tushunmadim» → qisqa (micro) video
 → Yakun: ≥80% → mavzu o'zlashtirildi, keyingisi ochiladi
          <80% → qayta ishlash (2 marta ketma-ket yiqilsa → mentorga signal)
```

**Rol bo'yicha ayri oqimlar** (`/start` da darhol ajraladi):
- **Video admin** → 🎬 Mutaxassis paneli (faqat o'z faniga video yuklash)
- **Mutaxassis** → 🔬 Tahlil paneli (kim oqsayapti · zaif savollar · usul kesimi)
- **Admin / bosh admin** → 👑 Admin menyu

---

## 3. Hozirgi bosh menyu

Bosh ekranda ataylab **atigi 4 tugma** (02.09.2026 qarori — ilgari 6 ta edi, asosiy harakat yo'qolardi):

```
🚀 O'rganish
📈 Rivojim      📊 Tahlil
⚙️ Menyu
```

`⚙️ Menyu` ichida:

```
🔄 Fan: <joriy fan>
📱 Mini App
🎓 Mock test          🎯 Darajamni aniqlash
📕 Xato daftari       🏆 Reyting
🎁 Do'st chaqirish    👨‍👩‍👧 Ota-onamni ulash
💎 Premium            🎟 Promokod        (faqat bepul foydalanuvchiga)
ℹ️ Yordam
🏠 Bosh menyu
```

«AI yordamchi» alohida tugma sifatida bosh menyuda **yo'q** — AI mavzu ichida
(«🤔 Tushunmadim», «Mavzu ustozi», yechim) va Mini App tutor chatida ishlaydi.

---

## 4. Fanlar bo'yicha hozirgi holat

Lokal bazadagi raqamlar:

| Fan | Mavzu | Savol | Video dars | Mock |
|---|---:|---:|---:|---:|
| Matematika | 213 | 20 537 | bor (asosiy qism) | 1 nashrda (30 savol) |
| Fizika (MS) | 22 | 14 786 | qisman | 1 nashrda (45 savol) |
| Tarix (MS) | 390 | 1 293 | yo'q (reja) | 1 nashrda (45 savol) |
| Matematika (MS) | 48 | 0 | — | 1 tayyorlanmoqda |
| Ingliz tili | 5 | 0 | — | — |
| Kimyo / Biologiya | 0 | 0 | — | — |

Jami: **36 616 savol**, **678 mavzu**, **1 459 qism mavzu**, **11 558 usul turi**,
**93 video dars** (57 asosiy + 33 micro + 3 matnli), **245 foydalanuvchi**
(208 bepul, 30 premium, 5 admin, 2 video admin).

### Matematika
- Ishlaydi: to'liq oqim — bo'lim → mavzu → video → nazariya (PDF qo'llanma) → test → yechim → mock.
- Mavzular: Bo'lim → Mavzu → Qism mavzu → **Usul turi (misol turi)** — eng chuqur taksonomiya shu fanda.
- Video: bor, lekin hamma mavzuga emas.
- Savol turi: hozircha **faqat variantli (mcq)**; ochiq savol dvigateli yozilgan (`answer_kind='ochiq'`), bazada hali ishlatilmagan.
- Yechim: har savolda `explanation`; bo'lmasa AI yechib beradi (`yechim.py`).
- Natija: to'g'ri javob foizi + qism-mavzu kesimi; ≥80% → o'zlashtirildi.

### Fizika (MS)
- 14 786 savol botga chiqarilgan (avgust ishida bank↔bot bo'shlig'i topilib tuzatilgan).
- Rasmli savollar — kesilgan original rasm bilan.
- Mavzu tuzilishi yiriklashgan (22 mavzu), qism-mavzu darajasi matematikachalik chuqur emas.
- Mock: MS-F-01 «Sodda» — 45 savol / 150 daqiqa / 100 ball, nashrda.

### Tarix (MS)
- 390 mavzu — 11 ta darslik bo'yicha (6–11-sinf), dars ichidagi tartibda.
- Savol: 1 293 — **asosiy tanqislik shu yerda** (kaliti bor manba oz; taxminan 3 000+ savol yetishmaydi).
- Nazariya: darslik betlari + terilgan varaqalar (341–390 terilgan, qolgani kesilgan bet rasmi).
- Video: yo'q — reja.
- Mock: 22.03.2026 varianti nashrda.

### Biologiya / Kimyo / Ona tili / Ingliz tili
Hali yo'q. Fan qatori bazada bor (kimyo, biologiya, ingliz tili), `is_active=0`.
Reja: avval savol banki va taksonomiya, keyin botga ochish.

---

## 5. Test bazasining strukturasi

Asosiy jadval `tests` (SQLAlchemy, SQLite):

```
tests
  id                 int
  topic_id           → topics.id            (mavzu)
  method_type_id     → method_types.id      (usul turi / misol turi, ixtiyoriy)
  question_text      text
  options            JSON   [{"id":"A","text":"..."}, ...]
  correct_option_id  str(2) "A".."D"  yoki ochiq savolda sentinel "=" / "x"
  answer_kind        'mcq' | 'ochiq'
  open_answer        text (ochiq savolda javob kaliti)
  explanation        text (yechim)
  difficulty         float
  source             str   ('admin', manba nomi, 'ai' …)
  is_premium_only    bool
  is_published       bool
  is_ai_generated    bool
  reviewed_at / reviewed_by      — inson ko'zi bilan tekshirilganmi va kim
  total_attempts / correct_attempts
  created_at
```

Rasm alohida ustunda emas — savol matnida/LaTeX render orqali yoki bank
tomonidagi `question_bank.image_path` da (kitobdan kesilgan original bet).

Yordamchi jadval `question_bank` — PDF/kitobdan ajratilgan xom savollar
(manba fayli, bet, raqam, to'liq blok, ball og'irligi, javob, moslik
darajasi, rasm yo'li, ustuvorlik). Botga chiqishdan oldin shu yerda turadi.

Urinishlar: `test_attempts` (user_id, test_id, topic_id, selected_option_id,
is_correct, time_seconds, `solution_used` — yechim ko'rilgandan keyingi javob
foizga qo'shilmaydi, attempted_at).

Jami ~40 jadval: users, subjects, topics, subtopics, method_types, tests,
test_attempts, user_topic_progress, lessons, mentor_alerts, payments,
sotuvlar, promocodes (+test/attempt/answer), badges, user_badges, referrals,
parent_links, certificate_grants, ai_chats, app_settings, mock_tests,
mock_test_items, mock_attempts, mock_answers.

---

## 6. Mavzular strukturasi (taksonomiya)

```
Fan (subjects)
 └── Bo'lim (topics.section / section_no — alohida jadval emas)
      └── Mavzu (topics)
           └── Qism mavzu (subtopics)
                └── Usul turi / misol turi (method_types)
                     · kanonik shablon
                     · namunaviy ishlangan misol
                     · qiyinlik, chastota
```

Savol `topic_id` ga majburiy, `method_type_id` ga ixtiyoriy bog'lanadi.
Video dars `subtopic_id` (asosiy daraja) yoki `method_type_id` ga bog'lanadi.
Sinf darajasi alohida emas — tarixda «bo'lim» sifatida darslik (sinf) ishlaydi.

---

## 7. Test ishlash mexanizmi

| Savol | Javob |
|---|---|
| Ketma-ketmi yoki random? | Adaptiv tanlov: mavzu ichida qism-mavzular bo'ylab reja tuziladi, yaqinda to'g'ri yechilgan savol qaytmaydi |
| Bir sessiyada nechta savol? | Kurs a'zosiga **30 ta** (`JOURNEY_QUESTIONS`), bepulga **5 ta** (`BEPUL_SESSIYA`) |
| Kunlik chegara | Bepul: **10 savol/kun** (`KUNLIK_BEPUL`). Premium: cheksiz |
| Vaqt bormi? | Mavzu testida yo'q (vaqt yoziladi, cheklamaydi). Mock testda bor |
| To'g'ri/noto'g'ri darhol ko'rinadimi? | Ha, har javobdan keyin |
| Yechim darhol chiqadimi? | Ha — «Yechimni ko'rish». Yechim ko'rilgandan keyingi javob foizga qo'shilmaydi (`solution_used`) |
| «Tushunmadim» | Bosilsa — o'sha savol/usulga bog'langan **qisqa video** yoki AI tushuntirishi |
| Qayta ishlash | Ha — mavzu <80% bo'lsa qayta to'plam beriladi |
| Noto'g'ri savol saqlanadimi? | Ha — 📕 **Xato daftari**: oxirgi urinishi xato bo'lgan savollar qaytariladi (alohida jadval emas, `test_attempts` dan hisoblanadi) |
| Test tarixi | Foizlar va mavzu progressi ko'rinadi; urinishlar ro'yxati foydalanuvchiga ko'rsatilmaydi (adminda bor) |
| Unutishga qarshi | Mavzu o'zlashtirilgach **7 → 30 → 90 kun**dan keyin qisqa takror tekshiruvi ochiladi (`takror_sanasi`, `takror_bosqichi`) |
| Mentor eskalatsiyasi | Bir mavzuda 2 marta ketma-ket yiqilsa — adminga/mentorga signal (`mentor_alerts`) |

---

## 8. Milliy sertifikat MOCK

- **Bor**, ishlaydi. Har fan uchun alohida variant (`mock_tests.subject_id`).
- Format: **45 topshiriq / 150 daqiqa / 100 ball** — rasmiy MS formatiga moslangan.
  (Matematikada qisqa mashq varianti ham bor: 30 savol / 90 daqiqa.)
- Savol turlari: yopiq (A–D) va ochiq javobli — mock javob klaviaturasi
  fanga qarab `math` yoki `text` bo'ladi.
- Kirish rejimi (`entry_mode`): `solve` — savollar botda birma-bir;
  `submit` — PDF ni yechib, faqat javoblarni kiritish; `both` — o'quvchi tanlaydi.
- Taymer: `timed` (vaqt tugasa avtomatik yakun) yoki `untimed` (mashq).
- Urinish: sukut bo'yicha **1 marta** (`max_attempts=1`). Tugallanmagan urinish
  sanalmaydi — aloqa uzilsa o'quvchi o'z urinishiga qaytadi.
- Ball: har slotning MS og'irligi (`mock_test_items`) bo'yicha xom ball →
  foiz. Ustiga **Rasch (1PL IRT)** modeli: qobiliyat θ, standart xato,
  kutilgan ball, zaif mavzular. Shuning uchun turli variant natijalari
  solishtiriladi. ⚠️ Savol qiyinligi hozircha ekspert qo'ygan ball
  og'irligidan olinadi — javob soni yetgach `tools/rasch_calibrate.py` bilan
  qayta kalibrlanadi.
- Natija rejimi: `instant` yoki `after_close` (jonli mock kuni — hamma
  ishlaydi, natija admin yopgandan keyin birdan e'lon qilinadi, guruh/kanalga
  umumiy natija yuboriladi).
- Kirish kodi bilan yopiq tarqatish (kanalga PDF posti + kod) mavjud.
- Natijada ko'rinadi: ball, foiz, to'g'ri/xato soni, bo'lim kesimi, vaqt,
  zaif mavzular; to'liq tahlil — premiumga (`analysis_level`).
- Sertifikat balini **prognoz qilish** — hali yo'q, reja (θ dan hisoblash uchun asos bor).

---

## 9. Natijalar va analitika

**O'quvchi ko'radi** (📈 Rivojim / 📊 Tahlil / Mini App dashboard):
umumiy to'g'ri foizi, ishlangan testlar soni, XP, streak, mavzu bo'yicha
progress va o'zlashtirilgan mavzular, zaif mavzular, xato daftari,
reyting (leaderboard), mock natijasi va tahlili.

**Admin / mutaxassis ko'radi:**
- 📊 **Xatolar matritsasi** — mavzu × qism kesimida qayerda yiqilyapti
- 🔍 **Kim oqsayapti** — o'quvchi va uning zaif mavzusi
- **Zaif savollar** — ko'pchilik xato qilayotgan savollar
- **Usul kesimi** — qaysi yechish usuli qiynayapti
- O'quvchilar hisoboti, bitta o'quvchi bo'yicha kesim
- Savol bankasi holati, video qamrovi grafigi, tizim diagnostikasi
- 📊 **Excel eksport** — jadvalni faylga chiqarish
- **Har kuni 08:00** da fan admini «kim oqsayapti» ro'yxatini avtomatik oladi

---

## 10. AI hozir nima qiladi?

- Bot ichida, **OpenAI-mos API** (`AI_BASE_URL`), model **`gpt-4o-mini`** (sozlanadi).
- Qiladi:
  - savolni yechib beradi (`solve_question`) va yechim yozadi (`yechim.py`)
  - xatoni tushuntiradi (`explain_question`)
  - mavzuni tushuntiradi (`explain_topic`), «Mavzu ustozi» suhbati (kontekst bilan)
  - kanonik shablondan yangi misol generatsiya qiladi (`generate_example_from_template`)
  - o'xshash testlar tuzadi (`generate_similar_tests`), tutor chat (`chat_tutor`)
  - xarajat hisobi (`estimate_cost_usd`)
- **Qilmaydi:** rasmni tanimaydi (vision yo'q), keyingi testni AI tavsiya
  qilmaydi (tavsiya qoidaviy — `recommender.py` + adaptiv sikl).
- Formulalar: LaTeX matn sifatida yoziladi va **rasmga render qilinadi**
  (`latex_render`) — Telegramda formula chiroyli chiqishi uchun.
- Muhim qoida: **savol to'qilmaydi** — o'quvchiga chiqadigan savol faqat real
  manbadan. AI generatsiyasi misol/tushuntirish uchun, bank uchun emas.

---

## 11. Video dars va o'quv kontenti

- Mutaxassis videoni **botga yuboradi** → bot uni Telegram kanalida saqlaydi
  (`tg_file_id`) → navbat orqali **YouTube (unlisted)** ga ko'chiradi.
  - Kvota: YouTube kuniga ~**6 ta** yuklash; ortiqchasi navbatda qoladi.
  - Telegram Bot API 20 MB dan katta faylni bermaydi → bunday video
    `holat = "katta"` bo'lib Telegramda qoladi.
  - Telegram nusxasi **zaxira sifatida hech qachon o'chirilmaydi**.
- Video turlari: **main** (mavzu boshidagi asosiy dars) va **micro**
  («Tushunmadim» bosilganda), qo'shimcha **text** (matnli dars).
- Biriktirish darajasi: qism mavzu (asosiy), usul turi (aniqlashtirish).
- Har mavzuga video **hali biriktirilmagan** — 678 mavzuga 93 dars.
- Nazariya: PDF qo'llanma betlari (bot ichida varaqlanadi) + matnli dars +
  qism-mavzu tavsifi. Tarixda darslik betlari.
- Formula/qoida to'plami: qisman (`FORMULA_TAVSIYA.md`, qo'llanmalar).
- **Flashcard — yo'q, reja.**

---

## 12. Tarif va monetizatsiya

**Bepul:** kuniga 10 savol, sessiyada 5 ta, mavzular va nazariyaning ochiq
qismi, daraja aniqlash (haftada 1 marta), reyting, XP/streak, xato daftari,
bepul mocklar (`access_level='free'`).

**Premium:** cheksiz test, 30 savollik to'liq sessiya, video darslar, AI
tutor, mock to'liq tahlili, yopiq kanal taklifi.

| Paket | Narx | Muddat |
|---|---:|---:|
| Premium 1 oy | 199 000 so'm | 30 kun |
| Premium 3 oy | 499 000 so'm | 90 kun |
| Premium 6 oy | 899 000 so'm | 180 kun |
| Premium 12 oy | 1 599 000 so'm | 365 kun |
| 55 kun — to'liq | 0 (faqat admin beradi) | 55 kun |

- **To'lov tizimi:** integratsiya yo'q. Qo'lda oqim — karta raqamiga o'tkazma
  → chek rasmini botga yuborish → admin tasdiqlaydi → obuna avtomatik
  yoqiladi + yopiq kanalga invite link. Payme/Click — **reja**.
- **Muhim tuzoq:** obuna **fanga bog'langan** (`premium_subject_id`). Admin
  obuna berganda o'zi turgan fan yoziladi; o'quvchi boshqa fanga o'tsa
  hammasi qulflangan ko'rinadi.
- **Promokod:** bor — kod bilan yopiq to'plam/testlar ochiladi
  (`promocodes`, 20 ta test, 80% lock mexanikasi).
- **Referral:** bor — «🎁 Do'st chaqirish».
- **Trial:** alohida trial yo'q; bepul tarifning o'zi trial vazifasini bajaradi.
- Botdan tashqari sotuvlar alohida yozib boriladi (`sotuvlar` jadvali).

---

## 13. Ro'yxatdan o'tish

Hozir olinadigan ma'lumot:

| Maydon | Holat |
|---|---|
| Telegram ID, ism, username | avtomatik (majburiy) |
| Til (lotin/kirill) | majburiy |
| Yosh | majburiy |
| Maqsad (MS / DTM / ikkalasi) | majburiy |
| Fan | majburiy (bir marta, keyin almashtiriladi) |
| Daraja aniqlash testi | ixtiyoriy (o'tkazib yuborish mumkin) |
| Telefon | bazada maydon bor, **so'ralmaydi** |
| Viloyat / sinf / imtihon sanasi | **yo'q, reja** |

---

## 14. Gamification

| Element | Holat |
|---|---|
| XP | ✅ bor (`users.xp`) |
| Streak | ✅ bor (kunlik seriya) |
| Reyting / leaderboard | ✅ bor |
| Badge | ⚠️ jadval bor (`badges`, `user_badges`), berish mexanikasi to'liq emas |
| Level | ❌ yo'q (daraja faqat diagnostika natijasi) |
| Liga | ❌ yo'q |
| Kunlik topshiriq | ❌ yo'q, reja |
| Bonus | qisman — referral va promokod orqali |

---

## 15. Telegram bot va Mini App

**Telegram bot (asosiy mahsulot):** onboarding, fan tanlash, mavzular,
video, nazariya (PDF varaqlash), test, xato daftari, mock, reyting, premium
sotib olish oqimi, promokod, referral, ota-ona ulash, bildirishnomalar,
admin/mutaxassis/video panellari, deep link (`?start=premium`).

**Mini App (FastAPI + statik JS):** dashboard (profil, statistika, zaif
mavzular), mavzular va progress, test ishlash, mock ishlash (rasmli
savollar, javob kiritish), nazariya betlari, tutor chat, leaderboard,
admin ko'rinishi (overview, users, topics, tahlil).

Kirish: Telegram `initData` HMAC validatsiyasi + bot imzolagan qisqa muddatli
belgi (iOS'da `initData` yo'qolib qolgani uchun qo'shilgan).

---

## 16. Texnik arxitektura

| Qatlam | Texnologiya |
|---|---|
| Backend (bot) | Python 3.10, **aiogram 3** (polling; webhook rejimi sozlanadi) |
| Backend (web) | **FastAPI** + uvicorn (`run_webapp.py`) |
| Frontend | Statik HTML/CSS/vanilla JS (`webapp/static`), Telegram WebApp SDK |
| Database | **SQLite** + `aiosqlite`, **SQLAlchemy 2 (async)**; `DATABASE_URL` orqali Postgres'ga ko'chirsa bo'ladi |
| Migratsiya | Qo'lda yozilgan skriptlar (`migrations/*.py`), Alembic emas |
| Fayl saqlash | Telegram (`file_id`) + YouTube (unlisted) + serverdagi `data/` |
| AI | OpenAI-mos API, `gpt-4o-mini` |
| Payment | Yo'q (qo'lda chek + admin tasdiq) |
| Analytics | Ichki (bot ichidagi hisobotlar, Excel eksport); tashqi analytics yo'q |
| Admin panel | Telegram bot ichida (alohida veb-panel yo'q; Mini App'da faqat ko'rish) |
| Testlar | pytest — 100+ test fayli (`tests/`), shu jumladan e2e va qbank darvozalari |
| Deploy | Linux server, `server_update.sh` / `full_update.sh` skriptlari |

**Papkalar:**

```
bot/          handlers/{umumiy,oquv,mock,sotuv,admin,ekspert}
              services/{oquv,mock,ai,kontent,sotuv,hisobot,umumiy}
              database.py · mock_models.py · keyboards.py · config.py
webapp/       server.py · journey_api.py · mock_api.py · auth.py · static/
tools/        qbank/ (savol banki quvuri) · mocktest/ (variant qurish)
              materials/ · video/ · supurgi/ (server tekshiruvi) · qollanma/
migrations/   bir martalik ko'chirish skriptlari
tests/        pytest
docs/         qarorlar, auditlar, qo'llanmalar
data/         ai_ustoz.db, rasmlar
```

**Asosiy API endpointlar:** `/api/me`, `/api/topics`, `/api/topic-video/{id}`,
`/api/test/next`, `/api/test/answer`, `/api/topic/{id}/progress`,
`/api/weak-topics`, `/api/leaderboard`, `/api/tutor/chat`, `/api/explain/{id}`,
`/api/j/*` (journey: holat, olchov, qism, javob, bilmadim, yechim, nazariya,
rasm), `/api/mock/*` (open, answer, finish, result, rasm), `/api/admin/*`,
`/api/tahlil/*`, `/api/lead`.

---

## 17. Admin panel

Rollar **4 daraja** (`bot/services/sotuv/rollar.py`):

| Rol | Nima qila oladi |
|---|---|
| **Bosh admin** | hammasi + **rol berish** |
| **Admin** | premium berish, promokod, sertifikat, savol bankasi, mock boshqaruvi, hisobotlar |
| **Video admin** | faqat o'ziga biriktirilgan fanga video yuklash |
| **Mutaxassis** | faqat tahlil: matritsa, kim oqsayapti, zaif savollar, usul kesimi + savol tekshirish |

Bor: test tekshirish/nashrdan olish, mavzu tahrirlash, video yuklash va
biriktirish, mock yaratish (qo'lda kalit bilan ham) va nashr qilish,
foydalanuvchilar ro'yxati va bitta o'quvchi kesimi, premium/sertifikat
berish va olib qo'yish, promokod yasash, kursga qo'shish/chiqarish,
broadcast, Excel eksport, ommaviy import (bulk import), video kanalini
bog'lash, tizim diagnostikasi.

Yo'q: veb admin panel, test **yozish/tahrirlash** to'liq interfeysi (savol
qo'shish asosan `tools/` quvuri orqali), mavzu **qo'shish** (migratsiya
skripti bilan).

---

## 18. Kontentni kim va qanday kiritadi?

```
Manba (PDF / DOCX / kitob / mock varianti)
  ↓  tools/qbank/pdf_extract.py · docx_extract.py   — matn va rasm ajratish
  ↓  crop.py                                        — savol rasmini kesish
  ↓  dedup.py / dedup_merge.py                      — takrorlarni yig'ish
  ↓  taksonomiyaga bog'lash (topic / subtopic / method_type)
  ↓  kalit_tekshir.py · javob_nizosi.py             — javob kaliti nizolari
  ↓  gates.py + 20+ «darvoza»                       — sifat tekshiruvi
  ↓  bot_darvoza.py                                 — bank ↔ bot bo'shlig'i
  ↓  bank_to_bot.py                                 — tests jadvaliga ko'chirish
  ↓  BOT
```

Video: mutaxassis → botga yuboradi → kanal → navbat → YouTube (unlisted).

Qat'iy qoida: **savol to'qilmaydi**, faqat real manbadan. Shu qoida
buzilgani uchun ilgari ~1 900 savol bankdan chiqarib tashlangan.

---

## 19. Sifat nazorati

- **Darvozalar (gates):** 20 dan ortiq avtomatik tekshiruv — javob kaliti,
  rasm mavjudligi va yagonaligi, dublikat, taksonomiyaga bog'lanish,
  bank↔bot mosligi. `--qatiy` rejimida relizni to'xtatadi.
- **Inson tekshiruvi:** botda `/tekshir` — tasodifiy **tekshirilmagan** savol
  chiqadi, o'qituvchi «✅ To'g'ri / 🚫 Xato» deydi. Xato savol darhol
  nashrdan olinadi (o'chirilmaydi). Kim va qachon ko'rgani `reviewed_by`,
  `reviewed_at` da yoziladi. Hozircha savol **bir marta** ko'riladi.
- **Serverda supurgi:** `tools/supurgi/` — 12 rol bo'yicha to'liq oqimni
  bosib chiqadi; shart — **0 xato / 0 jim javob**.
- **AI yechimlari** mutaxassis tahriridan o'tadi (avtomatik nashr emas).
- **Manba saqlanadi:** `question_bank.source` + bet + raqam, `tests.source`.
- **Foydalanuvchi xato savol haqida xabar bera oladimi?** ❌ Yo'q — reja.
  Hozir faqat admin/mutaxassis topadi.

---

## 20. UZZEHN metodologiyasining hozirgi holati

Amaldagi sikl:

```
(ixtiyoriy) Daraja aniqlash — har mavzudan 1 ta savol, 10 savol
        ↓  daraja + zaif mavzular + qayerdan boshlash tavsiyasi
Bo'lim → Mavzu
        ↓
🎬 Asosiy video dars   →   📘 Nazariya (PDF qo'llanma / matnli dars)
        ↓  (ikkisi ko'rilmaguncha test tugmasi ochilmaydi)
✅ TEST (30 savol; bepulga 5)
        ↓  har javobda: to'g'ri/xato + yechim
        ↓  «Tushunmadim» → micro video / AI tushuntirish
YAKUN
   ≥80% → mavzu o'zlashtirildi → keyingi mavzu ochiladi
   <80% → qayta to'plam · 2 marta yiqilsa → mentorga signal
        ↓
📕 Xato daftari (oxirgi urinishi xato bo'lgan savollar qaytadi)
        ↓
🔁 Takror: 7 → 30 → 90 kundan keyin qisqa tekshiruv
        ↓
🎓 MOCK (45 savol / 150 daqiqa / 100 ball) → Rasch tahlili → zaif mavzular
```

Ya'ni: **diagnostika → nazariya → video → test → xato → takrorlash → mock**
sxemasi allaqachon kodda bor; yetishmayotgani — barcha fanga video va
nazariya qamrovi, tarixda savol banki, va mockdan keyin **avtomatik
individual reja** tuzilishi.

---

## 21. Kelajakda qanday bo'lishini xohlayman

- O'quvchi kirganda bilim darajasi fan bo'yicha aniqlansin va **kunlik
  individual reja** bersin (bugun: shu 2 mavzu, 20 savol, 1 takror).
- Har fan o'z metodologiyasiga ega bo'lsin: matematikada usul-turi darajasida
  mashq, tarixda sana/shaxs/voqea xotira sikli (flashcard + spaced
  repetition), fizikada formula + masala turi.
- AI xatoni **sabab bo'yicha** tasniflasin (bilmadi / e'tiborsizlik / vaqt
  yetmadi / noto'g'ri usul) va shunga qarab keyingi qadamni tanlasin.
- Mock natijasidan **sertifikat bali prognozi** (θ → ball) va «bugungi
  sur'atda imtihonga qancha qolgan» ko'rsatkichi.
- Skill graph: mavzular orasidagi bog'liqlik — zaif mavzu topilganda uning
  **asosi** (prerequisite) ham tekshirilsin.
- Ota-ona uchun haftalik avtomatik hisobot.
- Payme/Click integratsiyasi va o'z-o'zidan yangilanadigan obuna.

---

## 22. Hozirdagi eng katta muammolar

1. **Tarixda savol tanqisligi** — 390 mavzuga atigi 1 293 savol; kaliti bor
   manba oz. ~3 000+ savol yetishmaydi.
2. **Video qamrovi past** — 678 mavzuga 93 dars. «Video ko'rmaguncha test
   ochilmasin» qoidasi bilan birga bu o'quvchini to'sib qo'yishi mumkin.
3. **Obuna fanga bog'langani** — premium olgan odam boshqa fanga o'tsa
   hammasi qulflangan ko'rinadi; qo'llab-quvvatlashga eng ko'p shu tushadi.
4. **Metodologiya uch fanda bir xil** — tarix xotira fani, matematika
   ko'nikma fani, lekin ikkalasi ham «video → test → 80%» siklida yuradi.
5. **Mock → o'quv sikli bog'lanmagan** — mock zaif mavzuni ko'rsatadi, lekin
   avtomatik reja tuzilmaydi, o'quvchi o'zi topib borishi kerak.
6. **Sifat nazorati bir qatlamli** — savol bir marta ko'riladi, foydalanuvchi
   xato savol haqida xabar bera olmaydi.
7. **To'lov qo'lda** — chek → admin → aktivatsiya; kechikish va yo'qotish bor.
8. **Bepul → pullik konversiya o'lchanmaydi** — voronka analitikasi yo'q.
9. **SQLite** — bir server uchun yetadi, o'sish bo'lsa Postgres kerak.
10. **Ochiq savol** dvigateli tayyor, lekin bankda ochiq savol yo'q (hammasi mcq).

---

## 23. Sizdan aynan nima kutaman

Ustuvorlik tartibida:

1. **Har fan uchun alohida pedagogik metodologiya** — matematika, fizika,
   tarix (keyin biologiya, ona tili): qanday o'lchanadi, qanday takrorlanadi,
   mastery mezoni nima.
2. **Diagnostika → skill graph → adaptiv tanlov → mastery** algoritmi: qaysi
   savolni kimga, qachon berish; mavzular orasidagi bog'liqlikni qanday qurish.
3. **Xatolar tizimi** — xatoni sabab bo'yicha tasniflash va shunga mos aralashuv.
4. **MOCK → individual reja** — natijadan avtomatik kunlik/haftalik reja
   chiqarish va sertifikat ballini prognoz qilish.
5. Bot UX ni shu metodologiyaga moslab qayta ko'rib chiqish (menyu, oqim,
   bepul/pullik chegara joyi).

**Qo'shimcha material.** Screen recording va skrinshotlar alohida
yuboriladi. Texnik tomoni uchun shu hujjatdagi DB sxemasi, endpoint ro'yxati
va papka strukturasi yetarli bo'lishi kerak; kerak bo'lsa `bot/database.py`,
`bot/mock_models.py` va `webapp/` ni to'liq yuboraman.
