# 🚀 AI USTOZ — ZAPUSK UCHUN TO'LIQ LOYIHA STRUKTURASI

**Sana:** 2026-06-09
**Holat:** MVP yozilgan (501 test, 21 mavzu, 3 fan, promokod + premium tizimi ishlaydi)
**Maqsad:** Real bozorga chiqish (soft launch → paying user)

---

## 0. LOYIHA BIR JUMLADA

> **AI USTOZ** — Telegram bot orqali Milliy Sertifikat / DTM'ga tayyorlovchi o'quv platformasi.
> Bepul testlar bilan jalb qiladi → premium video kurs + cheksiz test + sertifikat kafolati bilan pul ishlaydi.

Pul oqimi qisqacha:
```
Reklama → bot /start → bepul 3 test/kun → "qiziq" bo'ladi
   → Sertifikat sales funnel → to'lov (chek) → admin tasdiq
   → yopiq kanal (video) + cheksiz test + mentor
```

---

## 1. BOT QANDAY ISHLAYDI (real, kodga asoslangan)

### 1.1 Foydalanuvchi yo'li (user journey)

```
┌─────────────┐
│  REKLAMA    │  Instagram Reels / Telegram / og'izdan-og'iz
└──────┬──────┘
       ↓ link bosadi: t.me/<bot>?start=ref_123 yoki oddiy /start
┌─────────────────────────────────────────────┐
│  ONBOARDING (common.py)                     │
│  • Til (Lotin/Kirill)                       │
│  • Yosh + maqsad (Sertifikat / DTM / ikki)  │
│  • Placement: bir nechta test → daraja      │
│  • Natija + "sizga shu paket tavsiya"       │
└──────┬──────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────┐
│  BEPUL TARIF (tests.py)                      │
│  • Kuniga 3 test                            │
│  • XP, streak, leaderboard, badge           │
│  • Speaking mashq (premium gate)            │
│  • Limit tugadi → "Premium ol" CTA          │
└──────┬──────────────────────────────────────┘
       ↓ qiziqdi
┌─────────────────────────────────────────────┐
│  SALES FUNNEL (premium.py)                   │
│  • Paketlar: 4oy / 6oy / 6oy+DTM            │
│  • "Sertifikat kafolati" ishonchi           │
│  • Adminga yozish → karta → chek yuborish    │
└──────┬──────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────┐
│  ADMIN TASDIQ (admin.py / admin_advanced.py) │
│  • Chek keladi → /verify_payment            │
│  • role=premium, premium_until=+N kun        │
│  • Yopiq kanal invite (member_limit=1)       │
└──────┬──────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────┐
│  PREMIUM TAJRIBASI                           │
│  • Yopiq kanalda VIDEO ko'radi               │
│  • Video oxirida PROMOKOD beriladi           │
│  • Botda kodni kiritadi (promocode_user.py)  │
│  • O'sha mavzu testlari OCHILADI             │
│  • Cheksiz test + mentor + parent panel      │
└─────────────────────────────────────────────┘
```

### 1.2 ENG MUHIM MEXANIZM — Video ↔ Test bog'lanishi (promokod)

Bu loyihaning yuragi va anti-piracy himoyasi:

1. Premium user **yopiq kanalda video darsni ko'radi** (forward/download o'chirilgan).
2. Video **oxirida promokod** aytiladi (masalan: `ALGEBRA_03`).
3. User botga qaytib **kodni kiritadi** → `promocode_user.py` tekshiradi.
4. Kod to'g'ri bo'lsa → o'sha mavzuga oid **test bloki ochiladi** (`user_unlocked_stages`).
5. User testni ishlaydi → XP, progress, badge.

> **Nega bu muhim:** Video ko'rmasdan testga o'ta olmaydi → kontent ketma-ketligi saqlanadi, video qiymati himoyalanadi, user "passiv ko'ruvchi" emas "faol o'rganuvchi" bo'ladi.

### 1.3 Rollar (kodda bor)
| Rol | Kim | Huquq |
|---|---|---|
| `free` | Bepul user | 3 test/kun, leaderboard |
| `premium` (cert) | To'lov qilgan | Cheksiz test, video, mentor, speaking |
| `parent` | Ota-ona | Bola progressini ko'rish (parent.py) |
| admin (`ADMIN_IDS`) | Siz | To'lov tasdiq, broadcast, test/promokod qo'shish |

---

## 2. VIDEO KONTENT — qanaqa, kim oladi, qancha

### 2.1 Qanaqa video kerak (format)

| Parametr | Tavsiya |
|---|---|
| Davomiyligi | **8–12 daqiqa** (1 mavzu = 1 video) |
| Uslub | O'qituvchi + ekran (doska/planshet yozuvi), yuz ko'rinib tursin |
| Til | O'zbek, sodda, "do'st gapirayotgandek" |
| Tuzilishi | 1) Salom + bugun nimani o'rganamiz (30s) → 2) Nazariya + misol (6-9 min) → 3) Xulosa + **PROMOKOD** (30s) → "endi botda shu kodni kirit va testni ishla" |
| Sifat | 1080p, toza ovoz (petlichka mikrofon ~150-300k so'm), yaxshi yorug'lik |
| Joylashuv | **Faqat yopiq Telegram kanal** (download/forward o'chirilgan) |

### 2.2 Kim video oladi (kontent muallifi)

Bu **eng kritik qaror**. 3 variant:

**A) O'zingiz / jamoadagi o'qituvchi** (eng arzon, eng tez)
- Agar siz yoki sherigingiz fanni yaxshi bilsa.
- Tannarx: faqat texnika (mikrofon, telefon shtativ, planshet).

**B) Tajribali repetitor bilan shartnoma** (eng kuchli — TAVSIYA)
- Milliy Sertifikat / DTM'da nomi bor o'qituvchi.
- Kelishuv: **fiksa to'lov ZA video** YOKI **5–10% ulush + maosh**.
- Spec'da yozilgan: *"Mutaxassis ulushini berishni ko'rib chiqing — uzoq muddatli motivatsiya"*.
- Uning nomi reklamada ham ishlatiladi (ishonch).

**C) Bir nechta o'qituvchi (fan bo'yicha)** — keyinroq, scale paytida.

> ⚠️ **Yuridik:** Shartnomada **video kim mulki** ekanini yozing (IP huquqlari). O'qituvchi ketsa ham videolar sizniki qolsin. Maxfiylik kelishuvi (NDA) ham kerak.

### 2.3 Boshlash uchun minimal video soni

- **Soft launch uchun:** 1 fandan **5–7 ta video** (1 modul to'liq) yetadi.
- Har video = 1 mavzu = 20–25 test (bazada test bor, video kerak).
- Keyin haftada 2–3 videodan to'ldirib borasiz.

### 2.4 Video produksiya jarayoni (har video uchun)
```
Skript yozish (o'qituvchi + siz)  →  Yozib olish (1-2 dubl)
  →  Montaj (intro, promokod ekrani)  →  Yopiq kanalga yuklash
  →  Botda promokod yaratish (admin panel)  →  Testlarni mavzuga bog'lash
```

---

## 3. REKLAMA — kimga, qayerda, qanaqa

### 3.1 KIMGA reklama qilamiz (target auditoriya)

**Asosiy (1-darajali):**
- **11-sinf o'quvchilari** (16–18 yosh) — Milliy Sertifikat / DTM topshiradi.
- **Abituriyentlar** (18–20 yosh) — qayta topshiruvchilar.

**To'lov qiluvchi (2-darajali — pul shu yerda):**
- **OTA-ONALAR** (35–50 yosh) — pulni ular to'laydi!
  - Ularga alohida murojaat: *"Bolangiz tayyorgarligini telefoningizdan kuzating"* (parent panel).
  - Kanal: **Facebook + Instagram** (ota-onalar ko'p).

**Geografiya:** Avval 1–2 viloyat / shahar (Toshkent + 1 viloyat), keyin kengaytirish.

### 3.2 QAYERDA reklama (kanallar, prioritet)

| Kanal | Prioritet | Nega |
|---|---|---|
| **Instagram Reels** | 🔴 1 | Spec: *"Reels TikTok'dan ko'ra konversiya yaxshi"*. O'quvchilar shu yerda. |
| **Telegram kanallar** (ta'lim, DTM bloglari) | 🔴 1 | Bot Telegram'da — bir klikda o'tadi |
| **Facebook** | 🟡 2 | Ota-onalarga yetish uchun |
| **TikTok** | 🟡 2 | Qo'shimcha reach |
| **Og'izdan-og'iz / referral** | 🟢 3 | Botda referral tizimi BOR (`referral.py`) — har do'st = bonus/cashback |
| **Maktab/repetitor hamkorlik** | 🟢 3 | O'qituvchilar orqali sinfga kirish |

### 3.3 QANAQA reklama (kreativ — qanday video/post)

**A) "Hook" Reels (15–30 sek) — eng ko'p ishlatiladi:**
- *"DTM'da matematikadan 2500 ball olishning 1 sirri"* → qiziqarli misol → "to'liq darsni botda bepul ko'r → link"
- *Misol yechib berib*, "shu xil 500 ta test botda bepul" → CTA.
- Talaba sharhi (test): *"3 oyda B1'dan B2'ga chiqdim"* (sertifikat olganlardan video oling — spec'da bor).

**B) Natija / ijtimoiy isbot (social proof):**
- "X talaba sertifikat oldi", screenshot natijalar, leaderboard.

**C) Ota-onaga post (Facebook):**
- *"Farzandingiz qancha o'qiyapti — bilasizmi? Endi telefoningizdan ko'ring."*

**D) Bepul jalb (lead magnet):**
- "Bepul 7 kun premium sinov" yoki "bepul placement test — darajangizni bil".

### 3.4 Reklama voronkasi (funnel) va byudjet

```
Reels ko'rish (10,000) 
  → profil/link bosish (500, ~5%)
  → bot /start (300, 60%)
  → onboarding tugatish (200)
  → bepul test ishlash (150)
  → sales funnel ko'rish (45)
  → to'lov (5–10) ← real konversiya
```

- **Soft launch byudjeti:** spec bo'yicha **2–5 mln so'm** Instagram reklama.
- **CAC (1 user jalb narxi):** realistik **~120k so'm** (spec, optimist emas).
- **CTA har joyda bitta bo'lsin:** "Botni och → bepul boshla".

### 3.5 Reklama matni shabloni (tayyor)
```
🎓 DTM/Sertifikatga tayyormisan?

✅ 500+ test — BEPUL boshlaysan
✅ Har mavzuga video dars
✅ Darajangni bilib, shaxsiy reja olasan
✅ Sertifikat kafolati bilan

👉 Hoziroq boshla: t.me/<bot_username>
```

---

## 4. ZAPUSK BOSQICHLARI (timeline)

### 🔴 BOSQICH 0 — Tayyorgarlik (1–2 hafta) — HOZIR
- [ ] **O'qituvchi bilan shartnoma** (video muallifi + IP huquqlari)
- [ ] `.env` to'ldirish: `BOT_TOKEN`, `ADMIN_IDS`, `PRIVATE_CHANNEL_ID`, (ixtiyoriy `AI_API_KEY`)
- [ ] **Yopiq kanal** ochish (download/forward o'chirilgan), botni admin qilish
- [ ] To'lov rekvizit: **Click/Humo karta** + (keyin Payme/Click API)
- [ ] MChJ / yakka tartibdagi tadbirkor ro'yxati (rasmiy to'lov uchun)
- [ ] Privacy policy + foydalanish shartlari (refund qoidalari) matni

### 🟡 BOSQICH 1 — Kontent + Beta (2–3 hafta)
- [ ] **Birinchi 5–7 video** yozish + montaj + kanalga yuklash
- [ ] Har videoga **promokod** yaratish + testlarni bog'lash (admin panel bor)
- [ ] Test bazasini tekshirish (501 ta bor — sifatini ko'rib chiqing)
- [ ] **Beta: 10–20 user** (tanish o'quvchilar) — bug yig'ish, UX tuzatish
- [ ] To'lov oqimini real chek bilan sinab ko'rish (1 ta test to'lov)

### 🟢 BOSQICH 2 — Soft launch (1 oy)
- [ ] Instagram reklama (2–5 mln so'm)
- [ ] Birinchi **paying user'lar** — har biri bilan shaxsan suhbat (spec maslahati)
- [ ] Sales skript + admin javob shablonlari
- [ ] Referral tizimini yoqish (do'st chaqir → bonus)
- [ ] Kunlik statistika kuzatish (admin panelda bor)

### 🔵 BOSQICH 3 — O'sish (2–4 oy)
- [ ] Videolarni to'ldirish (haftada 2–3)
- [ ] SRS (takrorlash) tizimi — retention uchun (spec'da reja bor)
- [ ] Notification engine (streak, win-back)
- [ ] Sertifikat olgan har userdan **video sharh** olish → reklama
- [ ] Break-even maqsad: **4-oy** (spec realistik prognoz)

---

## 5. TEXNIK CHECKLIST (zapuskdan oldin)

### Tayyor (kodda bor) ✅
- Bot skeleton, onboarding, bepul test engine, XP/streak/leaderboard
- Premium / to'lov FSM (manual), admin tasdiq, yopiq kanal invite
- **Promokod tizimi** (video → kod → test), referral, parent-link
- Speaking/karaoke, mock test, AI handlers, LaTeX render, bulk import
- Mini App (FastAPI + initData HMAC)

### Zapuskdan oldin shart ⚠️
- [ ] `.env` to'ldirilgan va `BOT_TOKEN`/`PRIVATE_CHANNEL_ID` ishlayapti
- [ ] **Hosting:** doimiy server (Hetzner/DO ~€5–30/oy) — hozir lokal/ngrok
- [ ] Mini App uchun **HTTPS domen** (`WEBAPP_URL`) — Telegram talab qiladi
- [ ] **Backup:** DB har kuni (hozir SQLite — `data/ai_ustoz.db`)
- [ ] **Sentry** (error monitoring) — boshidan ulang (spec maslahati)
- [ ] Bot 24/7 ishlashi (systemd / docker / pm2 — crash bo'lsa qayta ishga tushsin)

### Keyinroq (scale bo'lganda) 🔵
- [ ] SQLite → **PostgreSQL** (100+ aktiv userda kerak — spec'da yozilgan)
- [ ] Redis (sessiya, cache)
- [ ] Webhook (hozir polling — debug uchun yaxshi)
- [ ] Click/Payme API integratsiya (avto-to'lov, manual o'rniga)

---

## 6. NARX VA MONETIZATSIYA (spec asosida)

| Paket | Narx | Kimga |
|---|---|---|
| Bepul | 0 | Jalb qilish (3 test/kun) |
| 4 oy | 999,000 so'm | Bazasi bor talaba |
| 6 oy | 1,399,000 so'm ⭐ | Eng mashhur |
| 6 oy + DTM AI | 1,999,000 so'm | Sertifikat + DTM |

**Kafolat:** Sertifikat olmasa — pul qaytariladi (refund qoidalari aniq bo'lsin: <30% kurs + <14 kun = 100%).

**Realistik prognoz (spec):** Break-even 4-oy, 1-yil daromad ~2.9 mlrd so'm, foyda ~2.1 mlrd. ROI ~60x.

---

## 7. JAMOA / KIM NIMA QILADI

| Rol | Kim | Vazifa |
|---|---|---|
| **Egasi / product** | Siz | Strategiya, sotuv, admin tasdiq |
| **Kontent (o'qituvchi)** | Repetitor (shartnoma) | Video yozish, skript, test sifati |
| **Sales / admin** | Siz yoki 1 odam | Chek tasdiqlash, savollar, mentor |
| **Marketing** | Siz yoki SMM | Reels, reklama, target |
| **Texnik (backend)** | Dasturchi | Bot, server, bug, scale |

> Boshlanish uchun **2–3 odam** yetadi: siz (admin+sales) + o'qituvchi (video) + dasturchi (yarim stavka).

---

## 8. TARTIB BO'YICHA — NIMANI BIRINCHI QILISH

1. **O'qituvchi bilan kelishuv** (busiz hech narsa yo'q) ← eng birinchi
2. `.env` + yopiq kanal + karta rekvizit (1 kun)
3. Birinchi 5 video yozish + kanalga + promokod bog'lash (1–2 hafta)
4. 10–20 beta user bilan sinab ko'rish (1 hafta)
5. Doimiy serverga ko'chirish (1 kun)
6. Instagram reklama → soft launch (2–5 mln so'm)
7. Birinchi to'lovlar → har user bilan suhbat → iteratsiya
8. Video to'ldirish + referral + sharh yig'ish → o'sish

---

**Xulosa:** Kod tayyor (MVP ishlaydi). Zapusk uchun **2 ta real bo'shliq** bor:
1. 🎬 **Video kontent** (o'qituvchi + 5-7 video) — bu eng kritik
2. 🌐 **Doimiy hosting + .env** (texnik sozlash)

Bu ikkitasi hal bo'lsa — soft launch qilsa bo'ladi.
