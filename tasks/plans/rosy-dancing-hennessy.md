# Reja: Botni adaptiv o'quv sikliga to'liq moslash

## Context (nega bu kerak)

`D:\soxb\malumot` dagi qo'lyozma qaydlar (4 rasm) AI USTOZ botining **adaptiv o'quv siklini** chizadi:
o'quvchi mavzu bo'yicha **mutaxassis videosini** ko'radi → **test** ishlaydi → tushunmasa **bitta tugma** bosib
o'sha shablonga oid **kichik videoni** oladi → **80% chegara** bo'yicha mavzuni **qaytaradi** (`<80%`) yoki
**keyingi mavzuga** o'tadi (`≥80%`). Qiynalgan o'quvchi mentor/adminга eskalatsiya qilinadi.

Hozirgi bot bu mantiqning qismlarini alohida joylarda saqlaydi, lekin **yagona asosiy oqimda emas**:
- 80% gate + qayta/oldinga faqat **promokod** oqimida (`promocode_user.py`), asosiy `/test`da yo'q.
- `Lesson` (video) jadvali **butunlay ishlatilmagan**, `/lesson` o'lik; zaif mavzu→video xaritasi yo'q.
- Onboarding placement/diagnostika — **stub**.
- Baho yorliqlari boshqa (A'lo/Qoniqarli...), mentor eskalatsiyasi yo'q.

**Maqsad:** yadro adaptiv siklni asosiy mavzu oqimiga bog'lash (faqat matematika fani uchun).

## Foydalanuvchi oqimi (target)

```
Mavzular → mavzu tanlash
   ↓
[1] Mavzu asosiy videosi (mutaxassis) — birinchi marta majburiy ko'rsatiladi
   ↓  "✅ Testni boshlash"
[2] Test sessiyasi (shu mavzu savollari)
   │   har savol xato/tushunmasa → "🎬 Tushunmadim" tugmasi → shablon kichik videosi
   ↓
[3] Yakun: ball % + baho (Zo'r/Yaxshi/O'rta/Past)
   ├─ ≥80% → mavzu "mastered", keyingi mavzu ochiladi 🎉
   └─ <80% → "🔁 Qayta ishlash" + kichik videolar; consecutive_fails++
              fails ≥ threshold → adminга MENTOR bildirishnoma
```

## Ma'lumotlar modeli (bot/database.py)

**`Lesson` modelini kengaytirish** (mavjud jadval, hozir ishlatilmagan):
- `kind: str = "main"` — `"main"` (mavzu boshidagi katta video) yoki `"micro"` (tushunmaganda yuboriladigan kichik video)
- `test_id: Optional[int]` (FK tests.id, nullable) — micro videoni aynan bir savol/shablonga bog'lash; NULL bo'lsa mavzu darajasidagi micro
- mavjud `tg_channel_id` + `tg_message_id` orqali mutaxassis video xabari **copy_message** bilan yuboriladi (qayta yuklashsiz)

**`UserTopicProgress` ga qo'shish** (mavjud model, accuracy_percent bor):
- `main_video_watched: bool = False`
- `mastered: bool = False` (≥80% olgan)
- `consecutive_fails: int = 0` (mentor eskalatsiyasi uchun)

**Yangi model `MentorAlert`**:
- `id, user_id (FK), topic_id (FK), fails_count, status ("open"/"resolved"), created_at`
- consecutive_fails chegaraga yetganda yaratiladi; adminга yuboriladi.

Migratsiya: `init_db()` ichidagi mavjud SQLite `ALTER TABLE ... ADD COLUMN` uslubida yangi ustunlarni qo'shish (database.py:420-468 pattern).

## Yangi handler: `bot/handlers/journey.py` (yadro sikl)

Mavjud `tests.py` (`_send_question`, `handle_answer`, `record_attempt`, session FSM) va
`promocode_user.py` (80% gate + `UserUnlockedStage` unlock pattern) mantig'idan foydalanadi.

- **Mavzu ekrani** (`journey:topic:<id>` callback / "📚 Mavzular" dan): `main_video_watched` False bo'lsa
  avval "🎬 Mavzu videosi" tugmasi → `copy_message` bilan main Lesson yuboriladi → flag True → "✅ Testni boshlash".
- **Test sessiyasi**: `TestFlow`/yangi `JourneyFlow` FSM. Savollar shu mavzudan (tests.py `_send_question` qayta ishlatiladi/moslashtiriladi). Har savol ostida "🎬 Tushunmadim" tugmasi (`journey:micro:<test_id>`) → shu test/shablon micro videosini (bo'lmasa mavzu micro) yuboradi; micro yo'q bo'lsa matnli `explanation`.
- **Yakun** (`_finish_journey`): ball % hisoblanadi, **baho yorlig'i** (quyida), UserTopicProgress yangilanadi.
  - ≥80%: `mastered=True`, `consecutive_fails=0`, keyingi mavzu (`Topic.order` bo'yicha) "ochildi" xabari.
  - <80%: `consecutive_fails += 1`, "🔁 Qayta ishlash" + zaif savollar micro videolari ro'yxati.
    `consecutive_fails >= settings.MENTOR_FAIL_THRESHOLD` → `MentorAlert` yaratish + `_notify_mentors()`.

**Baho yorliqlari** (mock_test.py:214-223 dan moslashtirilib, yangi yorliqlar):
`≥90 Zo'r` · `80–89 Yaxshi` · `60–79 O'rta` · `<60 Past`.

## Admin: video biriktirish (`bot/handlers/admin_video.py` yoki admin.py kengaytmasi)

Mavjud admin FSM uslubi (admin.py / bulk_import.py) bilan:
- **Katta video**: admin mavzu tanlaydi → video yuboradi → bot `tg_channel_id`+`tg_message_id` ni `Lesson(kind="main")` sifatida saqlaydi.
- **Kichik (shablon) video**: admin mavzu (+ ixtiyoriy savol/shablon) tanlaydi → kichik video → `Lesson(kind="micro", test_id=?)`.
- Ro'yxat/o'chirish: mavzular bo'yicha biriktirilgan videolar.
Video kanaldan `copy_message` uchun bot o'sha kanalда admin/a'zo bo'lishi kerak (video kanal id `.env`/config).

## Mentor eskalatsiyasi

`_notify_mentors(bot, user, topic, fails)` — `settings.ADMIN_IDS` (config'da mavjud) ga
`bot.send_message`: o'quvchi ismi/username, mavzu, necha marta yiqilgani, "call" uchun kontakt.
`MentorAlert` bazaga yoziladi (admin analytics/qo'ng'iroq ro'yxati uchun).

## Config (bot/config.py)

Qo'shish: `TOPIC_PASS_THRESHOLD: int = 80`, `MENTOR_FAIL_THRESHOLD: int = 2`,
`LESSON_VIDEO_CHANNEL_ID: Optional[int]` (mutaxassis videolari kanali, `.env`).

## O'zgaradigan/yangi fayllar

- `bot/database.py` — Lesson kengaytmasi, UserTopicProgress ustunlari, MentorAlert modeli, migratsiya.
- `bot/handlers/journey.py` — **yangi**, yadro sikl.
- `bot/handlers/admin_video.py` — **yangi** (yoki admin.py ichida), video biriktirish.
- `bot/handlers/tests.py` — `_send_question`/`handle_answer` ni journey qayta ishlatishi uchun kichik refaktor (yoki umumiy util'ga ajratish).
- `bot/main.py` — yangi routerlarni ro'yxatga olish (`journey`, `admin_video`).
- `bot/keyboards.py` — mavzu ekrani, "Tushunmadim", "Qayta ishlash", baho tugmalari.
- `bot/config.py` — yangi sozlamalar.
- `bot/states.py` — `JourneyFlow`, `AdminVideoFlow` FSM.
- `migrations/seed.py` — (ixtiyoriy) demo main/micro Lesson placeholder yozuvlari test uchun.

## Verifikatsiya (end-to-end)

1. `venv` bilan botni ishga tushirish (`python run_bot.py`), `init_db` migratsiya xatosiz o'tishini log'dan tekshirish.
2. Admin sifatida: bir mavzuga katta + kichik video biriktirish (Telegram video yuborib).
3. Oddiy user: Mavzular → mavzu → main video keladi → test → bitta savolda "🎬 Tushunmadim" → micro video keladi.
4. Testni <80% tugatish → baho "Past/O'rta", "Qayta ishlash" chiqadi; 2-marta yiqilish → admin chatiga MENTOR bildirishnoma keladi (`MentorAlert` bazada).
5. Testni ≥80% tugatish → "Zoʻr/Yaxshi", keyingi mavzu ochilgani xabari, `mastered=True` bazada.
6. Regressiya: mavjud `/test`, promokod, premium oqimlari buzilmaganini tez tekshirish.

## Ochiq taxminlar (implementatsiyada aniqlanadi)
- `settings.ADMIN_IDS` / admin ro'yxati mavjud (config'da) — mentor bildirishnoma uchun ishlatiladi.
- Mutaxassis videolari Telegram kanalда saqlanadi va bot o'sha kanalда (copy_message huquqi bilan).
- "Keyingi mavzu" tartibi `Topic.order` bo'yicha.
