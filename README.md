# 🎓 AI USTOZ — Telegram Bot + Mini App

Milliy Sertifikat va DTM imtihonlariga tayyorlanish uchun aqlli o'quv platforma.

## ✨ Xususiyatlar

### Bot
- 🆓 Bepul tarif: kuniga 3 ta test, leaderboard, streak, XP
- 💎 Premium: cheksiz testlar, AI Tutor, video kurslar
- 🤖 AI Test Generator (premium) — istalgan mavzuga
- 💬 AI Tutor (suhbat) — premium
- 📝 Mavzu tushuntirish — AI yordamida
- 👑 Admin panel: statistika, to'lov tasdiqlash, broadcast
- 📦 Manual sales flow: chek yuborish → admin tasdiqlash → avto-aktivatsiya
- 🔔 To'lov verifikatsiyasi → yopiq kanal invite link

### Mini App
- 🎨 Premium UI/UX dizayn (gradient'lar, animatsiya)
- 📊 Dashboard: profil + statistika + zaif mavzular
- 🧪 Test ishlash: chiroyli interfeys, vaqt tracker, haptic feedback
- 🏆 Leaderboard real-time
- 👤 To'liq profil + mavzular progressi
- 🌗 Telegram theme'ga moslashish (light/dark)
- 📱 Mobile-first responsive dizayn
- 🔐 Telegram WebApp initData HMAC validatsiya

---

## 🚀 Boshlash

### 1. Klonlash va virtual muhit
```bash
git clone <your-repo-url>
cd testyangiloyiha
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 2. Bog'liqliklarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. `.env` sozlash
`.env.example` ni `.env` ga ko'chiring va sozlamalarni to'ldiring:

```bash
cp .env.example .env
```

`.env` ichidagi majburiy maydonlar:
- `BOT_TOKEN` — [@BotFather](https://t.me/BotFather) dan oling
- `ADMIN_IDS` — sizning Telegram ID (bir nechta vergul bilan)
- `AI_API_KEY` — OpenAI API kalitingiz (premium funksiyalar uchun)
- `WEBAPP_URL` — Mini App URL'i (HTTPS bo'lishi shart Telegram uchun)

### 4. Bot va Mini App'ni ishga tushirish

**Terminal 1 — Bot:**
```bash
python run_bot.py
```

**Terminal 2 — Mini App server:**
```bash
python run_webapp.py
```

Mini App URL: `http://localhost:8000` (lokal test uchun ngrok ishlatish kerak)

### 5. Mini App'ni Telegram'ga ulash
1. [@BotFather](https://t.me/BotFather) ga kiring
2. `/mybots` → botingizni tanlang → `Bot Settings` → `Menu Button`
3. Mini App URL'ini kiriting (HTTPS bo'lishi shart)
4. Yoki `/newapp` orqali yangi Web App yarating

---

## 🌐 Production deploy

### Variant 1: Cloud server (Hetzner / DigitalOcean)
```bash
# Server'da
git clone ...
cd testyangiloyiha
docker-compose up -d  # docker-compose.yml yaratish kerak

# Nginx + SSL (Let's Encrypt) sozlash
# Domain: app.ai-ustoz.uz
```

### Variant 2: Lokal test (ngrok)
```bash
# Mini App'ni HTTPS orqali eksport qilish
ngrok http 8000
# Berilgan URL'ni .env'da WEBAPP_URL ga qo'ying
# Bot'ni qayta ishga tushiring
```

---

## 📁 Loyiha tuzilishi

```
testyangiloyiha/
├── .env.example         # Sozlamalar shabloni
├── .gitignore
├── requirements.txt
├── run_bot.py           # Bot entry point
├── run_webapp.py        # Mini App server entry
├── README.md
│
├── bot/
│   ├── config.py        # Pydantic settings
│   ├── database.py      # SQLAlchemy models + session
│   ├── keyboards.py     # Inline & reply keyboards
│   ├── states.py        # FSM states
│   ├── middlewares.py   # DB + User middleware
│   ├── main.py          # Bot entrypoint
│   ├── services/
│   │   ├── ai.py        # OpenAI integration (test gen, tutor)
│   │   └── test_engine.py  # Test logic, XP, streak
│   └── handlers/
│       ├── common.py    # /start, onboarding, menu
│       ├── tests.py     # Test ishlash
│       ├── premium.py   # Premium paketlar + to'lov
│       ├── ai_handlers.py  # AI test, tutor
│       └── admin.py     # Admin panel
│
├── webapp/
│   ├── server.py        # FastAPI app
│   ├── auth.py          # Telegram initData HMAC validation
│   └── static/
│       ├── index.html
│       ├── css/style.css
│       └── js/app.js
│
├── migrations/
│   └── seed.py          # Boshlang'ich ma'lumotlar
│
├── spec/                # Loyiha spetsifikatsiyalari (markdown)
└── data/
    └── ai_ustoz.db      # SQLite (auto-yaratiladi)
```

---

## 🔧 Komandalar

### Bot komandalari
- `/start` — boshlanish, onboarding
- `/test` — tasodifiy test
- `/topics` — mavzular ro'yxati
- `/profile` — profil
- `/leaderboard` — reyting
- `/premium` — premium paketlar
- `/admin` — admin panel (faqat admin)

### Admin komandalari (admin panel ichida)
- 📊 Statistika
- 💳 Kutilayotgan to'lovlar
- 👥 Foydalanuvchilar
- 📢 Broadcast
- ➕ AI orqali test qo'shish

---

## 🧪 Test database'ni qayta yaratish
```bash
rm data/ai_ustoz.db
python run_bot.py  # avto-yaratadi va seed data yuklaydi
```

---

## 💎 Premium aktivatsiya jarayoni

1. User `/premium` bossadi → paket tanlaydi
2. Bot karta ma'lumotlarini ko'rsatadi
3. User chek (screenshot) yuboradi
4. Admin'larga notification + tasdiqlash tugmasi
5. Admin "Tasdiqlash" bossadi:
   - User'ning `role = premium`
   - `premium_until = +N kun`
   - Yopiq kanal invite link yaratiladi (1 marta ishlatish)
   - User'ga welcome xabar avtomatik yuboriladi

---

## 🤖 AI funksiyalari

OpenAI-mos API ishlaydi (`AI_BASE_URL` o'zgartirilishi mumkin):

- **Test generator**: `gpt-4o-mini` orqali yangi test JSON formatda
- **AI Tutor**: kontekstli suhbat (oxirgi 6 sikl xotirada)
- **Mavzu tushuntirish**: mavzu nomi → ta'rif + formula + misol
- **Xarajat tracking**: `ai_chats` jadvalida har bir murojaat saqlanadi

**Tannarx**: gpt-4o-mini = $0.15/1M input + $0.60/1M output → o'rtacha 1 test = ~$0.0005 (≈ 6 so'm)

---

## 🛡 Xavfsizlik

- ✅ Telegram WebApp initData HMAC-SHA256 validatsiya
- ✅ Admin-only endpoints role check
- ✅ Daily rate limit (bepul user uchun)
- ✅ Concurrent payment'larga himoya (status state machine)
- ✅ Yopiq kanal invite link: `member_limit=1`
- ⚠️ Production'da: HTTPS majburiy, environment variables, Sentry monitoring

---

## 📊 KPI Monitoring

Admin panel orqali bugungi statistika:
- Yangi foydalanuvchilar
- Aktiv foydalanuvchilar (bugun)
- Premium aktivlar
- Bugungi testlar soni
- Daromad (bugun + 30 kun)
- AI xarajati (bugun, USD)
- Kutilayotgan to'lovlar

---

## 🐛 Muammolarni hal qilish

**Bot ishlamayapti:**
```bash
# .env tekshirib BOT_TOKEN to'g'ri belgilanganini tekshiring
python -c "from bot.config import settings; print(settings.BOT_TOKEN[:10])"
```

**Mini App'da "Invalid init data":**
- HTTPS orqali ochilganini tekshiring (Telegram local file:// ni qabul qilmaydi)
- `BOT_TOKEN` .env va WebApp serverda mos kelishini tekshiring
- ngrok ishlatish: `ngrok http 8000`

**Database lock:**
SQLite SQL serverlarning konkurensiyasi past — production'da PostgreSQL ga ko'chish tavsiya etiladi:
```python
# bot/config.py'da:
DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/aiustoz"
```

---

## 🚀 Keyingi qadamlar (roadmap)

### v1.1 (2-3 oy)
- [ ] SRS engine (spaced repetition) — Anki algoritmi
- [ ] Anti-cheat (variant shuffle, time anomaly)
- [ ] Parent verification flow
- [ ] Refund FSM
- [ ] Notification engine (10 template)

### v2.0 (4-6 oy)
- [ ] Adaptive difficulty (IRT)
- [ ] Video kurslar (yopiq kanal integration)
- [ ] Mentor auto-assignment
- [ ] Webinar tizimi
- [ ] PostgreSQL migration
- [ ] Mathpix OCR (matematik input)
- [ ] A/B testing framework

---

## 📞 Aloqa

- 📧 Email: support@ai-ustoz.uz
- 📱 Telegram: [@ai_ustoz_support](https://t.me/ai_ustoz_support)

---

## 📜 Litsenziya

Proprietary — AI USTOZ MChJ © 2026
