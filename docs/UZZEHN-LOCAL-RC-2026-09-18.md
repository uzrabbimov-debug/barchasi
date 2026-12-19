# UZZEHN — MASTER LOCAL INTEGRATION COMPLETION REPORT

**Sana:** 18.09.2026 · **Branch:** `integration/uzzehn-local-rc` · **HEAD:** `250f7c9`
**Poydevor:** `ad83e1f` · **Holat:** LOCAL RELEASE CANDIDATE — DEPLOY QILINMAGAN

---

## 1. Vazifa doirasi

PROMPT 2 (xavfsizlik poydevori), PROMPT 5 (learning intelligence) va
PROMPT 6 (UX) ishlarini bitta shoxga semantik birlashtirish; reviewer
topgan o'quv dvigateli nuqsonlarini yopish; Admin 2.0 ni kanonik
xavfsizlik arxitekturasi ustiga qurish; LOCAL RC tayyorlash.

Bu qayta yozish EMAS edi: AUDIT → SEMANTIK BIRLASHTIRISH → TUZATISH →
SINOV → LOCAL RC.

## 2. Xavfsizlik cheklovlari (0- va 99-band) — BAJARILDI

Quyidagilarning HECH BIRI qilinmadi va qilinmaydi:

SSH · SCP · rsync · production serverga ulanish · production DB ·
production migratsiya · production `.env` · production webhook ·
production bot token · real o'quvchiga xabar · real ekspert/admin/sotuv
adminiga xabar · real arxiv kanaliga video · `systemctl` · service
restart · deploy · `git push` · `full_update.sh` · `server_update.sh` ·
`make_deploy.py` · production feature flag yoqish.

Tasdiq: `git diff ad83e1f..HEAD` da deploy, `.env`, systemd fayllari
umuman yo'q (nolta mos fayl). Barcha ishlar `.claude/worktrees/uzzehn-integration`
ichida, lokal SQLite va xotiradagi bazalarda bajarildi.

## 3. Boshqa worktree'larga tegilmadi (1-band)

| Worktree | Holat |
|---|---|
| `prompt2-core` | 45 ta commit qilinmagan o'zgarish — TEGILMADI |
| `prompt5-li` | 33 ta commit qilinmagan o'zgarish — TEGILMADI |
| `prompt6-ux` | toza, `7827598` — TEGILMADI |
| `baseline` (`ad83e1f`) | faqat O'QILDI (taqqoslash uchun) |

`git reset --hard`, `git clean`, force checkout, untracked manba o'chirish —
ishlatilmadi.

## 4. Natijalar — bir qarashda

| Ko'rsatkich | Poydevor `ad83e1f` | RC `250f7c9` |
|---|---|---|
| passed | 1528 | **1633** (+105) |
| failed | 42 | **43** (+1) |
| errors | 120 | **100** (−20) |
| skipped | 170 | 161 |
| Commit | — | 22 ta mantiqiy commit |
| O'zgargan fayl | — | 144 fayl, +21 493 / −2 207 |

Qolgan 43 ta failed va 100 ta error ning BIRORTASI ham yangi kod
regressiyasi emas — 18- va 19-bo'limda har biri nomi bilan tasniflangan.

## 5. Birlashtirish qarorlari (3-band: BITTA KANONIK AMALGA OSHIRISH)

Parallel dvigatel yaratilmadi. Har qaram savol uchun bitta manba:

| Savol | Kanonik joy | Nima bo'lgan |
|---|---|---|
| Kim nimaga haqli | `sotuv/huquq.hal_qil` → `vakolat` → `resurs_fani` | P2 zanjiri saqlandi |
| Premium bormi | `sotuv/premium_huquqi.has_premium_access` | `kvota` ham shunga o'tdi |
| Kunlik kvota | `oquv/kvota.py` + `daily_subject_usage` | yangi, atomik |
| O'lchov urinishi | `oquv/urinish.py` + `topic_attempts` | yangi |
| Javob qabuli | `oquv/javob_qabul.py` | 6 ta oqim shunga ulandi |
| Mahorat qarori | `oquv/mastery.baholash` | yangi |
| Ketma-ket qulf | `oquv/progressiya.py` | yangi |
| Yordam kerakmi | `oquv/yordam.py` | yangi (62-band) |
| «Davom etish» qarori | `oquv/davom.py` | P5 niki kanonik, P6 niki UI adapteri |
| Fan qoidalari | `oquv/fan_qoidasi.py` | rejadagi `fan_siyosati.py` YARATILMADI |
| E'tibor ro'yxati | `analitika/diqqat.py` | admin ekrani ham shundan (72-band) |
| Kontent moderatsiyasi | `kontent/moderatsiya.py` | yangi (61-band) |
| Audit izi | `umumiy/audit.py` | yangi (71-band) |
| Toshkent kuni | `umumiy/vaqt.py` | 4 ta takroriy `TZ` o'rniga |

## 6. Bosqichlar tartibi (6-band)

P1 audit → P2 → P5 → P5 tuzatishlari → P6 → Admin 2.0 → QA.
Har bosqichdan keyin maqsadli sinov va lokal commit. 22 ta commit
shu tartibda yotadi (24-bo'limdagi ro'yxat).

## 7. O'quv dvigateli 2.0 — «2/2 tuzog'i» yopildi

MUAMMO: o'quvchi 20 ta savollik mavzuni boshlaydi, kvota 2 taga
yetadi, u 2 tadan 2 tasini to'g'ri qiladi — va tizim buni «100%,
mavzu o'zlashtirildi» deb yozardi. O'lchov bo'lmagan narsa o'lchov
deb qabul qilinardi.

YECHIM: `topic_attempts` da `intended` — kvota QISQARTIRISHIDAN OLDIN
muzlatilgan reja hajmi. `mastery.baholash` faqat `kind in {mavzu, qism}`,
`intended >= 10` va `planned >= intended` bo'lganda urinishni HISOBLI
deb biladi. Qisqargan to'plam `qisqardi=True` bilan yopiladi va
mahoratga TA'SIR QILMAYDI.

## 8. Kunlik kvota — 20, fanga alohida, poygaga chidamli (24-band)

`tarif.KUNLIK_BEPUL = 20` (ilgari 10 — 10 ta bilan o'lchov umuman
mumkin emas edi), `BEPUL_SESSIYA = 10`. Literal tarqatilmagan:
konstantani 6 ta modul import qiladi (`fan_qoidasi`, `test_engine`,
`tarif`, `umumiy/ui`, `webapp/server`, `webapp/ui_api`).

Hisob `daily_subject_usage` da (PK: user+fan+sana). Band qilish
Python `+=` emas, SHARTLI UPDATE + `rowcount`: bot va Mini App bir
vaqtda javob yuborsa ham 20 dan oshmaydi. Sinov: `tests/test_rc_oquv_dvigatel.py`
da 20 marta parallel urinish.

## 9. Ketma-ket progressiya qulfi (Matematika/Fizika 80%)

`oquv/progressiya.py`: oldingi mavzu 80% dan past bo'lsa keyingisi
yopiq. Tarix ozod (`fan_qoidasi` da `progressiya_qulfi: False`).
`xarita()` N+1 siz. Eski o'quvchilar uchun `app_settings` da
muzlatilgan surat (`progressiya_qulfi_boshlandi`): suratdan OLDIN
o'qiganlar qulfga tushmaydi.

## 10. Javob oqimlari bitta nuqtaga ulandi

`oquv/javob_qabul.qabul_qil` tartibi: terminal tekshiruvi → reja
a'zoligi → dublikat (`topic_attempt_id` + `test_id`) → kvota band
qilish → `record_attempt`. `IntegrityError` da: rollback → ORM
ob'ektlarini QAYTA O'QISH → kvotani qaytarish → DUBLIKAT.

Qayta o'qish MissingGreenlet uchun muhim: `session.rollback()` dan
keyin eskirgan ob'ekt maydoniga tegish async kontekstda yiqiladi.

Ulangan oqimlar: `journey`, `/test`, `oqish` (birga), `mistakes`,
`katta_takror`, Mini App `/javob`.

## 11. Mini App (Web) — server tomonda yakunlash

`webapp/journey_api.py`: `/olchov` urinish ochadi va `urinish_id`
qaytaradi; `/javob` kanonik qabulga boradi (429 — kvota, 409 —
dublikat); yangi `POST /yakun` idempotent, natijani SERVER hisoblaydi.
Ilgari foizni brauzer aytardi.

`webapp/static/js/journey.js`: P6 dizayni + HAR chaqiruvda HMAC `bilet`
tiklandi (P6 shoxi P2 dan oldin ajralgan edi — biletsiz har javob 403
bo'lardi), `jJavobXatosi` 409/429/403/401/5xx/tarmoq tarmoqlari bilan.
`node --check` toza.

## 12. Xavfsizlik (P2) saqlandi va mustahkamlandi

* `huquq.hal_qil` ga `xodim_qatori_bormi` — oxirgi faol rol bekor
  qilinsa `users.role` huquqni QAYTARMAYDI (59-band).
* `rollar.py`: `role_subject_id is None` endi «barcha fanlar»
  DEGANI EMAS — u fan yo'qligi (`0`).
* `DEV_AUTH_BYPASS` ikki signal talab qiladi: `DEV_AUTH_BYPASS=true`
  VA `MUHIT=dev`. Sukut `MUHIT="production"` — sozlama buzuq bo'lsa
  tizim o'zini production deb biladi (51-band).
* `get_db_user(auth, session)` 7 ta chaqiruv joyida tuzatildi.
* Xom Excel eksporti endi FAQAT bosh adminga (70-band, 14-bo'lim).

## 13. Obuna tarixi va premiumni yopish (Admin 2.0)

`subscription_events` (`actor_id` NULL bo'la oladi — muddati tugashi
TIZIM harakati). `obuna.bekor_qil` endi `_eski_maydonlarni_qayta_hisobla`
ni chaqiradi: ilgari eski `premium_until` faqat UZAYTIRILARDI, ya'ni
bekor qilingan obuna ham premium berib turardi.

## 14. Kontent moderatsiyasi (61-band) — YANGI

`lessons` da `moderatsiya` / `moderator_id` / `moderatsiya_izoh` /
`moderatsiya_vaqti`. Oqim: `qoralama` → `kutilmoqda` → `tasdiq` | `rad`.

* NULL = TASDIQ. Ustun qo'shilgan kuni butun kutubxona yopilib
  qolmasin — qoida faqat YANGI kontentga.
* Bayroq `KONTENT_MODERATSIYA` sukut bo'yicha **O'CHIQ**. O'chiqda
  xatti-harakat avvalgidek. Bu production bayrog'i EMAS — lokal
  sozlama, yoqilmagan.
* `/tasdiq` — fan admini navbatni ko'radi. Navbat `can_manage_content`
  fanlari bo'yicha SQL darajasida KESILADI, ekran filtriga tayanilmaydi.
* Rad etish SABABSIZ qabul qilinmaydi.

## 15. Video sloti (64-band)

Ilgari `UPDATE lessons SET is_published=0 WHERE subtopic_id=?` —
qism videosi yangilanganda o'sha qismdagi o'nlab MISOL videosi
jimgina nashrdan chiqardi. Endi `kontent/video_slot.eskisini_yop`
slotni aniq ajratadi (mavzu / qism / usul / misol) va eski versiya
O'CHIRILMAYDI, faqat nashrdan chiqadi — tarix qoladi.

## 16. Yordam chaqirig'i (62-band)

`oquv/yordam.py`: shu o'quvchi · shu mavzu · **3 ta HISOBLI,
YAKUNLANGAN** urinish, har biri **80% dan past**. Mavzu bir marta
yopilsa (>=80%) sanoq noldan boshlanadi.

Ilgari shart `user_topic_progress.consecutive_fails` edi — u yarim
qolgan yoki ikki savollik to'plamdan ham o'sardi, ya'ni «2/2 tuzog'i»
ga tushgan o'quvchi ro'yxatga kirardi.

Dublikat yo'q: ochiq so'rov turganda ikkinchisi yozilmaydi.
Xabar `.env` dagi BARCHA adminlarga emas, shu FANNING ekspert va
fan adminlariga boradi (ilgari fizika mutaxassisi tarixdagi
chaqiruvni olardi).

## 17. Audit izi (71-band)

`umumiy/audit.py` — yagona yozuv nuqtasi. Qamrov: rol berish/olish,
premium berish, obunani bekor qilish, kontent yuborish/tasdiq/rad,
xom Excel eksporti.

Ikki tuzatish:
* `admin_audit_log.admin_id` endi NULL bo'la oladi. Ilgari NOT NULL
  edi va aynan MUHIM holatlar yozilmay qolardi (xodim `users` da yo'q,
  yoki harakat tizim nomidan).
* Yozuv SAVEPOINT (`begin_nested`) ichida: audit yiqilsa faqat o'zi
  qaytadi. Oddiy `flush` da xato butun sessiyani `PendingRollbackError`
  ga qamardi — ya'ni audit asosiy ishni o'ldirardi.

## 18. KOD REGRESSIYASI (93-band) — topilgan va yopilgan

To'liq yugurish davomida AYNAN 4 ta haqiqiy nuqson topildi. Hammasi
sinov tomonidan ushlandi, taxmin bilan emas:

| # | Nuqson | Oqibati | Tuzatish |
|---|---|---|---|
| 1 | `expert_flow.py` da `eski` aniqlanmagan (64-band commitidan qolgan) | qism videosi yuklanganda `NameError` | `eskisini_yop` qaytargan son ishlatiladi |
| 2 | `expert_flow.py` da callback handlerida `message` | misol videosi yuklanganda `NameError` | `callback.from_user.id` |
| 3 | `admin_audit_log.admin_id` NOT NULL | audit eng muhim holatlarda JIM qolardi | ustun NULL bo'la oladi + SAVEPOINT |
| 4 | `baza_excel` sharti `admin_mi` | barcha fanli kontent admini `users` jadvalini telefonlari bilan ololardi | `bosh_admin_mi` + audit |

1 va 2 ni `tests/test_aniqlanmagan_nomlar.py` ushladi.

## 19. MUHIT / KONTENT NOSOZLIGI (93-band) — kod emas

**Qolgan 43 failed va 100 error ning birortasi ham yangi kod
regressiyasi emas.** Har biri nomi bilan:

### 19.1. Yo'q kontent fayllari (100 error)

| Sinov | Sabab (aniq) |
|---|---|
| `materials/test_fizika_misollar.py` (66) | `mavzularboyicha/fizika/Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx` yo'q |
| `materials/test_seed_physics_taxonomy.py` (8) | o'sha Excel yo'q |
| `test_biologiya_gate.py` (11) | `fanlar/biologiya/05_taksonomiya/BIO_MS_TAXONOMY_V1.json` yo'q |
| `test_biologiya_diagnostika.py` (9) | o'sha JSON yo'q |
| `qbank/test_matematika_regressiya.py` (6) | `question_bank_v2` jadvali lokal bazada yo'q |

Bu fayllar `.gitignore` da — worktree'ga ko'chirilmagan. Kod
o'zgarishi ular bilan bog'liq emas.

### 19.2. Poydevorda ham yiqiladigan sinovlar (43 failed)

Poydevor worktree'ida (`ad83e1f`) AYNI sinovlar yugurtirildi:

```
poydevor (fizika_formula + biologiya_gate + qbank + nazariya_pdf
          + idc + materials):  36 failed, 17 errors
RC       (o'sha fayllar):      36 failed, 17 errors
```

Bir xil — ya'ni bu guruh yangi koddan mutlaqo mustaqil.
Qolgan 7 tasi ham poydevorda alohida tekshirildi va O'SHA holda
yiqiladi: `test_belgi_kirishi` (2), `test_qism_oqimi` (1),
`test_misol_kesish` (2), `test_organish_oqimi` (2).

### 19.3. Tuzatilgan MUHIT nosozliklari

| Sinov | Sabab | Tuzatish |
|---|---|---|
| `test_sotuv_rollar.py` (26 error) | Windows konsoli cp1251; ko'chirma hisobotidagi «←» `UnicodeEncodeError` berardi | subprocess `PYTHONIOENCODING=utf-8` bilan → **27 sinov ishga tushdi va o'tdi** |
| `test_throttle.py` (1) | `tests/e2e/conftest.py` `UZZEHN_TEZLIK_CHEKLOVI=0` ni qo'yib QAYTARMAYDI | sinov kerakli muhitni o'zi o'rnatadi |
| `test_prompt2_xavfsizlik::test_16d` (1) | aiogram routeri ikkinchi dispatcherga ulanmaydi; e2e allaqachon qurgan | qurishdan oldin bog'lanish uziladi |

Uchalasining ham SHARTI o'zgarmadi.

## 20. Sinov o'zgartirilgan joylar (92-band) — hammasi izohli

Hech bir assertion JIMGINA olib tashlanmadi. Uchta sinov qoidasi
o'zgardi, har birida ESKI QOIDA / YANGI QOIDA / NEGA O'ZGARDI
docstring ichida yozilgan:

1. **`test_mentor_faqat_past_natijada`**
   ESKI: `haqiqiy_yiqilish` VA `consecutive_fails >= chegara`.
   YANGI: 3 ta hisobli urinish <80% (`yordam.kerakmi`).
   NEGA: `consecutive_fails` yarim qolgan to'plamdan ham o'sardi.
   Shart KUCHAYTIRILDI — eski shart ham qoldi (`haqiqiy_yiqilish`
   «asos mavzu» taklifida).

2. **`e2e::test_bosh_menyu_tort_tugma`**
   ESKI: `🚀 O'rganish · 📈 Rivojim · 📊 Tahlil · ⚙️ Menyu`.
   YANGI: `▶️ Davom etish · 📚 O'rganish · 📊 Natijalar · ⚙️ Menyu`.
   NEGA: PROMPT 6 mahsulot qarori. Kafolat o'sha: to'rtta tugma,
   oxirgisi «Menyu». (Bu sinov `prompt6-ux` worktree'ida ham
   yiqiladi — meros.)

3. **`e2e::test_qism_ochilganda_kor_bosqichi_chiqadi`**
   ESKI: «KO'RAMIZ» sarlavhasi albatta chiqsin.
   YANGI: ekran bo'sh emas va oldinga yo'l bor.
   NEGA: sarlavha 05.09.2026 dan beri faqat NAMUNA RASMI topilganda
   yuboriladi (fizikada 3130 usuldan 1438 tasida namuna yo'q — eski
   shart bot ko'rsata olmaydigan narsani va'da qilardi). Andoza
   bazada rasm yo'q, ya'ni eski shart HAR DOIM yiqilardi.

## 21. Yangi sinovlar

| Fayl | Soni | Nimani qo'riqlaydi |
|---|---|---|
| `test_rc_oquv_dvigatel.py` | 21 | kvota 20, poyga, urinish sikli, qulf |
| `test_rc_moderatsiya.py` | 11 | moderatsiya oqimi, audit, Excel qulfi, fan izolyatsiyasi |
| `test_rc_yordam.py` | 8 | 62-band qoidalari, «2/2 tuzog'i», dublikat, fan mutaxassisi |
| `test_rc_migratsiya.py` | 6 | idempotentlik, zaxira, rollback belgisi |
| `test_rc_mastery.py` | 5 | hisobli urinish shartlari |
| `test_rc_obuna_tarixi.py` | 5 | bekor qilish premiumni yopadi |
| `test_rc_video_slot.py` | 4 | misol videolari yopilmaydi |
| `test_rc_xavfsizlik.py` | 4 | huquq zanjiri |
| **Jami** | **64** | hammasi o'tadi |

Bundan tashqari P2/P5 sinovlari (`test_prompt2_*`, `test_p5_*`) —
o'tadi.

## 22. Migratsiyalar (68-band: kuzatiluvchanlik)

`migrations/oquv_dvigatel_2_20260918.py`:
* sukut — QURUQ YUGURISH; yozish uchun `--yoz` aniq talab qilinadi
* `--qaytar` rollback, `--zaxirasiz` faqat sinov uchun
* `_xavfsiz_yol` — `173.212`, `/root/`, `/opt/uzzehn`, `/srv/`
  yo'llarini RAD ETADI
* har yozishdan oldin `zaxira_ol`
* mazmun-xesh qorovuli (`app_settings` chiqarib tashlangan — u
  migratsiyaning O'Z daftari va ataylab o'zgaradi)
* `QULF_BELGI` surati bir marta yoziladi; rollbackda `ROLLBACK_BELGI`
* oxirida `pragma quick_check`

**Lokal tekshirildi (bo'sh sxemali nusxada):** ustunlar qo'shildi,
mavjud dars `moderatsiya=NULL, is_published=1` bo'lib EFIRDA qoldi,
`--qaytar` yangi jadval va indekslarni oldi.

`migrations/learning_intelligence_20260917.py --takror-bosqich`
lokal tekshirildi: `takror_bosqichi > 0` qatorlar bittaga surildi
(0 tegilmadi), ikkinchi yugurishda QAYTA surilmadi.

## 23. INIT ≠ MIGRATSIYA ≠ ROLLBACK

`bot/database.py`: `SXEMA_XATOLARI` ro'yxati, `UZZEHN_QATTIQ_SXEMA`
bayrog'i, `_sxema_xatosi()` (ilgari `logging.warning("Migration
skipped")` — xato JIM yo'qolardi, endi traceback bilan),
`_rollback_belgisini_tekshir` — rollback belgisi turgan bazada
`init_db` jadvalni O'ZBOSHIMCHALIK bilan tiklamaydi.

Yangi sxema DDL si ALOHIDA `try` bloklarida: bitta xato qolgan
hamma DDL ni tashlab ketmasin.

## 24. Commitlar (22 ta, hammasi LOKAL)

```
250f7c9 e2e sinovlari PROMPT 6 qoidalariga yangilandi, kirill tozalandi
7ec6a37 Sinov izolyatsiyasi: tezlik cheklovi va router qayta ulanishi
c65dcd5 expert_flow: ikkita aniqlanmagan nom tuzatildi
2b58560 Admin «3 kunlik e'tibor» — P5 diqqat dvigatelidan (72-band)
5417301 Sinovlar: ko'chirma kodlashi va mentor shartining yangi qoidasi
d155e3a Kontent moderatsiyasi oqimga ulandi: bayroq, navbat, /tasdiq
1e188c8 Migratsiya: lessons moderatsiya ustunlari va indeksi
5e2f0bb Admin 2.0: moderatsiya, audit izi, xom Excel qulfi
757ffa8 Yordam chaqirig'i: 3 hisobli past urinish, fan mutaxassisi
44bd963 Video almashtirish o'z slotida qoladi (64-band)
469f480 Admin 2.0: obuna tarixi, bekor qilish premiumni YOPADI
6828368 Mini App ham o'lchov urinishini ochadi, serverda yakunlaydi
20b9c26 E2E qulfi tuzatildi, eskirgan mahsulot qoidalari yangilandi
cf62c7e O'quv dvigateli 2.0 ko'chirmasi: zaxira, idempotentlik, qaytarish
e08ac55 PROMPT 6 UX birlashtirildi: menyu, Davom kartasi, Mini App 2.0
8b553da Oxirgi xodim roli bekor qilinsa huquq qolmaydi (59-band)
29ba2f6 Javob oqimlari kanonik nuqtaga ulandi (6 ta oqim)
26bb29a O'quv dvigateli 2.0 poydevori: urinish, kvota 20, ketma-ket qulf
92ebabf feat(integration): combine Prompt 5 with resource authorization
16f446e feat(integration): preserve Prompt 2 security foundation
7827598 PROMPT 6: bot UX tozalash va Mini App 2.0 dizayn tizimi
a746e7d docs: PROMPT 1 audit xaritasi
```

`git push` QILINMADI. Asl worktree'lar O'CHIRILMADI.

## 25. Yangi kanonik modullar

```
bot/services/oquv/urinish.py        242  o'lchov urinishi sikli
bot/services/oquv/kvota.py          261  atomik kunlik kvota
bot/services/oquv/javob_qabul.py    168  javob qabuli
bot/services/oquv/progressiya.py    168  ketma-ket qulf
bot/services/kontent/moderatsiya.py 167  kontent moderatsiyasi
bot/services/oquv/yordam.py         141  yordam chaqirig'i
bot/services/umumiy/audit.py        108  audit izi
bot/services/oquv/mastery.py         29  hisobli urinish qarori
bot/services/kontent/video_slot.py        video sloti
bot/services/umumiy/vaqt.py               Toshkent kuni
bot/handlers/admin/kontent_tasdiq.py      tasdiq navbati
```

## 26. Soxta kontent yaratilmadi (94-band)

Hech qanday soxta production kontenti yozilmadi. Sinovlarda faqat
xotiradagi SQLite, fikstura va mock ishlatildi (`tests/p5_yordam.py`
umumiy baza quruvchisi). Real savol banki, real video, real
o'quvchi ma'lumoti O'ZGARTIRILMADI.

## 27. Bayroqlar holati

| Bayroq | Holat | Izoh |
|---|---|---|
| `KONTENT_MODERATSIYA` | **false** | yangi, lokal; yoqilmagan |
| `SMART_REMINDERS_ENABLED` | tegilmadi | P5 dan |
| `ADMIN_ANALYTICS_V2_ENABLED` | tegilmadi | |
| `DEV_AUTH_BYPASS` | false | endi `MUHIT=dev` ham talab qilinadi |
| `MUHIT` | `production` (sukut) | buzuq sozlamada dev yo'llari YOPIQ |
| `UZZEHN_TEZLIK_CHEKLOVI` | 1 (yoqiq) | faqat e2e da o'chadi |
| `UZZEHN_QATTIQ_SXEMA` | o'chiq | yoqilsa sxema xatosi `RuntimeError` |

**Birorta production bayrog'i yoqilmadi.**

## 28. Ma'lum bo'shliqlar va cheklovlar (halol ro'yxat)

1. **Tarif katalogi ikki joyda**: `bot/handlers/sotuv/premium.py::PACKAGES`
   va bazadagi `Tariff` jadvali. 3-band ruhiga to'liq mos emas.
   RC paytida BIRLASHTIRILMADI — to'lov oqimiga tegish xavfi
   foydadan katta. Alohida ish sifatida qoldirildi.
2. **Moderatsiya UI minimal**: `/tasdiq` ro'yxat + ikki tugma.
   Video ko'rish, sahifalash, ommaviy tasdiq yo'q.
3. **Moderatsiya bayrog'i sinovdan o'tmagan holatda o'chiq**: yoqilsa
   jamoa oqimini o'zgartiradi, shuning uchun qaror odamga qoldirildi.
4. **Vizual QA (89-band) va nazariya QA (90-band) bajarilmadi**:
   ularga jonli bot va real kontent kerak — bu esa 0-band bilan
   taqiqlangan. Kod darajasida `node --check` va `compileall` toza.
5. **Telegram bot QA qo'lda o'tkazilmadi** — o'sha sabab. e2e
   andozasi (15 sinov) o'tadi.
6. `--takror-bosqich` faqat sun'iy nusxada tekshirildi.

## 29. Xavflar va ularni pasaytirish

| Xavf | Pasaytirish |
|---|---|
| Yangi `moderatsiya` ustuni kontentni yopib qo'yishi | NULL = TASDIQ; migratsiya bo'sh sxemada tekshirildi |
| Kvota poygasi (bot + Mini App) | shartli UPDATE + `rowcount`; 20 ta parallel urinish sinovi |
| Rollback dan keyin sxema jimgina tiklanishi | `ROLLBACK_BELGI` + `_rollback_belgisini_tekshir` |
| Audit yozuvi asosiy ishni yiqitishi | SAVEPOINT + `try/except` |
| Eski o'quvchilar qulfga tushishi | `app_settings` dagi muzlatilgan surat |
| Bayroq yoqilganda mutaxassis ishi to'xtashi | `/tasdiq` navbati tayyor, sukut o'chiq |

## 30. Keyingi qadamlar (RUXSAT KUTILMOQDA)

Quyidagilar TAYYOR, lekin ATAYLAB bajarilmadi:

1. Zaxira olish va `oquv_dvigatel_2_20260918.py --yoz` ni staging
   nusxasida yugurtirish.
2. Qolgan Admin 2.0 UI bezaklari (moderatsiya ro'yxatini sahifalash).
3. Tarif katalogini birlashtirish (28.1).
4. Jonli bot bilan vizual/nazariya QA (89–90-band).
5. `KONTENT_MODERATSIYA` ni yoqish — jamoa tayyorligidan KEYIN.
6. Deploy.

**Hech biri avtorizatsiyasiz boshlanmaydi.**

## 31. TO'XTASH (99-band)

Hisobot yakunlandi. Yangi sprint BOSHLANMADI. Deploy QILINMADI.
Production ga ulanilmadi. `push` qilinmadi. Production bayroqlari
yoqilmadi. Production migratsiyasi yugurtirilmadi. Real o'quvchiga,
ekspertga, adminga xabar yuborilmadi. Real arxiv videosi yuklanmadi.

**Aniq avtorizatsiya kutilmoqda.**
