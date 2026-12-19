# 🏗️ AI USTOZ — TO'LIQ LOYIHA STRUKTURASI (MUKAMMAL)

**Sana:** 2026-06-09
**Stack:** Python 3.10+ · aiogram 3.15 · SQLAlchemy 2 (async) · FastAPI · OpenAI · APScheduler
**Holat:** 22 jadval · 17 handler · 6 service · Mini App — barchasi mavjud va bog'langan

---

## 1. UMUMIY ARXITEKTURA (qatlamlar)

```
                    ┌───────────────────────────┐
                    │   TELEGRAM USER / ADMIN    │
                    └─────────────┬─────────────┘
                                  │
              ┌───────────────────┴───────────────────┐
              │                                         │
     ┌────────▼─────────┐                    ┌──────────▼─────────┐
     │   BOT (aiogram)  │                    │  MINI APP (FastAPI)│
     │   run_bot.py     │                    │   run_webapp.py    │
     └────────┬─────────┘                    └──────────┬─────────┘
              │                                          │
   ┌──────────▼──────────┐                   ┌───────────▼──────────┐
   │  MIDDLEWARE         │                   │  auth.py (initData    │
   │  DB + User inject   │                   │  HMAC validatsiya)    │
   └──────────┬──────────┘                   └───────────┬──────────┘
              │                                          │
   ┌──────────▼──────────────────────────┐              │
   │  HANDLERS (router layer, FSM)        │              │
   │  17 ta router — domen bo'yicha       │              │
   └──────────┬──────────────────────────┘              │
              │                                          │
   ┌──────────▼──────────────────────────┐              │
   │  SERVICES (biznes-logika)            │              │
   │  ai · test_engine · speaking ·       │              │
   │  channel_check · latex · extractor   │              │
   └──────────┬──────────────────────────┘              │
              │                                          │
   ┌──────────▼──────────────────────────────────────────▼──────────┐
   │  DATABASE (database.py — SQLAlchemy async)                      │
   │  SQLite (hozir) → PostgreSQL (scale)                            │
   └────────────────────────────────────────────────────────────────┘
```

---

## 2. TO'LIQ FAYL DARAXTI (izohli)

```
testyangiloyiha/
│
├── 📄 run_bot.py              # ▶️ Bot entry point (asyncio.run → bot.main.main)
├── 📄 run_webapp.py           # ▶️ Mini App entry point (uvicorn → webapp.server:app)
├── 📄 requirements.txt        # Python bog'liqliklar (aiogram, sqlalchemy, fastapi, openai, apscheduler...)
├── 📄 .env                    # 🔒 Maxfiy sozlamalar (TOKEN, ADMIN_IDS, CHANNEL_ID, AI_KEY)
├── 📄 .env.example            # Sozlama shabloni (git'ga tushadi)
├── 📄 .gitignore
├── 📄 README.md               # O'rnatish + ishga tushirish qo'llanmasi
├── 📄 start.bat / start.sh    # Windows/Linux ishga tushirish skripti
├── 📄 make_pptx.py            # Yordamchi: PPTX generatsiya (kontent tayyorlash)
│
├── 📁 bot/                    # ════ ASOSIY BOT PAKETI ════
│   ├── __init__.py
│   ├── main.py                # 🎯 Dispatcher, middleware, 17 router ulash, polling start
│   ├── config.py              # ⚙️ Pydantic Settings (.env → settings obyekti)
│   ├── database.py            # 🗄️ 22 SQLAlchemy model + init_db() + session
│   ├── middlewares.py         # 🔌 DatabaseMiddleware + UserMiddleware (har update'ga DB + user)
│   ├── keyboards.py           # ⌨️ Inline & reply tugmalar (markazlashgan)
│   ├── states.py              # 🔄 FSM holatlar (onboarding, test, payment...)
│   │
│   ├── 📁 handlers/           # ──── ROUTER QATLAMI (domen bo'yicha) ────
│   │   ├── common.py          # 🚪 /start, onboarding, til, placement, asosiy menyu, promokod kirishi
│   │   ├── tests.py           # 🧪 Bepul test sessiyasi (/test, next, finish) — kunlik limit
│   │   ├── premium.py         # 💎 Premium paketlar + sales funnel
│   │   ├── ai_handlers.py     # 🤖 AI test · AI tutor · mavzu tushuntirish
│   │   ├── mock_test.py       # 📝 DTM Mock Test (10 savol, vaqt cheklovi, natija)
│   │   ├── karaoke.py         # 🎤 Speaking mashq (matn → ovozli javob)
│   │   ├── referral.py        # 👥 Referal (/ref, do'st chaqirish, XP, leaderboard)
│   │   ├── parent.py          # 👨‍👩‍👧 Ota-ona ulanish (kod) + parent panel + haftalik report
│   │   │
│   │   ├── promocode_user.py  # 🎟️ USER: promokod kiritish → kanal a'zoligi → test ochilishi
│   │   ├── promocode_admin.py # 🎟️ ADMIN: promokod yaratish + AI 20 test + tasdiqlash
│   │   ├── certificate_admin.py# 🏅 ADMIN: sertifikat grant/revoke (user ID orqali)
│   │   ├── manual_test.py     # ✍️ ADMIN: qo'lda test qo'shish (bosqichma-bosqich)
│   │   ├── bulk_import.py     # 📦 ADMIN: ommaviy import (CSV/JSON/AI/PDF-PPT-Excel)
│   │   ├── test_browser.py    # 🔍 ADMIN: testlarni ko'rish/qidirish/o'chirish
│   │   ├── admin.py           # 👑 ADMIN: asosiy panel (stats, pending payments, broadcast)
│   │   └── admin_advanced.py  # 📊 ADMIN PRO: dashboard, funnel, finance, retention, top users
│   │
│   └── 📁 services/           # ──── BIZNES-LOGIKA QATLAMI ────
│       ├── test_engine.py     # ⚙️ Savol tanlash, javob, XP, streak, is_premium() — yadro
│       ├── ai.py              # 🧠 OpenAI-compatible API (test gen, explain, tutor)
│       ├── speaking.py        # 🗣️ Speaking baholash (ovoz → matn → ball)
│       ├── channel_check.py   # ✅ Yopiq kanal a'zoligini tekshirish
│       ├── latex_render.py    # 🔢 LaTeX formula → rasm (matematik savollar)
│       └── document_extractor.py # 📄 PDF/PPT/Excel → matn → AI test
│
├── 📁 webapp/                 # ════ MINI APP (Telegram WebApp) ════
│   ├── __init__.py
│   ├── server.py              # 🌐 FastAPI app (dashboard, test, leaderboard API)
│   ├── auth.py                # 🔐 Telegram initData HMAC-SHA256 validatsiya
│   └── 📁 static/
│       ├── index.html         # SPA: dashboard, test, profil, leaderboard
│       ├── css/style.css      # Premium UI (gradient, animatsiya, dark/light)
│       └── js/app.js          # Frontend logika + Telegram WebApp SDK
│
├── 📁 migrations/             # ════ MA'LUMOTLAR ════
│   ├── __init__.py
│   └── seed.py                # 🌱 Boshlang'ich data (fanlar, mavzular, badge, test)
│
├── 📁 data/                   # ════ RUNTIME DATA (gitignore) ════
│   └── ai_ustoz.db            # 🗄️ SQLite baza (avto-yaratiladi, 501 test mavjud)
│
├── 📁 docs/                   # ════ HUJJATLAR ════
│   ├── LAUNCH_PLAN.md         # 🚀 Zapusk rejasi (reklama, video, timeline)
│   └── PROJECT_STRUCTURE.md   # 🏗️ Ushbu fayl
│
├── 📁 spec/                   # ════ SPETSIFIKATSIYALAR (dizayn hujjatlari) ════
│   ├── 00_OVERVIEW.md         # Umumiy xulosa + prioritetlar
│   ├── 01_bot_architecture.md # To'liq arxitektura (FSM, engine, integration)
│   ├── 02_database_schema.sql # PostgreSQL target schema (22+ jadval)
│   ├── 03_critical_improvements.md # 12 kritik yaxshilanish + moliyaviy prognoz
│   ├── 04_bot_user_flows.md   # 10 ta user oqimi (UX batafsil)
│   └── 05_code_skeleton.py    # Kod skeleton namunasi
│
├── 📁 tools/                  # ════ YORDAMCHI VOSITALAR ════
│   └── cloudflared.exe        # Lokal HTTPS tunnel (Mini App test uchun)
│
└── 📁 venv/                   # Virtual muhit (gitignore)
```

---

## 3. MA'LUMOTLAR BAZASI — 22 MODEL (domen bo'yicha)

`bot/database.py` — barcha modellar bitta faylda, async SQLAlchemy 2.

### 👤 Foydalanuvchi va o'quv yadrosi
| Model | Jadval | Vazifa |
|---|---|---|
| `User` | users | Profil, rol, XP, streak, premium_until, til, daraja |
| `Subject` | subjects | Fan (Matematika, Ingliz, ...) — 3 ta |
| `Topic` | topics | Mavzu (fanga tegishli) — 21 ta |
| `Test` | tests | Savol + variantlar + to'g'ri javob + qiyinlik — 501 ta |
| `TestAttempt` | test_attempts | Har urinish (javob, vaqt, to'g'rilik) — analitika uchun |
| `UserTopicProgress` | user_topic_progress | User × mavzu progressi (foiz, mastered) |

### 💰 Monetizatsiya
| Model | Jadval | Vazifa |
|---|---|---|
| `Payment` | payments | To'lov FSM (paket, summa, chek, status) |
| `CertificateGrant` | certificate_grants | Sertifikat ruxsati (admin grant) |
| `Lesson` | lessons | Video dars metadata (modul, mavzu, kanal link) |

### 🎟️ Promokod tizimi (VIDEO ↔ TEST — yadro mexanizmi)
| Model | Jadval | Vazifa |
|---|---|---|
| `Promocode` | promocodes | Video oxiridagi kod (mavzuga bog'langan) |
| `PromocodeTest` | promocode_tests | Kodga biriktirilgan testlar (20 ta) |
| `PromocodeAttempt` | promocode_attempts | User kod-test sessiyasi |
| `PromocodeAnswer` | promocode_answers | Har savol javobi |
| `UserUnlockedStage` | user_unlocked_stages | User qaysi bosqichni ochgan (gating) |

### 🎮 Gamifikatsiya
| Model | Jadval | Vazifa |
|---|---|---|
| `Badge` | badges | Mukofot ta'rifi — 10 ta |
| `UserBadge` | user_badges | User qo'lga kiritgan badge'lar |

### 👨‍👩‍👧 Ota-ona
| Model | Jadval | Vazifa |
|---|---|---|
| `ParentLink` | parent_links | Tasdiqlangan ota-ona ↔ bola bog'lanishi |
| `ParentLinkCode` | parent_link_codes | 6-xonali ulanish kodi (TTL 15 min) |

### 🗣️ Speaking
| Model | Jadval | Vazifa |
|---|---|---|
| `SpeakingPhrase` | speaking_phrases | Mashq matnlari (en) — 17 ta |
| `SpeakingAttempt` | speaking_attempts | Ovozli javob + ball |

### 👥 / 🤖 Boshqa
| Model | Jadval | Vazifa |
|---|---|---|
| `Referral` | referrals | Do'st chaqirish bog'lanishi |
| `AiChat` | ai_chats | AI suhbat tarixi + xarajat tracking |

---

## 4. HANDLER → FUNKSIYA XARITASI

`bot/main.py` da ulanish tartibi MUHIM (deep-link `parent_`/`ref_` `common`'dan oldin):

```python
parent → referral → karaoke → bulk_import → test_browser → manual_test
→ admin_advanced → certificate_admin → promocode_admin → promocode_user
→ common → tests → premium → mock_test → ai_handlers → admin
```

| Guruh | Handler'lar | Kim ishlatadi |
|---|---|---|
| **Asosiy oqim** | common, tests, premium | Barcha user |
| **Premium kontent** | promocode_user, karaoke, mock_test, ai_handlers | Premium user |
| **O'sish** | referral, parent | Barcha / ota-ona |
| **Admin — kontent** | promocode_admin, manual_test, bulk_import, test_browser, certificate_admin | Admin |
| **Admin — boshqaruv** | admin, admin_advanced | Admin |

---

## 5. ASOSIY OQIM (uchidan-uchiga)

```
/start (common)
  → onboarding: til → yosh → maqsad → placement → daraja
  → asosiy menyu
       ├─ /test (tests) ──── bepul 3/kun → XP/streak → limit → premium CTA
       ├─ /premium (premium) ─ paket → adminga chek → admin tasdiq (admin.py)
       │     → role=premium, premium_until, yopiq kanal invite
       ├─ promokod kiritish (promocode_user)
       │     → channel_check → testlar ochiladi → ishlash
       ├─ /speaking (karaoke) ─ premium gate → ovozli mashq
       ├─ /ai_test (ai_handlers) ─ AI savol + tutor
       ├─ /parent_link (parent) ─ kod → ota-ona ulanadi → panel
       └─ /ref (referral) ─ do'st chaqir → XP
```

---

## 6. SOZLAMALAR (.env — barcha kalitlar)

```ini
BOT_TOKEN=            # 🔴 majburiy — BotFather
ADMIN_IDS=           # 🔴 majburiy — Telegram ID (vergul bilan)
PRIVATE_CHANNEL_ID=  # 🔴 majburiy — yopiq video kanal ID
AI_API_KEY=          # 🟡 AI funksiyalar uchun (OpenAI)
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
WEBAPP_URL=          # 🟡 Mini App (HTTPS shart)
DATABASE_URL=sqlite+aiosqlite:///./data/ai_ustoz.db
BOT_MODE=polling     # polling | webhook
WEB_HOST=0.0.0.0
WEB_PORT=8000
LOG_LEVEL=INFO
```

---

## 7. ISHGA TUSHIRISH

```bash
# 1. Muhit
python -m venv venv && venv\Scripts\activate   # Windows
pip install -r requirements.txt

# 2. Sozlash
copy .env.example .env   # va to'ldiring (TOKEN, ADMIN_IDS, CHANNEL_ID)

# 3. Ishga tushirish (2 terminal)
python run_bot.py        # Terminal 1 — bot (DB + seed avto)
python run_webapp.py     # Terminal 2 — Mini App

# Mini App HTTPS uchun (lokal):
tools\cloudflared.exe tunnel --url http://localhost:8000
```

---

## 8. ZAPUSK UCHUN MUKAMMALLIK — qo'shilsa to'liq bo'ladi

Quyidagilar kodda hali yo'q, lekin **production zapusk** uchun tavsiya etiladi (prioritet bilan):

| # | Element | Nega kerak | Joylashuv |
|---|---|---|---|
| 🔴 1 | **Scheduler / notifications** | Streak push, SRS, win-back — retention yuragi (`apscheduler` requirements'da bor, ulanmagan) | `bot/scheduler.py` |
| 🔴 2 | **Dockerfile + docker-compose.yml** | Bir buyruq bilan deploy, 24/7 ishlash | root |
| 🔴 3 | **Doimiy hosting + systemd/pm2** | Crash'da avto-restart | server |
| 🔴 4 | **DB backup skripti** | Ma'lumot yo'qotmaslik (har kunlik dump) | `tools/backup.sh` |
| 🟡 5 | **Alembic migratsiya** | Schema o'zgarishini xavfsiz boshqarish | `migrations/versions/` |
| 🟡 6 | **Sentry integratsiya** | Xatolarni yashirin qoldirmaslik | `bot/main.py` |
| 🟡 7 | **PostgreSQL'ga ko'chish** | 100+ aktiv userda SQLite lock | `DATABASE_URL` |
| 🟡 8 | **Locales (i18n)** | Lotin/Kirill matnlarni markazlash | `bot/locales/` |
| 🟢 9 | **tests/ (pytest)** | Avtomatik test, regressiyani ushlash | `tests/` |
| 🟢 10 | **Click/Payme API** | Manual o'rniga avto-to'lov | `bot/services/payment.py` |
| 🟢 11 | **Privacy policy / Terms** | Yuridik (16 yoshli userlar) | `docs/legal/` |
| 🟢 12 | **CI/CD (GitHub Actions)** | Avto-deploy + lint | `.github/workflows/` |

### Mukammal struktura (qo'shimchalar bilan)
```
testyangiloyiha/
├── bot/
│   ├── scheduler.py          # 🆕 APScheduler — notification, SRS, mentor scan
│   ├── locales/              # 🆕 uz_lat/ uz_cyr/ (i18n)
│   └── services/
│       └── payment.py        # 🆕 Click/Payme integratsiya
├── tests/                    # 🆕 pytest (unit + integration)
├── migrations/versions/      # 🆕 Alembic
├── docs/legal/               # 🆕 privacy.md, terms.md, refund.md
├── tools/backup.sh           # 🆕 DB backup
├── Dockerfile                # 🆕
├── docker-compose.yml        # 🆕 bot + webapp + postgres + redis + nginx
└── .github/workflows/ci.yml  # 🆕 CI/CD
```

---

## 9. XULOSA

**Hozir tayyor (MVP to'liq):**
✅ 22 jadval · 17 handler · 6 service · Mini App · promokod (video↔test) · premium FSM · referral · parent · admin pro

**Zapusk uchun shart (3 ta):**
1. 🔴 Hosting + `.env` (BOT_TOKEN, CHANNEL_ID)
2. 🔴 Scheduler ulash (notification retention uchun)
3. 🔴 Video kontent (5–7 video → promokod bog'lash)

**Keyin mukammal qiladigan:** Docker · Sentry · PostgreSQL · backup · i18n · tests · Payme API.

> Loyiha **arxitektura jihatdan to'liq va tartibli** — qatlamlar (handler → service → db) toza ajratilgan. Zapusk uchun asosan **infratuzilma + kontent** qoldi, kod emas.
