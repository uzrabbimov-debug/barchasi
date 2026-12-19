# PROMPT 5 — LEARNING INTELLIGENCE (bajarilish hisoboti)

Sana: 17.09.2026 · Branch: `prompt5/learning-intelligence` · Worktree: `.claude/worktrees/prompt5-li`
Boshlangan HEAD: `ad83e1f` · Commit qilinmagan (ishchi katalogda 33 o'zgarish)
**Productionga tegildimi: YO'Q. Deploy qilindimi: YO'Q.** (ulanish, migratsiya, xabar, token — hech biri yo'q)

## 1. Qisqa xulosa

Beshta qobiliyat qo'shildi, hammasi **o'chiq bayroq** ostida:

1. **Chidamli hodisa oqimi** — xotiradagi navbat yolg'iz manba emas (WAL-spool + `idempotency_key`).
2. **Faollik semantikasi** — `last_active_at` (har murojaat) va `last_learning_at` (faqat o'quv) ajratildi.
3. **Takror zinasi** — mavjud `7 → 30 → 90` jadvali `3 → 7 → 30 → 90` ga kengaytirildi; parallel engine yo'q.
4. **10 mavzuli jamlovchi takror** (matematika/fizika; tarix chiqarilgan) va **xato daftari** mavjud bankdan.
5. **Aqlli eslatma + «diqqat kerak» hisoboti** — markazlashgan qaror, bir davrda maksimum 3 ta, fan doirasida 3 kunlik hisobot.

## 2. Source of truth

PROMPT 1–4 hisobotlari repoda **TOPILMADI**. Foydalanuvchi qaroriga ko'ra **hozirgi kod** manba bo'ldi:
rol tekshiruvi, fan izolyatsiyasi, 80% o'zlashtirish, tarix kunlik normasi, bepul kvota — har biri kod
ustida tekshirildi; ishlayotgan xatti-harakat sababsiz qayta yozilmadi.

## 3. Bayroqlar (hammasi `False`)

`SMART_REMINDERS_ENABLED`, `EXPERT_ATTENTION_REPORT_ENABLED`, `REMINDER_MAX_PER_EPISODE=3`,
`REMINDER_MAX_PER_DAY=1`, `REMINDER_COOLDOWN_MINUTES=1200`, `REMINDER_DEFAULT_DAYPART="evening"`,
`EVENT_SPOOL_DIR="data/event_spool"`. Mavjud `USER_EVENTS_ENABLED` va fan-izolyatsiya bayroqlari tegilmagan.

Bayroq o'chiqda: hodisa yozilmaydi, ammo `last_active_at`/`last_learning_at` yoziladi — «bayroq o'chiq ⇒
aql yo'q» bog'liqligi uzildi. Aqlli eslatma yonsa legacy zanjir jim bo'ladi (mock ustida tekshirildi: 0 xabar).

## 4. Hodisa chidamliligi

`jurnal.yoz()` har hodisaga `idempotency_key` beradi va uni jarayon spooliga (`spool-<pid>.jsonl`, o'quv
hodisalari uchun `fsync`) yozadi. `flush()` bazaga yozadi, muvaffaqiyatsizda 3 marta navbatga qaytaradi,
navbat bo'shaganda spoolni o'chiradi. Ishga tushishda `tiklash()` boshqa jarayonlarning spoolini atomik
`rename` bilan egallab, `event_time` bo'yicha tartiblab qayta yozadi. Dublikat — `user_events.idempotency_key`
UNIQUE indeksi va yozishdan oldingi kalit bo'yicha tekshiruv.

Mini App tomonida `yozuv_loop()` endi `webapp/server.py` startupida ishga tushadi (ilgari hodisalar
umuman flush qilinmasdi).

## 5. Takror va jamlovchi takror

Vaqt jadvali eski joyda: `user_topic_progress.takror_sanasi` + `takror_bosqichi` (0..4).
`learning_reviews` faqat kimlik/holat/tarix uchun (`review_key` UNIQUE).
Past natija — **zaif signal**: `mastered` o'chirilmaydi, o'quvchi orqaga qaytarilmaydi, zina boshidan
boshlanadi va nazariya/video tavsiya qilinadi.

Har **10 o'zlashtirilgan** matematika/fizika mavzusidan keyin jamlovchi takror: bloklar muzlatilgan
(`source_topic_ids`, `mastered_at`/`Topic.order` tartibida), savollar mavjud bankdan (xato bo'lganlar
oldinda, keyin ko'rilmaganlar), AI savol to'qimaydi. Tarix chiqarilgan.

## 6. Eslatma va diqqat

Bir faolsizlik **davri** (`episode_key` = oxirgi o'quv kuni) uchun ko'pi bilan 3 eslatma, kuniga 1,
20 soat cooldown, 22:00–08:00 jim, odatiy kun bo'lagi oynasi. `dedup_key` qatori **yuborishdan oldin**
yoziladi. Uchtadan keyin — ATTENTION_NEEDED. Bugun o'qigan o'quvchiga eslatma ketmaydi (`/start` o'qish emas).

Diqqat sabablari: 🆘 yordam (100), 📉 3× past (80), ⏳ faolsiz (60), 📚 tarix normasi (40),
🔁 zaif takror (30), takror qarzi (20); og'irlik = maksimum + 5×(qo'shimcha sabab). Yordam ochiq bo'lsa
dublikat obyekt yaratilmaydi. 3 kunlik hisobot faqat xodimning **o'z fani** bo'yicha, `AdminReportDelivery`
bilan bir marta.

## 7. Baza o'zgarishlari (faqat qo'shimcha)

| O'zgarish | Joy |
|---|---|
| `users.last_learning_at`, `users.reminder_opt_out` | `init_db` + ko'chirma |
| `user_topic_progress.mastered_at` | `init_db` + ko'chirma |
| `user_events.idempotency_key` + UNIQUE indeks | `init_db` + ko'chirma |
| `learning_reviews`, `learning_reminders` | `init_db` + ko'chirma |

Ko'chirma: `migrations/learning_intelligence_20260917.py` (DROP/DELETE/UPDATE yo'q). Lokal dev bazasining
staging nusxasida sinaldi: 1-yugurish yozdi, 2-yugurish «bor edi» dedi, `PRAGMA quick_check = ok`,
`foreign_key_check` dagi yolg'iz yetim qator ko'chirmadan **oldin ham** bor edi. `init_db` ko'chirilgan
baza ustida ham, bo'sh bazada ham muammosiz o'tdi. Ixtiyoriy `--takror-bosqich` siljitishi (1→2, 95 qator)
`app_settings` markeri bilan bir martalik.

## 8. Testlar

43 yangi test (`tests/test_p5_*.py`, `tests/p5_yordam.py`) — hammasi o'tadi.
Eski shartnomani kodlagan testlar yangi qarorga moslandi:
`test_takror_tekshiruvi.py` (3-7-30-90, past natija bloklamaydi), `test_premium_eslatma.py`
(ayblovsiz matn), `test_ochiq_savol.py` (savol tanlash handlerdan xizmatga ko'chdi).

To'liq suite (`--ignore=tests/qbank --ignore=tests/e2e`) HEAD bilan yonma-yon yugurtirildi:

| | passed | failed | errors | skipped |
|---|---|---|---|---|
| HEAD `ad83e1f` | 1228 | 40 | 120 | 124 |
| PROMPT 5 | 1270 | 40 | 120 | 124 |

Farq nolga tushdi: `test_ochiq_savol` dagi yolg'iz yangi tushish tuzatildi. Qolgan 40+120 — kontent
(fizika misollari, biologiya, sotuv rollari, LaTeX) testlari, HEAD da ham aynan shular tushadi.

## 9. Nima QILINMADI

AI tavsiya matnlari, yangi savol generatsiyasi, `/start` ekranidagi «davom etish» kartasi (ma'lumot
poydevori tayyor, UI PROMPT 6 ga), push/deploy, production bayroqlarini yoqish, real o'quvchiga eslatma,
real mutaxassisga hisobot.
