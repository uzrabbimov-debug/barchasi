# Yopiq kanal → botda premium, va botda fan tanlash

Sana: 05.09.2026. Muallif talabi: «Yopiq kanalda kurs uchun to'lov
qilganlar uchun botga premium olish va botda fanni tanlab ishlatish
bo'yicha algoritm».

Bu hujjat IKKI algoritmni yozadi:

* **A** — yopiq kanalda pul to'lagan odam botda premium oladi;
* **B** — o'quvchi botda fanni tanlaydi va faqat o'zi to'lagan fanda
  ishlaydi.

---

## 0. Hozir kodda NIMA BOR (o'zgartirishsiz)

Algoritmni noldan o'ylash shart emas — asosiy g'ishtlar joyida.

| G'isht | Fayl | Nima qiladi |
|---|---|---|
| `users.premium_until` | `bot/database.py` | obuna muddati |
| `users.premium_subject_id` | `bot/database.py` | obuna QAYSI fanga (NULL = hamma fan) |
| `users.current_subject_id` | `bot/database.py` | o'quvchi hozir turgan fan |
| Obuna darvozasi | `bot/services/oquv/test_engine.py:premium_mi()` | muddat + fan mosligini tekshiradi |
| «Boshqa fanga» ogohi | `bot/services/umumiy/ui.py:boshqa_fan_ogohi()` | «obunangiz tarixga ochilgan» deydi |
| Fanni bir marta so'rash | `bot/handlers/oquv/fan_tanlash.py` | middleware, har bir yangi o'quvchiga |
| Fan menyusi / almashtirish | `bot/handlers/umumiy/common.py` (`setsubj:`, `open_subject_menu`) | fanni almashtiradi |
| Qo'lda premium berish | `bot/handlers/admin/admin_grant.py` | paket bo'yicha ochadi, uzaytiradi |
| Qo'lda kurs berish | `bot/handlers/admin/course_admin.py` (`/kurs`) | 12 oy, video ochiladi |
| Kanal a'zoligini tekshirish | `bot/services/sotuv/channel_check.py` | `is_user_in_channel()` |
| Yopiq kanalga taklif | `bot/handlers/sotuv/premium.py:275` | premium ochilgach 1 martalik invite |

**Yo'nalish hozir TESKARI.** Kod «botda to'ladi → yopiq kanalga
taklif» yo'lini biladi. Talab qilinayotgani esa «yopiq kanalda to'ladi
→ botda premium». Bu yo'nalish hozir faqat QO'LDA bor: admin
`/kurs <tg_id>` yozadi. Ya'ni admin har bir o'quvchining Telegram
raqamini qo'lda topishi kerak — 300 kishida bu ishlamaydi.

Yana bitta bo'shliq: `premium_mi()` fanni tekshiradi, lekin
**kanal bilan fan bog'lanmagan**. Hozir obuna «adminning joriy fani»ga
ochiladi (`admin_grant.py`, `course_admin.py`, `premium.py` — uchalasi
ham `current_subject_id` ni oladi). Admin fizika kanalidagi odamga
tarixda turib ruxsat bersa — noto'g'ri fan ochiladi va buni hech kim
sezmaydi.

---

## A. Yopiq kanalda to'lagan → botda premium

### A0. Asos: kanal = fan = muddat

Bitta jadval (yoki config) qo'shiladi. Har bir yopiq kanal BITTA
fanning kursi:

```
kurs_kanallari
  kanal_id      TEXT   -100... (yagona)
  subject_id    INT    shu kanal qaysi fanga
  oy            INT    a'zolikka beriladigan muddat (masalan 12)
  faol          BOOL
```

NEGA jadval, config emas: kanal qo'shilganda deploy qilib bo'lmaydi,
admin botdan qo'shishi kerak.

### A1. Asosiy yo'l — a'zolikdan avtomatik (tavsiya)

Pulni kanal egasi oladi, odamni kanalga qo'shadi. Ya'ni **kanalda
a'zolikning o'zi to'lov dalili**. Botga hech narsa yozish shart emas.

```
1. Bot yopiq kanalda ADMIN qilib qo'yiladi.
   (Bo'lmasa Telegram chat_member yangiliklarini bermaydi.)

2. Bot ChatMemberUpdated ni tinglaydi:
      dp.chat_member / dp.my_chat_member
   allowed_updates ga "chat_member" QO'SHILADI — aks holda
   aiogram bu yangilikni umuman so'ramaydi.

3. Yangilik keldi:
      kanal = update.chat.id
      k = kurs_kanallari[kanal]      # yo'q bo'lsa — e'tibor berilmaydi
      odam = update.new_chat_member.user.id
      holat = update.new_chat_member.status

4. holat ∈ {member, administrator, creator, restricted}  → QO'SHILDI:
      premium_ber(odam, fan=k.subject_id, oy=k.oy, sabab="kanal")

5. holat ∈ {left, kicked}  → CHIQDI:
      premium DARHOL o'chirilmaydi (A5 ga qarang).
```

`premium_ber` — `admin_grant.py:_premium_ochish()` bilan bir xil
qoidada bo'lishi kerak, ya'ni **yangi funksiya yozilmaydi, o'sha
qayta ishlatiladi**:

```
premium_ber(tg_id, fan, oy):
    hozir = utcnow()
    boshlanish = premium_until if premium_until > hozir else hozir
    premium_until = boshlanish + 30*oy kun          # ustiga qo'shiladi
    if uzaytirish emas:                              # birinchi marta
        premium_subject_id = fan                     # KANAL fani
    if role == "free": role = "premium"
    Payment(status="verified", payment_method="kanal", ...)  # hisobot
```

Ikki nuqta muhim:

* **fan kanaldan olinadi, adminning joriy fanidan emas.** Hozirgi uch
  joydagi eng katta xato shu.
* **uzaytirishda fan o'zgarmaydi** — o'quvchi to'lagan fani qo'ldan
  ketmasin (bu qoida kodda allaqachon bor, saqlanadi).

### A2. Odam hali botga /start yozmagan bo'lsa

Bu eng ko'p uchraydigan holat: odam avval kanalga qo'shiladi, botni
keyin ochadi. `users` da qatori yo'q, `course_admin.py` esa hozir
shunda «ID topilmadi» deb rad etadi.

```
kutilayotgan_ruxsat
  tg_user_id  INT
  subject_id  INT
  oy          INT
  sabab       TEXT
  yaratilgan  DATETIME
  ishlatilgan DATETIME NULL
```

* a'zo bo'ldi, lekin `users` da yo'q → shu jadvalga yoziladi;
* `/start` da (`bot/handlers/umumiy/common.py`, foydalanuvchi yaratilgandan
  keyin) ishlatilmagan yozuv qidiriladi va shu yerda premium ochiladi;
* o'quvchiga darhol xabar: «Kursga qabul qilindingiz, fan: fizika».

Muddat **kanalga qo'shilgan kundan emas, `/start` kunidan** boshlanadi
— odam botni bir oy ochmasa, oyi yonib ketmasin.

### A3. Zaxira yo'l — «Men to'ladim» tugmasi

Agar `chat_member` ishlamasa (bot adminlikdan olindi, eski kanal),
o'quvchi o'zi so'raydi:

```
o'quvchi: /kurs_oldim   (yoki «🎓 Kursim bor» tugmasi)
  → bot har bir faol kurs kanali uchun
       is_user_in_channel(bot, kanal, tg_id)
  → topilsa: premium_ber(fan=o'sha kanalning fani)
  → topilmasa: «Kanalda topilmadingiz. Adminga yozing: @…»
```

`is_user_in_channel()` allaqachon yozilgan va `promocode_user.py` da
ishlatilyapti — qayta yozilmaydi.

Bu yo'l A1 bilan **bir xil natija** beradi, shuning uchun ikkalasi ham
yoqilgan bo'lishi zarar qilmaydi: `premium_ber` idempotent bo'lsa
(A4), ikki marta ishlashi ikki marta muddat qo'shmaydi.

### A4. Idempotentlik (ikki marta bermaslik)

Odam kanaldan chiqib qayta kirsa yoki A1 va A3 birga ishlasa, muddat
ikki marta qo'shilib ketmasligi kerak.

```
Payment jadvalida shu (user_id, package_code="kanal_<kanal_id>")
oxirgi yozuvi 24 soat ichida bo'lsa — YANGI muddat qo'shilmaydi,
faqat log yoziladi.
```

Qo'shimcha himoya `_premium_ochish()` da allaqachon bor: `UPDATE ...
WHERE premium_until = <o'qilgan qiymat>` — ikki admin bir vaqtda
bersa, biri rad etiladi. Kanal yo'li ham shu shartni ishlatadi.

### A5. Kanaldan chiqarilganda

Pul qaytmaydi, shuning uchun premium **darhol o'chirilmaydi**. Aks
holda kanalni tozalash paytida to'lagan odamlar ham yopilib qoladi.

```
chiqdi → premium_until O'ZGARMAYDI
       → adminga xabar: «X kanaldan chiqdi, obunasi <sana> gacha»
       → admin xohlasa /kurs_off bilan yopadi (allaqachon bor)
```

### A6. Admin buyruqlari (yangi)

```
/kanal_qosh <kanal_id> <fan_id> [oy]   — kanalni fanga bog'lash
/kanal_royxat                          — bog'langan kanallar
/kanal_ochir <kanal_id>                — bog'lashni to'xtatish
/kanal_sinov <kanal_id>                — bot admin ekanini tekshirish
```

`/kanal_sinov` shart: eng ko'p uchraydigan nosozlik — bot kanalda
admin emas, va bu **jimgina** ishlamaydi (hech qanday xato
ko'rinmaydi, shunchaki hech kim premium olmaydi).

### A7. Qaytarish yo'li

`migrations/obunani_fanga_bogla.py` dagi qoida bu yerda ham amal
qiladi: har bir avtomatik ruxsatdan oldingi holat (`premium_until`,
`premium_subject_id`, `role`) `Payment` yozuviga yoziladi. To'lagan
odamning ruxsatini xato bilan toraytirish qimmatga tushadi.

---

## B. Botda fanni tanlab ishlatish

### B1. Birinchi kirish — fan majburiy so'raladi

Bu allaqachon ishlaydi (`bot/handlers/oquv/fan_tanlash.py`):

```
har qanday Update
  → xodimmi?           → ha: o'tkaziladi
  → current_subject_id bormi?  → ha: o'tkaziladi
  → ruxsat etilgan callback/buyruqmi?
       ("setsubj:", "subjsoon:", "open_subject_menu",
        "course:info", "enter_promocode", /start, /bekor, /subject)
       → ha: o'tkaziladi (aks holda fan tanlash tugmasi o'zi bloklanardi)
  → aks holda: fan tanlash menyusi ko'rsatiladi, ish TO'XTAYDI
```

### B2. Fanni almashtirish

```
«🔄 Fan» → open_subject_menu → fanlar ro'yxati (joriy fan belgilangan)
        → setsubj:<id> → current_subject_id = id
```

**Almashtirish premiumni ko'chirmaydi.** `premium_subject_id`
o'zgarmaydi. Ya'ni fizikaga to'lagan odam tarixga o'tsa — tarixda
bepul rejimda qoladi. Bu ataylab shunday: bitta to'lov bitta fan.

### B3. Darvoza — har bir yopiq bo'limda

```
premium_mi(user, subject_id=None):
    xodim?                        → HA
    premium_until o'tganmi?       → YO'Q
    premium_subject_id bo'shmi?   → HA (eski/to'liq obuna)
    subject_id berilgan?          → o'sha bilan solishtiriladi
    berilmagan?                   → current_subject_id bilan
    teng bo'lsa → HA, aks holda → YO'Q
```

`subject_id` ni **aniq uzatish** kerak bo'lgan joylar: mock, maxsus
test, promokod testi — ular o'z faniga ega. Uzatilmasa o'quvchi fanni
almashtirib yopiq mockni ocha oladi.

### B4. Rad etilganda nima ko'rinadi

```
premium_taklifi(nima, fan)          — qulf matni, fan tilida
  + boshqa_fan_ogohi(session, user) — «Obunangiz FIZIKA faniga
                                      ochilgan. O'sha fanga qaytish
                                      uchun «🔄 Fan» tugmasini bosing»
  + premium_tugmalari()             — admin bilan aloqa
```

Uchinchi qator eng muhimi: bu bo'lmasa odam «men to'ladim-ku, nega
yopiq» deb adminga yozadi. Ikkalasi ham kodda bor.

### B5. To'liq oqim (o'quvchi ko'zi bilan)

```
1. Kanalda kursga pul to'ladi        (bot tashqarisida)
2. Kanalga qo'shiladi                → A1 ishlaydi
3. Botga /start                      → A2: kutilayotgan ruxsat ochiladi
4. Fan so'raladi                     → B1
      ↳ kanal fani AVVAL tanlangan bo'lib turadi:
        current_subject_id = premium_subject_id
        (o'quvchi noto'g'ri fanni tanlab qulfga urilmasin)
5. Test / video / nazariya           → B3 darvozasidan o'tadi
6. Boshqa fanga o'tsa                → B2, bepul rejim, B4 ogohi
```

4-qadamdagi «avval tanlangan» — hozir yo'q, qo'shilishi kerak: A2 da
premium ochilganda `current_subject_id` ham `premium_subject_id` ga
tenglashtiriladi.

---

## C. Nima yozilishi kerak (ish ro'yxati)

| # | Ish | Fayl |
|---|---|---|
| 1 | `kurs_kanallari` va `kutilayotgan_ruxsat` jadvallari | `bot/database.py` + `migrations/kurs_kanali.py` |
| 2 | `premium_ber()` — yagona ruxsat berish funksiyasi | `bot/services/ruxsat.py` (yangi) |
| 3 | `admin_grant`, `course_admin`, `premium` ni shu funksiyaga o'tkazish | mavjud 3 fayl |
| 4 | `chat_member` tinglovchi + `allowed_updates` | `bot/handlers/kurs_kanali.py`, `bot/main.py` |
| 5 | `/start` da kutilayotgan ruxsatni ochish | `bot/handlers/umumiy/common.py` |
| 6 | `/kurs_oldim` zaxira yo'li | `bot/handlers/kurs_kanali.py` |
| 7 | `/kanal_qosh`, `/kanal_royxat`, `/kanal_ochir`, `/kanal_sinov` | `bot/handlers/kurs_kanali_admin.py` |
| 8 | Premium ochilganda `current_subject_id` ni fanga tenglash | 2-ishning ichida |
| 9 | Testlar: ikki marta bermaslik, /start ga qadar, chiqib ketish | `tests/test_kurs_kanali.py` |

Eng katta xavf 3-ishda: uch joyda fan hozir **adminning joriy fanidan**
olinadi. Bitta funksiyaga yig'ilmasa, kanal yo'li to'g'ri, qo'l yo'li
noto'g'ri fan ochib turaveradi.
