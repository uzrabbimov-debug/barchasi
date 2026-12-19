# Matematika auditi — 2026-09-06

Qamrov: **1-fan (Matematika)**. 3-fan («Matematika — darslik kursi»)
faol emas va savoli yo'q, shuning uchun tashqarida qoldirildi.

Tekshirilgan uch qatlam: **baza** (19 040 nashrdagi savol), **bot**
(12 rol bo'yicha supurgi), **mini app** (API + front-end).

Vositalar: `tools/supurgi/supurgi.py`, `tools/supurgi/audit_buttons.py`,
`scripts/matematika_audit.py` (shu audit uchun yozildi), `tests/e2e`.

---

## 0. Qisqacha xulosa

Savol bazasi **to'q va sog'lom**: 97 mavzuning hammasida savol bor,
yechimi bo'sh savol yo'q, javob kaliti hamma joyda joyida. Botda
o'lik tugma yo'q, huquq teshigi yo'q, yiqilish yo'q.

Muammo boshqa joyda: **o'rgatuvchi qatlam bo'sh** (230 qismning
birortasida ham nazariya matni yo'q, 97 mavzudan faqat 1 tasida
video), va shu bo'shliq **bepul o'quvchi uchun o'quv oqimini butunlay
to'sib qo'ygan**. Mini app esa bot imkoniyatlarining taxminan
yarmini beradi.

Ustuvorlik: **1-band ertaga tuzatilishi kerak** — hozir bepul
o'quvchi matematikada bironta ham test ishlay olmaydi.

---

## 1. 🔴 Bepul o'quvchi matematikada test ishlay olmaydi

**Eng og'ir nuqson.** Yangi o'quvchi «🚀 O'rganish» bosgach shu
ekranga tushadi va u yerdan **hech qayoqqa yura olmaydi**:

```
📘 Natural sonlar
ℹ️ Bu mavzuga video hali biriktirilmagan.
Holat: 🔄 Davom etmoqda
Avval nazariyani oching — keyin test ochiladi.

[🎓 Milliy Sertifikat kursi]  [⬅️ Mavzular]
```

Nazariya tugmasi ham, test tugmasi ham yo'q.

**Sabab** — `bot/handlers/oquv/journey.py` dagi ikki shart bir-birini
qulflaydi:

| Qator | Shart | Natija |
|---|---|---|
| `korsatiladi = premium and (has_video or npdf_bor)` | bepulda **False** | |
| `tanishdi = korsatiladi or prog.nazariya_korildi …` | **False** | |
| `journey_video_kb(..., savol_bor=savol_bor and tanishdi)` | test tugmasi **yashiriladi** | |
| `if not has_video and premium:` → nazariya tugmasi | bepulda **qo'shilmaydi** | |

Ya'ni «avval material, keyin test» qoidasi (06.09.2026 talabi)
to'g'ri, lekin **materialga eltadigan tugma bepul o'quvchida yo'q**.
Matematikada video ham yo'q, shuning uchun qulf hech qachon
ochilmaydi.

Buni `tests/e2e` allaqachon ushlab turibdi — uchta sinov qizil:
`test_javobdan_keyin_yol_bor`, `test_sessiya_bitta_savolda_tugamaydi`,
`test_sessiya_oxirida_yakun_ekrani`. Hammasining xabari bir xil:
«Test» tugmasi topilmadi.

**Yechim yo'llari** (bittasini tanlash kerak):
1. Materiali umuman yo'q mavzuda qulfni ochib qo'yish — «tanishish»
   talab qilinmaydi, chunki tanishadigan narsa yo'q.
2. Nazariya tugmasini bepulga ham ko'rsatish (mazmuni premiumda
   ochiladi) — shunda qulfning kaliti ko'rinadi.
3. Nazariya matnlarini yozib chiqish (4-bandga qarang) — asosiy
   yechim, lekin uzoq.

Eng to'g'risi: **1 + 3**. 1-yo'l bugun oqimni ochadi, 3-yo'l esa
mahsulotni to'ldiradi.

---

## 2. 🟡 Bot: boshi berk ekranlar

Supurgi 12 rol bo'yicha 1 218 qadam bosdi:

```
Xato: 0 · jim qolgan qadam: 0 · huquq teshigi: 0
```

Ya'ni **o'lik tugma yo'q, yiqilish yo'q, admin tugmasi begonaga
ochilmaydi**. `tools/supurgi/audit_buttons.py` ham tasdiqlaydi: 443 callback
tugmadan faqat bittasi handlersiz (`avid:noop` — u ataylab shunday).

Lekin **chiqish tugmasi yo'q ekranlar bor** (o'quvchida 7, premiumda 8):

| Ekran | Nima bo'ladi |
|---|---|
| 🎟 Promokod kiritish | matn kutiladi, «❌ Bekor qilish» yo'q |
| 🔑 Test kodini yozish | xuddi shunday |
| ℹ️ Yordam / `/help` | umuman tugma yo'q |
| 🇬🇧 Ingliz tili — tayyorlanmoqda | orqaga qaytish yo'q |
| Daraja testini o'tkazib yuborish | tugmasiz javob |
| 📖 Nazariya ochilmoqda (`jrn:npdf:*`) | PDF yuborilgandan keyin tugma qolmaydi |

Bu — siz aytgan «orqaga / bekor qilish yo'q» nuqsoni. Tuzatish
arzon: har bir matn kutuvchi ekranga bitta «❌ Bekor qilish»,
axborot ekranlariga «⬅️ Orqaga» qo'shish.

---

## 3. 🟡 Savol sifati: 19 040 savoldan 453 tasida belgi

`scripts/matematika_audit.py` savolni **bot ekranda chizadigan
shaklda** tekshiradi (`to_unicode_inline` dan keyin), ya'ni «bazada
to'g'ri, ekranda xom» holati ham ko'rinadi.

| Nuqson | Soni | Ulush |
|---|---:|---:|
| Chizmaga murojaat qiladi, chizma yo'q | 321 | 1,7 % |
| Savol matnida xom LaTeX | 89 | 0,5 % |
| Yechimda xom LaTeX | 35 | 0,2 % |
| Variantda xom LaTeX | 4 | 0,02 % |
| Savol matni juda qisqa | 4 | 0,02 % |
| Savol matni uzilib qolgan | 2 | 0,01 % |
| **Toza** | **18 585** | **97,6 %** |

Nol chiqqanlar (ya'ni muammo yo'q): yechimi bo'sh savol, 4 tadan kam
variant, takroriy variant, bo'sh variant, javob kaliti yo'q savol.

### 3a. Chizmasiz savol — 321 ta

O'quvchi «Quyidagi **rasmda** AB∥DE bo'lsa, x burchakni toping»
degan savolni rasmsiz oladi. Yechib bo'lmaydi.

Ko'pchiligi Planimetriya va Matematik analiz mavzularida.

> Eslatma: `tools/qbank/bank_to_bot.py` bunday savolni **boshqa fanlarda
> to'sadi**, matematikada esa ATAYLAB to'smaydi — 2026-08-22 dagi
> qaroringiz: «matematika korpusi muzlatilgan, chizmali savollar
> botda qoladi». Ya'ni bu 321 ta savolni chiqarish yoki qoldirish —
> **sizning qaroringiz**, texnik cheklov emas.

Uch yo'l: (a) nashrdan chiqarish, (b) chizmasini yasab qo'shish,
(c) hozirgicha qoldirish.

### 3b. Xom LaTeX — 128 ta (savol + yechim + variant)

Ko'pi bir xil ildizdan: `\lfloor x \rfloor` (butun qism) va
`\{x\}` (kasr qism) belgilari aylantirilmagan, ekranda `\\x\\`
bo'lib chiqadi. Yana `\mathbb{N}` → `mathbbN`.

Bu **bir marta tuzatiladigan** ish: `latex_render` ga shu bir necha
makrosni qo'shish 128 savolning deyarli hammasini yopadi.

---

## 4. 🔴 O'rgatuvchi qatlam bo'sh

| Nima | Holat |
|---|---|
| Nazariya yozilgan qism-mavzu | **0 / 230** |
| Videosi bor mavzu | **1 / 97** |
| Savoli yo'q usul turi | **557 / 2 368** (23 %) |
| Usul turiga biriktirilmagan savol | 476 |
| O'qituvchi ko'zi bilan tekshirilgan savol | **0 / 19 040** |

Siz tanlagan yo'l: **nazariya — kitobdan, video keyin**. Tarixda
xuddi shunday qilingan (`migrations/tarix_nazariya_darslikdan.py`),
ya'ni quvur tayyor va matematikaga moslash mumkin.

557 ta bo'sh usul turi shuni bildiradi: qism-mavzu ichida «har
usuldan 2 ta savol» rejasi to'liq bajarilmaydi — o'quvchi ba'zi
usullarni umuman ko'rmaydi.

---

## 5. 🟡 Mini app bot imkoniyatlarining yarmini beradi

Siz mini appni **asosiy** qilishni tanladingiz. Hozirgi farq:

| Imkoniyat | Bot | Mini app |
|---|:--:|:--:|
| Mavzu bo'yicha o'lchov testi | ✅ | ✅ |
| Qism-mavzu sessiyasi | ✅ | ✅ |
| Ishlangan namuna | ✅ | ✅ |
| Nazariya ekrani | ✅ | ✅ (ma'lumot yo'q — 4-band) |
| Yechim ko'rish | ✅ | ✅ |
| Mock test | ✅ | ✅ |
| Reyting, profil, zaif mavzular | ✅ | ✅ |
| Ustoz suhbati | ✅ | ✅ |
| **Ochiq (yozma javobli) savol** | ✅ | ❌ |
| **Xato daftari** | ✅ | ❌ |
| **Takrorlash jadvali** | ✅ | ❌ |
| **O'quvchiga tahlil ekrani** | ✅ | ❌ (mavjudi mutaxassisga) |
| Promokod, premium xarid | ✅ | ❌ |
| Daraja aniqlash (placement) | ✅ | ❌ |

Ochiq savol bo'yicha: 05.09.2026 da botga qo'shildi, matematikada
**440 ta** ochiq savol ishlaydi. Mini app javobni faqat variant
tugmasi bilan oladi, shuning uchun ular u yerda **ataylab
yashirilgan** (`webapp/journey_api.py:_variantli`) — aks holda
javob berib bo'lmaydigan karta chiqardi. Siz «mini appga ham
qo'shilsin» dedingiz: kerak bo'lgani — javob yozish maydoni va
`ochiq_javob_togrimi` ni chaqiruvchi endpoint.

`/api/tahlil/*` endpointlari **mutaxassis huquqini** talab qiladi
(`require_mutaxassis`), ya'ni o'quvchi uchun tahlil ekrani yo'q.

---

## 6. Bepul tarif chegarasi

| Sozlama | Qiymat |
|---|---|
| Kunlik bepul savol | 10 |
| Bepul sessiya hajmi | 5 |
| Premium-only savol | 0 (matematikada yo'q) |

Ya'ni bepul o'quvchi kuniga 10 savol ishlashi kerak edi — **1-band
tufayli hozir 0 ta ishlaydi**.

---

## 7. Taklif qilingan tartib

| # | Ish | Og'irligi | Nega shu tartibda |
|---|---|---|---|
| 1 | Bepul o'quvchi qulfini ochish | kichik | Hozir mahsulot bepul foydalanuvchi uchun ishlamaydi |
| 2 | «Bekor qilish» / «Orqaga» tugmalari (6 ekran) | kichik | Arzon, darrov seziladi |
| 3 | `latex_render` ga butun/kasr qism makroslari | kichik | 128 savolni bir zarbda tozalaydi |
| 4 | Mini app: ochiq savol maydoni | o'rta | 440 savolni mini appga ochadi |
| 5 | Mini app: xato daftari + o'quvchi tahlili | o'rta | Mini app asosiy bo'ladigan bo'lsa, shart |
| 6 | Nazariya matnlari (230 qism, kitobdan) | katta | Asosiy bo'shliq; tarix quvuri qayta ishlatiladi |
| 7 | 321 chizmasiz savol bo'yicha qaror | — | Sizning qaroringiz kutiladi |
| 8 | 557 bo'sh usul turiga savol | katta | Reja to'liq ishlashi uchun |

---

## Auditni qayta ishga tushirish

```bash
# Savol sifati
PYTHONPATH=. python scripts/matematika_audit.py --fan 1 --json audit.json

# Bot (12 rol, ~5 daqiqa)
SUPURGI_QADAM=700 SUPURGI_YANGI=1 python tools/supurgi/supurgi.py

# Tugma <-> handler
python tools/supurgi/audit_buttons.py

# O'quvchi yo'li
python -m pytest tests/e2e -q
```
