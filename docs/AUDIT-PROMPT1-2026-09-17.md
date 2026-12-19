# UZZEHN — PROMPT 1 audit xaritasi (2026-09-17)

Faqat LOCAL nusxa o'qildi. Production'ga (173.212.202.8) tegilmadi.
Kod o'zgarishi: faqat `.gitignore` + git'ga qaytarilgan 30 ta kod fayli (commit `ad83e1f`).
Qolgan hammasi — keyingi promptlar uchun xarita. Qatorlar raqami `70c08f7`/`ad83e1f` holatiga tegishli.

Fan ID lari: 1=Matematika, 4=Fizika, 5=Tarix (faol); 2,3,6,7,8 nofaol.

---

## 1. Arxitektura

| Bo'lim | FAYL | VAZIFA | BOG'LIQLIK |
|---|---|---|---|
| A. Telegram kirish | `run_bot.py` → `bot/main.py:main` (253), `qur_dispatcher` (106) | polling; `init_db`; har startda `migrations.seed.run_seed()`; 5 fon vazifa; `delete_webhook(drop_pending_updates=True)` | aiogram 3, `bot.config` |
| B. Mini App | `run_webapp.py` → `webapp/server.py:app` | startda `init_db`; routerlar `mock_api`, `journey_api`, `oquv_api` | `webapp/deps.py` (initData HMAC → `belgi` token → `DEV_AUTH_BYPASS`), `auth.py`, `belgi.py` |
| C. DB init | `bot/database.py:756 init_db` | `create_all` + ~60 qo'lda `ALTER TABLE` | **bitta `try`** (773–960) — bittasi yiqilsa qolganlari jim o'tkazib yuboriladi |
| D. Modellar | `bot/database.py`, `models_sotuv.py`, `models_oquv.py`, `models_analitika.py`, `mock_models.py`, `webapp/leads.py` | ORM | `mock_models`, `Lead` `init_db` da import qilinmaydi |
| E. Migratsiyalar | `migrations/*.py` (~150), `migrations/_zaxira.py` | qo'lda yuritiladigan skriptlar; versiya jadvali yo'q | `_zaxira.zaxira_ol` (sqlite backup API) |
| F. Routerlar | `bot/main.py:137–242` | 48 router, **birinchi mos kelgan yutadi** | middleware: CallbackXato → Throttle → Database → User → Faoliyat → Qutqaruv → FanTanlash |
| G. Servislar | `bot/services/{ai,analitika,hisobot,kontent,mock,oquv,sotuv,umumiy}` | biznes mantiq | `bot/services/__init__.py` va `bot/handlers/__init__.py` — eski nomlar uchun lazy-import xaritasi |
| H. O'quvchi oqimlari | `common.py` (/start, menyu, fan), `journey.py` (3471 qator, asosiy), `oqish.py`, `tests.py`, `mistakes.py`, `placement.py`, `mavzu_ustozi.py`, `ustoz.py` (AI) | | |
| I. Admin oqimlari | `admin_menyu.py` (hozirgi hub), `analitika.py`, `boshqaruv.py`, `fan_tahlili.py`, `rol_panel.py`, `admin_grant.py` + legacy | | `rollar.py`, `huquq.py` |
| J. Test dvigateli | `services/oquv/test_engine.py` (`pick_test`, `record_attempt`, `check_daily_limit`, `is_premium`:36) | | `savol_tanlash`, `sessiya`, `adaptiv`, `rasch`, `mahorat` |
| K. Premium | `test_engine.is_premium`, `sotuv/tarif.py`, `sotuv/obuna.py`, `sotuv/huquq.py` | | `users.premium_until`, `users.premium_subject_id` |
| L. Fan tanlash | `services/oquv/subject.py`, `handlers/oquv/fan_tanlash.py` (middleware), `common.py:423–555` | | `STANDART_FAN_ID=1` |
| M. FSM | `MemoryStorage()` (`main.py`) | restartda hammasi yo'qoladi | Redis yo'q |
| N. Analitika | `services/analitika/jurnal.py` (navbat + `FaoliyatMiddleware`), `sorov.py`, `hisobot_yetkazish.py` | | bayroqlar |
| O. Fon vazifalar | `main.py:305–320`: `notifier.scheduler_loop`, `mock_soat_loop`, `video_navbat.navbat_loop`, `hisobot_loop`, `jurnal.yozuv_loop` | hammasi bot jarayonida `asyncio.create_task` | |
| P. Mini App API | `server.py` (`/api/me`, `topics`, `test/next|answer`, `mock/start|submit`, `tutor/chat`, `admin/*`, `tahlil/*`, `savol-rasm`, …), `/api/j/*`, `/api/mock/*`, `/api/o/*` | | |
| Q. Kontent | DB: `tests`, `question_bank`, `lessons`; fayllar: repo ildizi + `tests.image_path`; video: Telegram kanal / YouTube | | `make_deploy.py` zip (git emas, `os.walk`) |
| R. Config | `bot/config.py` (pydantic, `.env`) | | quyidagi bayroqlar |

Bayroqlar (standart qiymat): `USER_EVENTS_ENABLED=False`, `ADMIN_ANALYTICS_V2_ENABLED=False`, `SUBJECT_ISOLATED_ANALYTICS_ENABLED=False`, `LEGACY_MIXED_ANALYTICS_ENABLED=True`, `SUBJECT_REPORTS_ENABLED=False`, `DIFFICULTY_SCORING_ENABLED=False`, `PREMIUM_ESLATMA_ENABLED=True`, `DEV_AUTH_BYPASS=False`. `BRAND_NAME` ikki marta (53, 57); `BOT_MODE` o'lik.

Router tartibi: mock_admin, mock_premium, rejim, analitika, boshqaruv, fan_tahlili, sotuv_admin, sotuv_panel, mutaxassis_panel, parent, referral, karaoke, bulk_import, test_browser, manual_test, mavzu_ustozi, oqish, journey, placement, admin_menyu, course_admin, admin_video, expert_admin, expert_flow, expert_panel, admin_panel, baza_excel, tahlil_excel, mistakes, tahlil, admin_grant, sotuv, test_tekshir, mavzu_tahrir, rol_panel, matritsa_admin, admin_advanced, certificate_admin, promocode_admin, promocode_user, common, tests, premium, mock_test, ai_handlers, admin, ustoz, oxirgi_chora.

---

## 2. Parallel / legacy oqimlar

| OQIM | FAYL | HOLAT | XAVF | TAVSIYA |
|---|---|---|---|---|
| `/admin`, `/panel`, `/panel2` | `admin_menyu.py:109–112` | ACTIVE | — | kanonik hub |
| `/admin` | `admin.py:21` | DUPLICATE | LOW | buyruqni olib tashlash, broadcast qolsin |
| `/panel` | `admin_panel.py:89` | UNREACHABLE | LOW | buyruq handleri o'lik; `ap:` dashboard ishlatiladi |
| `/admin_pro`, `adv:*` | `admin_advanced.py:59` | LEGACY | MEDIUM | `premium_until` ni to'g'ridan yozadi |
| `/grant`, `/revoke`, `/user_info` | `certificate_admin.py` | LEGACY | MEDIUM | alohida premium yo'li |
| `/kurs` | `course_admin.py:29` | DANGEROUS | HIGH | hammaga reklama qilingan, o'quvchiga jim; subject NULL premium beradi |
| `/sotuvlar` | `sotuv.py:196` | UNREACHABLE | LOW | `sotuv_admin.py:61` yutadi |
| `/sotuv` matnli daftar | `sotuv.py` | LEGACY | LOW | `sotuv_panel` (`sa:`) kanonik |
| «🧪 Test ishlash» matni | `tests.py:27` | UNREACHABLE | LOW | `common.py:365` yutadi |
| `/cancel` | `manual_test.py:64`, `promocode_admin.py:62` | UNREACHABLE | LOW | `bulk_import.py:602` + Qutqaruv middleware |
| Test javob tizimlari | `tests.py` (`ans:`), `journey.py` (`jans:`), `oqish.py` (`oq:`), `mistakes.py` (`mans:`), `placement.py` (`plans:`), `promocode_user.py`, `ai_handlers.py` | 7 parallel | MEDIUM | `journey`/`oqish` + `test_engine` ga jamlash |
| Mini App test | `/api/test/next|answer` (legacy), `/api/j/*` | 2 parallel | HIGH | legacy'da limit/subject tekshiruvi yo'q |
| Mock (yangi) | `mock_premium.py`, `mock_admin.py`, `services/mock/*`, `webapp/mock_api.py` | ACTIVE | — | kanonik |
| Mock (eski) bot | `mock_test.py` (`ai:mock`) | LEGACY, ACTIVE | MEDIUM | chiqarish |
| Mock (eski) Mini App | `server.py:486 /api/mock/start`, `:518 /submit` | DANGEROUS | HIGH | fan va review filtri yo'q; client test_id ga ishonadi |
| Placement | `placement.py` ACTIVE; `common.py:252/267` adapter LEGACY; `tashxis.py`+`DiagnosticRun` UNKNOWN | | LOW | |
| Analitika eski | `admin_advanced`, `admin_panel`, `admin.py` stats, `matritsa_admin`, `expert_admin`, `services/hisobot/*`, notifier haftalik, parent haftalik, `/api/admin/*` | LEGACY, ACTIVE | MEDIUM | fanlarni aralashtiradi |
| Analitika yangi | `analitika.py`, `boshqaruv.py`, `fan_tahlili.py`, `tahlil_excel.py`, `jurnal.py` | ACTIVE (bayroq ortida) | — | |
| Premium yozuvchilar | `premium.py:275`, `course_admin.py:128`, `admin_grant.py:483`, `admin_advanced.py:726`, `referral.py:257`, `obuna.py:262` | 6 parallel, DANGEROUS | HIGH | hammasini `obuna.obuna_ber` orqali |
| Rol tizimlari | `users.role`+`rollar.py`; `staff_roles`+`huquq.py` | 2 parallel, DANGEROUS | HIGH | `expert` = video (1-tizim) vs mutaxassis (2-tizim) |
| Lead API | `webapp/leads.py` | UNREACHABLE | HIGH | router import qilingan, `include_router` yo'q; `landing/js/site.js:28` `/api/lead` ga yuboradi → 404 |
| `/api/o/*`, `/api/explain`, `/api/topic/{id}/progress`, `/api/mock/result` | `oquv_api.py`, `server.py` | UNKNOWN | LOW | frontend chaqirmaydi |
| `fan_yollari.py` | `bot/services/kontent/` | faqat `tools/fanlar` | LOW | |

---

## 3. Rol / avtorizatsiya

Router darajasida filtr yo'q — har handler o'zi tekshiradi. Ikki tizim parallel.

| ROL | MANBA | FAN DOIRASI | KIRISH | XAVF |
|---|---|---|---|---|
| O'quvchi | `users.role` free/premium | `current_subject_id` (o'zi o'zgartiradi) | o'quv ekranlari | premium bo'limiga qarang |
| Bosh admin | `.env ADMIN_IDS` yoki `staff_roles.super_admin` | yo'q (hammasi) | hammasi, `/rol` | MEDIUM: env'dan olingan odamda `users.role="admin"` qoladi (`middlewares.py:145`, `deps.py:93` yozadi, hech kim o'chirmaydi) |
| Admin (eski) / subject_admin | `users.role=admin`; migratsiya `subject_admin` all_subjects | yo'q | premium, sotuv, import, test, mock | LOW |
| Mutaxassis | `users.role=mutaxassis` yoki `staff expert` | `/rol` `role_subject_id` qo'ymaydi → `faol_fan` o'zi tanlagan fan; migratsiya `all_subjects=1` | matritsa, test tekshiruv, analitika | HIGH |
| Video admin | `users.role=video`+`role_subject_id` yoki `staff video_admin` | beriladi, lekin tekshirilmaydi | video yuklash/o'chirish/nomlash | HIGH |
| Sotuv admin | faqat `staff sales_admin` | `_huquqmi(fan_id)` | sotuv, bepul qo'lda obuna | MEDIUM |

Local DB holati: `users.role` — admin 5, free 208, premium 30, video 2, **mutaxassis 0**; `staff_roles` — expert 3, sales_admin 3, subject_admin 5, super_admin 2, video_admin 2 (hammasi active). Ikki tizim sinxron emas.

Tasdiqlangan zaifliklar:
1. HIGH — rolni olish kirishni olmaydi: `/rol <id> free` faqat `users.role` ni o'zgartiradi, `staff_*` qatorlari qoladi. `huquq.py:199` `if faol and q.role not in faol` — barcha staff_roles nofaol bo'lsa `faol` bo'sh, hamma ruxsat qatori baribir qo'llanadi.
2. HIGH — video admin fan cheklovisiz: `expert_flow.py:54 _can()` → `video_yuklay_oladi(user)` subject'siz. `ef:mv:`, `ef:qup:`, `ef:qdel:`, `ef:del:`, `ef:rn:` (mavzu/qism/usul nomini o'zgartirish). `admin_video.py:145 avid:clear:<topic_id>` mavzuning barcha darslarini o'chiradi.
3. HIGH — mutaxassis tekshiruvlari fan doirasisiz: `test_tekshir.py:147 tt:xato:` istalgan fandagi testni nashrdan oladi; `matritsa_admin.py:176 /savol <id>` kalit bilan; `:78 /matritsa <tg_id>`; `/api/tahlil/*` (`server.py:753–800`) `faol_fan` ga tayanadi.
4. MEDIUM — `mutaxassis_panel.py`: `mp:kor:` (426) tekshiruvsiz (savol matni, kalitsiz); `mp:kontent` (195), `mp:tahlil` (176) tekshiruvsiz; `mp:v:` (369) mavzu yo'q bo'lsa `fanga_tegishlimi(None)=True`.
5. MEDIUM — sotuv admin: `sa:obsaqla` (`sotuv_panel.py:765`) `can_grant_subscription` ni tekshirmaydi; `sa:obtarif:`/`sa:tarif:` istalgan tarif ID (boshqa fan, admin_only).
6. MEDIUM — `kirish.akademik_ruxsat` fanlar kesishishi yetarli; izolyatsiya bayrog'i o'chiq.
7. LOW — `/api/admin/*` `require_admin` (ADMIN_IDS yoki `role=="admin"`), fan doirasisiz. `/api/savol-rasm/{id}`, `/api/savol-illyustratsiya/{id}` — autentifikatsiyasiz, ketma-ket ID (faqat nashr qilingan).

`users.role == "admin"` to'g'ridan tekshiruvlari (kanonikni chetlab): `admin.py:17`, `course_admin.py:25`, `expert_admin.py:27`, `mock_admin.py:50`, `sotuv/premium.py:221,336`, `webapp/deps.py:81`.

---

## 4. Fan izolyatsiyasi

Saqlanadi:
- `users`: `current_subject_id` (default 1), `fan_tanlandi`, `premium_subject_id` (NULL = barcha fan), `role_subject_id` (faqat video).
- `topics.subject_id` (default 1); `tests`, `subtopics`, `method_types` — `topic_id` orqali.
- Fan ustunli: `user_skill_mastery`, `attempt_errors`, `flashcards`, `diagnostic_runs`, `study_sessions`, `learning_images`, `user_events`, `user_sessions`, `staff_subject_permissions`, `tariffs`, `sales`, `user_subject_subscriptions`, `mock_tests`.
- **Fansiz**: `test_attempts`, `user_topic_progress`, `ai_chats`, `users.xp/streak_days/total_tests/correct_tests/daily_test_count/placement_*`.

Matematikaga fallback: `subject.py:21 STANDART_FAN_ID=1`; `getattr(user,"current_subject_id",1) or 1` — `test_engine.py:109,333`, `adaptiv.py:255`, `recommender.py:41`, `journey.py:439,638,660`, `tests.py:31`, `placement.py:55`, `common.py:26,210,368`, `mock_premium.py:106`, `admin_video.py:159`, `server.py:159`, `oquv_api.py:45`. Hard-code: `code=="math_sert"` (`journey.py:444`, `tests.py:35`, `common.py:374,480`), `NAMUNASIZ_FANLAR={5}` (`namuna.py:61`), `FAN_PAPKA` (`misol_kesish.py:32`), `BIOLOGIYA=7` (`sozlama.py:30`). Local DB: 2 user `current_subject_id=3` (nofaol fan).

Fanlararo oqish yo'llari:
| # | JOY | TA'SIR | DARAJA |
|---|---|---|---|
| 1 | `adaptiv.takror_kerak` (339–349) Topic join'siz; `journey.py:562–590` birinchi chiqaradi; «Keyinroq» (3388) barcha fan | Matematika takrori Fizika/Tarix kirish ekranini egallaydi | HIGH |
| 2 | `placement.py:390–393` bitta `placement_*` to'plami | Fizika placement Matematika zaif ro'yxatini o'chiradi; taklif hamma fanda yo'qoladi; cooldown umumiy | HIGH |
| 3 | `server.py:492 /api/mock/start`, `:538 /submit` | barcha fandan savol; boshqa fan progress/mastery ni yozadi | HIGH |
| 4 | `is_premium(user)` subject'siz, `topic_id` fani emas joriy fan tekshiriladi | Math premium → Fizika/Tarix premium kontent (Mini App va soxta callback) | HIGH |
| 5 | `set_subject` FSM ni tozalamaydi (`common.py:446–461`) | tugamagan test fan almashgandan keyin davom etadi | MEDIUM |
| 6 | `pick_test` (`test_engine.py:124,138`) bo'sh ro'yxatda filtrsiz | fanda mavzu bo'lmasa barcha fandan savol | MEDIUM |
| 7 | `daily_test_count`, `xp`, `streak`, reyting umumiy | Matematika Fizika limitini yeydi | MEDIUM |
| 8 | `expert_flow._example_code` (82) section_no bo'yicha fansiz | Matematikaga mavzu qo'shilsa Fizika/Tarix misol kodlari siljiydi | MEDIUM |
| 9 | `ai_chats` fansiz (`server.py:450`) | AI ustoz kontekstiga boshqa fan xabarlari | MEDIUM |
| 10 | `parent.py:374–388,494,551`, `notifier.py:114–133` | hisobotlar aralash | LOW |

To'g'ri izolyatsiya qilingan: `keyingi_mavzu`, `asos_mavzu`, mastery (`_mahoratni_yangila`), `savol_tanlash.tanla`, `mistakes`, `get_weak_topics`, `cb_block_topics`.

---

## 5. User holati / concurrency

- FSM `MemoryStorage` — chat+user kalitli, userlar aralashmaydi. Restartda yo'qoladi: journey sessiyasi, `/test`, placement, bot mock, admin/video/ekspert/tahrir oqimlari, AI rejim. `drop_pending_updates=True` restart paytidagi bosishlarni ham tashlaydi. Berilgan javoblar saqlanadi (`record_attempt` commit).
- Global holat: joriy savol/mavzu/fan/sahifa globalda yo'q. `asyncio.Lock` yo'q.

| JOY | KALIT | XAVF |
|---|---|---|
| `jurnal.py:135 _navbat` | global | HIGH (restartda yo'qoladi, flush xatosida tashlanadi) |
| `jurnal.py:640 _kesh_tg` | user | MEDIUM (fan almashganda yangilanmaydi) |
| `record_attempt` Python'da `+=` (`test_engine.py:204,218,224,276`) | DB | MEDIUM: A va B bir testga bir vaqtda — `tests.total_attempts` yo'qoladi; bot+Mini App birga — `daily_test_count` yo'qoladi (limit bypass) |
| `user_topic_progress`, `get_or_create_user`, `mahorat.olish` insert poygasi | DB | LOW (IntegrityError) |
| `preview.py:42`, `tahlil_excel.py:31`, `middlewares.py:43`, render keshlari, `protect.py:45,52` | tg / kontent | LOW |

Javob: User A holati User B ga FSM/global orqali ta'sir qilmaydi; faqat `tests` hisoblagichlari va DB insert poygalari orqali.

---

## 6. Premium

- Yagona tekshiruv: `test_engine.is_premium(user, subject_id=None)` (36–76) — `premium_until` + **bitta** `premium_subject_id`; `subject_id` berilmasa joriy fan; NULL → barcha fan; staff doim premium.
- `user_subject_subscriptions` hech bir darvozada o'qilmaydi; `obuna.py:232–265` eski maydonlarga ko'chiradi (eng kech tugaydigan yutadi → 2-fan obunasi qulflanadi).
- Bepul limit: `KUNLIK_BEPUL=10`, `BEPUL_SESSIYA=5` (`tarif.py:25,34`), `check_daily_limit` faqat test boshida.
- Local DB: premium faol va `premium_subject_id IS NULL` — 6 user (barcha fan ochiq).

Chetlab o'tishlar:
| DARAJA | YO'L |
|---|---|
| CRITICAL | Qism oqimi: bir necha xato → `_mavzuni_organishga_yubor` → `_qism_testini_boshla` (`journey.py:2252`) → `_qism_darsini_yubor` (2470) premium tekshiruvisiz video/nazariya yuboradi, limit va `sessiya_hajmi` siz to'liq to'plam. `jrn:video:` (1626) esa premium talab qiladi. Ataylab xato qilib ochiladi. **Mahsulot qarori kerak** (pedagogik ataylabmi?) |
| HIGH | `jrn:qvideo:` (2522), `jrn:nbet:` (1333), `jrn:nqbet:` (1481) — premium tekshiruvi yo'q; `mk:pdf:` (`mock_premium.py:394`) istalgan mock PDF, nashr qilinmagan ham |
| HIGH | `/api/test/answer` (`server.py:366`) va `/api/j/javob` — istalgan `test_id`, limit/fan tekshiruvisiz, `explanation` (pullik yechim) qaytaradi |
| HIGH | `/api/j/qism` (295–380) — limit faqat boshida, to'liq to'plam + `birga[].yechim` |
| HIGH | Math premium → boshqa fan: `journey_api._premium_shart` (85–93), `mock_api.py:199,356`, `/api/weak-topics`, `/api/tutor/chat`, `/api/explain`; bot: `jrn:nazariya:`, `jrn:npdf:`, `jrn:nqism:`, `jrn:lesson:`, `jrn:yechim:`, `jrn:start:` |
| MEDIUM | `mock_api /open` `mock_id` bilan kod darvozasini chetlab o'tadi |
| MEDIUM | referral bonusi (`referral.py:255`), `/ber` fallback, `/kurs` — subject NULL → barcha fan |
| MEDIUM | premium bekor qilish (`admin_advanced.py:726`) `user_subject_subscriptions` ga tegmaydi |
| LOW | `jans:`/`ans:` javob handlerlari limitni qayta tekshirmaydi |

To'g'ri tekshiradi: `/api/topic-video` (`server.py:227`), bot mock ekranlari (`mock_premium.py:254,510,1768`).

---

## 7. Event tracking

- `USER_EVENTS_ENABLED=False` — standart holatda hech narsa yozilmaydi. Local DB: `user_events` = 0.
- Navbat: xotiradagi `deque` (`jurnal.py:135`, 20 000 cheklov, oshsa tashlanadi); `yozuv_loop` har 1 s, 2000 talik; shutdown'da flush yo'q; flush xatosida paket tashlanadi (484–489).
- Manbalar: `FaoliyatMiddleware` (handlerdan oldin; throttle qilinganlar yozilmaydi), `SavolKuzatuvchi` (QUESTION_VIEW), `record_attempt` (ANSWER_CORRECT/WRONG).
- **Mini App: DB ga hech narsa tushmaydi** — web jarayonida `yozuv_loop` ishlamaydi; navbat to'lib tashlanadi. Navigatsiya/ekran/video log yo'q.
- `last_active_at` faqat `record_attempt` da (`test_engine.py:208`) — menyu, video, nazariya, AI, Mini App ko'rish yangilamaydi → video ko'ruvchi «nofaol» ko'rinadi, eslatma oladi.
- `test_attempts` — fan va manba (bot/Mini App/placement/mock) ustuni yo'q.
- Jadvallar: `user_events`, `user_sessions`, `admin_audit_log`, `admin_report_settings/deliveries`, `attempt_errors`, `study_sessions`, `diagnostic_runs`.

---

## 8. DB (local nusxa `data/ai_ustoz.db`, 37.6 MB, WAL)

- `integrity_check`/`quick_check` = ok; 54 jadval; users 245, topics 821, tests 43 810, test_attempts 2 739.
- `foreign_key_check`: 1 ta — `user_topic_progress` rowid 349 mavjud bo'lmagan `topics` ga ishora.
- `init_db` ALTER'lari bitta `try` ichida (`database.py:773–960`) — DANGEROUS.
- Migratsiya holati jadvali yo'q; bot va webapp ikkalasi startda `init_db` yuritadi (ALTER poygasi, LOW).
- `mock_models`, `Lead` `init_db` importida yo'q — toza DB da jadval yaratilishi kafolatsiz.

---

## 9. Regressiya baseline

Real bot ishga tushirilmadi. Holat pytest + statik o'qishga asoslangan.

| OQIM | HOLAT | ASOS |
|---|---|---|
| /start | WORKING (test) | e2e router tartibi, `common.py:65` deep-link zanjiri |
| onboarding | NOT TESTED (live) | |
| fan tanlash | WORKING (test) | `test_fan_izolyatsiya`, `fan_tanlash` middleware |
| fan almashtirish | PARTIAL | FSM tozalanmaydi, takror/placement oqadi |
| mavzu | WORKING | |
| video | PARTIAL | qism oqimida premium darvozasi yo'q |
| nazariya | PARTIAL | `jrn:nbet`/`nqbet` darvozasiz |
| test / javob / natija | WORKING (test) | |
| xatolar | WORKING | fan filtri bor |
| mock | PARTIAL | eski Mini App mock fansiz |
| premium | PARTIAL | fanlararo va bepul bypass |
| bosh admin | WORKING | |
| mutaxassis | PARTIAL | fan doirasi yo'q, ikki tizim nosinxron |
| video admin | PARTIAL | fan doirasi tekshirilmaydi |
| sotuv admin | PARTIAL | `can_grant_subscription` ishlatilmaydi |
| Mini App open/auth | WORKING (statik) | HMAC + belgi, `DEV_AUTH_BYPASS=False` |
| Mini App subject context | PARTIAL | joriy fan, so'ralgan kontent fani emas |
| Mini App topic | WORKING | |
| Mini App question/answer API | PARTIAL | limit/fan tekshiruvisiz |
| Landing lead | BROKEN | `leads_router` ulanmagan |

---

## 10. Keyingi bosqichga olib boriladigan talablar (HOZIR QURILMAYDI)

Free 20/kun barcha fanga bir xil; Matematika/Fizika 80% mastery gate; Tarix erkin navigatsiya, 100 savol/kun; 3 kunlik takror, har 10 mavzuda review, xato daftari, javob vaqti, 3 urinish <80% → mutaxassis; event tracking, sessiya, adaptiv eslatma; 4 staff rol + fan izolyatsiyasi + Excel + yordam so'rovlari + approval; Mini App redesign.

Bog'liqlik eslatmalari:
- Umumiy limit hozir `users.daily_test_count` (fansiz) — «barcha fanga bir xil limit» shu bilan mos, lekin bot+Mini App poygasi tuzatilmasa limit teshik.
- 3 kunlik takror `adaptiv.takror_kerak` ga quriladi — avval fan filtri kerak.
- Mastery gate `user_skill_mastery` (fanli) ga tayanishi kerak, `user_topic_progress` (fansiz) ga emas.
- Session/inactivity `last_active_at` ga tayansa noto'g'ri bo'ladi.
