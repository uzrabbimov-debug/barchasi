# Xavfsizlik poydevori — rol, fan va holat izolyatsiyasi (17.09.2026)

Bu hujjat PROMPT 2 doirasida qo'yilgan poydevorni tasvirlaydi: kim nima
qila oladi, premium qanday tekshiriladi, qaysi teshiklar yopildi va
nimalar ataylab keyingi bosqichga qoldirildi.

Branch: `prompt2/core-foundation` (asos `ad83e1f`). **Productionga
chiqarilmagan.** Migratsiya yo'q — sxema o'zgarmagan.

---

## 1. Kanonik qaror zanjiri

```
ma'lumot                 qaror                          savol
──────────────────────────────────────────────────────────────────────
.env ADMIN_IDS      ┐
staff_roles         ├─►  huquq.hal_qil()  ──►  Huquq  ──►  vakolat.can(...)
staff_subject_perm  │         (toza funksiya)                 ▲
users.role          ┘                                         │
                                                    handler faqat shuni so'raydi
```

* `bot/services/sotuv/huquq.py` — ma'lumotni yig'adi (`yukla`) va qaror
  chiqaradi (`hal_qil`, bazaga tegmaydi, sinovda to'liq qamrab olingan).
* `bot/services/sotuv/vakolat.py` — semantik qatlam: `can_manage_video`,
  `can_manage_sales`, `can_view_student_analytics`, `can_export`,
  `can_manage_staff`, `can_broadcast`, `is_global_admin`, `subjects_for`.
* `bot/services/sotuv/rollar.py` — eski nomlar (`admin_mi`, `jamoa_mi`,
  `faol_fan` …) saqlangan, lekin ular endi kanonik qarorni qaytaradi.
  Kesh yuklanmagan joyda (fon vazifalar) eski satr semantikasi qoladi.
* Yuklash nuqtalari: bot — `UserMiddleware` (har yangilanishda),
  Mini App — `webapp.deps.get_db_user` / `require_admin`. Ikkovi ham
  `bot.middlewares.huquqni_yukla` ni chaqiradi.

### Yagona manba qoidasi

| Holat | Qaror manbasi |
|---|---|
| `tg_id` `.env ADMIN_IDS` da | bosh admin (qulfdan chiqish yo'li) |
| odamda FAOL `staff_roles` qatori bor | faqat `staff_*` jadvallari; `users.role` e'tiborsiz |
| faol qator yo'q | `users.role` adapteri (`admin` → barcha fanli fan admini; `video`/`mutaxassis` → biriktirilgan fan bilan) |

Eski oqimlar (`/rol`, admin menyusidagi rol berish, `/mutaxassis`)
`users.role` ga yozgach `huquq.eski_rol_yozildi()` ni chaqiradi: odamning
`staff_roles` qatorlari nofaol qilinadi. Shunday qilib bosh adminning
oxirgi qarori yagona manba bo'ladi va ikki tizim ruxsatni qo'shib
yubormaydi.

Tuzatilgan xatolar: nofaol rol huquq bermaydi (ilgari faol rol umuman
bo'lmasa HAMMA huquq qatori qo'llanardi — rolni o'chirish huquqni
olmasdi); bazadagi `bosh_admin` satri bosh adminlik bermaydi;
`amenu:rol:<qiymat>` faqat ro'yxatdagi rollarni qabul qiladi; rol berish
— faqat bosh admin.

## 2. Ruxsat matritsasi

| Rol | Fan doirasi | Ochiq | Yopiq |
|---|---|---|---|
| STUDENT | — | o'z ma'lumoti, bepul kontent | barcha xodim ekranlari |
| HEAD_ADMIN (`super_admin` / `.env`) | global | hammasi + rol berish + broadcast | — |
| SUBJECT_ADMIN (barcha fanli) | global | kontent, video, sotuv, tahlil, eksport, global panellar | rol berish, broadcast |
| SUBJECT_ADMIN (bitta fanli) | o'z fani | o'z fani kontenti, sotuvi, tahlili | boshqa fan, fanga bog'lanmagan global panellar |
| EXPERT | o'z fan(lar)i | o'quvchi tahlili, test nazorati, (bayroq bo'lsa) kontent, eksport | video, sotuv, boshqa fan |
| VIDEO_ADMIN | o'z fan(lar)i | faqat video/kontent joylash | sotuv, obuna, tahlil, boshqa fan |
| SALES_ADMIN | o'z fan(lar)i | sotuv, obuna berish, sotuv eksporti | kontent, video, global tahlil, boshqa fan |

Rol o'z chegarasidan chiqa olmaydi: bazadagi qatorda ortiqcha bayroq
yoqilgan bo'lsa ham `huquq.ROL_BAYROQ_CHEGARASI` uni kesib tashlaydi.

**Qaror 17.09.2026:** bitta fanga biriktirilgan fan admini fanga
bog'lanmagan global handlerlarga (broadcast, bulk import, mock admin,
test brauzeri, to'lov tasdig'i) KIRMAYDI — bu handlerlar fan so'ramaydi,
ya'ni ular orqali boshqa fanga tegib ketilardi.

## 3. Ikki qatlamli himoya (router + resurs)

1. `middlewares.XodimQoriqchisi` — xodim routerlarida (`bot/handlers/admin`,
   `ekspert`, `mock_admin`, `sotuv*`, `test_browser`, `test_tekshir`,
   `manual_test`, `mavzu_tahrir`, `promocode_admin`) handler chaqirilishidan
   oldin `vakolat.is_staff` so'raladi. Xodim bo'lmasa `SkipHandler`: hodisa
   keyingi routerlarga o'tadi, ya'ni o'quvchining forward xabari yoki
   `/cancel` yutilmaydi. Ro'yxat `bot/main.py::_xodim_routerlari`.
2. `middlewares.ResursFaniQoriqchisi` — callback yoki FSM ichidagi resurs
   id sidan FAN bazadan topiladi (`bot/services/sotuv/resurs_fani.py`) va
   vakolat shu fan bilan tekshiriladi. Jadval `bot/main.py::
   _resurs_fani_qoriqchilari` da: `ef:*` (video), `avid:*` (video),
   `tt:ok|tt:xato` (test nazorati), `mp:kor|mp:sabab|mp:v` (test nazorati).

Callbackdagi `subject_id` ga hech qayerda ishonilmaydi.

## 4. Premium — resursning fanida

`bot/services/sotuv/premium_huquqi.has_premium_access(user, subject_id)`
yagona javob beradi:

* manba — `users.premium_until` + `premium_subject_id` (NULL = hamma fan);
* ikkinchi fan obunasi `user_subject_subscriptions` dan qo'shiladi, lekin
  FAQAT `premium_until` faol bo'lsa: admin premiumni olib qo'yganda
  (`adv:revoke_prem`) jadval qatori kirishni qaytarmaydi;
* `subject_id=None` (resurs topilmadi) — RAD.

Botda `journey._premium_fanda(session, user, tur, id)`, Mini App'da
`journey_api._premium_shart(session, auth, tur, id)`. Yopilgan yo'llar:
`jrn:nbet`, `jrn:nqbet`, `jrn:qvideo` (gate umuman yo'q edi), qism
oqimidagi video/nazariya (bepul o'quvchi 5 xato javobdan keyin avtomatik
olardi), `jrn:nazariya|npdf|nqism|lesson|video|yechim` (tanlangan fanni
tekshirardi), `mk:pdf`, `/api/j/*`, `/api/mock/open`, `/api/explain`,
savol tanlashdagi `is_premium_only` filtri.

## 5. Javob kaliti (learning integrity)

`webapp/savol_bileti.py` — server savol berganda imzolangan bilet
qo'shadi (`<test_id>.<vaqt>.<tur>.<HMAC>`), javob endpointi esa faqat shu
biletni qabul qiladi va bir marta:

| Endpoint | Ilgari | Endi |
|---|---|---|
| `POST /api/test/answer` | istalgan `test_id` → to'g'ri javob + izoh | bilet shart, qayta javob 409 |
| `POST /api/j/javob`, `/bilmadim` | xuddi shunday + XP yig'ish | bilet shart |
| `GET /api/j/yechim/{id}` | istalgan savol yechimi | savol fanida premium + bilet |
| `POST /api/mock/submit` | istalgan ro'yxat baholanardi | faqat `/start` bergan savollar, 10 ta, takrorsiz |
| `GET /api/mock/result/{id}` | tugamagan urinish baholanardi (kalitni terib olish) | 409 |
| bot: `ans:`, `jans:`, `jbirga:`, `mans:`, `plans:`, `mock_ans:` | eski/qo'lda yasalgan tugma qabul qilinardi | faqat joriy savol/karta |

## 6. Holat izolyatsiyasi va MemoryStorage

FSM hamon `MemoryStorage` (`bot/main.py`) — bu sprintda Redisga
ko'chirilmadi. **Bot qayta ishga tushsa yo'qoladigan o'quv holati:**

| Oqim | Yo'qoladi | Bazada qoladi |
|---|---|---|
| Mavzu/qism testi (`JourneyFlow`) | to'plam tarkibi, indeks, sessiya foizi, 80% hisobi, sessiya XP | har javob `test_attempts`, `user_topic_progress` |
| Daraja testi (`PlacementFlow`) | butun natija (yakunda yoziladi) | `test_attempts` |
| `/test` (`TestFlow`) | sessiya hisobi, combo | `test_attempts` |
| Eski mock (`MockTestState`) | **butun javoblar ro'yxati** | yakungacha hech narsa |
| Premium mock (`MockFlow`) | faqat `attempt_id` (urinish bazada, `mk:start` bilan davom etadi) | `mock_attempts`, `mock_answers` |
| Xato daftari, AI suhbati, admin/video qoralamalari | navbat, kontekst, qoralama | — |

Tavsiya (keyingi bosqich): eski mock oqimini premium mock kabi
`mock_attempts` ustiga ko'chirish yoki `JourneyFlow` sessiyasi uchun
kichik `study_sessions` yozuvi — Redis shart emas, mavjud sxema yetadi.

Fan almashtirilganda (`setsubj:`) shu odamning faol test holati yopiladi;
boshqa foydalanuvchilarga ta'sir qilmaydi. Nofaol fan oddiy o'quvchiga
ochilmaydi.

## 7. Pedagogik qoidalar tikuvi

`bot/services/oquv/fan_qoidasi.py` — `FanQoidasi` (o'zlashtirish foizi,
progressiya qulfi, kunlik maqsad, to'plam hajmi, savol tanlash, takror,
dars tartibi, diagnostika, namuna bosqichi) va fan kodi bo'yicha
`FARQLAR`. **Qiymatlar bugungi kodning o'zidan olinadi va o'zgartirilmagan.**
Yangi mahsulot qoidalari (tarixda erkin navigatsiya, kunlik 100 savol,
bepul 20 savol) shu jadvalda yoqiladi — handlerlarga `if subject == ...`
tarqatilmasin. `tests/test_prompt2_fan_qoidasi.py` yangi qoida
tasodifan yoqilib ketishini ushlaydi.

## 8. Qolgan xavflar

| Daraja | Xavf |
|---|---|
| HIGH | `DEV_AUTH_BYPASS=true` bo'lsa Mini App imzosiz so'rovni birinchi adminga tenglashtiradi (sukut `false`, productionda tekshirilishi shart) |
| HIGH | eski mock javoblari faqat RAMda (restartda yo'qoladi) |
| MEDIUM | `promo_ans:` — o'z urinishi ichida ikki marta bosish indeksni sakratadi (begona ma'lumot ochilmaydi) |
| MEDIUM | bir vaqtda kelgan ikki javob so'rovi bir biletni ikki marta ishlatishi mumkin (poyga; `test_attempts` ga ikki yozuv) |
| MEDIUM | `/api/savol-rasm/{id}` va illyustratsiya rasmlari autentifikatsiyasiz (faqat nashr qilingan savollar) |
| MEDIUM | `X-Uzzehn-Belgi` belgisi o'zini cheksiz yangilaydi (`/api/j/belgi`) |
| LOW | rol olib qo'yilganda Telegram komanda menyusi keyingi startgacha qoladi |
| LOW | fon vazifalari (`notifier`, `premium_eslatma`) huquqni yuklamaydi — eski `users.role` semantikasi |
| LOW | `jrn:xato:<test_id>` — o'quvchi istalgan savol haqida adminlarga shikoyat yuborishi mumkin (spam) |
