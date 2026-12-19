# Brainstorm: Learning Engine 2.0 (PROMPT 3)

**Date**: 2026-09-17
**Type**: Project-related

---

## Topic Overview
PROMPT 3 sprinti: bepul kunlik kvota, Math/Physics 80% mastery progression, Tarix erkin navigatsiya + kunlik 100,
nazariyaning Telegram ichidagi vizual tajribasi. FAQAT LOCAL — deploy, SSH, production DB taqiqlangan.

---

## Context (kodning hozirgi holati, 17.09)

| Soha | Hozir | Fayl |
|---|---|---|
| Bepul limit | `KUNLIK_BEPUL=10`, `BEPUL_SESSIYA=5`, bitta global hisoblagich `users.daily_test_count`, UTC kun | `bot/services/sotuv/tarif.py:25`, `oquv/test_engine.py:22` |
| Limit tekshiruvi | faqat sessiya boshida; `/api/j/javob`, `/api/test/answer` tekshirmaydi | `journey.py:1733`, `tests.py:40`, `webapp/journey_api.py:203,305`, `webapp/server.py:327` |
| Premium | `is_premium(user, subject_id)`; `premium_subject_id` NULL = hamma fan; xodim har doim ochiq | `test_engine.py:36` |
| Javob yozish | yagona yozuvchi `record_attempt`, 9+ chaqiruvchi | `test_engine.py:147` |
| Dublikat himoya | faqat journey FSM ro'yxati (atomar emas) | `journey.py:2012` |
| 80% | `TOPIC_PASS_THRESHOLD=80`, `adaptiv.OZLASHTIRISH=80`, `Sozlama.ozlashtirish_chegara` | `adaptiv.py:49,574` |
| Mastery | umumiy aniqlik ≥80 VA zaif qism yo'q (tarixiy, urinishga bog'liq emas) | `adaptiv.mavzuni_yakunla` |
| Qulf | **yo'q** — hamma mavzu ochiq; bepulda gate umuman yo'q | `keyboards.py:168`, `journey.py:2967` |
| Keyingi mavzu | darslik tartibi (`trd_*`) → `adaptiv.keyingi_mavzu` (placement zaif → boshlangan → birinchi tegilmagan) | `journey.py:726` |
| Urinish sessiyasi | jadval yo'q, FSM'da | — |
| Savol tanlash | 30 kunda to'g'ri javob berilganlar chiqariladi, yetmasa bo'shatiladi, `_kamida` 5 | `adaptiv.mavzu_toplami` |
| Tarix 100 | `KUNLIK_NORMA=100`, faqat hisobot/eslatmada | `oquv/kunlik_norma.py:20` |
| Nazariya | PDF→PNG 150 DPI, `MAKS_BET=16`; ≤10 albom, >10 sahifalash tugmasi; faqat premium; `qism_fayli` glob saralanmagan | `nazariya_pdf.py`, `journey._betlarni_yubor:1241` |
| Mentor | 2 ketma-ket yiqilish (score<50, ≥5 savol) → `_notify_mentors` avtomatik | `journey.py:3174` |
| aiogram | 3.15.0 — `send_media_group` max 10 | requirements.lock |

---

## Key Questions Explored
- Kvota global mi, fanga alohida mi? Premium fandagi javob bepul kvotaga kiradimi?
- Qaysi oqimlar kvotani iste'mol qiladi?
- Sessiya o'rtasida limitga yetsa nima bo'ladi? Kun chegarasi qaysi vaqt zonasida?
- Hozir qulf umuman yo'q — qulf kiritilganda mavjud o'quvchilar nima bo'ladi? Bepulga ham qulf?
- Mastery = tarixiy aniqlik yoki oxirgi urinish?
- Nazariya bepulga ochiqmi? 10+ sahifa qanday beriladi?
- Tarix «nazariya-birinchi» qoidasi PROMPT 11 erkin navigatsiyaga ziddmi?
- Kunlik holat va idempotentlik qanday saqlanadi?

---

## Ideas & Options Discussed

### Kvota manbai: yangi kunlik jadval vs `test_attempts`dan hisoblash
**Tanlandi**: yangi jadval. Atomar UPSERT, tez so'rov, tarix RED holatiga ham xizmat qiladi.
**Rad**: `test_attempts` hisoblash — placement/mock qatorlari va dublikat qatorlar hisobni buzadi.

### Mastery: oxirgi urinish ≥80 vs urinish ≥80 + zaif qism yo'q
**Tanlandi**: oxirgi mavzu urinishi ≥80 (PROMPT 8 semantikasi). 80% olgan o'quvchi yopilmay qolmaydi.
**Rad**: qat'iy aralash qoida — progression qarori noaniq bo'lib qoladi.

### Mavjud o'quvchilarga qulf
**Tanlandi**: urinish bor / mastered / placement zaif mavzular ochiq qoladi; qulf faqat yangilariga.
**Rad**: qat'iy qulf (to'lagan o'quvchi orqaga qaytadi), faqat yangi userlarga (ikki xil qoida).

### 10+ sahifa
**Tanlandi**: ketma-ket albomlar (1–10, 11–N), keyin bitta CTA. Native, qo'lda tanlash yo'q.
**Limitation**: Telegram albomi 10 ta; ikki albom chatda ikki blok bo'lib ko'rinadi (kanal postidagidek bitta swipe emas).

### Idempotentlik
**Tanlandi**: `(topic_attempt_id, test_id)` UNIQUE — ikkinchi callback bazada rad, kvota sanalmaydi; yopilgan/begona urinish = stale.
**Rad**: FSM ro'yxatini yoyish — atomar emas, webapp'da ishlamaydi.

---

## Conclusions (egasi qarorlari)

**Kvota**
1. `KUNLIK_BEPUL = 20`, **har fanga alohida** (user × subject × Toshkent sanasi).
2. Premium fandagi javoblar kvotaga kirmaydi; premium bo'lmagan fan o'z 20 tasiga ega.
3. Kvota iste'mol qiladi: **faqat mavzu testi / journey / `/test`**. Mistakes, oqish, placement, mock — sanalmaydi
   (lekin bepul bo'lsa ham kvota ≤0 holatida journey/test boshlanmaydi).
4. Limit **hamma fanga**, Tarix 6-sinf ham (06.09 «6-sinf to'liq bepul» qarori kvota bo'yicha bekor; kontent ochiq).
5. Sessiya boshida hajm `min(odatiy, qolgan)` ga qisqaradi + har javobda server-side tekshiruv (21-javob rad, do'stona natija ekrani).
6. Kun chegarasi **Toshkent 00:00** — bitta yordamchi (`bugun_toshkent()`), hisobotlardagi `TZ=+5` ham shunga o'tadi.

**Math / Physics**
7. Qulf **bepul va premiumga bir xil**. Ochiq: mastered + urinish bor + placement zaif + birinchi mastered bo'lmagan ketma-ket mavzu.
8. Mastery = **oxirgi mavzu urinishi score ≥ 80** (`correct/total`, dinamik savol soni). Spaced repetition va progress analitikasi saqlanadi.
9. Shared primitive (`mastery.baholash(urinish, siyosat)`) + `SubjectPolicy` (math=1, physics=4: sequential_lock=True, threshold=80; history=5: lock=False, daily_target=100). Copy-paste yo'q.
10. Savol tanlash: mavjud `mavzu_toplami` ustiga «oldingi urinishlarda ko'rilganlar pastroq ustuvorlik»; yetmasa qayta ishlatiladi. To'qima yo'q.
11. 3 marta <80% → «🧑‍🏫 Mutaxassisdan yordam so'rash» tugmasi, **mavjud `_notify_mentors`ga ulanadi**, mavzu bo'yicha kuniga 1 marta (spam himoyasi). Soxta «yuborildi» yo'q — faqat haqiqiy yuborilganda tasdiq.

**Tarix**
12. Natija bo'yicha qulf yo'q; **«test nazariya ochilgandan keyin» qoidasi saqlanadi** (o'quv tartibi, qulf emas).
13. Premium tarix: kunlik 100 target, `37/100`, `137/100` bloklanmaydi.
14. Holat jadvali: `daily_subject_usage(user_id, subject_id, sana, answered, target, status)` — status `GREEN/RED`; kvota ham shu jadvaldan. Savol yetishmasligi logga.

**Nazariya**
15. **Bepulga ham ochiq** (`_premium_lock` nazariyadan olib tashlanadi); kvotani iste'mol qilmaydi.
16. Hamma sahifa avtomatik: ≤10 bitta albom, >10 ketma-ket albomlar, keyin bitta CTA (📝 Test / 🎬 Video / ⬅️ Mavzuga — faqat mavjudlari).
17. Tartib: `qism_fayli` va sahifa ro'yxatlari natural sort; bir nechta mos fayl bo'lsa deterministik tanlov + log.
18. Rasmga `1/5` yozilmaydi; ilmiy matn o'zgarmaydi; yo'q bo'lsa `MISSING CONTENT` log + tugma chiqmaydi.
19. Sifat: DPI/crop parametri presentation darajasida (formula kesilmasligi testi); yangi brending yo'q.

**Sessiya / DB**
20. Yangi jadval `topic_attempts(id, user_id, subject_id, topic_id, attempt_number, started_at, finished_at, total, correct, wrong, score, passed, holat)`.
21. `test_attempts.topic_attempt_id` (nullable) + partial UNIQUE `(topic_attempt_id, test_id)`.
22. `time_seconds` saqlanadi, qarorga ta'sir qilmaydi.
23. Migratsiya: `migrations/learning_engine_2_20260917.py` — dry-run sukut, `--yoz`, `--qaytar`, oldin `_zaxira`, keyin `PRAGMA quick_check`. **Faqat local DB.** `init_db` NOT NULL tuzog'iga e'tibor (nullable ustunlar).

---

## Action Items
- [ ] A. `services/oquv/kvota.py` + `daily_subject_usage` + Toshkent sanasi → bot va webapp barcha test boshlash/javob nuqtalari → testlar 1–8, 23
- [ ] B. `services/oquv/fan_siyosati.py` (SubjectPolicy) + `mastery` primitive + qulf hisoblash → testlar 9–14
- [ ] C. Tarix siyosati: navigatsiya qulfsiz, 100 target progress + status → testlar 15–18
- [ ] D. `topic_attempts` + `topic_attempt_id` UNIQUE + stale rad etish → testlar 24–25
- [ ] E. Nazariya: bepulga ochish, natural sort, ketma-ket albom, CTA, MISSING CONTENT → testlar 19–22
- [ ] F. Matnlar (kvota tugadi, <80%, oldingi natija, yordam tugmasi) + regressiya ro'yxati (PROMPT 31)
- [ ] Completion report (PROMPT 35) — deploy YO'Q

## Ochiq xavflar
- `keyingi_mavzu` adaptiv tartibi va ketma-ket qulf to'qnashuvi: placement zaif mavzu keyingi ketma-ket mavzudan oldinda bo'lsa — ikkalasi ham ochiq.
- `Sozlama.ozlashtirish_chegara` fanga `app_settings` orqali o'zgartirilishi mumkin — siyosat 80 ni qat'iy qiladimi yoki sozlamani o'qiydimi, implementatsiyada aniqlash kerak (PROMPT: «qat'iy qoida»).
- Kvota 10→20 va per-subject bo'lishi `tarif.py` matnlari/landingdagi «10 ta» va'dalariga ta'sir qiladi.
- Mentor tugmasi `_notify_mentors` avtomatik chaqiruvi bilan ikki marta xabar yubormasligi kerak.
