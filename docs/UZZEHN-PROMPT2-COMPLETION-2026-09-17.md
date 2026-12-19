# UZZEHN — PROMPT 2 COMPLETION REPORT
## CORE ARCHITECTURE FOUNDATION (ROLE/PERMISSION + SUBJECT ISOLATION + USER STATE SAFETY)

Sana: 17.09.2026 · Muhit: LOCAL worktree · Deploy: YO'Q

---

## 1. EXECUTIVE SUMMARY

PROMPT 2 ning oltita maqsadi (A–F) bajarildi va faqat local nusxada bajarildi.

| # | Maqsad | Holat | Asosiy natija |
|---|---|---|---|
| A | Yagona authorization layer | ✅ | `bot/services/sotuv/huquq.py` — sof qaror funksiyasi `hal_qil()`; `bot/services/sotuv/vakolat.py` — semantik vakolatlar (`can`, `can_access_subject`, `subjects_for`) |
| B | Subject-scoped access | ✅ | `resurs_fani.py` (resurs → fan, bazadan) + `ResursFaniQoriqchisi` middleware; callbackdagi `subject_id` ga ishonilmaydi |
| C | Subject-aware premium | ✅ | `premium_huquqi.has_premium_access(user, subject_id)` — bot, Mini App va to'g'ridan-to'g'ri API bir xil javob beradi |
| D | User/session/state isolation | ✅ | FSM joriy savol/xabar identifikatori bilan bog'landi; eskirgan callback rad etiladi; fan almashtirishda o'quv holati tozalanadi |
| E | Legacy handler bypass yo'q | ✅ | 28 xodim routeri `XodimQoriqchisi` bilan qoriqlandi; eski `users.role` yo'li canonical adapterga o'tkazildi |
| F | Fan pedagogikasi uchun seam | ✅ | `bot/services/oquv/fan_qoidasi.py` — qiymatlar O'ZGARTIRILMADI, faqat bir joyga yig'ildi |

Eng muhim yopilgan xavf: **javob kaliti oshkorligi**. Ilgari `/api/j/javob`, `/api/test/answer`, `/api/mock/submit`, `oq:j:<id>` va `/api/j/yechim/<id>` istalgan `test_id` uchun to'g'ri variantni (ba'zisi izoh bilan) qaytarardi — ya'ni butun savol banki kaliti, boshqa fan va pullik savollar ham, autentifikatsiyadan keyin ochiq edi. Endi har savol HMAC "bilet" bilan beriladi: bilet foydalanuvchiga, savolga, turga va vaqtga bog'langan, bir marta ishlaydi.

Schema o'zgarishi bo'lmadi → **migration YO'Q**.

---

## 2. PRODUCTION SAFETY

**Productionga tegilmadi: YO'Q (hech qanday production amal bajarilmadi).**

| Taqiqlangan amal | Bajarildimi |
|---|---|
| SSH / SCP / rsync | YO'Q |
| Production serverga ulanish | YO'Q |
| Deploy / systemctl / service restart | YO'Q |
| Production DB o'qish yoki yozish | YO'Q |
| Production migration | YO'Q |
| Production `.env` o'zgartirish | YO'Q |
| Real webhook / real Telegram userlarga xabar | YO'Q |
| Production token bilan test | YO'Q |
| Productionga push / deploy automation | YO'Q |
| `git reset --hard` / `git clean` / notanish fayl o'chirish | YO'Q |

Production bot ishlashda davom etadi — unga hech narsa yuborilmadi. Ushbu sprint oxirida ham deploy qilinmadi.

---

## 3. GIT STATE

| | |
|---|---|
| Ish joyi | `.claude/worktrees/prompt2-core` (izolyatsiyalangan worktree) |
| Branch | `prompt2/core-foundation` |
| Baza HEAD | `ad83e1f` (`.gitignore: __init__.py va kod papkalari git'ga qaytdi`) |
| Commit qilindimi | YO'Q — barcha o'zgarish working tree da, ko'rib chiqishga tayyor |
| O'zgargan fayl | 35 ta (`+1183 / −138`) |
| Yangi fayl | 10 ta (9 kod/test/hujjat + shu hisobot) |
| `git stash` ishlatildimi | YO'Q |

**Nega alohida worktree.** Ish boshlanganda shu repositoryda yana 3 ta faol Claude sessiyasi va umumiy branchda yangi commit bor edi. Bir xil fayllarni parallel tahrirlash xavfi tufayli butun ish alohida worktree da bajarildi; asosiy checkout ga tegilmadi.

PROMPT 1 ning reporti ish boshida bu sessiyada mavjud emas edi (boshqa sessiyada bajarilgan), shuning uchun arxitektura real koddan qaytadan audit qilindi (3 parallel Explore agenti: authorization inventarizatsiyasi, premium/Mini App API xavflari, holat/konkurentlik xavflari). Ish oxirida PROMPT 1 xaritasi topildi — `docs/AUDIT-PROMPT1-2026-09-17.md` (asosiy checkoutda, git ga qo'shilmagan) va uning har bir topilmasi 3.1-bo'limda solishtirildi. Mustaqil audit PROMPT 1 xaritasi bilan mos chiqdi; xaritada qo'shimcha topilgan 2 ta nuqta shundan keyin tuzatildi (takror fanlararo oqishi, `/savol` kaliti).

PROMPT 1 checkpointi joyida va tegilmagan: tag `checkpoint/prompt1-20260917`, `data/checkpoints/prompt1_20260917/`.

### 3.1 PROMPT 1 topilmalari → PROMPT 2 holati

| PROMPT 1 topilmasi | Daraja | Holat |
|---|---|---|
| Rolni olish kirishni olmaydi (`/rol <id> free` staff qatorini qoldiradi; `huquq.py` faol rol mantig'i) | HIGH | ✅ tuzatildi — yagona manba qoidasi + `eski_rol_yozildi()` |
| Video admin fan cheklovisiz (`ef:mv/qup/qdel/del/rn`, `avid:clear`) | HIGH | ✅ tuzatildi — `ResursFaniQoriqchisi` (FSM qadamlari ham) |
| Mutaxassis tekshiruvi fan doirasisiz (`tt:xato`, `/savol`, `/api/tahlil/*`) | HIGH | ✅ tuzatildi |
| `mutaxassis_panel` `mp:kor`, `mp:v` tekshiruvsiz | MEDIUM | ✅ tuzatildi |
| Sotuv admin `sa:obsaqla`, `sa:tarif`, `sa:obtarif` | MEDIUM | ✅ tuzatildi |
| `/api/admin/*` `require_admin` `role=="admin"` ga tayanadi | LOW | ✅ canonical `is_global_admin` |
| Takror fanlararo (`adaptiv.takror_kerak` Topic join'siz) | HIGH | ✅ tuzatildi — `fan_id` filtri |
| `/api/mock/start` va `/submit` barcha fandan savol | HIGH | ✅ tuzatildi |
| `is_premium(user)` joriy fanga tayanadi | HIGH | ✅ tuzatildi — resurs fani |
| `set_subject` FSM ni tozalamaydi | MEDIUM | ✅ tuzatildi |
| `pick_test` fallback filtrsiz | MEDIUM | ✅ tuzatildi |
| Qism oqimi premium tekshiruvisiz video/nazariya (CRITICAL) | CRITICAL | ✅ tuzatildi — qism darsida ham resurs fani bo'yicha premium |
| `jrn:qvideo`, `jrn:nbet`, `jrn:nqbet`, `mk:pdf` gate yo'q | HIGH | ✅ tuzatildi |
| `/api/test/answer`, `/api/j/javob` istalgan `test_id` + yechim | HIGH | ✅ tuzatildi — bilet |
| `/api/j/qism` to'liq to'plam + `birga[].yechim` | HIGH | ✅ tuzatildi — premium + bilet |
| `mock_api /open` kod darvozasini chetlab o'tadi | MEDIUM | ✅ tuzatildi |
| Premium bekor qilish `user_subject_subscriptions` ga tegmaydi | MEDIUM | ✅ tuzatildi — `premium_until` o'tgan bo'lsa DENY |
| `/api/savol-rasm/{id}` autentifikatsiyasiz | LOW | ⏳ qoldirildi (8.2-bo'lim) |
| Placement bitta umumiy to'plam (fanlararo) | HIGH | ⏳ schema o'zgarishi kerak → PROMPT 3 |
| `daily_test_count`, `xp`, `streak` fanlararo umumiy | MEDIUM | ⏳ mahsulot qarori + schema → PROMPT 3 |
| `ai_chats` fansiz | MEDIUM | ⏳ schema → PROMPT 3 |
| `expert_flow._example_code` `section_no` fansiz | MEDIUM | ⏳ kontent raqamlash → PROMPT 3 |
| `record_attempt` Python `+=` poygasi (`daily_test_count` limit bypass) | MEDIUM | ⏳ atomik UPDATE kerak → PROMPT 3 |
| `kirish.akademik_ruxsat` fan kesishishi yetarli | MEDIUM | ⏳ izolyatsiya bayrog'i o'chiq, tegilmadi |
| `jurnal._navbat` restartda yo'qoladi, `user_events` o'chiq | HIGH/— | ⏳ PROMPT 2 doirasida emas (event tracking) |
| Hisobotlar aralash (`parent`, `notifier`) | LOW | ⏳ PROMPT 3 |
| Referral / `/ber` / `/kurs` subject NULL → barcha fan | MEDIUM | ⏳ mahsulot qarori (entitlement kamaytirmaslik uchun tegilmadi) |

⏳ = ataylab qoldirilgan: yoki schema o'zgarishini talab qiladi (19-band: bu sprintda migration yo'q), yoki mahsulot qarorini talab qiladi, yoki PROMPT 2 doirasidan tashqarida.

---

## 4. AUTHORIZATION ARCHITECTURE

### 4.1 Ilgari qanday edi

Qaror handlerlar bo'ylab tarqalgan edi, kamida 4 xil manba bilan:

```
handler → user.role == "admin" / "video" / "mutaxassis" / "bosh_admin"
handler → user.id in config.ADMIN_IDS
handler → staff_roles qatori bor/yo'qligi
handler → user.role_subject_id == callbackdagi subject_id
```

Natijada: bir joyda tekshiruv bor, boshqa joyda unutilgan; `users.role` va `staff_roles` bir-biridan mustaqil ravishda huquq berardi (privilege escalation yo'li).

### 4.2 Endi qanday

```
                       ┌─────────────────────────────┐
  UserMiddleware  ───► │ huquq.yukla() → hal_qil()    │  sof qaror funksiyasi
                       │  (env → staff → legacy)      │
                       └──────────────┬───────────────┘
                                      │  Huquq (kesh, user obyektida)
                       ┌──────────────▼───────────────┐
  handler / API   ───► │ vakolat.can(...)             │  semantik vakolat
                       │ vakolat.can_access_subject() │
                       └──────────────┬───────────────┘
                       ┌──────────────▼───────────────┐
  callback / API  ───► │ resurs_fani.top() → fan_id   │  resurs FANI bazadan
                       └──────────────────────────────┘
```

`hal_qil()` — bazaga murojaat qilmaydigan sof funksiya, shuning uchun to'liq testlanadi.

### 4.3 Canonical manba qoidasi (YAGONA MANBA)

| Holat | Canonical manba | Natija |
|---|---|---|
| `config.ADMIN_IDS` da bor | ENV | bosh admin (har doim) |
| Faol `staff_roles` qatori bor | STAFF | FAQAT shu qatorlar; `users.role` **hisobga olinmaydi** |
| Faol staff qatori yo'q | LEGACY | `users.role` adapter orqali o'qiladi |
| Hech biri | YO'Q | oddiy o'quvchi |

Nega "yagona manba", "ikkisi ham mos kelishi kerak" emas: real bazada va mavjud test fixturelarida xodimlarning `users.role` i qonuniy ravishda `free` bo'lib, staff qatori bor holatlar mavjud. "Ikkisi mos kelsin" qoidasi ularni ishdan chiqarardi.

Eski yo'l qaytib kelmasligi uchun: eski rol yozadigan handlerlar (`/mutaxassis`, `/mutaxassis_off`, rol paneli, admin menyusi) `eski_rol_yozildi()` ni chaqiradi — u shu foydalanuvchining staff qatorlarini nofaol qiladi, ya'ni ikki tizim bir vaqtda huquq bermaydi.

Qo'shimcha himoya: **rol → bayroq chegarasi** (`ROL_BAYROQ_CHEGARASI`). Bazadagi qatorda ortiqcha bayroq bo'lsa ham, rol o'z chegarasidan tashqariga chiqa olmaydi (masalan video admin `can_manage_sales` ni ola olmaydi).

Noaniqlikda DENY: kesh yuklanmagan bo'lsa barcha javob `False`; noma'lum rol o'tkazib yuboriladi; `subject_id=None` bilan fan talab qiladigan amal — bosh admindan boshqa hamma uchun DENY.

---

## 5. PERMISSION MATRIX

Semantik vakolatlar (`bot/services/sotuv/vakolat.py`):

| Vakolat | STUDENT | HEAD_ADMIN | SUBJECT_ADMIN | EXPERT | VIDEO_ADMIN | SALES_ADMIN |
|---|---|---|---|---|---|---|
| VIEW_SUBJECT | — | barcha | o'z fani | o'z fani | o'z fani | o'z fani |
| VIEW_STUDENT_ANALYTICS | — | barcha | o'z fani | o'z fani | — | — |
| REVIEW_TESTS | — | barcha | o'z fani | o'z fani | — | — |
| EDIT_CONTENT | — | barcha | o'z fani | o'z fani | — | — |
| MANAGE_VIDEO | — | barcha | o'z fani | o'z fani | o'z fani | — |
| MANAGE_SALES | — | barcha | o'z fani | — | — | o'z fani |
| GRANT_SUBSCRIPTION | — | barcha | o'z fani | — | — | o'z fani |
| EXPORT | — | barcha | o'z fani | o'z fani | — | o'z fani |
| MANAGE_STAFF | — | ✅ | — | — | — | — |
| BROADCAST | — | ✅ | — | — | — | — |
| GLOBAL_ADMIN | — | ✅ | barcha fanli bo'lsa | — | — | — |

Qoidalar:

- **"o'z fani"** = `staff_subject_permissions` da faol qator + rol chegarasidan o'tgan bayroq.
- MANAGE_STAFF va BROADCAST faqat bosh adminda — fan admini ham ola olmaydi.
- Fanga bog'langan fan admini **global (fansiz) handlerlarga kiritilmaydi** — foydalanuvchi qarori bo'yicha *qat'iy rad*. Faqat `all_subjects` bayrog'i bor fan admini global hisoblanadi.
- `can(vakolat)` (fansiz) = "kamida bitta fanda bormi" — menyu ko'rsatish uchun; amalda esa har doim `can_access_subject(..., fan_id)` bilan tekshiriladi.
- GRANT_SUBSCRIPTION amaldagi bazaga moslab `can_manage_sales` dan keltirib chiqariladi (tirik bazada `can_grant_subscription = 0`, aks holda sotuv adminlari ishdan chiqardi).

---

## 6. SUBJECT ISOLATION

Asosiy qoida: **fan resursning o'zidan, bazadan olinadi** (`resurs_fani.top(session, tur, id)` — mavzu / qism / usul / dars / test / mock). Callback, FSM yoki API dagi `subject_id` ga ishonilmaydi.

Ikki qatlamli qoriqchi:

1. `XodimQoriqchisi` — router darajasida: oddiy o'quvchi xodim handleriga umuman kirmaydi (`SkipHandler` — student oqimi buzilmaydi).
2. `ResursFaniQoriqchisi` — callback yoki FSM dagi resurs id sini bazadan fanga aylantiradi va vakolatni shu fanda tekshiradi; rad etilsa "⛔ Bu fan sizga biriktirilmagan."

| Fan | Ekspert | Video admin | Sotuv admin | O'quvchi |
|---|---|---|---|---|
| Matematika (1) | faqat math roli bo'lsa | faqat math videosi | faqat math tarifi | faol bo'lsa tanlaydi |
| Fizika (4) | math eksperti → DENY | math videochisi → DENY | math sotuvchisi → DENY | faol bo'lsa tanlaydi |
| Tarix (5) | math eksperti → DENY | — | — | faol bo'lsa tanlaydi |

O'quv ma'lumotining fanlararo oqishi: takror (`adaptiv.takror_kerak`) endi joriy fan mavzulari bilan cheklanadi — ilgari matematikadagi takror fizika va tarixning kirish ekranini egallab olardi. `pick_test` ning zaxira so'rovi ham fan filtrini yo'qotmaydi.

Nofaol fan oddiy o'quvchiga tanlanmaydi (`set_subject`); xodim uchun ruxsat (kontent tayyorlash), matematika sertifikat kursi (`math_sert`) alohida istisno — u avvaldan shunday ishlaydi.

---

## 7. PREMIUM ISOLATION

`premium_huquqi.has_premium_access(user, subject_id)` — yagona qaror:

| Holat | Natija |
|---|---|
| Xodim | ✅ (avvalgidek) |
| `premium_until` o'tgan / yo'q | ❌ (shu sababli `adv:revoke_prem` haqiqatan olib qo'yadi) |
| `premium_until` faol, `premium_subject_id` NULL | ✅ barcha fanda (eski umumiy obuna) |
| `premium_until` faol, `premium_subject_id` = so'ralgan fan | ✅ |
| Ikkinchi fan `user_subject_subscriptions` da faol | ✅ |
| Boshqa holat | ❌ |

Muhim: resurs fani bo'yicha tekshiriladi, joriy tanlangan fan bo'yicha emas. Ya'ni Math Premium foydalanuvchi fizika premium resursini `jrn:nazariya`, `jrn:lesson`, `/api/j/*`, `oq:j:` yoki mock PDF orqali ochа olmaydi.

Yopilgan bypasslar: `jrn:nbet`, `jrn:nqbet`, `jrn:qvideo` (umuman gate yo'q edi), `jrn:npdf`, `jrn:yechim`, `mk:pdf`, `/api/explain/{topic_id}`, `/api/mock/open`, `test_engine.pick_test` (`is_premium_only` filtri joriy fan bo'yicha hisoblanardi), `adaptiv._premium`.

Entitlement kamaytirilmadi — pul to'lagan foydalanuvchida bor huquq saqlanib qoldi; faqat muddati o'tgan/olib qo'yilgan holat endi haqiqatan yopiladi.

---

## 8. MINI APP / API SECURITY

### 8.1 Tuzatildi

| Endpoint | Muammo | Yechim |
|---|---|---|
| `/api/test/answer` | istalgan `test_id` → to'g'ri variant | TEST biletini talab qiladi (403 / 409) |
| `/api/j/javob`, `/api/j/bilmadim` | shu muammo journey oqimida | JOURNEY/BIRGA bileti |
| `/api/j/yechim/{id}` | pullik yechim ochiq | resurs fani bo'yicha premium + bilet |
| `/api/mock/start`, `/api/mock/submit` | boshqa fan mocki, begona savol, cheksiz javob | faqat joriy fan; har savolga MOCK bileti; takrorsiz, ≤10 javob |
| `/api/mock/result/{id}` | tugallanmagan urinish natijasi | tugamagan bo'lsa 409 |
| `/api/explain/{topic_id}` | premium gate mavzu fanida emas | mavzu fani bo'yicha premium |
| `/api/j/nazariya`, `/api/j/rasm/*`, `/api/j/qism`, `/api/j/video-sora` | boshqa fan resursi ochiq | resurs fani + premium; qism ↔ mavzu mosligi |
| `/api/o/*` | `get_db_user` argumentlari almashgan | tolerant chaqiruv (haqiqiy xato edi) |
| `admin_check`, `require_mutaxassis`, `require_admin`, `_tahlil_foydalanuvchisi` | `user.role` ga bog'liq | canonical `vakolat` |

Bilet mexanizmi (`webapp/savol_bileti.py`): HMAC(tg_id, test_id, tur, berilgan vaqt), amal muddati 6 soat; bir martalik ekanligi mavjud `test_attempts` jadvali bo'yicha aniqlanadi (bilet berilgan vaqtdan keyin urinish bor → allaqachon javob berilgan). **Schema o'zgarmadi.**

### 8.2 Qolgan xavf

| Xavf | Daraja | Izoh |
|---|---|---|
| `DEV_AUTH_BYPASS` | HIGH | Yoqilgan bo'lsa initData tekshiruvini butunlay chetlab o'tadi. Kod o'zgarmadi (release qarori kerak) |
| Savol rasmi endpointi autentifikatsiyasiz | MEDIUM | Rasm URL i bilan savol matni olinadi; kalit emas |
| Bilet poygasi (aynan bir paytda 2 so'rov) | MEDIUM | Ikki javob bir savolga yozilishi mumkin; kalit oshkor bo'lmaydi |
| `belgi` o'zini yangilaydi | MEDIUM | Oqib ketgan belgi cheksiz uzayadi |

---

## 9. USER STATE / CONCURRENCY

| Xavf | Yechim |
|---|---|
| Eski test tugmasi yangi savolga javob bo'lib yozilardi | `ans:` FSM `current_test_id` ga mos kelishini talab qiladi, keyin tozalaydi |
| Journey da eski savol javobi | `jrn_test_ids[jrn_index] == test.id` shart; aks holda "eskirdi" |
| Xato daftarida eski karta | `mist_msg_id` — faqat joriy kartaning tugmasi ishlaydi |
| Daraja testi (`plans:`) | `plc_current` mosligi |
| Mock (`mock_ans:`) | `test_ids[current_index]` mosligi |
| `oq:j:` — ochiq sessiyasiz javob | ochiq `StudySession` + test joriy fanda bo'lishi shart |
| Fan almashtirilganda oldingi fan holati qolardi | `JourneyFlow / PlacementFlow / TestFlow / MockTestState` tozalanadi |
| Foydalanuvchilar holati aralashishi | aiogram FSM avvaldan `StorageKey(user_id, chat_id)` bilan ajratilgan — tekshirildi (test 13) |

`MemoryStorage` (16-band): Redisga ko'chirilmadi. Restartda yo'qoladigan holat `docs/XAVFSIZLIK-POYDEVORI-2026-09-17.md` da jadval bilan hujjatlashtirildi; eng muhimi — eski mock oqimi savollari faqat RAMda (tugallanmagan urinish tiklanmaydi). Tavsiya: uni `mock_attempts` ga yoki kichik `study_sessions` yozuviga ko'chirish; Redis shart emas.

---

## 10. LEGACY ROUTES

Hech bir route o'chirilmadi — hammasi canonical qatlamdan o'tkazildi.

| Legacy yo'l | Ilgari | Endi |
|---|---|---|
| 28 xodim routeri (admin, kurs, mock, ekspert, sotuv...) | har biri o'zicha tekshirardi | `XodimQoriqchisi` router middleware + handler ichida `vakolat` |
| `admin_only` / `_admin` / `is_admin` | `user.role == "admin"` | `rollar.admin_mi` → canonical `global_admin` |
| `/mutaxassis`, `/mutaxassis_off` | fansiz rol berardi | FAN_ID majburiy + bosh admin + `eski_rol_yozildi()` |
| `amenu:rol:*`, rol paneli | callbackdagi rolga ishonardi | ro'yxatga solishtiriladi, bosh admin qayta tekshiriladi, fan majburiy |
| `sa:tarif`, `sa:obtarif`, `sa:obsaqla` | boshqa fan tarifi | `_tarif_fanga_mosmi` |
| `ef:*`, `avid:*`, `tt:*`, `mp:*` | callbackdagi id ga ishonardi | `ResursFaniQoriqchisi` (FSM qadamlari ham) |
| `oq:j:<id>:<variant>` | istalgan savol kaliti | ochiq sessiya + joriy fan |
| `mk:pdf` | gate yo'q | nashr/kod + mock fanida premium |
| `jbirga:` | istalgan test id | `jrn_birga_ids` ro'yxati |

"Dead" deb belgilangan hech narsa o'chirilmadi (17-band talabi).

---

## 11. DATABASE CHANGES

**Migration: YO'Q.**

Schema o'zgarmadi — bitta ham `ALTER`, `CREATE`, `DROP` yozilmadi. Yangi xavfsizlik (bilet, yagona manba, resurs fani) mavjud jadvallar bilan ishlaydi: `staff_roles`, `staff_subject_permissions`, `user_subject_subscriptions`, `test_attempts`, `study_sessions`.

`eski_rol_yozildi()` faqat mavjud `staff_roles.is_active` ni o'zgartiradi — bu ma'lumot yo'qotmaydi va qaytarib olinadi.

Productionda hech qanday migration ishga tushirilmadi.

---

## 12. FILES CHANGED

### Yangi (9)

| Fayl | O'ZGARISH | NEGA | XAVF |
|---|---|---|---|
| `bot/services/sotuv/vakolat.py` | semantik vakolat qatlami (`can`, `can_access_subject`, `subjects_for`) | handlerlar DB maydonini o'zi tekshirmasin | past — qo'shimcha qatlam, kesh yuklanmasa DENY |
| `bot/services/sotuv/premium_huquqi.py` | `has_premium_access(user, subject_id)` + obuna keshi | premium fan bo'yicha aniqlansin | o'rta — obuna keshi yuklanmasa faqat legacy huquq ko'rinadi |
| `bot/services/sotuv/resurs_fani.py` | resurs → fan (bazadan) | callbackdagi `subject_id` ga ishonmaslik | past — o'qish |
| `bot/services/oquv/fan_qoidasi.py` | `FanQoidasi` seam | Math/Physics/History keyin ajralishi uchun | past — qiymatlar o'zgarmagan |
| `webapp/savol_bileti.py` | HMAC bilet | javob kalitini yopish, schema o'zgarmasin | o'rta — eski klient yangilanmasa javob yubora olmaydi (JS shu commitda yangilandi) |
| `tests/test_prompt2_vakolat.py` | 1–9 talab + manba qoidalari | — | — |
| `tests/test_prompt2_xavfsizlik.py` | 10–19 talab (haqiqiy SQLite + FastAPI TestClient) | — | — |
| `tests/test_prompt2_fan_qoidasi.py` | seam bugungi xatti-harakatni o'zgartirmaganini qulflaydi | — | — |
| `docs/XAVFSIZLIK-POYDEVORI-2026-09-17.md` | arxitektura + MemoryStorage + qolgan xavflar hujjati | 16-band talabi | — |

### O'zgargan (32) — guruh bo'yicha

| Fayl(lar) | O'ZGARISH | NEGA | XAVF |
|---|---|---|---|
| `bot/services/sotuv/huquq.py` | sof `hal_qil()`, rol→bayroq chegarasi, manba maydoni, `eski_rol_yozildi()` | yagona qaror manbasi | o'rta — barcha xodim huquqi shu yerdan; 26 test bilan qulflangan |
| `bot/services/sotuv/rollar.py` | har bir funksiya canonical qatlamga delegatsiya qiladi | eski chaqiruvlar ham yangi qarorni oladi | o'rta — eski semantika saqlanishi shart bo'lgan joylar testlangan |
| `bot/middlewares.py` | `huquqni_yukla`, `XodimQoriqchisi`, `ResursFaniQoriqchisi` | bypass qolmasin | o'rta — `SkipHandler` semantikasi student oqimini buzmasligi test bilan qulflangan |
| `bot/main.py` | 28 router qo'riqlash, resurs-fan qo'riqchilari, xodim buyruq menyusi | 17 va 18-band | o'rta — router ro'yxati to'liqligi test 16d da |
| `bot/handlers/oquv/journey.py` | 8 ta premium gate resurs faniga ko'chdi, 3 tasi yangi qo'shildi, eskirgan javob rad | premium izolyatsiya + holat | o'rta — eng ko'p o'zgargan student fayli; regressiya testlari o'tdi |
| `bot/handlers/oquv/{tests,placement,mistakes,oqish}.py`, `bot/handlers/mock/mock_test.py`, `bot/handlers/umumiy/ai_handlers.py` | joriy savol/karta identifikatori talab qilinadi | eskirgan callback | o'rta — callback formati o'zgarmadi (analitika testlari saqlandi) |
| `bot/handlers/umumiy/common.py` | nofaol fan rad, fan almashtirishda holat tozalanadi | fan izolyatsiyasi | past |
| `bot/handlers/admin/*`, `bot/handlers/ekspert/*`, `bot/handlers/mock/mock_admin.py`, `bot/handlers/sotuv/*` | `user.role` tekshiruvlari canonical qatlamga; rol berishda fan majburiy; tarif fanga mos | privilege escalation yo'lini yopish | o'rta — release testlari bilan tekshirildi |
| `bot/services/oquv/{adaptiv,test_engine}.py` | premium mavzu/test fani bo'yicha (`async`); `takror_kerak(fan_id=...)` | premium izolyatsiya + takror fanlararo oqishi | o'rta — `pick_test` filtri o'zgardi, savol tanlash testlari o'tdi |
| `bot/handlers/admin/matritsa_admin.py` | `/savol <id>` savol fanida REVIEW_TESTS talab qiladi | kalit bilan ko'rsatiladigan savol boshqa fandan bo'lmasin | past |
| `webapp/{deps,journey_api,mock_api,server}.py` | canonical auth + bilet + resurs fani | API xavfsizligi | yuqori — Mini App ning asosiy yo'llari; 22 xavfsizlik testi bilan qoplangan |
| `webapp/static/js/{app,journey}.js` | bilet so'rovga qo'shiladi | backend endi biletni talab qiladi | o'rta — klient va server birga chiqishi shart |
| `bot/services/__init__.py` | `fan_qoidasi` ro'yxatga olindi | — | past |
| `tests/{test_premium_devor,test_miniapp_video,test_obuna_fani}.py` | qo'riqchi testlar yangi (kuchliroq) shartga moslandi | eski literal chaqiruvni talab qilardi | past — tekshiruv kuchsizlantirilmadi, kuchaytirildi |

---

## 13. TESTS

### 13.1 Majburiy 20 ta test

| # | Talab | Test | Natija |
|---|---|---|---|
| 1 | Student → admin DENY | `test_01_oquvchi_admin_funksiyasiga_kira_olmaydi`, `test_16c_oquvchi_xodim_routeriga_kirmaydi` | ✅ |
| 2 | Math ekspert → math ALLOW | `test_02_matematika_mutaxassisi_matematikaga_kiradi` | ✅ |
| 3 | Math ekspert → fizika DENY | `test_03_matematika_mutaxassisi_fizikaga_kira_olmaydi` | ✅ |
| 4 | Tarix ekspert → math DENY | `test_04_tarix_mutaxassisi_matematikaga_kira_olmaydi` | ✅ |
| 5 | Video admin → o'z fani videosi ALLOW | `test_05_video_admin_oz_fani_videosi` | ✅ |
| 6 | Video admin → sotuv DENY | `test_06_video_admin_sotuvga_kira_olmaydi` | ✅ |
| 7 | Sotuv admin → o'z fani ALLOW | `test_07_sotuv_admini_oz_fani_sotuvi` | ✅ |
| 8 | Sotuv admin → boshqa fan DENY | `test_08_sotuv_admini_boshqa_fan_sotuvi_rad` | ✅ |
| 9 | Bosh admin → barcha faol fan | `test_09_bosh_admin_barcha_fanlar`, `test_09b_staff_super_admin_bosh_admin` | ✅ |
| 10 | Math Premium → math premium ALLOW | `test_10_math_premium_math_kontent_ochiq` | ✅ |
| 11 | Math Premium → fizika premium DENY | `test_11_math_premium_fizika_kontent_yopiq`, `test_12b_...callback_bilan_kira_olmaydi` | ✅ |
| 12 | Bepul user eski yo'l orqali premium DENY | `test_12_bepul_oquvchi_qism_videosi_va_nazariya_betlari_yopiq` | ✅ |
| 13 | A va B foydalanuvchi holati ajratilgan | `test_13_foydalanuvchi_holati_ajratilgan` | ✅ |
| 14 | Fan almashtirish B ga ta'sir qilmaydi | `test_14_fan_almashtirish_boshqa_foydalanuvchiga_tasir_qilmaydi` | ✅ |
| 15 | Eskirgan callback xavfsiz rad | `test_15_eski_test_tugmasi_rad`, `15b`, `15c`, `15d` | ✅ |
| 16 | Soxta fan callbacki DENY | `test_16_fizika_videochisi_matematika_callbacki_rad`, `16b`, `16d` | ✅ |
| 17 | Mini App boshqa fan DENY | `test_17_boshqa_fan_nazariyasi_api_orqali_yopiq`, `17b` | ✅ |
| 18 | Istalgan savol kalitini olish MUMKIN EMAS | `test_18_istalgan_savol_kalitini_olib_bolmaydi`, `18b`, `18c`, `18d` | ✅ |
| 19 | Nofaol fan ochilmaydi | `test_19_nofaol_fan_oddiy_oquvchiga_ochilmaydi` | ✅ |
| 20 | Mavjud student oqimi REGRESSIYASIZ | 14-bo'limga qara | ✅ |

PROMPT 1 xaritasidan qo'shimcha topilgan ikki nuqta uchun:

| Talab | Test | Natija |
|---|---|---|
| Matematika takrori fizika ekranini egallamaydi | `test_20a_takror_faqat_joriy_fanda` | ✅ |
| Fizika eksperti matematika savolining kalitini ko'rmaydi (`/savol`) | `test_20b_savol_kaliti_boshqa_fanda_korsatilmaydi` | ✅ |

Qo'shimcha 11 ta test manba qoidasini qulflaydi (staff qatori ustunligi, nofaol rol, noma'lum rol, fansiz eski video admin, ENV admin, rol→bayroq chegarasi, fanli fan admini global handlerda, huquqsiz rol qatori).

### 13.2 Testlar haqiqatan kuchli ekanligini tekshirish

Yangi xavfsizlik testlari **o'zgarmagan baseline nusxada** ham ishga tushirildi: o'sha paytdagi 22 testdan 21 tasi yiqildi (faqat `test_13` o'tdi — aiogram FSM ni avvaldan ajratadi). Ya'ni testlar haqiqiy xavfni ushlaydi, o'z kodiga moslab yozilgan emas. Keyin qo'shilgan `test_20a`/`test_20b` baseline da taqqoslanmadi (nusxa o'chirilgandan keyin yozildi), lekin ikkisi ham tuzatishdan oldingi kodda mumkin bo'lgan oqishni tekshiradi.

`test_prompt2_*` + `test_premium_devor` maqsadli yugurishi: **62 passed** (60 + 2 yangi).

### 13.3 To'liq suite

`pytest --ignore=tests/e2e` (Windows, `PYTHONUTF8=1`):

| Yugurish | passed | failed | errors | skipped |
|---|---|---|---|---|
| BASELINE (o'zgarmagan kod, detached nusxa) | 1420 | 53 | 100 | 161 |
| PROMPT 2, 1-yugurish | 1472 | 55 | 100 | 161 |
| PROMPT 2, YAKUNIY yugurish | 1476 | **53** | 100 | 161 |
| Yakuniy farq | +56 (yangi testlar) | **0** | 0 | 0 |

53 failed / 100 errors — **muhit foni, kod bilan bog'liq emas**: bu testlar `data/` dagi kontent fayllarini (fizika chizmalari, biologiya gold-set, IDC skanlari) talab qiladi, ular bu worktree nusxasida yo'q (`FileNotFoundError`). Baseline da ham xuddi shu ro'yxat yiqiladi — to'liq nom-bo'yicha solishtirildi (`comm`), ro'yxat aynan bir xil.

Farqdagi **2 ta** yiqilish — mahsulot kodining regressiyasi emas, manba matnini tekshiruvchi qo'riqchi testlar edi: ular eski (kuchsizroq) chaqiruvni literal talab qilardi.

| Test | Nega yiqildi | Nima qilindi |
|---|---|---|
| `test_miniapp_video::test_endpoint_premium_talab_qiladi` | `_premium_shart(session, auth)` ni talab qilardi; endi mavzu fani uzatiladi | tekshiruv KUCHLIROQ shartga yangilandi (`"topic", req.topic_id` + qism ↔ mavzu mosligi) |
| `test_obuna_fani::test_mock_oz_fanini_uzatadi` | `is_premium(user, mock.subject_id)` 5 marta bo'lishini talab qilardi; `mk:pdf` darvozasi qo'shilib 6 bo'ldi | 6 ga yangilandi, sabab izohi bilan |

Ular yangilangandan keyin **to'liq suite qaytadan yugurildi**: 53 failed / 1476 passed / 100 errors. Yiqilish ro'yxati baseline bilan nom-bo'yicha AYNAN teng — `comm` ikki tomonda ham bo'sh natija berdi, ya'ni **bitta ham yangi yiqilish yo'q va bitta ham eski yiqilish yashirilmagan**.

Muhit eslatmasi: `tests/test_namuna_manbalari.py` to'liq yugurishda ba'zan osiladi (PROMPT 1 da ham qayd etilgan) — yolg'iz o'tadi.

---

## 14. REGRESSION

| Oqim | Holat |
|---|---|
| `/start` | ✅ |
| Onboarding | ✅ |
| Fan tanlash | ✅ |
| Fan almashtirish | ✅ |
| Mavzu | ✅ |
| Video | ✅ |
| Nazariya | ✅ |
| Test | ✅ |
| Javob | ✅ |
| Natija | ✅ |
| Xatolar daftari | ✅ |
| Mock test | ✅ |
| Premium | ✅ |
| Xodim kirish nuqtalari (`/panel`, `/matritsa`, `/hisobot`, `/tekshir`, `/grafik`) | ✅ |

Tekshirish usuli: mavjud oqim testlari (journey, tests, mock, premium devori, release shartlari, rollar, obuna fani, Mini App) + to'liq suite ning baseline bilan nom-bo'yicha teng natijasi (13.3). Real Telegram foydalanuvchilarida yoki production botda tekshirilmadi — 0-band bo'yicha taqiqlangan.

---

## 15. REMAINING RISKS

### CRITICAL
Yo'q.

### HIGH

| Xavf | Izoh | Tavsiya |
|---|---|---|
| `DEV_AUTH_BYPASS` | yoqilgan bo'lsa Mini App autentifikatsiyasi butunlay chetlab o'tiladi | production `.env` da o'chiq ekanini deploy oldidan tekshirish (bu sessiyada tekshirilmadi — productionga tegilmadi) |
| Eski mock oqimi faqat RAMda | restartda tugallanmagan urinish yo'qoladi | `mock_attempts` ga ko'chirish (PROMPT 3) |
| Placement (daraja testi) bitta umumiy to'plam | fizika placementi matematika zaif ro'yxatini o'chiradi, cooldown umumiy | `placement_*` ni fan bo'yicha ajratish — schema o'zgarishi kerak, shuning uchun bu sprintda qilinmadi |

### MEDIUM

| Xavf | Izoh |
|---|---|
| `promo_ans:` ikki marta bosish | takror javob yozilishi mumkin |
| Bilet poygasi | bir vaqtda 2 so'rov bitta biletni ishlatishi mumkin |
| Savol rasmi endpointi autentifikatsiyasiz | savol matni ko'rinadi, kalit yo'q |
| `belgi` o'zini yangilaydi | oqib ketgan belgi muddati cheksiz uzayadi |
| `record_attempt` Python'da `+=` qiladi | bot va Mini App bir vaqtda — `daily_test_count` yo'qolib bepul limit chetlab o'tilishi mumkin (atomik `UPDATE` kerak) |
| `daily_test_count`, `xp`, `streak` fanlararo umumiy | matematika fizika limitini yeydi — mahsulot qarori (kunlik limit qoidasi PROMPT 3 da o'zgaradi) |
| `ai_chats` fansiz | AI ustoz kontekstiga boshqa fan xabarlari tushadi |
| `kirish.akademik_ruxsat` fan kesishishi yetarli | izolyatsiya bayrog'i o'chiq; tegilmadi |

### LOW

| Xavf | Izoh |
|---|---|
| Buyruq menyusi restartdan keyin yangilanadi | xodim/student menyu ajratilishi `on_startup` da qo'llanadi |
| Fon vazifalari (kunlik hisobot) eski rol semantikasi bilan ishlaydi | huquq bermaydi, faqat kimga yuborishni tanlaydi |
| `jrn:xato` spam | cheklov yo'q |

---

## 16. TECHNICAL DEBT

1. `users.role` hamon mavjud va legacy adapter orqali o'qiladi — bir kun bosqichma-bosqich olib tashlanishi kerak (avval barcha xodimga staff qatori yozilsin).
2. `rollar.py` — canonical qatlamga o'tuvchi ko'prik; uzoq muddatda handlerlar to'g'ridan-to'g'ri `vakolat` ni chaqirishi kerak.
3. Bilet bir martaliligi `test_attempts` orqali aniqlanadi (schema o'zgarmasligi uchun) — ideal yechim biletni bazada saqlash.
4. `GRANT_SUBSCRIPTION` amaldagi bazaga moslab `can_manage_sales` dan olinadi; baza bayroqlari to'g'rilangach ajratilishi kerak.
5. `fan_qoidasi` seam yaratildi, lekin o'quv dvigateli hali uni to'liq ishlatmaydi (qiymatlar o'zgarmasligi shart edi) — PROMPT 3 da ulanadi.
6. Mini App savol rasmi endpointi autentifikatsiyasiz.

---

## 17. BLOCKERS

Yo'q — 2-bo'limdagi maqsadlarning hammasi xavfsiz bajarildi. Productionga tegish talab qiladigan ishlar (masalan `DEV_AUTH_BYPASS` ni tekshirish, deploy) 0-band bo'yicha ataylab bajarilmadi, bu blocker emas, chegara.

---

## 18. READY FOR PROMPT 3

**YES.**

Sabab: canonical authorization (`huquq` + `vakolat`), resurs → fan yechimi, fan-aware premium va holat identifikatori joyida; barcha xodim routeri qo'riqlangan; javob kaliti oqishi yopilgan; pedagogika uchun seam bor va bugungi xatti-harakat o'zgarmagan. Ya'ni PROMPT 3 dagi mahsulot qoidalari (tarixda erkin navigatsiya, 80% qulf, kunlik 20/100 savol) endi handlerlarga tarqalmasdan bitta joyda yoqilishi mumkin.

Shart: ushbu branch ko'rib chiqilib mergе qilinishi va deploy qarori foydalanuvchida.

---

## 19. RECOMMENDED PROMPT 3 SCOPE

1. `fan_qoidasi` ni o'quv dvigateliga ulash (`adaptiv`, `test_engine`, `journey`) — hali qiymat o'zgartirmasdan, faqat chaqiruvlarni ko'chirish; keyin bitta commitda yangi qoidalarni yoqish.
2. Tarix: erkin navigatsiya + 80% qulfni o'chirish, premium kunlik 100 savol maqsadi.
3. Bepul foydalanuvchi uchun kunlik 20 savol.
4. Mock oqimini RAMdan bazaga ko'chirish (restart xavfsizligi).
4a. Fan bo'yicha ajratish uchun kichik, qaytariladigan migration: `placement_*` (daraja testi), `daily_test_count` (kunlik limit), `ai_chats.subject_id`, `test_attempts.subject_id` + manba ustuni. Kunlik limit qoidasi (20/100) ayni shu migration bilan birga yoqilishi mantiqiy.
4b. `record_attempt` hisoblagichlarini atomik `UPDATE ... SET x = x + 1` ga o'tkazish.
5. `DEV_AUTH_BYPASS` va Mini App qolgan o'rta xavflari bo'yicha release qarori.
6. Xodim UX (Admin 2.0) — alohida sprint, bu foundation ustida.

---

## STOP

PROMPT 2 tugadi. PROMPT 3 boshlanmadi. Deploy qilinmadi. Yangi student UX va yangi pedagogika yoqilmadi. Keyingi prompt kutilmoqda.
